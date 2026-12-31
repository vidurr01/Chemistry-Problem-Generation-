"""GLM, 5 tries on each real 2022-25 question with student results. Resumable. cap in USD."""
import os,sys,json,re,time,random,threading
os.environ['LLM_ROUTER']='airouter'; sys.path[:0]=['.','calibration']
import anchor_calibration as a
from core import models,answers
from core.pipeline import stages
from concurrent.futures import ThreadPoolExecutor
S=os.path.dirname(os.path.abspath(__file__)); out=S+'/res_five_glm.jsonl'; M='zai/glm-5.3-flash'; CAP=float(sys.argv[1])
st={}
for l in open("outputs/jee_adv_structure_2019_2025.jsonl",encoding="utf-8"):
    if l.strip(): x=json.loads(l); st[x['id']]=x
qs=[]; bad=[]
for y in range(2022,2026):
    for q in json.load(open(f'data/jee_advanced/{y}.json',encoding='utf-8'))['questions']:
        s=st.get(q['id']); t=q.get('question_text') or ''; k=str(q.get('correct_answer')).strip()
        if not s or s['full_pct'] is None or q.get('exclude_reason') or a._FIG_REF.search(t) or '[Image' in t+k: continue
        num=a.is_numeric_answer(k)
        if not num and not (re.search(r'\(?A[\).].*\(?B[\).]',t,re.S) and re.fullmatch(r'[A-D](\s*,?\s*[A-D])*',k)): continue
        if not 0<=s['full_pct']<=100: bad.append((q['id'],s['full_pct'])); continue
        qs.append(dict(id=q['id'],text=t,key=float(k) if num else k,num=num,**{f:s[f] for f in('full_pct','grade','subject','words','steps','insight_steps')}))
json.dump(qs,open(S+'/five_qs.json','w',encoding='utf-8'),ensure_ascii=False)
print('questions',len(qs),'numeric',sum(q['num'] for q in qs),'dropped bad pct',bad,flush=True)
done={(r['id'],r['try']) for r in map(json.loads,open(out,encoding='utf-8'))} if os.path.exists(out) else set()
jobs=[(q,t) for t in range(5) for q in qs if (q['id'],t) not in done]
lock=threading.Lock(); err=[0]
def one(j):
    q,t=j
    if models.SPEND.total_cost>=CAP: return
    for k in range(5):
        try: v=stages._solve(M,q['text']+("\n\n(The answer is a single numerical value.)" if q['num'] else "\n\n(Give the correct option letter(s).)"))['final_answer']; break
        except Exception as e:
            if '429' in str(e) and k<4: time.sleep(40+15*random.random()); continue
            with lock: err[0]+=1; print('ERR',q['id'],t,str(e)[:120],flush=True)
            return
    ok=v is not None and (a.graded_correct(v,q['key']) if q['num'] else bool(answers.matches(q['key'],v,'letters')))
    with lock,open(out,'a',encoding='utf-8') as f: f.write(json.dumps(dict(id=q['id'],**{'try':t},ans=v,ok=bool(ok)),ensure_ascii=False)+'\n')
with ThreadPoolExecutor(9) as ex: list(ex.map(one,jobs))
print('DONE',len(jobs),'jobs errors',err[0],'spend',round(models.SPEND.total_cost,4))
