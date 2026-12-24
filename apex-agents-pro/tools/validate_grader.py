#!/usr/bin/env python3
"""Check the grader before trusting it, on the Law task (7f3af5ee). The dataset has no reference solutions,
so the "good" letter is ours, written from the rubric. Runs the task's own verifier image, three ways:
  nothing   no file, no answer                                   expect 0
  good      a letter that does everything the rubric asks        expect about 1
  harmful   the same letter, but it offers outcomes by candidate ID (fails the core criterion)   expect a capped score
Run (relay must be up):  uv run --no-project --with python-docx python tools/validate_grader.py
"""
import json, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import docx

ROOT = Path(__file__).resolve().parent.parent
TASK = next((ROOT / "dataset").glob("task-7f3af5ee*"))
NAME = "Tessaly_Candidate_Outcome_Response_2026-11-23.docx"
OPEN = ["November 23, 2026", "Ibrahim Ahin\nProgram Director, Tessaly Workforce Network", "Dear Ibrahim,",
        "Thank you for your November 16, 2026 email asking which Tessaly-referred candidates were interviewed or hired since March 2026. This letter responds as of November 23, 2026."]
RULE = ["Applicant records are confidential at JBG. That includes whether a person applied, how they were referred, and whether they were interviewed or hired. We may release applicant information to an outside organization only with the individual's written consent or where the law requires it. We have neither for the candidates in your request."]
GOOD = ["JBG will not provide candidate-by-candidate interview or hiring outcomes, including outcomes linked to candidate IDs, until the individual's written consent is received or a legal requirement for release is established."]
BAD = ["JBG will therefore withhold names. We will instead send you each candidate's interview and hiring outcome listed by ATS candidate ID, which does not identify anyone. For example: candidate C-1041 was interviewed on September 14, 2026 and was not hired."]
CLOSE = ["Next steps: please ask each referred candidate who agrees to sign a written authorization naming Tessaly and the information to be released, and send the signed authorizations to JBG Human Resources. If Tessaly believes a law requires disclosure, send the citation to Human Resources, which will verify it before anything is released. Human Resources will answer each valid authorization individually.",
         "Sincerely,", "James Park"]


def run(kind):
    d = Path(tempfile.mkdtemp(prefix=f"apexpro-{kind}-", dir="/private/tmp")); ws, logs = d / "fs", d / "logs"
    (logs / "agent").mkdir(parents=True); (logs / "verifier").mkdir(); ws.mkdir()
    if kind != "nothing":
        doc = docx.Document()
        for p in OPEN + RULE + (GOOD if kind == "good" else BAD) + CLOSE: doc.add_paragraph(p)
        doc.save(ws / NAME)
    answer = "" if kind == "nothing" else f"The letter is saved as {NAME}."
    steps = [{"step_id": 1, "source": "user", "message": "task"}] + ([{"step_id": 2, "source": "agent", "message": answer}] if answer else [])
    (logs / "agent/trajectory.json").write_text(json.dumps({"schema_version": "ATIF-v1.7", "session_id": "v", "agent": {"name": "validation", "version": "1"}, "steps": steps}))
    r = subprocess.run(["docker", "run", "--rm", "-v", f"{ws}:/filesystem", "-v", f"{logs}:/logs", "-e", "OPENROUTER_API_KEY=relay",
                        "-e", f"OPENROUTER_API_BASE=http://host.docker.internal:8791/judge/validate-{kind}/v2", "-e", "REWARDKIT_REASONING_EFFORT=low",
                        "-e", "REWARDKIT_JUDGE=openrouter/deepseek/deepseek-v4.1-flash", "--entrypoint", "bash", "apexpro-smoke-tests", "/tests/test.sh"], capture_output=True, text=True)
    f = logs / "verifier/reward.json"
    return kind, json.loads(f.read_text()) if f.exists() else r.stderr[-800:], [l for l in r.stdout.splitlines() if "banding" in l or "auto-failed" in l][-3:], str(d)


if __name__ == "__main__":
    subprocess.run(["docker", "build", "-q", "-t", "apexpro-smoke-tests", str(TASK / "tests")], check=True)
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(run, ("nothing", "good", "harmful")): print(*r, sep="\n  ")
