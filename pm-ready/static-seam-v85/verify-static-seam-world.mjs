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





const code=String.raw`(()=>{const rows=[],issues=[],a=__samples;
TEST=false;window.__tu=false;toonPlay=(f,k)=>f&&f();fade=(s,f)=>f&&f();bust=()=>{};
const setup=v=>{EW=null;mode='play';P=fresh();P.cls='war';P.wv=5;P.home=v.i;P.vis[v.i]=1;P.sr=v.rg;P.tm=DAYL*.3;P.fl.note=1;P.fl.luna=1;P.nb={};P.nq=[];setCls();P.gear.w=junk();recalc();start(...slFree(v.x+2.5,v.y+5.5));mode='play';pl.cbt=pl.atk=pl.wh=pl.dash=pl.lun=0;popl();return pl};
const test=(t,full=false)=>{const r=pl.r||.3,x=pl.x,y=pl.y,no=(a,b)=>at(a,b)!==1||shut(a,b),ss=gcCollect(pl,0,0,r),initial=ss.map(s=>gc_signedDistance(s,x,y,r)),origMask=gc_footprintMask(x,y,r,no);const dirs=[];
 for(let i=0;i<16;i++){pl.x=x;pl.y=y;const a=i*Math.PI/8;mv(pl,.08*Math.cos(a),.08*Math.sin(a));dirs.push(Math.hypot(pl.x-x,pl.y-y))}
 let success=null,violations=0;
 for(let i=0;i<16;i++){if(dirs[i]<1e-7)continue;pl.x=x;pl.y=y;let steps=0,prev=initial.slice(),pm=origMask;
 for(let k=0;k<35;k++){const ox=pl.x,oy=pl.y,a=i*Math.PI/8;mv(pl,.08*Math.cos(a),.08*Math.sin(a));steps++;
 const now=ss.map(s=>gc_signedDistance(s,pl.x,pl.y,r)),mask=gc_footprintMask(pl.x,pl.y,r,no);
 if((mask&~pm)||now.some((d,j)=>d<-1e-7&&prev[j]>=-1e-7)||now.some((d,j)=>!ss[j].soft&&d<-1e-7&&d<prev[j]-1e-7))violations++;
 if(Math.hypot(pl.x-ox,pl.y-oy)<1e-7)break;prev=now;pm=mask;
 if(!mask&&now.every(d=>d>=-1e-7)){success={dir:i,steps,end:[pl.x,pl.y],distance:Math.hypot(pl.x-x,pl.y-y)};break}}
 if(success)break}
 return {v:t.v,k:t.k,source:[t.x,t.y],actual:[x,y],tile:t.tile,mask:origMask,dirs,canMove:Math.max(...dirs)>1e-7,success,violations,full};
};
let cur=-1,oldProps=null;
for(const t of a){if(t.v!==cur){if(oldProps)props=oldProps;setup(VIL[t.v]);oldProps=props;props=props.filter(p=>!['cit','ani','npc','trv'].includes(p.k));cur=t.v}
 pl.x=t.x;pl.y=t.y;const r=test(t);rows.push(r);if(r.violations)issues.push(r)}
if(oldProps)props=oldProps;
for(const t of [a.find(x=>x.tile===0),a[0]]){if(!t)continue;setup(VIL[t.v]);pl.x=t.x;pl.y=t.y;save();P=load();setCls();recalc();start(P.px,P.py);mode='play';const r=test(t,true);rows.push(r);if(r.violations)issues.push(r)}
return {rows,issues}})()`;
js=js.replace('nxt,slFree};','nxt,slFree};globalThis.__firstQA=()=>'+code+';');
c.__samples=JSON.parse(read('../collision-latest-qa/collision-v83-diagnostic.json')).stuck;
try{vm.runInContext(js,c,{filename:'v83-seam-engine.js',timeout:480000});console.log('world harness ready')}catch(e){console.error(e.stack);process.exit(2)}
try{const r=vm.runInContext('__firstQA()',c,{timeout:480000});console.log(JSON.stringify(r,null,2));fs.writeFileSync(new URL('collision-v83-static-seam-fixed.json',root),JSON.stringify(r,null,2));if(r.issues.length)process.exitCode=1}catch(e){console.log(e.stack);process.exitCode=2}
