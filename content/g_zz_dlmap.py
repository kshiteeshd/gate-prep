"""Digital Logic (6 modules x 5 chapters): moves every question group written for the first layout into its new chapter."""
from content import kit
from content import g_dl3  # noqa: F401  (registers the extra generators before the map runs)
from content.g_dl2 import (POS, BAR, SGN, COD, FLT, GAT, THM, CAN, UNI, XOR, KMP, DCP, PIE, QMC, HAZ, ADD, CLA, SUB, CMP, TIM,
                           MUX, DEC, ENC, MFN, ROM, LAT, JKT, REG, CNT, FSM)

BY_NAME = {   # generator function -> (new topic, new sub-topic)
    "n_base": (POS, "Base conversion"), "n_twos": (SGN, "Two's complement"), "n_ieee": (FLT, "IEEE 754"), "n_misc": (COD, "Number facts"),
    "d_gates": (GAT, "Gates"), "d_equiv": (THM, "Boolean identities"), "d_min": (CAN, "Minterms & functions"),
    "d_qm": (PIE, "Minimisation counts"), "d_qm_dc": (DCP, "Don't cares"),
    "c_adder": (CLA, "Adders"), "c_mux": (MUX, "MUX / Decoder"),
    "q_ff": (JKT, "Flip-flops"), "dl_arith": (SUB, "Adders & arithmetic circuits"), "dl_cost": (HAZ, "SOP cost from minimisation"), "q_cnt": (CNT, "Counters & registers"), "q_fsm": (FSM, "Timing & FSM"),
}
CURATED = {("Boolean Algebra & Minimization", "Concepts"): (THM, "Concepts"), ("Combinational Circuits", "Concepts"): (ADD, "Concepts"),
           ("Number Systems & Arithmetic", "Concepts"): (BAR, "Concepts"), ("Sequential Circuits", "Concepts"): (LAT, "Concepts")}
for g in kit.REG:
    if g["subject"] == "DL" and g["name"] in BY_NAME:
        g["topic"], g["sub"] = BY_NAME[g["name"]]
for g in kit.CUR:
    if g["subject"] == "DL" and (g["topic"], g["sub"]) in CURATED:
        g["topic"], g["sub"] = CURATED[(g["topic"], g["sub"])]


def _longer(f):
    def wrapped(r):
        q = f(r)
        e = q.get("expl", "")
        if len(e) < 60:
            ans = fmt_num(q) if q["qtype"] == "numerical" else "; ".join(q["answer"])
            q["expl"] = (e + " " if e else "") + "Therefore the required value is %s." % ans
        return q
    return wrapped


def fmt_num(q):
    return kit.fmt(q["numeric"])


for g in kit.REG:
    if g["subject"] == "DL" and not getattr(g["f"], "_longer", False):
        g["f"] = _longer(g["f"])
        g["f"]._longer = True
