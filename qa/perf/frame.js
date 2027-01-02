// 화면 크기·장면별 프레임: node frame.js 기기 [cpu배수] [초]
const L=require('./lib');(async()=>{const[dev='pc720',cpu='1',sec='6']=process.argv.slice(2);
const srv=await L.serve({page:process.env.QA_PAGE}),x=await L.open({dev,cpu:1});await L.launchPid(x);await x.p.goto(srv.url+'dev.html');await L.ready(x.p);
const gen=await L.enter(x.p,{lv:20,town:0});await L.probe(x.p);if(+cpu>1)await x.s.send('Emulation.setCPUThrottlingRate',{rate:+cpu});
// QA_DP=0.1: 출력 점 수만 1/100 로 줄여 화면 칠하기 비용을 없앤 순수 계산 시간(화면에 그리는 물건 수는 그대로)
if(process.env.QA_DP)await L.G(x.p,d=>{DP=d;cv.width=W*d;cv.height=H*d;fit=()=>{}},+process.env.QA_DP);
const live=()=>L.G(x.p,()=>{pl.hp=S.HP;pl.dead=0;if(mode!=='play'&&mode!=='title'){closeUI()}return[mode,ens.length,DP,DPX,W,H]});
const o={dev,size:L.DEV[dev],cpu:+cpu,page:L.sha(process.env.QA_PAGE||L.ROOT+'/dev.html').slice(0,12),gen,sc:{}};
const walk=async ms=>{const K=['d','s','a','w'],e=Date.now()+ms;let i=0;while(Date.now()<e){await x.p.keyboard.down(K[i%4]);await x.p.waitForTimeout(Math.min(1500,Math.max(0,e-Date.now())));await x.p.keyboard.up(K[i++%4])}};
const go=async(name,prep,mv)=>{await L.G(x.p,prep);await x.p.waitForTimeout(2500);await live();const w=mv?walk(+sec*1000):0;const k=setInterval(()=>live().catch(()=>{}),900);const r=await L.sample(x.p,+sec*1000);clearInterval(k);await w;const[m,n,dp]=await live();Object.assign(r,{mode:m,ens:n,DP:dp});o.sc[name]=r};
await go('수도_정지',()=>{T1=DAYL*.45;const v=VIL[0];warp(v.x+2.5,v.y+5.5)},0);
await go('수도_걷기',()=>{},1);
await go('들판_걷기',()=>{const c=camps[40];warp(c.x+6,c.y+6)},1);
await go('사냥터_전투',()=>{const c=camps[40];warp(c.x+1,c.y+1)},1);
if(process.env.QA_SHOT)await x.p.screenshot({path:process.env.QA_SHOT});
o.mem=L.mem(x.b);o.errors=x.err.filter(e=>!/ERR_NAME|ERR_TUNNEL|ERR_BLOCKED_BY_CLIENT|ERR_BLOCKED/.test(e)).slice(0,5);L.out(`frame_${dev}_x${cpu}${process.env.QA_TAG||''}`,o);
for(const k in o.sc){const r=o.sc[k];console.log(dev,'x'+cpu,k,'fps',r.fps,'간격p95',r.iv.p95,'js p50/p95/max',r.js.p50,r.js.p95,r.js.max,'up',r.up.p50,'re',r.re.p50,'hud',r.hu.p50,'mini',r.mi.p50,'>16.7',r.over16+'/'+r.js.n,'적',r.ens,r.mode,'DP',r.DP)}
console.log('mem',JSON.stringify(o.mem),'gen',gen,o.errors);await x.close();srv.close()})().catch(e=>{console.error(e);process.exit(1)});
