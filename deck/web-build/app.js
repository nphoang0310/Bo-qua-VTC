{
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const $=id=>document.getElementById(id);

/* ---------- slides and scaling ---------- */
const frames=[...document.querySelectorAll('.frame')];
const stage=$('stage');
function fit(){const k=Math.min(innerWidth/1920,innerHeight/1080);document.documentElement.style.setProperty('--k',k)}
fit();addEventListener('resize',fit);
let cur=0;
function go(i,push=true){
  i=Math.max(0,Math.min(frames.length-1,i));
  frames.forEach((f,j)=>{f.classList.toggle('on',j===i);f.setAttribute('aria-hidden',j===i?'false':'true');f.inert=j!==i});
  cur=i;$('count').textContent=`${i+1} / ${frames.length}`;
  $('prog').style.width=((i+1)/frames.length*100)+'%';
  $('prev').disabled=i===0;$('next').disabled=i===frames.length-1;
  const sec=frames[i].querySelector('section');
  $('noteBtn').hidden=!sec.classList.contains('ask');
  if(!sec.classList.contains('ask'))closeNote();else if(notePanelOpen)openNote();
  updNoteBtn();
  if(push)history.replaceState(null,'','#'+sec.id);
  if(sec.id==='results'||sec.id==='history')renderResults();
}
$('prev').onclick=()=>go(cur-1);$('next').onclick=()=>go(cur+1);
addEventListener('keydown',e=>{
  if(e.target.matches('textarea,input,select'))return;
  if(['ArrowRight','PageDown'].includes(e.key)||(e.key===' '&&!e.target.closest('.opt,button,.gbx'))){e.preventDefault();go(cur+1)}
  else if(['ArrowLeft','PageUp'].includes(e.key)){e.preventDefault();go(cur-1)}
  else if(e.key==='Home')go(0);else if(e.key==='End')go(frames.length-1);
});
let tx=null;
stage.addEventListener('touchstart',e=>{tx=e.touches[0].clientX},{passive:true});
stage.addEventListener('touchend',e=>{if(tx==null)return;const dx=e.changedTouches[0].clientX-tx;if(Math.abs(dx)>60)go(cur+(dx<0?1:-1));tx=null},{passive:true});
addEventListener('hashchange',()=>{const i=frames.findIndex(f=>'#'+f.querySelector('section').id===location.hash);if(i>=0&&i!==cur)go(i,false)});

/* ---------- questions read from the slides ---------- */
const QS={},QORDER=[],GROUPS=[];
document.querySelectorAll('section.ask').forEach(sec=>{
  const g={id:sec.id.replace(/^ask-/,''),title:(sec.querySelector('h2')?.textContent||'').trim(),qs:[]};
  sec.querySelectorAll('.q[data-k]').forEach(q=>{
    const k=q.dataset.k,qt=q.querySelector('.qt');
    const hint=(qt?.querySelector('.hint')?.textContent||'').toLowerCase();
    let title=qt?qt.cloneNode(true):null;if(title){title.querySelectorAll('.hint').forEach(h=>h.remove());title=title.textContent.trim()}
    const multi=!/chọn một\)/.test(hint)||/nhiều/.test(hint);
    const max=/tối đa hai/.test(hint)?2:/tối đa ba/.test(hint)?3:/tối đa bốn/.test(hint)?4:0;
    const opts={};q.querySelectorAll('.opt').forEach(o=>{opts[o.dataset.o]=o.textContent.trim();
      o.setAttribute('role','button');o.tabIndex=0;o.setAttribute('aria-pressed','false')});
    QS[k]={k,title,multi,max,opts,group:g.id};QORDER.push(k);g.qs.push(k);
  });
  GROUPS.push(g);
});
const NOTEMAP={factors:'p1',roles:'p1',layers:'p1',map:'p2',tiers:'p2',boxes:'p3',styles:'p3',asia:'p3',colors:'p3',lang:'p4',items:'p4',venn:'p4',pers:'p4'};
/* answers given before the questions were merged */
function migrate(d){
  if(!d||!d.answers)return d;const a=d.answers;const add=(k,v)=>{if(!QS[k])return;a[k]=[...new Set([...(a[k]||[]),v])]};
  const M={'role.focus':{0:['factor.top',5],1:['factor.top',4],2:['factor.top',6]},
    'aud.feel':{0:['story.theme',6],2:['story.theme',1],3:['story.theme',3],4:['factor.top',2]},
    'asia.jp':{0:['asia.all',0],1:['asia.all',1],2:['asia.all',2]},'asia.cn':{0:['asia.all',3],1:['asia.all',4],2:['asia.all',5]},'asia.kr':{0:['asia.all',6],1:['asia.all',1],2:['asia.all',5]}};
  Object.entries(M).forEach(([old,map])=>{if(a[old]&&!QS[old]){a[old].forEach(v=>{const t=map[v];if(t)add(t[0],t[1])});delete a[old]}});
  if(d.notes)Object.entries(NOTEMAP).forEach(([o,n])=>{const v=(d.notes[o]||'').trim();if(v&&!QS[o]){d.notes[n]=[(d.notes[n]||'').trim(),v].filter(Boolean).join('\n');delete d.notes[o]}});
  return d;
}

/* ---------- survey state ---------- */
const setSave=t=>{$('saveState').textContent=t};
let mine={answers:{},notes:{},versions:[]},all={},names={};
let me=null,db=null,user=null,timer=null,saving=false,dirty=false;
const LKEY='vtc-gift-survey-v1';
try{const l=JSON.parse(localStorage.getItem(LKEY)||'null');if(l&&l.answers)mine=migrate(l)}catch(e){}
function paint(){
  document.querySelectorAll('.q[data-k] .opt').forEach(o=>{const k=o.closest('.q').dataset.k;o.setAttribute('aria-pressed',String((mine.answers[k]||[]).includes(+o.dataset.o)))});
  const ta=$('noteText');if(document.activeElement!==ta)ta.value=mine.notes[curGroup()]||'';
  updNoteBtn();drawMini();
}
function toggle(o){
  const k=o.closest('.q').dataset.k,v=+o.dataset.o,q=QS[k];let a=[...(mine.answers[k]||[])];
  if(a.includes(v))a=a.filter(x=>x!==v);else if(!q.multi)a=[v];else{a.push(v);if(q.max&&a.length>q.max)a.shift()}
  mine.answers[k]=a;paint();queue();
}
document.addEventListener('click',e=>{const o=e.target.closest('.q[data-k] .opt');if(o)toggle(o)});
document.addEventListener('keydown',e=>{const o=e.target.closest&&e.target.closest('.q[data-k] .opt');if(o&&(e.key==='Enter'||e.key===' ')){e.preventDefault();toggle(o)}});
function queue(ms=400){
  try{localStorage.setItem(LKEY,JSON.stringify(mine))}catch(e){}
  mine.updatedAt=Date.now();if(me){all[me]=mine}
  if(!db||!me){setSave(db===false?'Đã lưu trên máy này':'Đang chờ kết nối để lưu');return}
  dirty=true;setSave('Đang lưu…');clearTimeout(timer);timer=setTimeout(flush,ms);
}
async function flush(){
  if(saving||!dirty)return;saving=true;dirty=false;
  try{await db.doc('responses/'+me).set({answers:mine.answers,notes:mine.notes,versions:mine.versions||[],updatedAt:Date.now()});setSave('Đã lưu ý kiến')}
  catch(e){setSave('Chưa lưu được lên máy chủ, ý kiến vẫn giữ trên máy này')}
  saving=false;if(dirty)flush();
}

/* ---------- notes panel ---------- */
let notePanelOpen=false;
const curGroup=()=>frames[cur].querySelector('section').id.replace(/^ask-/,'');
function updNoteBtn(){const has=(mine.notes[curGroup()]||'').trim();$('noteBtn').textContent=has?'Ý kiến thêm ✓':'Ghi ý kiến thêm'}
function openNote(){notePanelOpen=true;$('notePanel').hidden=false;$('noteText').value=mine.notes[curGroup()]||'';$('noteFor').textContent=frames[cur].querySelector('h2')?.textContent||''}
function closeNote(){notePanelOpen=false;$('notePanel').hidden=true}
$('noteBtn').onclick=()=>{if(notePanelOpen)closeNote();else{openNote();$('noteText').focus()}};
$('noteClose').onclick=closeNote;
$('noteText').addEventListener('input',e=>{mine.notes[curGroup()]=e.target.value.slice(0,2000);updNoteBtn();queue(900)});

/* ---------- positioning mini map on the slide with the two axes ---------- */
function posOf(d){const PX=[16,50,84],PY=[14,38,62,86];const v=d?.answers?.['pos.value']?.[0],t=d?.answers?.['pos.tier']?.[0];return(v==null||t==null)?null:[PX[v],PY[t]]}
const miniHost=document.querySelector('.q[data-k="pos.value"]')?.closest('section');
let miniEls=[];
if(miniHost){
  const col=document.querySelector('.q[data-k="pos.value"]').closest('.qcol')||document.querySelector('.q[data-k="pos.value"]').parentElement;
  const box=document.createElement('div');box.className='minibox';
  box.innerHTML='<p class="minit">Bộ quà VTC đang được định vị ở đây <span style="font-weight:400;font-size:16px;color:#6E5A55">● đỏ: lựa chọn của anh chị · ○ nét đứt: trung bình</span></p><div class="mini" data-mini></div><div class="mini-l"><span><i class="me"></i>Lựa chọn của anh chị</span><span><i class="ot"></i>Thành viên khác</span><span><i class="av"></i>Trung bình</span></div>';
  col.appendChild(box);miniEls.push(box.querySelector('[data-mini]'));
}
const resMini=document.querySelector('#results [data-mini]');if(resMini)miniEls.push(resMini);
function drawMini(){
  if(!miniEls.length)return;
  const G=[['Lifestyle',16,28],['Nhập khẩu',32,46],['Sức khoẻ',36,74],['Đặc sản',62,40],['Trải nghiệm',68,60],['Làng nghề',80,84]];
  const mineP=posOf(mine),others=[],pts=[];
  Object.entries(all).forEach(([id,d])=>{if(id===me||id==='local')return;const p=posOf(d);if(p){others.push(p);pts.push(p)}});
  if(mineP)pts.push(mineP);
  const avg=pts.length>1?[pts.reduce((a,p)=>a+p[0],0)/pts.length,pts.reduce((a,p)=>a+p[1],0)/pts.length]:null;
  const html=G.map(g=>`<span class="g" style="left:${g[1]}%;bottom:${g[2]}%">${g[0]}</span>`).join('')
   +'<span class="ax x0">Thiết thực</span><span class="ax x1">Biểu tượng →</span><span class="ax y1">↑ Cao cấp</span>'
   +others.map((p,i)=>`<span class="mk" style="left:${p[0]+((i%3)-1)*2}%;bottom:${p[1]+((i%2)?2:-2)}%"></span>`).join('')
   +(avg?`<span class="mk avg" style="left:${avg[0]}%;bottom:${avg[1]}%"></span>`:'')
   +(mineP?`<span class="mk me" style="left:${mineP[0]}%;bottom:${mineP[1]}%"></span><span class="lab" style="left:${mineP[0]}%;bottom:${mineP[1]}%">VTC</span>`:'');
  miniEls.forEach(e=>e.innerHTML=html);
}

/* ---------- results ---------- */
const nameOf=id=>(names[id]&&names[id].name)||(id===me||id==='local'?'Anh chị':'Một thành viên');
const cnt=(ids,q)=>Object.keys(q.opts).map(o=>[o,ids.filter(id=>(all[id].answers?.[q.k]||[]).includes(+o)).length]);
async function renderResults(){
  const ids=Object.keys(all);
  $('resLead').textContent=ids.length?`${ids.length} người đã trả lời. Thanh màu cho biết số người chọn mỗi phương án.`:'Chưa có ý kiến nào. Bấm chọn ở các slide câu hỏi, kết quả sẽ hiện ở đây.';
  if(user&&ids.length){try{names=await user.profiles(ids)||{}}catch(e){}}
  drawMini();renderHistory();
  $('resBody').innerHTML=GROUPS.map(g=>{
    const qs=g.qs.map(k=>{const q=QS[k],c=cnt(ids,q),mx=Math.max(1,...c.map(x=>x[1]));
      return `<div class="rq"><div class="t">${esc(q.title)}</div>${c.map(([o,n])=>`<div class="row"><span class="lbl${n?'':' zero'}"><i style="width:${n/mx*100}%"></i>${esc(q.opts[o])}</span><b>${n}</b></div>`).join('')}</div>`}).join('');
    const notes=ids.filter(id=>(all[id].notes?.[g.id]||'').trim()).map(id=>`<p><b>${esc(nameOf(id))}:</b> ${esc(all[id].notes[g.id])}</p>`).join('');
    return `<div class="rg"><h3>${esc(g.title)}</h3>${qs}${notes?`<div class="notes">${notes}</div>`:''}</div>`;
  }).join('');
}
function summary(d){
  return GROUPS.map(g=>{
    const lines=g.qs.map(k=>{const q=QS[k],sel=(d.answers?.[k]||[]).map(v=>q.opts[v]).filter(Boolean);return sel.length?`${q.title}: ${sel.join(', ')}`:''}).filter(Boolean);
    const n=(d.notes?.[g.id]||'').trim();if(n)lines.push('Ý kiến: '+n);
    return lines.length?{t:g.title,lines}:null;
  }).filter(Boolean);
}
$('copyBtn').onclick=async()=>{
  const ids=Object.keys(all);let out='TỔNG HỢP KHẢO SÁT BỘ QUÀ VTC\n';
  GROUPS.forEach(g=>{out+=`\n${g.title}\n`;g.qs.forEach(k=>{const q=QS[k];const parts=cnt(ids,q).filter(x=>x[1]).map(([o,n])=>`${q.opts[o]} (${n})`);out+=`- ${q.title}: ${parts.join(', ')||'chưa có'}\n`});
    ids.forEach(id=>{const v=(all[id].notes?.[g.id]||'').trim();if(v)out+=`  Ý kiến của ${nameOf(id)}: ${v}\n`})});
  const cs=$('copyState');cs.hidden=false;try{await navigator.clipboard.writeText(out);cs.textContent='Đã sao chép'}catch(e){cs.textContent='Trình duyệt chặn sao chép'}
};

/* ---------- versions per person ---------- */
let selPerson=null,selVer='cur';
const fmt=t=>t?new Date(t).toLocaleString('vi-VN',{hour:'2-digit',minute:'2-digit',day:'2-digit',month:'2-digit',year:'numeric'}):'';
function renderHistory(){
  const box=$('people');const ids=Object.keys(all);
  if(!ids.length){box.innerHTML='<p class="dim">Chưa có người tham gia.</p>';$('verView').innerHTML='';return}
  box.innerHTML=ids.map(id=>{const d=all[id],vs=d.versions||[];
    return `<div class="person"><div><b>${esc(nameOf(id))}</b><span>${vs.length} phiên bản đã chốt${d.updatedAt?`, cập nhật ${esc(fmt(d.updatedAt))}`:''}</span></div>
    <select data-person="${esc(id)}" aria-label="Chọn phiên bản của ${esc(nameOf(id))}"><option value="">Xem…</option><option value="cur"${selPerson===id&&selVer==='cur'?' selected':''}>Bản hiện tại</option>${vs.map((v,i)=>`<option value="${i}"${selPerson===id&&selVer===String(i)?' selected':''}>${esc(v.label||('Phiên bản '+(i+1)))}, ${esc(fmt(v.at))}</option>`).join('')}</select></div>`}).join('');
  const vv=$('verView');
  if(!selPerson||!all[selPerson]){vv.innerHTML='';return}
  const d=all[selPerson],v=selVer==='cur'?d:(d.versions||[])[+selVer];if(!v){vv.innerHTML='';return}
  const blocks=summary(migrate(JSON.parse(JSON.stringify(v))));
  vv.innerHTML=`<p class="vb"><b>${esc(nameOf(selPerson))}</b>, ${selVer==='cur'?'bản hiện tại':esc(v.label||('phiên bản '+(+selVer+1)))}${v.at?', '+esc(fmt(v.at)):''}</p>`
   +(blocks.length?blocks.map(b=>`<h4>${esc(b.t)}</h4>${b.lines.map(l=>`<p>${esc(l)}</p>`).join('')}`).join(''):'<p>Chưa có lựa chọn nào.</p>')
   +`<p style="margin-top:20px"><button class="btn ghost" id="copyVer" type="button">Sao chép phiên bản này</button> <span class="status" id="copyVerState" hidden></span></p>`;
}
document.addEventListener('change',e=>{const s=e.target.closest('select[data-person]');if(!s||!s.value)return;selPerson=s.dataset.person;selVer=s.value;renderHistory()});
document.addEventListener('click',async e=>{
  if(e.target.closest('#copyVer')){const d=all[selPerson],v=selVer==='cur'?d:(d.versions||[])[+selVer];
    const out=`${nameOf(selPerson)} – ${selVer==='cur'?'bản hiện tại':(v.label||'phiên bản '+(+selVer+1))} ${fmt(v.at)}\n`+summary(v).map(b=>`\n${b.t}\n`+b.lines.map(l=>'- '+l).join('\n')).join('\n');
    const st=$('copyVerState');st.hidden=false;try{await navigator.clipboard.writeText(out);st.textContent='Đã sao chép'}catch(err){st.textContent='Trình duyệt chặn sao chép'}}
  if(e.target.closest('#snapBtn')){
    const lab=$('snapLabel');
    mine.versions=[...(mine.versions||[]),{at:Date.now(),label:lab.value.trim().slice(0,80),answers:JSON.parse(JSON.stringify(mine.answers)),notes:JSON.parse(JSON.stringify(mine.notes))}].slice(-30);
    lab.value='';queue(0);
    const st=$('snapState');st.hidden=false;st.textContent=`Đã chốt phiên bản ${mine.versions.length}`;
    selPerson=me||'local';if(!all[selPerson])all[selPerson]=mine;selVer=String(mine.versions.length-1);renderHistory();
  }
});

/* ---------- cover gift box ---------- */
(()=>{
  const g=document.querySelector('.gbx');if(!g)return;
  const sec=g.closest('section');const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
  g.setAttribute('role','button');g.tabIndex=0;g.setAttribute('aria-label','Mở hộp quà');g.setAttribute('aria-pressed','false');
  const hint=document.createElement('p');hint.className='gbx-hint';hint.textContent='Bấm để mở hộp quà';g.appendChild(hint);
  const toggle=()=>{const o=!g.classList.contains('open');g.classList.toggle('open',o);g.setAttribute('aria-pressed',String(o));
    g.setAttribute('aria-label',o?'Đóng hộp quà':'Mở hộp quà');hint.textContent=o?'Bấm để đóng hộp':'Bấm để mở hộp quà';
    if(o&&!RM)for(let i=0;i<18;i++){const b=document.createElement('span');b.className='burst';const a=Math.PI*(1.05+i/17*.9),r=220+Math.random()*200;
      b.style.setProperty('--bx',Math.cos(a)*r+'px');b.style.setProperty('--by',Math.sin(a)*r+'px');b.style.animationDelay=(.25+Math.random()*.35)+'s';
      g.appendChild(b);setTimeout(()=>b.remove(),2200)}};
  g.addEventListener('click',toggle);
  g.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();e.stopPropagation();toggle()}});
  if(RM)return;
  sec.addEventListener('pointermove',e=>{const r=sec.getBoundingClientRect();const x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;
    g.style.setProperty('--ry',(-38+x*30)+'deg');g.style.setProperty('--rx',(-20-y*14)+'deg')});
  sec.addEventListener('pointerleave',()=>{g.style.removeProperty('--ry');g.style.removeProperty('--rx')});
})();

/* ---------- start ---------- */
const start=frames.findIndex(f=>'#'+f.querySelector('section').id===location.hash);
go(start>=0?start:0,false);paint();

/* ---------- connect ---------- */
(async()=>{
  const fail=()=>{db=false;me='local';all={local:mine};setSave('Ý kiến đang lưu trên máy này');paint();renderResults()};
  const to=setTimeout(()=>{if(!me)fail()},15000);
  try{
    if(!window.claude?.use){clearTimeout(to);return fail()}
    const [d,u]=await Promise.all([claude.use('db'),claude.use('user')]);
    if(!d||!u){clearTimeout(to);return fail()}
    db=d;user=u;me=await u.id();clearTimeout(to);if(!me)return fail();
    const snap=await db.doc('responses/'+me).get();
    if(snap.exists){const v=migrate(snap.data());const local=mine;mine={answers:{...(v.answers||{})},notes:{...(v.notes||{})},versions:[...(v.versions||[])]};
      if(Object.keys(local.answers).length&&!Object.keys(mine.answers).length){mine=local;dirty=true;flush()}}
    else if(Object.keys(mine.answers).length||Object.keys(mine.notes).length){dirty=true;flush()}
    all[me]=mine;paint();
    setSave(snap.exists?'Đã tải ý kiến trước đó của anh chị':'Sẵn sàng ghi nhận ý kiến');
    db.collection('responses').onSnapshot(s=>{const n={};s.docs.forEach(x=>{n[x.id]=migrate(x.data())});n[me]=mine;all=n;drawMini();if(['results','history'].includes(frames[cur].querySelector('section').id))renderResults()},()=>{});
  }catch(e){clearTimeout(to);fail()}
})();
}
