"""Cross-check every engine in content/dbmslib.py against an independent second method.   python tools/test_dbmslib.py
A failure here means a generated question could carry a wrong answer, so this must pass before every question-pack build."""
import itertools
import os
import random
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from content import dbmslib as D  # noqa: E402

R = random.Random(2026)
bad = []


def check(name, cond, info=""):
    if not cond:
        bad.append("%s %s" % (name, info))


def rand_schema(rng, n=None, k=None):
    U = list("ABCDEF"[:n or rng.choice([3, 4, 5, 5, 6])])
    return U, D.rand_fds(rng, U, k or rng.randint(2, 5))


# ---- 1. keys, normal forms -------------------------------------------------------------------------------------------
for _ in range(1500):
    U, fds = rand_schema(R)
    check("keys", D.candidate_keys(U, fds) == D.candidate_keys_alt(U, fds), (U, fds))
    check("nf", D.highest_nf(U, fds) == D.highest_nf_bruteforce(U, fds), (U, fds))
    keys = D.candidate_keys(U, fds)
    sup = D.superkeys(U, fds)
    check("superkeys", all(any(set(k) <= set(s_) for k in keys) for s_ in sup) and all(D.closure(k, fds) >= set(U) for k in keys))
    # every superkey contains some candidate key; every minimal superkey is a candidate key
    minimal = [x for x in sup if not any(set(y) < set(x) for y in sup)]
    check("minimal superkeys", sorted(minimal) == sorted(keys), (U, fds))

# ---- 2. covers, equivalence --------------------------------------------------------------------------------------------
for _ in range(800):
    U, fds = rand_schema(R, k=R.randint(3, 7))
    mc = D.minimal_cover(fds)
    check("cover equivalent", D.fd_equivalent(fds, mc), (fds, mc))
    check("cover singleton rhs", all(len(r) == 1 for _, r in mc))
    for i, (l, r) in enumerate(mc):
        rest = mc[:i] + mc[i + 1:]
        check("cover redundant fd", not D.implies(rest, l, r), (fds, mc))
        for a in l:
            l2 = tuple(x for x in l if x != a)
            check("cover extraneous attr", not l2 or not D.implies(mc, l2, r), (fds, mc))

# ---- 3. decomposition ------------------------------------------------------------------------------------------------
for _ in range(900):
    U, fds = rand_schema(R, n=R.choice([4, 5]))
    k = R.randint(2, 3)
    parts = []
    for _ in range(k):
        parts.append(tuple(sorted(R.sample(U, R.randint(2, len(U) - 1)))))
    if set().union(*map(set, parts)) != set(U):
        continue
    check("preserve", D.preserves(parts, fds) == D.preserves_bruteforce(parts, fds), (U, fds, parts))
    ch, _rows = D.lossless_chase(U, parts, fds)
    if k == 2:
        check("lossless binary", ch == D.lossless_binary(parts[0], parts[1], fds), (U, fds, parts))
    if R.random() < 0.2:
        check("lossless instance", (not ch) or D.lossless_by_instance(U, parts, fds, R), (U, fds, parts))

for _ in range(300):
    U, fds = rand_schema(R, n=R.choice([4, 5]))
    sy = D.synthesis_3nf(U, fds)
    check("3nf covers", set().union(*map(set, sy)) == set(U), (U, fds, sy))
    check("3nf lossless", D.lossless_chase(U, sy, fds)[0], (U, fds, sy))
    check("3nf preserves", D.preserves(sy, fds), (U, fds, sy))
    for sc in sy:
        check("3nf each in 3NF", D.is_3nf(list(sc), D.project_fds(fds, sc)), (U, fds, sy, sc))
    bd = D.bcnf_decompose(U, fds)
    check("bcnf lossless", D.lossless_chase(U, bd, fds)[0], (U, fds, bd))
    for sc in bd:
        check("bcnf each in BCNF", D.is_bcnf(list(sc), D.project_fds(fds, sc)), (U, fds, bd, sc))

# ---- 4. schedules ----------------------------------------------------------------------------------------------------
for _ in range(700):
    ops, _o = D.gen_schedule(R, R.choice([2, 3]), R.randint(4, 8))
    nodes = sorted({t for t, _, _ in ops})
    g = D.conflict_graph(ops)
    cs = not D.has_cycle(g, nodes)
    check("conflict serializable", cs == D.conflict_serializable_bruteforce(ops), D.sched_str(ops))
    vs, _p = D.view_serializable(ops)
    if cs:
        check("cs implies vs", vs, D.sched_str(ops))
    full = D.with_commits(R, ops)
    check("class", D.classify_full(full) == D.classify_bruteforce(full), D.sched_str(full))
    check("parse roundtrip", D.parse_sched(D.sched_str(full)) == full, D.sched_str(full))

# ---- 5. B+ tree and extendible hashing -------------------------------------------------------------------------------
for _ in range(400):
    m = R.choice([2, 3, 4, 5, 6])
    t = D.BPlus(m)
    keys = R.sample(range(1, 200), R.randint(1, 60))
    for i, k in enumerate(keys):
        t.insert(k)
        t.check()
    flat = [k for leaf in t.leaves() for k in leaf]
    check("bplus order", flat == sorted(keys), (m, keys))
    check("bplus search", all(t.search_path(k)[1] for k in keys) and not t.search_path(1000)[1])
for _ in range(300):
    b = R.choice([1, 2, 3, 4])
    h = D.ExtendibleHash(b)
    keys = R.sample(range(0, 1024), R.randint(1, 40))
    for k in keys:
        h.insert(k)
    got = sorted(k for bk in h.buckets() for k in bk["keys"])
    check("ext keys", got == sorted(keys))
    check("ext depth", all(bk["ld"] <= h.gd for bk in h.buckets()) and len(h.dir) == 2 ** h.gd)
    check("ext capacity", all(len(bk["keys"]) <= b for bk in h.buckets()))
    for i, bk in enumerate(h.dir):
        check("ext address", all((k & ((1 << bk["ld"]) - 1)) == (i & ((1 << bk["ld"]) - 1)) for k in bk["keys"]))


# ---- 5b. second, independent B+ tree implementation (iterative, explicit path) -------------------------------------------------
def bplus_alt(m, keys):
    """Nodes are dicts; insertion walks down remembering the path, then fixes overflows bottom-up."""
    root = {"leaf": True, "keys": [], "kids": []}
    for k in keys:
        path, n = [], root
        while not n["leaf"]:
            i = 0
            while i < len(n["keys"]) and k >= n["keys"][i]:
                i += 1
            path.append((n, i))
            n = n["kids"][i]
        if k in n["keys"]:
            continue
        n["keys"] = sorted(n["keys"] + [k])
        cur = n
        while len(cur["keys"]) > m:
            if cur["leaf"]:
                cut = (len(cur["keys"]) + 1) // 2
                right = {"leaf": True, "keys": cur["keys"][cut:], "kids": []}
                cur["keys"] = cur["keys"][:cut]
                up = right["keys"][0]
            else:
                mid = len(cur["keys"]) // 2
                up = cur["keys"][mid]
                right = {"leaf": False, "keys": cur["keys"][mid + 1:], "kids": cur["kids"][mid + 1:]}
                cur["keys"], cur["kids"] = cur["keys"][:mid], cur["kids"][:mid + 1]
            if not path:
                root = {"leaf": False, "keys": [up], "kids": [cur, right]}
                break
            parent, i = path.pop()
            parent["keys"].insert(i, up)
            parent["kids"].insert(i + 1, right)
            cur = parent
    out, level = [], [root]
    while level:
        out.append([list(x["keys"]) for x in level])
        level = [c for x in level if not x["leaf"] for c in x["kids"]]
    return out


for _ in range(500):
    m = R.choice([2, 3, 4, 5])
    keys = R.sample(range(1, 300), R.randint(1, 50))
    t_ = D.BPlus(m)
    for k in keys:
        t_.insert(k)
    check("bplus second implementation", t_.levels() == bplus_alt(m, keys), (m, keys))

# ---- 5c. recovery: algorithm versus committed-only replay -----------------------------------------------------------------------
for _ in range(500):
    items = ["X", "Y", "Z", "W"]
    vals = {x: R.randint(1, 9) * 10 for x in items}
    log, state, owner = [], dict(vals), {}
    txns = ["T1", "T2", "T3", "T4"][:R.randint(2, 4)]
    active, done = [], set()
    steps = R.randint(8, 16)
    for _s in range(steps):
        c = R.random()
        free = [t for t in txns if t not in done and t not in active]
        if c < .25 and free:
            t = free[0]
            log.append(("start", t)); active.append(t)
        elif c < .75 and active:
            t = R.choice(active)
            mine = [x for x in items if owner.get(x, t) == t]
            if mine:
                x = R.choice(mine)
                new = R.randint(1, 99)
                log.append(("update", t, x, state[x], new)); state[x] = new; owner[x] = t
        elif c < .9 and active:
            t = R.choice(active)
            log.append(("commit", t)); active.remove(t); done.add(t)
            for x in [x for x, o in owner.items() if o == t]:
                owner.pop(x)
        elif c < .95:
            log.append(("checkpoint", list(active)))
    res = D.recover(log, vals)
    check("recovery", res["final"] == D.committed_only_state(log, vals), log)

# ---- 6. relational algebra vs SQLite ---------------------------------------------------------------------------------
def rel(rng, cols, n, dom):
    return D.Rel(cols, {tuple(rng.randint(1, dom) for _ in cols) for _ in range(n)})


def sqlset(conn, sql):
    return set(conn.execute(sql).fetchall())


for _ in range(400):
    A_ = rel(R, ["a", "b"], R.randint(2, 7), 4)
    B_ = rel(R, ["b", "c"], R.randint(2, 7), 4)
    T_ = rel(R, ["a", "b"], R.randint(2, 7), 4)
    c = sqlite3.connect(":memory:")
    for nm, rl in (("A", A_), ("B", B_), ("T", T_)):
        D.load(c, nm, rl.cols, rl.rows)
    check("natural join", set(D.ra_natural_join(A_, B_).rows) == sqlset(c, "SELECT DISTINCT a, b, c FROM A NATURAL JOIN B"))
    check("union", set(D.ra_union(A_, T_).rows) == sqlset(c, "SELECT a, b FROM A UNION SELECT a, b FROM T"))
    check("inter", set(D.ra_inter(A_, T_).rows) == sqlset(c, "SELECT a, b FROM A INTERSECT SELECT a, b FROM T"))
    check("diff", set(D.ra_diff(A_, T_).rows) == sqlset(c, "SELECT a, b FROM A EXCEPT SELECT a, b FROM T"))
    check("select", set(D.ra_select(A_, lambda d: d["a"] < d["b"]).rows) == sqlset(c, "SELECT a, b FROM A WHERE a < b"))
    check("project", set(D.ra_project(A_, ["b"]).rows) == sqlset(c, "SELECT DISTINCT b FROM A"))
    check("semijoin", set(D.ra_semijoin(A_, B_).rows) == sqlset(c, "SELECT a, b FROM A WHERE b IN (SELECT b FROM B)"))
    left = sqlset(c, "SELECT A.a, A.b, B.c FROM A LEFT JOIN B ON A.b = B.b")
    check("left outer", set(D.ra_outer(A_, B_, "left").rows) == left)
    full = sqlset(c, "SELECT A.a, A.b, B.c FROM A LEFT JOIN B ON A.b = B.b UNION SELECT A.a, B.b, B.c FROM B LEFT JOIN A ON A.b = B.b WHERE A.b IS NULL")
    check("full outer", set(D.ra_outer(A_, B_, "full").rows) == full)
    # division A(a, b) ÷ S(b)
    S1 = D.Rel(["b"], {(x,) for x in R.sample(range(1, 5), R.randint(1, 2))})
    D.load(c, "S1", ["b"], S1.rows)
    div = sqlset(c, "SELECT DISTINCT a FROM A x WHERE NOT EXISTS (SELECT * FROM S1 WHERE NOT EXISTS (SELECT * FROM A y WHERE y.a = x.a AND y.b = S1.b))")
    check("division", set(D.ra_divide(A_, S1).rows) == div)

# ---- 7. MVD sanity ---------------------------------------------------------------------------------------------------
rows = [(1, "x", "p"), (1, "x", "q"), (1, "y", "p"), (1, "y", "q")]
check("mvd holds", D.mvd_holds(rows, ["A", "B", "C"], ["A"], ["B"]))
check("mvd fails", not D.mvd_holds(rows[:3], ["A", "B", "C"], ["A"], ["B"]))

print("dbmslib self-test:", "OK" if not bad else "%d FAILURES" % len(bad))
for b in bad[:20]:
    print("  FAIL", b)
sys.exit(1 if bad else 0)
