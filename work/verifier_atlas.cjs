const {chromium}=require('C:/Users/arsen/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const {pathToFileURL}=require('node:url');
const path=require('node:path');
const assert=require('node:assert/strict');
(async()=>{
 const br=await chromium.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless:true});
 try{
  const pg=await br.newPage({viewport:{width:1100,height:800}}),errs=[];
  pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto(pathToFileURL(path.resolve('outputs/Atlas_des_superpositions.html')).href);
  await pg.waitForFunction(()=>document.getElementById('base').naturalWidth>0);
  assert.equal(await pg.locator('#which option').count(),56);
  assert.match(await pg.locator('#title').textContent(),/A1-A6/);
  await pg.selectOption('#reference','wax');
  await pg.locator('#level').evaluate(el=>{el.value='75';el.dispatchEvent(new Event('input',{bubbles:true}))});assert.equal(await pg.locator('#layer').evaluate(x=>x.style.opacity),'0.75');
  await pg.click('#next');await pg.selectOption('#scope','all');assert.equal(await pg.locator('#which option').count(),197);
  await pg.selectOption('#family','B 1');assert(await pg.locator('#overlay').isHidden());
  await pg.selectOption('#scope','fit');assert.equal(await pg.locator('#counter').innerText(),'Aucun témoin');
  assert.deepEqual(errs,[]);console.log('Atlas lu dans Edge : 197 fiches, 56 images recalées, sélection, comparaison et curseur contrôlés.');
 } finally {await br.close()}
})().catch(e=>{console.error(String(e.message).split('\n').slice(0,7).map(s=>s.slice(0,230)).join('\n'));process.exitCode=1});
