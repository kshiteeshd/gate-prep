"""CD (6 modules x 5 chapters): moves every question group written for the first layout into its new chapter."""
from content import kit
from content import g_cd2  # noqa: F401
from content.g_cd2 import (CPH, TRB, LEX, FAS, SYM, GPL, TRF, FFS, LL1, RDP, SRP, OPP, LR0, CLR, HIE, SDD, ATO, TSC, TYP, SCP,
                           IRP, TAC, BKP, RTE, PRM, BBL, LDO, DFL, LOP, CGR)

BY_NAME = {"lx_tokens": LEX, "lx_munch": LEX, "p_ff": FFS, "p_ll1": LL1, "p_lr": LR0, "sd_reduce": SRP, "sd_eval": SDD, "sd_amb": GPL,
           "ic_bb": BBL, "op_dag": LDO, "op_live": DFL, "ic_su": CGR, "ic_rt": RTE}
CURATED = {("Lexical Analysis", "Concepts"): LEX, ("Parsing (LL & LR)", "Concepts"): HIE, ("Syntax-Directed Translation", "Concepts"): ATO,
           ("Intermediate Code & Runtime", "Concepts"): RTE, ("Code Optimization & Data Flow", "Concepts"): DFL}
for g in kit.REG:
    if g["subject"] == "CD" and g["name"] in BY_NAME:
        g["topic"] = BY_NAME[g["name"]]
for g in kit.CUR:
    if g["subject"] == "CD" and (g["topic"], g["sub"]) in CURATED:
        g["topic"] = CURATED[(g["topic"], g["sub"])]


def _longer(f):
    def wrapped(r):
        q = f(r)
        q["text"] = q["text"].replace("{c}", "{ c }")
        q["expl"] = q.get("expl", "").replace("{c}", "{ c }")
        e = q.get("expl", "")
        if len(e) < 60:
            ans = kit.fmt(q["numeric"]) if q["qtype"] == "numerical" else "; ".join(q["answer"])
            q["expl"] = (e + " " if e else "") + "Therefore the required value is %s." % ans
        return q
    return wrapped


for g in kit.REG:
    if g["subject"] == "CD" and not getattr(g["f"], "_longer", False):
        g["f"] = _longer(g["f"])
        g["f"]._longer = True
