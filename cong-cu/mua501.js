const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const [,,out,w]=process.argv;const p=await b.newPage({viewport:{width:+w,height:844}});p.on('pageerror',e=>console.log('LOI',e.message));
await p.route('http://localhost:8341/',async r=>{const x=await r.fetch();r.fulfill({response:x,body:(await x.text()).replace('const sxP =','let sxP =').replace('function vniUp()','window.__t=(c)=>eval(c);function vniUp()')})});await p.goto('http://localhost:8341/');await p.waitForTimeout(3000);await p.locator('#tabs button').first().click();
console.log(await p.evaluate(()=>window.__t('('+(()=>{const td=vnToday();TIN.px.NT2=24500;TIN.px.MWG=65200;TIN.px.VCP=39400;TIN.sf={day:td,x:{NT2:{st:'cho',w:.05,lim:23800,sell:'2027-01-15'},MWG:{st:'cam',tgt:69000,by:'2027-01-12',sell:'2027-01-15'}},y:{}};
sxP=()=>[{s:'VCP',d:td,wt:.1,p:39400}];TIN.sx={...(TIN.sx||{}),sell:'2027-03-29'};
TIN.nao=[...(TIN.nao||[]),{s:'CST',ok:1,st:'canh',lo:13.5,hi:13.9,sl:13.1,tp:15.9,w:5,ly:'thử',s0:1}];drawToday();drawWait();return document.querySelector('#today').innerText.replace(/\n+/g,' | ')}).toString()+')()')));
await p.screenshot({path:out});await b.close()})()
