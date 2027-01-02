// 큰 창에서 작은 창으로: QA_PAGE=후보 node shrink.js   땅 조각 캐시가 상한을 지키고, 창을 줄이면 비워지는지 본다
const L=require('./lib');(async()=>{const srv=await L.serve({page:process.env.QA_PAGE}),x=await L.open({dev:'pc720'});await x.p.goto(srv.url+'dev.html');await L.ready(x.p);await L.enter(x.p);const o=[];
// 칠하기 비용 때문에 캐시가 안 차는 일이 없게 출력 점 수를 줄인다(보이는 범위는 그대로)
await L.G(x.p,()=>{const f=fit;fit=()=>{f();DP=.1;cv.width=W*DP;cv.height=H*DP};fit()});
for(const[w,h,ms]of[[1280,720,2500],[3840,2160,9000],[5120,2880,12000],[1280,720,4000],[844,390,2500],[3840,2160,6000]]){await x.s.send('Emulation.setDeviceMetricsOverride',{width:w,height:h,deviceScaleFactor:1,mobile:false});await L.G(x.p,()=>{if(mode!=='play')closeUI();pl.hp=S.HP;fit()});await x.p.waitForTimeout(ms);
 const r=await L.G(x.p,()=>{let b=0;for(const Q of[GCH,PVH])for(const e of Q.values())if(e.c)b+=e.c.width*e.c.height*4/1e6;return{W,H,cap:typeof GCc==='undefined'?30:GCc,GCH:GCH.size,PVH:PVH.size,MB:Math.round(b)}});o.push(r);console.log(JSON.stringify(r))}
console.log('오류',x.err.filter(e=>!/ERR_/.test(e)).length);L.out('shrink'+(process.env.QA_TAG||''),o);await x.close();srv.close()})().catch(e=>{console.error(e);process.exit(1)});
