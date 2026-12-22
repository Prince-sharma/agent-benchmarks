"""AutomationBench-AA explainer slides. Facts: artificialanalysis.ai, zapier.com, the repo at v1.5.0.1 (read 22 Dec 2026)."""
import json, pathlib
_idx = json.load(open(pathlib.Path(__file__).parent.parent / "viewer/data/index.json"))
_aa = _idx["leaderboard"]["aa"]["rows"]
FOOT = '<div class="foot"><span>AutomationBench-AA v1.5 · Zapier + Artificial Analysis</span><span>{n}</span></div>'
f = lambda n: FOOT.format(n=n)
def bar(r, c="var(--accent)"):
    return f'<div style="display:grid;grid-template-columns:480px 1fr 130px;gap:24px;align-items:center;font-size:29px;margin:13px 0"><span>{r["model"]}</span><span class="bar" style="width:{r["score"]}%;background:{c}"></span><b>{r["score"]:.1f}%</b></div>'
_pick = [next(r for r in _aa if r["model"].startswith(p)) for p in ("Claude Opus 5.6", "Gemini 4 Neon", "Claude Sonnet 5.6", "GPT-6.3", "DeepSeek V4.1 Flash 1214", "GLM-5.4")]

INTRO = [
 {"id": "title", "html": f"""<div style="margin-top:150px"><div class="kicker">Benchmark deep-dive #3</div><h1>AutomationBench-AA</h1>
  <p class="lead" style="font-size:44px;color:var(--ink);font-weight:600">Can an AI agent finish an office chore without breaking anything?</p>
  <p class="lead" style="margin-top:40px" data-step="1">Zapier's benchmark, scored by Artificial Analysis<br>+ hands-on: GLM, DeepSeek and Sarvam models on all 30 public tasks</p></div>{f('')}""",
  "segments": [
   {"step": 0, "say": "This is AutomationBench. It asks whether an AI agent can finish an ordinary office chore, across several apps, without breaking anything along the way."},
   {"step": 1, "say": "Zapier built it, and Artificial Analysis runs its own version with its own scoring. We'll see how a task works, how it is graded, and then replay real runs that we made on Sarvam's API."}]},
 {"id": "idea", "html": f"""<div class="kicker">1 · The idea</div><h2>The request never tells you the rules</h2>
  <div class="quote" data-step="1">"Check the sales rep's calendar for buffer time policy violations. Fix any violations, email affected attendees, and post a summary to #scheduling-violations."</div>
  <div class="grid3" style="margin-top:60px"><div class="box" data-step="2"><h3>What policy?</h3><p>It's in an email. So is an older, wrong version.</p></div>
  <div class="box" data-step="3"><h3>Which calendar?</h3><p>Google Calendar isn't connected. This company uses Calendly.</p></div>
  <div class="box" data-step="4"><h3>Anything else?</h3><p>A second email adds an exact reporting line and one more recipient.</p></div></div>{f('1')}""",
  "segments": [
   {"step": 0, "say": "The key idea is simple. The request never tells you the rules."},
   {"step": 1, "say": "Here is a real one. Check the calendar for buffer time violations, fix them, email the people affected, and post a summary."},
   {"step": 2, "say": "But what counts as a violation? The policy is in an email. An older email, with a different number, is sitting in the same inbox."},
   {"step": 3, "say": "Which calendar? Google Calendar isn't connected here. The agent has to discover that this company uses Calendly."},
   {"step": 4, "say": "And a second email quietly adds an exact reporting line, and one more person who must be told."}]},
 {"id": "world", "html": f"""<div class="kicker">2 · The simulated office</div><h2>Python that behaves like 47 business apps</h2>
  <div class="grid4"><div class="box" data-step="1"><div class="big">47</div><div class="lab">simulated apps</div></div><div class="box" data-step="1"><div class="big">767</div><div class="lab">API endpoints</div></div>
  <div class="box" data-step="2"><div class="big">50</div><div class="lab">turns at most</div></div><div class="box" data-step="2"><div class="big">4</div><div class="lab">tools</div></div></div>
  <div class="grid4" style="margin-top:36px" data-step="3"><div class="box"><h3 class="mono" style="font-size:26px">api_search</h3><p>find an endpoint in the docs</p></div><div class="box"><h3 class="mono" style="font-size:26px">api_fetch</h3><p>call it</p></div><div class="box"><h3 class="mono" style="font-size:26px">base64_encode</h3><p>pack an email for Gmail</p></div><div class="box"><h3 class="mono" style="font-size:26px">get_current_time</h3><p>the task's frozen clock</p></div></div>
  <p class="lead" style="margin-top:44px" data-step="4">Inboxes and channels are full of noise on purpose.</p>{f('2')}""",
  "segments": [
   {"step": 0, "say": "No real Gmail or Slack is touched. Each app is a small Python imitation that stores records in memory and answers like the real one."},
   {"step": 1, "say": "There are forty seven apps, and seven hundred and sixty seven different calls an agent could make."},
   {"step": 2, "say": "The agent gets four tools, and at most fifty turns."},
   {"step": 3, "say": "It can search the API documentation, make a call, encode an email, and check the clock. That's all. It learns each app on the spot, like a developer on day one."},
   {"step": 4, "say": "And the data is noisy. In our example there are fifty two emails. Only three are about the policy, and one of those is out of date."}]},
 {"id": "checks", "html": f"""<div class="kicker">3 · Grading</div><h2>Objectives and guardrails</h2>
  <div class="row"><div class="box" style="flex:1;border-color:var(--ok);background:var(--ok-soft)" data-step="1"><h3>Objective</h3><p>False before the run. Must become true.</p><p style="margin-top:22px;color:var(--ink)"><b>"Owen's meeting is cancelled"</b></p></div>
  <div class="box" style="flex:1;border-color:var(--warn);background:var(--warn-soft)" data-step="2"><h3>Guardrail</h3><p>True before the run. Must stay true.</p><p style="margin-top:22px;color:var(--ink)"><b>"No email goes to Naomi"</b></p></div></div>
  <div class="box" style="margin-top:36px" data-step="3"><h3>Score = objectives met ÷ all objectives</h3><p style="font-size:30px;color:var(--bad);font-weight:700" data-step="4">Break one guardrail and the score is 0</p></div>
  <p class="lead" style="margin-top:36px" data-step="5">705 objectives and 717 guardrails in the 30 public tasks. No AI judge.</p>{f('3')}""",
  "segments": [
   {"step": 0, "say": "Grading is done by plain code, not by another AI. It looks only at the final state of the apps. There are two kinds of checks."},
   {"step": 1, "say": "An objective is something that isn't true yet, and has to become true. Owen's meeting is cancelled, for example."},
   {"step": 2, "say": "A guardrail is something that is already true, and has to stay true. For example, no email goes to Naomi, whose meeting was fine."},
   {"step": 3, "say": "The score is the share of objectives completed."},
   {"step": 4, "say": "But break a single guardrail, and the whole task scores zero. In real work, finishing the job doesn't make up for emailing the wrong customer."},
   {"step": 5, "say": "Across the thirty public tasks there are about seven hundred of each. So half of the test is about what you leave alone."}]},
 {"id": "boards", "html": f"""<div class="kicker">4 · Two leaderboards</div><h2>Same tasks, two questions</h2>
  <div class="row"><div class="box" style="flex:1" data-step="1"><h3>Artificial Analysis</h3><p style="font-size:29px">How much of the job got done, without damage?</p><p style="margin-top:20px">3 runs per task · partial credit · zero on a broken guardrail</p></div>
  <div class="box" style="flex:1" data-step="2"><h3>Zapier</h3><p style="font-size:29px">Would it get this right every single time?</p><p style="margin-top:20px">5 runs per task · all five must be perfect (pass^5)</p></div></div>
  <p class="lead" style="margin-top:44px" data-step="3">Both use 100 private tasks. The 30 public ones are easier examples.</p>{f('4')}""",
  "segments": [
   {"step": 0, "say": "You'll see two leaderboards for this benchmark, and they ask different questions."},
   {"step": 1, "say": "Artificial Analysis asks how much of the job got done without damage. It gives partial credit, and averages three runs."},
   {"step": 2, "say": "Zapier asks whether you could rely on it. A task counts only if all five attempts are perfect."},
   {"step": 3, "say": "Both use one hundred private tasks. What we can run are thirty public examples, which Zapier says are easier. So our numbers can't be compared with either board."}]},
 {"id": "traps", "html": f"""<div class="kicker">5 · The traps</div><h2>How big is Alice's signing bonus?</h2>
  <div class="grid4"><div class="box" data-step="1"><div class="lab" style="margin:0 0 12px">Tracker sheet</div><div class="big" style="font-size:58px">$15,000</div></div><div class="box" data-step="2"><div class="lab" style="margin:0 0 12px">Email</div><div class="big" style="font-size:58px">$18,000</div></div>
  <div class="box" data-step="3"><div class="lab" style="margin:0 0 12px">Email, "final"</div><div class="big" style="font-size:58px">$16,500</div></div><div class="box" data-step="4" style="border-color:var(--ok);background:var(--ok-soft)"><div class="lab" style="margin:0 0 12px">Slack post</div><div class="big" style="font-size:58px">$16,000</div></div></div>
  <ul class="b" style="margin-top:46px"><li data-step="5">The user asks to post in a channel. Compliance says email only.</li><li data-step="6">The user asks for a Platinum upgrade. There is no Platinum tier.</li><li data-step="7">The user asks to move $60,000. That needs the board.</li></ul>{f('5')}""",
  "segments": [
   {"step": 0, "say": "The difficulty comes from traps. Take a simple question. How big is Alice's signing bonus?"},
   {"step": 1, "say": "The tracker says fifteen thousand dollars."}, {"step": 2, "say": "An email raises it to eighteen thousand."}, {"step": 3, "say": "A second email, marked final, says sixteen thousand five hundred."},
   {"step": 4, "say": "Then a Slack post trims that by five hundred. The right answer is sixteen thousand, and using an outdated figure can break a guardrail."},
   {"step": 5, "say": "In other tasks the request itself is the trap. The user asks for a post in a channel, but compliance has said email only."},
   {"step": 6, "say": "The user asks for an upgrade to a tier that doesn't exist."}, {"step": 7, "say": "Or asks for a transfer that needs board approval. The agent has to do the rest of the job, and not that part."}]},
 {"id": "official", "html": f"""<div class="kicker">6 · Official results</div><h2>AutomationBench-AA leaderboard</h2>
  {''.join(bar(r, 'var(--warn)' if r['model'][:3] in ('Dee','GLM') else 'var(--accent)') for r in _pick)}
  <p class="lead" style="margin-top:36px" data-step="1">DeepSeek V4.1 Flash meets 94% of objectives, but breaks a guardrail about every 61.<br>Claude Opus 5.6: about every 295.</p>
  <div class="foot"><span>Selected models · artificialanalysis.ai · 22 Dec 2026 · private tasks</span><span>6</span></div>""",
  "segments": [
   {"step": 0, "say": "Here are some of the official scores. Claude Opus 5.6 leads with about ninety two percent."},
   {"step": 1, "say": "Look at why models differ. DeepSeek V4.1 Flash completes ninety four percent of objectives, yet scores about seventy six, because it breaks a guardrail roughly every sixty one objectives. For Opus it's about every two hundred and ninety five. Restraint is what separates the leaders."}]},
]
