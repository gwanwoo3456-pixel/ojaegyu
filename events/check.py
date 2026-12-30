#!/usr/bin/env python3
"""마을 사건 초안 검사. python3 events/check.py [NNN]"""
import glob,json,os,re,sys
E=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(E)
SEC=['한 줄','중심 주민','소문 단서','갈등','진행','대화 맛보기','선택','사건 뒤의 말','보상 제안','겹치지 않는 이유']
IX={x['f']:x for x in json.load(open(R+'/people/index.json',encoding='utf-8'))};OLD=set(json.load(open(E+'/existing_ids.json',encoding='utf-8')))
def one(p):
    n=os.path.basename(p)[:-3];s=open(p,encoding='utf-8-sig').read();b=[]
    if n not in IX:return n,['마을 번호가 없음']
    if IX[n]['v']=='별밭마을':b.append('별밭마을은 쓰지 않음')
    WHO={q[0]:q[1] for q in (l.rstrip('\n').split(' | ') for l in open(f'{R}/people/{n}.txt',encoding='utf-8') if l[0]=='c')}
    h=s.split('\n',1)[0]
    if not re.match(rf'# {n} {re.escape(IX[n]["v"])}: \S',h):b.append(f'첫 줄은 "# {n} {IX[n]["v"]}: 사건 제목"')
    D={};c=None
    for l in s.split('\n'):
        if l.startswith('## '):c=l[3:].strip();D[c]=[]
        elif c:D[c].append(l)
    D={k:'\n'.join(v).strip() for k,v in D.items()}
    for k in SEC:
        if not D.get(k):b.append(f'"{k}" 칸이 비었음')
    for i,r in re.findall(r'(c\d+_\d+)((?: [가-힣A-Za-z\-]+)*)',s):
        if i not in WHO:b.append(f'{i} 는 이 마을 사람이 아님')
        elif r.strip() and WHO[i].split()[-1] not in r and WHO[i].split()[0]==r.split()[0]:b.append(f'{i} 의 이름은 {WHO[i]}')
    k=set(re.findall(r'c\d+_\d+',D.get('중심 주민','')))
    if not 2<=len(k)<=3:b.append(f'중심 주민이 {len(k)}명 (2~3명)')
    o=re.findall(r'^### .*$',D.get('선택',''),re.M)
    if not 2<=len(o)<=3:b.append(f'선택지가 {len(o)}개 (2~3개)')
    if not any(re.search('방관|거절',x) for x in o):b.append('방관이나 거절 선택이 없음')
    for w in('방법','변화'):
        if D.get('선택','').count(f'- {w}:')<len(o):b.append(f'선택지마다 "- {w}:" 이 있어야 함')
    if not re.search(r'\[(T|P|W|K|N|돈|판정)',D.get('진행','')):b.append('진행에 할 일 기호가 없음')
    z=set(re.findall(r'(?:EVX|SAGA|GSG|PST):\w+',s))
    for x in z-OLD:b.append(f'{x} 라는 이야기는 없음')
    if len(z)<2:b.append('비슷한 기존 이야기를 두 개 이상 견줄 것')
    if re.search('루나|카르자크|엘리나|마왕',s):b.append('오프닝이나 엔딩 인물이 나옴')
    return n,list(dict.fromkeys(b))
def check():return [one(p) for p in sorted(glob.glob(E+'/draft/[0-9]*.md'))]
if __name__=='__main__':
    L=[r for r in check() if len(sys.argv)<2 or r[0]==sys.argv[1]]
    for n,b in L:print(n,IX.get(n,{}).get('v',''),'좋음' if not b else '고칠 것 '+str(len(b)));[print('  -',x) for x in b]
    fs=[open(f'{E}/draft/{n}.md',encoding='utf-8').read() for n,_ in L]
    if len(sys.argv)<2:
        print('모두',len(L),'편 / 10편');na=[IX[n]['nat'] for n,_ in L if n in IX]
        if len(set(na))<len(na):print('  - 같은 나라가 두 번 나옴')
        if sum(bool(re.search(r'\[(K|N) ',f)) for f in fs)>3:print('  - 싸움이 있는 사건은 세 편까지')
