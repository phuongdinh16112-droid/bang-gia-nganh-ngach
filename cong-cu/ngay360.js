const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
await Promise.all([['2026-12-30T08:00:00+07:00','a'],['2026-12-30T10:00:00+07:00','b'],['2026-12-31T08:30:00+07:00','c'],['2026-12-31T10:00:00+07:00','d'],['2027-01-04T09:30:00+07:00','e']].map(async([t,k])=>{
const c=await b.newContext({viewport:{width:390,height:844}});const p=await c.newPage();await p.clock.install({time:new Date(t)});const er=[];p.on('pageerror',e=>er.push(e.message));
await p.goto('http://localhost:8341/index.html');await p.waitForTimeout(3500);await p.clock.runFor(3000);await p.waitForTimeout(1200);
const x=await p.evaluate(()=>document.body.innerText);const i=x.indexOf('Việc hôm nay');console.log('=====',t,er,'\n'+x.slice(i,x.indexOf('Danh sách chờ')).slice(0,900));await p.screenshot({path:'ngay360_'+k+'.png'})}));
await b.close()})()
