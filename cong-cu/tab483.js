const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:900}});
await p.goto('https://phuongdinh16112-droid.github.io/bang-gia-nganh-ngach/',{waitUntil:'networkidle',timeout:60000}).catch(()=>{});await p.waitForTimeout(3000);
const bs=await p.$$eval('button',x=>x.map(e=>e.innerText.trim()).filter(Boolean).slice(0,30));console.log(JSON.stringify(bs));
for(const t of ['Tín hiệu','Bộ máy']){const h=p.locator('button',{hasText:t}).first();if(await h.count()){await h.click();await p.waitForTimeout(2500);console.log('=====',t);console.log((await p.evaluate(()=>document.body.innerText)).slice(0,9000));}}
await b.close()})()
