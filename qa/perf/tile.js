// 바닥 타일 캐시 되풀이 그리기: node tile.js 기기 [캐시칸수 바꿔보기]
// 카메라를 타일 안 6개 위치에 세워 두고, 가만히 있는데도 타일을 다시 그리는지 센다
const L=require('./lib');(async()=>{const[dev='pc1440',cap]=process.argv.slice(2);
const srv=await L.serve({page:process.env.QA_PAGE,swap:cap?[['GCH.size>=30',`GCH.size>=${cap}`],['PVH.size>=30',`PVH.size>=${cap}`]]:[]}),x=await L.open({dev});await L.launchPid(x);await x.p.goto(srv.url+'dev.html');await L.ready(x.p);await L.enter(x.p,{town:0});await L.probe(x.p);
await L.G(x.p,()=>{T1=DAYL*.45;const b=gBuildG,s=gRun,q=window.__t={start:0,done:0,sync:0,syncMs:0};gRun=function(ms){const a=performance.now(),r=s(ms);if(r)q.done++;if(ms>1e6){q.sync++;q.syncMs+=performance.now()-a}return r}});
const o={dev,cap:+cap||30,pos:[]};for(let i=0;i<6;i++){await L.G(x.p,i=>{if(mode!=='play')closeUI();const v=VIL[0];warp(v.x+2.5+i*2,v.y+5.5+(i%3)*4)},i);await x.p.waitForTimeout(3500);
 await x.p.evaluate(()=>{for(const k in __t)__t[k]=0});const r=await L.sample(x.p,2500);const t=await L.G(x.p,()=>{const F=v=>Math.floor(v/GCW),hw=W/2/Z,hh=H/2/Z,n=(a,b)=>(F(camx+hw+a)-F(camx-hw-a)+1)*(F(camy+hh+b)-F(camy-hh-b)+1);return{...__t,vis:n(12,12),need:n(290,232),size:GCH.size}});
 o.pos.push({vis:t.vis,need:t.need,frames:r.js.n,redraw:t.done,syncN:t.sync,syncMsPerFrame:+(t.syncMs/Math.max(1,r.js.n)).toFixed(1),js50:r.js.p50,jsMax:r.js.max,fps:r.fps})}
o.mem=L.mem(x.b);L.out(`tile_${dev}_cap${o.cap}`,o);console.log(dev,'캐시',o.cap,'renderer',o.mem.renderer+'MB');for(const p of o.pos)console.log('  화면칸',p.vis,'필요칸',p.need,'| 프레임',p.frames,'다시그림',p.redraw,'멈춰그림',p.syncN,'프레임당',p.syncMsPerFrame+'ms','| js50',p.js50,'max',p.jsMax);await x.close();srv.close()})().catch(e=>{console.error(e);process.exit(1)});
