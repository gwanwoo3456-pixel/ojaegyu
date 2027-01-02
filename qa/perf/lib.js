// 오재규 독립 성능 검증 공용 모듈. 게임 파일은 읽기만 한다.
'use strict';
const http=require('http'),fs=require('fs'),path=require('path'),zlib=require('zlib'),crypto=require('crypto'),cp=require('child_process');
let pw;try{pw=require('playwright')}catch(e){pw=require(path.join(cp.execSync('npm root -g').toString().trim(),'playwright'))}
const ROOT=path.resolve(__dirname,'../..');
const T={'.html':'text/html; charset=utf-8','.js':'text/javascript','.mjs':'text/javascript','.css':'text/css','.webp':'image/webp','.png':'image/png','.woff2':'font/woff2','.json':'application/json','.webmanifest':'application/manifest+json','.mp4':'video/mp4'};
const gz=new Map();
// 게임 변수는 { } 안에 있어 밖에서 못 본다. 내주는 사본에만 접근용 한 줄을 넣는다(파일은 그대로)
const HOOK_AT='window.__ojDevProbe.stage="게임 제목 준비";',HOOK="window.__e=s=>eval('\"use strict\";'+s);";
/* 서버. page: dev.html 대신 시험할 본문 경로. faults: [{match:'parts.js',kind:'404'|'abort'|'truncate'|'stall'|'delay', times:n, ms}]
   헤더는 GitHub Pages 와 같은 max-age=600 + ETag */
function serve({page,faults=[],gzip=false,swap=[]}={}){
  const log=[];const srv=http.createServer((q,r)=>{
    const u=decodeURIComponent(new URL(q.url,'http://x').pathname).slice(1)||'index.html';
    let f=path.join(ROOT,u);if(!f.startsWith(ROOT+path.sep)){r.writeHead(403).end();return}
    if(u==='dev.html'&&page)f=path.resolve(page);
    const e={u,t:Date.now(),s:200,b:0};log.push(e);
    const F=faults.find(x=>u.endsWith(x.match)&&x.times>0);if(F)F.times--;
    // 404: 오류 응답도 10분 캐시되는 서버, 404n: 캐시하지 않는 서버
    if(F&&/^404/.test(F.kind)){e.s=404;e.fault=1;r.writeHead(404,{'Cache-Control':F.kind==='404'?'max-age=600':'no-store'}).end();return}
    if(F&&F.kind==='abort'){e.s=0;e.fault=1;q.socket.destroy();return}
    if(F&&F.kind==='stall'){e.s=-1;e.fault=1;return}
    fs.readFile(f,(er,b)=>{if(er){e.s=404;r.writeHead(404).end();return}
      if(u==='dev.html'||u==='play.html'){const x=b.toString(),i=x.indexOf(HOOK_AT);if(i<0)console.error('접근 위치를 찾지 못함');else{let y=x.slice(0,i)+HOOK+x.slice(i);for(const[a,c]of swap){if(y.split(a).length!==2)throw Error('치환 위치가 하나가 아님: '+a);y=y.replace(a,()=>c)}b=Buffer.from(y)}}
      const tag='"'+crypto.createHash('md5').update(b).digest('hex')+'"',h={'Content-Type':T[path.extname(f)]||'application/octet-stream','Cache-Control':'max-age=600',ETag:tag};
      if(q.headers['if-none-match']===tag){e.s=304;r.writeHead(304,h).end();return}
      if(gzip&&/\.(js|mjs|css|html)$/.test(f)){if(!gz.has(tag))gz.set(tag,zlib.gzipSync(b,{level:6}));b=gz.get(tag);h['Content-Encoding']='gzip'}
      e.b=b.length;h['Content-Length']=b.length;
      const go=()=>{r.writeHead(200,h);if(F&&F.kind==='truncate'){e.fault=1;r.write(b.subarray(0,b.length>>1),()=>q.socket.destroy())}else r.end(b)};
      F&&F.kind==='delay'?setTimeout(go,F.ms):go()})});
  return new Promise(k=>srv.listen(0,'127.0.0.1',()=>k({url:`http://127.0.0.1:${srv.address().port}/`,log,faults,close:()=>{srv.closeAllConnections();srv.close()}})));
}
const DEV={ // 화면 크기와 배율. 기기 이름은 화면 크기만 뜻하며 그 기기의 속도를 뜻하지 않는다
  se_land:[667,375,2,1],iphone_land:[844,390,3,1],iphone_port:[390,844,3,1],small_android:[640,360,3,1],tablet_land:[1180,820,2,1],
  pc720:[1280,720,1,0],pc768:[1366,768,1,0],pc1080:[1920,1080,1,0],pc1440:[2560,1440,1,0],deck:[1280,800,1,0],pc1200:[1920,1200,1,0],uw1080:[2560,1080,1,0],uw1440:[3440,1440,1,0],pc4k:[3840,2160,1,0]};
async function open({dev='pc720',srv,cpu=1,seed=7919}){
  const[w,h,d,m]=DEV[dev],b=await pw.chromium.launch({args:['--no-sandbox','--enable-precise-memory-info','--js-flags=--expose-gc','--autoplay-policy=no-user-gesture-required']});
  const c=await b.newContext({viewport:{width:w,height:h},deviceScaleFactor:d,hasTouch:!!m,isMobile:!!m}),p=await c.newPage(),err=[];
  // 난수를 고정해 같은 세계와 같은 인파로 비교한다
  if(seed)await p.addInitScript(s=>{let a=s;Math.random=()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}},seed);
  p.on('pageerror',e=>err.push('pageerror '+String(e.message).slice(0,200)));p.on('console',x=>{if(x.type()==='error')err.push('console '+x.text().slice(0,200))});
  const s=await c.newCDPSession(p);
  const ext=[];await s.send('Network.enable');await s.send('Network.setBlockedURLs',{urls:['https://*','*workers.dev*']});p.on('request',q=>{if(/^http/.test(q.url())&&!q.url().startsWith('http://127.'))ext.push([Date.now(),q.url().slice(0,140)])});
  if(cpu>1)await s.send('Emulation.setCPUThrottlingRate',{rate:cpu});
  return{b,c,p,s,err,ext,close:()=>b.close()}}
const G=(p,f,a)=>p.evaluate(([s,a])=>__e('('+s+')')(a),[f.toString(),a]);
const ready=(p,ms=120000)=>p.waitForFunction(()=>window.__e&&__e('mode')==='title'&&document.querySelector('#t2')&&document.querySelector('.kb'),null,{timeout:ms});
/* 저장 하나를 넣고 실제 '이어하기' 경로(start)로 들어간다. 오프닝과 직업 고르기만 건너뛴다 */
async function enter(p,{lv=20,town=0}={}){return G(p,({lv,town})=>{
  P=fresh();P.cls='war';P.lv=lv;P.gold=99999;setCls();recalc();
  document.getElementById('kwl')?.remove();const t=$('tt');t.style.display='none';t.innerHTML='';$('hud').style.visibility='';
  mode='play';pl={hp:S.HP,mp:S.MP};const a=performance.now();start(P.px,P.py);pads();hud(1);if(mode!=='play'||$('ov').innerHTML)closeUI();
  const gen=performance.now()-a;if(town>=0){const v=VIL[town];warp(v.x+2.5,v.y+5.5)}return Math.round(gen)},{lv,town})}
/* 브라우저 프로세스별 실제 메모리(PSS, MB). 페이지가 여러 개면 합 */
function mem(b){const o={};const all=cp.execSync('ps -eo pid,ppid,args --no-headers',{maxBuffer:1e8}).toString().split('\n').map(l=>l.trim().match(/^(\d+)\s+(\d+)\s+(.*)$/)).filter(Boolean);
  const root=b._qaPid;const kids=new Set([root]);for(let n=0;n!==kids.size;){n=kids.size;for(const[,i,pp]of all)if(kids.has(+pp))kids.add(+i)}
  for(const[,i,,a]of all){if(!kids.has(+i))continue;const k=(a.match(/--type=([\w-]+)/)||[,'browser'])[1];try{const s=fs.readFileSync(`/proc/${i}/smaps_rollup`,'utf8');o[k]=(o[k]||0)+ +s.match(/^Pss:\s+(\d+)/m)[1]/1024}catch(e){}}
  for(const k in o)o[k]=Math.round(o[k]);return o}
const q=(a,f)=>{const s=[...a].sort((x,y)=>x-y);return s.length?+s[Math.min(s.length-1,Math.floor(s.length*f))].toFixed(2):null};
const stat=a=>({n:a.length,p50:q(a,.5),p95:q(a,.95),p99:q(a,.99),max:q(a,1)});
/* 프레임 기록기. iv=화면 간격, js=frame1 안의 계산 시간(update/render/hud/mini 구분) */
const PROBE=()=>{const R=window.__qa={iv:[],js:[],up:[],re:[],hu:[],mi:[],long:[],on:0};const W=(k,f)=>function(){if(!R.on)return f.apply(this,arguments);const a=performance.now();try{return f.apply(this,arguments)}finally{R[k].push(performance.now()-a)}};
  update=W('up',update);render=W('re',render);hud=W('hu',hud);mini=W('mi',mini);frame1=W('js',frame1);
  let l=0;const g=n=>{if(R.on&&l)R.iv.push(n-l);l=n;requestAnimationFrame(g)};requestAnimationFrame(g);
  new PerformanceObserver(x=>{for(const e of x.getEntries())if(R.on)R.long.push(Math.round(e.duration))}).observe({entryTypes:['longtask']});
  window.__qaReset=()=>{for(const k in R)if(Array.isArray(R[k]))R[k]=[]}};
const probe=p=>G(p,PROBE);
async function sample(p,ms){await p.evaluate(()=>{__qaReset();__qa.on=1});await p.waitForTimeout(ms);const r=await p.evaluate(()=>{__qa.on=0;return __qa});
  const o={};for(const k of['iv','js','up','re','hu','mi'])o[k]=stat(r[k]);o.fps=r.iv.length?+(1000*r.iv.length/r.iv.reduce((a,b)=>a+b,0)).toFixed(1):0;o.over33=r.js.filter(x=>x>33.4).length;o.over16=r.js.filter(x=>x>16.7).length;o.long=r.long.length;return o}
const sha=f=>crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');
const out=(name,o)=>{const d=process.env.QA_OUT||path.join(ROOT,'qa/perf/out');fs.mkdirSync(d,{recursive:true});const f=path.join(d,name+'.json');fs.writeFileSync(f,JSON.stringify(o,null,1));return f};
async function launchPid(x){const s=await x.b.newBrowserCDPSession();const r=await s.send('SystemInfo.getProcessInfo');x.b._qaPid=r.processInfo.find(i=>i.type==='browser').id}
module.exports={ROOT,DEV,serve,open,G,ready,enter,mem,probe,sample,stat,sha,out,launchPid};
