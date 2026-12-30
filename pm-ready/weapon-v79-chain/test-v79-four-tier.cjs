const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
const base=fs.readFileSync(process.env.TWIN_BASE||'r2-base/play.html','utf8'),next=fs.readFileSync(process.env.TWIN_NEXT||'r2-twin-candidate.html','utf8');
const A=JSON.parse(fs.readFileSync('meta/grip-source.json')),B=Object.fromEntries(['common','magic','rare','legend'].map(t=>['ot_'+t+'_thf',JSON.parse(fs.readFileSync(t+'-candidate-build.json'))])),classes=['war','mag','arc','sum','pal','thf','mon'];
const fam={war:['sword','axe','gsword','wham','swordL'],mag:['staffA','wand','sage','twigL'],arc:['bowS','bowG','bowC','bowL'],sum:['skull','scep','book','caneL'],pal:['mace','hsword','jham','mallL'],thf:['dag','twin','stil','knifL'],mon:['knuk','iron','claw','mitL']};
const keys=Object.fromEntries(classes.map(c=>[c,Object.keys(A.gw.v).filter(k=>fam[c].some(f=>f.endsWith('L')?k===f:new RegExp('^'+f+'[0-3]$').test(k)))]));
function extract(src){
 const p=src.indexOf('function hFr(cls,s,lf,back,o)'),q=src.indexOf('{const s0=sprD;sprD=function(g,k,o,s){if(k[2]===',src.indexOf('function heroD(g,o,s)'));assert(p>=0&&q>p);
 const a=src.indexOf('const gwAt='),b=src.indexOf('// 투구와 모자: 머리 공에 맞춰 씌운다',a);assert(a>=0&&b>a);return src.slice(a,b)+'\n'+src.slice(p,q);
}
function make(src){
 const calls=[],GW=structuredClone(A.gw),HRF={...structuredClone(A.hrfOld)};let mirror=false,depth=0,failFar=false,failSeen=false;
 for(const c of classes){HRF['ot_leather_'+c]=structuredClone(A.leather);HRF['mo_'+c]=structuredClone(A.leather);for(const t of ['common','magic','rare','legend']){const a=JSON.parse(fs.readFileSync('meta/armor-'+t+'.json'));HRF['ot_'+t+'_'+c]=a[t+'_'+c+'_w'].f}}
 const canvas=new Proxy({getTransform:()=>({a:mirror?-1:1,b:0,c:0,d:1}),save:()=>{depth++;calls.push(['save'])},restore:()=>{depth--;assert(depth>=0);calls.push(['restore'])},drawImage:(im,...a)=>{if(im==='atlas'&&failFar&&!failSeen){failSeen=true;throw Error('fail optional raster')}calls.push([im==='atlas'?'weapon':'body',...a]);assert(a.every(Number.isFinite))},translate:(x,y)=>{assert.ok(Number.isFinite(x)&&Number.isFinite(y));calls.push(['translate',x,y])},scale:(...a)=>calls.push(['scale',...a]),rotate:(...a)=>calls.push(['rotate',...a]),beginPath:()=>{},rect:()=>{},clip:()=>{},arc:()=>{}},{get:(o,k)=>k in o?o[k]:(...a)=>{},set:(o,k,v)=>(o[k]=v,true)});
 const ctx={GW,gwIm:()=> 'atlas',P:{cls:'war',gear:{},king:-1},pl:{hp:100},S:{HP:100},D:{town:{}},EW:null,EV:null,WKN:0,WK:{tool:{gk:'TOOL'}},JG:()=>0,CL:{rg:false},SKMV:{},fcS:()=>2,hSig:()=>'',hfS:'',hfC:{},HTM:{},hPc:(c,n,j,G)=>{const f=HRF[ctx.bCl(c,G)]?.[n],q=f&&f[0][j];if(!q)return 0;let z=n>3?3:4;calls.push(['frame',c,n,j]);return{c:'body-'+j,x:q[4],y:q[5],w:q[2]/z,h:q[3]/z}},hHead:(...a)=>calls.push(['head',a[1],a[2],a[3],a[4],a[5]]),bCl:(c,G)=>{return G.a?G.a.r===0&&G.a.lv<6?'ot_leather_'+c:'ot_'+['common','magic','rare','legend'][G.a.r|0]+'_'+c:'mo_'+c},hPo:c=>c.replace(/^(mo|ot_[a-z]+)_/,''),loI:it=>it&&!it.r&&it.lv<6,skNow:()=>null,wkPose:()=>null,skIm:()=>null,skFr:()=>{},skQ:()=>{},HRF,Math,TAU:Math.PI*2,T0:10,window:{HMD:1},cl:(v,a,b)=>Math.max(a,Math.min(b,v)),scD:()=>[1,0],OL:'#000',ln:()=>{},Pa:()=>{},PO:null,hWp:(g,o,s,q,a,c)=>{if(c!=='mon')calls.push(['oldFallback'])},Image:class{constructor(){this.complete=false}}};
 vm.createContext(ctx);vm.runInContext(extract(src),ctx);
 function draw(c,bc,k,r,ph,opt={}){
  depth=0;calls.length=0;failFar=!!opt.failFar;failSeen=false;mirror=!!(r&1);let a=bc.startsWith('ot_')?bc.includes('leather')?{r:0,lv:1}:{r:Math.max(0,['common','magic','rare','legend'].findIndex(t=>bc.includes(t))),lv:6}:null;
  ctx.P={cls:c,gear:a?{a,w:{gk:k}}:{w:{gk:k}},dw:1,king:-1,...opt.P};ctx.pl={hp:100,cbt:0,...opt.pl};ctx.D=opt.D??{town:{}};ctx.EW=opt.EW??null;ctx.EV=opt.EV??null;ctx.WKN=opt.WKN??0;ctx.JG=()=>opt.jl?1:0;
  ctx.gwIm=()=>opt.noImage?null:'atlas';const w=ctx.P.gear.w||{gk:k},o={hc:c,hg:ctx.P.gear,wp:w};ctx.PO=o;const s={lv:1,back:r>=2,mv:ph>=0?1:0,ph:ph>=0?ph*Math.PI/4+.02:0,t:0,...opt.s};
  ctx.heroD(canvas,opt.preview?{...o}:o,s);assert.equal(depth,0);assert.equal(ctx.PO.wp,w);return JSON.parse(JSON.stringify(calls))
 }
 return{draw,ctx}
}
const o=make(base),p=make(next);let positive=0,unchanged=0;const cases=[];
function check(c,bc,k,r,ph,opt={},expectField=false){
 const a=o.draw(c,bc,k,r,ph,opt),b=p.draw(c,bc,k,r,ph,opt),fr=a.find(x=>x[0]==='frame'),n=fr?.[2],expected=c==='thf'&&Object.hasOwn(B,bc)&&/^twin[0-3]$/.test(k)&&r===0&&(n===5||n===11)&&ph>=0&&(Object.keys(opt).length===0||expectField);
 if(expected){
  const ad=a.filter(x=>x[0]==='weapon'),bd=b.filter(x=>x[0]==='weapon');assert.equal(ad.length,1,JSON.stringify([c,bc,k,r,ph,n,a]));assert.equal(bd.length,2,JSON.stringify([c,bc,k,r,ph,n,b]));
  assert.deepEqual(bd[1],ad[0],'old near dagger exactly preserved');const at=b.findIndex(x=>x[0]==='weapon'),body=b.findIndex(x=>x[0]==='body');assert(at<body,'far original item must draw behind original opaque body');
  const v=B[bc].verifiedFrames[n],e=B[bc].verifiedItemViews[k],expectedArgs=[e[0],e[1],e[2],e[3],-e[4]*e[6]*.94,-e[5]*e[6]*.94,e[2]*e[6]*.94,e[3]*e[6]*.94];for(let i=0;i<expectedArgs.length;i++)assert(Math.abs(bd[0][i+1]-expectedArgs[i])<1e-8,'exact original view and scale');
  assert(b.some(x=>JSON.stringify(x)===JSON.stringify(['translate',...v.far])));const j=b.findIndex(x=>JSON.stringify(x)===JSON.stringify(['translate',...v.far]));assert(j>=0&&b[j-1][0]==='save'&&b[j+4][0]==='restore');const original=b.slice();original.splice(j-1,6);assert.deepEqual(original,a,'all original body/head/weapon transforms unchanged aside from actual behind draw');positive++;cases.push([k,n,ph,expectField])
 }else {assert.deepEqual(b,a,JSON.stringify([c,bc,k,r,ph,opt]));unchanged++}
}
for(const c of classes)for(const bc of ['mo_'+c,'ot_leather_'+c,...['common','magic','rare','legend'].map(t=>'ot_'+t+'_'+c)])for(const k of keys[c])for(let r=0;r<4;r++)for(let ph=-1;ph<8;ph++)check(c,bc,k,r,ph);
const negative=[{P:{dw:0}},{P:{gear:{}}},{P:{gear:{a:{r:0,lv:1},w:{gk:'twin0'}}}},{P:{cls:'war'}},{P:{king:0}},{P:{dk:true}},{preview:true,s:{lv:0}},{s:{ride:1}},{s:{mv:0}},{s:{atk:0}},{pl:{sail:true}},{pl:{dead:true}},{pl:{hurt:.2}},{WKN:1},{jl:true},{noImage:true}];
for(const bc of Object.keys(B))for(const opt of negative)for(const ph of [3,7])check('thf',bc,'twin0',0,ph,opt);
for(const bc of Object.keys(B))for(const ph of [3,7])check('thf',bc,'twin0',0,ph,{D:{},P:{dw:0}},true);
function guardMutation(mut){const a=make(base),b=make(next);mut(a.ctx);mut(b.ctx);for(const bc of Object.keys(B))for(const ph of [3,7])assert.deepEqual(a.draw('thf',bc,'twin0',0,ph),b.draw('thf',bc,'twin0',0,ph))}
guardMutation(c=>{c.GW.d.mo_thf[5]=[[-6.2,-22.2,55],[10,-20,16]];c.GW.d.mo_thf[11]=[[-2.3,-31.4,55],[10,-29,16]]});
guardMutation(c=>{for(const bc of Object.keys(B)){c.HRF[bc][5][0][0][0]++;c.HRF[bc][11][0][0][0]++}});
guardMutation(c=>{c.GW.v.twin0[0][4]++});
for(const bc of Object.keys(B)){const broken=p.draw('thf',bc,'twin0',0,7,{failFar:true});assert.equal(broken.filter(x=>x[0]==='weapon').length,1,'failed optional behind draw leaves primary original');}
assert.equal(positive,40);
console.log(JSON.stringify({positiveExact:32,forcedFieldExact:8,unchanged,metadataGuardCases:24,optionalDrawFailureFallback:4,cases,source:'Exact source heroD/hFr/hFrN/hWp/gwHd/gwD/heroLandSheathed in VM. Actual original armor and weapon metadata; source-compatible base geometry fixture; actual raster compositing separate from instrumented Canvas'},null,2))
