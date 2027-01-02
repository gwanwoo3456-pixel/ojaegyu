// 저장 실패 뒤 사용자가 직접 회복하는 길: QA_PAGE=후보 node saveretry.js
const L=require('./lib');(async()=>{const srv=await L.serve({page:process.env.QA_PAGE}),x=await L.open({dev:'iphone_land'}),go=async()=>{await L.ready(x.p);await x.p.waitForTimeout(800)};await x.p.goto(srv.url+'dev.html');await go();await L.enter(x.p);const o={};
const tst=()=>L.G(x.p,()=>$('tst').textContent),gold=()=>L.G(x.p,()=>({저장:(JSON.parse(localStorage.getItem(KEY))||{}).gold,놀이:P&&P.gold,mode}));
await L.G(x.p,()=>{P.gold=111;save()});await L.G(x.p,()=>{let n=0;for(let s=1<<20;s>0;s>>=1)try{for(;;){localStorage.setItem('qa'+n,'x'.repeat(s));n++}}catch(e){}P.gold=222;P.log=(P.log||[]).concat(Array(300).fill('가나다라마바사'));save()});o['실패 직후']=[await gold(),await tst()];
// 실제 메뉴 단추로 나가기를 누른다
await L.G(x.p,()=>{closeUI();menuUI()});await x.p.locator('#u4').tap();await x.p.waitForTimeout(400);o['나가기 1번']=[await gold(),await tst()];
await x.p.screenshot({path:(process.env.QA_OUT||'out')+'/saveretry.png'});
// 공간을 비우고 다시 나가기: 새 값이 저장되고 나가야 한다
await L.G(x.p,()=>{for(const k of Object.keys(localStorage))if(/^qa\d/.test(k))localStorage.removeItem(k);if(mode!=='play')closeUI();menuUI()});await x.p.locator('#u4').tap();await x.p.waitForTimeout(600);o['비운 뒤 나가기']=await gold();
await x.p.reload();await go();o['다시 켠 뒤 저장']=await L.G(x.p,()=>load().gold);
// 실패한 채로 꺼진 경우: 마지막으로 성공한 저장이 그대로 열려야 한다
await L.enter(x.p);await L.G(x.p,()=>{P.gold=333;save();const a=Storage.prototype.setItem;Storage.prototype.setItem=function(){throw new DOMException('x','QuotaExceededError')};P.gold=444;save()});o['막힌 채']=await gold();await x.p.reload();await go();o['끈 뒤 다시 켬']=await L.G(x.p,()=>load().gold);
o.오류=x.err.filter(e=>!/ERR_/.test(e));for(const k in o)console.log(k,JSON.stringify(o[k]));L.out('saveretry'+(process.env.QA_TAG||''),o);await x.close();srv.close()})().catch(e=>{console.error(e);process.exit(1)});
