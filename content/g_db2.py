"""Databases · chapter 3: relational algebra and calculus. Results are computed by the Python engine AND by SQLite (assert equal)."""
import itertools
import math
import sqlite3
from collections import defaultdict

from content import dbmslib as D
from content.kit import *

S = "DBMS"
RA = "Relational Algebra & Calculus"


def mkrel(r, cols, n, dom, lo=1):
    rows = set()
    for _ in range(n * 3):
        rows.add(tuple(r.randint(lo, dom) for _ in cols))
        if len(rows) >= n:
            break
    return D.Rel(cols, rows)


def show(name, R):
    return D.fmt_rel("%s(%s)" % (name, ", ".join(R.cols)), R)


def block(*pairs):
    return D.fenced(*[show(n, x) for n, x in pairs])


def sqlset(rels, sql):
    c = sqlite3.connect(":memory:")
    for nm, R in rels.items():
        D.load(c, nm, R.cols, R.rows)
    return set(c.execute(sql).fetchall())


def tup(R):
    return "{" + ", ".join("(" + ", ".join("NULL" if v is None else str(v) for v in t) + ")" for t in R.rows) + "}"


# ================================================================================================== 3.1 selection & projection
@gen(S, RA, "Selection & projection", n=70, diff="easy")
def ra_selproj(r):
    R = mkrel(r, ["A", "B", "C"], r.randint(5, 7), 4)
    conds = [("A > 2", lambda d: d["A"] > 2, "A > 2"), ("B = 2", lambda d: d["B"] == 2, "B = 2"), ("A < B", lambda d: d["A"] < d["B"], "A < B"),
             ("A = C", lambda d: d["A"] == d["C"], "A = C"), ("A > 1 ∧ B < 4", lambda d: d["A"] > 1 and d["B"] < 4, "A > 1 AND B < 4"),
             ("B = 1 ∨ C = 1", lambda d: d["B"] == 1 or d["C"] == 1, "B = 1 OR C = 1"), ("¬(A = B)", lambda d: d["A"] != d["B"], "NOT (A = B)")]
    cn, cf, csql = r.choice(conds)
    kind = r.choice(["sel", "proj", "selproj", "projsel_cols", "double_proj"])
    ctx = D.fenced(show("R", R)) + "\n"
    if kind == "sel":
        res = D.ra_select(R, cf)
        assert set(res.rows) == sqlset({"R": R}, "SELECT * FROM R WHERE %s" % csql)
        hit = [t for t in R.rows if cf(dict(zip(R.cols, t)))]
        return nat(r, ctx + "How many tuples does σ_{%s}(R) contain?" % cn, len(res),
                   "Test the condition on every tuple of R. Tuples satisfying %s: %s. That is %d tuple(s)." % (cn, ", ".join(map(str, hit)) or "none", len(res)))
    cols = r.choice([["A"], ["B"], ["C"], ["A", "B"], ["B", "C"]])
    if kind == "proj":
        res = D.ra_project(R, cols)
        assert set(res.rows) == sqlset({"R": R}, "SELECT DISTINCT %s FROM R" % ", ".join(cols))
        return nat(r, ctx + "How many tuples does π_{%s}(R) contain? (Relational algebra uses set semantics.)" % ", ".join(cols), len(res),
                   "Keep only column(s) %s and remove duplicate rows because a relation is a set: %s. That leaves %d distinct tuple(s) (R itself has %d)." % (", ".join(cols), tup(res), len(res), len(R)))
    if kind == "selproj":
        res = D.ra_project(D.ra_select(R, cf), cols)
        assert set(res.rows) == sqlset({"R": R}, "SELECT DISTINCT %s FROM R WHERE %s" % (", ".join(cols), csql))
        sel = D.ra_select(R, cf)
        return nat(r, ctx + "How many tuples does π_{%s}(σ_{%s}(R)) contain?" % (", ".join(cols), cn), len(res),
                   "Work from the inside out. σ_{%s}(R) = %s. Projecting on %s and removing duplicates gives %s: %d tuple(s)." % (cn, tup(sel), ", ".join(cols), tup(res), len(res)))
    if kind == "projsel_cols":
        return mcq(r, "R has attributes A, B, C. Which expression is NOT a valid relational-algebra expression?", "σ_{C = 1}(π_{A,B}(R))",
                   ["π_{A,B}(σ_{C = 1}(R))", "σ_{A = 1}(π_{A,B}(R))", "π_{A}(σ_{B > 1 ∧ C < 3}(R))"],
                   "π_{A,B}(R) has only the columns A and B, so the later selection on C refers to an attribute that no longer exists. Selecting first (σ on C) and then projecting is fine, and σ on A after projecting {A, B} is fine.")
    return mcq(r, "For any relation R(A, B, C), which of the following equals π_{A}(π_{A,B}(R))?", "π_{A}(R)", ["π_{A,B}(R)", "π_{B}(R)", "π_{A,B,C}(R)"],
               "Projection cascades: only the outermost, smallest attribute list matters, provided it is contained in the inner lists. π_{A}(π_{A,B}(R)) = π_{A}(R).")


# ================================================================================================== 3.2 set operations
@gen(S, RA, "Set operations", n=60, diff="easy")
def ra_sets(r):
    R = mkrel(r, ["A", "B"], r.randint(4, 6), 4)
    T = mkrel(r, ["A", "B"], r.randint(4, 6), 4)
    kind = r.choice(["union", "inter", "diff", "sym", "compose", "bound_min", "bound_max", "compat"])
    ctx = D.fenced(show("R", R), show("T", T)) + "\n"
    ru, rt = set(R.rows), set(T.rows)
    if kind in ("union", "inter", "diff"):
        res, op, sqlop = {"union": (D.ra_union(R, T), "R ∪ T", "UNION"), "inter": (D.ra_inter(R, T), "R ∩ T", "INTERSECT"), "diff": (D.ra_diff(R, T), "R − T", "EXCEPT")}[kind]
        assert set(res.rows) == sqlset({"R": R, "T": T}, "SELECT * FROM R %s SELECT * FROM T" % sqlop)
        return nat(r, ctx + "How many tuples does %s contain?" % op, len(res),
                   {"union": "R has %d tuples, T has %d, and %d tuple(s) occur in both. The union keeps each tuple once: %d + %d − %d = %d." % (len(R), len(T), len(ru & rt), len(R), len(T), len(ru & rt), len(res)),
                    "inter": "Tuples present in both relations: %s, i.e. %d." % (tup(res), len(res)),
                    "diff": "Take the tuples of R that do not occur in T: %s, i.e. %d. (R has %d tuples, %d of them also occur in T.)" % (tup(res), len(res), len(R), len(ru & rt))}[kind])
    if kind == "sym":
        v = len((ru | rt) - (ru & rt))
        e = D.ra_diff(D.ra_union(R, T), D.ra_inter(R, T))
        assert len(e) == v == len(D.ra_union(D.ra_diff(R, T), D.ra_diff(T, R)))
        return nat(r, ctx + "How many tuples does (R ∪ T) − (R ∩ T) contain?", v,
                   "This is the symmetric difference: tuples in exactly one of the two relations. |R ∪ T| = %d and |R ∩ T| = %d, so %d − %d = %d." % (len(ru | rt), len(ru & rt), len(ru | rt), len(ru & rt), v))
    if kind == "compose":
        res = D.ra_diff(R, D.ra_diff(R, T))
        assert set(res.rows) == ru & rt
        return nat(r, ctx + "How many tuples does R − (R − T) contain?", len(res),
                   "R − T is the part of R not in T; removing it from R leaves exactly the part of R that IS in T, so R − (R − T) = R ∩ T = %s: %d tuple(s)." % (tup(res), len(res)))
    m, n = r.randint(4, 40), r.randint(4, 40)
    if kind == "bound_min":
        return nat(r, "R and T are union-compatible with |R| = %d and |T| = %d. What is the minimum possible number of tuples in R ∪ T?" % (m, n), max(m, n),
                   "The union is smallest when the smaller relation is entirely contained in the larger one, giving max(%d, %d) = %d." % (m, n, max(m, n)))
    if kind == "bound_max":
        return nat(r, "R and T are union-compatible with |R| = %d and |T| = %d. What is the maximum possible number of tuples in R ∪ T?" % (m, n), m + n,
                   "The union is largest when R and T share no tuple: %d + %d = %d." % (m, n, m + n))
    return mcq(r, "R(A, B) and T(A, B, C) are relations. Which operation is NOT defined for them?", "R ∪ T", ["R × T'  (with T' = ρ(T) having renamed attributes)", "π_{A,B}(T) ∪ R", "R ⋈ T"],
               "Union needs both operands to have the same attributes (same degree and compatible domains). R has 2 attributes and T has 3, so R ∪ T is undefined. R ⋈ T is defined (natural join on A, B), and projecting T onto {A, B} makes it union-compatible with R.")


# ================================================================================================== 3.3 joins
@gen(S, RA, "Joins", n=90, diff="medium")
def ra_joins(r):
    R = mkrel(r, ["A", "B"], r.randint(4, 6), 4)
    Sx = mkrel(r, ["B", "C"], r.randint(4, 6), 4)
    kind = r.choice(["natural", "theta", "left", "right", "full", "semi", "cross_ren", "no_common"])
    ctx = D.fenced(show("R", R), show("S", Sx)) + "\n"
    if kind == "natural":
        res = D.ra_natural_join(R, Sx)
        assert set(res.rows) == sqlset({"R": R, "S": Sx}, "SELECT DISTINCT R.A, R.B, S.C FROM R JOIN S ON R.B = S.B")
        pairs = [(a, b, c) for a, b in R.rows for b2, c in Sx.rows if b == b2]
        return nat(r, ctx + "How many tuples does R ⋈ S (natural join on B) contain?", len(res),
                   "Match every tuple of R with every tuple of S that has the same B. Matches (A, B, C): %s. That is %d tuple(s)." % (", ".join(map(str, pairs)) or "none", len(res)))
    if kind == "theta":
        res = D.ra_theta_join(R, D.ra_rename(Sx, {"B": "B2"}), lambda d: d["B"] < d["B2"])
        assert len(res) == sqlset({"R": R, "S": Sx}, "SELECT COUNT(*) FROM R JOIN S ON R.B < S.B").pop()[0]
        return nat(r, ctx + "How many tuples does R ⋈_{R.B < S.B} S contain? (Theta join: pairs of tuples (r, s) with r.B < s.B; the attribute B of S is kept as a separate column.)", len(res),
                   "Count the pairs (r, s) with r.B < s.B. For each tuple of R count the tuples of S with a larger B and add up: %s = %d." % (" + ".join(str(sum(1 for b2, c in Sx.rows if b < b2)) for a, b in R.rows), len(res)))
    if kind in ("left", "right", "full"):
        res = D.ra_outer(R, Sx, kind)
        sql = {"left": "SELECT A, R.B, C FROM R LEFT JOIN S ON R.B = S.B", "right": "SELECT A, S.B, C FROM R RIGHT JOIN S ON R.B = S.B", "full": "SELECT A, COALESCE(R.B, S.B), C FROM R FULL JOIN S ON R.B = S.B"}[kind]
        assert set(res.rows) == sqlset({"R": R, "S": Sx}, sql), (kind,)
        inner = len(D.ra_natural_join(R, Sx))
        unmatchedR = len([1 for a, b in R.rows if not any(b == b2 for b2, c in Sx.rows)])
        unmatchedS = len([1 for b2, c in Sx.rows if not any(b == b2 for a, b in R.rows)])
        name = {"left": "left outer join R ⟕ S", "right": "right outer join R ⟖ S", "full": "full outer join R ⟗ S"}[kind]
        extra = {"left": unmatchedR, "right": unmatchedS, "full": unmatchedR + unmatchedS}[kind]
        return nat(r, ctx + "How many tuples does the %s (on B) contain?" % name, len(res),
                   "Start from the inner (natural) join, which has %d tuple(s). Then add the unmatched tuples of %s padded with NULL: %d. Total %d + %d = %d." % (
                       inner, {"left": "R", "right": "S", "full": "R and of S"}[kind], extra, inner, extra, len(res)))
    if kind == "semi":
        res = D.ra_semijoin(R, Sx)
        assert set(res.rows) == sqlset({"R": R, "S": Sx}, "SELECT A, B FROM R WHERE B IN (SELECT B FROM S)")
        return nat(r, ctx + "The semijoin R ⋉ S contains the tuples of R that have at least one matching tuple in S (on B). How many tuples does it contain?", len(res),
                   "Keep each tuple of R whose B value occurs in S (values of B in S: %s). Result %s, i.e. %d tuple(s). Unlike the natural join, no S attributes are added and no tuple is repeated." % (sorted({b for b, c in Sx.rows}), tup(res), len(res)))
    if kind == "cross_ren":
        m, n = len(R), len(Sx)
        return nat(r, ctx + "How many tuples does R × ρ_{S(B2, C)}(S) contain?", m * n,
                   "A Cartesian product pairs every tuple of R with every tuple of S: %d × %d = %d. (S is renamed so the two B columns do not clash; the number of tuples is unaffected.)" % (m, n, m * n))
    m, n = r.randint(3, 30), r.randint(3, 30)
    return nat(r, "R(A, B) has %d tuples and S(C, D) has %d tuples. They have no attribute in common. How many tuples does the natural join R ⋈ S contain?" % (m, n), m * n,
               "With no common attribute the natural-join condition is empty (always true), so the natural join degenerates into the Cartesian product: %d × %d = %d." % (m, n, m * n))


@gen(S, RA, "Join size bounds", n=60, diff="medium")
def ra_join_bounds(r):
    m, n = r.randint(5, 60), r.randint(5, 60)
    kind = r.choice(["max", "min", "fk", "key_both", "key_one", "outer_min", "common_all"])
    if kind == "max":
        return nat(r, "R(A, B) has %d tuples and S(B, C) has %d tuples. What is the maximum number of tuples in R ⋈ S?" % (m, n), m * n,
                   "The join is largest when every tuple of R matches every tuple of S, i.e. when all tuples carry the same B value: %d × %d = %d." % (m, n, m * n))
    if kind == "min":
        return nat(r, "R(A, B) has %d tuples and S(B, C) has %d tuples. What is the minimum number of tuples in R ⋈ S?" % (m, n), 0,
                   "If no B value of R appears in S the join is empty: the minimum is 0.")
    if kind == "fk":
        return nat(r, "R(A, B) has %d tuples. B is a foreign key of R referencing the primary key B of S(B, C), and S has %d tuples. How many tuples does R ⋈ S contain?" % (m, n), m,
                   "Because B is a foreign key, every tuple of R matches exactly one tuple of S (B is S's key, so at most one; the foreign key guarantees at least one if B is non-NULL). Hence |R ⋈ S| = |R| = %d, independent of |S|." % m)
    if kind == "key_both":
        return nat(r, "R(A, B) and S(B, C) both have B as their primary key, with %d and %d tuples respectively. What is the maximum number of tuples in R ⋈ S?" % (m, n), min(m, n),
                   "Each B value occurs at most once on each side, so every tuple of one side matches at most one tuple of the other: at most min(%d, %d) = %d." % (m, n, min(m, n)))
    if kind == "key_one":
        return nat(r, "R(A, B) has %d tuples. B is the primary key of S(B, C), which has %d tuples. What is the maximum number of tuples in R ⋈ S?" % (m, n), m,
                   "Each tuple of R matches at most one tuple of S, because B is a key of S. So at most |R| = %d tuples." % m)
    if kind == "outer_min":
        return nat(r, "R(A, B) has %d tuples and S(B, C) has %d tuples. What is the minimum number of tuples in the left outer join R ⟕ S?" % (m, n), m,
                   "A left outer join keeps every tuple of R at least once (padding with NULL if it has no match), so the result has at least |R| = %d tuples." % m)
    return nat(r, "R(A, B) has %d tuples and S(A, B) has %d tuples (identical attribute lists). The natural join R ⋈ S equals which set operation, and what is the maximum number of tuples it can have?  Give the maximum number of tuples." % (m, n), min(m, n),
               "When both relations have exactly the same attributes, the natural join matches on all of them, so it equals the intersection R ∩ S. The maximum size is min(%d, %d) = %d (the smaller relation is contained in the larger)." % (m, n, min(m, n)))


# ================================================================================================== 3.4 division
def division_options():
    """Candidate algebra expressions for R(A, B) ÷ S(B) and their evaluators on (R, S)."""
    return {
        "π_A(R) − π_A((π_A(R) × S) − R)": lambda R, Sx: D.ra_diff(D.ra_project(R, ["A"]), D.ra_project(D.ra_diff(D.ra_cross(D.ra_project(R, ["A"]), Sx), R), ["A"])),
        "π_A(R) − π_A(R − (π_A(R) × S))": lambda R, Sx: D.ra_diff(D.ra_project(R, ["A"]), D.ra_project(D.ra_diff(R, D.ra_cross(D.ra_project(R, ["A"]), Sx)), ["A"])),
        "π_A(R ⋈ S)": lambda R, Sx: D.ra_project(D.ra_natural_join(R, Sx), ["A"]),
        "π_A(R) − π_A(R ⋈ S)": lambda R, Sx: D.ra_diff(D.ra_project(R, ["A"]), D.ra_project(D.ra_natural_join(R, Sx), ["A"])),
        "π_A(R) ∩ π_A(σ_{B ∈ S}(R))": lambda R, Sx: D.ra_inter(D.ra_project(R, ["A"]), D.ra_project(D.ra_semijoin(R, Sx), ["A"])),
    }


@gen(S, RA, "Division", n=60, diff="hard", marks=2)
def ra_division(r):
    R = mkrel(r, ["A", "B"], r.randint(6, 9), 3)
    Sx = D.Rel(["B"], {(b,) for b in r.sample(range(1, 4), r.randint(1, 2))})
    res = D.ra_divide(R, Sx)
    ops = division_options()
    # verify the identity with the first expression and that the distractors are really different on SOME instance
    assert set(ops["π_A(R) − π_A((π_A(R) × S) − R)"](R, Sx).rows) == set(res.rows)
    c = sqlite3.connect(":memory:")
    D.load(c, "R", R.cols, R.rows)
    D.load(c, "S", Sx.cols, Sx.rows)
    sql = c.execute("SELECT DISTINCT A FROM R x WHERE NOT EXISTS (SELECT * FROM S WHERE NOT EXISTS (SELECT * FROM R y WHERE y.A = x.A AND y.B = S.B))").fetchall()
    assert set(sql) == set(res.rows)
    kind = r.choice(["count", "which", "expr"])
    groups = defaultdict(set)
    for a, b in R.rows:
        groups[a].add(b)
    detail = "; ".join("A=%s is paired with B ∈ %s" % (a, sorted(bs)) for a, bs in sorted(groups.items()))
    ctx = D.fenced(show("R", R), show("S", Sx)) + "\n"
    if kind == "count":
        return nat(r, ctx + "How many tuples does R ÷ S contain?", len(res),
                   "R ÷ S returns the values of A that are paired in R with EVERY B in S = %s. %s. Values of A that qualify: %s, so %d tuple(s)." % (sorted(b for (b,) in Sx.rows), detail, sorted(a for (a,) in res.rows) or "none", len(res)))
    if kind == "which":
        opts = ["{" + ", ".join(map(str, sorted(a for (a,) in res.rows))) + "}"]
        wr = []
        for _ in range(8):
            cand = sorted(r.sample(range(1, 4), r.randint(0, 3)))
            w = "{" + ", ".join(map(str, cand)) + "}"
            if w not in opts and w not in wr:
                wr.append(w)
        return mcq(r, ctx + "What is the result of R ÷ S (the set of A values)?", opts[0], wr[:6],
                   "R ÷ S contains the A values whose set of partners in R contains all of S = %s. %s. Qualifying A values: %s." % (sorted(b for (b,) in Sx.rows), detail, opts[0]))
    names = list(ops)
    correct = names[0] if r.random() < .5 else names[1]
    # the second expression is also a correct division formula only if it equals the first on the instance and on random instances; verify
    ok2 = True
    rr = __import__("random").Random(7)
    for _ in range(300):
        R2, S2 = mkrel(rr, ["A", "B"], rr.randint(2, 7), 3), D.Rel(["B"], {(b,) for b in rr.sample(range(1, 4), rr.randint(1, 2))})
        if set(ops[names[1]](R2, S2).rows) != set(D.ra_divide(R2, S2).rows):
            ok2 = False
            break
    correct = names[0]
    wrong = [n for n in names[1:] if (not ok2 or n != names[1])][:3] if not ok2 else names[2:]
    for w in wrong:
        found = False
        for _ in range(500):
            R2, S2 = mkrel(rr, ["A", "B"], rr.randint(2, 7), 3), D.Rel(["B"], {(b,) for b in rr.sample(range(1, 4), rr.randint(1, 2))})
            if set(ops[w](R2, S2).rows) != set(D.ra_divide(R2, S2).rows):
                found = True
                break
        assert found, w
    return mcq(r, "R(A, B) and S(B) are relations. Which relational-algebra expression computes R ÷ S?", correct, wrong,
               "R ÷ S = the A values that are NOT disqualified. First build all pairs that WOULD exist if every A were paired with every B of S: π_A(R) × S. Subtracting R leaves the missing pairs; projecting them on A gives the disqualified A values; subtract those from π_A(R). The other expressions compute 'some' or 'none' (or the wrong set), not 'all'.")


# ================================================================================================== 3.5 extended algebra & equivalences
LAWS = [
    ("σ_c(R ∪ T) ≡ σ_c(R) ∪ σ_c(T)", lambda R, T, c: D.ra_select(D.ra_union(R, T), c), lambda R, T, c: D.ra_union(D.ra_select(R, c), D.ra_select(T, c)), True),
    ("σ_c(R − T) ≡ σ_c(R) − σ_c(T)", lambda R, T, c: D.ra_select(D.ra_diff(R, T), c), lambda R, T, c: D.ra_diff(D.ra_select(R, c), D.ra_select(T, c)), True),
    ("σ_c(R ∩ T) ≡ σ_c(R) ∩ T", lambda R, T, c: D.ra_select(D.ra_inter(R, T), c), lambda R, T, c: D.ra_inter(D.ra_select(R, c), T), True),
    ("π_A(R ∪ T) ≡ π_A(R) ∪ π_A(T)", lambda R, T, c: D.ra_project(D.ra_union(R, T), ["A"]), lambda R, T, c: D.ra_union(D.ra_project(R, ["A"]), D.ra_project(T, ["A"])), True),
    ("π_A(R ∩ T) ≡ π_A(R) ∩ π_A(T)", lambda R, T, c: D.ra_project(D.ra_inter(R, T), ["A"]), lambda R, T, c: D.ra_inter(D.ra_project(R, ["A"]), D.ra_project(T, ["A"])), False),
    ("π_A(R − T) ≡ π_A(R) − π_A(T)", lambda R, T, c: D.ra_project(D.ra_diff(R, T), ["A"]), lambda R, T, c: D.ra_diff(D.ra_project(R, ["A"]), D.ra_project(T, ["A"])), False),
    ("σ_c1(σ_c2(R)) ≡ σ_c2(σ_c1(R))", lambda R, T, c: D.ra_select(D.ra_select(R, c), lambda d: d["B"] > 1), lambda R, T, c: D.ra_select(D.ra_select(R, lambda d: d["B"] > 1), c), True),
    ("R − (R − T) ≡ T − (T − R)", lambda R, T, c: D.ra_diff(R, D.ra_diff(R, T)), lambda R, T, c: D.ra_diff(T, D.ra_diff(T, R)), True),
    ("R − T ≡ T − R", lambda R, T, c: D.ra_diff(R, T), lambda R, T, c: D.ra_diff(T, R), False),
    ("π_{A}(σ_{c}(R)) ≡ σ_{c}(π_{A}(R))  (c uses only A)", lambda R, T, c: D.ra_project(D.ra_select(R, lambda d: d["A"] > 2), ["A"]), lambda R, T, c: D.ra_select(D.ra_project(R, ["A"]), lambda d: d["A"] > 2), True),
]


def law_holds(i, trials=400):
    rr = __import__("random").Random(100 + i)
    name, lhs, rhs, _ = LAWS[i]
    counter = None
    for _t in range(trials):
        R, T = mkrel(rr, ["A", "B"], rr.randint(1, 6), 3), mkrel(rr, ["A", "B"], rr.randint(1, 6), 3)
        c = lambda d: d["A"] >= 2
        if set(lhs(R, T, c).rows) != set(rhs(R, T, c).rows):
            return False, (R, T)
    return True, None


@gen(S, RA, "Equivalences & optimisation", n=50, diff="medium")
def ra_laws(r):
    truth = [law_holds(i) for i in range(len(LAWS))]
    for i, (ok, _) in enumerate(truth):
        assert ok == LAWS[i][3], (LAWS[i][0], ok)
    kind = r.choice(["true_one", "false_one"])
    tr = [i for i, (ok, _) in enumerate(truth) if ok]
    fl = [i for i, (ok, _) in enumerate(truth) if not ok]
    if kind == "true_one":
        i = r.choice(tr)
        wrong = [LAWS[j][0] for j in r.sample(fl, min(3, len(fl)))] + [LAWS[j][0] for j in tr if j != i][:0]
        if len(wrong) < 3:
            raise Skip()
        return mcq(r, "Which of the following relational-algebra equivalences holds for ALL relations R and T (union-compatible, with attributes A, B)?", LAWS[i][0], wrong,
                   "%s holds. Selection distributes over union and difference (a tuple's survival depends only on the tuple itself); projection distributes over union only. The false candidates fail on small counter-examples: for instance projection does not distribute over ∩ or −, because two different tuples can agree on A without being equal." % LAWS[i][0])
    i = r.choice(fl)
    ok, (R, T) = law_holds(i)
    wrong = [LAWS[j][0] for j in r.sample(tr, 3)]
    ctrex = "R = %s, T = %s" % (tup(R), tup(T))
    return mcq(r, "Exactly one of the following equivalences is NOT valid for all relations R and T (union-compatible, attributes A, B). Which one?", LAWS[i][0], wrong,
               "%s is not valid. Counter-example: %s. The other three are standard valid rewrite rules." % (LAWS[i][0], ctrex))


@gen(S, RA, "Aggregation & grouping", n=50, diff="medium")
def ra_agg(r):
    R = D.Rel(["D", "S"], {(r.randint(1, 3), r.choice([10, 20, 30, 40, 50])) for _ in range(r.randint(5, 7))})
    kind = r.choice(["groups", "sum", "max", "count_having"])
    fn, name = {"groups": (None, ""), "sum": ("sum", "sum"), "max": ("max", "max"), "count_having": ("count", "count")}[kind]
    ctx = D.fenced(show("R", R)) + "\n"
    if kind == "groups":
        res = D.ra_group(R, ["D"], [("c", "count", None)])
        assert len(res) == len({d for d, s in R.rows})
        return nat(r, ctx + "How many tuples does _D 𝒢_{count(*)}(R) (group by D, count the rows) return?", len(res),
                   "Grouping produces one result tuple per distinct value of D: %s → %d group(s)." % (sorted({d for d, s in R.rows}), len(res)))
    if kind == "sum":
        res = D.ra_group(R, ["D"], [("t", "sum", "S")])
        sql = sqlset({"R": R}, "SELECT D, SUM(S) FROM R GROUP BY D")
        assert set(res.rows) == {(d, float(v)) if isinstance(v, float) else (d, v) for d, v in sql}
        big = max(res.rows, key=lambda t: t[1])
        return nat(r, ctx + "What is the largest total produced by _D 𝒢_{sum(S)}(R) (the largest per-group sum of S)?", big[1],
                   "Group by D and add up S in each group: %s. The largest total is %s (group D = %s)." % (", ".join("D=%s → %s" % (d, t) for d, t in sorted(res.rows)), big[1], big[0]))
    if kind == "max":
        res = D.ra_group(R, [], [("m", "max", "S")])
        return nat(r, ctx + "What value does 𝒢_{max(S)}(R) return (no grouping attribute)?", res.rows[0][0],
                   "With an empty grouping list the whole relation forms one group, so the result is the single value max(S) = %s." % res.rows[0][0])
    res = D.ra_group(R, ["D"], [("c", "count", None)])
    big = [t for t in res.rows if t[1] >= 2]
    return nat(r, ctx + "Using grouping, the query σ_{c ≥ 2}(_D 𝒢_{count(*) → c}(R)) lists the departments D that have at least two rows. How many tuples does it return?", len(big),
               "Counts per D: %s. Groups with count ≥ 2: %d." % (", ".join("D=%s → %s" % t for t in sorted(res.rows)), len(big)))


# ================================================================================================== 3.6 tuple relational calculus
DB1 = lambda r: _calc_db(r)


def _calc_db(r):
    Stu = D.Rel(["sid", "age"], {(i, r.choice([18, 19, 20, 21])) for i in range(1, r.randint(4, 6))})
    Cou = D.Rel(["cid"], {(c,) for c in range(1, r.randint(3, 4) + 1)})
    sids = [t[0] for t in Stu.rows]
    En = D.Rel(["sid", "cid"], {(r.choice(sids), r.choice([t[0] for t in Cou.rows])) for _ in range(r.randint(5, 9))})
    return Stu, Cou, En


TRC = [
    ("{ s.sid | Student(s) ∧ ∃e (Enrolled(e) ∧ e.sid = s.sid) }", "ids of students enrolled in at least one course",
     lambda St, Co, En: {(s[0],) for s in St.rows if any(e[0] == s[0] for e in En.rows)}, "SELECT DISTINCT sid FROM Student WHERE sid IN (SELECT sid FROM Enrolled)"),
    ("{ s.sid | Student(s) ∧ ¬∃e (Enrolled(e) ∧ e.sid = s.sid) }", "ids of students enrolled in no course",
     lambda St, Co, En: {(s[0],) for s in St.rows if not any(e[0] == s[0] for e in En.rows)}, "SELECT sid FROM Student WHERE sid NOT IN (SELECT sid FROM Enrolled)"),
    ("{ s.sid | Student(s) ∧ ∀c (Course(c) → ∃e (Enrolled(e) ∧ e.sid = s.sid ∧ e.cid = c.cid)) }", "ids of students enrolled in every course",
     lambda St, Co, En: {(s[0],) for s in St.rows if all(any(e[0] == s[0] and e[1] == c[0] for e in En.rows) for c in Co.rows)},
     "SELECT sid FROM Student s WHERE NOT EXISTS (SELECT * FROM Course c WHERE NOT EXISTS (SELECT * FROM Enrolled e WHERE e.sid = s.sid AND e.cid = c.cid))"),
    ("{ s.sid | Student(s) ∧ s.age > 19 }", "ids of students older than 19",
     lambda St, Co, En: {(s[0],) for s in St.rows if s[1] > 19}, "SELECT sid FROM Student WHERE age > 19"),
    ("{ c.cid | Course(c) ∧ ∃e1 ∃e2 (Enrolled(e1) ∧ Enrolled(e2) ∧ e1.cid = c.cid ∧ e2.cid = c.cid ∧ e1.sid ≠ e2.sid) }", "ids of courses with at least two different students",
     lambda St, Co, En: {(c[0],) for c in Co.rows if len({e[0] for e in En.rows if e[1] == c[0]}) >= 2},
     "SELECT cid FROM Course WHERE (SELECT COUNT(DISTINCT sid) FROM Enrolled e WHERE e.cid = Course.cid) >= 2"),
    ("{ s.sid | Student(s) ∧ ∀e (Enrolled(e) → e.sid ≠ s.sid ∨ e.cid = 1) }", "ids of students whose only enrolments (if any) are in course 1",
     lambda St, Co, En: {(s[0],) for s in St.rows if all(e[0] != s[0] or e[1] == 1 for e in En.rows)}, "SELECT sid FROM Student s WHERE NOT EXISTS (SELECT * FROM Enrolled e WHERE e.sid = s.sid AND e.cid <> 1)"),
]


@gen(S, RA, "Tuple relational calculus", n=60, diff="hard", marks=2)
def trc_eval(r):
    St, Co, En = _calc_db(r)
    i = r.randrange(len(TRC))
    expr, eng, fn, sql = TRC[i]
    res = fn(St, Co, En)
    c = sqlite3.connect(":memory:")
    for nm, R in (("Student", St), ("Course", Co), ("Enrolled", En)):
        D.load(c, nm, R.cols, R.rows)
    assert set(c.execute(sql).fetchall()) == res, (expr, res)
    ctx = D.fenced(show("Student", St), show("Course", Co), show("Enrolled", En)) + "\n"
    kind = r.choice(["count", "english"])
    if kind == "count":
        ids = sorted(t[0] for t in res)
        return nat(r, ctx + "Evaluate the tuple relational calculus query  " + expr + "  How many tuples does it return?", len(res),
                   "Reading the formula: %s. Checking each candidate tuple against the data gives %s, i.e. %d tuple(s)." % (eng, ids or "no tuples", len(res)))
    wrong = [TRC[j][1] for j in range(len(TRC)) if j != i]
    r.shuffle(wrong)
    return mcq(r, "What does the tuple relational calculus expression  " + expr + "  compute?", eng, wrong[:3],
               "Break the formula into its quantifiers: %s. The other descriptions correspond to different quantifier patterns (∃ versus ¬∃ versus ∀, or a different condition)." % eng)


@gen(S, RA, "Safe expressions & expressive power", n=30, diff="medium")
def trc_safe(r):
    return r.choice([
        mcq(r, "Which tuple relational calculus expression is UNSAFE?", "{ t | ¬Student(t) }", ["{ t | Student(t) ∧ t.age > 19 }", "{ t | Student(t) ∧ ∃e (Enrolled(e) ∧ e.sid = t.sid) }", "{ t | Student(t) ∧ ¬∃e (Enrolled(e) ∧ e.sid = t.sid) }"],
            "An expression is safe if its result is guaranteed to be finite, i.e. every result tuple draws its values from the database. ¬Student(t) is true for infinitely many tuples (everything that is not a student), so it is unsafe. The others restrict t to tuples of Student."),
        mcq(r, "Which statement about the expressive power of relational languages is correct?", "Relational algebra, safe tuple calculus and safe domain calculus have the same expressive power",
            ["Relational algebra is strictly more powerful than safe tuple calculus", "Safe domain calculus can express recursion (transitive closure)", "SQL queries without aggregates are more expressive than relational algebra"],
            "Codd's theorem: relational algebra, safe TRC and safe DRC are equivalent. None of them can express transitive closure (recursion), and basic SQL without aggregation or recursion is no more expressive than algebra."),
        mcq(r, "Which query can NOT be written in basic relational algebra (without recursion or aggregation)?", "All employees directly or indirectly managed by a given manager (transitive closure)",
            ["Employees who earn more than their manager's salary", "Students who have taken all courses", "Employees whose department has no projects"],
            "Basic relational algebra has no recursion, so queries needing an unbounded number of self-joins (the transitive closure of a 'manages' relation) are inexpressible. The other three need only selection, join, difference or division."),
        mcq(r, "In the domain relational calculus, variables range over", "domains (attribute values) rather than whole tuples", ["whole tuples of a relation", "relations", "attributes of a view"],
            "Domain relational calculus uses variables for individual attribute values, as in { <x, y> | ∃z (R(x, y, z) ∧ y > 3) }. Tuple calculus variables range over tuples."),
    ])


from content import dbmsfix as _fix  # noqa: E402
_fix.install(__name__)
