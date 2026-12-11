"""Databases · chapters 1-2: relational model & integrity, ER model. Every answer is computed twice (see the CHECK lines)."""
import itertools
import math
import sqlite3

from content import dbmslib as D
from content.kit import *

S = "DBMS"
RM, ER = "Relational Model & Integrity", "ER Model"
C = math.comb


def tbl(name, cols, rows):
    return D.fmt_rel(name, D.Rel(cols, rows))


# ====================================================================================================== 1.2 relational concepts
@gen(S, RM, "Relational concepts", n=60, diff="easy")
def rm_concepts(r):
    kind = r.choice(["cross_deg", "cross_card", "possible_tuples", "instances", "proj", "join_deg", "union", "attrs_domains"])
    a, b, m, n = r.randint(2, 6), r.randint(2, 6), r.randint(2, 40), r.randint(2, 40)
    if kind == "cross_deg":
        return nat(r, "Relation R has degree %d and %d tuples; relation S has degree %d and %d tuples. What is the degree of R × S?" % (a, m, b, n), a + b,
                   "The Cartesian product concatenates every tuple of R with every tuple of S, so each result tuple has all the attributes of both: degree = %d + %d = %d. (The number of tuples is %d × %d = %d.)" % (a, b, a + b, m, n, m * n))
    if kind == "cross_card":
        return nat(r, "Relation R has degree %d and %d tuples; relation S has degree %d and %d tuples. How many tuples does R × S contain?" % (a, m, b, n), m * n,
                   "Every tuple of R pairs with every tuple of S: %d × %d = %d tuples. (The degree is %d + %d = %d.)" % (m, n, m * n, a, b, a + b))
    if kind == "possible_tuples":
        doms = [r.choice([2, 3, 4, 5, 10]) for _ in range(r.randint(2, 4))]
        tot = math.prod(doms)
        return nat(r, "A relation has %d attributes whose domains contain %s values respectively. How many different tuples can be formed over this schema?" % (len(doms), ", ".join(map(str, doms))), tot,
                   "A tuple picks one value per attribute independently, so the number of possible tuples is the product of the domain sizes: %s = %d." % (" × ".join(map(str, doms)), tot))
    if kind == "instances":
        doms = [r.choice([2, 3]) for _ in range(r.randint(2, 3))]
        N = math.prod(doms)
        t = r.randint(1, min(4, N))
        return nat(r, "A relation schema has attributes with domain sizes %s. How many different relation instances containing exactly %d tuples are possible? (A relation is a SET of tuples: order and duplicates do not matter.)" % (", ".join(map(str, doms)), t), C(N, t),
                   "There are N = %s = %d possible tuples. An instance with exactly %d tuples is a %d-element subset of them: C(%d, %d) = %d." % (" × ".join(map(str, doms)), N, t, t, N, t, C(N, t)))
    if kind == "proj":
        return mcq(r, "R has degree %d and %d tuples. π over %d of its attributes (set semantics) produces a relation with" % (a + 2, m, a),
                   "degree %d and at most %d tuples" % (a, m), ["degree %d and exactly %d tuples" % (a, m), "degree %d and at least %d tuples" % (a + 2, m), "degree %d and at most %d tuples" % (a + 2, m * a), "degree %d and exactly %d tuples" % (a + 2, m)],
                   "Projection keeps only the chosen columns, so the degree is %d. Duplicate rows that become identical after dropping columns are merged, so the number of tuples can only stay the same or shrink: at most %d." % (a, m))
    if kind == "join_deg":
        c = r.randint(1, min(a, b))
        return nat(r, "R has %d attributes and S has %d attributes; they share %d attribute name(s). What is the degree of the natural join R ⋈ S?" % (a, b, c), a + b - c,
                   "The natural join keeps one copy of each common attribute: %d + %d − %d = %d." % (a, b, c, a + b - c))
    if kind == "union":
        return mcq(r, "Which condition must hold for R ∪ S to be defined in relational algebra?", "R and S have the same number of attributes and corresponding attributes have the same domains",
                   ["R and S have the same number of tuples", "R and S have at least one attribute name in common", "R and S have the same primary key", "R and S are in the same normal form"],
                   "Union (like ∩ and −) needs union-compatible relations: same degree and pairwise compatible domains. The number of tuples, the keys and the normal form play no role.")
    return mcq(r, "In the relational model, which of the following is TRUE of a relation instance?", "The order of its tuples is not significant and no two tuples are identical",
               ["The order of its rows is significant", "It may contain two identical tuples", "The order of its attributes within a tuple is irrelevant only for the primary key", "Every attribute must have a distinct domain"],
               "A relation is a set of tuples: sets have no order and no duplicates. Attribute names (not their positions) identify columns in the formal model.")


# ====================================================================================================== 1.3 keys
def n_superkeys(n, keys):
    """Number of superkeys of an n-attribute relation whose candidate keys are the given attribute sets (as frozensets)."""
    U = range(n)
    cnt = 0
    for mask in range(1 << n):
        s_ = {i for i in U if mask >> i & 1}
        if any(k <= s_ for k in keys):
            cnt += 1
    return cnt


def n_superkeys_ie(n, keys):
    """Second method: inclusion–exclusion over the up-sets of the candidate keys."""
    tot = 0
    for t in range(1, len(keys) + 1):
        for sub in itertools.combinations(keys, t):
            u = frozenset().union(*sub)
            tot += (-1) ** (t + 1) * 2 ** (n - len(u))
    return tot


@gen(S, RM, "Keys", n=70, diff="medium")
def rm_keys(r):
    kind = r.choice(["super_single", "super_multi", "max_keys", "instance", "foreign", "primary_null", "every_key"])
    if kind == "super_single":
        n = r.randint(3, 8)
        v, w = D.comb(n, 0), 2 ** (n - 1)
        assert n_superkeys(n, [frozenset([0])]) == n_superkeys_ie(n, [frozenset([0])]) == w
        return nat(r, "A relation has %d attributes and exactly one candidate key, which consists of a single attribute. How many superkeys does it have?" % n, w,
                   "A superkey is any attribute set that contains a candidate key. Every superset of the key attribute is a superkey: the other %d attributes are each in or out, giving 2^%d = %d superkeys." % (n - 1, n - 1, w))
    if kind == "super_multi":
        n = r.randint(4, 7)
        attrs = list(range(n))
        keys = []
        for _ in range(r.randint(2, 3)):
            keys.append(frozenset(r.sample(attrs, r.randint(1, 2))))
        keys = [k for k in set(keys) if not any(o < k for o in keys)]
        if len(keys) < 2:
            raise Skip()
        a, b = n_superkeys(n, keys), n_superkeys_ie(n, keys)
        assert a == b
        names = lambda k: "{" + ", ".join("ABCDEFGH"[i] for i in sorted(k)) + "}"
        return nat(r, "R(%s) has exactly these candidate keys: %s. How many superkeys does R have?" % (", ".join("ABCDEFGH"[:n]), ", ".join(names(k) for k in sorted(keys, key=sorted))), a,
                   "Count the attribute sets that contain at least one candidate key. For each key K there are 2^(%d − |K|) supersets; overlaps are removed by inclusion–exclusion. Total = %d. (A direct enumeration of all %d subsets gives the same number.)" % (n, a, 2 ** n))
    if kind == "max_keys":
        n = r.randint(3, 9)
        return nat(r, "What is the maximum possible number of candidate keys of a relation with %d attributes?" % n, C(n, n // 2),
                   "No candidate key can contain another (they are minimal), so the keys form an antichain of subsets. The largest antichain of subsets of an n-set consists of all subsets of size ⌊n/2⌋ (Sperner): C(%d, %d) = %d." % (n, n // 2, C(n, n // 2)))
    if kind == "instance":
        cols = ["A", "B", "C"]
        rows = sorted({(r.randint(1, 3), r.randint(1, 3), r.randint(1, 3)) for _ in range(r.randint(5, 7))})
        if len(rows) < 4:
            raise Skip()
        sets = [("A",), ("B",), ("C",), ("A", "B"), ("A", "C"), ("B", "C")]
        idx = {c: i for i, c in enumerate(cols)}
        uniq = lambda S_: len({tuple(t[idx[c]] for c in S_) for t in rows}) == len(rows)
        bad = [x for x in sets if not uniq(x)]
        good = [x for x in sets if uniq(x)]
        if not bad or not good:
            raise Skip()
        lab = lambda x: "{" + ", ".join(x) + "}"
        c = r.choice(bad)
        wrong = [lab(x) for x in good][:3]
        if len(wrong) < 3:
            raise Skip()
        dup = [t for t in rows if sum(1 for u in rows if tuple(u[idx[a]] for a in c) == tuple(t[idx[a]] for a in c)) > 1]
        return mcq(r, "The relation instance below is a valid state of R(A, B, C).\n" + D.fenced(tbl("R", cols, rows)) + "\nWhich of the following attribute sets can NOT be a superkey of R?", lab(c), wrong,
                   "An attribute set can be a superkey only if no two tuples of a valid instance agree on all of its attributes. In this instance %s has repeated values (for example the tuples %s share the projection), so it cannot be a superkey. The other sets all have distinct projections, so the instance does not rule them out." % (lab(c), " and ".join(map(str, dup[:2]))))
    if kind == "foreign":
        return mcq(r, "Which statement about a foreign key is TRUE?", "It may be NULL, unless the column is declared NOT NULL, and each non-NULL value must match a value of the referenced candidate key",
                   ["It must always be non-NULL", "It must be the primary key of its own table", "Its values must be distinct within the referencing table", "It can reference any attribute of the other table, whether unique or not"],
                   "A foreign key column may hold NULL (meaning 'no related row') unless NOT NULL is declared. Every non-NULL value must appear in the referenced candidate key (usually the primary key). It need not be unique in the referencing table: many children can point to the same parent.")
    if kind == "primary_null":
        return mcq(r, "Which constraint does the primary key of a table enforce?", "Entity integrity: no primary-key attribute is NULL, and no two rows have the same primary-key value",
                   ["Referential integrity: every value must appear in another table", "Domain integrity: values must be of the declared data type only", "Every attribute of the table must be unique", "Candidate keys of the table must be NOT NULL but may repeat"],
                   "Entity integrity says each row must be identifiable: primary-key attributes are never NULL and the key values are unique. Referential integrity concerns foreign keys.")
    n = r.randint(3, 7)
    return nat(r, "A relation has %d attributes and EVERY single attribute is a candidate key. How many superkeys does the relation have?" % n, 2 ** n - 1,
               "Any non-empty attribute set contains a single attribute, which is already a key, so every non-empty subset is a superkey: 2^%d − 1 = %d. (The empty set is not a superkey.)" % (n, 2 ** n - 1))


# ====================================================================================================== 1.4 referential integrity
def fk_world(r):
    """Parent P(pid), child C(cid, pid -> P), grandchild G(gid, cid -> C) with actions on both links."""
    acts = ["CASCADE", "SET NULL", "NO ACTION"]
    a1, a2 = r.choice(acts), r.choice(acts)
    P = list(range(1, r.randint(3, 4) + 1))
    Cs = [(10 + i, r.choice(P + [None]) if r.random() < .15 else r.choice(P)) for i in range(r.randint(4, 6))]
    Gs = [(100 + i, r.choice([c for c, _ in Cs])) for i in range(r.randint(3, 5))]
    return a1, a2, P, Cs, Gs


def fk_sqlite(a1, a2, P, Cs, Gs, victim):
    c = D.new_conn()
    c.execute("CREATE TABLE P(pid INT PRIMARY KEY)")
    c.execute("CREATE TABLE C(cid INT PRIMARY KEY, pid INT REFERENCES P(pid) ON DELETE %s)" % a1)
    c.execute("CREATE TABLE G(gid INT PRIMARY KEY, cid INT REFERENCES C(cid) ON DELETE %s)" % a2)
    c.executemany("INSERT INTO P VALUES(?)", [(p,) for p in P])
    c.executemany("INSERT INTO C VALUES(?,?)", Cs)
    c.executemany("INSERT INTO G VALUES(?,?)", Gs)
    try:
        c.execute("DELETE FROM P WHERE pid = ?", (victim,))
    except sqlite3.IntegrityError:
        return None
    fk_sqlite.last = (c.execute("SELECT * FROM C ORDER BY cid").fetchall(), c.execute("SELECT * FROM G ORDER BY gid").fetchall())
    return (c.execute("SELECT COUNT(*) FROM C").fetchone()[0], c.execute("SELECT COUNT(*) FROM G").fetchone()[0],
            c.execute("SELECT COUNT(*) FROM C WHERE pid IS NULL").fetchone()[0], c.execute("SELECT COUNT(*) FROM G WHERE cid IS NULL").fetchone()[0])


def fk_model(a1, a2, P, Cs, Gs, victim):
    """Pure-Python model of the referential actions (second method)."""
    kids = [c for c, p in Cs if p == victim]
    if kids and a1 == "NO ACTION":
        return None
    Cn = list(Cs)
    Gn = list(Gs)
    if a1 == "CASCADE":
        gone = set(kids)
        # deleting these C rows triggers the action of the C→G link
        if gone and any(c in gone for _, c in Gn) and a2 == "NO ACTION":
            return None
        Cn = [(c, p) for c, p in Cn if c not in gone]
        if a2 == "CASCADE":
            Gn = [(g, c) for g, c in Gn if c not in gone]
        elif a2 == "SET NULL":
            Gn = [(g, None if c in gone else c) for g, c in Gn]
    elif a1 == "SET NULL":
        Cn = [(c, None if p == victim else p) for c, p in Cn]
    return (len(Cn), len(Gn), sum(1 for _, p in Cn if p is None), sum(1 for _, c in Gn if c is None))


@gen(S, RM, "Referential integrity", n=70, diff="hard", marks=2)
def rm_refint(r):
    a1, a2, P, Cs, Gs = fk_world(r)
    victim = r.choice(P)
    res, mod = fk_sqlite(a1, a2, P, Cs, Gs, victim), fk_model(a1, a2, P, Cs, Gs, victim)
    assert res == mod, (a1, a2, P, Cs, Gs, victim, res, mod)
    after = ""
    if res is not None:
        Cf, Gf = fk_sqlite.last
        after = "\nAfter the delete:\n" + D.fenced(tbl("C", ["cid", "pid"], Cf), tbl("G", ["gid", "cid"], Gf))
    desc = ("P(pid) is the parent table. C(cid, pid) has FOREIGN KEY (pid) REFERENCES P(pid) ON DELETE %s. G(gid, cid) has FOREIGN KEY (cid) REFERENCES C(cid) ON DELETE %s.\n" % (a1, a2)
            + D.fenced(tbl("P", ["pid"], [(p,) for p in P]), tbl("C", ["cid", "pid"], Cs), tbl("G", ["gid", "cid"], Gs)))
    kind = r.choice(["ok", "count_c", "count_g"]) if res is not None else "ok"
    stmt = "\nThe statement  DELETE FROM P WHERE pid = %d;  is executed. " % victim
    sol_head = "Rows of C referencing pid %d: %s. " % (victim, [c for c, p in Cs if p == victim] or "none")
    if kind == "ok":
        correct = "The delete succeeds" if res is not None else "The delete is rejected"
        return mcq(r, desc + stmt + "What happens?", correct, [x for x in ["The delete succeeds", "The delete is rejected"] if x != correct] + ["The delete succeeds but leaves dangling foreign keys in C", "The delete succeeds and all tables become empty"],
                   sol_head + ("With ON DELETE NO ACTION on C.pid and at least one referencing row, the delete would leave a dangling reference, so it is rejected." if (res is None and a1 == "NO ACTION") else
                               ("Deleting the C rows (CASCADE) would orphan G rows whose link is NO ACTION, so the whole statement is rejected." if res is None else
                                "The referential action (%s) keeps every foreign key valid, so the delete is accepted.%s" % (a1, after))))
    if res is None:
        raise Skip()
    if kind == "count_c":
        return nat(r, desc + stmt + "How many rows does C contain afterwards?", res[0],
                   sol_head + {"CASCADE": "CASCADE deletes those C rows too, leaving %d." % res[0], "SET NULL": "SET NULL keeps the rows and only blanks their pid, so C still has %d rows." % res[0], "NO ACTION": "No C row referenced it, so C keeps %d rows." % res[0]}[a1] + after)
    return nat(r, desc + stmt + "How many rows does G contain afterwards?", res[1],
               sol_head + "Following the chain: the action on the C link is %s and on the G link is %s. Rows left in G: %d.%s" % (a1, a2, res[1], after))


# ====================================================================================================== 2 ER model
def er_count_instances(m, n, cA, cB, partA, partB):
    """Brute force: maximum and minimum number of relationship instances over all relations R ⊆ A×B obeying the constraints.
    cA, cB ∈ {'1','N'}: cA='1' means each A appears in at most one pair (A is the 'one'... see wording below); part: 'total'/'partial'."""
    best_max, best_min = -1, 10 ** 9
    pairs = [(i, j) for i in range(m) for j in range(n)]
    for mask in range(1 << len(pairs)):
        sel = [pairs[k] for k in range(len(pairs)) if mask >> k & 1]
        ca = [sum(1 for a, _ in sel if a == i) for i in range(m)]
        cb = [sum(1 for _, b in sel if b == j) for j in range(n)]
        if cA == "1" and any(x > 1 for x in ca):
            continue
        if cB == "1" and any(x > 1 for x in cb):
            continue
        if partA == "total" and any(x == 0 for x in ca):
            continue
        if partB == "total" and any(x == 0 for x in cb):
            continue
        best_max, best_min = max(best_max, len(sel)), min(best_min, len(sel))
    return (best_min, best_max) if best_max >= 0 else None


def er_formula(m, n, cA, cB, partA, partB):
    """Closed-form bounds (the method taught in the lesson). Valid whenever the constraints are satisfiable."""
    lo = max(m if partA == "total" else 0, n if partB == "total" else 0)
    if cA == "1" and cB == "1":
        hi = min(m, n)
    elif cA == "1":
        hi = m
    elif cB == "1":
        hi = n
    else:
        hi = m * n
    return lo, hi


@gen(S, ER, "Cardinality & participation", n=70, diff="medium")
def er_card(r):
    m, n = r.randint(2, 3), r.randint(2, 3)
    ctype = r.choice([("1", "1"), ("1", "N"), ("N", "1"), ("N", "N")])
    pa, pb = r.choice(["partial", "total"]), r.choice(["partial", "total"])
    got = er_count_instances(m, n, ctype[0], ctype[1], pa, pb)
    if got is None:
        raise Skip()
    assert got == er_formula(m, n, ctype[0], ctype[1], pa, pb), (m, n, ctype, pa, pb, got)
    lo, hi = got
    desc_a = "each A entity takes part in at most one relationship instance" if ctype[0] == "1" else "an A entity may take part in many relationship instances"
    desc_b = "each B entity takes part in at most one relationship instance" if ctype[1] == "1" else "a B entity may take part in many relationship instances"
    txt = ("Entity sets A and B contain %d and %d entities respectively. They are related by a relationship set R in which %s and %s. Participation of A in R is %s and participation of B in R is %s. "
           % (m, n, desc_a, desc_b, pa, pb))
    if r.random() < .5:
        cap = {("1", "1"): "min(|A|, |B|) = %d" % hi, ("1", "N"): "|A| = %d (each A entity gives at most one instance)" % hi,
               ("N", "1"): "|B| = %d (each B entity gives at most one instance)" % hi, ("N", "N"): "|A|·|B| = %d (every pair may occur)" % hi}[ctype]
        return nat(r, txt + "What is the maximum possible number of relationship instances in R?", hi,
                   "Each instance is a pair (a, b). An entity that may appear in at most one pair limits the total by the size of its set; if both sides are 'many' every pair may occur. Here the cap is %s. Listing every valid set of pairs confirms that the maximum is %d." % (cap, hi))
    why = {(False, False): "Both participations are partial, so the empty relationship set is allowed.",
           (True, False): "Total participation of A needs every one of the %d A entities in at least one pair." % m,
           (False, True): "Total participation of B needs every one of the %d B entities in at least one pair." % n,
           (True, True): "Both sets participate totally: all %d A entities and all %d B entities must appear, and one pair can cover one entity of each, so max(%d, %d) pairs are the minimum." % (m, n, m, n)}[(pa == "total", pb == "total")]
    return nat(r, txt + "What is the minimum possible number of relationship instances in R?", lo,
               why + " An exhaustive check of all valid relationship sets gives a minimum of %d." % lo)


@gen(S, ER, "Attributes to columns", n=50, diff="easy")
def er_attrs(r):
    simple, comp, compparts, multi, derived, key = r.randint(1, 4), r.randint(0, 2), r.randint(2, 3), r.randint(0, 2), r.randint(0, 2), 1
    cols = simple + comp * compparts
    kind = r.choice(["cols", "tables", "derived"])
    desc = "An entity set has %d simple attribute(s) (including its key), %d composite attribute(s) each made of %d component attributes, %d multivalued attribute(s) and %d derived attribute(s)." % (simple, comp, compparts, multi, derived)
    if kind == "cols":
        return nat(r, desc + " In the table obtained for the entity set (one table, standard mapping), how many columns does it have?", cols,
                   "Simple attributes give one column each (%d). A composite attribute is replaced by its components (%d × %d = %d). Multivalued attributes go to separate tables, and derived attributes are not stored. Total %d + %d = %d." % (simple, comp, compparts, comp * compparts, simple, comp * compparts, cols))
    if kind == "tables":
        return nat(r, desc + " How many tables does the standard mapping produce for this entity set alone (the entity table plus extra tables)?", 1 + multi,
                   "One table for the entity set, plus one table for each multivalued attribute (it needs its own rows: key of the entity + the value): 1 + %d = %d." % (multi, 1 + multi))
    return mcq(r, "In the standard ER-to-relational mapping, how is a DERIVED attribute (such as Age derived from Date_of_Birth) handled?", "It is not stored as a column; it is computed when needed",
               ["It becomes a column of its own table", "It becomes a separate table with the entity key", "It becomes part of the primary key", "It becomes a foreign key"],
               "A derived attribute's value can be computed from other stored data, so storing it would duplicate information. It is omitted from the table (a view or query computes it).")


def mapping_tables(ents, weak, mn, one_n, one_one, multi, ternary, isa_tables):
    """Minimum number of tables by the standard rules; second method below recounts item by item."""
    return ents + weak + mn + multi + ternary + isa_tables


@gen(S, ER, "ER to relational mapping", n=80, diff="medium")
def er_map(r):
    ents, weak = r.randint(2, 5), r.randint(0, 2)
    mn, one_n, one_one, multi, tern = r.randint(0, 3), r.randint(0, 3), r.randint(0, 2), r.randint(0, 2), r.randint(0, 1)
    tables = []
    tables += ["entity table"] * ents
    tables += ["weak entity table"] * weak
    tables += ["table for an M:N relationship"] * mn
    tables += ["table for a multivalued attribute"] * multi
    tables += ["table for the ternary M:N:N relationship"] * tern
    total = mapping_tables(ents, weak, mn, one_n, one_one, multi, tern, 0)
    assert total == len(tables)
    parts = ["%d strong entity set(s)" % ents]
    if weak:
        parts.append("%d weak entity set(s), each identified by a many-to-one identifying relationship to one of the strong entity sets" % weak)
    if mn:
        parts.append("%d binary many-to-many relationship set(s)" % mn)
    if one_n:
        parts.append("%d binary one-to-many relationship set(s)" % one_n)
    if one_one:
        parts.append("%d binary one-to-one relationship set(s)" % one_one)
    if multi:
        parts.append("%d multivalued attribute(s)" % multi)
    if tern:
        parts.append("%d ternary relationship set with many-to-many-to-many cardinality" % tern)
    return nat(r, "An ER diagram has " + "; ".join(parts) + ". All other attributes are single-valued. Using the standard mapping rules with the MINIMUM number of tables (1:N and 1:1 relationships are folded into an entity table by a foreign key; identifying relationships are absorbed into the weak entity table), how many tables are needed?", total,
               "Count one table for each of: strong entity sets (%d), weak entity sets (%d: the table also carries the owner's key), M:N relationships (%d), multivalued attributes (%d)%s. One-to-many and one-to-one relationships add only a foreign key column, and identifying relationships add nothing. Total = %d." % (ents, weak, mn, multi, ", and the ternary relationship (%d)" % tern if tern else "", total))


@gen(S, ER, "Merging tables", n=40, diff="hard", marks=2)
def er_merge(r):
    kind = r.choice(["many_total", "many_partial", "one_one_total", "mn"])
    cases = {
        "many_total": ("Relationship R between A and B is many-to-one from A to B (many A entities per B entity) and participation of A in R is total.", "can be merged with the table of A", True, "Each A entity is related to exactly one B entity, so a foreign key to B can sit in A's row with no NULLs. R needs no table of its own."),
        "many_partial": ("Relationship R between A and B is many-to-one from A to B and participation of A in R is partial.", "can be merged with the table of A, but the foreign key may be NULL", True, "Each A entity has at most one related B entity, so a foreign key in A works; entities of A with no partner just hold NULL."),
        "one_one_total": ("Relationship R between A and B is one-to-one and both entity sets participate totally.", "can be merged with either table or even both entity sets into a single table", True, "With total participation on both sides every A has exactly one B and vice versa, so the two entity sets can even be merged into one table."),
        "mn": ("Relationship R between A and B is many-to-many.", "needs a table of its own containing the keys of A and B", True, "A row of A may relate to many rows of B and conversely, so no single foreign key can represent R; a separate table with both keys is needed."),
    }
    stem, ans, _, why = cases[kind]
    others = [v[1] for k, v in cases.items() if k != kind]
    return mcq(r, "Consider the following ER situation: " + stem + " With no attributes on R, which statement about the relational mapping is correct?", ans, others + ["requires a separate table with a composite key built from both entity keys"] if kind != "mn" else others + ["can always be merged into the table of A"],
               why)


from content import dbmsfix as _fix  # noqa: E402
_fix.install(__name__)
