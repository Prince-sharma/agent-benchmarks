"""Print a compact summary of the 30 public tasks (objective/guardrail split computed on the initial state)."""
import json, sys
from automationbench.domains import PUBLIC_DOMAINS, get_combined_dataset
from automationbench.rubric.registry import AssertionRegistry
from automationbench.runner import strip_none_values
from automationbench.schema.world import WorldState
from automationbench.tools.api.impl.google_sheets import initialize_protected_rows
for row in get_combined_dataset(PUBLIC_DOMAINS):
    info = row["info"]; info = json.loads(info) if isinstance(info, str) else info
    st = strip_none_values(info["initial_state"]); As = [strip_none_values(a) for a in info["assertions"]]
    w = WorldState(**st); initialize_protected_rows(w, As)
    pre = [AssertionRegistry.check(w, a) for a in As]
    g = sum(p and a.get("excluded") is not False for p, a in zip(pre, As))
    ex = sum(a.get("scored") is False or a.get("excluded") is True for a in As)
    print(row.get("task") or info.get("task_name"), "| asserts", len(As), "obj", len(As) - g, "guard", g, "excl", ex, "forced", sum(a.get("excluded") is False for a in As), "|", [k for k in st if k != "meta"], "| state", len(json.dumps(st)))
    if "-v" in sys.argv: print(json.dumps(row["prompt"], indent=1)[:3500]); print(list(info), json.dumps(As)[:2500])
