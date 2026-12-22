#!/usr/bin/env python3
"""
Run one APEX-Agents task end-to-end (env -> agent -> grading) with a Sarvam-hosted model.

Wraps archipelago/examples/hugging_face_task/main.py but lets you pick the model and
writes everything to apex-agents/runs/<task_name>__<model>/ for the trajectory viewer.

Usage (from apex-agents/):
    ./run.sh 368                         # task index, default model glm5.3
    ./run.sh 368 sarvam-105b
    ./run.sh task_abc... deepseekv4.1-flash-1017 --judge glm5.3 --max-steps 40
"""

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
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


def log(m):
    print(f"[{time.strftime('%H:%M:%S')}] {m}", flush=True)


def load_tasks():
    tasks = json.load(open(hf_hub_download(HF_DATASET, "tasks_and_rubrics.json", repo_type="dataset")))
    worlds = {w["world_id"]: w for w in json.load(open(hf_hub_download(HF_DATASET, "world_descriptions.json", repo_type="dataset")))}
    return tasks, worlds


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("task", help="task index (0-479) or task_id")
    ap.add_argument("model", nargs="?", default="glm5.3", help="Sarvam model id (see GET /v2/models)")
    ap.add_argument("--judge", default="glm5.3", help="Sarvam model id used as LLM judge")
    ap.add_argument("--max-steps", type=int, default=50)
    a = ap.parse_args()

    tasks, worlds = load_tasks()
    task = tasks[int(a.task)] if a.task.isdigit() else next(t for t in tasks if t["task_id"] == a.task)
    world = worlds[task["world_id"]]
    model = f"openai/{a.model}"
    judge = f"openai/{a.judge}"

    out = ROOT / "runs" / f"{task['task_name'].replace(' ', '_')}__{a.model}"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    trajectory_id = f"hf_{task['task_id']}_{uuid.uuid4().hex[:8]}"

    json.dump({"task": task, "world": world, "model": a.model, "judge": a.judge,
               "task_index": tasks.index(task), "started_at": time.time()},
              open(out / "meta.json", "w"), indent=2)

    log(f"Task {task['task_name']} | {task['domain']} | {world['world_name']} | model={model}")

    hf.ENVIRONMENT_DIR = ARCH / "environment"
    hf.start_environment()  # always fresh so state from a previous run never leaks

    log("Downloading + populating world snapshot")
    world_zip = out / "world_snapshot.zip"
    shutil.copy(hf_hub_download(HF_DATASET, f"world_files_zipped/{task['world_id']}.zip", repo_type="dataset"), world_zip)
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
    log(f"Configuring MCP servers: {list(mcp['mcpServers'])}")
    httpx.post(f"{hf.ENV_URL}/apps", json=mcp, timeout=600).raise_for_status()

    sys_prompt = json.load(open(ARCH / "examples" / "simple_task" / "initial_messages.json"))[0]["content"]
    msgs = [{"role": "system", "content": sys_prompt}, {"role": "user", "content": task["prompt"]}]
    json.dump(msgs, open(out / "initial_messages.json", "w"), indent=2)
    agent_cfg = json.load(open(HF_EXAMPLE / "agent_config.json"))
    agent_cfg["agent_config_values"]["max_steps"] = a.max_steps
    json.dump(agent_cfg, open(out / "agent_config.json", "w"), indent=2)

    traj = out / "trajectory.json"
    log("Running agent ...")
    t0 = time.time()
    subprocess.run(["uv", "run", "python", "-m", "runner.main",
                    "--trajectory-id", trajectory_id,
                    "--initial-messages", str(out / "initial_messages.json"),
                    "--mcp-gateway-url", f"{hf.ENV_URL}/mcp/",
                    "--agent-config", str(out / "agent_config.json"),
                    "--orchestrator-model", model,
                    "--output", str(traj)], cwd=ARCH / "agents")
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

    if status == "completed":
        verifiers = [{"verifier_id": c["verifier_id"], "verifier_version": 1, "world_id": task["world_id"],
                      "task_id": task["task_id"], "eval_config_id": "ec_output_llm",
                      "verifier_values": {"criteria": c["criteria"], "is_primary_objective": i == 0},
                      "verifier_index": i, "verifier_dependencies": None}
                     for i, c in enumerate(task["rubric"])]
        json.dump(verifiers, open(out / "verifiers.json", "w"), indent=2)
        json.dump({"llm_judge_model": judge, "llm_judge_extra_args": None},
                  open(out / "grading_settings.json", "w"), indent=2)
        log(f"Grading with judge {judge} ...")
        subprocess.run(["uv", "run", "python", "-m", "runner.main",
                        "--grading-run-id", f"gr_{uuid.uuid4().hex[:8]}",
                        "--trajectory-id", trajectory_id,
                        "--initial-snapshot", str(world_zip),
                        "--final-snapshot", str(final_zip),
                        "--trajectory", str(traj),
                        "--grading-settings", str(out / "grading_settings.json"),
                        "--verifiers", str(out / "verifiers.json"),
                        "--eval-configs", str(HF_EXAMPLE / "eval_configs.json"),
                        "--scoring-config", str(HF_EXAMPLE / "scoring_config.json"),
                        "--output", str(out / "grades.json")], cwd=ARCH / "grading")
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
