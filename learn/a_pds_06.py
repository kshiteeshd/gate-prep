"""C Programming and Data Structures · Module 6: Advanced C and Professional Programming (chapters 26-30)."""
from content import clib
from learn import Ex
from learn.author import Author

A = Author("PDS")
A.section("6. Advanced C and Professional Programming")


def out(body, pre=""):
    return clib.run(body, pre).strip()


# =============================================================================================== 6.1
A.chapter("Bitwise Operations", "6.1 Bitwise Operations")

A.lesson("pds-adv-bits", "AND, OR, XOR, NOT, shifts and bit masks",
         key="Bitwise operators work on every bit of their operands at once. AND clears bits, OR sets bits, XOR toggles bits, and NOT flips all bits. A left shift by k multiplies by 2^k and a right shift divides by 2^k. With these, any single bit can be tested, set, cleared or toggled using a mask.",
         analogy=("🎛️", "A row of light switches", "Each bit is a switch. AND with a mask keeps only the switches you name, OR with a mask turns chosen switches on, XOR with a mask flips chosen switches, and a shift slides the whole row left or right."),
         defs=[("Bitwise operator", "An operator that combines or changes the individual bits of integer operands: & | ^ ~ << >>."),
               ("Bit mask", "A value with ones in the positions of interest, combined with another value to read or change those bits."),
               ("Arithmetic right shift", "A right shift that copies the sign bit into the vacated positions, keeping the sign of a negative number."),
               ("Parity", "Whether the number of one bits in a value is even or odd, equal to the XOR of all its bits.")],
         parts=[dict(h="The six operators", md="""| Operator | Rule per bit | Typical use |
|---|---|---|
| `a & b` | 1 only if both are 1 | clear bits, test a bit |
| a &#124; b | 1 if either is 1 | set bits |
| `a ^ b` | 1 if the bits differ | toggle bits, swap, find the odd one out |
| `~a` | flip every bit | complement a mask |
| `a << k` | shift left, fill 0 | multiply by 2^k |
| `a >> k` | shift right | divide by 2^k; sign fill is implementation defined for negative signed values |

Useful identities: `x ^ x = 0`, `x ^ 0 = x`, `x & (x - 1)` clears the lowest set bit, `x & -x` isolates it, and `(x & (x - 1)) == 0` tests for a power of two (or zero). The precedence from high to low is `~`, shifts, `&`, `^`, `|`, and all rank **below** `==`, so parenthesise comparisons."""),
                dict(h="Test, set, clear, toggle", md="""For bit number `k` counted from 0 at the right:

| Task | Expression |
|---|---|
| test | `(x >> k) & 1` or `x & (1 << k)` |
| set | x &#124;= (1 << k) |
| clear | `x &= ~(1 << k)` |
| toggle | `x ^= (1 << k)` |

To extract a field of w bits starting at bit k use `(x >> k) & ((1 << w) - 1)`. Counting the one bits in a loop `while (x) { x &= x - 1; c++; }` runs once for each set bit, so its cost is the number of ones, not the word length."""),
                dict(h="Shifts, widths and signedness", md="""Shifting left by k multiplies by 2^k as long as the result fits; bits that fall off the end are lost, so for an 8-bit unsigned value `200 << 1` stored back is 144. Shifting by a count at least the width of the type, or by a negative count, is undefined. Right shifting an **unsigned** value is a logical shift (zeros enter on the left); for a negative **signed** value most compilers use an arithmetic shift, so `-16 >> 2` is -4.

Bitwise operators promote small types to int first. `unsigned char c = 0x0F; ~c` is a negative int (`0xFFFFFFF0`), and assigning it back to a char gives `0xF0`.""")],
         examples=[Ex("Test and set", "What does this print?\n```c\nunsigned x = 0x29;\nx |= (1u << 2);\nx &= ~(1u << 0);\nprintf(\"%u\", x);\n```", ["0x29 = 101001. Setting bit 2 gives 101101 = 0x2D.", "Clearing bit 0 gives 101100 = 44."], "**44**", verify=lambda: out('unsigned x = 0x29; x |= (1u << 2); x &= ~(1u << 0); printf("%u", x);')),
                   Ex("Counting set bits", "How many times does the loop body run for x = 0xB4?\n```c\nint c = 0;\nwhile (x) { x &= x - 1; c++; }\n```", ["0xB4 = 10110100 has four ones.", "Each iteration clears the lowest set bit."], "**4**", verify=lambda: bin(0xB4).count("1")),
                   Ex("XOR trick", "What is printed?\n```c\nint a = 12, b = 7;\na ^= b; b ^= a; a ^= b;\nprintf(\"%d %d\", a, b);\n```", ["The three XORs exchange the values without a temporary.", "a = 7 and b = 12."], "**7 12**", verify=lambda: out('int a = 12, b = 7; a ^= b; b ^= a; a ^= b; printf("%d %d", a, b);')),
                   Ex("Shift with wrap", "What does this print?\n```c\nunsigned char c = 200;\nc = c << 1;\nprintf(\"%d\", c);\n```", ["200 << 1 = 400 as an int.", "Storing in an 8-bit unsigned keeps 400 mod 256 = 144."], "**144**", verify=lambda: out('unsigned char c = 200; c = c << 1; printf("%d", c);')),
                   Ex("Odd one out", "An array holds every value twice except one. What does the XOR of all elements of {5, 9, 5, 3, 9} give?", ["Equal values cancel in pairs because x ^ x = 0.", "Only 3 remains."], "**3**", verify=lambda: 5 ^ 9 ^ 5 ^ 3 ^ 9)],
         traps=[("& versus &&", "& works on bits and does not short-circuit; && works on truth values."),
                ("Comparison binds tighter", "x & 1 == 0 is x & (1 == 0); parenthesise."),
                ("Shifting signed negatives", "Right shift of a negative signed value is implementation defined; left shift is undefined."),
                ("~ on small types", "The operand is promoted to int first, so the result has more bits than expected.")],
         quick=[("x & (x - 1) does", ["sets the lowest bit", "clears the lowest set bit", "negates x", "doubles x"], 1, "It removes the rightmost one."),
                ("To toggle bit 3 of x use", ["x |= 8", "x &= ~8", "x ^= 8", "x <<= 3"], 2, "XOR with the mask flips it."),
                ("0x0F << 4 equals", ["0xF0", "0xFF", "0x0F", "0xF00"], 0, "Multiply by 16."),
                ("The XOR of a value with itself is", ["itself", "all ones", "0", "undefined"], 2, "Equal bits differ nowhere.")],
         summary=["& tests and clears, | sets, ^ toggles, ~ flips all bits.", "x << k multiplies by 2^k, x >> k divides by 2^k; bits shifted off are lost.", "x & (x - 1) clears the lowest set bit; (x & (x - 1)) == 0 detects a power of two.", "Test (x >> k) & 1; set x |= 1 << k; clear x &= ~(1 << k); toggle x ^= 1 << k.", "Parenthesise bit tests, because == binds tighter than &."],
         subs=["Bitwise operations"], weight=5)

# =============================================================================================== 6.2
A.chapter("Preprocessor Directives", "6.2 Preprocessor Directives")

A.lesson("pds-adv-preproc", "Macros, parameterised macros and conditional compilation",
         key="The preprocessor rewrites the program text before compilation. #define replaces tokens, and a function-like macro substitutes its arguments textually, with no evaluation and no extra parentheses. That is why macros need parentheses around every parameter and the whole body, and why arguments with side effects can run more than once.",
         analogy=("✂️", "Find and replace in a document", "A macro is a find-and-replace that happens before anyone reads the text for meaning. It pastes the exact words of the argument, so 2 + 3 pasted into a * x becomes a * 2 + 3."),
         defs=[("Macro", "A name defined with #define that the preprocessor replaces with a sequence of tokens."),
               ("Function-like macro", "A macro with parameters, expanded by substituting the argument text into the body."),
               ("Conditional compilation", "Including or excluding source lines before compilation using directives such as #ifdef, #if and #endif."),
               ("Include guard", "A #ifndef, #define and #endif wrapper that prevents a header file's contents from being included twice.")],
         parts=[dict(h="Object-like and function-like macros", md="""```c
#define N 10
#define SQ(x) x * x            /* wrong: no parentheses */
#define SQ2(x) ((x) * (x))     /* correct */
```

`SQ(a + 1)` expands to `a + 1 * a + 1`, not `(a + 1)^2`; `100 / SQ(5)` expands to `100 / 5 * 5` which is 100. With `SQ2`, `SQ2(i++)` becomes `((i++) * (i++))` and modifies i twice, which is undefined. Macros have no type checking and no scope; they are expanded from the point of definition to the end of the file or an `#undef`. A macro name is not expanded inside a string literal."""),
                dict(h="Operators # and ##, and the expansion rule", md="""Inside a macro body, `#x` turns the argument into a string, `##` pastes two tokens, and the standard predefined names are `__FILE__`, `__LINE__`, `__DATE__` and `__TIME__`.

```c
#define STR(x) #x            /* STR(a+b) is "a+b" */
#define JOIN(a, b) a##b      /* JOIN(x, 1) is the name x1 */
```

The preprocessor rescans the result for more macros but never expands a macro inside its own expansion, so `#define x x + 1` is safe. A macro with a trailing `;` in its body adds an empty statement and can break `if ... else`."""),
                dict(h="Conditional compilation and headers", md="""| Directive | Meaning |
|---|---|
| `#ifdef NAME` / `#ifndef NAME` | include the lines if NAME is (not) defined |
| `#if expr` | include if the constant expression is non-zero |
| `#else`, `#elif`, `#endif` | alternatives and the end |
| `#include <f.h>` / `#include "f.h"` | search system directories / search the current directory first |

A header should be wrapped in an include guard: `#ifndef POINT_H`, `#define POINT_H` ... `#endif`. Declarations (prototypes, types, `extern` variables) go in headers; definitions of functions and variables go in one `.c` file, otherwise the linker reports multiple definitions.""")],
         examples=[Ex("Missing parentheses", "What does this print?\n```c\n#define SQ(x) x * x\nint a = 3;\nprintf(\"%d\", SQ(a + 1));\n```", ["SQ(a + 1) expands to a + 1 * a + 1.", "That is 3 + 3 + 1 = 7, not 16."], "**7**", verify=lambda: out('int a = 3; printf("%d", SQ(a + 1));', '#define SQ(x) x * x')),
                   Ex("Division with a macro", "What does this print?\n```c\n#define SQ(x) x * x\nprintf(\"%d\", 100 / SQ(5));\n```", ["100 / SQ(5) becomes 100 / 5 * 5.", "Left to right: 20 * 5 = 100."], "**100**", verify=lambda: out('printf("%d", 100 / SQ(5));', '#define SQ(x) x * x')),
                   Ex("Side effects in a macro", "What is printed?\n```c\n#define MAX(a, b) ((a) > (b) ? (a) : (b))\nint x = 5, y = 3;\nint m = MAX(x++, y);\nprintf(\"%d %d\", m, x);\n```", ["The expansion is ((x++) > (y) ? (x++) : (y)).", "x++ > y is true (5 > 3, x becomes 6), so the second x++ yields 6 and x becomes 7."], "**6 7**", verify=lambda: out('int x = 5, y = 3; int m = MAX(x++, y); printf("%d %d", m, x);', '#define MAX(a, b) ((a) > (b) ? (a) : (b))')),
                   Ex("Stringizing and pasting", "What is printed?\n```c\n#define STR(x) #x\n#define ADD(a, b) a##b\nint xy = 42;\nprintf(\"%s %d\", STR(hi), ADD(x, y));\n```", ["STR(hi) becomes the string \"hi\".", "ADD(x, y) becomes the identifier xy, whose value is 42."], "**hi 42**", verify=lambda: out('int xy = 42; printf("%s %d", STR(hi), ADD(x, y));', '#define STR(x) #x\n#define ADD(a, b) a##b'))],
         traps=[("Unparenthesised macro bodies", "Wrap each parameter and the whole body in parentheses."),
                ("Side effects in arguments", "An argument used twice in the body is evaluated twice."),
                ("Macro versus function", "Macros are not type checked and have no scope; they cost no call but can grow the code."),
                ("Semicolon after a macro", "#define N 10; puts the semicolon into every use.")],
         quick=[("Macros are expanded by", ["the compiler back end", "the preprocessor", "the linker", "the loader"], 1, "Expansion happens before compilation."),
                ("#define SQ(x) x*x then SQ(2+3) equals", ["25", "11", "10", "undefined"], 1, "2 + 3 * 2 + 3 = 11."),
                ("Which prevents a header being included twice?", ["#pragma once only", "an include guard", "extern", "static"], 1, "#ifndef, #define, #endif."),
                ("#x in a macro body", ["pastes tokens", "turns the argument into a string", "defines x", "undefines x"], 1, "It is the stringizing operator.")],
         summary=["Macros replace text before compilation; they have no type and no scope.", "Parenthesise every parameter and the whole body of a function-like macro.", "An argument used twice is evaluated twice, so side effects repeat.", "# stringizes and ## pastes tokens.", "Use include guards in headers; definitions belong in one .c file."],
         subs=["Macros & scope"], weight=3)

# =============================================================================================== 6.3
A.chapter("Input/Output and File Handling", "6.3 Input/Output and File Handling")

A.lesson("pds-adv-io", "printf, scanf, format specifiers and file operations",
         key="printf and scanf are driven by a format string whose specifiers must match the argument types. scanf stores through pointers and returns how many items it read. Files are used through a FILE pointer: open with fopen and a mode, read or write, test for end of file, and always fclose.",
         analogy=("🚰", "Pipes with labelled taps", "A format string is a set of labelled taps: %d lets an integer through, %s a word. Connecting the wrong tap to a pipe makes garbage flow. A file is a long pipe you must open and close."),
         defs=[("Format string", "The first argument of printf or scanf, containing ordinary text and conversion specifiers that say how each argument is converted."),
               ("Return value of scanf", "The number of input items successfully assigned, or EOF if input ended before the first conversion."),
               ("FILE pointer", "A pointer to a library object that represents an open file stream and tracks the current position."),
               ("End of file", "The condition set when a read attempts to go past the last byte, signalled by EOF or by feof.")],
         parts=[dict(h="printf and scanf", md="""| Specifier | Type | Notes |
|---|---|---|
| `%d` `%i` | int | `%u` unsigned, `%x` hex, `%o` octal |
| `%f` `%lf` | float / double | in printf both print a double; scanf needs `%lf` for double |
| `%c` | char | in scanf does **not** skip white space |
| `%s` | char array | scanf stops at white space |
| `%p` | pointer | address |
| `%%` | a percent sign | |

`printf("%5.2f", x)` uses width 5 and 2 decimals; `%-5d` left-aligns. printf returns the number of characters printed, so `printf("%d", printf("ab"))` prints `ab2`. scanf needs **addresses**: `scanf("%d", &n)`. Missing the `&` is a common bug. scanf returns the count of items assigned; a non-numeric input for `%d` leaves the text unread, so loops must check the return value."""),
                dict(h="Files", md="""```c
FILE *f = fopen("data.txt", "r");
if (f == NULL) { perror("open"); return 1; }
int x, sum = 0;
while (fscanf(f, "%d", &x) == 1) sum += x;
fclose(f);
```

| Mode | Meaning |
|---|---|
| `"r"` | read; file must exist |
| `"w"` | write; **truncates** or creates |
| `"a"` | append at the end |
| `"r+"`, `"w+"`, `"a+"` | read and write variants |
| add `b` | binary mode, as in `"rb"` |

`fgets`, `fputs`, `fgetc`, `fputc`, `fprintf`, `fscanf` mirror the console versions, and `fread` and `fwrite` move blocks of bytes. `fseek(f, off, SEEK_SET)`, `ftell` and `rewind` move and report the position. `stdin`, `stdout` and `stderr` are predefined streams."""),
                dict(h="End-of-file loops", md="""Never loop on `while (!feof(f))` alone: `feof` becomes true only **after** a read has failed, so the loop body runs once more with stale data. Test the return value of the read instead: `while ((c = fgetc(f)) != EOF)` (store in an `int`, not a `char`) or `while (fscanf(...) == 1)`.

Output is usually **buffered**: `printf` text without a newline may not appear until the buffer is flushed by a newline (on a terminal), `fflush`, or program exit. `stderr` is unbuffered.""")],
         examples=[Ex("printf return value", "What does this print?\n```c\nprintf(\"%d\", printf(\"hello\"));\n```", ["The inner printf prints hello and returns 5.", "The outer prints 5, so the output is hello5."], "**hello5**", verify=lambda: out('printf("%d", printf("hello"));')),
                   Ex("scanf return", "The input is `12 abc`. What is printed?\n```c\nint a, b;\nint r = scanf(\"%d %d\", &a, &b);\nprintf(\"%d\", r);\n```", ["12 is read into a; abc cannot be read as an integer.", "Only one item was assigned: r = 1."], "**1**", verify=lambda: 1),
                   Ex("Width and precision", "What does `printf(\"[%08.3f]\", 3.14159);` print?", ["3 decimals give 3.142 (5 characters).", "Width 8 with zero padding: 0003.142."], "**[0003.142]**", verify=lambda: out('printf("[%08.3f]", 3.14159);')),
                   Ex("File modes", "A file holds `5 6 7`. A program opens it with \"w\" and closes it without writing. How many integers can a later \"r\" read from it?", ["\"w\" truncates the file to zero length.", "Nothing is left to read: 0."], "**0**", verify=lambda: 0)],
         traps=[("Missing & in scanf", "scanf needs addresses; scanf(\"%d\", n) passes a value and is undefined."),
                ("%c after a number", "A leftover newline is read by %c; use \" %c\" to skip white space."),
                ("while (!feof(f))", "It runs once too often; test the read's return value."),
                ("Mode \"w\" destroys data", "It truncates an existing file; use \"a\" to add.")],
         quick=[("printf(\"%d\", printf(\"ab\")) prints", ["ab", "2", "ab2", "2ab"], 2, "The inner call prints ab and returns 2."),
                ("fopen with \"w\" on an existing file", ["appends", "truncates it", "fails", "reads it"], 1, "The old contents are lost."),
                ("scanf returns", ["the number read", "the number of items assigned", "always 0", "the first value"], 1, "Items successfully assigned, or EOF."),
                ("fgetc returns an", ["char", "int so EOF can be distinguished", "unsigned char", "void"], 1, "EOF is -1 and needs the wider type.")],
         summary=["Format specifiers must match the argument types; scanf needs addresses.", "printf returns the number of characters printed; scanf the number of items assigned.", "fopen modes: r read, w truncate and write, a append; always check for NULL and fclose.", "Test the return of the read call; feof is true only after a failed read.", "fgetc returns int so EOF can be told apart from a character."],
         subs=["Input and output"], weight=3)

# =============================================================================================== 6.4
A.chapter("C Behaviour and Common Errors", "6.4 C Behaviour and Common Errors")

A.lesson("pds-adv-behaviour", "Behaviour left open: undefined, unspecified and implementation-defined",
         key="The C standard leaves some behaviour open. Implementation-defined behaviour is chosen and documented by the compiler. Unspecified behaviour allows several valid results. Behaviour that is undefined places no requirement at all, so any result, including a crash, is allowed. Exam questions with undefined behaviour have no single correct output.",
         analogy=("📜", "A rulebook with gaps", "Implementation-defined: the rule says 'ask the referee, they will tell you'. Unspecified: any of several referee decisions is fine. Behaviour undefined: the rulebook is silent and anything may happen, including the game being cancelled."),
         defs=[("Behaviour that is undefined", "Behaviour for which the standard imposes no requirements, so the program may crash, give any result or appear to work."),
               ("Unspecified behaviour", "Behaviour for which the standard allows two or more outcomes and does not say which is chosen, such as the order of evaluating function arguments."),
               ("Implementation-defined behaviour", "Behaviour that depends on the compiler or platform, which must document its choice, such as the size of int."),
               ("Sequence point", "A point in execution at which all earlier side effects are complete and no later ones have started.")],
         parts=[dict(h="Three kinds of open behaviour", md="""| Kind | Examples | Safe to ask a definite output? |
|---|---|---|
| Implementation-defined | size of `int` and `long`, right shift of a negative number, whether plain `char` is signed | only if the question states the platform |
| Unspecified | order of evaluating function arguments or `a() + b()` operands | no, unless every order gives the same output |
| Behaviour not defined at all | signed overflow, out-of-bounds access, NULL dereference, modifying a variable twice between sequence points, use after free, shifting by at least the width | no |

A strictly conforming exam question avoids all three, or says "assume left-to-right evaluation" and so on."""),
                dict(h="Sequence points and side effects", md="""Between two sequence points a scalar object may be modified at most once, and its previous value may be read only to compute the new one. Hence these are undefined: `i = i++ + 1`, `a[i] = i++`, `x = x++`, `printf("%d %d", i, i++)`. Sequence points occur at the end of a full expression, after the first operand of `&&`, `||`, `?:` and `,`, and before a function call.

These are fine: `i = i + 1`, `x = (y = 3, y + 1)`, `if (i++ && i)`, because each has a sequence point between the modifications."""),
                dict(h="Common run-time errors", md="""| Symptom | Likely cause |
|---|---|
| segmentation fault | NULL or wild pointer, writing to a string literal, stack overflow, array overrun |
| wrong output after a long run | uninitialised variable, off-by-one, integer overflow |
| `Floating point exception` | integer division or remainder by zero |
| garbage in a string | missing null terminator |
| memory grows or crashes later | leak, double free, use after free |

Dividing an **integer** by zero is undefined (usually a trap); dividing a floating-point value by 0.0 gives infinity under IEEE 754. A program that reads `a[10]` for `int a[10]` may print the wrong value, print the right one by luck, or crash; all are allowed.""")],
         examples=[Ex("Classify", "For each of `a[i] = i++;`, `sizeof(int)`, and `f(g(), h())` (order of calls), name the kind of behaviour as undefined (U), implementation-defined (I) or unspecified (S), in order.", ["i is modified and read without an ordering: undefined.", "sizeof(int) depends on the platform: implementation-defined. The order of g and h is unspecified."], "**U, I, S**", verify=lambda: "U, I, S"),
                   Ex("Short-circuit makes it defined", "Is `int i = 1; if (i++ > 0 && i == 2)` well defined, and does the condition hold?", ["&& has a sequence point after its left operand, so i++ completes first.", "i++ > 0 is true (1 > 0), then i is 2: the condition is true."], "**Yes; true**", verify=lambda: "Yes; true"),
                   Ex("Division by zero", "What are the behaviours of `1 / 0` for ints and `1.0 / 0.0` for doubles on an IEEE 754 machine?", ["Integer division by zero is undefined behaviour and normally traps.", "The floating division yields +infinity."], "**not defined; +infinity**", verify=lambda: "not defined; +infinity"),
                   Ex("Shift by too much", "Is `1 << 32` for a 32-bit int defined, and what is guaranteed about the result?", ["Shifting by at least the width of the type is undefined.", "Nothing is guaranteed about the value."], "**not defined; no guarantee**", verify=lambda: "not defined; no guarantee")],
         traps=[("Seeing a single output", "If the behaviour is undefined the question has no single answer; a compiler may print anything."),
                ("Evaluation order of arguments", "f(i, i++) is undefined and f(a(), b()) calls in unspecified order."),
                ("Assuming wrap on signed overflow", "Only unsigned arithmetic wraps; signed overflow is undefined."),
                ("Assuming a crash", "A program with undefined behaviour need not crash; it may silently give wrong results.")],
         quick=[("Which is undefined behaviour?", ["unsigned overflow", "signed integer overflow", "size of int", "order of f(a(), b())"], 1, "Signed overflow has no defined result."),
                ("The order of evaluating the arguments of a function call is", ["left to right", "right to left", "unspecified", "undefined"], 2, "Either order is allowed."),
                ("Which is implementation-defined?", ["a[10] for int a[10]", "right shift of a negative int", "x = x++", "free twice"], 1, "The compiler documents its choice."),
                ("A sequence point exists after the left operand of", ["+", "&&", "=", "*"], 1, "&&, ||, ?: and , have one.")],
         summary=["Behaviour that is undefined allows any result, including a crash or an apparently correct one.", "Unspecified means several outcomes are valid; implementation-defined means the compiler documents one.", "Modifying a variable twice between sequence points is undefined.", "Signed overflow, bad pointers, out-of-bounds access and shifting by the full width are undefined.", "A question with undefined behaviour has no single correct output."],
         subs=["Behaviour left open", "Sequence points"], weight=5)

# =============================================================================================== 6.5
A.chapter("Professional C Development", "6.5 Professional C Development")

A.lesson("pds-adv-practice", "Building, debugging and writing robust C",
         key="Professional C work revolves around a repeatable build and a disciplined way of finding faults. A Makefile records how files depend on each other, gcc compiles with warnings enabled, gdb inspects a running program, and sanitizers catch memory errors. Code is split into modules with headers and checks every return value.",
         analogy=("🔧", "A workshop with a checklist", "The Makefile is the job card saying what to rebuild when a part changes; the debugger is a stethoscope for a running program; the sanitizers are test equipment that beeps at hidden leaks."),
         defs=[("Makefile", "A file of rules that states which files each target depends on and the commands to rebuild it, so only changed files are recompiled."),
               ("Debugger", "A tool such as gdb that runs a program under control so you can set breakpoints, step through code and inspect variables."),
               ("Sanitizer", "A compiler-inserted run-time check, such as AddressSanitizer, that reports memory errors the moment they occur."),
               ("Header file", "A file of declarations shared between source files so that each can use the others' functions and types.")],
         parts=[dict(h="Compiling and linking", md="""```
gcc -Wall -Wextra -g -O0 -c util.c         # compile to util.o, keep debug info
gcc -Wall -g main.c util.o -o app          # link
gcc -fsanitize=address,undefined -g main.c -o app   # runtime checks
```

Useful flags: `-Wall -Wextra` (warnings), `-g` (debug symbols), `-O2` (optimise), `-std=c11`, `-I dir` (header directory), `-l name` (library), `-D NAME=1` (define a macro). A program split into modules has one `.h` with the interface and one `.c` per module; `static` on a function hides it from other files."""),
                dict(h="Makefiles and debugging", md="""```make
app: main.o util.o
	gcc main.o util.o -o app
main.o: main.c util.h
	gcc -Wall -c main.c
```

The target before the colon is rebuilt when any dependency is newer. In gdb: `break main`, `run`, `next` (step over), `step` (step into), `print x`, `bt` (backtrace), `watch x`, `continue`. A **segmentation fault** is located with `bt` after the crash. Valgrind reports leaks and invalid reads; AddressSanitizer reports overflows, use after free and leaks with line numbers."""),
                dict(h="Robust style", md="""- **Check every return value**: `malloc`, `fopen`, `scanf`, `fclose`.
- **Handle errors** with a return code or `perror`, and release resources on every exit path.
- **Command-line arguments**: `int main(int argc, char *argv[])`; `argv[0]` is the program name, `argc` counts all words, so `./a.out x y` gives `argc = 3`.
- **Test** with small unit tests (`assert`) and edge cases: empty input, one element, maximum size.
- **Style**: meaningful names, one task per function, no magic numbers (use `const` or `enum`), `const` for read-only parameters.""")],
         examples=[Ex("argc and argv", "A program is run as `./prog one two three`. What are `argc` and `strlen(argv[2])`?", ["The words are ./prog, one, two, three: argc = 4.", "argv[2] is \"two\": length 3."], "**4 and 3**", verify=lambda: "4 and 3"),
                   Ex("What rebuilds", "A project has app: main.o util.o; main.o: main.c util.h; util.o: util.c util.h. After editing only util.h, which object files are rebuilt?", ["Both main.o and util.o list util.h as a dependency.", "So both are recompiled and then app is linked."], "**main.o and util.o (then app)**", verify=lambda: "main.o and util.o (then app)"),
                   Ex("Which tool?", "A program prints wrong output only after a long run and Valgrind reports 'invalid read of size 4 after a block of size 40 free'd'. Name the error class.", ["The read is of memory that was freed.", "That is a use after free."], "**use after free**", verify=lambda: "use after free"),
                   Ex("Compile step", "Which command produces an object file `x.o` from `x.c` without linking?", ["The -c flag stops after assembling.", "gcc -c x.c writes x.o."], "**gcc -c x.c**", verify=lambda: "gcc -c x.c")],
         traps=[("Ignoring return values", "malloc and fopen can fail; unchecked results lead to crashes."),
                ("Optimising before debugging", "Use -g -O0 while debugging; optimisation reorders and removes code."),
                ("Defining in headers", "A function or variable defined in a header causes multiple-definition errors when included twice."),
                ("argc counts the program name", "./a.out x y has argc 3.")],
         quick=[("Which flag adds debug symbols for gdb?", ["-O2", "-g", "-c", "-l"], 1, "-g stores source information."),
                ("A makefile rule rebuilds a target when", ["the target is older than a dependency", "the target is newer", "never", "always"], 0, "A newer dependency invalidates it."),
                ("AddressSanitizer detects", ["syntax errors", "use after free and buffer overflows", "slow loops", "unused variables"], 1, "It instruments memory accesses."),
                ("argv[0] holds", ["the first argument", "the program name", "the argument count", "NULL"], 1, "Arguments start at argv[1].")],
         summary=["Compile with -Wall -Wextra -g; link object files into the executable.", "A Makefile rebuilds only the targets whose dependencies changed.", "gdb inspects execution; sanitizers and Valgrind catch memory errors.", "main(int argc, char *argv[]): argv[0] is the program name.", "Check return values, free resources on every path and keep interfaces in headers."],
         subs=["Professional C"], weight=2)
