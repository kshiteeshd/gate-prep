"""Operating Systems · Module 3 generators: CPU scheduling (every answer is simulated by content.oslib)."""
import math
from fractions import Fraction

from content import oslib as O
from content.kit import *

S = "OS"
T_FUND, T_FSS, T_PRR, T_MLQ, T_RT = "Scheduling Fundamentals", "FCFS, SJF & SRTF", "Priority & Round Robin", "Multilevel Queues & MLFQ", "Burst Cycles, I/O & Real-Time Scheduling"


def tbl(ps, prio=False):
    head = "Process  Arrival  Burst" + ("  Priority" if prio else "")
    rows = ["P%-7d %-8d %-6d" % p[:3] + (("  %d" % p[3]) if prio else "") for p in ps]
    return "```\n" + head + "\n" + "\n".join(r.rstrip() for r in rows) + "\n```"


def mk(r, n, maxat=6, maxbt=9, prio=False):
    ps = []
    for i in range(n):
        ps.append((i + 1, r.randint(0, maxat), r.randint(1, maxbt)) + ((r.randint(1, 5),) if prio else ()))
    return ps


def ask(r, ps, ct, text, what, tol=0.01, as_mcq=None):
    """what: 'wt' | 'tat' | 'ct_last' | 'ct_k' | 'rt' ; produces a NAT (or MCQ) question with explanation."""
    wt, tat = O.metrics(ps, ct)
    cts = "Completion times: " + ", ".join("P%d = %d" % (p, ct[p]) for p in sorted(ct)) + ". "
    if what == "wt":
        v = round(float(Fraction(sum(wt), len(ps))), 2)
        ex = cts + "Waiting time = CT − AT − BT = %s → average %s." % (wt, fmt(v))
    elif what == "tat":
        v = round(float(Fraction(sum(tat), len(ps))), 2)
        ex = cts + "Turnaround = CT − AT = %s → average %s." % (tat, fmt(v))
    elif what == "max_wt":
        v = max(wt)
        ex = cts + "Waiting times = CT − AT − BT = %s; the maximum is %d." % (wt, v)
    else:
        raise ValueError(what)
    if as_mcq:
        return mcq(r, text, v, near(r, v) + [round(v + 0.5, 2), round(v - 0.5, 2)], ex)
    return nat(r, text, v, ex, tol=0 if what == "max_wt" else tol)


# ================================================================================================ timing formulas
@gen(S, T_FUND, "Timing formulas", n=60, diff="easy")
def tf_basic(r):
    at, bt = r.randint(0, 8), r.randint(2, 12)
    wait = r.randint(0, 15)
    ct = at + bt + wait
    kind = r.choice(["wt", "tat", "ct", "rt"])
    if kind == "wt":
        return nat(r, "A process arrives at time %d, needs %d ms of CPU and completes at time %d (no I/O). What is its waiting time?" % (at, bt, ct), wait, "WT = CT − AT − BT = %d − %d − %d = %d." % (ct, at, bt, wait))
    if kind == "tat":
        return nat(r, "A process arrives at time %d, needs %d ms of CPU and has a waiting time of %d ms (no I/O). What is its turnaround time?" % (at, bt, wait), bt + wait, "TAT = BT + WT = %d + %d = %d." % (bt, wait, bt + wait))
    if kind == "ct":
        return nat(r, "A process arrives at time %d, needs %d ms of CPU and has a turnaround time of %d ms. At what time does it complete?" % (at, bt, bt + wait), ct, "CT = AT + TAT = %d + %d = %d." % (at, bt + wait, ct))
    first = at + r.randint(0, 6)
    return nat(r, "A process arrives at time %d and first receives the CPU at time %d. It later completes at time %d after total CPU time %d. What is its response time?" % (at, first, max(ct, first + bt), bt), first - at, "Response time = first run − arrival = %d − %d = %d." % (first, at, first - at))


@gen(S, T_FUND, "Timing formulas", n=50, diff="medium")
def tf_chart(r):
    n = r.randint(3, 4)
    ps = mk(r, n, 5, 8)
    ct = O.fcfs(ps)
    k = r.choice(["util", "thr", "idle", "wt"])
    end = max(ct.values())
    busy = sum(p[2] for p in ps)
    if k == "util":
        return nat(r, "Processes are scheduled FCFS:\n" + tbl(ps) + "\nWhat is the CPU utilisation (percent) from time 0 to the completion of the last process? (up to 2 decimals)", round(busy / end * 100, 2),
                   "Busy time = sum of bursts = %d; elapsed = %d; utilisation = %s%%." % (busy, end, fmt(round(busy / end * 100, 2))), tol=0.01)
    if k == "thr":
        return nat(r, "Processes are scheduled FCFS:\n" + tbl(ps) + "\nWhat is the throughput in processes per unit time from 0 to the last completion? (up to 3 decimals)", round(n / end, 3),
                   "Throughput = %d processes / %d time units = %s." % (n, end, fmt(round(n / end, 3))), tol=0.001)
    if k == "idle":
        return nat(r, "Processes are scheduled FCFS:\n" + tbl(ps) + "\nFor how many time units is the CPU idle between time 0 and the last completion?", end - busy,
                   "Elapsed time %d minus busy time %d gives the idle time %d." % (end, busy, end - busy))
    return ask(r, ps, ct, "Processes are scheduled FCFS:\n" + tbl(ps) + "\nWhat is the average waiting time? (up to 2 decimals)", "wt")


# ================================================================================================ FCFS
@gen(S, T_FSS, "FCFS", n=60, diff="easy")
def fcfs_q(r):
    ps = mk(r, r.randint(3, 5), 6, 10)
    ct = O.fcfs(ps)
    what = r.choice(["wt", "tat", "max_wt"])
    qtext = {"wt": "What is the average waiting time? (up to 2 decimals)", "tat": "What is the average turnaround time? (up to 2 decimals)", "max_wt": "What is the largest waiting time of any process?"}[what]
    return ask(r, ps, ct, "FCFS scheduling (ties in arrival: lower process number first).\n" + tbl(ps) + "\n" + qtext, what)


@gen(S, T_FSS, "FCFS", n=30, diff="medium")
def fcfs_order(r):
    n = r.randint(3, 5)
    bt = [r.randint(2, 14) for _ in range(n)]
    asc = sorted(bt)
    def avgw(order):
        t, w = 0, []
        for b in order:
            w.append(t); t += b
        return Fraction(sum(w), len(w))
    kind = r.choice(["best", "worst", "gap"])
    if kind == "gap":
        v = float(avgw(bt)) - float(avgw(asc))
        return nat(r, "Jobs with CPU bursts %s ms arrive together at time 0 in the given order and are served FCFS. By how much does the average waiting time exceed that of the best possible order? (up to 2 decimals)" % bt, round(v, 2),
                   "Given order: %s; shortest-first order %s gives %s. Difference = %s − %s = %s." % (fmt(round(float(avgw(bt)), 3)), asc, fmt(round(float(avgw(asc)), 3)), fmt(round(float(avgw(bt)), 3)), fmt(round(float(avgw(asc)), 3)), fmt(round(v, 2))), tol=0.01)
    order = asc if kind == "best" else sorted(bt, reverse=True)
    v = round(float(avgw(order)), 2)
    return nat(r, "Jobs with CPU bursts %s ms arrive together at time 0. If the jobs are served FCFS in the %s possible order for average waiting time, what is that average waiting time? (up to 2 decimals)" % (bt, "best" if kind == "best" else "worst"), v,
               "The %s order is %s; waiting times are the prefix sums, giving an average of %s." % ("shortest-first" if kind == "best" else "longest-first", order, fmt(v)), tol=0.01)


# ================================================================================================ SJF
@gen(S, T_FSS, "SJF", n=70, diff="medium")
def sjf_q(r):
    ps = mk(r, r.randint(4, 5), 6, 9)
    ct = O.sjf_np(ps)
    what = r.choice(["wt", "tat", "wt"])
    qt = {"wt": "What is the average waiting time? (up to 2 decimals)", "tat": "What is the average turnaround time? (up to 2 decimals)"}[what]
    return ask(r, ps, ct, "Non-preemptive SJF (ties: earlier arrival, then lower process number).\n" + tbl(ps) + "\n" + qt, what, as_mcq=r.random() < 0.4)


@gen(S, T_FSS, "SJF", n=40, diff="medium")
def sjf_order(r):
    ps = mk(r, r.randint(4, 5), 6, 9)
    ct = O.sjf_np(ps)
    order = [p for p, _ in sorted(ct.items(), key=lambda x: x[1])]
    k = r.randint(1, len(ps) - 1)
    return mcq(r, "Non-preemptive SJF (ties: earlier arrival, then lower process number).\n" + tbl(ps) + "\nWhich process runs %s?" % ["", "second", "third", "fourth", "fifth"][k], "P%d" % order[k], ["P%d" % p[0] for p in ps if p[0] != order[k]],
               "Order of execution: %s. The %s one is P%d." % (", ".join("P%d" % p for p in order), ["", "second", "third", "fourth", "fifth"][k], order[k]))


@gen(S, T_FSS, "SJF", n=25, diff="medium")
def sjf_predict(r):
    a = r.choice([0.25, 0.5, 0.75])
    t0 = r.choice([8, 10, 12, 16])
    bursts = [r.choice([2, 4, 6, 8, 10, 12]) for _ in range(r.randint(2, 4))]
    tau = t0
    steps = []
    for b in bursts:
        tau = a * b + (1 - a) * tau
        steps.append(tau)
    return nat(r, "The next CPU burst is predicted by exponential averaging τ(n+1) = α·t(n) + (1 − α)·τ(n) with α = %g and initial prediction τ(0) = %d ms. The actual bursts so far are %s ms. What is the prediction for the next burst? (up to 2 decimals)" % (a, t0, bursts), round(tau, 2),
               "Apply the formula after each burst: " + " → ".join(fmt(round(x, 3)) for x in steps) + ". The prediction is %s ms." % fmt(round(tau, 2)), tol=0.01)


# ================================================================================================ SRTF
@gen(S, T_FSS, "SRTF", n=80, diff="hard", marks=2)
def srtf_q(r):
    ps = mk(r, r.randint(4, 5), 5, 8)
    ct = O.srtf(ps)
    what = r.choice(["tat", "wt", "wt"])
    qt = {"wt": "What is the average waiting time? (up to 2 decimals)", "tat": "What is the average turnaround time? (up to 2 decimals)"}[what]
    return ask(r, ps, ct, "Shortest remaining time first (preemptive). A running process is preempted only when a newly arrived process has a strictly smaller remaining time; other ties favour the earlier arrival, then the lower process number.\n" + tbl(ps) + "\n" + qt, what)


@gen(S, T_FSS, "SRTF", n=40, diff="hard", marks=2)
def srtf_misc(r):
    ps = mk(r, r.randint(4, 5), 5, 8)
    ct = O.srtf(ps)
    kind = r.choice(["last", "first", "which"])
    if kind == "last":
        return nat(r, "Under SRTF (ties: earlier arrival, then lower process number) the processes below run on one CPU.\n" + tbl(ps) + "\nAt what time does the last process complete?", max(ct.values()), "Completion times: %s. The CPU is busy whenever work is available, so the last completion is %d." % (dict(sorted(ct.items())), max(ct.values())))
    if kind == "which":
        p = r.choice(ps)
        return nat(r, "Under SRTF (ties: earlier arrival, then lower process number) the processes below run on one CPU.\n" + tbl(ps) + "\nAt what time does process P%d complete?" % p[0], ct[p[0]], "Completion times: %s." % dict(sorted(ct.items())))
    # preemptions of the first process
    return nat(r, "Under SRTF (ties: earlier arrival, then lower process number) the processes below run on one CPU.\n" + tbl(ps) + "\nWhat is the average turnaround time of the processes that complete first and last, i.e. (TAT of the earliest-finishing + TAT of the latest-finishing) / 2? (up to 2 decimals)",
               round((min(ct[p[0]] - p[1] for p in ps if ct[p[0]] == min(ct.values())) + max(ct[p[0]] - p[1] for p in ps if ct[p[0]] == max(ct.values()))) / 2, 2),
               "Completion times: %s; the earliest finisher and the latest finisher are read from them and averaged." % dict(sorted(ct.items())), tol=0.01)


# ================================================================================================ Priority
@gen(S, T_PRR, "Priority scheduling", n=70, diff="medium")
def pr_q(r):
    ps = mk(r, r.randint(4, 5), 6, 8, prio=True)
    pre = r.random() < 0.5
    high = r.random() < 0.25          # larger number = higher priority
    use = [(p[0], p[1], p[2], -p[3] if high else p[3]) for p in ps]
    ct = O.prio_pre(use) if pre else O.prio_np(use)
    what = r.choice(["wt", "tat"])
    qt = {"wt": "What is the average waiting time? (up to 2 decimals)", "tat": "What is the average turnaround time? (up to 2 decimals)"}[what]
    rule = "A LARGER number means a HIGHER priority" if high else "A SMALLER number means a HIGHER priority"
    return ask(r, ps, ct, "%s priority scheduling. %s; ties: earlier arrival, then lower process number.\n" % ("Preemptive" if pre else "Non-preemptive", rule) + tbl(ps, True) + "\n" + qt, what)


@gen(S, T_PRR, "Priority scheduling", n=30, diff="easy")
def pr_aging(r):
    start, every, tgt = r.choice([127, 100, 50, 31]), r.choice([5, 10, 15, 20]), r.choice([0, 10, 20])
    if start <= tgt:
        raise Skip()
    return nat(r, "Under aging, the priority number of a waiting process is decreased by 1 every %d ms (a smaller number means a higher priority). A process enters with priority %d. After how many ms of continuous waiting does it reach priority %d?" % (every, start, tgt), (start - tgt) * every,
               "It must improve by %d − %d = %d steps of %d ms each: %d ms." % (start, tgt, start - tgt, every, (start - tgt) * every))


# ================================================================================================ Round robin
@gen(S, T_PRR, "Round Robin", n=80, diff="hard", marks=2)
def rr_q(r):
    ps = mk(r, r.randint(3, 5), 5, 9)
    q = r.choice([2, 3, 4])
    ct = O.rr(ps, q)
    what = r.choice(["wt", "tat", "wt"])
    qt = {"wt": "What is the average waiting time? (up to 2 decimals)", "tat": "What is the average turnaround time? (up to 2 decimals)"}[what]
    return ask(r, ps, ct, "Round robin with time quantum %d. If a process arrives at the instant another one is preempted, the new arrival is queued first.\n" % q + tbl(ps) + "\n" + qt, what)


@gen(S, T_PRR, "Round Robin", n=50, diff="medium")
def rr_misc(r):
    ps = mk(r, r.randint(3, 5), 4, 9)
    q = r.choice([2, 3, 4, 5])
    g = O.rr_slices(ps, q)
    ct = O.rr(ps, q)
    kind = r.choice(["resp", "which", "slices", "ct"])
    if kind == "resp":
        first = {}
        for p, s, e in g:
            first.setdefault(p, s)
        rts = [first[p[0]] - p[1] for p in ps]
        v = round(sum(rts) / len(rts), 2)
        return nat(r, "Round robin with quantum %d (arrivals are queued before a preempted process).\n" % q + tbl(ps) + "\nWhat is the average response time? (up to 2 decimals)", v,
                   "First start times: %s; response = start − arrival = %s; average %s." % ({p: first[p] for p in sorted(first)}, rts, fmt(v)), tol=0.01)
    if kind == "slices":
        return nat(r, "Round robin with quantum %d (arrivals are queued before a preempted process).\n" % q + tbl(ps) + "\nHow many separate CPU slices (entries in the Gantt chart) are there altogether?", len(g),
                   "Gantt chart: %s." % ", ".join("P%d[%d–%d]" % x for x in g) + " That is %d slices." % len(g))
    if kind == "which":
        k = r.randint(0, len(g) - 1)
        return mcq(r, "Round robin with quantum %d (arrivals are queued before a preempted process).\n" % q + tbl(ps) + "\nWhich process occupies the CPU in the slice that starts at time %d?" % g[k][1], "P%d" % g[k][0], ["P%d" % p[0] for p in ps if p[0] != g[k][0]],
                   "Gantt chart: %s." % ", ".join("P%d[%d–%d]" % x for x in g))
    p = r.choice(ps)
    return nat(r, "Round robin with quantum %d (arrivals are queued before a preempted process).\n" % q + tbl(ps) + "\nAt what time does P%d complete?" % p[0], ct[p[0]], "Gantt chart: %s. P%d completes at %d." % (", ".join("P%d[%d–%d]" % x for x in g), p[0], ct[p[0]]))


@gen(S, T_PRR, "Round Robin", n=30, diff="medium")
def rr_zero(r):
    n = r.randint(3, 5)
    bt = [r.randint(3, 15) for _ in range(n)]
    q = r.choice([2, 3, 4, 5])
    ps = [(i + 1, 0, b) for i, b in enumerate(bt)]
    ct = O.rr(ps, q)
    k = r.randrange(n)
    return nat(r, "%d processes arrive at time 0 in the order P1, P2, … with CPU bursts %s ms. Round robin with quantum %d ms is used (context-switch time is ignored). At what time does P%d finish?" % (n, bt, q, k + 1), ct[k + 1],
               "Gantt chart: %s. P%d finishes at %d." % (", ".join("P%d[%d–%d]" % x for x in O.rr_slices(ps, q)), k + 1, ct[k + 1]))


@gen(S, T_PRR, "Quantum & overhead", n=40, diff="medium")
def qo_q(r):
    n, s = r.randint(3, 10), r.choice([0.5, 1, 2])
    kind = r.choice(["wait", "choose", "eff90"])
    if kind == "wait":
        q = r.choice([4, 5, 10, 20])
        return nat(r, "%d CPU-bound processes share a CPU by round robin with quantum %d ms; a context switch costs %g ms. What is the longest time (ms) a ready process can wait before it next gets the CPU?" % (n, q, s), (n - 1) * (q + s),
                   "At most the other %d processes run first, each for a quantum plus a switch: (n − 1)(q + s) = %d × %g = %s ms." % (n - 1, n - 1, q + s, fmt((n - 1) * (q + s))), tol=0.01)
    if kind == "choose":
        R = r.choice([50, 80, 100, 120])
        qmax = math.floor(R / (n - 1) - s)
        if qmax < 1:
            raise Skip()
        return nat(r, "%d CPU-bound processes share the CPU by round robin and a context switch costs %g ms. The worst-case wait before a process's next turn must not exceed %d ms. What is the largest integer quantum (ms) that satisfies this?" % (n, s, R), qmax,
                   "(n − 1)(q + s) ≤ R gives q ≤ R/(n − 1) − s = %s − %g = %s, so the largest integer is %d." % (fmt(round(R / (n - 1), 3)), s, fmt(round(R / (n - 1) - s, 3)), qmax))
    return nat(r, "With a context-switch time of %g ms, what is the smallest integer time quantum (ms) that keeps the switching overhead at or below 10%% of the total (overhead = s/(q + s))?" % s, math.ceil(9 * s),
               "s/(q + s) ≤ 0.1 gives q ≥ 9s = %s ms, so the smallest integer is %d." % (fmt(9 * s), math.ceil(9 * s)))


# ================================================================================================ Multilevel queues
@gen(S, T_MLQ, "Multilevel queue", n=50, diff="hard", marks=2)
def mlq_q(r):
    n = r.randint(3, 5)
    ps = [(i + 1, r.randint(0, 5), r.randint(2, 7), r.choice([1, 2])) for i in range(n)]
    if len({p[3] for p in ps}) < 2:
        raise Skip()
    q = r.choice([2, 3])
    ct = O.mlq2(ps, q)
    k = r.choice(ps)
    kind = r.choice(["ct", "last"])
    text = "A system has two queues with fixed priority between them: queue 1 (higher priority) uses round robin with quantum %d, queue 2 uses FCFS. A queue-1 arrival preempts a queue-2 process, which resumes first in its queue later. Process, arrival, burst and queue:\n```\n%s\n```" % (
        q, "\n".join("P%d  arrival %d  burst %d  queue %d" % p for p in ps))
    expl = "Queue-1 processes run first; queue 2 runs only when queue 1 is empty. Completion times: %s." % dict(sorted(ct.items()))
    if kind == "ct":
        return nat(r, text + "\nAt what time does P%d complete?" % k[0], ct[k[0]], expl)
    return nat(r, text + "\nAt what time does the last process complete?", max(ct.values()), expl)


@gen(S, T_MLQ, "Multilevel queue", n=30, diff="easy")
def mlq_share(r):
    fg, tot = r.choice([60, 70, 75, 80, 90]), r.choice([50, 100, 200, 500])
    return nat(r, "A multilevel queue scheduler gives the foreground queue %d%% of the CPU time and the background queue the rest. In a %d ms period, how many ms does the background queue receive?" % (fg, tot), tot * (100 - fg) / 100,
               "Background share = 100%% − %d%% = %d%% of %d ms = %s ms." % (fg, 100 - fg, tot, fmt(tot * (100 - fg) / 100)), tol=0.01)


# ================================================================================================ MLFQ
@gen(S, T_MLQ, "MLFQ", n=80, diff="hard", marks=2)
def mlfq_q(r):
    n = r.randint(3, 4)
    ps = [(i + 1, r.randint(0, 4), r.randint(2, 12)) for i in range(n)]
    q0, q1 = r.choice([(2, 4), (2, 6), (3, 6), (4, 8)])
    ct, g = O.mlfq(ps, [q0, q1, None])
    k = r.choice(ps)
    kind = r.choice(["ct", "last", "wt"])
    text = "A multilevel feedback queue has three levels: Q0 round robin with quantum %d, Q1 round robin with quantum %d, Q2 FCFS. New processes enter Q0; a process that uses its entire quantum without finishing moves to the tail of the next queue; a lower queue runs only when all higher queues are empty; a process preempted by an arrival in a higher queue goes to the tail of its own queue. Processes:\n" % (q0, q1) + tbl(ps)
    expl = "Gantt chart: %s. Completion times: %s." % (", ".join("P%d[%d–%d]" % x for x in g), dict(sorted(ct.items())))
    if kind == "ct":
        return nat(r, text + "\nAt what time does P%d complete?" % k[0], ct[k[0]], expl)
    if kind == "last":
        return nat(r, text + "\nAt what time does the last process complete?", max(ct.values()), expl)
    wt, _ = O.metrics(ps, ct)
    v = round(sum(wt) / len(wt), 2)
    return nat(r, text + "\nWhat is the average waiting time? (up to 2 decimals)", v, expl + " Waiting = CT − AT − BT = %s → average %s." % (wt, fmt(v)), tol=0.01)


@gen(S, T_MLQ, "MLFQ", n=40, diff="medium")
def mlfq_time(r):
    q0, q1 = r.choice([(4, 8), (8, 16), (2, 6), (5, 10)])
    b = r.randint(q0 + q1 + 1, 4 * (q0 + q1))
    return nat(r, "A process needing %d ms of CPU runs alone in a feedback queue system with Q0 quantum %d ms, Q1 quantum %d ms and Q2 FCFS. How many ms does it execute in Q2?" % (b, q0, q1), b - q0 - q1,
               "It uses %d ms in Q0 and %d ms in Q1 (full quanta), leaving %d − %d − %d = %d ms for Q2." % (q0, q1, b, q0, q1, b - q0 - q1))


# ================================================================================================ CPU and I/O
@gen(S, T_RT, "CPU and I/O bursts", n=70, diff="hard", marks=2)
def io_q(r):
    n = r.randint(2, 3)
    ps = []
    for i in range(n):
        k = r.randint(1, 2)
        bursts = []
        for j in range(k):
            bursts += [r.randint(1, 5), r.randint(1, 6)]
        bursts.append(r.randint(1, 5))
        ps.append((i + 1, r.randint(0, 3), bursts))
    ct = O.cpuio_fcfs(ps)
    cpu = sum(sum(b[0::2]) for _, _, b in ps)
    desc = "\n".join("P%d  arrives at %d  bursts (CPU, I/O, CPU, …): %s" % (p, a, ", ".join(str(x) for x in b)) for p, a, b in ps)
    base = "FCFS CPU scheduling on one CPU; every process uses its own I/O device, so I/O bursts of different processes overlap. A process returning from I/O joins the tail of the ready queue; simultaneous arrivals and I/O completions are queued in process-number order.\n```\n%s\n```\n" % desc
    kind = r.choice(["last", "util", "ct"])
    expl = "Completion times: %s; total CPU work = %d." % (dict(sorted(ct.items())), cpu)
    if kind == "last":
        return nat(r, base + "At what time does the last process finish?", max(ct.values()), expl)
    if kind == "util":
        v = round(cpu / max(ct.values()) * 100, 2)
        return nat(r, base + "What is the CPU utilisation (percent) from time 0 to the last completion? (up to 2 decimals)", v, expl + " Utilisation = %d/%d = %s%%." % (cpu, max(ct.values()), fmt(v)), tol=0.01)
    p = r.choice(ps)
    return nat(r, base + "At what time does P%d finish?" % p[0], ct[p[0]], expl)


# ================================================================================================ Real-time
def rm_bound(n):
    return n * (2 ** (1 / n) - 1)


@gen(S, T_RT, "Real-time scheduling", n=90, diff="medium", marks=2)
def rt_q(r):
    n = r.randint(2, 4)
    T = [r.choice([4, 5, 6, 8, 10, 12, 15, 20]) for _ in range(n)]
    C = [r.randint(1, max(1, T[i] // 2)) for i in range(n)]
    tasks = list(zip(C, T))
    U = sum(Fraction(c, t) for c, t in tasks)
    text = "Periodic tasks (execution time C, period T; deadline = period): %s." % ", ".join("(%d, %d)" % x for x in tasks)
    kind = r.choice(["util", "edf", "rm_bound", "hyper", "rm_sim"])
    if kind == "util":
        return nat(r, text + " What is the total CPU utilisation? (up to 3 decimals)", round(float(U), 3), "U = Σ C/T = %s = %s." % (" + ".join("%d/%d" % x for x in tasks), fmt(round(float(U), 3))), tol=0.001)
    if kind == "edf":
        ok = U <= 1
        return mcq(r, text + " Can these tasks be scheduled by EDF on one CPU so that all deadlines are met?", "Yes" if ok else "No", ["No" if ok else "Yes", "Only with RM", "Cannot be decided without simulation"],
                   "EDF is optimal on a uniprocessor: a set is schedulable iff U ≤ 1. Here U = %s %s 1." % (fmt(round(float(U), 3)), "≤" if ok else ">"))
    if kind == "rm_bound":
        b = rm_bound(n)
        suff = float(U) <= b
        ans = "Yes, guaranteed" if suff else ("No (U > 1)" if U > 1 else "Not guaranteed by the bound")
        return mcq(r, text + " Using only the Liu–Layland utilisation bound n(2^(1/n) − 1), what can be concluded about RM schedulability?", ans, [x for x in ["Yes, guaranteed", "No (U > 1)", "Not guaranteed by the bound", "Always fails"] if x != ans],
                   "n = %d gives the bound %s; U = %s. %s" % (n, fmt(round(b, 4)), fmt(round(float(U), 4)), "U is within the bound, so RM is guaranteed to work." if suff else ("U exceeds 1, so no algorithm can succeed." if U > 1 else "U is above the bound but at most 1: the bound is only sufficient, so nothing is guaranteed (simulation needed).")))
    if kind == "hyper":
        H = math.lcm(*T)
        return nat(r, "Periodic tasks have periods %s ms. What is the length of the hyperperiod (LCM of the periods) in ms?" % T, H, "The hyperperiod is the least common multiple of all periods: LCM(%s) = %d ms." % (", ".join(str(t) for t in T), H))
    if U > 1:
        raise Skip()
    ok = O.rt_sim(tasks, "rm")
    return mcq(r, text + " Simulating over the hyperperiod, does rate-monotonic scheduling meet every deadline?", "Yes" if ok else "No", ["No" if ok else "Yes", "Only on two CPUs", "Cannot be decided"],
               "U = %s ≤ 1. Simulating fixed-priority preemptive scheduling (shortest period first) over the hyperperiod %d shows that %s." % (fmt(round(float(U), 3)), math.lcm(*T), "every job finishes by its deadline" if ok else "some job misses its deadline"))


# ================================================================================================ comparisons
@gen(S, T_RT, "Algorithm comparison", n=40, diff="medium")
def cmp_q(r):
    ps = [(i + 1, 0, r.randint(2, 12)) for i in range(r.randint(3, 5))]
    pa = lambda f: round(sum(O.metrics(ps, f(ps))[0]) / len(ps), 2)
    fc, sj = pa(O.fcfs), pa(O.sjf_np)
    kind = r.choice(["gap", "ratio"])
    if kind == "gap":
        return nat(r, "Jobs with bursts %s ms arrive together at time 0. By how much (ms) is the average waiting time under FCFS (in the order given) larger than under SJF? (up to 2 decimals)" % [p[2] for p in ps], round(fc - sj, 2),
                   "FCFS average waiting time %s, SJF %s; difference %s." % (fmt(fc), fmt(sj), fmt(round(fc - sj, 2))), tol=0.01)
    t = pa(lambda p: O.rr(p, 2))
    return nat(r, "Jobs with bursts %s ms arrive together at time 0. What is the average waiting time under round robin with quantum 2 ms? (up to 2 decimals)" % [p[2] for p in ps], t,
               "Simulate the chart with quantum 2: completion times %s; WT = CT − BT averaged = %s." % (dict(sorted(O.rr(ps, 2).items())), fmt(t)), tol=0.01)
