#!/usr/bin/env python3
"""
Run one APEX-Agents task end-to-end (env -> agent -> grading) with a Sarvam-hosted model.

Wraps archipelago/examples/hugging_face_task/main.py but lets you pick the model and
writes everything to apex-agents/runs/<task_name>__<model>/ for the trajectory viewer.

Usage (from apex-agents/):
    ./run.sh 368                         # task index, default model glm5.3
    ./run.sh 368 sarvam-105b
    ./run.sh task_abc... deepseekv4.1-flash-1214 --judge glm5.3 --max-steps 40 --port 8081

Each run gets its own container named apex-env-<port>, so runs on different ports can go side by side.
Build the image once first: (cd archipelago/environment && docker compose build)
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import uuid
import zipfile
from pathlib import Path

import httpx
from huggingface_hub import hf_hub_download, snapshot_download

ROOT = Path(__file__).resolve().parent
ARCH = ROOT / "archipelago"
HF_EXAMPLE = ARCH / "examples" / "hugging_face_task"
sys.path.insert(0, str(HF_EXAMPLE))
import main as hf  # noqa: E402  (reuse populate/start/snapshot helpers)

HF_DATASET = "mercor/apex-agents"
IMAGE = "environment-environment:latest"
TEXT_ONLY = {"glm5.3", "deepseekv4-pro"}  # reject images: see tools/text_only_proxy.py
CONTEXT_WINDOW = 1_048_576  # GLM 5.3 and DeepSeek V4.1 Flash on Sarvam; the harness doesn't know these names


def log(m):
    print(f"[{time.strftime('%H:%M:%S')}] {m}", flush=True)


def load_tasks():
    tasks = json.load(open(hf_hub_download(HF_DATASET, "tasks_and_rubrics.json", repo_type="dataset")))
    worlds = {w["world_id"]: w for w in json.load(open(hf_hub_download(HF_DATASET, "world_descriptions.json", repo_type="dataset")))}
    return tasks, worlds


def docker(*args, **kw):
    return subprocess.run(["docker", *args], capture_output=True, text=True, **kw)


def start_environment(port):
    """A fresh container per run, so state from a previous run never leaks."""
    name = f"apex-env-{port}"
    docker("rm", "-f", name)
    r = docker("run", "-d", "--name", name, "-p", f"127.0.0.1:{port}:8080",
               "--env-file", str(ARCH / "environment" / ".env"), IMAGE)
    if r.returncode:
        sys.exit(f"container failed to start: {r.stderr}")
    hf.ENV_URL = f"http://localhost:{port}"
    if not hf.wait_for_health(hf.ENV_URL):
        sys.exit(f"environment never became healthy: {docker('logs', '--tail', '40', name).stderr}")
    return name


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("task", help="task index (0-479) or task_id")
    ap.add_argument("model", nargs="?", default="glm5.3", help="Sarvam model id (see GET /v2/models)")
    ap.add_argument("--judge", default="glm5.3", help="Sarvam model id used as LLM judge")
    ap.add_argument("--max-steps", type=int, default=250, help="the paper's cap is 250")
    ap.add_argument("--max-tokens", type=int, default=100_000, help="output cap per model turn, reasoning included")
    ap.add_argument("--timeout", type=int, default=3600, help="agent wall clock, seconds")
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--out", type=Path, default=ROOT / "runs", help="folder for run output")
    a = ap.parse_args()

    tasks, worlds = load_tasks()
    task = tasks[int(a.task)] if a.task.isdigit() else next(t for t in tasks if t["task_id"] == a.task)
    world = worlds[task["world_id"]]
    model = f"openai/{a.model}"
    judge = f"openai/{a.judge}"

    out = a.out / f"{task['task_name'].replace(' ', '_')}__{a.model}"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    trajectory_id = f"hf_{task['task_id']}_{uuid.uuid4().hex[:8]}"

    json.dump({"task": task, "world": world, "model": a.model, "judge": a.judge,
               "max_steps": a.max_steps, "max_tokens": a.max_tokens, "judge_max_tokens": 65536,
               "task_index": tasks.index(task), "started_at": time.time()},
              open(out / "meta.json", "w"), indent=2)

    log(f"Task {task['task_name']} | {task['domain']} | {world['world_name']} | model={model}")

    container = start_environment(a.port)

    log("Downloading + populating world snapshot")
    world_zip = out / "world_snapshot.zip"
    # Link, don't copy: worlds run to 700 MB and several models share one.
    os.symlink(os.path.realpath(hf_hub_download(HF_DATASET, f"world_files_zipped/{task['world_id']}.zip", repo_type="dataset")), world_zip)
    with tempfile.TemporaryDirectory() as tmp:
        zipfile.ZipFile(world_zip).extractall(tmp)
        # record the file tree the agent starts with (for the viewer)
        tree = sorted(str(p.relative_to(tmp)) for p in Path(tmp).rglob("*") if p.is_file())
        json.dump(tree, open(out / "world_files.json", "w"), indent=1)
        hf.populate_subsystems(Path(tmp), out, "world")
    if task.get("task_input_files"):
        prefix = f"task_files/{task['task_id']}"
        snap = Path(snapshot_download(HF_DATASET, repo_type="dataset", allow_patterns=[f"{prefix}/**"])) / prefix
        if snap.exists():
            json.dump(sorted(str(p.relative_to(snap)) for p in snap.rglob("*") if p.is_file()),
                      open(out / "task_files.json", "w"), indent=1)
            hf.populate_subsystems(snap, out, "task")
    for p in out.glob("*.tar.gz"):
        p.unlink()

    mcp = json.load(open(HF_EXAMPLE / "mcp_config_all_oss_servers.json"))
    # Only expose the apps this world actually has (paper: EDGAR/FMP exist in just 2 IB worlds).
    apps = {a["service_name"] for a in world.get("apps", [])}
    optional = {"edgar_sec": "Edgar SEC", "fmp_server": "FMP"}
    mcp["mcpServers"] = {k: v for k, v in mcp["mcpServers"].items()
                         if k not in optional or optional[k] in apps}
    # At harness commit 888cfee the combined mail tool rejects its own replies ("Output validation error"),
    # so no email can be read. The server's separate tools (list_mails, read_mail, ...) work.
    mcp["mcpServers"]["mail_server"]["env"]["USE_INDIVIDUAL_TOOLS"] = "true"
    log(f"Configuring MCP servers: {list(mcp['mcpServers'])}")
    httpx.post(f"{hf.ENV_URL}/apps", json=mcp, timeout=600).raise_for_status()

    sys_prompt = json.load(open(ARCH / "examples" / "simple_task" / "initial_messages.json"))[0]["content"]
    msgs = [{"role": "system", "content": sys_prompt}, {"role": "user", "content": task["prompt"]}]
    json.dump(msgs, open(out / "initial_messages.json", "w"), indent=2)
    agent_cfg = json.load(open(HF_EXAMPLE / "agent_config.json"))
    agent_cfg["agent_config_values"] = {"max_steps": a.max_steps, "wall_clock_timeout_sec": a.timeout,
                                        "context_window_tokens": CONTEXT_WINDOW}
    json.dump({"max_tokens": a.max_tokens}, open(out / "agent_extra_args.json", "w"))
    json.dump(agent_cfg, open(out / "agent_config.json", "w"), indent=2)

    traj = out / "trajectory.json"
    log("Running agent ...")
    env = dict(os.environ)
    if a.model in TEXT_ONLY:
        sys.path.insert(0, str(ROOT / "tools"))
        from text_only_proxy import serve
        proxy = serve()
        threading.Thread(target=proxy.serve_forever, daemon=True).start()
        env["OPENAI_API_BASE"] = env["OPENAI_BASE_URL"] = f"http://127.0.0.1:{proxy.server_port}/v2"
    t0 = time.time()
    subprocess.run(["uv", "run", "python", "-m", "runner.main",
                    "--trajectory-id", trajectory_id,
                    "--initial-messages", str(out / "initial_messages.json"),
                    "--mcp-gateway-url", f"{hf.ENV_URL}/mcp/",
                    "--agent-config", str(out / "agent_config.json"),
                    "--orchestrator-model", model,
                    "--orchestrator-extra-args", str(out / "agent_extra_args.json"),
                    "--output", str(traj)], cwd=ARCH / "agents", env=env)
    agent_secs = time.time() - t0
    status = json.load(open(traj)).get("status") if traj.exists() else None
    log(f"Agent status: {status} ({agent_secs:.0f}s)")

    log("Snapshotting final state")
    final_tgz = out / "final_snapshot.tar.gz"
    with httpx.stream("POST", f"{hf.ENV_URL}/data/snapshot", timeout=600) as r:
        r.raise_for_status()
        with open(final_tgz, "wb") as f:
            for c in r.iter_bytes(65536):
                f.write(c)
    final_zip = hf.tar_gz_to_zip(final_tgz)
    final_tgz.unlink()
    docker("rm", "-f", container)

    if status == "completed":
        verifiers = [{"verifier_id": c["verifier_id"], "verifier_version": 1, "world_id": task["world_id"],
                      "task_id": task["task_id"], "eval_config_id": "ec_output_llm",
                      "verifier_values": {"criteria": c["criteria"], "is_primary_objective": i == 0},
                      "verifier_index": i, "verifier_dependencies": None}
                     for i, c in enumerate(task["rubric"])]
        json.dump(verifiers, open(out / "verifiers.json", "w"), indent=2)
        json.dump({"llm_judge_model": judge, "llm_judge_extra_args": {"max_tokens": 65536}},
                  open(out / "grading_settings.json", "w"), indent=2)
        log(f"Grading with judge {judge} ...")
        cmd = ["uv", "run", "python", "-m", "runner.main",
                        "--grading-run-id", f"gr_{uuid.uuid4().hex[:8]}",
                        "--trajectory-id", trajectory_id,
                        "--initial-snapshot", str(world_zip),
                        "--final-snapshot", str(final_zip),
                        "--trajectory", str(traj),
                        "--grading-settings", str(out / "grading_settings.json"),
                        "--verifiers", str(out / "verifiers.json"),
                        "--eval-configs", str(HF_EXAMPLE / "eval_configs.json"),
                        "--scoring-config", str(HF_EXAMPLE / "scoring_config.json"),
                        "--output", str(out / "grades.json")]
        # Now and then a judge call never returns, and the harness waits an hour for it.
        for attempt in range(4):
            try:
                subprocess.run(cmd, cwd=ARCH / "grading", timeout=420)
            except subprocess.TimeoutExpired:
                log(f"Grading hung, attempt {attempt + 1}")
            if (out / "grades.json").exists():
                break
        if (out / "grades.json").exists():
            g = json.load(open(out / "grades.json"))
            log(f"FINAL SCORE: {g.get('scoring_results', {}).get('final_score')}")
    else:
        log("Skipping grading (agent did not complete)")

    meta = json.load(open(out / "meta.json"))
    meta.update(status=status, agent_seconds=agent_secs, finished_at=time.time())
    json.dump(meta, open(out / "meta.json", "w"), indent=2)
    log(f"Done -> {out}")


if __name__ == "__main__":
    main()
