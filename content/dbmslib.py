"""Reference engines for the Databases question bank and lessons.

Every function here is an independent, definition-level implementation; tools/test_dbmslib.py cross-checks each one against a
second method (brute force, SQLite, or the JS widgets), so a question whose answer comes from this module is verified twice.
Nothing here depends on the question kit."""
import itertools
import math
import re
import sqlite3
from collections import Counter, defaultdict, deque


# ===================================================================================================================
# 1. Functional dependencies and normal forms        FD = (lhs_tuple, rhs_tuple)
# ===================================================================================================================
def closure(attrs, fds):
    c = set(attrs)
    changed = True
    while changed:
        changed = False
        for l, r in fds:
            if set(l) <= c and not set(r) <= c:
                c |= set(r)
                changed = True
    return c


def closure_trace(attrs, fds):
    """[(fd_used, closure_after)] for a worked explanation of X⁺."""
    c, steps = set(attrs), []
    changed = True
    while changed:
        changed = False
        for l, r in fds:
            if set(l) <= c and not set(r) <= c:
                c |= set(r)
                steps.append(((l, r), set(c)))
                changed = True
    return steps


def s(x):
    return "".join(sorted(x)) if not isinstance(x, str) else x


def fdstr(fds):
    return ", ".join("%s → %s" % ("".join(l), "".join(r)) for l, r in fds)


def parse_fds(text):
    out = []
    for part in re.split(r"[,;]", text):
        if "->" in part or "→" in part:
            l, r = re.split(r"->|→", part)
            out.append((tuple(sorted(l.strip().replace(" ", ""))), tuple(sorted(r.strip().replace(" ", "")))))
    return out


def subsets(U, lo=1):
    U = sorted(U)
    for k in range(lo, len(U) + 1):
        for c in itertools.combinations(U, k):
            yield c


def superkeys(U, fds):
    return [c for c in subsets(U) if closure(c, fds) >= set(U)]


def candidate_keys(U, fds):
    """All candidate keys, smallest first (brute force over subsets by size; minimality by superset check)."""
    keys = []
    for k in range(1, len(U) + 1):
        for sub in itertools.combinations(sorted(U), k):
            if closure(sub, fds) >= set(U) and not any(set(x) <= set(sub) for x in keys):
                keys.append(sub)
    return keys


def candidate_keys_alt(U, fds):
    """Second method: attributes never on a right-hand side must be in every key; start from them and add the rest."""
    U = set(U)
    rhs = set().union(*[set(r) for _, r in fds]) if fds else set()
    lhs = set().union(*[set(l) for l, _ in fds]) if fds else set()
    must = U - rhs
    if closure(must, fds) >= U:
        return [tuple(sorted(must))]
    mid = sorted((lhs & rhs) - must)
    keys = []
    for k in range(0, len(mid) + 1):
        for extra in itertools.combinations(mid, k):
            cand = must | set(extra)
            if closure(cand, fds) >= U and not any(set(x) <= cand for x in keys):
                keys.append(tuple(sorted(cand)))
    return sorted(keys, key=lambda x: (len(x), x))


def prime_attrs(U, fds):
    return {a for k in candidate_keys(U, fds) for a in k}


def implies(fds, l, r):
    return set(r) <= closure(l, fds)


def fd_equivalent(F, G):
    return all(implies(G, l, r) for l, r in F) and all(implies(F, l, r) for l, r in G)


def minimal_cover(fds):
    """Canonical cover: single-attribute RHS, no extraneous LHS attribute, no redundant FD. Deterministic (sorted)."""
    g = sorted({(tuple(sorted(l)), (a,)) for l, r in fds for a in r if a not in l})
    changed = True
    while changed:
        changed = False
        for i, (l, r) in enumerate(g):
            for a in l:
                l2 = tuple(x for x in l if x != a)
                if l2 and set(r) <= closure(l2, g):
                    g[i] = (l2, r)
                    l = l2
                    changed = True
        g = sorted(set(g))
        for fd in list(g):
            rest = [x for x in g if x != fd]
            if implies(rest, *fd):
                g = rest
                changed = True
                break
    return sorted(set(g))


def f_plus_nontrivial(U, fds):
    """All non-trivial FDs X → A implied by F with a single attribute A ∉ X (X any subset): the definition-level F⁺ view."""
    out = []
    for X in subsets(U):
        cl = closure(X, fds)
        for a in sorted(cl - set(X)):
            out.append((X, a))
    return out


def is_bcnf(U, fds):
    return all(closure(l, fds) >= set(U) for l, r in fds if not set(r) <= set(l))


def is_3nf(U, fds):
    prime = prime_attrs(U, fds)
    return all(closure(l, fds) >= set(U) or set(r) - set(l) <= prime for l, r in fds if not set(r) <= set(l))


def partial_dependencies(U, fds):
    """[(X, A)] where X is a proper subset of a candidate key and a non-prime A ∈ X⁺ (a 2NF violation)."""
    keys = candidate_keys(U, fds)
    prime = {a for k in keys for a in k}
    out = []
    for k in keys:
        for n in range(1, len(k)):
            for X in itertools.combinations(k, n):
                for a in sorted(closure(X, fds) - set(X)):
                    if a not in prime:
                        out.append((X, a))
    return out


def is_2nf(U, fds):
    return not partial_dependencies(U, fds)


def highest_nf(U, fds):
    if is_bcnf(U, fds):
        return "BCNF"
    if is_3nf(U, fds):
        return "3NF"
    if is_2nf(U, fds):
        return "2NF"
    return "1NF"


def highest_nf_bruteforce(U, fds):
    """Second method: test every non-trivial FD of the full closure F⁺ against the definitions."""
    U = set(U)
    keys = candidate_keys(U, fds)
    prime = {a for k in keys for a in k}
    sup = lambda X: closure(X, fds) >= U
    plus = f_plus_nontrivial(U, fds)
    if all(sup(X) for X, a in plus):
        return "BCNF"
    if all(sup(X) or a in prime for X, a in plus):
        return "3NF"
    for X, a in plus:
        if a not in prime and any(set(X) < set(k) for k in keys):
            return "1NF"
    return "2NF"


def project_fds(fds, attrs):
    """FDs holding on a sub-schema: X → (X⁺ ∩ attrs − X) for every X ⊆ attrs (non-redundant listing not attempted)."""
    out = []
    attrs = sorted(attrs)
    for X in subsets(attrs):
        rest = tuple(sorted((closure(X, fds) & set(attrs)) - set(X)))
        if rest:
            out.append((X, rest))
    return out


def preserves(parts, fds):
    """Iterative test without computing projected FDs (Ullman): grow Z from X using only the parts."""
    for l, r in fds:
        z = set(l)
        changed = True
        while changed:
            changed = False
            for R in parts:
                t = closure(z & set(R), fds) & set(R)
                if not t <= z:
                    z |= t
                    changed = True
        if not set(r) <= z:
            return False
    return True


def preserves_bruteforce(parts, fds):
    """Second method: union of projected FDs implies every original FD."""
    union = []
    for R in parts:
        union += project_fds(fds, R)
    return all(implies(union, l, r) for l, r in fds)


def lossless_chase(U, parts, fds):
    """Tableau chase. Returns (lossless, final_rows)."""
    U = sorted(U)
    rows = []
    for i, R in enumerate(parts):
        rows.append({a: ("a", a) if a in R else ("b", i, a) for a in U})
    changed = True
    while changed:
        changed = False
        for l, r in fds:
            groups = defaultdict(list)
            for row in rows:
                groups[tuple(row[a] for a in l)].append(row)
            for g in groups.values():
                if len(g) < 2:
                    continue
                for a in r:
                    vals = {row[a] for row in g}
                    if len(vals) > 1:
                        tgt = min(vals, key=lambda v: (v[0] != "a", v))     # prefer the distinguished symbol
                        for row in rows:
                            if row[a] in vals and row[a] != tgt:
                                row[a] = tgt
                        changed = True
    ok = any(all(row[a][0] == "a" for a in U) for row in rows)
    return ok, rows


def lossless_binary(R1, R2, fds):
    inter = set(R1) & set(R2)
    cl = closure(inter, fds)
    return cl >= set(R1) or cl >= set(R2)


def lossless_by_instance(U, parts, fds, rng, trials=40, size=6, dom=3):
    """Third method: random relation instances satisfying F; lossless iff join of projections equals the relation in every trial."""
    U = sorted(U)
    for _ in range(trials):
        rel = set()
        for _ in range(size * 3):
            t = {a: rng.randint(0, dom) for a in U}
            cand = rel | {tuple(t[a] for a in U)}
            if satisfies(cand, U, fds):
                rel = cand
            if len(rel) >= size:
                break
        projs = [{tuple(dict(zip(U, t))[a] for a in sorted(R)) for t in rel} for R in parts]
        if natural_join_all(U, parts, projs) != rel:
            return False
    return True


def satisfies(rel, U, fds):
    U = sorted(U)
    idx = {a: i for i, a in enumerate(U)}
    for l, r in fds:
        seen = {}
        for t in rel:
            k = tuple(t[idx[a]] for a in l)
            v = tuple(t[idx[a]] for a in r)
            if seen.setdefault(k, v) != v:
                return False
    return True


def natural_join_all(U, parts, projs):
    U = sorted(U)
    cur = None
    cols = None
    for R, P in zip(parts, projs):
        Rs = sorted(R)
        if cur is None:
            cur, cols = {tuple(t) for t in P}, Rs
            continue
        common = [a for a in cols if a in Rs]
        newcols = cols + [a for a in Rs if a not in cols]
        nxt = set()
        for t in cur:
            for u in P:
                if all(t[cols.index(a)] == u[Rs.index(a)] for a in common):
                    nxt.add(tuple(t) + tuple(u[Rs.index(a)] for a in Rs if a not in cols))
        cur, cols = nxt, newcols
    order = [cols.index(a) for a in U]
    return {tuple(t[i] for i in order) for t in cur}


def synthesis_3nf(U, fds):
    """3NF synthesis: minimal cover → one schema per LHS group → add a key schema if none contains a key → drop subsumed schemas."""
    mc = minimal_cover(fds)
    groups = defaultdict(set)
    for l, r in mc:
        groups[tuple(sorted(l))] |= set(l) | set(r)
    schemas = [tuple(sorted(v)) for k, v in sorted(groups.items())]
    keys = candidate_keys(U, fds)
    if not any(set(k) <= set(sc) for sc in schemas for k in keys):
        schemas.append(keys[0])
    out = []
    for sc in schemas:
        if not any(set(sc) < set(o) or (set(sc) == set(o) and out.count(o)) for o in schemas if o != sc) and sc not in out:
            out.append(sc)
    return sorted(out)


def bcnf_decompose(U, fds):
    """Textbook BCNF decomposition: split on the first violating FD X → X⁺ (sorted order), recurse; FDs projected by closure."""
    result = []

    def go(R):
        R = tuple(sorted(R))
        proj = project_fds(fds, R)
        for X in subsets(R):
            cl = closure(X, fds) & set(R)
            if cl != set(R) and cl != set(X):
                R1 = tuple(sorted(cl))
                R2 = tuple(sorted(set(X) | (set(R) - cl)))
                go(R1)
                go(R2)
                return
        result.append(R)

    go(U)
    uniq = []
    for R in sorted(set(result)):
        if not any(set(R) < set(o) for o in result):
            uniq.append(R)
    return uniq


def rand_fds(r, U, k):
    fds = set()
    while len(fds) < k:
        l = tuple(sorted(r.sample(U, r.choice([1, 1, 2]))))
        rhs = r.choice([a for a in U if a not in l])
        fds.add((l, (rhs,)))
    return sorted(fds)


# ---- multivalued dependencies (checked on instances) ----------------------------------------------------------------
def mvd_holds(rows, cols, X, Y):
    """X →→ Y holds in the relation (list of tuples) iff swapping the Y-parts of two tuples agreeing on X stays inside the relation."""
    idx = {c: i for i, c in enumerate(cols)}
    Z = [c for c in cols if c not in X and c not in Y]
    S = set(rows)
    for t1 in rows:
        for t2 in rows:
            if all(t1[idx[a]] == t2[idx[a]] for a in X):
                t3 = list(t1)
                for a in Y:
                    t3[idx[a]] = t2[idx[a]]
                if tuple(t3) not in S:
                    return False
    return True


# ===================================================================================================================
# 2. Relational algebra on small relations (set semantics)
# ===================================================================================================================
class Rel:
    def __init__(self, cols, rows):
        self.cols = list(cols)
        self.rows = sorted(set(tuple(r) for r in rows), key=lambda t: tuple((x is None, 0 if x is None else x) for x in t))

    def __len__(self):
        return len(self.rows)

    def __eq__(self, o):
        return self.cols == o.cols and set(self.rows) == set(o.rows)

    def idx(self, c):
        return self.cols.index(c)

    def as_dicts(self):
        return [dict(zip(self.cols, t)) for t in self.rows]


def ra_select(R, pred):
    return Rel(R.cols, [t for t, d in zip(R.rows, R.as_dicts()) if pred(d)])


def ra_project(R, cols):
    return Rel(cols, [tuple(d[c] for c in cols) for d in R.as_dicts()])


def ra_rename(R, mapping):
    return Rel([mapping.get(c, c) for c in R.cols], R.rows)


def ra_union(A, B):
    assert A.cols == B.cols
    return Rel(A.cols, set(A.rows) | set(B.rows))


def ra_inter(A, B):
    assert A.cols == B.cols
    return Rel(A.cols, set(A.rows) & set(B.rows))


def ra_diff(A, B):
    assert A.cols == B.cols
    return Rel(A.cols, set(A.rows) - set(B.rows))


def ra_cross(A, B):
    assert not set(A.cols) & set(B.cols)
    return Rel(A.cols + B.cols, [a + b for a in A.rows for b in B.rows])


def ra_theta_join(A, B, pred):
    X = ra_cross(A, B)
    return ra_select(X, pred)


def ra_natural_join(A, B):
    common = [c for c in A.cols if c in B.cols]
    extra = [c for c in B.cols if c not in A.cols]
    rows = []
    for a, da in zip(A.rows, A.as_dicts()):
        for db_ in B.as_dicts():
            if all(da[c] == db_[c] for c in common):
                rows.append(a + tuple(db_[c] for c in extra))
    return Rel(A.cols + extra, rows)


def ra_outer(A, B, kind):
    """kind in left, right, full — natural outer join with None for missing."""
    common = [c for c in A.cols if c in B.cols]
    extra = [c for c in B.cols if c not in A.cols]
    rows, matchedB = [], set()
    for da in A.as_dicts():
        hit = False
        for j, db_ in enumerate(B.as_dicts()):
            if all(da[c] == db_[c] for c in common):
                rows.append(tuple(da[c] for c in A.cols) + tuple(db_[c] for c in extra))
                matchedB.add(j)
                hit = True
        if not hit and kind in ("left", "full"):
            rows.append(tuple(da[c] for c in A.cols) + (None,) * len(extra))
    if kind in ("right", "full"):
        for j, db_ in enumerate(B.as_dicts()):
            if j not in matchedB:
                rows.append(tuple(db_[c] if c in common else None for c in A.cols) + tuple(db_[c] for c in extra))
    return Rel(A.cols + extra, rows)


def ra_semijoin(A, B):
    common = [c for c in A.cols if c in B.cols]
    keys = {tuple(d[c] for c in common) for d in B.as_dicts()}
    return Rel(A.cols, [t for t, d in zip(A.rows, A.as_dicts()) if tuple(d[c] for c in common) in keys])


def ra_divide(A, B):
    """A(X ∪ Y) ÷ B(Y)."""
    Y = B.cols
    X = [c for c in A.cols if c not in Y]
    need = {tuple(d[c] for c in Y) for d in B.as_dicts()}
    groups = defaultdict(set)
    for d in A.as_dicts():
        groups[tuple(d[c] for c in X)].add(tuple(d[c] for c in Y))
    return Rel(X, [x for x, ys in groups.items() if need <= ys])


def ra_group(A, by, aggs):
    """aggs: [(out_name, fn, col)] with fn in count/sum/min/max/avg (NULL-free input)."""
    groups = defaultdict(list)
    for d in A.as_dicts():
        groups[tuple(d[c] for c in by)].append(d)
    fns = {"count": lambda v: len(v), "sum": sum, "min": min, "max": max, "avg": lambda v: sum(v) / len(v)}
    rows = []
    for k, ds in groups.items():
        rows.append(k + tuple(fns[f]([d[c] for d in ds] if c else ds) for _, f, c in aggs))
    return Rel(list(by) + [a[0] for a in aggs], rows)


def fmt_rel(name, R, none="NULL"):
    """Fixed-width text table for question statements."""
    cells = [[str(c) for c in R.cols]] + [[none if v is None else str(v) for v in t] for t in R.rows]
    w = [max(len(row[i]) for row in cells) for i in range(len(R.cols))]
    line = lambda row: " | ".join(x.ljust(w[i]) for i, x in enumerate(row))
    return "%s\n%s\n%s\n%s" % (name, line(cells[0]), "-+-".join("-" * x for x in w), "\n".join(line(r) for r in cells[1:]))


def fenced(*blocks):
    return "```\n" + "\n\n".join(blocks) + "\n```"


# ===================================================================================================================
# 3. SQLite helpers (ground truth for SQL questions)
# ===================================================================================================================
def new_conn(fk=True):
    c = sqlite3.connect(":memory:")
    if fk:
        c.execute("PRAGMA foreign_keys = ON")
    return c


def load(conn, name, cols, rows, types=None, extra=""):
    types = types or ["INT"] * len(cols)
    conn.execute("CREATE TABLE %s(%s%s)" % (name, ", ".join("%s %s" % (c, t) for c, t in zip(cols, types)), (", " + extra) if extra else ""))
    conn.executemany("INSERT INTO %s VALUES(%s)" % (name, ",".join("?" * len(cols))), rows)


def query(conn, sql):
    return conn.execute(sql).fetchall()


def rows_str(rows, none="NULL"):
    return "{" + ", ".join("(" + ", ".join(none if v is None else str(v) for v in t) + ")" for t in rows) + "}"


# ===================================================================================================================
# 4. Storage, hashing and B+ trees
# ===================================================================================================================
def ceil_div(a, b):
    return -(-a // b)


def blocking_factor(B, R):
    return B // R


def file_blocks(N, bf):
    return ceil_div(N, bf)


def index_levels(first_level_entries, fanout):
    """Number of index levels of a multilevel index built until the top level fits in one block."""
    lv, cur = 1, ceil_div(first_level_entries, fanout)
    while cur > 1:
        cur = ceil_div(cur, fanout)
        lv += 1
    return lv


class BPlus:
    """B+ tree with at most m keys per node (leaf and internal). Overflow rule (documented in the lesson and in every question):
    a leaf with m+1 keys splits into ⌈(m+1)/2⌉ and ⌊(m+1)/2⌋ keys and the first key of the right node is COPIED up;
    an internal node with m+1 keys moves its key at index ⌊(m+1)/2⌋ up (left keeps the first ⌊(m+1)/2⌋ keys)."""

    class Node:
        def __init__(self, leaf):
            self.leaf, self.keys, self.kids = leaf, [], []

    def __init__(self, m):
        self.m = m
        self.root = BPlus.Node(True)

    def insert(self, k):
        split = self._ins(self.root, k)
        if split:
            key, right = split
            nr = BPlus.Node(False)
            nr.keys, nr.kids = [key], [self.root, right]
            self.root = nr

    def _ins(self, n, k):
        if n.leaf:
            if k in n.keys:
                return None
            n.keys.append(k)
            n.keys.sort()
            if len(n.keys) > self.m:
                half = (len(n.keys) + 1) // 2
                right = BPlus.Node(True)
                right.keys = n.keys[half:]
                n.keys = n.keys[:half]
                return right.keys[0], right
            return None
        i = sum(1 for x in n.keys if k >= x)
        sp = self._ins(n.kids[i], k)
        if sp:
            key, right = sp
            n.keys.insert(i, key)
            n.kids.insert(i + 1, right)
            if len(n.keys) > self.m:
                mid = (len(n.keys)) // 2
                up = n.keys[mid]
                r = BPlus.Node(False)
                r.keys, r.kids = n.keys[mid + 1:], n.kids[mid + 1:]
                n.keys, n.kids = n.keys[:mid], n.kids[:mid + 1]
                return up, r
        return None

    def height(self):
        h, n = 1, self.root
        while not n.leaf:
            n = n.kids[0]
            h += 1
        return h

    def levels(self):
        out, cur = [], [self.root]
        while cur:
            out.append([list(n.keys) for n in cur])
            cur = [c for n in cur if not n.leaf for c in n.kids]
        return out

    def node_count(self):
        return sum(len(l) for l in self.levels())

    def leaf_count(self):
        return len(self.levels()[-1])

    def leaves(self):
        return self.levels()[-1]

    def search_path(self, k):
        n, path = self.root, []
        while True:
            path.append(list(n.keys))
            if n.leaf:
                return path, k in n.keys
            n = n.kids[sum(1 for x in n.keys if k >= x)]

    def check(self):
        """Structural invariants: sorted keys inside their ranges, equal leaf depth, occupancy bounds (the root is exempt)."""
        depths = set()
        min_leaf = (self.m + 1) // 2
        min_int = self.m // 2

        def go(n, d, lo, hi, is_root):
            assert n.keys == sorted(n.keys), "unsorted"
            assert all((lo is None or k >= lo) and (hi is None or k < hi) for k in n.keys), "key outside its range"
            assert len(n.keys) <= self.m, "overflow"
            if n.leaf:
                depths.add(d)
                assert is_root or len(n.keys) >= min_leaf, "leaf underflow"
                return
            assert len(n.kids) == len(n.keys) + 1, "fanout"
            assert (len(n.keys) >= 1) if is_root else (len(n.keys) >= min_int), "internal underflow"
            bounds = [lo] + n.keys + [hi]
            for i, c in enumerate(n.kids):
                go(c, d + 1, bounds[i], bounds[i + 1], False)

        go(self.root, 1, None, None, True)
        assert len(depths) == 1, "leaf depth"
        return True


def bplus_min_leaf_keys(m):
    return (m + 1) // 2        # ⌈m/2⌉


def hash_bucket_load(keys, nb, h=lambda k, nb: k % nb):
    c = Counter(h(k, nb) for k in keys)
    return [c.get(i, 0) for i in range(nb)]


class ExtendibleHash:
    """Directory indexed by the LAST (least significant) d bits of the key; bucket capacity b."""

    def __init__(self, b):
        self.b, self.gd = b, 1
        self.dir = [{"ld": 1, "keys": []}, {"ld": 1, "keys": []}]

    def _idx(self, k):
        return k & ((1 << self.gd) - 1)

    def insert(self, k):
        while True:
            bk = self.dir[self._idx(k)]
            if k in bk["keys"]:
                return
            if len(bk["keys"]) < self.b:
                bk["keys"].append(k)
                return
            if bk["ld"] == self.gd:
                self.dir = self.dir + self.dir
                self.gd += 1
            n0, n1 = {"ld": bk["ld"] + 1, "keys": []}, {"ld": bk["ld"] + 1, "keys": []}
            bit = 1 << bk["ld"]
            for key in bk["keys"]:
                (n1 if key & bit else n0)["keys"].append(key)
            for i in range(len(self.dir)):
                if self.dir[i] is bk:
                    self.dir[i] = n1 if i & bit else n0

    def buckets(self):
        seen, out = set(), []
        for b in self.dir:
            if id(b) not in seen:
                seen.add(id(b))
                out.append(b)
        return out


# ===================================================================================================================
# 5. Transactions: schedules
# ===================================================================================================================
def gen_schedule(r, nt=3, nops=7):
    items = ["X", "Y", "Z"][:r.randint(2, 3)]
    ops = []
    for _ in range(nops):
        ops.append(("T%d" % r.randint(1, nt), r.choice("RW"), r.choice(items)))
    order = ["T%d" % i for i in range(1, nt + 1)]
    r.shuffle(order)
    return ops, order


def conflicts(a, b):
    return a[0] != b[0] and a[2] is not None and a[2] == b[2] and "W" in (a[1], b[1]) and a[1] in "RW" and b[1] in "RW"


def conflict_graph(ops, nt=None):
    edges = set()
    for i, a in enumerate(ops):
        for b in ops[i + 1:]:
            if conflicts(a, b):
                edges.add((a[0], b[0]))
    return edges


def has_cycle(edges, nodes):
    adj = {n: [b for a, b in edges if a == n] for n in nodes}
    state = {}

    def dfs(u):
        state[u] = 1
        for v in adj[u]:
            if state.get(v) == 1 or (v not in state and dfs(v)):
                return True
        state[u] = 2
        return False
    return any(n not in state and dfs(n) for n in nodes)


def topo_orders(edges, nodes):
    return [p for p in itertools.permutations(sorted(nodes)) if all(p.index(a) < p.index(b) for a, b in edges)]


def topo_count(edges, nodes):
    return len(topo_orders(edges, nodes))


def conflict_serializable_bruteforce(ops):
    """Second method: reachable serial schedule by swapping adjacent non-conflicting operations of different transactions."""
    ops = [o for o in ops if o[1] in "RW"]
    nodes = sorted({o[0] for o in ops})
    serial = {tuple(o for t in p for o in ops if o[0] == t) for p in itertools.permutations(nodes)}
    start = tuple(ops)
    seen, dq = {start}, deque([start])
    while dq:
        cur = dq.popleft()
        if cur in serial:
            return True
        for i in range(len(cur) - 1):
            a, b = cur[i], cur[i + 1]
            if a[0] != b[0] and not conflicts(a, b):
                nxt = cur[:i] + (b, a) + cur[i + 2:]
                if nxt not in seen:
                    seen.add(nxt)
                    dq.append(nxt)
    return False


def reads_from(ops):
    """Set of (reader, writer-or-None, item) in the order given (the last write before each read)."""
    last, out = {}, []
    for t, o, x in ops:
        if o == "R":
            out.append((t, last.get(x), x))
        elif o == "W":
            last[x] = t
    return out


def final_writes(ops):
    last = {}
    for t, o, x in ops:
        if o == "W":
            last[x] = t
    return last


def view_serializable(ops):
    """Brute force over serial orders: same reads-from multiset and same final writers."""
    ops = [o for o in ops if o[1] in "RW"]
    nodes = sorted({o[0] for o in ops})
    want_rf, want_fw = Counter(reads_from(ops)), final_writes(ops)
    for p in itertools.permutations(nodes):
        ser = [o for t in p for o in ops if o[0] == t]
        if Counter(reads_from(ser)) == want_rf and final_writes(ser) == want_fw:
            return True, p
    return False, None


def with_commits(r, ops):
    last = {t: i for i, (t, o, x) in enumerate(ops)}
    full, pending = [], []
    for i, op in enumerate(ops):
        full.append(op)
        for t in sorted(last):
            if last[t] == i:
                if r.random() < 0.5:
                    full.append((t, "C", None))
                else:
                    pending.append(t)
    r.shuffle(pending)
    return full + [(t, "C", None) for t in pending]


def classify_full(full):
    """Strongest recoverability class: non-recoverable / recoverable but not ACA / ACA but not strict / strict (all transactions commit)."""
    cpos = {t: i for i, (t, o, x) in enumerate(full) if o == "C"}
    rec = aca = strict = True
    last_writer = {}
    for i, (t, o, x) in enumerate(full):
        if o == "C":
            continue
        w = last_writer.get(x)
        if o == "R" and w and w != t:
            if cpos[w] > cpos[t]:
                rec = False
            if cpos[w] > i:
                aca = False
                strict = False
        if o == "W":
            if w and w != t and cpos[w] > i:
                strict = False
            last_writer[x] = t
    return "non-recoverable" if not rec else ("recoverable but not cascadeless (ACA)" if not aca else ("cascadeless (ACA) but not strict" if not strict else "strict"))


def classify_bruteforce(full):
    """Second method straight from the definitions over (reader, writer) pairs with explicit positions."""
    pos_c = {t: i for i, (t, o, x) in enumerate(full) if o == "C"}
    rec = aca = strict = True
    for i, (t, o, x) in enumerate(full):
        if o not in "RW":
            continue
        # the last other-transaction write to x before i, i.e. the one this operation depends on
        prev = None
        for j in range(i - 1, -1, -1):
            tj, oj, xj = full[j]
            if oj == "W" and xj == x:
                prev = (j, tj)
                break
        if prev and prev[1] != t:
            j, w = prev
            if o == "R" and pos_c[w] > pos_c[t]:
                rec = False
            if pos_c[w] > i:
                if o == "R":
                    aca = False
                strict = False
    return "non-recoverable" if not rec else ("recoverable but not cascadeless (ACA)" if not aca else ("cascadeless (ACA) but not strict" if not strict else "strict"))


def sched_str(ops):
    return "; ".join(("c%s" % t[1:]) if o == "C" else ("%s%s(%s)" % ("r" if o == "R" else "w", t[1:], x)) for t, o, x in ops)


def parse_sched(text):
    out = []
    for p in re.split(r"[;,]\s*", text.strip()):
        m = re.fullmatch(r"([rwcRWC])(\d+)(?:\((\w+)\))?", p.strip())
        if m:
            out.append(("T" + m.group(2), m.group(1).upper(), m.group(3)))
    return out


def timestamp_ordering(ops, ts, thomas=False):
    """Basic TO. Returns (aborted_set, log) — aborted transactions' later operations are ignored."""
    rts, wts, dead, log = {}, {}, set(), []
    for t, o, x in ops:
        if t in dead or o not in "RW":
            continue
        if o == "R":
            if ts[t] < wts.get(x, 0):
                dead.add(t)
                log.append("%s aborts at r(%s): TS %d < W-ts %d" % (t, x, ts[t], wts.get(x, 0)))
            else:
                rts[x] = max(rts.get(x, 0), ts[t])
        else:
            if ts[t] < rts.get(x, 0):
                dead.add(t)
                log.append("%s aborts at w(%s): TS %d < R-ts %d" % (t, x, ts[t], rts.get(x, 0)))
            elif ts[t] < wts.get(x, 0):
                if thomas:
                    log.append("%s's w(%s) is ignored (Thomas write rule)" % (t, x))
                else:
                    dead.add(t)
                    log.append("%s aborts at w(%s): TS %d < W-ts %d" % (t, x, ts[t], wts.get(x, 0)))
            else:
                wts[x] = ts[t]
    return dead, log


def two_pl_check(events):
    """events: list of (txn, kind, item) with kind in LS, LX, U, R, W, C. Returns dict: legal, two_phase, strict, rigorous, deadlock-free info."""
    held = defaultdict(dict)      # item -> {txn: mode}
    shrinking = set()
    legal = two_phase = True
    strict = rigorous = True
    committed = set()
    written = defaultdict(set)
    for t, k, x in events:
        if k in ("LS", "LX"):
            mode = "S" if k == "LS" else "X"
            for u, m in held[x].items():
                if u != t and (mode == "X" or m == "X"):
                    legal = False
            held[x][t] = "X" if (held[x].get(t) == "X" or mode == "X") else "S"
            if t in shrinking:
                two_phase = False
        elif k == "U":
            if held[x].get(t) == "X" and t not in committed:
                strict = False
            if t not in committed:
                rigorous = False
            held[x].pop(t, None)
            shrinking.add(t)
        elif k == "C":
            committed.add(t)
        elif k in ("R", "W"):
            need = "S" if k == "R" else "X"
            have = held[x].get(t)
            if have is None or (need == "X" and have == "S"):
                legal = False
    return dict(legal=legal, two_phase=two_phase, strict=strict and two_phase, rigorous=rigorous and two_phase)


def wait_for_edges(holds, waits):
    """holds: {item: {txn: mode}}, waits: [(txn, item, mode)] -> edges waiter -> holder."""
    edges = set()
    for t, x, mode in waits:
        for u, m in holds.get(x, {}).items():
            if u != t and (mode == "X" or m == "X"):
                edges.add((t, u))
    return edges


def deadlock_policy(requester_ts, holder_ts, policy):
    """wait-die / wound-wait decision; smaller timestamp = older. Returns who acts: 'requester waits|dies', 'holder aborted|requester waits'."""
    if policy == "wait-die":
        return "requester waits" if requester_ts < holder_ts else "requester dies (aborts)"
    return "holder is wounded (aborts)" if requester_ts < holder_ts else "requester waits"


# ===================================================================================================================
# 6. Recovery
# ===================================================================================================================
def recover(log, start_values=None):
    """Recovery after a crash at the END of `log` (immediate-modification logging with fuzzy-free checkpoints, Korth/Silberschatz style).
    Records: ('start',T) ('update',T,X,old,new) ('commit',T) ('checkpoint',[active transactions]).
    1. undo-list = transactions active at the last checkpoint (empty if none); redo-list = {}.
    2. Scan forward from the last checkpoint: <T start> adds T to the undo-list; <T commit> moves T to the redo-list.
    3. Undo every update of the undo-list (backwards over the whole log), then redo every update of the redo-list (forwards from the checkpoint).
    Returns redo, undo (sorted), the values after recovery, and the number of log records read in the forward scan."""
    cp = max([i for i, r in enumerate(log) if r[0] == "checkpoint"], default=-1)
    undo = set(log[cp][1]) if cp >= 0 else set()
    redo = set()
    for r in log[cp + 1:]:
        if r[0] == "start":
            undo.add(r[1])
        elif r[0] == "commit":
            undo.discard(r[1])
            redo.add(r[1])
    vals = dict(start_values or {})
    for r in log:                                   # the disk may contain any subset of the updates: worst case, all of them
        if r[0] == "update":
            vals[r[2]] = r[4]
    for r in reversed(log):                         # undo, newest first
        if r[0] == "update" and r[1] in undo:
            vals[r[2]] = r[3]
    for r in log[cp + 1:]:                          # redo, oldest first
        if r[0] == "update" and r[1] in redo:
            vals[r[2]] = r[4]
    return dict(redo=sorted(redo), undo=sorted(undo), final=vals, scanned=len(log) - (cp + 1), checkpoint=cp)


def committed_only_state(log, start_values):
    """Second method: replay only the updates of committed transactions in log order (correct for strict logs)."""
    committed = {r[1] for r in log if r[0] == "commit"}
    vals = dict(start_values)
    for r in log:
        if r[0] == "update" and r[1] in committed:
            vals[r[2]] = r[4]
    return vals


# ===================================================================================================================
# 7. Small utilities shared by generators
# ===================================================================================================================
def comb(n, k):
    return math.comb(n, k) if 0 <= k <= n else 0


def fmt_set(x):
    return "{" + ", ".join(map(str, sorted(x))) + "}"
