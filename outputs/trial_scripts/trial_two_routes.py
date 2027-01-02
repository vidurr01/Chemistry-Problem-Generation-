import sys,os,json,traceback; sys.path.insert(0,os.getcwd())
from types import SimpleNamespace
from concurrent.futures import ThreadPoolExecutor
from subject_config import get_subject_config
from core import models
from core.pipeline import inorg_pick as P, inorg_qfirst as IQ, inorg_linked as L, inorg_system as SY, inorg_exceptions as EX, question_review as QR
DRY='dry' in sys.argv
models.SPEND.cap=0.22; models.SPEND._dearest.update(step_checker=0.002,options=0.03,picker=0.08,designer=0.04,generator=0.03)
ad=SimpleNamespace(config=get_subject_config('inorganic'),subject='inorganic'); real=models.ask_json; raw={}
def keep(role,*a,**k):
    if DRY:
        if role=='picker':
            from core.pipeline import inorg_two as T; import random; return {'questions':[{'kind':'two_routes','pair':w,'facts':[],'why_hard':'w'} for w in random.Random(6).sample(list(T.pairs()),4)]}
        raise RuntimeError('dry')
    o=real(role,*a,**k)
    if role=='picker':
        raw.setdefault('replies',[]).append(o); raw['reply']=o
        json.dump(raw,open('outputs/gemini_picks_raw14_20270102.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
    return o
sys.path.append('outputs/trial_scripts'); from trial_memory import earlier_edges; PAST=earlier_edges(ad); print('remembers',len(PAST),'earlier option questions')
models.ask_json=keep
got=P.picks(ad,tried=PAST,bad=IQ._with_twins(IQ._graph(ad),SY.load_memory()['unconfirmed_edges']))
print('usable',len(got),'cost',round(models.SPEND.total_cost,4)); print('refused:',*P.picks.refused,sep='\n  ')
for k,c in got:
    ids=c['_linked']['exceptions'] if k=='linked' else c['_exceptions']
    print('PICK',k,c['description'],c['_total'],[EX.label(i)+' | '+EX.POOL[i]['true'][:70] for i in ids])
chk=(lambda x:None) if DRY else (lambda x: L.check(x[1]) if x[0]=='linked' else IQ.check_products(x[1]))
with ThreadPoolExecutor(5) as ex: got=[x for x in got if '_two' in x[1]]; diff=list(ex.map(chk,got))
jobs=[x for x,d in zip(got,diff) if not d][:2]; print('differs',[ (x[1]['description'],d) for x,d in zip(got,diff) if d])
if DRY: print('would write',[c['description'] for _,c in jobs]); sys.exit()
QR.problems=lambda *a: []; QR.remember=lambda *a: None
def go(job):
    kind,c=job; log=[]; out={'kind':kind,'material':c['description'],'total':c['_total'],'why_hard':c.get('_why_hard'),'log':log}
    try:
        if kind=='linked':
            made=L.make('Inorganic Chemistry',c,SimpleNamespace(note=lambda n,**k: log.append([n,k])))
            if made: out.update(stem=made[0],answer=made[1].answer,steps=[t['formula'] for t in made[1].trace],trap_answers=[[t['desc'],t['wrong_answer']] for t in made[1].traps])
            return out
        out['traps']=[[t['right'],t['wrong'],t.get('hard')] for t in c['_traps']]
        d=IQ.design_question('Inorganic Chemistry',c); log.append(['design',d])
        if 'impossible' in d: return out
        prev,found=None,[]
        for n in range(1+IQ.CLAIM_RETRIES):
            q=IQ.write('Inorganic Chemistry',c,d,previous=prev,found=found); res,probs=IQ.evaluate(c,q); log.append(['draft',{k:v for k,v in q.items() if k[0]!='_'},probs])
            if not probs:
                out.update(format=q.get('format'),stem=IQ.full_stem(q,res),answer=res.answer,steps=[f"{t['src']}: {t['formula']} {t['inputs']} {t['outputs']}" for t in res.trace]); return out
            prev,found=q,found+[p for p in probs if p not in found]
    except Exception as e: out['error']=f'{type(e).__name__}: {str(e)[:300]}'; log.append(traceback.format_exc()[-800:])
    return out
with ThreadPoolExecutor(2) as ex: res=list(ex.map(go,jobs))
json.dump({'date':'2027-01-02','what':'new picks, two routes from one sample, stages 1 to 3','spend_usd':models.SPEND.total_cost,'refused':P.picks.refused,'questions':res},open('outputs/stage123_routes_a_20270102.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
for r in res:
    print('\n=====',r['kind'],r.get('format',''),'|',r['material'],'|',r.get('error',''),'drafts',sum(x[0] in('draft','question') for x in r['log'] if isinstance(x,list)),'\ntraps',r.get('traps'))
    if 'stem' in r: print(r['stem'],'\nKEY',r['answer'],'\n  steps:',*r['steps'],sep='\n   '); print('  trap answers',r.get('trap_answers'))
    else: print(json.dumps(r['log'],ensure_ascii=False,default=str)[-3000:])
print('\ncost',models.SPEND.total_cost)
