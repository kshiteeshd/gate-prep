"""TOC - extra-depth generators for chapters whose first pool was small."""
import math

from content.g_toc2 import *  # noqa: F401,F403
from content.g_toc2 import S, AMB, DPDA, CPL, TMV, REC, HLT, PCP, RCR, yn
from content.kit import *
from learn.a_toc_06 import pcp_solve


@gen(S, DPDA, "DPDA counts", n=80, diff="medium")
def x_dpda(r):
    kind = r.choice(["wcw", "pal", "height", "acc", "alpha"])
    k, n = r.randint(2, 4), r.randint(2, 7)
    if kind == "wcw":
        return nat(r, "How many strings of the form w c w^R exist with |w| = %d over a %d-letter alphabet for w (c is a separate marker)?" % (n, k), k ** n, "w determines the whole string.")
    if kind == "pal":
        return nat(r, "How many even-length palindromes of length %d exist over %d symbols?" % (2 * n, k), k ** n, "The first half is free.")
    if kind == "height":
        m = r.randint(1, n)
        return nat(r, "A DPDA for a^n b^n pushes one symbol per a and pops one per b above Z0. After reading a^%d b^%d, how many symbols are on the stack?" % (n, m), n - m + 1, "n - m plus Z0.")
    if kind == "acc":
        a, b = r.randint(0, 5), r.randint(0, 5)
        return yn(r, "Does a DPDA for a^n b^n accept a^%d b^%d?" % (a, b), a == b, "Accepted iff the counts are equal.")
    return nat(r, "A DPDA for w c w^R uses a stack alphabet of %d symbols plus Z0. How many different stack symbols does it have?" % k, k + 1, "Letters plus the bottom marker.")


@gen(S, AMB, "Counting parse trees", n=80, diff="medium")
def x_amb(r):
    kind = r.choice(["cat", "ss", "bin", "cnf", "ops"])
    k = r.randint(2, 10)
    if kind == "cat":
        return nat(r, "E → E + E + E - E + id. How many parse trees does an expression with %d operators have?" % k, math.comb(2 * k, k) // (k + 1), "Catalan number.")
    if kind == "ss":
        return nat(r, "S → SS + a. How many parse trees does the string a^%d have?" % (k + 1), math.comb(2 * k, k) // (k + 1), "Catalan number of the splits.")
    if kind == "bin":
        return nat(r, "How many distinct binary trees have %d internal nodes (the number of ways to fully parenthesise %d binary operators)?" % (k, k), math.comb(2 * k, k) // (k + 1), "Catalan.")
    if kind == "cnf":
        return nat(r, "A CNF parse tree has a yield of length %d. How many internal nodes with two variable children does it have?" % (k + 1), k, "n - 1 binary rules.")
    return nat(r, "How many internal nodes does a parse tree for a string of length %d have in a CNF grammar?" % k, 2 * k - 1, "n - 1 binary plus n terminal rules.")


@gen(S, CPL, "CFL pumping and decisions", n=80, diff="medium")
def x_cpl(r):
    kind = r.choice(["lang", "dec", "window", "cyk", "proof"])
    if kind == "lang":
        x = r.choice([("a^n b^n c^n d^n", False), ("a^n b^n c^m d^m", True), ("a^i b^j c^k with i < j < k", False), ("a^n b^m with n ≠ m", True), ("w # w", False), ("a^n b^n c^2n", False), ("ww^R", True), ("a^2^n", False), ("a^n b^(n^2)", False), ("{x : |x|_a = |x|_b}", True)])
        return yn(r, "Is the language %s context-free?" % x[0], x[1], "Count the independent comparisons the stack would need.")
    if kind == "dec":
        x = r.choice([("is the language of a PDA empty", "decidable"), ("is the language of a PDA finite", "decidable"), ("do two PDAs accept the same language", "undecidable"), ("does a CFG generate every string", "undecidable"), ("is a given string in L(G)", "decidable"), ("is L(G1) ∩ L(G2) empty", "undecidable"), ("is a CFG ambiguous", "undecidable")])
        return mcq(r, "For CFGs and PDAs, the question '%s' is" % x[0], x[1], ["decidable" if x[1] == "undecidable" else "undecidable", "NP-complete", "trivially false"], "Standard decision properties.")
    if kind == "window":
        p, a, b = r.randint(3, 12), 0, 0
        return nat(r, "With pumping length p = %d, what is the largest possible length of vwx?" % p, p, "|vwx| ≤ p.")
    if kind == "cyk":
        n = r.randint(3, 12)
        return nat(r, "CYK fills a triangular table for a string of length %d. How many cells does it have?" % n, n * (n + 1) // 2, "n(n+1)/2.")
    p = r.randint(3, 7)
    return nat(r, "For s = a^%d b^%d c^%d in {a^n b^n c^n}, how many distinct symbols can the window vwx touch at most?" % (p, p, p), 2, "A window of length at most p cannot span three blocks.")


@gen(S, TMV, "More TM variants", n=80, diff="medium")
def x_tmv(r):
    kind = r.choice(["sq", "tree", "fac", "eq", "slow"])
    if kind == "sq":
        t = r.randint(5, 300)
        return nat(r, "A %d-tape TM runs in %d steps. A single-tape simulation takes O(t^2); what is t^2?" % (r.randint(2, 5), t), t * t, "Quadratic bound.")
    if kind == "tree":
        b, d = r.randint(2, 5), r.randint(2, 7)
        return nat(r, "An NTM branches at most %d ways per step and the deepest path has %d steps. A deterministic breadth-first simulation examines at most how many configurations at the last level?" % (b, d), b ** d, "b^d.")
    if kind == "fac":
        n, m = r.randint(1, 3), r.randint(2, 3)
        return nat(r, "A TM has %d state(s) (plus a halt state), %d tape symbols and directions L or R. How many choices does each transition table entry have?" % (n, m), (n + 1) * m * 2, "Next state x symbol x direction.")
    if kind == "eq":
        x = r.choice([("a TM with a stay-in-place move", True), ("a TM with 5 tapes", True), ("a TM with two stacks", True), ("a finite automaton with two counters", False), ("a PDA with one stack", False), ("a TM with a read-only tape", False)])
        return yn(r, "Is %s as powerful as an ordinary Turing machine?" % x[0], x[1], "Equivalent models versus restricted ones.")
    return mcq(r, "Simulating a nondeterministic TM by a deterministic one", "costs exponential time in the worst case", ["costs nothing", "is impossible", "needs two tapes only"], "Breadth-first search over configurations.")


@gen(S, REC, "RE classification", n=80, diff="medium")
def x_rec(r):
    kind = r.choice(["cls", "closure", "par", "chain"])
    if kind == "cls":
        x = r.choice([("{<M> : L(M) = ∅}", "not RE"), ("{<M> : L(M) ≠ ∅}", "RE but not recursive"), ("{(M, w) : M halts on w}", "RE but not recursive"), ("{(M, w) : M does not halt on w}", "not RE"), ("{<M> : M has 5 states}", "recursive"),
                      ("{<M> : L(M) is finite}", "not RE"), ("any regular language", "recursive"), ("{<M> : M halts on the empty tape}", "RE but not recursive")])
        return mcq(r, "The language %s is" % x[0], x[1], [y for y in ["recursive", "RE but not recursive", "not RE"] if y != x[1]], "Use Rice's theorem and the RE hierarchy.")
    if kind == "closure":
        op = r.choice(["union", "intersection", "complement", "concatenation", "difference"])
        return yn(r, "Are the recursively enumerable languages closed under %s?" % op, op in ("union", "intersection", "concatenation"), "Closure table for RE languages.")
    if kind == "par":
        a, b = r.randint(5, 80), r.randint(5, 80)
        return nat(r, "A decider is built from recognisers for L and its complement, run alternately one step each. If the complement's recogniser accepts after %d of its own steps, how many total steps are used (counting both machines)?" % b, 2 * b, "Alternating steps.")
    return nat(r, "How many of the classes regular, context-free, context-sensitive, recursive are contained in the recursively enumerable languages?", 4, "All of them.")


@gen(S, HLT, "Undecidability facts", n=80, diff="medium")
def x_hlt(r):
    kind = r.choice(["fact", "count", "diag", "machines"])
    if kind == "fact":
        x = r.choice([("Does a given TM halt on a given input", "undecidable"), ("Does a given DFA accept a given string", "decidable"), ("Does a TM halt on the empty tape", "undecidable"), ("Is L(M) empty for a TM M", "undecidable"), ("Does a TM halt within 1000 steps on w", "decidable"), ("Does a given TM have at least 3 states", "decidable")])
        return mcq(r, "%s? This problem is" % x[0], x[1], ["decidable" if x[1] == "undecidable" else "undecidable", "NP-complete", "regular"], "Halting and its relatives.")
    if kind == "count":
        n = r.randint(2, 12)
        return nat(r, "How many binary strings of length exactly %d could encode a machine?" % n, 2 ** n, "2^n.")
    if kind == "diag":
        n = r.randint(3, 8)
        rows = ["".join(r.choice("01") for _ in range(n)) for _ in range(n)]
        return nat(r, "In a table of %d languages the rows are %s. How many positions of the diagonal equal 1?" % (n, ", ".join(rows)), sum(rows[i][i] == "1" for i in range(n)), "Read position i of row i.")
    return mcq(r, "The number of Turing machines is", "countably infinite", ["finite", "uncountable", "zero"], "Each has a finite description.")


@gen(S, PCP, "PCP search", n=80, diff="medium")
def x_pcp(r):
    kind = r.choice(["solve", "len", "cls", "count"])
    letters = "ab"
    doms = [("".join(r.choice(letters) for _ in range(r.randint(1, 3))), "".join(r.choice(letters) for _ in range(r.randint(1, 3)))) for _ in range(r.randint(2, 3))]
    txt = ", ".join("(%s, %s)" % d for d in doms)
    if kind == "solve":
        sol = pcp_solve(doms, 6)
        return yn(r, "For the dominoes (top, bottom) %s, does a solution with at most 6 dominoes exist?" % txt, sol is not None, "Search sequences systematically.")
    if kind == "len":
        sol = pcp_solve(doms, 6)
        if not sol:
            raise Skip()
        return nat(r, "For the dominoes (top, bottom) %s, what is the length of the shortest solution (at most 6)?" % txt, len(sol), "Breadth-first search by length.")
    if kind == "cls":
        x = r.choice([("whether two CFLs have an empty intersection", "undecidable"), ("whether a CFG generates Σ*", "undecidable"), ("whether a CFG's language is empty", "decidable"), ("whether a string is in a CFG's language", "decidable"), ("solvability of PCP over one letter", "decidable")])
        return mcq(r, "Deciding %s is" % x[0], x[1], ["decidable" if x[1] == "undecidable" else "undecidable", "NP-hard only", "regular"], "PCP is the source of these results.")
    d, n = r.randint(2, 6), r.randint(2, 8)
    return nat(r, "With %d dominoes, how many sequences of length %d must a brute-force search examine?" % (d, n), d ** n, "d^n.")


@gen(S, RCR, "More closure facts", n=80, diff="medium")
def x_rcr(r):
    kind = r.choice(["cls", "closure", "count", "par"])
    if kind == "cls":
        x = r.choice([("RE but not recursive", "not RE"), ("recursive", "recursive")])
        return mcq(r, "If L is %s, its complement is" % x[0], x[1], [y for y in ["recursive", "not RE", "RE but not recursive"] if y != x[1]], "L recursive iff L and its complement are RE.")
    if kind == "closure":
        op = r.choice(["union", "intersection", "complement", "concatenation", "difference", "Kleene star", "reversal", "homomorphism"])
        return yn(r, "Are the recursive languages closed under %s?" % op, op != "homomorphism", "Erasing homomorphisms break closure of recursive languages.")
    if kind == "count":
        k = r.randint(2, 6)
        ops = ["union", "intersection", "complement", "concatenation", "Kleene star", "reversal", "difference"][:k + 1]
        return nat(r, "Out of %s, how many are closed for the recursive languages?" % ", ".join(ops), len(ops), "All of these operations preserve recursiveness.")
    a, b, c = r.randint(5, 50), r.randint(5, 50), r.randint(5, 50)
    return nat(r, "Three recognisers need %d, %d and %d own steps to accept a string. Running them in round-robin (one step each in turn), how many total steps pass before the first acceptance?" % (a, b, c), 3 * min(a, b, c), "Three machines advance together.")
