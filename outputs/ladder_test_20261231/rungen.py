"""run.py <model> <real|gen> <cap_usd>: resumable; one jsonl per model in the scratchpad."""
import os,sys,json,time,random,threading
os.environ['LLM_ROUTER']='airouter'
sys.path[:0]=['.','calibration']
import anchor_calibration as a, ladder_separation as L
from core import models, answers
from core.pipeline import stages
from concurrent.futures import ThreadPoolExecutor
m,which,cap=sys.argv[1],sys.argv[2],float(sys.argv[3])
S=os.path.dirname(os.path.abspath(__file__)); out=os.path.join(S,f"res_{which}_{m.split('/')[-1]}.jsonl")
if m.startswith('mistral/'):
    _o=models.ask_json
    def aj(*p,**k): k['temperature']=1.0; return _o(*p,**k)
    models.ask_json=aj
qs=[]
if which=='real':
    d=L.difficulties(); a.QSET='mains'; a.YEARS=range(2021,2027); b={'easy':[],'medium':[],'hard':[]}
    for q in a.load_numeric_questions(): b['easy' if d[q['id']]<=4 else 'medium' if d[q['id']]<=5 else 'hard'].append(q)
    r=random.Random(7)
    for k,n in(('easy',25),('medium',35),('hard',35)):
        for q in r.sample(sorted(b[k],key=lambda q:q['id']),min(n,len(b[k]))): qs.append((q['id'],'mains_'+k,q['topic'],q['question_text'],q['correct_answer']))
    a.QSET='advanced'; a.YEARS=range(2021,2026)
    for q in a.load_numeric_questions(): qs.append((q['id'],'advanced',q['topic'],q['question_text'],q['correct_answer']))
elif which=='adv26':
    for x in json.load(open('data/jee_advanced_2026_test.json',encoding='utf-8'))['questions']: qs.append((x['id'],'adv26',x['topic'],x['question_text'],x['correct_answer']))
else:
    for x in json.load(open('data/generated_questions_138/questions_138_full.json',encoding='utf-8')):
        if x['_ai_rating'] in('M','MH','ADV') and x['question_kind']!='fact': qs.append((x['question_id'],x['_ai_rating'],x['subject'],x['question']+(f"\n\n(Give the answer in {x['unit']}, to 3 significant figures.)" if x['unit'] and not isinstance(x['answer'],str) else ''),x['answer']))
def ok(lv,v,k):
    if v is None: return False
    if isinstance(k,list):
        n=answers.numeric_value(v); t=0.0051 if k[0]!=int(k[0]) else 0.01
        return n is not None and k[0]-t<=n<=k[1]+t
    if isinstance(k,str) and not k.strip().lstrip('-').replace('.','',1).isdigit(): return answers.matches(k,v,'letters')
    if lv.startswith('mains_'): 
        n=answers.numeric_value(v); return n is not None and (round(n)==round(k) if float(k).is_integer() else abs(n-k)<=max(.1,.01*abs(k)))
    if lv=='advanced':
        a.QSET='advanced'; return a.graded_correct(v,k)
    n=answers.numeric_value(v); return n is not None and abs(n-float(k))<=.02*max(abs(float(k)),1e-300)
random.Random(11).shuffle(qs)
done={json.loads(l)['id'] for l in open(out,encoding='utf-8')} if os.path.exists(out) else set()
lock=threading.Lock(); err=0
def one(q):
    global err
    if q[0] in done or models.SPEND.total_cost>=cap: return
    suffix="" if which=='gen' else "\n\n(The answer is a single numerical value.)"
    if which!='real' and isinstance(q[4],str): suffix="\n\n(Give the correct option letters.)"
    t=time.time()
    for k in range(5):
        try: v=stages._solve(m,q[3]+suffix)['final_answer']; break
        except Exception as e:
            if '429' in str(e) and k<4: time.sleep(40+random.random()*15); continue
            with lock: err+=1; print('ERR',q[0],str(e)[:120],flush=True)
            return
    with lock,open(out,'a',encoding='utf-8') as f: f.write(json.dumps(dict(id=q[0],level=q[1],topic=q[2],key=q[4],ans=v,ok=bool(ok(q[1],v,q[4])),s=round(time.time()-t)),ensure_ascii=False)+'\n')
with ThreadPoolExecutor(int(sys.argv[4]) if len(sys.argv)>4 else 3) as ex: list(ex.map(one,qs))
n=sum(1 for _ in open(out,encoding='utf-8')) if os.path.exists(out) else 0
print('DONE',m,n,'of',len(qs),'errors',err,'spend',round(models.SPEND.total_cost,4))
