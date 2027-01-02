// 첫 로딩: node load.js [기기] [Mbps|0] [cpu배수]   예) node load.js iphone_land 20 4
const L=require('./lib');(async()=>{const[dev='pc720',mb='0',cpu='1']=process.argv.slice(2);
const srv=await L.serve({gzip:+mb>0,page:process.env.QA_PAGE}),x=await L.open({dev,srv,cpu:+cpu});await L.launchPid(x);
if(+mb)await x.s.send('Network.enable'),await x.s.send('Network.emulateNetworkConditions',{offline:false,latency:40,downloadThroughput:+mb*125000,uploadThroughput:1e6});
const run=async kind=>{srv.log.length=0;const t=Date.now();let peak={};const iv=setInterval(()=>{const m=L.mem(x.b);if((m.renderer||0)>(peak.renderer||0))peak=m},400);
 kind==='첫방문'?await x.p.goto(srv.url+'dev.html',{waitUntil:'commit'}):await x.p.reload({waitUntil:'commit'});await L.ready(x.p,300000);const title=Date.now()-t;
 const nv=await x.p.evaluate(()=>{const n=performance.getEntriesByType('navigation')[0],fp=performance.getEntriesByName('first-contentful-paint')[0];return{fcp:fp?Math.round(fp.startTime):null,dcl:Math.round(n.domContentLoadedEventEnd)}});
 await x.p.waitForTimeout(3000);clearInterval(iv);const m=L.mem(x.b);return{kind,title,...nv,req:srv.log.length,r304:srv.log.filter(e=>e.s===304).length,MB:+(srv.log.reduce((a,e)=>a+e.b,0)/1e6).toFixed(1),peakRenderer:peak.renderer,after:m}};
const r=[await run('첫방문'),await run('새로고침')];const a=Date.now();const gen=await L.enter(x.p);await x.p.waitForTimeout(3000);
const o={dev,mbps:+mb||'제한 없음',cpu:+cpu,runs:r,worldGenMs:gen,inGame:L.mem(x.b),errors:x.err.slice(0,8)};L.out(`load_${dev}_${mb}_${cpu}`,o);console.log(JSON.stringify(o));await x.close();srv.close()})().catch(e=>{console.error(e);process.exit(1)});
