const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
function load(f){const s=fs.readFileSync(f,'utf8'),a=s.indexOf('const gc_EPS='),b=s.indexOf('// Outdoor player-only collision',a);const c=vm.createContext({Math});vm.runInContext(s.slice(a,b)+'globalThis.dist=gc_signedDistance;globalThis.move=gc_moveGroundAvatar;',c);return c}
const o=load('collision-latest-qa/official/play.html'),n=load('collision-latest-qa/static-seam-v83-candidate.html');let seed=42;const R=()=>{seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;return(seed>>>0)/4294967296};const wall=()=>true,rr=.28;let count=0,soft=0;
for(let i=0;i<20000;i++){
 const b=[];for(let j=0;j<3;j++)b.push(j%2?{kind:'box',x:R()*4-2,y:R()*4-2,hx:R()*.6+.1,hy:R()*.6+.1}:{kind:'circle',x:R()*4-2,y:R()*4-2,r:R()*.5+.1,soft:false});
 const p={x:R()*4-2,y:R()*4-2},d={x:R()*.24-.12,y:R()*.24-.12};
 if(b.every(s=>o.dist(s,p.x,p.y,rr)>=-1e-8)){const a=o.move(p,d,b,wall,rr,.1),z=n.move(p,d,b,wall,rr,.1);assert.equal(JSON.stringify(a),JSON.stringify(z));count++}
 const sb=b.map(s=>({...s,soft:true}));const a=o.move(p,d,sb,wall,rr,.1),z=n.move(p,d,sb,wall,rr,.1);assert.equal(JSON.stringify(a),JSON.stringify(z));soft++;
}
const shapes=[{kind:'box',x:-.8,y:0,hx:.88,hy:.88},{kind:'box',x:.8,y:0,hx:.88,hy:.88}];let p={x:0,y:0};const blocked=n.move(p,{x:.08,y:0},shapes,wall,rr,.1);assert.equal(blocked.x,0);
const wallStop=(x,y,dx,dy)=>y+dy<.5;const z=n.move(p,{x:0,y:.08},shapes,wallStop,rr,.1);assert.equal(z.y,0);
const added=[...shapes,{kind:'box',x:0,y:1.05,hx:.25,hy:.3}];assert.equal(n.move(p,{x:0,y:.08},added,wall,rr,.1).y,0);
for(let i=0;i<30;i++){const a=n.move(p,{x:0,y:.08},shapes,wall,rr,.1);assert(Math.hypot(a.x-p.x,a.y-p.y)<=.0800001);for(const s of shapes)assert(n.dist(s,a.x,a.y,rr)>=n.dist(s,p.x,p.y,rr)-1e-8);p=a}assert(shapes.every(s=>n.dist(s,p.x,p.y,rr)>=0));
console.log(JSON.stringify({outsideUnchanged:count,movingSoftUnchanged:soft,staticSeamEscaped:p,forbiddenDirectionBlocked:true,wallLookaheadBlocked:true,newSolidLookaheadBlocked:true}))
