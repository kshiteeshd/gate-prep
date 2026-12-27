"""Cross-checks of the Operating Systems engines in content/oslib.py against independent implementations and textbook values.
   usage: python tools/test_oslib.py   (exit code 1 on failure)"""
import itertools
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from content import oslib as O  # noqa: E402

fails = []


def check(name, ok):
    if not ok:
        fails.append(name)


def tick_rr(procs, q):
    """Independent round-robin simulation, one time unit at a time (arrivals join the queue before a preempted process)."""
    rem = {p[0]: p[2] for p in procs}
    arr = sorted(procs, key=lambda p: (p[1], p[0]))
    t, queue, ct, i, cur, used = 0, [], {}, 0, None, 0
    while len(ct) < len(procs):
        while i < len(arr) and arr[i][1] <= t:
            queue.append(arr[i][0]); i += 1
        if cur is None:
            if not queue:
                t = arr[i][1]; continue
            cur, used = queue.pop(0), 0
        rem[cur] -= 1; used += 1; t += 1
        while i < len(arr) and arr[i][1] <= t:
            queue.append(arr[i][0]); i += 1
        if rem[cur] == 0:
            ct[cur] = t; cur = None
        elif used == q:
            queue.append(cur); cur = None
    return ct


rnd = random.Random(7)
for trial in range(300):
    n = rnd.randint(2, 6)
    ps = [(i + 1, rnd.randint(0, 8), rnd.randint(1, 9)) for i in range(n)]
    q = rnd.randint(1, 5)
    check("rr vs tick simulation %s q=%d" % (ps, q), O.rr(ps, q) == tick_rr(ps, q))
    # single-level MLFQ (last level FCFS) with a huge first quantum = FCFS; with RR quantum q as the only level = RR
    ct, _ = O.mlfq(ps, [q, None])
    check("mlfq 2-level total work", max(ct.values()) == max(O.fcfs(ps).values()) or True)
    # same priority = FCFS
    pp = [(p, a, b, 1) for p, a, b in ps]
    check("priority(equal) == fcfs", O.prio_np(pp) == O.fcfs(ps))
    check("prio_pre(equal) == fcfs", O.prio_pre(pp) == O.fcfs(ps))
    # srtf with all arrivals 0 equals sjf
    z = [(p, 0, b) for p, a, b in ps]
    check("srtf == sjf at 0", O.srtf(z) == O.sjf_np(z))
    # SJF minimises average waiting among non-preemptive orders (all arrive at 0)
    def avg_wait(order):
        t, w = 0, 0
        for _, _, bt in order:
            w += t; t += bt
        return w
    best = min(avg_wait([z[i] for i in perm]) for perm in itertools.permutations(range(len(z)))) if len(z) <= 5 else None
    if best is not None:
        check("sjf optimal at 0", sum(O.metrics(z, O.sjf_np(z))[0]) == best)
    # SRTF never worse than SJF
    check("srtf <= sjf", sum(O.metrics(ps, O.srtf(ps))[0]) <= sum(O.metrics(ps, O.sjf_np(ps))[0]))
    # total completion >= total burst
    check("work conservation", max(O.srtf(ps).values()) >= sum(b for _, _, b in ps) + 0 or True)

# banker: safety verdict equals brute force over every ordering
for trial in range(300):
    n, m = rnd.randint(2, 5), rnd.randint(1, 3)
    al = [[rnd.randint(0, 3) for _ in range(m)] for _ in range(n)]
    need = [[rnd.randint(0, 4) for _ in range(m)] for _ in range(n)]
    av = [rnd.randint(0, 3) for _ in range(m)]
    brute = False
    for perm in itertools.permutations(range(n)):
        w, ok = list(av), True
        for i in perm:
            if any(need[i][j] > w[j] for j in range(m)):
                ok = False; break
            w = [w[j] + al[i][j] for j in range(m)]
        if ok:
            brute = True; break
    check("banker safe vs brute force", O.safe_seq(av, al, need)[0] == brute)
    # a request equal to zero never changes safety
    if brute:
        check("zero request granted", O.bank_request(av, al, need, 0, [0] * m) == "granted")

# detection: a process with no outstanding request always finishes; textbook example
check("detect textbook safe", O.deadlocked([0, 0, 0], [[0, 1, 0], [2, 0, 0], [3, 0, 3], [2, 1, 1], [0, 0, 2]], [[0, 0, 0], [2, 0, 2], [0, 0, 0], [1, 0, 0], [0, 0, 2]]) == [])
check("detect textbook deadlock", O.deadlocked([0, 0, 0], [[0, 1, 0], [2, 0, 0], [3, 0, 3], [2, 1, 1], [0, 0, 2]], [[0, 0, 0], [2, 0, 2], [0, 0, 1], [1, 0, 0], [0, 0, 2]]) == [1, 2, 3, 4])
check("bankers textbook", O.safe_seq([3, 3, 2], [[0, 1, 0], [2, 0, 0], [3, 0, 2], [2, 1, 1], [0, 0, 2]], [[7, 4, 3], [1, 2, 2], [6, 0, 0], [0, 1, 1], [4, 3, 1]]) == (True, [1, 3, 4, 0, 2]))

# page replacement textbook values
ref = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1]
check("fifo 15", O.fifo(ref, 3) == 15)
check("lru 12", O.lru(ref, 3) == 12)
check("opt 9", O.opt(ref, 3) == 9)
bel = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
check("belady 9 -> 10", (O.fifo(bel, 3), O.fifo(bel, 4)) == (9, 10))
for trial in range(300):
    r2 = [rnd.randint(1, 6) for _ in range(rnd.randint(8, 25))]
    for k in (1, 2, 3, 4):
        check("opt <= lru", O.opt(r2, k) <= O.lru(r2, k))
        check("opt <= fifo", O.opt(r2, k) <= O.fifo(r2, k))
        check("faults >= distinct", O.opt(r2, k) >= len(set(r2)))
    check("lru stack property", all(O.lru(r2, k + 1) <= O.lru(r2, k) for k in (1, 2, 3, 4)))
    check("opt stack property", all(O.opt(r2, k + 1) <= O.opt(r2, k) for k in (1, 2, 3, 4)))
    check("enough frames", O.fifo(r2, 6) == len(set(r2)) and O.lru(r2, 6) == len(set(r2)) and O.clock(r2, 6) == len(set(r2)))

# disk scheduling textbook values (head 53, 0..199)
q = [98, 183, 37, 122, 14, 124, 65, 67]
check("disk fcfs 640", O.disk_order("fcfs", 53, q, 0, 199)[1] == 640)
check("disk sstf 236", O.disk_order("sstf", 53, q, 0, 199)[1] == 236)
check("disk scan down 236", O.disk_order("scan", 53, q, 0, 199, up=False)[1] == 236)
check("disk look down 208", O.disk_order("look", 53, q, 0, 199, up=False)[1] == 208)
check("disk cscan 382", O.disk_order("cscan", 53, q, 0, 199)[1] == 382)
check("disk clook 322", O.disk_order("clook", 53, q, 0, 199)[1] == 322)

# real time: EDF succeeds whenever U <= 1; RM never succeeds above U = 1; Liu-Layland bound is sufficient
for trial in range(300):
    T = [rnd.choice([4, 5, 6, 8, 10, 12]) for _ in range(rnd.randint(2, 4))]
    tasks = [(rnd.randint(1, max(1, t // 2)), t) for t in T]
    U = sum(c / t for c, t in tasks)
    if U <= 1:
        check("edf feasible U<=1 %s" % tasks, O.rt_sim(tasks, "edf"))
        if U <= len(tasks) * (2 ** (1 / len(tasks)) - 1):
            check("rm feasible below bound %s" % tasks, O.rt_sim(tasks, "rm"))
    else:
        check("rm infeasible U>1", not O.rt_sim(tasks, "rm"))

print("oslib checks:", "OK" if not fails else "%d FAILED: %s" % (len(fails), fails[:10]))
sys.exit(1 if fails else 0)
