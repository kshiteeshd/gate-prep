"""Digital Logic (6 modules x 5 chapters) - generators written for the new chapters."""
import itertools
import math
import struct

from content.g_dl import analyse, covers, lits, pi_str, prime_implicants, to_base
from content.kit import *

S = "DL"
T = ["Positional Number Systems and Base Conversion", "Binary Arithmetic and Complements", "Signed Number Representations",
     "Binary Codes and Error Detection", "Floating-Point Representation",
     "Logic Gates and Truth Tables", "Boolean Postulates and Theorems", "Canonical Forms and Standard Forms",
     "Universal Gates and Functional Completeness", "XOR, Duality and Counting Functions",
     "Karnaugh Maps", "Don't Cares and Product-of-Sums Minimisation", "Prime Implicants and Essential Prime Implicants",
     "Quine-McCluskey Method", "Multi-Level Logic, Cost and Hazards",
     "Half and Full Adders", "Ripple-Carry and Carry-Lookahead Adders", "Subtractors and Overflow",
     "Comparators, Parity and Multipliers", "Gate Delay and Combinational Timing",
     "Multiplexers", "Decoders and Demultiplexers", "Encoders and Priority Encoders",
     "Implementing Functions with MUX and Decoders", "ROM, PLA and PAL",
     "Latches and SR/D Flip-Flops", "JK and T Flip-Flops and Conversions", "Registers and Shift Registers",
     "Counters", "State Machines and Sequential Timing"]
(POS, BAR, SGN, COD, FLT, GAT, THM, CAN, UNI, XOR, KMP, DCP, PIE, QMC, HAZ, ADD, CLA, SUB, CMP, TIM,
 MUX, DEC, ENC, MFN, ROM, LAT, JKT, REG, CNT, FSM) = T


def bits(v, n):
    return format(v & (2 ** n - 1), "0%db" % n)


def mcq3(r, text, right, wrong, expl):
    return mcq(r, text, right, wrong, expl)


# ------------------------------------------------------------------ module 1
@gen(S, POS, "Number systems", n=40, diff="easy")
def p_systems(r):
    kind = r.choice(["maxval", "digits", "group", "unknownbase", "hexoct", "frac", "radixcount"])
    if kind == "maxval":
        b, n = r.choice([2, 8, 16, 3, 5]), r.randint(2, 6)
        return nat(r, "What is the largest decimal value that an %d-digit number in base %d can hold?" % (n, b), b ** n - 1, "r^n - 1 = %d." % (b ** n - 1))
    if kind == "digits":
        v, b = r.randint(100, 5000), r.choice([2, 8, 16])
        d = len(to_base(v, b))
        return nat(r, "How many digits does the decimal number %d need in base %d?" % (v, b), d, "%d in base %d is %s, which has %d digits." % (v, b, to_base(v, b), d))
    if kind == "group":
        v = r.randint(64, 4000)
        return mcq(r, "(%s) in base 2 is written in base 16 as" % to_base(v, 2), to_base(v, 16), [to_base(v + k, 16) for k in (1, -1, 16, 2)], "Group the bits in fours from the right: %s." % to_base(v, 16))
    if kind == "unknownbase":
        b = r.randint(4, 9)
        d1, d2 = r.randint(1, b - 1), r.randint(0, b - 1)
        val = d1 * b + d2
        return nat(r, "In base b the number (%d%d) equals %d in decimal. Find b." % (d1, d2, val), b, "%d b + %d = %d gives b = %d." % (d1, d2, val, b))
    if kind == "hexoct":
        v = r.randint(64, 4000)
        return mcq(r, "The hexadecimal number %s equals which octal number?" % to_base(v, 16), to_base(v, 8), [to_base(v + k, 8) for k in (1, -1, 8, 2)], "Both equal %d in decimal." % v)
    if kind == "frac":
        k, d = r.randint(1, 7), r.choice([8, 16, 32])
        x = k / d
        s = ""
        t = x
        while t:
            t *= 2
            s += str(int(t))
            t -= int(t)
        return mcq(r, "The decimal fraction %s in binary is" % fmt(x), "0." + s, ["0." + s[::-1], "0." + s + "1", "0.1" + s, "0." + "".join("1" if c == "0" else "0" for c in s)], "Repeated multiplication by 2 gives %s." % s)
    k = r.randint(3, 9)
    return nat(r, "How many distinct values can %d octal digits represent?" % k, 8 ** k, "8^%d." % k)


@gen(S, BAR, "Binary arithmetic", n=45, diff="easy")
def p_barith(r):
    kind = r.choice(["add", "comp1", "comp2", "sub", "hexadd", "carry", "short"])
    n = r.choice([4, 5, 6, 8])
    a, b = r.randint(1, 2 ** n - 1), r.randint(1, 2 ** n - 1)
    if kind == "add":
        return mcq(r, "Add %s and %s (binary)." % (bits(a, n), bits(b, n)), bin(a + b)[2:], [bin(a + b + k)[2:] for k in (1, -1, 2, -2)], "%d + %d = %d." % (a, b, a + b))
    if kind == "comp1":
        return mcq(r, "What is the %d-bit 1's complement of %s?" % (n, bits(a, n)), bits(~a, n), [bits(-a, n), bits(a, n)[::-1], bits(a + 1, n), bits(~a ^ 1, n)], "Flip every bit.")
    if kind == "comp2":
        return mcq(r, "What is the %d-bit 2's complement of %s?" % (n, bits(a, n)), bits(-a, n), [bits(~a, n), bits(a, n)[::-1], bits(a + 1, n), bits(-a + 1, n)], "Flip every bit and add 1.")
    if kind == "sub":
        if a < b:
            a, b = b, a
        res = (a + ((~b + 1) & (2 ** n - 1))) & (2 ** n - 1)
        return mcq(r, "Using %d-bit 2's complement addition, %s - %s equals" % (n, bits(a, n), bits(b, n)), bits(res, n), [bits(res + 1, n), bits(a + b, n), bits(b - a, n), bits(res ^ 1, n)], "%d - %d = %d." % (a, b, a - b))
    if kind == "hexadd":
        x, y = r.randint(16, 255), r.randint(16, 255)
        return mcq(r, "Add the hexadecimal numbers %X and %X." % (x, y), format(x + y, "X"), [format(x + y + k, "X") for k in (1, -1, 16, -16)], "%d + %d = %d." % (x, y, x + y))
    if kind == "carry":
        a, b = r.randint(2 ** (n - 1), 2 ** n - 1), r.randint(2 ** (n - 1), 2 ** n - 1)
        return nat(r, "Adding the unsigned %d-bit numbers %s and %s, what is the carry out of the top bit?" % (n, bits(a, n), bits(b, n)), int(a + b >= 2 ** n), "The sum is %d, %s 2^%d." % (a + b, ">=" if a + b >= 2 ** n else "<", n))
    return nat(r, "The 2's complement of an %d-bit number N is %d (as an unsigned value). What is N?" % (n, (-a) & (2 ** n - 1)), a, "2's complement of the 2's complement is N.")


@gen(S, SGN, "Overflow and ranges", n=45, diff="medium")
def p_signed(r):
    kind = r.choice(["rangesm", "range1", "ovfhw", "extend", "negate", "count"])
    n = r.choice([4, 5, 6, 7, 8, 12, 16])
    lo, hi = -2 ** (n - 1), 2 ** (n - 1) - 1
    if kind == "rangesm":
        return nat(r, "What is the largest positive integer in %d-bit sign-magnitude representation?" % n, 2 ** (n - 1) - 1, "The magnitude has %d bits." % (n - 1))
    if kind == "range1":
        return nat(r, "How many distinct integer values can an %d-bit 1's complement number represent?" % n, 2 ** n - 1, "2^n patterns but +0 and -0 coincide.")
    if kind == "ovfhw":
        a, b = r.randint(lo, hi), r.randint(lo, hi)
        s = (a & (2 ** n - 1)) + (b & (2 ** n - 1))
        cin = ((a & (2 ** (n - 1) - 1)) + (b & (2 ** (n - 1) - 1))) >> (n - 1)
        cout = s >> n
        return nat(r, "Two %d-bit 2's complement numbers (%d and %d) are added. Is signed overflow detected by C_in xor C_out of the sign bit? Answer 1 if overflow occurs, else 0." % (n, a, b), cin ^ cout, "Carry into the sign bit = %d, carry out = %d; true sum %d." % (cin, cout, a + b))
    if kind == "extend":
        v = r.randint(lo, -1)
        return mcq(r, "The %d-bit 2's complement number %s is sign-extended to %d bits. The result is" % (n, bits(v, n), n + 4), bits(v, n + 4), [bits(abs(v), n + 4), "0000" + bits(v, n), bits(v, n) + "0000", bits(~v, n + 4)], "Copy the sign bit into the new positions.")
    if kind == "negate":
        return nat(r, "In %d-bit 2's complement, negating the most negative number %d gives which decimal value?" % (n, lo), lo, "-(-2^(n-1)) = 2^(n-1) does not fit, so the result stays %d." % lo)
    v = r.randint(lo, hi)
    return nat(r, "A %d-bit 2's complement number holds %d. What is the decimal value of the same pattern read as unsigned?" % (n, v), v & (2 ** n - 1), "Add 2^%d when the value is negative." % n)


def gray(x):
    return x ^ (x >> 1)


@gen(S, COD, "Codes", n=45, diff="easy")
def p_codes(r):
    kind = r.choice(["bcdadd", "excess3", "gray", "ungray", "ham", "parity", "dist", "bcdbits", "selfc"])
    if kind == "bcdadd":
        a, b = r.randint(5, 9), r.randint(5, 9)
        return nat(r, "Two BCD digits %d and %d are added by a binary adder. By what value must the binary sum be corrected?" % (a, b), 6, "The sum %d exceeds 9, so add 6." % (a + b))
    if kind == "excess3":
        d = r.randint(0, 9)
        return mcq(r, "Excess-3 code of decimal digit %d is" % d, bits(d + 3, 4), [bits(d, 4), bits(d + 2, 4), bits(d + 4, 4), bits(9 - d, 4)], "Add 3 to the digit.")
    if kind == "gray":
        v = r.randint(8, 255)
        return mcq(r, "Gray code of binary %s is" % bin(v)[2:], bin(gray(v))[2:], [bin(gray(v) ^ 1)[2:], bin(v ^ (v >> 2))[2:], bin(v)[2:][::-1], bin(~v & (2 ** v.bit_length() - 1))[2:]], "g = b xor (b >> 1).")
    if kind == "ungray":
        v = r.randint(8, 255)
        g = gray(v)
        return mcq(r, "Gray code %s corresponds to binary" % bin(g)[2:], bin(v)[2:], [bin(g)[2:], bin(v ^ 1)[2:], bin(gray(g))[2:], bin(v + 1)[2:]], "Each binary bit is the XOR of the previous binary bit with the current Gray bit.")
    if kind == "ham":
        d = r.randint(4, 120)
        rr = next(k for k in range(1, 12) if 2 ** k >= d + k + 1)
        return nat(r, "A single-error-correcting Hamming code protects %d data bits. How many parity bits are needed?" % d, rr, "Smallest r with 2^r >= %d + r + 1." % d)
    if kind == "parity":
        k = r.randint(4, 10)
        w = [r.randint(0, 1) for _ in range(k)]
        return nat(r, "An even parity bit is appended to the data %s. What is the parity bit?" % "".join(map(str, w)), sum(w) % 2, "The data has %d ones." % sum(w))
    if kind == "dist":
        d = r.randint(2, 9)
        return nat(r, "A code has minimum Hamming distance %d. How many bit errors can it always correct?" % d, (d - 1) // 2, "floor((d - 1)/2).")
    if kind == "bcdbits":
        n = r.randint(100, 99999)
        return nat(r, "How many bits are needed to store the decimal number %d in BCD?" % n, 4 * len(str(n)), "4 bits per digit.")
    n = r.randint(3, 8)
    return nat(r, "How many of the 16 four-bit patterns are invalid in BCD?", 6, "1010 to 1111.")


@gen(S, FLT, "Special values", n=45, diff="medium", marks=2)
def p_float(r):
    kind = r.choice(["nan", "bias", "inf", "total", "denorm", "decode", "sign"])
    if kind == "nan":
        e, f = r.choice([(8, 23), (11, 52), (5, 10)])
        return nat(r, "An IEEE-style format has %d exponent bits and %d fraction bits. How many bit patterns represent NaN?" % (e, f), 2 * (2 ** f - 1), "Exponent all ones, fraction non-zero, two signs: 2(2^f - 1).")
    if kind == "bias":
        e = r.randint(4, 11)
        return nat(r, "An IEEE-style format uses %d exponent bits. What is its bias?" % e, 2 ** (e - 1) - 1, "Bias is 2^(e-1) - 1.")
    if kind == "inf":
        return mcq(r, "In IEEE 754 single precision, an exponent field of all ones with a zero fraction represents", "infinity", ["zero", "NaN", "a denormal number", "the largest finite value"], "All ones with a zero fraction is infinity.")
    if kind == "total":
        e, f = r.choice([(8, 23), (5, 10), (11, 52)])
        return nat(r, "A format has 1 sign bit, %d exponent bits and %d fraction bits. How many bits does it use?" % (e, f), 1 + e + f, "Sum of the fields.")
    if kind == "denorm":
        return nat(r, "What is the unbiased exponent used for denormal numbers in IEEE 754 single precision?", -126, "Denormals use exponent 1 - bias = -126.")
    if kind == "decode":
        s, E, F = r.randint(0, 1), r.randint(100, 150), r.randint(0, 7)
        h = (s << 31) | (E << 23) | (F << 20)
        x = struct.unpack(">f", struct.pack(">I", h))[0]
        return nat(r, "Decode the single-precision word 0x%08X. Give the decimal value (up to 4 decimals)." % h, round(x, 4) if abs(x) < 1e6 else x, "sign %d, exponent %d - 127 = %d, fraction %d/8." % (s, E, E - 127, F), tol=abs(x) * 1e-4 if abs(x) >= 1 else 0.0005)
    x = r.randint(2, 300) / 4
    h = struct.unpack(">I", struct.pack(">f", x))[0]
    return nat(r, "The single-precision number %s has exponent field (decimal)?" % fmt(x), (h >> 23) & 255, "True exponent plus 127.")


# ------------------------------------------------------------------ module 2
def evalnet(r):
    names = "ABC"
    ops = [("AND", lambda a, b: a & b), ("OR", lambda a, b: a | b), ("XOR", lambda a, b: a ^ b), ("NAND", lambda a, b: 1 - (a & b)), ("NOR", lambda a, b: 1 - (a | b))]
    (n1, f1), (n2, f2), (n3, f3) = r.sample(ops, 3)
    a, b, c = (r.randint(0, 1) for _ in range(3))
    x = f1(a, b)
    y = f2(x, c)
    z = f3(y, a)
    return n1, n2, n3, a, b, c, z


@gen(S, GAT, "Truth tables", n=45, diff="easy")
def g_tt(r):
    kind = r.choice(["rows", "nfun", "xor", "tree", "eval", "ones"])
    n = r.randint(2, 8)
    if kind == "rows":
        return nat(r, "How many rows does the truth table of a function of %d variables have?" % n, 2 ** n, "2^n.")
    if kind == "nfun":
        n = r.randint(1, 4)
        return nat(r, "How many different Boolean functions of %d variables exist?" % n, 2 ** (2 ** n), "2^(2^n).")
    if kind == "xor":
        return nat(r, "An %d-input XOR gate outputs 1 for how many of its input combinations?" % n, 2 ** (n - 1), "Odd parity covers half the rows.")
    if kind == "tree":
        k = r.randint(3, 20)
        return nat(r, "How many 2-input gates are needed to build a %d-input AND gate?" % k, k - 1, "A k-input gate is a tree of k - 1 two-input gates.")
    if kind == "eval":
        n1, n2, n3, a, b, c, z = evalnet(r)
        return nat(r, "Gate 1 = %s(A, B); gate 2 = %s(gate 1, C); output = %s(gate 2, A). With A = %d, B = %d, C = %d what is the output?" % (n1, n2, n3, a, b, c), z, "Evaluate the gates in order.")
    k = r.randint(2, 6)
    return nat(r, "A %d-input NAND gate outputs 0 for how many of the %d input combinations?" % (k, 2 ** k), 1, "Only the all-ones input gives 0.")


@gen(S, THM, "Simplification", n=40, diff="medium")
def g_simp(r):
    cases = [("A + AB", "A"), ("A(A + B)", "A"), ("A + A'B", "A + B"), ("A(A' + B)", "AB"), ("AB + AB'", "A"), ("(A + B)(A + B')", "A"),
             ("AB + A'C + BC", "AB + A'C"), ("(A + B)(A' + C)(B + C)", "(A + B)(A' + C)"), ("A + A'B + A'B'C", "A + B + C"), ("(A + B)(A + C)", "A + BC"),
             ("A'B + AB' + AB", "A + B"), ("AB + A'B' + AB'", "A' + B")]
    e, s = r.choice(cases)
    wr = [c[1] for c in cases if c[1] != s]
    kind = r.choice(["simp", "dm", "dual", "lit"])
    if kind == "simp":
        return mcq(r, "Simplify %s." % e, s, r.sample(wr, 3), "Apply absorption, redundancy, consensus or distribution.")
    if kind == "dm":
        k = r.randint(2, 5)
        return mcq(r, "By De Morgan's law the complement of A1 + A2 + ... + A%d is" % k, "A1'.A2'. ... .A%d'" % k, ["A1' + A2' + ... + A%d'" % k, "A1.A2. ... .A%d" % k, "(A1.A2. ... .A%d)'" % k + "'", "A1 + A2 + ... + A%d" % k], "Complement each variable and swap OR with AND.")
    if kind == "dual":
        return mcq(r, "The dual of the identity A + A'B = A + B is", "A(A' + B) = AB", ["A.A'B = AB", "A + A'B = AB", "A(A + B) = AB", "A' + AB' = A' + B'"], "Swap AND with OR; keep the variables.")
    return nat(r, "How many literals does the simplified form of %s have?" % e, sum(ch.isalpha() for ch in s), "Simplified: %s." % s)


@gen(S, CAN, "Canonical forms", n=45, diff="easy")
def g_canon(r):
    kind = r.choice(["maxterms", "cover", "index", "convert", "complement", "expand"])
    n = r.randint(3, 5)
    if kind == "maxterms":
        m = r.randint(1, 2 ** n - 1)
        return nat(r, "A function of %d variables has %d minterms. How many maxterms does it have?" % (n, m), 2 ** n - m, "Total 2^n minus the minterms.")
    if kind == "cover":
        k = r.randint(1, n)
        return nat(r, "In a function of %d variables a product term has %d literals. How many minterms does it cover?" % (n, k), 2 ** (n - k), "2^(n - k).")
    if kind == "index":
        i = r.randint(0, 2 ** n - 1)
        v = "ABCDE"[:n]
        mt = "".join(v[j] + ("" if (i >> (n - 1 - j)) & 1 else "'") for j in range(n))
        return nat(r, "Over variables %s (A is the MSB) the minterm %s is m_i. What is i?" % (v, mt), i, "Read 1 for a plain variable and 0 for a complemented one.")
    if kind == "convert":
        ms = sorted(r.sample(range(8), r.randint(2, 6)))
        return mcq(r, "F(A,B,C) = Sigma m(%s). Expressed as a product of maxterms it is" % ", ".join(map(str, ms)), "Pi M(%s)" % ", ".join(str(i) for i in range(8) if i not in ms),
                   ["Pi M(%s)" % ", ".join(map(str, ms)), "Pi M(%s)" % ", ".join(str(7 - i) for i in ms), "Sigma M(%s)" % ", ".join(str(i) for i in range(8) if i not in ms), "Pi m(%s)" % ", ".join(str(i) for i in range(8) if i not in ms)], "The maxterms are the rows where F = 0.")
    if kind == "complement":
        ms = sorted(r.sample(range(16), r.randint(3, 12)))
        return nat(r, "F(A,B,C,D) = Sigma m(%s). How many minterms does F' have?" % ", ".join(map(str, ms)), 16 - len(ms), "16 minus the minterms of F.")
    k = r.randint(1, 3)
    return nat(r, "The product term AB over the variables A, B, C, D is expanded into canonical minterms. How many minterms does it give?", 4, "Missing variables C and D give 2^2 = 4.")


@gen(S, UNI, "Universal gates", n=45, diff="medium")
def g_uni(r):
    kind = r.choice(["nand", "complete", "sop", "count", "nor"])
    if kind == "nand":
        g = r.choice([("NOT", 1), ("AND", 2), ("OR", 3), ("XOR", 4), ("XNOR", 5)])
        return nat(r, "Minimum number of 2-input NAND gates needed to build a 2-input %s gate?" % g[0], g[1], "Standard construction.")
    if kind == "complete":
        s = r.choice([("{NAND}", True), ("{NOR}", True), ("{AND, NOT}", True), ("{OR, NOT}", True), ("{AND, OR}", False), ("{XOR}", False), ("{AND, XOR}", False), ("{NOT}", False)])
        return mcq(r, "The gate set %s is" % s[0], "functionally complete" if s[1] else "not functionally complete", ["not functionally complete" if s[1] else "functionally complete", "complete only with 0 and 1", "complete only for 3 variables"], "A complete set must produce NOT with AND or OR.")
    if kind == "sop":
        k = r.randint(2, 6)
        return nat(r, "An SOP with %d product terms (each with at least 2 literals) is implemented as a NAND-NAND network, ignoring input inverters. How many NAND gates are used?" % k, k + 1, "One NAND per term plus the output NAND.")
    if kind == "count":
        n = r.randint(3, 9)
        return nat(r, "How many 2-input NOR gates are needed to build a NOT gate, then a %d-input OR as a tree of 2-input ORs each made of NOR plus NOT? (count NOR gates)" % n, 2 * (n - 1), "Each 2-input OR is 2 NORs; the tree has %d ORs." % (n - 1))
    return nat(r, "Minimum number of 2-input NOR gates needed to build a 2-input AND gate?", 3, "Invert both inputs (2 NORs) then NOR them.")


@gen(S, XOR, "XOR and duality", n=45, diff="medium")
def g_xor(r):
    kind = r.choice(["selfdual", "symm", "chain", "dual", "cmp0", "ones"])
    n = r.randint(2, 5)
    if kind == "selfdual":
        return nat(r, "How many self-dual Boolean functions of %d variables exist?" % n, 2 ** (2 ** (n - 1)), "One value per complementary pair of rows.")
    if kind == "symm":
        return nat(r, "How many symmetric Boolean functions of %d variables exist?" % n, 2 ** (n + 1), "Choose the output for each weight 0 to n.")
    if kind == "chain":
        k = r.randint(3, 9)
        return nat(r, "Evaluate A xor A xor A ... with %d copies of the same variable A. Answer 1 if the result is A and 0 if it is the constant 0." % k, k % 2, "Pairs cancel.")
    if kind == "dual":
        return mcq(r, "The dual of the function F = A.B + C is", "(A + B).C", ["(A' + B').C'", "A + B.C", "A.B.C", "(A.B + C)'"], "Swap AND with OR; keep the variables.")
    if kind == "cmp0":
        return nat(r, "How many Boolean functions of %d variables satisfy f(0,0,...,0) = 0?" % n, 2 ** (2 ** n - 1), "The first row is fixed at 0.")
    return nat(r, "An %d-variable function F = A1 xor A2 xor ... xor A%d is 1 on how many rows?" % (n, n), 2 ** (n - 1), "Odd parity rows.")


# ------------------------------------------------------------------ module 3
def rand_fn(r, n, lo, hi):
    return sorted(r.sample(range(2 ** n), r.randint(lo, hi)))


def min_cover(mt, n, dc=()):
    pis = [p for p in prime_implicants(sorted(set(mt) | set(dc)), n) if any(covers(p, m) for m in mt)]
    best = None
    for k in range(1, len(pis) + 1):
        for sub in itertools.combinations(pis, k):
            if all(any(covers(p, m) for p in sub) for m in mt):
                lit = sum(lits(p, n) for p in sub)
                if best is None or (k, lit) < best[:2]:
                    best = (k, lit, sub)
        if best:
            break
    glob = None
    for k in range(1, len(pis) + 1):
        for sub in itertools.combinations(pis, k):
            if all(any(covers(p, m) for p in sub) for m in mt):
                lit = sum(lits(p, n) for p in sub)
                glob = lit if glob is None else min(glob, lit)
    return best[0], glob, [pi_str(p, n) for p in best[2]]


@gen(S, KMP, "K-map reading", n=50, diff="easy")
def k_read(r):
    kind = r.choice(["litgroup", "cells", "adj", "terms", "corner", "lits"])
    n = r.randint(3, 6)
    if kind == "litgroup":
        k = r.randint(0, n - 1)
        return nat(r, "In a %d-variable K-map a group of %d adjacent ones is circled. How many literals does its product term have?" % (n, 2 ** k), n - k, "n - log2(group size).")
    if kind == "cells":
        return nat(r, "How many cells does a %d-variable K-map have?" % n, 2 ** n, "2^n.")
    if kind == "adj":
        return nat(r, "Counting wrap-around, how many cells are adjacent to a given cell of a %d-variable K-map?" % n, n, "One neighbour for each variable.")
    if kind == "corner":
        return mcq(r, "The four corner cells of a 4-variable K-map (m0, m2, m8, m10) form a group whose product term is", "B'D'", ["A'B'", "C'D'", "BD", "A'D'"], "Corners share B = 0 and D = 0.")
    mt = rand_fn(r, 4, 5, 11)
    d = "F(A,B,C,D) = Sigma m(%s)" % ", ".join(map(str, mt))
    t, l, cov = min_cover(mt, 4)
    if kind == "terms":
        return nat(r, "%s. How many product terms does a minimal SOP have?" % d, t, "One minimal cover: %s." % " + ".join(cov))
    return nat(r, "%s. What is the minimum number of literals in a SOP expression for F?" % d, l, "Minimal cover: %s." % " + ".join(cov))


@gen(S, DCP, "Product of sums", n=50, diff="hard", marks=2)
def k_pos(r):
    kind = r.choice(["dc", "dc2", "bcd", "pos", "free"])
    if kind == "dc":
        pool = list(range(16))
        r.shuffle(pool)
        mt, dc = sorted(pool[:r.randint(4, 7)]), sorted(pool[7:7 + r.randint(2, 4)])
        t, l, cov = min_cover(mt, 4, dc)
        return nat(r, "F(A,B,C,D) = Sigma m(%s) + d(%s). Using the don't-cares as needed, how many literals does a minimal SOP have?" % (", ".join(map(str, mt)), ", ".join(map(str, dc))), l, "Cover found: %s." % " + ".join(cov))
    if kind == "dc2":
        pool = list(range(16))
        r.shuffle(pool)
        mt, dc = sorted(pool[:r.randint(4, 7)]), sorted(pool[7:7 + r.randint(2, 4)])
        t, l, cov = min_cover(mt, 4, dc)
        return nat(r, "F(A,B,C,D) = Sigma m(%s) + d(%s). What is the minimum number of product terms?" % (", ".join(map(str, mt)), ", ".join(map(str, dc))), t, "Cover found: %s." % " + ".join(cov))
    if kind == "bcd":
        return nat(r, "A function of a BCD input (4 bits, digits 0 to 9) is specified for the ten valid codes only. How many don't-care input combinations are there?", 6, "16 - 10.")
    if kind == "pos":
        zs = sorted(r.sample(range(16), r.randint(3, 8)))
        ms = [i for i in range(16) if i not in zs]
        t, l, cov = min_cover(zs, 4)
        return nat(r, "F(A,B,C,D) = Pi M(%s). The minimal POS has as many sum terms as the minimal SOP of F' has product terms. How many sum terms?" % ", ".join(map(str, zs)), t, "F' = Sigma m(%s)." % ", ".join(map(str, zs)))
    return mcq(r, "In a Karnaugh map a don't-care cell should be treated as", "1 or 0, whichever gives larger groups", ["always 1", "always 0", "ignored and never grouped", "a prime implicant"], "Don't-cares are free.")


@gen(S, PIE, "Prime implicants", n=60, diff="medium")
def k_pi(r):
    n = r.choice([3, 4, 4])
    mt = rand_fn(r, n, 4, 2 ** n - 4)
    pis, ess, best, glob = analyse(mt, n)
    d = "F(%s) = Sigma m(%s)" % (",".join("ABCD"[:n]), ", ".join(map(str, mt)))
    kind = r.choice(["npi", "nepi", "isepi", "nonessential"])
    if kind == "npi":
        return nat(r, "%s. How many prime implicants does F have?" % d, len(pis), "PIs: %s." % ", ".join(pi_str(p, n) for p in pis))
    if kind == "nepi":
        return nat(r, "%s. How many essential prime implicants does F have?" % d, len(ess), "EPIs: %s." % (", ".join(pi_str(p, n) for p in ess) or "none"))
    if kind == "isepi":
        return nat(r, "%s. In how many minimal sum-of-products covers is every essential prime implicant present? Answer the number of essential prime implicants that must appear in every cover." % d, len(ess), "All EPIs appear in every minimal cover.")
    return nat(r, "%s. How many prime implicants of F are NOT essential?" % d, len(pis) - len(ess), "Total PIs %d minus EPIs %d." % (len(pis), len(ess)))


@gen(S, QMC, "Tabular method", n=45, diff="medium")
def k_qm(r):
    kind = r.choice(["groups", "merge", "dash", "npi", "chart"])
    n = r.choice([3, 4])
    mt = rand_fn(r, n, 4, 2 ** n - 3)
    if kind == "groups":
        k = r.randint(0, n)
        return nat(r, "In the Quine-McCluskey method the minterms Sigma m(%s) of a %d-variable function are grouped by the number of 1s. How many minterms have exactly %d ones?" % (", ".join(map(str, mt)), n, k), sum(1 for m in mt if bin(m).count("1") == k), "Count the binary weights.")
    if kind == "merge":
        a = r.randint(0, 2 ** n - 1)
        bit = r.randrange(n)
        b = a ^ (1 << bit)
        s = "".join("-" if i == (n - 1 - bit) else format(a, "0%db" % n)[i] for i in range(n))
        return mcq(r, "In the QM method the implicants %s and %s are combined. The result is" % (format(a, "0%db" % n), format(b, "0%db" % n)), s, [format(a, "0%db" % n), s.replace("-", "0"), s.replace("-", "1"), "-" + s[1:] if s[0] != "-" else s[:-1] + "-"], "They differ in one bit; replace it with a dash.")
    if kind == "dash":
        k = r.randint(1, n - 1)
        return nat(r, "An implicant of an %d-variable function has %d dashes. How many minterms does it cover?" % (n, k), 2 ** k, "2^(number of dashes).")
    pis = prime_implicants(mt, n)
    if kind == "npi":
        return nat(r, "Sigma m(%s) over %d variables is minimised by the tabular method. How many prime implicants are found?" % (", ".join(map(str, mt)), n), len(pis), "Terms that cannot be merged further.")
    return nat(r, "In the prime-implicant chart of Sigma m(%s) (%d variables), how many columns are there?" % (", ".join(map(str, mt)), n), len(mt), "One column per minterm.")


@gen(S, HAZ, "Hazards and cost", n=40, diff="medium")
def k_haz(r):
    kind = r.choice(["lit", "inputs", "hazard", "levels", "cover"])
    if kind == "lit":
        a, b = r.randint(2, 4), r.randint(2, 4)
        return nat(r, "The expression (x1 + ... + x%d)(y1 + ... + y%d) is expanded into a sum of products. How many literals does the expanded SOP have?" % (a, b), 2 * a * b, "%d x %d products with 2 literals each." % (a, b))
    if kind == "inputs":
        k, m = r.randint(2, 6), r.randint(2, 4)
        return nat(r, "An SOP has %d product terms of %d literals each. Implemented as AND-OR, how many gate inputs (all gates) are used?" % (k, m), k * m + k, "AND gate inputs %d plus OR gate inputs %d." % (k * m, k))
    if kind == "hazard":
        return mcq(r, "A static-1 hazard in a two-level AND-OR circuit is removed by adding", "a redundant (consensus) product term", ["an extra inverter at the output", "a slower clock", "a flip-flop at the output"], "The extra term covers the adjacent ones.")
    if kind == "levels":
        return nat(r, "How many levels of gates does a two-level AND-OR circuit have (inputs and their complements are available)?", 2, "AND level and OR level.")
    return mcq(r, "For F = AB + A'C, the term that removes the static-1 hazard is", "BC", ["AC", "A'B", "B'C"], "The consensus term of AB and A'C.")


# ------------------------------------------------------------------ module 4
@gen(S, ADD, "Half and full adders", n=45, diff="easy")
def a_fa(r):
    kind = r.choice(["gates", "rows", "sumcarry", "count", "width", "nand"])
    n = r.randint(4, 64)
    if kind == "gates":
        return nat(r, "A full adder is built from two half adders and one OR gate (each half adder is an XOR and an AND). How many 2-input gates are used?", 5, "2 + 2 + 1.")
    if kind == "rows":
        return nat(r, "For how many of the 8 input combinations of a full adder is the carry out 1?", 4, "Majority function.")
    if kind == "sumcarry":
        a, b, c = (r.randint(0, 1) for _ in range(3))
        s = a + b + c
        return mcq(r, "A full adder has inputs A = %d, B = %d, Cin = %d. The outputs (Cout, Sum) are" % (a, b, c), "(%d, %d)" % (s // 2, s % 2), ["(%d, %d)" % ((s + 1) // 2 % 2, (s + 1) % 2), "(%d, %d)" % (s % 2, s // 2) if s % 2 != s // 2 else "(1, 1)", "(0, 0)", "(1, 0)" if (s // 2, s % 2) != (1, 0) else "(0, 1)"], "The three inputs add to %d." % s)
    if kind == "count":
        return nat(r, "How many full adders are needed to build an %d-bit ripple-carry adder with a carry-in?" % n, n, "One per bit.")
    if kind == "width":
        return nat(r, "Two unsigned %d-bit numbers are added. How many bits does the sum need in the worst case?" % n, n + 1, "A carry out is possible.")
    return nat(r, "Minimum number of 2-input NAND gates for a half adder (both sum and carry)?", 5, "The first NAND is shared.")


@gen(S, CLA, "Carry lookahead", n=50, diff="medium")
def a_cla(r):
    kind = r.choice(["ripple", "pg", "c1", "lookahead", "speed", "fanin"])
    if kind == "ripple":
        n, d = r.choice([8, 16, 32, 64]), r.choice([1, 2, 3])
        return nat(r, "A %d-bit ripple-carry adder has a carry delay of %d gate delays per stage. What is the worst-case carry delay in gate delays?" % (n, d), n * d, "n x per-stage delay.")
    if kind == "pg":
        a, b = r.randint(0, 15), r.randint(0, 15)
        return mcq(r, "For A = %s and B = %s the 4-bit propagate vector P = A xor B is" % (bits(a, 4), bits(b, 4)), bits(a ^ b, 4), [bits(a & b, 4), bits(a | b, 4), bits(~(a ^ b), 4), bits(a + b, 4)], "Propagate is the XOR.")
    if kind == "c1":
        g, p, c = (r.randint(0, 1) for _ in range(3))
        return nat(r, "In a carry-lookahead adder G0 = %d, P0 = %d and C0 = %d. What is C1 = G0 + P0.C0?" % (g, p, c), g | (p & c), "Evaluate the equation.")
    if kind == "lookahead":
        return nat(r, "A 4-bit lookahead adder needs 1 gate delay for P and G, 2 gate delays for the carries and 1 gate delay for the sum. What is the total delay in gate delays?", 4, "1 + 2 + 1.")
    if kind == "speed":
        return mcq(r, "Compared with a ripple-carry adder, a carry-lookahead adder is", "faster but uses more gates", ["slower and uses fewer gates", "faster and uses fewer gates", "the same speed", "slower and uses more gates"], "Gates are spent to cut delay.")
    k = r.randint(2, 6)
    return nat(r, "In a lookahead adder the carry C%d expands into how many product terms (counting the term with C0)?" % k, k + 1, "C_k = G_(k-1) + P_(k-1)G_(k-2) + ... + P_(k-1)...P_0 C0.")


@gen(S, SUB, "Subtractors", n=45, diff="medium")
def a_sub(r):
    kind = r.choice(["borrow", "addsub", "ovf", "bcd", "xorcount", "sub"])
    n = r.choice([4, 5, 6, 8])
    if kind == "borrow":
        a, b = r.randint(0, 1), r.randint(0, 1)
        return nat(r, "A half subtractor computes A - B with A = %d and B = %d. What is the borrow output?" % (a, b), int(a < b), "Borrow = A'B.")
    if kind == "addsub":
        return nat(r, "How many XOR gates does an %d-bit adder-subtractor need (besides the adder)?" % n, n, "One per bit of B.")
    if kind == "ovf":
        lo, hi = -2 ** (n - 1), 2 ** (n - 1) - 1
        a, b = r.randint(lo, hi), r.randint(lo, hi)
        return nat(r, "In %d-bit 2's complement, A = %d and B = %d are added. Does signed overflow occur? Answer 1 for yes, 0 for no." % (n, a, b), int(not lo <= a + b <= hi), "True sum %d is %s the range." % (a + b, "outside" if not lo <= a + b <= hi else "inside"))
    if kind == "bcd":
        a, b = r.randint(0, 9), r.randint(0, 9)
        return nat(r, "Two BCD digits %d and %d are added. Does the sum need the +6 correction? Answer 1 for yes, 0 for no." % (a, b), int(a + b > 9), "Correction is needed when the sum exceeds 9.")
    if kind == "xorcount":
        a = r.randint(0, 2 ** n - 1)
        b = r.randint(0, a)
        res = (a - b)
        return mcq(r, "An adder-subtractor with M = 1 computes %d - %d in %d bits using A + (B' ) + 1. The result as a binary number is" % (a, b, n), bits(res, n), [bits(res + 1, n), bits(a + b, n), bits(~res, n), bits(res - 1, n)], "A - B = %d." % res)
    a, b = r.randint(0, 1), r.randint(0, 1)
    c = r.randint(0, 1)
    return nat(r, "A full subtractor has A = %d, B = %d and borrow-in = %d. What is the difference bit?" % (a, b, c), a ^ b ^ c, "Difference = A xor B xor Bin.")


@gen(S, CMP, "Comparators and multipliers", n=50, diff="medium")
def a_cmp(r):
    kind = r.choice(["eq", "par", "prod", "pp", "compare", "depth"])
    n = r.choice([4, 6, 8, 12, 16])
    m = r.choice([3, 4, 6, 8])
    if kind == "eq":
        return nat(r, "How many 2-input gates are needed to build an %d-bit equality comparator from 2-input XNOR gates and a tree of 2-input AND gates?" % n, n + (n - 1), "%d XNORs plus %d ANDs." % (n, n - 1))
    if kind == "par":
        return nat(r, "How many 2-input XOR gates generate the parity of an %d-bit word?" % n, n - 1, "A tree of n - 1 gates.")
    if kind == "prod":
        return nat(r, "How many bits are needed for the product of an unsigned %d-bit and an unsigned %d-bit number?" % (n, m), n + m, "n + m bits.")
    if kind == "pp":
        return nat(r, "A %d x %d array multiplier forms its partial-product bits with 2-input AND gates. How many AND gates?" % (n, m), n * m, "One per bit pair.")
    if kind == "compare":
        a, b = r.randint(0, 2 ** n - 1), r.randint(0, 2 ** n - 1)
        return mcq(r, "Compare the %d-bit numbers A = %s and B = %s." % (n, bits(a, n), bits(b, n)), "A > B" if a > b else ("A < B" if a < b else "A = B"), [x for x in ["A > B", "A < B", "A = B"] if x != ("A > B" if a > b else ("A < B" if a < b else "A = B"))] + ["cannot be determined"], "The most significant differing bit decides.")
    return nat(r, "What is the depth, in levels of 2-input XOR gates, of a parity tree for %d inputs?" % n, math.ceil(math.log2(n)), "ceil(log2 n).")


@gen(S, TIM, "Delay and critical path", n=45, diff="medium", marks=2)
def a_tim(r):
    kind = r.choice(["crit", "min", "tree", "period", "freq", "ripple"])
    d = [r.randint(1, 5) for _ in range(5)]
    if kind in ("crit", "min"):
        p1, p2 = d[0] + d[1], d[2] + d[3] + d[4]
        return nat(r, "A circuit has two input-to-output paths: one through two gates with delays %d ns and %d ns, the other through three gates with delays %d, %d and %d ns. What is its %s delay (ns)?" % (d[0], d[1], d[2], d[3], d[4], "propagation" if kind == "crit" else "contamination"), max(p1, p2) if kind == "crit" else min(p1, p2), "Paths: %d ns and %d ns." % (p1, p2))
    if kind == "tree":
        n, t = r.choice([4, 8, 16, 32, 64]), r.choice([1, 2, 3])
        return nat(r, "A %d-input AND is built as a balanced tree of 2-input AND gates with %d ns each. What is its delay in ns?" % (n, t), int(math.log2(n)) * t, "log2 n levels.")
    if kind == "period":
        tcq, tl, ts = r.choice([1, 2, 3]), r.randint(4, 12), r.choice([1, 2])
        return nat(r, "Two flip-flops (clock-to-Q %d ns, setup %d ns) are separated by logic with delay %d ns. What is the minimum clock period in ns?" % (tcq, ts, tl), tcq + tl + ts, "t_cq + t_logic + t_setup.")
    if kind == "freq":
        t = r.choice([4, 5, 8, 10, 20, 25, 40])
        return nat(r, "The minimum clock period of a synchronous circuit is %d ns. What is the maximum clock frequency in MHz?" % t, 1000 / t, "1000 / T(ns).", tol=0.01)
    n, t = r.choice([8, 16, 32, 64]), r.choice([1, 2, 3])
    return nat(r, "A %d-bit ripple-carry adder has %d ns of carry delay per full adder. What is the worst-case carry delay in ns?" % (n, t), n * t, "n x t.")


# ------------------------------------------------------------------ module 5
@gen(S, MUX, "Multiplexers", n=50, diff="easy")
def m_mux(r):
    kind = r.choice(["sel", "from2", "from4", "out", "depth", "inputs"])
    k = r.randint(2, 6)
    if kind == "sel":
        return nat(r, "How many select lines does a %d:1 multiplexer have?" % 2 ** k, k, "log2 of the inputs.")
    if kind == "from2":
        return nat(r, "How many 2:1 multiplexers are needed to build a %d:1 multiplexer?" % 2 ** k, 2 ** k - 1, "n - 1.")
    if kind == "from4":
        j = r.randint(1, 3)
        return nat(r, "How many 4:1 multiplexers are needed to build a %d:1 multiplexer?" % 4 ** j, (4 ** j - 1) // 3, "(n - 1)/3.")
    if kind == "out":
        d = [r.randint(0, 1) for _ in range(4)]
        s = r.randint(0, 3)
        return nat(r, "A 4:1 multiplexer has data inputs I0..I3 = %s and select lines S1 S0 = %s. What is the output?" % ("".join(map(str, d)), bits(s, 2)), d[s], "Select value %d chooses I%d." % (s, s))
    if kind == "depth":
        t = r.choice([1, 2, 3])
        return nat(r, "A %d:1 multiplexer is built as a tree of 2:1 multiplexers with %d ns each. What is the delay (ns)?" % (2 ** k, t), k * t, "k levels.")
    return nat(r, "A multiplexer has %d select lines. How many data inputs does it have?" % k, 2 ** k, "2^k.")


@gen(S, DEC, "Decoders", n=50, diff="easy")
def m_dec(r):
    kind = r.choice(["outs", "casc", "casc2", "active", "demux", "gates"])
    k = r.randint(2, 6)
    if kind == "outs":
        return nat(r, "How many outputs does a %d-to-%d decoder have?" % (k, 2 ** k), 2 ** k, "2^k.")
    if kind == "casc":
        return nat(r, "How many 3-to-8 decoders (with enable) are needed to build a 5-to-32 decoder?", 5, "Four for the outputs and one to enable them.")
    if kind == "casc2":
        j = r.choice([(4, 16), (6, 64)])
        if j[0] == 4:
            return nat(r, "How many 2-to-4 decoders (with enable) build a 4-to-16 decoder?", 5, "4 + 1.")
        return nat(r, "How many 3-to-8 decoders (with enable) build a 6-to-64 decoder?", 9, "Eight for the outputs and one to enable them.")
    if kind == "active":
        v = r.randint(0, 2 ** k - 1)
        return nat(r, "A %d-to-%d decoder has input %s (A is the MSB). Which output line number is active?" % (k, 2 ** k, bits(v, k)), v, "The binary value.")
    if kind == "demux":
        return mcq(r, "A decoder with an enable input can be used as a", "demultiplexer", ["multiplexer", "comparator", "encoder", "flip-flop"], "The data line is applied to the enable.")
    m = r.randint(2, 7)
    return nat(r, "A function with %d minterms is built using a decoder and one OR gate. How many inputs does the OR gate have?" % m, m, "One decoder output per minterm.")


@gen(S, ENC, "Encoders", n=45, diff="easy")
def m_enc(r):
    kind = r.choice(["outs", "or", "prio", "valid", "gray"])
    k = r.randint(2, 6)
    if kind == "outs":
        return nat(r, "How many output lines does a %d-to-%d encoder have?" % (2 ** k, k), k, "log2 of the inputs.")
    if kind == "or":
        return nat(r, "In a %d-to-%d binary encoder, how many inputs does the OR gate of each output have?" % (2 ** k, k), 2 ** (k - 1), "Half the inputs have a given bit set.")
    if kind == "prio":
        n = 8
        act = sorted(r.sample(range(n), r.randint(2, 4)))
        return nat(r, "A priority encoder gives highest priority to the largest input number. Inputs D%s are 1 and the rest 0. What is the output code (decimal)?" % ", D".join(map(str, act)), max(act), "The largest active input wins.")
    if kind == "valid":
        return mcq(r, "The valid output V of a priority encoder is", "the OR of all inputs", ["the AND of all inputs", "the highest input", "always 1", "the XOR of all inputs"], "V = 1 when any input is active.")
    n = r.randint(3, 10)
    return nat(r, "How many XOR gates does an %d-bit binary-to-Gray converter need?" % n, n - 1, "The MSB is copied.")


@gen(S, MFN, "Function implementation", n=50, diff="medium", marks=2)
def m_fn(r):
    kind = r.choice(["data", "size", "dec", "shared", "shannon"])
    n = 3
    mt = sorted(r.sample(range(8), r.randint(2, 6)))
    if kind == "data":
        out = []
        for i in range(4):
            a, b = 2 * i in mt, 2 * i + 1 in mt
            out.append({(0, 0): "0", (1, 1): "1", (0, 1): "C", (1, 0): "C'"}[(a, b)])
        i = r.randrange(4)
        return mcq(r, "F(A,B,C) = Sigma m(%s) is implemented on a 4:1 multiplexer with A, B as select lines (A is the MSB). The data input I%d is" % (", ".join(map(str, mt)), i), out[i], [x for x in ["0", "1", "C", "C'"] if x != out[i]], "Rows %d and %d give %s." % (2 * i, 2 * i + 1, out[i]))
    if kind == "size":
        k = r.randint(3, 6)
        return nat(r, "A %d-variable function is implemented with one multiplexer using %d variables on the select lines and the last variable on the data inputs. How many data inputs does the multiplexer have?" % (k, k - 1), 2 ** (k - 1), "2^(k-1).")
    if kind == "dec":
        k = r.randint(3, 5)
        m = r.randint(3, 2 ** k - 2)
        return nat(r, "A %d-variable function with %d minterms is realised with a %d-to-%d decoder and OR gates. How many decoder outputs feed the OR gate?" % (k, m, k, 2 ** k), m, "One per minterm.")
    if kind == "shared":
        return nat(r, "A full adder (Sum and Cout) is realised with one 3-to-8 decoder and OR gates. What is the total number of OR-gate inputs?", 8, "Sum has 4 minterms and Cout has 4.")
    return mcq(r, "Shannon expansion F = x'F0 + xF1 is directly implemented by", "a 2:1 multiplexer with select x", ["a 2-to-4 decoder", "an XOR gate", "a flip-flop"], "x selects between the two cofactors.")


@gen(S, ROM, "ROM and PLA", n=50, diff="easy")
def m_rom(r):
    kind = r.choice(["bits", "words", "addr", "pla", "share", "func"])
    k, w = r.randint(4, 14), r.choice([1, 2, 4, 8, 16])
    if kind == "bits":
        return nat(r, "A ROM has %d address lines and %d data lines. How many bits can it store?" % (k, w), 2 ** k * w, "2^k x w.")
    if kind == "words":
        return nat(r, "A ROM with %d address lines stores how many words?" % k, 2 ** k, "2^k.")
    if kind == "addr":
        return nat(r, "A ROM of %d x %d bits needs how many address lines?" % (2 ** k, w), k, "log2 of the words.")
    if kind == "pla":
        i, t, o = r.randint(3, 8), r.randint(3, 10), r.randint(2, 4)
        return nat(r, "A PLA has %d inputs, %d product terms and %d outputs; both true and complemented inputs are available. How many programmable crosspoints does it have?" % (i, t, o), 2 * i * t + t * o, "AND plane 2 x inputs x terms plus OR plane terms x outputs.")
    if kind == "share":
        return mcq(r, "In a PAL, the programmable plane is", "the AND plane", ["the OR plane", "both planes", "neither plane"], "The OR plane is fixed.")
    n = r.randint(3, 10)
    return nat(r, "How many words does a ROM need to implement any function of %d variables?" % n, 2 ** n, "One word per input combination.")


# ------------------------------------------------------------------ module 6
@gen(S, LAT, "Latches", n=45, diff="easy")
def s_lat(r):
    kind = r.choice(["sr", "forbid", "dff", "states", "latchff", "dlatch"])
    k = r.randint(2, 10)
    q = r.randint(0, 1)
    if kind == "sr":
        s, rr = r.choice([(0, 0), (0, 1), (1, 0)])
        return nat(r, "A NOR-based SR latch has Q = %d. S = %d and R = %d are applied. What is the next Q?" % (q, s, rr), q if (s, rr) == (0, 0) else (1 if s else 0), "Hold at 00, set at 10, reset at 01.")
    if kind == "forbid":
        return mcq(r, "The forbidden input combination of an SR latch built from NOR gates is", "S = 1, R = 1", ["S = 0, R = 0", "S = 1, R = 0", "S = 0, R = 1"], "Both outputs are forced to 0 and the next state is unpredictable.")
    if kind == "dff":
        d = r.randint(0, 1)
        return nat(r, "A D flip-flop currently has Q = %d. If D = %d at the active clock edge, what is Q after the edge?" % (q, d), d, "Q+ = D.")
    if kind == "states":
        return nat(r, "How many distinct states can a register of %d flip-flops store?" % k, 2 ** k, "2^k.")
    if kind == "latchff":
        return mcq(r, "A D latch differs from a D flip-flop because the latch is", "level sensitive", ["edge triggered", "always combinational", "unable to store a bit"], "A latch is transparent while its enable is active.")
    return nat(r, "A D latch with enable = 1 has D = %d and Q = %d. What is Q after the input settles?" % (1 - q, q), 1 - q, "While enabled, Q follows D.")


@gen(S, JKT, "JK and T flip-flops", n=50, diff="medium")
def s_jk(r):
    kind = r.choice(["jk", "t", "exc", "conv", "div", "race"])
    q = r.randint(0, 1)
    if kind == "jk":
        j, k = r.randint(0, 1), r.randint(0, 1)
        return nat(r, "A JK flip-flop has Q = %d, J = %d and K = %d. What is Q after the clock edge?" % (q, j, k), (j & (1 - q)) | ((1 - k) & q), "Q+ = JQ' + K'Q.")
    if kind == "t":
        t = r.randint(0, 1)
        return nat(r, "A T flip-flop has Q = %d and T = %d. What is Q after the clock edge?" % (q, t), q ^ t, "Q+ = T xor Q.")
    if kind == "exc":
        a, b = r.randint(0, 1), r.randint(0, 1)
        tab = {(0, 0): "J = 0, K = X", (0, 1): "J = 1, K = X", (1, 0): "J = X, K = 1", (1, 1): "J = X, K = 0"}
        return mcq(r, "To change a JK flip-flop from Q = %d to Q+ = %d the inputs must be" % (a, b), tab[(a, b)], [v for k, v in tab.items() if k != (a, b)], "JK excitation table.")
    if kind == "conv":
        pairs = [("a T flip-flop from a JK flip-flop", "J = K = T"), ("a D flip-flop from a JK flip-flop", "J = D, K = D'"), ("a D flip-flop from a T flip-flop", "T = D xor Q")]
        a, ans = r.choice(pairs)
        return mcq(r, "To build %s the connections are" % a, ans, [x[1] for x in pairs if x[1] != ans] + ["J = T', K = T"], "Compare the characteristic equations.")
    if kind == "div":
        f, k = r.choice([8, 16, 32, 64, 100, 128]), r.randint(1, 6)
        return nat(r, "A %d MHz clock drives a chain of %d toggle flip-flops, each clocked by the previous output. What is the frequency at the last output in MHz? (up to 4 decimals)" % (f, k), round(f / 2 ** k, 4), "Divide by 2 for each stage.", tol=0.0001)
    return mcq(r, "The race-around condition of a level-triggered JK flip-flop occurs when", "J = K = 1 and the clock stays high too long", ["J = K = 0", "J = 1 and K = 0", "the clock is low"], "The output toggles repeatedly while the clock is high.")


@gen(S, REG, "Shift registers", n=45, diff="easy")
def s_reg(r):
    kind = r.choice(["serial", "ring", "johnson", "joh_after", "lfsr", "pipo"])
    n = r.randint(3, 12)
    if kind == "serial":
        return nat(r, "How many clock pulses are needed to load an %d-bit word into a serial-in shift register?" % n, n, "One bit per pulse.")
    if kind == "ring":
        return nat(r, "A ring counter with %d flip-flops has how many states in its normal cycle?" % n, n, "n states.")
    if kind == "johnson":
        return nat(r, "A Johnson counter with %d flip-flops has how many states in its cycle?" % n, 2 * n, "2n states.")
    if kind == "joh_after":
        w, c = r.choice([3, 4, 5, 6]), r.randint(1, 15)
        st = 0
        for _ in range(c):
            st = ((st << 1) | (1 - ((st >> (w - 1)) & 1))) & (2 ** w - 1)
        return nat(r, "A %d-bit Johnson counter starts at 0 and shifts left, feeding back the complement of the MSB. What is its value (decimal) after %d pulses?" % (w, c), st, "Simulate the shifts.")
    if kind == "lfsr":
        return nat(r, "A maximal-length linear feedback shift register has %d flip-flops. How many distinct non-zero states does it cycle through?" % n, 2 ** n - 1, "2^n - 1.")
    return nat(r, "How many clock pulses are needed to load a %d-bit word into a parallel-in parallel-out register?" % n, 1, "All bits load together.")


@gen(S, CNT, "Counter design", n=55, diff="medium")
def s_cnt(r):
    kind = r.choice(["modn", "ripple", "freq", "after", "cascade", "toggle", "dec"])
    if kind == "modn":
        n = r.randint(5, 300)
        return nat(r, "Minimum number of flip-flops for a mod-%d counter?" % n, math.ceil(math.log2(n)), "ceil(log2 N).")
    if kind == "ripple":
        n, d = r.randint(3, 12), r.choice([5, 8, 10, 12, 15])
        return nat(r, "An %d-bit ripple counter uses flip-flops with %d ns propagation delay. What is the minimum clock period (ns) for the output to settle before the next clock?" % (n, d), n * d, "n x t_pd.")
    if kind == "freq":
        f, n = r.choice([1, 2, 4, 8, 16, 32]), r.randint(3, 8)
        return nat(r, "A %d MHz clock drives a %d-bit ripple counter. What is the frequency at the MSB output in kHz? (up to 3 decimals)" % (f, n), round(f * 1000 / 2 ** n, 3), "f / 2^n.", tol=0.001)
    if kind == "after":
        w, i, c = r.choice([3, 4, 5, 6]), 0, r.randint(10, 100)
        i = r.randint(0, 2 ** w - 1)
        return nat(r, "A %d-bit binary up counter holds %d. What is its value after %d clock pulses?" % (w, i, c), (i + c) % 2 ** w, "(i + pulses) mod 2^w.")
    if kind == "cascade":
        a, b = r.choice([(6, 10), (10, 10), (12, 5), (4, 8), (3, 7)])
        return nat(r, "A mod-%d counter drives a mod-%d counter. What is the overall modulus?" % (a, b), a * b, "The moduli multiply.")
    if kind == "toggle":
        w = r.randint(3, 6)
        k = r.randint(1, w - 1)
        return nat(r, "In a synchronous %d-bit up counter, how many of the %d count values (0 to %d) make flip-flop %d toggle?" % (w, 2 ** w, 2 ** w - 1, k), 2 ** (w - k), "It toggles when the lower %d bits are all 1." % k)
    return nat(r, "How many flip-flops does a decade (mod-10) counter need?", 4, "ceil(log2 10) = 4.")


@gen(S, FSM, "State machines", n=50, diff="medium", marks=2)
def s_fsm(r):
    kind = r.choice(["mealy", "moore", "ff", "period", "freq", "hold"])
    if kind in ("mealy", "moore"):
        L = r.randint(3, 7)
        pat = "".join(r.choice("01") for _ in range(L))
        return nat(r, "Minimum number of states in a %s machine that detects the (overlapping) sequence %s on a serial input?" % (kind.upper(), pat), L if kind == "mealy" else L + 1, "Mealy needs L states, Moore L + 1.")
    if kind == "ff":
        s = r.randint(5, 70)
        return nat(r, "A finite state machine has %d states. Minimum number of flip-flops for a binary state encoding?" % s, math.ceil(math.log2(s)), "ceil(log2 s).")
    if kind == "period":
        tcq, tl, ts = r.choice([1, 2, 3]), r.randint(5, 20), r.choice([1, 2])
        return nat(r, "Flip-flops have clock-to-Q %d ns and setup %d ns; the logic between them takes %d ns. What is the minimum clock period (ns)?" % (tcq, ts, tl), tcq + tl + ts, "t_cq + t_logic + t_setup.")
    if kind == "freq":
        tcq, tl, ts = r.choice([2, 4]), r.choice([6, 14, 18]), r.choice([2, 4])
        return nat(r, "Flip-flops have clock-to-Q %d ns and setup %d ns; the logic delay is %d ns. What is the maximum clock frequency in MHz?" % (tcq, ts, tl), 1000 / (tcq + tl + ts), "1000 / (t_cq + t_logic + t_setup).", tol=0.01)
    return mcq(r, "A hold-time violation is fixed by", "adding delay in the data path", ["lowering the clock frequency", "raising the clock frequency", "removing the flip-flop reset"], "Hold depends on the data path, not on the clock period.")
