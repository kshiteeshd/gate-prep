"""C Programming and Data Structures · Module 3: Arrays and Strings (chapters 11-15)."""
from content import clib
from learn import Ex
from learn.author import Author

A = Author("PDS")
A.section("3. Arrays and Strings")


def out(body, pre=""):
    return clib.run(body, pre).strip()


# =============================================================================================== 3.1
A.chapter("One-Dimensional Arrays", "3.1 One-Dimensional Arrays")

A.lesson("pds-arr-1d", "Declaration, indexing and memory layout of arrays",
         key="An array is a block of n objects of the same type stored one after another. The element a[i] sits at address base + i x size of the element, so indexing starts at 0 and the last valid index is n - 1. C does not check bounds; reading or writing outside the array is undefined behaviour.",
         analogy=("🏘️", "Houses on one street", "Houses are numbered from 0 and each has the same width. To reach house i you walk i widths from the first one. Nothing stops you walking past the last house, but you will be standing in someone else's garden."),
         defs=[("Array", "A fixed-size sequence of elements of one type stored in contiguous memory."),
               ("Index", "The integer, counted from 0, that selects an element of an array."),
               ("Base address", "The address of the first element a[0], which is also the address of the whole array."),
               ("Out-of-bounds access", "Reading or writing an element whose index is below 0 or at least the array length, which has undefined behaviour.")],
         parts=[dict(h="Declaring and initialising", md="""```c
int a[5];                    /* 5 ints, uninitialised if local */
int b[5] = {1, 2, 3};        /* b[3] and b[4] are 0 */
int c[] = {7, 8, 9};         /* length 3 from the initialiser */
int d[5] = {0};              /* all zeros */
```

A partial initialiser sets the rest to zero. A **global or static** array without an initialiser is all zeros; a local one holds garbage. The length must be a constant (or, in C99, a variable length array) and cannot change later. Arrays cannot be assigned or compared as wholes: `a = b` and `a == b` are errors or compare addresses."""),
                dict(h="Address arithmetic", md="""If an element has `s` bytes and the base address is `B`, then `&a[i] = B + i x s`. With `int a[5]` at address 1000 and 4-byte ints, `a[3]` is at 1012 and the array occupies 1000 to 1019, 20 bytes.

`sizeof(a)` for an array object is the total size (5 x 4 = 20); the number of elements is `sizeof(a) / sizeof(a[0])`. This works only where `a` is an array, not where it has become a pointer parameter.

Since `a[i]` is defined as `*(a + i)`, even `i[a]` is legal and means the same. Indexes may be any integer expression, including negative values (which are only valid when the pointer has room before it)."""),
                dict(h="Typical array exercises", md="""Questions ask for: the element count; the address of an element; the value after a loop updates the array; or the effect of an out-of-bounds write. For loops that shift elements, simulate on a small array and write the array after each step.

For example, rotating left by one with `t = a[0]; for (i = 0; i < n - 1; i++) a[i] = a[i + 1]; a[n - 1] = t;` turns `{1,2,3,4}` into `{2,3,4,1}`. Reversing swaps a[i] with a[n - 1 - i] for i < n / 2; going to n instead undoes the work and restores the original.""")],
         examples=[Ex("Address of an element", "An int array (4-byte ints) starts at address 2000. What is the address of `a[7]`?", ["Offset = 7 x 4 = 28 bytes.", "Address = 2000 + 28."], "**2028**", verify=lambda: 2000 + 7 * 4),
                   Ex("Partial initialiser", "What is printed?\n```c\nint a[6] = {4, 5};\nint s = 0;\nfor (int i = 0; i < 6; i++) s += a[i];\nprintf(\"%d\", s);\n```", ["Elements 2 to 5 are zero.", "Sum = 4 + 5 = 9."], "**9**", verify=lambda: out('int a[6] = {4, 5}; int s = 0; for (int i = 0; i < 6; i++) s += a[i]; printf("%d", s);')),
                   Ex("Element count", "With `double d[12];` and 8-byte doubles, what does `sizeof(d) / sizeof(d[0])` give, and what is `sizeof(d)`?", ["sizeof(d) = 12 x 8 = 96 bytes.", "Dividing by the element size 8 gives 12."], "**12 elements; 96 bytes**", verify=lambda: out('double d[12]; printf("%d %d", (int)(sizeof(d) / sizeof(d[0])), (int)sizeof(d));')),
                   Ex("Shifting elements", "What is printed?\n```c\nint a[5] = {1, 2, 3, 4, 5};\nfor (int i = 0; i < 4; i++) a[i] = a[i + 1];\nprintf(\"%d %d %d\", a[0], a[3], a[4]);\n```", ["After the loop a is {2, 3, 4, 5, 5}.", "a[0] = 2, a[3] = 5, a[4] = 5 (unchanged)."], "**2 5 5**", verify=lambda: out('int a[5] = {1,2,3,4,5}; for (int i = 0; i < 4; i++) a[i] = a[i + 1]; printf("%d %d %d", a[0], a[3], a[4]);'))],
         traps=[("Index n is out of range", "An array of n elements has indexes 0 to n - 1; a[n] is one past the end."),
                ("Comparing arrays with ==", "a == b compares addresses, not contents."),
                ("sizeof on a parameter", "Inside a function an array parameter is a pointer, so sizeof gives the pointer size."),
                ("Uninitialised local arrays", "Only global and static arrays start at zero.")],
         quick=[("int a[10]; the last valid index is", ["10", "9", "11", "0"], 1, "Indexes run from 0 to 9."),
                ("For int a[3] = {1}; the value of a[2] is", ["1", "garbage", "0", "undefined"], 2, "Missing elements are zero filled."),
                ("a[i] is defined as", ["*a + i", "*(a + i)", "&(a + i)", "a + *i"], 1, "Pointer addition then dereference."),
                ("Accessing a[10] for int a[10] is", ["a compile error", "undefined behaviour", "always 0", "a run-time exception in C"], 1, "C does not check bounds.")],
         summary=["a[i] is at base + i x element size; indexes run from 0 to n - 1.", "A partial initialiser zero-fills the rest; local arrays without one hold garbage.", "sizeof(a) / sizeof(a[0]) gives the element count only for a true array.", "C never checks bounds; out-of-range access is undefined.", "Arrays cannot be assigned or compared as wholes."],
         subs=["Arrays and indexing"], weight=4)

# =============================================================================================== 3.2
A.chapter("Multidimensional Arrays", "3.2 Multidimensional Arrays")

A.lesson("pds-arr-2d", "Two-dimensional arrays, row-major order and address calculation",
         key="C stores a two-dimensional array row by row (row-major order). For int a[R][C], element a[i][j] is at base + (i x C + j) x size. Only the first dimension may be left out in a declaration or parameter, because the compiler needs C to compute addresses.",
         analogy=("📚", "Books on shelves", "Row-major order means shelf 0 is laid out end to end, then shelf 1, and so on. To find a book you skip whole shelves (i x C books) and then count along the shelf (j)."),
         defs=[("Row-major order", "A storage layout in which all elements of row 0 come first, then all of row 1, and so on."),
               ("Column-major order", "A storage layout in which all elements of column 0 come first, then column 1, and so on, used by Fortran."),
               ("Address polynomial", "The formula giving the address of an element from the base address, the indexes and the dimension sizes."),
               ("Jagged array", "A collection of rows of different lengths, built in C as an array of pointers to separately allocated rows.")],
         parts=[dict(h="Address calculation", md="""For `T a[R][C]` with element size `s` and base `B`, **row-major**:

$$addr(a[i][j]) = B + (i \\cdot C + j)\\, s$$

**Column-major** (for comparison): `B + (j x R + i) s`. For a 3-D array `T a[X][Y][Z]` with row-major order, `addr(a[i][j][k]) = B + ((i x Y + j) x Z + k) s`.

If the index bounds do not start at 0 (a question may say `a[l1..u1][l2..u2]`), subtract the lower bounds first: use `(i - l1)` and `(j - l2)`, and the row length is `u2 - l2 + 1`."""),
                dict(h="Declaring and passing", md="""```c
int m[2][3] = { {1, 2, 3}, {4, 5, 6} };
int n[2][3] = {1, 2, 3, 4, 5, 6};          /* same layout */
```

In memory both are `1 2 3 4 5 6`. `sizeof(m)` is 2 x 3 x 4 = 24 and `sizeof(m[0])` is 12. The name `m` decays to a pointer to its first row, type `int (*)[3]`, and `m[1]` is an array of 3 ints that decays to `int *`.

A function receiving this array must be told the inner size: `void f(int a[][3], int rows)` or `void f(int (*a)[3], int rows)`. Writing `int a[][]` is an error."""),
                dict(h="Row sums, transposes and walks", md="""Questions often loop over `a[i][j]` and print or sum selected cells. Mark the cells on a small grid. A transpose swaps `a[i][j]` with `a[j][i]`; if the loop covers **both** triangles it swaps every pair twice and leaves the matrix unchanged, so the inner loop must start at `i + 1`.

The **diagonal** has `i == j` (n cells), the anti-diagonal has `i + j == n - 1`, the upper triangle has `j > i` (n(n - 1)/2 cells).""")],
         examples=[Ex("Row-major address", "int a[10][20], 4-byte ints, base address 5000. What is the address of `a[3][7]`?", ["Offset in elements = 3 x 20 + 7 = 67.", "Address = 5000 + 67 x 4 = 5268."], "**5268**", verify=lambda: 5000 + (3 * 20 + 7) * 4),
                   Ex("Column-major address", "The same array stored in column-major order: what is the address of `a[3][7]`?", ["Offset in elements = 7 x 10 + 3 = 73.", "Address = 5000 + 73 x 4 = 5292."], "**5292**", verify=lambda: 5000 + (7 * 10 + 3) * 4),
                   Ex("Lower bounds", "An array A[-2..5][3..9] of 2-byte elements is stored row-major from address 100. What is the address of A[1][5]?", ["Rows: 5 - (-2) + 1 = 8; columns: 9 - 3 + 1 = 7.", "Offset = (1 + 2) x 7 + (5 - 3) = 23 elements; address = 100 + 23 x 2 = 146."], "**146**", verify=lambda: 100 + ((1 + 2) * 7 + (5 - 3)) * 2),
                   Ex("Reading the layout", "What is printed?\n```c\nint t[2][3] = { {7, 8, 9}, {1, 2, 3} };\nint *p = &t[0][0];\nprintf(\"%d %d\", p[4], *(p + 2));\n```", ["The memory order is 7 8 9 1 2 3.", "p[4] = 2 and *(p + 2) = 9."], "**2 9**", verify=lambda: out('int m[2][3] = {{7,8,9},{1,2,3}}; int *p = &m[0][0]; printf("%d %d", p[4], *(p + 2));'))],
         traps=[("Swapping the dimension in the formula", "Row-major multiplies the row index by the number of COLUMNS, not rows."),
                ("Forgetting lower bounds", "Subtract the lower bound from each index before applying the formula."),
                ("int a[][]", "The inner dimension is required for parameters and declarations without initialisers."),
                ("Double transpose", "Looping j from 0 swaps each pair twice; start at i + 1.")],
         quick=[("In row-major order the address of a[i][j] for a[R][C] is", ["B + (j*R + i)s", "B + (i*C + j)s", "B + (i + j)s", "B + (i*R + j)s"], 1, "Skip i full rows of C elements, then j more."),
                ("For int a[4][5], sizeof(a[0]) with 4-byte int is", ["4", "5", "20", "80"], 2, "One row has 5 ints."),
                ("The number of elements strictly above the diagonal of an n x n matrix is", ["n^2", "n(n-1)/2", "n(n+1)/2", "n"], 1, "Count cells with j > i."),
                ("Which function parameter is invalid?", ["int a[][5]", "int (*a)[5]", "int a[5][]", "int *a[5]"], 2, "Only the first dimension may be omitted.")],
         summary=["C stores 2-D arrays row-major: a[i][j] is at base + (i x C + j) x size.", "Column-major is base + (j x R + i) x size.", "With lower bounds l1 and l2, use i - l1, j - l2 and row length u2 - l2 + 1.", "A parameter needs every dimension except the first.", "The diagonal has i == j, the anti-diagonal i + j == n - 1."],
         subs=["Multidimensional arrays", "Address calculation"], weight=5)

# =============================================================================================== 3.3
A.chapter("Arrays and Functions", "3.3 Arrays and Functions")

A.lesson("pds-arr-func", "Passing arrays: decay and modification",
         key="An array name in most expressions decays to a pointer to its first element. So a function never receives a copy of an array; it receives the address, and changes made through that address change the caller's array. Inside the function sizeof gives the pointer size, not the array size.",
         analogy=("🗺️", "Handing over a map reference", "You do not mail a whole street; you give the address of house 0. The receiver can repaint any house on the street, and has no way to tell how long the street is unless you also pass the length."),
         defs=[("Array decay", "The automatic conversion of an array name to a pointer to its first element in most expressions."),
               ("Array parameter", "A parameter declared with array notation such as int a[], which the compiler treats as a pointer int *a."),
               ("Length parameter", "An extra integer argument telling the function how many elements the array holds."),
               ("const parameter", "A pointer parameter marked const to promise that the function will not modify the elements it points to.")],
         parts=[dict(h="Decay", md="""In `f(a)` where `int a[5]`, the argument is `&a[0]`, an `int *`. These prototypes are all identical:

```c
void f(int a[5]);   void f(int a[]);   void f(int *a);
```

Decay does **not** happen for `sizeof a`, for `&a` (type pointer to array of 5 ints), and for a string literal initialising a char array. In `main`, `sizeof(a)` is 20; in `f`, `sizeof(a)` is the pointer size (8 on a 64-bit machine), so the length must be passed explicitly."""),
                dict(h="Modification and return", md="""Because the callee works on the caller's elements, this function really changes the array:

```c
void doubleAll(int a[], int n) { for (int i = 0; i < n; i++) a[i] *= 2; }
```

But reassigning the parameter itself, `a = other;`, changes only the local pointer. A function **cannot return an array**, only a pointer; returning the address of a local array is a dangling pointer. To return results either fill an array supplied by the caller, return a pointer to static or heap storage, or wrap the array in a struct (structs are copied by value, including array members)."""),
                dict(h="Passing 2-D arrays and slices", md="""A 2-D array parameter needs its column count: `void g(int a[][4], int r)`. Passing `a + 1` or `&a[1]` hands over the array starting from row 1, and `a + k` (for a 1-D array) hands over the sub-array starting at element k, which is how recursive functions on arrays are written:

```c
int sum(int *a, int n) { return n == 0 ? 0 : a[0] + sum(a + 1, n - 1); }
```

Use `const int *a` for read-only access; writing through it is a compile error.""")],
         examples=[Ex("Size inside a function", "On a machine with 8-byte pointers, what is printed?\n```c\nvoid f(int a[10]) { printf(\"%zu \", sizeof(a)); }\nint main(void) { int a[10]; f(a); printf(\"%zu\", sizeof(a)); }\n```", ["Inside f, a is a pointer: 8 bytes.", "In main, sizeof(a) = 10 x 4 = 40."], "**8 40**", verify=lambda: out('int a[10]; f(a); printf("%zu", sizeof(a));', 'void f(int a[10]) { printf("%zu ", sizeof(a)); }')),
                   Ex("Callee changes the caller", "What is printed?\n```c\nvoid f(int a[], int n) { for (int i = 0; i < n; i++) a[i] += i; }\nint main(void) { int a[4] = {10, 10, 10, 10}; f(a, 4); printf(\"%d\", a[3]); }\n```", ["a[i] += i adds the index to each element.", "a[3] becomes 10 + 3 = 13."], "**13**", verify=lambda: out('int a[4] = {10,10,10,10}; f(a, 4); printf("%d", a[3]);', 'void f(int a[], int n) { for (int i = 0; i < n; i++) a[i] += i; }')),
                   Ex("Reassigning the parameter", "What is printed?\n```c\nvoid f(int *p) { int x = 99; p = &x; *p = 5; }\nint main(void) { int a[2] = {1, 2}; f(a); printf(\"%d\", a[0]); }\n```", ["p is a copy of the pointer; p = &x redirects only the copy.", "The write goes to x, so a[0] stays 1."], "**1**", verify=lambda: out('int a[2] = {1, 2}; f(a); printf("%d", a[0]);', 'void f(int *p) { int x = 99; p = &x; *p = 5; }')),
                   Ex("Recursive sum on a slice", "What does `sum(a, 4)` return for `a = {3, 1, 4, 1}` with the recursive `sum` above?", ["sum = 3 + sum(a + 1, 3) = 3 + 1 + sum(a + 2, 2) ...", "3 + 1 + 4 + 1 = 9."], "**9**", verify=lambda: out('int a[4] = {3,1,4,1}; printf("%d", sum(a, 4));', 'int sum(int *a, int n) { return n == 0 ? 0 : a[0] + sum(a + 1, n - 1); }'))],
         traps=[("sizeof on an array parameter", "It is the pointer size. Always pass the length."),
                ("Returning a local array", "It disappears on return; return a caller-supplied or static or heap array."),
                ("Assuming a copy is passed", "Writes through an array parameter change the caller's elements."),
                ("Reassigning vs writing through", "a = b changes only the local pointer; a[i] = v changes the caller's data.")],
         quick=[("When an array is passed to a function, the function receives", ["a copy of the array", "the address of the first element", "the length only", "a hash"], 1, "Arrays decay to a pointer."),
                ("Which is equivalent to void f(int a[])?", ["void f(int a)", "void f(int *a)", "void f(int **a)", "void f(int a[][])"], 1, "Array parameters are pointers."),
                ("In a callee, sizeof(a) for int a[] on a 64-bit machine is", ["array size", "4", "8", "undefined"], 2, "It is the size of a pointer."),
                ("A function can return", ["an array by value", "a pointer to an array's first element", "an array of arrays", "nothing but ints"], 1, "Arrays cannot be returned by value.")],
         summary=["An array argument decays to a pointer to its first element.", "The callee modifies the caller's elements, never a copy.", "sizeof in the callee gives the pointer size; pass the length separately.", "a + k passes the slice starting at element k.", "Arrays cannot be returned by value, and a local array must not be returned by address."],
         subs=["Arrays and functions"], weight=5)

# =============================================================================================== 3.4
A.chapter("Strings", "3.4 Strings")

A.lesson("pds-str-basics", "Character arrays, null termination and string literals",
         key="A C string is a char array whose last character is the null character '\\0'. A string of n visible characters therefore needs n + 1 bytes. String literals live in read-only memory, so a char array initialised from one is a modifiable copy while a char pointer to one is not modifiable.",
         analogy=("🧵", "A thread with a knot", "Each character is a bead and the null character is the knot at the end. Every string function walks the beads until it feels the knot; without the knot it keeps walking into whatever memory follows."),
         defs=[("String", "A sequence of characters in a char array terminated by the null character with value 0."),
               ("Null terminator", "The character '\\0', value 0, that marks the end of a string and is not counted in its length."),
               ("String literal", "A sequence of characters in double quotes, stored as a read-only array with a terminating null."),
               ("Format specifier", "A code such as %d, %s or %c in a printf or scanf format string that says how to convert one argument.")],
         parts=[dict(h="Storage of strings", md="""```c
char a[] = "GATE";        /* 5 bytes: G A T E \\0 , modifiable copy */
char b[10] = "GATE";      /* 10 bytes, rest are \\0 */
char *p = "GATE";         /* p points to a read-only literal */
char c[4] = "GATE";       /* no room for \\0: not a valid string */
```

`sizeof(a)` is 5 but `strlen(a)` is 4. Writing `p[0] = 'g'` through the literal pointer is undefined behaviour (it usually crashes), whereas `a[0] = 'g'` is fine. An empty string `""` is one byte, just `\\0`.

Character constants use single quotes and are ints: `'A'` is 65 and `'0'` is 48, so a digit character c has the number value `c - '0'`."""),
                dict(h="Reading and writing strings", md="""| Call | Behaviour |
|---|---|
| `printf("%s", s)` | prints characters up to the null |
| `scanf("%s", s)` | skips spaces, reads one word, appends the null, no bound check |
| `gets(s)` | reads a line; removed from C11 because it cannot be made safe |
| `fgets(s, n, stdin)` | reads at most n - 1 characters, keeps the newline |
| `puts(s)` | prints s and a newline |
| `putchar(c)` / `getchar()` | one character |

`printf("%5s", "ab")` pads to width 5 on the left; `%-5s` pads on the right; `%.3s` prints at most 3 characters. Use `%c` for a char and `%d` to show its code."""),
                dict(h="Traversal and the usual loops", md="""The standard walk is `for (i = 0; s[i] != '\\0'; i++)`. A pointer version `while (*p) p++;` ends with p pointing at the null. The length of `s` is the number of steps taken.

Character classification works on codes: `'a'..'z'` are 97..122, `'A'..'Z'` are 65..90, so `c + 32` turns upper case into lower case for letters, and `c - 'a'` is the position of a lower-case letter in the alphabet (0 to 25).""")],
         examples=[Ex("Size versus length", "What is printed?\n```c\nchar s[] = \"data\\n\";\nprintf(\"%d %d\", (int)sizeof(s), (int)strlen(s));\n```", ["The characters are d, a, t, a, newline: 5 characters, plus the null gives 6 bytes.", "strlen counts 5."], "**6 5**", verify=lambda: out('char s[] = "data\\n"; printf("%d %d", (int)sizeof(s), (int)strlen(s));')),
                   Ex("Embedded null", "What does this print?\n```c\nchar s[] = \"ab\\0cd\";\nprintf(\"%d %d\", (int)strlen(s), (int)sizeof(s));\n```", ["The array holds a, b, \\0, c, d and a final \\0: 6 bytes.", "strlen stops at the first null: 2."], "**2 6**", verify=lambda: out('char s[] = "ab\\0cd"; printf("%d %d", (int)strlen(s), (int)sizeof(s));')),
                   Ex("Digits to a number", "What is printed?\n```c\nchar *s = \"4096\";\nint v = 0;\nfor (int i = 0; s[i]; i++) v = v * 10 + (s[i] - '0');\nprintf(\"%d\", v);\n```", ["Each step: v = 10 v + digit: 4, 40, 409, 4096.", "The result is 4096."], "**4096**", verify=lambda: out('char *s = "4096"; int v = 0; for (int i = 0; s[i]; i++) v = v * 10 + (s[i] - \'0\'); printf("%d", v);')),
                   Ex("Format widths", "What does `printf(\"[%6.2f][%-4d][%3s]\", 3.14159, 42, \"abcd\");` print?", ["%6.2f gives 3.14 right-aligned in 6 columns: ' 3.14'.", "%-4d gives '42  ' and %3s does not truncate: 'abcd'."], "**[  3.14][42  ][abcd]**", verify=lambda: out('printf("[%6.2f][%-4d][%3s]", 3.14159, 42, "abcd");'))],
         traps=[("Forgetting the null byte", "char s[4] = \"GATE\" has no room for the terminator; strlen is then undefined."),
                ("Writing through a literal pointer", "char *p = \"abc\"; p[0] = 'x'; is undefined. Use char p[] = \"abc\"."),
                ("sizeof versus strlen", "sizeof counts the array including nulls; strlen stops at the first null."),
                ("scanf %s overflow", "scanf does not know the array size; a long word overruns it.")],
         quick=[("The number of bytes needed to store \"HELLO\" as a string is", ["5", "6", "7", "4"], 1, "Five characters plus the null."),
                ("strlen(\"ab\\0cd\") is", ["5", "2", "4", "6"], 1, "It stops at the first null."),
                ("Which can be modified?", ["char *p = \"abc\"; p[0]", "char a[] = \"abc\"; a[0]", "both", "neither"], 1, "The array is a private copy; the literal is read-only."),
                ("The value of '7' - '0' is", ["7", "55", "48", "0"], 0, "Digit characters are consecutive.")],
         summary=["A string is a char array ending in the null character; n characters need n + 1 bytes.", "A char array initialised from a literal is modifiable; a pointer to a literal is not.", "sizeof counts the whole array, strlen counts up to the first null.", "A digit's value is c - '0'; lower case is upper case + 32.", "scanf %s and gets do not check the buffer size."],
         subs=["Strings and null termination", "Format specifiers"], weight=4)

# =============================================================================================== 3.5
A.chapter("String Manipulation", "3.5 String Manipulation")

A.lesson("pds-str-ops", "Library functions and hand-written string loops",
         key="The standard string functions work by walking to the null terminator. strlen counts, strcpy and strcat copy through the terminator, strcmp returns the difference of the first differing characters, and none of them checks buffer sizes. Output questions are solved by tracing the loop index through the characters.",
         analogy=("🪢", "Following a rope to its knot", "Each library call walks a rope hand over hand until it reaches the knot. Copying means building a second rope of the same length; comparing means walking two ropes side by side until they differ."),
         defs=[("strlen", "A function returning the number of characters before the first null character, not counting the null."),
               ("strcmp", "A function returning zero if two strings are equal, negative if the first is smaller and positive if it is larger, comparing character codes."),
               ("strcpy", "A function that copies a string including its terminating null into a destination buffer, without checking the buffer size."),
               ("Buffer overflow", "Writing beyond the end of an array, for instance by copying a longer string into a shorter buffer.")],
         parts=[dict(h="The library functions", md="""| Function | What it does | Return |
|---|---|---|
| `strlen(s)` | counts characters before `\\0` | length |
| `strcpy(d, s)` | copies s including `\\0` into d | d |
| `strncpy(d, s, n)` | copies at most n characters; may leave d unterminated | d |
| `strcat(d, s)` | appends s at the end of d | d |
| `strcmp(a, b)` | compares codes of the first differing pair | < 0, 0, > 0 |
| `strchr(s, c)` | pointer to first c in s, or NULL | pointer |
| `strstr(s, t)` | pointer to first occurrence of t in s | pointer |

`strcmp("apple", "apricot")` is negative because `'p' < 'r'` at index 2, and `strcmp("abc", "ab")` is positive because the null (0) is smaller than 'c'. `strcmp` compares **contents**; `a == b` on strings compares addresses."""),
                dict(h="Hand-written loops", md="""Typical loops are written with indexes or pointers:

```c
int len(char *s) { int n = 0; while (*s++) n++; return n; }
void copy(char *d, char *s) { while ((*d++ = *s++)) ; }
void rev(char *s) { int i = 0, j = strlen(s) - 1;
                    while (i < j) { char t = s[i]; s[i++] = s[j]; s[j--] = t; } }
```

`while ((*d++ = *s++));` copies the null too and stops because the value of the assignment is the copied character, which is 0 at the end. To check a palindrome compare `s[i]` with `s[n - 1 - i]` for i < n/2. Counting characters uses an array `cnt[256]` or `cnt[c - 'a']`."""),
                dict(h="Tracing string programs", md="""Write the string as indexed boxes, `0:'g' 1:'a' 2:'t' 3:'e' 4:'\\0'`, then move the index or pointer exactly as the code does. In pointer code remember that `*p++` reads the character and then moves p, while `(*p)++` increments the character itself and `*++p` moves first.

Appending needs room: `strcat(d, s)` requires `strlen(d) + strlen(s) + 1` bytes in d. Printing after modifying only prints up to the first null, so putting a null in the middle truncates the string.""")],
         examples=[Ex("strcmp result sign", "Is `strcmp(\"gate\", \"game\")` negative, zero or positive?", ["Compare character by character: g = g, a = a.", "At index 2 the characters are 't' (116) and 'm' (109); the first is larger, so the result is positive."], "**positive**", verify=lambda: "positive" if int(out('printf("%d", strcmp("gate", "game") > 0);')) else "negative"),
                   Ex("Reverse in place", "What is printed?\n```c\nchar s[] = \"gate\";\nfor (int i = 0, j = 3; i < j; i++, j--) { char t = s[i]; s[i] = s[j]; s[j] = t; }\nprintf(\"%s\", s);\n```", ["Swap s[0], s[3]: e a t g; then swap s[1], s[2]: e t a g.", "The loop stops when i >= j."], "**etag**", verify=lambda: out('char s[] = "gate"; for (int i = 0, j = 3; i < j; i++, j--) { char t = s[i]; s[i] = s[j]; s[j] = t; } printf("%s", s);')),
                   Ex("Null in the middle", "What does this print?\n```c\nchar s[] = \"computer\";\ns[3] = '\\0';\nprintf(\"%s %d\", s, (int)strlen(s));\n```", ["Putting a null at index 3 ends the string after 'com'.", "printf stops there; strlen is 3."], "**com 3**", verify=lambda: out('char s[] = "computer"; s[3] = 0; printf("%s %d", s, (int)strlen(s));')),
                   Ex("Pointer walk", "What is printed?\n```c\nchar *p = \"abcdef\";\nchar x = *p++;\nchar y = *++p;\nprintf(\"%c %c %s\", x, y, p);\n```", ["x = 'a' and p moves to 'b'; then ++p moves to 'c' and y = 'c'.", "p now points at \"cdef\"."], "**a c cdef**", verify=lambda: out('char *p = "abcdef"; char x = *p++; char y = *++p; printf("%c %c %s", x, y, p);')),
                   Ex("Count a character", "How many times does the loop count 'a' in `banana`?\n```c\nint c = 0;\nfor (char *p = \"banana\"; *p; p++) if (*p == 'a') c++;\n```", ["Positions 1, 3 and 5 hold 'a'.", "c = 3."], "**3**", verify=lambda: out('int c = 0; for (char *p = "banana"; *p; p++) if (*p == \'a\') c++; printf("%d", c);'))],
         traps=[("Comparing with ==", "s1 == s2 compares pointers. Use strcmp(s1, s2) == 0."),
                ("strcpy into a small buffer", "Copying a longer string overruns the destination; allocate strlen + 1."),
                ("strcat on an unterminated array", "The destination must already be a valid string."),
                ("strncpy does not always terminate", "If n characters are copied without reaching the null, add the terminator yourself.")],
         quick=[("strcmp(\"ab\", \"abc\") is", ["zero", "negative", "positive", "undefined"], 1, "The null in the first string is smaller than 'c'."),
                ("while ((*d++ = *s++)); copies", ["until s is NULL", "including the null terminator", "excluding the null terminator", "forever"], 1, "The assignment copies the null, then evaluates to 0."),
                ("To store the result of strcat(a, b) a needs at least", ["strlen(a)", "strlen(a) + strlen(b)", "strlen(a) + strlen(b) + 1", "sizeof(b)"], 2, "Both texts and one terminator."),
                ("sizeof(\"abc\") is", ["3", "4", "8", "undefined"], 1, "The literal is an array of 4 chars.")],
         summary=["Library string functions run until the null terminator and do not check bounds.", "strcmp returns the difference of the first differing characters; compare contents, not addresses.", "while ((*d++ = *s++)); is the idiomatic copy loop and also copies the null.", "strcat needs strlen(d) + strlen(s) + 1 bytes in d.", "Trace with indexed boxes and move the pointer exactly as *p++, (*p)++ and *++p dictate."],
         subs=["String functions", "Tracing string code"], weight=4)
