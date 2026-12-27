"""Audit of the built Databases question pack: structure, explanations, duplicates, pool sizes per sub-chapter.
   usage: python tools/audit_dbms.py      (exit code 1 on any problem)"""
import collections
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import learn  # noqa: E402
from gate import syllabus  # noqa: E402

learn.load_all()
pack = [q for q in json.load(open(os.path.join(ROOT, "content", "pack.json"), encoding="utf-8")) if q["subject"] == "DBMS"]
errs = []
BRIEF = set(syllabus.TOPICS["DBMS"][:5] + syllabus.TOPICS["DBMS"][-5:])    # modules 1 and 14 are low priority


def E(q, m):
    errs.append("%s | %s | %s: %s" % (q["topic"], q["subtopic"], q["text"][:60].replace("\n", " "), m))


seen = collections.Counter()
for q in pack:
    if q["topic"] not in syllabus.TOPICS["DBMS"]:
        E(q, "unknown topic")
    if q["qtype"] == "numerical":
        if q.get("numeric") is None:
            E(q, "numerical without value")
    else:
        opts = q["options"]
        if len(set(opts)) != len(opts) or len(opts) < 4:
            E(q, "options not 4+ distinct")
        if not q["answer"] or any(a not in opts for a in q["answer"]):
            E(q, "answer not in options")
        if q["qtype"] == "single" and len(q["answer"]) != 1:
            E(q, "single with several answers")
    if len(q.get("expl", "")) < 25 and q["src"] not in ("pyq",) and not q["src"].startswith("GATE"):
        E(q, "explanation too short")
    blob = q["text"] + " ".join(q["options"]) + q.get("expl", "")
    if re.search(r"\bNone\b(?! of\b)|\{c\}|TODO|\bnan\b|\?\?", blob):
        E(q, "placeholder or artefact in text")
    seen[(q["text"], tuple(sorted(q["options"])))] += 1
for k, n in seen.items():
    if n > 1:
        errs.append("duplicate question x%d: %s" % (n, k[0][:60]))

# pool sizes per sub-chapter (lessons name the sub-topics whose questions they use)
by = collections.defaultdict(lambda: collections.Counter())
for q in pack:
    by[(q["topic"], q["subtopic"])][q["pool"]] += 1
topic_pool = collections.Counter()
for (t, s), c in by.items():
    topic_pool[t] += c["dpp"]
for l in learn.LESSONS:
    if l["subject"] != "DBMS":
        continue
    own = sum(by[(l["topic"], s)]["test"] + by[(l["topic"], s)]["dpp"] for s in l["subs"])
    dpp = sum(by[(l["topic"], s)]["dpp"] for s in l["subs"])
    tst = sum(by[(l["topic"], s)]["test"] for s in l["subs"])
    if own < 14 or dpp < 5 or tst < 6:
        errs.append("lesson %s: pool too small (test %d, dpp %d)" % (l["slug"], tst, dpp))
    missing = [s for s in l["subs"] if not by[(l["topic"], s)]]
    if missing:
        errs.append("lesson %s: sub-topics without questions: %s" % (l["slug"], missing))
for t in syllabus.TOPICS["DBMS"]:
    brief = t in BRIEF
    if topic_pool[t] < (10 if brief else 12):
        errs.append("topic %s has only %d practice questions" % (t, topic_pool[t]))

used = {s for l in learn.LESSONS if l["subject"] == "DBMS" for s in l["subs"]}
orphan = sorted({"%s | %s" % ts for ts in by if ts[1] not in used and not ts[1].startswith("GATE")})
print("DBMS questions:", len(pack), "| topics:", len(syllabus.TOPICS["DBMS"]), "| lessons:", sum(1 for l in learn.LESSONS if l["subject"] == "DBMS"))
for t in syllabus.TOPICS["DBMS"]:
    print("  %-30s dpp %4d  test %4d" % (t, topic_pool[t], sum(c["test"] for (tt, s), c in by.items() if tt == t)))
if orphan:
    print("sub-topics not used by any lesson:", orphan)
for e in errs[:60]:
    print("ERROR", e)
print("AUDIT:", "OK" if not errs else "%d problem(s)" % len(errs))
sys.exit(1 if errs else 0)
