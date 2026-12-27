"""Databases · chapters 6-7: functional dependencies, keys, normal forms, decomposition. Cross-checked by the second methods in dbmslib."""
import itertools
import math
import random as _random

from content import dbmslib as D
from content.kit import *

S = "DBMS"
FDT, NFT = "Functional Dependencies", "Normal Forms & Decomposition"
C = math.comb


def fd_text(fds):
    return "{ " + ", ".join("%s → %s" % ("".join(l), "".join(r)) for l, r in fds) + " }"


def sch(U):
    return "R(%s)" % ", ".join(U)


def setname(x):
    return "".join(sorted(x))


def rand_fd_set(r, U, k, wide=True):
    """Random FD set with some two-attribute left sides and an occasional two-attribute right side."""
    fds = set()
    tries = 0
    while len(fds) < k and tries < 60:
        tries += 1
        l = tuple(sorted(r.sample(U, r.choice([1, 1, 2]))))
        rest = [a for a in U if a not in l]
        rr = tuple(sorted(r.sample(rest, 2 if (wide and r.random() < .2 and len(rest) > 2) else 1)))
        fds.add((l, rr))
    return sorted(fds)


def closure_story(X, fds):
    steps = D.closure_trace(X, fds)
    out = ["Start: %s⁺ = {%s}." % (setname(X), ", ".join(sorted(X)))]
    for (l, rr), cur in steps:
        out.append("Use %s → %s (its left side is inside the closure): closure becomes {%s}." % ("".join(l), "".join(rr), ", ".join(sorted(cur))))
    if not steps:
        out.append("No FD has its whole left side inside the closure, so it stays unchanged.")
    return " ".join(out)


def keys_story(U, fds):
    keys = D.candidate_keys(U, fds)
    rhs = set().union(*[set(r) for _, r in fds])
    must = sorted(set(U) - rhs)
    pieces = []
    if must:
        pieces.append("%s never appear%s on a right-hand side, so %s in EVERY key." % (", ".join(must), "s" if len(must) == 1 else "", "it belongs" if len(must) == 1 else "they belong"))
    pieces.append("Candidate keys: %s. Each of them has the closure of all attributes and no proper subset of it does." % ", ".join(setname(k) for k in keys))
    return " ".join(pieces)


# ===================================================================================================== 6.1 Armstrong's axioms
@gen(S, FDT, "Armstrong's axioms", n=60, diff="medium")
def fd_axioms(r):
    kind = r.choice(["rule_name", "implied", "implied", "trivial_count", "not_derivable", "union"])
    if kind == "rule_name":
        cases = [("From X → Y infer XZ → YZ", "Augmentation", ["Reflexivity", "Transitivity", "Decomposition"], "Augmentation adds the same attributes Z to both sides of a known FD."),
                 ("From X → Y and Y → Z infer X → Z", "Transitivity", ["Augmentation", "Reflexivity", "Union"], "Transitivity chains two FDs through the middle set Y."),
                 ("If Y ⊆ X then X → Y", "Reflexivity", ["Augmentation", "Transitivity", "Pseudotransitivity"], "Reflexivity gives the trivial FDs; it needs no premises."),
                 ("From X → Y and X → Z infer X → YZ", "Union", ["Decomposition", "Reflexivity", "Augmentation"], "Union combines two FDs with the same left side (derived from the axioms: augment, then use transitivity)."),
                 ("From X → YZ infer X → Y", "Decomposition", ["Union", "Augmentation", "Transitivity"], "Decomposition splits a right-hand side (derived: YZ → Y is trivial, then transitivity)."),
                 ("From X → Y and WY → Z infer WX → Z", "Pseudotransitivity", ["Transitivity", "Union", "Augmentation"], "Pseudotransitivity is derived: augment X → Y by W to get WX → WY, then chain with WY → Z.")]
        t, a, w, why = r.choice(cases)
        return mcq(r, "Which inference rule is used in:  \"%s\"?" % t, a, w, why + " Armstrong's three basic axioms (reflexivity, augmentation, transitivity) are sound and complete; union, decomposition and pseudotransitivity are derived rules.")
    if kind in ("implied", "union", "not_derivable"):
        U = list("ABCDE"[:r.choice([4, 5])])
        fds = D.rand_fds(r, U, r.randint(3, 4))
        l = tuple(sorted(r.sample(U, r.choice([1, 2]))))
        cl = D.closure(l, fds)
        rest = [a for a in U if a not in l]
        target = tuple(sorted(r.sample(rest, r.choice([1, 2]) if len(rest) > 1 else 1)))
        holds = set(target) <= cl
        ctx = "%s with FDs %s." % (sch(U), fd_text(fds))
        assert holds == D.implies(fds, l, target)
        # second method: derive by repeated Armstrong application over F+ (brute force)
        plus = {(X, a) for X, a in D.f_plus_nontrivial(U, fds)}
        assert holds == all((l, a) in plus or a in l for a in target)
        return mcq(r, ctx + " Is the FD %s → %s implied by the given FDs (does it belong to F⁺)?" % ("".join(l), "".join(target)), "Yes" if holds else "No", ["No" if holds else "Yes", "Only if it is also a candidate key", "It cannot be decided without data"],
                   closure_story(l, fds) + " The target %s is %s this closure, so the FD %s." % ("".join(target), "inside" if holds else "not (entirely) inside", "is implied" if holds else "is not implied"))
    n = r.randint(2, 6)
    tot = 3 ** n - 2 ** n
    cnt = sum(1 for X in D.subsets(range(n)) for Y in D.subsets(range(n)) if set(Y) <= set(X))
    assert cnt == tot
    return nat(r, "A relation has %d attributes. How many trivial functional dependencies X → Y exist, counting only non-empty attribute sets X and Y (Y ⊆ X)?" % n, tot,
               "A trivial FD has Y ⊆ X. Choose X (non-empty) and then a non-empty subset Y of X: Σ over X of (2^|X| − 1). Each attribute is in neither, only in X, or in both X and Y: 3^%d choices, minus the cases with X empty (1) and with Y empty (2^%d − 1 more): 3^%d − 2^%d = %d." % (n, n, n, n, tot))


# ===================================================================================================== 6.2 attribute closure
@gen(S, FDT, "Attribute closure", n=80, diff="easy")
def fd_closure(r):
    U = list("ABCDEF"[:r.choice([4, 5, 5, 6])])
    fds = rand_fd_set(r, U, r.randint(3, 5))
    X = tuple(sorted(r.sample(U, r.choice([1, 1, 2]))))
    cl = D.closure(X, fds)
    # second method: closure by brute force over F+ (every attribute a with X → a derivable)
    assert cl == set(X) | {a for (Y, a) in D.f_plus_nontrivial(U, fds) if Y == X}
    kind = r.choice(["size", "contents", "super", "missing"])
    ctx = "%s with FDs %s." % (sch(U), fd_text(fds))
    story = closure_story(X, fds)
    if kind == "size":
        return nat(r, ctx + " How many attributes does the closure (%s)⁺ contain?" % "".join(X), len(cl), story)
    if kind == "contents":
        correct = "{" + ", ".join(sorted(cl)) + "}"
        wrong = set()
        for _ in range(30):
            k = r.randint(1, len(U))
            w = "{" + ", ".join(sorted(r.sample(U, k))) + "}"
            if w != correct:
                wrong.add(w)
        return mcq(r, ctx + " What is the attribute closure (%s)⁺?" % "".join(X), correct, sorted(wrong)[:5], story)
    if kind == "super":
        isk = cl >= set(U)
        return mcq(r, ctx + " Is %s a superkey of R?" % "".join(X), "Yes" if isk else "No", ["No" if isk else "Yes", "Yes, but not a candidate key", "Only if it is a prime attribute"], story + (" The closure contains every attribute, so %s is a superkey." % "".join(X) if isk else " The closure misses %s, so %s is not a superkey." % (", ".join(sorted(set(U) - cl)), "".join(X))))
    miss = sorted(set(U) - cl)
    if not miss:
        raise Skip()
    return nat(r, ctx + " How many attributes of R are NOT functionally determined by %s?" % "".join(X), len(miss), story + " Attributes outside the closure: %s." % ", ".join(miss))


# ===================================================================================================== 6.3 candidate keys
@gen(S, FDT, "Candidate keys", n=100, diff="medium")
def fd_keys(r):
    U = list("ABCDEF"[:r.choice([4, 5, 5, 6])])
    fds = rand_fd_set(r, U, r.randint(3, 5))
    keys = D.candidate_keys(U, fds)
    assert keys == D.candidate_keys_alt(U, fds)
    sup = D.superkeys(U, fds)
    prime = sorted({a for k in keys for a in k})
    ctx = "%s with FDs %s." % (sch(U), fd_text(fds))
    story = keys_story(U, fds)
    kind = r.choice(["nkeys", "super", "prime", "keysize", "is_key", "non_prime", "essential"])
    if kind == "nkeys":
        return nat(r, ctx + " How many candidate keys does R have?", len(keys), story)
    if kind == "super":
        assert len(sup) == sum(1 for c in D.subsets(U) if D.closure(c, fds) >= set(U))
        return nat(r, ctx + " How many superkeys does R have?", len(sup), story + " Every attribute set that contains a candidate key is a superkey; counting them gives %d." % len(sup))
    if kind == "prime":
        return nat(r, ctx + " How many prime attributes (attributes that occur in some candidate key) does R have?", len(prime), story + " Prime attributes: %s." % (", ".join(prime) or "none"))
    if kind == "non_prime":
        return nat(r, ctx + " How many NON-prime attributes does R have?", len(U) - len(prime), story + " Prime: %s; the other %d attribute(s) are non-prime." % (", ".join(prime), len(U) - len(prime)))
    if kind == "keysize":
        return nat(r, ctx + " What is the size of the smallest candidate key?", min(len(k) for k in keys), story)
    if kind == "essential":
        common = set.intersection(*[set(k) for k in keys])
        return nat(r, ctx + " How many attributes belong to EVERY candidate key of R?", len(common),
                   story + " Attributes common to all candidate keys: %s." % (", ".join(sorted(common)) or "none"))
    cands = []
    for k in D.subsets(U):
        if len(k) <= 3:
            cands.append(k)
    good = [k for k in cands if k in keys]
    bad = [k for k in cands if k not in keys]
    if not good or len(bad) < 3:
        raise Skip()
    c = r.choice(good)
    wrong = r.sample(bad, 3)
    why = []
    for w in wrong:
        cl = D.closure(w, fds)
        if cl >= set(U):
            why.append("%s is a superkey but not minimal (a proper subset already determines R)" % "".join(w))
        else:
            why.append("%s⁺ = {%s} does not contain every attribute" % ("".join(w), ", ".join(sorted(cl))))
    return mcq(r, ctx + " Which of the following is a candidate key of R?", "".join(c), ["".join(w) for w in wrong],
               story + " Checking the options: %s." % "; ".join(why))


# ===================================================================================================== 6.4 canonical cover
def all_min_covers_same(fds, tries=40, rng=None):
    rng = rng or _random.Random(3)
    base = D.minimal_cover(fds)
    seen = {tuple(base)}
    for _ in range(tries):
        order = list(fds)
        rng.shuffle(order)
        # rebuild a cover with a different processing order: same algorithm, shuffled input and shuffled attribute removal order
        g = sorted({(tuple(sorted(l)), (a,)) for l, rr in order for a in rr if a not in l})
        rng.shuffle(g)
        changed = True
        while changed:
            changed = False
            for i, (l, rr) in enumerate(g):
                al = list(l)
                rng.shuffle(al)
                for a in al:
                    l2 = tuple(x for x in l if x != a)
                    if l2 and set(rr) <= D.closure(l2, g):
                        g[i] = (l2, rr)
                        l = l2
                        changed = True
            g = list(dict.fromkeys(g))
            idx = list(range(len(g)))
            rng.shuffle(idx)
            for i in idx:
                rest = g[:i] + g[i + 1:]
                if D.implies(rest, *g[i]):
                    g = rest
                    changed = True
                    break
        seen.add(tuple(sorted(set(g))))
    return len(seen) == 1


@gen(S, FDT, "Canonical cover & equivalence", n=70, diff="hard", marks=2)
def fd_cover(r):
    for _ in range(30):
        U = list("ABCDE"[:r.choice([4, 5])])
        fds = rand_fd_set(r, U, r.randint(4, 6))
        mc = D.minimal_cover(fds)
        if not all_min_covers_same(fds, rng=_random.Random(r.randint(0, 99999))):
            continue
        kind = r.choice(["size", "redundant", "extraneous", "equiv", "singleton"])
        ctx = "%s with FDs %s." % (sch(U), fd_text(fds))
        if kind == "size":
            story = "Step 1: split right sides so each FD has one attribute: %s. Step 2: remove extraneous left-side attributes (an attribute A in X is extraneous if the rest of X still determines the right side). Step 3: remove redundant FDs (an FD implied by the others). The resulting canonical cover is %s." % (fd_text(sorted({(tuple(sorted(l)), (a,)) for l, rr in fds for a in rr})), fd_text(mc))
            return nat(r, ctx + " How many functional dependencies does the canonical (minimal) cover of this set contain? (The cover is unique for this set.)", len(mc), story)
        if kind == "redundant":
            red = [fd for fd in fds if D.implies([x for x in fds if x != fd], *fd)]
            if not red:
                continue
            fd = r.choice(red)
            rest = [x for x in fds if x != fd]
            return mcq(r, ctx + " Which of the following FDs is redundant (implied by the others)?", "%s → %s" % ("".join(fd[0]), "".join(fd[1])),
                       ["%s → %s" % ("".join(l), "".join(rr)) for l, rr in fds if (l, rr) != fd and not D.implies([x for x in fds if x != (l, rr)], l, rr)][:3] or None,
                       "Remove %s → %s and recompute: %s, which still contains %s, so the FD adds nothing." % ("".join(fd[0]), "".join(fd[1]), closure_story(fd[0], rest), "".join(fd[1]))) if len([1 for l, rr in fds if (l, rr) != fd and not D.implies([x for x in fds if x != (l, rr)], l, rr)]) >= 3 else (_ for _ in ()).throw(Skip())
        if kind == "extraneous":
            cands = [(l, rr) for l, rr in fds if len(l) == 2]
            if not cands:
                continue
            l, rr = r.choice(cands)
            ex = [a for a in l if set(rr) <= D.closure(tuple(x for x in l if x != a), fds)]
            lab = lambda ll, a: "%s → %s" % ("".join(ll), "".join(rr))
            if ex:
                a = ex[0]
                other = [x for x in l if x != a][0]
                return mcq(r, ctx + " In the FD %s → %s, which attribute of the left side is extraneous?" % ("".join(l), "".join(rr)), a, [x for x in [other, "both", "neither"] if x != a][:3] + ["it cannot be determined"],
                           "Attribute %s is extraneous if the other left-side attribute alone already determines the right side. %s Since %s⁺ contains %s, %s can be dropped." % (a, closure_story((other,), fds), other, "".join(rr), a))
            return mcq(r, ctx + " In the FD %s → %s, which attribute of the left side is extraneous?" % ("".join(l), "".join(rr)), "neither", list(l) + ["both"],
                       "%s: neither %s⁺ nor %s⁺ contains %s, so no attribute can be removed from the left side." % ("Test each attribute", l[0], l[1], "".join(rr)))
        if kind == "equiv":
            G = list(mc)
            if r.random() < .5:
                i = r.randrange(len(G))
                l, rr = G[i]
                bad = [a for a in U if a not in l and a not in rr]
                if not bad:
                    continue
                G[i] = (l, (r.choice(bad),))
            eq = D.fd_equivalent(fds, G)
            return mcq(r, ctx + " Let G = %s. Are F and G equivalent (F⁺ = G⁺)?" % fd_text(G), "Yes" if eq else "No", ["No" if eq else "Yes", "F covers G but G does not cover F", "Only if G is a minimal cover"],
                       "F and G are equivalent iff each FD of one is implied by the other. %s" % ("Every FD of G follows from F and every FD of F follows from G, so they are equivalent." if eq else
                         "At least one FD of G (or F) is not implied by the other set (for example check %s with the closure), so they are not equivalent." % "; ".join("%s → %s: %s" % ("".join(l), "".join(rr), "implied" if D.implies(fds, l, rr) else "NOT implied by F") for l, rr in G)))
        n = sum(len(rr) for _, rr in fds)
        return nat(r, ctx + " After splitting every right-hand side into single attributes (the first step of finding a canonical cover), how many FDs are there?", len({(tuple(sorted(l)), (a,)) for l, rr in fds for a in rr}),
                   "Replace each X → AB by X → A and X → B and drop duplicates: %s." % fd_text(sorted({(tuple(sorted(l)), (a,)) for l, rr in fds for a in rr})))
    raise Skip()


# ===================================================================================================== 7.2-7.3 normal forms
def nf_story(U, fds):
    keys = D.candidate_keys(U, fds)
    prime = {a for k in keys for a in k}
    out = ["Candidate keys: %s; prime attributes: %s." % (", ".join(setname(k) for k in keys), ", ".join(sorted(prime)))]
    part = D.partial_dependencies(U, fds)
    if part:
        out.append("Partial dependency (part of a key determines a non-prime attribute): %s → %s ⇒ not in 2NF." % ("".join(part[0][0]), part[0][1]))
        return " ".join(out)
    out.append("No partial dependency ⇒ 2NF holds.")
    viol3 = [(l, rr) for l, rr in fds if not set(rr) <= set(l) and not D.closure(l, fds) >= set(U) and not set(rr) - set(l) <= prime]
    if viol3:
        out.append("%s → %s: the left side is not a superkey and %s is non-prime ⇒ not in 3NF." % ("".join(viol3[0][0]), "".join(viol3[0][1]), ", ".join(sorted(set(viol3[0][1]) - set(viol3[0][0])))))
        return " ".join(out)
    out.append("Every FD has a superkey on the left or a prime attribute on the right ⇒ 3NF holds.")
    viol = [(l, rr) for l, rr in fds if not set(rr) <= set(l) and not D.closure(l, fds) >= set(U)]
    if viol:
        out.append("But %s → %s has a left side that is not a superkey ⇒ not in BCNF." % ("".join(viol[0][0]), "".join(viol[0][1])))
    else:
        out.append("Every left side is a superkey ⇒ BCNF.")
    return " ".join(out)


def nf_23(r, kinds):
    U = list("ABCDEF"[:r.choice([4, 5, 5])])
    fds = rand_fd_set(r, U, r.randint(2, 4))
    nf = D.highest_nf(U, fds)
    assert nf == D.highest_nf_bruteforce(U, fds)
    ctx = "%s with FDs %s." % (sch(U), fd_text(fds))
    story = nf_story(U, fds)
    kind = r.choice(kinds)
    rank = {"1NF": 1, "2NF": 2, "3NF": 3, "BCNF": 4}
    if kind == "highest":
        return mcq(r, ctx + " Assume R contains only atomic values. What is the highest normal form R satisfies?", nf, [x for x in ["1NF", "2NF", "3NF", "BCNF"] if x != nf], story)
    if kind == "is2":
        ok = rank[nf] >= 2
        return mcq(r, ctx + " Is R in second normal form (2NF)?", "Yes" if ok else "No", ["No" if ok else "Yes", "Yes, because every relation with a single key is in 2NF", "Only if it is in BCNF"], story)
    if kind == "is3":
        ok = rank[nf] >= 3
        return mcq(r, ctx + " Is R in third normal form (3NF)?", "Yes" if ok else "No", ["No" if ok else "Yes", "Yes, because every relation in 2NF is also in 3NF", "It depends on the stored data, not on the FDs"], story)
    if kind == "partial_count":
        part = D.partial_dependencies(U, fds)
        nonprime_hit = sorted({a for _, a in part})
        return nat(r, ctx + " How many NON-prime attributes are partially dependent on a candidate key?", len(nonprime_hit), story + " Non-prime attributes with a partial dependency: %s." % (", ".join(nonprime_hit) or "none"))
    keys = D.candidate_keys(U, fds)
    prime = {a for k in keys for a in k}
    viol = [(l, rr) for l, rr in fds if not set(rr) <= set(l) and not D.closure(l, fds) >= set(U) and not set(rr) - set(l) <= prime]
    return nat(r, ctx + " How many of the given FDs violate 3NF (non-trivial, left side not a superkey, and the right side contains a non-prime attribute)?", len(viol), story + " Violating FDs: %s." % (fd_text(viol) if viol else "none"))


@gen(S, NFT, "1NF and 2NF", n=60, diff="medium", marks=2)
def nf_2(r):
    return nf_23(r, ["highest", "is2", "partial_count", "is2", "partial_count"])


@gen(S, NFT, "3NF", n=60, diff="medium", marks=2)
def nf_3(r):
    return nf_23(r, ["highest", "is3", "prime", "is3", "prime"])


@gen(S, NFT, "BCNF", n=70, diff="hard", marks=2)
def nf_bcnf(r):
    for _ in range(30):
        U = list("ABCDE"[:r.choice([4, 5])])
        fds = rand_fd_set(r, U, r.randint(2, 4), wide=False)
        keys = D.candidate_keys(U, fds)
        nf = D.highest_nf(U, fds)
        ctx = "%s with FDs %s." % (sch(U), fd_text(fds))
        kind = r.choice(["viol", "three_not_b", "all_prime", "two_attr"])
        story = nf_story(U, fds)
        if kind == "viol":
            v = [(l, rr) for l, rr in fds if not set(rr) <= set(l) and not D.closure(l, fds) >= set(U)]
            return nat(r, ctx + " How many of the given FDs violate BCNF (non-trivial with a left side that is not a superkey)?", len(v), story + " Violating FDs: %s." % (fd_text(v) if v else "none"))
        if kind == "three_not_b":
            if nf != "3NF":
                continue
            return mcq(r, ctx + " Which statement about R is correct?", "R is in 3NF but not in BCNF", ["R is in BCNF", "R is in 2NF but not in 3NF", "R is only in 1NF"], story + " 3NF allows an FD X → A with X not a superkey provided A is prime; BCNF does not allow it.")
        if kind == "all_prime":
            prime = {a for k in keys for a in k}
            if prime != set(U):
                continue
            return mcq(r, ctx + " Every attribute of R is prime. Which is the strongest statement that must be true?", "R is in 3NF", ["R is in BCNF", "R is in 3NF but not in BCNF", "R is not in 2NF"],
                       "If every attribute is prime, the 3NF condition 'right side is prime' holds for every FD, so R is in 3NF. BCNF is NOT guaranteed: here the highest normal form is %s (%s)." % (nf, story))
        return mcq(r, "A relation schema has exactly two attributes. Which statement is true?", "It is always in BCNF", ["It is always in 3NF but may violate BCNF", "It may violate 2NF", "It may violate 3NF but is always in 2NF"],
                   "With two attributes A, B the only possible non-trivial FDs are A → B and/or B → A. In each case the left side is a key (or there is no such FD), so no BCNF violation can occur.")
    raise Skip()


# ===================================================================================================== 7.4 lossless join
def chase_story(U, parts, fds):
    ok, rows = D.lossless_chase(U, parts, fds)
    init = "Start with a tableau with one row per schema: a symbol is 'a' (distinguished) for an attribute of that schema, otherwise b₍row₎."
    return ok, init + (" Applying the FDs equates symbols until a row becomes all-distinguished: lossless." if ok else " Applying the FDs equates what it can, but no row becomes all-distinguished: lossy.")


@gen(S, NFT, "Lossless-join decomposition", n=90, diff="hard", marks=2)
def nf_lossless(r):
    for _ in range(40):
        U = list("ABCDE"[:r.choice([4, 5])])
        fds = rand_fd_set(r, U, r.randint(2, 4), wide=False)
        k = r.choice([2, 2, 3])
        parts = [tuple(sorted(r.sample(U, r.randint(2, len(U) - 1)))) for _ in range(k)]
        if set().union(*map(set, parts)) != set(U) or len(set(parts)) < k:
            continue
        ok, _ = D.lossless_chase(U, parts, fds)
        if k == 2:
            assert ok == D.lossless_binary(parts[0], parts[1], fds)
        assert (not ok) or D.lossless_by_instance(U, parts, fds, _random.Random(5), trials=15)
        if not ok and k == 2:
            assert not D.lossless_by_instance(U, parts, fds, _random.Random(9), trials=300, size=8, dom=3)
        ctx = "%s with FDs %s is decomposed into %s." % (sch(U), fd_text(fds), " , ".join("R%d(%s)" % (i + 1, ", ".join(p)) for i, p in enumerate(parts)))
        if k == 2:
            inter = set(parts[0]) & set(parts[1])
            cl = D.closure(inter, fds)
            story = "Binary test: R1 ∩ R2 = {%s} and its closure is {%s}. The decomposition is lossless iff R1 ∩ R2 determines R1 or R2 (i.e. the intersection is a key of one of them). Here the closure %s R1 = {%s} %s R2 = {%s}." % (
                ", ".join(sorted(inter)) or "∅", ", ".join(sorted(cl)), "contains" if ok else "contains neither", ", ".join(parts[0]), "or" if ok else "nor", ", ".join(parts[1]))
        else:
            story = chase_story(U, parts, fds)[1]
        kind = r.choice(["lossless", "lossless"])
        return mcq(r, ctx + " The decomposition is", "lossless-join" if ok else "lossy (not lossless-join)", ["lossy (not lossless-join)" if ok else "lossless-join", "lossless-join only if it is dependency preserving", "lossless-join only if both parts are in BCNF"], story)
    raise Skip()


# ===================================================================================================== 7.5 dependency preservation and algorithms
@gen(S, NFT, "Dependency preservation", n=70, diff="hard", marks=2)
def nf_preserve(r):
    for _ in range(40):
        U = list("ABCDE"[:r.choice([4, 5])])
        fds = rand_fd_set(r, U, r.randint(2, 4), wide=False)
        parts = [tuple(sorted(r.sample(U, r.randint(2, len(U) - 1)))) for _ in range(2)]
        if set(parts[0]) | set(parts[1]) != set(U) or set(parts[0]) == set(parts[1]):
            continue
        ok = D.preserves(parts, fds)
        assert ok == D.preserves_bruteforce(parts, fds)
        lost = [fd for fd in fds if not D.preserves(parts, [fd] if False else fds) or True]
        not_pres = [(l, rr) for l, rr in fds if not D.implies(D.project_fds(fds, parts[0]) + D.project_fds(fds, parts[1]), l, rr)]
        ctx = "%s with FDs %s is decomposed into R1(%s) and R2(%s)." % (sch(U), fd_text(fds), ", ".join(parts[0]), ", ".join(parts[1]))
        story = "Project the FDs onto each part (X → A holds in Ri if X ∪ {A} ⊆ Ri and A ∈ X⁺). FDs that live entirely in R1 or R2 are preserved directly; others must be derivable from the projected FDs. %s" % (
            "Every given FD is implied by the union of the projections: preserved." if ok else "The FD %s → %s cannot be derived from the projections: it is lost." % ("".join(not_pres[0][0]), "".join(not_pres[0][1])))
        if r.random() < .5:
            return mcq(r, ctx + " The decomposition is", "dependency preserving" if ok else "not dependency preserving", ["not dependency preserving" if ok else "dependency preserving", "dependency preserving only if it is lossless", "dependency preserving only if R1 ∩ R2 = ∅"], story)
        return nat(r, ctx + " How many of the given FDs are NOT preserved (cannot be derived from the FDs of R1 and R2 together)?", len(not_pres), story)
    raise Skip()


@gen(S, NFT, "Decomposition algorithms", n=70, diff="hard", marks=2)
def nf_algorithms(r):
    for _ in range(40):
        U = list("ABCDE"[:r.choice([4, 5])])
        fds = rand_fd_set(r, U, r.randint(3, 5), wide=False)
        sy = D.synthesis_3nf(U, fds)
        bd = D.bcnf_decompose(U, fds)
        if D.is_bcnf(U, fds):
            continue
        assert D.lossless_chase(U, sy, fds)[0] and D.preserves(sy, fds)
        assert all(D.is_3nf(list(sc), D.project_fds(fds, sc)) for sc in sy)
        assert D.lossless_chase(U, bd, fds)[0] and all(D.is_bcnf(list(sc), D.project_fds(fds, sc)) for sc in bd)
        if not all_min_covers_same(fds, rng=_random.Random(r.randint(0, 9999))):
            continue
        ctx = "%s with FDs %s." % (sch(U), fd_text(fds))
        kind = r.choice(["synth_count", "bcnf_count", "bcnf_preserve", "synth_includes_key"])
        mc = D.minimal_cover(fds)
        if kind == "synth_count":
            return nat(r, ctx + " The 3NF synthesis algorithm (minimal cover → one relation per group of FDs with the same left side → add a key relation if no relation contains a candidate key → drop relations contained in another) is applied. How many relations does it produce?", len(sy),
                       "Minimal cover: %s. Group by left side: %s. Candidate keys: %s%s. Resulting relations: %s." % (
                           fd_text(mc), "; ".join("%s: {%s}" % ("".join(l), ", ".join(sorted(set(l) | set(a for l2, rr in mc if l2 == l for a in rr)))) for l in sorted({l for l, _ in mc})),
                           ", ".join(setname(k) for k in D.candidate_keys(U, fds)), "" if any(set(k) <= set(sc) for sc in sy for k in D.candidate_keys(U, fds)) else " (a key relation is added)", ", ".join("(%s)" % ", ".join(sc) for sc in sy)))
        if kind == "bcnf_count":
            return nat(r, ctx + " R is decomposed into BCNF by repeatedly splitting on a violating FD X → A into (X ∪ A-closure part) and the remainder (R1 = X⁺ ∩ R, R2 = X ∪ (R − X⁺)). How many relations does the final decomposition contain? (The result is the same for every violating FD for this schema.)", len(bd),
                       "Final BCNF relations: %s. Each is checked against the FDs projected on it." % ", ".join("(%s)" % ", ".join(sc) for sc in bd))
        if kind == "bcnf_preserve":
            pres = D.preserves(bd, fds)
            return mcq(r, ctx + " R is decomposed into BCNF, giving %s. Is this decomposition dependency preserving?" % ", ".join("(%s)" % ", ".join(sc) for sc in bd), "Yes" if pres else "No", ["No" if pres else "Yes", "Yes, BCNF decomposition always preserves dependencies", "No, BCNF decomposition never preserves dependencies"],
                       "BCNF decomposition is always lossless but is NOT guaranteed to preserve dependencies. Test: project the FDs on each relation and see whether every original FD is still implied. %s" % ("All FDs are implied here: preserved." if pres else "Some FD cannot be derived from the projections: not preserved."))
        keys = D.candidate_keys(U, fds)
        covered = any(set(k) <= set(sc) for sc in D.synthesis_3nf(U, fds) for k in keys)
        return mcq(r, "In the 3NF synthesis algorithm, the extra relation containing a candidate key is added only when", "none of the relations built from the minimal cover contains a candidate key", ["the minimal cover has more than one FD", "the original relation is already in 2NF", "the decomposition would otherwise be lossy only if it is not in BCNF"],
                   "The relations built from the cover's FDs preserve dependencies, but they may fail the lossless-join test. Adding a relation with a candidate key guarantees losslessness; when some relation already contains a key it is unnecessary.")
    raise Skip()


# ===================================================================================================== 7.6 MVD and 4NF
@gen(S, NFT, "MVD & 4NF", n=60, diff="hard", marks=2)
def nf_mvd(r):
    kind = r.choice(["holds", "missing", "decomp", "fourth"])
    cols = ["A", "B", "C"]
    a = r.randint(1, 2)
    Bs = r.sample(["p", "q", "r"], r.randint(2, 3))
    Cs = r.sample(["x", "y", "z"], r.randint(2, 3))
    full = [(a, b, c) for b in Bs for c in Cs]
    if kind in ("holds", "missing", "decomp"):
        rows = list(full)
        if kind == "missing":
            rows.pop(r.randrange(len(rows)))
            if len(rows) < 2:
                raise Skip()
        holds = D.mvd_holds(rows, cols, ["A"], ["B"])
        txt = D.fenced(D.fmt_rel("R(A, B, C)", D.Rel(cols, rows)))
        if kind in ("holds", "missing"):
            assert holds == (kind == "holds")
            return mcq(r, txt + "\nDoes the multivalued dependency A →→ B hold in this instance?", "Yes" if holds else "No", ["No" if holds else "Yes", "Only if A is a key", "Only if A → B also holds"],
                       ("For A = %d the B values are %s and the C values are %s, and EVERY combination of them occurs (%d × %d = %d tuples): swapping the B parts of any two tuples with the same A stays inside the relation, so the MVD holds." % (a, sorted(Bs), sorted(Cs), len(Bs), len(Cs), len(rows)) if holds else
                        "For A = %d every B value must occur with every C value that occurs with that A. A combination is missing (the instance has %d tuples but %d × %d combinations are required), so swapping the B parts of two tuples gives a tuple that is not in R: the MVD fails." % (a, len(rows), len(set(t[1] for t in rows)), len(set(t[2] for t in rows)))))
        n4 = len(set((t[0], t[1]) for t in rows)) + len(set((t[0], t[2]) for t in rows))
        return nat(r, txt + "\nA →→ B holds, so R is decomposed into R1(A, B) and R2(A, C) to reach 4NF. How many tuples do R1 and R2 contain in total?", n4,
                   "R1 = π_{A,B}(R) has %d distinct tuples and R2 = π_{A,C}(R) has %d. Together %d (compared with %d tuples in R: the redundancy is gone)." % (len(set((t[0], t[1]) for t in rows)), len(set((t[0], t[2]) for t in rows)), n4, len(rows)))
    return r.choice([
        mcq(r, "R(A, B, C) has the multivalued dependency A →→ B and no functional dependencies other than trivial ones. A is not a key. Which statement is true?", "R is in BCNF but not in 4NF", ["R is in 4NF", "R is not in 3NF", "R is not in BCNF"],
            "BCNF concerns only functional dependencies: with only trivial FDs, R is in BCNF. 4NF requires that for every non-trivial MVD X →→ Y the left side X be a superkey. A is not a key, so A →→ B violates 4NF."),
        mcq(r, "Which statement about 4NF is correct?", "Every relation in 4NF is in BCNF", ["Every relation in BCNF is in 4NF", "4NF is concerned only with functional dependencies", "A relation in 4NF may contain a non-trivial MVD whose left side is not a superkey"],
            "Every FD X → Y implies the MVD X →→ Y, so 4NF (all non-trivial MVDs have superkey left sides) implies BCNF. The converse fails when a non-trivial MVD that is not a consequence of FDs exists."),
        mcq(r, "An MVD X →→ Y is trivial when", "Y ⊆ X or X ∪ Y is the whole set of attributes of the relation", ["X is a key", "Y is a key", "X ∩ Y = ∅"],
            "Trivial MVDs hold in every relation: either Y adds nothing (Y ⊆ X) or X ∪ Y = R (then the complement is empty). Every other MVD is non-trivial and must be justified by the data or declared."),
    ])


from content import dbmsfix as _fix  # noqa: E402
_fix.install(__name__)
