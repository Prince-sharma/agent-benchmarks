"""Full video = explainer slides + trajectory walkthroughs (scenes_traj.json) + results/outro built from viewer data."""
import html
import importlib.util
import json
import pathlib

_here = pathlib.Path(__file__).parent
_spec = importlib.util.spec_from_file_location("scenes_explainer", _here / "scenes_explainer.py")
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)
FOOT = _m.FOOT
NAME = {"glm5.3": "GLM 5.3", "deepseekv4.1-flash-1017": "DeepSeek V4.1 Flash"}
SAY_TASK = {"settle-account-ownership": "settle account ownership", "size-pipeline-coverage": "size pipeline coverage",
            "run-discovery-and-demo": "run discovery and demo"}


def _results():
    idx = json.load(open(_here.parent / "viewer" / "data" / "index.json"))
    runs = [r for r in idx["runs"] if r["reward"] is not None]
    rows = "".join(
        f"<tr><td>{html.escape(r['task_id'])}</td><td>{NAME.get(r['model'], r['model'])}</td>"
        f"<td>{r['n_passed']}/{r['n_items']}</td><td>{r['n_steps']}</td><td><span class='pill {'pass' if r['reward'] >= .999 else 'fail'}'>{r['reward']:.2f}</span></td></tr>"
        for r in runs)
    return runs, f"""<div class="kicker">12 · Our results</div><h2>Six runs, three task families</h2>
<table class="res"><tr><th>Task</th><th>Model</th><th>Items passed</th><th>Turns</th><th>Score</th></tr>{rows}</table>
<p class="lead" style="margin-top:30px">One attempt each · GLM 5.3 as judge · indicative, not comparable to the official leaderboard</p>{FOOT.format(n='12')}"""


SCENES = list(_m.INTRO)
_traj = _here / "scenes_traj.json"
if _traj.exists():
    SCENES += json.load(open(_traj))
_runs, _html = _results()
_notes = json.load(open(_here / "outro.json")) if (_here / "outro.json").exists() else None
if _runs:
    SCENES.append({"id": "results", "html": _html, "segments": [{"step": 0, "say": (_notes or {}).get("results_say") or
        "Here are all six runs side by side. " + " ".join(
            f"On {SAY_TASK.get(r['task_id'], r['task_id'])}, {NAME.get(r['model'], r['model'])} scored {r['reward']:.2f}." for r in _runs)}]})
if _notes:
    SCENES.append({"id": "outro", "html": f"""<div class="kicker">13 · Takeaways</div><h2>What RevenueBench teaches</h2>
<ul class="b">{''.join(f'<li data-step="{i}">{html.escape(b)}</li>' for i, b in enumerate(_notes['bullets']))}</ul>{FOOT.format(n='13')}""",
                   "segments": [{"step": i, "say": s} for i, s in enumerate(_notes["say"])]})
