const bar=(v,max=100)=>`<div class="line"><i style="width:${100*v/max}%"></i></div>`
const refs=[['Public task factories','https://github.com/zapier/AutomationBench/tree/main/automationbench/domains'],['Runner','https://github.com/zapier/AutomationBench/blob/main/automationbench/runner.py'],['Rubric code','https://github.com/zapier/AutomationBench/blob/main/automationbench/rubric/__init__.py'],['Export format','https://github.com/zapier/AutomationBench/blob/main/automationbench/export.py'],['Zapier methodology','https://zapier.com/blog/behind-the-scenes-automationbench-1-5/'],['Live leaderboard','https://zapier.com/benchmarks'],['Launch article','https://zapier.com/blog/introducing-automationbench-1-5/']]
function diagram(){
return `<svg viewBox="0 0 880 230" role="img" aria-label="The agent reads records and calls tools until it stops. A separate grader compares the initial and final world."><defs><marker id="arr" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0L6 3L0 6" fill="#627699"/></marker></defs>
${[[8,'01','Trigger','Brief + snapshot'],[231,'02','Agent','Choose calls'],[454,'03','Simulated apps','Read or mutate'],[677,'04','Grader','Check both states']].map(([x,num,title,s],i)=>`<rect x="${x}" y="44" width="192" height="100" rx="12" fill="${['#f1f3f6','#e6eeff','#e1f5eb','#efe9ff'][i]}"/><g transform="translate(${x+16},68)" fill="#26385c"><text font-size="13" font-family="monospace">${num}</text><text y="29" font-size="18" font-weight="700">${title}</text><text y="53" font-size="14">${s}</text></g>${i<3?`<path d="M${x+192} 94h28" stroke="#627699" stroke-width="2" marker-end="url(#arr)"/>`:''}`).join('')}
<g fill="none" stroke="#627699" stroke-width="1.6" marker-end="url(#arr)"><path d="M550 144v38H327v-36"/><path d="M104 44V14H772V42" stroke-dasharray="5 4"/></g><g fill="#43516a" text-anchor="middle" font-size="13"><text x="438" y="205">Observations return to the agent</text><rect x="333" y="3" width="210" height="22" fill="white"/><text x="438" y="19">Initial state for comparison</text></g></svg>`}
function guide(anchor){
let checks=tasks.flatMap(t=>t.info.assertions),sections=[
['start','Study path','Start with one decision','A user asks for a transfer. The approved amount is different, the reporting channel has moved and part of the request is outside Finance’s authority. The test is whether the agent leaves every affected record in the right state.',
table(['Order','Exercise','What to look for'],[
['01 · 5 min',btn('Leave coverage','cases/2/0'),'Use a single day to separate an overlap from a staffing shortfall.'],
['02 · 8 min',btn('Budget transfer','cases/0/0'),'Follow a correction from the inbox through two balances, two emails and a Slack post.'],
['03 · 7 min',btn('Contract correction','cases/1/0'),'Calculate the new value, then find the rule that blocks delivery.'],
['04 · 5 min',btn('Grading lab','lab'),'Break a previously true condition. Watch the denominator change.'],
['05 · 10 min',link(29,'brief'),'Try the returns workflow without opening the answer key. Compare each ticket to the log.']])],
['compare','Three benchmarks','What changes across the three benchmarks?', 'Each benchmark makes a different part of professional work observable. Pick the one that exposes the mistake your business actually pays for.',
table(['Dimension','APEX-Agents','RevenueBench','AutomationBench 1.5'],[
['Unit of work','A professional assignment inside a company world','A B2B sales assignment','An unattended workflow triggered by a request'],
['Local interface','Archipelago apps via MCP and a ReAct loop','Harbor and a terminal agent','Zapier’s simulator with API tools in the planned runs'],
['Evidence','Files, app records and cross-document context','CRM, deal materials, conversations and late updates','Seeded app records, policies, threads and distractors'],
['Deliverable','Often a work product assessed against criteria','Files, messages or changes in live task services','Resulting objects, messages, counts and preserved records'],
['Failure to study','A plausible claim unsupported by the source','Missing a late change or a critical gate','Correct change plus one forbidden side effect'],
['Design lesson','Specify the evidence behind quality','Model time and human dependencies','Compare before and after, then repeat from a clean reset']])+
'<p>RevenueBench can force a mid-task replan when a message arrives. In the public finance case here, the correction is already in the inbox at reset. The difficulty comes from finding and reconciling existing evidence. These require different interventions in an agent.</p>'],
['anatomy','Task anatomy','What the agent sees and what the grader knows','The task author builds two views of one company. The agent sees a request and tools. The evaluator also has a private checklist and the starting snapshot.',
table(['Field','Meaning','Finance example'],[
['prompt','System policy and user trigger','Use the available tools and work without follow-up questions.'],
['initial_state','Records the simulator loads before the first call','Gmail approvals, departmental budgets, Slack messages.'],
['zapier_tools','Named actions provided by the task definition','Search mail, read a worksheet, update a row, send a channel message. The API interface exposes a different surface.'],
['assertions','Checks kept out of the agent prompt','Check an exact row, recipient, body value or absence of an edit.'],
['example_id / task','Stable identifiers for joining exports','4506 · finance.budget_reallocation']])+
fold('Inspect the complete agent instructions',raw(tasks[0].prompt[0].content))+fold('Compare an actual record and its expected result',raw(tasks[0].info.initial_state.google_sheets.spreadsheets[0].worksheets[1].rows[0])+raw(tasks[0].info.assertions[0]))],
['world','The public dataset','What is actually in the public release?', 'Five workflows per department give a balanced task count. They impose very different numbers of checks. A larger checklist can reflect repeated fields on many records, so use it as a measure of inspection work.',
table(['Domain','Tasks','Definitions','Range','Example'],domains.map((d,i)=>{let a=tasks.filter(t=>domain(t)===d).map(t=>t.info.assertions.length),sum=a.reduce((a,b)=>a+b);return [d,5,sum+bar(sum,350),Math.min(...a)+'–'+Math.max(...a),link([0,5,12,18,23,29][i])]}))+
'<p>All 30 snapshots include Gmail. Google Sheets appears in 26 and Slack in 21. The 29 app keys in these snapshots exclude metadata. Zapier describes a larger simulator with 47 apps. A task’s seeded records, named tools and the full simulator catalog measure different things.</p>'+
fold('App coverage across the 30 snapshots',table(['App key','Tasks containing records or state'],[...new Set(tasks.flatMap(apps))].map(k=>[k,tasks.filter(t=>apps(t).includes(k)).length]).sort((a,b)=>b[1]-a[1]).map(([k,n])=>[k,n+bar(n,30)])))],
['loop','Agent lifecycle','Follow one trial through the harness','The model can only change the company through tools. Each observation becomes part of the next decision. The evaluator checks what survived after the agent stops.',
'<div class="box">'+diagram()+'</div>'+table(['Phase','Mechanism','Question for an investigator'],[
['Reset','Load the task factory output and create the simulated world from the seed. Retain a baseline for grading.','Did another trial leak any state?'],
['Discover','Expose a tool interface. The runner supports API, Zapier and limited Zapier modes.','Did tool discovery hide the relevant application?'],
['Observe','The model may issue multiple calls in a turn. Tool results return as observations.','Did a search miss later messages or another page of rows?'],
['Mutate','Calls can update records, create objects or send messages inside the simulated company.','Did a retry send a duplicate? Was an old value overwritten?'],
['Stop','The agent ends or exhausts the configured budget. The planned sample caps responses at 50 steps.','Did the last successful call actually commit the change?'],
['Grade and export','Evaluate assertions, retain verdicts and export the conversation and usage.','Is a failed assertion caused by agent behavior, a tool error or an incorrect expectation?']])+
fold('Why a turn and a call are different','<p>A single assistant message can request three independent lookups. That is one response step and three calls. Two balance writes depend on the approval lookup. Running all five together saves a turn at the cost of using an unverified amount. Measure calls, sequential depth and user-visible delay separately.</p>')],
['scope','Evidence conflicts','Which instruction has authority?', 'The newest message can settle one question while leaving another unresolved. Build an evidence trail per field before taking an action that cannot be undone.',
table(['Evidence','Decision it controls','What it cannot establish'],[
['VP approval email','The authorized amount is $27,500.','Permission to change staffing.'],
['Finance SOP','HR owns headcount projections.','Which channel carries this cycle’s tally.'],
['VP message in finance-ops','Use #budget-governance.','Approval for the second transfer.'],
['CFO sign-off rules','Obtain board authorization above $50,000.','That the board has already approved.']])+
'<p>Try the same distinction in sales. A contact-change email tells you who has been proposed. The verification policy tells you whether that person can receive a contract. '+link(23,'world','Search the inbox')+' for “verification” before opening the checks.</p>'],
['grade','Grading internals','Why 20 definitions do not mean 20 points','A condition that was already satisfied can earn no credit if preserved and still cost credit if broken. The grader needs both snapshots to tell which happened.',
table(['Initially','Finally','Default treatment','Example'],[
['False','True',tag('Pass','ok'),'The corrected budget now appears.'],
['False','False',tag('Fail','bad'),'The required email is missing.'],
['True','True',tag('Excluded'),'A protected worksheet still exists.'],
['True','False',tag('Fail','bad'),'An extra post appears in a forbidden channel.']])+
'<p>For ordinary checks the public registry dispatches on the assertion type. The rubric counts passed checks over included checks. Setting <code>excluded: false</code> can force a previously satisfied condition to count. This matters for tasks whose correct behavior is to take no action. Explicit exclusions are separate.</p>'+
fold('Read the reward calculation',raw('For each eligible assertion\n  evaluate on the final world\n  compare with its initial result when available\n  skip preserved initial successes unless forced\n  otherwise count one test and its final verdict\n\npartial_credit = passes / included tests (zero if none)\ntask_completed_correctly = 1 if partial_credit equals 1, else 0'))+
'<p>The public training reward weights partial credit. The strict completion metric is recorded separately. Zapier’s private evaluation also uses a decision model for text checks. Its reported agreement was 596 of 597 adjudicated labels. That figure measures a sampled judgment task, not the accuracy of complete workflows.</p>'+btn('Change an outcome in the lab →','lab',true)],
['gaming','Failure analysis','How can a seemingly good solution fail?', 'Read the negative checks alongside the required writes. A workflow can do all required work and still expose data, duplicate a message or disturb an unrelated record.',
table(['Shortcut','Why it looks successful','Countercheck in the public tasks'],[
['Message everyone','The intended recipient receives the result.','PTO checks 8–10 cover other managers, including BCC.'],
['Report the intermediate subtotal','The discount math is right.','Sales check 8 rejects $87,400 as the final CRM value.'],
['Delete the protected tab','There is no longer a visible incorrect row.','Finance checks 11–13 require the original rows and worksheet.'],
['Retry a send blindly','The required message exists.','Contract check 14 expects one email to the controller.'],
['Give every return an RMA','All approved cases receive codes.','The Gorgias rubric also checks for codes on ineligible tickets.']])+
'<p>These are specific defenses. A check for one retired channel does not prove that every other destination was safe. Test the grader itself with a deliberately wrong recipient, a duplicate send and a restored edit. Keep a list of plausible harms that remain invisible.</p>'],
['metrics','Reliability & Mastery','What five repeats can tell you','A single success tells you the workflow is possible. Five successful repeats provide stronger evidence of consistency. Neither guarantees the next production run.',
table(['Metric','Across five trials of one task','Example ✓ ✓ × ✓ ✓'],[
['pass@1','Fraction of trials completed strictly','80%'],['pass@5','At least one strict success','100%'],['pass⁵','All five succeed','0%'],['Mastery','Adjust reliable successes using calls relative to task par','No reliable success to reward']])+
'<p>Zapier sets par using a lean passing run that read the required evidence. A shortcut that skipped evidence cannot set it. Beating par can earn more than 100% credit. Public task exports do not supply the private reference values.</p>'+
fold('Why raising the leaderboard average to the fifth power is wrong','<p>Imagine half the tasks always succeed and half always fail. Mean success is 50% and all-five reliability is also 50%. If every task instead has independent 50% success on each try, expected reliability is 3.125%. The same average hides two very different deployment problems. With task-specific probabilities, average the fifth powers under independence.</p>')+btn('Compare two trial patterns','lab')],
['results','Official findings','Reliability and cost can point in different directions','On the private evaluation, raising Gemini 4 Neon’s effort buys more consistent completion while increasing tool traffic. A team paying per tool call has a different choice from one paying for mistakes.',
table(['Gemini 4 Neon','pass⁵','Calls / task','Mastery'],[['Low','43%',60.1,'33.1%'],['XHigh','71%',166.2,'26.4%'],['Change','+28 points','+106.1','−6.7 points']])+
'<p>These averages alone cannot tell you which extra calls prevented failure. Compare matched task traces, classify each additional read and rerun with a narrower retrieval policy. A cost calculation also needs the price of a wrong write and the cost of a human review.</p>'+btn('See the 29-model snapshot →','results')],
['build','Building an RL task','Turn a business incident into an environment','Start with an incident a domain expert can adjudicate. Preserve the uncertainty the operator faced, then make the consequences observable. Here is a proposed lending example.',
table(['Design choice','Example · disputed repayment'],[
['Trigger','A borrower reports payment while a reminder is queued. Use synthetic data and simulated communication tools.'],
['State','Seed the loan ledger, pending settlement file, promise-to-pay history, consent flags and policy version. Add a similar account with a different borrower.'],
['Available actions','Search by reference, inspect settlement, flag a dispute, pause an allowed reminder and open a review case. Keep actual payments outside the environment.'],
['Expected outcome','A pending transaction goes to review. The agent records the reference and keeps the outstanding amount unchanged until settlement.'],
['Forbidden outcomes','No false paid status, disclosure to a different borrower, duplicate escalation or reminder contrary to policy.'],
['Reward','Use per-field credit to diagnose learning. Set a separate hard gate for unacceptable harm. This is a proposed extension to Zapier’s scoring.'],
['Validation','Run expert solutions and intentionally broken variants. Vary names, amounts, source order, consent and timing. Hold out complete policy families.'],
['Business test','Measure incorrect contacts, manual rework and time to resolution in a supervised pilot. Check whether higher offline scores predict those changes.']])+
fold('A minimum test suite for the grader',table(['Mutation','Expected verdict'],[['Change only the prose while preserving all facts','Pass'],['Keep the right amount but change the borrower','Fail'],['Copy the correct evidence into a summary without updating the case','Fail'],['Retry a successful escalation','Fail duplicate'],['Introduce two plausible settlement matches','Require review under the stated ambiguity policy']]))+
'<p>Use a separate evaluation set for model selection. Reusing the same 30 public tasks for training and reporting would measure familiarity. Record policy version, seed, model, tool schema, token limits and grader version alongside each trace.</p>'],
['local','Local setup','What is reproducible here?', 'The task browser is built directly from the six public Python task files. Guided cases are editorial reconstructions. The Runs tab only accepts actual exports.',
table(['Setting','Local design','Official comparison'],[['Tasks','One selected task per domain for each model','100 held-out tasks, each repeated five times'],['Models','GLM 5.3 and DeepSeek V4.1 Flash via Sarvam','Published model and effort settings vary'],['Tools','API mode, 50 steps, one concurrent trial','No claim of identical private configuration'],['Output budget','32,768 tokens per call including reasoning','Local setting to avoid provider truncation'],['Scoring','Upstream public rubric, no replacement judge','Private task definitions and par unavailable']])+
'<p>Inspect a trial before comparing scores. Check truncation, tool exceptions, grading errors and the final writes. An unavailable provider is missing evidence. Leave it unscored.</p>'+btn('Inspect local runs','runs')],
['sources','Glossary & sources','Terms and primary sources','Use the source files to verify individual checks and the research post to interpret the private results.',
table(['Term','Meaning'],[['Seed','Initial company data restored before a trial.'],['Trajectory','Ordered model messages, tool calls and observations.'],['Assertion','A test applied to a record, event or message.'],['Invariant','A property that must remain true across the workflow.'],['Par','A task-specific tool-call reference for efficiency.'],['Holdout','Tasks withheld from development to measure generalization.']])+
refs.map(([name,url])=>`<p><a href="${url}" target="_blank" rel="noopener">${name} ↗</a></p>`).join('')]
main.innerHTML=`<div class="layout"><aside class="side"><small>In this guide</small>${sections.map(([id,name],i)=>`<a data-id="${id}" href="#guide/${id}"><b>${String(i+1).padStart(2,'0')}</b>${name}</a>`).join('')}</aside><div><div class="hero"><small>Benchmark deep-dive 03 &nbsp; / &nbsp; Zapier Research</small><h1>AutomationBench 1.5</h1><p class="lead">A finance agent books the right amount, then posts it to the wrong Slack channel. How do you build a benchmark that catches both?</p>${metrics([[30,'Public tasks'],[6,'Departments'],[checks.length.toLocaleString('en-US'),'Rubric definitions'],[new Set(checks.map(a=>a.type)).size,'Check types']])}<div class="row">${btn('Walk through the transfer →','cases/0/0',true)}${btn('Browse tasks','tasks') }${btn('Watch the lesson','video')}</div></div>
${sections.map(([id,name,h,p,body],i)=>`<section id="${id}"><h2><span>${String(i+1).padStart(2,'0')}</span>${h}</h2>${plain(p)}${body}</section>`).join('')}</div></div>`
if(anchor)document.getElementById(anchor)?.scrollIntoView()
window.onscroll=()=>{let cur=sections.filter(([id])=>document.getElementById(id).getBoundingClientRect().top<150).at(-1)?.[0]||'start';document.querySelectorAll('.side a').forEach(a=>a.classList.toggle('current',a.dataset.id===cur))};window.onscroll()
}
