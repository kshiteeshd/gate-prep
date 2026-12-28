"""Digital Logic - extra-depth generators for chapters whose first pool was small."""
import itertools
import math

from content.g_dl import analyse, pi_str
from content.g_dl2 import (UNI, XOR, HAZ, DEC, ENC, MFN, LAT, bits, gray)
from content.kit import *

S = "DL"


def nand(a, b): return 1 - (a & b)
def nor(a, b): return 1 - (a | b)


NETS = [("NAND(A, A)", "NOT A"), ("NAND(NAND(A, B), NAND(A, B))", "A AND B"), ("NAND(NAND(A, A), NAND(B, B))", "A OR B"),
        ("NOR(A, A)", "NOT A"), ("NOR(NOR(A, B), NOR(A, B))", "A OR B"), ("NOR(NOR(A, A), NOR(B, B))", "A AND B"),
        ("NAND(A, NAND(A, B))", "A AND NOT B"), ("NOR(A, NOR(A, B))", "A AND B' ... ")]
NETS = NETS[:7]


@gen(S, UNI, "NAND and NOR networks", n=40, diff="medium")
def u_net(r):
    kind = r.choice(["which", "eval", "sets", "cost", "xor"])
    if kind == "which":
        e, ans = r.choice(NETS)
        return mcq(r, "The network %s implements" % e, ans, [x for x in ["NOT A", "A AND B", "A OR B", "A AND NOT B", "A XOR B", "A NAND B"] if x != ans], "Evaluate the network for A, B in {0, 1}.")
    if kind == "eval":
        a, b = r.randint(0, 1), r.randint(0, 1)
        x = nand(a, b)
        return nat(r, "A = %d and B = %d feed N1 = NAND(A, B), N2 = NAND(A, N1), N3 = NAND(B, N1) and F = NAND(N2, N3). What is F?" % (a, b), nand(nand(a, x), nand(b, x)), "This network is XOR; F = A xor B.")
    if kind == "sets":
        pool = [("{AND, OR, NOT}", True), ("{NAND}", True), ("{NOR}", True), ("{AND, NOT}", True), ("{OR, NOT}", True), ("{AND, OR}", False),
                ("{XOR, NOT}", False), ("{XOR, AND, 1}", True), ("{IMPLY, 0}", True), ("{NOT}", False), ("{XOR, XNOR}", False), ("{AND, XOR}", False)]
        s, ok = r.choice(pool)
        return mcq(r, "Is the set %s functionally complete?" % s, "Yes" if ok else "No", ["No" if ok else "Yes", "Only for two variables", "Only with constants"], "A complete set must produce negation and a monotone connective, and cannot all be linear.")
    if kind == "cost":
        k, m = r.randint(2, 5), r.randint(2, 4)
        return nat(r, "An SOP has %d product terms each of %d literals. Implemented as NAND-NAND (all complemented literals are available), how many NAND gates are used?" % (k, m), k + 1, "One NAND per term and one NAND for the output.")
    return nat(r, "A 2-input XOR built from NOR gates only needs how many 2-input NOR gates?", 5, "XOR = (A + B)(AB)' realised with five NORs.")


FUNCS = [("A.B", lambda a, b, c: a & b, False), ("A + B", lambda a, b, c: a | b, False), ("A", lambda a, b, c: a, True), ("A'", lambda a, b, c: 1 - a, True),
         ("A xor B xor C", lambda a, b, c: a ^ b ^ c, True), ("MAJ(A, B, C)", lambda a, b, c: int(a + b + c >= 2), True), ("A.B + C", lambda a, b, c: (a & b) | c, False),
         ("A xor B", lambda a, b, c: a ^ b, False), ("A.B + B.C + C.A", lambda a, b, c: (a & b) | (b & c) | (c & a), True), ("A.B.C", lambda a, b, c: a & b & c, False),
         ("A.B' + A'.B.C + A'.B'.C'", lambda a, b, c: (a & (1 - b)) | ((1 - a) & b & c) | ((1 - a) & (1 - b) & (1 - c)), None)]


def selfdual(f):
    return all(f(*v) != f(*(1 - x for x in v)) for v in itertools.product([0, 1], repeat=3))


@gen(S, XOR, "Dual and self-dual", n=45, diff="medium")
def x_dual(r):
    kind = r.choice(["isself", "evalxor", "dualexpr", "countones", "pairs"])
    if kind == "isself":
        e, f, _ = r.choice(FUNCS)
        sd = selfdual(f)
        return mcq(r, "Is the function F = %s (of A, B, C) self-dual?" % e, "Yes" if sd else "No", ["No" if sd else "Yes", "Only when A = B", "Cannot be determined"], "A function is self-dual when f(x') = f(x)' for every input.")
    if kind == "evalxor":
        k = r.randint(3, 8)
        v = [r.randint(0, 1) for _ in range(k)]
        return nat(r, "Evaluate %s." % " xor ".join(map(str, v)), sum(v) % 2, "XOR is 1 when the number of 1s is odd: %d ones." % sum(v))
    if kind == "dualexpr":
        t = r.choice([("A.B + C", "(A + B).C"), ("A.B + A'.C", "(A + B).(A' + C)"), ("A + B.C", "A.(B + C)"), ("A.B.C + D", "(A + B + C).D"), ("(A + B).(C + D)", "A.B + C.D"), ("A.B + C.D", "(A + B).(C + D)")])
        wrong = [x[1] for x in [("A.B + C", "(A + B).C"), ("A + B.C", "A.(B + C)"), ("A.B + C.D", "(A + B).(C + D)")] if x[1] != t[1]]
        return mcq(r, "The dual of the expression %s is" % t[0], t[1], wrong + ["(A'.B').C'"], "Swap AND with OR and keep the literals.")
    if kind == "countones":
        n = r.randint(3, 7)
        return nat(r, "For the %d-variable function F = XNOR chain (A1 xnor A2 xnor ... xnor A%d, equal to the complement of the XOR of all inputs when n is odd and the XOR when n is even), for how many input rows is F = 1?" % (n, n), 2 ** (n - 1), "Parity splits the rows in half.")
    n = r.randint(2, 6)
    return nat(r, "A self-dual function of %d variables has how many complementary row pairs (x, x') on which it takes opposite values?" % n, 2 ** (n - 1), "There are 2^n / 2 pairs.")


@gen(S, HAZ, "Factoring and hazards", n=40, diff="medium", marks=2)
def h_fac(r):
    kind = r.choice(["factor", "levels", "allpi", "delay", "dist"])
    if kind == "factor":
        k = r.randint(2, 6)
        return nat(r, "F = AB1 + AB2 + ... + AB%d (a common factor A and %d other variables). How many literals are saved by factoring it as A(B1 + ... + B%d)?" % (k, k, k), 2 * k - (k + 1), "SOP has 2k literals; the factored form has k + 1.")
    if kind == "levels":
        k = r.randint(2, 4)
        return mcq(r, "Compared with a two-level SOP circuit, a factored multi-level circuit usually has", "fewer literals but more delay", ["more literals and less delay", "the same cost", "no hazards", "fewer levels"], "Factoring shares logic but adds levels.")
    if kind == "allpi":
        n = r.choice([3, 4])
        mt = sorted(r.sample(range(2 ** n), r.randint(4, 2 ** n - 3)))
        pis = analyse(mt, n)[0]
        return nat(r, "A hazard-free two-level SOP for F(%s) = Sigma m(%s) includes every prime implicant. How many product terms does it have?" % (",".join("ABCD"[:n]), ", ".join(map(str, mt))), len(pis), "PIs: %s." % ", ".join(pi_str(p, n) for p in pis))
    if kind == "delay":
        d1, d2 = r.choice([1, 2, 3]), r.choice([1, 2, 3])
        return nat(r, "In a two-level AND-OR circuit, AND gates have delay %d ns and the OR gate %d ns. What is the propagation delay in ns?" % (d1, d2), d1 + d2, "The path crosses one AND and one OR.")
    return mcq(r, "A static-0 hazard occurs in a", "two-level OR-AND (POS) circuit", ["two-level AND-OR circuit only", "flip-flop", "decoder with enable only"], "It is the dual of the static-1 hazard.")


def dec_count(n, k):
    return 1 if n <= k else 2 ** (n - k) + dec_count(n - k, k)


@gen(S, DEC, "Decoder construction", n=45, diff="medium")
def d_cons(r):
    kind = r.choice(["cascade", "gates", "inverters", "nand", "bcd", "seg"])
    if kind == "cascade":
        n, k = r.choice([(5, 3), (6, 3), (6, 2), (4, 2), (8, 3), (7, 3), (9, 3)])
        return nat(r, "How many %d-to-%d decoders (each with an enable input) are needed to build a %d-to-%d decoder?" % (k, 2 ** k, n, 2 ** n), dec_count(n, k), "Last level 2^(n-k) decoders plus the decoders that generate their enables.")
    if kind == "gates":
        n = r.randint(2, 5)
        return nat(r, "A %d-to-%d decoder is built from AND gates with all inputs and their complements available. How many AND gates are needed?" % (n, 2 ** n), 2 ** n, "One AND gate per output.")
    if kind == "inverters":
        n = r.randint(2, 6)
        return nat(r, "An %d-to-%d decoder is built with AND gates; how many inverters are needed to supply the complemented inputs?" % (n, 2 ** n), n, "One per input.")
    if kind == "nand":
        n = r.randint(2, 4)
        return mcq(r, "A decoder built from NAND gates instead of AND gates has outputs that are", "active low", ["active high", "always 0", "always 1"], "A NAND output is 0 for the selected line.")
    if kind == "bcd":
        return nat(r, "A BCD-to-decimal decoder takes 4 inputs and has 10 outputs. How many of the 16 input codes activate no output?", 6, "Codes 1010 to 1111.")
    return nat(r, "A BCD-to-seven-segment decoder drives 7 outputs from a 4-bit input. How many input combinations are don't-cares?", 6, "The six invalid BCD codes.")


@gen(S, ENC, "Code conversion", n=45, diff="easy")
def e_code(r):
    kind = r.choice(["gray", "ungray", "valid", "octal", "dec2bcd", "dist"])
    n = r.randint(3, 8)
    v = r.randint(2 ** (n - 1), 2 ** n - 1)
    if kind == "gray":
        return mcq(r, "Binary %s in Gray code is" % bits(v, n), bits(gray(v), n), [bits(gray(v) ^ 1, n), bits(v ^ (v >> 2), n), bits(v, n)[::-1], bits(~v, n)], "g = b xor (b >> 1).")
    if kind == "ungray":
        g = gray(v)
        return mcq(r, "Gray code %s in binary is" % bits(g, n), bits(v, n), [bits(g, n), bits(v ^ 1, n), bits(gray(g), n), bits(v + 1, n)], "XOR the previous binary bit with the current Gray bit.")
    if kind == "valid":
        k = r.randint(2, 6)
        return nat(r, "A simple (non-priority) %d-to-%d encoder assumes exactly one input is 1. Of its %d possible input combinations, how many are valid?" % (2 ** k, k, 2 ** (2 ** k)), 2 ** k, "One for each active line.")
    if kind == "octal":
        d = r.randint(0, 7)
        return mcq(r, "An octal-to-binary encoder has only input D%d active. The outputs A2 A1 A0 are" % d, bits(d, 3), [bits(7 - d, 3), bits((d + 1) % 8, 3), bits(d ^ 4, 3), bits(d ^ 1, 3)], "The output is the index in binary.")
    if kind == "dec2bcd":
        d = r.randint(0, 9)
        return mcq(r, "A decimal-to-BCD encoder with only input %d active outputs" % d, bits(d, 4), [bits(d + 1, 4), bits(d + 3, 4), bits(9 - d, 4), bits(d ^ 8, 4)], "BCD is the plain binary value of the digit.")
    k = r.randint(3, 9)
    return nat(r, "How many 2-input XOR gates convert a %d-bit Gray code back to binary?" % k, k - 1, "The MSB is copied; the others each need one XOR.")


@gen(S, MFN, "Mux data inputs", n=45, diff="medium", marks=2)
def f_data(r):
    kind = r.choice(["four", "two", "eight"])
    if kind == "four":
        n = 4
        mt = sorted(r.sample(range(16), r.randint(4, 10)))
        i = r.randrange(8)
        a, b = 2 * i in mt, 2 * i + 1 in mt
        ans = {(0, 0): "0", (1, 1): "1", (0, 1): "D", (1, 0): "D'"}[(a, b)]
        return mcq(r, "F(A,B,C,D) = Sigma m(%s) is implemented on an 8:1 multiplexer with A, B, C on the select lines (A is the MSB) and D on the data lines. Data input I%d is" % (", ".join(map(str, mt)), i), ans, [x for x in ["0", "1", "D", "D'"] if x != ans], "Rows %d and %d determine the input." % (2 * i, 2 * i + 1))
    if kind == "two":
        mt = r.choice([[1], [2], [0, 3], [1, 2], [0], [3], [0, 1, 3], [1, 2, 3]])
        sets = {tuple(m): m for m in [mt]}
        i0 = ("0" if 0 not in mt and 1 not in mt else "1" if 0 in mt and 1 in mt else "B" if 1 in mt else "B'")
        i1 = ("0" if 2 not in mt and 3 not in mt else "1" if 2 in mt and 3 in mt else "B" if 3 in mt else "B'")
        return mcq(r, "F(A,B) = Sigma m(%s) is implemented with a 2:1 multiplexer whose select line is A and whose data inputs are I0 (A = 0) and I1 (A = 1). Give (I0, I1)." % ", ".join(map(str, mt)), "(%s, %s)" % (i0, i1),
                   ["(%s, %s)" % (x, y) for x, y in [("0", "1"), ("B", "B'"), ("B'", "B"), ("1", "0"), ("B", "1"), ("0", "B")] if (x, y) != (i0, i1)], "Cofactors of F with respect to A.")
    k = r.randint(3, 6)
    return nat(r, "Using n - 1 variables on the select lines, a %d-variable function needs a multiplexer with how many data inputs?" % k, 2 ** (k - 1), "2^(k - 1).")


@gen(S, LAT, "Latch simulation", n=45, diff="medium")
def l_sim(r):
    kind = r.choice(["dff", "dlatch", "nandsr", "gates", "ms"])
    if kind == "dff":
        ds = [r.randint(0, 1) for _ in range(r.randint(3, 6))]
        q = r.randint(0, 1)
        return nat(r, "A positive-edge D flip-flop starts with Q = %d. At successive rising edges D = %s. What is Q after the last edge?" % (q, ",".join(map(str, ds))), ds[-1], "Q takes the value of D at each edge.")
    if kind == "dlatch":
        seq = [(r.randint(0, 1), r.randint(0, 1)) for _ in range(r.randint(3, 6))]
        q = r.randint(0, 1)
        for e, d in seq:
            if e:
                q = d
        return nat(r, "A D latch (transparent when E = 1) starts with Q = 0. The (E, D) pairs applied in order are %s. What is the final Q?" % ", ".join("(%d,%d)" % x for x in seq), q if any(e for e, _ in seq) else 0, "Q follows D while E = 1 and holds when E = 0.")
    if kind == "nandsr":
        sb, rb = r.choice([(0, 1), (1, 0), (1, 1)])
        q = r.randint(0, 1)
        qn = 1 if sb == 0 else 0 if rb == 0 else q
        return nat(r, "A NAND-based SR latch has active-low inputs S' = %d and R' = %d and current Q = %d. What is the next Q?" % (sb, rb, q), qn, "S' = 0 sets, R' = 0 resets, 11 holds.")
    if kind == "gates":
        return nat(r, "How many 2-input NAND gates form a gated (clocked) SR latch?", 4, "Two input-steering NANDs plus the two cross-coupled NANDs.")
    return mcq(r, "A master-slave D flip-flop is built from", "two D latches with opposite enables", ["two flip-flops", "one latch only", "a counter"], "The master is transparent when the clock is low, the slave when it is high.")
