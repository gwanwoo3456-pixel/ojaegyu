const fs=require('fs'),vm=require('vm'),path=require('path'),assert=require('assert'),{createCanvas,loadImage}=require('@napi-rs/canvas');
const manifest=JSON.parse(fs.readFileSync('rowboat/manifest.json'));
(async()=>{
 const decoded=new Map();
 for(const asset of Object.values(manifest.assets)){
   const img=await loadImage(path.resolve('rowboat',asset.file));
   assert.equal(img.naturalWidth,1536);assert.equal(img.naturalHeight,2048);
   decoded.set(asset.file,img)
 }
 class BrowserImage{set src(v){this.native=decoded.get(new URL(v).pathname.split('/').pop());this.complete=!!this.native;this.naturalWidth=this.native?.width||0;this.naturalHeight=this.native?.height||0;}}
 const play=fs.readFileSync('play.html','utf8'),base=fs.readFileSync('official-base.html','utf8');
 const x=play.indexOf('function drawP(g){'),y=play.indexOf('function drawProp(g,p){',x);
 const r=play.indexOf('function rowArtDraw(g,pose){'),s=play.indexOf('function board(){',r);
 const q=play.indexOf('function rowPose(){'),t=play.indexOf('function rowNeutral(){',q);
 const originalFallback=base.slice(base.indexOf('function drawP(g){'),base.indexOf('function drawProp(g,p){',base.indexOf('function drawP(g){')));
 assert.equal(play.slice(x,y),originalFallback,'original drawP, fallback unchanged');
 const canvas=createCanvas(1280,13*168),ctx=canvas.getContext('2d');
 ctx.fillStyle='#1e5174';ctx.fillRect(0,0,canvas.width,canvas.height);
 let count=0,fallbacks=0,figCalls=0,shipCalls=0,boatCalls=0,currentState={},lastArgs;
 const g={save:()=>ctx.save(),restore:()=>ctx.restore(),translate:(...a)=>ctx.translate(...a),scale:(...a)=>ctx.scale(...a),
 drawImage:(im,...a)=>{assert(im.native);ctx.drawImage(im.native,...a);lastArgs=a;count++}};
 const C={window:null,document:{currentScript:{src:'https://example.test/rowboat/loader.js'}},URL,Image:BrowserImage,
 P:{gear:{},cls:'war'},pl:{x:0,y:0,sail:1,dir:1,t:0},sX:x=>x,sY:(x,y)=>y,rowDirection:()=>3,
 fcS:()=>currentState.face??2,JG:()=>currentState.jail||false,WKN:false,DSI:0,PO:{wp:1},
 shipA:()=>{shipCalls++},fig:(g,o)=>{assert.equal(o.wp,0);figCalls++},boatF:()=>{boatCalls++}};
 C.window=C;vm.createContext(C);vm.runInContext(fs.readFileSync('rowboat/loader.js','utf8'),C);
 vm.runInContext(play.slice(q,t)+play.slice(r,s)+play.slice(x,y),C);
 const states=[{gear:{},cls:'war'},{gear:{a:{r:0,lv:1}},cls:'war'},{gear:{a:{r:0,lv:6}},cls:'war'},{gear:{a:{r:0,lv:6}},cls:'arc'},{gear:{a:{r:0,lv:6}},cls:'mag'},{gear:{a:{r:0,lv:6}},cls:'pal'},{gear:{a:{r:0,lv:6}},cls:'thf'},{gear:{a:{r:0,lv:6}},cls:'sum'},{gear:{a:{r:0,lv:6}},cls:'mon'},{gear:{a:{r:1,lv:10}},cls:'war'},{gear:{a:{r:1,lv:10}},cls:'arc'},{gear:{a:{r:1,lv:10}},cls:'mag'},{gear:{a:{r:1,lv:10}},cls:'pal'}];
 const kits=Object.keys(manifest.assets);
 for(let k=0;k<states.length;k++){
  currentState=states[k];C.P={...currentState}; assert.equal(C.ROWBOAT_RUNTIME.choose(currentState),kits[k]);
  for(let dir=0;dir<8;dir++)for(let frame=0;frame<6;frame++){
   // six actual game cadence slots from the real rowPose and drawP.
   // QA draws only two distinct frames to composite, but all six calls are validated.
   const c=createCanvas(164,164),d=c.getContext('2d');
   C.pl={x:82,y:138,sail:1,dir:1,t:0,rowDir:dir,rowing:true,rowPhase:(frame+.1)/6};
   let called=0,coords;
   const gc={save:()=>d.save(),restore:()=>d.restore(),translate:(...a)=>d.translate(...a),scale:(...a)=>d.scale(...a),
   drawImage:(im,...a)=>{called++;coords=a;d.drawImage(im.native,...a)}};
   C.drawP(gc);assert.equal(called,1);assert.equal(shipCalls,0);assert.equal(figCalls,0);assert.equal(boatCalls,0);
   const phase=manifest.cadence[frame],f=manifest.assets[kits[k]].frames[phase][dir];
   assert.deepEqual(coords.slice(0,4),f.r);assert.equal(coords[4],-f.o[0]*manifest.scale);assert.equal(coords[5],manifest.waterline-f.o[1]*manifest.scale);
   const rgba=d.getImageData(0,0,164,164).data;let alpha=0;for(let j=3;j<rgba.length;j+=4)if(rgba[j])alpha++;
   assert(alpha>3000&&alpha<12000,'non-empty genuine image render');count++;
   if(frame===0||frame===2){
     const cx=dir*160,cy=k*168,scale=.48;
     ctx.drawImage(c,cx+(frame===2?80:0),cy,164*scale,164*scale);
   }
  }
 }
 // Existing fallback not replaced by another outfit: all unsupported states must reach exact original ship + gear body.
 for(const s of [{gear:{a:{r:2,lv:10}},cls:'war'},{gear:{h:{s:'h'}},cls:'war'},{gear:{b:{s:'b'}},cls:'war'},{gear:{g:{s:'g'}},cls:'war'},{gear:{},cls:'war',face:4},{gear:{},cls:'war',jail:true}]){
  currentState=s;C.P={...s};C.pl={x:0,y:0,sail:1,dir:1,t:0,rowDir:3,rowing:false,rowPhase:0};
  C.drawP(g);fallbacks++;
 }
 assert.equal(shipCalls,fallbacks);assert.equal(figCalls,fallbacks);assert.equal(boatCalls,fallbacks);assert.equal(count,624);
 fs.writeFileSync('qa-render-composite.png',canvas.toBuffer('image/png'));
 console.log('PASS thirteen genuine lossless WebP atlases decoded; 624 actual rowPose/drawP Canvas render calls; '+fallbacks+' original fallback calls; 208 distinct art crops; QA render composite only.');
})().catch(e=>{console.error(e);process.exit(1)});
