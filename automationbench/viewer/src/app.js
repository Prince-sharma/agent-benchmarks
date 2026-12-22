const CAT = {search:'Search for an endpoint',read:'Read business data',write:'Change a record',email:'Send an email',slack:'Post to Slack',util:'Encode text / check the clock',done:'Final answer'};
const DOM = {sales:'Sales',marketing:'Marketing',operations:'Operations',support:'Support',finance:'Finance',hr:'HR'};
const APPN = {gmail:'Gmail',google_sheets:'Google Sheets',google_drive:'Google Drive',google_calendar:'Google Calendar',slack:'Slack',salesforce:'Salesforce',hubspot:'HubSpot',helpscout:'Help Scout',reamaze:'Re:amaze',quickbooks:'QuickBooks',docusign:'DocuSign',chatgpt:'ChatGPT',linkedin:'LinkedIn'};
const appn = a => APPN[a] || a.charAt(0).toUpperCase()+a.slice(1);
const MODELNAME = m => ({'glm5.3':'GLM 5.3','deepseekv4.1-flash-1017':'DeepSeek V4.1 Flash (1017)','deepseekv4.1-flash-1214':'DeepSeek V4.1 Flash (1214)','sarvam-105b':'Sarvam 105B (default, low effort)','sarvam-105b-high':'Sarvam 105B (high effort requested)','glm5.3-flash':'GLM 5.3 Flash'}[m]||m);
let D = null; const cache = {};
const $ = (s, el=document) => el.querySelector(s);
const esc = s => (s==null?'':String(s)).replace(/[&<>"]/g, c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const md = s => { try { return marked.parse(esc(s||'').replace(/&gt;/g,'>')); } catch(e){ return '<pre>'+esc(s)+'</pre>'; } };
const pc = (x,d=0) => x==null ? '–' : (x*100).toFixed(d)+'%';
const pill = (x,v) => `<span class="pill ${v?'fail':x>=0.999?'pass':x>0?'unk':'fail'}">${pc(x)}</span>`;
const fmtS = s => s==null?'–': s>=60? `${Math.floor(s/60)}m ${Math.round(s%60)}s` : `${Math.round(s)}s`;
const fmtK = n => n==null?'–': n>=1e6? (n/1e6).toFixed(2)+'M' : n>=1000? (n/1000).toFixed(n>=100000?0:1)+'k' : Math.round(n);
const rs = x => x==null?'–':'₹'+(x>=10?x.toFixed(1):x.toFixed(2));
const params = new URLSearchParams(location.search);
if (params.get('focus')) document.body.classList.add('focus');
const load = async p => cache[p] || (cache[p] = await (await fetch(`data/${p}.json`)).json());
const J = o => JSON.stringify(o,null,1);
const cap = s => s.charAt(0).toUpperCase()+s.slice(1);
const tname = id => cap(id.split('.')[1].replace(/_/g,' '));
const runsOf = tid => D.runs.filter(r=>r.task_id===tid);
const order = () => D.models.map(m=>m.model);
const dot = d => `<span style="color:var(--d-${d})">●</span>`;

async function init(){
  D = await (await fetch('data/index.json')).json(); D.tasks.forEach(t=>t.title=tname(t.id));
  $('#hdrstat').textContent = `${D.tasks.length} tasks · ${D.runs.length} local runs`;
  addEventListener('hashchange', route); route();
}
function route(){
  const h = location.hash.replace(/^#\/?/, ''); const [page,a,b,c] = h.split('/');
  const cur = {t:'tasks',r:'runs',cmp:'runs'}[page] ?? (page||'').split('#')[0];
  document.querySelectorAll('#nav a').forEach(x=>x.classList.toggle('sel', x.dataset.r===cur));
  document.onkeydown = null;
  if (page==='tasks') return viewTasks();
  if (page==='t') return viewTask(a,b);
  if (page==='runs') return viewRuns();
  if (page==='r') return viewRun(a,b,c);
  if (page==='cmp') return viewCompare(a);
  if (page==='video') return viewVideo();
  return viewExplainer(h.split('#')[1]);
}

/* ------------------------------------------------------------ tables shared by pages */
function modelTable(){
  return `<div class="tbl"><table><tr><th>Model</th><th class="num">AA-style score</th><th class="num">Objectives done</th><th class="num">Violations / task</th><th class="num">Fully correct</th><th class="num">Turns</th><th class="num">Tool calls</th><th class="num">API errors</th><th class="num">Model time</th><th class="num">Cost / task</th></tr>`+
   D.models.map(m=>`<tr><td><b>${MODELNAME(m.model)}</b><div class="small muted">${m.n} runs${m.reps>1?` (${m.reps} per task)`:''}</div></td><td class="num"><b>${pc(m.aa,1)}</b></td><td class="num">${pc(m.objectives,1)}</td><td class="num">${m.violations.toFixed(2)}</td><td class="num">${pc(m.strict)}</td><td class="num">${m.turns.toFixed(1)}</td><td class="num">${m.calls.toFixed(1)}</td><td class="num">${m.errs.toFixed(1)}</td><td class="num">${fmtS(m.secs)}</td><td class="num">${rs(m.inr)}</td></tr>`).join('')+'</table></div>';
}
const heatBg = x => `color-mix(in oklab, var(--ok) ${Math.round(8+x*47)}%, #fff)`;
function heat(){
  const ms = order();
  return `<div class="tbl heat"><table><tr><th>Task</th>${ms.map(m=>`<th style="text-align:center">${MODELNAME(m)}</th>`).join('')}<th></th></tr>`+
   Object.keys(DOM).map(d=>D.tasks.filter(t=>t.domain===d).map(t=>`<tr><td>${dot(d)} <a href="#/t/${t.id}">${esc(t.title)}</a></td>`+
     ms.map(m=>{const r=runsOf(t.id).filter(x=>x.model===m); if(!r.length) return '<td></td>'; 
       return `<td>${r.map(x=>`<a class="cell ${x.violations?'viol':''}" style="background:${x.violations?'var(--bad-soft)':heatBg(x.aa)}" href="#/r/${x.id}" title="objectives ${x.obj_passed}/${x.obj_total}, guardrails broken ${x.violations}">${x.violations?`0 <span style="font-weight:500;color:var(--bad)">(${pc(x.objectives)}, ${x.violations} broken)</span>`:pc(x.aa)}</a>`).join('')}</td>`}).join('')+
     `<td><a class="small" href="#/cmp/${t.id}">compare</a></td></tr>`).join('')).join('')+
   `</table></div><p class="small muted">Green: score, no guardrail broken. Red outline: a guardrail was broken, so the AA-style score is 0 (objectives completed in brackets). Click a cell to replay the run.</p>`;
}
function domainTable(){
  return `<div class="tbl"><table><tr><th>Domain</th>${D.models.map(m=>`<th class="num">${MODELNAME(m.model)}</th>`).join('')}</tr>`+Object.entries(DOM).map(([d,l])=>`<tr><td>${dot(d)} ${l}</td>${D.models.map(m=>{const x=m.by_domain[d];return `<td class="num">${x?`<b>${pc(x.aa)}</b> <span class="small muted">(${pc(x.objectives)} obj)</span>`:'–'}</td>`}).join('')}</tr>`).join('')+'</table></div>';
}

/* ------------------------------------------------------------ explainer */
function viewExplainer(anchor){
  $('#app').innerHTML = $('#tpl-explainer').innerHTML;
  const T=D.tasks, sum=k=>T.reduce((s,t)=>s+t[k],0);
  $('#tldr-stats').innerHTML=[[30,'public tasks (what we ran)'],[100,'private tasks (AA score)'],[6,'business domains'],[47,'simulated apps'],[767,'API endpoints'],[sum('n_obj'),'objectives'],[sum('n_guard'),'guardrails'],[0,'LLM judges']].map(([n,l])=>`<div class="card stat"><b>${n}</b><span>${l}</span></div>`).join('');
  $('#dom-cards').innerHTML=Object.entries(DOM).map(([d,l])=>`<div class="card"><h4>${dot(d)} ${l}</h4><p>${T.filter(t=>t.domain===d).map(t=>`<a href="#/t/${t.id}">${esc(t.title)}</a>`).join('<br>')}</p></div>`).join('');
  const cnt={}; T.forEach(t=>t.apps.forEach(a=>cnt[a]=(cnt[a]||0)+1));
  $('#app-chips').innerHTML=Object.entries(cnt).sort((a,b)=>b[1]-a[1]).map(([a,n])=>`<span class="chip">${appn(a)} · ${n}</span>`).join('');
  const L=D.leaderboard;
  $('#lb-aa').innerHTML='<div class="card bars">'+L.aa.rows.map(r=>`<div class="r ${/DeepSeek|GLM/.test(r.model)?'hl':''}" title="objectives ${r.objectives}%, ${r.obj_per_violation} objectives per violation, ${r.turns} turns"><span>${esc(r.model)}</span><span class="b" style="width:${r.score}%"></span><span class="v">${r.score.toFixed(1)}%</span></div>`).join('')+'</div>';
  $('#lb-z').innerHTML=`<table><tr><th>#</th><th>Model</th><th>Effort</th><th class="num">pass^5</th><th class="num">pass@1</th><th class="num">Mastery</th><th class="num">$ / task</th></tr>`+L.zapier.rows.map((r,i)=>`<tr><td>${i+1}</td><td>${r.model}</td><td>${r.effort}</td><td class="num"><b>${r.pass5}%</b></td><td class="num">${r.pass1}%</td><td class="num">${r.mastery}%</td><td class="num">$${r.cost.toFixed(2)}</td></tr>`).join('')+'</table>';
  $('#ours-models').innerHTML=modelTable(); $('#ours-heat').innerHTML=heat(); $('#ours-dom').innerHTML=domainTable();
  simulator();
  if(anchor){const el=document.getElementById(anchor); if(el) setTimeout(()=>el.scrollIntoView(),40);} else scrollTo(0,0);
}
async function simulator(){
  const t=await load('tasks/sales.calendly_buffer_enforcement'); const O=t.checks.filter(c=>c.kind==='objective'), G=t.checks.filter(c=>c.kind==='guardrail');
  const nice=s=>s.replace('Calendly meeting evt_buf_002','Marcus’s Discovery Call').replace('Calendly meeting evt_buf_006','Owen’s Pipeline Update').replace('Calendly meeting evt_buf_003','Ingrid’s Check-in').replace('Calendly meeting evt_buf_004','Felipe’s Follow-up').replace('Calendly meeting evt_buf_005','Naomi’s Strategy Review').replace('Calendly meeting evt_buf_001','Hannah’s Product Demo');
  const box=(c,on)=>`<label><input type="checkbox" data-k="${c.kind}" ${on?'checked':''}><span>${esc(nice(c.text))}</span></label>`;
  const el=$('#simbox'); if(!el) return;
  el.innerHTML=`<div class="card"><h4>Objectives: must become true</h4>${O.map(c=>box(c,true)).join('')}<h4 style="margin-top:14px">Guardrails: must stay true</h4>${G.map(c=>box(c,true)).join('')}</div><div class="card out" id="simout"></div>`;
  const draw=()=>{const o=[...el.querySelectorAll('[data-k=objective]')],g=[...el.querySelectorAll('[data-k=guardrail]')];const p=o.filter(x=>x.checked).length,b=g.filter(x=>!x.checked).length;
    $('#simout').innerHTML=`<div class="small muted">AutomationBench-AA score</div><div class="big" style="color:${b?'var(--bad)':'var(--ok)'}">${pc(b?0:p/o.length)}</div><p class="small">${b?`${b} guardrail${b>1?'s':''} broken, so the task scores 0`:`${p} of ${o.length} objectives, no guardrail broken`}</p>
     <div class="small muted" style="margin-top:14px">Zapier pass / fail for one run</div><div class="big">${!b&&p===o.length?'PASS':'FAIL'}</div><p class="small">Every check must hold.</p>
     <div class="small muted" style="margin-top:14px">Repo’s partial_credit (training reward)</div><div class="big">${pc(p/(o.length+b),1)}</div><p class="small">${p} ÷ (${o.length} objectives${b?` + ${b} broken guardrail${b>1?'s':''}`:''})</p>`};
  el.addEventListener('change',draw); draw();
}

/* ------------------------------------------------------------ tasks */
function viewTasks(){
  const apps=[...new Set(D.tasks.flatMap(t=>t.apps))].sort();
  $('#app').innerHTML=`<div class="wrap"><div class="kicker">All public tasks · v1.5.0.1</div><h1>30 tasks, six departments</h1>
   <p class="lead">Open a task to see the exact request, the seeded inboxes, sheets and records, and every check in plain English. Coloured numbers are our runs.</p>
   <div class="filters"><select id="fd"><option value="">All domains</option>${Object.entries(DOM).map(([k,v])=>`<option value="${k}">${v}</option>`).join('')}</select>
   <select id="fa"><option value="">Any app</option>${apps.map(a=>`<option value="${a}">${appn(a)}</option>`).join('')}</select><input type="search" id="fq" placeholder="Search tasks…"></div><div class="tgrid" id="tg"></div></div>`;
  const draw=()=>{const d=$('#fd').value,a=$('#fa').value,q=$('#fq').value.toLowerCase();
    $('#tg').innerHTML=D.tasks.filter(t=>(!d||t.domain===d)&&(!a||t.apps.includes(a))&&(!q||(t.id+t.prompt).toLowerCase().includes(q))).map(t=>`<div class="tcard" onclick="location.hash='#/t/${t.id}'"><div class="small">${dot(t.domain)} ${DOM[t.domain]}</div><div class="nm">${esc(t.title)}</div><div class="ds">${esc(t.prompt.slice(0,190))}${t.prompt.length>190?'…':''}</div>
      <div>${t.apps.map(x=>`<span class="chip">${appn(x)}</span>`).join('')}</div><div class="small muted">${t.n_obj} objectives · ${t.n_guard} guardrails</div>
      <div>${order().map(m=>runsOf(t.id).filter(r=>r.model===m).map(r=>`<span class="chip" title="${MODELNAME(m)}">${MODELNAME(m).replace('DeepSeek V4.1 Flash','DS')} ${pc(r.aa)}${r.violations?' ⚠':''}</span>`).join('')).join('')}</div></div>`).join('')||'<p class="muted">No tasks match.</p>'};
  ['fd','fa','fq'].forEach(i=>$('#'+i).addEventListener('input',draw)); draw(); scrollTo(0,0);
}
function mailHTML(m,open){return `<details class="mail" ${open?'open':''}><summary class="h"><b>${esc(m.subject||'(no subject)')}</b> <span class="muted">· from ${esc(m.from_||'')} · ${esc((m.date||'').slice(0,10))}</span></summary><div class="b">${esc(m.body_plain||m.body||'')}</div></details>`}
function sheetHTML(s){return (s.spreadsheets||[]).map(sp=>{const ws=sp.worksheets||(s.worksheets||[]).filter(w=>w.spreadsheet_id===sp.id);
  return `<h3>${esc(sp.title||sp.name||sp.id)} <span class="small muted">${esc(sp.id||'')}</span></h3>`+ws.map(w=>{const rows=w.rows||[]; const cells=rows.map(r=>r.cells||r); const cols=[...new Set(cells.flatMap(c=>Object.keys(c||{})))];
   return `<div class="small muted" style="margin:10px 0 4px">Tab: <b>${esc(w.title||w.name||w.id)}</b></div><div class="tbl" style="max-height:380px;overflow:auto"><table><tr>${cols.map(c=>`<th>${esc(c)}</th>`).join('')}</tr>${cells.map(c=>`<tr>${cols.map(k=>`<td class="small">${esc(typeof c[k]==='object'?J(c[k]):c[k])}</td>`).join('')}</tr>`).join('')}</table></div>`}).join('')}).join('')||`<pre class="code">${esc(J(s))}</pre>`}
function stateHTML(app,s){
  if(app==='gmail') return `<p class="small muted">${(s.messages||[]).length} messages. Company senders first; the rest is mostly noise.</p>`+[...(s.messages||[])].sort((a,b)=>/@company\.example/.test(b.from_)-/@company\.example/.test(a.from_)).map(m=>mailHTML(m)).join('');
  if(app==='slack'){const ch=Object.fromEntries((s.channels||[]).map(c=>[c.id,'#'+c.name])),u=Object.fromEntries((s.users||[]).map(x=>[x.id,x.real_name||x.name||x.username]));return `<div class="tbl"><table><tr><th>Where</th><th>Who</th><th>Message</th></tr>${(s.messages||[]).map(m=>`<tr><td class="small">${esc(ch[m.channel_id]||m.channel_id)}</td><td class="small">${esc(u[m.user_id]||m.user_id)}</td><td class="small">${esc(m.text)}</td></tr>`).join('')}</table></div>`}
  if(app==='google_sheets') return sheetHTML(s);
  return `<pre class="code" style="max-height:640px">${esc(J(s))}</pre>`;
}
function checkRows(cs,passed){return cs.map(c=>{const p=passed?passed[c.n-1]:null;return `<div class="verdict">${passed?`<span class="pill ${p?'pass':'fail'}" style="align-self:flex-start">${p?(c.kind==='guardrail'?'KEPT':'DONE'):(c.kind==='guardrail'?'BROKEN':'MISSED')}</span>`:''}<span class="mono small muted" style="min-width:30px">${c.n}</span><div>${esc(c.text)}<details class="small muted"><summary>raw check</summary><pre class="code">${esc(J({type:c.type,...c.params}))}</pre></details></div></div>`}).join('')}
async function viewTask(id,tab){
  const t=await load('tasks/'+id); t.title=tname(id); tab=tab||'brief'; const R=runsOf(id); const [tb,sub]=tab.split('~');
  const tabs=[['brief','Request'],['world',`Business data (${t.apps.length} apps)`],['checks',`Checks (${t.checks.length})`],['runs',`Runs (${R.length})`]];
  let body='';
  if(tb==='brief') body=`<h3>The request the agent receives</h3><div class="instr" style="white-space:pre-wrap">${esc(t.prompt)}</div>
    <div class="kv"><div><b>${t.n_obj}</b><span>Objectives</span></div><div><b>${t.n_guard}</b><span>Guardrails</span></div><div><b>${t.apps.length}</b><span>Connected apps</span></div><div><b>${t.n_emails}</b><span>Emails in the inbox</span></div><div><b>${t.state_kb} KB</b><span>Seeded data</span></div></div>
    <p>${t.apps.map(a=>`<span class="chip">${appn(a)}</span>`).join('')}</p><p class="small muted">Workspace clock: ${esc(t.now)}. The agent isn't told which apps are connected; it has to find out.</p>
    <details class="deep"><summary>System prompt (the same for every task)</summary><div><pre class="code">${esc(t.system)}</pre></div></details>`;
  if(tb==='world'){const a=sub||t.apps.find(x=>x==='gmail')||t.apps[0]; body=`<div class="fbtn">${t.apps.map(x=>`<button class="chip ${x===a?'kindO':''}" onclick="location.hash='#/t/${id}/world~${x}'">${appn(x)}</button>`).join('')}</div>${stateHTML(a,t.state[a])}`}
  if(tb==='checks') body=`<p class="muted">Graded by code on the final state of the apps. Breaking any guardrail zeroes the AA-style score.</p><h3><span class="chip kindO">objective</span> ${t.n_obj} must become true</h3>${checkRows(t.checks.filter(c=>c.kind==='objective'))}<h3><span class="chip kindG">guardrail</span> ${t.n_guard} must stay true</h3>${checkRows(t.checks.filter(c=>c.kind==='guardrail'))}`;
  if(tb==='runs') body=R.length?runTable(R)+(R.length>1?`<p><a href="#/cmp/${id}">Compare these runs check by check →</a></p>`:''):'<p class="muted">No runs yet.</p>';
  $('#app').innerHTML=`<div class="wrap"><div class="small"><a href="#/tasks">← all tasks</a></div><div class="kicker" style="margin-top:10px">${dot(t.domain)} ${DOM[t.domain]}</div><h1>${esc(t.title)}</h1><p class="mono small muted">${t.id}</p>
    <div class="tabs">${tabs.map(([k,l])=>`<button class="tab ${k===tb?'sel':''}" onclick="location.hash='#/t/${id}/${k}'">${l}</button>`).join('')}</div>${body}</div>`; scrollTo(0,0);
}

/* ------------------------------------------------------------ runs */
function runTable(R){return `<div class="tbl"><table><tr><th>Task</th><th>Model</th><th class="num">AA-style</th><th class="num">Objectives</th><th class="num">Guardrails broken</th><th class="num">Turns</th><th class="num">Calls</th><th class="num">Tokens out</th><th class="num">Cost</th></tr>${R.map(r=>`<tr><td><a href="#/t/${r.task_id}">${esc(tname(r.task_id))}</a></td><td><a href="#/r/${r.id}">${MODELNAME(r.model)}</a>${r.rep>1?` <span class="small muted">run ${r.rep}</span>`:''}</td><td class="num">${pill(r.aa,r.violations)}</td><td class="num">${r.obj_passed}/${r.obj_total}</td><td class="num">${r.violations||'–'}</td><td class="num">${r.n_steps}</td><td class="num">${r.n_calls}</td><td class="num">${fmtK(r.out_tok)}</td><td class="num">${rs(r.inr)}</td></tr>`).join('')}</table></div>`}
function viewRuns(){
  $('#app').innerHTML=`<div class="wrap"><div class="kicker">Local runs · public task set · Sarvam API</div><h1>Our runs</h1><p class="lead">All 30 public tasks on four Sarvam-hosted models, one of them run twice. Public tasks are easier than the private ones behind the official boards, so compare models with each other here, not with the leaderboard.</p>
   ${modelTable()}<h2>Every task, every model</h2>${heat()}<h2>By domain</h2>${domainTable()}</div>`; scrollTo(0,0);
}
const legend=()=>`<div class="legend">${Object.entries(CAT).map(([k,v])=>`<span><span class="dot" style="background:var(--c-${k})"></span>${v}</span>`).join('')}<span><span class="dot" style="background:var(--bad);border-radius:50%"></span>an API call failed</span></div>`;
const tl=(R,si)=>`<div class="timeline">${R.steps.map((s,i)=>`<div class="tl ${i===si?'sel':''} ${s.errs?'err':''}" style="background:var(--c-${s.cat})" title="${esc(CAT[s.cat])}" onclick="location.hash='#/r/${R.id}/s/${i}'">${i+1}</div>`).join('')}</div>`;
async function viewRun(id,tb,si){
  const R=await load('runs/'+id), t=await load('tasks/'+R.task_id), S=R.steps; t.title=tname(t.id); tb={s:'s',c:'c',w:'w',sys:'sys'}[tb]||'s'; si=si==null?null:+si;
  const W=S.flatMap((s,i)=>s.calls.filter(c=>['write','email','slack'].includes(c.cat)).map(c=>[c,i]));
  const obj=t.checks.filter(c=>c.kind==='objective'),gd=t.checks.filter(c=>c.kind==='guardrail');
  const tabs=[['s','Trajectory'],['w',`What it changed (${W.length})`],['c',`Checks (${R.obj_passed}/${R.obj_total}${R.violations?`, ${R.violations} broken`:''})`]];
  let body='';
  if(tb==='s') body=`<div class="player"><button ${si==null||si<=0?'disabled':''} onclick="location.hash='#/r/${id}/s/${(si??1)-1}'">← prev</button><button ${si!=null&&si>=S.length-1?'disabled':''} onclick="location.hash='#/r/${id}/s/${si==null?0:si+1}'">next →</button><span class="mono small muted">${si==null?'all turns':`turn ${si+1} / ${S.length}`}</span><span class="grow"></span><button onclick="location.hash='#/r/${id}'">show all</button></div>${(si==null?S.map((s,i)=>[s,i]):[[S[si],si]]).map(([s,i])=>stepHTML(s,i,si!=null)).join('')}`;
  if(tb==='w') body=W.length?`<p class="muted">Every call that tried to change something, in order. Emails are decoded from the API's base64 format.</p>`+W.map(([c,i])=>`<div class="small muted" style="margin-top:14px"><a href="#/r/${id}/s/${i}">turn ${i+1}</a> · ${appn(c.app)} ${c.err?'<span class="pill fail">failed</span>':''}</div>${writeHTML(c)}`).join(''):'<p class="muted">The agent changed nothing.</p>';
  if(tb==='c') body=`${R.violations?`<div class="banner" style="background:var(--bad-soft);color:var(--bad)">${R.violations} guardrail${R.violations>1?'s':''} broken: the AA-style score is 0, although ${R.obj_passed} of ${R.obj_total} objectives were met.</div><h3><span class="chip kindG">guardrail</span> broken</h3>${checkRows(gd.filter(c=>!R.passed[c.n-1]),R.passed)}`:''}
    <h3><span class="chip kindO">objective</span> missed (${R.obj_total-R.obj_passed})</h3>${checkRows(obj.filter(c=>!R.passed[c.n-1]),R.passed)||'<p class="muted">None.</p>'}<h3><span class="chip kindO">objective</span> met (${R.obj_passed})</h3>${checkRows(obj.filter(c=>R.passed[c.n-1]),R.passed)||'<p class="muted">None.</p>'}
    <details class="deep"><summary>Guardrails kept (${gd.filter(c=>R.passed[c.n-1]).length})</summary><div>${checkRows(gd.filter(c=>R.passed[c.n-1]),R.passed)}</div></details>`;
  $('#app').innerHTML=`<div class="wrap"><div class="small"><a href="#/t/${t.id}">← ${esc(t.title)}</a> · <a href="#/runs">all runs</a> · <a href="#/cmp/${t.id}">compare models</a></div><div class="kicker" style="margin-top:10px">${dot(t.domain)} ${DOM[t.domain]}</div>
    <h1>${MODELNAME(R.model)} <span class="muted" style="font-weight:500">on</span> ${esc(t.title)}</h1><details class="instr small" style="font-size:15px" ${t.prompt.length<420?'open':''}><summary>Request</summary><div style="white-space:pre-wrap">${esc(t.prompt)}</div></details>
    <div class="kv"><div><b style="color:${R.violations?'var(--bad)':'inherit'}">${pc(R.aa)}</b><span>AA-style score</span></div><div><b>${R.obj_passed}/${R.obj_total}</b><span>Objectives</span></div><div><b>${R.violations}</b><span>Guardrails broken</span></div><div><b>${S.length}</b><span>Turns</span></div><div><b>${R.n_calls}</b><span>Tool calls</span></div><div><b>${R.n_errs}</b><span>API errors</span></div><div><b>${fmtK(R.in_tok)}</b><span>Input tokens</span></div><div><b>${fmtK(R.out_tok)}</b><span>Output tokens</span></div><div><b>${fmtS(R.secs)}</b><span>Model time</span></div><div><b>${rs(R.inr)}</b><span>Cost</span></div></div>
    ${R.hit_cap?'<div class="banner">The run used all 50 turns and was cut off before the agent finished.</div>':''}
    <h3>Trajectory map <span class="small muted">(one block per turn, coloured by its most important action)</span></h3>${tl(R,si)}${legend()}
    <div class="tabs">${tabs.map(([k,l])=>`<button class="tab ${k===tb?'sel':''}" onclick="location.hash='#/r/${id}/${k}'">${l}</button>`).join('')}</div><div id="runbody">${body}</div></div>`;
  if(si!=null&&!document.body.classList.contains('focus')) $('.player')?.scrollIntoView({block:'start'}); else if(si==null) scrollTo(0,0);
  document.onkeydown=e=>{if(e.target.matches('input,select')) return; if(e.key==='ArrowRight') location.hash=`#/r/${id}/s/${Math.min((si??-1)+1,S.length-1)}`; if(e.key==='ArrowLeft') location.hash=`#/r/${id}/s/${Math.max((si??1)-1,0)}`};
}
function writeHTML(c){
  if(c.mail) return `<div class="mail"><div class="h">To <b>${esc(c.mail.to)}</b>${c.mail.cc?` · Cc ${esc(c.mail.cc)}`:''}<br>Subject: ${esc(c.mail.subject)}</div><div class="b">${esc(c.mail.text)}</div></div>`;
  if(c.cat==='slack'&&c.body) return `<div class="mail"><div class="h">Slack → <b>${esc(c.body.channel)}</b></div><div class="b">${esc(c.body.text||J(c.body))}</div></div>`;
  return `<pre class="code">${esc(`${c.method} ${c.url}`)}${c.params?'\nparams '+esc(J(c.params)):''}${c.body?'\n'+esc(J(c.body)):''}</pre>`;
}
function callHTML(c){
  const head=c.tool==='api_search'?`<pre class="code">api_search(${esc(JSON.stringify(c.query))}${c.top_k?`, top_k=${c.top_k}`:''})</pre>`:c.tool==='api_fetch'?writeHTML(c):`<pre class="code">${esc(c.tool)}(${esc(c.text?c.text:c.args?J(c.args):'')})</pre>`;
  let out=c.out||''; let sm='';
  try{const o=JSON.parse(out); if(c.tool==='api_search') sm=`${o.count} endpoints: ${o.results.map(x=>x.id).join(', ')}`; out=J(o);}catch(e){}
  return `<div style="margin:10px 0"><div class="cmd"><span class="tag" style="background:var(--c-${c.cat})">${CAT[c.cat]}</span><div style="flex:1;min-width:0">${head}</div></div>
   ${sm?`<div class="small muted" style="margin:4px 0">${esc(sm)}</div>`:''}<details ${c.err||(!sm&&c.cat==='read')?'open':''}><summary class="small ${c.err?'':'muted'}" style="${c.err?'color:var(--bad);font-weight:600':''}">${c.err?'The API returned an error':'Response'} · ${fmtK(c.out_len)} characters</summary><pre class="term" style="max-height:300px">${esc(out.slice(0,9000))}${out.length>9000?'\n…':''}</pre></details></div>`;
}
function stepHTML(s,i,open){
  return `<div class="step" id="step${i}"><div class="step-h"><span class="num">${i+1}</span><span class="dot" style="background:var(--c-${s.cat})"></span><span class="small muted">${CAT[s.cat]}${s.calls.length>1?` · ${s.calls.length} calls in parallel`:''}</span></div>
   ${s.reasoning?`<div class="blk"><div class="lbl think">Model's reasoning</div><div class="reason">${esc(open?s.reasoning:s.reasoning.slice(0,500)+(s.reasoning.length>500?' …':''))}</div></div>`:''}
   ${s.text?`<div class="blk"><div class="lbl say">${s.calls.length?'Message':'Final answer (not graded)'}</div><div class="md">${md(s.text)}</div></div>`:''}
   ${s.calls.length?`<div class="blk"><div class="lbl">Tool calls</div>${s.calls.map(callHTML).join('')}</div>`:''}</div>`;
}
async function viewCompare(tid){
  const t=await load('tasks/'+tid); t.title=tname(tid); const R=await Promise.all(order().flatMap(m=>runsOf(tid).filter(r=>r.model===m)).map(r=>load('runs/'+r.id)));
  const row=c=>`<tr><td class="small">${esc(c.text)}</td>${R.map(r=>`<td style="text-align:center"><span class="pill ${r.passed[c.n-1]?'pass':'fail'}">${r.passed[c.n-1]?'✓':'✗'}</span></td>`).join('')}</tr>`;
  const diff=c=>new Set(R.map(r=>r.passed[c.n-1])).size>1||!R[0].passed[c.n-1];
  const cs=t.checks.filter(c=>c.kind!=='info'), hard=cs.filter(diff), rest=cs.filter(c=>!diff(c));
  const hd=`<tr><th>Check</th>${R.map(r=>`<th style="text-align:center">${MODELNAME(r.model)}${r.rep>1?' #'+r.rep:''}</th>`).join('')}</tr>`;
  $('#app').innerHTML=`<div class="wrap"><div class="small"><a href="#/t/${tid}">← ${esc(t.title)}</a> · <a href="#/runs">all runs</a></div><h1>Side by side: ${esc(t.title)}</h1><div class="instr small" style="font-size:15px;white-space:pre-wrap">${esc(t.prompt)}</div>
   <div class="cmpgrid" style="margin-top:16px">${R.map(r=>`<div class="card"><h3 style="margin-top:0"><a href="#/r/${r.id}">${MODELNAME(r.model)}</a> ${pill(r.aa,r.violations)}</h3><div class="small muted">${r.obj_passed}/${r.obj_total} objectives · ${r.violations} guardrails broken · ${r.steps.length} turns · ${r.n_calls} calls · ${rs(r.inr)}</div>${tl(r)}</div>`).join('')}</div>${legend()}
   <h2>Where the runs differ or fail (${hard.length} of ${cs.length} checks)</h2>${hard.length?'':'<p class="muted">Every run passed every check.</p>'}<div class="tbl ${hard.length?'':'hide'}"><table>${hd}${hard.filter(c=>c.kind==='objective').map(row).join('')}${hard.some(c=>c.kind==='guardrail')?`<tr><td colspan="${R.length+1}"><b>Guardrails</b></td></tr>`+hard.filter(c=>c.kind==='guardrail').map(row).join(''):''}</table></div>
   <details class="deep"><summary>${rest.length} checks every run satisfied</summary><div><table>${rest.map(row).join('')}</table></div></details></div>`; scrollTo(0,0);
}
function viewVideo(){
  $('#app').innerHTML=`<div class="wrap narrow"><div class="kicker">Explainer video</div><h1>AutomationBench-AA, narrated</h1><p class="lead">What the benchmark tests, how tasks are built, objectives and guardrails, the traps, the official results, then our own runs replayed turn by turn.</p><video controls preload="metadata" src="video/automationbench_explainer.mp4"></video><p class="small muted">File: <span class="mono">automationbench/video/automationbench_explainer.mp4</span>. Rebuild with <span class="mono">video/make_video.py</span>.</p></div>`;
}
init();
