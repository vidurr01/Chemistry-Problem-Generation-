"""
The inorganic facts a question may state, and who approved them (knowledge/inorg_approved_facts.json).

    python tools/inorg_facts.py sync                      # add facts code computes that are not in the file, as pending
    python tools/inorg_facts.py list [pending|rejected|approved]
    python tools/inorg_facts.py set approved "CuO" spin --by "Vidur" --why "d9 in JEE books"

Nothing is askable until its status is "approved" (core/engine/inorganic/species.py). sync never changes a decision; a fact
whose computed value changed goes back to pending.
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from core.engine.base import EngineError                # noqa: E402
from core.engine.inorganic import properties as P       # noqa: E402
from core.engine.inorganic import species as S          # noqa: E402
from core.engine.inorganic import tables as T           # noqa: E402
from core.llm import write_json_atomic                  # noqa: E402
from core.pipeline import inorg_list as IL              # noqa: E402
from core.pipeline import inorg_products as IP          # noqa: E402


def computed() -> dict:
    """{(subject, kind): (value, [species it is used for])} for every species of the graph, the variants and the lists."""
    with open(os.path.join(ROOT, "knowledge", "reaction_graph_inorg.json"), encoding="utf-8") as f:
        g = json.load(f)
    edges = IP.with_naive(g["edges"]) + IP.variant_edges() + IP.trap_reactions()
    ids = {n["id"] for n in g["nodes"]} | {e["to"] for e in edges} | {e["naive"] for e in edges if e.get("naive")}
    out = {}

    def add(subject, kind, value, sid):
        have = out.setdefault((subject, kind), (value, []))
        if have[0] != value:
            raise ValueError(f"{subject} {kind}: {have[0]!r} from {have[1]} but {value!r} from {sid}")
        if sid not in have[1]:
            have[1].append(sid)
    for sid in sorted(ids):
        for j in S.judgements(sid, S.known(sid)).values():
            add(*j, sid)
    for s in dict.fromkeys(T.COMPLEXES + IL.EXTRA_COMPLEXES):
        try:
            d = P.complex_info(s)
        except EngineError:
            continue
        add(s, "shape", d["geometry"], s)
        add(s, "hybridisation", d["hybridisation"], s)
        add(s, "spin", S.spin_text(d["d_electrons"], d["unpaired"]), s)
    for s in dict.fromkeys(T.MOLECULES + IL.EXTRA_MOLECULES):
        try:
            d = P.vsepr(s, IL.CENTRAL.get(s))
        except EngineError:
            continue
        add(IL.subject(s), "shape", d["shape"], s)
        add(IL.subject(s), "hybridisation", d["hybridisation"], s)
        if d["polar"] is not None and not re.search(r"[+-]$", s):
            add(IL.subject(s), "polarity", "polar" if d["polar"] else "non-polar", s)
    for s in T.DIATOMICS:
        try:
            d = P.mo_diatomic(s)
        except EngineError:
            continue
        if d["bond_order"] > 0:
            add(IL.subject(s), "mo", S.mo_text(d["bond_order"], d["unpaired"]), s)
    return out


def sync(facts: dict) -> tuple:
    """(added, changed) as [(subject, kind)]; facts is changed in place."""
    added, changed = [], []
    for (subject, kind), (value, used) in sorted(computed().items()):
        rec = facts.setdefault(subject, {}).get(kind)
        if rec is None:
            facts[subject][kind] = {"value": value, "status": "pending", "by": "", "why": "", "used_for": used}
            added.append((subject, kind))
        elif rec["value"] != value:
            facts[subject][kind] = {"value": value, "status": "pending", "by": "",
                                    "why": f"was {rec['value']} ({rec['status']}); code now computes another value",
                                    "used_for": used}
            changed.append((subject, kind))
        else:
            rec["used_for"] = used
    return added, changed


def save(facts: dict, path=S.APPROVED_PATH) -> None:
    write_json_atomic(path, {"facts": {k: facts[k] for k in sorted(facts)}}, ensure_ascii=False, indent=1)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("sync")
    sub.add_parser("list").add_argument("status", nargs="?", default="pending")
    st = sub.add_parser("set")
    st.add_argument("status", choices=["approved", "pending", "rejected"])
    st.add_argument("subject")
    st.add_argument("kind")
    st.add_argument("--by", required=True)
    st.add_argument("--why", default="")
    a = ap.parse_args(argv)
    facts = S._load_approved()
    if a.cmd == "sync":
        added, changed = sync(facts)
        save(facts)
        print(f"{len(added)} added, {len(changed)} changed (pending)")
    elif a.cmd == "list":
        for s in sorted(facts):
            for k, r in facts[s].items():
                if r["status"] == a.status:
                    print(f"{s} | {k} | {r['value']} | {r['why']}")
    else:
        rec = facts.get(a.subject, {}).get(a.kind)
        if rec is None:
            print(f"no such fact: {a.subject} {a.kind} (run sync first)")
            return 1
        rec.update(status=a.status, by=a.by, why=a.why or rec["why"], date=datetime.date.today().isoformat())
        save(facts)
        print(f"{a.subject} {a.kind} = {rec['value']}: {a.status}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
