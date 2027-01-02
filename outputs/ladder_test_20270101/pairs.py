"""Single models and pairs (a question is "hard" only when BOTH fail) on the 95 JEE questions. Free: reads saved answers only."""
import sys,json,glob,os,itertools
sys.dont_write_bytecode=True; sys.path[:0]=['.','calibration']
import ladder_separation as L
d=L.difficulties(); W={}; lev={}
for f in glob.glob('calibration/anchor_calibration_results_*_council.json'):
    n=os.path.basename(f).replace('anchor_calibration_results_','').replace('_council.json','').replace('_mains','')
    for r in json.load(open(f,encoding='utf-8'))['records']:
        if r.get('strong_answer') is None: continue
        W.setdefault(n,{})[r['id']]=not r['strong_correct']; lev[r['id']]='adv' if 'Mains' not in r['id'] else 'hard' if d[r['id']]>=5.5 else 'easy'
G=set(W['granite_4_2_8b'])|{r['id'] for m in('','_mains') for r in json.load(open(f'calibration/anchor_calibration_results_granite_4_2_8b{m}_council.json',encoding='utf-8'))['records']}
for f in glob.glob('outputs/ladder_test_20270101/res_*.jsonl'):
    n='* '+f.split('__')[-1][:-6]
    for l in open(f,encoding='utf-8'):
        r=json.loads(l)
        if not r['err'] and r['ans'] is not None: W.setdefault(n,{})[r['id']]=not r['ok']; lev[r['id']]={'advanced':'adv','mains_hard':'hard','mains_easy':'easy'}[r['level']]
def row(ms):
    ids=[i for i in G if all(i in W[m] for m in ms)]; o={}
    for k in('easy','hard','adv'):
        x=[i for i in ids if lev[i]==k]; o[k]=(sum(all(W[m][i] for m in ms) for i in x),len(x))
    return o
p=lambda t:100*t[0]/t[1] if t[1] else float('nan')
def show(ms):
    o=row(ms); return (p(o['adv'])-p(o['easy']) if o['easy'][1]>=20 and o['adv'][1]>=35 else -99, ' + '.join(ms), {k:f'{a}/{b}={p((a,b)):.0f}%' for k,(a,b) in o.items()})
S=sorted((show((m,)) for m in W),reverse=True); P=sorted((show(c) for c in itertools.combinations(W,2)),reverse=True)
print('SINGLE (gap, model, wrong)'); [print(f'{g:5.0f}',n,o) for g,n,o in S]
print('PAIRS, both fail, best 22'); [print(f'{g:5.0f}',n,o) for g,n,o in P[:22] if g>-99]
