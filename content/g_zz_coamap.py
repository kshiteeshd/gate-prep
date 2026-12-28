"""COA (8 modules x 5 chapters): moves every question group written for the first layout into its new chapter."""
from content import kit
from content import g_coa2  # noqa: F401
from content.g_coa2 import (ORG, CYC, PRF, AMD, ADW, FMT, ADM, EXP, RSC, STK, DPT, HWC, MIC, MFM, SCM, PLF, STR, DAT, CTL, PPF,
                            HIE, MAP, AMT, REP, MLC, MEM, INT, VMM, TLB, DSK, PIO, ITR, DMA, BUS, IOP, BTH, DIV, ILP, FLY, COH)

BY_NAME = {   # generator function -> (new topic, same sub-topic)
    "i_enc": FMT, "i_expand": EXP, "i_addr": ADM, "i_endian": ADW, "p_cpi": PRF, "d_micro": MFM,
    "pl_hazard": DAT, "pl_speed": PLF, "pl_dep": PPF, "m_cachebits": MAP, "m_sim": REP, "m_amat": AMT, "m_mem": MEM,
    "o_io": PIO, "io2": DMA,
}
CURATED = {("Instruction Formats & Addressing Modes", "Concepts"): RSC, ("Datapath & Control Unit", "Concepts"): HWC,
           ("Pipelining", "Concepts"): STR, ("Cache & Memory Hierarchy", "Concepts"): HIE, ("I/O, Interrupts & DMA", "Concepts"): ITR}
for g in kit.REG:
    if g["subject"] == "COA" and g["name"] in BY_NAME:
        g["topic"] = BY_NAME[g["name"]]
for g in kit.CUR:
    if g["subject"] == "COA" and (g["topic"], g["sub"]) in CURATED:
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
    if g["subject"] == "COA" and not getattr(g["f"], "_longer", False):
        g["f"] = _longer(g["f"])
        g["f"]._longer = True
