// 수도에서 어떤 함수가 시간을 쓰는지: node prof.js 기기 [초]
const L=require('./lib');(async()=>{const[dev='pc1080',sec='8',walk='1']=process.argv.slice(2);const srv=await L.serve({page:process.env.QA_PAGE}),x=await L.open({dev});await x.p.goto(srv.url+'dev.html');await L.ready(x.p);
await L.enter(x.p);await L.G(x.p,()=>{T1=DAYL*.45;const v=VIL[0];warp(v.x+2.5,v.y+5.5)});await x.p.waitForTimeout(4000);
await x.s.send('Profiler.enable');await x.s.send('Profiler.setSamplingInterval',{interval:500});await x.s.send('Profiler.start');
// 그리기 호출 수도 함께
await L.G(x.p,()=>{const C=CanvasRenderingContext2D.prototype,n=window.__n={f:0};for(const k of['drawImage','fillText','strokeText','fill','stroke','getImageData','putImageData','measureText','createRadialGradient']){const o=C[k];n[k]=0;C[k]=function(){n[k]++;return o.apply(this,arguments)}}const f=frame1;frame1=t=>{n.f++;f(t)}});
const K=['d','s','a','w'],e=Date.now()+sec*1000;for(let i=0;Date.now()<e;i++){if(+walk)await x.p.keyboard.down(K[i%4]);await x.p.waitForTimeout(1200);await x.p.keyboard.up(K[i%4])}
const{profile}=await x.s.send('Profiler.stop');const n=await x.p.evaluate(()=>__n);const info=await L.G(x.p,()=>({props:props.length,ct:D.town&&D.town.ct?D.town.ct.length:0,cam:[W,H,Z]}));
const by=new Map(profile.nodes.map(n=>[n.id,n])),self=new Map();profile.samples.forEach((id,i)=>self.set(id,(self.get(id)||0)+(profile.timeDeltas[i]||0)));const par=new Map();for(const n of profile.nodes)for(const c of n.children||[])par.set(c,n.id);
const S={},I={};let all=0;for(const[id,t]of self){const nm=n=>{const c=n.callFrame;return(c.functionName||'(무명)')+':'+(c.lineNumber+1)};all+=t;S[nm(by.get(id))]=(S[nm(by.get(id))]||0)+t;const seen=new Set;for(let j=id;j;j=par.get(j)){const k=nm(by.get(j));if(!seen.has(k)){seen.add(k);I[k]=(I[k]||0)+t}}}
const top=o=>Object.entries(o).filter(([k])=>!/^\((root|program|idle)/.test(k)).sort((a,b)=>b[1]-a[1]).slice(0,32).map(([k,v])=>[k,+(v/1000/n.f).toFixed(2)]);
const o={dev,frames:n.f,perFrame:Object.fromEntries(Object.entries(n).map(([k,v])=>[k,+(v/n.f).toFixed(1)])),info,selfMs:top(S),inclMs:top(I),idlePct:Math.round(100*(S['(idle):0']||0)/all),progPct:Math.round(100*(S['(program):0']||0)/all)};L.out('prof_'+dev,o);
console.log(JSON.stringify(o.perFrame),JSON.stringify(info),'idle',o.idlePct,'prog',o.progPct,'\nself',o.selfMs.map(a=>a.join('=')).join('  '),'\nincl',o.inclMs.map(a=>a.join('=')).join('  '));await x.close();srv.close()})().catch(e=>{console.error(e);process.exit(1)});
