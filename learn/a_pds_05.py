"""C Programming and Data Structures · Module 5: Memory Management and User-Defined Types (chapters 21-25)."""
from content import clib
from learn import Ex
from learn.author import Author

A = Author("PDS")
A.section("5. Memory Management and User-Defined Types")


def out(body, pre=""):
    return clib.run(body, pre).strip()


# =============================================================================================== 5.1
A.chapter("Memory Organisation", "5.1 Memory Organisation")

A.lesson("pds-mem-layout", "Process memory layout, stack frames and lifetime",
         key="A running C program has five regions: the text segment (code), initialised data, uninitialised data (BSS), the heap that grows upward on request, and the stack that grows downward with calls. Where a variable lives decides how long it lives and what its initial value is.",
         analogy=("🏗️", "A warehouse with fixed shelves and a moving pile", "Code and global shelves are built before opening and stay until closing. The stack is a pile of trays added and removed in order at one end. The heap is open floor space you ask for and must give back yourself."),
         defs=[("Text segment", "The read-only region holding the machine code of the program."),
               ("Data and BSS segments", "Regions for global and static variables: data for those with a non-zero initialiser, BSS for those zero initialised."),
               ("Heap", "The region from which malloc and related functions allocate blocks that live until freed."),
               ("Stack frame", "The block of stack memory holding one call's parameters, local variables, saved registers and return address.")],
         parts=[dict(h="The five regions", md="""| Region | Holds | Lifetime | Initial value |
|---|---|---|---|
| Text | machine code, string literals (usually read-only) | whole run | fixed |
| Data | initialised globals and statics | whole run | the initialiser |
| BSS | uninitialised globals and statics | whole run | 0 |
| Heap | `malloc` blocks | until `free` | garbage |
| Stack | locals, parameters, return addresses | the function call | garbage |

On most systems the heap grows toward higher addresses and the stack toward lower ones, so they approach each other in the gap between them. Running out of stack (deep recursion) gives a stack overflow; running out of heap makes `malloc` return NULL."""),
                dict(h="What a call does to the stack", md="""A call pushes a **frame**: the arguments (or registers carrying them), the **return address**, the saved frame pointer, and space for locals. When the function returns, the frame is popped and the saved return address is used to continue.

This is why locals vanish after return, why every recursive call has its own copy of its variables, and why the maximum recursion depth is limited by the stack size divided by the frame size. A function with a large local array, `int a[100000]`, can overflow the stack on one call."""),
                dict(h="Which variable lives where", md="""```c
int g = 5;              /* data */
int h;                  /* BSS */
void f(void) {
    int a = 1;          /* stack */
    static int s = 2;   /* data (initialised static) */
    static int z;       /* BSS */
    int *p = malloc(4); /* p is on the stack; the 4 bytes are on the heap */
}
```

String literals such as `"hi"` are in read-only data; a pointer to one lives wherever the pointer lives. A common question: the pointer variable and its target can be in different regions.""")],
         examples=[Ex("Where does each live?", "In the code above, in which segment is the block returned by `malloc(4)`, and in which is the variable `p`?", ["The block comes from malloc: heap.", "p is an ordinary local variable: stack."], "**block on the heap; p on the stack**", verify=lambda: "block on the heap; p on the stack"),
                   Ex("Segments of globals", "How many of the variables `int g = 5; int h; static int s = 2; static int z;` are placed in BSS?", ["h and z have no initialiser and are zero filled.", "g and s have non-zero initialisers: data. BSS holds 2."], "**2**", verify=lambda: 2),
                   Ex("Frames for recursion", "Each frame of `f(int n)` takes 32 bytes and the stack limit is 8 MiB. Roughly how deep can the recursion go?", ["8 MiB = 8 x 1048576 = 8388608 bytes.", "8388608 / 32 = 262144 frames."], "**262144**", verify=lambda: 8 * 1048576 // 32),
                   Ex("Static survives", "What is printed?\n```c\nvoid f(void) { static int n = 10; int m = 10; n++; m++; printf(\"%d %d \", n, m); }\nint main(void) { f(); f(); }\n```", ["Static n continues: 11, then 12.", "Automatic m restarts: 11 each time."], "**11 11 12 11**", verify=lambda: out('f(); f();', 'void f(void) { static int n = 10; int m = 10; n++; m++; printf("%d %d ", n, m); }'))],
         traps=[("Pointer and target in the same place", "A stack pointer can point to heap memory; the two live in different regions."),
                ("Heap uninitialised", "malloc does not zero memory; calloc does."),
                ("Stack growth direction", "On most machines the stack grows toward lower addresses; do not assume more."),
                ("Large locals", "A big local array can overflow the stack; allocate it on the heap or make it static.")],
         quick=[("Uninitialised global variables are stored in", ["stack", "heap", "BSS", "text"], 2, "BSS is zero filled."),
                ("The return address of a call is saved in", ["the heap", "the stack frame", "the data segment", "the BSS"], 1, "It is part of the call's frame."),
                ("Memory obtained with malloc comes from", ["the stack", "the heap", "the text segment", "a register"], 1, "Dynamic allocation uses the heap."),
                ("A static local variable resides in", ["the stack", "the data or BSS segment", "the heap", "a register"], 1, "It has static storage duration.")],
         summary=["The five regions are text, data, BSS, heap and stack.", "Globals and statics live in data or BSS and start at 0 unless initialised.", "Locals and parameters live in the stack frame of the call and vanish on return.", "malloc memory lives on the heap until freed and starts uninitialised.", "Deep recursion or large locals overflow the stack."],
         subs=["Memory layout"], weight=3)

# =============================================================================================== 5.2
A.chapter("Dynamic Memory Allocation", "5.2 Dynamic Memory Allocation")

A.lesson("pds-mem-dynamic", "malloc, calloc, realloc, free and the usual errors",
         key="malloc(n) returns a pointer to n uninitialised bytes on the heap, or NULL on failure. calloc zero-fills, realloc resizes and may move the block, and free releases it. Every block needs exactly one free; forgetting is a leak, freeing twice or using freed memory is undefined.",
         analogy=("🧳", "A left-luggage office", "You hand over a request and get a ticket (pointer). The office keeps your bag until you return the ticket. Losing the ticket means the bag is stuck forever (a leak); presenting the ticket twice, or after returning it, causes chaos."),
         defs=[("malloc", "A library function that allocates a block of the requested number of bytes on the heap and returns its address, or NULL if it fails."),
               ("Memory leak", "A heap block that is no longer reachable by any pointer but has not been freed."),
               ("Use after free", "Reading or writing a heap block after it has been released with free, which is undefined behaviour."),
               ("Double free", "Calling free twice on the same pointer value, which corrupts the allocator and is undefined.")],
         parts=[dict(h="The allocation functions", md="""| Call | Effect |
|---|---|
| `malloc(n)` | n bytes, **uninitialised**; NULL if memory is exhausted |
| `calloc(k, s)` | k x s bytes, **all zero** |
| `realloc(p, n)` | resizes to n bytes, may move; old contents kept up to the smaller size; `realloc(NULL, n)` acts like malloc |
| `free(p)` | releases a block from malloc/calloc/realloc; `free(NULL)` does nothing |

```c
int *a = malloc(10 * sizeof(int));        /* better than 40 */
if (a == NULL) { /* handle failure */ }
a[9] = 1;
free(a);  a = NULL;
```

Write `sizeof(*a)` or `sizeof(int)` instead of a hard-coded 4 so the code does not depend on the size of int. In C there is no need to cast the result of malloc."""),
                dict(h="Errors and how to count them", md="""| Error | Cause | Result |
|---|---|---|
| Leak | the only pointer is overwritten or lost | memory is never returned |
| Use after free | access through a stale pointer | undefined |
| Double free | `free(p); free(p);` | undefined, often a crash |
| Freeing a non-heap pointer | `free(&x)` or a pointer into the middle of a block | undefined |
| Buffer overflow | writing beyond the allocated size | corrupts neighbouring data |

A question may ask **how many bytes leak**: sum the sizes of the blocks that are never freed by the end, taking into account pointers that were overwritten before being freed. Statements like `p = malloc(8); p = malloc(16);` leak the first 8 bytes."""),
                dict(h="realloc and 2-D allocation", md="""`p = realloc(p, newsize)` can return NULL and then the old block is still valid, so assign to a temporary first. If the block moves, the old pointer is invalid and all copies of it dangle.

A dynamic 2-D array can be an array of row pointers: `typedef int *Row; Row *m = malloc(r * sizeof(Row)); for (i = 0; i < r; i++) m[i] = malloc(c * sizeof(int));` which needs r + 1 calls to `free`. A single block `int *m = malloc(r * c * sizeof(int));` indexed as `m[i * c + j]` needs one.""")],
         examples=[Ex("Bytes allocated", "How many bytes does `malloc(5 * sizeof(double) + 3 * sizeof(char))` request, with 8-byte double?", ["5 x 8 = 40 bytes for the doubles.", "3 x 1 = 3 bytes for the chars: 43."], "**43**", verify=lambda: 5 * 8 + 3),
                   Ex("Leak count", "How many bytes are leaked at the end of this program (int is 4 bytes)?\n```c\nint *p = malloc(10 * sizeof(int));\np = malloc(5 * sizeof(int));\nfree(p);\n```", ["The first block of 40 bytes loses its only pointer.", "The second block of 20 bytes is freed."], "**40**", verify=lambda: 10 * 4),
                   Ex("calloc versus malloc", "What is printed?\n```c\nint *a = calloc(4, sizeof(int));\nint s = 0;\nfor (int i = 0; i < 4; i++) s += a[i];\nprintf(\"%d\", s);\n```", ["calloc zero fills the four ints.", "The sum is 0."], "**0**", verify=lambda: out('int *a = calloc(4, sizeof(int)); int s = 0; for (int i = 0; i < 4; i++) s += a[i]; printf("%d", s);')),
                   Ex("Number of free calls", "A program builds a 5 x 8 array as 5 separately allocated rows plus an array of row pointers. How many calls to free are needed?", ["One free for each of the 5 rows.", "One more for the pointer array: 6."], "**6**", verify=lambda: 5 + 1)],
         traps=[("malloc does not clear memory", "Use calloc, or write the values before reading."),
                ("Not checking NULL", "malloc can fail; dereferencing NULL is undefined."),
                ("realloc into the same pointer", "If it returns NULL you lose the original block; use a temporary."),
                ("free then use", "Clear the pointer after freeing.")],
         quick=[("calloc(n, s) differs from malloc(n * s) in that it", ["is faster", "zero-fills the block", "uses the stack", "returns an int"], 1, "calloc initialises the bytes to zero."),
                ("free(NULL) is", ["an error", "undefined", "harmless", "a leak"], 2, "It does nothing."),
                ("Two consecutive malloc calls assigned to the same pointer without a free cause", ["a double free", "a leak", "a stack overflow", "no problem"], 1, "The first block is unreachable."),
                ("After free(p), using *p is", ["valid until the next malloc", "undefined behaviour", "always zero", "a compile error"], 1, "The block no longer belongs to the program.")],
         summary=["malloc returns uninitialised heap bytes or NULL; calloc zero-fills.", "Every allocated block needs exactly one free.", "Overwriting the only pointer to a block leaks it.", "Use after free and double free are undefined behaviour.", "realloc may move a block; assign through a temporary pointer."],
         subs=["Dynamic allocation"], weight=4)

# =============================================================================================== 5.3
A.chapter("Structures", "5.3 Structures")

A.lesson("pds-mem-struct", "Declaring, nesting and pointing to structures",
         key="A structure groups members of different types under one name. Members are accessed with a dot on an object and an arrow on a pointer, p->m meaning (*p).m. Structures are copied by value on assignment and in function calls, including any arrays inside them, so large structures are normally passed by pointer.",
         analogy=("📇", "A record card", "Each card has fixed labelled fields. Copying the card copies every field; holding a pointer to the card lets you edit the original. A card can contain another card, as a nested structure."),
         defs=[("Structure", "A user-defined type that groups named members of possibly different types stored in declaration order."),
               ("Member access", "Selecting a member with the dot operator on a structure or the arrow operator on a pointer to a structure."),
               ("Nested structure", "A structure that has another structure as one of its members."),
               ("Self-referential structure", "A structure containing a pointer to its own type, used to build linked data structures.")],
         parts=[dict(h="Declaring and using", md="""```c
struct student { int roll; char name[20]; float cgpa; };
struct student s = {7, "Asha", 8.5};
struct student *p = &s;
s.roll = 8;        p->roll = 9;        (*p).cgpa = 9.0;
```

`typedef struct student Student;` lets you write `Student s;`. Initialisers fill members in order, and the rest are zero. Assignment `t = s;` copies every member, including the whole `name` array. Structures cannot be compared with `==`; compare member by member."""),
                dict(h="Passing and returning", md="""| How | What is copied | Effect on caller |
|---|---|---|
| `void f(struct student x)` | the whole structure | none |
| `void f(struct student *x)` | one pointer | changes visible |
| `struct student f(void)` | the structure is returned by value | none |

A structure containing an array is copied with the array, so passing it by value hides the **array decay** rule that applies to a bare array. Large structures are passed by pointer (`const` if read-only) for speed."""),
                dict(h="Nesting, arrays and self-reference", md="""An **array of structures** `struct student cls[30];` stores the records contiguously, and `cls[i].roll` or `(cls + i)->roll` reaches a member. A **nested** structure is reached with chained dots: `e.addr.city`.

A structure may not contain a member of its own type, because its size would be infinite, but it may contain a **pointer** to its own type:

```c
struct node { int data; struct node *next; };
```

This self-referential form is the basis of linked lists and trees.""")],
         examples=[Ex("Copy by value", "What is printed?\n```c\nstruct P { int x, y; };\nstruct P a = {1, 2}, b;\nb = a;\nb.x = 10;\nprintf(\"%d %d\", a.x, b.x);\n```", ["Assignment copies all members.", "Changing b.x leaves a.x at 1."], "**1 10**", verify=lambda: out('struct P a = {1, 2}, b; b = a; b.x = 10; printf("%d %d", a.x, b.x);', 'struct P { int x, y; };')),
                   Ex("Arrow versus dot", "What is printed?\n```c\nstruct P { int x, y; };\nstruct P a = {3, 4};\nstruct P *p = &a;\np->x += p->y;\nprintf(\"%d\", a.x);\n```", ["p->x is a.x.", "a.x becomes 3 + 4 = 7."], "**7**", verify=lambda: out('struct P a = {3, 4}; struct P *p = &a; p->x += p->y; printf("%d", a.x);', 'struct P { int x, y; };')),
                   Ex("Array inside a structure", "What is printed?\n```c\nstruct S { int v[2]; };\nvoid f(struct S s) { s.v[0] = 99; }\nint main(void) { struct S a = { {1, 2} }; f(a); printf(\"%d\", a.v[0]); }\n```", ["The structure is copied together with its array.", "The caller's array is unchanged: 1."], "**1**", verify=lambda: out('struct S a = { {1, 2} }; f(a); printf("%d", a.v[0]);', 'struct S { int v[2]; };\nvoid f(struct S s) { s.v[0] = 99; }')),
                   Ex("Array of structures", "What is printed?\n```c\nstruct T { int id; int score; };\nstruct T t[3] = { {1, 50}, {2, 70}, {3, 60} };\nint best = 0;\nfor (int i = 1; i < 3; i++) if (t[i].score > t[best].score) best = i;\nprintf(\"%d\", t[best].id);\n```", ["The highest score is 70 at index 1.", "Its id is 2."], "**2**", verify=lambda: out('struct T t[3] = { {1, 50}, {2, 70}, {3, 60} }; int best = 0; for (int i = 1; i < 3; i++) if (t[i].score > t[best].score) best = i; printf("%d", t[best].id);', 'struct T { int id; int score; };'))],
         traps=[("Comparing with ==", "Structures cannot be compared as a whole."),
                ("p.x on a pointer", "Use p->x or (*p).x."),
                ("A struct containing itself", "It needs infinite space; use a pointer to the same type."),
                ("Expecting a by-value struct to change", "The callee works on a copy.")],
         quick=[("For struct S *p, p->m is the same as", ["*p.m", "(*p).m", "&p.m", "p.m"], 1, "Dereference first, then select."),
                ("Assigning one structure variable to another of the same type", ["is an error", "copies all members", "copies the address", "copies only the first member"], 1, "Structure assignment is member-wise."),
                ("Which is a valid self-referential declaration?", ["struct n { struct n x; };", "struct n { struct n *x; };", "struct n { n x; };", "struct n { void x; };"], 1, "A pointer to the same type is allowed."),
                ("Passing a large structure to a function is usually done", ["by value", "by pointer", "by name", "by macro"], 1, "It avoids copying every member.")],
         summary=["A structure groups members; access with . on objects and -> on pointers.", "Structure assignment and by-value passing copy every member, including arrays.", "Structures cannot be compared with ==.", "A structure cannot contain itself, but may contain a pointer to its own type.", "Arrays of structures are stored contiguously."],
         subs=["Structures"], weight=4)

# =============================================================================================== 5.4
A.chapter("Structure Memory and Unions", "5.4 Structure Memory and Unions")

A.lesson("pds-mem-union", "Padding, alignment, sizeof and unions",
         key="The compiler aligns each structure member to a multiple of its own size and pads the end so arrays of the structure stay aligned. sizeof(struct) therefore depends on member order. A union stores all members at the same address, so its size is that of the largest member and only the last written member is meaningful.",
         analogy=("🧱", "Bricks on a grid", "Every brick must start on a grid line equal to its own width, so gaps appear between bricks of different sizes. A union is a single slot in which different bricks can be placed one at a time."),
         defs=[("Alignment", "The rule that an object of size n is stored at an address that is a multiple of n (up to the machine word)."),
               ("Padding", "Unused bytes inserted between or after structure members to satisfy alignment."),
               ("Union", "A type whose members all start at the same address, so it occupies the size of its largest member."),
               ("Endianness", "The order, least significant byte first (little-endian) or last (big-endian), in which a multi-byte value is stored.")],
         parts=[dict(h="Structure size with padding", md="""Rules used in exam questions (4-byte int, 8-byte double aligned to 8, char 1, short 2):

1. Each member starts at an offset that is a multiple of its alignment.
2. The total size is rounded up to a multiple of the **largest** member alignment.

```c
struct A { char c; int i; char d; };   /* c@0, pad 3, i@4, d@8, pad 3 -> 12 */
struct B { int i; char c; char d; };   /* i@0, c@4, d@5, pad 2 -> 8 */
```

Same members, different order, different size: 12 versus 8. Putting members in decreasing size order minimises padding. `offsetof(struct A, i)` gives 4."""),
                dict(h="Unions", md="""```c
union U { int i; char c[4]; float f; };    /* sizeof = 4 */
```

All members share bytes. Writing `u.i = 0x01020304;` and reading `u.c[0]` gives the least significant byte, 4 on a little-endian machine and 1 on a big-endian one. Reading a member other than the one last written reinterprets the bytes (allowed for unions, but the meaning is machine dependent). The size is the largest member rounded up to the largest alignment, so `union { char c[5]; int i; }` is 8, not 5.

A **tagged union** stores a separate field telling which member is active, the usual way to build variant records."""),
                dict(h="Combining structures and unions", md="""A structure may contain a union, and the structure size includes the union's padded size. A structure with an array member counts the whole array: `struct { char name[10]; int n; }` is 10 + 2 padding + 4 = 16.

**Bit fields** such as `unsigned a : 3, b : 5;` pack small values into a storage unit; their layout is implementation defined, so questions state the rules. The total width of the fields in one unit cannot exceed the unit's size.""")],
         examples=[Ex("Struct size", "With 4-byte int, what is the size of `struct { char a; int b; char c; }`?", ["a at offset 0, pad 3, b at 4, c at 8.", "End at 9, rounded up to a multiple of 4 gives 12."], "**12**", verify=lambda: out('struct S { char a; int b; char c; }; printf("%d", (int)sizeof(struct S));')),
                   Ex("Reordered members", "What is the size of `struct { int b; char a; char c; }`?", ["b at 0, a at 4, c at 5.", "Total 6 rounded up to a multiple of 4 gives 8."], "**8**", verify=lambda: out('struct S { int b; char a; char c; }; printf("%d", (int)sizeof(struct S));')),
                   Ex("Union size", "What is the size of `union { char s[7]; int i; double d; }` with 8-byte double?", ["The largest member is the double with 8 bytes.", "The array of 7 chars fits, and alignment is 8."], "**8**", verify=lambda: out('union U { char s[7]; int i; double d; }; printf("%d", (int)sizeof(union U));')),
                   Ex("Reading another member", "On a little-endian machine, what does this print?\n```c\nunion U { int i; unsigned char c[4]; } u;\nu.i = 0x01020304;\nprintf(\"%d %d\", u.c[0], u.c[3]);\n```", ["Little-endian stores the lowest byte 0x04 first.", "c[0] = 4 and c[3] = 1."], "**4 1**", verify=lambda: out('union U { int i; unsigned char c[4]; } u; u.i = 0x01020304; printf("%d %d", u.c[0], u.c[3]);'))],
         traps=[("Adding member sizes", "sizeof(struct) is usually larger than the sum because of padding."),
                ("Forgetting tail padding", "The total is rounded up to the largest member alignment."),
                ("Assuming union members are independent", "Writing one overwrites the others."),
                ("Machine dependence", "Reading bytes of an int depends on endianness; questions state it.")],
         quick=[("A union with members char, int and double has size", ["1", "4", "8", "13"], 2, "The largest member, the double."),
                ("Padding is inserted to", ["save memory", "meet alignment requirements", "hide members", "speed up compilation"], 1, "Members must start at aligned addresses."),
                ("struct { int a; char b; } has size", ["5", "6", "8", "4"], 2, "4 + 1 + 3 padding."),
                ("Which ordering of char, int, char minimises struct size?", ["char, int, char", "int, char, char", "char, char, int", "both b and c"], 3, "Grouping the chars together gives size 8.")],
         summary=["Each member starts at a multiple of its alignment; the total is rounded to the largest alignment.", "Reordering members can change sizeof.", "A union's size is its largest member, rounded for alignment.", "Only the last written union member is meaningful; reading others reinterprets bytes.", "Byte order within an int is little-endian on common PCs."],
         subs=["Structs & memory", "Padding and unions"], weight=5)

# =============================================================================================== 5.5
A.chapter("Advanced Data Types", "5.5 Advanced Data Types")

A.lesson("pds-mem-adv-types", "enum, typedef, bit fields and flexible array members",
         key="enum gives names to integer constants starting at 0 unless set, typedef creates a new name for an existing type, bit fields pack small integers into part of a word, and a flexible array member lets a structure end with a variable-sized array allocated with malloc.",
         analogy=("🏷️", "Labels and nicknames", "An enum is a numbered list of labels, typedef is a nickname for a long type name, and a flexible array member is a record with an expandable tail added when you order the card."),
         defs=[("Enumeration", "A type whose values are a set of named integer constants, numbered from 0 unless a value is given."),
               ("typedef", "A declaration that makes a new name for an existing type without creating a new type."),
               ("Bit field", "A structure member that occupies a stated number of bits within a storage unit."),
               ("Flexible array member", "An array with no length written as the last member of a structure, whose storage is added when the structure is allocated.")],
         parts=[dict(h="enum and typedef", md="""```c
enum colour { RED, GREEN = 5, BLUE };     /* 0, 5, 6 */
typedef unsigned long ulong;
typedef struct node { int d; struct node *next; } Node;
```

Enumerators are `int` constants: each is one more than the previous, and several names may share a value. An enum variable may hold any int in practice, so `enum colour c = 99;` compiles. `typedef` adds a synonym; `typedef int *IP; IP a, b;` makes **both** pointers, unlike `int *a, b;`. With `typedef` the name is the new type, not a variable."""),
                dict(h="Bit fields", md="""```c
struct flags { unsigned a : 3; unsigned b : 5; unsigned c : 1; };
```

`a` holds 0 to 7. Assigning 9 to a 3-bit unsigned field stores 9 mod 8 = 1. The fields above use 9 bits and normally occupy one 4-byte unit. Bit fields have no address (`&s.a` is an error), the allocation order and straddling of units are implementation defined, and a zero-width field forces the next field into a new unit. A `signed` field of width w holds -2^(w-1) to 2^(w-1) - 1."""),
                dict(h="Flexible array members and sizeof", md="""```c
struct buf { int n; char data[]; };
struct buf *b = malloc(sizeof(struct buf) + 20);
b->n = 20;
```

`sizeof(struct buf)` is 4 here (the flexible member adds nothing, apart from any padding) and the 20 extra bytes give `data` its length. The flexible member must be last and the structure cannot be an array element or be nested in another structure. This avoids a separate allocation and pointer for the tail.""")],
         examples=[Ex("Enum values", "What is printed?\n```c\nenum e { A, B = 10, C, D = 3, E };\nprintf(\"%d %d %d\", C, D, E);\n```", ["C follows B = 10, so C = 11.", "D = 3 and E = 4."], "**11 3 4**", verify=lambda: out('enum e { A, B = 10, C, D = 3, E }; printf("%d %d %d", C, D, E);')),
                   Ex("Typedef and pointers", "After `typedef int *IP; IP a, b;`, what is `sizeof(b)` on a machine with 8-byte pointers?", ["The typedef makes IP a pointer type for both names.", "b is a pointer: 8 bytes."], "**8**", verify=lambda: out('typedef int *IP; IP a, b; printf("%d", (int)sizeof(b));')),
                   Ex("Bit field overflow", "What is printed?\n```c\nstruct F { unsigned x : 3; } f;\nf.x = 13;\nprintf(\"%d\", f.x);\n```", ["13 = 1101 in binary; a 3-bit field keeps the low 3 bits 101.", "101 = 5."], "**5**", verify=lambda: out('struct F { unsigned x : 3; } f; f.x = 13; printf("%d", f.x);')),
                   Ex("Flexible member allocation", "How many bytes must be requested to hold a `struct buf` (int n; char data[];) with a data array of 25 chars, assuming sizeof(struct buf) is 4?", ["The structure part is 4 bytes.", "Add 25 bytes: 29."], "**29**", verify=lambda: out('struct buf { int n; char data[]; }; printf("%d", (int)sizeof(struct buf) + 25);') and 29)],
         traps=[("Enum is not a separate type in C", "Any int can be stored; the compiler rarely checks."),
                ("typedef int *IP versus #define", "typedef declares both a and b in IP a, b; as pointers; a macro does not."),
                ("Address of a bit field", "You cannot take it; the field may not start on a byte boundary."),
                ("sizeof with flexible members", "sizeof excludes the flexible array; add the extra bytes yourself.")],
         quick=[("In enum { X, Y = 4, Z }, Z equals", ["2", "4", "5", "6"], 2, "Each enumerator is one more than the previous."),
                ("A 4-bit unsigned bit field holds", ["0 to 4", "0 to 15", "-8 to 7", "0 to 16"], 1, "2^4 values from 0."),
                ("A flexible array member must be", ["the first member", "the last member", "of type int", "a pointer"], 1, "It extends the structure at its end."),
                ("typedef", ["creates a new type", "creates a synonym for an existing type", "allocates memory", "is a macro"], 1, "It is just a new name.")],
         summary=["enum constants count up from 0 or the last explicit value.", "typedef makes a synonym; typedef int *IP; IP a, b; makes both pointers.", "A w-bit unsigned bit field keeps value mod 2^w and has no address.", "A flexible array member is last; allocate sizeof(struct) plus the tail.", "Layout of bit fields is implementation defined."],
         subs=["Advanced types"], weight=3)
