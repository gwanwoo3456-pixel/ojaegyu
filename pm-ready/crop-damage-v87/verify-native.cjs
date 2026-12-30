const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert/strict'),crypto=require('crypto'),{performance}=require('perf_hooks'),{createCanvas,loadImage}=require('@napi-rs/canvas');
const dir=__dirname,art=path.resolve(dir,'../crop-art-v86'),orig=fs.readFileSync(path.join(dir,'original-v87.html'),'utf8'),candidate=fs.readFileSync(path.join(dir,'candidate-v87.html'),'utf8');
function cut(s,a,b,from=0){const i=s.indexOf(a,from),j=s.indexOf(b,i);assert(i>=0&&j>i,a);return s.slice(i,j)}
const sha=c=>crypto.createHash('sha256').update(c.toBuffer('image/png')).digest('hex');
const pixels=c=>c.getContext('2d').getImageData(0,0,c.width,c.height).data;
(async()=>{
 const PRI=await loadImage(path.join(art,'PRI-original.webp')),VLI=await loadImage(path.join(art,'VLI-original.webp')),meta=JSON.parse(fs.readFileSync(path.join(art,'source-meta.json')));
 meta.VLD.wheatR=[2,1398,239,151];meta.VLD.stubR=[1571,1398,237,144];
 const imgs={};for(const k of ['wheat','veg','far_wheat','far_veg','far_sprout']){const name='env_crop_'+k+'_damage_v1',file=path.join(art,name+'.webp');if(fs.existsSync(file))imgs[name]=await loadImage(file)}
 function make(s){
  const c=vm.createContext({console,Math,performance,PRI,VLI,imgs,PRP:meta.PRP,VLD:{p:meta.VLD},document:{createElement:()=>createCanvas(1,1)}});
  const isNew=s.includes('function cropDamageState'),u=s.indexOf('const c0=TPR.crop;TPR.crop=function');
  const generic=cut(s,'const c0=TPR.crop;TPR.crop=function',';\nconst cm0=',u)+';';
  const far=cut(s,'const c0=TPR.crop;TPR.crop=function',';\nconst p0=drawProp;',s.indexOf('const VLI=new Image'))+';';
  const override=isNew?cut(s,'// Render only actual generated damaged raster art.','// Outdoor player-only collision.'):'';
  vm.runInContext(`
   let PRR=1,VLK=1,EW=null,T1=480,P={own:{},fl:{}},loaded=true,mode='play',fallbacks=0;
   const VIL=[{}],DRP={},prCQ={},TPR={crop:(g,p)=>{fallbacks++}};
   const vnIm=k=>loaded===true?imgs[k]:loaded==='wrong'?imgs.env_crop_veg_damage_v1:null;
   const vlOc=v=>P.own[0]===14,day=()=>Math.floor(T1/480)+1,cropDamaged=p=>!!p.damaged,cropPlanted=p=>!!(p.k==='crop'&&(!p.ft||p.ft!=='stub'&&!vlOc(VIL[0])));
  `+
  cut(s,'const hstr=t=>','\nconst HM=')+'\n'+cut(s,'function prI(k,z,tn,md){','\nconst drK=')+'\n'+cut(s,'function vlD(g,k,w,by,fl){','\nconst vlV=')+
  '\n{'+generic+'}\n{'+far+'}\n'+override+
  `globalThis.Q={draw:TPR.crop,hstr,setup:(o)=>{loaded=o.ready??true;EW=o.indoor?{}:null;PRR=o.prr===false?0:1;VLK=o.vlk===false?0:1;P.own[0]=o.burned?14:0;fallbacks=0},fallbacks:()=>fallbacks};`,c);
  return c.Q;
 }
 const A=make(orig),B=make(candidate);
 const choose=(k)=>{for(let x=0;x<100;x++)if((A.hstr(x+'_10')%5<3?'wheat':'veg')===k)return x;throw Error(k)};
 const render=(Q,key,damage,opts={})=>{Q.setup(opts);const x=key.startsWith('far_')?10:choose(key),ft=key.startsWith('far_')?key.slice(4):undefined;
   const p={k:'crop',x,y:10,v:0,cropV:0,damaged:damage,ft};const c=createCanvas(420,380),g=c.getContext('2d');g.scale(2,2);g.translate(105,130);g.globalAlpha=.86;g.imageSmoothingQuality='low';g.globalCompositeOperation='source-over';
   const state=()=>JSON.stringify([g.globalAlpha,g.globalCompositeOperation,g.imageSmoothingQuality,g.getTransform().a,g.getTransform().d,g.getTransform().e,g.getTransform().f]);
   const st=state();Q.draw(g,p);return {c,state:state()===st,fallbacks:Q.fallbacks()};};
 const rows=[];
 for(const k of ['wheat','veg','far_wheat','far_veg','far_sprout']){
  const name='env_crop_'+k+'_damage_v1'; if(!imgs[name])continue;
  const before=render(A,k,false),unchanged=render(B,k,false),damaged=render(B,k,true);
  assert.equal(sha(before.c),sha(unchanged.c),k+' intact changed');
  assert.equal(sha(before.c),sha(render(B,k,true,{ready:false}).c),k+' fallback missing art changed');
  assert.equal(sha(before.c),sha(render(B,k,true,{indoor:true}).c),k+' fallback indoor changed');
  if(k!=='veg')assert.equal(sha(before.c),sha(render(B,k,true,{ready:'wrong'}).c),k+' fallback wrong dimensions changed');
  assert(damaged.state,k+' canvas state changed');
  const a=pixels(before.c),b=pixels(damaged.c);let changed=0,srcVis=0,dstVis=0;const sb=[420,380,0,0],db=[420,380,0,0];
  for(let i=0;i<a.length;i+=4){const x=(i/4)%420,y=(i/4/420)|0;if(a.slice(i,i+4).some((v,j)=>v!==b[i+j]))changed++;
   if(a[i+3]>15){srcVis++;sb[0]=Math.min(sb[0],x);sb[1]=Math.min(sb[1],y);sb[2]=Math.max(sb[2],x);sb[3]=Math.max(sb[3],y)}
   if(b[i+3]>15){dstVis++;db[0]=Math.min(db[0],x);db[1]=Math.min(db[1],y);db[2]=Math.max(db[2],x);db[3]=Math.max(db[3],y)}}
  assert(changed>100,k+' damage not visible');assert(Math.abs(sb[0]-db[0])<4&&Math.abs(sb[2]-db[2])<4&&Math.abs(sb[3]-db[3])<4,k+' base moved');
  if(k.startsWith('far_'))assert.equal(sha(render(A,k,true,{burned:true}).c),sha(render(B,k,true,{burned:true}).c),k+' burned crop changed');
  const cold=render(B,k,true,k.startsWith('far_')?{vlk:false}:{prr:false});const coldA=render(A,k,true,k.startsWith('far_')?{vlk:false}:{prr:false});assert.equal(sha(cold.c),sha(coldA.c),k+' not-ready renderer changed');
  fs.writeFileSync(path.join(dir,k+'-before-native.png'),before.c.toBuffer('image/png'));fs.writeFileSync(path.join(dir,k+'-after-native.png'),damaged.c.toBuffer('image/png'));
  rows.push({k,changed,srcVis,dstVis,sourceBounds:sb,damageBounds:db,canvasStateUnchanged:damaged.state,allFallbacksExact:true});
 }
 assert.equal(sha(render(A,'far_stub',true).c),sha(render(B,'far_stub',true).c),'stub changed');
 console.log(JSON.stringify(rows,null,2));fs.writeFileSync(path.join(dir,'native-results.json'),JSON.stringify(rows,null,2));assert(rows.length>=2)
})().catch(e=>{console.error(e.stack);process.exit(1)});
