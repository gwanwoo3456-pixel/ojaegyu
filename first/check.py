#!/usr/bin/env python3
"""수첩 장면 검사. python3 first/check.py [NN]"""
import glob,os,re,sys
F=os.path.dirname(os.path.abspath(__file__))
W={'01':('elder1','촌장',1),'02':('inn1','여관주인',0),'03':('talk3','',0),'04':('win1','',1),'05':('hurt1','',0),'06':('gift1','',0),'07':('sell1','상인',0),'08':('fish1','',1),'09':('work1','촌장',1),'10':('town2','',0)}
EF={'없음','회복','물약 +1','돈 +20','돈 -20','선악 +1','선악 +2','선악 -1','민심 +3','경험'}
BAN=['카르자크','마왕','엘리나','무덤','복수','유령','환영','소개팅','국밥','화분','스티커','혼자가 아니']
def one(n,s):
    b=[];L=[l.rstrip() for l in s.replace('\r','').split('\n') if l.strip()];w=W[n];sec={'':[]};c='';note=[]
    for l in L:
        m=re.fullmatch(r'\[(장면|선택|기록)\]',l)
        if m:c=m[1];sec[c]=[]
        else:sec[c].append(l)
    h=sec['']
    if len(h)!=2 or not re.match(r'제목: \S',h[0]) or h[1]!='때: '+w[0]:b.append(f'맨 위 두 줄은 "제목: …" 과 "때: {w[0]}"')
    if '장면' not in sec or '기록' not in sec:return b+['[장면] 이나 [기록] 이 없음'],note
    S=sec['장면']
    if not 6<=len(S)<=9:b.append(f'장면이 {len(S)}줄 (6~9줄)')
    for l in S:
        m=re.fullmatch(r'(재규)\.(joy|sad|flat|wow|cool|mad): (.+)|(재규|촌장|여관주인|상인|설명|수첩): (.+)',l)
        if not m:b.append('형식이 다른 줄: '+l[:24]);continue
        who=m[1] or m[4];t=m[3] or m[5]
        if who in('촌장','여관주인','상인') and who!=w[1]:b.append(f'{who} 는 이 장면에 나오지 않음')
        if who=='수첩':note.append(t)
        if len(t)>(40 if who=='수첩' else 60):b.append(f'너무 긴 줄 {len(t)}자: '+t[:16])
    if w[1] and not any(l.startswith(w[1]+':') for l in S):b.append(f'{w[1]} 이 한 번은 말해야 함')
    if not 1<=len(note)<=2:b.append(f'수첩 글이 {len(note)}줄 (1~2줄)')
    O=sec.get('선택',[])
    if w[2]!=(len(O)>0) or w[2] and len(O)!=2:b.append('선택은 '+('정확히 2개' if w[2] else '없어야 함'))
    for o in O:
        q=[x.strip() for x in o.split('|')]
        if len(q)!=3:b.append('선택은 "글 | 효과 | 결과"');continue
        if len(q[0])>20 or len(q[2])>60:b.append('선택 글 20자, 결과 60자까지: '+q[0][:12])
        e=[x.strip() for x in q[1].split(',')]
        if len(e)>2 or any(x not in EF for x in e):b.append('없는 효과: '+q[1])
    if len(sec['기록'])!=1 or len(sec['기록'][0])>50:b.append('기록은 한 줄, 50자까지')
    for x in BAN:
        if x in s:b.append(f'쓰지 않는 말: {x}')
    if re.search(r'\{(?!마을\}|나라\})',s) or re.search(r'\{(?:마을|나라)\}(?!에|의|까지)',s):b.append('{마을} {나라} 뒤에는 에, 에서, 의, 까지만')
    if re.search(r'^루나',s,re.M):b.append('루나는 말하지 않음')
    return b,note
def check():
    R=[];N={}
    for n in W:
        p=f'{F}/draft/{n}.txt'
        if not os.path.exists(p):continue
        b,nt=one(n,open(p,encoding='utf-8-sig').read())
        for t in nt:
            if t in N:b.append(f'{N[t]} 과 같은 수첩 글')
            N[t]=n
        R.append((n,b))
    return R
if __name__=='__main__':
    R=[r for r in check() if len(sys.argv)<2 or r[0]==sys.argv[1]]
    for n,b in R:print(n,'좋음' if not b else '고칠 것 '+str(len(b)));[print('  -',x) for x in b]
    if len(sys.argv)<2:
        print('모두',len(R),'/ 10');T=[open(f'{F}/draft/{n}.txt',encoding='utf-8').read() for n,_ in R]
        if sum('회사' in t for t in T)>2:print('  - "회사" 는 두 장면까지')
        if sum(t.count('재규.sad')>1 for t in T)>3:print('  - 슬픈 장면이 너무 많음')
