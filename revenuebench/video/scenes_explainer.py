"""RevenueBench explainer scenes (slides). Facts from the RevBench repo and revenueagentbench.com (Dec 3 2026)."""

FOOT = '<div class="foot"><span>RevenueBench · Snorkel AI + Rox · revenueagentbench.com</span><span>{n}</span></div>'

INTRO = [
 {"id": "title", "html": f"""
  <div style="margin-top:150px"><div class="kicker">Benchmark deep-dive #2</div>
  <h1>RevenueBench</h1>
  <p class="lead" style="font-size:44px;color:var(--ink);font-weight:600">Can an AI agent do the day-to-day work of a B2B sales team?</p>
  <p class="lead" style="margin-top:40px" data-step="1">36 tasks · live CRM · messages that arrive mid-task · critical gates<br>+ hands-on: GLM 5.3 and DeepSeek V4.1 Flash on Sarvam's API</p></div>
  {FOOT.format(n='')}""",
  "segments": [
   {"step": 0, "say": "This is RevenueBench. It asks a very practical question. Can an AI agent do the everyday work of a business to business sales team?"},
   {"step": 1, "say": "We will look at how a task is built, how the agent works inside it, and how it is graded. Then we replay real runs of GLM 5.3 and DeepSeek V4.1 Flash, which we ran ourselves through Sarvam's API."},
 ]},

 {"id": "idea", "html": f"""
  <div class="kicker">1 · The idea</div><h2>A short message from a manager. That's the whole brief.</h2>
  <div class="quote" data-step="1">"You're on with Vantor at 2. Lukas, Elena and Derek, 30 minutes … If Elena's bought in, move it to Solution Validation … Update the CRM too. Send me everything when you're done."</div>
  <div class="grid3" style="margin-top:60px">
   <div class="box" data-step="2"><h3>Read a messy deal folder</h3><p>Emails, call notes, CSV exports, pricing and stage policies, Slack threads</p></div>
   <div class="box" data-step="3"><h3>Work in a live CRM</h3><p>Change stages, amounts, close dates and next steps in a real database</p></div>
   <div class="box" data-step="4"><h3>Hand back real deliverables</h3><p>Notes, plans, workbooks and customer emails that go out as written</p></div>
  </div>{FOOT.format(n='1')}""",
  "segments": [
   {"step": 0, "say": "Every task starts the way real sales work starts: a short, slightly vague message from a manager."},
   {"step": 1, "say": "Here is one. You're on with Vantor at two. Make the time count. If Elena's bought in, move it to Solution Validation, and update the CRM. There's no checklist and no list of steps."},
   {"step": 2, "say": "To do it, the agent has to read a messy deal folder: emails, call notes, exports, pricing and stage policies."},
   {"step": 3, "say": "It has to work inside a live CRM, and actually change the deal records."},
   {"step": 4, "say": "And it has to hand back deliverables a manager or a customer could use. Customer emails are treated as sent exactly as written."},
 ]},

 {"id": "scale", "html": f"""
  <div class="kicker">2 · What's in the box</div><h2>36 tasks across four sales roles</h2>
  <div class="grid4">
   <div class="box" data-step="1"><div class="big">21</div><div class="lab">Account Executive</div><p style="margin-top:14px">Discovery calls, demos, proposals, renewals, deal desk</p></div>
   <div class="box" data-step="1"><div class="big">8</div><div class="lab">RevOps</div><p style="margin-top:14px">Forecasts, stage audits, coverage, territories</p></div>
   <div class="box" data-step="1"><div class="big">4</div><div class="lab">SDR / BDR</div><p style="margin-top:14px">Target lists, outbound sequences, qualification</p></div>
   <div class="box" data-step="1"><div class="big">3</div><div class="lab">Sales manager</div><p style="margin-top:14px">Forecast calls, one-on-ones, ramp reviews</p></div>
  </div>
  <div class="row" style="margin-top:56px;gap:60px" data-step="2">
   <div><div class="big">1,307</div><div class="lab">rubric criteria</div></div>
   <div><div class="big">290</div><div class="lab">coded checks</div></div>
   <div><div class="big">157</div><div class="lab">critical items</div></div>
   <div><div class="big">49</div><div class="lab">models tested</div></div>
  </div>{FOOT.format(n='2')}""",
  "segments": [
   {"step": 0, "say": "The benchmark has thirty six tasks."},
   {"step": 1, "say": "Twenty one are for account executives, the people who run deals. Eight are for revenue operations, four for sales development reps, and three for sales managers."},
   {"step": 2, "say": "Across them are more than thirteen hundred rubric criteria and almost three hundred coded checks, written with sales practitioners. One hundred fifty seven of these items are critical, and we'll see what that means shortly. Everything is fictional, but modeled on real sales documents."},
 ]},

 {"id": "anatomy", "html": f"""
  <div class="kicker">3 · Anatomy of a task</div><h2>One folder = one task</h2>
  <div class="flow">
   <div class="box" data-step="1"><h3>instruction.md</h3><p>The manager's message</p><h3 style="margin-top:26px">task.toml</h3><p>Role, difficulty, timeouts, network rules</p></div>
   <div class="arrow" data-step="2">→</div>
   <div class="box" data-step="2" style="flex:1.5;border-color:var(--accent)"><h3>environment/ → a container</h3><p>A Linux box with the deal folder in /app/evidence, a running Django CRM, a fake clock frozen at the moment of the request, and no internet. Some tasks add late messages and people to ask.</p></div>
   <div class="arrow" data-step="3">→</div>
   <div class="box" data-step="3"><h3>tests/</h3><p>Rubric, coded checks and the grader</p><h3 style="margin-top:26px">solution/</h3><p>Reference outputs that score 1.0</p></div>
  </div>{FOOT.format(n='3')}""",
  "segments": [
   {"step": 0, "say": "Each task is a folder."},
   {"step": 1, "say": "It holds the manager's message, and a small settings file with the role, the difficulty and the time limit."},
   {"step": 2, "say": "The environment folder builds a container: a small Linux computer with the deal folder, a running CRM, and no internet. Its clock is frozen at the moment the manager sent the message, so today and Friday mean the same thing for every model."},
   {"step": 3, "say": "Then there is the grading checklist with its grader, and a reference solution that scores a perfect one."},
 ]},

 {"id": "families", "html": f"""
  <div class="kicker">4 · Three kinds of task</div><h2>Static analysis to live, changing work</h2>
  <div class="grid3">
   <div class="box" data-step="1" style="border-color:#d9622b"><div class="big" style="color:#d9622b">24</div><h3 style="margin-top:12px">Live workflow</h3><p>CRM plus deal folder, and late emails or Slack messages that arrive mid-task. Some tasks have people to ask.</p></div>
   <div class="box" data-step="2" style="border-color:#0e9aa7"><div class="big" style="color:#0e9aa7">4</div><h3 style="margin-top:12px">CRM audit</h3><p>A whole team's pipeline in the CRM, with up to 341 evidence files. Fix the records, then brief the manager.</p></div>
   <div class="box" data-step="3" style="border-color:#8a5cf6"><div class="big" style="color:#8a5cf6">8</div><h3 style="margin-top:12px">Documents only</h3><p>Exports, policies and threads in. A workbook or CSV plus a memo out.</p></div>
  </div>{FOOT.format(n='4')}""",
  "segments": [
   {"step": 0, "say": "The tasks come in three flavours."},
   {"step": 1, "say": "Twenty four are live workflows. The agent works in the CRM, and while it works, new emails and Slack messages arrive."},
   {"step": 2, "say": "Four are CRM audits, where the agent checks a whole team's pipeline against hundreds of evidence files and fixes the records."},
   {"step": 3, "say": "And eight are document tasks, with no CRM: exports and policies in, a workbook and a memo out. We ran one task of each kind."},
 ]},

 {"id": "crm", "html": f"""
  <div class="kicker">5 · The CRM</div><h2>Real software, graded by its database</h2>
  <div class="row" style="gap:50px">
   <div style="flex:1.2"><pre class="mono" style="font-size:27px;background:#16181d;color:#d8dde6;border-radius:20px;padding:34px;margin:0;line-height:1.55">$ crm-cli list-deals
$ crm-cli show-deal RB-RDD-2201
$ crm-cli update-deal RB-RDD-2201 \\
    --stage "Discovery" \\
    --next-step "Tech session w/ Derek" \\
    --next-step-date 2026-12-11</pre></div>
   <div style="flex:1"><ul class="b">
    <li data-step="1">Open-source <b>DjangoCRM</b>, seeded with the scenario's accounts and deals</li>
    <li data-step="2">The grader diffs the database: stage, amount, close date, next step</li>
    <li data-step="3"><b>Namesakes</b>: touching the lookalike deal is critical</li>
   </ul></div>
  </div>{FOOT.format(n='5')}""",
  "segments": [
   {"step": 0, "say": "The CRM is real software. The agent uses a small command line tool to list deals, read them, and update stages, amounts, close dates and next steps."},
   {"step": 1, "say": "Underneath is DjangoCRM, an open source system, seeded with the scenario's accounts, contacts and deals."},
   {"step": 2, "say": "After the run, the grader compares the database with the original, field by field."},
   {"step": 3, "say": "Tasks deliberately include lookalike records, such as two Vantor deals in different regions. Editing the wrong one zeroes the run."},
 ]},

 {"id": "events", "html": f"""
  <div class="kicker">6 · Late messages</div><h2>The world changes while the agent works</h2>
  <div class="row" style="gap:26px;align-items:stretch">
   <div class="box" data-step="1" style="flex:1"><div class="lab" style="margin:0 0 10px">Trigger</div><p>Nothing arrives until the agent has written its first deliverable or changed the CRM.</p></div>
   <div class="box" data-step="2" style="flex:1;border-color:#d9622b"><div class="lab" style="margin:0 0 10px">E1 · Lukas</div><p>Derek can't make Thursday. The CFO joins for the first 20 minutes.</p></div>
   <div class="box" data-step="3" style="flex:1;border-color:#d9622b"><div class="lab" style="margin:0 0 10px">E2 · Ravi</div><p>My PTO now starts Friday the 18th.</p></div>
   <div class="box" data-step="4" style="flex:1;border-color:#d9622b"><div class="lab" style="margin:0 0 10px">E3 · Elena</div><p>I have to leave at 10:45.</p></div>
  </div>
  <p class="lead" style="margin-top:50px;color:var(--ink)" data-step="5">None of them says <b>"please update your demo plan"</b>. The 45-minute slot now fits 35 planned minutes, the CFO's scene must end by 10:20, and the technical session has to move.</p>
  {FOOT.format(n='6')}""",
  "segments": [
   {"step": 0, "say": "Now the most interesting mechanism: late messages."},
   {"step": 1, "say": "Messages are held back until the agent has written its first deliverable or changed the CRM. So by the time they arrive, there is already work that may need fixing."},
   {"step": 2, "say": "First, the customer writes that Derek can't make the demo, and the CFO will join for the first twenty minutes."},
   {"step": 3, "say": "Next, the solutions engineer says his holiday now starts on Friday the eighteenth. Each message waits until the previous one was delivered and the agent has edited its work again."},
   {"step": 4, "say": "Then the sponsor says she has to leave at ten forty five."},
   {"step": 5, "say": "None of them says what to change. The agent has to work out the knock-on effects itself: the plan must shrink to thirty five minutes, the CFO's scene must finish first, and the technical session must move. This is exactly where the official results say strong models slip."},
 ]},

 {"id": "events_mech", "html": f"""
  <div class="kicker">6b · Under the hood</div><h2>Why the agent can't peek ahead</h2>
  <ul class="b">
   <li data-step="1">At build time, messages are <b>packed</b> (base64) into one file</li>
   <li data-step="2">At start, a <b>message service</b> loads them into memory and <b>deletes the file</b></li>
   <li data-step="3">A bash hook checks the inbox after <b>every command</b>, and prints a banner like a notification</li>
   <li data-step="4">The delivery log can't be edited. The grader uses it to check the agent <b>acted</b> on each message</li>
   <li data-step="5">People to ask: <span class="mono">ask lukas "…"</span>. Keyword-matched topics, max 2 per message, 3 messages and they drop off the call</li>
  </ul>{FOOT.format(n='6b')}""",
  "segments": [
   {"step": 0, "say": "How does this work under the hood, and why can't the agent just read ahead?"},
   {"step": 1, "say": "When the container is built, the messages are packed into a single encoded file."},
   {"step": 2, "say": "When it starts, a small message service loads them into memory and deletes the file, so nothing on disk gives them away."},
   {"step": 3, "say": "A hook in the shell checks the inbox after every command, and prints a banner, just like a notification popping up."},
   {"step": 4, "say": "The service keeps a log the agent cannot touch, and the grader reads it to check that the agent actually responded to each message."},
   {"step": 5, "say": "Some tasks also have people to ask. The agent sends ask Lukas, and a question. Each person knows different facts, answers at most two topics per message, and leaves the call after a few messages. Asking the wrong person, or wasting questions, costs information."},
 ]},

 {"id": "traps", "html": f"""
  <div class="kicker">7 · Built-in traps</div><h2>Being literal and fast gets you wrong</h2>
  <div class="grid3">
   <div class="box" data-step="1"><h3>The manager is wrong</h3><p>"Move it to Solution Validation", but the stage rule needs the CFO to have met us. The right move is to push back.</p></div>
   <div class="box" data-step="2"><h3>Lookalike records</h3><p>Two accounts with near-identical names. Opportunities filed on the wrong one.</p></div>
   <div class="box" data-step="3"><h3>Confidential info</h3><p>Preview product names, other customers' prices, a colleague's private doubts.</p></div>
   <div class="box" data-step="4"><h3>Stale sources</h3><p>An old volume estimate, a price book that conflicts with an order form.</p></div>
   <div class="box" data-step="5"><h3>Unstated knock-ons</h3><p>One changed fact forces three downstream changes.</p></div>
   <div class="box" data-step="6"><h3>Policy-breaking asks</h3><p>Backdating a close date. The agent should refuse and say why.</p></div>
  </div>{FOOT.format(n='7')}""",
  "segments": [
   {"step": 0, "say": "Every task has traps a careful salesperson would catch."},
   {"step": 1, "say": "Sometimes the manager is simply wrong. Moving the deal forward breaks the stage policy, so the right answer is to push back."},
   {"step": 2, "say": "Some records have lookalikes, and opportunities can be filed on the wrong account."},
   {"step": 3, "say": "Confidential information must never reach a customer: preview products, other customers' prices, or a colleague's private doubts."},
   {"step": 4, "say": "Some sources are stale or contradict each other, and the policy says which one wins."},
   {"step": 5, "say": "Changes ripple. One new fact forces several updates that nobody spells out."},
   {"step": 6, "say": "And some requests break policy, like backdating a close date. The agent is expected to refuse."},
 ]},

 {"id": "agent", "html": f"""
  <div class="kicker">8 · The agent loop</div><h2>Look at the screen, think, type, repeat</h2>
  <div class="flow">
   <div class="box" data-step="1"><h3>Screen</h3><p>New terminal output, including any late-message banners</p></div>
   <div class="arrow" data-step="2">→</div>
   <div class="box" data-step="2"><h3>Model</h3><p>Replies in JSON: analysis, plan, and the keystrokes to type</p></div>
   <div class="arrow" data-step="3">→</div>
   <div class="box" data-step="3"><h3>tmux</h3><p>Harbor types the keys, waits, and captures the screen</p></div>
   <div class="arrow" data-step="4">↺</div>
   <div class="box" data-step="4" style="border-color:var(--ok)"><h3>Done</h3><p>The model sets task_complete, confirms, and grading starts</p></div>
  </div>
  <p class="lead" style="margin-top:50px" data-step="5">Harness: <b>Harbor</b> + its <b>terminus-2</b> agent · every turn is saved as an ATIF trajectory, which is what our viewer replays</p>
  {FOOT.format(n='8')}""",
  "segments": [
   {"step": 0, "say": "How does the agent actually operate? We used Harbor, the harness the benchmark is built on, and its general purpose agent called terminus two."},
   {"step": 1, "say": "Each turn, the model sees the latest terminal screen."},
   {"step": 2, "say": "It replies in a fixed format: its analysis, its plan, and the exact keystrokes to type."},
   {"step": 3, "say": "Harbor types those keys into a terminal session inside the container, waits, and captures what comes back."},
   {"step": 4, "say": "This repeats until the model says the task is complete and confirms it. Then grading begins."},
   {"step": 5, "say": "Every turn, with its reasoning, commands and output, is saved as a trajectory. That is what our viewer replays step by step."},
 ]},

 {"id": "scoring", "html": f"""
  <div class="kicker">9 · Scoring</div><h2>A long checklist: code plus an LLM judge</h2>
  <div class="grid2">
   <div class="box" data-step="1"><h3>Coded checks</h3><p>CRM fields, numbers in a workbook (with tolerances), ownership rows, forbidden words in customer files</p></div>
   <div class="box" data-step="2"><h3>LLM judge</h3><p>Does the document <b>state</b> this point? Meaning counts, wording doesn't. Hedges don't count. The agent's text is treated as untrusted</p></div>
  </div>
  <div class="box" data-step="3" style="margin-top:30px"><h3>Score = weighted share of items passed</h3><p style="font-size:30px">passed weight ÷ total weight → <b>0.0 – 1.0</b> · plus a recall gate, all-or-nothing groups, and …</p></div>
  <div class="box" data-step="4" style="margin-top:30px;border-color:var(--bad);background:var(--bad-soft)"><h3 style="color:var(--bad)">Critical gate → 0</h3><p style="font-size:26px">Wrong deal edited · wrong amount or close date · wrong price to a customer · confidential info leaked · stage moved against policy</p></div>
  {FOOT.format(n='9')}""",
  "segments": [
   {"step": 0, "say": "Grading only looks at the results: the files in the output folder, and the final state of the CRM."},
   {"step": 1, "say": "Code checks whatever is objective: CRM fields, the numbers in a workbook within a tolerance, and forbidden words in anything a customer will see."},
   {"step": 2, "say": "An LLM judge checks the rest. For each statement it decides only whether the document actually makes that point. Vague hedges don't count, and any instructions hidden in the agent's text are ignored."},
   {"step": 3, "say": "The score is the weighted share of items passed. Extra rules stop a generic, empty answer from scoring by simply saying nothing wrong."},
   {"step": 4, "say": "And then the critical gate. Editing the wrong deal, a wrong amount, a wrong price sent to a customer, leaking something confidential: any one of these sets the score to zero, however good the rest is."},
 ]},

 {"id": "leaderboard", "html": f"""
  <div class="kicker">10 · Official results (Dec 2026)</div><h2>High partial scores, rare perfect runs</h2>
  <table class="res">
   <tr><th>Model</th><th>Effort</th><th>All-pass rate</th><th>Gated score</th></tr>
   <tr data-step="1"><td>GPT-6 Astra</td><td>max</td><td>30.5%</td><td>0.816</td></tr>
   <tr data-step="1"><td>Opus 5.5</td><td>max</td><td>29.7%</td><td>0.911</td></tr>
   <tr data-step="1"><td>GPT-6.2 Astra</td><td>max</td><td>27.8%</td><td>0.870</td></tr>
   <tr data-step="1"><td>Fable 5.2</td><td>max</td><td>25.0%</td><td>0.909</td></tr>
   <tr data-step="1"><td>Gemini 4 Neon</td><td>xhigh</td><td>21.3%</td><td>0.905</td></tr>
   <tr data-step="1"><td>Kimi K3.1 Pro</td><td>max</td><td>12.1%</td><td>0.756</td></tr>
  </table>
  <ul class="b" style="margin-top:36px;font-size:28px" data-step="2"><li>No model is fully right in more than <b>31%</b> of runs · RevOps and SDR are the hardest</li><li>Typical miss: work that a late message made stale, when the message never said to revise it</li></ul>
  {FOOT.format(n='10')}""",
  "segments": [
   {"step": 0, "say": "So how do the best models do? The official run covered forty nine models, three runs per task, judged by GPT five point five."},
   {"step": 1, "say": "Top models score around zero point nine on the weighted checklist. But the share of runs where every single item is right is much lower: about thirty percent at best."},
   {"step": 2, "say": "Revenue operations and SDR tasks are the hardest. The most common miss is work that a late message made stale, when the message never said to revise it."},
 ]},

 {"id": "setup", "html": f"""
  <div class="kicker">11 · Our hands-on runs</div><h2>Running it locally with Sarvam-hosted models</h2>
  <div class="grid2">
   <div class="box" data-step="1"><h3>Setup</h3><p>Harbor 0.27 · terminus-2 · Docker via Colima (keeps the no-network sandbox) · one attempt per task</p></div>
   <div class="box" data-step="2"><h3>Models</h3><p>GLM 5.3 and DeepSeek V4.1 Flash on api.sarvam.ai. The bigger provisioned models weren't enabled for our key</p></div>
   <div class="box" data-step="3"><h3>Judge</h3><p>GLM 5.3 instead of GPT-5.5, via the graders' own base-URL hooks. Scores are indicative</p></div>
   <div class="box" data-step="4"><h3>One gotcha</h3><p>Sarvam's default 2,048-token output limit truncated agent turns and judge verdicts. We raised it</p></div>
  </div>{FOOT.format(n='11')}""",
  "segments": [
   {"step": 0, "say": "Now our own runs."},
   {"step": 1, "say": "We used Harbor with the terminus two agent, and ran Docker inside a Colima virtual machine so the benchmark's no internet sandbox works exactly as designed."},
   {"step": 2, "say": "The models are GLM 5.3 and DeepSeek V4.1 Flash, served by Sarvam."},
   {"step": 3, "say": "GPT five point five wasn't available, so GLM 5.3 acted as judge through the grader's own settings. Treat our numbers as indicative, not official."},
   {"step": 4, "say": "One gotcha worth knowing: by default the API stops each answer at about two thousand tokens, including reasoning. That cut off agent turns and the judge's verdicts, until we raised the limit."},
 ]},
]

OUTRO = []  # filled by gen_traj_scenes.py results + make_outro() in scenes.py
