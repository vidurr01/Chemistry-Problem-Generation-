"""fresh.py <airouter model>: JEE questions NOT among the 95 used to choose the pair (run.py), with the same solver call.
Resumable; one jsonl per model. Stops at $1."""
import os,sys,json,time,threading
os.environ['LLM_ROUTER']='airouter'
sys.dont_write_bytecode=True; sys.path[:0]=['.','calibration']
import anchor_calibration as a, ladder_separation as L
from core import models
from core.pipeline import stages
from concurrent.futures import ThreadPoolExecutor
m=sys.argv[1]; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'fresh_'+m.replace('/','__')+'.jsonl')
done={json.loads(l)['id'] for l in open(out,encoding='utf-8')} if os.path.exists(out) else set()
d=L.difficulties(); lock=threading.Lock()
for which,f,years in (('advanced','',range(2012,2027)),('mains','_mains',range(2020,2027))):
    ids={r['id'] for r in json.load(open(f'calibration/anchor_calibration_results_granite_4_2_8b{f}_council.json',encoding='utf-8'))['records']}
    a.QSET=which; a.YEARS=years
    qs=[q for q in a.load_numeric_questions() if q['id'] not in ids]
    if which=='advanced':       # 2026 paper too: used for no choice so far
        qs+=[dict(x,correct_answer=float(x['correct_answer'])) for x in json.load(open('data/jee_advanced_2026_test.json',encoding='utf-8'))['questions'] if str(x['correct_answer']).replace('.','',1).replace('-','',1).isdigit()]
    import collections; print(m,which,'questions',len(qs),collections.Counter('hard' if which=='mains' and d[q['id']]>=5.5 else 'easy' if which=='mains' else 'adv' for q in qs),flush=True)
    if '--count' in sys.argv: continue
    def one(q):
        if q['id'] in done or models.SPEND.total_cost>=1.0: return
        t=time.time(); v=err=None
        try: v=stages._solve(m,q['question_text']).get('final_answer')
        except Exception as e: err=f'{type(e).__name__}: {str(e)[:150]}'
        r=dict(id=q['id'],level='advanced' if which=='advanced' else 'mains_hard' if d[q['id']]>=5.5 else 'mains_easy',topic=q['topic'],key=q['correct_answer'],ans=v,
               ok=bool(v is not None and a.graded_correct(v,q['correct_answer'])),err=err,s=round(time.time()-t))
        with lock: open(out,'a',encoding='utf-8').write(json.dumps(r,ensure_ascii=False)+'\n')
    with ThreadPoolExecutor(10) as ex: list(ex.map(one,qs))
print(m,'SPEND',round(models.SPEND.total_cost,4),flush=True)
