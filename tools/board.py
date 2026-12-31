#!/usr/bin/env python3
"""현황판을 만든다: art 와 grok 가지에 실제로 있는 파일을 세어 board 가지의 README.md 와 status.json 에 적는다.
usage: python3 tools/board.py <repo> <출력 폴더>   (로봇이 올릴 때마다 돌린다. 손으로 고치지 않는다)"""
import json,re,struct,subprocess,sys,os
from datetime import datetime,timezone,timedelta
R,O=sys.argv[1:3];KST=timezone(timedelta(hours=9))
def git(*a,b=False):
    r=subprocess.run(['git','-C',R,*a],capture_output=True,check=True).stdout;return r if b else r.decode()
A,G,K='origin/art','origin/grok','origin/talk'
def tree(ref,p):return {l.split('\t')[1]:l.split()[2] for l in git('ls-tree','-r',ref,'--',p).splitlines()}
def last(ref,rx):
    for l in git('log','-300','--format=%ct%x09%s',ref).splitlines():
        t,s=l.split('\t',1)
        if re.match(rx,s):return datetime.fromtimestamp(int(t),KST).isoformat(timespec='minutes'),s
    return None,None
END=b'IEND\xaeB`\x82';IDX=git('show',A+':jobs/index.txt').split();jobs=[];ST={l.split()[0]:(l.split()[1],' '.join(l.split()[2:])) for l in git('show',A+':jobs/status.txt').splitlines() if l.strip()}
for j in IDX:
    m=json.loads(git('show',f'{A}:jobs/{j}/job.json'));T=tree(A,f'jobs/{j}/out');P=f'jobs/{j}/out/';done=[];bad=[];todo=[]
    for f in m['map']:
        L=[]
        while f'{P}{f}.{len(L)}' in T:L.append(T[f'{P}{f}.{len(L)}'])
        L=L or ([T[P+f]] if P+f in T else [])
        if not L:todo.append(f);continue
        h=git('cat-file','blob',L[0],b=True);e=git('cat-file','blob',L[-1],b=True)
        ok=h[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',h[16:24])==(1536,1024) and e.endswith(END);(done if ok else bad).append(f)
    jobs.append(dict(job=j,name=m['name'],kind=m.get('kind','people'),state=ST.get(j,('',''))[0] or ('DONE' if not todo and not bad else 'OPEN'),note=ST.get(j,('',''))[1],total=len(m['map']),done=len(done),broken=bad,open=todo))
V=tree(G,'out');S=sorted(os.path.basename(f)[:2] for f in tree(G,'scenes') if f.endswith('.jpg'));vd=[n for n in S if n in('01','02','03') or f'out/{n}.mp4' in V];vo=[n for n in S if n not in vd]
sk=git('show',G+':skip.txt').split() if tree(G,'skip.txt') else []
import tempfile
td=tempfile.mkdtemp();subprocess.run(['tar','-x','-C',td],input=git('archive',K,b=True),check=True)
TK=json.loads(subprocess.run([sys.executable,'-c','import sys,json;sys.path.insert(0,sys.argv[1]);import check;print(json.dumps(check.check()))',td+'/tools'],capture_output=True,text=True,check=True).stdout)
kn=next((r for r in TK if r['left'] or r['bad']),None);kb=[b for r in TK for b in r['bad']];tk,sk2=last(K,r'talk:')
ev=[]
if os.path.exists(td+'/events/check.py'):
    ev=json.loads(subprocess.run([sys.executable,'-c','import sys,json;sys.path.insert(0,sys.argv[1]);import check;print(json.dumps(check.check()))',td+'/events'],capture_output=True,text=True,check=True).stdout)
fr=[]
if os.path.exists(td+'/first/check.py'):
    fr=json.loads(subprocess.run([sys.executable,'-c','import sys,json;sys.path.insert(0,sys.argv[1]);import check;print(json.dumps(check.check()))',td+'/first'],capture_output=True,text=True,check=True).stdout)
tf=last(K,r'first:')[0];fb=[[a,b] for a,b in fr if b]
EN=[f'{a}_{b}' for a in('n04','n07','n10','n15') for b in('home2','home3')];ET=tree(G,'env2/out');eo=[n for n in EN if f'env2/out/{n}.png' not in ET];te,se=last(G,r'env:');el=git('show',G+':env2/out/log.txt') if 'env2/out/log.txt' in ET else '';ef=[l for l in el.splitlines() if ' 실패 ' in l]
HD=[j for j in jobs if j['kind']=='hd'];PE=[j for j in jobs if j['kind'] not in('hd','gear','scene')];GE=[j for j in jobs if j['kind']=='gear'];SC=[j for j in jobs if j['kind']=='scene'];sm=lambda L:dict(total=sum(j['total'] for j in L),done=sum(j['done'] for j in L));now=datetime.now(KST);ta,sa=last(A,r'(hd|cut|gear|lum|elf|film|art):');tv,sv=last(G,r'link:|b64|claim:')
st=dict(updated=now.isoformat(timespec='minutes'),hd=dict(worker='쥐과장',branch='art',guide='jobs/HD.md',priority=1,total=sum(j['total'] for j in HD),done=sum(j['done'] for j in HD),last_work=last(A,r'hd:')[0],plan=dict(people=1467,images=7335)),scene=dict(worker='쥐과장',branch='art',guide='jobs/cut84/README.md',last_work=last(A,r'cut:')[0],**sm(SC)),gear=dict(worker='쥐과장',branch='art',guide='jobs/GEAR.md',last_work=last(A,r'gear:')[0],**sm(GE)),order=[j['job'] for j in jobs if j['state'] in('OPEN','WAIT')],images=dict(worker='쥐과장',branch='art',guide='AGENTS.md',total=sum(j['total'] for j in PE),done=sum(j['done'] for j in PE),last_work=ta,last_commit=sa,jobs=jobs),videos=dict(worker='그대리 (그록)',branch='grok',guide='README.md',total=len(S),done=len(vd),open=vo,skipped=sk,last_work=tv,last_commit=sv),talk=dict(worker='몽사원',branch='talk',guide='README.md',total=sum(r['n'] for r in TK),done=sum(r['done'] for r in TK),next=kn and kn['f'],problems=kb,last_work=tk,last_commit=sk2),first=dict(worker='몽사원',branch='talk',guide='first/README.md',total=10,done=len(fr)-len(fb),written=len(fr),problems=fb,last_work=tf),houses=dict(worker='그대리 (그록)',branch='grok',guide='env2/README.md',total=len(EN),done=len(EN)-len(eo),open=eo,problems=ef,last_work=te,last_commit=se),events=dict(worker='몽사원',branch='talk',guide='events/README.md',total=10,done=len(ev),problems=[[a,b] for a,b in ev if b],last_work=last(K,r'event:')[0]))
I,W=st['images'],st['videos'];nx=next((x for j in jobs if j['state']=='OPEN' for x in j['broken']+j['open']),None)
def nxt(L):
    f=next((x for j in L if j['state']=='OPEN' for x in j['broken']+j['open']),None);w=next((j for j in L if j['state']!='OPEN' and j['done']<j['total']),None);return f or (w and f"{w['job']} 대기: {w['note']}") or '없음 (전부 완료)'
nh=nxt(HD);SN=dict(OPEN='**지금 그린다**',WAIT='대기',HOLD='보류',DONE='완료');H=st['hd'];hm=lambda t:datetime.fromisoformat(t).strftime('%m월 %d일 %H:%M') if t else '없음'
rows='\n'.join(f"| {j['job']} | {j['name']} | {SN[j['state']]}{' ('+j['note']+')' if j['note'] else ''} | {j['done']} / {j['total']} | {j['total']-j['done']} | {', '.join(j['broken']) or '없음'} |" for j in jobs)
t=f"""# 모쏠 용사 오재규 현황판

로봇이 `art`, `grok`, `talk` 가지에 새 결과가 올라올 때마다 새로 씁니다. **손으로 고치지 마세요.**
마지막 갱신: {hm(st['updated'])} (한국 시간)

| 작업 | 담당 | 완료 | 남음 | 마지막으로 올린 때 | 다음 할 일 |
|---|---|---|---|---|---|
| **[최우선] 주민 고화질 얼굴과 부드러운 동작** | 쥐과장 | {H['done']} / {H['total']} | {H['total']-H['done']} | {hm(H['last_work'])} | {nh} |
| 오프닝 84번 배 그림 | 쥐과장 | {st['scene']['done']} / {st['scene']['total']} | {st['scene']['total']-st['scene']['done']} | {hm(st['scene']['last_work'])} | {nxt(SC)} |
| 새 장비 시범 20종 | 쥐과장 | {st['gear']['done']} / {st['gear']['total']} | {st['gear']['total']-st['gear']['done']} | {hm(st['gear']['last_work'])} | {nxt(GE)} |
| 새 주민 그림 (루미나르는 보류) | 쥐과장 | {I['done']} / {I['total']} | {I['total']-I['done']} | {hm(last(A,r'(lum|elf|film|art):')[0])} | 보류. 시키지 않는다 |
| 장면 영상 | {W['worker']} | {W['done']} / {W['total']} | {len(vo)} | {hm(tv)} | {vo[0]+'번' if vo else '없음 (전부 완료)'} |
| 새 민가 그림 (둘째 묶음) | 그대리 (그록) | {len(EN)-len(eo)} / {len(EN)} | {len(eo)} | {hm(te)} | {eo[0] if eo else '없음 (클부장 검수)'} |
| 마을 사람 대사 | 몽사원 | {st['talk']['done']} / {st['talk']['total']}명 | {st['talk']['total']-st['talk']['done']}명 | {hm(tk)} | {kn['f']+' '+kn['v'] if kn else '없음 (전부 완료)'} |
| 수첩 장면 | 몽사원 | {len(fr)-len(fb)} / 10 | {10-len(fr)+len(fb)} | {hm(tf)} | {'쓰는 중 (10개를 한 번에 올림)' if len(fr)<10 else '고칠 것 있음' if fb else '없음 (클부장 검수)'} |
| 마을 사건 시범작 | 몽사원 | {len(ev)} / 10편 | {max(0,10-len(ev))}편 | {hm(st['events']['last_work'])} | {'10편 모두 게임에 넣음' if len(ev)>=10 else '초안 쓰기'} |

## 쥐과장 그림 일감
**하는 순서:** {' → '.join(j['job']+('(지금)' if j['state']=='OPEN' else '') for j in jobs if j['state'] in('OPEN','WAIT'))}
고화질 지시서: `art` 가지의 [jobs/HD.md](https://github.com/gwanwoo3456-pixel/ojaegyu/blob/art/jobs/HD.md) · 시범 검수표: [jobs/hd1/review.md](https://github.com/gwanwoo3456-pixel/ojaegyu/blob/art/jobs/hd1/review.md)
지시서: `art` 가지의 [AGENTS.md](https://github.com/gwanwoo3456-pixel/ojaegyu/blob/art/AGENTS.md)

| 일감 | 내용 | 상태 | 완료 | 남음 | 깨진 파일 (다시 올릴 것) |
|---|---|---|---|---|---|
{rows}

## 새 민가 그림 (그대리)
지시서: `grok` 가지의 [env2/README.md](https://github.com/gwanwoo3456-pixel/ojaegyu/blob/grok/env2/README.md) (첫 묶음 8장은 끝나서 게임에 있음)
남은 그림: {', '.join(eo) or '없음'}
고칠 것: {'; '.join(l.replace('|',' ') for l in ef) or '없음'}

## 장면 영상
지시서: `grok` 가지의 [README.md](https://github.com/gwanwoo3456-pixel/ojaegyu/blob/grok/README.md)
남은 장면: {', '.join(vo) or '없음'}
건너뛴 장면: {', '.join(sk) or '없음'}

## 수첩 장면 (몽사원)
지시서: `talk` 가지의 [first/README.md](https://github.com/gwanwoo3456-pixel/ojaegyu/blob/talk/first/README.md)
고칠 것: {'; '.join(a+' '+', '.join(b) for a,b in fb).replace('|',' ') or '없음'}

## 마을 사건 시범작 (몽사원)
지시서: `talk` 가지의 [events/README.md](https://github.com/gwanwoo3456-pixel/ojaegyu/blob/talk/events/README.md)
올라온 것: {', '.join(a for a,_ in ev) or '없음'}
고칠 것: {'; '.join(a+' '+', '.join(b) for a,b in ev if b) or '없음'}

## 마을 사람 대사 (몽사원)
지시서: `talk` 가지의 [README.md](https://github.com/gwanwoo3456-pixel/ojaegyu/blob/talk/README.md)
다 쓴 마을: {sum(not r['left'] and not r['bad'] for r in TK)} / {len(TK)}

고칠 줄:
{chr(10).join('- '+b.replace('|',' ') for b in kb[:60]) or '없음'}

"""
os.makedirs(O,exist_ok=True);open(O+'/README.md','w',encoding='utf-8').write(t+git('show',A+':ROLES.md'));json.dump(st,open(O+'/status.json','w',encoding='utf-8'),ensure_ascii=False,indent=1);print(I['done'],I['total'],W['done'],W['total'],nx,vo[:1])
