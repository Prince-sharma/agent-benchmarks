/* ------------------------------------------------------------ the worlds: home page */
const KN = {doc:['Documents','Document'], mail:['Emails, letters and memos','Email, letter or memo'], sheet:['Spreadsheets','Spreadsheet'], slides:['Slides','Slides']}, KC = {d:'doc',m:'mail',g:'sheet',p:'slides'};
const ICON = {doc:'<path d="M3.5 1.5h6l3 3v10h-9z"/><path d="M5.5 7.5h5M5.5 10h5M5.5 12.500h3"/>', mail:'<path d="M1.5 3.500h13v9h-13z"/><path d="M1.5 4l6.500 5 6.500-5"/>', sheet:'<path d="M2.500 2.500h11v11h-11z"/><path d="M2.500 6h11M2.500 9.700h11M6.500 2.500v11"/>', slides:'<path d="M1.500 3h13v8h-13z"/><path d="M8 11v3M5 14h6M4 8l2.500-2 2 1.500L12 5"/>', app:'<path d="M2 2h5v5H2zM9 2h5v5H9zM2 9h5v5H2zM9 9h5v5H9z"/>'};
const icon = k => `<svg class="ic ic-${k}" viewBox="0 0 16 16" aria-hidden="true">${ICON[k]}</svg>`;
const coOf = id => D.companies.find(c=>c.tasks.includes(id)), task = id => D.worlds.find(w=>w.id===id);
const nice = p => { const n = base(p).replace(/\.\w+$/,'').replace(/(\d)_(\d\d)(?![\d-])/g,'$1 to $2').replace(/_/g,' '), up = p.split('/').at(-2); return n==='README' && up ? `README for ${up.replace(/_/g,' ')}` : n; };
const niceH = p => esc(nice(p)).replace(/\d{2,4}-\d{2}(-\d{2,4})?/g,'<span class="nb">$&</span>'); // keep dates on one line
const enc = p => p.split('/').map(encodeURIComponent).join('/');
const and = a => a.join(', ').replace(/, ([^,]*)$/,' and $1');
const big = rs => rs.filter(r=>!/^(Other folders|Top level)$/.test(r[0])).slice(0,5);
let findQ = '';
function viewWorlds(){
  const kinds = Object.entries(KN).map(([k,n])=>`<span><i class="s-${k}"></i>${n[0]}</span>`).join('');
  app().innerHTML = `<div class="wrap wide"><h1>${D.companies.length} worlds to look around</h1>
   <p class="lead">Each world is one made-up company, frozen on one day, with everything its staff have on file. There are ${D.worlds.length} requests for work, and most take something for granted that the files don't support.</p>
   <div class="find"><input type="search" id="hq" placeholder="Find a company, a request or a file" aria-label="Find a company, a request or a file" value="${esc(findQ)}"><span class="key small">${kinds}</span></div>
   <div id="hits"></div></div>`;
  const draw = () => {
    const q = findQ.trim().toLowerCase(), has = s => s.toLowerCase().replace(/_/g,' ').includes(q);
    const reqs = q ? D.worlds.filter(w=>has(w.title+' '+w.ask+' '+w.domain)) : [];
    const cs = D.companies.filter(c=>!q||has([c.name,c.what,c.brief,c.company,c.names].join(' ')));
    $('#hits').innerHTML = (reqs.length?`<h2 class="hh">${plural(reqs.length,'request')}</h2><ul class="reqhits">${reqs.slice(0,12).map(w=>`<li><a href="#/w/${coOf(w.id).slug}/${w.id}">${esc(w.title)}</a> <span class="small soft">${esc(coOf(w.id).name)}</span></li>`).join('')}</ul>${reqs.length>12?`<p class="small soft">${reqs.length-12} more. Type a little more to narrow it down.</p>`:''}`:'')
     + (q&&cs.length?`<h2 class="hh">${plural(cs.length,'world')}</h2>`:'')
     + `<div class="worlds">${cs.map(c=>{ const nf=c.rooms.reduce((a,r)=>a+r[1].length,0), ran=c.tasks.filter(main).length; return `<a class="wcard" href="#/w/${c.slug}"><span class="mini">${big(c.rooms).map(([n,k])=>`<span><em>${esc(n)}</em><span aria-hidden="true">${[...k].sort().map(x=>`<i class="s-${KC[x]}"></i>`).join('')}</span></span>`).join('')}${c.rooms.length>5?`<span class="morer">and ${c.rooms.length-5} more groups of files</span>`:''}</span><h2>${esc(c.name)}</h2><span class="what">${esc(c.what)}</span><span class="br">${esc(c.brief)}</span><span class="small soft">${plural(c.tasks.length,'request')}${ran<c.tasks.length?` (${ran||'none'} run so far)`:''}, ${nf} files${c.apps.length?`, ${c.apps.length} live apps`:''}</span></a>`; }).join('')}</div>`
     + (!cs.length&&!reqs.length?'<p>Nothing matches. Try a shorter word.</p>':'');
  };
  $('#hq').oninput = e => { findQ = e.target.value; draw(); }; draw(); scrollTo(0,0);
}

/* ------------------------------------------------------------ inside one world */
const W = {slug:'', q:'', kind:'', only:false, page:0, top:0};
// links written before worlds were grouped by company: #/w/<request>/files/<path>
function oldLink(id, b, c){
  const to = b==='files'&&c.length ? '/file/'+c.join('/') : b==='checks' ? '/checks' : b&&APP[b]&&b!=='files' ? '/app/'+b : '';
  location.replace(`#/w/${coOf(id).slug}/${id}${to}`);
}
async function viewCo(slug, t, mode, rest, mine){
  const c = D.companies.find(c=>c.slug===slug), w = t==='all' ? null : task(t); if (!c || (t!=='all'&&!c.tasks.includes(t))) throw Error('no such world');
  const d = await load('co/'+slug); if (mine!==seq) return;
  if (W.slug!==slug) Object.assign(W,{slug,t,q:'',kind:'',only:false,page:0,top:0});
  const at = `#/w/${slug}/${t}`, fresh = !$('#co')||$('#co').dataset.slug!==slug, wasMap = $('#co')?.dataset.mode==='';
  if (fresh) {
    app().innerHTML = `<div id="co" data-slug="${slug}"><div class="cohead"><p class="small crumbs"><a href="#/">All worlds</a><label>Go to <select id="jump">${D.companies.map(x=>`<option value="${x.slug}"${x.slug===slug?' selected':''}>${esc(x.name)}</option>`).join('')}</select></label></p><h1>${esc(c.name)}</h1><p class="cw">${esc(c.what)}. It is <b>${day(c.as_of)}</b>.</p><p class="cb">${esc(c.brief)}</p></div><div class="cobody"><aside id="rail" aria-label="Requests"></aside><section id="main"></section></div></div>`;
    $('#jump').onchange = e => location.hash = '#/w/'+e.target.value; scrollTo(0,0);
  }
  const moved = W.t!==t; if (moved) { W.t=t; W.top=0; }
  const el = $('#co'); if (wasMap && mode && !fresh) W.top = scrollY;
  el.dataset.mode = mode; el.classList.toggle('reading', !!mode); el.classList.toggle('picked', !!w);
  rail(c, d, w, mode);
  if (mode==='file') return readFile(c, d, w, rest, at);
  if (mode==='app') return readApp(c, d, w, rest, at, mine);
  if (mode==='checks' && w) { const full = await load('worlds/'+t); if (mine!==seq) return;
    $('#main').innerHTML = `<p class="back"><a href="${at}">Back to all the files</a></p><h2>How this request is graded</h2><p class="prose" style="margin-top:8px">These are the benchmark's own ${full.rubric.length} checks, written by a professional in this field. The agent never sees them. Weights add up to 100%. Missing one core check cuts the whole score by a quarter, two by almost half, three or more by two thirds.</p>${full.rubric.map(x=>checkRow(x,null,null,full)).join('')}`; return toMain(); }
  drawMap(c, d, w, at);
  if (moved) toMain(); else if (!fresh && !wasMap) scrollTo(0, W.top);
}
const toMain = () => { const y = $('.cobody').getBoundingClientRect().top+scrollY; if (scrollY>y || innerWidth<900) scrollTo(0,y-8); };
const runFor = (d,w) => { const r = w && main(w.id); return r && {...r, set:new Set(d.opened[r.id])}; };

function rail(c, d, w, mode){
  const el = $('#rail'); if (el.dataset.t===(w?w.id:'all') && el.innerHTML) { if (w) $('#tochecks')?.classList.toggle('sel',mode==='checks'); return; } el.dataset.t = w?w.id:'all'; el.scrollTop = 0;
  if (!w) return el.innerHTML = `<h2>${plural(c.tasks.length,'request')}</h2><p class="small soft">Pick one to see which files matter for it.</p><ul class="reqs">${c.tasks.map(id=>{const x=task(id), r=main(id); return `<li><a href="#/w/${c.slug}/${id}"><b>${esc(x.title)}</b><span class="small soft">${esc(x.domain)}</span>${r?`<span class="pill">${pc(r.reward)}</span>`:''}</a></li>`;}).join('')}</ul>${c.tasks.some(main)?`<p class="small soft">The percentage is the score of our ${esc(D.models[0].name)} run. No percentage means it hasn't run yet.</p>`:`<p class="small soft">None of these has run yet.</p>`}`;
  const i = c.tasks.indexOf(w.id), rs = runsOf(w.id), go = n => `#/w/${c.slug}/${c.tasks[(n+c.tasks.length)%c.tasks.length]}`;
  el.innerHTML = `<p class="small railnav"><a href="#/w/${c.slug}">All ${plural(c.tasks.length,'request')}</a>${c.tasks.length>1?`<span><a href="${go(i-1)}">Previous</a> <a href="${go(i+1)}">Next</a></span>`:''}</p>
   <h2>${esc(w.title)}</h2><p class="small soft">${esc(w.domain)}. The agent has to produce: ${esc(/^(A|An|The) /.test(w.makes)?w.makes[0].toLowerCase()+w.makes.slice(1):w.makes)}.</p>
   <div class="acts">${rs.map(r=>`<a class="btn" href="#/r/${r.id}/0">Replay${rs.length>1?' '+model(r.model).short:' the run'} (${pc(r.reward)})</a>`).join('')}${rs.length>1?`<a class="btn quiet" href="#/c/${w.id}">Compare</a>`:''}${rs.length?'':'<p class="small soft">No agent has run this one yet.</p>'}</div>
   <h3>The request, word for word</h3><p class="txt">${esc(w.prompt)}</p>
   <p class="rl"><button class="btn quiet" id="reveal" aria-expanded="false">Show the catch</button> <a id="tochecks" href="#/w/${c.slug}/${w.id}/checks">See the ${w.n_criteria} checks</a></p><div id="catch"></div>`;
  $('#reveal').onclick = e => { const on = !$('#catch').innerHTML; e.target.textContent = on?'Hide the catch':'Show the catch'; e.target.setAttribute('aria-expanded',on); $('#catch').innerHTML = on?`<div class="catch"><p>${esc(w.catch)}</p>${w.trap?`<p><b>The easy mistake.</b> ${esc(w.trap)}</p>`:''}</div>`:''; };
}

// a file can be missing from one request's world, or have its own version there
const inWorld = (f,w) => !w || !f.only || f.only.includes(w.id);
function fileRow(p, f, w, r, at){
  const ev = w && f.refs.includes(w.id), op = r && r.set.has(p);
  return `<li class="${ev?'ev':''}${w&&!ev?' dim':''}"><a href="${at}/file/${enc(p)}" title="${esc(p)}">${icon(f.k)}<span>${niceH(p)}${ev?'<span class="sr"> (evidence)</span>':''}</span>${op?'<i class="op" title="The agent opened this file"><span class="sr"> (opened by the agent)</span></i>':''}</a></li>`;
}
function drawMap(c, d, w, at){
  const r = runFor(d,w), all = Object.entries(d.files).filter(([,f])=>inWorld(f,w)), ev = w ? all.filter(([,f])=>f.refs.includes(w.id)) : [];
  const cnt = k => all.filter(([,f])=>f.k===k).length, seen = r ? ev.filter(([p])=>r.set.has(p)).length : 0;
  $('#main').innerHTML = `<div class="tools"><input type="search" id="q" placeholder="Search inside all ${all.length} files" aria-label="Search file names and the words inside them" value="${esc(W.q)}"><div class="kinds" role="group" aria-label="Kind of file"><button data-k="">All</button>${Object.keys(KN).filter(cnt).map(k=>`<button data-k="${k}">${icon(k)}${KN[k][0]} <span class="soft">${cnt(k)}</span></button>`).join('')}</div></div>
   ${w?`<div class="evbar"><p><b class="evk">${ev.length} of ${all.length} files</b> hold the evidence the grader checks against.${r?` The agent opened ${seen===ev.length?'all of them':seen+' of those'}, and ${r.set.size} files in all, each marked <i class="op"></i>`:''}</p><label><input type="checkbox" id="only"${W.only?' checked':''}> Show only the evidence</label></div>`:''}
   <div id="map"></div>`;
  const draw = async () => {
    $$('.kinds button').forEach(b=>{b.classList.toggle('sel',b.dataset.k===W.kind);b.setAttribute('aria-pressed',b.dataset.k===W.kind);});
    const q = W.q.trim(); if (q.length>1) return results(c, d, w, r, at, q);
    const ok = p => { const f=d.files[p]; return inWorld(f,w)&&(!W.kind||f.k===W.kind)&&(!(w&&W.only)||f.refs.includes(w.id)); };
    const rs = d.rooms.map(x=>({...x,files:x.files.filter(ok)})).filter(x=>x.files.length);
    $('#map').innerHTML = (!w&&!W.kind?`<h2 class="mh">Start here</h2><div class="start">${d.start.map(p=>{const f=d.files[p]; return `<a href="${at}/file/${enc(p)}">${/\.(pdf|docx|pptx)$/i.test(p)?`<img src="data/img/${f.h}-1.webp" alt="" loading="lazy">`:`<span class="noimg">${icon(f.k)}</span>`}<span>${esc(nice(p))}</span></a>`;}).join('')}</div><h2 class="mh">Everything on file</h2>`:'')
     + `<div class="rooms">${rs.map(x=>`<section><h3>${esc(x.name)} <span class="soft">${x.files.length}</span></h3>${x.in?`<p class="in">in ${esc(x.in)}</p>`:''}<ul>${x.files.map(p=>fileRow(p,d.files[p],w,r,at)).join('')}</ul></section>`).join('')||'<p>No file fits both filters. <button class="linkbtn" id="clr">Show all files</button></p>'}</div>`
     + (c.apps.length&&!W.kind&&!(w&&W.only)?`<h2 class="mh">Live apps</h2><p class="small soft">The agent can also look things up and make changes in these. You can read their records as they stood before it started.</p><div class="apps">${c.apps.map(a=>`<a href="${at}/app/${a}">${icon('app')}<b>${APP[a]||a}</b></a>`).join('')}</div>`:'');
    const clr=$('#clr'); if (clr) clr.onclick=()=>{W.kind='';W.only=false;drawMap(c,d,w,at);};
  };
  let wait; $('#q').oninput = e => { W.q=e.target.value; clearTimeout(wait); wait=setTimeout(draw,140); };
  $$('.kinds button').forEach(b=>b.onclick=()=>{W.kind=b.dataset.k;draw();}); if ($('#only')) $('#only').onchange=e=>{W.only=e.target.checked;draw();};
  draw();
}
async function results(c, d, w, r, at, q){
  const T = await load('text/'+c.slug); if (W.q.trim()!==q || !$('#map') || W.slug!==c.slug) return;
  const lq = q.toLowerCase(), sq = lq.replace(/\s/g,''), hits = [];
  for (const [p,f] of Object.entries(d.files)) {
    if (!inWorld(f,w)||(W.kind&&f.k!==W.kind)||(w&&W.only&&!f.refs.includes(w.id))) continue;
    const named = nice(p).toLowerCase().includes(lq); let n=0, pg=-1, sn='';
    T[p].forEach((x,i)=>{ const l=x.toLowerCase(); let k=l.indexOf(lq), first=k; while(k>=0){n++;k=l.indexOf(lq,k+lq.length);} if (first>=0&&pg<0){pg=i; const a=Math.max(0,first-70); sn=`${a?'…':''}${esc(x.slice(a,first))}<mark>${esc(x.slice(first,first+q.length))}</mark>${esc(x.slice(first+q.length,first+q.length+110))}…`;}
      if (first<0&&pg<0&&f.k==='slides'&&sq.length>3&&l.replace(/\s/g,'').includes(sq)) {pg=i;n++;} }); // slide text comes out with stray spaces inside words
    if (named||n) hits.push({p,f,named,n,pg,sn});
  }
  hits.sort((a,b)=>b.named-a.named||b.n-a.n);
  $('#map').innerHTML = `<p role="status" class="found">${hits.length?`${plural(hits.length,'file')} with “${esc(q)}” in the name or the text.`:`No file has “${esc(q)}” in its name or text${W.kind||W.only?', with these filters':''}.`}${c.apps.length?' Records in the live apps aren\'t searched here.':''}</p><ul class="hits">${hits.map((h,i)=>`<li class="${w&&h.f.refs.includes(w.id)?'ev':''}"><a href="${at}/file/${enc(h.p)}" data-i="${i}">${icon(h.f.k)}<span><b>${niceH(h.p)}</b><span class="small soft">${esc(h.p.split('/').slice(0,-1).join(' / ').replace(/_/g,' '))}${h.n?`. ${h.n===1?'Found once':`Found ${h.n} times`}${h.pg>0?`, first on ${h.f.k==='sheet'?'sheet':h.f.k==='slides'?'slide':'page'} ${h.pg+1}`:''}`:''}</span>${h.sn?`<span class="sn">${h.sn}</span>`:''}</span></a></li>`).join('')}</ul>`;
  $$('.hits a').forEach(a=>a.onclick=()=>{W.page=Math.max(0,hits[+a.dataset.i].pg);});
}

function readFile(c, d, w, p, at){
  const f = d.files[p]; if (!f) return $('#main').innerHTML = `<p class="back"><a href="${at}">Back to all the files</a></p><p>This world has no file at that address.</p>`;
  const r = runFor(d,w), ev = w && f.refs.includes(w.id), own = w && f.alt && f.alt[w.id], page = W.page; W.page = 0;
  const order = d.rooms.flatMap(x=>x.files).filter(x=>inWorld(d.files[x],w)&&(!ev||d.files[x].refs.includes(w.id))), i = order.indexOf(p), link = x => `${at}/file/${enc(x)}`;
  const uses = f.refs.map(task), notes = [];
  if (w&&!inWorld(f,w)) notes.push('This file isn\'t in the world for this request. It was added for another one.');
  if (own) notes.push('This request has its own version of this file. The other requests here see a different one.');
  if (!w&&f.alt) notes.push(`This is the usual version. ${and(Object.keys(f.alt).map(id=>`<a href="#/w/${c.slug}/${id}/file/${enc(p)}">${esc(task(id).title)}</a>`))} ${Object.keys(f.alt).length>1?'have their':'has its'} own.`);
  if (!w&&f.only) notes.push(`Only in the world for ${and(f.only.map(id=>`<a href="#/w/${c.slug}/${id}">${esc(task(id).title)}</a>`))}.`);
  $('#main').innerHTML = `<div class="rbar"><a class="btn quiet" href="${at}">Back to all the files</a><span class="grow"></span><span class="small soft">${ev?'Evidence':'File'} ${i+1} of ${order.length}</span>${i>0?`<a class="btn quiet" href="${link(order[i-1])}">Previous</a>`:''}${i<order.length-1?`<a class="btn quiet" href="${link(order[i+1])}">Next</a>`:''}</div>
   <h2 class="ft">${icon(f.k)}${niceH(p)}</h2><p class="small soft">${esc(p.replace(/_/g,' ').split('/').slice(0,-1).join(' / ')||'Top level')}. ${esc(p.split('.').pop().toUpperCase())} file.</p>
   <p class="uses">${ev?'<b class="evk">Evidence for this request.</b> ':''}${r?(r.set.has(p)?'<i class="op"></i> The agent opened it. ':'The agent never opened it. '):''}${uses.length?`${w&&ev?(uses.length>1?'Also evidence for ':''):'Evidence for '}${and(uses.filter(x=>!w||x.id!==w.id).map(x=>`<a href="#/w/${c.slug}/${x.id}/file/${enc(p)}">${esc(x.title)}</a>`))}${uses.length>(w&&ev?1:0)?'.':''}`:'No request\'s grading rests on this file.'}</p>
   ${notes.map(n=>`<p class="vnote">${n}</p>`).join('')}<div class="doc" id="doc"><p class="soft">Opening…</p></div>`;
  showDoc($('#doc'), base(p), own||f.h, '', page).then(()=>{ if (!page && $('#doc')) toMain(); });
  keys = e => { if (e.target.closest('.sheet')) return; if (e.key==='ArrowRight'&&i<order.length-1) location.hash=link(order[i+1]); if (e.key==='ArrowLeft'&&i>0) location.hash=link(order[i-1]); if (e.key==='Escape') location.hash=at; };
}

/* the records inside a business app */
function appItems(d, a){
  const who = Object.fromEntries((d.users||[]).filter(u=>u.id).map(u=>[u.id,u.real_name||u.name])), items=[];
  if (a==='gmail') return d.mailboxes.flatMap(m=>(m.threads||[]).map(t=>({g:m.emailAddress,n:(t.messages||[])[0]?.subject||'(no subject)',h:()=>(t.messages||[]).map(x=>`<div class="mail"><p class="small soft">From ${esc(x.from)}${x.to?` to ${esc([].concat(x.to).join(', '))}`:''}${x.date?`, ${esc(String(x.date).slice(0,16).replace('T',' '))}`:''}</p><pre>${esc(x.body||x.bodyText||x.text||JSON.stringify(x,null,1))}</pre>${(x.attachments||[]).map(f=>`<p class="small soft">Attached: ${esc(f.filename)}</p>`).join('')}</div>`).join('')})));
  if (a==='slack_mcp') return d.channels.map(c=>({g:'Channels',n:'#'+(c.name||c.id),h:()=>`<p class="small soft">${esc(c.purpose||c.topic||'')}</p>`+((d.messages||[]).filter(m=>m.channel_id===c.id).map(m=>`<div class="mail"><p><b>${esc(who[m.user_id]||m.user_id)}</b> <span class="small soft">${esc((m.created_at||'').slice(0,16).replace('T',' '))}</span></p><pre>${esc(m.text)}</pre></div>`).join('')||'<p>No messages in this channel.</p>')}));
  if (a==='google_calendar') return d.calendars.flatMap(c=>(c.events||[]).map(e=>({g:c.name,n:`${String(e.start_time).slice(0,10)} ${e.summary}`,h:()=>rec(e)})));
  for (const [k,v] of Object.entries(d)) if (Array.isArray(v) && typeof v[0]==='object') v.forEach((x,i)=>items.push({g:k.replace(/_/g,' '),n:label(x,i),h:()=>rec(x)})); else if (v && typeof v==='object') items.push({g:'Settings',n:k.replace(/_/g,' '),h:()=>rec(v)});
  return items;
}
async function readApp(c, d, w, rest, at, mine){
  const [a,n] = rest.split('/'), ref = w ? d.apps[w.id] : d.apps[c.tasks.find(t=>d.apps[t])]; if (!ref) return $('#main').innerHTML='<p>This world has no live apps.</p>';
  const all = await load('apps/'+ref); if (mine!==seq) return;
  const items = all[a] ? appItems(all[a],a) : [], differ = !w && new Set(Object.values(d.apps)).size>1, groups = [...new Set(items.map(x=>x.g))];
  if ($('#al')?.dataset.a!==ref+a) {
    $('#main').innerHTML = `<div class="rbar"><a class="btn quiet" href="${at}">Back to all the files</a></div><div class="sheettabs apptabs">${c.apps.map(x=>`<a href="${at}/app/${x}" class="${x===a?'sel':''}">${APP[x]||x}</a>`).join('')}</div>
     <p class="small soft">${plural(items.length,'record')}, as they stood before the agent started.${differ?' Some requests start with slightly different records. Pick a request first to see its own.':''}</p>
     <div class="split"><div class="list"><input type="search" placeholder="Find a record in ${esc(APP[a]||a)}" aria-label="Find a record"><div id="al" data-a="${ref+a}"></div></div><div class="doc" id="doc"></div></div>`;
    const draw = q => { $('#al').innerHTML = groups.map(g=>{ const xs=items.map((x,i)=>[x,i]).filter(([x])=>x.g===g&&(x.n+x.g).toLowerCase().includes(q)); return xs.length?`<details${groups.length<4||q||g===items[+n]?.g?' open':''}><summary>${esc(g[0].toUpperCase()+g.slice(1))} <span class="soft">${xs.length}</span></summary>${xs.map(([x,i])=>`<a href="${at}/app/${a}/${i}" data-i="${i}">${esc(x.n)}</a>`).join('')}</details>`:''; }).join('')||'<p class="soft">Nothing matches.</p>'; mark(); };
    const mark = () => $$('#al a').forEach(x=>x.classList.toggle('sel',x.getAttribute('href')===location.hash)); $('.list input').oninput = e => draw(e.target.value.toLowerCase()); draw(''); toMain();
  }
  $$('#al a').forEach(x=>x.classList.toggle('sel',x.dataset.i===n));
  const x = items[+n]; $('#doc').innerHTML = n!=null&&x ? `<div class="dochead"><b>${esc(x.n)}</b></div>${x.h()}` : '<p class="soft">Pick a record to read it here.</p>'; $('#doc').scrollTop = 0;
}
