// node tests/desk.cjs index.html [capture-directory]
const {chromium}=require('playwright'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),path=require('node:path');
(async()=>{
 const browser=await chromium.launch({channel:process.env.PLAYWRIGHT_BROWSERS_PATH?undefined:'chrome',headless:true,args:['--mute-audio','--disable-background-networking']});
 try{
  const p=await browser.newPage({offline:true,viewport:{width:1080,height:850}});
  const errors=[];p.on('pageerror',e=>errors.push(e.message));
  const folder=process.argv[3],wait=n=>p.waitForTimeout(n);
  const shot=async name=>{if(folder)await p.screenshot({omitBackground:true,path:path.resolve(folder,name+'.png')})};
  const pose=k=>p.waitForFunction(k=>document.querySelector('#doom').dataset.frame?.startsWith(k+'-'),k,{timeout:8000});
  const file=pathToFileURL(path.resolve(process.argv[2]||'index.html')).href;
  await p.goto(file);await pose('breath');
  const box=await p.locator('#doom').boundingBox();
  const tap=(x,y)=>p.mouse.click(box.x+x*box.width,box.y+y*box.height);
  await tap(.5,.19);await pose('greet');await wait(450);
  await tap(.705,.40);await pose('bolt');
  await p.keyboard.press('r');await pose('legion');await wait(2180);await shot('sequence-army');
  await pose('eclipse');await wait(2150);await shot('sequence-sun');
  await pose('ascend');await pose('throne');await wait(2200);await shot('sequence-throne');
  await p.keyboard.press('Escape');await pose('breath');
  const cast=k=>p.locator('#rites [data-rite="'+k+'"]').click();
  await p.locator('nav [data-id="breath"]').click();
  await cast('grimoire');await cast('legion');
  await pose('legion');assert.match(await p.locator('#signal').innerText(),/钢铁军团/);
  assert.deepEqual(errors,[]);console.log('PASS · tap zones, sovereign sequence, combos')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
