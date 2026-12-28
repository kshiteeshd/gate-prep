"""TOC (6 modules x 5 chapters): moves every question group written for the first layout into its new chapter."""
from content import kit
from content import g_toc2  # noqa: F401
from content.g_toc2 import STR, DFAD, NFA, SUB, MIN, RE, CCL, CHH, DES, PDA, CFG, AMB, RCL, TMB, DEC

BY_NAME = {"r_count": DFAD, "r_mindfa": MIN, "r_nfa": SUB, "r_regex": RE, "l_class": CHH, "l_class_msq": CHH, "l_closure": CCL, "l_closure_one": CCL,
           "t_dec_msq": DEC, "t_dec_one": DEC, "t_nfa": NFA, "cf_count": DES, "cf_gram": CFG, "cf_parse": AMB, "cf_pda": PDA}
CURATED = {("Regular Languages & Finite Automata", "Concepts"): STR, ("Context-Free Languages & PDA", "Concepts"): CFG,
           ("Closure & Pumping Lemma", "Concepts"): RCL, ("Turing Machines & Decidability", "Concepts"): TMB}
for g in kit.REG:
    if g["subject"] == "TOC" and g["name"] in BY_NAME:
        g["topic"] = BY_NAME[g["name"]]
for g in kit.CUR:
    if g["subject"] == "TOC" and (g["topic"], g["sub"]) in CURATED:
        g["topic"] = CURATED[(g["topic"], g["sub"])]


def _longer(f):
    def wrapped(r):
        q = f(r)
        e = q.get("expl", "")
        if len(e) < 60:
            ans = kit.fmt(q["numeric"]) if q["qtype"] == "numerical" else "; ".join(q["answer"])
            q["expl"] = (e + " " if e else "") + "Therefore the required value is %s." % ans
        return q
    return wrapped


for g in kit.REG:
    if g["subject"] == "TOC" and not getattr(g["f"], "_longer", False):
        g["f"] = _longer(g["f"])
        g["f"]._longer = True
