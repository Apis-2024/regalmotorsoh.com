import assert from 'node:assert/strict';
const {chromium} = await import(process.env.PLAYWRIGHT_MODULE || 'playwright');
const browser=await chromium.launch({executablePath:'/usr/bin/google-chrome',headless:true,args:['--no-sandbox']});
const page=await browser.newPage();
const errors=[];page.on('pageerror',e=>errors.push(e.message));
for(const width of [375,390,768,1024,1440,1920]) {
 await page.setViewportSize({width,height:900});
 await page.goto('http://127.0.0.1:8124/inventory/qa-gallery-fixture',{waitUntil:'networkidle'});
 const reject=page.getByRole('button',{name:'Reject Optional',exact:true});if(await reject.isVisible())await reject.click();
 await page.getByRole('button',{name:'Open vehicle photo gallery'}).click();
 await page.getByRole('dialog',{name:'Vehicle photo gallery'}).waitFor();
 const before=await page.locator('.vehicle-lightbox img').getAttribute('src');
 await page.locator('.vehicle-lightbox').getByRole('button',{name:'Next image',exact:true}).click();
 assert.notEqual(await page.locator('.vehicle-lightbox img').getAttribute('src'),before);
 await page.getByRole('button',{name:'Close gallery',exact:true}).click();
 await page.getByRole('button',{name:'Ask About This Vehicle',exact:true}).first().click();
 await page.locator('.contact-modal').waitFor();
 await page.screenshot({path:`artifacts/premium-qa/inquiry-${width}.jpg`,quality:80,fullPage:false});
 await page.keyboard.press('Escape');
 await page.screenshot({path:`artifacts/premium-qa/gallery-fixture-${width}.jpg`,quality:80,fullPage:true});
}
assert.deepEqual(errors,[]);await browser.close();console.log('6 gallery + inquiry viewports passed; 0 JS errors');
