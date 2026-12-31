const fs=require('fs'),vm=require('vm'),assert=require('assert'),crypto=require('crypto');
const root=__dirname;
function pickLine(s,p){const a=s.split('\n').filter(p);assert.equal(a.length,1);return a[0]}
function exact(s){
 const a=pickLine(s,l=>l.startsWith("let KEY='jg-realm-1'"));const f=pickLine(s,l=>l.startsWith('const fresh='));const ff=pickLine(s,l=>l.startsWith('const FRESH='));const norm=pickLine(s,l=>l.startsWith('function normMor('));const save=pickLine(s,l=>l.startsWith('const save='));
 const ls=s.split('\n'),i=ls.findIndex(l=>l.startsWith('function title(){'));assert(i>0);
 const title=ls.slice(i,i+2).join('\n');
 const close=pickLine(s,l=>l.startsWith('function closeUI(){'));
 const talkLine=pickLine(s,l=>l.startsWith('let tl=null,ti=0,tcb=null;function talk('));
 const listener=pickLine(s,l=>l.startsWith("addEventListener('contextmenu'")&&l.includes("visibilitychange"));
 const tmvars=pickLine(s,l=>l.startsWith('const TMK0=KEY'));
 const tmwrap=pickLine(s,l=>l.startsWith('{const t0=title;title=function(){if(TMD)'));
 return [a,ff,f,norm,save,title,close,talkLine,listener,tmvars,tmwrap+'}'].join('\n')
}
const mocks=`
let EW=null,pl={},T1=0,hold=false,SND={on:false},AU={on:false},ROT=false,SCN=null,CLS={war:{n:'전사'},mag:{n:'마법사'}};
const store=__store, writes=__writes, events={},handlers={},timers=[];
const localStorage={getItem:k=>store[k]??null,setItem:(k,v)=>{store[k]=String(v);writes.push({k,v:String(v)})},removeItem:k=>{delete store[k];writes.push({k,remove:true})}};
const addEventListener=(k,f)=>events[k]=f;
const make=()=>({style:{},innerHTML:'',className:'',classList:{add(){}},querySelector(){return this.bb??(this.bb=make())},appendChild(){},addEventListener(){},remove(){}});
let nodes={};const document={hidden:false,addEventListener:(k,f)=>events[k]=f,createElement:make};
const $=k=>nodes[k]??(nodes[k]=make());function drawTitle(){}function ttBt(id,k,sub){return id+' '+k+' '+sub}function on(k,f){handlers[k]=f}
function sfx(){}function setCls(){S={HP:100,MP:60}}function recalc(){}function pads(){}function hud(){}function jend(){}function jsV(){}function jsv(){P.jl.marker='saved'}function tmEnds(){}function au(){}function bust(){}function nxt(){}function sleep(){}function gcRecoverSavedOverlap(){}function jailIn(){}function opening(){}
function start(x,y){D={fight:false};pl={x:x||21.5,y:y||31.5,hp:100};P.wv=5}
function setTimeout(f){timers.push(f)}
`;
function env(code,store,writes){
 const ctx=vm.createContext({__store:store,__writes:writes,console});vm.runInContext(mocks+'\n'+exact(code),ctx);
 const e=x=>vm.runInContext(x,ctx);
 e("P=fresh();setCls();recalc();title();"); // exact substantive boot path; fit/RAF irrelevant
 return {e,store,writes,hide:()=>e("document.hidden=true;events.visibilitychange();document.hidden=false"),later:()=>e("while(timers.length)timers.shift()()"),click:k=>e("handlers['"+k+"']()"),get:(k='jg-realm-1')=>store[k],mode:()=>e('mode')};
}
const base=fs.readFileSync(root+'/base/play.html','utf8'),cand=fs.readFileSync(root+'/candidate/play.html','utf8');
const key='jg-realm-1',hash=x=>crypto.createHash('sha256').update(x).digest('hex');let checks=[];
function check(name,fn){try{fn();checks.push({name,status:'PASS'})}catch(e){checks.push({name,status:'FAIL',error:String(e)});throw e}}
function seed(code){
 const store={},w=[];const a=env(code,store,w);
 // Use actual title new-game callback and actual save function. Engine init mocked, then fake progress.
 a.click('t2');a.later();a.e("P.cls='war';P.lv=17;P.gold=123456;P.xp=911;P.kills=42;P.q={quest:{v:2,k:3}};P.bag=[{id:9,s:'w',n:'fixture only',m:8,af:[],r:0}];P.gear={w:P.bag[0]};P.time=888;P.home=4;pl.x=12.5;pl.y=43.5;T1=99;save()");
 assert.equal(JSON.parse(a.get()).lv,17);assert.equal(JSON.parse(a.get()).gold,123456);return {store,w,raw:a.get()};
}
const old=seed(base),patched=seed(cand);assert.equal(old.raw,patched.raw);
let proof={fixture_seed_sha:hash(old.raw),fixture_fields:{lv:17,gold:123456,xp:911,quest:{v:2,k:3},position:[12.5,43.5]}};
check('VM baseline exact title reload then visibility writes fresh P and invalidates load',()=>{
 const a=env(base,old.store,old.w);let n=a.writes.length; assert.equal(a.mode(),'title');assert.equal(a.get(),old.raw);a.hide();assert.equal(a.writes.length,n+1);const x=JSON.parse(a.get());assert.equal(x.lv,1);assert.equal(x.cls,'');assert.equal(a.e('load()'),null);proof.baseline_overwrite_sha=hash(a.get());proof.baseline_old_bytes=old.raw.length;proof.baseline_new_bytes=a.get().length;
});
check('patched reload title visibility and second reload preserves exact saved bytes',()=>{
 const a=env(cand,patched.store,patched.w),n=a.writes.length;assert.equal(a.get(),patched.raw);a.hide();a.hide();assert.equal(a.writes.length,n);assert.equal(a.get(),patched.raw);
 const b=env(cand,patched.store,patched.w);assert.equal(b.e('load().lv'),17);assert.equal(b.get(),patched.raw);proof.patched_title_sha=hash(b.get());proof.patched_title_writes=0;
});
check('existing save Continue pending timeout no write; actual Continue restores progress',()=>{
 const z=seed(cand),a=env(cand,z.store,z.w);a.click('t1');assert.equal(a.mode(),'title');a.hide();assert.equal(a.get(),z.raw);a.later();assert.equal(a.mode(),'play');assert.equal(a.e('P.lv'),17);assert.equal(a.e('P.gold'),123456);
 a.e("P.gold=123457;pl.x=18.5;pl.y=44.5;T1=100");a.hide();let p=JSON.parse(a.get());assert.equal(p.gold,123457);assert.equal(p.px,18.5);assert.equal(p.tm,100)
});
for(const mode of ['play','ui','talk','fade','work','run','fish2'])check('active '+mode+' background persists progress',()=>{
 const z=seed(cand),a=env(cand,z.store,z.w);a.click('t1');a.later();a.e("mode='"+mode+"';P.gold=23456;pl.x=20.5;pl.y=45.5;T1=101");a.hide();let p=JSON.parse(a.get());assert.equal(p.gold,23456);assert.equal(p.px,20.5);assert.equal(p.tm,101)
});
check('deliberate active title return saves current state before switch and later hidden stays byte-identical',()=>{
 const z=seed(cand),a=env(cand,z.store,z.w);a.click('t1');a.later();a.e("P.gold=9988;pl.x=32.5;T1=103;title()");assert.equal(a.mode(),'title');const raw=a.get();assert.equal(JSON.parse(raw).gold,9988);const n=a.writes.length;a.hide();assert.equal(a.writes.length,n);assert.equal(a.get(),raw);
});
check('pause-menu close UI normal save and title saves preserved',()=>{
 const z=seed(cand),a=env(cand,z.store,z.w);a.click('t1');a.later();a.e("mode='ui';P.gold=7777;closeUI();title()");assert.equal(JSON.parse(a.get()).gold,7777);assert.equal(a.mode(),'title');const raw=a.get();a.hide();assert.equal(a.get(),raw)
});
check('title Cancel new-game confirmation leaves original bytes untouched',()=>{
 const z=seed(cand),a=env(cand,z.store,z.w);a.click('t2');a.click('t4');a.hide();assert.equal(a.mode(),'title');assert.equal(a.get(),z.raw)
});
check('confirmed intentional reset only replaces when actual session starts',()=>{
 const z=seed(cand),a=env(cand,z.store,z.w);a.click('t2');a.click('t3');a.hide();assert.equal(a.get(),z.raw);a.later();assert.equal(a.mode(),'play');a.e("P.cls='war';P.gold=60;save()");assert.equal(JSON.parse(a.get()).lv,1);assert.equal(JSON.parse(a.get()).gold,60)
});
check('no existing save: title background creates no fake save',()=>{
 const w=[],a=env(cand,{},w);a.hide();assert.equal(a.get(),undefined);assert.equal(w.length,0);
});
check('internal TEST flag still blocks writes even in active modes',()=>{
 const z=seed(cand),a=env(cand,z.store,z.w);a.click('t1');a.later();a.e("TEST=true;P.gold=999;save()");a.hide();assert.equal(a.get(),z.raw);
});
check('separate interactive test-mode key saves active test state and returns title without overwriting campaign',()=>{
 const z=seed(cand),a=env(cand,z.store,z.w);a.e("KEY=TMK;TMD=1;P=fresh();P.cls='war';P.lv=40;P.gold=777;mode='play';D={fight:false};pl={x:22.5,y:31.5};save()");const testKey=key+'-test';assert.equal(JSON.parse(a.get(testKey)).lv,40);a.e("P.gold=778;title()");assert.equal(a.mode(),'title');assert.equal(JSON.parse(a.get(testKey)).gold,778);const testRaw=a.get(testKey),mainRaw=a.get();a.hide();assert.equal(a.get(testKey),testRaw);assert.equal(a.get(),mainRaw);assert.equal(mainRaw,z.raw);
});
check('explicit rollback/import D=null title leaves freshly installed original save untouched',()=>{
 const z=seed(cand),a=env(cand,z.store,z.w);a.e("D=null;title()");a.hide();assert.equal(a.get(),z.raw)
});
const result={status:'PASS',native_browser:false,method:'Node vm exact source fresh/FRESH/save/load/title/visibility listener/closeUI/talk/test-mode title wrapper; mocked DOM and game-world start; no actual user data or production session',checks,proof};
fs.writeFileSync(root+'/vm-results.json',JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result,null,2));
