const {chromium}=require('playwright');
const assert=require('node:assert/strict'),path=require('node:path'),{pathToFileURL}=require('node:url');
const fs=require('node:fs'), md=b=>require('node:crypto').createHash('sha256').update(b).digest('hex');
(async()=>{
 const file=process.argv[2],id=process.argv[3]||'run';
 const b=await chromium.launch({channel:process.env.PLAYWRIGHT_BROWSERS_PATH?undefined:'chrome',headless:true,args:['--mute-audio','--disable-background-networking','--no-first-run']});
 const page=await b.newPage({offline:true,viewport:{width:1100,height:838}});
 const log=(...a)=>console.log(...a),f=()=>page.getAttribute('#doom','data-frame',{timeout:2000}),btn=k=>page.locator('[data-id="'+k+'"]'),mode=()=>page.textContent('output');
 const wait=t=>page.waitForTimeout(t);
 page.setDefaultTimeout(4200);
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 try{
 await page.goto(pathToFileURL(path.resolve(file)).href,{timeout:22000});
 await page.waitForSelector('#doom[data-frame]');log('initial',await f(),await page.locator('nav button').count());
 const mid=async()=>{let h=await page.locator('#doom').boundingBox();return [h.x+h.width/2,h.y+h.height*.44]};
 const move=async(x,y)=>page.mouse.move(x,y),off=()=>move(5,5);
 let [x,y]=await mid();
 await move(x,y);await wait(745);assert.match(await f(),/^greet-/);
 await wait(2140);assert.match(await f(),/^breath-/);
 for(let i=0;i<9;i++){await move(x-323,y);await move(x,y)}
 await wait(800);assert.match(await f(),/^breath-/);log('Hover dwell and jitter ok');
 await page.screenshot({path:id+'-hd.png'});
 await page.mouse.click(x,y);await wait(405);assert.match(await f(),/^relic-/);
 const first=await f();await page.mouse.dblclick(x,y);await wait(200);assert.ok((await f())>first);
 await page.mouse.down();await move(x+123,y+24);await wait(204);assert.match(await f(),/^move01/);
 await move(x-127,y+24);assert.match(await f(),/^move02/);
 await page.mouse.up();assert.match(await f(),/^relic-/);
 await wait(2700);log('click/queue/drag',await f());assert.match(await f(),/^edict-/);
 await wait(410);
 await page.mouse.down();await wait(940);await page.mouse.up();
 assert.equal(await mode(),'敕令');
 await page.waitForFunction(()=>document.querySelector('output').textContent==='白袍加冕');
 await btn('breath').click();await move(x,y);await page.mouse.down();await wait(930);await page.mouse.up();
 assert.equal(await mode(),'绿袍守望');log('queued hold and white cooldown passed');
 await btn('throne').click();
 await wait(240);assert.equal(await mode(),'白袍加冕');
 await off();
 for(const k of ['grimoire','tempest','eclipse','legion','relic','aegis','edict','bolt','shade','ascend','throne','gaze','move']){
  await btn(k).click();await wait(125);log('action',k,await mode(),await f());
  if(k==='legion'){await wait(2160);await page.screenshot({path:id+'-legion.png'})}
 }
 await btn('gaze').click();await move(x+275,y);let gaze=await f();await move(x-275,y);assert.notEqual(gaze,await f());
 await btn('legion').click();await wait(320);await page.locator('#pause').click();let s=await f();await wait(300);assert.equal(s,await f());
 await page.keyboard.press('ArrowRight');await wait(80);assert.notEqual(s,await f());await page.keyboard.press('ArrowLeft');await wait(80);assert.equal(s,await f());
 await page.locator('#slow').click();await page.locator('#pause').click();await wait(365);assert.ok((await f())>s);assert.ok(Number((await f()).slice(-2))-Number(s.slice(-2))<=2);
 await page.locator('#auto').click();log('step and playback ok');
 await page.locator('#zoom').click();await wait(530);
 assert.equal((await page.locator('#doom').boundingBox()).width,192);
 [x,y]=await mid();
 const clip=await page.locator('#doom').boundingBox();
 await page.evaluate(()=>{window.transitions=[];const el=document.querySelector('#doom');new MutationObserver(()=>window.transitions.push([el.dataset.frame,performance.now()])).observe(el,{attributes:true,attributeFilter:['data-frame']})});
 await move(x,y);
 const hashes=new Set(),frames=new Set(),born=Date.now();
 for(let i=0;i<18&&Date.now()-born<2230;i++){
  const before=await f();
  if(!before.startsWith('4-'))break;
  const pic=await page.screenshot({clip});const after=await f();
  if(after.startsWith('4-')){
   // The ornament animates on the embedded WebP clock. The host must not
   // shift the sampling origin or restart that clock as its column changes.
   assert.equal(await page.locator('#doom').evaluate(e=>e.style.backgroundPosition),'0px -832px');
   hashes.add(md(pic));frames.add(before);fs.writeFileSync(id+'-over'+i+'.png',pic)}
  await wait(103)
 }
 const hist=await page.evaluate(()=>window.transitions.map(([s,t])=>[s,Math.round(t-window.transitions[0][1])]));
 log('native hover',Array.from(frames),hashes.size,hist);assert.ok(hashes.size>=1 && hashes.size<=6);assert.ok(new Set(hist.filter(([s])=>s.startsWith('4-')).map(q=>q[0])).size>=3);
 await wait(1120);assert.match(await f(),/^0-/);
 await page.screenshot({path:id+'-native.png'});
 for(let j=0;j<7;j++){await move(x-180,y);await move(x,y)}
 assert.match(await f(),/^4-/);
 await page.mouse.down();await move(x+100,y+90);await wait(175);assert.match(await f(),/^15-/);await page.mouse.up();
 await off();await wait(490);log('native exit',await f());assert.match(await f(),/^0-/);
 for(const [k,r] of Object.entries({wait:6,fail:5,review:8,wake:3,task:7,hover:4,idle:0})){
  await btn(k).click();await wait(67);assert.equal((await f()).split('-')[0],String(r))
 }
 await page.locator('#zoom').click();await page.locator('#cinema').click();
 await page.waitForFunction(()=>document.querySelector('video').currentTime>.1);
 assert.equal(await page.locator('#chapters button').count(),8);
 await page.locator('#chapters button').last().click();await wait(360);assert.ok(await page.locator('video').evaluate(v=>v.currentTime>16));
 await page.keyboard.press('Escape');await wait(100);assert.ok(await page.locator('video').evaluate(v=>v.paused));log('film ok');
 for(const [w,h] of [[390,844],[320,685],[768,980],[1440,900]]){
  await page.setViewportSize({width:w,height:h});let size=await page.evaluate(()=>[document.documentElement.scrollWidth,document.documentElement.scrollHeight]);log('viewport',w,h,size);assert.ok(size[0]<=w);assert.ok(size[1]<=h);
  if(w===390)await page.screenshot({path:id+'-mobile.png'})
 }
 await page.emulateMedia({reducedMotion:'reduce'});await page.reload({timeout:20000});await page.waitForSelector('#doom[data-frame]');let start=await f();await wait(650);assert.equal(await f(),start);
 assert.deepEqual(errors,[]);assert.equal(await page.getAttribute('#doom','data-error'),null);log('PASS')
 }catch(e){log('error',errors,e.message,await f().catch(()=>''));await page.screenshot({path:id+'-failure.png'});throw e}
 finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
