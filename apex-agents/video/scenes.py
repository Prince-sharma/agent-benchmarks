"""Full video = paper scenes + trajectory walkthroughs (scenes_traj.json) + outro."""
import importlib.util, json, pathlib
_here = pathlib.Path(__file__).parent
_spec = importlib.util.spec_from_file_location("scenes_paper", _here / "scenes_paper.py")
_m = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_m)
SCENES = list(_m.PAPER)
_traj = _here / "scenes_traj.json"
if _traj.exists():
    SCENES += json.load(open(_traj))
SCENES += _m.OUTRO
