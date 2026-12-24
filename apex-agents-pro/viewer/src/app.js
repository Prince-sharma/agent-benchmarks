let D = null; const cache = {};
const $ = (s, el=document) => el.querySelector(s), $$ = (s, el=document) => [...el.querySelectorAll(s)];
const esc = s => (s==null?'':String(s)).replace(/[&<>"]/g, c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const md = s => { try { return marked.parse(esc(s||'')); } catch(e){ return '<pre>'+esc(s)+'</pre>'; } };
const pc = (x,d=0) => x==null ? 'none' : (x*100).toFixed(d)+'%';
const num = n => n>=1e6 ? (n/1e6).toFixed(1)+' million' : n>=1000 ? Math.round(n/1000)+',000' : String(Math.round(n));
const mins = s => s==null ? 'unknown' : s<90 ? Math.round(s)+' seconds' : Math.round(s/60)+' minutes';
const day = d => new Date(d+'T12:00:00Z').toLocaleDateString('en-US',{month:'long',day:'numeric',year:'numeric',timeZone:'UTC'});
const load = async p => cache[p] || (cache[p] = await (await fetch(`data/${p}.json`)).json());
const base = p => p.split('/').pop();
const plural = (n,w) => `${n} ${w}${n===1?'':'s'}`;
const APP = {gmail:'Gmail',slack_mcp:'Slack',google_calendar:'Calendar',netsuite_accounting_mcp:'NetSuite',docusign:'DocuSign',ramp:'Ramp',applied_epic:'Applied Epic',guidewire_policycenter:'PolicyCenter',filesystem:'Files',code_execution:'Python',pdfs:'PDF reader'};
const model = id => D.models.find(m=>m.id===id), runsOf = w => D.runs.filter(r=>r.world===w).sort((a,b)=>D.models.findIndex(m=>m.id===a.model)-D.models.findIndex(m=>m.id===b.model));
if (new URLSearchParams(location.search).get('focus')) document.body.classList.add('focus');
const app = () => $('#app');
let keys = null, playing = null, seq = 0;
addEventListener('keydown', e => { if (keys && !/INPUT|SELECT|TEXTAREA/.test(e.target.tagName) && !e.metaKey && !e.ctrlKey) keys(e); });

async function init(){
  D = await (await fetch('data/index.json')).json();
  $('#hdrstat').textContent = `${D.worlds.length} worlds, ${D.runs.length} runs`;
  addEventListener('hashchange', route); route();
}
async function route(){
  const h = location.hash.replace(/^#\/?/, '').split('?')[0]; const [page,a,b,...c] = h.split('/');
  const mine = ++seq; keys = null; if (page!=='r' || b==='result') stop();
  $$('#nav a').forEach(x=>x.classList.toggle('sel', x.dataset.r===(['how','results','video','requests'].includes(page)?page:'')));
  try {
    if (page==='w') return D.worlds.some(w=>w.id===a) ? oldLink(a, b, c) : await viewCo(a, b||'all', c[0]||'', c.slice(1).map(decodeURIComponent).join('/'), mine);
    if (page==='r') return b==='result' ? await viewResult(a, mine) : await viewReplay(a, +(b||0), mine);
    if (page==='c') return await viewCompare(a, mine);
    if (page==='how') return viewHow(a);
    if (page==='results') return viewResults();
    if (page==='video') return app().innerHTML = `<div class="wrap"><h1>The walkthrough</h1><p class="lead">How the benchmark works, then four runs replayed. It has captions and no sound.</p><video controls preload="metadata" src="video/apex_agents_pro_explainer.mp4"></video></div>`;
    if (page==='requests') return viewRequests();
    viewWorlds();
  } catch (e) { console.error(e); app().innerHTML = `<div class="wrap"><h1>That page didn't load</h1><p>The address may be wrong. <a href="#/">Pick a world from the list</a>.</p></div>`; }
}

/* ------------------------------------------------------------ home */
const resRow = r => `<a class="rr" href="#/r/${r.id}/result" title="${esc(model(r.model).name)}: ${pc(r.reward)}. ${plural(r.core_failed,'core check')} missed"><span class="bar"><i style="width:${r.share*100}%"></i><b style="width:${r.reward*100}%"></b></span><span class="score">${pc(r.reward)}</span></a>`;
const main = w => D.runs.find(r=>r.world===w && r.model===D.models[0].id);
const firm = c => { const i=c.indexOf(', '); return i<0?[c,'']:[c.slice(0,i),c.slice(i+2)]; };
const home = {by:'company', field:'', out:'', q:''};
const OUT = {clean:['Met every core check',r=>r&&!r.core_failed], miss:['Missed a core check',r=>r&&r.core_failed>0], low:['Scored under 35%',r=>r&&r.reward<.35]};
function groups(ws){ const m=new Map(); ws.forEach(w=>{const k=home.by==='company'?w.company:w.domain; m.has(k)?m.get(k).push(w):m.set(k,[w]);}); return [...m].sort((a,b)=>b[1].length-a[1].length||a[0].localeCompare(b[0])); }
function homeList(){
  const ws = D.worlds.filter(w=>(!home.field||w.domain===home.field)&&(!home.out||OUT[home.out][1](main(w.id)))&&(!home.q||[w.title,w.company,w.ask,w.domain,w.catch].join(' ').toLowerCase().includes(home.q)));
  $('#count').textContent = ws.length===D.worlds.length?'':`${plural(ws.length,'request')} shown`;
  $('#groups').innerHTML = groups(ws).map(([k,g])=>{ const [n,about]=home.by==='company'?firm(k):[k,'']; const files=[...new Set(g.map(w=>w.n_files))].sort((a,b)=>a-b), apps=[...new Set(g.flatMap(w=>w.apps))].map(a=>APP[a]||a);
    return `<section class="firm"><div class="fh"><h2>${esc(n)}</h2>${about?`<p>${esc(about[0].toUpperCase()+about.slice(1))}</p>`:''}<p class="small soft">${plural(g.length,'request')}${home.by==='company'?`. ${files.length>1?files[0]+' to '+files.at(-1):files[0]} files${apps.length?`, with ${apps.join(', ').replace(/, ([^,]*)$/,' and $1')}`:''}`:''}</p>${home.by==='company'?`<p class="small"><a href="#/w/${coOf(g[0].id).slug}">Open this world</a></p>`:''}</div>
     <ul>${g.map(w=>{const r=main(w.id); return `<li><div><h3><a href="#/w/${w.id}">${esc(w.title)}</a></h3><p>${esc(w.ask)}</p><p class="small soft">${esc(home.by==='company'?w.domain:firm(w.company)[0])}</p></div>${r?resRow(r):'<span class="small soft">Not run yet</span>'}</li>`;}).join('')}</ul></section>`; }).join('') || '<p>No request matches. Clear a filter to see more.</p>';
}
function viewRequests(){
  const fields=[...new Set(D.worlds.map(w=>w.domain))].sort(), done=D.worlds.filter(w=>main(w.id)).length;
  app().innerHTML = `<div class="wrap"><h1>All ${D.worlds.length} requests</h1>
  <p class="lead">Each request sounds simple and usually takes something for granted that the files don't support. Filter by field or result, then open one inside its world.</p>
  <p class="small soft">Each bar is one run by ${esc(model(D.models[0].id).name)}${done<D.worlds.length?` (${done} done so far)`:''}. Dark blue is the final score. Lighter blue is what it would have been without the penalty for missing a core check.</p>
  <div class="filters"><label>Group by <select id="fby"><option value="company">Workplace</option><option value="domain">Field</option></select></label>
   <label>Field <select id="ffield"><option value="">All ten</option>${fields.map(f=>`<option>${esc(f)}</option>`).join('')}</select></label>
   <label>Result <select id="fout"><option value="">Any</option>${Object.entries(OUT).map(([k,v])=>`<option value="${k}">${v[0]}</option>`).join('')}</select></label>
   <input type="search" id="fq" placeholder="Search requests" aria-label="Search requests"><span id="count" class="small soft" role="status"></span></div><div id="groups"></div></div>`;
  for (const [id,k] of [['fby','by'],['ffield','field'],['fout','out'],['fq','q']]) { const e=$('#'+id); e.value=home[k]; e[id==='fq'?'oninput':'onchange']=()=>{home[k]=id==='fq'?e.value.toLowerCase():e.value; homeList();}; }
  homeList();
}

/* ------------------------------------------------------------ showing one document */
const col = i => { let s=''; for(i++; i; i=Math.floor((i-1)/26)) s=String.fromCharCode(65+(i-1)%26)+s; return s; };
function sheetHtml(s, forms){
  if (!s.rows.length) return '<p class="soft">This sheet is empty.</p>';
  const n = Math.max(...s.rows.map(r=>r.length));
  return `<div class="sheet" tabindex="0"><table><tr><th></th>${Array.from({length:n},(_,i)=>`<th>${col(i)}</th>`).join('')}</tr>${s.rows.map((r,y)=>`<tr><th>${y+1}</th>${Array.from({length:n},(_,x)=>{const f=s.formulas[col(x)+(y+1)]; return `<td${f?` class="f" title="${esc(f)}"`:''}>${esc(forms&&f?f:r[x])}</td>`;}).join('')}</tr>`).join('')}</table></div>${s.more?`<p class="small soft">${s.more.toLocaleString()} more rows aren't shown.</p>`:''}`;
}
async function showDoc(el, name, sha, note='', page=0){
  const tag = el._tag = {}; const d = await load('files/'+sha); if (el._tag !== tag) return;
  let sheet = 0, alt = false;
  const draw = () => {
    const btn = d.kind==='pages' ? (alt?'Show pages':'Show text') : d.kind==='sheets' && d.sheets.some(s=>Object.keys(s.formulas).length) ? (alt?'Show values':'Show formulas') : '';
    el.innerHTML = `<div class="dochead"><b>${esc(name)}</b><span class="small soft">${note}</span><span class="grow"></span>${btn?`<button class="linkbtn small" data-alt>${btn}</button>`:''}</div>` + (
      d.kind==='pages' ? (alt ? d.pages.map(p=>`<div class="ptext"><pre>${esc(p.text)||'(no text on this page)'}</pre></div>`).join('') : d.pages.map((p,i)=>`<img class="page" loading="${i?'lazy':'eager'}" width="${p.w}" height="${p.h}" src="data/img/${p.img}" alt="Page ${i+1} of ${esc(name)}">`).join(''))
      : d.kind==='sheets' ? (d.sheets.length>1?`<div class="sheettabs">${d.sheets.map((s,i)=>`<button data-s="${i}" class="${i===sheet?'sel':''}">${esc(s.name)}${s.hidden?' (hidden)':''}</button>`).join('')}</div>`:'')+sheetHtml(d.sheets[sheet],alt)
      : `<div class="mail"><pre>${esc(d.text)}</pre></div>`);
    const a=$('[data-alt]',el); if(a) a.onclick=()=>{alt=!alt;draw();};
    $$('[data-s]',el).forEach(b=>b.onclick=()=>{sheet=+b.dataset.s;draw();});
  }; draw(); el.scrollTop = 0;
  if (page && d.kind==='sheets') { sheet=page; draw(); } else if (page) $$('.page',el)[page]?.scrollIntoView();
}

function checkRow(c, v, r, w){
  const where = c.refs.length ? `<h4>Evidence the grader was given</h4><ul class="files">${c.refs.map(p=>`<li><a href="#/w/${(w||{}).id||location.hash.split('/')[2]}/files/${p.split('/').map(encodeURIComponent).join('/')}">${esc(base(p))}</a>${r?(r.first[p]!=null?`. <a href="#/r/${r.id}/${r.first[p]}">First used in turn ${r.first[p]+1}</a>`:'. <b>We found no turn that opened it</b>'):''}</li>`).join('')}</ul>` : '';
  return `<details class="chk"${v?` data-met="${+v.met}"`:''}><summary>${v?`<span class="${v.met?'met':'miss'}">${v.met?'Met':'Missed'}</span>`:`<span class="wt">${pc(c.share,1)}</span>`}<span>${esc(c.text)}</span>${c.core?'<span class="corew">Core check</span>':v?`<span class="wt">${pc(c.share,1)}</span>`:'<span></span>'}</summary><div class="more">${v&&v.reason?`<h4>What the grader said</h4><p>${esc(v.reason)}</p>`:''}${c.why?`<h4>Why it matters, in the author's words</h4><p style="white-space:pre-line">${esc(c.why)}</p>`:''}${where}${c.how==='app state'?'<p class="soft">Checked against the records in the app after the run.</p>':''}</div></details>`;
}
const label = (x,i) => { const n = x.title||x.subject||x.memo||x.display_name||x.name||x.company_name||x.legal_name||[x.first_name,x.last_name].filter(Boolean).join(' ')||x.description||x.email; const k = x.number||x.account_number||x.lookup_code||x.acctNumber||x.code||x.tranId||x.id; return String([k!=null&&k!==n?k:'',n].filter(Boolean).join(' ')||`Record ${i+1}`).slice(0,110); };
const rec = o => `<div class="rec">${table(o)}</div>`;
const table = o => o==null||typeof o!=='object' ? esc(o) : Array.isArray(o) ? (o.every(x=>x===null||typeof x!=='object')?esc(o.join(', ')):o.map(table).join('<hr>')) : `<table class="kv">${Object.entries(o).map(([k,v])=>`<tr><th style="text-align:left;vertical-align:top;padding:3px 16px 3px 0;font-weight:400;color:var(--soft)">${esc(k.replace(/_/g,' '))}</th><td style="padding:3px 0;overflow-wrap:anywhere">${table(v)}</td></tr>`).join('')}</table>`;

/* ------------------------------------------------------------ replay: turning tool calls into sentences */
const list = (a,n=2) => { const x=[...new Set(a.map(base))]; return x.length<=n+1 ? x.join(', ').replace(/, ([^,]*)$/,' and $1') : x.slice(0,n).join(', ')+` and ${x.length-n} more files`; };
const words = s => s.replace(/_/g,' ');
function describe(c){
  const n = c.name, a = c.args||{};
  if (n==='final_answer') return ['done','Handed in its work'];
  if (n==='todo_write') return ['plan','Updated its to-do list'];
  if (n==='toolbelt_list_tools') return ['plan','Looked at which tools exist'];
  if (n==='toolbelt_inspect_tool') return ['plan',`Read the instructions for ${words(String(a.tool_name||a.name||'a tool'))}`];
  if (n.startsWith('toolbelt_')) return ['plan',`${n.includes('remove')?'Put down':'Picked up'} a tool: ${words(String(a.tool_name||a.name||''))}`];
  const srv = Object.keys(APP).sort((x,y)=>y.length-x.length).find(s=>n.startsWith(s+'_')) || '', act = n.slice(srv.length?srv.length+1:0);
  if (srv==='code_execution') { const code=JSON.stringify(a), w=/\.save\(|to_excel|write_text|open\([^)]*['"][wa]b?['"]|\bcat >|SaveAs|writeFile/.test(code); return w ? ['write',`Ran code that writes a file${c.opened.length?`, using ${list(c.opened,1)}`:''}`] : ['code', c.opened.length?`Ran code to read ${list(c.opened)}`:'Ran code']; }
  if (srv==='filesystem' || srv==='pdfs') { if (/list|tree|search|find/.test(act) && !c.opened.length) return ['look', /search|find/.test(act)?'Searched the files':'Looked through the folders']; return ['look', c.opened.length?`Read ${list(c.opened)}`:`Used the ${APP[srv].toLowerCase()} tool: ${words(act)}`]; }
  const wr = /create|update|send|add|set|delete|post|upsert|modify|save|void|submit|manage/.test(act+JSON.stringify(a.action||a.operation||''));
  return [wr?'write':'app', `${wr?'Changed something in':'Looked something up in'} ${APP[srv]||'an app'}: ${words(act||n)}${typeof a.action==='string'?' '+words(a.action):''}`];
}
const RANK = ['plan','look','code','app','write','done'], KIND = {plan:'Planning and picking tools',look:'Reading files',code:'Running code',app:'Looking in an app',write:'Writing or changing something',done:'Handing in'};
function turn(s){
  if (!s.calls.length) return {k:s.say?'done':'plan', t:s.say?'Wrote its final reply':'Thought without acting'};
  const ds = s.calls.map(describe); const k = ds.map(d=>d[0]).sort((a,b)=>RANK.indexOf(b)-RANK.indexOf(a))[0];
  const m = new Map(); ds.forEach(d=>m.set(d[1],(m.get(d[1])||0)+1));
  const all = [...new Set(s.calls.flatMap(c=>c.opened))], reads = ds.every(d=>d[0]==='look') && all.length>1;
  const t = reads ? `Read ${list(all)}` : [...m].slice(0,2).map(([x,n])=>n>1?`${x} (${n} times)`:x).join('. ')+(m.size>2?`. Plus ${m.size-2} more actions`:'');
  return {k, t};
}
const opts = {details:false, ev:false, pick:null};
function stop(){ clearInterval(playing); playing=null; }
const runbar = (r,w,tab) => `<div class="runbar"><h1><a href="#/w/${w.id}" style="color:inherit">${esc(w.title)}</a></h1><label class="small"${runsOf(w.id).length<2?' hidden':''}>Model <select id="msel">${runsOf(w.id).map(x=>`<option value="${x.id}"${x.id===r.id?' selected':''}>${esc(model(x.model).name)}, ${pc(x.reward)}</option>`).join('')}</select></label><span class="grow"></span><div class="seg"><a href="#/w/${w.id}">World</a><a class="${tab==='replay'?'sel':''}" href="#/r/${r.id}/0">Replay</a><a class="${tab==='result'?'sel':''}" href="#/r/${r.id}/result">Result</a>${runsOf(w.id).length>1?`<a href="#/c/${w.id}">Compare</a>`:''}</div></div>`;
// which turns read each file by name
const usesOf = r => r._uses || (r._uses = r.steps.reduce((m,s,n)=>{ new Set(s.calls.flatMap(c=>c.opened)).forEach(p=>(m[p] ||= []).push(n)); return m; }, {}));
function filePanel(r, w, i, s, ev, redraw){
  const uses = usesOf(r), now = [...new Set(s.calls.flatMap(c=>c.opened))], cited = [...new Set(s.calls.flatMap(c=>c.cited||[]))].filter(p=>!now.includes(p));
  const last = p => (uses[p]||[]).filter(n=>n<i).pop();
  const before = w.files.map(f=>f.path).filter(p=>last(p)!=null && !now.includes(p)).sort((a,b)=>last(b)-last(a));
  const unopened = w.files.map(f=>f.path).filter(p=>last(p)==null && !now.includes(p));
  const row = (p, cls, side, folder) => `<button class="frow ${cls}${opts.pick===p?' sel':''}" data-p="${esc(p)}"><i></i><span><b>${esc(base(p)).replace(/_/g,'_<wbr>')}</b>${folder?`<small>${esc(p.split('/').slice(0,-1).join(' / '))}</small>`:''}${opts.ev&&ev.has(p)?'<em>Grading rests on this</em>':''}</span>${side?`<small class="when">${side}</small>`:''}</button>`;
  const kinds = [...new Set(s.calls.filter(c=>!/^(toolbelt|todo|final|code_execution|filesystem|pdfs)/.test(c.name)).map(c=>APP[Object.keys(APP).sort((x,y)=>y.length-x.length).find(k=>c.name.startsWith(k+'_'))]).filter(Boolean))];
  const seen = new Set(s.calls.flatMap(c=>c.named)).size;
  const none = kinds.length ? `No files. It was working in ${kinds.join(' and ')}.` : seen ? `No single file. The output mentions ${seen} file${seen>1?'s':''}, for example in a folder listing or a bulk search.` : cited.length ? 'It read no files.' : 'No files.';
  const group = (id, title, rows, open) => `<details class="fgroup" id="${id}"${(opts[id]??open)?' open':''}><summary>${title}</summary>${rows}</details>`;
  const folds = {}; unopened.forEach(p=>(folds[p.split('/').slice(0,-1).join(' / ')||'Top folder'] ||= []).push(p));
  const cap = opts.allBefore ? 1e9 : 8;
  $('#map').innerHTML = `<h2>Files</h2>
   <div class="fnow${now.length?' has':''}"><h3>${now.length?`Reading in this turn (${now.length})`:'In this turn'}</h3>${now.length?now.map(p=>row(p,'now','',true)).join(''):`<p>${none}</p>`}
    ${cited.length?`<h3 class="cite">Named as a source in what it wrote (${cited.length})</h3>${cited.map(p=>row(p,uses[p]&&uses[p][0]<i?'open':'')).join('')}`:''}</div>
   ${group('fBefore',`Opened earlier (${before.length})`, before.length?before.slice(0,cap).map(p=>row(p,'open',`turn ${last(p)+1}`)).join('')+(before.length>cap?`<button class="linkbtn" id="allb">Show all ${before.length}</button>`:''):'<p class="small soft">None yet.</p>', innerWidth>760)}
   ${group('fNot',`Not opened yet (${unopened.length})`, Object.entries(folds).map(([d,ps])=>`<div class="ffold"><span>${esc(d)}</span>${ps.map(p=>row(p,'')).join('')}</div>`).join(''), false)}
   <label><input type="checkbox" id="ev"${opts.ev?' checked':''}> <span>Mark the ${ev.size} files the grading rests on</span></label>
   <p class="small soft">Based on the file names in its commands. Pick a file to read it and see every turn that used it.</p>`;
  $$('#map .frow').forEach(b=>b.onclick=()=>{opts.pick=b.dataset.p;redraw();});
  $$('#map summary').forEach(b=>b.onclick=()=>{const d=b.parentNode;opts[d.id]=!d.open;});
  $('#ev').onchange=e=>{opts.ev=e.target.checked;redraw();}; const all=$('#allb'); if(all) all.onclick=()=>{opts.allBefore=true;redraw();};
}
async function viewReplay(id, i, mine){
  const r = await load('runs/'+id), w = await load('worlds/'+r.world); if (mine!==seq) return;
  i = Math.max(0, Math.min(r.steps.length-1, i||0)); const go = n => { opts.pick=null; location.hash = `#/r/${id}/${Math.max(0,Math.min(r.steps.length-1,n))}`; };
  const T = r._t || (r._t = r.steps.map(turn)); const ev = new Set(w.rubric.flatMap(c=>c.refs));
  if (!$('#rep') || $('#rep').dataset.id!==id) {
    app().innerHTML = `<div id="rep" data-id="${id}">${runbar(r,w,'replay')}
     <div class="time"><div class="strip" role="group" aria-label="Every turn">${T.map((t,n)=>`<button class="k-${t.k}" data-n="${n}" title="Turn ${n+1}: ${esc(t.t)}" aria-label="Turn ${n+1}: ${esc(t.t)}"></button>`).join('')}</div>
      <div class="ctl"><button class="btn quiet" id="prev">Back</button><button class="btn" id="play">Play</button><button class="btn quiet" id="next">Next</button><b id="where"></b><label class="small"><input type="checkbox" id="det"${opts.details?' checked':''}> Show full details</label><span class="key">${RANK.filter(k=>T.some(t=>t.k===k)).map(k=>`<span><i class="k-${k}"></i>${KIND[k]}</span>`).join('')}</span></div></div>
     <div class="stage"><div class="map" id="map"></div>
      <div class="desk" id="desk"></div><div class="note" id="note"></div></div></div>`;
    $('#msel').onchange = e => { stop(); location.hash = `#/r/${e.target.value}/0`; };
    $$('.strip button').forEach(b=>b.onclick=()=>{stop();$('#play').textContent='Play';go(+b.dataset.n);});
    $('#prev').onclick=()=>go(cur()-1); $('#next').onclick=()=>go(cur()+1);
    $('#play').onclick=e=>{ if(playing){stop();e.target.textContent='Play';} else {e.target.textContent='Pause'; if(cur()>=r.steps.length-1) go(0); playing=setInterval(()=>{ if(cur()>=r.steps.length-1){stop();const p=$('#play'); if(p)p.textContent='Play';} else go(cur()+1); },2600);} };
    $('#det').onchange=e=>{opts.details=e.target.checked;route();};
  }
  const cur = () => +(location.hash.split('/')[3]||0);
  keys = e => { if(e.key==='ArrowRight'){e.preventDefault();go(cur()+1);} if(e.key==='ArrowLeft'){e.preventDefault();go(cur()-1);} };
  const s = r.steps[i], t = T[i], now = new Set(s.calls.flatMap(c=>c.opened));
  const used = opts.pick ? usesOf(r)[opts.pick]||[] : [];
  $$('.strip button').forEach((b,n)=>{b.classList.toggle('on',n===i);b.classList.toggle('past',n<i);b.classList.toggle('uses',used.includes(n));}); $('#where').textContent = `Turn ${i+1} of ${r.steps.length}`; $('#prev').disabled=!i; $('#next').disabled=i===r.steps.length-1;
  filePanel(r, w, i, s, ev, () => { stop(); $('#play').textContent='Play'; route(); });
  // the note: what it did and what it was thinking
  const th = s.think.trim(), short = th.length>620 && !opts.details;
  $('#note').innerHTML = `<p class="did">${esc(t.t)}</p>${th?`<h2>What it was thinking</h2><div class="think">${esc(short?cut(th,560):th)}</div>${short?'<p style="margin-top:8px"><button class="linkbtn" id="more">Read all of it</button></p>':''}`:'<p class="soft">It gave no reasoning for this turn.</p>'}${s.say&&s.calls.length?`<h2 style="margin-top:18px">What it said</h2><div class="think">${esc(s.say)}</div>`:''}${opts.details&&s.out?`<p class="small soft" style="margin-top:14px">${s.out.toLocaleString()} tokens written this turn</p>`:''}`;
  const more=$('#more'); if(more) more.onclick=()=>{$('.think').textContent=th;more.remove();};
  // the desk: the thing it was looking at
  const desk = $('#desk'); desk.innerHTML='';
  const show = p => { const f=w.files.find(f=>f.path===p); const el=document.createElement('div'); el.className='doc'; desk.append(el); showDoc(el, base(p), f.sha, r.first[p]!=null?`First used in turn ${r.first[p]+1}`:'No turn opened this file'); };
  if (opts.pick) { desk.innerHTML=`<p class="useline"><button class="linkbtn" id="unpick">Back to turn ${i+1}</button><span>${used.length?`Read in ${used.length>1?'turns':'turn'} ${used.map(n=>`<a href="#/r/${id}/${n}" data-n="${n}">${n+1}</a>`).join(', ')}`:'The agent never opened this file by name'}</span></p>`; $('#unpick').onclick=()=>{opts.pick=null;route();}; $$('.useline a').forEach(a=>a.onclick=()=>{opts.pick=null;if(+a.dataset.n===i)route();}); return show(opts.pick); }
  const last = i===r.steps.length-1, fin = s.calls.find(c=>c.name==='final_answer');
  if (!s.calls.length || fin) {
    const txt = fin ? (fin.args.answer||fin.args.final_answer||fin.args.text||s.say||JSON.stringify(fin.args,null,1)) : s.say;
    const el=document.createElement('div'); el.className='doc'; el.innerHTML=`<div class="dochead"><b>${last||fin?'Its final reply':'Its message'}</b></div><div class="reply">${md(txt)}</div>${last||fin?`<p style="margin:14px 0 0"><a class="btn" href="#/r/${id}/result">See how it was graded</a></p>`:''}`; desk.append(el); if(!opts.details) return;
  }
  const docs = [...now]; const reads = s.calls.every(c=>/^(filesystem|pdfs)_/.test(c.name));
  const callHtml = c => { const A = c.args.request||c.args.input||c.args, src = A.code||A.command||A.script; const args = typeof src==='string' && !opts.details ? src : typeof src==='string' ? src+'\n\n'+JSON.stringify({...A,code:undefined,command:undefined,script:undefined}) : JSON.stringify(A,null,1);
    const lim = opts.details?1e9:2200, res = opts.details ? c.result : plainOut(c.result); return `<div class="call ${opts.details?'':'mini'}"><h3>${esc(describe(c)[1])}${opts.details?` <code>${esc(c.name)}</code>`:''}</h3>${args!=='{}'?`<pre>${esc(args.slice(0,lim))}${args.length>lim?'\n…':''}</pre>`:''}<div class="out"><h3>What came back</h3><pre>${esc(res.slice(0,lim))||'(nothing)'}${res.length>lim?'\n…':''}</pre>${c.cut&&opts.details?`<p class="small soft">${c.cut.toLocaleString()} more characters aren't shown.</p>`:''}</div></div>`; };
  if (docs.length && !opts.details) {
    const bar=document.createElement('div'); bar.className='sheettabs'; const holder=document.createElement('div'); holder.className='doc';
    const pick=p=>{const f=w.files.find(f=>f.path===p); $$('button',bar).forEach(b=>b.classList.toggle('sel',b.dataset.p===p)); if(f) showDoc(holder,base(p),f.sha,'The agent used this file in this turn');};
    bar.innerHTML=(docs.length>1?docs.slice(0,12).map(p=>`<button data-p="${esc(p)}">${esc(base(p))}</button>`).join(''):'')+(!reads?'<button data-p="">The code and its output</button>':'<button data-p="">What the tool returned</button>');
    desk.append(bar,holder); $$('button',bar).forEach(b=>b.onclick=()=>{ if(b.dataset.p) return pick(b.dataset.p); holder._tag=null; $$('button',bar).forEach(x=>x.classList.toggle('sel',x===b)); holder.innerHTML=s.calls.map(callHtml).join(''); });
    if (docs.length===1) bar.insertAdjacentHTML('afterbegin',`<button data-p="${esc(docs[0])}">The document</button>`), $('button',bar).onclick=()=>pick(docs[0]);
    if (reads) pick(docs[0]); else $('button[data-p=""]',bar).click();
  } else if (s.calls.length && !(fin && !opts.details)) { const el=document.createElement('div'); el.className='doc'; el.innerHTML=s.calls.map(callHtml).join(''); desk.append(el); }
}
// tools wrap their output in JSON: show the text inside, and keep the raw form for "full details"
function plainOut(t){ try { const o = JSON.parse(t); if (o && typeof o==='object' && !Array.isArray(o)) { const x = o.output ?? o.text ?? o.content ?? o.result; if (typeof x==='string') return (o.error?String(o.error)+'\n':'')+x; return JSON.stringify(o,null,1); } } catch(e){} return t; }
const cut = (s,n) => { const x=s.slice(0,n), k=Math.max(x.lastIndexOf('. '),x.lastIndexOf('\n')); return (k>n*.5?x.slice(0,k+1):x).trimEnd()+' …'; };

/* ------------------------------------------------------------ result */
async function viewResult(id, mine){
  const r = await load('runs/'+id), w = await load('worlds/'+r.world); if (mine!==seq) return;
  const V = Object.fromEntries(r.verdicts.map(v=>[v.id,v])); const missed = w.rubric.filter(c=>!V[c.id].met);
  const never = missed.filter(c=>c.refs.length && c.refs.some(p=>r.first[p]==null)).length, saw = missed.filter(c=>c.refs.length && c.refs.every(p=>r.first[p]!=null)).length;
  const none = missed.length-saw-never, parts = [saw&&`${saw} where the agent had opened all the evidence behind it`, never&&`${never} where it hadn't opened at least one of the files`, none&&`${none} with no evidence files listed`].filter(Boolean);
  const evidence = missed.length===1 ? `It missed 1 check. ${saw?'The agent had opened all the evidence behind it':never?"The agent hadn't opened at least one of the files behind it":'The benchmark lists no evidence files for it'}.` : missed.length ? `It missed ${plural(missed.length,'check')}: ${parts.join(', ').replace(/, ([^,]*)$/,' and $1')}.` : 'It met every check.';
  const fin = [...r.steps].reverse().find(s=>s.calls.some(c=>c.name==='final_answer')||(!s.calls.length&&s.say)); const fc = fin && fin.calls.find(c=>c.name==='final_answer'); const reply = fc ? (fc.args.answer||fc.args.final_answer||fc.args.text||fin.say) : fin ? fin.say : '';
  app().innerHTML = `${runbar(r,w,'result')}<div class="wrap"><h1>${r.core_failed?r.core===1?'Missed the one core check':r.core_failed===r.core?`Missed all ${r.core} core checks`:`Missed ${r.core_failed} of ${r.core} core checks`:'Met every core check'}</h1>
   <p class="lead">${esc(w.catch)}</p>
   <div class="sum"><div><b>${pc(r.share,1)}</b><span>${r.met} of ${r.n} checks met, by weight</span></div><span class="op">×</span><div><b>${r.factor}</b><span>${r.core_failed?`penalty for ${plural(r.core_failed,'missed core check')}`:'no core check missed'}</span></div><span class="op">=</span><div><b>${pc(r.reward,1)}</b><span>score from the published grader</span></div><div style="margin-left:auto"><b>${pc(r.strict,1)}</b><span>leaderboard style: zero if any critical check is missed</span></div></div>
   <p class="prose">${evidence} The run took ${r.steps.length} turns and ${mins(r.secs)}, used ${num(r.tokens.in+r.tokens.out)} tokens and cost ₹${r.cost.toFixed(2)}.</p>
   <div class="two"><div><h2>What it handed in</h2><div class="sheettabs" id="outs" style="margin-top:12px">${r.outputs.map((o,n)=>`<button data-n="${n}">${esc(o.name)}</button>`).join('')}<button data-n="r">Its reply</button></div><div class="doc" id="out"></div></div>
   <div><h2>The checks</h2><div class="sheettabs" id="filt" style="margin-top:12px"><button data-f="">All ${r.n}</button><button data-f="0">Missed (${missed.length})</button><button data-f="1">Met (${r.met})</button></div><div id="chks">${w.rubric.map(c=>checkRow(c,V[c.id],r,w)).join('')}</div></div></div></div>`;
  $('#msel').onchange = e => location.hash = `#/r/${e.target.value}/result`;
  const pick = n => { $$('#outs button').forEach(b=>b.classList.toggle('sel',b.dataset.n===n)); if(n==='r'){ $('#out')._tag=null; $('#out').innerHTML=`<div class="reply">${md(reply)||'<p>It gave no final reply.</p>'}</div>`; } else showDoc($('#out'), r.outputs[+n].name, r.outputs[+n].sha); };
  $$('#outs button').forEach(b=>b.onclick=()=>pick(b.dataset.n)); pick(r.outputs.length?'0':'r');
  const filt = f => { $$('#filt button').forEach(b=>b.classList.toggle('sel',b.dataset.f===f)); $$('#chks details').forEach(d=>d.hidden = f!=='' && d.dataset.met!==f); };
  $$('#filt button').forEach(b=>b.onclick=()=>filt(b.dataset.f)); filt(''); scrollTo(0,0);
}

/* ------------------------------------------------------------ compare two runs */
async function viewCompare(id, mine){
  const w = await load('worlds/'+id), rs = await Promise.all(runsOf(id).map(r=>load('runs/'+r.id))); if (mine!==seq) return;
  const row = (n,f) => `<tr><td>${n}</td>${rs.map(r=>`<td class="n">${f(r)}</td>`).join('')}</tr>`;
  const V = rs.map(r=>Object.fromEntries(r.verdicts.map(v=>[v.id,v]))); const diff = w.rubric.filter(c=>new Set(V.map(v=>v[c.id].met)).size>1), same = w.rubric.filter(c=>!diff.includes(c));
  const cell = (r,v) => `<td><span class="${v.met?'met':'miss'}" style="padding:2px 10px">${v.met?'Met':'Missed'}</span></td>`;
  const tb = cs => `<div class="tbl"><table><tr><th>Check</th>${rs.map(r=>`<th>${model(r.model).short}</th>`).join('')}</tr>${cs.map(c=>`<tr><td>${c.core?'<span class="corew">Core check</span> ':''}${esc(c.text)}</td>${rs.map((r,k)=>cell(r,V[k][c.id])).join('')}</tr>`).join('')}</table></div>`;
  app().innerHTML = `<div class="wrap"><p><a href="#/w/${id}">${esc(w.title)}</a></p><h1>The two runs side by side</h1>
   <div class="tbl"><table><tr><th></th>${rs.map(r=>`<th class="n"><a href="#/r/${r.id}/0">${esc(model(r.model).name)}</a></th>`).join('')}</tr>
   ${row('Score from the published grader',r=>`<b>${pc(r.reward,1)}</b>`)}${row('Checks met, by weight',r=>pc(r.share,1))}${row('Core checks missed',r=>`${r.core_failed} of ${r.core}`)}${row('Leaderboard-style score',r=>pc(r.strict,1))}${row('Turns',r=>r.steps.length)}${row('Files opened',r=>`${r.opened} of ${r.files}`)}${row('Time',r=>mins(r.secs))}${row('Tokens',r=>num(r.tokens.in+r.tokens.out))}${row('Cost',r=>'₹'+r.cost.toFixed(2))}</table></div>
   <h2 style="margin-top:36px">${diff.length?`Where they differed (${diff.length})`:'They got the same checks right and wrong'}</h2>${diff.length?tb(diff):''}<h2 style="margin-top:36px">Where they agreed (${same.length})</h2>${tb(same)}</div>`; scrollTo(0,0);
}

/* ------------------------------------------------------------ results and explainer */
const avg = (rs,k) => rs.reduce((a,r)=>a+r[k],0)/rs.length;
const mine1 = () => D.runs.filter(r=>r.model===D.models[0].id);
function fieldTable(){
  const m=new Map(); D.worlds.forEach(w=>{const r=main(w.id); if(r) m.has(w.domain)?m.get(w.domain).push(r):m.set(w.domain,[r]);});
  const row=(n,rs,b)=>`<tr><td>${b?`<b>${n}</b>`:n}</td><td class="n">${rs.length}</td><td class="n"><b>${pc(avg(rs,'reward'),1)}</b></td><td class="n">${pc(avg(rs,'share'),1)}</td><td class="n">${pc(avg(rs,'strict'),1)}</td><td class="n">${rs.filter(r=>!r.core_failed).length} of ${rs.length}</td></tr>`;
  return `<div class="tbl"><table><tr><th>Field</th><th class="n">Runs</th><th class="n">Published grader</th><th class="n">Checks met, by weight</th><th class="n">Leaderboard style</th><th class="n">Met every core check</th></tr>${[...m].sort((a,b)=>avg(b[1],'reward')-avg(a[1],'reward')).map(([k,rs])=>row(esc(k),rs)).join('')}${row('All runs',mine1(),1)}</table></div>`;
}
function spread(){ // one square per run, stacked in ten-point columns
  const cols=Array.from({length:10},()=>[]); mine1().slice().sort((a,b)=>a.reward-b.reward).forEach(r=>cols[Math.min(9,Math.floor(r.reward*10+1e-9))].push(r));
  return `<div class="spread">${cols.map((c,i)=>`<div><div class="stack">${c.map(r=>`<a href="#/r/${r.id}/result" class="${r.core_failed?'':'ok'}" title="${esc(D.worlds.find(w=>w.id===r.world).title)}: ${pc(r.reward)}" aria-label="${esc(D.worlds.find(w=>w.id===r.world).title)}: ${pc(r.reward)}"></a>`).join('')}</div><span>${i*10}${i===9?' to 100%':''}</span></div>`).join('')}</div><p class="small soft">Each square is one run, placed by its final score. Green runs met every core check. Pick one to open it.</p>`;
}
const sortBy = {k:'reward', up:false};
function allRuns(){
  const v={title:r=>D.worlds.find(w=>w.id===r.world).title.toLowerCase(), domain:r=>D.worlds.find(w=>w.id===r.world).domain}; const f=v[sortBy.k]||(r=>r[sortBy.k]);
  const rs=mine1().slice().sort((a,b)=>{const x=f(a),y=f(b); return (x<y?-1:x>y?1:0)*(sortBy.up?1:-1);});
  const th=(k,n,c)=>`<th${c?' class="n"':''} aria-sort="${sortBy.k===k?(sortBy.up?'ascending':'descending'):'none'}"><button data-k="${k}">${n}${sortBy.k===k?(sortBy.up?' ↑':' ↓'):''}</button></th>`;
  return `<div class="tbl sortable"><table><tr>${th('title','Request')}${th('domain','Field')}${th('reward','Score',1)}${th('share','Checks met',1)}${th('core_failed','Core missed',1)}${th('steps','Turns',1)}${th('cost','Cost',1)}</tr>${rs.map(r=>{const w=D.worlds.find(w=>w.id===r.world); return `<tr><td><a href="#/r/${r.id}/result">${esc(w.title)}</a></td><td>${esc(w.domain)}</td><td class="n"><b>${pc(r.reward)}</b></td><td class="n">${pc(r.share)}</td><td class="n">${r.core_failed} of ${r.core}</td><td class="n">${r.steps}</td><td class="n">₹${r.cost.toFixed(2)}</td></tr>`;}).join('')}</table></div>`;
}
function pairs(){
  const o=D.models[1]; if(!o) return ''; const ps=D.runs.filter(r=>r.model===o.id).map(r=>[r,main(r.world)]).filter(p=>p[1]);
  return `<div class="tbl"><table><tr><th>Request</th><th class="n">${esc(D.models[0].short)}</th><th class="n">${esc(o.short)}</th></tr>${ps.map(([b,a])=>`<tr><td><a href="#/c/${a.world}">${esc(D.worlds.find(w=>w.id===a.world).title)}</a></td><td class="n"><b>${pc(a.reward)}</b></td><td class="n"><b>${pc(b.reward)}</b></td></tr>`).join('')}<tr><td><b>Average of these ${ps.length}</b></td><td class="n"><b>${pc(avg(ps.map(p=>p[1]),'reward'),1)}</b></td><td class="n"><b>${pc(avg(ps.map(p=>p[0]),'reward'),1)}</b></td></tr></table></div>`;
}
function facts(){ const rs=mine1(), m=D.models[0]; return `<p class="prose">${rs.length} runs, one per request. On average a run took ${Math.round(m.steps)} turns and ${mins(m.secs)}, used ${num(m.tokens)} tokens and cost ₹${m.cost.toFixed(2)}. All of them together cost ₹${Math.round(rs.reduce((a,r)=>a+r.cost,0)).toLocaleString()}, not counting the judge.</p>`; }
function ranText(){ const n=mine1().length, t=D.worlds.length; return n>=t?`one run on each of the ${t} public tasks`:`one run each on ${n} of the ${t} public tasks so far`; }
function viewResults(){
  app().innerHTML = `<div class="wrap"><h1>Our results</h1><p class="lead">${esc(D.models[0].name)}, ${ranText()}. A second run could land differently, so read single scores as examples and the averages as rough.</p>${facts()}
   <h2 style="margin-top:36px">How the scores spread</h2>${spread()}<h2 style="margin-top:40px">By field</h2>${fieldTable()}<h2 style="margin-top:40px">Every run</h2><div id="all">${allRuns()}</div>
   ${D.models[1]?`<h2 style="margin-top:40px">An older release on the same tasks</h2><p class="prose">Before running everything, we also tried ${esc(D.models[1].name)} on a few tasks. Too few to say which release is better.</p>${pairs()}`:''}</div>`;
  const bind=()=>$$('#all th button').forEach(b=>b.onclick=()=>{ const k=b.dataset.k; if(sortBy.k===k) sortBy.up=!sortBy.up; else {sortBy.k=k; sortBy.up=k==='title'||k==='domain';} $('#all').innerHTML=allRuns(); bind(); $(`#all [data-k=${sortBy.k}]`).focus(); }); bind(); scrollTo(0,0);
}
function viewHow(at){
  if (!$('.how')) { app().innerHTML = `<div class="wrap how">${$('#tpl-explainer').innerHTML}</div>`;
    const fill = {facts, spread, fields:fieldTable, board:()=>`<div class="tbl"><table><tr><th>Model</th><th class="n">Rubric score</th><th class="n">Plain average</th><th class="n">Cost per run</th></tr>${D.leaderboard.map(l=>`<tr><td>${esc(l.model)}</td><td class="n"><b>${l.strict}%</b></td><td class="n">${l.mean?l.mean+'%':'not reported'}</td><td class="n">${l.cost?'$'+l.cost.toFixed(2):'not reported'}</td></tr>`).join('')}</table></div>`};
    $$('[data-n=ran]').forEach(e=>e.textContent=ranText());
    $$('[data-n=firms]').forEach(e=>e.textContent=new Set(D.worlds.map(w=>w.company)).size);
    $$('[data-fill]').forEach(e=>e.innerHTML=fill[e.dataset.fill]());
    const a=$('#tr1'), b=$('#tr2'), o=$('#tro'); if(a){ const f=()=>{const k=+b.value, c=[1,.75,.55,.35][Math.min(k,3)]; $('#tr1v').textContent=a.value+'%'; $('#tr2v').textContent=k; o.textContent=(a.value*c).toFixed(1)+'%'; $('#tros').textContent=k?'0%':a.value+'%';}; a.oninput=b.oninput=f; f(); }
  }
  const el = at && document.getElementById(at); el ? el.scrollIntoView() : scrollTo(0,0);
}
init();
