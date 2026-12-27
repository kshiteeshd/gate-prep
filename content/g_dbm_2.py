"""Databases · Modules 4, 7, 8, 9: generators for the new sub-chapters."""
import itertools

from content import dbmslib as D
from content.dbmsbank import facts
from content.g_db4 import fd_text, rand_fd_set, sch
from content.kit import *

S = "DBMS"

# ---------------------------------------------------------------------------------------------- relation properties
facts(S, "Relation Properties", "Relation properties", "relations in the relational model",
      [("A relation is a set of tuples, so it has no duplicate tuples", "sets cannot repeat members"),
       ("The order of tuples in a relation is irrelevant", "a set has no order"),
       ("The order of attributes does not matter when attributes are identified by name", "names, not positions, identify them"),
       ("Every value in a tuple is atomic or NULL", "that is first normal form"),
       ("The degree of a relation is its number of attributes", "also called arity"),
       ("The cardinality of a relation is its number of tuples", "it changes with inserts and deletes"),
       ("Attribute names within one relation must be distinct", "otherwise they could not identify columns"),
       ("The degree of a relation is fixed by its schema", "changing it needs DDL")],
      [("A relation may contain duplicate tuples", "a relation is a set; SQL tables may, relations may not"),
       ("The cardinality of a relation is the number of its attributes", "that is the degree"),
       ("Two relations with the same tuples in a different order are different relations", "order is irrelevant"),
       ("A value in a relation may be a list of values", "values must be atomic"),
       ("Degree changes whenever a tuple is inserted", "degree depends on the schema; cardinality changes"),
       ("Attribute order is part of the relation's meaning", "attributes are identified by name"),
       ("An SQL table is exactly a relation", "SQL tables are bags and may hold duplicate rows")])


@gen(S, "Relation Properties", "Relation properties", n=40, diff="easy")
def rel_sizes(r):
    kind = r.choice(["maxcard", "numrel", "degree", "cartesian"])
    d = r.randint(2, 3)
    sizes = [r.randint(2, 6) for _ in range(d)]
    prod = 1
    for x in sizes:
        prod *= x
    attrs = ", ".join("A%d with %d values" % (i + 1, x) for i, x in enumerate(sizes))
    if kind == "maxcard":
        return nat(r, "A relation has attributes %s. What is the maximum number of tuples it can hold?" % attrs, prod, "Each tuple is a point of the product of the domains: %s = %d." % (" × ".join(map(str, sizes)), prod))
    if kind == "numrel":
        sizes = [r.randint(1, 2) for _ in range(2)]
        prod = sizes[0] * sizes[1]
        return nat(r, "R(A, B) has |dom(A)| = %d and |dom(B)| = %d. How many different relations (instances) can R have, counting the empty relation?" % (sizes[0], sizes[1]), 2 ** prod, "There are %d possible tuples and each is present or absent: 2^%d = %d." % (prod, prod, 2 ** prod))
    if kind == "degree":
        a, b = r.randint(2, 5), r.randint(2, 6)
        return nat(r, "Relations R and S have degrees %d and %d. What is the degree of their Cartesian product R × S?" % (a, b), a + b, "The Cartesian product concatenates every tuple of R with every tuple of S, so the degrees add: %d + %d = %d." % (a, b, a + b))
    m, n = r.randint(3, 40), r.randint(3, 40)
    return nat(r, "Relations R and S have cardinalities %d and %d. What is the cardinality of R × S?" % (m, n), m * n, "Every tuple of R pairs with every tuple of S: %d × %d = %d." % (m, n, m * n))


# ---------------------------------------------------------------------------------------------- FD types
@gen(S, "Functional Dependencies", "FD types", n=60, diff="medium")
def fd_types(r):
    kind = r.choice(["holds", "trivial", "count_trivial", "partial", "count_fd_sets"])
    if kind == "holds":
        rows = [(r.randint(1, 3), r.randint(1, 3), r.randint(1, 2)) for _ in range(r.randint(4, 6))]
        rows = list(dict.fromkeys(rows))
        if len(rows) < 4:
            raise Skip()
        X, Y = r.sample([0, 1, 2], 2)
        names = "ABC"
        holds = len({(t[X], t[Y]) for t in rows}) == len({t[X] for t in rows})
        tbl = "; ".join("(%d, %d, %d)" % t for t in rows)
        return mcq(r, "The relation R(A, B, C) currently holds the tuples %s. Which statement about %s → %s is correct for this instance?" % (tbl, names[X], names[Y]),
                   "It holds in this instance" if holds else "It is violated by this instance",
                   ["It is violated by this instance" if holds else "It holds in this instance", "It is a trivial dependency", "It holds because %s is a key" % names[X]],
                   "Group the tuples by %s: %s. The dependency %s → %s holds iff every group has one %s-value, and here it %s." % (names[X], "each group has one value" if holds else "some group has two values", names[X], names[Y], names[Y], "does" if holds else "does not"))
    if kind == "trivial":
        U = list("ABCD")
        X = tuple(sorted(r.sample(U, r.randint(1, 3))))
        sub = r.random() < 0.5
        Y = tuple(sorted(r.sample(list(X), r.randint(1, len(X))))) if sub else tuple(sorted(r.sample([a for a in U if a not in X], 1)))
        trivial = set(Y) <= set(X)
        return mcq(r, "In R(A, B, C, D), is the dependency %s → %s trivial?" % ("".join(X), "".join(Y)), "Yes" if trivial else "No", ["No" if trivial else "Yes", "Only if %s is a key" % "".join(X), "Only in a BCNF relation"], "A dependency X → Y is trivial iff Y ⊆ X; here %s ⊆ %s is %s." % ("".join(Y), "".join(X), "true" if trivial else "false"))
    if kind == "count_trivial":
        n = r.randint(2, 5)
        return nat(r, "A relation has %d attributes. For the left side consisting of all %d attributes, how many non-empty right sides Y give a trivial dependency?" % (n, n), 2 ** n - 1, "Every non-empty subset of the attributes is trivially determined by all of them: 2^%d − 1 = %d." % (n, 2 ** n - 1))
    if kind == "partial":
        U = list("ABCD")
        fds = [(("A", "B"), ("C",)), (("A",), ("D",)) if r.random() < .5 else (("B",), ("D",))]
        keys = D.candidate_keys(U, fds)
        part = D.partial_dependencies(U, fds)
        return nat(r, "R(A, B, C, D) has dependencies %s. How many non-prime attributes are partially dependent on a candidate key?" % fd_text(fds), len({a for _, a in part}), "Candidate key(s): %s. Partially dependent non-prime attributes: %s." % (", ".join("".join(k) for k in keys), ", ".join(sorted({a for _, a in part})) or "none"))
    n = r.randint(2, 4)
    return nat(r, "How many non-trivial dependencies X → A with a single attribute on the right can be written over a relation with %d attributes, where X is a single attribute?" % n, n * (n - 1), "Choose X (%d ways) and a different A (%d ways): %d." % (n, n - 1, n * (n - 1)))


# ---------------------------------------------------------------------------------------------- identify normal forms, JD
@gen(S, "Higher Normal Forms", "Identifying normal forms", n=60, diff="medium", marks=2)
def nf_identify(r):
    for _ in range(30):
        U = list("ABCDE"[:r.choice([4, 5])])
        fds = rand_fd_set(r, U, r.randint(2, 4), wide=False)
        nf = D.highest_nf(U, fds)
        keys = D.candidate_keys(U, fds)
        ctx = "%s with dependencies %s (all values atomic)." % (sch(U), fd_text(fds))
        kind = r.choice(["highest", "count_keys", "is_bcnf", "prime"])
        story = "Candidate keys: %s. Highest normal form: %s." % (", ".join("".join(k) for k in keys), nf)
        if kind == "highest":
            return mcq(r, ctx + " What is the highest normal form of R?", nf, [x for x in ["1NF", "2NF", "3NF", "BCNF"] if x != nf], story)
        if kind == "count_keys":
            return nat(r, ctx + " How many candidate keys does R have?", len(keys), story)
        if kind == "is_bcnf":
            ok = nf == "BCNF"
            return mcq(r, ctx + " Is R in BCNF?", "Yes" if ok else "No", ["No" if ok else "Yes", "Only if it is in 5NF", "It depends on the data"], story)
        prime = sorted({a for k in keys for a in k})
        return nat(r, ctx + " How many prime attributes does R have?", len(prime), story + " Prime attributes: %s." % ", ".join(prime))
    raise Skip()


facts(S, "Higher Normal Forms", "Identifying normal forms", "normal forms",
      [("Every BCNF relation is in 3NF", "BCNF has fewer exceptions"),
       ("Every 3NF relation is in 2NF", "3NF adds a condition to 2NF"),
       ("A relation with two attributes is always in BCNF", "no dependency can have a non-key left side"),
       ("A relation in which all attributes are prime is in 3NF", "every right side is prime"),
       ("5NF removes redundancy caused by join dependencies", "it is project-join normal form"),
       ("An MVD is a special case of a join dependency", "it is a join dependency on two projections"),
       ("A relation in 3NF may still have redundancy from a dependency with a prime right side", "the exception allows it"),
       ("If every candidate key is a single attribute the relation is in 2NF", "no partial dependency is possible")],
      [("Every 3NF relation is in BCNF", "3NF allows prime right sides; BCNF does not"),
       ("2NF removes transitive dependencies", "2NF removes partial dependencies; 3NF removes transitive ones"),
       ("A relation in BCNF may have a partial dependency", "BCNF implies 2NF and 3NF"),
       ("4NF is weaker than BCNF", "4NF is stronger; it adds MVDs"),
       ("A relation with only prime attributes is always in BCNF", "it is in 3NF; BCNF needs superkey left sides"),
       ("1NF forbids all dependencies", "1NF only needs atomic values"),
       ("A relation with a single candidate key is automatically in 3NF", "transitive dependencies can still exist")])


# ---------------------------------------------------------------------------------------------- decomposition basics
@gen(S, "Decomposition Fundamentals", "Decomposition basics", n=60, diff="medium", marks=2)
def dec_join_count(r):
    for _ in range(40):
        rows = list(dict.fromkeys((r.randint(1, 3), r.randint(1, 2), r.randint(1, 3)) for _ in range(r.randint(3, 5))))
        if len(rows) < 3:
            continue
        p1 = {(a, b) for a, b, c in rows}
        p2 = {(b, c) for a, b, c in rows}
        j = {(a, b, c) for a, b in p1 for b2, c in p2 if b == b2}
        spur = len(j) - len(rows)
        tbl = "; ".join("(%d, %d, %d)" % t for t in rows)
        kind = r.choice(["join", "spurious"])
        if kind == "join":
            return nat(r, "R(A, B, C) holds the tuples %s. It is decomposed into R1(A, B) and R2(B, C). How many tuples does the natural join of R1 and R2 have?" % tbl, len(j), "R1 has %d tuples and R2 has %d; joining on B gives %d tuples, of which %d belong to R." % (len(p1), len(p2), len(j), len(rows)))
        return nat(r, "R(A, B, C) holds the tuples %s. After decomposing into R1(A, B) and R2(B, C), how many spurious tuples appear in the natural join?" % tbl, spur, "The join has %d tuples; R had %d; the difference %d is the number of spurious tuples." % (len(j), len(rows), spur))
    raise Skip()


facts(S, "Decomposition Fundamentals", "Decomposition basics", "decomposition of relations",
      [("A lossy decomposition produces spurious tuples in the natural join", "extra tuples appear"),
       ("The natural join of the projections always contains the original relation", "no original tuple is lost"),
       ("A lossless decomposition gives back exactly the original relation", "no spurious tuples"),
       ("Lossless join and dependency preservation are independent properties", "neither implies the other"),
       ("The union of the attribute sets of the parts must equal the attributes of R", "otherwise information is lost"),
       ("Decomposition is used to remove redundancy and anomalies", "each fact is stored once"),
       ("Queries over a decomposed schema may need joins", "facts are in different relations"),
       ("A binary decomposition is lossless if the common attributes are a key of one part", "then the join is unique")],
      [("A lossless decomposition never needs a join to rebuild the relation", "rebuilding is the natural join"),
       ("A lossy decomposition loses tuples in the join", "it gains spurious tuples"),
       ("Dependency preservation implies a lossless join", "they are independent"),
       ("A decomposition may omit attributes without loss", "omitting attributes loses information"),
       ("Spurious tuples exist in a lossless decomposition", "lossless means no spurious tuples"),
       ("Decomposition always improves query speed", "joins may slow queries down")])


# ---------------------------------------------------------------------------------------------- chase
@gen(S, "Chase Algorithm", "Chase algorithm", n=70, diff="hard", marks=2)
def chase_q(r):
    for _ in range(60):
        U = list("ABCDE"[:r.choice([4, 5])])
        fds = rand_fd_set(r, U, r.randint(2, 3), wide=False)
        k = r.choice([3, 3, 4])
        parts = [tuple(sorted(r.sample(U, r.randint(2, 3)))) for _ in range(k)]
        if set().union(*map(set, parts)) != set(U) or len(set(parts)) < k:
            continue
        ok, rows = D.lossless_chase(U, parts, fds)
        dist_cells = sum(1 for row in rows for a in U if row[a][0] == "a")
        full = sum(1 for row in rows if all(row[a][0] == "a" for a in U))
        ctx = "%s with dependencies %s is decomposed into %s." % (sch(U), fd_text(fds), ", ".join("R%d(%s)" % (i + 1, ", ".join(p)) for i, p in enumerate(parts)))
        kind = r.choice(["lossless", "cells", "rows"])
        init = sum(len(p) for p in parts)
        story = "Initial tableau: %d distinguished cells (one per attribute of each part). After the chase the tableau has %d distinguished cells and %d row%s with only distinguished symbols, so the decomposition is %s." % (init, dist_cells, full, "" if full == 1 else "s", "lossless" if ok else "lossy")
        if kind == "lossless":
            return mcq(r, ctx + " Using the chase, the decomposition is", "lossless" if ok else "lossy", ["lossy" if ok else "lossless", "lossless only if the dependencies are empty", "undecidable by the chase"], story)
        if kind == "cells":
            return nat(r, ctx + " After the chase finishes, how many cells of the tableau hold distinguished symbols?", dist_cells, story)
        return nat(r, ctx + " After the chase finishes, how many rows consist only of distinguished symbols?", full, story)
    raise Skip()


facts(S, "Chase Algorithm", "Chase algorithm", "the chase algorithm",
      [("The tableau has one row for each part of the decomposition", "one row per Rᵢ"),
       ("A cell holds a distinguished symbol when the attribute belongs to that part", "otherwise a b-symbol"),
       ("When a distinguished and a non-distinguished symbol are equated the distinguished one is kept", "the a-symbol wins"),
       ("The decomposition is lossless if some row ends with all distinguished symbols", "that row is a tuple of the join"),
       ("Without dependencies the chase cannot make any row fully distinguished unless a part is all of R", "no equalities are forced"),
       ("The chase repeats until no symbol changes", "one pass may enable another dependency"),
       ("For two parts the chase agrees with the key test on the common attributes", "both decide the same question")],
      [("The tableau has one column for each part", "it has one column for each attribute"),
       ("Equating symbols may replace a distinguished symbol by a b-symbol", "distinguished symbols are always kept"),
       ("One pass over the dependencies is always enough", "new equalities can enable more"),
       ("The chase tests dependency preservation", "it tests the lossless-join property"),
       ("A decomposition is lossy if any row contains a distinguished symbol", "it is lossy only if no row is fully distinguished"),
       ("The chase works only for decompositions into two parts", "it works for any number of parts")])

from content import dbmsfix as _fix  # noqa: E402
_fix.install(__name__)
