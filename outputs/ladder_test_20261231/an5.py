import json,sys,random,statistics as st,collections as C
S=sys.argv[1]; Q={q['id']:q for q in json.load(open(S+'/five_qs.json',encoding='utf-8'))}
T=C.defaultdict(dict); A=C.defaultdict(list)
for r in map(json.loads,open(S+'/res_five_glm.jsonl',encoding='utf-8')): T[r['id']][r['try']]=r['ok']; A[r['id']].append(r['ans'])
print('tries per question',C.Counter(len(v) for v in T.values()))
ids=[i for i in T if len(T[i])==5]; n=len(ids)
def rank(v):
    s=sorted(v); return [s.index(x)+(s.count(x)-1)/2 for x in v]
def rho(a,b):
    try: return st.correlation(rank(a),rank(b))
    except st.StatisticsError: return float('nan')
full=[Q[i]['full_pct'] for i in ids]; sc=[sum(T[i].values()) for i in ids]
print('n',n,'score distribution',sorted(C.Counter(sc).items()))
r=rho(sc,full); rnd=random.Random(1); f=full[:]; c=0
for _ in range(20000): rnd.shuffle(f); c+=abs(rho(sc,f))>=abs(r)-1e-12
print('5-try vs student% rho',round(r,3),'p',(c+1)/20001)
bs=[]
for _ in range(4000):
    k=[rnd.randrange(n) for _ in range(n)]; bs.append(rho([sc[i] for i in k],[full[i] for i in k]))
bs=sorted(x for x in bs if x==x); print('95% CI',round(bs[int(.025*len(bs))],2),round(bs[int(.975*len(bs))],2))
one=[rho([int(T[i][t]) for i in ids],full) for t in range(5)]; print('single tries',[round(x,2) for x in one],'mean',round(st.mean(one),2))
for k in('words','steps','insight_steps'): print(k,round(-rho([Q[i][k] for i in ids],full),2))
for g in('M','AE','AM','AH'):
    v=[(s,p) for i,s,p in zip(ids,sc,full) if Q[i]['grade']==g]
    if v: print('grade',g,len(v),'mean score',round(st.mean(a for a,_ in v),2),'5/5:',sum(a==5 for a,_ in v),'median student',round(st.median(b for _,b in v),1))
for lab,t in(('0-1',(0,1)),('2-4',(2,3,4)),('5',(5,))):
    v=[p for s,p in zip(sc,full) if s in t]
    if v: print('score',lab,len(v),'median student %',round(st.median(v),1))
for num in(True,False):
    k=[j for j,i in enumerate(ids) if Q[i]['num']==num]; print('numeric' if num else 'mcq',len(k),round(rho([sc[j] for j in k],[full[j] for j in k]),2))
for s in('physical','organic','inorganic'):
    k=[j for j,i in enumerate(ids) if Q[i]['subject']==s]; print(s,len(k),round(rho([sc[j] for j in k],[full[j] for j in k]),2))
flip=sum(0<s<5 for s in sc); print('mixed',flip)
for i,s in sorted(zip(ids,sc),key=lambda x:x[1]):
    if s<5: print(i,s,Q[i]['grade'],Q[i]['subject'],Q[i]['full_pct'],'key',Q[i]['key'],A[i])
