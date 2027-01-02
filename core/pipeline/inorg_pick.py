"""
inorg_pick.py: stage 1 for INORGANIC. Gemini Pro picks the reactions, traps and exceptions of a question from everything we have stored
(the author, 2027-01-02: "I told you not to use code and let gemini choose"). Code does not pick: it only says why a pick cannot be
keyed, and turns a good one into a candidate.

One call picks several questions, since the list is long. INORG_ONLY and the free trial runs still use the draws in code.
"""

from __future__ import annotations

import functools
import itertools

from core import models
from core.pipeline import inorg_exceptions as EX
from core.pipeline import inorg_linked as L
from core.pipeline import inorg_options
from core.pipeline import inorg_two
from core.pipeline import inorg_products as IP
from core.pipeline import inorg_qfirst as IQ

BATCH = 10               # questions picked by one call
TRIES = 2                # calls in a row that may give nothing usable before the run stops


def _reactions(adapter) -> dict:
    """{"R12": edge} of every reaction that may stand in a reaction question."""
    g = IQ._graph(adapter)
    usable = [e for es in g["out"].values() for e in es if not e["others"] and IP._reaction(e) and IQ._elements(e["to"])]
    return {f"R{n}": e for n, e in enumerate(usable, 1)}


LONG = 3                 # steps of a linked question at least (the author, 2027-01-02)


@functools.lru_cache(maxsize=1)
def _sequences() -> dict:
    """{"L7": path} of every stored sequence of LONG steps or more with a hard trap. Gemini chooses among them; until 2027-01-02 it had to
    join single steps by itself, and most of what it joined could not be used."""
    paths = [p for p in L.PATHS if len(p[1]) >= LONG and any(IP.level(t["source"]) != "easy" for t in p[2])]
    return {f"L{n}": p for n, p in enumerate(paths, 1)}


def _mark(source) -> str:
    return " HARD, PROVEN" if IP.level(source) == "proven" else " HARD"


def menu(adapter, bad=(), option_sets=None) -> str:
    traps, source = IQ._traps(adapter), IP.trap_sources()
    reactions = "\n".join(
        f"{i}: {IP._reaction(e)} -> {e['to']}" + (' [only for "options"]' if IP.unclear(e) else "") + "".join(f" [trap{_mark(source.get(e['id'])) if t['hard'] else ''}: {t['wrong']}]" for t in traps.get(e["id"], ()))
        for i, e in _reactions(adapter).items() if e["id"] not in bad)
    rows = []
    for i, path in _sequences().items():
        line = path[0]
        for n, (s, _r, _m) in enumerate(L.follow(path[0], path[1])):
            op = L.OPS.get(s["op"])
            line += f" -> {s['to']} ({op['text'].format(s='it', t='the product') if op else s['op']})" + "".join(
                f" [trap{_mark(t['source']) if IP.level(t['source']) != 'easy' else ''}: {t['wrong']}]" for t in path[2] if t["step"] == n)
        rows.append(f"{i}: {line}")
    facts = "\n".join(f"{i}: {r['true']}{'' if EX.label(i) == 'hard' else f' [{EX.label(i)}]'}" for i, r in EX.POOL.items())
    return f"REACTIONS:\n{reactions}\n\nSEQUENCES FOR LINKED QUESTIONS:\n" + "\n".join(rows) + f"\n\nPAIRS OF ROUTES (one sample, two equal halves):\n{inorg_two.menu()}\n\nQUESTIONS WHOSE OPTIONS ARE REACTIONS:\n{inorg_options.menu(adapter, inorg_options.sets(adapter, (), bad) if option_sets is None else option_sets)}\n\nFACTS THAT STUDENTS MISJUDGE:\n{facts}"


def reaction_cand(adapter, pick, tried=(), bad=()) -> tuple:
    """(candidate, None) of a picked reaction question, or (None, why code cannot key it)."""
    table, traps, picked = _reactions(adapter), IQ._traps(adapter), []
    sequences = pick.get("sequences")
    if not isinstance(sequences, list) or not sequences or not all(isinstance(x, list) and x for x in sequences):
        return None, "no sequences"
    for ids in sequences:
        if any(i not in table for i in ids):
            return None, f"{ids} holds an id that is not in the list"
        path = [table[i] for i in ids]
        if any(e["id"] in bad for e in path):
            return None, f"{ids} holds a reaction whose product was not confirmed"
        if two := next((e for e in path if IP.unclear(e)), None):
            return None, f"{IP._reaction(two)} gives two products with {IQ._elements(two['to'])}: a hidden product X would not be clear"
        for a, b in zip(path, path[1:]):
            if a["to"] == b["from"] and (real := L._REAL_PAIRS.get((a["to"], b["to"]))):
                return None, f"{ids} rebuilds the real question {min(real)}"
        while path:                                # reactions side by side in one list are separate sequences
            n = next((k for k in range(1, len(path)) if path[k - 1]["to"] != path[k]["from"]), len(path))
            part, path = path[:n], path[n:]
            found = [t for e in part for t in traps.get(e["id"], ())]
            picked.append((part, [part[0]["from"], *(e["to"] for e in part)], found))
    made = [s for _, n, _ in picked for s in n[1:]]
    twice = {s for s in made if made.count(s) > 1} | {s for k, (_, n, _) in enumerate(picked) for s in n[1:]      # its own start may come back
                                                      for j, (_, m, _) in enumerate(picked) if j != k and s == m[0]}
    if twice:                                      # the same start twice is fine: P4 with SOCl2 and with SO2Cl2
        return None, f"{', '.join(sorted(twice))} is a hidden product in one place and stands in another place too, which gives it away"
    for a, b in itertools.combinations([e for p, _, _ in picked for e in p], 2):       # as for linked and option questions
        if real := inorg_options._real(adapter, a) & inorg_options._real(adapter, b):
            return None, f"{sequences} rebuilds the real question {min(real)}: two of its reactions come from there"
    cand = IQ.candidate(adapter, picked)
    # traps worth 2 fit "X and Y are, respectively"; else four statements are needed, one or two of them exceptions
    if cand["_weight"] < IQ.MIN_TOTAL and sum(IQ.n_facts(p) for p in cand["_props"].values()) < IQ.STATEMENT_FACTS - 3:
        return None, "too little is stored about these products for statements, and their traps alone are worth less than 2"
    if any(set(cand["edges"]) <= set(t) for t in tried):
        return None, "asked before"
    return cand, None


def linked_cand(pick, tried=(), bad=(), used=None) -> tuple:
    """(candidate, None) of a picked linked question, or (None, why not)."""
    if pick.get("sequence") not in _sequences():
        return None, f"sequence {pick.get('sequence')!r} is not an id of the list"
    path = _sequences()[pick["sequence"]]
    cand = L.candidate(*path, used)
    if tuple(cand["edges"]) in {tuple(t) for t in tried}:
        return None, "asked before"
    if any(s.get("edge", {}).get("id") in bad for s, _, _ in L.follow(path[0], path[1])):
        return None, "holds a reaction whose product was not confirmed"
    if not L.workable(cand):
        return None, f"{cand['description']}: no number can be asked that changes for a student who falls for the trap"
    return cand, None


def picks(adapter, tried=(), bad=(), used=None, refused=()) -> list:
    """[(kind, candidate)] that Gemini picked and code can key; [] when none can."""
    uses = sorted(IQ.trap_uses(adapter, tried).items(), key=lambda x: -x[1])
    before = f"\nTrapped products of earlier questions, take others: {', '.join(k for k, _ in uses[:60])}\n" if uses else ""
    wrong = "\nPicks of yours that could not be used:\n" + "\n".join(f"- {x}" for x in refused) + "\n" if refused else ""
    option_sets = inorg_options.sets(adapter, tried, bad)
    prompt = f"""You are a senior JEE Advanced inorganic chemistry paper setter. From the stored chemistry below pick the material for {BATCH} questions,
each as hard as the hardest of a real JEE Advanced paper. Another step designs and writes them; you choose what each one is built on.

{menu(adapter, bad, option_sets)}
{before}{wrong}
Four kinds of question:
- "reaction": one to three sequences of R ids. In a sequence the product of a reaction is the start of the next one, and its LAST reaction has a
  trap (the tempting wrong product in brackets). The student is told what is done and must find the hidden products. Separate reactions are separate
  sequences. Add five or six fact ids (E, F, C, M, R01 ...) that fit the same chemistry, best first: one to three of them become traps too.
- "linked": one L id, a ready sequence. The student finds every hidden product and works an amount through all the steps, and no option warns
  him: THREE of the {BATCH}. It holds no facts and needs no more than its own HARD trap: give "facts": [].
- "two_routes": one W id. A sample is divided into two equal halves, each goes its own way with its own HARD trap, and one number joins both, so that
  a student who falls for either is wrong: the hardest kind we have, THREE of the {BATCH}. Take pairs whose two traps a good student would really fall
  for and that ask for different knowledge. "facts": [].
- "options": one O id, a ready set of four reactions under the question it answers. Every set that can be used is listed. Each option is a reaction of its own, and the student has to find the product of all four: the real
  questions of this kind are among the hardest. Choose the set whose traps good
  students really fall for; three HARD ones are better than two. All 8 real questions with several right options in which a reaction has to be
  worked out and then a property of its product were fully right for under 12 % of students; of those that only ask what forms, 5 of 6. So both kinds
  are good, the first a little surer. The option questions of
  one reply share at most one reaction with each other and ask for different things. No facts: give "facts": [].
{inorg_options.earlier(adapter, tried)}- A fact that names a hidden product of its own question, or the tempting wrong one, cannot be used, nor one that speaks of an element that is
  not in the question (iron beside a chromium sequence).

What makes them Advanced:
- Traps marked HARD, PROVEN are from real questions that fewer than one student in five got right: prefer them, each in new company, never as
  the real question. Then those marked HARD. Look for sequences in which a strong student really goes wrong. More traps are better. A fact is a trap too. A trap marked HARD and a fact without [easy]
  count 1, every other 0.5, and the traps of ONE "reaction" question must add up to at least 2.5. Among them is at least
  one HARD trap of a reaction or step: easy traps alone make a basic question. A fact that only adds points is worse than none.
- A fact marked PROVEN shows how many students got its whole real question right and wrong. Prefer those many answered WRONGLY and that state
  something students misjudge, never as the real question. Few right but few wrong means that they skipped it, which proves little.
- Think of the format too. In 122 real inorganic questions a number as the answer was fully right for 15 % of students (median), several right
  options for 11 %, one right option for 35 %, matching lists for 55 %. So the "reaction" ones too should suit a number, with
  enough products and facts for "how many of these six to eight ... are correct". One may suit "X and Y are, respectively," or matching
  lists: those hold no facts and need reaction traps worth 2.5 or more.
- Never use a fact that states what is formed or seen in one of its reactions, and none that only shares an element: the student must need the same
  chemistry for it as for the reactions. A "reaction" question needs no fact when its traps are worth 2.5 without: a loose fact spoils it.
- The parts of one question belong together: the same element, reagent or idea, so that one line of thought runs through it.
- A hidden product never stands elsewhere in its question: not as the start or product of another sequence, nor as a tempting wrong product
  printed there. All {BATCH} questions on different chemistry, three of them "linked", three "two_routes", three "options", one "reaction". Do not rebuild a real JEE question.

Return JSON: {{"questions": [{{"kind": "reaction", "sequences": [["R1", "R2"], ["R3"]], "facts": ["E040"], "why_hard": "one sentence"}},
  {{"kind": "linked", "sequence": "L1", "facts": [], "why_hard": "one sentence"}},
  {{"kind": "two_routes", "pair": "W1", "facts": [], "why_hard": "one sentence"}},
  {{"kind": "options", "set": "O1", "facts": [], "why_hard": "one sentence"}}]}}"""
    out = models.ask_json("picker", models.DESIGNER, "You set hard chemistry exam papers. Output JSON only.", prompt, temperature=0.9,
                          max_tokens=models.GEMINI3_DESIGN_CAP,
                          **({"reasoning_effort": models.GEMINI3_DESIGN_LEVEL} if models.GEMINI3_DESIGN_LEVEL else {}))
    good, why = [], []
    for p in out.get("questions") or []:
        if not isinstance(p, dict):
            continue
        facts = [i for i in p.get("facts") or [] if i in EX.POOL]
        p = {**p, "facts": facts}
        linked = p.get("kind") == "linked"
        if p.get("kind") == "two_routes":                  # run as a linked question from here on (inorg_linked.check and make)
            cand, problem = inorg_two.candidate(p, tried, bad)
            if problem:
                why.append(problem)
                print(f"    [pick] not usable: {problem[:140]}")
            else:
                cand["_why_hard"], cand["_total"] = str(p.get("why_hard") or ""), cand["_linked"]["weight"]
                good.append(("linked", cand))
            continue
        if p.get("kind") == "options":
            if p.get("set") in option_sets:
                p = {**p, "group": option_sets[p["set"]][0], "reactions": list(option_sets[p["set"]][1])}
            cand, problem = inorg_options.candidate(adapter, p, [*tried, *(c["edges"] for k, c in good if k == "options")], bad)
            if problem:
                why.append(problem)
                print(f"    [pick] not usable: {problem[:140]}")
            else:
                cand["_why_hard"] = str(p.get("why_hard") or "")
                good.append(("options", cand))
            continue
        cand, problem = linked_cand(p, tried, bad, used) if linked else reaction_cand(adapter, p, tried, bad)
        if problem:
            why.append(problem)
            print(f"    [pick] not usable: {problem[:140]}")
            continue
        # only a hidden product can be given away: a start is printed anyway
        products = cand["nodes"][1:] if linked else [e["to"] for e in cand["_path"]]
        traps = cand["_linked"]["traps"] if linked else cand["_traps"]
        species = [] if linked else [
            *cand["nodes"], *(t["wrong"] for t in traps), *(x for e in cand["_path"] for x in EX.formulas(str(IP._reaction(e))))]
        told = [] if linked else EX.belonging(EX.naming(facts, [*products, *(t["wrong"] for t in traps)]), cand["nodes"], species)
        cand["_why_hard"] = str(p.get("why_hard") or "")
        if linked:
            cand["_linked"]["exceptions"] = []        # no statements P, Q, R beside the amount (the author, 2027-01-02: loose, and real ones have none)
        else:
            cand["_exceptions"] = told
        cand["_total"] = (cand["_linked"]["weight"] if linked
                          else max(IQ.stated_weight(cand["_traps"]) + EX.worth(told[:3]), cand["_weight"]))        # all of them fit "X and Y are, respectively"
        if not linked and cand["_total"] < IQ.MIN_TOTAL:
            why.append(f"{cand['description']}: its traps and usable facts are worth {cand['_total']:g}, at least {IQ.MIN_TOTAL} are needed "
                       "(facts that name one of its hidden products, or speak of other elements, do not count)")
            print(f"    [pick] not usable: {why[-1][:140]}")
            continue
        if not any(t.get("hard") or t.get("source") and IP.level(t["source"]) != "easy" for t in traps):
            why.append(f"{cand['description']}: it lacks a HARD trap in its reactions")
            print(f"    [pick] not usable: {why[-1][:140]}")
            continue
        good.append(("linked" if linked else "reaction", cand))
    picks.refused = why
    return good


picks.refused = []


def next_pick(adapter, tried=(), bad=(), used=None):
    """The next (kind, candidate) Gemini picked, asking for a new batch when none is left; None when it gives nothing usable."""
    waiting = adapter.__dict__.setdefault("_picks", [])
    refused = []
    for _ in range(TRIES):
        while waiting:
            kind, cand = waiting.pop(0)
            if tuple(cand["edges"]) not in {tuple(t) for t in tried}:
                return kind, cand
        try:
            waiting.extend(picks(adapter, tried, bad, used, refused))
        except ValueError as e:
            print(f"    [pick] unusable reply: {str(e)[:120]}")
        refused = picks.refused
    return waiting.pop(0) if waiting else None
