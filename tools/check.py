#!/usr/bin/env python3
"""대사 검사. python3 tools/check.py [NNN]   문제를 알려 주고, 다 된 사람 수를 센다"""
import json,os,re,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEN=((5,26,'혼잣말'),(10,62,'말'),(14,72,'소문'))
def check():
    seen={};res=[]
    for x in json.load(open(R+'/people/index.json',encoding='utf-8')):
        ids=[l.split(' | ')[0] for l in open(f"{R}/people/{x['f']}.txt",encoding='utf-8') if l[0]=='c'];ok=set();bad=[];p=f"{R}/out/{x['f']}.txt"
        for k,l in enumerate(open(p,encoding='utf-8-sig',errors='replace').read().splitlines() if os.path.exists(p) else [],1):
            if not l.strip() or l[0]=='#':continue
            q=[a.strip() for a in l.split('|')];w=f"{x['f']} {k}번째 줄 {q[0][:12]}: ";e=[]
            if q[0] not in ids:e.append('명단에 없는 번호')
            if q[0] in ok:e.append('같은 사람이 두 번')
            if len(q)!=4:e.append('칸이 4개가 아님')
            else:
                for t,(a,b,n) in zip(q[1:],LEN):
                    if not a<=len(t)<=b:e.append(f'{n} 길이 {len(t)} ({a}~{b})')
                    if re.search(r'[A-Za-z<>{}\[\]"“”`*_\\]|[\U0001F000-\U0001FAFF\u2600-\u27BF\uFFFD]',t) or not re.search('[가-힣]',t):e.append(n+'에 못 쓰는 글자')
                    if '재규' in t or '루나' in t:e.append(n+'에 주인공 이름')
                    z=re.sub(r'[^가-힣]','',t)
                    if z in seen:e.append(f'{n}이 {seen[z]} 와 같음')
                    seen.setdefault(z,q[0])
            if e:bad.append(w+', '.join(e))
            else:ok.add(q[0])
        res.append(dict(x,done=len(ok),bad=bad,left=[i for i in ids if i not in ok]))
    return res
if __name__=='__main__':
    L=[r for r in check() if len(sys.argv)<2 or r['f']==sys.argv[1]]
    for r in L:
        if r['done'] or r['bad'] or len(sys.argv)>1:print(r['f'],r['v'],f"{r['done']}/{r['n']}",'남은 사람: '+' '.join(r['left'][:40]) if r['left'] else '완료');[print('  고칠 것:',b) for b in r['bad']]
    print('전체',sum(r['done'] for r in L),'/',sum(r['n'] for r in L))
