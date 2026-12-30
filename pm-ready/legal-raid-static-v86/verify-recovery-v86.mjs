import fs from 'node:fs';import vm from 'node:vm';import {performance} from 'node:perf_hooks';
import {TextEncoder,TextDecoder} from 'node:util';
import assert from 'node:assert/strict';
const root=new URL('.',import.meta.url),read=n=>fs.readFileSync(new URL('../v75-world-restored/'+n,root),'utf8');
const html=process.argv[2]?fs.readFileSync(process.argv[2],'utf8'):fs.readFileSync(new URL('candidate/play.html',root),'utf8'),scripts=[...html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/gi)].filter(m=>!m[1].trim()).map(m=>m[2]);
const noop=()=>{},never=()=>new Promise(()=>{});
class FakeContext {
 constructor(canvas){this.canvas=canvas;this.globalAlpha=1}
 drawImage(){} clearRect(){} fillRect(){} putImageData(){} getImageData(x,y,w,h){return{width:w,height:h,data:new Uint8ClampedArray(Math.max(0,w*h*4))}}
 createImageData(w,h){return this.getImageData(0,0,w,h)}
 getTransform(){return{a:1,b:0,c:0,d:1,e:0,f:0,inverse(){return this}}}
 measureText(t){return{width:String(t).length*8}}
 createLinearGradient(){return{addColorStop:noop}}createRadialGradient(){return this.createLinearGradient()}createPattern(){return{setTransform:noop}}isPointInPath(){return false}
}
for(const k of ['save','restore','translate','scale','rotate','setTransform','transform','resetTransform','beginPath','closePath','moveTo','lineTo','quadraticCurveTo','bezierCurveTo','arc','arcTo','ellipse','rect','roundRect','clip','fill','stroke','strokeRect','fillText','strokeText','setLineDash'])FakeContext.prototype[k]=noop;
class FakeNode{
 constructor(tag='div'){this.tagName=tag.toUpperCase();this.width=1;this.height=1;this.clientWidth=844;this.clientHeight=390;this.offsetWidth=100;this.offsetHeight=40;this.style={setProperty(k,v){this[k]=v},removeProperty(k){delete this[k]},getPropertyValue(k){return this[k]||''}};this.events={};this.qnodes=new Map;this.dataset={};this.className='';this.classList={add:noop,remove:noop,toggle:noop,contains:()=>false};this.children=new Proxy([],{get:(a,k)=>k==='length'?0:typeof k==='string'&&String(+k)===k?this:Reflect.get(a,k)});this.isConnected=true;this.value='';this.innerHTML='';this.textContent=''}
 get firstChild(){return this} get nextElementSibling(){return this}get parentNode(){return this}
 getContext(){return this.ctx||(this.ctx=new FakeContext(this))}querySelector(sel){if(!this.qnodes.has(sel))this.qnodes.set(sel,new FakeNode());return this.qnodes.get(sel)}querySelectorAll(sel){if(sel==='[data-l]'){return [...this.innerHTML.matchAll(/data-l="(\d+)"/g)].map(m=>{const b=new FakeNode('button');b.dataset.l=m[1];this.menu=this.menu||{};this.menu[m[1]]=b;return b})}return []}addEventListener(k,f){this.events[k]=f}removeEventListener(k){delete this.events[k]}setAttribute(k,v){this[k]=v}getAttribute(k){return this[k]||null}removeAttribute(){}appendChild(x){return x}append(){}prepend(){}insertBefore(x){return x}insertAdjacentHTML(){}replaceChildren(){}remove(){}after(){}before(){}focus(){}scrollTo(){}setPointerCapture(){}releasePointerCapture(){}hasPointerCapture(){return false}toDataURL(){return ''}getBoundingClientRect(){return{x:0,y:0,left:0,top:0,right:844,bottom:390,width:844,height:390}}
}
class FakeImage{constructor(){this.width=this.height=this.naturalWidth=this.naturalHeight=0;this.complete=false}decode(){return never()}addEventListener(){}removeEventListener(){}}
class FakePath{constructor(){}}
for(const k of ['moveTo','lineTo','arc','ellipse','rect','closePath','quadraticCurveTo','bezierCurveTo','addPath'])FakePath.prototype[k]=noop;
class FakeMatrix{constructor(){this.a=this.d=1;this.b=this.c=this.e=this.f=0}translate(){return this}scale(){return this}rotate(){return this}inverse(){return this}multiply(){return this}}
const nodes=new Map,element=id=>{if(!nodes.has(id))nodes.set(id,new FakeNode(id));return nodes.get(id)};const timers=[];let timerOn=false;const flush=(delay=360)=>{let count=0;for(let i=0;i<timers.length;){const q=timers[i];if(q.ms!==delay){i++;continue}timers.splice(i,1);q.f();if(++count>100)throw Error('timer loop')}return count};
const document={getElementById:element,querySelector:element,querySelectorAll:()=>[],createElement:t=>new FakeNode(t),createTextNode:t=>new FakeNode('text'),documentElement:element('html'),body:element('body'),head:element('head'),fonts:{ready:never()},hidden:false,visibilityState:'visible',addEventListener:noop,removeEventListener:noop};
const storage=new Map([['jg-snd','0']]);
let rngForce=null,rngSeed=null;const testMath=Object.create(Math);testMath.random=()=>{if(rngForce!==null)return rngForce;if(rngSeed===null)return Math.random();rngSeed^=rngSeed<<13;rngSeed^=rngSeed>>>17;rngSeed^=rngSeed<<5;return(rngSeed>>>0)/4294967296};const opts={console,document,performance,Math:testMath,XMLHttpRequest:class{open(){}send(){}setRequestHeader(){}abort(){}},Image:FakeImage,Path2D:FakePath,DOMMatrix:FakeMatrix,CanvasRenderingContext2D:FakeContext,HTMLCanvasElement:FakeNode,HTMLElement:FakeNode,HTMLImageElement:FakeImage,ImageData:class{constructor(w,h){this.width=w;this.height=h;this.data=new Uint8ClampedArray(w*h*4)}},
 TextEncoder,TextDecoder,URL,URLSearchParams,Blob,atob:s=>Buffer.from(s,'base64').toString('binary'),btoa:s=>Buffer.from(s,'binary').toString('base64'),
 localStorage:{getItem:k=>storage.get(k)||null,setItem:(k,v)=>storage.set(k,String(v)),removeItem:k=>storage.delete(k)},sessionStorage:{getItem:()=>null,setItem:noop},navigator:{maxTouchPoints:0,userAgent:'local-qa',language:'ko',serviceWorker:null},location:{pathname:'/local-qa.html',hash:'',search:'',href:'http://localhost/local-qa.html'},history:{replaceState:noop},
 screen:{width:844,height:390,orientation:{lock:never}},innerWidth:844,innerHeight:390,devicePixelRatio:1,matchMedia:()=>({matches:false,addEventListener:noop,addListener:noop}),getComputedStyle:()=>({getPropertyValue:()=>''}),
 setInterval:()=>1,clearInterval:noop,setTimeout:(f,ms)=>{if(timerOn)timers.push({f,ms});return 1},clearTimeout:noop,requestAnimationFrame:()=>1,cancelAnimationFrame:noop,addEventListener:noop,removeEventListener:noop,ResizeObserver:class{observe(){}disconnect(){}},IntersectionObserver:class{observe(){}disconnect(){}},
 fetch:never,$OJ:new Proxy({},{get:(o,k)=>typeof k==='symbol'?undefined:o[k]??'',has:()=>true})};
const c=vm.createContext(opts);c.window=c;c.self=c;c.top=c;
for(const file of ['gear.js','fx.js','parts.js','lands.js','rnx.js']){
 let data=read(file);
 // Keep metadata/geometry exactly; omit only long encoded raster/audio byte strings because no asset rendering occurs here.
 data=data.replace(/(['"])(?:data:[^,\n]{1,80},)?[A-Za-z0-9+/=]{4096,}\1/g,'""');
 console.log('external metadata',file,data.length);
 vm.runInContext(data,c,{filename:file});
}
for(const small of scripts.slice(1,3))vm.runInContext(small,c);
let js=scripts.reduce((a,b)=>a.length>b.length?a:b);
const boot="P=fresh();setCls();recalc();fit();title();if(document.fonts&&document.fonts.ready)document.fonts.ready.then(()=>{if(mode==='title')drawTitle()});requestAnimationFrame(frame);";
assert(js.includes(boot));
js=js.replace(boot,
'TEST=true;P=fresh();P.cls="war";setCls();recalc();console.log("world generation start");const __start=performance.now();world();slSet();console.log("world generation done",performance.now()-__start,VIL.length,camps.length);globalThis.__qa={VIL,camps,M,RG,RO,TD,N,STN,NAT,CONT,NPC,MON,CLS,rcRisk,rcContext,rcCand,rcOk,rcId,rcStage,stPick,mlOf,calc,own,getP:()=>P,setP:o=>{P=o},setEW:e=>{EW=e},setM:e=>{M=e},setPl:e=>{pl=e},setD:e=>{D=e},getS:()=>S,setS:e=>{S=e},setClass:k=>{P.cls=k;setCls();recalc()},fresh,build:()=>world(),rcReach,rcAcceptable,BKT,BW,TK,TRB,NHD,HMW,hmI,hstr,nDoorP,nDoorX,at,shut,nav,SLR,slT,trJ,trBig,slPush,gcCollect,gc_signedDistance,gc_footprintMask,gcVisibleVariant,setProps:e=>{props=e},getProps:()=>props,popl,spawnV,walk,mv,auto,AU,setMode:e=>{mode=e},setTarget:e=>{target=e},gc_actorCollider,gcOutdoorPlayer,gc_moveGroundAvatar,wide,los,getPl:()=>pl,getTarget:()=>target,PORT,KEY,save,load,start,board,land,landAt,seaSpot,sailMv,rowShallow,rowSea,rowPose,rowLandingReach,rowRestore,rowHarbor,rowRepair,seaTick,seaMonsterStart,seaMark,seaFinish,deadUI,die,getSeaBattle:()=>seaBattle,setSeaBattle:e=>{seaBattle=e},getEW:()=>EW,setTest:e=>{TEST=e},setSeaArtReady:e=>{seaArtReady=e},goPort,voyEnd,getVOY:()=>VOY,CONT,mkItem,getD:()=>D,getMode:()=>mode,getS:()=>S,getT:()=>T1,setT:e=>{T1=e},hour,act,update,inBack,inOut,bIn,runeLock,mor,morT,bty,crime,meUI,hud,setLS:e=>{LS=e},getMorNode:()=>$("topc").querySelector(".mor"),arrest,hitCit,citTalk,tuGo,DAYL,LNA,lnbTick,nxt,slFree};');






const code=String.raw`(()=>{const rows=[],issues=[],a=__samples;let calls=0,lastRecovered=false;
TEST=false;window.__tu=false;toonPlay=(f,k)=>f&&f();fade=(s,f)=>f&&f();bust=()=>{};drawTitle=()=>{};
const rec0=gcRecoverSavedOverlap;gcRecoverSavedOverlap=function(...args){calls++;lastRecovered=rec0(...args);return lastRecovered};
const setup=v=>{EW=null;mode='play';P=fresh();P.cls='war';P.wv=5;P.home=v.i;P.vis[v.i]=1;P.sr=v.rg;P.tm=DAYL*.3;P.fl.note=1;P.fl.luna=1;P.nb={};P.nq=[];P.gold=777;P.mor=13;setCls();P.gear.w=junk();P.bag=[mkItem(2,0,'h')];recalc();start(...slFree(v.x+2.5,v.y+5.5));mode='play';pl.cbt=pl.atk=pl.wh=pl.dash=pl.lun=0;popl();return pl};
const state=()=>({x:pl.x,y:pl.y,px:P.px,py:P.py,t:T1,gold:P.gold,mor:P.mor,pot:P.pot,fame:P.fame,inf:P.inf,lv:P.lv,xp:P.xp,sp:P.sp,vis:JSON.stringify(P.vis),q:JSON.stringify(P.q),pt:JSON.stringify(P.pt),town:D.town?.i??null,island:D.isl?.i??D.isl?.n??null,gear:JSON.stringify(P.gear),bag:JSON.stringify(P.bag),region:RG[Math.floor(pl.y)*N+Math.floor(pl.x)],home:P.home});
const inspect=()=>{const r=pl.r||.3,x=pl.x,y=pl.y,ss=gcCollect(pl,0,0,r),mask=gc_footprintMask(x,y,r,(a,b)=>at(a,b)!==1||shut(a,b));return{mask,static: ss.filter(s=>!s.soft&&gc_signedDistance(s,x,y,r)<-gc_EPS).length,all:ss.filter(s=>gc_signedDistance(s,x,y,r)<-gc_EPS).length}};
const probe=()=>{const x=pl.x,y=pl.y,dirs=[];for(let i=0;i<16;i++){pl.x=x;pl.y=y;const q=i*Math.PI/8;mv(pl,.08*Math.cos(q),.08*Math.sin(q));dirs.push(Math.hypot(pl.x-x,pl.y-y))}pl.x=x;pl.y=y;return Math.max(...dirs)};
const loadTitle=()=>{title();const b=$('t1');if(typeof b.onclick!=='function')throw Error('actual Continue button handler missing');b.onclick();__flush(60);if(mode!=='play')throw Error('Continue did not reach play '+mode);return state()};
const stable=(a,b)=>a.gold===b.gold&&a.mor===b.mor&&a.gear===b.gear&&a.bag===b.bag&&a.t===b.t&&a.home===b.home&&a.region===b.region&&a.town===b.town&&a.island===b.island&&a.pot===b.pot&&a.fame===b.fame&&a.inf===b.inf&&a.lv===b.lv&&a.xp===b.xp&&a.sp===b.sp&&a.vis===b.vis&&a.q===b.q&&a.pt===b.pt;
for(const t of a){try{const v=VIL[t.v];setup(v);pl.x=t.source[0];pl.y=t.source[1];save();P=load();setCls();recalc();start(P.px,P.py);mode='play';const before=state(),pre=inspect(),oldMove=probe();save();const n=calls;lastRecovered=false;const after=loadTitle(),post=inspect(),moved=Math.hypot(after.x-before.x,after.y-before.y),recovered=lastRecovered,region=before.region===after.region,saved=load();const safe=!post.mask&&!post.all;const p0={x:before.x,y:before.y},p1={x:after.x,y:after.y},r=pl.r||.3;let proof=true;
 if(recovered){const no=(x,y)=>at(x,y)!==1||shut(x,y),n0=Math.ceil(moved/.05),solids=gcCollect(pl,p0.x-p1.x,p0.y-p1.y,r);for(let i=1;i<=n0;i++){const x=p0.x+(p1.x-p0.x)*i/n0,y=p0.y+(p1.y-p0.y)*i/n0;if(at(x,y)!==1||shut(x,y)||inL(Math.floor(y)*N+Math.floor(x))||RG[Math.floor(y)*N+Math.floor(x)]!==before.region||(gc_footprintMask(x,y,r,no)&~pre.mask)||solids.some(s=>!s.soft&&gc_signedDistance(s,p0.x,p0.y,r)>=-gc_EPS&&gc_signedDistance(s,x,y,r)<-gc_EPS)){proof=false;break}}}
 const ok=(!recovered||(safe&&region&&moved<=2.50001&&proof&&Math.abs(saved.px-after.x)<1e-7&&Math.abs(saved.py-after.y)<1e-7&&oldMove<1e-7))&&stable(before,after)&&calls===n+1;
 let repeat=null;if(recovered){const prior=state();lastRecovered=false;const q=loadTitle();repeat={recovered:lastRecovered,distance:Math.hypot(q.x-prior.x,q.y-prior.y)};if(lastRecovered||repeat.distance>1e-7)issues.push({task:'repeat',t,repeat})}
 const row={v:t.v,source:t.source,before,pre,oldMove,after,post,moved,recovered,region,safe,proof,ok,repeat};rows.push(row);if(!ok)issues.push(row);console.log('RESIDUAL',t.v,t.source.join(','),recovered,moved,oldMove,ok);
}catch(e){issues.push({task:'residual',t,error:String(e),stack:e.stack});console.log('ERROR',e.stack)}}
// Explicit negative controls: ordinary save, a seam with a legal edge, moving NPC-only overlap.
const controls=[];
for(const kind of ['normal','seam','actor-only']){try{const v=VIL[1];setup(v);if(kind==='seam'){pl.x=680.24;pl.y=1726.94}else if(kind==='actor-only'){const r=pl.r||.3,c=props.find(p=>['cit','ani','npc'].includes(p.k)&&!p.hid&&at(p.x,p.y)===1&&gc_footprintMask(p.x,p.y,r,(a,b)=>at(a,b)!==1||shut(a,b))===0&&props.every(q=>{const s=gc_actorCollider(q,r,gcVisibleVariant);return !s||s.soft||gc_signedDistance(s,p.x,p.y,r)>=-gc_EPS}));if(!c)throw Error('no actor-only safe tile');pl.x=c.x;pl.y=c.y}else{const r=pl.r||.3;let found=false;for(let z=.25;z<5&&!found;z+=.25)for(let i=0;i<32;i++){const x=v.x+2.5+z*Math.cos(i*Math.PI/16),y=v.y+5.5+z*Math.sin(i*Math.PI/16);pl.x=x;pl.y=y;const s=inspect();if(!s.mask&&!s.all){found=true;break}}if(!found)throw Error('no clear control')}
 save();const before=state(),pre=inspect(),n=calls;lastRecovered=false;const after=loadTitle();const m=Math.hypot(after.x-before.x,after.y-before.y),ok=!lastRecovered&&m<1e-7&&calls===n+1&&stable(before,after);controls.push({kind,before,pre,after,recovered:lastRecovered,m,ok});if(!ok)issues.push({kind,ok,m,pre});console.log('CONTROL',kind,ok)
}catch(e){issues.push({kind,error:String(e),stack:e.stack});console.log(e.stack)}}
// Normal movement never invokes this load-only helper.
try{setup(VIL[1]);const n=calls;mv(pl,.08,0);const ok=calls===n;controls.push({kind:'live-movement-no-recovery',ok});if(!ok)issues.push({kind:'live-movement-no-recovery'})}catch(e){issues.push({kind:'live-movement-no-recovery',error:String(e)})}
return {rows,controls,issues,calls}})()`;
js=js.replace('nxt,slFree};','nxt,slFree};globalThis.__firstQA=()=>'+code+';');
c.__samples=JSON.parse(read('../collision-latest-qa/collision-v83-static-seam-fixed.json')).rows.filter(r=>!r.full&&!r.success);timerOn=true;c.__flush=flush;
try{vm.runInContext(js,c,{filename:'v85-recovery-engine.js',timeout:480000});console.log('world harness ready')}catch(e){console.error(e.stack);process.exit(2)}
try{const r=vm.runInContext('__firstQA()',c,{timeout:480000});console.log(JSON.stringify(r,null,2));fs.writeFileSync(new URL('recovery-v86-final-world.json',root),JSON.stringify(r,null,2));if(r.issues.length)process.exitCode=1}catch(e){console.log(e.stack);process.exitCode=2}
