const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const [,,ngay,out,w]=process.argv;const p=await b.newPage({viewport:{width:+w,height:844}});p.on('pageerror',e=>console.log('LOI',e.message));
await p.clock.install({time:new Date(ngay)});await p.goto('http://localhost:8341/');await p.waitForTimeout(3000);await p.clock.runFor(3000);await p.locator('#tabs button').first().click();await p.waitForTimeout(500);
console.log(ngay,w,(await p.locator('#today').innerText()).replace(/\n+/g,' | '));await p.locator('#today').screenshot({path:out});await b.close()})()
