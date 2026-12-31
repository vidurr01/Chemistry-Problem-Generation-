import json,os,glob,sys,collections as C
S=sys.argv[1]
G={'M':'P1_Q2 P1_Q3 P1_Q5 P2_Q2 P2_Q5','AE':'P1_Q1 P1_Q6 P1_Q7 P1_Q9 P1_Q13 P1_Q14 P2_Q1 P2_Q3 P2_Q6 P2_Q7 P2_Q8 P2_Q9 P2_Q10 P2_Q16','AM':'P1_Q8 P1_Q10 P1_Q11 P1_Q12 P2_Q11 P2_Q12 P2_Q13 P2_Q14 P2_Q15 P2_Q18','AH':'P2_Q17'}
g={'2026'+q:k for k,v in G.items() for q in v.split()}; assert len(g)==30
gp=S+'/grades26.json'
if not os.path.exists(gp): json.dump(g,open(gp,'w'))
g=json.load(open(gp))
def load(f): return [json.loads(l) for l in open(f,encoding='utf-8')]
wrong=C.defaultdict(list); seen=C.Counter()
print('== 2026 paper FAILED')
for f in sorted(glob.glob(S+'/res_adv26_*.jsonl')):
    r=load(f); m=os.path.basename(f)[10:-6]; t=C.defaultdict(lambda:[0,0]); no=0
    for x in r:
        seen[x['id']]+=1; no+=x['ans'] is None
        for k in(g[x['id']],'all'): t[k][1]+=1; t[k][0]+=not x['ok']
        if not x['ok']: wrong[x['id']].append((m,str(x['ans'])[:25]))
    print(f"{m:22}",{k:f"{t[k][0]}/{t[k][1]}" for k in('M','AE','AM','AH','all')},'noans',no)
key={q['id']:q['correct_answer'] for q in json.load(open('data/jee_advanced_2026_test.json',encoding='utf-8'))['questions']}
for q,w in sorted(wrong.items(),key=lambda a:-len(a[1])):
    if len(w)>=3: print(q,g[q],'key',key[q],f"{len(w)}/{seen[q]}",w)
print('== our questions FAILED (AI rating)')
W=C.defaultdict(list); n=C.Counter()
for f in sorted(glob.glob(S+'/res_gen_*.jsonl')):
    r=load(f); m=os.path.basename(f)[8:-6]; t=C.defaultdict(lambda:[0,0])
    for x in r:
        n[x['id']]+=1
        if not x['ok']: W[x['id']].append((m,str(x['ans'])[:20],x['key'],x['level']))
        for k in(x['level'],x['topic'][:3]+'_'+x['level'],'all'): t[k][1]+=1; t[k][0]+=not x['ok']
    print(f"{m:22}",{k:f"{v[0]}/{v[1]}" for k,v in sorted(t.items())},'noans',sum(x['ans'] is None for x in r))
print('failed by >=60%',[(q,len(w),n[q],w[0][2:],[a[1] for a in w]) for q,w in W.items() if n[q]>=4 and len(w)>=.6*n[q]])
for f in glob.glob(S+'/log_adv26_*')+glob.glob(S+'/log_gen_*'):
    L=open(f,encoding='utf-8',errors='replace').read().splitlines(); print(os.path.basename(f)[4:-4],[l for l in L if l.startswith('DONE')],'errors',sum(l.startswith('ERR') for l in L))
