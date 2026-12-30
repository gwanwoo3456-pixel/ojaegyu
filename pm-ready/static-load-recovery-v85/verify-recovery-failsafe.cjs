const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
const s=fs.readFileSync('collision-recovery-qa/recovery-after-seam-v85-candidate.html','utf8'),a=s.indexOf('function gcRecoverSavedOverlap('),b=s.indexOf('// 도착 자리가',a);
let kind='none',saves=0,probes=0;
const c=vm.createContext({Math,gcSavedBaseMv:()=>{},gcOutdoorPlayer:()=>true,pl:{x:5,y:5,r:.28},D:{town:null,isl:null},N:32,RG:new Uint8Array(1024).fill(1),VIL:[],ISL:[],nkV:()=>false,at:()=>1,shut:()=>false,inL:()=>false,gc_footprintMask:()=>kind==='trapped'?1:0,gcCollect:()=>kind==='actor'?[{soft:true,x:5,y:5,r:.3}]:kind==='trapped'?[{soft:false,x:5,y:5,r:1}]:[],gc_signedDistance:(s,x,y,r)=>Math.hypot(x-s.x,y-s.y)-s.r-r,gc_EPS:1e-8,gc_shapeNormal:()=>({x:1,y:0}),gc_moveGroundAvatar:p=>{probes++;return p},gcWallStep:()=>false,nav:()=>null,wh0(){throw Error('must not move')},popl(){},gather(){},bfs(){},sX:()=>0,sY:()=>0,camx:0,camy:0,save(){saves++},toast(){}});
vm.runInContext(s.slice(a,b),c);
for(const k of ['none','actor','trapped']){kind=k;assert.equal(c.gcRecoverSavedOverlap(5,5),false);assert.equal(c.pl.x,5);assert.equal(c.pl.y,5)}
assert.equal(c.gcRecoverSavedOverlap(5.01,5),false);assert.equal(saves,0);console.log(JSON.stringify({clearUnchanged:true,softActorOnlyUnchanged:true,noSafeLandingUnchanged:true,notExactSaveUnchanged:true,saves,probes}))
