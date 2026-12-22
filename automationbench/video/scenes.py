"""Full video = explainer slides + replays (scenes_traj.json) + our results and takeaways (from viewer data + outro.json)."""
import importlib.util, json, pathlib
_h = pathlib.Path(__file__).parent
_s = importlib.util.spec_from_file_location("scenes_explainer", _h / "scenes_explainer.py"); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
SCENES = list(_m.INTRO) + json.load(open(_h / "scenes_traj.json"))
_o = json.load(open(_h / "outro.json")); _i = json.load(open(_h.parent / "viewer/data/index.json"))
_rows = "".join(f"<tr><td>{_o['names'][m['model']]}</td><td><b>{m['aa']*100:.1f}%</b></td><td>{m['objectives']*100:.1f}%</td><td>{m['violations']:.2f}</td><td>{m['strict']*100:.0f}%</td><td>{m['turns']:.0f}</td><td>₹{m['inr']:.2f}</td></tr>" for m in _i["models"])
SCENES.append({"id": "results", "html": f"""<div class="kicker">7 · Our results</div><h2>30 public tasks, one run each</h2><table class="res"><tr><th>Model</th><th>AA-style score</th><th>Objectives</th><th>Violations / task</th><th>Fully correct</th><th>Turns</th><th>Cost / task</th></tr>{_rows}</table>
<p class="lead" style="margin-top:40px">Public tasks are easier than the private ones, so this is not comparable with the official boards.</p>{_m.f('7')}""", "segments": [{"step": 0, "say": x} for x in _o["results_say"]]})
SCENES.append({"id": "outro", "html": f"""<div class="kicker">8 · Takeaways</div><h2>What AutomationBench teaches</h2><ul class="b">{''.join(f'<li data-step="{i+1}" style="margin:22px 0">{b}</li>' for i, b in enumerate(_o['bullets']))}</ul>{_m.f('8')}""",
 "segments": [{"step": i + 1, "say": s} for i, s in enumerate(_o["say"])]})
