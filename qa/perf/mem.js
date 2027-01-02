// 후보 본문 메모리 비교(프로세스 실측 PSS): node mem.js 반복수 이름=경로 이름=경로 ...   순서를 번갈아 돌린다
const L=require('./lib');(async()=>{const n=+process.argv[2],C=process.argv.slice(3).map(a=>a.split('=')),R=[];
for(let k=0;k<n;k++)for(const[name,page]of k%2?[...C].reverse():C){const srv=await L.serve({page}),x=await L.open({dev:process.env.QA_DEV||'iphone_land'});await L.launchPid(x);await x.p.goto(srv.url+'dev.html');await L.ready(x.p);await x.p.waitForTimeout(2500);
 const gc=async()=>{await x.s.send('HeapProfiler.collectGarbage');await x.p.waitForTimeout(400);return L.mem(x.b).renderer};const r={name,title:await gc(),peak:0};
 const iv=setInterval(()=>{const m=L.mem(x.b).renderer||0;if(m>r.peak)r.peak=m},120);r.gen=await L.enter(x.p);await x.p.waitForTimeout(3000);clearInterval(iv);await x.p.waitForTimeout(4000);r.play=await gc();
 // 지도 펼치기 비용(메모리 후보는 여기서 그림을 다시 만든다)
 r.map=await L.G(x.p,()=>{const t=performance.now();mapUI();const a=performance.now()-t;closeUI();return Math.round(a)});r.map2=await L.G(x.p,()=>{const t=performance.now();mapUI();const a=performance.now()-t;closeUI();return Math.round(a)});
 await x.p.waitForTimeout(4000);r.afterMap=await gc();r.err=x.err.filter(e=>/pageerror/.test(e)).length;R.push(r);console.log(JSON.stringify(r));await x.close();srv.close()}
const o={runs:R,med:{}};for(const[name]of C){const a=R.filter(r=>r.name===name);o.med[name]={};for(const k of['title','peak','play','afterMap','gen','map','map2'])o.med[name][k]=a.map(r=>r[k]).sort((x,y)=>x-y)[a.length>>1]}console.log(JSON.stringify(o.med,null,1));L.out('mem'+(process.env.QA_TAG||''),o)})().catch(e=>{console.error(e);process.exit(1)});
