"""show_task.py TASK [svc ...]: print the prompt, seeded state of the given services, and all checks."""
import json, sys
from automationbench.domains import get_combined_dataset
from automationbench.runner import strip_none_values
t = sys.argv[1]
for r in get_combined_dataset([t.split(".")[0]]):
    i = json.loads(r["info"]) if isinstance(r["info"], str) else r["info"]
    if (r.get("task") or i.get("task_name")) == t:
        st = strip_none_values(i["initial_state"])
        print(r["prompt"][-1]["content"])
        for s in sys.argv[2:]: print("==", s, json.dumps(st[s], indent=0)[:9000].replace("\n", ""))
        for a in i["assertions"]: print("-", json.dumps(strip_none_values(a)))
