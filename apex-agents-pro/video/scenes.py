"""Full video = explainer slides + replays (scenes_traj.json) + results and takeaways (viewer data + outro.json)."""
import importlib.util, json, pathlib
H = pathlib.Path(__file__).parent
s = importlib.util.spec_from_file_location("scenes_explainer", H / "scenes_explainer.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
I, O = m.I, json.load(open(H / "outro.json"))
pc = lambda x: f"{x*100:.0f}%"
M = I["models"][0]; R = [r for r in I["runs"] if r["model"] == M["id"]]; F = {}
for r in R: F.setdefault(next(w["domain"] for w in I["worlds"] if w["id"] == r["world"]), []).append(r)
av = lambda rs, k="reward": sum(r[k] for r in rs) / len(rs)
rows = "".join(f"<tr><td>{k}</td><td class='n'><b>{pc(av(v))}</b></td><td class='n'>{pc(av(v,'share'))}</td><td class='n'>{'Yes' if not any(r['core_failed'] for r in v) else 'No'}</td></tr>" for k, v in sorted(F.items(), key=lambda x: -av(x[1])))
rows += f"<tr><td><b>All runs</b></td><td class='n'><b>{pc(av(R))}</b></td><td class='n'><b>{pc(av(R,'share'))}</b></td><td class='n'><b>{sum(not r['core_failed'] for r in R)} of {len(R)}</b></td></tr>"
TIGHT = "<style>.tight td,.tight th{padding:9px 22px 9px 0}</style>"
SCENES = list(m.INTRO) + json.load(open(H / "scenes_traj.json")) + [
    {"id": "results", "html": TIGHT + f"""<h2 style="margin-bottom:26px">Ten tasks, one from each field</h2><table style="font-size:27px" class="tight"><tr><th>Field</th><th class='n'>Score</th><th class='n'>Checks met, by weight</th><th class='n'>Met every core check</th></tr>{rows}</table>{m.f}""", "segments": [{"step": 0, "say": x} for x in O["results_say"]]},
    {"id": "outro", "html": f"""<h2>What to take away</h2><ul>{''.join(f'<li data-step="{i+1}">{b}</li>' for i, b in enumerate(O['bullets']))}</ul>{m.f}""", "segments": [{"step": i + 1, "say": x} for i, x in enumerate(O["say"])]}]
