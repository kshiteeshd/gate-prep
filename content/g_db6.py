"""Databases · chapters 10-12: transactions, schedules, concurrency control, recovery.
Serializability, recoverability, 2PL, timestamp ordering and recovery are computed by dbmslib and re-checked by second methods."""
import itertools
import math
import random as _random
from collections import Counter, defaultdict

from content import dbmslib as D
from content.kit import *

S = "DBMS"
TS, CC, RC = "Transactions & Schedules", "Concurrency Control", "Recovery"


def sstr(ops):
    return D.sched_str(ops)


def sched_block(ops):
    return "```\n" + sstr(ops) + "\n```"


def good_schedule(r, nt=3, lo=6, hi=9, commits=False):
    for _ in range(50):
        ops, _o = D.gen_schedule(r, nt, r.randint(lo, hi))
        if len({t for t, _, _ in ops}) >= min(nt, 3) and len(D.conflict_graph(ops)) >= 1:
            return D.with_commits(r, ops) if commits else ops
    raise Skip()


def edges_story(ops):
    pairs = []
    for i, a in enumerate(ops):
        for b in ops[i + 1:]:
            if D.conflicts(a, b):
                pairs.append("%s%s(%s) before %s%s(%s) ⇒ %s → %s" % (a[1].lower(), a[0][1:], a[2], b[1].lower(), b[0][1:], b[2], a[0], b[0]))
    return pairs


def graph_text(edges):
    return ", ".join("%s → %s" % e for e in sorted(edges)) or "no edges"


# ===================================================================================================== 10.2 conflict serializability
@gen(S, TS, "Conflict serializability", n=100, diff="medium", marks=2)
def tx_conflict(r):
    ops = good_schedule(r, nt=r.choice([2, 3, 3]))
    nodes = sorted({t for t, _, _ in ops})
    edges = D.conflict_graph(ops)
    cs = not D.has_cycle(edges, nodes)
    assert cs == D.conflict_serializable_bruteforce(ops)
    pairs = edges_story(ops)
    story = "Conflicting pairs (different transactions, same item, at least one write), in schedule order: %s. Precedence graph edges: %s. %s" % (
        "; ".join(pairs) or "none", graph_text(edges), "The graph is acyclic, so S is conflict serializable." if cs else "The graph has a cycle, so S is NOT conflict serializable.")
    kind = r.choice(["cs", "cs", "edges", "orders", "which_serial", "npairs"])
    ctx = "Schedule S:\n" + sched_block(ops) + "\n"
    if kind == "cs":
        return mcq(r, ctx + "Is S conflict serializable?", "Yes" if cs else "No", ["No" if cs else "Yes", "Yes, but only if every transaction commits", "It cannot be decided from the operations alone"], story)
    if kind == "edges":
        return nat(r, ctx + "How many edges does the precedence (serialization) graph of S have?", len(edges), story)
    if kind == "npairs":
        n = sum(1 for i, a in enumerate(ops) for b in ops[i + 1:] if D.conflicts(a, b))
        return nat(r, ctx + "How many pairs of conflicting operations does S contain?", n, "A conflicting pair has operations of different transactions on the same item with at least one write. " + story)
    if not cs:
        raise Skip()
    orders = D.topo_orders(edges, nodes)
    if kind == "orders":
        return nat(r, ctx + "S is conflict serializable. How many serial schedules are conflict equivalent to S?", len(orders), story + " Serial orders consistent with every edge (topological orders): %s → %d." % (", ".join("".join(t[1:] for t in o) for o in orders), len(orders)))
    allp = [p for p in itertools.permutations(nodes)]
    valid = ["".join("T" + t[1:] + ("," if i < len(p) - 1 else "") for i, t in enumerate(p)) for p in orders]
    invalid = [p for p in allp if p not in orders]
    if len(orders) != 1 or len(invalid) < 3:
        raise Skip()
    fmt = lambda p: " → ".join(p)
    return mcq(r, ctx + "S is conflict serializable. Which serial schedule is conflict equivalent to S?", fmt(orders[0]), [fmt(p) for p in invalid[:3]], story + " The only topological order is %s." % fmt(orders[0]))


@gen(S, TS, "Counting schedules", n=60, diff="medium")
def tx_count(r):
    ns = [r.randint(2, 5) for _ in range(r.choice([2, 2, 3]))]
    kind = r.choice(["all", "serial", "two", "cs_two"])
    tot = math.factorial(sum(ns)) // math.prod(math.factorial(x) for x in ns)
    if kind == "all":
        # second method: dynamic programming over interleavings
        from functools import lru_cache

        @lru_cache(None)
        def f(state):
            if all(x == 0 for x in state):
                return 1
            return sum(f(state[:i] + (x - 1,) + state[i + 1:]) for i, x in enumerate(state) if x)
        assert f(tuple(ns)) == tot
        return nat(r, "Transactions T1, T2%s have %s operations respectively. How many distinct schedules (interleavings that keep each transaction's own order) exist?" % (", T3" if len(ns) == 3 else "", ", ".join(map(str, ns))), tot,
                   "Choose which of the %d positions belong to which transaction: (%s)! / (%s) = %s." % (sum(ns), " + ".join(map(str, ns)), " · ".join("%d!" % x for x in ns), "{:,}".format(tot)))
    if kind == "serial":
        return nat(r, "%d transactions are executed. How many serial schedules exist?" % len(ns), math.factorial(len(ns)), "A serial schedule runs the transactions one after the other, so it is one of the %d! = %d orders." % (len(ns), math.factorial(len(ns))))
    a, b = r.randint(2, 4), r.randint(2, 4)
    if kind == "two":
        return nat(r, "T1 has %d operations and T2 has %d operations. How many schedules are NOT serial? (All interleavings minus the 2 serial ones.)" % (a, b), math.comb(a + b, a) - 2,
                   "Total interleavings = C(%d, %d) = %d. Two of them are serial (all of T1 then T2, or the reverse). Non-serial: %d − 2 = %d." % (a + b, a, math.comb(a + b, a), math.comb(a + b, a), math.comb(a + b, a) - 2))
    k = r.randint(2, 3)
    return nat(r, "%d transactions each consist of a single read and a single write on one common item (r then w within a transaction). A schedule is an interleaving of all %d operations that keeps each transaction's order. How many interleavings are there?" % (k, 2 * k),
               math.factorial(2 * k) // 2 ** k, "(2k)!/(2!)^k with k = %d: %d!/2^%d = %d." % (k, 2 * k, k, math.factorial(2 * k) // 2 ** k))


# ===================================================================================================== 10.3 view serializability
@gen(S, TS, "View serializability", n=60, diff="hard", marks=2)
def tx_view(r):
    for _ in range(60):
        nt = 3
        ops = [("T%d" % r.randint(1, nt), r.choice("RWW"), r.choice("XY")) for _ in range(r.randint(5, 8))]
        if len({t for t, _, _ in ops}) < 3:
            continue
        nodes = sorted({t for t, _, _ in ops})
        cs = not D.has_cycle(D.conflict_graph(ops), nodes)
        vs, order = D.view_serializable(ops)
        if cs and not vs:
            raise AssertionError("conflict serializable must imply view serializable")
        ctx = "Schedule S:\n" + sched_block(ops) + "\n"
        rf = sorted(D.reads_from(ops), key=lambda x: (x[0], x[2]))
        fw = D.final_writes(ops)
        story = "Reads-from relation: %s; final writers: %s. %s" % (", ".join("%s reads %s from %s" % (t, x, w or "the initial value") for t, w, x in rf) or "no reads", ", ".join("%s: %s" % (x, t) for x, t in sorted(fw.items())) or "none",
                                                                   ("S is view equivalent to the serial schedule %s." % " → ".join(order)) if vs else "No serial order gives the same reads-from relation and the same final writes.")
        kind = r.choice(["vs", "vs_not_cs"])
        if kind == "vs":
            return mcq(r, ctx + "Is S view serializable?", "Yes" if vs else "No", ["No" if vs else "Yes", "Yes, but only if it is also conflict serializable", "No, because it contains blind writes"], story)
        if vs and not cs:
            return mcq(r, ctx + "Which statement about S is true?", "S is view serializable but not conflict serializable", ["S is conflict serializable", "S is not view serializable", "S is serial"],
                       story + " The precedence graph has a cycle (%s), yet the writes that break conflict serializability are blind writes that are overwritten, so view equivalence still holds." % graph_text(D.conflict_graph(ops)))
    raise Skip()


@gen(S, TS, "Serializability classes", n=40, diff="medium")
def tx_classes(r):
    return r.choice([
        mcq(r, "Which relationship between schedule classes is correct?", "Conflict serializable ⊂ view serializable ⊂ all schedules", ["View serializable ⊂ conflict serializable", "Conflict serializable = view serializable", "Recoverable schedules ⊂ conflict serializable schedules"],
            "Every conflict-serializable schedule is view serializable, but not conversely: view serializable schedules with blind writes can fail the precedence test. Recoverability is a different property and is not comparable with serializability."),
        mcq(r, "Testing whether a schedule is conflict serializable takes time", "polynomial in the number of operations (build and test the precedence graph for cycles)", ["exponential, the problem is NP-complete", "constant", "it is undecidable"],
            "Conflict serializability is a cycle test on a graph with one node per transaction. View serializability testing is NP-complete."),
        mcq(r, "Testing whether a schedule is view serializable is", "NP-complete", ["solvable in linear time by a cycle test", "undecidable", "trivial: every schedule is view serializable"],
            "There is no known polynomial test for view serializability; it is NP-complete, which is why practical systems enforce conflict serializability (or a stronger protocol such as 2PL) instead."),
        mcq(r, "A schedule with no blind writes (every write is preceded by a read of the same item by the same transaction) that is view serializable is", "also conflict serializable", ["never conflict serializable", "conflict serializable only if it is recoverable", "not necessarily conflict serializable"],
            "Blind writes are what separate view from conflict serializability: if every write is read first, the two notions coincide."),
    ])


# ===================================================================================================== 10.4 recoverability
@gen(S, TS, "Recoverability", n=100, diff="hard", marks=2)
def tx_rec(r):
    full = good_schedule(r, nt=r.choice([2, 3]), lo=5, hi=7, commits=True)
    cls = D.classify_full(full)
    assert cls == D.classify_bruteforce(full)
    rf = [(t, w, x) for t, w, x in D.reads_from(full) if w and w != t]
    cpos = {t: i for i, (t, o, x) in enumerate(full) if o == "C"}
    story = "Dependencies (reader reads item from writer): %s. " % (", ".join("%s reads %s from %s" % (t, x, w) for t, w, x in rf) or "none")
    for t, w, x in rf:
        pos = [i for i, (tt, o, xx) in enumerate(full) if tt == t and o == "R" and xx == x][0]
        story += "%s reads %s written by %s: %s commits %s the read (%s) and %s commits %s %s. " % (t, x, w, w, "after" if cpos[w] > pos else "before", "dirty read ⇒ not cascadeless" if cpos[w] > pos else "clean read", t, "after" if cpos[t] > cpos[w] else "BEFORE", w)
    ctx = "Schedule S (r = read, w = write, c = commit):\n" + sched_block(full) + "\n"
    kind = r.choice(["class", "class", "rec", "aca", "strict"])
    order = ["non-recoverable", "recoverable but not cascadeless (ACA)", "cascadeless (ACA) but not strict", "strict"]
    k = order.index(cls)
    if kind == "class":
        return mcq(r, ctx + "The strongest property that S satisfies is", cls, [o for o in order if o != cls], story + "Result: %s. (Strict ⊂ cascadeless ⊂ recoverable.)" % cls)
    if kind == "rec":
        return mcq(r, ctx + "Is S recoverable?", "Yes" if k >= 1 else "No", ["No" if k >= 1 else "Yes", "Yes, every serializable schedule is recoverable", "Only if it is strict"], story + ("Every reader commits after the writers it read from: recoverable." if k >= 1 else "Some transaction commits before a transaction whose uncommitted data it read: not recoverable."))
    if kind == "aca":
        return mcq(r, ctx + "Is S cascadeless (avoids cascading aborts)?", "Yes" if k >= 2 else "No", ["No" if k >= 2 else "Yes", "Yes, because it is recoverable", "Only if it is serial"], story + ("No transaction reads uncommitted data: cascadeless." if k >= 2 else "Some transaction reads data written by a still-uncommitted transaction, so an abort could cascade."))
    return mcq(r, ctx + "Is S strict?", "Yes" if k >= 3 else "No", ["No" if k >= 3 else "Yes", "Yes, every cascadeless schedule is strict", "Only if it is serial"], story + ("No item is read OR overwritten before the transaction that wrote it last has committed: strict." if k >= 3 else "Some item is read or overwritten while its last writer is uncommitted: not strict."))


def cascade_abort(ops, victim):
    """Transactions that must abort when `victim` aborts: everyone who (transitively) read an item last written by an aborted, uncommitted transaction."""
    dead = {victim}
    changed = True
    while changed:
        changed = False
        last = {}
        for t, o, x in ops:
            if o == "W":
                last[x] = t
            elif o == "R":
                w = last.get(x)
                if w and w != t and w in dead and t not in dead:
                    dead.add(t)
                    changed = True
    return dead


@gen(S, TS, "Cascading aborts", n=40, diff="hard", marks=2)
def tx_cascade(r):
    for _ in range(40):
        ops = good_schedule(r, nt=3, lo=6, hi=8)
        v = r.choice(sorted({t for t, _, _ in ops}))
        dead = cascade_abort(ops, v)
        # second method: dependency graph reachability
        dep = defaultdict(set)
        last = {}
        for t, o, x in ops:
            if o == "W":
                last[x] = t
            elif o == "R" and last.get(x) and last[x] != t:
                dep[last[x]].add(t)
        reach, stack = {v}, [v]
        while stack:
            u = stack.pop()
            for w in dep[u]:
                if w not in reach:
                    reach.add(w)
                    stack.append(w)
        if reach != dead:
            continue
        return nat(r, "Schedule S (no transaction has committed yet):\n" + sched_block(ops) + "\n%s aborts. Including %s itself, how many transactions must be rolled back because of cascading aborts?" % (v, v), len(dead),
                   "A transaction that read an item written by an aborted transaction must also abort, and so on. Read-from dependencies (writer → reader): %s. Starting from %s the set that must abort is %s." % (
                       ", ".join("%s → %s" % (a, b) for a in sorted(dep) for b in sorted(dep[a])) or "none", v, "{" + ", ".join(sorted(dead)) + "}"))
    raise Skip()


# ===================================================================================================== 10.5 isolation levels and anomalies
ANOM = [
    ("dirty read", "T1: w1(X); T2: r2(X); then T1 aborts", "T2 read a value written by T1 that was later rolled back.", "r2(X) after w1(X) and before c1/a1"),
    ("non-repeatable read", "T1: r1(X) ... T2: w2(X); c2 ... T1: r1(X)", "T1 read X twice in the same transaction and got different values because T2 committed a change in between.", "r1(X); w2(X); c2; r1(X)"),
    ("phantom read", "T1: r1(rows with salary > 50) ... T2 inserts a row with salary 60; c2 ... T1 repeats the query", "T1's second query returns an extra row (a phantom) because T2 inserted a qualifying row.", "range query; insert; same range query"),
    ("lost update", "T1: r1(X); T2: r2(X); T1: w1(X); T2: w2(X)", "T2's write overwrites T1's write although T2 never saw it: T1's update is lost.", "r1(X); r2(X); w1(X); w2(X)"),
]
LEVELS = {"Read Uncommitted": ["dirty read", "non-repeatable read", "phantom read"], "Read Committed": ["non-repeatable read", "phantom read"], "Repeatable Read": ["phantom read"], "Serializable": []}


@gen(S, TS, "Isolation levels & anomalies", n=60, diff="medium")
def tx_iso(r):
    kind = r.choice(["which_anomaly", "level_allows", "level_prevents", "weakest"])
    if kind == "which_anomaly":
        name, sched, desc, sig = r.choice(ANOM)
        wrong = [a[0] for a in ANOM if a[0] != name] + ["write skew"]
        return mcq(r, "Consider this interleaving: %s. Which anomaly does it show?" % sched, name, wrong[:3], desc + " (Pattern: %s.)" % sig)
    if kind == "level_allows":
        lv = r.choice(list(LEVELS))
        an = r.choice(["dirty read", "non-repeatable read", "phantom read"])
        ok = an in LEVELS[lv]
        return mcq(r, "Under the SQL standard, can the anomaly '%s' occur at isolation level %s?" % (an, lv), "Yes" if ok else "No", ["No" if ok else "Yes", "Only if the transactions use two-phase locking", "Only if one of the transactions aborts"],
                   "SQL standard table: Read Uncommitted allows dirty reads, non-repeatable reads and phantoms; Read Committed forbids dirty reads; Repeatable Read also forbids non-repeatable reads (phantoms remain possible); Serializable forbids all three. So '%s' at %s: %s." % (an, lv, "possible" if ok else "prevented"))
    if kind == "level_prevents":
        lv = r.choice(["Read Committed", "Repeatable Read", "Serializable"])
        prevented = [a for a in ["dirty read", "non-repeatable read", "phantom read"] if a not in LEVELS[lv]]
        return nat(r, "Under the SQL standard, how many of the three read anomalies (dirty read, non-repeatable read, phantom read) are PREVENTED at isolation level %s?" % lv, len(prevented),
                   "%s prevents: %s. That is %d of the three." % (lv, ", ".join(prevented), len(prevented)))
    an = r.choice(["dirty read", "non-repeatable read", "phantom read"])
    weakest = next(lv for lv in LEVELS if an not in LEVELS[lv])
    return mcq(r, "What is the WEAKEST SQL isolation level that prevents the anomaly '%s'?" % an, weakest, [lv for lv in LEVELS if lv != weakest], "Levels from weakest to strongest: Read Uncommitted, Read Committed, Repeatable Read, Serializable. The anomaly '%s' becomes impossible first at %s." % (an, weakest))


# ===================================================================================================== 11.1 two-phase locking
def build_locked_schedule(r, nt=2, style="2pl"):
    """Generate transactions and interleave them with a lock manager; return (events, deadlocked)."""
    items = ["X", "Y", "Z"][:r.randint(2, 3)]
    prog = {}
    for i in range(1, nt + 1):
        n = r.randint(2, 4)
        prog["T%d" % i] = [(r.choice("RW"), r.choice(items)) for _ in range(n)]
    # per-transaction event list with locks and unlocks according to the style
    ev = {}
    for t, ops in prog.items():
        e = []
        held = {}
        last_use = {}
        for k, (o, x) in enumerate(ops):
            last_use[x] = k
        for k, (o, x) in enumerate(ops):
            need = "X" if o == "W" else "S"
            if held.get(x) is None:
                e.append((t, "LX" if need == "X" else "LS", x))
                held[x] = need
            elif held[x] == "S" and need == "X":
                e.append((t, "LX", x))
                held[x] = "X"
            e.append((t, o, x))
            if style == "2pl":
                # release right after the last use, but only once the transaction has acquired all its locks (after its last lock request)
                last_lock = max(i for i, v in enumerate(e) if v[1] in ("LS", "LX"))
                if last_use[x] == k and len(e) - 1 >= last_lock and all(held.get(i2) for i2 in held):
                    pass
        if style == "2pl":
            # release in the order of last use after the last lock acquisition
            e = [v for v in e]
            for x in sorted(held, key=lambda i: last_use[i]):
                e.append((t, "U", x))
            e.append((t, "C", None))
        elif style == "strict":
            e.append((t, "C", None))
            for x in sorted(held):
                e.append((t, "U", x))
        elif style == "rigorous":
            e.append((t, "C", None))
            for x in sorted(held):
                e.append((t, "U", x))
        elif style == "early":            # violates 2PL: unlock the first item before taking the last lock
            first = list(held)[0]
            idx = next(i for i, v in enumerate(e) if v[1] in ("R", "W") and v[2] == first)
            e.insert(idx + 1, (t, "U", first))
            for x in sorted(held):
                if x != first:
                    e.append((t, "U", x))
            if first in held and not any(v[1] in ("LS", "LX") for v in e[idx + 2:]):
                # nothing locked after the early unlock: still 2PL; force a violation by relocking later
                e.insert(len(e) - 1 if e[-1][1] == "C" else len(e), (t, "LS", first))
                e.append((t, "U", first))
            e.append((t, "C", None))
        ev[t] = e
    # interleave with a lock manager
    pos = {t: 0 for t in ev}
    holds = defaultdict(dict)
    out = []
    while any(pos[t] < len(ev[t]) for t in ev):
        runnable = []
        for t in ev:
            if pos[t] >= len(ev[t]):
                continue
            tt, k, x = ev[t][pos[t]]
            if k in ("LS", "LX"):
                mode = "S" if k == "LS" else "X"
                if any(u != t and (mode == "X" or m == "X") for u, m in holds[x].items()):
                    continue
            runnable.append(t)
        if not runnable:
            return out, True
        t = r.choice(runnable)
        tt, k, x = ev[t][pos[t]]
        if k in ("LS", "LX"):
            holds[x][t] = "X" if (k == "LX" or holds[x].get(t) == "X") else "S"
        elif k == "U":
            holds[x].pop(t, None)
        out.append(ev[t][pos[t]])
        pos[t] += 1
    return out, False


def lock_str(events):
    nm = {"LS": "ls", "LX": "lx", "U": "u", "R": "r", "W": "w", "C": "c"}
    return "; ".join(("c%s" % t[1:]) if k == "C" else "%s%s(%s)" % (nm[k], t[1:], x) for t, k, x in events)


def per_txn_two_phase(events):
    """Second method: scan each transaction separately for 'unlock followed by a lock'."""
    bad = []
    for t in sorted({e[0] for e in events}):
        seq = [k for tt, k, x in events if tt == t]
        seen_unlock = False
        for k in seq:
            if k == "U":
                seen_unlock = True
            if k in ("LS", "LX") and seen_unlock:
                bad.append(t)
                break
    return bad


@gen(S, CC, "Two-phase locking", n=90, diff="hard", marks=2)
def cc_2pl(r):
    for _ in range(40):
        style = r.choice(["2pl", "2pl", "strict", "rigorous", "early"])
        events, dead = build_locked_schedule(r, nt=2, style=style)
        if dead:
            continue
        chk = D.two_pl_check(events)
        bad = per_txn_two_phase(events)
        assert chk["two_phase"] == (not bad), (events, chk, bad)
        if not chk["legal"]:
            continue
        ctx = "Lock-annotated schedule S (ls = shared lock, lx = exclusive lock, u = unlock, r/w = read/write, c = commit):\n```\n%s\n```\n" % lock_str(events)
        kind = r.choice(["two_phase", "strict", "rigorous", "which_viol", "ser"])
        if kind == "two_phase":
            return mcq(r, ctx + "Does every transaction in S follow the two-phase locking protocol?", "Yes" if chk["two_phase"] else "No", ["No" if chk["two_phase"] else "Yes", "Yes, because every access is protected by a lock", "Only if S is serial"],
                       "2PL requires each transaction to take ALL its locks before releasing ANY lock (growing phase, then shrinking phase). " + ("Every transaction's first unlock comes after its last lock: 2PL holds." if chk["two_phase"] else "Transaction(s) %s acquire a lock after having released one: not 2PL." % ", ".join(bad)))
        if kind == "which_viol":
            if chk["two_phase"]:
                continue
            return mcq(r, ctx + "Which transaction violates two-phase locking?", bad[0], [t for t in ["T1", "T2"] if t != bad[0]] + ["both", "neither"][:2], "A transaction violates 2PL when it requests a lock after releasing one. In S that is %s." % bad[0])
        if kind == "strict":
            if not chk["two_phase"]:
                continue
            return mcq(r, ctx + "Is S an execution of strict two-phase locking (every EXCLUSIVE lock is held until the transaction commits or aborts)?", "Yes" if chk["strict"] else "No", ["No" if chk["strict"] else "Yes", "Yes, all 2PL schedules are strict", "No, strict 2PL also forbids shared locks"],
                       "Strict 2PL is 2PL in which X-locks are released only after commit. " + ("Here every exclusive lock is released after the owner's commit." if chk["strict"] else "Some exclusive lock is released before the commit, so the schedule is 2PL but not strict."))
        if kind == "rigorous":
            if not chk["two_phase"]:
                continue
            return mcq(r, ctx + "Is S an execution of rigorous two-phase locking (ALL locks, shared and exclusive, are held until commit)?", "Yes" if chk["rigorous"] else "No", ["No" if chk["rigorous"] else "Yes", "Yes, rigorous 2PL is the same as basic 2PL", "No, rigorous 2PL releases shared locks early"],
                       "Rigorous 2PL holds every lock until commit. " + ("Every unlock comes after the owner's commit." if chk["rigorous"] else "At least one lock is released before the commit."))
        if kind == "ser":
            if not chk["two_phase"]:
                continue
            data_ops = [(t, k, x) for t, k, x in events if k in ("R", "W")]
            cs = not D.has_cycle(D.conflict_graph(data_ops), sorted({t for t, _, _ in data_ops}))
            assert cs, "2PL schedule must be conflict serializable"
            return mcq(r, ctx + "S obeys two-phase locking. Which of the following must be true?", "S is conflict serializable", ["S is deadlock-free", "S is cascadeless", "S is strict"],
                       "Two-phase locking guarantees conflict serializability (the lock points give a serial order). It does not prevent deadlock, and only strict/rigorous variants give cascadelessness and strictness. Precedence graph here: %s." % graph_text(D.conflict_graph(data_ops)))
    raise Skip()


@gen(S, CC, "2PL facts", n=30, diff="easy")
def cc_facts(r):
    return r.choice([
        mcq(r, "Which statement about basic two-phase locking is TRUE?", "It guarantees conflict serializability but may cause deadlock and cascading aborts", ["It guarantees conflict serializability, freedom from deadlock and from cascading aborts", "It guarantees recoverability and deadlock freedom but not serializability", "It prevents deadlocks by acquiring all locks in a fixed order"],
            "2PL ⇒ conflict serializable. It does not stop deadlocks (two transactions can wait for each other) and, because locks may be released before commit, a transaction can read uncommitted data and need cascading aborts. Strict 2PL removes cascades; conservative 2PL removes deadlock."),
        mcq(r, "Conservative (static) two-phase locking", "acquires all locks before the transaction starts, so it is deadlock-free", ["releases all locks immediately after each operation", "needs timestamps to avoid deadlock", "is the same as strict 2PL"],
            "A conservative transaction requests its whole lock set at the start and waits until all are granted, so it never holds some locks while waiting for others: no deadlock. It must know its read/write sets in advance."),
        mcq(r, "In a lock compatibility matrix, which pair of requests on the same item is compatible?", "shared and shared", ["shared and exclusive", "exclusive and shared", "exclusive and exclusive"], "Two readers do not conflict; any combination including a writer does."),
        mcq(r, "The point at which a two-phase transaction has acquired its last lock is called its", "lock point", ["commit point", "checkpoint", "validation point"], "Ordering transactions by their lock points gives an equivalent serial schedule, which is the proof that 2PL ensures conflict serializability."),
        mcq(r, "Which protocol avoids cascading aborts and gives strict schedules?", "Strict two-phase locking", ["Basic two-phase locking", "Timestamp ordering without commit control", "Wait-die"], "Holding exclusive locks until commit means nobody can read or overwrite uncommitted data."),
    ])


# ===================================================================================================== 11.2 deadlocks
@gen(S, CC, "Deadlock detection", n=60, diff="hard", marks=2)
def cc_deadlock(r):
    for _ in range(40):
        n = r.randint(3, 4)
        names = ["T%d" % i for i in range(1, n + 1)]
        edges = set()
        for _e in range(r.randint(3, 5)):
            a, b = r.sample(names, 2)
            edges.add((a, b))
        cyc = D.has_cycle(edges, names)
        # second method: Floyd–Warshall reachability
        reach = {(a, b) for a, b in edges}
        for k in names:
            for i in names:
                for j in names:
                    if (i, k) in reach and (k, j) in reach:
                        reach.add((i, j))
        in_cycle = sorted({a for a in names if (a, a) in reach})
        assert cyc == bool(in_cycle)
        kind = r.choice(["dead", "count", "victim"])
        ctx = "A wait-for graph has an edge Ti → Tj when Ti waits for a lock held by Tj. The edges are: %s.\n" % graph_text(edges)
        if kind == "dead":
            return mcq(r, ctx + "Is the system deadlocked?", "Yes" if cyc else "No", ["No" if cyc else "Yes", "Yes, whenever some transaction is waiting", "Only if at least three transactions are involved"],
                       "A deadlock exists iff the wait-for graph contains a cycle. " + ("Cycle found through %s." % ", ".join(in_cycle) if cyc else "No directed cycle exists (the graph is acyclic), so every waiting chain eventually ends at a running transaction."))
        if kind == "count":
            return nat(r, ctx + "How many transactions are on some cycle (i.e. are deadlocked)?", len(in_cycle), "A transaction is deadlocked when it can reach itself along edges. Transactions on a cycle: %s → %d." % (", ".join(in_cycle) or "none", len(in_cycle)))
        if not cyc:
            continue
        # minimum number of transactions to abort to break all cycles (feedback vertex set), brute force
        best = None
        for k in range(1, len(names) + 1):
            for sub in itertools.combinations(names, k):
                rest = [x for x in names if x not in sub]
                e2 = {(a, b) for a, b in edges if a in rest and b in rest}
                if not D.has_cycle(e2, rest):
                    best = k
                    break
            if best:
                break
        return nat(r, ctx + "What is the minimum number of transactions that must be aborted to break every deadlock?", best,
                   "Aborting a transaction removes its node and edges. The smallest set of nodes that hits every cycle has size %d (found by trying all subsets in increasing size)." % best)
    raise Skip()


@gen(S, CC, "Wait-die & wound-wait", n=70, diff="medium")
def cc_prevention(r):
    ta, tb = r.sample(range(1, 30), 2)
    pol = r.choice(["wait-die", "wound-wait"])
    kind = r.choice(["single", "single", "who_aborts", "waits"])
    if kind in ("single", "waits"):
        out = D.deadlock_policy(ta, tb, pol)
        opts = ["requester waits", "requester dies (aborts)", "holder is wounded (aborts)", "both transactions abort"]
        return mcq(r, "Deadlock prevention with timestamps (a smaller timestamp means an OLDER transaction). Transaction Treq with TS = %d requests a lock held by Tholder with TS = %d in a conflicting mode. Under %s, what happens?" % (ta, tb, pol.upper()), out, [o for o in opts if o != out],
                   "%s: %s" % (pol, {"wait-die": "an older requester WAITS for a younger holder; a younger requester DIES (is aborted and restarted with its old timestamp). Here the requester is %s, so: %s." % ("older" if ta < tb else "younger", out),
                                      "wound-wait": "an older requester WOUNDS (aborts) a younger holder; a younger requester WAITS. Here the requester is %s, so: %s." % ("older" if ta < tb else "younger", out)}[pol]))
    t1, t2 = ta, tb
    # T(ts=t1) holds X wants Y; T(ts=t2) holds Y wants X
    older, younger = ("A", "B") if t1 < t2 else ("B", "A")
    # requests happen in order: A asks Y (held by B), then B asks X (held by A)
    tsA, tsB = t1, t2
    victim = None
    # first request: A wants Y held by B
    first = D.deadlock_policy(tsA, tsB, pol)
    if "waits" in first:
        second = D.deadlock_policy(tsB, tsA, pol)          # B wants X held by A
        victim = ("B" if "dies" in second else ("A" if "wounded" in second else None))
    else:
        victim = "A" if "dies" in first else "B"
    ans = victim if victim else "nobody"
    return mcq(r, "Transaction A (TS = %d) holds a lock on X and later requests Y; transaction B (TS = %d) holds a lock on Y and later requests X, with A's request for Y arriving first. The system uses %s (smaller TS = older). Which transaction is aborted?" % (tsA, tsB, pol.upper()), ans, [x for x in ["A", "B", "nobody"] if x != ans] + ["both A and B"],
               "A requests Y first (held by B): %s. %s Following the rule, %s is the one aborted, so no cycle of waiting can ever form (that is the point of both schemes: waits only go from older to younger, or only from younger to older)." % (first, ("Then B requests X (held by A): %s." % second) if "waits" in first else "", ans))


# ===================================================================================================== 11.3 timestamp ordering
@gen(S, CC, "Timestamp ordering", n=90, diff="hard", marks=2)
def cc_ts(r):
    for _ in range(40):
        ops, _o = D.gen_schedule(r, 3, r.randint(6, 9))
        nodes = sorted({t for t, _, _ in ops})
        if len(nodes) < 3:
            continue
        perm = r.sample([1, 2, 3], 3)
        ts = {t: perm[i] for i, t in enumerate(["T1", "T2", "T3"])}
        thomas = r.random() < .4
        dead, log = D.timestamp_ordering(ops, ts, thomas)
        # second method: explicit per-item simulation
        rts, wts, d2 = {}, {}, set()
        for t, o, x in ops:
            if t in d2:
                continue
            if o == "R":
                if ts[t] < wts.get(x, 0):
                    d2.add(t)
                else:
                    rts[x] = max(rts.get(x, 0), ts[t])
            else:
                if ts[t] < rts.get(x, 0):
                    d2.add(t)
                elif ts[t] < wts.get(x, 0):
                    if not thomas:
                        d2.add(t)
                else:
                    wts[x] = ts[t]
        assert d2 == dead
        ctx = "Basic timestamp ordering%s is used with TS(T1) = %d, TS(T2) = %d, TS(T3) = %d (every item starts with R-ts = W-ts = 0). Schedule:\n```\n%s\n```\nAn aborted transaction's remaining operations are ignored.\n" % (" with the Thomas write rule" if thomas else "", ts["T1"], ts["T2"], ts["T3"], sstr(ops))
        story = "Rules: read(X) by T is rejected if TS(T) < W-ts(X); write(X) is rejected if TS(T) < R-ts(X)%s. Events: %s Aborted: %s." % (
            "; under the Thomas write rule a write with R-ts(X) ≤ TS(T) < W-ts(X) is silently skipped instead of aborting" if thomas else " or TS(T) < W-ts(X)", "; ".join(log) + "." if log else "no violations occur.", "{" + ", ".join(sorted(dead)) + "}" if dead else "none")
        kind = r.choice(["count", "which", "final_wts"])
        if kind == "count":
            return nat(r, ctx + "How many transactions are aborted?", len(dead), story)
        if kind == "which" and dead:
            corr = ", ".join(sorted(dead))
            others = ["none"] + [", ".join(c) for k in (1, 2) for c in itertools.combinations(nodes, k) if ", ".join(c) != corr]
            return mcq(r, ctx + "Which transactions are aborted?", corr, others[:4] if len(others) >= 3 else None or others, story) if len(others) >= 3 else (_ for _ in ()).throw(Skip())
        if kind == "final_wts":
            items = sorted({x for _, _, x in ops})
            x = r.choice(items)
            ww = wts.get(x, 0)
            return nat(r, ctx + "What is W-timestamp(%s) after the schedule has been processed?" % x, ww, story + " W-ts(%s) is the largest timestamp among the writes of %s that were accepted: %d." % (x, x, ww))
    raise Skip()


# ===================================================================================================== 11.4 other protocols
COMPAT = {("IS", "IS"): 1, ("IS", "IX"): 1, ("IS", "S"): 1, ("IS", "SIX"): 1, ("IS", "X"): 0, ("IX", "IX"): 1, ("IX", "S"): 0, ("IX", "SIX"): 0, ("IX", "X"): 0, ("S", "S"): 1, ("S", "SIX"): 0, ("S", "X"): 0, ("SIX", "SIX"): 0, ("SIX", "X"): 0, ("X", "X"): 0}


def compat(a, b):
    return COMPAT.get((a, b), COMPAT.get((b, a)))


@gen(S, CC, "Granularity, MVCC & optimistic control", n=70, diff="hard", marks=2)
def cc_other(r):
    kind = r.choice(["intention", "intention", "mv_read", "mv_write", "si", "validation"])
    if kind == "intention":
        a, b = r.sample(["IS", "IX", "S", "SIX", "X"], 2) if r.random() < .8 else (r.choice(["IS", "IX", "S", "SIX", "X"]),) * 2
        ok = compat(a, b)
        return mcq(r, "Multiple-granularity locking: transaction T1 holds a %s lock on a table. Can transaction T2 be granted a %s lock on the SAME table at the same time?" % (a, b), "Yes" if ok else "No", ["No" if ok else "Yes", "Yes, intention locks are always compatible", "Only if T2 is older than T1"],
                   "Compatibility matrix (✓ = compatible): IS: IS ✓ IX ✓ S ✓ SIX ✓ X ✗; IX: IX ✓ S ✗ SIX ✗ X ✗; S: S ✓ SIX ✗ X ✗; SIX: only IS; X: nothing. %s with %s is %s." % (a, b, "compatible" if ok else "not compatible"))
    if kind == "mv_read":
        vers = sorted(r.sample(range(1, 20), r.randint(3, 4)))
        t = r.randint(2, 22)
        ok = [v for v in vers if v <= t]
        if not ok:
            raise Skip()
        ans = max(ok)
        return nat(r, "Multiversion timestamp ordering: item X has versions written by transactions with timestamps %s. A transaction with timestamp %d reads X. The timestamp of the version it reads is" % (vers, t), ans,
                   "A read by TS = %d is served the version with the LARGEST write timestamp not exceeding %d: candidates %s → %d. Readers never wait and never abort in MVTO." % (t, t, ok, ans))
    if kind == "mv_write":
        return mcq(r, "In multiversion concurrency control (MVCC), which statement is correct?", "Readers do not block writers and writers do not block readers, because a reader sees an older version", ["A writer must wait until all readers of the item finish", "Every write overwrites the single stored copy of the item", "Snapshot isolation always prevents all anomalies"],
                   "MVCC keeps several versions of each item. Readers use a version consistent with their snapshot or timestamp, so no read-write blocking occurs. Snapshot isolation is not serializable: write skew is possible.")
    if kind == "si":
        return mcq(r, "Two transactions run under snapshot isolation. Both read X and Y (initially X = Y = 50 with the constraint X + Y ≥ 0), then T1 sets X = −30 and T2 sets Y = −30. They write different items. What happens?", "Both commit and the constraint X + Y ≥ 0 is violated (write skew)", ["Exactly one aborts because of a write-write conflict", "Both abort", "The constraint is preserved because the execution is serializable"],
                   "Snapshot isolation only aborts a transaction on a WRITE-WRITE conflict on the same item (first committer wins). T1 and T2 write different items, so both commit; each checked the constraint against its own snapshot, and together they violate it. This anomaly is called write skew and shows that snapshot isolation is weaker than serializability.")
    return mcq(r, "In optimistic concurrency control (validation-based), the three phases of a transaction are", "read, validation, write", ["lock, execute, unlock", "growing, shrinking, commit", "read, write, commit with locks held throughout"],
               "A transaction first reads and computes on private copies (read phase), then is checked against concurrent transactions (validation phase), and only if validation succeeds does it install its writes (write phase). Conflicts cause restarts instead of waits.")


# ===================================================================================================== 12 recovery
def make_log(r, nt=3, with_cp=True):
    items = ["X", "Y", "Z", "W"]
    vals = {x: r.randint(1, 9) * 10 for x in items}
    state, owner, log = dict(vals), {}, []
    txns = ["T%d" % i for i in range(1, nt + 1)]
    active, done = [], set()
    cp_done = False
    n = r.randint(9, 14)
    for step in range(n):
        free = [t for t in txns if t not in done and t not in active]
        c = r.random()
        if c < .25 and free:
            t = free[0]
            log.append(("start", t))
            active.append(t)
        elif c < .72 and active:
            t = r.choice(active)
            mine = [x for x in items if owner.get(x, t) == t]
            if mine:
                x = r.choice(mine)
                new = r.randint(1, 99)
                if new == state[x]:
                    new += 1
                log.append(("update", t, x, state[x], new))
                state[x] = new
                owner[x] = t
        elif c < .88 and active:
            t = r.choice(active)
            log.append(("commit", t))
            active.remove(t)
            done.add(t)
            for x in [x for x, o in owner.items() if o == t]:
                owner.pop(x)
        elif with_cp and not cp_done and len(log) > 4:
            log.append(("checkpoint", list(active)))
            cp_done = True
    return log, vals


def log_str(log):
    out = []
    for rec in log:
        if rec[0] == "start":
            out.append("<%s, start>" % rec[1])
        elif rec[0] == "update":
            out.append("<%s, %s, %d, %d>" % rec[1:])
        elif rec[0] == "commit":
            out.append("<%s, commit>" % rec[1])
        else:
            out.append("<checkpoint {%s}>" % ", ".join(rec[1]))
    return out


@gen(S, RC, "Log-based recovery", n=90, diff="hard", marks=2)
def rc_log(r):
    for _ in range(40):
        log, vals = make_log(r, nt=r.choice([3, 4]))
        res = D.recover(log, vals)
        assert res["final"] == D.committed_only_state(log, vals)
        if not res["redo"] and not res["undo"]:
            continue
        ctx = ("A database uses immediate-modification logging with write-ahead logging. Log records have the form <T, start>, <T, item, old value, new value>, <T, commit> and <checkpoint {active transactions}>. Initial values: %s. The system crashes after the last record below:\n```\n%s\n```\n"
               % (", ".join("%s = %d" % (k, v) for k, v in sorted(vals.items())), "\n".join(log_str(log))))
        story = "Recovery: the undo-list starts with the transactions active at the last checkpoint and gains every transaction that starts later; a transaction that commits moves to the redo-list. Result: redo-list = {%s}, undo-list = {%s}. Undo restores old values (backwards), redo re-applies new values (forwards)." % (", ".join(res["redo"]), ", ".join(res["undo"]))
        kind = r.choice(["redo", "undo", "value", "scanned"])
        if kind == "redo":
            return nat(r, ctx + "How many transactions are in the REDO list?", len(res["redo"]), story)
        if kind == "undo":
            return nat(r, ctx + "How many transactions are in the UNDO list?", len(res["undo"]), story)
        if kind == "scanned":
            if res["checkpoint"] < 0:
                continue
            return nat(r, ctx + "During recovery the log is scanned FORWARD from the last checkpoint record to the end. How many log records are read in this scan (not counting the checkpoint record itself)?", res["scanned"],
                       "The checkpoint is record number %d; the log has %d records, so %d records follow it. Recovery never needs the records before the checkpoint (except to undo transactions that were active at it)." % (res["checkpoint"] + 1, len(log), res["scanned"]))
        x = r.choice(sorted(vals))
        return nat(r, ctx + "What is the value of %s after recovery completes?" % x, res["final"][x], story + " Final values: %s." % ", ".join("%s = %d" % (k, v) for k, v in sorted(res["final"].items())))
    raise Skip()


@gen(S, RC, "Logging & WAL concepts", n=40, diff="easy")
def rc_concepts(r):
    return r.choice([
        mcq(r, "The write-ahead logging (WAL) rule says that", "the log record describing a change must reach stable storage before the changed data page is written to disk", ["data pages must be written to disk before the transaction commits", "the log is written only after a checkpoint", "every update must be forced to disk immediately"],
            "WAL guarantees that undo information (old values) is on stable storage before a modified page overwrites the disk copy, and that redo information is stored before commit completes. That is what makes both undo and redo possible after a crash."),
        mcq(r, "In deferred-modification logging, after a crash which transactions need work?", "Committed transactions whose changes may not have reached the database must be redone; uncommitted transactions need nothing", ["Uncommitted transactions must be undone", "Committed transactions need no action", "All transactions must be undone and redone"],
            "Deferred modification writes the database only after commit, so uncommitted transactions never changed it (no undo needed). Committed ones may not have finished writing: redo from the log."),
        mcq(r, "Which recovery technique needs NO undo but needs redo?", "Deferred database modification (NO-UNDO/REDO)", ["Immediate database modification (UNDO/REDO)", "Shadow paging", "Steal/no-force buffering"], "With deferred modification the uncommitted data never reaches the database, so only redo is required."),
        mcq(r, "A checkpoint is useful because", "recovery need only examine log records after the most recent checkpoint (plus transactions active at it)", ["it makes the database immune to crashes", "it removes the need for a log", "it forces every transaction to commit"], "Writing all dirty pages and a checkpoint record bounds the amount of log that has to be scanned and redone after a crash."),
        mcq(r, "In the steal/no-force buffer policy used with ARIES,", "uncommitted pages may be written to disk (steal) and committed pages need not be written at commit (no-force)", ["pages are never written before commit and always forced at commit", "only committed pages may be written", "the log is optional"], "Steal requires undo information in the log; no-force requires redo information. Together they give the best performance and need a full UNDO/REDO log."),
        mcq(r, "In ARIES the three recovery passes, in order, are", "analysis, redo, undo", ["undo, redo, analysis", "redo, undo, analysis", "analysis, undo, redo"], "Analysis finds the dirty pages and active transactions, redo repeats history from the earliest needed log record, and undo rolls back the loser transactions (writing compensation log records)."),
        mcq(r, "Shadow paging", "keeps two page tables (current and shadow) and needs no log for atomicity, but fragments data and is hard with concurrency", ["requires write-ahead logging", "supports fine-grained concurrent updates well", "is used by ARIES"], "At commit the current page table atomically replaces the shadow table. Aborting simply discards the current table. The drawbacks are copying overhead, loss of clustering and difficulty supporting concurrent transactions."),
    ])


from content import dbmsfix as _fix  # noqa: E402
_fix.install(__name__)
