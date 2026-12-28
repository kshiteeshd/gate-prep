"""TOC (6 modules x 5 chapters) - generators written for the new chapters."""
import itertools
import math

from content.g_toc import CLOSURE, DFA, kmp_dfa, mod_dfa, rbits
from content.kit import *
from content.toc_util import language, rx_count, subset_states, tm_run
from learn.a_toc_05 import ADD, ANBN, INC, LOOP

S = "TOC"
from gate.syllabus import TOPICS
T = TOPICS["TOC"]
(STR, DFAD, NFA, SUB, MIN, RE, REFA, RGM, RCL, RPL, CFG, AMB, NF, CHH, DES, PDA, DPDA, PCG, CCL, CPL,
 TMB, TMD, TMV, REC, LBA, DEC, HLT, RIC, PCP, RCR) = T


def yn(r, text, ok, expl):
    return mcq(r, text, "Yes" if ok else "No", ["No" if ok else "Yes", "Only for finite languages", "Cannot be determined"], expl)


def pick(r, pairs, stem, right_label, wrong_labels, expl):
    x, v = r.choice(pairs)
    return mcq(r, stem % x, right_label if v else wrong_labels[0], [w for w in ([wrong_labels[0], right_label] + list(wrong_labels[1:])) if w != (right_label if v else wrong_labels[0])], expl)


# ---------------------------------------------------------------- module 1
@gen(S, STR, "Strings and languages", n=70, diff="easy")
def s_str(r):
    kind = r.choice(["count", "upto", "subs", "pref", "cat", "star"])
    k, n = r.randint(2, 4), r.randint(2, 7)
    if kind == "count":
        return nat(r, "How many strings of length exactly %d exist over an alphabet of %d symbols?" % (n, k), k ** n, "k^n = %d." % k ** n)
    if kind == "upto":
        return nat(r, "How many strings of length at most %d exist over an alphabet of %d symbols (including the empty string)?" % (n, k), sum(k ** i for i in range(n + 1)), "Sum of k^i for i = 0..%d." % n)
    if kind == "subs":
        w = "".join(r.choice("ab") for _ in range(r.randint(3, 8)))
        return nat(r, "How many distinct substrings (including the empty string) does %s have?" % w, len({w[i:j] for i in range(len(w) + 1) for j in range(i, len(w) + 1)}), "List every substring and count the distinct ones.")
    if kind == "pref":
        return nat(r, "How many prefixes (including the empty string and the whole string) does a string of length %d have?" % n, n + 1, "One prefix per length 0..n.")
    if kind == "cat":
        l1 = r.sample(["a", "b", "ab", "ba", "aa", "bb", "abb"], r.randint(2, 3))
        l2 = r.sample(["a", "b", "ab", "ba", "aa", "bb", "abb"], r.randint(2, 3))
        return nat(r, "L1 = {%s} and L2 = {%s}. How many distinct strings does the concatenation L1 L2 contain?" % (", ".join(l1), ", ".join(l2)), len({u + v for u in l1 for v in l2}), "Form every product and remove repeats.")
    m = r.randint(2, 6)
    return nat(r, "L = {a, b}. How many strings of length at most %d are in L*?" % m, 2 ** (m + 1) - 1, "L* is every string over {a, b}.")


@gen(S, DFAD, "DFA design", n=80, diff="medium")
def s_dfa(r):
    kind = r.choice(["trans", "prod", "ends", "div", "cmp", "dead"])
    if kind == "trans":
        k, n = r.randint(2, 5), r.randint(2, 12)
        return nat(r, "A complete DFA over an alphabet of %d symbols has %d states. How many transitions does it have?" % (k, n), k * n, "|Σ| x |Q|.")
    if kind == "prod":
        m, n = r.randint(2, 9), r.randint(2, 9)
        return nat(r, "DFAs with %d and %d states are combined by the product construction for union or intersection. How many states does the product have?" % (m, n), m * n, "Pairs of states.")
    if kind == "ends":
        p = rbits(r, r.randint(2, 6))
        return nat(r, "Minimal DFA states for binary strings ending with %s?" % p, kmp_dfa(p, "ends").minimize(), "Track the longest suffix matching a prefix.")
    if kind == "div":
        k = r.randint(2, 15)
        return nat(r, "A binary number is read MSB first. After reading the bits of 1101 (value 13) the DFA for 'divisible by %d' is in the state for remainder what?" % k, 13 % k, "Value mod k.")
    if kind == "cmp":
        x = r.choice([("Swapping accepting and non-accepting states of a complete DFA", "the complement"), ("Running two DFAs in parallel and accepting when both accept", "the intersection"),
                      ("Running two DFAs in parallel and accepting when either accepts", "the union")])
        return mcq(r, "%s gives a DFA for" % x[0], x[1], [y for y in ["the complement", "the intersection", "the union", "the reversal"] if y != x[1]], "Standard constructions.")
    k = r.randint(3, 8)
    return nat(r, "A DFA for 'strings over {a, b} that contain exactly %d a's' needs how many states including the dead state?" % k, k + 2, "Counts 0..%d plus a trap." % k)


@gen(S, NFA, "NFA basics", n=60, diff="easy")
def s_nfa(r):
    kind = r.choice(["union", "concat", "star", "close", "dfa", "pos"])
    a, b = r.randint(2, 9), r.randint(2, 9)
    if kind == "union":
        return nat(r, "NFAs with %d and %d states are joined by the union construction with one new start state. How many states result?" % (a, b), a + b + 1, "Sum plus a new start.")
    if kind == "concat":
        return nat(r, "NFAs with %d and %d states are concatenated using ε-edges between them. How many states result?" % (a, b), a + b, "No new states are needed.")
    if kind == "star":
        return nat(r, "The Kleene-star construction adds a new start state to an NFA with %d states, with ε-moves back from the accepting state. How many states result?" % a, a + 1, "One new start state.")
    if kind == "close":
        n = r.randint(2, 6)
        return nat(r, "ε-moves form a chain q0 → q1 → ... → q%d. How many states are in the ε-closure of q0?" % n, n + 1, "Every state on the chain.")
    if kind == "dfa":
        k = r.randint(2, 8)
        return nat(r, "The language 'the %dth symbol from the end is 1' has an NFA with %d states. What is the minimum number of states of a DFA for it?" % (k, k + 1), 2 ** k, "The DFA must remember the last k symbols.")
    k = r.randint(2, 6)
    return nat(r, "The number of final-state subsets: an NFA has %d states. How many different choices of accepting states are possible?" % k, 2 ** k, "Any subset of states.")


@gen(S, SUB, "Subset bounds", n=60, diff="medium")
def s_sub(r):
    kind = r.choice(["max", "acc", "chain", "trap", "dfa"])
    n = r.randint(2, 10)
    if kind == "max":
        return nat(r, "An NFA has %d states. What is the maximum number of states in the DFA built by the subset construction?" % n, 2 ** n, "Power set.")
    if kind == "acc":
        n, f = r.randint(3, 8), r.randint(1, 2)
        return nat(r, "An NFA has %d states of which %d is/are accepting. In the full power-set DFA, how many subsets accept?" % (n, 1), 2 ** (n - 1), "Subsets containing the accepting state.")
    if kind == "chain":
        n = r.randint(2, 9)
        d = {(i, "a"): {i + 1} for i in range(n)}
        return nat(r, "A unary NFA is the chain q0 → q1 → ... → q%d on the symbol a (no loops). How many reachable subsets does the subset construction produce, including ∅?" % n, len(subset_states(d, 0, "a")), "{q0}, {q1}, ..., {q%d} and then ∅." % n)
    if kind == "trap":
        return mcq(r, "In the subset construction, the empty subset (when reachable) acts as the", "dead (trap) state", ["start state", "accepting state", "new alphabet symbol"], "No NFA path survives.")
    n = r.randint(2, 7)
    return nat(r, "A DFA with %d states is read as an NFA with no changes. How many states does the subset construction give at most among reachable subsets?" % n, n, "A deterministic NFA yields singletons only.")


@gen(S, MIN, "Myhill-Nerode classes", n=70, diff="medium")
def s_mn(r):
    kind = r.choice(["mod", "suffix", "red", "regular", "compl"])
    if kind == "mod":
        m = r.randint(2, 15)
        return nat(r, "How many Myhill-Nerode classes does 'length divisible by %d' over {a} have?" % m, m, "One per residue.")
    if kind == "suffix":
        p = rbits(r, r.randint(2, 6))
        return nat(r, "How many Myhill-Nerode classes does 'ends with %s' over {0,1} have?" % p, kmp_dfa(p, "ends").minimize(), "Pattern length plus one when the pattern does not self-overlap.")
    if kind == "red":
        n, m = r.randint(6, 14), r.randint(2, 5)
        return nat(r, "A DFA with %d states minimises to %d states. How many states were redundant?" % (n, m), n - m, "Difference.")
    if kind == "regular":
        return yn(r, "A language has infinitely many Myhill-Nerode classes. Is it regular?", False, "Regular iff finitely many classes.")
    n = r.randint(2, 20)
    return nat(r, "The minimal complete DFA for L has %d states. How many states does the minimal DFA for its complement have?" % n, n, "Swap acceptance.")


# ---------------------------------------------------------------- module 2
IDENT = [("(a + b)* and (a*b*)*", 1), ("a*b* and (a + b)*", 0), ("(ab)*a and a(ba)*", 1), ("(a + b)* and a* + b*", 0), ("(a*)* and a*", 1), ("a + a and a", 1), ("ε + aa* and a*", 1), ("(a*b)*a* and (a + b)*", 0), ("a(b + c) and ab + ac", 1), ("(a + b)c and ac + bc", 1), ("ab* and (ab)*", 0), ("(a + ε)* and a*", 1)]


@gen(S, RE, "RE identities", n=60, diff="easy")
def s_ident(r):
    x, ok = r.choice(IDENT)
    return yn(r, "Are the regular expressions %s equivalent (+ is union)?" % x, ok, "Compare the languages or use the standard identities.")


@gen(S, REFA, "RE and FA conversion", n=70, diff="medium")
def s_refa(r):
    kind = r.choice(["thom", "min", "arden", "eq", "states"])
    if kind == "thom":
        s, o = r.randint(2, 9), r.randint(1, 5)
        return nat(r, "A regular expression has %d symbols and %d union or star operators. Using 2 states per symbol and 2 per operator, how many states does the Thompson NFA have at most?" % (s, o), 2 * s + 2 * o, "2 per symbol and 2 per operator.")
    if kind == "min":
        n = r.randint(3, 12)
        return nat(r, "A DFA with %d states accepts a non-empty language. What is the maximum possible length of the shortest accepted string?" % n, n - 1, "No state repeats on a shortest path.")
    if kind == "arden":
        return mcq(r, "By Arden's theorem, the solution of R = Q + RP (ε not in P) is", "R = QP*", ["R = P*Q", "R = Q* P", "R = (QP)*"], "Unique least solution.")
    if kind == "eq":
        return nat(r, "A DFA for a regular language has %d states. The state-elimination method adds a new start and a new final state; how many states are eliminated?" % (n := r.randint(2, 8)), n, "All original states.")
    k = r.randint(2, 6)
    return nat(r, "An NFA is built from a regular expression with %d symbols and no ε. The Glushkov (position) automaton has how many states?" % k, k + 1, "One per symbol plus the start.")


@gen(S, RGM, "Grammars and transducers", n=70, diff="easy")
def s_rgm(r):
    kind = r.choice(["rules", "moore", "mealy", "cls", "out"])
    n, k, f = r.randint(2, 7), r.randint(2, 4), r.randint(1, 3)
    if kind == "rules":
        return nat(r, "A DFA with %d states over %d symbols has %d accepting states. How many productions does the equivalent right-linear grammar have (one per transition plus one ε-rule per accepting state)?" % (n, k, f), n * k + f, "Transitions plus accepting states.")
    if kind == "moore":
        m = r.randint(3, 20)
        return nat(r, "A Moore machine reads an input of length %d. How many output symbols does it produce including the initial one?" % m, m + 1, "n + 1.")
    if kind == "mealy":
        m = r.randint(3, 20)
        return nat(r, "A Mealy machine reads an input of length %d. How many output symbols does it produce?" % m, m, "One per transition.")
    if kind == "out":
        w = "".join(r.choice("01") for _ in range(r.randint(4, 9)))
        return mcq(r, "A one-state Mealy machine outputs the complement of every bit it reads. For the input %s the output is" % w, "".join("1" if c == "0" else "0" for c in w), ["".join(c for c in w), w[::-1], "".join("1" if c == "0" else "0" for c in w[::-1])], "Flip each bit in place.")
    x = r.choice([("A → aB and A → a", "regular"), ("A → aAb and A → ε", "context-free but not regular"), ("A → Ba and A → a", "regular")])
    return mcq(r, "A grammar whose rules include only %s generates a language that is" % x[0], x[1], [y for y in ["regular", "context-free but not regular", "not recursive"] if y != x[1]], "Linear rules give regular languages; nested rules need a stack.")


@gen(S, RCL, "Regular closure", n=60, diff="easy")
def s_rcl(r):
    kind = r.choice(["size", "rev", "one", "msq", "union"])
    m, n = r.randint(2, 9), r.randint(2, 9)
    if kind == "size":
        return nat(r, "Complete DFAs with %d and %d states are intersected by the product construction. How many states does the product DFA have?" % (m, n), m * n, "Pairs.")
    if kind == "rev":
        k = r.randint(2, 6)
        return nat(r, "A DFA for L has %d states. In the worst case the minimal DFA for the reversal of L needs how many states?" % k, 2 ** k, "Exponential blow-up.")
    if kind == "union":
        return nat(r, "Two regular expressions of sizes %d and %d are combined as R1 + R2. What is the size of the new expression counting one extra symbol for the union operator?" % (m, n), m + n + 1, "Sizes plus the operator.")
    op = r.choice(list(CLOSURE["regular"]))
    if kind == "one":
        return yn(r, "Are the regular languages closed under %s?" % op.replace("_", " "), True, "All standard operations preserve regularity.")
    return msq(r, "Which of these operations preserve regularity? (select all)", r.sample(["union", "intersection", "complement", "reversal"], 2), r.sample(["infinite union", "taking arbitrary subsets", "taking arbitrary supersets"], 2), "Closure holds for finite combinations only.")


@gen(S, RPL, "Pumping lemma and decisions", n=70, diff="medium")
def s_rpl(r):
    kind = r.choice(["anbn", "sq", "short", "fin", "eq", "cls"])
    p = r.randint(3, 9)
    if kind == "anbn":
        k = r.randint(1, p)
        return nat(r, "For {a^n b^n} with pumping length p = %d, s = a^%d b^%d is split with |y| = %d inside the a-block. How many a's does xy^2z contain?" % (p, p, p, k), p + k, "The a-count increases by |y|.")
    if kind == "sq":
        lo = p * p + 1
        return nat(r, "For {a^(n^2)} with p = %d, s = a^%d. After pumping once more (|y| ≤ %d), the shortest possible length is" % (p, p * p, p), lo, "p^2 + 1 and the next square is far away.")
    if kind == "short":
        n = r.randint(3, 15)
        return nat(r, "A DFA with %d states accepts a non-empty language. At most how long is the shortest accepted string?" % n, n - 1, "No repeated state.")
    if kind == "fin":
        n = r.randint(3, 15)
        return nat(r, "A DFA with %d states accepts a finite language. What is the maximum length of an accepted string?" % n, n - 1, "No cycle on an accepting path.")
    if kind == "eq":
        m, n = r.randint(3, 9), r.randint(3, 9)
        return nat(r, "Equivalence of two DFAs with %d and %d states is tested through a product automaton. How many states does it have?" % (m, n), m * n, "Pairs.")
    x = r.choice([("{a^n b^n}", "not regular"), ("{w w^R}", "not regular"), ("{a^p : p is prime}", "not regular"), ("{a^n : n is even}", "regular"), ("a*b*", "regular"), ("{a^(2^n)}", "not regular"), ("{w : w has equal 0s and 1s}", "not regular")])
    return mcq(r, "Is the language %s regular?" % x[0], x[1], ["regular" if x[1] == "not regular" else "not regular", "finite", "cannot be decided"], "Pumping lemma or construct an automaton.")


# ---------------------------------------------------------------- module 3
@gen(S, CFG, "Derivations", n=70, diff="easy")
def s_der(r):
    kind = r.choice(["steps", "anbn", "pal", "cnf", "pal2"])
    n = r.randint(2, 9)
    if kind == "steps":
        return nat(r, "In S → aSb + ε, how many derivation steps derive a^%d b^%d?" % (n, n), n + 1, "n uses of the first rule and one ε-rule.")
    if kind == "anbn":
        return nat(r, "How many strings of length at most %d does S → aSb + ε generate?" % (2 * n), n + 1, "n = 0..%d." % n)
    if kind == "pal":
        m = r.randint(1, 6)
        return nat(r, "S → aSa + bSb + a + b + ε. How many strings of length at most %d are generated?" % m, len(language({"S": ["aSa", "bSb", "a", "b", ""]}, m)), "Palindromes of each length.")
    if kind == "cnf":
        return nat(r, "A CNF grammar derives a string of length %d. How many steps does the derivation take?" % (n + 2), 2 * (n + 2) - 1, "2n - 1.")
    return nat(r, "Grammar S → aSbb + ε generates a^n b^2n. How many strings of length at most %d does it generate?" % (3 * n), n + 1, "n = 0..%d." % n)


@gen(S, AMB, "Parse tree facts", n=60, diff="medium")
def s_amb(r):
    kind = r.choice(["cat", "nodes", "unamb", "cls", "ops"])
    k = r.randint(2, 9)
    if kind == "cat":
        return nat(r, "E → E + E + E * E + id is ambiguous. How many parse trees does an expression with %d operators have?" % k, math.comb(2 * k, k) // (k + 1), "Catalan number.")
    if kind == "nodes":
        return nat(r, "In S → aSb + ε the parse tree of a^%d b^%d has how many S nodes?" % (k, k), k + 1, "One per rule application.")
    if kind == "unamb":
        return nat(r, "In the layered grammar E → E + T + T, T → T * F + F, F → id, how many parse trees does id + id * id + id have?", 1, "The layering fixes precedence and associativity.")
    if kind == "ops":
        n = r.randint(2, 6)
        return nat(r, "An expression has %d operands and all operators are binary. How many operators does it have?" % (n + 1), n, "Operands minus one.")
    x = r.choice([("Deciding whether a CFG is ambiguous", "undecidable"), ("Membership of a string in an unambiguous CFG", "decidable"), ("Equivalence of two unambiguous CFGs in general", "undecidable"), ("Deciding whether a string has a parse tree in a CFG", "decidable")])
    return mcq(r, "%s is" % x[0], x[1], [y for y in ["undecidable", "decidable", "NP-complete"] if y != x[1]], "Known results on ambiguity.")


@gen(S, NF, "Normal forms", n=70, diff="medium")
def s_nf(r):
    kind = r.choice(["cnf", "gnf", "newv", "eps", "unit", "order"])
    n = r.randint(3, 25)
    if kind == "cnf":
        return nat(r, "A grammar in Chomsky normal form derives a string of length %d. How many derivation steps?" % n, 2 * n - 1, "2n - 1.")
    if kind == "gnf":
        return nat(r, "A grammar in Greibach normal form derives a string of length %d. How many derivation steps?" % n, n, "One terminal per step.")
    if kind == "newv":
        k = r.randint(3, 9)
        return nat(r, "A rule A → B1 B2 ... B%d (all variables) is converted to CNF by splitting into binary rules. How many new variables are introduced?" % k, k - 2, "k - 2.")
    if kind == "eps":
        k = r.randint(2, 5)
        return nat(r, "A rule has %d nullable variables on its right side. Eliminating ε-rules replaces it by how many rules (all subsets, excluding the all-deleted choice)?" % k, 2 ** k - 1, "2^k - 1.")
    if kind == "unit":
        return mcq(r, "In simplifying a grammar the correct order of steps is", "ε-productions, then unit productions, then useless symbols", ["unit productions, then ε-productions, then useless symbols", "useless symbols, then ε-productions, then unit productions", "any order"], "Each step can create work for the next.")
    return mcq(r, "Which normal form allows only rules A → BC and A → a?", "Chomsky normal form", ["Greibach normal form", "Backus-Naur form", "Kuroda normal form"], "Binary rules plus terminals.")


GT = [("S → aS + bA, A → b", "regular (type 3)"), ("S → aSb + ab", "context-free (type 2)"), ("S → aSBC + aBC, CB → BC, aB → ab", "context-sensitive (type 1)"), ("AB → C", "unrestricted (type 0)"),
      ("S → Aa, A → Sb + b", "regular (type 3)"), ("S → SS + (S) + ε", "context-free (type 2)"), ("aA → bAa", "context-sensitive (type 1)"), ("S → ε, S → aS", "regular (type 3)")]
CHL = [("a^n b^n", "context-free"), ("a^n b^n c^n", "context-sensitive"), ("(a + b)*", "regular"), ("the halting language", "recursively enumerable"), ("w w", "context-sensitive"), ("w w^R", "context-free"), ("a^n for n even", "regular"), ("a^p for p prime", "context-sensitive")]
LEVELS = ["regular", "context-free", "context-sensitive", "recursively enumerable"]


@gen(S, CHH, "Grammar types", n=60, diff="easy")
def s_gt(r):
    kind = r.choice(["gram", "lang", "machine", "chain"])
    if kind == "gram":
        g, t = r.choice(GT)
        return mcq(r, "The most restrictive Chomsky type of the grammar with rules %s is" % g, t, [y for _, y in GT if y != t][:3] if len({y for _, y in GT if y != t}) >= 3 else ["regular (type 3)", "context-free (type 2)", "unrestricted (type 0)"], "Look at the shape of the left and right sides.")
    if kind == "lang":
        l, c = r.choice(CHL)
        return mcq(r, "The smallest class in the Chomsky hierarchy that contains %s is" % l, c, [y for y in LEVELS if y != c], "Check regular first, then context-free, then context-sensitive.")
    if kind == "machine":
        m, c = r.choice([("finite automaton", "regular"), ("pushdown automaton", "context-free"), ("linear bounded automaton", "context-sensitive"), ("Turing machine", "recursively enumerable")])
        return mcq(r, "A %s accepts exactly the %s languages? The class accepted is" % (m, c), c, [y for y in LEVELS if y != c], "One machine per level.")
    return nat(r, "How many strict inclusions are in the chain regular ⊂ context-free ⊂ context-sensitive ⊂ recursive ⊂ recursively enumerable?", 4, "Five classes give four steps.")


@gen(S, DES, "Grammar design counts", n=70, diff="medium")
def s_des(r):
    kind = r.choice(["dyck", "pal", "eqab", "anbm", "aibj"])
    n = r.randint(1, 6)
    if kind == "dyck":
        return nat(r, "How many balanced parenthesis strings with %d pairs exist?" % n, math.comb(2 * n, n) // (n + 1), "Catalan number.")
    if kind == "pal":
        m, k = r.randint(2, 9), r.randint(2, 3)
        return nat(r, "How many palindromes of length %d exist over an alphabet of %d symbols?" % (m, k), k ** math.ceil(m / 2), "The first half decides the rest.")
    if kind == "eqab":
        return nat(r, "How many strings of length %d over {a, b} have equally many a's and b's?" % (2 * n), math.comb(2 * n, n), "Choose positions of the a's.")
    if kind == "anbm":
        m = r.randint(2, 9)
        return nat(r, "How many strings a^i b^j with i + j = %d and i ≠ j exist?" % m, m + 1 - (1 if m % 2 == 0 else 0), "All splits except the equal one.")
    m = r.randint(2, 9)
    return nat(r, "How many strings of the form a^i b^j c^k (i, j, k ≥ 0) have length exactly %d?" % m, math.comb(m + 2, 2), "Compositions of m into 3 parts.")


# ---------------------------------------------------------------- module 4
@gen(S, PDA, "PDA simulation", n=70, diff="easy")
def s_pda(r):
    kind = r.choice(["height", "trans", "mode", "cap", "push"])
    n = r.randint(2, 15)
    if kind == "height":
        return nat(r, "A PDA for a^n b^n pushes one symbol per a above Z0. After reading a^%d, how many symbols are on the stack?" % n, n + 1, "n pushes plus Z0.")
    if kind == "trans":
        p, t = r.randint(2, 9), r.randint(2, 4)
        return nat(r, "A grammar has %d productions and %d terminals. How many transitions does the one-state PDA built from it have?" % (p, t), p + t, "One expand move per production, one match per terminal.")
    if kind == "mode":
        return mcq(r, "For nondeterministic PDAs, acceptance by final state and acceptance by empty stack", "define the same class of languages", ["define different classes", "are both regular", "need two stacks"], "They are interconvertible.")
    if kind == "cap":
        x = r.choice([("a^n b^n", True), ("w w^R", True), ("a^n b^n c^n", False), ("w w", False), ("balanced parentheses", True), ("a^n b^m c^n", True)])
        return yn(r, "Can a single-stack PDA accept %s?" % x[0], x[1], "One stack compares one nested pair of counts.")
    return nat(r, "A PDA accepts a^n b^2n by pushing two symbols per a. After a^%d, how many symbols are on the stack above Z0?" % n, 2 * n, "Two per a.")


@gen(S, DPDA, "DPDA vs NPDA", n=60, diff="medium")
def s_dpda(r):
    kind = r.choice(["cls", "clo", "pal", "lr"])
    if kind == "cls":
        x = r.choice([("a^n b^n", "DPDA"), ("w c w^R", "DPDA"), ("w w^R", "NPDA but not DPDA"), ("balanced parentheses", "DPDA"), ("{a^i b^j c^k : i = j or j = k}", "NPDA but not DPDA")])
        return mcq(r, "The language %s is accepted by a" % x[0], x[1], [y for y in ["DPDA", "NPDA but not DPDA", "no PDA"] if y != x[1]], "A DPDA cannot guess the middle.")
    if kind == "clo":
        op = r.choice([("complement", True), ("union", False), ("intersection", False), ("intersection with a regular language", True)])
        return yn(r, "Are deterministic context-free languages closed under %s?" % op[0], op[1], "DCFLs are closed under complement and regular intersection only (among these).")
    if kind == "pal":
        k = r.randint(2, 6)
        return nat(r, "How many strings of the form w c w^R exist with |w| = %d over {a, b}?" % k, 2 ** k, "w is free.")
    return mcq(r, "LR(1) grammars generate exactly the", "deterministic context-free languages", ["context-free languages", "regular languages", "context-sensitive languages"], "LR(1) = DCFL.")


@gen(S, PCG, "PDA-CFG conversion", n=60, diff="medium")
def s_pcg(r):
    kind = r.choice(["vars", "withS", "tr", "push"])
    q, g = r.randint(2, 6), r.randint(2, 4)
    if kind == "vars":
        return nat(r, "A PDA has %d states and %d stack symbols. How many variables [pXq] does the grammar construction create (excluding S)?" % (q, g), q * q * g, "|Q|^2 |Γ|.")
    if kind == "withS":
        return nat(r, "A PDA has %d states and %d stack symbols. Counting S, how many variables does the grammar have?" % (q, g), q * q * g + 1, "|Q|^2 |Γ| + 1.")
    if kind == "tr":
        p, t = r.randint(2, 9), r.randint(2, 5)
        return nat(r, "A CFG has %d productions over %d terminals. The one-state PDA for it has how many transitions?" % (p, t), p + t, "Expand and match moves.")
    k = r.randint(1, 3)
    return nat(r, "A PDA with %d states has a move that replaces the top symbol by %d symbols. For fixed p, X, r and final state s_k, how many productions [p X s_k] → a [r Y1 s1] ... are generated (one per choice of the %d intermediate states)?" % (q, k, k - 1), q ** (k - 1), "One per choice of intermediate states.")


@gen(S, CCL, "CFL closure", n=60, diff="medium")
def s_ccl(r):
    kind = r.choice(["one", "size", "int", "reg", "union"])
    if kind == "one":
        op = r.choice(["union", "concatenation", "Kleene star", "reversal", "intersection", "complement", "difference", "homomorphism"])
        return yn(r, "Are context-free languages closed under %s?" % op, op in ("union", "concatenation", "Kleene star", "reversal", "homomorphism"), "Standard closure table.")
    if kind == "size":
        a, b = r.randint(2, 8), r.randint(2, 8)
        return nat(r, "A PDA with %d states is intersected with a DFA with %d states by the product construction. How many states does the resulting PDA have?" % (a, b), a * b, "Pairs.")
    if kind == "int":
        n = r.randint(2, 6)
        return nat(r, "L1 = {a^n b^n c^m} and L2 = {a^m b^n c^n}. How many strings of length at most %d are in L1 ∩ L2?" % (3 * n), n + 1, "They are a^k b^k c^k with 3k ≤ %d." % (3 * n))
    if kind == "reg":
        return yn(r, "Is the intersection of a context-free language and a regular language always context-free?", True, "Product of a PDA and a DFA.")
    a, b = r.randint(2, 9), r.randint(2, 9)
    return nat(r, "Grammars with %d and %d productions (disjoint variables) are combined for the union with S → S1 + S2. How many productions does the union grammar have?" % (a, b), a + b + 2, "Both sets plus two start rules.")


@gen(S, CPL, "Pumping lemma and decisions (CFL)", n=70, diff="medium")
def s_cpl(r):
    kind = r.choice(["cls", "cyk", "dec", "cyk2", "window"])
    if kind == "cls":
        x = r.choice([("a^n b^n c^n", False), ("w w", False), ("a^n b^n", True), ("a^(n^2)", False), ("a^i b^j c^k with i = j or j = k", True), ("w w^R", True), ("a^n b^m c^n d^m", False), ("a^p for p prime", False)])
        return yn(r, "Is %s context-free?" % x[0], x[1], "Pumping lemma for context-free languages or construct a PDA.")
    if kind == "cyk":
        n, g = r.randint(3, 20), r.randint(5, 60)
        return nat(r, "The CYK bound n^3 x |G| is used for a string of length %d and a CNF grammar of %d rules. How many basic steps does it give?" % (n, g), n ** 3 * g, "n^3 x |G|.")
    if kind == "dec":
        x = r.choice([("membership of a string", "decidable"), ("emptiness", "decidable"), ("finiteness", "decidable"), ("equivalence of two CFGs", "undecidable"), ("universality", "undecidable"), ("ambiguity", "undecidable")])
        return mcq(r, "For context-free grammars, %s is" % x[0], x[1], ["decidable" if x[1] == "undecidable" else "undecidable", "NP-hard only", "regular"], "Known decision properties.")
    if kind == "cyk2":
        return mcq(r, "Membership of a string of length n in a CFG can be decided in time", "O(n^3) with CYK", ["O(n)", "exponential only", "it is undecidable"], "CYK on CNF.")
    p = r.randint(3, 9)
    return nat(r, "In the pumping lemma for CFLs with pumping length %d, the window vwx has length at most" % p, p, "|vwx| ≤ p.")


# ---------------------------------------------------------------- module 5
@gen(S, TMB, "TM basics", n=70, diff="easy")
def s_tmb(r):
    kind = r.choice(["scan", "reject", "loop", "out", "cells"])
    n = r.randint(1, 12)
    ALLZ = {("q0", "0"): ("q0", "0", "R"), ("q0", "_"): ("qa", "_", "S")}
    if kind == "scan":
        return nat(r, "A TM moves right over 0s and accepts at the first blank. How many steps does it take on 0^%d?" % n, n + 1, "n moves plus one at the blank.")
    if kind == "reject":
        k = r.randint(1, 6)
        return nat(r, "The same machine has no move on 1. On the input 0^%d1 it halts after how many steps, counting only executed moves?" % k, k, "It stops at the 1 with no transition.")
    if kind == "loop":
        w = "".join(r.choice("01") for _ in range(r.randint(2, 6)))
        halts = "1" not in w
        return yn(r, "A TM moves right on 0, stays in place on 1 and accepts at a blank. Does it halt on %s?" % w, halts, "It loops once it reads a 1 (it never moves on).")
    if kind == "out":
        w = "".join(r.choice("01") for _ in range(r.randint(2, 8)))
        return nat(r, "A TM changes every 0 to 1 and every 1 to 0 moving right and halts at the first blank. How many steps does it take on %s?" % w, len(w) + 1, "One per cell plus the blank.")
    return mcq(r, "A Turing machine that decides a language", "halts on every input", ["may loop on some input", "has a stack", "is nondeterministic"], "Deciders always halt.")


@gen(S, TMD, "TM design", n=80, diff="medium")
def s_tmd(r):
    kind = r.choice(["anbn", "inc", "add", "cost"])
    if kind == "anbn":
        k = r.randint(1, 5)
        w = "a" * k + "b" * r.choice([k, k, k + 1, max(k - 1, 0)])
        return yn(r, "Does the marking machine for a^n b^n accept %s?" % (w or "ε"), tm_run(ANBN, w)[0] == "qa", "Mark one a and one b per round.")
    if kind == "inc":
        v = r.randint(1, 200)
        w = format(v, "b")
        return mcq(r, "The binary increment machine is run on %s. The tape on halting is" % w, format(v + 1, "b"), [format(v - 1, "b") if v > 1 else "0", format(v + 2, "b"), w + "0"], "Trailing 1s become 0s and the first 0 becomes 1.")
    if kind == "add":
        m, n = r.randint(1, 8), r.randint(1, 8)
        return nat(r, "The unary adder is run on %s+%s. How many 1s remain on the tape?" % ("1" * m, "1" * n), m + n, "m + n.")
    k = r.randint(1, 5)
    return nat(r, "The marking machine for a^n b^n runs on a^%d b^%d. How many steps does it take?" % (k, k), tm_run(ANBN, "a" * k + "b" * k)[1], "Simulate the sweeps.")


@gen(S, TMV, "TM variants", n=60, diff="medium")
def s_tmv(r):
    kind = r.choice(["multi", "ntm", "count", "eq", "uni"])
    if kind == "multi":
        t = r.choice([10, 20, 50, 100, 200, 500])
        return nat(r, "A multi-tape TM runs in %d steps. Using the t^2 bound, a single-tape simulation takes at most how many steps?" % t, t * t, "Quadratic slowdown.")
    if kind == "ntm":
        b, d = r.randint(2, 4), r.randint(2, 8)
        return nat(r, "An NTM has at most %d choices per step and runs %d steps on every path. At most how many leaves does its computation tree have?" % (b, d), b ** d, "b^d.")
    if kind == "count":
        n, m = r.randint(1, 3), 2
        return nat(r, "Deterministic TMs have %d state(s), %d tape symbols, and each table entry chooses one of %d next states (including halt), one of %d symbols and a direction L or R. How many such machines exist?" % (n, m, n + 1, m), ((n + 1) * m * 2) ** (n * m), "(choices per entry)^(entries).")
    if kind == "eq":
        x = r.choice([("a multi-tape TM", True), ("a nondeterministic TM", True), ("a TM with a one-way infinite tape", True), ("a two-stack PDA", True), ("a one-stack PDA", False), ("a linear bounded automaton", False)])
        return yn(r, "Does %s accept exactly the recursively enumerable languages?" % x[0], x[1], "Equivalent models versus restricted ones.")
    return mcq(r, "A universal Turing machine", "simulates any TM given its description and an input", ["decides the halting problem", "has no tape", "is always deterministic finite"], "The stored-program computer.")


@gen(S, REC, "Recursive and RE", n=70, diff="medium")
def s_rec(r):
    kind = r.choice(["cls", "comp", "par", "count", "dov"])
    if kind == "cls":
        x = r.choice([("the halting problem", "RE but not recursive"), ("the complement of the halting problem", "not RE"), ("A_TM", "RE but not recursive"), ("any context-free language", "recursive"), ("a^n b^n c^n", "recursive"), ("emptiness of L(M) for a TM M", "not RE"), ("non-emptiness of L(M)", "RE but not recursive")])
        return mcq(r, "The language %s is" % x[0], x[1], [y for y in ["recursive", "RE but not recursive", "not RE"] if y != x[1]], "Position in the RE hierarchy.")
    if kind == "comp":
        return yn(r, "L is RE but not recursive. Is the complement of L recursively enumerable?", False, "Otherwise L would be recursive.")
    if kind == "par":
        t = r.randint(10, 100)
        return nat(r, "Recognisers for L and its complement are run in alternation, one step each. If the recogniser for L accepts after %d steps of its own, how many total steps were used?" % t, 2 * t, "Alternate: t steps for each.")
    if kind == "count":
        n = r.randint(2, 12)
        return nat(r, "Dovetailing runs inputs 1..k for k steps in round k. How many steps are used in total over rounds 1 to %d (k x k per round)?" % n, sum(k * k for k in range(1, n + 1)), "Sum of squares.")
    return mcq(r, "A language is recursive if and only if", "both it and its complement are recursively enumerable", ["it is recursively enumerable", "its complement is regular", "it is context-free"], "Run both recognisers in parallel.")


@gen(S, LBA, "LBA and CSL", n=70, diff="medium")
def s_lba(r):
    kind = r.choice(["conf", "bound", "cls", "csl", "len"])
    q, g, n = r.randint(2, 6), r.randint(2, 4), r.randint(2, 6)
    if kind == "conf":
        return nat(r, "An LBA has %d states, %d tape symbols and runs on an input of length %d. At most how many distinct configurations exist?" % (q, g, n), q * n * g ** n, "q x n x g^n.")
    if kind == "bound":
        return nat(r, "An LBA has %d states and %d tape symbols and works on %d cells. A computation longer than how many steps must have repeated a configuration?" % (q, g, n), q * n * g ** n, "More steps than configurations forces a repeat.")
    if kind == "cls":
        x = r.choice([("a^n b^n c^n", True), ("w w", True), ("a^p for p prime", True), ("the halting language", False), ("a^(2^n)", True), ("the complement of the halting problem", False)])
        return yn(r, "Is %s context-sensitive?" % x[0], x[1], "An LBA decides it, or it is undecidable and so outside the class.")
    if kind == "csl":
        return mcq(r, "Context-sensitive languages are closed under complement by the theorem of", "Immerman and Szelepcsenyi", ["Rice", "Myhill and Nerode", "Cantor"], "NSPACE(n) is closed under complement.")
    return nat(r, "How many strings of length at most %d belong to a^n b^n c^n?" % (3 * n), n + 1, "n = 0..%d." % n)


# ---------------------------------------------------------------- module 6
@gen(S, DEC, "Decidable problems", n=70, diff="medium")
def s_dec(r):
    kind = r.choice(["prod", "cls", "emp", "marks"])
    if kind == "prod":
        a, b = r.randint(3, 12), r.randint(3, 12)
        return nat(r, "Equivalence of DFAs with %d and %d states is tested through a product automaton. How many states does it have?" % (a, b), a * b, "Pairs.")
    if kind == "cls":
        x = r.choice([("emptiness of a DFA", 1), ("equivalence of two DFAs", 1), ("membership in a CFG", 1), ("emptiness of a CFG", 1), ("equivalence of two CFGs", 0), ("universality of a CFG", 0), ("membership in an LBA", 1), ("emptiness of a TM language", 0), ("equivalence of two TMs", 0)])
        return mcq(r, "The problem %s is" % x[0], "decidable" if x[1] else "undecidable", ["undecidable" if x[1] else "decidable", "NP-complete", "regular"], "Known results.")
    if kind == "emp":
        n = r.randint(3, 9)
        return nat(r, "A grammar is cleaned by marking productive variables in rounds. A chain S → A1, A1 → A2, ..., A%d → a needs how many rounds of marking until S is marked?" % (n - 1), n, "One round per link in the chain.")
    n = r.randint(3, 10)
    return nat(r, "A DFA accepts a non-empty language and has %d states. The emptiness test (reachability search) visits at most how many states?" % n, n, "Each state at most once.")


@gen(S, HLT, "Halting problem", n=60, diff="medium")
def s_hlt(r):
    kind = r.choice(["diag", "cls", "count", "semi"])
    if kind == "diag":
        n = r.randint(4, 7)
        rows = ["".join(r.choice("01") for _ in range(n)) for _ in range(n)]
        d = "".join("1" if rows[i][i] == "0" else "0" for i in range(n))
        return mcq(r, "A table of %d languages has rows %s. The diagonal construction gives the characteristic string" % (n, ", ".join(rows)), d, ["".join(rows[i][i] for i in range(n)), d[::-1], rows[0]], "Flip the diagonal bits.")
    if kind == "cls":
        x = r.choice([("The halting problem", "undecidable but semi-decidable"), ("Halting of a DFA on an input", "decidable"), ("The complement of the halting problem", "not even semi-decidable"), ("Acceptance of a string by a TM", "undecidable but semi-decidable")])
        return mcq(r, "%s is" % x[0], x[1], [y for y in ["decidable", "undecidable but semi-decidable", "not even semi-decidable"] if y != x[1]], "HALT is RE, not recursive.")
    if kind == "count":
        n = r.randint(2, 10)
        return nat(r, "How many binary strings of length at most %d exist (each could encode a machine)?" % n, 2 ** (n + 1) - 1, "Sum of 2^i.")
    return mcq(r, "The set of all languages over {0, 1} is", "uncountable", ["countable", "finite", "regular"], "It is the power set of a countable set.")


@gen(S, RIC, "Rice's theorem", n=70, diff="medium")
def s_ric(r):
    props = [("L(M) is empty", 1), ("L(M) is infinite", 1), ("L(M) contains the string 011", 1), ("L(M) is regular", 1), ("L(M) = Σ*", 1), ("M has at least 7 states", 0), ("M halts within 100 steps on the empty input", 0),
             ("M has a transition into its accept state", 0), ("L(M) has exactly 3 strings", 1), ("L(M) is context-free", 1), ("M's description has even length", 0)]
    kind = r.choice(["one", "count", "red", "dir"])
    if kind == "one":
        x, v = r.choice(props)
        return mcq(r, "For a Turing machine M, deciding whether '%s' is" % x, "undecidable (Rice's theorem)" if v else "decidable", ["decidable" if v else "undecidable (Rice's theorem)", "regular", "NP-complete"], "Rice covers non-trivial properties of L(M) only.")
    if kind == "count":
        sub = r.sample(props, 5)
        return nat(r, "How many of these properties of a TM are undecidable by Rice's theorem: %s?" % "; ".join(x for x, _ in sub), sum(v for _, v in sub), "Count the non-trivial properties of L(M).")
    if kind == "red":
        return mcq(r, "To prove a problem B undecidable you reduce", "a known undecidable problem to B", ["B to a known undecidable problem", "B to a DFA", "a DFA to B"], "A ≤m B with A undecidable.")
    n = r.randint(10, 500)
    return nat(r, "To decide whether M halts within %d steps on the empty input, a simulator runs M for how many steps at most?" % n, n, "Bounded simulation.")


@gen(S, PCP, "Post correspondence problem", n=70, diff="medium")
def s_pcp(r):
    kind = r.choice(["cls", "count", "sol", "dec"])
    if kind == "cls":
        x = r.choice([("PCP", "undecidable"), ("emptiness of the intersection of two CFLs", "undecidable"), ("ambiguity of a CFG", "undecidable"), ("equivalence of two CFGs", "undecidable"), ("emptiness of a CFG", "decidable"), ("membership in a CFG", "decidable")])
        return mcq(r, "%s is" % x[0], x[1], ["decidable" if x[1] == "undecidable" else "undecidable", "NP-complete", "regular"], "PCP reductions.")
    if kind == "count":
        d, n = r.randint(2, 5), r.randint(2, 7)
        return nat(r, "A PCP instance has %d dominoes. A brute-force search tries all sequences of length %d. How many are there?" % (d, n), d ** n, "d^n.")
    if kind == "sol":
        k = r.randint(1, 6)
        return nat(r, "For the dominoes (a, aa) and (aa, a), the shortest solution uses 2 dominoes. How many dominoes are in the solution that repeats that pair %d times?" % k, 2 * k, "Repeat the pair.")
    return mcq(r, "PCP restricted to a one-letter alphabet is", "decidable", ["undecidable", "NP-hard only", "not RE"], "Only the lengths matter.")


@gen(S, RCR, "RE and recursive closure", n=60, diff="medium")
def s_rcr(r):
    kind = r.choice(["one", "cls", "par", "msq"])
    if kind == "one":
        cls = r.choice(["recursive (decidable)", "recursively enumerable"])
        op = r.choice(list(CLOSURE[cls]))
        v = CLOSURE[cls][op]
        return yn(r, "Is the class of %s languages closed under %s?" % (cls, op.replace("_", " ")), v, "Standard closure table.")
    if kind == "cls":
        x = r.choice([("RE but not recursive", "not RE"), ("recursive", "recursive"), ("not RE", "RE but not recursive, or not RE")])
        return mcq(r, "If L is %s, its complement is" % x[0], x[1], [y for y in ["recursive", "not RE", "RE but not recursive", "regular"] if y != x[1]][:3], "L recursive iff both L and its complement are RE.")
    if kind == "par":
        a, b = r.randint(10, 100), r.randint(10, 100)
        return nat(r, "Recognisers for L1 and L2 are run in alternation for their union. L1's accepts after %d own steps and L2's after %d. How many total steps does the union machine need (it stops at the first acceptance)?" % (a, b), 2 * min(a, b), "Alternating steps double the shorter time.")
    return msq(r, "Which operations preserve the class of recursively enumerable languages? (select all)", r.sample(["union", "intersection", "concatenation", "Kleene star"], 2), r.sample(["complement", "difference"], 2), "Complement and difference are not closed.")
