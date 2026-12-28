"""C Programming and Data Structures, modules 1-6: question generators whose answers come from compiling and running the C code (content/clib.py).
Every program avoids undefined behaviour and anything that depends on the platform beyond 32-bit int."""
import re

from content import clib, kit
from content.kit import Skip, mcq, nat

S = "PDS"


def distract(o, r):
    """Plausible wrong outputs derived from the real one."""
    toks = o.split()
    out = []
    if len(toks) > 1:
        out += [" ".join(reversed(toks)), " ".join(toks[:-1]), " ".join(toks[1:]), " ".join(toks + toks[-1:])]
    for i, t in enumerate(toks):
        if re.fullmatch(r"-?\d+", t):
            for d in (1, -1, 2, -2, 10):
                v = list(toks)
                v[i] = str(int(t) + d)
                out.append(" ".join(v))
    if not out or len(toks) == 1 and not re.fullmatch(r"-?\d+", o):
        if len(o) > 1:
            out += [o[::-1], o[1:], o[:-1], o[1:] + o[:1]]
        out += [o + o[-1:], o.upper() if o != o.upper() else o.lower()]
    out = [x for x in dict.fromkeys(out) if x != o and x.strip()]
    r.shuffle(out)
    return out


def P(r, body, pre="", ask="What does the following program print?", expl=""):
    o = clib.run(body, pre).strip()
    txt = ask + "\n" + clib.show(body, pre)
    e = (expl + " " if expl else "") + "Running the program prints: %s." % o
    if re.fullmatch(r"-?\d+", o):
        return nat(r, txt, int(o), e)
    return mcq(r, txt, o, distract(o, r), e)


def family(topic, sub, templates, n=40, diff="medium", marks=1):
    def f(r):
        q = r.choice(templates)(r)
        if len(q.get("expl", "")) < 60:
            ans = q["answer"][0] if q.get("answer") else kit.fmt(q.get("numeric"))
            q["expl"] = (q.get("expl", "") + " The answer is %s." % ans).strip()
        return q
    f.__name__ = "pdsc_" + re.sub(r"\W+", "_", topic + "_" + sub)
    kit.gen(S, topic, sub, n=n, diff=diff, marks=marks)(f)


def rr(r, a, b):
    return r.randint(a, b)


# ------------------------------------------------------------------ 1.2 Data Types and Variables
def t_wrapc(r):
    t, bits = r.choice([("unsigned char", 8), ("unsigned short", 16)])
    a, b = rr(r, 2 ** bits - 60, 2 ** bits - 1), rr(r, 20, 300)
    return P(r, '%s c = %d;\nc = c + %d;\nprintf("%%d", c);' % (t, a, b), expl="The sum is computed as int and stored modulo 2^%d." % bits)


def t_sc(r):
    v = rr(r, 128, 255)
    return P(r, 'printf("%%d", (signed char)%d);' % v, expl="Values above 127 wrap to negative in an 8-bit signed type.")


def t_sizeof(r):
    t = r.choice(["char", "short", "int", "double", "float"])
    k = rr(r, 2, 30)
    return P(r, 'printf("%%d", (int)sizeof(%s[%d]));' % (t, k), ask="With char 1, short 2, int 4, float 4 and double 8 bytes, what does the program print?", expl="sizeof an array is element size times length.")


def t_range(r):
    bits = r.choice([8, 12, 16])
    if r.random() < 0.5:
        return nat(r, "What is the largest value that a signed %d-bit two's complement integer can hold?" % bits, 2 ** (bits - 1) - 1, "The range is -2^%d to 2^%d - 1." % (bits - 1, bits - 1))
    return nat(r, "How many distinct values can an unsigned %d-bit variable hold?" % bits, 2 ** bits, "There are 2^%d bit patterns." % bits)


family("Data Types and Variables", "Types and ranges", [t_wrapc, t_sc, t_sizeof, t_range], n=50, diff="easy")


def t_octal(r):
    a, b, c = rr(r, 1, 7), rr(r, 1, 15), rr(r, 1, 30)
    return P(r, 'int x = 0%d + 0x%X + %d;\nprintf("%%d", x);' % (a, b, c), expl="A leading 0 means octal and 0x means hexadecimal.")


def t_chr(r):
    c, k = r.choice("abcdefgh"), rr(r, 1, 9)
    return P(r, 'char c = \'%s\' + %d;\nprintf("%%d %%c", c, c);' % (c, k), expl="Characters are small integers; adding k moves k places in the code table.")


def t_neg_u(r):
    k = rr(r, 1, 9)
    return P(r, 'unsigned char u = -%d;\nprintf("%%d", u);' % k, expl="Converting a negative value to unsigned char gives 256 minus the magnitude.")


def t_int_wrap(r):
    k = rr(r, 1, 5)
    return P(r, 'unsigned x = %d;\nx = x - %d;\nprintf("%%u", x);' % (rr(r, 0, k - 1), k), expl="Unsigned arithmetic wraps modulo 2^32.")


family("Data Types and Variables", "Constants and wrap-around", [t_octal, t_chr, t_neg_u, t_int_wrap], n=45, diff="medium")


# ------------------------------------------------------------------ 1.3 Operators
def t_sidefx(r):
    i = rr(r, 2, 9)
    return P(r, 'int i = %d;\nint a = i++ + %d;\nint b = ++i * 2;\nprintf("%%d %%d %%d", a, b, i);' % (i, rr(r, 1, 5)), expl="Postfix yields the old value; prefix increments first.")


def t_sc(r):
    a, b = rr(r, 0, 2), rr(r, 1, 5)
    op = r.choice(["&&", "||"])
    return P(r, 'int a = %d, b = %d;\nint r = (a %s b++);\nprintf("%%d %%d", r, b);' % (a, b, op), expl="The right operand of && or || is skipped when the left decides the result.")


def t_comma(r):
    a, b = rr(r, 1, 9), rr(r, 1, 9)
    return P(r, 'int x = (%d, %d, %d + 1);\nint y;\ny = %d, %d;\nprintf("%%d %%d", x, y);' % (a, b, a, b, a), expl="The comma operator yields its last operand; assignment binds tighter than the comma.")


def t_compound(r):
    a, b = rr(r, 3, 12), rr(r, 2, 5)
    return P(r, 'int a = %d, b = %d;\na += b * 2;\na -= a / b;\nb <<= 1;\nprintf("%%d %%d", a, b);' % (a, b), expl="Evaluate each compound assignment in order with integer division.")


def t_pre(r):
    a, b = rr(r, 1, 6), rr(r, 1, 6)
    return P(r, 'int a = %d, b = %d;\nint x = a > b == 0;\nint y = a & 1 == 1;\nprintf("%%d %%d", x, y);' % (a, b), expl="== binds tighter than & and relational operators bind tighter than ==.")


def t_tern(r):
    a, b, c = rr(r, 1, 9), rr(r, 1, 9), rr(r, 1, 9)
    return P(r, 'int a = %d, b = %d, c = %d;\nint m = a > b ? (a > c ? a : c) : (b > c ? b : c);\nprintf("%%d", m);' % (a, b, c), expl="Nested conditionals select the maximum.")


family("Operators", "Side effects and short-circuit", [t_sidefx, t_sc, t_comma, t_compound, t_pre, t_tern], n=50, diff="medium")


# ------------------------------------------------------------------ 1.4 Expressions and type conversion
def t_su(r):
    a, b = rr(r, 1, 9), rr(r, 1, 9)
    return P(r, 'int a = -%d;\nunsigned int b = %d;\nprintf("%%d", a < b);' % (a, b), expl="The signed operand converts to unsigned, so a negative value becomes huge.")


def t_cast(r):
    a, b = rr(r, 5, 40), rr(r, 2, 7)
    return P(r, 'int a = %d, b = %d;\nprintf("%%.2f %%.2f", (float)a / b, (float)(a / b));' % (a, b), expl="A cast applies to the operand next to it, so the second division is already an integer division.")


def t_promote(r):
    a, b = rr(r, 100, 127), rr(r, 100, 127)
    return P(r, 'char a = %d, b = %d;\nint s = a + b;\nchar c = a + b;\nprintf("%%d %%d", s, c);' % (a, b), expl="a + b is computed as int; storing it in a signed char wraps modulo 256.")


def t_trunc(r):
    x = rr(r, 11, 99) / 10.0
    return P(r, 'double d = %.1f;\nint i = d;\nfloat f = 7 / 2;\nprintf("%%d %%.1f", i, f);' % x, expl="Conversion of a double to int truncates; 7 / 2 is integer division.")


def t_mix(r):
    a, b = rr(r, 1, 9), rr(r, 2, 5)
    return P(r, 'int a = %d;\ndouble d = %d.5;\nprintf("%%.1f", a / %d + d);' % (a, b, b), expl="Integer division happens before the addition with a double.")


family("Expressions and Type Conversion", "Type conversion", [t_su, t_cast, t_promote, t_trunc, t_mix], n=50, diff="medium")


def t_cast2(r):
    x = r.choice([2.5, 3.7, -2.5, -3.7, 9.99, 0.5])
    return P(r, 'double x = %s;\nprintf("%%d %%d", (int)x, (int)(x + 0.5));' % x, expl="(int) truncates toward zero.")


def t_uch(r):
    v = rr(r, 150, 250)
    return P(r, 'unsigned char u = %d;\nchar s = u;\nprintf("%%d %%d", u + 1, s);' % v, expl="u + 1 is an int; assigning to a signed char wraps to the negative range.")


def t_shiftc(r):
    a, k = rr(r, 3, 20), rr(r, 1, 3)
    return P(r, 'int a = %d;\nint b = a << %d;\nint c = b / %d;\nprintf("%%d %%d", b, c);' % (a, k, 2 ** k), expl="A left shift multiplies by 2^k; dividing by 2^k undoes it when nothing overflowed.")


family("Expressions and Type Conversion", "Promotion and casts", [t_cast2, t_uch, t_shiftc, t_promote], n=45, diff="medium")


# ------------------------------------------------------------------ 1.5 Control flow (switch and branching)
def t_switch(r):
    x = rr(r, 1, 4)
    brk = [r.random() < 0.5 for _ in range(3)]
    body = 'int x = %d;\nswitch (x) {\n' % x
    for i in range(3):
        body += '    case %d: printf("%s"); %s\n' % (i + 1, "ABC"[i], "break;" if brk[i] else "")
    body += '    default: printf("D");\n}'
    return P(r, body, expl="Execution falls through every later case until a break.")


def t_dangle(r):
    a, b = rr(r, 0, 1), rr(r, 0, 1)
    return P(r, 'int a = %d, b = %d;\nif (a)\n    if (b) printf("X");\n    else printf("Y");\nprintf("Z");' % (a, b), expl="The else belongs to the nearest if.")


def t_nested(r):
    n = rr(r, 4, 9)
    form = r.choice(["j = i", "j = 1", "j = i + 1"])
    cond = {"j = i": "j <= %d" % n, "j = 1": "j <= i", "j = i + 1": "j <= %d" % n}[form]
    return P(r, 'int c = 0;\nfor (int i = 1; i <= %d; i++)\n    for (int %s; %s; j++)\n        c++;\nprintf("%%d", c);' % (n, form, cond), expl="Count the iterations of the inner loop for each i and add.")


def t_dowhile(r):
    n, k = rr(r, 1, 9), rr(r, 2, 4)
    return P(r, 'int n = %d, c = 0;\ndo { n = n * %d; c++; } while (n < %d);\nprintf("%%d %%d", n, c);' % (n, k, rr(r, 20, 200)), expl="A do-while body always runs once before the test.")


def t_brk(r):
    n = rr(r, 8, 20)
    return P(r, 'int s = 0;\nfor (int i = 1; i <= %d; i++) {\n    if (i %% 2 == 0) continue;\n    if (i > %d) break;\n    s += i;\n}\nprintf("%%d", s);' % (n, n - 4), expl="continue skips even i; break stops once i exceeds the limit.")


family("Control Flow", "Switch and branching", [t_switch, t_dangle, t_nested, t_dowhile, t_brk], n=50, diff="medium")


# ------------------------------------------------------------------ 2.1 Functions
def t_cbv(r):
    a, b = rr(r, 1, 9), rr(r, 1, 9)
    return P(r, 'int a = %d, b = %d;\nswap(a, b);\nprintf("%%d %%d", a, b);' % (a, b), pre="void swap(int x, int y) { int t = x; x = y; y = t; }", expl="C passes copies, so the caller's variables are unchanged.")


def t_cba(r):
    a, b = rr(r, 1, 9), rr(r, 1, 9)
    return P(r, 'int a = %d, b = %d;\nswap(&a, &b);\nprintf("%%d %%d", a, b);' % (a, b), pre="void swap(int *x, int *y) { int t = *x; *x = *y; *y = t; }", expl="Passing addresses lets the function change the caller's variables.")


def t_retv(r):
    a = rr(r, 2, 9)
    return P(r, 'printf("%%d", f(%d) + f(f(%d)));' % (a, a % 4 + 1), pre="int f(int n) { return n * n - 1; }", expl="Evaluate the inner call first.")


def t_arrf(r):
    n = rr(r, 3, 6)
    return P(r, 'int a[%d] = {%s};\nmod(a, %d);\nprintf("%%d %%d", a[0], a[%d]);' % (n, ", ".join(str(rr(r, 1, 9)) for _ in range(n)), n, n - 1), pre="void mod(int *p, int n) { p[0] += 10; p[n - 1] *= 2; p = 0; }", expl="The array elements are shared with the caller; reassigning p changes only the copy.")


def t_fdef(r):
    k = rr(r, 2, 6)
    return P(r, 'int r = g(%d);\nprintf("%%d", r);' % k, pre="int h(int x) { return x + 1; }\nint g(int x) { return h(x) * h(x - 1); }", expl="Substitute the nested calls step by step.")


family("Functions", "Functions and call by value", [t_cbv, t_cba, t_retv, t_arrf, t_fdef], n=45, diff="easy")


# ------------------------------------------------------------------ 2.2 Scope and storage
def t_static(r):
    k = rr(r, 2, 5)
    a = rr(r, 0, 5)
    return P(r, 'int s = 0;\nfor (int i = 0; i < %d; i++) s += f();\nprintf("%%d", s);' % k, pre="int f(void) { static int c = %d; c += 2; return c; }" % a, expl="A static local keeps its value between calls and is initialised once.")


def t_auto(r):
    k = rr(r, 2, 5)
    a = rr(r, 1, 5)
    return P(r, 'int s = 0;\nfor (int i = 0; i < %d; i++) s += f();\nprintf("%%d", s);' % k, pre="int f(void) { int c = %d; c += 2; return c; }" % a, expl="An automatic variable is re-created and re-initialised on every call.")


def t_shadow(r):
    a, b, c = rr(r, 1, 9), rr(r, 1, 9), rr(r, 1, 9)
    return P(r, 'int x = %d;\n{ int x = %d; x++; }\nx += g;\nprintf("%%d", x);' % (b, c), pre="int g = %d;" % a, expl="An inner declaration hides the outer name only inside its block.")


def t_glob(r):
    a, b = rr(r, 1, 9), rr(r, 1, 9)
    return P(r, 'f(); f(); g = g + %d;\nprintf("%%d", g);' % b, pre="int g = %d;\nvoid f(void) { g = g * 2; }" % a, expl="Both calls modify the same global variable.")


def t_def0(r):
    a = rr(r, 1, 9)
    return P(r, 'static int s;\nint a = %d;\nprintf("%%d %%d", g + s, a);' % a, pre="int g;", expl="Global and static variables start at zero; locals do not.")


family("Scope and Storage Classes", "Scope and storage", [t_static, t_auto, t_shadow, t_glob, t_def0], n=45, diff="medium")


# ------------------------------------------------------------------ 2.3 / 2.4 / 2.5 Recursion
def t_rsum(r):
    n = rr(r, 3, 9)
    kind = r.choice(["s", "f", "p"])
    pre = {"s": "int f(int n) { return n == 0 ? 0 : n + f(n - 1); }", "f": "int f(int n) { return n <= 1 ? 1 : n * f(n - 1); }",
           "p": "int f(int n) { return n == 0 ? 1 : 2 * f(n - 1); }"}[kind]
    if kind == "f":
        n = rr(r, 3, 7)
    return P(r, 'printf("%%d", f(%d));' % n, pre=pre, expl="Unwind the recursion: each call combines its argument with the value of the smaller call.")


def t_rdig(r):
    n = rr(r, 100, 99999)
    kind = r.choice(["sum", "cnt", "rev"])
    pre = {"sum": "int f(int n) { return n == 0 ? 0 : n % 10 + f(n / 10); }", "cnt": "int f(int n) { return n < 10 ? 1 : 1 + f(n / 10); }",
           "rev": "int f(int n, int r) { return n == 0 ? r : f(n / 10, r * 10 + n % 10); }"}[kind]
    call = "f(%d, 0)" % n if kind == "rev" else "f(%d)" % n
    return P(r, 'printf("%%d", %s);' % call, pre=pre, expl="Each call strips the last decimal digit.")


def t_rprint(r):
    n = rr(r, 2, 4)
    pre = r.choice(["void p(int n) { if (n == 0) return; printf(\"%d \", n); p(n - 1); printf(\"%d \", n); }",
                    "void p(int n) { if (n == 0) return; p(n - 1); printf(\"%d \", n); p(n - 1); }",
                    "void p(int n) { if (n == 0) return; printf(\"%d \", n); p(n - 1); p(n - 1); }"])
    return P(r, 'p(%d);' % n, pre=pre, expl="Prints before the recursive call appear in call order, prints after it in reverse order.")


family("Recursion Fundamentals", "Basic recursion", [t_rsum, t_rdig, t_rprint], n=45, diff="easy")


def t_gcd(r):
    a, b = rr(r, 12, 120), rr(r, 12, 120)
    return P(r, 'printf("%%d", g(%d, %d));' % (a, b), pre="int g(int a, int b) { return b == 0 ? a : g(b, a %% b); }" % (), expl="Euclid's algorithm: gcd(a, b) = gcd(b, a mod b).")


def t_fibc(r):
    n = rr(r, 4, 10)
    return P(r, 'f(%d);\nprintf("%%d", calls);' % n, pre="int calls = 0;\nint f(int n) { calls++; return n < 2 ? n : f(n - 1) + f(n - 2); }", ask="How many calls does the program make to f (the value printed is the counter)?", expl="C(n) = C(n-1) + C(n-2) + 1 with C(0) = C(1) = 1.")


def t_ack(r):
    m, n = rr(r, 0, 2), rr(r, 0, 3)
    return P(r, 'printf("%%d", A(%d, %d));' % (m, n), pre="int A(int m, int n) { return m == 0 ? n + 1 : n == 0 ? A(m - 1, 1) : A(m - 1, A(m, n - 1)); }", expl="Evaluate the nested calls from the inside out.")


def t_mut(r):
    n = rr(r, 4, 14)
    return P(r, 'printf("%%d", e(%d));' % n, pre="int o(int);\nint e(int n) { return n == 0 ? 1 : o(n - 1); }\nint o(int n) { return n == 0 ? 0 : e(n - 1); }", expl="The two functions alternate until n reaches zero.")


def t_tail(r):
    n = rr(r, 3, 8)
    return P(r, 'printf("%%d", g(%d, 1));' % n, pre="int g(int n, int acc) { return n <= 1 ? acc : g(n - 1, acc * n); }", expl="The accumulator multiplies by n, n - 1, ..., 2.")


family("Advanced Recursion", "Recursive functions", [t_gcd, t_ack, t_mut, t_tail, t_rsum], n=45, diff="medium")


def t_callcnt(r):
    n = rr(r, 4, 16)
    shape = r.choice(["half2", "dec", "dec2"])
    pre = {"half2": "int calls = 0;\nvoid f(int n) { calls++; if (n > 1) { f(n / 2); f(n / 2); } }",
           "dec": "int calls = 0;\nvoid f(int n) { calls++; if (n > 0) f(n - 1); }",
           "dec2": "int calls = 0;\nvoid f(int n) { calls++; if (n > 0) { f(n - 1); f(n - 1); } }"}[shape]
    if shape == "dec2":
        n = rr(r, 2, 6)
    return P(r, 'f(%d);\nprintf("%%d", calls);' % n, pre=pre, ask="What does the program print (the number of calls made to f)?", expl="Write the call-count recurrence from the code and evaluate it.")


family("Advanced Recursion", "Counting calls", [t_callcnt, t_fibc], n=40, diff="medium", marks=2)
def t_cnt2(r):
    n = rr(r, 3, 12)
    shape = r.choice(["add", "mul", "half"])
    pre = {"add": "int calls = 0;\nint f(int n) { calls++; return n <= 2 ? 1 : f(n - 1) + f(n - 2) + f(n - 3 < 0 ? 0 : n - 3); }",
           "mul": "int calls = 0;\nint f(int n) { calls++; return n <= 0 ? 1 : f(n - 1) * 2; }",
           "half": "int calls = 0;\nint f(int n) { calls++; return n <= 1 ? 1 : f(n / 2) + f(n - n / 2); }"}[shape]
    if shape == "add":
        n = rr(r, 3, 8)
    return P(r, 'f(%d);\nprintf("%%d", calls);' % n, pre=pre, ask="How many times is f called (the value printed)?", expl="Write the call-count recurrence from the code and evaluate it.")


family("Function and Recursion Analysis", "Counting calls", [t_cnt2], n=40, diff="medium", marks=2)


def t_stat_rec(r):
    n = rr(r, 2, 6)
    return P(r, 'printf("%%d", f(%d));' % n, pre="int f(int n) { static int c = 0; c++; if (n > 0) f(n - 1); return c; }", expl="The static counter is shared by every recursive call and reaches its final value before any call returns.")


def t_order(r):
    n = rr(r, 2, 4)
    pre = r.choice(["void p(int n) { if (n <= 0) return; printf(\"%d\", n); p(n - 1); p(n - 2); printf(\"%d\", n); }",
                    "void p(int n) { if (n <= 0) return; p(n - 1); printf(\"%d\", n); p(n - 2); }"])
    return P(r, 'p(%d);' % n, pre=pre, expl="Draw the call tree and read the prints in visiting order.")


def t_rarr(r):
    n = rr(r, 3, 6)
    vals = [rr(r, 1, 9) for _ in range(n)]
    pre = r.choice(["int f(int *a, int n) { return n == 0 ? 0 : a[n - 1] + f(a, n - 1); }",
                    "int f(int *a, int n) { return n == 1 ? a[0] : (a[n - 1] > f(a, n - 1) ? a[n - 1] : f(a, n - 1)); }"])
    return P(r, 'int a[] = {%s};\nprintf("%%d", f(a, %d));' % (", ".join(map(str, vals)), n), pre=pre, expl="The recursion walks the array from the last index down.")


family("Function and Recursion Analysis", "Recursion traces", [t_stat_rec, t_order, t_rarr, t_rdig], n=45, diff="hard", marks=2)


# ------------------------------------------------------------------ 3.1 One-dimensional arrays
def t_init(r):
    n = rr(r, 5, 8)
    k = rr(r, 1, 3)
    vals = ", ".join(str(rr(r, 1, 9)) for _ in range(k))
    return P(r, 'int a[%d] = {%s};\nint s = 0;\nfor (int i = 0; i < %d; i++) s += a[i];\nprintf("%%d", s);' % (n, vals, n), expl="Elements without an initialiser are zero.")


def t_shift(r):
    n = rr(r, 4, 7)
    vals = [rr(r, 1, 9) for _ in range(n)]
    return P(r, 'int a[] = {%s};\nint n = %d;\nint t = a[0];\nfor (int i = 0; i < n - 1; i++) a[i] = a[i + 1];\na[n - 1] = t;\nfor (int i = 0; i < n; i++) printf("%%d ", a[i]);' % (", ".join(map(str, vals)), n), expl="Rotating left by one moves a[0] to the end.")


def t_arrsum(r):
    n = rr(r, 5, 9)
    return P(r, 'int a[%d];\nfor (int i = 0; i < %d; i++) a[i] = i * i %% %d;\nint m = 0;\nfor (int i = 0; i < %d; i++) if (a[i] > m) m = a[i];\nprintf("%%d", m);' % (n, n, rr(r, 4, 8), n), expl="Fill the array, then scan for the maximum.")


def t_addr(r):
    base, i = rr(r, 10, 99) * 100, rr(r, 3, 40)
    t, s = r.choice([("int", 4), ("double", 8), ("short", 2), ("char", 1)])
    return nat(r, "A one-dimensional array of %s elements (%d bytes each) starts at address %d. What is the address of element a[%d]?" % (t, s, base, i), base + i * s, "address = base + i x element size.")


def t_oob(r):
    n = rr(r, 4, 8)
    k = rr(r, 1, 3)
    return nat(r, "In int a[%d], what is the largest index that may be used without undefined behaviour, and how many elements lie at valid indexes from %d to that index inclusive? Give the number of elements." % (n, k), n - k, "Valid indexes run from 0 to n - 1.")


def t_rev(r):
    n = rr(r, 4, 7)
    vals = [rr(r, 1, 9) for _ in range(n)]
    lim = r.choice(["i < n / 2", "i < n"])
    return P(r, 'int a[] = {%s};\nint n = %d;\nfor (int i = 0; %s; i++) { int t = a[i]; a[i] = a[n - 1 - i]; a[n - 1 - i] = t; }\nfor (int i = 0; i < n; i++) printf("%%d ", a[i]);' % (", ".join(map(str, vals)), n, lim), expl="Swapping across the whole range swaps each pair twice and restores the array.")


family("One-Dimensional Arrays", "Arrays and indexing", [t_init, t_shift, t_arrsum, t_addr, t_oob, t_rev], n=60, diff="easy")


# ------------------------------------------------------------------ 3.2 Multidimensional arrays
def t_rm(r):
    R, C = rr(r, 3, 12), rr(r, 3, 12)
    i, j = rr(r, 0, R - 1), rr(r, 0, C - 1)
    base, s = rr(r, 10, 90) * 100, r.choice([1, 2, 4, 8])
    if r.random() < 0.5:
        return nat(r, "An array int a[%d][%d] with %d-byte elements is stored in row-major order from address %d. What is the address of a[%d][%d]?" % (R, C, s, base, i, j), base + (i * C + j) * s, "address = base + (i x columns + j) x size.")
    return nat(r, "A two-dimensional array a[%d][%d] with %d-byte elements is stored in column-major order from address %d. What is the address of a[%d][%d]?" % (R, C, s, base, i, j), base + (j * R + i) * s, "address = base + (j x rows + i) x size.")


def t_lb(r):
    l1, l2 = rr(r, -3, 2), rr(r, 1, 4)
    u1, u2 = l1 + rr(r, 4, 8), l2 + rr(r, 4, 8)
    i, j = rr(r, l1, u1), rr(r, l2, u2)
    s, base = r.choice([2, 4]), rr(r, 1, 9) * 100
    cols = u2 - l2 + 1
    return nat(r, "An array A[%d..%d][%d..%d] has %d-byte elements stored row-major from address %d. What is the address of A[%d][%d]?" % (l1, u1, l2, u2, s, base, i, j), base + ((i - l1) * cols + (j - l2)) * s, "Subtract the lower bounds first; a row has %d elements." % cols)


def t_m2(r):
    R, C = rr(r, 2, 4), rr(r, 3, 5)
    k = rr(r, 0, R * C - 1)
    vals = ", ".join(str(rr(r, 1, 9)) for _ in range(R * C))
    return P(r, 'int m[%d][%d] = {%s};\nint *p = &m[0][0];\nprintf("%%d %%d", p[%d], m[%d][%d]);' % (R, C, vals, k, k // C, k % C), expl="The array is stored row by row, so p[k] is m[k / columns][k %% columns].".replace("%%", "%"))


def t_tr(r):
    n = rr(r, 3, 5)
    full = r.random() < 0.5
    vals = ", ".join(str(rr(r, 1, 9)) for _ in range(n * n))
    inner = "j < %d" % n if full else "j < i"
    return P(r, 'int m[%d][%d] = {%s};\nfor (int i = 0; i < %d; i++)\n    for (int j = 0; %s; j++) {\n        int t = m[i][j]; m[i][j] = m[j][i]; m[j][i] = t;\n    }\nprintf("%%d %%d", m[0][%d], m[%d][0]);' % (n, n, vals, n, inner, n - 1, n - 1), expl="Swapping only the lower triangle transposes the matrix; swapping every pair twice restores it.")


def t_size2(r):
    R, C = rr(r, 2, 9), rr(r, 2, 9)
    return P(r, 'int m[%d][%d];\nprintf("%%d %%d %%d", (int)sizeof(m), (int)sizeof(m[0]), (int)(sizeof(m) / sizeof(m[0])));' % (R, C), expl="sizeof(m) is the whole array, sizeof(m[0]) one row.")


family("Multidimensional Arrays", "Multidimensional arrays", [t_rm, t_m2, t_size2, t_tr], n=50, diff="medium")
family("Multidimensional Arrays", "Address calculation", [t_rm, t_lb], n=45, diff="medium", marks=2)


# ------------------------------------------------------------------ 3.3 Arrays and functions
def t_sz(r):
    n = rr(r, 3, 12)
    return P(r, 'int a[%d];\nf(a);\nprintf("%%d", (int)sizeof(a));' % n, pre='void f(int a[]) { printf("%d ", (int)sizeof(a)); }', ask="On a machine with 8-byte pointers and 4-byte int, what does the program print?", expl="Inside f the array has decayed to a pointer.")


def t_mod(r):
    n = rr(r, 3, 6)
    vals = ", ".join(str(rr(r, 1, 9)) for _ in range(n))
    return P(r, 'int a[] = {%s};\nf(a, %d);\nprintf("%%d %%d", a[0], a[%d]);' % (vals, n, n - 1), pre="void f(int *a, int n) { for (int i = 0; i < n; i++) a[i] = a[i] * 2 + i; }", expl="The function changes the caller's array through the pointer.")


def t_slice(r):
    n = rr(r, 3, 7)
    k = rr(r, 0, 2)
    vals = ", ".join(str(rr(r, 1, 9)) for _ in range(n))
    return P(r, 'int a[] = {%s};\nprintf("%%d", s(a + %d, %d));' % (vals, k, n - k), pre="int s(int *a, int n) { return n == 0 ? 0 : a[0] + s(a + 1, n - 1); }", expl="a + k passes the sub-array starting at element k.")


def t_reassign(r):
    a, b = rr(r, 1, 9), rr(r, 1, 9)
    return P(r, 'int a[2] = {%d, %d};\nf(a);\nprintf("%%d %%d", a[0], a[1]);' % (a, b), pre="void f(int *p) { int t[2] = {7, 7}; p = t; p[0] = 0; }", expl="Reassigning the parameter changes only the local pointer.")


def t_cst(r):
    return P(r, 'int a[3] = {1, 2, 3};\nf(a);\nprintf("%d", a[0]);', pre="void f(int x[3]) { x[0] = %d; }" % rr(r, 4, 9), expl="An array parameter is a pointer, so the caller's element changes.")


family("Arrays and Functions", "Arrays and functions", [t_sz, t_mod, t_slice, t_reassign, t_cst], n=45, diff="medium")


# ------------------------------------------------------------------ 3.4 / 3.5 Strings
WORDS = ["compiler", "pointer", "binary", "gate", "stack", "queue", "graph", "memory", "kernel", "buffer", "syntax", "branch", "static"]


def t_sz_len(r):
    w = r.choice(WORDS)
    extra = r.choice(["", "\\n", " x", "\\0z"])
    return P(r, 'char s[] = "%s%s";\nprintf("%%d %%d", (int)sizeof(s), (int)strlen(s));' % (w, extra), expl="sizeof counts the array including the final null; strlen stops at the first null.")


def t_nullmid(r):
    w = r.choice(WORDS)
    k = rr(r, 1, len(w) - 1)
    return P(r, 'char s[] = "%s";\ns[%d] = 0;\nprintf("%%s %%d", s, (int)strlen(s));' % (w, k), expl="A null written inside the array ends the string there.")


def t_digits(r):
    w = str(rr(r, 100, 99999))
    return P(r, 'char *s = "%s";\nint v = 0;\nfor (int i = 0; s[i]; i++) v = v * 10 + (s[i] - \'0\');\nprintf("%%d", v + 1);' % w, expl="Each digit character contributes c - '0'.")


def t_fmt(r):
    x = rr(r, 100, 9999) / 100.0
    n = rr(r, 1, 99)
    return P(r, 'printf("[%%8.2f][%%-5d][%%05d]", %.2f, %d, %d);' % (x, n, n), expl="Width pads, - left-aligns and 0 pads with zeros.")


def t_lit(r):
    w = r.choice(WORDS)
    return P(r, 'char a[] = "%s";\nchar *p = a;\np[0] = p[0] - 32;\nprintf("%%s", a);' % w, expl="A char array is modifiable; here the first letter is turned into upper case.")


def t_idx(r):
    w = r.choice(WORDS)
    i = rr(r, 0, len(w) - 1)
    return P(r, 'char *s = "%s";\nprintf("%%c %%c %%s", s[%d], *(s + %d), s + %d);' % (w, i, i, i), expl="s[i] is *(s + i) and s + i points at the suffix starting at index i.")


family("Strings", "Strings and null termination", [t_sz_len, t_nullmid, t_digits, t_lit, t_idx], n=50, diff="easy")
family("Strings", "Format specifiers", [t_fmt, t_digits, t_idx], n=40, diff="medium")


def t_rev_s(r):
    w = r.choice(WORDS)
    return P(r, 'char s[] = "%s";\nint n = (int)strlen(s);\nfor (int i = 0, j = n - 1; i < j; i++, j--) { char t = s[i]; s[i] = s[j]; s[j] = t; }\nprintf("%%s", s);' % w, expl="The loop swaps symmetric positions until the indexes meet.")


def t_cnt(r):
    w = r.choice(WORDS) + r.choice(WORDS)
    c = r.choice("aeiournst")
    return P(r, 'char *p = "%s";\nint c = 0;\nfor (; *p; p++) if (*p == \'%s\') c++;\nprintf("%%d", c);' % (w, c), expl="Count the positions equal to the letter.")


def t_cmp(r):
    a, b = r.sample(WORDS, 2)
    return P(r, 'int c = strcmp("%s", "%s");\nprintf("%%d", c < 0 ? -1 : c > 0 ? 1 : 0);' % (a, b), expl="strcmp compares the first differing characters by code.")


def t_cat(r):
    a, b = r.sample(WORDS, 2)
    return P(r, 'char s[40] = "%s";\nstrcat(s, "%s");\nprintf("%%d %%d", (int)strlen(s), (int)sizeof(s));' % (a, b), expl="strlen counts the characters of the combined string; sizeof is the whole array.")


def t_ptrwalk(r):
    w = r.choice(WORDS)
    k = rr(r, 0, min(3, len(w) - 3))
    return P(r, 'char *p = "%s";\nchar x = *p++;\nchar y = *++p;\np += %d;\nprintf("%%c %%c %%s", x, y, p);' % (w, k), expl="*p++ reads then moves; *++p moves then reads.")


def t_copy(r):
    w = r.choice(WORDS)
    return P(r, 'char d[20], *s = "%s", *t = d;\nwhile ((*t++ = *s++)) ;\nprintf("%%s %%d", d, (int)(t - d));' % w, expl="The loop copies the characters and the null, and t ends one past the null.")


family("String Manipulation", "String functions", [t_cmp, t_cat, t_cnt, t_rev_s], n=45, diff="medium")
family("String Manipulation", "Tracing string code", [t_ptrwalk, t_copy, t_rev_s, t_cnt], n=45, diff="medium", marks=2)


# ------------------------------------------------------------------ 4. Pointers
def t_pb(r):
    x, y = rr(r, 1, 9), rr(r, 1, 9)
    return P(r, 'int x = %d, y = %d;\nint *p = &x, *q = &y;\n*p = *p + *q;\nq = p;\n*q = *q * 2;\nprintf("%%d %%d", x, y);' % (x, y), expl="After q = p both pointers refer to x.")


def t_pp(r):
    x = rr(r, 1, 9)
    return P(r, 'int x = %d;\nint *p = &x;\nint *q = p;\n*q += 3;\nprintf("%%d %%d %%d", x, *p, p == q);' % x, expl="p and q hold the same address.")


def t_decl(r):
    return P(r, 'int *a, b;\nprintf("%d", (int)sizeof(b));', ask="With 4-byte int and 8-byte pointers, what does the program print?", expl="The star belongs only to a, so b is a plain int.") if r.random() < 0.3 else P(r, 'int a = %d;\nint *p = &a;\nint **q = &p;\n**q = **q * 2;\nprintf("%%d", a);' % rr(r, 1, 9), expl="Two dereferences of q reach a.")


def t_swapp(r):
    a, b = rr(r, 1, 9), rr(r, 1, 9)
    return P(r, 'int a = %d, b = %d;\nint *p = &a, *q = &b;\nint t = *p; *p = *q; *q = t;\nprintf("%%d %%d %%d %%d", a, b, *p, *q);' % (a, b), expl="Swapping the targets changes a and b; the pointers keep their targets.")


family("Pointer Fundamentals", "Pointer basics", [t_pb, t_pp, t_decl, t_swapp], n=45, diff="easy")


def t_pa(r):
    n = rr(r, 5, 8)
    vals = ", ".join(str(rr(r, 1, 9) * 10) for _ in range(n))
    k = rr(r, 1, 3)
    form = r.choice(["*p++", "*(p + %d) - *p" % k, "p[%d] + *(p + 1)" % k, "*p + *(p + %d)" % k])
    return P(r, 'int a[] = {%s};\nint *p = a;\nint v = %s;\nprintf("%%d %%d", v, (int)(p - a));' % (vals, form), expl="Check whether the expression moves the pointer.")


def t_pd(r):
    n = rr(r, 6, 12)
    i, j = rr(r, 0, n // 2 - 1), rr(r, n // 2, n - 1)
    t = r.choice(["int", "double", "char", "short"])
    return P(r, '%s a[%d];\n%s *p = &a[%d], *q = &a[%d];\nprintf("%%d %%d", (int)(q - p), (int)((char *)q - (char *)p));' % (t, n, t, i, j), ask="With char 1, short 2, int 4 and double 8 bytes, what does the program print?", expl="A pointer difference counts elements; casting to char * counts bytes.")


def t_pi(r):
    k = rr(r, 1, 6)
    t, s = r.choice([("int", 4), ("double", 8), ("short", 2), ("char", 1)])
    base = rr(r, 10, 90) * 100
    return nat(r, "A %s pointer p holds the address %d. What address does p + %d hold? (%s is %d bytes)" % (t, base, k, t, s), base + k * s, "p + k adds k x sizeof(*p) bytes.")


def t_inc(r):
    vals = [rr(r, 1, 9) for _ in range(4)]
    seq = r.choice(["x = *p++; y = *p++;", "x = *++p; y = (*p)++;", "(*p)++; p++; x = *p; y = *p++;", "x = *p++; y = *(p + 1);"])
    return P(r, 'int a[] = {%s};\nint *p = a;\nint x = 0, y = 0;\n%s\nprintf("%%d %%d %%d", x, y, (int)(p - a));' % (", ".join(map(str, vals)), seq), expl="Track both the pointer position and the array contents.")


family("Pointer Arithmetic", "Pointer arithmetic", [t_pa, t_pd, t_pi, t_inc], n=50, diff="medium")


def t_amp(r):
    n = rr(r, 4, 9)
    return P(r, 'int a[%d];\nprintf("%%d %%d", (int)((char *)(a + 1) - (char *)a), (int)((char *)(&a + 1) - (char *)&a));' % n, expl="a + 1 skips one element; &a + 1 skips the whole array.")


def t_rowp(r):
    R, C = rr(r, 2, 5), rr(r, 2, 6)
    return P(r, 'int m[%d][%d];\nprintf("%%d %%d", (int)((char *)(m + 1) - (char *)m), (int)((char *)(*m + 1) - (char *)*m));' % (R, C), expl="m + 1 skips a row; *m + 1 skips one int.")


def t_strs(r):
    ws = r.sample(WORDS, 3)
    i, j = rr(r, 0, 2), rr(r, 0, 3)
    return P(r, 'char *s[] = {"%s", "%s", "%s"};\nprintf("%%c %%s %%d", s[%d][%d], s[%d] + 1, (int)strlen(s[%d]));' % (ws[0], ws[1], ws[2], i, j, (i + 1) % 3, (i + 2) % 3), expl="s[i][j] is the j-th character of the i-th string.")


def t_idx2(r):
    R, C = rr(r, 2, 4), rr(r, 3, 5)
    i, j = rr(r, 0, R - 1), rr(r, 0, C - 1)
    vals = ", ".join(str(rr(r, 1, 9)) for _ in range(R * C))
    return P(r, 'int m[%d][%d] = {%s};\nprintf("%%d %%d %%d", m[%d][%d], *(*(m + %d) + %d), *(m[%d] + %d));' % (R, C, vals, i, j, i, j, i, j), expl="m[i][j] is *(*(m + i) + j).")


family("Pointers and Arrays", "Pointers & arrays", [t_amp, t_rowp, t_strs, t_idx2], n=50, diff="medium")


def t_decl_q(r):
    items = [("int *p[3]", "an array of 3 pointers to int"), ("int (*p)[3]", "a pointer to an array of 3 ints"), ("int *f(void)", "a function returning a pointer to int"),
             ("int (*f)(void)", "a pointer to a function returning int"), ("int *(*f)(int)", "a pointer to a function taking int and returning a pointer to int"),
             ("const int *p", "a pointer to a constant int"), ("int *const p", "a constant pointer to int"), ("int (*p[4])(int)", "an array of 4 pointers to functions taking int and returning int")]
    k = rr(r, 0, len(items) - 1)
    wrongs = [d for i, (_, d) in enumerate(items) if i != k]
    return mcq(r, "Which statement describes the declaration `%s;`?" % items[k][0], items[k][1], wrongs, "Read from the name outward: [] and () bind tighter than *.")


family("Pointers and Arrays", "Declarations", [t_decl_q], n=24, diff="medium")


def t_pf(r):
    a = rr(r, 1, 9)
    kind = r.choice(["inc", "set", "swap", "max"])
    if kind == "inc":
        return P(r, 'int n = %d;\nf(&n);\nf(&n);\nprintf("%%d", n);' % a, pre="void f(int *p) { *p = *p * 2 + 1; }", expl="Each call updates the caller's variable.")
    if kind == "set":
        return P(r, 'int a = %d, b = %d;\nint *p = &a;\nf(&p, &b);\n*p = 0;\nprintf("%%d %%d", a, b);' % (a, a + 1), pre="void f(int **pp, int *q) { *pp = q; }".replace("**", "* *"), expl="The call makes p point to b, so *p = 0 clears b.")
    if kind == "swap":
        b = rr(r, 1, 9)
        return P(r, 'int a = %d, b = %d;\nint *p = &a, *q = &b;\ng(p, q);\nprintf("%%d %%d", *p, *q);' % (a, b), pre="void g(int *x, int *y) { int *t = x; x = y; y = t; }", expl="Swapping the pointer copies changes nothing in the caller.")
    return P(r, 'int a = %d, b = %d;\n*m(&a, &b) = 0;\nprintf("%%d %%d", a, b);' % (a, rr(r, 1, 9)), pre="int *m(int *x, int *y) { return *x > *y ? x : y; }", expl="m returns the address of the larger variable.")


family("Pointers and Functions", "Pointers and functions", [t_pf], n=45, diff="medium")


def t_fp(r):
    a, b = rr(r, 2, 9), rr(r, 2, 9)
    return P(r, 'int (*f[3])(int, int) = {add, sub, mul};\nprintf("%%d", f[%d](%d, %d) + f[%d](%d, %d));' % (rr(r, 0, 2), a, b, rr(r, 0, 2), b, a), pre="int add(int a, int b) { return a + b; }\nint sub(int a, int b) { return a - b; }\nint mul(int a, int b) { return a * b; }", expl="f[i] selects the function; call it with the arguments.")


def t_void(r):
    x, k = rr(r, 1, 30), rr(r, 2, 9)
    return P(r, 'int x = %d;\nvoid *v = &x;\nint *p = v;\n*p = *p * %d;\nprintf("%%d %%d", x, *(int *)v + %d);' % (x, k, rr(r, 0, 9)), expl="A void pointer holds the address; casting it back reaches the same int.")


def t_endian(r):
    v = rr(r, 258, 70000)
    return P(r, 'int x = %d;\nunsigned char *p = (unsigned char *)&x;\nprintf("%%d %%d", p[0], p[1]);' % v, ask="On a little-endian machine, what does the program print?", expl="The least significant byte is stored first on a little-endian machine.")


def t_constq(r):
    stmts = [("const int *p = &a; *p = 1;", False), ("const int *p = &a; p = &b;", True), ("int *const p = &a; *p = 1;", True), ("int *const p = &a; p = &b;", False),
             ("const int *const p = &a; *p = 1;", False), ("int *p = &a; *p = 1; p = &b;", True)]
    s, ok = r.choice(stmts)
    return mcq(r, "With `int a, b;` declared, does the following compile without error?\n```c\n%s\n```" % s, "yes" if ok else "no", ["no" if ok else "yes", "only with a warning", "only in C++"], "const on the left of * protects the target; const on the right protects the pointer.")


family("Advanced Pointers", "Advanced pointers", [t_fp, t_void, t_endian, t_constq], n=70, diff="hard", marks=2)


# ------------------------------------------------------------------ 5. Memory, structs, unions
def t_alloc(r):
    n, m = rr(r, 2, 20), rr(r, 2, 20)
    kind = r.choice(["leak", "bytes", "calloc"])
    if kind == "leak":
        return nat(r, "With 4-byte int, how many bytes are leaked when this program ends?\n```c\nint *p = malloc(%d * sizeof(int));\np = malloc(%d * sizeof(int));\nfree(p);\n```" % (n, m), 4 * n, "The first block loses its only pointer.")
    if kind == "bytes":
        return nat(r, "How many bytes does `malloc(%d * sizeof(double) + %d)` request, with 8-byte double?" % (n, m), 8 * n + m, "n doubles plus m extra bytes.")
    return P(r, 'int *a = calloc(%d, sizeof(int));\nint s = 0;\nfor (int i = 0; i < %d; i++) s += a[i] + i;\nprintf("%%d", s);' % (n, n), expl="calloc zero-fills the block.")


def t_free(r):
    R = rr(r, 2, 9)
    return nat(r, "A program builds a %d-row table by allocating the array of row pointers and then each row separately with malloc. How many calls to free are needed to release everything?" % R, R + 1, "One free per row plus one for the pointer array.")


family("Dynamic Memory Allocation", "Dynamic allocation", [t_alloc, t_free], n=40, diff="medium")


def t_layout(r):
    kind = r.choice(["seg", "frames"])
    if kind == "frames":
        sz, mib = r.choice([16, 24, 32, 40, 48, 64, 80, 96, 128]), r.choice([1, 2, 4, 8, 16])
        return nat(r, "Each activation record of a recursive function takes %d bytes and the stack limit is %d MiB. About how many nested calls fit?" % (sz, mib), mib * 1048576 // sz, "limit / frame size.")
    var = r.choice([("a global array initialised with values", "data"), ("a global array with no initialiser", "BSS"), ("a local array", "stack"), ("memory obtained with calloc", "heap"),
                    ("the return address of the current call", "stack"), ("a string literal such as \"hello\"", "text"), ("a static global counter set to 0 explicitly or left unset", "BSS"), ("the body of a function", "text"),
                    ("a global int initialised to 5", "data"), ("a global int with no initialiser", "BSS"), ("a local int variable", "stack"), ("the block returned by malloc", "heap"),
                    ("a static local int with no initialiser", "BSS"), ("the machine instructions of main", "text"), ("a static local int initialised to 3", "data")])
    return mcq(r, "In which memory region does %s live?" % var[0], var[1], [x for x in ["stack", "heap", "data", "BSS", "text"] if x != var[1]], "Initialised statics in data, zero-initialised in BSS.")


def t_heapq(r):
    n, sz = rr(r, 2, 12), r.choice([4, 8, 16, 24, 32])
    kind = r.choice(["tot", "left", "ovh"])
    if kind == "tot":
        return nat(r, "A program allocates %d blocks of %d bytes each with malloc and never frees them. How many bytes of heap memory has it requested in total?" % (n, sz), n * sz, "blocks x size.")
    if kind == "left":
        k = rr(r, 1, n)
        return nat(r, "A program allocates %d blocks of %d bytes each and frees %d of them. How many bytes are still allocated?" % (n, sz, k), (n - k) * sz, "(n - freed) x size.")
    return nat(r, "A stack grows by %d bytes for each nested call and the program makes %d nested calls. How many bytes of stack do the activation records take?" % (sz, n * 10), sz * n * 10, "calls x frame size.")


family("Memory Organisation", "Memory layout", [t_layout, t_heapq], n=60, diff="easy")


def t_st(r):
    a, b = rr(r, 1, 9), rr(r, 1, 9)
    kind = r.choice(["copy", "ptr", "arr", "nest"])
    pre = "struct P { int x, y; };"
    if kind == "copy":
        return P(r, 'struct P a = {%d, %d}, b;\nb = a;\nb.x += 10;\nprintf("%%d %%d", a.x, b.x);' % (a, b), pre=pre, expl="Structure assignment copies every member.")
    if kind == "ptr":
        return P(r, 'struct P a = {%d, %d};\nstruct P *p = &a;\np->x += p->y;\n(*p).y = 0;\nprintf("%%d %%d", a.x, a.y);' % (a, b), pre=pre, expl="p->m is (*p).m.")
    if kind == "arr":
        return P(r, 'struct P t[3] = { {%d, %d}, {%d, %d}, {%d, %d} };\nint best = 0;\nfor (int i = 1; i < 3; i++) if (t[i].y > t[best].y) best = i;\nprintf("%%d", t[best].x);' % (a, b, b, a, a + b, rr(r, 1, 9)), pre=pre, expl="Find the index of the largest y and print its x.")
    return P(r, 'struct R r = { {%d, %d}, %d };\nr.p.x += r.k;\nprintf("%%d %%d", r.p.x, r.p.y);' % (a, b, rr(r, 1, 9)), pre=pre + "\nstruct R { struct P p; int k; };", expl="Nested members are reached with chained dots.")


family("Structures", "Structures", [t_st], n=45, diff="medium")


def t_pad(r):
    types = [("char", 1), ("short", 2), ("int", 4), ("double", 8)]
    k = rr(r, 3, 4)
    ms = [r.choice(types) for _ in range(k)]
    decl = "struct S { %s };" % " ".join("%s m%d;" % (t, i) for i, (t, _) in enumerate(ms))
    return P(r, 'printf("%%d", (int)sizeof(struct S));', pre=decl, ask="With char 1, short 2, int 4 and double 8 bytes, each aligned to its own size, what does the program print?", expl="Pad each member to its alignment and round the total up to the largest alignment.")


def t_union(r):
    kind = r.choice(["size", "endian"])
    if kind == "size":
        a, b = rr(r, 3, 12), r.choice(["int", "double", "short"])
        return P(r, 'printf("%%d", (int)sizeof(union U));', pre="union U { char c[%d]; %s v; };" % (a, b), ask="With char 1, short 2, int 4 and double 8 bytes, what does the program print?", expl="A union is as large as its biggest member, rounded to the largest alignment.")
    v = rr(r, 258, 60000)
    return P(r, 'union U u;\nu.i = %d;\nprintf("%%d %%d", u.c[0], u.c[1]);' % v, pre="union U { int i; unsigned char c[4]; };", ask="On a little-endian machine with 4-byte int, what does the program print?", expl="The union members share the same bytes.")


family("Structure Memory and Unions", "Padding and unions", [t_pad, t_union], n=45, diff="hard", marks=2)


def t_enum(r):
    a, b = rr(r, 2, 9), rr(r, 1, 4)
    return P(r, 'enum e { A, B = %d, C, D = %d, E };\nprintf("%%d %%d %%d", C, D, E);' % (a, b), expl="Each enumerator is one more than the previous one unless set.")


def t_bf(r):
    w, v = rr(r, 2, 5), rr(r, 5, 40)
    return P(r, 'struct F { unsigned x : %d; } f;\nf.x = %d;\nprintf("%%d", f.x);' % (w, v), expl="A %d-bit unsigned field keeps the value modulo %d." % (w, 2 ** w))


def t_td2(r):
    t = r.choice(["int", "char", "double", "short"])
    return P(r, 'typedef %s *PT;\nPT a, b;\nprintf("%%d %%d", (int)sizeof(b), (int)sizeof(*b));' % t, ask="With char 1, short 2, int 4, double 8 bytes and 8-byte pointers, what does the program print?", expl="PT is a pointer type for both names; *b has the pointed-to type.")


def t_td(r):
    return P(r, 'typedef int *IP;\nIP a, b;\nprintf("%d", (int)sizeof(b));', ask="With 4-byte int and 8-byte pointers, what does the program print?", expl="The typedef makes both names pointers.")


family("Advanced Data Types", "Advanced types", [t_enum, t_bf, t_td, t_td2], n=60, diff="medium")


# ------------------------------------------------------------------ 6. Advanced C
def t_bits(r):
    kind = r.choice(["set", "cnt", "xor", "shift", "pow2", "mask"])
    x = rr(r, 1, 255)
    k = rr(r, 0, 7)
    if kind == "set":
        return P(r, 'unsigned x = %d;\nx |= 1u << %d;\nx &= ~(1u << %d);\nx ^= 1u << %d;\nprintf("%%u", x);' % (x, k, rr(r, 0, 7), rr(r, 0, 7)), expl="Set, clear and toggle bits with masks.")
    if kind == "cnt":
        return P(r, 'unsigned x = %d;\nint c = 0;\nwhile (x) { x &= x - 1; c++; }\nprintf("%%d", c);' % x, expl="Each iteration clears the lowest set bit, so c is the number of one bits.")
    if kind == "xor":
        return P(r, 'int a = %d, b = %d;\na ^= b; b ^= a; a ^= b;\nprintf("%%d %%d", a, b);' % (x, rr(r, 1, 255)), expl="Three XORs exchange two values.")
    if kind == "shift":
        return P(r, 'unsigned char c = %d;\nc = c << %d;\nprintf("%%d %%d", c, %d >> %d);' % (x, rr(r, 1, 3), x, rr(r, 1, 3)), expl="Bits shifted out of the 8-bit unsigned char are lost.")
    if kind == "pow2":
        return P(r, 'unsigned x = %d;\nprintf("%%d", (x & (x - 1)) == 0);' % r.choice([1, 2, 6, 8, 12, 16, 33, 64, 100, 128, 255, 256]), expl="x & (x - 1) is zero exactly for powers of two (and zero).")
    return P(r, 'unsigned x = %d;\nprintf("%%u %%u", (x >> %d) & 7, x & -x);' % (rr(r, 1, 255), rr(r, 0, 5)), expl="(x >> k) & 7 extracts three bits starting at k; x & -x isolates the lowest set bit.")


family("Bitwise Operations", "Bitwise operations", [t_bits], n=60, diff="medium")


def t_mac(r):
    a, b = rr(r, 2, 9), rr(r, 1, 5)
    kind = r.choice(["sq", "div", "max", "twice"])
    if kind == "sq":
        return P(r, 'int a = %d;\nprintf("%%d", SQ(a + %d));' % (a, b), pre="#define SQ(x) x * x", expl="The argument text is pasted without parentheses.")
    if kind == "div":
        return P(r, 'printf("%%d", %d / SQ(%d));' % (a * a * 10, a), pre="#define SQ(x) x * x", expl="The expansion is %d / %d * %d." % (a * a * 10, a, a))
    if kind == "max":
        return P(r, 'int x = %d, y = %d;\nint m = MAX(x++, y);\nprintf("%%d %%d", m, x);' % (a, rr(r, 1, 9)), pre="#define MAX(a, b) ((a) > (b) ? (a) : (b))", expl="The macro evaluates its argument x++ twice when it is the larger one.")
    return P(r, 'int i = %d;\nprintf("%%d", DBL(i + %d));' % (a, b), pre="#define DBL(x) ((x) + (x))", expl="Parenthesised macros expand safely.")


family("Preprocessor Directives", "Macros & scope", [t_mac], n=40, diff="medium", marks=2)


def t_io(r):
    kind = r.choice(["ret", "fmt", "pc"])
    if kind == "ret":
        w = r.choice(WORDS)
        return P(r, 'printf("%%d", printf("%s"));' % w, expl="printf returns the number of characters printed.")
    if kind == "fmt":
        return P(r, 'printf("[%%%dd][%%-%dd][%%0%dd]", %d, %d, %d);' % (rr(r, 4, 7), rr(r, 3, 6), rr(r, 3, 6), rr(r, 1, 99), rr(r, 1, 99), rr(r, 1, 99)), expl="Width, left alignment and zero padding.")
    return P(r, 'int n = %d;\nprintf("%%x %%o %%c", n, n, n);' % rr(r, 65, 90), expl="The same value printed in hexadecimal, octal and as a character.")


family("Input/Output and File Handling", "Input and output", [t_io], n=60, diff="medium")


def t_seq(r):
    ex = [("i = i++ + 1;", "undefined behaviour"), ("a[i] = i++;", "undefined behaviour"), ("x = (y = 3, y + 1);", "well defined"), ("if (i++ && i == 2) ;", "well defined"),
          ("x = y++ + y++;", "undefined behaviour"), ("i = i + 1;", "well defined"), ("f(g(), h());", "well defined, with the order of g and h unspecified"),
          ("x = a[i++] + a[i++];", "undefined behaviour"), ("j = (i++, i * 2);", "well defined")]
    s, v = r.choice(ex)
    wrong = ["well defined", "undefined behaviour", "well defined, with the order of g and h unspecified", "a compile-time error"]
    return mcq(r, "What is the status of the C statement `%s`?" % s, v, [w for w in wrong if w != v], "Two unsequenced modifications of one object are undefined; an unspecified order allows several valid results.")


def t_ub(r):
    items = [("signed integer overflow", "undefined"), ("unsigned integer overflow", "defined (wraps)"), ("the size of int", "implementation-defined"), ("order of evaluating function arguments", "unspecified"),
             ("dereferencing a NULL pointer", "undefined"), ("right shift of a negative signed value", "implementation-defined"), ("using a pointer after free", "undefined"), ("division of an integer by zero", "undefined"),
             ("whether plain char is signed", "implementation-defined")]
    s, v = r.choice(items)
    cats = ["undefined", "defined (wraps)", "implementation-defined", "unspecified"]
    return mcq(r, "In the C standard, %s is:" % s, v, [c for c in cats if c != v], "Signed overflow and invalid pointers are undefined; sizes and signedness are implementation-defined.")




def t_prof(r):
    items = [("Which gcc flag stores debugging information for gdb?", "-g", ["-O2", "-c", "-l"]), ("Which command compiles x.c to an object file without linking?", "gcc -c x.c", ["gcc x.c", "gcc -o x x.c", "gcc -l x.c"]),
             ("A program is run as ./a.out p q r. What is argc?", "4", ["3", "2", "5"]), ("In that run, argv[0] is", "the program name", ["p", "the argument count", "NULL"]),
             ("Which tool reports use after free and buffer overflows with line numbers when the program is built with -fsanitize=address?", "AddressSanitizer", ["gprof", "make", "ar"]),
             ("A Makefile target is rebuilt when", "a dependency is newer than the target", ["the target is newer", "always", "never"]), ("Which gdb command shows the call stack after a crash?", "bt", ["next", "list", "step"]),
             ("Which flag enables most warnings in gcc?", "-Wall", ["-g", "-lm", "-E"]), ("Which gcc option stops after preprocessing?", "-E", ["-c", "-S -o", "-g"]),
             ("An 'undefined reference to f' error is reported by the", "linker", ["preprocessor", "compiler front end", "loader only"])]
    q, a, w = r.choice(items)
    return mcq(r, q, a, w, "Standard tool usage.")




def t_intro(r):
    items = [("Which step turns #include lines into the contents of header files?", "preprocessing", ["compilation", "linking", "loading"]),
             ("A call to a function that is declared but never defined fails at", "link time", ["preprocessing", "compile time", "run time only"]),
             ("How many tokens are in `x = y + 10;`?", "6", ["5", "4", "7"]), ("Which of these is a valid C identifier?", "_count2", ["2count", "my-var", "float"]),
             ("What does the scanner read `a+++b` as?", "a++ + b", ["a + ++b", "a + + + b", "(a+)++b"]), ("Which file is produced by the assembler?", "an object file", ["an executable", "a header", "a preprocessed file"]),
             ("Where does execution of a C program begin?", "main", ["the first function defined", "the last function", "a function named start"]),
             ("C is a", "case-sensitive language", ["case-insensitive language", "language without keywords", "language with dynamic scoping"]),
             ("Which of these is NOT a keyword in C?", "main", ["register", "volatile", "goto"]), ("A prototype tells the compiler", "the types of a function's parameters and result", ["the body of the function", "where the object code is", "the address of the function"])]
    q, a, w = r.choice(items)
    return mcq(r, q, a, w, "Basic facts about the structure and the build of a C program.")




# ------------------------------------------------------------------ extra variety (added after the first audit)
KEYWORDS = {"int", "float", "char", "if", "else", "for", "while", "do", "return", "void", "double", "long", "short", "static", "struct", "union", "enum", "switch", "case", "default",
            "break", "continue", "goto", "sizeof", "typedef", "const", "volatile", "register", "extern", "auto", "signed", "unsigned"}


def t_idents(r):
    pool = ["total", "_x1", "2nd", "my-var", "float", "Count", "count", "x_y", "int", "a b", "$val", "_", "NUM2", "while", "rate%", "sum1", "9lives", "var.name", "Static", "main"]
    pick = r.sample(pool, 5)
    ok = [w for w in pick if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", w) and w not in KEYWORDS]
    return nat(r, "How many of these are valid C identifiers: %s?" % ", ".join("`%s`" % w for w in pick), len(ok), "An identifier uses letters, digits and underscores, does not start with a digit and is not a keyword.")


def t_tokens(r):
    a, b, c = r.sample(["x", "y", "total", "n", "count", "p"], 3)
    forms = [("%s = %s + %d;" % (a, b, rr(r, 1, 99)), 6), ("%s = %s * (%s + %d);" % (a, b, c, rr(r, 1, 9)), 10), ("if (%s > %d) %s++;" % (a, rr(r, 1, 9), b), 9),
             ("%s += %s - %d;" % (a, b, rr(r, 1, 9)), 6), ("return %s;" % a, 3), ("while (%s) %s--;" % (a, b), 8)]
    s, n = r.choice(forms)
    return nat(r, "How many tokens does the compiler's scanner find in the statement `%s`?" % s, n, "Count keywords, identifiers, constants, operators and punctuators; spaces are not tokens.")


def t_munch(r):
    a, b = rr(r, 2, 9), rr(r, 2, 9)
    form = r.choice(["a+++b", "a---b", "a- -b", "a+ +b"])
    return P(r, 'int a = %d, b = %d;\nint x = %s;\nprintf("%%d %%d %%d", x, a, b);' % (a, b, form), expl="The scanner takes the longest valid token each time, so +++ is ++ followed by +.")


SCEN = [("A program calls a function that has a prototype but no definition anywhere.", "link time"), ("A statement is missing its closing semicolon.", "compile time"), ("A header file named in #include does not exist.", "preprocessing"),
        ("A variable is used without having been declared.", "compile time"), ("An integer is divided by zero while the program runs.", "run time"), ("A macro is used with the wrong number of arguments.", "preprocessing"),
        ("A program writes beyond the end of an array and crashes.", "run time"), ("Two source files both define the same global function.", "link time"), ("A string literal is assigned to an int variable without a cast.", "compile time"),
        ("A call passes the wrong number of arguments to a function with a visible prototype.", "compile time"), ("The program opens a file that does not exist and then reads from a NULL FILE pointer.", "run time"),
        ("A #define replaces a name by an expression before the compiler sees the code.", "preprocessing")]


def t_stage(r):
    s, a = r.choice(SCEN)
    return mcq(r, "At which stage is the following problem reported? %s" % s, a, [x for x in ["preprocessing", "compile time", "link time", "run time"] if x != a], "Each build step reports its own kind of error.")


family("Introduction to C", "Program structure and build", [t_idents, t_tokens, t_munch, t_stage, t_intro], n=60, diff="easy")


def t_more_seq(r):
    return t_seq(r)


EXTRA_UB = [("modifying a string literal", "undefined"), ("reading an uninitialised local int", "undefined (indeterminate value)"), ("the result of -7 / 2 in C99", "defined (-3)"), ("the result of -7 % 2 in C99", "defined (-1)"),
            ("a negative shift count", "undefined"), ("converting 300 to unsigned char", "defined (44)"), ("comparing two unrelated pointers with <", "undefined"), ("the size of long", "implementation-defined"),
            ("a[10] for int a[10]", "undefined"), ("free called twice on the same pointer", "undefined"), ("order of evaluation of a() + b()", "unspecified"), ("INT_MAX + 1", "undefined"),
            ("the value of 'a' in the execution character set", "implementation-defined"), ("returning the address of a local variable and using it", "undefined"), ("assigning 3.9 to an int", "defined (3)"), ("a left shift that moves a 1 into the sign bit of a signed int", "undefined"), ("the number of bits in a byte", "implementation-defined"), ("order of evaluation of the operands of +", "unspecified"),
            ("reading a union member other than the one last written", "implementation-defined or unspecified, depending on the type"), ("casting a pointer to an int and back", "implementation-defined"), ("INT_MIN / -1", "undefined"), ("memcpy between overlapping regions", "undefined"), ("a missing return value used by the caller", "undefined")]


def t_ub2(r):
    s, v = r.choice(EXTRA_UB)
    cats = ["undefined", "defined (-3)", "defined (-1)", "defined (44)", "defined (3)", "implementation-defined", "unspecified", "undefined (indeterminate value)"]
    wrong = [c for c in cats + ["implementation-defined or unspecified, depending on the type"] if c != v and not c.startswith("defined")] + ["defined"]
    return mcq(r, "How does the C standard treat %s?" % s, v, wrong[:3] if len(wrong) >= 3 else wrong, "Compare with the categories of undefined, unspecified, implementation-defined and defined behaviour.")


family("C Behaviour and Common Errors", "Behaviour left open", [t_ub, t_ub2], n=70, diff="easy")
family("C Behaviour and Common Errors", "Sequence points", [t_seq], n=40, diff="medium")


def t_prof2(r):
    n = rr(r, 2, 8)
    names = ["prog", "a.out", "tool"]
    args = r.sample(["x", "yes", "data.txt", "-v", "42", "hello", "out"], n - 1)
    kind = r.choice(["argc", "len", "last"])
    cmd = "./%s %s" % (r.choice(names), " ".join(args))
    if kind == "argc":
        return nat(r, "A program is run as `%s`. What is the value of argc?" % cmd, n, "argc counts the program name and every argument.")
    if kind == "len":
        i = rr(r, 1, n - 1)
        return nat(r, "A program is run as `%s`. What is strlen(argv[%d])?" % (cmd, i), len(args[i - 1]), "argv[0] is the program name; the arguments start at argv[1].")
    return mcq(r, "A program is run as `%s`. What is argv[argc - 1]?" % cmd, args[-1], [x for x in (args + ["./prog"]) if x != args[-1]][:3] if len(args) > 1 else ["./prog", "NULL", "argc"], "The last argument is at index argc - 1.")


def t_make(r):
    targets = [("app", ["main.o", "util.o"]), ("main.o", ["main.c", "util.h"]), ("util.o", ["util.c", "util.h"])]
    edited = r.choice(["util.h", "main.c", "util.c"])
    rebuilt = [t for t, deps in targets if edited in deps] if edited != "util.h" else ["main.o", "util.o"]
    if edited == "main.c":
        rebuilt = ["main.o"]
    if edited == "util.c":
        rebuilt = ["util.o"]
    cnt = len(rebuilt) + 1                                     # app is relinked as well
    return nat(r, "A Makefile has the rules: app: main.o util.o; main.o: main.c util.h; util.o: util.c util.h. After editing only %s, how many targets does make rebuild (counting app)?" % edited, cnt, "Rebuild the object files that depend on the edited file, then relink app.")


family("Professional C Development", "Professional C", [t_prof, t_prof2, t_make], n=60, diff="easy")
