import json,glob,re
def earlier_edges(adapter):
    """Reactions of the option questions written in trial runs, from their saved files."""
    from core.pipeline import inorg_options as O
    by={}
    for e in O._reactions(adapter).values(): by.setdefault((e['from'],e['to']),[]).append(e['id'])
    out=[]
    for f in sorted(glob.glob('outputs/stage123_two_*_20270102.json')):
        for q in json.load(open(f,encoding='utf-8'))['questions']:
            if q.get('kind')=='options' and 'stem' in q:
                pairs=[tuple(x.split(' → ')) for x in q['material'].split(': ',1)[1].split(' | ')]
                out.append(tuple(by[p][0] if p in by else str(p) for p in pairs))
    return out
