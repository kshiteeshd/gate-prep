"""CD (6 modules x 5 chapters) - generators written for the new chapters."""
import itertools
import math
import random as _rnd
import re

from content.cd_util import (G, GRAMMARS, back_edges, chromatic, classify, count_reductions, dominators, ff, first_follow, gtxt, leaders,  # noqa: F401
                             live_in, ll1_parse, ll1_table, natural_loop, nts, reaching, remove_left_recursion, su_label, tokens, value_numbering)
from content.g_cd import rand_expr
from content.kit import *
from gate.syllabus import TOPICS

S = "CD"
T = TOPICS["CD"]
(CPH, TRB, LEX, FAS, SYM, GPL, TRF, FFS, LL1, RDP, SRP, OPP, LR0, CLR, HIE, SDD, ATO, TSC, TYP, SCP,
 IRP, TAC, BKP, RTE, PRM, BBL, LDO, DFL, LOP, CGR) = T

ALL3 = ["lexical analysis", "syntax analysis", "semantic analysis", "code generation"]


def facts(r, items, stem="", extra=()):
    """items: (question, right, [wrongs]) -> mcq; pads wrongs with `extra`."""
    q, right, wrongs = r.choice(items)
    return mcq(r, stem + q, right, list(wrongs) + [x for x in extra if x != right], "Standard result.")


def yn(r, text, ok, expl):
    return mcq(r, text, "Yes" if ok else "No", ["No" if ok else "Yes", "Only for ambiguous grammars", "Cannot be determined"], expl)


def gsemi(g):
    return gtxt(g).replace("\n", " ; ")


def rename(g, r):
    """Rename single-letter terminals to a random choice, so that each question text is distinct."""
    N = nts(g)
    ts = sorted({s for _, rhs in g for s in rhs if s not in N and len(s) == 1 and s.isalpha()})
    pool = list("abcdefghxyz")
    new = r.sample(pool, len(ts)) if len(ts) <= len(pool) else ts
    m = dict(zip(ts, new))
    return [(l, [m.get(s, s) for s in rhs]) for l, rhs in g]


MORE = {
    "h1": "S → A b | B c ; A → a ; B → a",
    "h2": "S → a S | ε",
    "h3": "S → S a | b",
    "h4": "S → ( S ) | a",
    "h5": "S → a A d | b B d | a B e | b A e ; A → c ; B → c",
    "h6": "S → a S b | ε",
    "h7": "S → S S | a",
    "h8": "S → i S | i S e S | a",
    "h9": "S → A ; A → a A | b",
    "h10": "S → x A y | x B z ; A → a ; B → a",
    "h11": "S → A B ; A → a ; B → b | ε",
    "h12": "E → E + T | T ; T → id",
    "h13": "S → A a | b A c | d c | b d a ; A → d",
    "h14": "S → a A | b ; A → S c | d",
}
POOL = {**GRAMMARS, **{k: G(v) for k, v in MORE.items()}}
GTXT = {"h5": MORE["h5"]}


def pgram(r, ren=True):
    k = r.choice(list(POOL))
    g = POOL[k]
    return (rename(g, r) if ren else g)


# =========================================================================================== module 1
PHASE_ERR = [("a variable is used without a declaration", "semantic analysis"), ("a string contains an illegal character such as @", "lexical analysis"), ("a closing bracket is missing", "syntax analysis"),
             ("an int is added to a string", "semantic analysis"), ("a function is called with too many arguments", "semantic analysis"), ("a statement lacks its terminating semicolon", "syntax analysis"),
             ("a malformed number such as 12.3.4 appears", "lexical analysis"), ("a break statement is outside any loop", "semantic analysis"), ("an else has no matching if", "syntax analysis"),
             ("a keyword is misspelt and read as an identifier then fails to parse", "syntax analysis"), ("a value is returned from a void function", "semantic analysis"), ("an identifier starts with a digit", "lexical analysis")]
PHASE_TASK = [("groups characters into tokens", "lexical analysis"), ("builds the parse tree", "syntax analysis"), ("inserts type conversions", "semantic analysis"), ("produces three-address code", "intermediate code generation"),
              ("replaces x * 2 by x + x", "code optimisation"), ("assigns registers to variables", "code generation"), ("removes comments and white space", "lexical analysis"), ("checks that operands have compatible types", "semantic analysis"),
              ("detects a missing parenthesis", "syntax analysis"), ("folds constant expressions", "code optimisation")]
PHASES = ["lexical analysis", "syntax analysis", "semantic analysis", "intermediate code generation", "code optimisation", "code generation"]


@gen(S, CPH, "Compiler phases", n=90, diff="easy")
def c_phases(r):
    kind = r.choice(["err", "task", "tok", "tac", "front"])
    if kind == "err":
        e, p = r.choice(PHASE_ERR)
        return mcq(r, "Which phase of a compiler reports the error when %s?" % e, p, [x for x in PHASES if x != p], "The phase that sees this level of structure.")
    if kind == "task":
        e, p = r.choice(PHASE_TASK)
        return mcq(r, "Which phase %s?" % e, p, [x for x in PHASES if x != p], "Each phase has its own job.")
    if kind == "tok":
        names = r.sample(["a", "b", "rate", "sum", "x", "y", "total", "n"], 3)
        n1, n2 = r.randint(2, 99), r.randint(2, 99)
        src = "%s = %s + %s * %d - %d" % (names[0], names[1], names[2], n1, n2)
        return nat(r, "How many tokens does the lexer produce for  %s ?" % src, len(tokens(src)), "Count identifiers, constants and operators.")
    if kind == "tac":
        k = r.randint(2, 8)
        return nat(r, "An assignment  x = a1 + a2 + ... + a%d  is translated to three-address code with one operator per instruction and the last addition writing straight into x. How many instructions are generated?" % (k + 1), k, "k additions for k + 1 operands.")
    n = r.randint(2, 5)
    return nat(r, "A compiler has six phases: lexical, syntax, semantic, intermediate code, optimisation, code generation. If the first %d phases form the front end, how many phases are left for the back end?" % n, 6 - n, "Total minus front end.")


@gen(S, TRB, "Translators", n=70, diff="easy")
def c_trans(r):
    kind = r.choice(["mn", "mplusn", "interp", "who", "bootstrap", "pass"])
    m, n = r.randint(2, 9), r.randint(2, 9)
    if kind == "mn":
        return nat(r, "%d source languages must run on %d machines. How many compilers are needed if none shares an intermediate language?" % (m, n), m * n, "One per pair.")
    if kind == "mplusn":
        return nat(r, "%d source languages must run on %d machines using a common intermediate language. How many components (front ends plus back ends) are needed?" % (m, n), m + n, "m front ends and n back ends.")
    if kind == "interp":
        a, b = r.randint(3, 20), r.randint(10, 500)
        return nat(r, "A loop body has %d statements and runs %d times. An interpreter translates each statement every time it is executed. How many translations does it perform?" % (a, b), a * b, "Statements times iterations.")
    if kind == "who":
        items = [("Joins object files into one executable", "linker", ["lexer", "parser", "assembler"]), ("Expands macros and include files", "preprocessor", ["linker", "loader", "assembler"]),
                 ("Places an executable in memory for running", "loader", ["linker", "preprocessor", "parser"]), ("Translates assembly language to machine code", "assembler", ["linker", "preprocessor", "interpreter"]),
                 ("Executes a program without producing a separate target program", "interpreter", ["assembler", "linker", "loader"]), ("Runs on one machine and generates code for another", "cross compiler", ["interpreter", "assembler", "loader"])]
        q, a, w = r.choice(items)
        return mcq(r, "%s: which tool?" % q, a, w, "Standard definitions.")
    if kind == "bootstrap":
        k = r.randint(2, 6)
        return nat(r, "A language is built in %d stages: each stage's compiler is written in the previous, smaller subset and compiled by the previous compiler. How many compilers must be written in total, counting the first one in machine language?" % k, k, "One compiler per stage.")
    p, k = r.randint(2, 5), r.randint(1, 4)
    return nat(r, "A compiler makes %d passes over the program, and each pass reads %d intermediate files and writes one. How many files are read in total?" % (p, k), p * k, "Passes times files per pass.")


@gen(S, LEX, "Token facts", n=80, diff="easy")
def c_tokfacts(r):
    kind = r.choice(["classify", "comments", "kinds", "lexemes"])
    names = ["alpha", "beta", "cnt", "sum", "k", "tmp", "idx", "len"]
    kw = ["int", "if", "while", "return", "for", "else"]
    if kind == "classify":
        a, b, c = r.sample(names, 2) + [r.choice(kw)]
        n = r.randint(2, 99)
        src = "%s %s = %s + %d;" % (c if c in ("int",) else "int", a, b, n)
        toks = tokens(src)
        ids = [t for t in toks if re.match(r"[A-Za-z_]\w*$", t) and t not in kw]
        return nat(r, "In the statement  %s  how many tokens are identifiers (not keywords)?" % src, len(ids), "Tokens: %s." % toks)
    if kind == "comments":
        k = r.randint(1, 5)
        n = r.randint(2, 20)
        src = "x = %d; /* comment %d */ y = x + %d;" % (n, k, k)
        body = re.sub(r"/\*.*?\*/", "", src)
        return nat(r, "How many tokens reach the parser for  %s  (comments are discarded)?" % src, len(tokens(body)), "A comment yields no token.")
    if kind == "kinds":
        items = [("a lexeme", "the actual character string matched"), ("a pattern", "a rule describing all lexemes of a token"), ("a token", "a name together with an attribute value")]
        q, a = r.choice(items)
        return mcq(r, "In lexical analysis, %s is" % q, a, [y for _, y in items if y != a] + ["the output of the code generator"], "Standard vocabulary.")
    w = r.choice(["if", "while", "iffy", "whilex", "int", "intx", "return", "returns"])
    isk = w in kw
    return mcq(r, "A lexer lists keyword rules before the identifier rule. The lexeme  %s  is returned as" % w, "keyword" if isk else "identifier", ["identifier" if isk else "keyword", "constant", "operator"], "A keyword matches only when the whole lexeme is the keyword.")


@gen(S, FAS, "Scanner automata", n=80, diff="medium")
def c_scan(r):
    kind = r.choice(["dfa", "thompson", "buffer", "pairs", "sent", "rules"])
    if kind == "dfa":
        from content.cd_util import kmp_dfa
        p = "".join(r.choice("01") for _ in range(r.randint(2, 6)))
        return nat(r, "How many states are in the minimal complete DFA over {0,1} for strings ending with %s?" % p, kmp_dfa(p, "ends").minimize(), "Track the longest suffix that is a prefix of the pattern.")
    if kind == "thompson":
        s, o = r.randint(2, 9), r.randint(1, 8)
        return nat(r, "A regular expression has %d symbols and %d operators. Using at most 2 states per symbol or operator, what is the maximum number of NFA states of Thompson's construction?" % (s, o), 2 * (s + o), "Two per item.")
    if kind == "buffer":
        n = r.choice([512, 1024, 2048, 4096, 8192])
        return nat(r, "A buffer pair has two halves of %d characters each plus one sentinel per half. How many characters can it store in all?" % n, 2 * (n + 1), "Two halves with a sentinel each.")
    if kind == "pairs":
        n = r.randint(2, 9)
        return nat(r, "A scanner reads a file of %d characters using block reads of 1 buffer half at a time with half size 4. How many half-buffer loads are needed (rounded up)?" % (n * 4 - r.randint(0, 3)), n, "ceil(size / 4).")
    if kind == "sent":
        return mcq(r, "A sentinel at the end of each buffer half reduces the tests per character from two to", "one", ["zero", "three", "four"], "End check and character test merge.")
    k = r.randint(4, 9)
    pos = sorted(r.sample(range(1, k + 1), r.randint(2, 3)))
    return nat(r, "A scanner lists %d token rules. A lexeme matches the rules at positions %s with the same length. At which position is the rule the lexer chooses?" % (k, ", ".join(map(str, pos))), pos[0], "Equal lengths: the earliest listed rule wins.")


@gen(S, SYM, "Symbol tables", n=80, diff="easy")
def c_sym(r):
    kind = r.choice(["offset", "total", "chain", "err", "recov", "hash"])
    if kind in ("offset", "total"):
        sizes = {"char": 1, "short": 2, "int": 4, "float": 4, "double": 8, "long": 8}
        ts = [r.choice(list(sizes)) for _ in range(r.randint(3, 5))]
        k = r.randrange(len(ts))
        txt = ", ".join("%s v%d" % (t, i + 1) for i, t in enumerate(ts))
        if kind == "offset":
            return nat(r, "Variables %s are laid out in order with no padding, starting at offset 0. What is the offset of v%d?" % (txt, k + 1), sum(sizes[t] for t in ts[:k]), "Sum of the sizes before it.")
        return nat(r, "Variables %s are laid out with no padding. How many bytes in total?" % txt, sum(sizes[t] for t in ts), "Sum of sizes.")
    if kind == "chain":
        keys = [r.randint(0, 5) for _ in range(r.randint(7, 11))]
        return nat(r, "Names with hash values %s are inserted in a chained hash table. How many entries are in the longest chain?" % ", ".join(map(str, keys)), max(keys.count(v) for v in set(keys)), "Most repeated hash value.")
    if kind == "hash":
        m = r.choice([5, 7, 8, 10, 11])
        keys = r.sample(range(10, 99), 5)
        return nat(r, "Keys %s are hashed with h(k) = k mod %d into a chained table. How many distinct buckets are used?" % (", ".join(map(str, keys)), m), len({k % m for k in keys}), "Count distinct remainders.")
    if kind == "err":
        e = [("an illegal character in the source", "lexical"), ("a missing closing brace", "syntax"), ("a call with the wrong number of arguments", "semantic"), ("an undeclared variable", "semantic"), ("a malformed number", "lexical"), ("an infinite loop by mistake", "logical")]
        q, a = r.choice(e)
        return mcq(r, "%s is what kind of error?" % q.capitalize(), a, [x for x in ["lexical", "syntax", "semantic", "logical"] if x != a], "Each phase finds its own errors.")
    m = [("skips tokens until a synchronising token", "panic mode"), ("replaces a local piece of input, such as inserting a semicolon", "phrase-level recovery"), ("adds rules that match common mistakes", "error productions"), ("finds the cheapest sequence of changes for the whole program", "global correction")]
    q, a = r.choice(m)
    return mcq(r, "Which recovery strategy %s?" % q, a, [x for _, x in m if x != a], "Standard definitions.")


# =========================================================================================== module 2
OPS = {"+": 1, "-": 1, "*": 2, "/": 2}


def eval_grouped(vals, ops, prec, right):
    """evaluate with given precedence dict and associativity per precedence level"""
    vals, ops = list(vals), list(ops)
    for lvl in sorted(set(prec[o] for o in ops), reverse=True):
        i = 0
        order = list(range(len(ops)))
        while True:
            idx = [k for k, o in enumerate(ops) if prec[o] == lvl]
            if not idx:
                break
            k = idx[-1] if right else idx[0]
            a, b = vals[k], vals[k + 1]
            o = ops[k]
            v = {"+": a + b, "-": a - b, "*": a * b, "/": a // b if b else 0, "^": a ** b}[o]
            vals[k:k + 2] = [v]
            del ops[k]
    return vals[0]


@gen(S, GPL, "Precedence and associativity", n=80, diff="medium")
def c_prec(r):
    kind = r.choice(["val", "right", "cat", "steps", "layers", "assoc"])
    if kind == "val":
        n = r.randint(3, 5)
        ops = [r.choice("+-*") for _ in range(n - 1)]
        vals = [r.randint(2, 9) for _ in range(n)]
        hi = r.choice(["+", "*"])
        prec = {"+": 2 if hi == "+" else 1, "-": 2 if hi == "+" else 1, "*": 1 if hi == "+" else 2}
        expr = str(vals[0]) + "".join(" %s %d" % (o, v) for o, v in zip(ops, vals[1:]))
        hi_t, lo_t = ("+ and -", "*") if hi == "+" else ("*", "+ and -")
        return nat(r, "A language gives %s higher precedence than %s and all operators are left associative. What is the value of  %s ?" % (hi_t, lo_t, expr), eval_grouped(vals, ops, prec, False), "Group the higher level first, then left to right.")
    if kind == "right":
        a, b, c = r.randint(2, 4), r.randint(2, 3), r.randint(1, 3)
        return nat(r, "The operator ^ is right associative. What is the value of  %d ^ %d ^ %d ?" % (a, b, c), a ** (b ** c), "Evaluate the right pair first.")
    if kind == "cat":
        k = r.randint(2, 9)
        return nat(r, "For the ambiguous grammar E → E + E | id, how many parse trees does an expression with %d operators have?" % k, math.comb(2 * k, k) // (k + 1), "Catalan number C_k.")
    if kind == "steps":
        k = r.randint(1, 8)
        return nat(r, "In E → E + E | id, how many steps does a leftmost derivation of id + id + ... with %d operators take?" % k, 2 * k + 1, "k uses of the + rule and k + 1 uses of id.")
    if kind == "layers":
        n = r.randint(2, 6)
        return nat(r, "An expression grammar has %d precedence levels of binary operators plus one level for operands and brackets. How many non-terminals does the layered grammar need?" % n, n + 1, "One per level plus the operand level.")
    q = r.choice([("a - b - c", "left", "(a - b) - c"), ("a = b = c", "right", "a = (b = c)"), ("a / b / c", "left", "(a / b) / c"), ("a ^ b ^ c", "right", "a ^ (b ^ c)")])
    return mcq(r, "The expression  %s  is grouped as %s. The operator is" % (q[0], q[2]), q[1] + " associative", [("right" if q[1] == "left" else "left") + " associative", "non-associative", "unary"], "Grouping shows the associativity.")


@gen(S, TRF, "Grammar transformations", n=80, diff="medium")
def c_trf(r):
    kind = r.choice(["count", "lr", "fact", "newvars", "indirect"])
    if kind == "count":
        p, q = r.randint(1, 4), r.randint(1, 4)
        return nat(r, "A → A α1 | ... | A α%d | β1 | ... | β%d (no β starts with A). After removing left recursion, how many productions do A and A' have together?" % (p, q), q + p + 1, "q rules for A and p + 1 for A'.")
    if kind == "lr":
        items = [("S → S a | b", True), ("S → a S | b", False), ("S → A a ; A → S b | c", True), ("S → A a ; A → b A | c", False), ("E → E + T | T", True), ("E → T + E | T", False), ("A → B c ; B → A d | e", True), ("A → a A | ε", False)]
        t, v = r.choice(items)
        return yn(r, "Is the grammar  %s  left recursive?" % t, v, "Look for a derivation A ⇒+ A α.")
    if kind == "fact":
        k, m = r.randint(2, 5), r.randint(1, 3)
        return nat(r, "A → a β1 | a β2 | ... | a β%d | γ1 | ... | γ%d. After left factoring, how many productions do A and A' have in total?" % (k, m), 1 + m + k, "A → a A' | γs and A' → β1 | ... | βk.")
    if kind == "newvars":
        n = r.randint(1, 6)
        return nat(r, "A grammar has %d non-terminals, all with immediate left recursion. How many non-terminals does it have after the standard elimination?" % n, 2 * n, "One A' for each.")
    k = r.randint(1, 3)
    rules = {"S": [["A", "a"], ["b"]], "A": [["A", "c"], ["S", "d"]]}
    if k == 1:
        return nat(r, "S → A a | b, A → A c | S d. After eliminating all left recursion in the order S, A, how many productions does the new non-terminal A' have?", len(remove_left_recursion(rules, ["S", "A"])["A'"]), "A' → c A' | a d A' | ε.")
    rules = {"E": [["E", "+", "T"], ["E", "-", "T"], ["T"]], "T": [["T", "*", "F"], ["F"]]}
    return nat(r, "E → E + T | E - T | T, T → T * F | F. After removing all left recursion, how many productions are there in total (E, E', T, T')?", sum(len(v) for v in remove_left_recursion(rules, ["E", "T"]).values()), "1 + 3 + 1 + 2.")


@gen(S, FFS, "FIRST and FOLLOW sets", n=90, diff="medium")
def c_ff(r):
    g = pgram(r)
    first, follow, nullable = first_follow(g, g[0][0])
    X = r.choice(sorted(nts(g)))
    kind = r.choice(["first", "follow", "null", "nullcount", "has"])
    pre = "Grammar (ε is the empty string, start symbol %s):\n```\n%s\n```\n" % (g[0][0], gtxt(g))
    if kind == "first":
        return nat(r, pre + "How many terminals are in FIRST(%s)? (do not count ε)" % X, len(first[X]), "FIRST(%s) = {%s}." % (X, ", ".join(sorted(first[X]))))
    if kind == "follow":
        return nat(r, pre + "How many symbols are in FOLLOW(%s)? (count $)" % X, len(follow[X]), "FOLLOW(%s) = {%s}." % (X, ", ".join(sorted(follow[X]))))
    if kind == "null":
        return yn(r, pre + "Can %s derive the empty string?" % X, X in nullable, "Check whether some rule of %s can vanish." % X)
    if kind == "nullcount":
        return nat(r, pre + "How many non-terminals are nullable?", len(nullable), "Nullable: %s." % sorted(nullable))
    a = r.choice(sorted({t for _, rhs in g for t in rhs if t not in nts(g)}) or ["a"])
    return yn(r, pre + "Is %s in FOLLOW(%s)?" % (a, X), a in follow[X], "FOLLOW(%s) = {%s}." % (X, ", ".join(sorted(follow[X]))))


@gen(S, LL1, "LL(1) tables", n=90, diff="medium", marks=2)
def c_ll1(r):
    g = pgram(r)
    t, conf = ll1_table(g, g[0][0])
    kind = r.choice(["is", "entries", "conf", "cell"])
    pre = "Grammar:\n```\n%s\n```\n" % gtxt(g)
    if kind == "is":
        return yn(r, pre + "Is this grammar LL(1)?", conf == 0, "The table has %d multiply defined entries." % conf)
    if kind == "entries" and conf == 0:
        return nat(r, pre + "How many non-empty entries does its LL(1) parsing table have?", len(t), "One per (non-terminal, lookahead) pair.")
    if kind == "conf":
        return nat(r, pre + "How many extra entries (beyond one production per cell) does its LL(1) table have, counting a cell with k productions as k - 1?", sum(len(v) - 1 for v in t.values()), "Sum over cells.")
    X = r.choice(sorted(nts(g)))
    return nat(r, pre + "How many terminals (including $) have a non-empty table entry in row %s?" % X, len({a for (A, a) in t if A == X}), "Count columns for %s." % X)


EXPR = G("E → T Ep ; Ep → + T Ep | ε ; T → F Tp ; Tp → * F Tp | ε ; F → ( E ) | id")


def rand_ids(r, n):
    out = ["id"]
    for _ in range(n):
        out += [r.choice("+*"), "id"]
    return out


@gen(S, RDP, "Predictive parsing", n=90, diff="medium")
def c_rdp(r):
    kind = r.choice(["exp", "mat", "acc", "proc", "stack", "back"])
    gt = "E → T E' ; E' → + T E' | ε ; T → F T' ; T' → * F T' | ε ; F → ( E ) | id"
    toks = rand_ids(r, r.randint(1, 4))
    ex = " ".join(toks)
    pre = "Grammar (LL(1)):\n```\nE → T E'\nE' → + T E' | ε\nT → F T'\nT' → * F T' | ε\nF → ( E ) | id\n```\n"
    if kind == "exp":
        return nat(r, pre + "A table-driven predictive parser parses  %s . How many expansion steps (production applications) does it perform?" % ex, ll1_parse(EXPR, "E", toks)[1], "One expansion per production in the leftmost derivation.")
    if kind == "mat":
        return nat(r, pre + "How many match steps occur while parsing  %s ?" % ex, ll1_parse(EXPR, "E", toks)[2], "One match per input token.")
    if kind == "acc":
        bad = list(toks)
        if r.random() < 0.5:
            i = r.randrange(len(bad))
            bad[i] = r.choice(["id", "+", "*"]) if bad[i] != "id" else "+"
        ok = ll1_parse(EXPR, "E", bad)[0]
        return yn(r, pre + "Does the predictive parser accept  %s ?" % " ".join(bad), ok, "Parse and check that all input is consumed.")
    if kind == "proc":
        n = r.randint(2, 8)
        return nat(r, "A recursive-descent parser has one procedure per non-terminal. A grammar has %d non-terminals and %d productions. How many procedures does the parser have?" % (n, n + r.randint(1, 6)), n, "One per non-terminal.")
    if kind == "stack":
        k = r.randint(2, 7)
        return nat(r, "A predictive parser with stack $ E expands E by E → T E'. How many symbols (including $) are on the stack after the expansion, if the right side has %d symbols?" % k, 1 + k, "$ plus the pushed right side.")
    items = [("Recursive-descent parsing of a left-recursive grammar", "loops forever", ["is faster", "needs no stack", "accepts more strings"]),
             ("A predictive parser chooses a rule using", "the next input token", ["the whole input", "the symbol table", "random choice"]),
             ("In panic mode a predictive parser skips tokens until one in", "FOLLOW of the current non-terminal", ["FIRST of the start symbol", "the symbol table", "the keyword list"]),
             ("A backtracking top-down parser can take", "exponential time", ["constant time", "logarithmic time", "no time"])]
    q, a, w = r.choice(items)
    return mcq(r, "%s" % q + " ...", a, w, "Standard results.")


# =========================================================================================== module 3
@gen(S, SRP, "Handles and conflicts", n=80, diff="medium")
def c_sr(r):
    kind = r.choice(["shift", "red", "conf", "ids", "stack"])
    t = rand_expr(r, 3)
    if len(t) < 3:
        raise Skip()
    s = " ".join(t)
    g = "E → E + T | T\nT → T * F | F\nF → ( E ) | id"
    if kind == "shift":
        return nat(r, "Grammar:\n```\n%s\n```\nHow many shifts occur while a shift-reduce parser parses  %s ?" % (g, s), len(t), "One per token.")
    if kind == "red":
        return nat(r, "Grammar:\n```\n%s\n```\nHow many reductions occur while parsing  %s  (accept not counted)?" % (g, s), count_reductions(t), "One reduction per production in the parse tree.")
    if kind == "conf":
        items = [("E → E + E | id with + next after E + E", "shift-reduce"), ("A → b and B → b both complete in one state", "reduce-reduce"), ("S → a S | a with a next", "shift-reduce"), ("S → A | B, A → x, B → x with $ next", "reduce-reduce")]
        q, a = r.choice(items)
        return mcq(r, "The situation  %s  is a" % q, a + " conflict", [x + " conflict" for x in ["shift-reduce", "reduce-reduce", "shift-shift", "accept-reduce"] if x != a], "Compare the actions available.")
    if kind == "ids":
        n = r.randint(1, 6)
        return nat(r, "For the grammar above, parsing  %s  gives how many reductions of the form F → id?" % " + ".join(["id"] * (n + 1)), n + 1, "One per id.")
    n = r.randint(2, 9)
    k = r.randint(1, 6)
    return nat(r, "A shift-reduce parser reads %d tokens (one shift each) and performs %d reductions, then accepts. How many actions does it perform in total?" % (n, n + k), n + (n + k) + 1, "Shifts + reductions + accept.")


@gen(S, OPP, "Operator precedence", n=70, diff="medium")
def c_opp(r):
    kind = r.choice(["size", "rel", "grammar", "fn", "steps"])
    if kind == "size":
        t = r.randint(2, 40)
        return nat(r, "An operator-precedence grammar has %d terminals. Including the end marker $, how many entries does its precedence table have?" % t, (t + 1) ** 2, "(t + 1)^2.")
    if kind == "rel":
        a, b = r.sample(["+", "-", "*", "/", "^"], 2)
        pr = {"+": 1, "-": 1, "*": 2, "/": 2, "^": 3}
        if pr[a] == pr[b]:
            raise Skip()
        right = "<·" if pr[a] < pr[b] else "·>"
        return mcq(r, "Operators + and - have the lowest precedence, then * and /, then ^. All are left associative. In the operator-precedence table, the relation of %s to a following %s is" % (a, b), right, [x for x in ["<·", "·>", "≐", "undefined"] if x != right], "Lower precedence yields (<·); higher takes precedence (·>).")
    if kind == "grammar":
        items = [("E → E + E | id", True), ("E → E A E | id ; A → + | *", False), ("E → ε | a", False), ("S → a S b | c", True), ("E → E E | a", False), ("E → ( E ) | E * E | id", True)]
        t, v = r.choice(items)
        return yn(r, "Is the grammar  %s  an operator grammar (no ε rules and no two adjacent non-terminals)?" % t, v, "Check each right side.")
    if kind == "fn":
        n = r.randint(2, 30)
        return nat(r, "A precedence table for %d terminals is replaced by two precedence functions f and g. How many integers must be stored (including $)?" % n, 2 * (n + 1), "Two vectors of n + 1 entries.")
    n = r.randint(2, 40)
    return nat(r, "An operator-precedence parser reads an expression with %d operators and %d operands. How many reductions does it perform if every operand and operator is reduced once?" % (n, n + 1), 2 * n + 1, "One per operand and per operator.")


@gen(S, LR0, "LR items", n=80, diff="medium")
def c_items(r):
    kind = r.choice(["items", "total", "closure", "states", "slr", "lr0c"])
    g = pgram(r)
    pre = "Grammar:\n```\n%s\n```\n" % gtxt(g)
    if kind == "items":
        k = r.randint(0, 6)
        return nat(r, "A production has %d symbols on its right side (ε counts as zero). How many LR(0) items does it give?" % k, k + 1, "Dot positions: k + 1.")
    if kind == "total":
        return nat(r, pre + "How many LR(0) items does the grammar have in total (not counting the augmented rule; an ε rule gives one item)?", sum(len(rhs) + 1 for _, rhs in g), "Sum of (length + 1).")
    if kind == "closure":
        s0 = g[0][0]
        prods = [("S'", [s0])] + g
        N = nts(g)
        items = {(0, 0)}
        ch = True
        while ch:
            ch = False
            for (p, d) in list(items):
                rhs = prods[p][1]
                if d < len(rhs) and rhs[d] in N:
                    for j, (l, _) in enumerate(prods):
                        if l == rhs[d] and (j, 0) not in items:
                            items.add((j, 0))
                            ch = True
        return nat(r, pre + "The grammar is augmented with S' → %s. How many items are in closure({S' → · %s})?" % (s0, s0), len(items), "Add every production of each non-terminal after a dot.")
    c = classify(gsemi(g))
    if kind == "states":
        return nat(r, pre + "How many states does the canonical LR(0) automaton have (augmented grammar)?", c["lr0_states"], "Build closure and goto sets.")
    if kind == "slr":
        return yn(r, pre + "Is this grammar SLR(1)?", c["slr"], "Check each state for shift-reduce and reduce-reduce conflicts using FOLLOW.")
    return yn(r, pre + "Is this grammar LR(0)?", c["lr0"], "No state may mix a complete item with another item.")


@gen(S, CLR, "CLR and LALR", n=90, diff="hard", marks=2)
def c_clr(r):
    g = pgram(r)
    c = classify(gsemi(g))
    pre = "Grammar:\n```\n%s\n```\n" % gtxt(g)
    kind = r.choice(["clr", "lalr", "isl", "isc", "diff"])
    if kind == "clr":
        return nat(r, pre + "How many states does the canonical LR(1) automaton have (augmented grammar)?", c["clr_states"], "Build LR(1) item sets with lookaheads.")
    if kind == "lalr":
        return nat(r, pre + "How many states does the LALR(1) automaton have?", c["lalr_states"], "Merge CLR(1) states with equal cores.")
    if kind == "isl":
        return yn(r, pre + "Is this grammar LALR(1)?", c["lalr"], "Merge by cores and check for reduce-reduce conflicts.")
    if kind == "isc":
        return yn(r, pre + "Is this grammar CLR(1)?", c["clr"], "Check each LR(1) state for conflicts.")
    return nat(r, pre + "By how many does the number of canonical LR(1) states exceed the number of LALR(1) states?", c["clr_states"] - c["lalr_states"], "Difference of the two state counts.")


@gen(S, HIE, "Parser classification", n=90, diff="hard", marks=2)
def c_class(r):
    g = pgram(r)
    t = gtxt(g)
    c = classify(gsemi(g))
    pre = "Grammar:\n```\n%s\n```\n" % t
    kind = r.choice(["weakest", "which", "ll", "nlr"])
    if kind == "weakest":
        order = [("LR(0)", c["lr0"]), ("SLR(1)", c["slr"]), ("LALR(1)", c["lalr"]), ("CLR(1)", c["clr"])]
        ans = next((n for n, ok in order if ok), "none of these")
        return mcq(r, pre + "Which is the weakest of LR(0), SLR(1), LALR(1), CLR(1) that parses this grammar without conflicts?", ans, [x for x in ["LR(0)", "SLR(1)", "LALR(1)", "CLR(1)", "none of these"] if x != ans], "Test them in increasing power.")
    if kind == "which":
        k = sum([c["lr0"], c["slr"], c["lalr"], c["clr"]])
        return nat(r, pre + "For how many of LR(0), SLR(1), LALR(1) and CLR(1) is this grammar conflict free?", k, "Test each method.")
    if kind == "ll":
        return yn(r, pre + "Is this grammar LL(1)?", c["ll1"], "Check the predictive table for conflicts.")
    return nat(r, pre + "How many of the four (LL(1), SLR(1), LALR(1), CLR(1)) accept this grammar?", sum([c["ll1"], c["slr"], c["lalr"], c["clr"]]), "Test each class.")


# =========================================================================================== module 4
@gen(S, SDD, "Attribute facts", n=80, diff="medium")
def c_sdd(r):
    kind = r.choice(["bin", "count", "frac", "kind", "nodes"])
    n = r.randint(3, 8)
    s = "".join(r.choice("01") for _ in range(n))
    if kind == "bin":
        return nat(r, "L → L B | B with L.val = 2 x L1.val + B.val and B → 0 | 1 with B.val = the digit. What is L.val for the string %s?" % s, int(s, 2), "Binary value of the string.")
    if kind == "count":
        return nat(r, "For L → L B | B with L.count = L1.count + 1 (and 1 for L → B), what is L.count for %s?" % s, n, "One per bit.")
    if kind == "frac":
        a, b = s[: n // 2 + 1], s[n // 2 + 1:] or "0"
        return nat(r, "A number a.b is evaluated with the bit string before the point worth its binary value and the string after the point worth sum(bit / 2^position). For %s.%s the value is" % (a, b), int(a, 2) + sum(int(c) / 2 ** (i + 1) for i, c in enumerate(b)), "Integer part plus fractional part.")
    items = [("E.val computed from E1.val and T.val", "synthesised"), ("T.type copied to L.in in D → T L", "inherited"), ("F.val = digit.lexval", "synthesised"), ("L1.in = L.in in L → L1 , id", "inherited"), ("T.val = T1.val * F.val", "synthesised"), ("B.inh = A.inh + 1", "inherited")]
    if kind == "kind":
        q, a = r.choice(items)
        return mcq(r, "The attribute rule  %s  defines a(n) ... attribute" % q, a, [x for x in ["synthesised", "inherited", "constant", "global"] if x != a], "Children give synthesised, parents or siblings give inherited.")
    k, a = r.randint(3, 20), r.randint(1, 5)
    return nat(r, "A parse tree has %d nodes, each with %d attributes. How many attribute instances does the annotated tree hold?" % (k, a), k * a, "Nodes times attributes.")


@gen(S, ATO, "Attribute dependencies", n=90, diff="hard", marks=2)
def c_ato(r):
    kind = r.choice(["orders", "lat", "cyc", "sat", "free"])
    if kind == "orders":
        n = r.randint(3, 5)
        nodes = list("abcde"[:n])
        edges = [(nodes[i], nodes[j]) for i in range(n) for j in range(i + 1, n) if r.random() < 0.35]
        cnt = 0
        for perm in itertools.permutations(nodes):
            pos = {x: i for i, x in enumerate(perm)}
            if all(pos[a] < pos[b] for a, b in edges):
                cnt += 1
        txt = ", ".join("%s → %s" % e for e in edges) or "no dependencies"
        return nat(r, "The attributes %s have the dependency edges: %s (an edge u → v means v needs u). How many valid evaluation orders exist?" % (", ".join(nodes), txt), cnt, "Count the topological orders.")
    if kind == "lat":
        items = [("A → B C with B.inh = A.inh", True), ("A → B C with C.inh = B.syn", True), ("A → B C with B.inh = C.syn", False), ("A → B C D with C.inh = B.syn + A.inh", True), ("A → B C D with C.inh = D.syn", False), ("A → B C D with D.inh = C.syn", True)]
        t, v = r.choice(items)
        return yn(r, "Is the rule  %s  allowed in an L-attributed definition?" % t, v, "An inherited attribute may use the parent's inherited attributes and symbols to its left only.")
    if kind == "cyc":
        n = r.randint(3, 6)
        return yn(r, "The dependency graph has a cycle through %d attribute instances. Is the attribute definition well defined for that tree?" % n, False, "No evaluation order exists for a cycle.")
    if kind == "sat":
        items = [("every S-attributed definition is L-attributed", "true"), ("every L-attributed definition is S-attributed", "false"), ("S-attributed definitions can be evaluated during bottom-up parsing", "true"), ("L-attributed definitions can be evaluated in one depth-first left-to-right pass", "true"), ("an S-attributed definition may use inherited attributes", "false")]
        q, a = r.choice(items)
        return mcq(r, "True or false: %s." % q, a, ["false" if a == "true" else "true", "only for LL(1) grammars", "only for ambiguous grammars"], "Standard facts.")
    n = r.randint(2, 7)
    return nat(r, "%d attributes have no dependencies among them. How many evaluation orders are possible?" % n, math.factorial(n), "n factorial.")


def post(expr):
    prec, out, st = {"+": 1, "-": 1, "*": 2, "/": 2}, [], []
    for t in expr.split():
        if t in prec:
            while st and prec[st[-1]] >= prec[t]:
                out.append(st.pop())
            st.append(t)
        else:
            out.append(t)
    return " ".join(out + st[::-1])


def pre(expr):
    prec, out, st = {"+": 1, "-": 1, "*": 2, "/": 2}, [], []
    toks = expr.split()[::-1]
    for t in toks:
        if t in prec:
            while st and prec[st[-1]] > prec[t]:
                out.append(st.pop())
            st.append(t)
        else:
            out.append(t)
    return " ".join((out + st[::-1])[::-1])


@gen(S, TSC, "Translation schemes", n=90, diff="medium")
def c_tsc(r):
    kind = r.choice(["post", "pre", "count", "ops", "kind"])
    n = r.randint(3, 5)
    names = r.sample(list("abcdefgh"), n)
    ops = [r.choice("+-*/") for _ in range(n - 1)]
    expr = names[0] + "".join(" %s %s" % (o, v) for o, v in zip(ops, names[1:]))
    if kind == "post":
        right = post(expr)
        return mcq(r, "The translation scheme  E → E + T {print('+')}  (and similar for - * /)  prints the postfix form. For the input  %s  what is printed? (usual precedence, left associative)" % expr, right, [pre(expr), " ".join(reversed(right.split())), expr], "Operators print after their operands.")
    if kind == "pre":
        right = pre(expr)
        return mcq(r, "The prefix form of  %s  (usual precedence, left associative) is" % expr, right, [post(expr), " ".join(reversed(right.split())), expr], "Operators first.")
    if kind == "count":
        return nat(r, "A scheme prints every operand and every operator once. How many print actions run for  %s ?" % expr, len(expr.split()), "Operands plus operators.")
    if kind == "ops":
        return nat(r, "A postfix expression has %d operands and only binary operators. How many operators does it have?" % n, n - 1, "Operands minus one.")
    items = [("All actions at the right end of their productions", "postfix SDT"), ("An action in the middle of a right side run in a bottom-up parser", "needs a marker non-terminal"), ("A rule that uses only synthesised attributes", "S-attributed")]
    q, a = r.choice(items)
    return mcq(r, "%s: this is called" % q, a, [x for _, x in items if x != a] + ["an ambiguous grammar"], "Standard terms.")


@gen(S, TYP, "Type checking", n=90, diff="medium")
def c_typ(r):
    kind = r.choice(["row", "col", "size", "one", "rec", "coerce"])
    n1, n2, w = r.randint(3, 12), r.randint(3, 12), r.choice([1, 2, 4, 8])
    i, j = r.randint(0, n1 - 1), r.randint(0, n2 - 1)
    base = r.choice([100, 500, 1000, 2000])
    lo = r.choice([0, 1])
    if kind == "row":
        return nat(r, "An array A[%d..%d][%d..%d] of %d-byte elements is stored row-major starting at address %d. What is the address of A[%d][%d]?" % (lo, n1 - 1 + lo, lo, n2 - 1 + lo, w, base, i + lo, j + lo), base + (i * n2 + j) * w, "(i x columns + j) x width past the base.")
    if kind == "col":
        return nat(r, "An array A[%d..%d][%d..%d] of %d-byte elements is stored column-major starting at address %d. What is the address of A[%d][%d]?" % (lo, n1 - 1 + lo, lo, n2 - 1 + lo, w, base, i + lo, j + lo), base + (j * n1 + i) * w, "(j x rows + i) x width past the base.")
    if kind == "size":
        d = r.randint(2, 3)
        dims = [r.randint(2, 9) for _ in range(d)]
        return nat(r, "How many bytes does an array of %s elements occupy if each element takes %d bytes?" % (" x ".join(map(str, dims)), w), math.prod(dims) * w, "Product of the dimensions times the width.")
    if kind == "one":
        k = r.randint(5, 40)
        a = r.randint(0, k - 1)
        return nat(r, "A one-dimensional array of %d-byte elements starts at address %d with lower bound 0. What is the address of element %d?" % (w, base, a), base + a * w, "base + i x w.")
    if kind == "rec":
        f = [r.choice([1, 2, 4, 8]) for _ in range(r.randint(3, 5))]
        k = r.randrange(len(f))
        return nat(r, "A record has fields of sizes %s bytes in order, with no padding. What is the offset of field %d (counting from 1)?" % (", ".join(map(str, f)), k + 1), sum(f[:k]), "Sum of the earlier fields.")
    items = [("int + float", "float"), ("int + int", "int"), ("float * float", "float"), ("char + int (char widens to int)", "int"), ("int / float", "float"), ("double + float", "double")]
    q, a = r.choice(items)
    return mcq(r, "In a language that coerces to the wider type, the type of  %s  is" % q, a, [x for x in ["int", "float", "double", "char", "error"] if x != a], "The narrower operand is converted.")


@gen(S, SCP, "Scope and semantics", n=80, diff="medium")
def c_scope(r):
    kind = r.choice(["static", "dyn", "block", "chain", "check"])
    g, l = r.randint(1, 50), r.randint(51, 99)
    if kind in ("static", "dyn"):
        prog = "x = %d;\nvoid f() { print(x); }\nvoid g() { int x = %d; f(); }\nmain() { g(); }" % (g, l)
        return nat(r, "Consider:\n```\n%s\n```\nWhat does the program print under %s scoping?" % (prog, "static" if kind == "static" else "dynamic"), g if kind == "static" else l, "Static scoping uses the text; dynamic scoping uses the call chain.")
    if kind == "block":
        a, b = r.randint(1, 9), r.randint(10, 99)
        prog = "{ int x = %d; { int x = %d; print(x); } print(x); }" % (a, b)
        return mcq(r, "What is printed (in order) by:\n```\n%s\n```" % prog, "%d %d" % (b, a), ["%d %d" % (a, b), "%d %d" % (a, a), "%d %d" % (b, b)], "The inner x hides the outer one until its block ends.")
    if kind == "chain":
        n = r.randint(2, 6)
        return nat(r, "A name is declared in the global block and again in %d nested blocks, each inside the previous. How many bindings exist at the innermost point?" % n, n + 1, "One per declaration; the innermost is visible.")
    items = [("declaration before use", "semantic analysis"), ("balanced brackets", "syntax analysis"), ("type compatibility of operands", "semantic analysis"), ("number of arguments in a call", "semantic analysis"), ("legal characters in the source", "lexical analysis"), ("break inside a loop", "semantic analysis")]
    q, a = r.choice(items)
    return mcq(r, "Which phase checks %s?" % q, a, [x for x in ALL3 if x != a], "Context-sensitive rules belong to semantic analysis.")


# =========================================================================================== module 5
@gen(S, IRP, "Intermediate forms", n=90, diff="medium")
def c_ir(r):
    kind = r.choice(["tree", "dag", "post", "opcount", "dagblock"])
    n = r.randint(3, 7)
    if kind == "tree":
        return nat(r, "A syntax tree has %d leaves and every interior node is a binary operator. How many nodes does it have?" % n, 2 * n - 1, "n leaves, n - 1 operators.")
    if kind == "opcount":
        return nat(r, "A postfix expression has %d operands and only binary operators. How many operators does it have?" % n, n - 1, "Operands minus one.")
    if kind == "post":
        vals = [r.randint(1, 9) for _ in range(3)]
        o1, o2 = r.choice("+-*"), r.choice("+-*")
        e = "%d %d %s %d %s" % (vals[0], vals[1], o1, vals[2], o2)
        st = [vals[0], vals[1]]
        b, a = st.pop(), st.pop()
        st.append({"+": a + b, "-": a - b, "*": a * b}[o1])
        st.append(vals[2])
        b, a = st.pop(), st.pop()
        return nat(r, "What is the value of the postfix expression  %s ?" % e, {"+": a + b, "-": a - b, "*": a * b}[o2], "Evaluate with a stack.")
    vs = ["a", "b", "c", "d"]
    block, lines = [], []
    for i in range(r.randint(4, 6)):
        op = r.choice("+-*")
        x, y = r.sample(vs, 2)
        if block and r.random() < 0.4:
            _, op, x, y = r.choice(block)
        block.append(("t%d" % i, op, x, y))
        lines.append("t%d = %s %s %s" % (i, x, op, y))
    if kind == "dagblock":
        return nat(r, "A basic block (the variables a, b, c, d are not changed) is\n```\n%s\n```\nHow many nodes does its DAG have (+ and * commutative)?" % "\n".join(lines), value_numbering(block), "Leaves plus distinct operator nodes.")
    return nat(r, "The same block is written as a tree with no sharing:\n```\n%s\n```\nHow many operator nodes would the DAG save compared with one node per statement (statements minus DAG operator nodes)?" % "\n".join(lines), len(block) - (value_numbering(block) - len({v for _, _, x, y in block for v in (x, y) if v in vs})), "Statements minus distinct operators.")


@gen(S, TAC, "Three-address code", n=90, diff="easy")
def c_tac(r):
    kind = r.choice(["instr", "quad", "trip", "call", "arr", "unary", "kind"])
    k = r.randint(2, 10)
    if kind == "instr":
        u = r.randint(0, 3)
        return nat(r, "The expression  x = a1 + a2 + ... + a%d  contains %d unary minus operators (each unary minus needs its own instruction). With the last addition writing straight into x, how many three-address instructions are generated?" % (k + 1, u), k + u, "Additions plus unary operations.")
    if kind == "quad":
        return nat(r, "A program has %d three-address instructions stored as quadruples. How many fields are stored?" % k, 4 * k, "Four fields each.")
    if kind == "trip":
        return nat(r, "A program has %d three-address instructions stored as triples. How many fields are stored?" % k, 3 * k, "Three fields each.")
    if kind == "call":
        return nat(r, "A call p(x1, ..., x%d) is translated to param instructions and one call. How many instructions result?" % k, k + 1, "k params plus the call.")
    if kind == "arr":
        w = r.choice([2, 4, 8])
        return nat(r, "The statement  a = b[i]  with %d-byte elements becomes  t1 = i * %d ; a = b[t1]. How many instructions does it need?" % (w, w), 2, "One offset computation and one load.")
    if kind == "unary":
        return nat(r, "How many temporaries does  a = b * c + d * e - f  need if every operator gets a new temporary except the last, which writes to a?", 3, "Four operators; the last writes straight into a.")
    items = [("a form whose results are named by position", "triples"), ("a form with an explicit result field", "quadruples"), ("a list of pointers to triples", "indirect triples")]
    q, a = r.choice(items)
    return mcq(r, "Which representation is %s?" % q, a, [x for _, x in items if x != a] + ["postfix notation"], "Standard definitions.")


@gen(S, BKP, "Control flow translation", n=80, diff="medium")
def c_bkp(r):
    kind = r.choice(["jumps", "while", "ifelse", "ops", "sc", "nlist"])
    k = r.randint(2, 30)
    if kind == "nlist":
        a = r.randint(2, 12)
        return nat(r, "A truelist holds %d incomplete jumps and a falselist holds %d. After merge of the two lists, how many instructions does the merged list hold?" % (k, a), k + a, "merge concatenates the lists.")
    if kind == "jumps":
        return nat(r, "With short-circuit code, a condition with %d relational operators joined by && or || generates how many jump instructions?" % k, 2 * k, "A conditional and an unconditional jump per relational operator.")
    if kind == "while":
        b = r.randint(1, 30)
        return nat(r, "A while loop has a condition of one relational operator (2 jumps) and a body of %d instructions. Counting the back jump, how many instructions does it generate?" % b, 2 + b + 1, "Test jumps + body + back jump.")
    if kind == "ifelse":
        a, b = r.randint(1, 20), r.randint(1, 20)
        return nat(r, "if (x < y) S1 else S2: the test gives 2 jumps, S1 has %d instructions and S2 has %d. A jump over the else part is also needed. How many instructions in total?" % (a, b), 2 + a + 1 + b, "Test + S1 + jump + S2.")
    if kind == "ops":
        return mcq(r, "In backpatching, which function fills the target of the jumps on a list?", "backpatch", ["makelist", "merge", "newtemp"], "makelist creates, merge joins, backpatch fills.")
    items = [("a && b where a is false", "b is not evaluated"), ("a || b where a is true", "b is not evaluated"), ("a && b where a is true", "b is evaluated"), ("a || b where a is false", "b is evaluated")]
    q, a = r.choice(items)
    return mcq(r, "With short-circuit evaluation, for  %s :" % q, a, [x for x in ["b is not evaluated", "b is evaluated", "an error is raised", "the result is undefined"] if x != a], "Short-circuit rule.")


def fib_calls(n):
    return 1 if n < 2 else 1 + fib_calls(n - 1) + fib_calls(n - 2)


@gen(S, RTE, "Activation records", n=90, diff="medium")
def c_rte(r):
    kind = r.choice(["frame", "depth", "fib", "calls", "hops", "display"])
    n = r.randint(3, 12)
    if kind == "frame":
        loc, par = r.randint(1, 8), r.randint(0, 5)
        return nat(r, "An activation record holds %d local words, %d parameter words, 1 return-address word, 1 control-link word and 1 access-link word. How many words is a frame?" % (loc, par), loc + par + 3, "Sum of the fields.")
    if kind == "depth":
        return nat(r, "A function f(n) calls f(n - 1) when n > 0. main calls f(%d). What is the maximum number of activation records on the stack, counting main and f(0)?" % n, n + 2, "main plus f(n) down to f(0).")
    if kind == "fib":
        m = r.randint(3, 9)
        return nat(r, "The recursive fib(n) (base cases n < 2) is called with n = %d. What is the maximum number of simultaneously active fib frames?" % m, m, "The deepest chain is fib(m), fib(m - 1), ..., fib(1).")
    if kind == "calls":
        m = r.randint(3, 9)
        return nat(r, "The recursive fib(n) (base cases n < 2) is called with n = %d. How many calls (including the first) are made in total?" % m, fib_calls(m), "C(n) = 1 + C(n - 1) + C(n - 2).")
    if kind == "hops":
        d = r.randint(2, 6)
        k = r.randint(1, d - 1)
        return nat(r, "A procedure at nesting depth %d uses a variable declared at depth %d. How many access links are followed?" % (d, d - k), k, "Difference of the depths.")
    k = r.randint(2, 7)
    return nat(r, "A display has one entry per nesting depth. A program has procedures nested up to depth %d (main is depth 1). How many entries does the display have?" % k, k, "One per depth.")


@gen(S, PRM, "Parameter passing", n=90, diff="medium")
def c_prm(r):
    kind = r.choice(["val", "ref", "alias", "swap", "where", "ptr"])
    a, b = r.randint(1, 9), r.randint(1, 9)
    if kind in ("val", "ref"):
        prog = "a = %d;\nf(x) { x = x + %d; print(a); }\nmain() { f(a); }" % (a, b)
        return nat(r, "What is printed under call by %s?\n```\n%s\n```" % ("value" if kind == "val" else "reference", prog), a if kind == "val" else a + b, "By value x is a copy; by reference x is a.")
    if kind == "alias":
        return nat(r, "a = %d. g(x, y) { x = x + %d; y = y * 2; } is called as g(a, a) by reference. What is a afterwards?" % (a, b), (a + b) * 2, "x and y are both a: (a + b) x 2.")
    if kind == "swap":
        return mcq(r, "swap(x, y) exchanges its parameters through a temporary. With x = %d and y = %d, the call swap(x, y) leaves (x, y) as (%d, %d) when the parameters are passed" % (a, b + 10, b + 10, a), "by reference", ["by value", "by value or by reference", "in neither mode"], "Only call by reference exchanges the caller's variables.")
    if kind == "where":
        items = [("memory obtained with malloc", "heap"), ("local variables of a function", "stack"), ("global variables", "static area"), ("the activation record of a call", "stack"), ("objects created with new in Java", "heap")]
        q, ans = r.choice(items)
        return mcq(r, "Where is %s allocated?" % q, ans, [x for x in ["heap", "stack", "static area", "register file"] if x != ans], "Lifetime decides the area.")
    k = r.randint(2, 8)
    return nat(r, "i = %d. A call h(i, a[i]) by name is evaluated where h(x, y) { x = x + 1; y = %d; } and a has indexes from 0. Which index of a gets the value %d?" % (k, b, b), k + 1, "By name y means a[i] with the new i = %d." % (k + 1))


# =========================================================================================== module 6
def rand_cfg(r):
    n = r.randint(5, 8)
    nodes = ["B%d" % i for i in range(1, n + 1)]
    succ = {b: [] for b in nodes}
    for i in range(n - 1):
        succ[nodes[i]].append(nodes[i + 1])
    for i in range(n - 2):
        if r.random() < 0.4:
            j = r.randint(i + 2, n - 1)
            if nodes[j] not in succ[nodes[i]]:
                succ[nodes[i]].append(nodes[j])
    for _ in range(r.randint(1, 2)):
        j = r.randint(2, n - 1)
        i = r.randint(1, j - 1)
        if nodes[i] not in succ[nodes[j]]:
            succ[nodes[j]].append(nodes[i])
    return succ, nodes


def cfg_text(succ):
    return "; ".join("%s → %s" % (b, ", ".join(v)) for b, v in succ.items() if v)


@gen(S, BBL, "Flow graph facts", n=90, diff="medium")
def c_flow(r):
    succ, nodes = rand_cfg(r)
    pre = "A flow graph has the edges (entry B1): %s.\n" % cfg_text(succ)
    kind = r.choice(["edges", "dom", "back", "succ"])
    if kind == "edges":
        return nat(r, pre + "How many edges does it have?", sum(len(v) for v in succ.values()), "Count the arrows.")
    dom = dominators(succ, "B1")
    X = r.choice(nodes[1:])
    if kind == "dom":
        return nat(r, pre + "How many nodes dominate %s (including %s itself)?" % (X, X), len(dom[X]), "Nodes on every path from B1 to %s." % X)
    if kind == "back":
        return nat(r, pre + "How many back edges (edge whose head dominates its tail) does the graph have?", len(back_edges(succ, "B1")), "Test each edge a → b for b in Dom(a).")
    return nat(r, pre + "How many nodes have two or more successors?", sum(len(v) >= 2 for v in succ.values()), "Branching blocks.")


@gen(S, LDO, "Local optimization", n=90, diff="medium")
def c_ldo(r):
    kind = r.choice(["fold", "comm", "dag", "strength", "dead", "peep"])
    a, b, c = r.randint(2, 9), r.randint(2, 9), r.randint(2, 9)
    if kind == "fold":
        return nat(r, "After constant folding, what constant is assigned in  x = %d * %d + %d ?" % (a, b, c), a * b + c, "Evaluate at compile time.")
    if kind == "comm":
        x = r.choice("+*")
        blk = [("t1", x, "a", "b"), ("t2", x, "b", "a"), ("t3", "-", "t1", "t2")]
        return nat(r, "Block:\n```\nt1 = a %s b\nt2 = b %s a\nt3 = t1 - t2\n```\nHow many nodes does the DAG have (+ and * are commutative)?" % (x, x), value_numbering(blk), "t1 and t2 share a node.")
    if kind == "dag":
        vs = ["a", "b", "c"]
        blk, lines = [], []
        for i in range(r.randint(4, 6)):
            op = r.choice("+-*")
            x, y = r.sample(vs, 2)
            if blk and r.random() < 0.4:
                _, op, x, y = r.choice(blk)
            blk.append(("t%d" % i, op, x, y))
            lines.append("t%d = %s %s %s" % (i, x, op, y))
        return nat(r, "The variables a, b, c are not modified in the block\n```\n%s\n```\nHow many nodes does its DAG have (+ and * commutative)?" % "\n".join(lines), value_numbering(blk), "Leaves plus distinct operator nodes.")
    if kind == "strength":
        return mcq(r, "Replacing  x * %d  by  x << %d  is" % (2 ** a, a), "strength reduction", ["constant folding", "copy propagation", "dead-code elimination"], "A cheaper operation replaces an expensive one.")
    if kind == "dead":
        n = r.randint(3, 8)
        k = r.randint(1, n - 1)
        return nat(r, "A block has %d statements; %d of them compute values that are never used and have no side effects. How many statements remain after dead-code elimination?" % (n, k), n - k, "Remove the unused ones.")
    items = [("x + 0", "x"), ("x * 1", "x"), ("x - x", "0"), ("x * 0", "0"), ("x / 1", "x")]
    q, ans = r.choice(items)
    return mcq(r, "Algebraic simplification turns  %s  into" % q, ans, [x for x in ["x", "0", "1", "2x"] if x != ans], "Identity rules.")


def rand_rd(r):
    nb = r.randint(3, 4)
    blocks, succ, did = {}, {}, 0
    for i in range(1, nb + 1):
        ds = []
        for _ in range(r.randint(0, 2)):
            did += 1
            ds.append((r.choice("xyz"), "d%d" % did))
        blocks["B%d" % i] = ds
    names = list(blocks)
    for i, b in enumerate(names[:-1]):
        succ[b] = [names[i + 1]]
        if i + 2 < len(names) and r.random() < 0.5:
            succ[b].append(names[i + 2])
    if r.random() < 0.5:
        succ[names[-2]] = succ.get(names[-2], []) + [names[1]] if names[1] not in succ.get(names[-2], []) else succ[names[-2]]
    return blocks, succ


@gen(S, DFL, "Data flow problems", n=90, diff="hard", marks=2)
def c_dfl(r):
    kind = r.choice(["reach", "dir", "meet", "live", "ae"])
    if kind == "reach":
        blocks, succ = rand_rd(r)
        IN, OUT = reaching(blocks, succ)
        B = r.choice(list(blocks)[1:])
        desc = "; ".join("%s defines %s" % (b, ", ".join("%s (%s)" % (d, v) for v, d in ds) if ds else "nothing") for b, ds in blocks.items())
        return nat(r, "Blocks: %s. Edges: %s. How many definitions reach the start of %s?" % (desc, cfg_text(succ), B), len(IN[B]), "Solve IN = union of OUT of predecessors, OUT = gen + (IN - kill).")
    if kind == "dir":
        items = [("reaching definitions", "forward"), ("available expressions", "forward"), ("live variables", "backward"), ("very busy expressions", "backward")]
        q, a = r.choice(items)
        return mcq(r, "%s is a ... data-flow problem" % q.capitalize(), a, [x for x in ["forward", "backward", "bidirectional", "flow-insensitive"] if x != a], "Direction of propagation.")
    if kind == "meet":
        items = [("reaching definitions", "union"), ("available expressions", "intersection"), ("live variables", "union"), ("very busy expressions", "intersection")]
        q, a = r.choice(items)
        return mcq(r, "The meet operator of %s is" % q, a, [x for x in ["union", "intersection", "difference", "product"] if x != a], "May analyses use union; must analyses use intersection.")
    if kind == "live":
        vs = list("abcdef")
        blk = [(r.choice(vs), r.sample(vs, 2)) for _ in range(r.randint(3, 5))]
        out = set(r.sample(vs, r.randint(1, 3)))
        lines = "\n".join("%s = %s + %s" % (d, u[0], u[1]) for d, u in blk)
        return nat(r, "Block:\n```\n%s\n```\nVariables {%s} are live after it. How many variables are live before it?" % (lines, ", ".join(sorted(out))), len(live_in(blk, out)), "Backward pass: IN = use + (OUT - def).")
    k = r.randint(2, 6)
    return nat(r, "An expression is available at a join point of %d predecessors only if it is available at how many of them?" % k, k, "Intersection means every predecessor.")


@gen(S, LOP, "Loop optimization", n=90, diff="medium")
def c_lop(r):
    kind = r.choice(["back", "loop", "motion", "unroll", "strength", "iv"])
    n = r.randint(10, 500)
    if kind in ("back", "loop"):
        succ, nodes = rand_cfg(r)
        bes = back_edges(succ, "B1")
        if not bes:
            raise Skip()
        pre = "Flow graph edges (entry B1): %s.\n" % cfg_text(succ)
        if kind == "back":
            return nat(r, pre + "How many back edges does it have?", len(bes), "An edge a → b with b dominating a.")
        a, b = r.choice(bes)
        return nat(r, pre + "How many nodes are in the natural loop of the back edge %s → %s?" % (a, b), len(natural_loop(succ, a, b)), "Header plus nodes reaching the tail without passing the header.")
    if kind == "motion":
        return nat(r, "A loop runs %d times and computes an invariant expression in every iteration. After code motion, how many evaluations are saved?" % n, n - 1, "It is evaluated once, outside.")
    if kind == "unroll":
        k = r.choice([2, 4, 5, 8])
        return nat(r, "A loop of %d iterations is unrolled by a factor of %d. How many loop-control tests are performed?" % (n - n % k, k), (n - n % k) // k, "Iterations divided by the factor.")
    if kind == "strength":
        return nat(r, "Strength reduction replaces a multiplication in a loop of %d iterations by an addition. How many multiplications are removed?" % n, n, "One per iteration.")
    items = [("i in  for (i = 0; i < n; i++)", "an induction variable"), ("a value computed from i in every iteration as i * 4", "a strength-reduction candidate"), ("x = y * z where y and z do not change in the loop", "loop-invariant code")]
    q, a = r.choice(items)
    return mcq(r, "%s is" % q, a, [x for _, x in items if x != a] + ["dead code"], "Classify by how the value changes.")


@gen(S, CGR, "Register allocation", n=90, diff="hard", marks=2)
def c_reg(r):
    kind = r.choice(["color", "deg", "su", "spill", "cycle"])
    if kind in ("color", "deg", "spill"):
        n = r.randint(4, 6)
        nodes = list("abcdef"[:n])
        edges = [(nodes[i], nodes[j]) for i in range(n) for j in range(i + 1, n) if r.random() < 0.5]
        if len(edges) < 3:
            raise Skip()
        et = ", ".join("%s-%s" % e for e in edges)
        if kind == "color":
            return nat(r, "Variables %s have the interference edges %s. What is the minimum number of registers needed (no spilling)?" % (", ".join(nodes), et), chromatic(edges, nodes), "Chromatic number of the interference graph.")
        k = r.randint(2, 3)
        deg = {x: sum(x in e for e in edges) for x in nodes}
        if kind == "deg":
            return nat(r, "Interference edges: %s. How many variables have degree at least %d?" % (et, k), sum(v >= k for v in deg.values()), "Count the neighbours of each.")
        return yn(r, "Variables %s have the interference edges %s. Can the allocation succeed with %d registers and no spilling?" % (", ".join(nodes), et, k), chromatic(edges, nodes) <= k, "Compare the chromatic number with the register count.")
    if kind == "su":
        from content.g_cd import rand_tree, tstr
        k = r.randint(3, 7)
        t = rand_tree(r, k)
        e = tstr(t, iter("abcdefghijk"))
        return nat(r, "Using Sethi-Ullman labelling (left leaf 1, right leaf 0, equal children give +1), how many registers does %s need?" % e, su_label(t), "Label bottom-up.")
    n = r.choice([5, 7, 9, 11])
    return nat(r, "The interference graph is a cycle of %d nodes. What is the minimum number of registers (colours)?" % n, 3, "An odd cycle needs 3 colours.")
