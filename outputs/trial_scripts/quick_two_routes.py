"""Stages 2 and 3 only, for the two-route kind: Gemini picks two pairs from the short list, designs, and the questions are written. Paid."""
import sys,os,json,traceback; sys.path.insert(0,os.getcwd())
from types import SimpleNamespace
from concurrent.futures import ThreadPoolExecutor
from subject_config import get_subject_config
from core import models
from core.pipeline import inorg_two as T, inorg_linked as L, inorg_qfirst as IQ, inorg_system as SY, question_review as QR
models.SPEND.cap=0.12; models.SPEND._dearest.update(picker=0.03,designer=0.03,generator=0.01,step_checker=0.002)
ad=SimpleNamespace(config=get_subject_config('inorganic'),subject='inorganic'); bad=IQ._with_twins(IQ._graph(ad),SY.load_memory()['unconfirmed_edges'])
prompt=f"""You are a senior JEE Advanced inorganic chemistry paper setter. In each pair below a sample is divided into two equal halves, each half goes its own way with its
own trap (the tempting wrong product), and one number will join both, so that a student who falls for either is wrong. Another step designs and writes the question.
{T.menu()}
Choose the FOUR pairs that can make the hardest fair questions, best first: both traps must be ones a good student really falls for, and ask for different knowledge. The four start
from different substances if that costs no difficulty.
Return JSON: {{"pairs": [{{"pair": "W1", "why_hard": "one sentence"}}]}}"""
out=models.ask_json('picker',models.DESIGNER,'You set hard chemistry exam papers. Output JSON only.',prompt,temperature=0.9,max_tokens=models.GEMINI3_DESIGN_CAP,reasoning_effort=models.GEMINI3_DESIGN_LEVEL)
print('Gemini picks',json.dumps(out,ensure_ascii=False)); jobs=[]
for p in out.get('pairs') or []:
    c,why=T.candidate(p,[j['edges'] for j in jobs],bad)
    if not c: print('not usable',p.get('pair'),why); continue
    d=L.check(c)
    if d: print('Luna differs',c['description'],d); continue
    c['_why_hard']=p.get('why_hard'); jobs.append(c)
    if len(jobs)==2: break
QR.problems=lambda *a: []; QR.remember=lambda *a: None
def go(c):
    log=[]; r={'material':c['description'],'why_hard':c['_why_hard'],'log':log}
    try:
        made=L.make('Inorganic Chemistry',c,SimpleNamespace(note=lambda n,**k: log.append([n,k])))
        if made: r.update(stem=made[0],answer=made[1].answer,steps=[f"{t['formula']} {t['inputs']} {t['outputs']}" for t in made[1].trace],trap_answers=[[t['desc'],t['wrong_answer']] for t in made[1].traps])
    except Exception as e: r['error']=f'{type(e).__name__}: {str(e)[:300]}'; log.append(traceback.format_exc()[-700:])
    return r
with ThreadPoolExecutor(2) as ex: res=list(ex.map(go,jobs))
json.dump({'date':'2027-01-02','what':'two-route kind, stages 2 and 3','spend_usd':models.SPEND.total_cost,'picks':out,'questions':res},open('outputs/two_routes_quick_20270102.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
for r in res:
    print('\n=====',r['material'],'|',r.get('error',''),'| drafts',sum(x[0]=='question' for x in r['log'] if isinstance(x,list)))
    if 'stem' in r: print(r['stem'],'\nKEY',r['answer'],*r['steps'],sep='\n   '); print('  trap answers',r['trap_answers'])
    print('  log',json.dumps([x for x in r['log'] if isinstance(x,list) and x[1].get('problem') or isinstance(x,list) and x[1].get('problems')],ensure_ascii=False,default=str)[:2500])
print('\ncost',round(models.SPEND.total_cost,4))
