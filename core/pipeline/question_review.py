"""
question_review.py — is the question itself right? (change 3, the author, 2027-01-01)

Every other check asks whether an answer matches our key, so a question built on a wrong fact or with missing data passed
them all (the 10 wrong questions of the 138 set: 10 of 10 "verified"). This one reads the finished question AND the facts
behind the key, before the ladder is paid for, and says what is wrong:

    false_fact     a fact or step the key rests on is not true chemistry        -> rewrite without that fact
    missing_data   something needed for the answer is not stated                -> state it
    contradiction  the stated data disagree, or describe something impossible   -> change the data
    ambiguous      two sensible readings give different answers                 -> reword
    old_question   the same idea as a stored real JEE question, details changed -> ask something else

problems() words each one as an instruction to the writer, so the subject's own retry loop rewrites the question and it is
reviewed again; remember() keeps them for later questions. A reviewer never confirms the key, and a fault whose quote is not in what it read is dropped.
"""

from __future__ import annotations

import glob
import json
import math
import os
import re
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from core import models

READS = 2                 # one read misses what another finds: Al(OH)3 was caught by one read of four (2027-01-01)
LESSONS_SHOWN = 20
FAULTS = {"false_fact": "do not use this fact or step: ask about something else",
          "missing_data": "state what is missing",
          "contradiction": "change the data so that they agree and describe something real",
          "ambiguous": "reword it so that it has exactly one reading",
          "old_question": "ask something different, not the same idea with other details"}
NEAREST, CLOSE = 3, 0.4    # real questions shown to the reviewer, and how close one must be (nearest_real): 10 of our 138 reach 0.4,
                          # real repeats 0.9
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LESSONS_PATH = os.path.join(_ROOT, "knowledge", "review_lessons.json")
_DIGITS = str.maketrans("₀₁₂₃₄₅₆₇₈₉⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻−", "01234567890123456789+--")
_STUB = re.compile(r"\[[^\]]*(image|scheme|figure|structure|diagram|graph|plot|table)[^\]]*\]", re.I)   # content not stored
_real: list = []          # [(id, text, tokens)]

_SYSTEM = """You are a careful JEE Advanced chemistry examiner. You are given a new question and the facts its answer key was
built from. Find out whether the QUESTION IS SOUND. Do not judge how hard it is, its style, or whether you like it.

Accept what NCERT and JEE papers accept: ideal behaviour, textbook VSEPR and hybridisation, standard reagents, and anything a
JEE student is expected to know. Work through these in order and write every one down.

1. "facts": EVERY numbered key fact, one entry each. First work out for yourself what the product, property or relation should
   be, then compare. Look at the whole molecule (can another group react, can the product react on by itself?), at every
   product the reaction gives, and at what the substance really is (a solid or a salt is not a small molecule). "ok" is false
   only if an examiner would call the chemistry wrong. Code did the arithmetic and the unit conversions: do not check them.
2. "needed": EVERY value, condition or assumption used to reach the answer: where the question states it (copy the words),
   "standard" if a JEE student always assumes it, or "missing".
3. "faults": what would make a fair examiner withdraw or correct the question:
   - "false_fact": a fact above is not ok.
   - "missing_data": something above is missing.
   - "contradiction": stated values disagree (redo the sums: do the parts add up to the whole?) or describe something
     impossible.
   - "ambiguous": two sensible readings give different answers, e.g. two products fit one description.
   - "old_question": only if REAL QUESTIONS are given: it asks the same thing in the same way as one of them, with only
     numbers or substances changed. A shared topic or format is not enough.
   "quote": the exact words at fault, copied from the question or the key facts. "why": one or two sentences.

Many questions are sound: then "faults" is empty. Never invent a fault.
Reply as JSON: {"facts": [{"n": 1, "should_be": "...", "ok": true}], "needed": [{"what": "...", "where": "..."}],
"faults": [{"fault": "...", "quote": "...", "why": "..."}]}"""


def _tokens(text: str) -> set:
    t = re.sub(r"[\\^_{}]", "", str(text).translate(_DIGITS))
    formulas = {f for f in re.findall(r"[A-Z\[(][A-Za-z0-9()\[\]]*", t) if re.search(r"[A-Z].*([A-Z]|\d)", f)}
    return formulas | {w for w in re.findall(r"[a-z]{5,}", t.lower())}


def _load_real() -> list:
    if not _real:
        for f in sorted(glob.glob(os.path.join(_ROOT, "data", "jee_advanced", "*.json"))
                        + glob.glob(os.path.join(_ROOT, "data", "jee_mains", "*.json"))):
            with open(f, encoding="utf-8") as fh:
                for q in json.load(fh)["questions"]:
                    text = str(q.get("question_text") or "")
                    if len(text) > 40 and not _STUB.search(text):
                        _real.append((q["id"], text, _tokens(text)))
    return _real


def nearest_real(stem: str, k: int = NEAREST) -> list:
    """[(id, text)] of the stored real JEE questions closest to the stem (shared rare words and formulas, 0 to 1), CLOSE or
    closer. The reviewer sees only these: shown distant ones, it invented matches."""
    real = _load_real()
    seen = Counter(t for _i, _t, toks in real for t in toks)
    mine = _tokens(stem)

    def score(toks):
        rare = lambda s: sum(math.log(len(real) / seen[t]) ** 2 for t in s if t in seen)
        return rare(mine & toks) / (math.sqrt(rare(mine) * rare(toks)) or 1)
    close = sorted(((score(toks), i, t) for i, t, toks in real), reverse=True)[:k]
    return [(i, t) for sc, i, t in close if sc >= CLOSE]


def key_facts(trace: list) -> str:
    """The engine's trace, one numbered line per fact or step."""
    return "\n".join(f"{n}. {t.get('src')} -> {t.get('dst')}: {t.get('formula')}; given {json.dumps(t.get('inputs'), ensure_ascii=False)}"
                     f"; result {json.dumps(t.get('outputs'), ensure_ascii=False)}" for n, t in enumerate(trace, 1))


def review(stem: str, trace: list, model: str) -> list:
    """[{"fault", "quote", "why"}] one reviewer found; [] when it calls the question sound. Raises when it cannot be reached
    or does not answer."""
    facts = key_facts(trace)
    near = "\n\n".join(f"({i}) {t[:900]}" for i, t in nearest_real(stem))
    out = models.ask_json("question_reviewer", model, _SYSTEM,
                          f"QUESTION:\n{stem}\n\nKEY FACTS:\n{facts}" + (f"\n\nREAL QUESTIONS:\n{near}" if near else ""),
                          temperature=1.0, reasoning_effort="medium")   # 1.0: Mistral takes no other
    read = _flat(stem + " " + facts)
    return [{"fault": f["fault"], "quote": str(f.get("quote")), "why": str(f.get("why"))} for f in out["faults"]
            if f.get("fault") in FAULTS and len(_flat(f.get("quote"))) >= 2 and _flat(f.get("quote")) in read]


def problems(stem: str, trace: list) -> list:
    """What is wrong with the question and how to fix it, for the writer's next draft; [] when every read calls it sound.
    Each reviewer reads it READS times, and one fault found in any read counts. A question that a reviewer never managed to
    read is not passed."""
    def ask(model):
        try:
            return review(stem, trace, model)
        except Exception as e:                       # noqa: BLE001
            return e
    with ThreadPoolExecutor(len(models.QUESTION_REVIEWERS) * READS) as ex:
        calls = {m: [ex.submit(ask, m) for _ in range(READS)] for m in models.QUESTION_REVIEWERS}
        reads = {m: [c.result() for c in cs] for m, cs in calls.items()}
    for m, got in reads.items():
        if all(isinstance(r, Exception) for r in got):
            return [f"not reviewed by {m}: {str(got[0])[:100]}"]
    faults = []
    for f in (f for got in reads.values() for r in got if isinstance(r, list) for f in r):
        a = _flat(f["quote"])                        # the same words, quoted longer or shorter by another read: once
        if not any(f["fault"] == g["fault"] and (a in _flat(g["quote"]) or _flat(g["quote"]) in a) for g in faults):
            faults.append(f)
    return [f"{f['fault'].replace('_', ' ')} at \"{f['quote'][:200]}\": {f['why']} Fix: {FAULTS[f['fault']]}"
            for f in faults]


def lessons(subject: str) -> list:
    """Mistakes found in earlier questions of the subject, newest last: [{"text", "species", "status"}]. status: auto (used
    until someone rejects it), approved (always shown) or rejected (never shown, never saved again); changed by hand in
    the file."""
    try:
        with open(LESSONS_PATH, encoding="utf-8") as f:
            return json.load(f).get(subject, [])
    except (OSError, ValueError):
        return []


def remember(subject: str, found: list, species: list) -> None:
    """Keep what the review found in a question on these species, so later questions are written knowing it. One lesson per
    kind of fault and species: every read words the same flaw differently."""
    from core.llm import write_json_atomic
    try:
        with open(LESSONS_PATH, encoding="utf-8") as f:
            saved = json.load(f)
    except (OSError, ValueError):
        saved = {}
    mine = saved.setdefault(subject, [])
    for p in found:
        m = re.match(r'([a-z ]+) at ".*": (.*) Fix: ', p, re.S)     # as problems() words a fault; "not reviewed" is none
        if m and not any(x["species"] == species and x["text"].startswith(m.group(1) + ":") for x in mine):
            mine.append({"text": f"{m.group(1)}: {m.group(2)}", "species": species, "status": "auto"})
    write_json_atomic(LESSONS_PATH, saved, ensure_ascii=False, indent=1)


def lessons_block(subject: str, species: list) -> str:
    """The prompt block for a designer or writer of a question on these species: the approved lessons, and the newest others
    about one of the species; "" when there are none."""
    known = lessons(subject)
    near = [x for x in known if x["status"] == "auto" and set(x["species"]) & set(species)][-LESSONS_SHOWN:]
    show = [x["text"] for x in known if x["status"] == "approved"] + [f"{' -> '.join(x['species'])}: {x['text']}" for x in near]
    return ("\nMISTAKES FOUND IN EARLIER QUESTIONS (do not make these or similar ones):\n"
            + "\n".join(f"- {x}" for x in show) + "\n") if show else ""


def _flat(text) -> str:
    return re.sub(r"[\W_]+", "", str(text or "").translate(_DIGITS)).lower()
