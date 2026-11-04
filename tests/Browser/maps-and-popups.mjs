import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
const {chromium} = await import(process.env.PLAYWRIGHT_MODULE || 'playwright');
const browser = await chromium.launch({executablePath:'/usr/bin/google-chrome',headless:true,args:['--no-sandbox']});
const page = await browser.newPage();
const base = process.env.QA_URL || 'http://127.0.0.1:8123';
const errors = [];
page.on('pageerror', error => errors.push(error.message));
await fs.mkdir('artifacts/maps-popups-qa',{recursive:true});
let checks = 0;
for(const width of [375,390,768,1024,1440,1920]) {
 await page.setViewportSize({width,height:900});
 for(const [path,button,title] of [
  ['/contact','Send a message ↗','Contact Us'],
  ['/trade-in','Start your trade-in request ↗','Trade-In Request'],
  ['/warranty','Ask a question ↗','Warranty question'],
  ['/guarantee','Ask a question ↗','Guarantee question'],
  ['/nationwide-delivery','Ask a question ↗','Delivery question'],
 ]) {
  await page.goto(base+path,{waitUntil:'domcontentloaded'});
  const reject = page.getByRole('button',{name:'Reject Optional',exact:true});
  if(await reject.isVisible())await reject.click();
  assert.equal(await page.locator('main form').count(),0,`${path}: inline lead form`);
  if(path==='/contact') {
   assert.equal(await page.locator('.site-map iframe').getAttribute('loading'),'eager');
   assert.ok(await page.locator('.site-map iframe').getAttribute('src'));
   const bounds=await page.evaluate(()=>({map:document.querySelector('.site-map').getBoundingClientRect().bottom,footer:document.querySelector('footer').getBoundingClientRect().top,overflow:document.documentElement.scrollWidth>innerWidth}));
   assert.ok(bounds.map<=bounds.footer,'map overlaps footer');assert.equal(bounds.overflow,false);
   await page.screenshot({path:`artifacts/maps-popups-qa/contact-${width}.jpg`,quality:80,fullPage:true});
  }
  if(path==='/warranty')await page.getByRole('heading',{level:1,name:'90-Day / 3,000-Mile Limited Warranty'}).waitFor();
  await page.getByRole('button',{name:button,exact:true}).click();
  const dialog=page.getByRole('dialog',{name:title,exact:true});await dialog.waitFor();
  assert.equal(await dialog.locator('form').count(),1);
  assert.equal(await dialog.locator('form').evaluate(form=>form.checkValidity()),false);
  if(path==='/trade-in'){await dialog.getByLabel('Year *',{exact:true}).fill('2021');await dialog.getByLabel('Make *',{exact:true}).fill('Toyota');}
  if(path==='/warranty')await dialog.getByLabel('Stock number / VIN, if known',{exact:true}).fill('QA-STOCK-209');
  await page.keyboard.press('Shift+Tab');assert.ok(await dialog.evaluate(d=>d.contains(document.activeElement)));
  assert.ok(await dialog.evaluate(d=>d.getBoundingClientRect().height<=innerHeight));
  if(width===390||width===1440)await page.screenshot({path:`artifacts/maps-popups-qa/${path.slice(1)}-popup-${width}.jpg`,quality:80});
  await page.keyboard.press('Escape');await dialog.waitFor({state:'hidden'});
  if(path==='/warranty') {await page.getByRole('button',{name:button,exact:true}).click();assert.equal(await page.getByLabel('Stock number / VIN, if known',{exact:true}).inputValue(),'QA-STOCK-209');await page.keyboard.press('Escape');}
  checks++;
 }
 await page.goto(base,{waitUntil:'domcontentloaded'});
 assert.equal(await page.locator('.site-map iframe').getAttribute('loading'),'eager');
}
assert.deepEqual(errors,[]);
await fs.writeFile('artifacts/maps-popups-qa/results.json',JSON.stringify({checks,widths:[375,390,768,1024,1440,1920],errors},null,2));
await browser.close();console.log(JSON.stringify({checks,errors}));
