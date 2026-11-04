import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
const {chromium} = await import(process.env.PLAYWRIGHT_MODULE || 'playwright');
const browser = await chromium.launch({executablePath:'/usr/bin/google-chrome',headless:true,args:['--no-sandbox']});
const page = await browser.newPage();
const base = process.env.QA_URL || 'http://127.0.0.1:8123';
const errors = [];
page.on('pageerror', error => errors.push(error.message));
await fs.mkdir('artifacts/popup-submission-qa',{recursive:true});
let scenarios = 0;
for(const width of [390,1440]) {
 await page.setViewportSize({width,height:900});
 for(const [path,trigger,endpoint] of [
  ['/contact','Send a message ↗','/contact'],
  ['/warranty','Ask a question ↗','/contact'],
  ['/trade-in','Start your trade-in request ↗','/trade-in'],
 ]) {
  const response=await page.goto(base+path,{waitUntil:'domcontentloaded'});
  const reject=page.getByRole('button',{name:'Reject Optional',exact:true});
  if(await reject.isVisible())await reject.click();
  const snapshot=JSON.parse((await response.text()).match(/<script data-page="app" type="application\/json">([\s\S]*?)<\/script>/)[1]);
  await page.getByRole('button',{name:trigger,exact:true}).click();
  const dialog=page.getByRole('dialog');
  await dialog.getByLabel('First name *',{exact:true}).fill('QA Test');
  await dialog.getByLabel('Phone *',{exact:true}).fill('8455550100');
  if(path==='/trade-in') {
   for(const [label,value] of [['Year *','2021'],['Mileage *','30000'],['Make *','Toyota'],['Model *','Camry']])await dialog.getByLabel(label,{exact:true}).fill(value);
  }
  if(path==='/warranty')await dialog.getByLabel('Stock number / VIN, if known',{exact:true}).fill('QA-209');
  const posts=[];
  const message='We could not deliver your request. Your details are preserved; please try again or call our team.';
  const handler=async route=>{
   if(route.request().method()!=='POST')return route.continue();
   posts.push(route.request().postDataJSON());
   const failed=posts.length===1;
   await route.fulfill({status:200,contentType:'application/json',headers:{'X-Inertia':'true'},body:JSON.stringify({...snapshot,props:{...snapshot.props,errors:failed?{submission:message}:{},flash:failed?{}:{success:'Request received.'}}})});
  };
  await page.route(base+endpoint,handler);
  await dialog.locator('button[type="submit"],form button:not([type])').last().click();
  const alert=dialog.getByRole('alert');await alert.waitFor();
  assert.equal(await alert.textContent(),message);
  assert.ok(await alert.evaluate(node=>document.activeElement===node));
  assert.equal(await dialog.getByLabel('First name *',{exact:true}).inputValue(),'QA Test');
  await page.screenshot({path:`artifacts/popup-submission-qa/${path.slice(1)}-error-${width}.jpg`,quality:80});
  await dialog.locator('button[type="submit"],form button:not([type])').last().click();
  await dialog.getByText('Thanks for reaching out.',{exact:true}).waitFor();
  assert.ok(await dialog.getByRole('heading',{name:'Thanks for reaching out.',exact:true}).evaluate(node=>document.activeElement===node));
  assert.equal(posts.length,2);
  assert.equal(posts[0].submission_id,posts[1].submission_id);
  if(path==='/warranty'){assert.equal(posts[0].subject,'Warranty question');assert.equal(posts[0].vehicle_reference,'QA-209');}
  if(path==='/trade-in'){assert.equal(posts[0].make,'Toyota');assert.equal(posts[0].model,'Camry');}
  await page.screenshot({path:`artifacts/popup-submission-qa/${path.slice(1)}-success-${width}.jpg`,quality:80});
  await page.unroute(base+endpoint,handler);
  scenarios++;
 }
}
assert.deepEqual(errors,[]);
await fs.writeFile('artifacts/popup-submission-qa/results.json',JSON.stringify({scenarios,mockedPosts:scenarios*2,errors},null,2));
await browser.close();console.log(JSON.stringify({scenarios,mockedPosts:scenarios*2,errors}));
