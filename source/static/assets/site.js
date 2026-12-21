/* Town Centre v5 shared script: preview tools, menus, call-or-text sheet, open-now status, count-up, lazy video, demo forms. */
(function(){
const $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
const reduce=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const store={get(k){try{return localStorage.getItem(k)}catch(e){return null}},set(k,v){try{localStorage.setItem(k,v)}catch(e){}}};

/* preview bar: desktop / phone frame, build notes */
const stage=$('.stage');
function setView(v){if(!stage)return;stage.classList.toggle('phone',v==='phone');$$('[data-view]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.view===v)));store.set('fw5-view',v)}
$$('[data-view]').forEach(b=>b.addEventListener('click',()=>setView(b.dataset.view)));
if(store.get('fw5-view')==='phone'&&window.innerWidth>700)setView('phone');
const nb=$('#pv-notes');
function setNotes(on){document.body.classList.toggle('notes-on',on);if(nb)nb.setAttribute('aria-pressed',String(on));store.set('fw5-notes',on?'1':'0')}
if(nb){nb.addEventListener('click',()=>setNotes(!document.body.classList.contains('notes-on')));if(store.get('fw5-notes')==='1')setNotes(true)}

/* menus */
const burger=$('.burger'),mnav=$('.mnav');
if(burger&&mnav)burger.addEventListener('click',()=>{const o=!mnav.classList.contains('open');mnav.classList.toggle('open',o);burger.setAttribute('aria-expanded',String(o))});
// Menus: open on hover, stay open 350 ms after the pointer leaves so slow or diagonal moves don't lose them,
// and only one menu at a time (Marwan and Heath, 9 Dec). Touch: tap to toggle.
const DDS=$$('.nav .dd'),canHover=matchMedia('(hover:hover)').matches;
const setOpen=(dd,o)=>{dd.classList.toggle('open',o);dd.firstElementChild.setAttribute('aria-expanded',String(o))};
const closeOthers=keep=>DDS.forEach(d=>{if(d!==keep){clearTimeout(d._t);setOpen(d,false)}});
DDS.forEach(dd=>{
 dd.addEventListener('pointerenter',e=>{if(e.pointerType!=='mouse')return;clearTimeout(dd._t);const a=document.activeElement;if(a&&a.closest&&a.closest('.nav .dd')&&!dd.contains(a))a.blur();closeOthers(dd);setOpen(dd,true)});
 dd.addEventListener('pointerleave',e=>{if(e.pointerType!=='mouse')return;clearTimeout(dd._t);dd._t=setTimeout(()=>{setOpen(dd,false);const a=document.activeElement;if(a&&dd.contains(a))a.blur()},350)});
 dd.firstElementChild.addEventListener('click',e=>{const o=canHover?true:!dd.classList.contains('open');closeOthers(dd);setOpen(dd,o);e.stopPropagation()});
});
document.addEventListener('click',e=>{if(!e.target.closest('.nav .dd'))$$('.nav .dd').forEach(d=>{d.classList.remove('open');d.firstElementChild.setAttribute('aria-expanded','false')})});
document.addEventListener('keydown',e=>{if(e.key==='Escape')$$('.nav .dd').forEach(d=>d.classList.remove('open'))});

/* opening hours in Toronto time */
const HOURS=window.FW_HOURS||{}; // set in each page's head from OPEN in content.py // minutes from midnight
const DN=['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'];
function fmt(m){let h=Math.floor(m/60),mm=m%60,ap=h>=12?'pm':'am';h=h%12||12;return h+(mm?':'+String(mm).padStart(2,'0'):'')+' '+ap}
function torontoNow(){try{const p=new Intl.DateTimeFormat('en-US',{timeZone:'America/Toronto',weekday:'short',year:'numeric',month:'numeric',day:'numeric',hour:'numeric',minute:'numeric',hour12:false}).formatToParts(new Date());const g=t=>(p.find(x=>x.type===t)||{}).value;const wd=['Sun','Mon','Tue','Wed','Thu','Fri','Sat'].indexOf(g('weekday'));return{d:wd,m:(parseInt(g('hour'),10)%24)*60+parseInt(g('minute'),10),y:+g('year'),mo:+g('month'),da:+g('day')}}catch(e){const n=new Date();return{d:n.getDay(),m:n.getHours()*60+n.getMinutes(),y:n.getFullYear(),mo:n.getMonth()+1,da:n.getDate()}}}
/* holiday closures (content.HOLIDAY_CLOSED): the status skips them and says when the office reopens */
const CLOSED=window.FW_CLOSED||[];const MO=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
function status(){const n=torontoNow(),day=i=>new Date(Date.UTC(n.y,n.mo-1,n.da+i)),off=i=>CLOSED.indexOf(day(i).toISOString().slice(0,10))>=0,h=HOURS[n.d];
 if(h&&!off(0)&&n.m>=h[0]&&n.m<h[1])return{open:true,text:'Open now · until '+fmt(h[1])};
 let skipped=false;for(let i=0;i<30;i++){const d=(n.d+i)%7,hh=HOURS[d];if(!hh)continue;if(off(i)){skipped=true;continue}if(i===0&&n.m>=hh[0])continue;
  const t=day(i),when=i===0?'today':i===1?'tomorrow':DN[d]+(skipped?', '+MO[t.getUTCMonth()]+' '+t.getUTCDate():'');
  return{open:false,text:(off(0)?'Closed for the holidays':'Closed now')+' · opens '+when+' at '+fmt(hh[0])}}
 return{open:false,text:'Closed now'}}
$$('[data-hide-after]').forEach(el=>{if(Date.now()>=Date.parse(el.dataset.hideAfter))el.hidden=true});
const st=status();
$$('[data-status]').forEach(el=>{el.textContent=st.text;el.classList.toggle('open',st.open)});
const today=torontoNow().d;$$('table.hours tr[data-d]').forEach(tr=>{if(+tr.dataset.d===today)tr.classList.add('today')});

/* "Text us" pop-up: a simple form with name, mobile number and the reason (Heath, 10 Dec) */
const dlg=$('#contact-sheet');
if(dlg){
  const tf=$('[data-text-form]',dlg),done=$('.tx-done',dlg),err=$('.err',dlg);let from='';
  $$('[data-contact]').forEach(b=>b.addEventListener('click',e=>{e.preventDefault();from=b.dataset.loc||'';if(tf){tf.hidden=false;if(done)done.hidden=true;if(err)err.hidden=true}
    if(typeof dlg.showModal==='function')dlg.showModal();else dlg.setAttribute('open','');
    if(tf&&matchMedia('(hover:hover)').matches){const n=$('#tx-name',dlg);n&&n.focus()}
    if(window.dataLayer)dataLayer.push({event:'text_open',location:from})}));
  $$('[data-close]',dlg).forEach(b=>b.addEventListener('click',()=>dlg.close()));
  dlg.addEventListener('click',e=>{if(e.target===dlg)dlg.close()});
  if(tf)tf.addEventListener('submit',e=>{e.preventDefault();
    const name=$('#tx-name',dlg).value.trim(),tel=$('#tx-tel',dlg).value.replace(/\D/g,''),why=$('#tx-why',dlg).value;
    const okTel=tel.length===10||(tel.length===11&&tel[0]==='1');
    const msg=!name?'Please add your name.':!okTel?'Please add a 10-digit mobile number.':!why?'Please choose the reason for the text.':'';
    if(msg){err.textContent=msg;err.hidden=false;(!name?$('#tx-name',dlg):!okTel?$('#tx-tel',dlg):$('#tx-why',dlg)).focus();return}
    err.hidden=true;tf.hidden=true;const t=$('.tx-thanks',dlg);if(t)t.textContent='Thanks, '+name.split(' ')[0]+'! We\'ll text you shortly.';
    if(done){done.hidden=false;done.focus()}
    if(window.dataLayer)dataLayer.push({event:'text_request',reason:why,location:from})});
}

/* count-up numbers: the real value stays in the page; it drops to 0 just before it scrolls into view, then counts up */
const counters=$$('[data-count]');
if(counters.length&&'IntersectionObserver' in window&&!reduce){
  const run=el=>{const to=parseFloat(el.dataset.count),dec=(el.dataset.count.split('.')[1]||'').length,suf=el.dataset.suffix||'';const t0=performance.now(),dur=1400;
    function step(t){const k=Math.min(1,(t-t0)/dur),e=1-Math.pow(1-k,3);el.textContent=(to*e).toFixed(dec)+suf;if(k<1)requestAnimationFrame(step)}requestAnimationFrame(step)};
  const show=new IntersectionObserver(es=>es.forEach(en=>{if(en.isIntersecting){show.unobserve(en.target);run(en.target)}}),{threshold:.6});
  const prep=new IntersectionObserver(es=>es.forEach(en=>{if(en.isIntersecting){prep.unobserve(en.target);const r=en.target.getBoundingClientRect();if(r.top>window.innerHeight*.9||r.bottom<0)en.target.textContent='0'+(en.target.dataset.suffix||'');show.observe(en.target)}}),{rootMargin:'0px 0px 300px 0px'});
  counters.forEach(el=>prep.observe(el));
}

/* videos never autoplay (page speed: Nabeel and Israa, via Marwan 10 Dec). Each shows its poster and a play button;
   the file only loads when someone presses play. Pressing the video again pauses it. */
$$('video').forEach(v=>{v.muted=true;v.playsInline=true;v.autoplay=false;v.preload='none';
  const p=v.parentElement;let b=p.querySelector(':scope>.vplay');
  if(!b){b=document.createElement('button');b.type='button';b.className='vplay';b.setAttribute('aria-label','Play video');v.after(b)}
  b.addEventListener('click',()=>{v.preload='auto';const pr=v.play();pr&&pr.catch(()=>{});p.classList.add('playing')});
  v.addEventListener('click',()=>{if(!v.paused){v.pause();p.classList.toggle('playing',false);b.focus()}});
  v.addEventListener('ended',()=>p.classList.toggle('playing',false))});

/* photo pop-up: links marked data-lightbox open the picture larger (Marwan, 10 Dec) */
const lbLinks=$$('a[data-lightbox]');
if(lbLinks.length){const d=document.createElement('dialog');d.className='lb';d.setAttribute('aria-label','Photo');
  d.innerHTML='<button class="x" type="button" aria-label="Close">×</button><img alt=""><p></p>';document.body.appendChild(d);
  const im=d.querySelector('img'),cap=d.querySelector('p');
  lbLinks.forEach(a=>a.addEventListener('click',ev=>{if(!d.showModal)return;ev.preventDefault();im.src=a.getAttribute('href');im.alt=a.dataset.cap||'';cap.textContent=a.dataset.cap||'';d.showModal()}));
  d.querySelector('.x').addEventListener('click',()=>d.close());
  d.addEventListener('click',ev=>{if(ev.target===d)d.close()})}

/* required fields: name and mobile (Nabeel, 15 Dec). Says what is missing and moves to it; used by every form on the site */
window.FW_CHECK=f=>{const err=f.querySelector('.err');let bad=null,msg='';
  for(const i of f.querySelectorAll('input[required]')){i.removeAttribute('aria-invalid');const v=i.value.trim(),d=v.replace(/\D/g,'');
    const m=!v?(i.type==='tel'?'Please add your mobile number.':i.type==='email'?'Please add your email.':'Please add your name.'):i.type==='tel'&&!(d.length===10||(d.length===11&&d[0]==='1'))?'Please add a 10-digit mobile number.':i.type==='email'&&!/^\S+@\S+\.\S+$/.test(v)?'Please check your email address.':'';
    if(m){i.setAttribute('aria-invalid','true');if(!bad){bad=i;msg=m}}}
  if(err){err.textContent=msg;err.hidden=!bad}
  if(bad)bad.focus();return !bad};

/* demo forms */
$$('form[data-demo]').forEach(f=>f.addEventListener('submit',e=>{e.preventDefault();if(!window.FW_CHECK(f))return;const o=f.querySelector('.ok'),n=f.querySelector('input[autocomplete=given-name],input[autocomplete=name]'),first=n&&n.value.trim().split(/\s+/)[0];if(o){if(first)o.textContent=o.textContent.replace(/^Thank you\b(, [^.!]*)?/,'Thank you, '+first);o.hidden=false;o.focus&&o.focus()}if(window.dataLayer)dataLayer.push({event:'form_submit',form:f.dataset.demo})}));

/* table of contents highlight */
const toc=$$('.toc a');
if(toc.length&&'IntersectionObserver' in window){const map=new Map(toc.map(a=>[a.getAttribute('href').slice(1),a]));const to=new IntersectionObserver(es=>es.forEach(en=>{if(en.isIntersecting){toc.forEach(a=>a.classList.remove('on'));const a=map.get(en.target.id);a&&a.classList.add('on')}}),{rootMargin:'-30% 0px -60% 0px'});map.forEach((a,id)=>{const s=document.getElementById(id);s&&to.observe(s)})}

/* emergency symptom chooser */
const sym=$('.sym');
if(sym){const bs=$$('.opts button',sym),ps=$$('.panel',sym);bs.forEach(b=>b.addEventListener('click',()=>{bs.forEach(x=>x.setAttribute('aria-pressed',String(x===b)));ps.forEach(p=>p.hidden=p.id!==b.dataset.for)}))}
})();

/* The clinic's live chat (GoHighLevel, loaded by Google Tag Manager) sits in the bottom right corner, where it covered "Request
   Appointment" on phones and our "Text us" button on computers. Lift it above them; once the chat is open it keeps its own place. */
(()=>{const css='@media(max-width:620px){:host(:not([data-active=true])) #lc_text-widget,:host(:not([data-active=true])) #lc_text-widget--btn{bottom:96px!important}}@media(min-width:621px){:host(:not([data-active=true])) #lc_text-widget,:host(:not([data-active=true])) #lc_text-widget--btn{bottom:88px!important}}';
  let n=0;const t=setInterval(()=>{const w=document.querySelector('chat-widget'),r=w&&w.shadowRoot;
    if(r&&r.querySelector('#lc_text-widget--btn')&&!r.querySelector('#fw-lift')){const s=document.createElement('style');s.id='fw-lift';s.textContent=css;r.appendChild(s);clearInterval(t)}
    if(++n>120)clearInterval(t)},500)})();
