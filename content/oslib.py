"""Operating Systems — simulation engines shared by the generators, lessons and widget tests."""
import math
from fractions import Fraction

from content.kit import *

S = "OS"
T_PROC, T_CPU, T_SYNC, T_DL, T_MEM, T_FS = ("Processes, Threads & Syscalls", "CPU Scheduling", "Synchronization",
                                           "Deadlocks", "Memory Management & Paging", "File Systems & Disk Scheduling")


def human(b):
    for u, d in (("GB", 2 ** 30), ("MB", 2 ** 20), ("KB", 2 ** 10)):
        if b >= d:
            v = b / d
            return ("%g" % round(v, 2)) + " " + u
    return "%d B" % b


# ---------- schedulers ----------
def sjf_np(procs):
    t, ct, rem = 0, {}, list(procs)
    while rem:
        av = [p for p in rem if p[1] <= t]
        if not av:
            t = min(p[1] for p in rem)
            continue
        p = min(av, key=lambda p: (p[2], p[1], p[0]))
        t += p[2]
        ct[p[0]] = t
        rem.remove(p)
    return ct


def srtf(procs):
    rem = {p[0]: p[2] for p in procs}
    at = {p[0]: p[1] for p in procs}
    t, ct = 0, {}
    while rem:
        av = [i for i in rem if at[i] <= t]
        if not av:
            t = min(at[i] for i in rem)
            continue
        i = min(av, key=lambda i: (rem[i], at[i], i))
        rem[i] -= 1
        t += 1
        if rem[i] == 0:
            ct[i] = t
            del rem[i]
    return ct


def rr(procs, q):
    procs = sorted(procs, key=lambda p: (p[1], p[0]))
    rem = {p[0]: p[2] for p in procs}
    n, t, i, ct, queue = len(procs), 0, 0, {}, []
    while i < n and procs[i][1] <= t:
        queue.append(procs[i][0]); i += 1
    while len(ct) < n:
        if not queue:
            t = procs[i][1]
            while i < n and procs[i][1] <= t:
                queue.append(procs[i][0]); i += 1
            continue
        p = queue.pop(0)
        run = min(q, rem[p])
        t += run
        rem[p] -= run
        while i < n and procs[i][1] <= t:
            queue.append(procs[i][0]); i += 1
        if rem[p] > 0:
            queue.append(p)
        else:
            ct[p] = t
    return ct


def table(procs, arrivals=True):
    head = "Process  Arrival  Burst\n" if arrivals else "Process  Burst\n"
    return "```\n" + head + "\n".join(("P%d       %-7d  %d" % (p[0], p[1], p[2])) if arrivals else ("P%d       %d" % (p[0], p[2])) for p in procs) + "\n```"


def mkprocs(r, n, maxat=6, maxbt=9):
    return [(i + 1, r.randint(0, maxat), r.randint(1, maxbt)) for i in range(n)]


def avg(vals):
    return Fraction(sum(vals), len(vals))


# ---------- memory ----------
def fifo(ref, k):
    fr, f = [], 0
    for x in ref:
        if x not in fr:
            f += 1
            if len(fr) == k:
                fr.pop(0)
            fr.append(x)
    return f


def lru(ref, k):
    fr, f = [], 0
    for x in ref:
        if x in fr:
            fr.remove(x)
        else:
            f += 1
            if len(fr) == k:
                fr.pop(0)
        fr.append(x)
    return f


def opt(ref, k):
    fr, f = [], 0
    for i, x in enumerate(ref):
        if x in fr:
            continue
        f += 1
        if len(fr) < k:
            fr.append(x)
        else:
            def nxt(p):
                return ref.index(p, i + 1) if p in ref[i + 1:] else 10 ** 9
            fr.remove(max(fr, key=nxt))
            fr.append(x)
    return f


def refstring(r, n=14, pages=6):
    return [r.randint(1, pages) for _ in range(n)]


# ---------- disk / file systems ----------
def disk_fcfs(h, reqs):
    t = 0
    for x in reqs:
        t += abs(x - h); h = x
    return t


def disk_sstf(h, reqs):
    left, t = list(reqs), 0
    while left:
        x = min(left, key=lambda x: (abs(x - h), x))
        t += abs(x - h); h = x; left.remove(x)
    return t


def disk_scan(h, reqs, top):
    low = [x for x in reqs if x < h]
    return (top - h) + ((top - min(low)) if low else 0)


def disk_look(h, reqs):
    up = [x for x in reqs if x >= h]
    low = [x for x in reqs if x < h]
    if not up:
        return h - min(low)
    return (max(up) - h) + ((max(up) - min(low)) if low else 0)


# ---------- deadlocks ----------
def safe_single(avail, mx, al):
    need = [m - a for m, a in zip(mx, al)]
    done, seq, prog = [False] * len(mx), [], True
    while prog:
        prog = False
        for i in range(len(mx)):
            if not done[i] and need[i] <= avail:
                avail += al[i]; done[i] = True; seq.append(i + 1); prog = True
    return all(done), seq


# ---------- fork() interpreter ----------

def forks(prog):
    """Total number of fork() calls executed (= processes created) by `prog` (CPS interpreter)."""
    def ev(e, k):
        t = e[0]
        if t == "f":
            return 1 + k(True) + k(False)           # parent sees true, child sees false (0)
        if t == "and":
            return ev(e[1], lambda v: ev(e[2], k) if v else k(False))
        return ev(e[1], lambda v: k(True) if v else ev(e[2], k))

    def run(stmts, k):
        if not stmts: return k()
        s, rest = stmts[0], stmts[1:]
        if s[0] == "x": return ev(s[1], lambda v: run(rest, k))
        return ev(s[1], lambda v: (run(s[2] + rest, k) if v else run(rest, k)))
    return run(prog, lambda: 0)


def src(prog, ind=""):
    def es(e): return "fork()" if e[0] == "f" else "(%s %s %s)" % (es(e[1]), "&&" if e[0] == "and" else "||", es(e[2]))
    out = []
    for s in prog:
        if s[0] == "x": out.append(ind + es(s[1]) + ";")
        else: out.append(ind + "if (%s) {\n%s\n%s}" % (es(s[1]), src(s[2], ind + "    "), ind))
    return "\n".join(out)


def rexpr(r, d):
    if d == 0 or r.random() < 0.45: return ("f",)
    return (r.choice(["and", "or"]), rexpr(r, d - 1), rexpr(r, d - 1))


# ---------- more CPU schedulers (procs are (pid, arrival, burst[, priority]); smaller priority number = higher priority) ----------
def fcfs(procs):
    t, ct = 0, {}
    for p in sorted(procs, key=lambda p: (p[1], p[0])):
        t = max(t, p[1]) + p[2]
        ct[p[0]] = t
    return ct


def prio_np(procs):
    """Non-preemptive priority; ties by earlier arrival, then lower pid."""
    t, ct, rem = 0, {}, list(procs)
    while rem:
        av = [p for p in rem if p[1] <= t]
        if not av:
            t = min(p[1] for p in rem)
            continue
        p = min(av, key=lambda p: (p[3], p[1], p[0]))
        t += p[2]
        ct[p[0]] = t
        rem.remove(p)
    return ct


def prio_pre(procs):
    """Preemptive priority (checked every time unit); ties by earlier arrival, then lower pid."""
    rem = {p[0]: p[2] for p in procs}
    at = {p[0]: p[1] for p in procs}
    pr = {p[0]: p[3] for p in procs}
    t, ct = 0, {}
    while rem:
        av = [i for i in rem if at[i] <= t]
        if not av:
            t = min(at[i] for i in rem)
            continue
        i = min(av, key=lambda i: (pr[i], at[i], i))
        rem[i] -= 1
        t += 1
        if rem[i] == 0:
            ct[i] = t
            del rem[i]
    return ct


def rr_slices(procs, q):
    """Round robin returning the Gantt chart [(pid, start, end), ...] (arrivals join the queue before a pre-empted process)."""
    procs = sorted(procs, key=lambda p: (p[1], p[0]))
    rem = {p[0]: p[2] for p in procs}
    n, t, i, queue, gantt, done = len(procs), 0, 0, [], [], 0
    while i < n and procs[i][1] <= t:
        queue.append(procs[i][0]); i += 1
    while done < n:
        if not queue:
            t = procs[i][1]
            while i < n and procs[i][1] <= t:
                queue.append(procs[i][0]); i += 1
            continue
        p = queue.pop(0)
        run = min(q, rem[p])
        gantt.append((p, t, t + run))
        t += run
        rem[p] -= run
        while i < n and procs[i][1] <= t:
            queue.append(procs[i][0]); i += 1
        if rem[p] > 0:
            queue.append(p)
        else:
            done += 1
    return gantt


def metrics(procs, ct):
    """(waiting times, turnaround times) in the order of procs."""
    tat = [ct[p[0]] - p[1] for p in procs]
    wt = [ct[p[0]] - p[1] - p[2] for p in procs]
    return wt, tat


def mlfq(procs, quanta):
    """Multilevel feedback queue: len(quanta) levels; the last level is FCFS-like (quantum ∞ if quanta[-1] is None).
    New processes enter level 0. A process that uses its whole quantum drops one level; a process pre-empted by an arrival
    in a higher level goes to the tail of its own level. Returns (completion times, gantt)."""
    rem = {p[0]: p[2] for p in procs}
    at = {p[0]: p[1] for p in procs}
    lv = {p[0]: 0 for p in procs}
    Q = [[] for _ in quanta]
    t, ct, gantt, admitted = 0, {}, [], set()

    def admit(upto):
        for p in sorted(procs, key=lambda p: (p[1], p[0])):
            if p[0] not in admitted and p[1] <= upto:
                admitted.add(p[0]); Q[0].append(p[0])
    admit(0)
    while len(ct) < len(procs):
        k = next((i for i, q in enumerate(Q) if q), None)
        if k is None:
            t = min(at[i] for i in rem if i not in admitted)
            admit(t)
            continue
        pid = Q[k].pop(0)
        quantum = quanta[k] if quanta[k] is not None else 10 ** 9
        ran = 0
        start = t
        preempted = False
        while ran < quantum and rem[pid] > 0:
            rem[pid] -= 1; t += 1; ran += 1
            before = [len(q) for q in Q[:k]]
            admit(t)
            if k > 0 and Q[0] and any(Q[j] for j in range(k)):
                preempted = rem[pid] > 0
                break
        gantt.append((pid, start, t))
        if rem[pid] == 0:
            ct[pid] = t
            del rem[pid]
        elif preempted:
            Q[k].append(pid)
        elif ran >= quantum and k + 1 < len(Q):
            Q[k + 1].append(pid)
        else:
            Q[k].append(pid)
    return ct, gantt


def rt_sim(tasks, policy):
    """Unit-time simulation over the hyperperiod of periodic tasks (C, T) with deadline = period. policy 'rm' or 'edf'.
    Returns True if every job meets its deadline."""
    from math import gcd
    H = 1
    for c, T in tasks:
        H = H * T // gcd(H, T)
    jobs = []                       # [release, deadline, remaining, period]
    for c, T in tasks:
        for k in range(H // T):
            jobs.append([k * T, (k + 1) * T, c, T])
    for t in range(H):
        av = [j for j in jobs if j[0] <= t and j[2] > 0]
        if any(j[1] <= t for j in av):
            return False
        if av:
            j = min(av, key=(lambda j: (j[3], j[0])) if policy == "rm" else (lambda j: (j[1], j[3])))
            j[2] -= 1
    return all(j[2] == 0 for j in jobs)


def cpuio_fcfs(procs):
    """Single CPU, FCFS ready queue, unlimited parallel I/O devices. procs = [(pid, arrival, [cpu, io, cpu, io, ..., cpu])].
    Ties at the same instant: arrivals and I/O returns are queued in pid order. Returns completion times."""
    bursts = {p[0]: list(p[2]) for p in procs}
    pending = {p[0]: p[1] for p in procs}      # pid -> time it becomes ready
    ready, ct, t, cur = [], {}, 0, None
    left = {}
    while len(ct) < len(procs):
        for pid in sorted([i for i, tt in pending.items() if tt <= t]):
            ready.append(pid); del pending[pid]
        if cur is None:
            if ready:
                cur = ready.pop(0); left = bursts[cur][0]
            else:
                t = min(pending.values()); continue
        left -= 1; t += 1
        if left == 0:
            bursts[cur].pop(0)
            if not bursts[cur]:
                ct[cur] = t
            else:
                io = bursts[cur].pop(0)
                if bursts[cur]:
                    pending[cur] = t + io
                else:
                    ct[cur] = t + io
            cur = None
    return ct


def mlq2(procs, q):
    """Two-queue multilevel queue with fixed priority between queues: queue 1 = round robin with quantum q, queue 2 = FCFS
    (a process pre-empted by queue 1 resumes first in its queue). procs = (pid, arrival, burst, queue 1|2). Returns completion times."""
    rem = {p[0]: p[2] for p in procs}
    at = {p[0]: p[1] for p in procs}
    qu = {p[0]: p[3] for p in procs}
    t, ct, q1, seen, slice_left, cur = 0, {}, [], set(), 0, None

    def arrive(upto):
        for p in sorted(procs, key=lambda p: (p[1], p[0])):
            if p[0] not in seen and p[1] <= upto:
                seen.add(p[0])
                if p[3] == 1:
                    q1.append(p[0])
    arrive(0)
    while len(ct) < len(procs):
        if cur is not None and qu[cur] == 2 and q1:          # a queue-1 process pre-empts the FCFS process
            cur = None
        if cur is None:
            if q1:
                cur, slice_left = q1.pop(0), q
            else:
                av = [i for i in rem if qu[i] == 2 and at[i] <= t]
                if av:
                    cur, slice_left = min(av, key=lambda i: (at[i], i)), 10 ** 9
                else:
                    t = min(at[i] for i in rem if at[i] > t); arrive(t); continue
        rem[cur] -= 1; t += 1; slice_left -= 1
        arrive(t)
        if rem[cur] == 0:
            ct[cur] = t; del rem[cur]; cur = None
        elif qu[cur] == 1 and slice_left == 0:
            q1.append(cur); cur = None
    return ct


# ---------- deadlock engines ----------
def safe_seq(avail, alloc, need):
    """Banker's safety algorithm. Returns (safe?, order). Lowest-numbered eligible process first."""
    work = list(avail)
    n = len(alloc)
    done, order = [False] * n, []
    progress = True
    while progress:
        progress = False
        for i in range(n):
            if not done[i] and all(need[i][j] <= work[j] for j in range(len(work))):
                work = [work[j] + alloc[i][j] for j in range(len(work))]
                done[i] = True; order.append(i); progress = True
    return all(done), order


def bank_request(avail, alloc, need, pid, req):
    """Resource-request algorithm. Returns 'exceeds need' | 'not available' | 'unsafe' | 'granted'."""
    m = len(avail)
    if any(req[j] > need[pid][j] for j in range(m)):
        return "exceeds need"
    if any(req[j] > avail[j] for j in range(m)):
        return "not available"
    a2 = [avail[j] - req[j] for j in range(m)]
    al2 = [list(r) for r in alloc]; nd2 = [list(r) for r in need]
    for j in range(m):
        al2[pid][j] += req[j]; nd2[pid][j] -= req[j]
    return "granted" if safe_seq(a2, al2, nd2)[0] else "unsafe"


def deadlocked(avail, alloc, request):
    """Detection algorithm (multiple instances). Returns the list of deadlocked process indices."""
    work = list(avail)
    n = len(alloc)
    fin = [all(x == 0 for x in alloc[i]) for i in range(n)]
    progress = True
    while progress:
        progress = False
        for i in range(n):
            if not fin[i] and all(request[i][j] <= work[j] for j in range(len(work))):
                work = [work[j] + alloc[i][j] for j in range(len(work))]
                fin[i] = True; progress = True
    return [i for i in range(n) if not fin[i]]


def min_for_deadlock_free(procs, need_each):
    """n processes each needing up to need_each units of one resource type: the smallest R guaranteeing no deadlock."""
    return procs * (need_each - 1) + 1


def max_procs_deadlock_free(R, need_each):
    """Largest n such that n processes each needing up to need_each units of R identical units can never deadlock."""
    return (R - 1) // (need_each - 1) if need_each > 1 else 10 ** 9


# ---------- page replacement extras ----------
def clock(ref, k):
    """Second-chance (clock) replacement. A hit sets the reference bit; a fault loads with the bit set (standard textbook form
    sets it to 1 on load). Returns the number of faults."""
    pages, bits, hand, f = [], [], 0, 0
    for x in ref:
        if x in pages:
            bits[pages.index(x)] = 1
            continue
        f += 1
        if len(pages) < k:
            pages.append(x); bits.append(1)
            hand = len(pages) % k
            continue
        while bits[hand]:
            bits[hand] = 0
            hand = (hand + 1) % k
        pages[hand], bits[hand] = x, 1
        hand = (hand + 1) % k
    return f


def mru(ref, k):
    fr, f = [], 0
    for x in ref:
        if x in fr:
            fr.remove(x); fr.append(x)
        else:
            f += 1
            if len(fr) == k:
                fr.pop()
            fr.append(x)
    return f


def lfu(ref, k):
    """Least frequently used (counts kept while resident; ties broken FIFO)."""
    fr, cnt, f = [], {}, 0
    for x in ref:
        if x in fr:
            cnt[x] += 1
            continue
        f += 1
        if len(fr) == k:
            v = min(fr, key=lambda p: (cnt[p], fr.index(p)))
            fr.remove(v); del cnt[v]
        fr.append(x); cnt[x] = 1
    return f


def ws_size(ref, t, delta):
    """Working-set size at (1-based) time t: distinct pages among the last delta references ending at t."""
    return len(set(ref[max(0, t - delta):t]))


# ---------- disk scheduling with direction (cylinders lo..hi) ----------
def disk_order(kind, h, reqs, lo, hi, up=True):
    """Service order and total head movement. kind: fcfs sstf scan look cscan clook. For C-SCAN/C-LOOK the return sweep is counted."""
    pts = [h]
    reqs = list(reqs)
    if kind == "fcfs":
        pts += reqs
    elif kind == "sstf":
        left, cur = list(reqs), h
        while left:
            x = min(left, key=lambda x: (abs(x - cur), x)); pts.append(x); left.remove(x); cur = x
    else:
        above = sorted(x for x in reqs if x >= h)
        below = sorted((x for x in reqs if x < h), reverse=True)
        if kind in ("scan", "look"):
            first, second = (above, below) if up else (sorted((x for x in reqs if x <= h), reverse=True), sorted(x for x in reqs if x > h))
            if kind == "scan":
                pts += first + ([hi if up else lo] if (first or second) else []) + second
            else:
                pts += first + second
        else:                                          # circular: up only
            low_first = sorted(x for x in reqs if x < h)
            if kind == "cscan":
                pts += above + ([hi, lo] if low_first else []) + low_first if above or low_first else []
            else:
                pts += above + low_first
    total = sum(abs(pts[i + 1] - pts[i]) for i in range(len(pts) - 1))
    return pts, total
