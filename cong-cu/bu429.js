const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
await Promise.all([['2027-01-04T09:30:00+07:00','2027-01-04'],['2027-01-05T09:30:00+07:00','2027-01-05'],['2027-01-11T09:30:00+07:00','2027-01-11']].map(async([t,d])=>{
const c=await b.newContext({viewport:{width:390,height:844}});const p=await c.newPage();await p.clock.install({time:new Date(t)});const er=[];p.on('pageerror',e=>er.push(e.message));
await p.route(/live\.json/,async r=>{const x=await r.fetch();const j=await x.json();j.at=d;await r.fulfill({response:x,json:j})});
await p.goto('http://localhost:8341/index.html');await p.waitForTimeout(3500);await p.clock.runFor(3000);await p.waitForTimeout(1200);
const x=await p.evaluate(()=>document.body.innerText);const i=x.indexOf('Việc hôm nay');console.log('=====',t,er,'\n'+x.slice(i,i+330))}));
await b.close()})()
