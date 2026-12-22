"""Objective/guardrail split and the AutomationBench-AA score, computed from the benchmark's own checks.

A check that is already true before the agent acts is a guardrail (it must stay true); every other
check is an objective (it must become true). AA score = 0 if any guardrail is broken,
otherwise objectives met / objectives. Needs the AutomationBench uv env.
"""
import json

from automationbench.rubric.registry import AssertionRegistry
from automationbench.runner import strip_none_values
from automationbench.schema.world import WorldState
from automationbench.tools.api.impl.google_sheets import initialize_protected_rows


def task_info(row):
    info = row["info"]
    info = json.loads(info) if isinstance(info, str) else info
    info = dict(info)
    info["initial_state"] = strip_none_values(info["initial_state"])
    info["assertions"] = [strip_none_values(a) for a in info["assertions"]]
    return info


def new_world(info):
    w = WorldState(**json.loads(json.dumps(info["initial_state"])))
    initialize_protected_rows(w, info["assertions"])
    return w


def kinds(info):
    w, out = new_world(info), []
    for a in info["assertions"]:
        if a.get("scored") is False or a.get("excluded") is True:
            out.append("info")
        elif AssertionRegistry.check(w, a) and a.get("excluded") is not False:
            out.append("guardrail")
        else:
            out.append("objective")
    return out


def score(kind, passed):
    """kind, passed: parallel lists. Returns the AA metrics plus Zapier's two metrics."""
    obj = [p for k, p in zip(kind, passed) if k == "objective"]
    broken = sum(1 for k, p in zip(kind, passed) if k == "guardrail" and not p)
    share = sum(obj) / len(obj) if obj else 0.0
    return {"aa": 0.0 if broken else share, "objectives": share, "obj_passed": sum(obj), "obj_total": len(obj),
            "violations": broken, "partial_credit": sum(obj) / (len(obj) + broken) if obj else 0.0,
            "strict": bool(obj) and share == 1.0 and not broken}
