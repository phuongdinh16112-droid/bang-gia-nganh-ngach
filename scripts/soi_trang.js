// Soi từng tab của trang ở một cỡ màn hình: chữ đè nhau, chữ/bảng bị cắt, ngày bán trước ngày mua mà không ghi năm, số -0, chữ lạ, lỗi JS.
// Chạy: for w in 360 390 1280; do node scripts/soi_trang.js $w & done; wait
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const R=path.join(__dirname,'..');const S=http.createServer((q,r)=>{let u=decodeURIComponent(q.url.split('?')[0]);if(u=='/')u='/index.html';let f=path.join(R,u);fs.existsSync(f)?r.end(fs.readFileSync(f)):(r.statusCode=404,r.end())}).listen(8125+(+process.argv[2])%100);
let bad=0;(async()=>{const b=await chromium.launch();for(const w of[+process.argv[2]]){const p=await b.newPage({viewport:{width:w,height:900}});const e=[];p.on('pageerror',x=>e.push(x.message));await p.goto('http://localhost:'+(8125+(+process.argv[2])%100)+'/',{waitUntil:'load'});await p.waitForTimeout(3000);
const tabs=await p.evaluate(()=>[...document.querySelectorAll('nav [data-t],nav button,nav a,.tabs button')].map(x=>x.dataset.t||x.textContent.trim()));
for(let k=0;k<tabs.length;k++){await p.evaluate(k=>{[...document.querySelectorAll('nav [data-t],nav button,nav a,.tabs button')][k].click()},k);await p.waitForTimeout(700);
const o=await p.evaluate(()=>{for(let i=0;i<8;i++){const m=document.querySelector('#fd .more');if(m&&m.offsetParent)m.click()}
const out=[],vis=(n)=>n.checkVisibility()&&n.getClientRects().length;const tx=document.body.innerText;for(const w of['undefined','NaN','null','Infinity','[object'])if(tx.includes(w))out.push('chu la: '+w);
// chu de len nhau trong cung mot hang
for(const r of document.querySelectorAll('div,a,li,tr,summary,button')){if(!vis(r)||r.children.length<2||r.children.length>14)continue;const c=[...r.children].filter(x=>vis(x)&&x.textContent.trim()&&getComputedStyle(x).position!=='absolute'&&!/^(inline|contents)$/.test(getComputedStyle(x).display)||x.matches('.fr>*'));
 const B=c.map(x=>{const g=document.createRange();g.selectNodeContents(x);if(!x.matches('.fr>*')){const q=x.getBoundingClientRect();if([...x.querySelectorAll('*')].some(y=>getComputedStyle(y).position==='absolute'))return []}const R0=x.getBoundingClientRect(),a=[...g.getClientRects()].filter(z=>z.top>=R0.top-3&&z.bottom<=R0.bottom+3&&z.width>1&&z.height>1);return a});
 lap:for(let i=0;i<c.length;i++)for(let j=i+1;j<c.length;j++)for(const a of B[i])for(const d of B[j]){const x=Math.min(a.right,d.right)-Math.max(a.left,d.left),y=Math.min(a.bottom-a.height/4,d.bottom-d.height/4)-Math.max(a.top+a.height/4,d.top+d.height/4);if(x>2&&y>2){out.push('de: '+r.innerText.replace(/\s+/g,' ').slice(0,70));break lap}}}
// bi cat
for(const n of document.querySelectorAll('span,b,button,a'))if(vis(n)&&n.scrollWidth>n.clientWidth+2&&n.clientWidth>0&&getComputedStyle(n).overflow==='hidden')out.push('cat: '+n.textContent.slice(0,40));
// ngay mua sau ngay ban ma khong ghi nam
for(const r of document.querySelectorAll('.fr,.ew')){const m=r.textContent.match(/(\d\d)\/(\d\d) → (\d\d)\/(\d\d)(\/\d\d)?/);if(m&&vis(r)&&!m[5]&&(m[4]+m[3])<(m[2]+m[1]))out.push('ngay nguoc: '+r.innerText.replace(/\s+/g,' ').slice(0,70))}
if(/(^|\s)-0(,0+)?%?(\s|$)/.test(tx))out.push('so -0');if(innerWidth>1000)for(const q of document.querySelectorAll('.scroll'))if(vis(q)&&q.scrollWidth>q.clientWidth+2)out.push('bang bi cat '+(q.scrollWidth-q.clientWidth)+'px: '+(q.innerText||'').slice(0,30).replace(/\s+/g,' '));if(document.documentElement.scrollWidth>innerWidth+1)out.push('tran ngang '+(document.documentElement.scrollWidth-innerWidth));
return [[...new Set(out)],document.querySelectorAll('.fr').length]});if(o[0].length){bad++;console.log(w,tabs[k],JSON.stringify(o[0].slice(0,12)))}}
if(e.length){bad++;console.log(w,'LOI JS',e)}if(!tabs.length){bad++;console.log(w,'khong thay tab')}}await b.close();console.log(process.argv[2],bad?bad+' cho can xem':'sach');process.exit(bad?1:0)})()
