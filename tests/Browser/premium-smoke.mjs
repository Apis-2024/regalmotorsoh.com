import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
const {chromium} = await import(process.env.PLAYWRIGHT_MODULE || 'playwright');
const browser = await chromium.launch({executablePath: '/usr/bin/google-chrome', headless: true, args: ['--no-sandbox']});
const base = process.env.QA_URL || 'http://127.0.0.1:8123';
const output = 'artifacts/premium-qa';
await fs.mkdir(output, {recursive: true});
const context = await browser.newContext();
const page = await context.newPage();
const errors = [];
page.on('pageerror', e => errors.push(e.message));
const results = [];
await page.goto(base+'/inventory');
const detailPath = await page.locator('.vehicle-card').first().getAttribute('href').catch(()=>null);
for (const width of [375,390,768,1024,1440,1920]) {
 await page.setViewportSize({width,height:900});
 for(const route of ['/','/about','/inventory','/contact','/trade-in','/nationwide-delivery','/warranty','/guarantee','/privacy-policy','/terms','/cookie-policy',...(detailPath?[detailPath]:[])]) {
  const response=await page.goto(base+route,{waitUntil:'networkidle'});
  assert.equal(response.status(),200,route);
  if(await page.getByRole('button',{name:'Reject Optional',exact:true}).isVisible()) {await page.getByRole('button',{name:'Reject Optional',exact:true}).click();await page.waitForTimeout(300);}
  assert.equal(await page.locator('header.site-header').count(),1,route+' header');
  assert.equal(await page.locator('footer').count(),1,route+' footer');
  await page.evaluate(async()=>{await Promise.all([...document.images].map(i=>{i.loading='eager';return i.decode().catch(()=>{});}));});
  const state=await page.evaluate(()=>({overflow:document.documentElement.scrollWidth>innerWidth,broken:[...document.images].filter(i=>i.naturalWidth===0).map(i=>i.src)}));
  assert.equal(state.overflow,false,`${route} overflow at ${width}`);
  assert.deepEqual(state.broken,[],`${route} broken images`);
  if(route==='/about') assert.equal(await page.locator('.lifestyle-grid img').count(),8);
  for(const reveal of await page.locator('.reveal').all()) { await reveal.scrollIntoViewIfNeeded(); }
  await page.evaluate(()=>window.scrollTo({top:0,behavior:'instant'}));
  await page.waitForTimeout(700);
  await page.screenshot({path:`${output}/${route==='/'?'home':route.slice(1).replaceAll('/','-')}-${width}.jpg`,quality:80,fullPage:true});
  results.push({route,width,status:response.status(),...state});
 }
}
await page.setViewportSize({width:390,height:844});
await page.goto(base);
await page.getByRole('button',{name:'Open menu',exact:true}).click();
await page.locator('#mobile-navigation a[href="/contact"]').click();
await page.waitForURL('**/contact');
await page.goto(base);
await page.locator('.photo-hero').getByRole('link',{name:'Contact us',exact:true}).click();
await page.waitForURL('**/contact');
await page.goto(base);
await page.locator('.inventory-search input').fill('2020');
await page.locator('.inventory-search button').click();
await page.waitForURL('**/inventory?year_from=2020');
await page.getByRole('button',{name:/^Filters/}).click();
await page.getByRole('dialog',{name:'Find a vehicle'}).waitFor();
await page.getByRole('button',{name:'Close filters'}).click();
const vehicleLink=page.locator('.vehicle-card').first();
if(await vehicleLink.count()) {await vehicleLink.click();await page.waitForLoadState('networkidle');assert.equal(await page.locator('.vehicle-gallery').count(),1);await page.getByRole('button',{name:/Ask About This Vehicle/}).first().click();await page.getByRole('dialog').waitFor();results.push({vehicleInquiry:true});}
assert.deepEqual(errors,[]);
await fs.writeFile(`${output}/results.json`,JSON.stringify({checks:results.length,errors,results},null,2));
await browser.close();
console.log(JSON.stringify({checks:results.length,errors}));
