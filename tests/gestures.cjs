// node tests/gestures.cjs index.html <optional diagnostic folder>
const {chromium}=require('playwright'),assert=require('node:assert/strict');
const path=require('node:path'),{pathToFileURL}=require('node:url');
(async()=>{
 const file=pathToFileURL(path.resolve(process.argv[2]||'index.html')).href;
 const output=process.argv[3];
 const b=await chromium.launch({channel:process.env.PLAYWRIGHT_BROWSERS_PATH?undefined:'chrome',headless:true,args:['--mute-audio','--disable-background-networking']});
 try{
 const p=await b.newPage({offline:true,viewport:{width:1160,height:890}});
 const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const at=k=>p.locator('[data-id="'+k+'"]'), idle=()=>at('breath').click();
 const wait=n=>p.waitForTimeout(n);
 const check=async k=>{await p.waitForSelector('[data-id="'+k+'"][aria-pressed="true"]',{timeout:1300});console.log('ok',k)};
 const pose=k=>p.waitForFunction(k=>document.querySelector('#doom').dataset.frame?.startsWith(k+'-'),k,{timeout:1600});
 const snap=async label=>{if(output)await p.screenshot({path:path.resolve(output,label+'.png')})};
 await p.goto(file,{timeout:32000});await pose('breath');
 assert.equal(await p.locator('nav button').count(),15);
 const {x,y,width:w,height:h}=await p.locator('#doom').boundingBox();
 const cx=x+w/2,cy=y+h/2;
 const point=(u,v)=>p.mouse.move(cx+w*u,cy+w*v);
 async function flick(x,y){
  await point(0,0);await p.mouse.down();await point(.5*x,.5*y);
  await wait(40);await point(x,y);await p.mouse.up()
 }
 async function circle(sign=1,turns=1){
  await point(.175,0);await p.mouse.down();
  for(let i=1;i<=24*turns;i++){
   const a=2*Math.PI*i/24*sign;
   await point(.175*Math.cos(a),.175*Math.sin(a))
  }
  await p.mouse.up()
 }
 // The new gestures must not turn ordinary motion into repeated casts.
 await idle();await flick(.09,0);await check('breath');
 await point(0,0);await p.mouse.down();await point(.38,0);await wait(540);await p.mouse.up();await check('breath');
 await circle(1,.5);await check('breath');
 for(const [dx,dy,k] of [[0,-.32,'tempest'],[0,.32,'grimoire'],[-.32,0,'aegis'],[.32,0,'legion']]){
  await idle();await wait(1140);await flick(dx,dy);await check(k);await pose(k)
 }
 for(const sign of [1,-1]){
  await idle();await wait(1150);await circle(sign);await check('eclipse');await pose('eclipse')
 }
 await wait(1390);await snap('solar');await flick(0,-.32);
 assert.match(await p.locator('#signal').innerText(),/雷霆裁决/);
 await p.keyboard.press('Escape');assert.match(await p.locator('#signal').innerText(),/取消/);
 await at('grimoire').click();await wait(2090);await snap('spellbook');
 await at('tempest').click();await wait(1880);await snap('charged');
 await p.locator('#pause').click();await flick(0,.32);await check('tempest');
 await p.locator('#zoom').click();await flick(0,-.32);await check('idle');
 for(const [i,k] of ['task','wake','wait','fail','review','gaze','move'].entries()){
  await at(k).click();await wait(295);await check(k);await snap('native-'+i)
 }
 await p.locator('#zoom').click();await idle();
 await p.setViewportSize({width:390,height:844});await at('grimoire').click();await wait(2000);await snap('phone');
 assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),390);
 assert.deepEqual(errors,[]);console.log('PASS')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
