"""C Programming and Data Structures · Module 4: Pointers (chapters 16-20)."""
from content import clib
from learn import Ex
from learn.author import Author

A = Author("PDS")
A.section("4. Pointers")


def out(body, pre=""):
    return clib.run(body, pre).strip()


# =============================================================================================== 4.1
A.chapter("Pointer Fundamentals", "4.1 Pointer Fundamentals")

A.lesson("pds-ptr-basics", "Addresses, dereferencing and NULL",
         key="A pointer is a variable that holds the address of another object. The operator & gives an address and * follows an address to the object. A pointer has a type, and that type tells the compiler how many bytes to read and how far one step moves. A pointer that holds NULL points to nothing and must never be dereferenced.",
         analogy=("🏠", "A street address on a card", "The card is the pointer and the house is the object. Copying the card does not copy the house, and a card with no address written on it (NULL) leads nowhere."),
         defs=[("Pointer", "A variable whose value is the memory address of another object of a given type."),
               ("Address-of operator", "The unary operator & that yields the address of an lvalue."),
               ("Dereference", "Following a pointer with the unary operator * to reach the object it points to."),
               ("NULL pointer", "A pointer value, zero by convention, that is guaranteed not to point to any object.")],
         parts=[dict(h="Declaring and using", md="""```c
int x = 10;
int *p = &x;        /* p holds the address of x */
*p = 20;            /* x is now 20 */
int y = *p + 1;     /* y = 21 */
```

In a declaration the `*` belongs to each name: `int *a, b;` makes a a pointer and b an ordinary int. After `p = &x`, the expressions `*p` and `x` name the same object, and `&*p` equals `p`. A pointer is a value like any other: it can be copied, passed to functions, compared, and set to a new target."""),
                dict(h="Sizes and types", md="""All data pointers on one machine have the same size (4 bytes on a 32-bit system, 8 on 64-bit), whatever they point to. The **type** matters for two things: `*p` reads `sizeof(*p)` bytes, and `p + 1` moves `sizeof(*p)` bytes. A `void *` carries an address with no type; it cannot be dereferenced or used in arithmetic until it is converted.

`printf("%p", (void *)p)` prints the address. Comparing `p == q` compares addresses; comparing `*p == *q` compares the objects."""),
                dict(h="NULL, wild and dangling pointers", md="""| Pointer state | Cause | Result of dereferencing |
|---|---|---|
| NULL | `p = NULL;` or `p = 0;` | undefined behaviour, usually a segmentation fault |
| Uninitialised (wild) | a local pointer never assigned | undefined |
| Dangling | the object ended: freed memory, or a local that returned | undefined, may seem to work |

Test with `if (p != NULL)` or `if (p)`. A good habit is to set a pointer to NULL after freeing what it points to. Pointers to pointers are written `int **pp = &p;` and reached with `**pp`.""")],
         examples=[Ex("Writing through a pointer", "What is printed?\n```c\nint x = 5, y = 7;\nint *p = &x;\n*p = *p + y;\np = &y;\n*p = 1;\nprintf(\"%d %d\", x, y);\n```", ["*p = 5 + 7 changes x to 12.", "After p = &y, *p = 1 sets y to 1."], "**12 1**", verify=lambda: out('int x = 5, y = 7; int *p = &x; *p = *p + y; p = &y; *p = 1; printf("%d %d", x, y);')),
                   Ex("Declaration with two names", "What is the size, in bytes, of b after `int *a, b;` on a machine with 8-byte pointers and 4-byte int?", ["The star binds to a only.", "b is a plain int: 4 bytes."], "**4**", verify=lambda: out('int *a, b; printf("%d", (int)sizeof(b));')),
                   Ex("Pointer to pointer", "What is printed?\n```c\nint x = 3;\nint *p = &x;\nint **pp = &p;\n**pp = **pp + 4;\nprintf(\"%d\", **pp);\n```", ["*pp is p and the double dereference reaches x.", "x becomes 3 + 4 = 7."], "**7**", verify=lambda: out('int x = 3; int *p = &x; int **pp = &p; **pp = **pp + 4; printf("%d", **pp);')),
                   Ex("Aliasing", "What is printed?\n```c\nint a = 1;\nint *p = &a, *q = &a;\n*p += 2;\n*q *= 5;\nprintf(\"%d\", a);\n```", ["p and q both point to a.", "a = (1 + 2) x 5 = 15."], "**15**", verify=lambda: out('int a = 1; int *p = &a, *q = &a; *p += 2; *q *= 5; printf("%d", a);'))],
         traps=[("int *a, b;", "Only a is a pointer; b is an int. Write each declarator separately."),
                ("Dereferencing NULL or an uninitialised pointer", "Both are undefined; check before use."),
                ("Pointer size depends on the machine, not the target", "sizeof(char *) equals sizeof(double *)."),
                ("Confusing p and *p", "Assigning p = 5 changes where it points, *p = 5 changes the target.")],
         quick=[("After int x; int *p = &x; the expression *p is", ["the address of x", "the same object as x", "a copy of x", "undefined"], 1, "Dereferencing yields the object itself."),
                ("The size of a pointer to double is", ["8 always", "the same as a pointer to char on that machine", "equal to sizeof(double) always", "undefined"], 1, "All data pointers have the same size."),
                ("Which pointer is dangerous to dereference?", ["initialised to &x", "NULL", "pointing to a global", "pointing to an array element"], 1, "NULL points to no object."),
                ("For a pointer to a pointer to int, two dereferences give an object of type", ["int **", "int *", "int", "void"], 2, "Two dereferences reach the int.")],
         summary=["&x gives the address of x; *p follows a pointer to its target.", "A pointer's type fixes the bytes read by * and the step of + 1.", "All data pointers on one machine have the same size.", "NULL, uninitialised and dangling pointers must not be dereferenced.", "In int *a, b; only a is a pointer."],
         subs=["Pointer basics"], weight=5)

# =============================================================================================== 4.2
A.chapter("Pointer Arithmetic", "4.2 Pointer Arithmetic")

A.lesson("pds-ptr-arith", "Scaled arithmetic and valid pointer operations",
         key="Adding n to a pointer moves it by n elements, that is n x sizeof(target) bytes. Subtracting two pointers into the same array gives the number of elements between them. Only operations that stay inside an array, or one element past its end, are valid.",
         analogy=("🚶", "Steps measured in house widths", "When you tell a walker to go 3 forward, the distance depends on the width of the houses on that street. For int houses 3 steps is 12 bytes; for char houses it is 3 bytes."),
         defs=[("Pointer arithmetic", "Addition or subtraction of an integer to a pointer, scaled by the size of the pointed-to type."),
               ("Pointer difference", "The number of elements between two pointers into the same array, of type ptrdiff_t."),
               ("One-past-the-end pointer", "A pointer to the position just after the last element of an array, valid to compare and form but not to dereference."),
               ("Pointer comparison", "Relational comparison of two pointers into the same array, ordered by element position.")],
         parts=[dict(h="Scaling rules", md="""If `p` has type `T *` and holds address `A`, then:

- `p + n` is `A + n x sizeof(T)`, and `p - n` is `A - n x sizeof(T)`.
- `p++` and `p--` move by one element.
- `p - q`, for two pointers into the same array, is `(A_p - A_q) / sizeof(T)`.
- `*(p + n)` is the same as `p[n]`.

With `int a[5]` at address 1000, `&a[3]` is 1012, and `(&a[3]) - a` is 3. For a `char *` the scale is 1, for `double *` it is 8, and for a pointer to a struct it is the struct size."""),
                dict(h="Valid and invalid operations", md="""| Operation | Valid? |
|---|---|
| pointer + integer, pointer - integer | yes, inside the array or one past the end |
| pointer - pointer (same array) | yes |
| pointer == / != pointer | yes |
| pointer < pointer (same array) | yes |
| pointer + pointer | **no** |
| pointer * integer, pointer / integer | **no** |
| pointer arithmetic on `void *` | no in standard C |

Going beyond one past the end, or subtracting pointers into different arrays, is undefined behaviour even when it seems to work."""),
                dict(h="Reading pointer-walk code", md="""To predict output, convert pointer positions to indexes. For `int a[] = {10, 20, 30, 40, 50}; int *p = a;`:

| Expression | Value | Why |
|---|---|---|
| `*p++` | 10, then p at index 1 | postfix increments the pointer, `*` uses the old address |
| `*++p` | 20 | p moves first |
| `(*p)++` | the element, then it increases | the target changes, p does not move |
| `*(p + 2)` | `a[2]` | no change to p |
| `p[1]` | element after the one p points to | indexing is relative to p |

`++` and `*` have the same precedence and associate right to left, so `*p++` is `*(p++)`.""")],
         examples=[Ex("Scaled address", "An `int` pointer p holds 2000 and int is 4 bytes. What does `p + 5` hold? What does a `double *` holding 2000 give for `+ 5` (8-byte double)?", ["int: 2000 + 5 x 4 = 2020.", "double: 2000 + 5 x 8 = 2040."], "**2020 and 2040**", verify=lambda: str(2000 + 5 * 4) + " " + str(2000 + 5 * 8)),
                   Ex("Pointer difference", "What is printed?\n```c\nint a[10];\nint *p = &a[2], *q = &a[9];\nprintf(\"%d\", (int)(q - p));\n```", ["The difference is in elements, not bytes.", "9 - 2 = 7."], "**7**", verify=lambda: out('int a[10]; int *p = &a[2], *q = &a[9]; printf("%d", (int)(q - p));')),
                   Ex("Postfix on a pointer", "What is printed?\n```c\nint a[] = {10, 20, 30, 40};\nint *p = a;\nint x = *p++;\nint y = *++p;\nprintf(\"%d %d %d\", x, y, *p);\n```", ["x = 10, then p points at 20; ++p moves to 30, so y = 30.", "*p is 30."], "**10 30 30**", verify=lambda: out('int a[] = {10,20,30,40}; int *p = a; int x = *p++; int y = *++p; printf("%d %d %d", x, y, *p);')),
                   Ex("Increment the target", "What is printed?\n```c\nint a[] = {5, 6, 7};\nint *p = a;\n(*p)++;\np++;\n(*p) += 10;\nprintf(\"%d %d %d\", a[0], a[1], a[2]);\n```", ["(*p)++ changes a[0] to 6.", "After p++, += 10 changes a[1] to 16."], "**6 16 7**", verify=lambda: out('int a[] = {5,6,7}; int *p = a; (*p)++; p++; (*p) += 10; printf("%d %d %d", a[0], a[1], a[2]);'))],
         traps=[("Thinking p + 1 adds one byte", "It adds sizeof(*p) bytes."),
                ("*p++ versus (*p)++", "The first moves the pointer; the second changes the target."),
                ("Adding two pointers", "It is not allowed; subtract instead."),
                ("Subtracting unrelated pointers", "The difference is defined only inside one array.")],
         quick=[("If p is an int * holding 100 and int is 4 bytes, p + 3 holds", ["103", "112", "108", "104"], 1, "100 + 3 x 4."),
                ("The type of the difference of two int pointers is", ["int *", "a signed integer count of elements", "bytes only", "void"], 1, "It is a number of elements."),
                ("Which operation is invalid?", ["p - q", "p + 2", "p + q", "p < q"], 2, "Two pointers cannot be added."),
                ("*p++ is parsed as", ["(*p)++", "*(p++)", "++(*p)", "*(++p)"], 1, "Postfix ++ binds tighter than *.")],
         summary=["p + n moves n x sizeof(*p) bytes.", "q - p counts elements between two pointers into the same array.", "Pointer plus pointer, times or divided by anything is invalid.", "*p++ moves the pointer, (*p)++ changes the target, *++p moves first.", "Valid positions are inside the array or one past the end."],
         subs=["Pointer arithmetic"], weight=5)

# =============================================================================================== 4.3
A.chapter("Pointers and Arrays", "4.3 Pointers and Arrays")

A.lesson("pds-ptr-arrays", "Arrays versus pointers, arrays of pointers and pointers to arrays",
         key="An array name decays to a pointer to its first element, so a[i] and *(a + i) mean the same. But an array is not a pointer: it has fixed storage, sizeof gives its full size, and its name cannot be assigned. Reading declarations such as int *p[3] and int (*p)[3] correctly is a standard exam skill.",
         analogy=("🔑", "A key ring and a single key", "An array of pointers is a key ring with several keys, each to a different room. A pointer to an array is one key to a whole corridor of rooms; step with it and you move a full corridor at a time."),
         defs=[("Array of pointers", "An array whose elements are pointers, declared like int *a[5]."),
               ("Pointer to an array", "A pointer whose target is a whole array, declared like int (*p)[5]; adding 1 moves past the entire array."),
               ("Array-pointer equivalence", "The rule that a[i] is defined as *(a + i), so subscripting works on both arrays and pointers."),
               ("Declarator", "The part of a declaration that gives a name together with its pointer, array or function operators.")],
         parts=[dict(h="What is and is not the same", md="""For `int a[5]; int *p = a;`:

| Expression | a (array) | p (pointer) |
|---|---|---|
| `a[i]` / `p[i]` | same element | same element |
| `sizeof` | 20 (whole array) | 8 (pointer) |
| `&a` / `&p` | address of the whole array, type `int (*)[5]` | address of the pointer, a pointer to pointer to int |
| `a++` / `a = q` | **error**: not an lvalue | allowed |
| `a + 1` / `p + 1` | next element | next element |

`&a + 1` moves past the entire array (20 bytes) while `a + 1` moves 4 bytes. This single fact answers many exam questions."""),
                dict(h="Reading declarations", md="""Read from the name outward, with `[]` and `()` binding tighter than `*`:

| Declaration | Meaning |
|---|---|
| `int *p[3]` | p is an array of 3 pointers to int |
| `int (*p)[3]` | p is a pointer to an array of 3 ints |
| `int *f(void)` | f is a function returning a pointer to int |
| `int (*f)(void)` | f is a pointer to a function returning int |
| `char *names[] = {"ab", "cde"}` | array of char pointers, each to a literal |

The 2-D array `int m[2][3]` decays to `int (*)[3]`, so `m + 1` moves 12 bytes, and `*(m + 1)` is the second row as an `int *`."""),
                dict(h="2-D indexing through pointers", md="""`m[i][j]` is `*(*(m + i) + j)`. With `int m[2][3]`, `*m` is the first row (decayed to `int *`), `*(*m)` is `m[0][0]`, and `*(m[1] + 2)` is `m[1][2]`.

A **jagged** structure is built with an array of pointers: `int *rows[3]` where each `rows[i]` points to a separately sized array. Unlike `int m[3][4]`, the rows need not be adjacent and `sizeof(rows)` is 3 pointers, not 3 x 4 ints.""")],
         examples=[Ex("Past the whole array", "int a[5] starts at 1000, ints are 4 bytes. What are `a + 1` and `&a + 1`?", ["a + 1 moves one int: 1004.", "&a + 1 moves one whole array of 5 ints = 20 bytes: 1020."], "**1004 and 1020**", verify=lambda: str(1000 + 4) + " " + str(1000 + 20)),
                   Ex("sizeof array versus pointer", "With 8-byte pointers, what is printed?\n```c\nint a[6];\nint *p = a;\nprintf(\"%d %d\", (int)sizeof(a), (int)sizeof(p));\n```", ["sizeof(a) = 6 x 4 = 24.", "sizeof(p) = 8."], "**24 8**", verify=lambda: out('int a[6]; int *p = a; printf("%d %d", (int)sizeof(a), (int)sizeof(p));')),
                   Ex("Row pointer", "What is printed?\n```c\nint m[3][4] = {0};\nprintf(\"%d %d\", (int)((char *)(m + 1) - (char *)m), (int)((char *)(*m + 1) - (char *)*m));\n```", ["m + 1 skips one row of 4 ints = 16 bytes.", "*m + 1 skips one int = 4 bytes."], "**16 4**", verify=lambda: out('int m[3][4] = {0}; printf("%d %d", (int)((char *)(m + 1) - (char *)m), (int)((char *)(*m + 1) - (char *)*m));')),
                   Ex("Array of strings", "What is printed?\n```c\nchar *s[] = {\"red\", \"green\", \"blue\"};\nprintf(\"%c %s %d\", s[1][2], s[2] + 1, (int)strlen(s[0]));\n```", ["s[1][2] is the third letter of green: 'e'.", "s[2] + 1 is \"lue\" and strlen(\"red\") is 3."], "**e lue 3**", verify=lambda: out('char *s[] = {"red", "green", "blue"}; printf("%c %s %d", s[1][2], s[2] + 1, (int)strlen(s[0]));'))],
         traps=[("Array equals pointer", "They convert to each other in expressions but differ in sizeof, assignability and &."),
                ("&a + 1", "It skips the whole array, not one element."),
                ("int *p[3] versus int (*p)[3]", "Parentheses change the meaning; read from the name outward."),
                ("a++ on an array name", "The name of an array is not a modifiable lvalue.")],
         quick=[("int *p[4] declares", ["a pointer to 4 ints", "an array of 4 pointers to int", "a function", "a 4-byte pointer"], 1, "[] binds tighter than *."),
                ("For int a[5], &a + 1 differs from a + 1 by", ["nothing", "4 bytes", "16 bytes", "a whole array minus one int"], 3, "&a + 1 skips 20 bytes, a + 1 skips 4: difference 16."),
                ("m[i][j] is equivalent to", ["*(m + i + j)", "*(*(m + i) + j)", "*m + i + j", "(m + i)[j]"], 1, "Index the row, then the element."),
                ("A string array such as char *s[] = {\"a\", \"bc\"} stores", ["the characters inside the array", "two pointers to literals", "a 2-D char array", "nothing until run time"], 1, "Each element is a char *.")],
         summary=["a[i] is *(a + i); an array name decays to a pointer to its first element.", "An array is not a pointer: sizeof, &a and assignability differ.", "&a + 1 moves past the whole array; a + 1 moves past one element.", "int *p[3] is an array of pointers; int (*p)[3] is a pointer to an array.", "m[i][j] is *(*(m + i) + j); m + 1 skips a whole row."],
         subs=["Pointers & arrays", "Declarations"], weight=5)

# =============================================================================================== 4.4
A.chapter("Pointers and Functions", "4.4 Pointers and Functions")

A.lesson("pds-ptr-func", "Passing and returning pointers; multiple levels",
         key="To let a function change a caller's variable, pass its address. To let it change a caller's pointer, pass the address of that pointer, a pointer to pointer. A function may return a pointer, but never to one of its own local variables, which end when it returns.",
         analogy=("📬", "Handing out keys", "Passing a value is giving someone a copy of your document; passing a pointer is giving a key to your cabinet. To let someone change which cabinet your key opens, you must give them the key to the key box: a pointer to the pointer."),
         defs=[("Output parameter", "A pointer parameter through which a function stores a result in the caller's variable."),
               ("Pointer to pointer", "A pointer whose target is itself a pointer, declared with two stars."),
               ("Dangling return", "Returning the address of a local variable, which no longer exists after the function ends."),
               ("Pass by address", "Passing a pointer to the caller's object so the callee can read or modify the original.")],
         parts=[dict(h="Modifying the caller's data", md="""```c
void swap(int *a, int *b) { int t = *a; *a = *b; *b = t; }
...  swap(&x, &y);
```

The pointers are copies, but both copies hold the addresses of x and y, so the swap works. Multiple results can be returned through several output parameters, as in `void minmax(int a[], int n, int *mn, int *mx)`.

Inside the callee, `p = &other;` changes only the local copy of the pointer; `*p = value;` changes the caller's object."""),
                dict(h="Changing the caller's pointer", md="""To make a function **set a pointer** in the caller, pass a pointer to that pointer:

```c
void alloc(int **pp) { *pp = malloc(4); }
...  int *q; alloc(&q);      /* q now points to the new block */
```

With a plain `int *p` parameter, `p = malloc(4)` would change only the copy and leak the memory. The same rule applies to inserting at the head of a linked list: the function needs `node **head` or must return the new head."""),
                dict(h="Returning pointers", md="""A pointer may be returned if its target outlives the function: a global or static object, memory from `malloc`, or an element of an array passed in.

```c
int *maxp(int *a, int *b) { return *a > *b ? a : b; }   /* fine */
int *bad(void) { int x = 5; return &x; }                /* dangling */
```

A returned pointer to a static is shared by every call, so its value changes when the function is called again. `const` in a parameter, `const int *p`, forbids modifying `*p` through p; `int *const p` forbids changing p itself.""")],
         examples=[Ex("Swap through pointers", "What is printed?\n```c\nvoid exch(int *a, int *b) { int t = *a; *a = *b; *b = t; }\nint main(void) { int x = 3, y = 8; exch(&x, &y); printf(\"%d %d\", x, y); }\n```", ["a and b hold the addresses of x and y.", "The values are exchanged: x = 8, y = 3."], "**8 3**", verify=lambda: out('int x = 3, y = 8; exch(&x, &y); printf("%d %d", x, y);', 'void exch(int *a, int *b) { int t = *a; *a = *b; *b = t; }')),
                   Ex("Copy of the pointer", "What is printed?\n```c\nvoid f(int *p) { p = p + 1; *p = 9; }\nint main(void) { int a[3] = {1, 2, 3}; f(a); printf(\"%d %d\", a[0], a[1]); }\n```", ["p is a copy and starts at a[0]; p = p + 1 moves the copy to a[1].", "*p = 9 writes a[1], so a[0] = 1 and a[1] = 9."], "**1 9**", verify=lambda: out('int a[3] = {1,2,3}; f(a); printf("%d %d", a[0], a[1]);', 'void f(int *p) { p = p + 1; *p = 9; }')),
                   Ex("Pointer to pointer parameter", "What is printed?\n```c\ntypedef int *IP;\nvoid f(IP *pp, IP r) { *pp = r; }\nint main(void) {\n    int a = 1, b = 2;\n    IP p = &a;\n    f(&p, &b);\n    printf(\"%d\", *p);\n}\n```", ["*pp is p, so the call sets p = &b.", "*p is now b = 2."], "**2**", verify=lambda: out('int a = 1, b = 2; IP p = &a; f(&p, &b); printf("%d", *p);', 'typedef int *IP;\nvoid f(IP *pp, IP r) { *pp = r; }')),
                   Ex("Returned pointer", "What is printed?\n```c\nint *larger(int *a, int *b) { return *a > *b ? a : b; }\nint main(void) { int x = 4, y = 9; *larger(&x, &y) = 0; printf(\"%d %d\", x, y); }\n```", ["larger returns the address of y, the larger value.", "Assigning 0 through it sets y = 0; x stays 4."], "**4 0**", verify=lambda: out('int x = 4, y = 9; *larger(&x, &y) = 0; printf("%d %d", x, y);', 'int *larger(int *a, int *b) { return *a > *b ? a : b; }'))],
         traps=[("Reassigning the pointer parameter", "p = new; inside the function does not change the caller's pointer; pass a pointer to pointer."),
                ("Returning &local", "The local ends at return; the pointer dangles."),
                ("Forgetting & at the call", "Passing x instead of &x passes a value where an address is needed."),
                ("const confusion", "const int *p protects the target; int *const p protects the pointer.")],
         quick=[("To let a function change the caller's int pointer, pass", ["the pointer by value", "int **", "int", "a const int"], 1, "The address of the pointer."),
                ("Which function is unsafe?", ["int *f(int *p){return p;}", "int *f(void){static int x;return &x;}", "int *f(void){int x;return &x;}", "int *f(void){return malloc(4);}"], 2, "It returns the address of a local variable."),
                ("After f(&p) where void f(int **q){*q = NULL;}, p is", ["unchanged", "NULL", "undefined", "freed"], 1, "*q is p."),
                ("const int *p means", ["p cannot change", "*p cannot be modified through p", "both fixed", "neither"], 1, "The pointer may move; the target is read-only through it.")],
         summary=["Pass &x so a function can change x; the pointer itself is still a copy.", "To change the caller's pointer, pass a pointer to that pointer.", "Never return the address of a local variable.", "A returned pointer may target static, heap or caller-owned storage.", "const int *p protects the target; int *const p protects the pointer."],
         subs=["Pointers and functions"], weight=5)

# =============================================================================================== 4.5
A.chapter("Advanced Pointers", "4.5 Advanced Pointers")

A.lesson("pds-ptr-adv", "Function pointers, void pointers, const and bad pointers",
         key="A function pointer stores the address of a function and lets a program choose the function at run time. A void pointer holds any data address but must be cast before use. const placement decides what is read-only, and dangling and wild pointers are the commonly examined errors.",
         analogy=("📞", "Phone numbers", "A function pointer is a phone number: you can store it, pass it around and dial it later to run whoever answers. A void pointer is an unlabelled envelope; you must know what is inside before you open it."),
         defs=[("Function pointer", "A pointer whose value is the address of a function with a given return type and parameter types."),
               ("void pointer", "A generic pointer of type void * that can hold the address of any object but cannot be dereferenced directly."),
               ("Dangling pointer", "A pointer that still holds the address of an object that has been freed or has gone out of scope."),
               ("Wild pointer", "A pointer that has never been initialised and holds an indeterminate address.")],
         parts=[dict(h="Function pointers", md="""```c
int add(int a, int b) { return a + b; }
int (*op)(int, int) = add;        /* or &add */
int r = op(3, 4);                 /* same as (*op)(3, 4) = 7 */
```

The parentheses in `int (*op)(int, int)` matter: `int *op(int, int)` declares a function returning `int *`. An array of function pointers, `int (*ops[2])(int, int) = {add, sub};`, selects an operation by index. Callbacks work this way, for example the comparison function passed to `qsort(base, n, size, cmp)`, where `cmp(const void *, const void *)` returns negative, zero or positive."""),
                dict(h="void pointers and casts", md="""`void *p` can receive any data pointer without a cast in C, and can be assigned back to any data pointer type. It cannot be dereferenced and has no arithmetic in standard C, because the size of the target is unknown. `malloc` returns `void *`, and generic code such as `qsort` and `memcpy` uses it.

Reinterpreting memory through another type, `*(char *)&x`, reads the bytes of x; on a little-endian machine, with `int x = 1;`, the first byte is 1, a classic endianness test. Accessing an object through an incompatible pointer type is otherwise undefined."""),
                dict(h="const, dangling and wild pointers", md="""| Declaration | Meaning |
|---|---|
| `const int *p` | cannot change `*p`; p can move |
| `int *const p` | cannot move p; `*p` can change |
| `const int *const p` | neither can change |

A **dangling pointer** results from `free(p)` without clearing p, returning `&local`, or using a pointer to a block after `realloc` moved it. A **wild pointer** is an uninitialised pointer. Both are undefined to dereference. Defences: set freed pointers to NULL, initialise pointers at declaration, and never keep a pointer to a local beyond its block.""")],
         examples=[Ex("Calling through a function pointer", "What is printed?\n```c\nint plus(int a, int b) { return a + b; }\nint times(int a, int b) { return a * b; }\nint main(void) {\n    int (*f[2])(int, int) = {plus, times};\n    printf(\"%d\", f[1](3, 4) + f[0](3, 4));\n}\n```", ["f[1] is times: 12; f[0] is plus: 7.", "12 + 7 = 19."], "**19**", verify=lambda: out('int (*f[2])(int, int) = {plus, times}; printf("%d", f[1](3, 4) + f[0](3, 4));', 'int plus(int a, int b) { return a + b; }\nint times(int a, int b) { return a * b; }')),
                   Ex("Endianness test", "On a little-endian machine, what is printed?\n```c\nint x = 258;\nprintf(\"%d\", *(unsigned char *)&x);\n```", ["258 = 0x00000102; the least significant byte is 0x02.", "A little-endian machine stores it first."], "**2**", verify=lambda: out('int x = 258; printf("%d", *(unsigned char *)&x);')),
                   Ex("void pointer round trip", "What is printed?\n```c\nint x = 7;\nvoid *v = &x;\nint *p = v;\n*p = *p * 3;\nprintf(\"%d\", *(int *)v);\n```", ["v and p refer to x.", "x = 21."], "**21**", verify=lambda: out('int x = 7; void *v = &x; int *p = v; *p = *p * 3; printf("%d", *(int *)v);')),
                   Ex("Which const?", "How many of the following assignments are errors?\n```c\nconst int *p = &a;\nint *const q = &a;\n*p = 1;    /* (1) */\np = &b;    /* (2) */\n*q = 1;    /* (3) */\nq = &b;    /* (4) */\n```", ["(1) writes through a pointer to const: error.", "(4) moves a const pointer: error. (2) and (3) are fine, so 2 errors."], "**2**", verify=lambda: 2)],
         traps=[("int *f(int) versus int (*f)(int)", "Without the parentheses it is a function returning a pointer."),
                ("Dereferencing void *", "A void pointer must be cast first."),
                ("Use after free", "The pointer still holds the old address; set it to NULL after free."),
                ("Which side is const", "Read the declaration from the name; const binds to the thing on its left.")],
         quick=[("int (*p)(int) declares", ["a function returning int *", "a pointer to a function taking int and returning int", "an array of functions", "a pointer to int"], 1, "The star is inside parentheses."),
                ("Which is permitted in standard C?", ["arithmetic on void *", "dereferencing void *", "assigning any data pointer to void *", "adding two void *"], 2, "void * receives any data pointer."),
                ("A pointer left uninitialised is called", ["dangling", "wild", "null", "constant"], 1, "It holds an indeterminate address."),
                ("After free(p); the safest next step is", ["p++", "p = NULL;", "free(p) again", "*p = 0"], 1, "Clearing avoids use after free and double free.")],
         summary=["A function pointer is declared int (*f)(int, int) and called as f(a, b).", "void * holds any data address but must be cast before dereferencing.", "const int *p protects the target; int *const p protects the pointer.", "Dangling pointers refer to freed or ended objects; wild pointers are uninitialised.", "qsort-style callbacks pass a comparison function pointer."],
         subs=["Advanced pointers"], weight=4)
