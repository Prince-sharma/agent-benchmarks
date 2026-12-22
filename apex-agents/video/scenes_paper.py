"""Paper-explainer scenes (slides). Numbers from arXiv 2601.14242v3 — see notes/paper_summary.md."""

FOOT = '<div class="foot"><span>APEX-Agents · Mercor · arXiv 2601.14242</span><span>{n}</span></div>'

PAPER = [
 {"id": "title", "html": f"""
  <div style="margin-top:150px"><div class="kicker">Paper deep-dive</div>
  <h1>APEX-Agents</h1>
  <p class="lead" style="font-size:44px;color:var(--ink);font-weight:600">Can AI agents do the real, multi-hour work of bankers, consultants and lawyers?</p>
  <p class="lead" style="margin-top:40px" data-step="1">The AI Productivity Index for Agents · Mercor, 2026<br>+ hands-on: running it locally with Sarvam-hosted models</p></div>
  {FOOT.format(n='')}""",
  "segments": [
   {"step": 0, "say": "APEX Agents asks a simple question. Can today's AI agents actually do the long, messy, multi-hour work that investment bankers, management consultants and corporate lawyers do every day?"},
   {"step": 1, "say": "In this video we unpack the paper from Mercor, and then we run the benchmark ourselves, using models hosted on Sarvam's API, and step through what the agent actually does."},
 ]},

 {"id": "gap", "html": f"""
  <div class="kicker">1 · Motivation</div><h2>The sim-to-real gap</h2>
  <div class="grid3">
   <div class="box" data-step="1"><h3>Toy tasks</h3><p>Most agent benchmarks use short, contrived tasks in narrow sandboxes: one app, a few files, an obvious answer.</p></div>
   <div class="box" data-step="2"><h3>Real work</h3><p>Professionals juggle hundreds of files, email, chat, spreadsheets and PDFs, and spend hours stitching evidence together.</p></div>
   <div class="box" data-step="3" style="border-color:var(--accent)"><h3>APEX-Agents</h3><p>Build realistic project <b>worlds</b> with real experts, then ask agents to do the tasks those experts would do.</p></div>
  </div>{FOOT.format(n='1')}""",
  "segments": [
   {"step": 0, "say": "The motivation is what the authors call the sim to real gap."},
   {"step": 1, "say": "Most agent benchmarks test short, fairly contrived tasks, in a narrow sandbox with one app and an obvious answer."},
   {"step": 2, "say": "Real professional work looks different. You are buried in hundreds of files, emails, chats, spreadsheets and PDFs, and the job is to stitch evidence together over hours."},
   {"step": 3, "say": "So APEX Agents builds realistic project worlds with real domain experts, and then asks agents to do exactly the tasks those experts would do inside them."},
 ]},

 {"id": "world", "html": f"""
  <div class="kicker">2 · What is a world?</div><h2>A world = a simulated client engagement</h2>
  <div class="row" style="gap:50px">
   <div style="flex:1.1">
    <ul class="b">
     <li data-step="1">Experts role-play a team (partner, associate, analyst) for <b>5–10 days</b></li>
     <li data-step="2">They produce real deliverables: models, memos, decks, email threads</li>
     <li data-step="3">≈ <b>166 files</b> per world, plus mail, calendar and chat history</li>
     <li data-step="4">22 fully fictional worlds, 9 real companies in fictional scenarios, 2 mixed</li>
    </ul></div>
   <div class="box" style="flex:.9" data-step="5"><h3>9 apps · 63 tools (via MCP)</h3>
    <div style="margin-top:14px"><span class="chip">Filesystem</span><span class="chip">Spreadsheets</span><span class="chip">Documents</span><span class="chip">Presentations</span><span class="chip">PDFs</span><span class="chip">Mail</span><span class="chip">Calendar</span><span class="chip">Chat</span><span class="chip">Code execution</span></div>
    <p style="margin-top:16px">No web search: everything needed is inside the world.</p></div>
  </div>{FOOT.format(n='2')}""",
  "segments": [
   {"step": 0, "say": "The core idea is the world. A world is a simulated client engagement."},
   {"step": 1, "say": "Experts role play a real team, a partner, an associate, an analyst, and work on a project scenario for five to ten days."},
   {"step": 2, "say": "Along the way they create real deliverables: financial models, legal memos, slide decks, and the email threads around them."},
   {"step": 3, "say": "The result is around a hundred and sixty six files per world, plus mailboxes, calendars and chat history."},
   {"step": 4, "say": "Most worlds are fully fictional. Nine use real companies placed in fictional scenarios."},
   {"step": 5, "say": "The agent reaches all of this through nine apps exposing sixty three tools over MCP. Files, spreadsheets, documents, slides, PDFs, mail, calendar, chat and a code sandbox. Web search is switched off, so everything needed is inside the world."},
 ]},

 {"id": "scale", "html": f"""
  <div class="kicker">3 · The benchmark</div><h2>480 tasks · 33 worlds · 3 professions</h2>
  <div class="grid4">
   <div class="box"><div class="big">480</div><div class="lab">tasks</div></div>
   <div class="box"><div class="big">33</div><div class="lab">worlds</div></div>
   <div class="box" data-step="1"><div class="big">1.8h</div><div class="lab">expert time / task</div></div>
   <div class="box" data-step="1"><div class="big">256</div><div class="lab">experts · 12.9 yrs avg</div></div>
  </div>
  <div class="grid3" style="margin-top:34px" data-step="2">
   <div class="box"><h3>Investment Banking</h3><p>10 worlds · 160 tasks<br>DCFs, LBOs, sensitivity tables, valuation</p></div>
   <div class="box"><h3>Management Consulting</h3><p>11 worlds · 160 tasks<br>Benchmarking, market sizing, survey analysis</p></div>
   <div class="box"><h3>Corporate Law</h3><p>12 worlds · 160 tasks<br>Contract review, legal research, due diligence</p></div>
  </div>{FOOT.format(n='3')}""",
  "segments": [
   {"step": 0, "say": "In total there are four hundred and eighty tasks spread across thirty three worlds."},
   {"step": 1, "say": "Each task would take a professional about one point eight hours. They were written by two hundred and fifty six experts, with almost thirteen years of experience on average, from firms like McKinsey, BCG, Morgan Stanley and large corporate law departments."},
   {"step": 2, "say": "The tasks are split evenly across investment banking, management consulting and corporate law. Think DCF and LBO models, market sizing and benchmarking, contract review and legal research."},
 ]},

 {"id": "task", "html": f"""
  <div class="kicker">4 · Anatomy of a task</div><h2>Prompt → output → rubric</h2>
  <div class="box" style="margin-bottom:28px"><div class="lab" style="margin:0 0 10px">Prompt (task #16, Investment Banking)</div>
   <div style="font-size:34px;line-height:1.4">"Reply back to me with the P/E ratio for KVUE, rounded to two decimal points. Use the implied share price in the DCF model and diluted EPS from the annual financials dated 12/23/2025."</div></div>
  <div class="grid3">
   <div class="box" data-step="1"><h3>Output type</h3><p>422 tasks: answer in chat.<br>58 tasks: create or edit a spreadsheet, doc or deck.</p></div>
   <div class="box" data-step="2"><h3>Rubric</h3><p>1–10 binary criteria (mean 4.1). <b>Every</b> criterion must pass for the task to pass.</p></div>
   <div class="box" data-step="3"><h3>Gold answer</h3><p>An expert-written reference output, itself graded against the rubric.</p></div>
  </div>{FOOT.format(n='4')}""",
  "segments": [
   {"step": 0, "say": "Here is what a task looks like. This one, which is also the example the paper uses, asks for the price to earnings ratio of Kenvue, using the implied share price from a DCF model in the world, and the diluted EPS from a specific set of annual financials."},
   {"step": 1, "say": "Most tasks, four hundred and twenty two of them, want an answer in chat. The other fifty eight require the agent to create or edit a real spreadsheet, document or presentation."},
   {"step": 2, "say": "Each task has a rubric of one to ten true or false criteria. And this is strict: the task only counts as passed if every single criterion is met."},
   {"step": 3, "say": "Every task also ships with a gold answer written by an expert, so you can see what a correct response looks like."},
 ]},

 {"id": "harness", "html": f"""
  <div class="kicker">5 · How it runs</div><h2>Archipelago: environment → agent → grader</h2>
  <div class="flow">
   <div class="box" data-step="1"><h3>Environment</h3><p>Docker sandbox loaded with the world snapshot. One MCP gateway fronts all the apps.</p></div>
   <div class="arrow" data-step="2">→</div>
   <div class="box" data-step="2"><h3>ReAct "toolbelt" agent</h3><p>Starts with only meta-tools. Must <span class="mono">list</span> and <span class="mono">add</span> the tools it needs, keep a todo list, then call <span class="mono">final_answer</span>.</p></div>
   <div class="arrow" data-step="3">→</div>
   <div class="box" data-step="3"><h3>Grader</h3><p>Diffs the before/after snapshot. An LLM judge checks each rubric criterion against the output.</p></div>
  </div>
  <ul class="b" style="margin-top:40px;font-size:28px" data-step="4">
   <li>Up to 250 steps · context summarised at 70% of the window · agent can't ask clarifying questions</li>
  </ul>{FOOT.format(n='5')}""",
  "segments": [
   {"step": 0, "say": "Mercor open sourced the harness, called Archipelago. It has three parts."},
   {"step": 1, "say": "First, an environment: a Docker sandbox loaded with the world's files and app data, with a single MCP gateway in front of all the apps."},
   {"step": 2, "say": "Second, the agent. It is a ReAct loop with a twist, a toolbelt. The agent starts with only meta tools. It has to list the available tools, add the ones it needs, keep a todo list, and finally call final answer."},
   {"step": 3, "say": "Third, the grader. It compares the world before and after the run, and an LLM judge checks every rubric criterion against the agent's output."},
   {"step": 4, "say": "Agents get up to two hundred and fifty steps, the context is summarised when it fills up, and they cannot ask the user for clarification."},
 ]},

 {"id": "judge", "html": f"""
  <div class="kicker">6 · Grading</div><h2>Can we trust an LLM judge?</h2>
  <div class="row">
   <div style="flex:1"><ul class="b">
    <li data-step="0">Judge: Gemini 3 Flash, one call <b>per criterion</b></li>
    <li data-step="1">Sees the prompt, the output and a change log, <b>not</b> the trajectory</li>
    <li data-step="2">Validated on 747 human-labelled criterion checks</li></ul></div>
   <div class="grid3" style="flex:1.1" data-step="2">
    <div class="box"><div class="big" style="font-size:72px">98.5%</div><div class="lab">accuracy</div></div>
    <div class="box"><div class="big" style="font-size:72px">96.7%</div><div class="lab">precision</div></div>
    <div class="box"><div class="big" style="font-size:72px">98.1%</div><div class="lab">recall</div></div>
   </div></div>
  <div class="row" style="margin-top:46px;font-size:30px" data-step="3">
   <div class="box" style="flex:1"><b>Pass@1</b><p>all criteria met, averaged over 8 runs</p></div>
   <div class="box" style="flex:1"><b>Pass@8</b><p>passes in at least one of 8 runs</p></div>
   <div class="box" style="flex:1"><b>Pass^8</b><p>passes in all 8 runs (consistency)</p></div>
   <div class="box" style="flex:1"><b>Mean score</b><p>partial credit: % of criteria met</p></div>
  </div>{FOOT.format(n='6')}""",
  "segments": [
   {"step": 0, "say": "Grading uses Gemini 3 Flash as a judge, called once for each rubric criterion."},
   {"step": 1, "say": "The judge sees the prompt, the final output, and a log of file changes. It never sees the trajectory, which limits the risk of it rewarding a familiar reasoning style."},
   {"step": 2, "say": "The authors checked it against seven hundred and forty seven human labels. It agreed ninety eight and a half percent of the time, with very few false passes."},
   {"step": 3, "say": "They report four metrics. Pass at one, the headline number. Pass at eight, did any of eight attempts succeed. Pass hat eight, did all eight succeed, which measures consistency. And mean score, which gives partial credit."},
 ]},

 {"id": "results", "html": f"""
  <div class="kicker">7 · Results</div><h2>Best agent passes fewer than 1 in 4 tasks</h2>
  <table class="res">
   <tr><th>Model</th><th>Pass@1</th><th style="width:420px"></th><th>Pass@8</th><th>Pass^8</th><th>Mean</th></tr>
   <tr><td><b>Gemini 3 Flash</b></td><td><b>24.0</b></td><td><div class="bar" style="width:400px"></div></td><td>36.7</td><td>13.4</td><td>39.5</td></tr>
   <tr><td><b>GPT-5.2</b></td><td><b>23.0</b></td><td><div class="bar" style="width:383px"></div></td><td>40.0</td><td>11.0</td><td>38.7</td></tr>
   <tr><td>Claude Opus 4.5</td><td>18.4</td><td><div class="bar" style="width:307px;opacity:.75"></div></td><td>34.0</td><td>8.8</td><td>34.8</td></tr>
   <tr><td>Gemini 3 Pro</td><td>18.4</td><td><div class="bar" style="width:307px;opacity:.75"></div></td><td>37.3</td><td>6.5</td><td>34.1</td></tr>
   <tr><td>GPT-5</td><td>18.3</td><td><div class="bar" style="width:305px;opacity:.75"></div></td><td>31.0</td><td>7.7</td><td>32.9</td></tr>
   <tr><td>Grok 4</td><td>15.2</td><td><div class="bar" style="width:253px;opacity:.6"></div></td><td>32.9</td><td>4.7</td><td>30.3</td></tr>
   <tr data-step="1"><td>GPT-OSS-120B <span class="chip" style="font-size:16px;margin:0">open</span></td><td>4.7</td><td><div class="bar" style="width:78px;background:var(--bad)"></div></td><td>11.5</td><td>1.2</td><td>14.5</td></tr>
   <tr data-step="1"><td>Kimi K2 Thinking <span class="chip" style="font-size:16px;margin:0">open</span></td><td>4.0</td><td><div class="bar" style="width:67px;background:var(--bad)"></div></td><td>14.4</td><td>0.3</td><td>11.5</td></tr>
  </table>{FOOT.format(n='7')}""",
  "segments": [
   {"step": 0, "say": "So how do frontier agents do? Not great. The best, Gemini 3 Flash, passes twenty four percent of tasks on the first try, with GPT 5.2 statistically tied at twenty three. Claude Opus 4.5, Gemini 3 Pro and GPT 5 cluster around eighteen percent."},
   {"step": 1, "say": "The open weight models tested, GPT OSS one twenty B and Kimi K2 Thinking, are far behind at around four to five percent."},
   {"step": 1, "say": "Look at the gap between pass at eight and pass hat eight. Top agents can often solve a task in one of eight tries, but they rarely solve it reliably. Gemini 3 Flash is consistent on just thirteen percent of tasks."},
 ]},

 {"id": "findings", "html": f"""
  <div class="kicker">8 · What goes wrong</div><h2>Key findings</h2>
  <div class="grid3">
   <div class="box" data-step="0"><h3>Zero is common</h3><p>Every agent scores zero on ≥ 40% of runs. Mean score (≈ 35–40%) shows lots of partially-right work.</p></div>
   <div class="box" data-step="1"><h3>Efficient search wins</h3><p>On the same task, passing runs take ~6 fewer steps and ~6 fewer tool calls. Wandering hurts.</p></div>
   <div class="box" data-step="2"><h3>Doom loops</h3><p>Kimi K2 averages 92 steps and times out on 29.8% of runs. Gemini 3 Flash burns ~5M tokens per run.</p></div>
   <div class="box" data-step="3"><h3>Files are harder</h3><p>Tasks that require producing a spreadsheet, doc or deck score 5–7 points lower.</p></div>
   <div class="box" data-step="4"><h3>Unrequested deletions</h3><p>36 runs (0.12%) deleted files nobody asked to delete, 21 of them by GPT-5.2.</p></div>
   <div class="box" data-step="5"><h3>Steps per run</h3><p>Claude 19 · Gemini Pro 24 · GPT-5.2 35 · Gemini Flash 54 · Kimi 92</p></div>
  </div>{FOOT.format(n='8')}""",
  "segments": [
   {"step": 0, "say": "A few findings stand out. First, zero is common. Every agent gets a score of zero on at least forty percent of runs, though the mean score shows they often get part of the way there."},
   {"step": 1, "say": "Second, efficient exploration wins. Comparing passing and failing runs of the same agent on the same task, the passing runs take about six fewer steps and six fewer tool calls."},
   {"step": 2, "say": "Third, doom loops. Kimi K2 averages ninety two steps and times out on almost thirty percent of runs. And Gemini 3 Flash, the top scorer, uses around five million tokens per run."},
   {"step": 3, "say": "Producing files is harder than answering in chat, by five to seven points."},
   {"step": 4, "say": "And safety matters: in thirty six runs, agents deleted files nobody asked them to delete."},
   {"step": 5, "say": "Agents also behave very differently. Claude takes about nineteen steps per run, while Gemini 3 Flash takes fifty four."},
 ]},

 {"id": "handson", "html": f"""
  <div class="kicker">9 · Hands-on</div><h2>Running it ourselves</h2>
  <div class="flow">
   <div class="box" data-step="0"><h3>Dataset</h3><p>480 tasks + world snapshots from Hugging Face <span class="mono" style="font-size:20px">mercor/apex-agents</span></p></div>
   <div class="arrow" data-step="1">→</div>
   <div class="box" data-step="1"><h3>Archipelago, locally</h3><p>Environment container on Docker, same toolbelt agent and system prompt as the paper</p></div>
   <div class="arrow" data-step="2">→</div>
   <div class="box" data-step="2"><h3>Sarvam API models</h3><p>GLM 5.3 · Sarvam-105B · DeepSeek V4.1 Flash, via the OpenAI-compatible endpoint. Judge: GLM 5.3</p></div>
  </div>
  <p class="lead" style="margin-top:50px" data-step="3">Every model turn, reasoning trace, tool call and tool result is saved and replayed in a trajectory explorer.</p>
  {FOOT.format(n='9')}""",
  "segments": [
   {"step": 0, "say": "Now let's get our hands dirty. We pulled the tasks and world snapshots from Hugging Face."},
   {"step": 1, "say": "We run Archipelago locally on Docker, with the same toolbelt agent and system prompt the paper uses."},
   {"step": 2, "say": "Instead of Gemini or GPT, the agents are models served through Sarvam's OpenAI compatible API: GLM 5.3, Sarvam 105 B, and DeepSeek V4.1 Flash. GLM 5.3 also acts as the judge."},
   {"step": 3, "say": "Every model turn, its reasoning, each tool call and each tool result is saved, and we can replay it step by step in a trajectory explorer. Let's look at some runs."},
 ]},
]

OUTRO = [
 {"id": "outro", "html": f"""
  <div class="kicker">10 · Takeaways</div><h2>What our three runs show</h2>
  <div class="grid3">
   <div class="box" data-step="0"><span class="pill pass">PASS</span><h3 style="margin-top:14px">GLM 5.3 · Law</h3><p>Mapped the files, read the final contract and cross-checked the draft. It avoided the 180-day trap in 11 steps.</p></div>
   <div class="box" data-step="1"><span class="pill fail">FAIL</span><h3 style="margin-top:14px">Sarvam-105B · IB</h3><p>Never opened the world. It chased public data through EDGAR and code, and hit the step limit.</p></div>
   <div class="box" data-step="2"><span class="pill fail">FAIL</span><h3 style="margin-top:14px">DeepSeek V4.1 Flash · IB</h3><p>Computed the right number, then led with the wrong interpretation. Its hedge left the judge split.</p></div>
  </div>
  <ul class="b" style="margin-top:44px;font-size:30px" data-step="3">
   <li>Grounding in the world's own files matters as much as raw reasoning</li>
   <li>Committing to the right interpretation is part of the job</li>
   <li>Explore every task in the local trajectory explorer: <span class="mono">apex-agents/viewer</span></li>
  </ul>{FOOT.format(n='10')}""",
  "segments": [
   {"step": 0, "say": "So what do our three runs tell us? GLM 5.3 behaved like a careful associate. It mapped the files, read the final contract, cross checked the draft, and avoided the one hundred eighty day trap."},
   {"step": 1, "say": "Sarvam 105 B worked hard but in the wrong place. It never opened the client's own files, and ran out of steps chasing public data."},
   {"step": 2, "say": "And DeepSeek found the right number, but led with the wrong interpretation. Under all or nothing rubrics, a hedge is a coin flip at best."},
   {"step": 3, "say": "These are exactly the failure modes the paper highlights: grounding in the world's own files, efficient exploration, and committing to the right answer. You can explore every world, task and trajectory yourself in the local trajectory explorer. Thanks for watching."},
 ]},
]
