'use strict';
const $=s=>document.querySelector(s),stage=$('#stage'),hero=$('#doom'),nav=$('nav'),out=$('output');
const ctx=$('canvas').getContext('2d',{alpha:true}),clock=()=>performance.now();
const titles={breath:'绿袍守望',greet:'抬眼',grimoire:'秘法魔典',tempest:'雷霆裁决',eclipse:'蚀日引力',relic:'掌中碎冠',edict:'敕令',bolt:'双指截雷',aegis:'碎石护盾',legion:'召唤哨兵',shade:'幽影',ascend:'神君升格',throne:'白袍加冕',gaze:'追视',move:'魔法飞行'};
const host={idle:'待机',hover:'悬停',wake:'唤醒',task:'工作',wait:'等待',fail:'失败',review:'审阅',gaze:'追视',move:'魔法飞行'};
const samples={idle:[0,2010,990,1260,2340],hover:[4,175,175,175,315],wake:[3,140,140,140,280],task:[7,180,180,180,280],wait:[6,225,225,225,335],fail:[5,280,280,280,380],review:[8,225,225,225,355]};
const directions=[11,13,1,15,12,16,2,14],spells=['relic','edict','grimoire','legion','tempest','shade','eclipse','aegis','bolt','throne'];
const reduce=matchMedia('(prefers-reduced-motion:reduce)'),pad=n=>String(n).padStart(2,'0');
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const angle=(x,y,n)=>(n+Math.round(n*Math.atan2(x,-y)/(2*Math.PI)))%n;
for(let n=0;n<72;n++){const mark=document.createElement('i');mark.style.setProperty('--a',n*5+'deg');$('#orbit').append(mark)}
let native=false,paused=reduce.matches,auto=!paused,slow=false,key='breath',step=0,elapsed=0,lastTick=0;
let nextSpell=0,nextAt=3800,queued=null,seen='',hostTime=0,aim=null,tracking=false;
let pointer=null,drag=false,face=2,stride=0,stroke=0,moveTime=0,over=false,dwell=0,lastGreet=-1e6,ignoreUntil=0;
let saved=null,nativeSheet=null;
let lastTap=-Infinity,whiteUntil=-Infinity,overTime=0,started=0,restIndex=0;
const pauses=[6900,9200,7400,10100];
// Hold, swipe and orbit are mutually exclusive. Track the pointer in the
// fixed stage, not the small translation that keeps the pet on screen.
const rune=$('#rune'), ink=$('#ink'), signal=$('#signal');
let castAfter=0,flashTimer=0;
function announce(label){
 signal.textContent=label;signal.hidden=false;
 clearTimeout(flashTimer);
 flashTimer=setTimeout(()=>{signal.hidden=true},1600)
}
function trace(p,e){
 if(native||paused)return;
 const x=e.clientX-p.rect.left,y=e.clientY-p.rect.top;
 const last=p.path.at(-1);
 if(last&&Math.hypot(last.x-x,last.y-y)<3)return;
 p.path.push({x,y});
 if(p.path.length>280)p.path=p.path.filter((_,i)=>i%2===0);
 if(!drag||reduce.matches)return;
 ink.setAttribute('points',p.path.slice(-90).map(q=>q.x+','+q.y).join(' '));
 rune.style.opacity='1'
}
function recognize(p,now){
 const points=p.path,dt=now-p.start;
 if(dt>1800||points.length<2||now-moveTime>205)return '';
 const a=points[0],z=points.at(-1),x=z.x-a.x,y=z.y-a.y;
 const chord=Math.hypot(x,y),scale=p.size;
 let length=0,x0=a.x,y0=a.y,x1=a.x,y1=a.y;
 for(let i=1;i<points.length;i++){
  const b=points[i],c=points[i-1];
  length+=Math.hypot(b.x-c.x,b.y-c.y);
  x0=Math.min(x0,b.x);x1=Math.max(x1,b.x);
  y0=Math.min(y0,b.y);y1=Math.max(y1,b.y)
 }
 // An open arc, back-and-forth drag or a nearly closed line is not a circle.
 const w=x1-x0,h=y1-y0,d=Math.max(w,h);
 if(points.length>=9&&d>=scale*.22&&Math.min(w,h)>=.57*d&&chord<.38*d){
  let turns=0,travel=0,near=Infinity;
  const cx=(x0+x1)/2,cy=(y0+y1)/2;
  for(let i=1;i<points.length;i++){
   const b=points[i],c=points[i-1];
   const diff=Math.atan2(b.y-cy,b.x-cx)-Math.atan2(c.y-cy,c.x-cx);
   const da=Math.atan2(Math.sin(diff),Math.cos(diff));
   turns+=da;travel+=Math.abs(da);near=Math.min(near,Math.hypot(b.x-cx,b.y-cy))
  }
  if(Math.abs(turns)>5.1&&Math.abs(turns)>.82*travel&&near>d*.15)return 'eclipse'
 }
 if(dt>460||chord<Math.max(65,scale*.25)||chord<length*.88||chord/Math.max(1,dt)<.42)return '';
 if(Math.abs(x)>1.55*Math.abs(y))return x<0?'aegis':'legion';
 if(Math.abs(y)>1.55*Math.abs(x))return y<0?'tempest':'grimoire';
 return ''
}
function requestSpell(k){
 if(!k||native||paused||queued||key===k)return false;
 if(royal)clearMagic();
 if(['gaze','move','breath','greet'].includes(key))enter(k);
 else if(key==='throne'||key==='ascend')return false;
 else {queued=k;announce('下一式 · '+titles[k])}
 return true
}

function nextAction(manual){
 // Reserve the long coronation for a deliberate hold or a gallery selection.
 const k=spells[nextSpell];
 if(k!=='throne')return k;
 return manual||clock()<whiteUntil?'relic':'throne'
}
function hold(){
 if(!pointer||pointer.held||drag||native||paused)return;
 pointer.held=true;stage.removeAttribute('data-hold');
 if(key==='throne'||key==='ascend')return;
 if(clock()<whiteUntil){announce('加冕冷却 · '+Math.ceil((whiteUntil-clock())/1000)+' 秒');return}
 clearMagic();queued=null;requestSpell('throne')
}
function heading(x,y,n,old,margin){
 const i=angle(x,y,n);
 if(old==null||old<0||i===old)return i;
 const theta=Math.atan2(x,-y)-old*2*Math.PI/n;
 return Math.abs(Math.atan2(Math.sin(theta),Math.cos(theta)))<Math.PI/n+margin?old:i
}
function loadNativeSheet(){
 if(nativeSheet)return;
 nativeSheet=document.createElement('style');
 nativeSheet.textContent='#stage.native #doom{background-image:url("'+atlas+'")}';
 document.head.appendChild(nativeSheet)
}
const cache=new Map();
function prepare(name){
 if(!cache.has(name)){
  const im=new Image();im.decoding='async';
  im.src='data:image/webp;base64,'+art[name];
  cache.set(name,im);
  im.onload=()=>{if(!native&&seen==='')draw()};
  im.onerror=()=>{hero.dataset.error=name};
  if(im.decode)im.decode().catch(()=>{});
 }else{const im=cache.get(name);cache.delete(name);cache.set(name,im)}
 while(cache.size>36)cache.delete(cache.keys().next().value);
 return cache.get(name)
}
function warm(){
 if(native)return;
 const seq=tracks[key];
 for(let j=0;j<6&&step+j<seq.length;j++)prepare(seq[step+j][0]);
}
function resetClock(){lastTick=clock()}
function status(label){
 out.textContent=label;hero.setAttribute('aria-label','Doom · '+label);
 for(const b of nav.children)b.setAttribute('aria-pressed',String(b.dataset.id===key));
 $('#pause').textContent=paused?'播放':'暂停';
 $('#auto').setAttribute('aria-pressed',String(auto));
 $('#slow').setAttribute('aria-pressed',String(slow))
}
function buildNav(){
 nav.replaceChildren();
 for(const [k,label] of Object.entries(native?host:titles)){
  const button=document.createElement('button');
  button.type='button';button.textContent=label;button.dataset.id=k;
  button.onclick=()=>{
   if(native){enter(k);return}
   if(!paused&&key===k&&key!=='breath')return;
   clearMagic();queued=null;paused=false;auto=false;enter(k)
  };nav.appendChild(button)
 }
}
function enter(k){
 signal.hidden=true;key=k;step=0;elapsed=hostTime=0;tracking=false;aim=null;seen='';resetClock();
 if(!native){
  started=clock();
  if(k==='throne'||k==='ascend')whiteUntil=started+45000;
  if(k==='breath')nextAt=auto?pauses[restIndex++%pauses.length]:Infinity;
  if(spells.includes(k))nextSpell=(spells.indexOf(k)+1)%spells.length;
  warm()
 }
 status((native?host:titles)[k]);draw()
}
function hostPose(){
 if(drag)return [directions[face],stride];
 if(key==='gaze'){
  const i=aim===null?Math.floor(hostTime/195)%16:aim;
  return i<0?[0,6]:[9+(i>>3),i%8]
 }
 if(key==='move')return [directions[(2+Math.floor(hostTime/480))%8],Math.floor(hostTime/120)%4];
 const [row,...ms]=samples[key];const span=ms.reduce((a,b)=>a+b,0);
 if(key!=='idle'&&hostTime>=span*3){hostTime-=span*3;key='idle';status(host.idle);return hostPose()}
 let t=hostTime%span;
 for(let i=0;i<4;i++){if(t<ms[i])return [row,i];t-=ms[i]}
 return [row,3]
}
function draw(){
 if(native){
  const [r,c]=hostPose(),id=r+'-'+c;
  if(seen===id)return;
  // The hold row has identical texels in all four slots. Keeping its sampling
  // origin stable also avoids invalidating the decorative ring on every tick.
  hero.style.backgroundPosition=(-192*(r===4?0:c))+'px '+(-208*r)+'px';
  hero.dataset.frame=id;seen=id;
  stage.dataset.tint=r===8?'gold':r===3?'ice':r===5?'red':'green';
  $('#counter').textContent='192 × 208';return
 }
 const seq=tracks[key];
 const n=drag?'move'+pad(directions[face])+'-'+pad(stride):aim===-1?'breath-00':seq[step][0];
 if(seen===n)return;
 const im=prepare(n);
 if(!im.complete||!im.naturalWidth){seen='';return}
 // Swap in a fully decoded frame. The previous one stays visible during decoding.
 ctx.clearRect(0,0,576,624);ctx.drawImage(im,0,0,576,624);
 seen=n;hero.dataset.frame=n;
 stage.dataset.tint=/^eclipse/.test(n)?'sun':/^tempest/.test(n)?'storm':/^(land|throne)/.test(n)||(/^ascend/.test(n)&&+n.slice(-2)>=18&&+n.slice(-2)<=42)?'gold':/^bolt/.test(n)?'ice':/^shade/.test(n)?'red':'green';
 $('#counter').textContent=pad(step+1)+' / '+pad(seq.length);
 warm()
}
function tick(t){
 requestAnimationFrame(tick);
 const dt=clamp(t-lastTick,0,96);lastTick=t;
 if(document.hidden||screenDialog.open)return;
 playTick(dt);
 if(pointer&&!drag&&!native&&!pointer.held&&t-pointer.start>=760)hold();
 if(drag){
  if(t-moveTime>=190&&!native){if(stride!==0){stride=0;draw()}return}
  if(t-moveTime<190&&t-stroke>=(native?120:141)){stroke=t;stride=(stride+1)%4;draw()}
  return
 }
 if(native){if(!reduce.matches){hostTime+=dt;draw()}return}
 if(!seen){draw();return}
 if(paused||tracking)return;
 if(key==='breath'&&over&&!pointer&&dwell>0&&t>=dwell){
  dwell=0;
  if(t-lastGreet>=8000){lastGreet=t;enter('greet');return}
 }
 const delta=dt/(slow?2.25:1);
 if(over)overTime+=dt;
 if(key==='breath'&&auto&&(!over||overTime>6500)&&!pointer&&(nextAt-=delta)<=0){
  enter(nextAction(false));return
 }
 elapsed+=delta;
 const seq=tracks[key];
 if(elapsed<seq[step][1])return;
 elapsed=Math.max(0,elapsed-seq[step][1]);
 if(++step>=seq.length){
  if(regalNext())return;
  if(queued){const play=queued;queued=null;enter(play);onSpellStart(play);return}
  if(!['breath','gaze','move'].includes(key)){enter('breath');return}
  step=0
 }
 draw()
}
function freeze(d){
 if(native)return;
 paused=true;tracking=false;aim=null;elapsed=0;
 const n=tracks[key].length;step=(step+n+d)%n;status(titles[key]);draw()
}
$('#next').onclick=()=>freeze(1);$('#back').onclick=()=>freeze(-1);
$('#pause').onclick=()=>{paused=!paused;resetClock();status(titles[key])};
$('#slow').onclick=()=>{slow=!slow;resetClock();status(titles[key])};
$('#auto').onclick=()=>{
 clearMagic();auto=!auto;queued=null;
 if(auto){paused=false;nextAt=340;if(['move','gaze'].includes(key)){enter('breath');nextAt=340}}
 status(titles[key]);resetClock()
};
$('#zoom').onclick=()=>{
 clearMagic();endPointer(true);native=!native;over=false;dwell=0;queued=null;
 $('main').toggleAttribute('data-native',native);
 stage.classList.toggle('native',native);$('#zoom').setAttribute('aria-pressed',String(native));
 $('#zoom').textContent=native?'放大预览':'原生尺寸';
 $('#hint').textContent=native?'原生图集 · 悬停看预兆 · 拖动飞行 · 点选状态预览':'轻点切换 · 长按加冕 · 在角色上快划或画圈施法';
 $('#key').textContent=native?'客户端控制事件与速度':'空格播放或暂停　← → 逐帧';
 buildNav();
 if(native){
  saved={key,step,elapsed,auto,paused,nextAt};
  loadNativeSheet();enter('idle')
 }else{
  seen='';aim=null;tracking=false;
  ({key,step,elapsed,auto,paused,nextAt}=saved);resetClock();status(titles[key]);warm();draw()
 }
};

function onBody(e,margin=0){
 const r=hero.getBoundingClientRect(),x=(e.clientX-r.left)/r.width,y=(e.clientY-r.top)/r.height;
 return Math.abs(x-.5)<(.316+margin)&&y>.062-margin&&y<.957+margin
}
function hover(e){
 if(e.pointerType==='touch'||pointer)return;
 const hit=native?e.target===hero:onBody(e,over?.036:0);
 if(hit===over)return;
 over=hit;overTime=0;dwell=0;
 if(clock()<ignoreUntil)return;
 if(native){
  if(['gaze','move'].includes(key))return;
  if(over&&key==='idle')enter('hover');else if(!over&&key==='hover')enter('idle')
 }else if(over&&key==='breath'&&clock()-lastGreet>8000)dwell=clock()+410;
 else if(!over&&key==='breath'&&auto)nextAt=Math.max(1800,nextAt)
}
function gaze(e){
 const r=hero.getBoundingClientRect(),x=e.clientX-r.left-r.width*.5,y=e.clientY-r.top-r.height*.18;
 const i=Math.hypot(x,y)<(aim===-1?16:9)?-1:heading(x,y,16,aim,.066);tracking=true;aim=i;
 if(!native)step=Math.max(0,i);
 draw()
}
stage.onpointerdown=e=>{
 if(!e.isPrimary||e.button!==0||pointer||e.target!==hero)return;
 if(!native&&!onBody(e,.1))return;
 pointer={x:e.clientX,y:e.clientY,lx:e.clientX,ly:e.clientY,id:e.pointerId,start:clock(),held:false,threshold:e.pointerType==='touch'?10:7};
 pointer.path=[];pointer.rect=stage.getBoundingClientRect();pointer.size=hero.clientWidth;
 ink.setAttribute('points','');trace(pointer,e);
 stage.setPointerCapture(e.pointerId);dwell=0;hero.classList.remove('return');
 if(!native&&!paused&&clock()>=whiteUntil)stage.setAttribute('data-hold','')
};
stage.onpointermove=e=>{
 if(!pointer){hover(e);if(key==='gaze'&&(native||!paused))gaze(e);return}
 if(pointer.id!==e.pointerId||pointer.held)return;
 const dx=e.clientX-pointer.x,dy=e.clientY-pointer.y;
 if(!drag&&Math.hypot(dx,dy)<pointer.threshold)return;
 const vx=e.clientX-pointer.lx,vy=e.clientY-pointer.ly;
 if(!drag||Math.hypot(vx,vy)>4){face=heading(vx,vy,8,drag?face:null,.122);pointer.lx=e.clientX;pointer.ly=e.clientY}
 moveTime=clock();
 if(!drag){drag=true;stride=0;stroke=clock();stage.removeAttribute('data-hold')}
 trace(pointer,e);
 const bound=(v,max)=>clamp(v,-Math.max(0,max),Math.max(0,max));
 const x=bound(dx,(stage.clientWidth-hero.clientWidth*.85)/2);
 const y=bound(dy,(stage.clientHeight-hero.clientHeight*.93)/2);
 hero.style.transform='translate3d('+x+'px,'+y+'px,0)';
 draw()
};
stage.onpointerleave=()=>{
 if(pointer)return;
 over=false;dwell=0;tracking=false;aim=null;
 if(native&&key==='hover')enter('idle');
 if(!native&&auto&&key==='breath')nextAt=Math.max(1800,nextAt)
};
function endPointer(cancel){
 if(!pointer)return;
 if(!cancel&&clock()-pointer.start>=760)hold();
 const p=pointer;pointer=null;
 rune.style.opacity='0';
 const when=clock();
 const spell=drag&&!cancel&&!native&&!paused?recognize(p,when):'';
 const moved=drag;drag=false;dwell=0;
 if(stage.hasPointerCapture(p.id))stage.releasePointerCapture(p.id);
 stage.removeAttribute('data-hold');hero.classList.add('return');hero.style.transform='';
 ignoreUntil=clock()+520;
 if(spell&&(when>=castAfter||isFollow(spell))&&castRune(spell))castAfter=when+680;
 if(moved||cancel){seen='';resetClock();if(native&&key==='hover')enter('idle');else draw();return}
 if(native||paused||p.held||key==='gaze'||key==='move')return;
 const t=clock(),rapid=t-lastTap<320;lastTap=t;
 if(rapid||t-p.start>460||queued)return;
 if(royal){clearMagic();enter('breath');return}
 const next=nextAction(true);
 if(key==='breath'||key==='greet'||t-started>360)tapPet(p,next,t)
}
stage.onpointerup=e=>{
 if(!pointer||e.pointerId!==pointer.id)return;
 // A fast swipe can reach pointerup without a delivered pointermove.
 if(!drag&&!pointer.held&&Math.hypot(e.clientX-pointer.x,e.clientY-pointer.y)>=pointer.threshold){drag=true;moveTime=clock()}
 if(drag)trace(pointer,e);
 const moved=drag;
 endPointer(false);over=e.pointerType!=='touch'&&onBody(e);
 if(moved){over=false;tracking=false;aim=null;overTime=0}
};
stage.onpointercancel=e=>{if(pointer?.id===e.pointerId)endPointer(true)};
stage.onlostpointercapture=e=>{if(pointer?.id===e.pointerId)endPointer(true)};
window.addEventListener('blur',()=>{endPointer(true);dwell=0;over=false;tracking=false;aim=null;if(native&&key==='hover')enter('idle')});
document.onkeydown=e=>{
 if(native||screenDialog.open||e.altKey||e.metaKey||e.ctrlKey||e.repeat)return;
 if(e.code==='KeyR'){empire();return}
 if(e.key==='Escape'&&royal){clearMagic();enter('breath');return}
 if(e.key==='Escape'&&queued){queued=primed=armed=null;announce('已取消下一式');return}
 if(e.code==='Space'&&!(e.target.matches('button')&&e.target.matches(':focus-visible'))){e.preventDefault();$('#pause').click()}
 else if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();freeze(e.key==='ArrowRight'?1:-1)}
};
