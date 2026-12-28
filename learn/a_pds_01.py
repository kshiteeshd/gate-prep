"""C Programming and Data Structures · Module 1: C Programming Fundamentals (chapters 1-5)."""
from content import clib
from learn import Ex
from learn.author import Author

A = Author("PDS")
A.section("1. C Programming Fundamentals")


def out(body, pre=""):
    return clib.run(body, pre).strip()


# =============================================================================================== 1.1
A.chapter("Introduction to C", "1.1 Introduction to C")

A.lesson("pds-c-intro", "Structure of a C program and how it is built",
         key="A C program is a set of functions, one of which is main, written with tokens: keywords, identifiers, constants, strings, operators and punctuators. A build runs four steps in order: preprocess, compile, assemble, link. Each step has its own kind of error.",
         analogy=("🏭", "A factory line", "The preprocessor edits the blueprint, the compiler turns it into parts, the assembler makes machine parts, and the linker bolts the parts together with library parts. A missing part is found only at the last station."),
         defs=[("Token", "The smallest meaningful unit of a C program: a keyword, identifier, constant, string literal, operator or punctuator."),
               ("Identifier", "A programmer-chosen name made of letters, digits and underscores that does not start with a digit and is not a keyword."),
               ("Keyword", "A word reserved by the language, such as int, while or return, that cannot be used as an identifier."),
               ("Linking", "The final build step that joins object files and library code and resolves every external function and variable name.")],
         parts=[dict(h="Anatomy of a program", md="""A program is a list of declarations and function definitions. Execution starts at `main`, and the value it returns is the exit status given to the operating system.

```c
#include <stdio.h>          /* preprocessor directive */
int total = 0;               /* global declaration */
int main(void) {             /* function definition */
    total = 5;
    printf("%d", total);     /* statement */
    return 0;
}
```

Every statement ends with `;`, blocks are written in `{ }`, and `/* ... */` or `// ...` are comments that the compiler never sees."""),
                dict(h="From source to running program", md="""| Step | Input to output | Typical errors found here |
|---|---|---|
| Preprocessing | `.c` to expanded `.i` | missing header file, bad macro |
| Compilation | `.i` to assembly `.s` | syntax errors, undeclared names, type errors |
| Assembly | `.s` to object `.o` | rare |
| Linking | `.o` files plus libraries to executable | **undefined reference** to a function that was declared but never defined |

A declaration tells the compiler that a name exists; a definition provides its body or storage. Calling a declared but undefined function compiles fine and fails only at link time. Execution errors such as a division by zero appear only when the program runs."""),
                dict(h="Tokens, keywords and identifiers", md="""The compiler splits text into tokens using the **maximal munch** rule: it always takes the longest sequence that forms a valid token. So `a+++b` is read as `a++ + b`, and `x=-1` is `x = -1`.

C has 32 keywords in C89 (`auto`, `break`, `case`, `char`, `const`, `continue`, `default`, `do`, `double`, `else`, `enum`, `extern`, `float`, `for`, `goto`, `if`, `int`, `long`, `register`, `return`, `short`, `signed`, `sizeof`, `static`, `struct`, `switch`, `typedef`, `union`, `unsigned`, `void`, `volatile`, `while`). Names are **case sensitive**: `Count` and `count` differ. A name may not contain spaces or `-`, and `main` is not a keyword but has a special role.""")],
         examples=[Ex("Counting tokens", "How many tokens are in the statement `x = y + 10;`?", ["The tokens are x, =, y, +, 10 and ;.", "Spaces separate tokens but are not tokens themselves."], "**6**", verify=lambda: 6),
                   Ex("Maximal munch", "What does this print?\n```c\nint a = 5, b = 2;\nprintf(\"%d\", a+++b);\n```", ["The scanner reads a++ first (longest token), then + and b.", "The value is 5 + 2 = 7; a becomes 6 afterwards."], "**7**", verify=lambda: out('int a = 5, b = 2; printf("%d", a+++b);')),
                   Ex("Which step reports it?", "A program calls `area(3)` but `area` is declared in a header and never defined anywhere. In which step is the error reported, and what is it called?", ["The call matches the declaration, so preprocessing and compilation pass.", "The linker cannot find a body for area."], "**Linking; undefined reference**", verify=lambda: "Linking; undefined reference"),
                   Ex("Valid identifiers", "How many of these are valid identifiers: `_count`, `2nd`, `total_sum`, `float`, `Int`, `my-var`?", ["`_count`, `total_sum` and `Int` are valid.", "`2nd` starts with a digit, `float` is a keyword and `my-var` contains a minus."], "**3**", verify=lambda: 3)],
         traps=[("Declaration is not definition", "A prototype lets the call compile. Without a definition the failure is a link error, not a compile error."),
                ("a+++b is not a+(++b)", "Maximal munch gives a++ then +. Parentheses are the only way to get the other reading."),
                ("Case does not matter", "C is case sensitive, so main and Main differ, and the entry point must be spelled main.")],
         quick=[("A call to a function that is declared but not defined fails at", ["preprocessing", "compilation", "linking", "run time only"], 2, "The linker cannot resolve the name."),
                ("Which of these is NOT a valid C identifier?", ["_x1", "total2", "2total", "Total"], 2, "An identifier cannot start with a digit."),
                ("Which step expands #define macros?", ["compiler back end", "preprocessor", "linker", "loader"], 1, "The preprocessor handles every line starting with #."),
                ("Which rule splits `x+++y` into tokens?", ["minimal munch", "maximal munch", "left to right operators", "type promotion"], 1, "The longest valid token is taken at each step.")],
         summary=["A C program is functions plus declarations; execution starts at main.", "The build is preprocess, compile, assemble, link, and each stage has its own errors.", "A declared but undefined function is a link error.", "The scanner uses maximal munch: a+++b is (a++)+b.", "C is case sensitive; keywords cannot be identifiers; identifiers cannot start with a digit."],
         subs=["Concepts", "Program structure and build"], weight=2)

# =============================================================================================== 1.2
A.chapter("Data Types and Variables", "1.2 Data Types and Variables")

A.lesson("pds-c-types", "Data types, ranges and sizes",
         key="Every C object has a type that fixes its size and how its bits are read. With 32-bit int, char is 1 byte, short 2, int 4, float 4 and double 8. An n-bit unsigned type holds 0 to 2^n - 1; a signed type uses two's complement and holds -2^(n-1) to 2^(n-1) - 1.",
         analogy=("🧴", "Containers with labels", "The same bits in a bottle mean different things depending on the label: as unsigned they are a large positive number, as signed the top bit makes them negative. The bottle size, not the label, sets how much fits."),
         defs=[("Type", "A classification that fixes how many bytes an object occupies and how its bit pattern is interpreted."),
               ("Two's complement", "The signed integer encoding in which the top bit has weight -2^(n-1), so n bits represent -2^(n-1) to 2^(n-1) - 1."),
               ("Constant", "A fixed value in the source, such as 10, 010 (octal), 0x1F, 3.5, 3.5f or 'a'."),
               ("Overflow wrap", "Converting or computing an unsigned value beyond its range keeps the result modulo 2^n.")],
         parts=[dict(h="Sizes and ranges", md="""| Type | Bytes (GATE model) | Range |
|---|---|---|
| `char` | 1 | -128 to 127 (signed) |
| `unsigned char` | 1 | 0 to 255 |
| `short` | 2 | -32768 to 32767 |
| `int` | 4 | -2147483648 to 2147483647 |
| `unsigned int` | 4 | 0 to 4294967295 |
| `float` / `double` | 4 / 8 | about 7 / 15 decimal digits |

`sizeof` gives the size in bytes and is evaluated at compile time. `long` is 4 or 8 bytes depending on the system, so exam questions state the assumption."""),
                dict(h="Signed, unsigned and wrap-around", md="""Storing a value into an **unsigned** type reduces it modulo 2^n: `unsigned char c = 300;` gives 300 - 256 = 44, and `c = -1` gives 255.

Converting an out-of-range value to a **signed** type is implementation defined; on every common machine the low bits are kept, so `(signed char)200` is 200 - 256 = -56. Signed arithmetic overflow, such as `INT_MAX + 1`, is **undefined behaviour**, while unsigned overflow is well defined.

To read a bit pattern as signed, check the top bit: if it is set, subtract 2^n. For 8 bits, 0xF0 = 240 as unsigned and 240 - 256 = -16 as signed."""),
                dict(h="Constants and literals", md="""A leading `0` makes an octal constant (`010` is 8) and `0x` makes a hexadecimal one. A suffix fixes the type: `10u` is unsigned, `10L` long, `3.5f` float. A decimal like `3.5` is `double`. A character constant such as `'A'` has type `int` in C and the value 65.

`const` marks an object as read-only after initialisation. It is a promise checked by the compiler, not a different type of storage.""")],
         examples=[Ex("Unsigned wrap", "What does this print?\n```c\nunsigned char c = 200;\nc = c + 100;\nprintf(\"%d\", c);\n```", ["200 + 100 = 300 is computed as int.", "Storing into an 8-bit unsigned type keeps 300 mod 256 = 44."], "**44**", verify=lambda: out('unsigned char c = 200; c = c + 100; printf("%d", c);')),
                   Ex("Reading bits as signed", "What does `printf(\"%d\", (signed char)0xF0);` print?", ["0xF0 = 11110000 has the top bit set.", "Signed value = 240 - 256 = -16."], "**-16**", verify=lambda: out('printf("%d", (signed char)0xF0);')),
                   Ex("Octal constant", "What does this print?\n```c\nint x = 010 + 0x10 + 10;\nprintf(\"%d\", x);\n```", ["010 is octal 8, 0x10 is hexadecimal 16, 10 is decimal 10.", "Total 8 + 16 + 10 = 34."], "**34**", verify=lambda: out('int x = 010 + 0x10 + 10; printf("%d", x);')),
                   Ex("Size of an array", "With 4-byte int, what does `sizeof(int[10])` give, and how many values does an unsigned short hold?", ["Ten ints of 4 bytes each make 40 bytes.", "16 bits give 2^16 = 65536 distinct values."], "**40 bytes; 65536 values**", verify=lambda: out('printf("%d", (int)sizeof(int[10]));') + " 40 65536")],
         traps=[("Octal by accident", "010 is 8, not 10. A leading zero changes the base."),
                ("char signedness", "Plain char may be signed or unsigned. Questions that depend on it say so; use signed char or unsigned char explicitly."),
                ("Signed overflow is not wrap-around", "INT_MAX + 1 is undefined behaviour. Only unsigned types are guaranteed to wrap modulo 2^n."),
                ("Character constants are int", "sizeof('a') is 4 in C, not 1.")],
         quick=[("unsigned char x = 258; stores", ["258", "2", "0", "-2"], 1, "258 mod 256 = 2."),
                ("The range of a signed 16-bit integer is", ["0 to 65535", "-32768 to 32767", "-65536 to 65535", "-32767 to 32768"], 1, "-2^15 to 2^15 - 1."),
                ("The value of the constant 0x1F is", ["15", "31", "1F", "63"], 1, "1 x 16 + 15 = 31."),
                ("Which expression has undefined behaviour?", ["UINT_MAX + 1", "INT_MAX + 1", "(unsigned char)300", "255u + 1u"], 1, "Signed overflow is undefined; unsigned wraps.")],
         summary=["Sizes: char 1, short 2, int 4, float 4, double 8 bytes in the usual model.", "n-bit unsigned: 0 to 2^n - 1; signed two's complement: -2^(n-1) to 2^(n-1) - 1.", "Storing into an unsigned type reduces the value modulo 2^n.", "Signed overflow is undefined; unsigned overflow wraps.", "A leading 0 means octal, 0x means hexadecimal; 'A' is an int with value 65."],
         subs=["Types and ranges", "Constants and wrap-around"], weight=3)

# =============================================================================================== 1.3
A.chapter("Operators", "1.3 Operators")

A.lesson("pds-c-operators", "Operators, precedence and side effects",
         key="Operators combine operands. Precedence decides which operator is applied first, associativity decides the direction among equals, and some operators (++, --, assignment, function calls) change values as a side effect. Integer division truncates toward zero and the remainder takes the sign of the dividend.",
         analogy=("🧮", "Order of work in a kitchen", "Precedence says chopping happens before frying; associativity says what to do when two equal-ranked jobs meet. Side effects are jobs that change the pantry, so their order can change the meal."),
         defs=[("Precedence", "The ranking that decides which operator in an expression is applied before another."),
               ("Associativity", "The direction, left to right or right to left, in which operators of equal precedence are grouped."),
               ("Side effect", "A change to the state of the program, such as updating a variable, caused by evaluating an expression."),
               ("Lvalue", "An expression that designates an object in memory and can therefore appear on the left of an assignment or have its address taken.")],
         parts=[dict(h="Operator groups", md="""- **Arithmetic:** `+ - * / %`. `/` truncates toward zero and `%` needs integer operands.
- **Relational:** `< <= > >= == !=`. The result is the int 1 or 0.
- **Logical:** `&&`, `||` and `!`. The first two short-circuit.
- **Assignment:** `= += -= *= /= %= <<= >>= &= ^= |=`. `a op= b` means `a = a op b` with a evaluated once.
- **Increment:** `++` and `--`. Prefix changes first; postfix yields the old value.
- **Conditional:** `c ? x : y` evaluates only the chosen branch.
- **Comma:** evaluates the left operand, discards it, and yields the right one.
- **sizeof:** compile-time size; its operand is not evaluated.

For division, `-7 / 2` is -3 and `-7 % 2` is -1, because `(a/b)*b + a%b == a`."""),
                dict(h="Precedence and associativity", md="""From highest to lowest: postfix (`()` `[]` `->` `.` `x++`), then unary (`! ~ ++x -x * & sizeof` and casts, right to left), then `* / %`, `+ -`, shifts, relational, equality, `&`, `^`, `|`, `&&`, `||`, `?:` (right to left), assignment (right to left), and finally the comma.

Two traps matter most. Equality binds tighter than the bitwise operators, so `a & 1 == 0` means `a & (1 == 0)`. And assignment is right associative, so `a = b = c` assigns c to b first."""),
                dict(h="Side effects and unspecified order", md="""Prefix `++x` increments, then yields the new value; postfix `x++` yields the old value, then increments. The standard does **not** fix the order in which the operands of most operators are evaluated. Modifying a variable twice between sequence points, as in `i = i++ + ++i` or `a[i] = i++`, is undefined behaviour and cannot be asked as a definite-output question.

Sequence points exist after the left operand of `&&`, `||`, `?:` and `,`, and at the end of a full expression, so `x = 1, x + 1` is well defined.""")],
         examples=[Ex("Division and remainder", "What does this print?\n```c\nprintf(\"%d %d\", -17 / 5, -17 % 5);\n```", ["-17 / 5 truncates toward zero: -3.", "Remainder = -17 - (-3)(5) = -2."], "**-3 -2**", verify=lambda: out('printf("%d %d", -17 / 5, -17 % 5);')),
                   Ex("Pre and post increment", "What is printed?\n```c\nint i = 4;\nint j = i++ * 2;\nint k = ++i * 2;\nprintf(\"%d %d %d\", i, j, k);\n```", ["j uses the old i = 4, so j = 8; then i = 5.", "++i makes i = 6 and k = 12."], "**6 8 12**", verify=lambda: out('int i = 4; int j = i++ * 2; int k = ++i * 2; printf("%d %d %d", i, j, k);')),
                   Ex("Precedence trap", "What does this print?\n```c\nint a = 6;\nprintf(\"%d\", a & 1 == 0);\n```", ["== binds tighter than &, so it is a & (1 == 0) = 6 & 0.", "6 & 0 = 0 even though 6 is even."], "**0**", verify=lambda: out('int a = 6; printf("%d", a & 1 == 0);')),
                   Ex("Short-circuit", "What is printed?\n```c\nint x = 0, y = 5;\nif (x && y++) y += 10;\nprintf(\"%d\", y);\n```", ["x is 0, so && stops and y++ never runs.", "y stays 5."], "**5**", verify=lambda: out('int x = 0, y = 5; if (x && y++) y += 10; printf("%d", y);')),
                   Ex("Comma operator", "What does `int v = (3, 4, 5);` store in v?", ["The comma operator evaluates each operand in order and yields the last.", "The value is 5."], "**5**", verify=lambda: out('int v = (3, 4, 5); printf("%d", v);'))],
         traps=[("Dividing integers then widening", "5 / 2 is 2 in int arithmetic even if assigned to a double; write 5.0 / 2."),
                ("Remainder sign", "In C99 the sign of a % b follows a, so -7 % 3 is -1, not 2."),
                ("Comparison versus bit test", "x & 1 == 0 is x & (1 == 0). Write (x & 1) == 0."),
                ("Using = for ==", "if (x = 5) assigns 5 and is always true.")],
         quick=[("The value of 7 / 2 * 2.0 is", ["7", "6", "6.0", "7.0"], 2, "7 / 2 = 3 first, then 3 * 2.0 = 6.0."),
                ("In C, -9 % 4 equals", ["1", "-1", "3", "-3"], 1, "The sign follows the dividend: -9 = (-2)(4) - 1."),
                ("The comma operator in (a = 2, b = 3) yields", ["2", "3", "5", "undefined"], 1, "The right operand's value."),
                ("Which has undefined behaviour?", ["i = 5, i++", "a[i] = i++", "x && y++", "c ? x++ : y++"], 1, "i is both read and modified with no sequence point.")],
         summary=["Integer division truncates toward zero and a % b takes the sign of a.", "Equality binds tighter than &, ^ and |; assignment and ?: are right associative.", "Prefix yields the new value, postfix the old value.", "&&, || and ?: evaluate left to right and short-circuit.", "Two unsequenced modifications of one variable are undefined."],
         subs=["Operators & arithmetic", "Side effects and short-circuit"], weight=5)

# =============================================================================================== 1.4
A.chapter("Expressions and Type Conversion", "1.4 Expressions and Type Conversion")

A.lesson("pds-c-conversion", "Type conversion, promotion and overflow",
         key="Before arithmetic, types smaller than int are promoted to int, and when operand types differ the usual arithmetic conversions raise the narrower one. If a signed and an unsigned operand of the same rank meet, the signed value becomes unsigned, so -1 < 1u is false.",
         analogy=("🔌", "Plug adapters", "Two devices with different plugs cannot connect until one is adapted. C silently inserts the adapter, and a signed value fed through an unsigned adapter comes out as a huge positive number."),
         defs=[("Integer promotion", "The automatic conversion of char, short and bit-field operands to int (or unsigned int) before an arithmetic operation."),
               ("Usual arithmetic conversion", "The rule that brings the two operands of a binary operator to a common type before the operation."),
               ("Cast", "An explicit conversion written (type) expression; it converts the value, not the stored object."),
               ("Short-circuit evaluation", "Stopping the evaluation of && or || as soon as the result is known, leaving the rest unevaluated.")],
         parts=[dict(h="Conversion rules in order", md="""For a binary operator the compiler applies these steps:

1. Promote any `char` or `short` operand to `int`.
2. If either operand is `long double`, `double` or `float`, the other becomes that floating type.
3. Otherwise, if one is `unsigned int` and the other `int`, the `int` is converted to `unsigned int`.
4. Otherwise both are `int` and the result is `int`.

Integer to float is exact only when the value fits the mantissa. Float to int **truncates toward zero** and is undefined if the value is out of range."""),
                dict(h="The signed versus unsigned trap", md="""Mixing the two is the classic source of wrong answers because the signed operand is reinterpreted as a large unsigned number.

```c
int a = -1; unsigned int b = 1;
if (a < b) ...    /* false: a becomes 4294967295 */
```

The same happens with `sizeof`, which is unsigned, in `if (-1 < sizeof(int))`. A loop `for (unsigned i = 5; i >= 0; i--)` never ends because an unsigned value is never negative."""),
                dict(h="Assignment and casts", md="""On assignment the right value is converted to the type of the left object: `int i = 3.9;` stores 3, `float f = 7 / 2;` stores 3.0 because the division is already done in int, and `char c = 321;` stores 321 mod 256 = 65.

A cast changes the value used in the expression: `(float)7 / 2` is 3.5, but `(float)(7 / 2)` is 3.0. Casting a pointer or reading an object through another type changes how the bits are read and is covered with pointers.""")],
         examples=[Ex("Signed versus unsigned", "What does this print?\n```c\nint a = -1;\nunsigned int b = 1;\nprintf(\"%d\", a < b);\n```", ["a is converted to unsigned: 4294967295.", "4294967295 < 1 is false."], "**0**", verify=lambda: out('int a = -1; unsigned int b = 1; printf("%d", a < b);')),
                   Ex("Where the cast sits", "What is printed?\n```c\nprintf(\"%.1f %.1f\", (float)7 / 2, (float)(7 / 2));\n```", ["(float)7 / 2 divides 7.0 by 2 to give 3.5.", "(float)(7 / 2) casts the int result 3 to 3.0."], "**3.5 3.0**", verify=lambda: out('printf("%.1f %.1f", (float)7 / 2, (float)(7 / 2));')),
                   Ex("Promotion of char", "What is printed?\n```c\nchar a = 100, b = 100;\nint s = a + b;\nchar c = a + b;\nprintf(\"%d %d\", s, c);\n```", ["a + b is computed in int: 200, stored in s.", "Storing 200 into signed char wraps to 200 - 256 = -56."], "**200 -56**", verify=lambda: out('char a = 100, b = 100; int s = a + b; char c = a + b; printf("%d %d", s, c);')),
                   Ex("Truncation on assignment", "What does this print?\n```c\nint i = 7.9;\nfloat f = 9 / 2;\nprintf(\"%d %.1f\", i, f);\n```", ["7.9 converts to int by truncation: 7.", "9 / 2 is integer division = 4, then stored as 4.0."], "**7 4.0**", verify=lambda: out('int i = 7.9; float f = 9 / 2; printf("%d %.1f", i, f);'))],
         traps=[("Cast placed too late", "(float)(a / b) divides as integers first. Cast an operand: (float)a / b."),
                ("Unsigned never goes negative", "for (unsigned i = n; i >= 0; i--) loops forever; i >= 0 is always true."),
                ("sizeof is unsigned", "In -1 < sizeof(int) the -1 becomes a huge unsigned value and the test is false."),
                ("Float to int rounds", "It truncates toward zero: (int)-2.7 is -2.")],
         quick=[("With int a = -1 and unsigned b = 1, a > b is", ["true", "false", "undefined", "a compile error"], 0, "a converts to 4294967295, which is greater than 1."),
                ("float f = 5 / 2; stores", ["2.5", "2.0", "3.0", "2"], 1, "Integer division first, then conversion."),
                ("(int)-3.8 equals", ["-4", "-3", "3", "-3.8"], 1, "Conversion truncates toward zero."),
                ("In char c = 'A' + 1; the stored value is", ["66", "65", "'A1'", "undefined"], 0, "'A' is 65, so 66, which is 'B'.")],
         summary=["char and short are promoted to int before arithmetic.", "Operands are raised to the wider or floating type; int with unsigned int gives unsigned.", "A negative int compared with unsigned becomes a huge positive number.", "Assignment converts to the left type: float to int truncates, wider to narrower unsigned wraps.", "Cast one operand, not the finished integer quotient."],
         subs=["Type conversion", "Promotion and casts"], weight=5)

# =============================================================================================== 1.5
A.chapter("Control Flow", "1.5 Control Flow")

A.lesson("pds-c-control", "Selection and loops: if, switch, for, while, break, continue",
         key="Control flow chooses and repeats statements. An else binds to the nearest unmatched if, a switch jumps to a matching case and falls through until a break, and a loop runs while its condition is true. To predict output, trace the variables step by step and count iterations exactly.",
         analogy=("🚦", "Road junctions and roundabouts", "if and switch are junctions that pick one road; loops are roundabouts you leave only through the exit condition, break, or return. Forgetting a break in switch is driving straight into the next road."),
         defs=[("Dangling else", "The rule that an else clause belongs to the closest preceding if that has no else yet, regardless of indentation."),
               ("Fall-through", "Continuing execution into the next case label of a switch because no break ended the previous case."),
               ("Loop invariant", "A condition that holds before and after every iteration of a loop and helps explain what the loop computes."),
               ("Iteration count", "The number of times a loop body executes; it is one less than the number of times the condition is tested to true plus one test that fails.")],
         parts=[dict(h="Selection", md="""`if (c) S1 else S2` runs S1 when c is non-zero. Braces remove doubt about the **dangling else**:

```c
if (a) if (b) x = 1; else x = 2;   /* else belongs to if (b) */
```

`switch (e)` evaluates an integer expression and jumps to the matching `case`, or to `default`. Execution then **falls through** every following case until a `break`, `return` or the closing brace. Case labels must be distinct integer constants; `default` may appear anywhere."""),
                dict(h="Loops", md="""| Loop | Condition tested | Minimum runs |
|---|---|---|
| `while (c) S` | before each pass | 0 |
| `for (init; c; step) S` | before each pass | 0 |
| `do S while (c);` | after each pass | 1 |

`for (i = a; i < b; i++)` runs b - a times when a < b, and `i <= b` runs b - a + 1 times. `break` leaves the innermost loop or switch. `continue` skips to the next iteration, and in a `for` loop it still executes the step expression. An empty condition, as in `for (;;)`, means true.

To count the work of nested loops, multiply when the loops are independent and sum a series when the inner bound depends on the outer variable."""),
                dict(h="Tracing method", md="""Write a table with a column for each variable and a row for each iteration; update the row exactly as the code does, including the order of `++` and the condition test. For output questions, print position matters: a `printf` placed after the loop prints once.

`goto label;` jumps within a function and is legal but discouraged; it is used for leaving deep nests. Jumping into the scope of a variable-length array is not allowed.""")],
         examples=[Ex("Fall-through", "What is printed?\n```c\nint x = 2;\nswitch (x) {\n    case 1: printf(\"A\");\n    case 2: printf(\"B\");\n    case 3: printf(\"C\"); break;\n    default: printf(\"D\");\n}\n```", ["x = 2 jumps to case 2 and prints B.", "There is no break, so case 3 also runs and prints C, then break stops."], "**BC**", verify=lambda: out('int x = 2; switch (x) { case 1: printf("A"); case 2: printf("B"); case 3: printf("C"); break; default: printf("D"); }')),
                   Ex("Dangling else", "What is printed?\n```c\nint a = 1, b = 0;\nif (a)\n    if (b) printf(\"X\");\n    else printf(\"Y\");\n```", ["The else belongs to the inner if (b).", "a is true, b is false, so the inner else runs and prints Y."], "**Y**", verify=lambda: out('int a = 1, b = 0; if (a) if (b) printf("X"); else printf("Y");')),
                   Ex("Continue in a for loop", "What does this print?\n```c\nint s = 0;\nfor (int i = 1; i <= 10; i++) {\n    if (i % 3 == 0) continue;\n    if (i > 8) break;\n    s += i;\n}\nprintf(\"%d\", s);\n```", ["i = 3, 6 are skipped by continue; the loop breaks at i = 9.", "Sum of 1, 2, 4, 5, 7, 8 = 27."], "**27**", verify=lambda: out('int s = 0; for (int i = 1; i <= 10; i++) { if (i % 3 == 0) continue; if (i > 8) break; s += i; } printf("%d", s);')),
                   Ex("Nested loop count", "How many times is `count++` executed?\n```c\nint count = 0;\nfor (int i = 1; i <= 6; i++)\n    for (int j = i; j <= 6; j++)\n        count++;\n```", ["For i the inner loop runs 7 - i times: 6, 5, 4, 3, 2, 1.", "Total 6 + 5 + 4 + 3 + 2 + 1 = 21."], "**21**", verify=lambda: out('int count = 0; for (int i = 1; i <= 6; i++) for (int j = i; j <= 6; j++) count++; printf("%d", count);')),
                   Ex("Do-while runs once", "What does this print?\n```c\nint n = 10;\ndo { printf(\"%d \", n); n++; } while (n < 5);\n```", ["The body runs before the first test.", "It prints 10 once; then 11 < 5 is false."], "**10**", verify=lambda: out('int n = 10; do { printf("%d ", n); n++; } while (n < 5);'))],
         traps=[("Missing break", "Without break every later case also runs. Output questions are built on this."),
                ("Semicolon after for", "for (i = 0; i < 3; i++); runs an empty body, so the next statement runs once."),
                ("Dangling else and indentation", "Indentation is ignored; the else attaches to the nearest if."),
                ("Off-by-one in bounds", "i < n runs n times from 0; i <= n runs n + 1 times.")],
         quick=[("do { ... } while (0); executes its body", ["never", "once", "forever", "twice"], 1, "The test follows the first pass."),
                ("In a for loop, continue", ["skips the step expression", "jumps to the step expression", "exits the loop", "restarts initialisation"], 1, "The step still runs before the condition test."),
                ("for (i = 0; i < n; i++) executes the body", ["n - 1 times", "n times", "n + 1 times", "depends on i"], 1, "i takes 0 to n - 1."),
                ("Which statement exits only the innermost loop?", ["break", "return", "exit", "goto end of program"], 0, "break leaves the nearest enclosing loop or switch.")],
         summary=["else binds to the nearest unmatched if.", "switch falls through to later cases until break.", "while and for test first; do-while runs at least once.", "continue in a for loop still executes the step expression.", "Count iterations with a trace table or a summation; check < versus <=."],
         subs=["Loops & control flow", "Switch and branching"], weight=5)
