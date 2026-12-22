// Free casting in the offline viewer. All effects follow the pose clock.
const fx=$('#fx');
const effects=createSpellFX(fx),runes={tempest:'↑',grimoire:'↓',aegis:'←',legion:'→',eclipse:'○'};
const recipes=[
 ['grimoire','legion','钢铁军团','jade'],['aegis','tempest','逆转雷霆','storm'],
 ['tempest','eclipse','雷吞黑日','sun'],['eclipse','grimoire','禁书回响','void']
];
let fxTime=0,bursts=[],primed=null,armed=null,petAt=-Infinity;
function burst(type,kind='jade',x=288,y=273){
 bursts.push({type,kind,x,y,born:fxTime,age:0});
 if(bursts.length>12)bursts.shift()
}
// A one-shot, interruptible sequence. No timer can replay it in the background.
let royal=null;
function regalNext(){
 if(!royal)return false;
 const part=royal.left.shift();
 if(!part){royal=null;return false}
 royal.cue=0;
 enter(part);
 announce(({legion:'君临 · 万军听令',eclipse:'君临 · 日蚀降临',throne:'君临 · 白金王座'})[part]);
 burst('combo',part==='legion'?'jade':part==='eclipse'?'void':'sun');

 return true
}
function regalCue(){
 if(!royal)return;
 // Cues follow decoded frames, including when the user slows the movie.
 const cues={legion:[14,27,36],eclipse:[14,24,32],throne:[16,39,69]};
 if(step<cues[key]?.[royal.cue]||royal.cue>=3)return;
 royal.cue++;
 if(key==='legion'){
  for(const x of [119,457])burst('hit','storm',x,190);
  if(royal.cue===2)burst('combo','jade')
 }else if(key==='eclipse'){
  const a=royal.cue*.56;
  for(let i=0;i<5;i++)burst('hit',i%2?'sun':'void',288+205*Math.cos(a+i*1.257),293+210*Math.sin(a+i*1.257));
  if(royal.cue===2)burst('combo','void')
 }else{
  burst('crown','sun')
 }
}
function empire(){
 if(native||royal)return;
 endPointer(true);clearMagic();paused=false;queued=null;
 royal={left:['legion','eclipse','throne'],cue:0};regalNext()
}
function clearMagic(){
 royal=null;primed=armed=null;bursts=[];effects.clear();signal.hidden=true
}
function onSpellStart(k){
 if(!armed)return;
 const [a,b,name,color]=armed;armed=null;
 // A demo might still have been finishing when the pair was drawn.
 if(k===a){armed=[a,b,name,color];queued=b;announce('接招 · '+titles[b]);return}
 if(k!==b)return;
 announce('连招 · '+name);
 burst('combo',color)
}
function isFollow(k){
 return primed&&clock()-primed.t<=5000&&
  (primed.key===key||primed.key===queued||key==='breath'||key==='greet')&&
  recipes.find(r=>r[0]===primed.key&&r[1]===k)
}
function castRune(k){
 if(native||!runes[k])return false;
 const t=clock(),combo=isFollow(k);
 if(royal){clearMagic();enter('breath')}
 const pending=combo&&queued===combo[0];
 if(!pending&&!requestSpell(k))return false;
 const color=({tempest:'storm',eclipse:'sun',legion:'storm'})[k]||'jade';
 burst('cast',color,407,245);
 if(combo){
  primed=null;armed=combo;
  if(!queued&&key===k)onSpellStart(k);
  else announce('连招待发 · '+combo[2])
 }else{
  primed={key:k,t};
  if(!queued){
   const follow=recipes.find(r=>r[0]===k);
   announce(titles[k]+(follow?'　接 '+runes[follow[1]]+' 试试':''))
  }
 }
 return true
}
[...$('#rites').children].forEach((button,i)=>{
 const k=Object.keys(runes)[i];button.dataset.rite=k;
 button.onclick=()=>{
  if(paused){paused=false;status(titles[key]);resetClock()}
  if(primed&&clock()-primed.t>5000)primed=null;
  if(!primed&&!queued&&!['breath','greet','gaze','move'].includes(key))enter('breath');
  if(!castRune(k))announce(queued?'已留一式 · 按 Esc 取消':'稍候再施法')
 }
});
function tapPet(p,next,t){
 const box=hero.getBoundingClientRect(),x=(p.x-box.left)/box.width,y=(p.y-box.top)/box.height;
 if(y<.29&&Math.abs(x-.5)<.17){
  if(t-petAt<1300)return;
  petAt=t;
  if(key==='breath')enter('greet');
  burst('pet','jade',288,126);announce('Doom 向你颔首');return
 }
 const spell=x>.625&&y<.56?'bolt':y>.72?'legion':next;
 if(requestSpell(spell)){
  primed=null;burst('cast',spell==='bolt'?'storm':'jade',x*576,y*624)
 }
}

function playTick(dt){
 if(native)return;
 if(!paused)regalCue();
 fxTime+=dt;
 if(primed&&clock()-primed.t>5000)primed=null;
 for(const b of bursts)b.age=fxTime-b.born;
 if(bursts.length)bursts=bursts.filter(b=>b.age<1500);
 effects.draw({time:fxTime,bursts,reduce:reduce.matches})
}
