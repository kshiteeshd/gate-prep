"""C Programming and Data Structures · Module 2: Functions, Recursion and Storage Classes (chapters 6-10)."""
from content import clib
from learn import Ex
from learn.author import Author

A = Author("PDS")
A.section("2. Functions, Recursion and Storage Classes")


def out(body, pre=""):
    return clib.run(body, pre).strip()


# =============================================================================================== 2.1
A.chapter("Functions", "2.1 Functions")

A.lesson("pds-fn-basics", "Declaring, defining and calling functions",
         key="A function has a return type, a name, parameters and a body. C passes every argument by value: the callee works on a copy, so changing a parameter never changes the caller's variable. A prototype lets the compiler check calls made before the definition.",
         analogy=("📠", "A photocopier", "You hand the function a photocopy of each argument. It can scribble on its copy as it likes; your original is untouched unless you hand over an address that leads back to it."),
         defs=[("Prototype", "A declaration giving a function's return type, name and parameter types, so calls can be type-checked before the definition appears."),
               ("Parameter", "A variable named in a function definition that receives a value when the function is called."),
               ("Argument", "The expression supplied at the call, whose value is copied into the matching parameter."),
               ("Call by value", "Passing a copy of each argument value to the function, so the caller's variables are unaffected.")],
         parts=[dict(h="Definition, declaration and call", md="""```c
int max(int a, int b);            /* prototype (declaration) */
int main(void) { return max(3, 9); }
int max(int a, int b) {           /* definition */
    return a > b ? a : b;
}
```

`return e;` converts e to the return type and ends the function. A `void` function returns nothing. If a non-void function reaches its closing brace and the caller uses the value, the behaviour is undefined. A function with an empty parameter list `f()` in old C accepts any arguments; `f(void)` accepts none."""),
                dict(h="Call by value", md="""Each parameter is a **new local variable** initialised from the argument. So this swap does nothing to the caller:

```c
void swap(int a, int b) { int t = a; a = b; b = t; }
```

To let a function change the caller's variable, pass its **address** and use a pointer parameter. Even then the pointer itself is copied; only the object it points to is shared. Arrays decay to a pointer, so a function that receives an array changes the original elements (see Arrays and Functions).

C does not support default arguments or overloading; two functions cannot share a name."""),
                dict(h="Argument evaluation and the stack", md="""The order in which arguments are evaluated is **unspecified**, so `f(i++, i++)` is unreliable. Each call pushes an **activation record** (parameters, locals, return address) on the stack and pops it on return. Values returned by the callee are copied back, so returning the address of a local variable returns a dangling pointer.

A function's name used without parentheses is a pointer to it, which is how callbacks work (covered with Advanced Pointers).""")],
         examples=[Ex("Call by value", "What is printed?\n```c\nvoid inc(int x) { x = x + 1; }\nint main(void) { int n = 5; inc(n); printf(\"%d\", n); }\n```", ["x is a copy of n.", "Incrementing the copy leaves n at 5."], "**5**", verify=lambda: out('int n = 5; inc(n); printf("%d", n);', 'void inc(int x) { x = x + 1; }')),
                   Ex("Changing through an address", "What is printed?\n```c\nvoid bump(int *p) { *p = *p + 1; }\nint main(void) { int n = 5; bump(&n); printf(\"%d\", n); }\n```", ["The address of n is copied into p.", "*p is n itself, so n becomes 6."], "**6**", verify=lambda: out('int n = 5; bump(&n); printf("%d", n);', 'void bump(int *p) { *p = *p + 1; }')),
                   Ex("Return value conversion", "What is printed?\n```c\nint half(double x) { return x / 2; }\nint main(void) { printf(\"%d\", half(7.0)); }\n```", ["7.0 / 2 = 3.5 as a double.", "Returning it as int truncates to 3."], "**3**", verify=lambda: out('printf("%d", half(7.0));', 'int half(double x) { return x / 2; }')),
                   Ex("Nested calls", "What is printed?\n```c\nint f(int x) { return x * 2; }\nint g(int x) { return f(x) + f(x + 1); }\nint main(void) { printf(\"%d\", g(3)); }\n```", ["f(3) = 6 and f(4) = 8.", "g(3) = 6 + 8 = 14."], "**14**", verify=lambda: out('printf("%d", g(3));', 'int f(int x) { return x * 2; }\nint g(int x) { return f(x) + f(x + 1); }'))],
         traps=[("Expecting swap to work", "A swap of two int parameters changes only the copies. Pass pointers."),
                ("Returning a local's address", "The activation record is gone after return, so the pointer dangles."),
                ("f() versus f(void)", "In C an empty list means unspecified arguments; (void) means none."),
                ("Argument order", "The order of evaluating arguments is unspecified; never rely on it.")],
         quick=[("C passes function arguments", ["by reference", "by value", "by name", "by result"], 1, "Parameters are copies of the argument values."),
                ("A function can change the caller's int variable if it receives", ["a copy of the int", "the address of the int", "the int's type", "a const int"], 1, "A pointer gives access to the original."),
                ("Which can appear in a function prototype?", ["only the name", "return type, name and parameter types", "only the body", "only the return type"], 1, "A prototype declares the full type."),
                ("Which causes a link error?", ["a call to a defined function", "a call to a declared function with no definition", "a call before the prototype", "a recursive call"], 1, "No body exists to link to.")],
         summary=["Every argument is copied into the parameter, so C is strictly call by value.", "To modify a caller's variable, pass its address and dereference.", "A prototype declares the type so calls can be checked before the definition.", "Argument evaluation order is unspecified.", "Never return the address of a local variable."],
         subs=["Functions and call by value"], weight=4)

# =============================================================================================== 2.2
A.chapter("Scope and Storage Classes", "2.2 Scope and Storage Classes")

A.lesson("pds-fn-storage", "Scope, lifetime, linkage and storage classes",
         key="Scope says where a name is visible; lifetime says how long its object exists; linkage says whether other files can see it. auto locals live only during the block, static objects live for the whole run and keep their value between calls, extern names a global defined elsewhere.",
         analogy=("🏨", "Hotel rooms and the lobby", "A local variable is a room key valid for one stay and reset for each guest; a static local is a locker in the room that keeps its contents between guests; a global is the lobby, visible to everyone."),
         defs=[("Scope", "The region of the program text in which a declared name can be used."),
               ("Lifetime", "The part of execution during which an object exists and holds its value."),
               ("Static storage duration", "Existence for the entire program run, with the object initialised once, to zero if no initialiser is given."),
               ("Linkage", "Whether a name declared in different scopes or files refers to the same object: external, internal (static) or none.")],
         parts=[dict(h="Scope rules", md="""A name declared in a block is visible from its declaration to the closing brace. An inner declaration **hides** an outer one with the same name (shadowing). A name declared outside all functions has file scope. A function parameter has the scope of the function body. C uses **static (lexical) scoping**: a name is resolved by where the code is written, not by who called it.

```c
int x = 10;                   /* global */
void f(void) { int x = 5; { int x = 1; } printf("%d", x); }   /* prints 5 */
```"""),
                dict(h="The four storage classes", md="""| Class | Where | Lifetime | Default value |
|---|---|---|---|
| `auto` (default for locals) | stack | the block | **garbage** |
| `register` | register if possible | the block | garbage; address cannot be taken |
| `static` local | data segment | whole program | 0 |
| `static` global | data segment | whole program | 0; hidden from other files |
| `extern` | declares a global defined elsewhere | whole program | (defined elsewhere) |

A **static local** is initialised once, at program start, with a constant; the statement `static int c = 0;` does not reset on each call. Globals have static duration and default to 0 as well; a global is visible to other files unless it is `static` or `extern` is missing from the using file."""),
                dict(h="Reading output questions", md="""To trace a function with a static variable, keep a separate cell for the static and update it across calls; the automatic variable restarts every call. A function called three times with `static int c = 0; c++;` returns 1, 2, 3, while the same code with `int c = 0;` returns 1 each time.

Variables in recursion: each call has its own automatic variables, but all calls share the one static variable, which makes static counters a favourite exam device.""")],
         examples=[Ex("Static counter", "What does this print?\n```c\nint next(void) { static int c = 0; c++; return c; }\nint main(void) { next(); next(); printf(\"%d\", next()); }\n```", ["The static c is initialised once and survives between calls.", "Calls return 1, 2, 3; the last is printed."], "**3**", verify=lambda: out('next(); next(); printf("%d", next());', 'int next(void) { static int c = 0; c++; return c; }')),
                   Ex("Automatic restarts", "What does this print?\n```c\nint next(void) { int c = 0; c++; return c; }\nint main(void) { next(); next(); printf(\"%d\", next()); }\n```", ["c is a new automatic variable on every call.", "Every call returns 1."], "**1**", verify=lambda: out('next(); next(); printf("%d", next());', 'int next(void) { int c = 0; c++; return c; }')),
                   Ex("Shadowing", "What is printed?\n```c\nint x = 10;\nint main(void) {\n    int x = 20;\n    { int x = 30; x++; }\n    x++;\n    printf(\"%d\", x);\n}\n```", ["The inner block changes its own x, not the outer one.", "Outer local x: 20 + 1 = 21; the global 10 is hidden."], "**21**", verify=lambda: out('int x = 20; { int x = 30; x++; } x++; printf("%d", x);')),
                   Ex("Default values", "What does this print?\n```c\nint g;\nint main(void) { static int s; int a = 3; printf(\"%d %d\", g + s, a); }\n```", ["Globals and statics are zero when not initialised.", "g + s = 0, a = 3."], "**0 3**", verify=lambda: out('static int s; int a = 3; printf("%d %d", g + s, a);', 'int g;'))],
         traps=[("Static is not reset", "static int c = 0; runs once. Calling the function again continues from the stored value."),
                ("Uninitialised locals", "An auto variable without an initialiser holds garbage, not 0."),
                ("Dynamic scoping", "C does not use the caller's variables; a name is resolved by the program text."),
                ("register and &", "You cannot take the address of a register variable.")],
         quick=[("An uninitialised static local variable has the value", ["garbage", "0", "1", "undefined"], 1, "Static storage is zero initialised."),
                ("A static local variable is initialised", ["every call", "once", "never", "on return"], 1, "Its initialiser runs once."),
                ("Which keyword makes a global invisible to other files?", ["extern", "auto", "static", "register"], 2, "static gives internal linkage."),
                ("C uses", ["dynamic scoping", "static (lexical) scoping", "both", "no scoping"], 1, "Names resolve by position in the source.")],
         summary=["Scope is where a name is visible; lifetime is how long the object lives.", "auto locals live on the stack and are uninitialised; static and global objects live for the whole run and start at 0.", "A static local keeps its value between calls and is initialised once.", "An inner declaration hides an outer name; C scoping is lexical.", "extern declares a global defined elsewhere; static on a global limits it to the file."],
         subs=["Scope and storage"], weight=5)

# =============================================================================================== 2.3
A.chapter("Recursion Fundamentals", "2.3 Recursion Fundamentals")

A.lesson("pds-rec-basics", "Base case, recursive case and the call stack",
         key="A recursive function solves a problem by calling itself on a smaller instance. It needs a base case that stops the calls and a recursive case that moves toward it. Each call has its own frame on the stack, and results are combined as the calls return.",
         analogy=("🪆", "Nesting dolls", "To open the whole set you open the outer doll, which contains a smaller set. You stop at the smallest doll, the base case, and then close everything again in reverse order."),
         defs=[("Base case", "An input for which a recursive function returns directly without calling itself."),
               ("Recursive case", "The branch of a recursive function that calls itself on a smaller or simpler input."),
               ("Activation record", "The stack frame holding one call's parameters, local variables and return address."),
               ("Recursion depth", "The largest number of calls waiting on the stack at the same time.")],
         parts=[dict(h="The shape of a recursive function", md="""```c
int fact(int n) {
    if (n <= 1) return 1;          /* base case */
    return n * fact(n - 1);        /* recursive case */
}
```

Every correct recursion has: (1) at least one base case, (2) a recursive case whose argument gets strictly closer to a base case, and (3) a way to combine the sub-result. Missing the base case or not moving toward it produces **infinite recursion**, which ends in stack overflow.

The recurrence for the running time follows the code: `fact(n)` makes one call on n - 1 and does O(1) work, so T(n) = T(n - 1) + 1 and T(n) = O(n)."""),
                dict(h="Tracing with the stack", md="""Calls go down, returns come back up. For `fact(3)`:

| Step | Event | Stack (top right) |
|---|---|---|
| 1 | call fact(3) | 3 |
| 2 | call fact(2) | 3, 2 |
| 3 | call fact(1) | 3, 2, 1 |
| 4 | fact(1) returns 1 | 3, 2 |
| 5 | fact(2) returns 2 x 1 = 2 | 3 |
| 6 | fact(3) returns 3 x 2 = 6 | empty |

The maximum stack depth is 3 frames, i.e. n frames for `fact(n)`. Stack space is therefore O(n) even though the work per call is constant."""),
                dict(h="Code before and after the call", md="""A statement placed **before** the recursive call runs on the way down, in call order; a statement placed **after** it runs on the way back, in reverse order.

```c
void show(int n) {
    if (n == 0) return;
    printf("%d ", n);      /* before: 3 2 1 */
    show(n - 1);
    printf("%d ", n);      /* after: 1 2 3 */
}
```

`show(3)` prints `3 2 1 1 2 3`. Most output-tracing questions hinge on which side of the call a `printf` sits.""")],
         examples=[Ex("Factorial value", "What does `fact(5)` return if `fact(n)` is `n <= 1 ? 1 : n * fact(n - 1)`?", ["5 x 4 x 3 x 2 x 1.", "The product is 120."], "**120**", verify=lambda: out('printf("%d", fact(5));', 'int fact(int n) { return n <= 1 ? 1 : n * fact(n - 1); }')),
                   Ex("Print order", "What is printed by `show(3)` as defined above (prints n before and after the recursive call)?", ["Before the call: 3, 2, 1 as the calls go down.", "After the calls return: 1, 2, 3."], "**3 2 1 1 2 3**", verify=lambda: out('show(3);', 'void show(int n) { if (n == 0) return; printf("%d ", n); show(n - 1); printf("%d ", n); }')),
                   Ex("Sum of digits", "What does `f(1234)` return?\n```c\nint f(int n) { return n == 0 ? 0 : n % 10 + f(n / 10); }\n```", ["f(1234) = 4 + f(123) = 4 + 3 + f(12) = ...", "4 + 3 + 2 + 1 = 10."], "**10**", verify=lambda: out('printf("%d", f(1234));', 'int f(int n) { return n == 0 ? 0 : n % 10 + f(n / 10); }')),
                   Ex("Stack depth", "How many frames are on the stack at the deepest point of `fact(6)`, counting the call from main as one?", ["Calls fact(6), fact(5), ..., fact(1) are pending together.", "That is 6 frames, plus main if it is counted."], "**6 frames of fact (7 with main)**", verify=lambda: 6)],
         traps=[("Missing base case", "Without a base case, or with one never reached, recursion overflows the stack."),
                ("Order of prints", "A printf before the recursive call prints in call order; after it, in reverse order."),
                ("Counting frames", "Depth for fact(n) is n frames, not n - 1; count the first call too."),
                ("Stack space ignored", "Even a one-call-per-level recursion uses O(n) stack.")],
         quick=[("A recursive function without a base case", ["returns 0", "recurses until stack overflow", "runs once", "does not compile"], 1, "There is nothing to stop the calls."),
                ("Recursion uses which memory structure for pending calls?", ["queue", "stack", "heap", "register file"], 1, "Frames are pushed and popped in LIFO order."),
                ("For fact(n), the recurrence for time is", ["T(n) = T(n/2) + 1", "T(n) = T(n-1) + 1", "T(n) = 2T(n-1)", "T(n) = T(n-1) + n"], 1, "One call on n - 1 plus constant work."),
                ("A printf placed after the recursive call prints in", ["call order", "reverse call order", "random order", "alphabetical order"], 1, "Returns unwind the stack.")],
         summary=["Every recursion needs a base case and a recursive case that approaches it.", "Calls push frames; returns pop them, so work after the call happens in reverse order.", "Stack depth is the number of pending calls, O(n) for linear recursion.", "Write the recurrence from the code: calls on smaller inputs plus the work done per call.", "Infinite recursion ends in stack overflow."],
         subs=["Concepts", "Basic recursion"], weight=5)

# =============================================================================================== 2.4
A.chapter("Advanced Recursion", "2.4 Advanced Recursion")

A.lesson("pds-rec-types", "Direct, indirect, tail, tree and mutual recursion",
         key="Recursion comes in several shapes. Direct recursion calls itself, indirect or mutual recursion goes through other functions, tail recursion makes the recursive call its last action, and tree recursion makes more than one call per invocation. Tree recursion can be exponential unless results are reused.",
         analogy=("🌳", "Following a family tree", "Asking each person to ask their two parents is tree recursion: the number of people asked doubles every generation. Asking only one chain of ancestors is linear recursion."),
         defs=[("Tail recursion", "A recursion in which the recursive call is the last operation of the function, with nothing left to do after it returns."),
               ("Indirect recursion", "Recursion in which a function reaches itself only through a chain of calls to other functions."),
               ("Tree recursion", "Recursion in which one invocation makes two or more recursive calls."),
               ("Memoisation", "Storing the result of each distinct call so that repeated calls with the same arguments are answered from the store.")],
         parts=[dict(h="Kinds of recursion", md="""| Kind | Shape | Example |
|---|---|---|
| Direct | `f` calls `f` | `fact(n)` |
| Indirect (mutual) | `f` calls `g`, `g` calls `f` | `isEven` / `isOdd` |
| Tail | the call is the last action | `gcd(a, b)` with `return gcd(b, a % b);` |
| Non-tail | work remains after the call | `n * fact(n - 1)` |
| Linear | one call per invocation | `fact` |
| Tree (binary) | two calls per invocation | naive `fib(n)` |
| Nested | an argument is itself a call | Ackermann: `A(m - 1, A(m, n - 1))` |

`return n * fact(n - 1);` is **not** tail recursive because the multiplication happens after the call. Rewriting with an accumulator makes it tail recursive: `fact2(n, acc)` calls `fact2(n - 1, acc * n)`."""),
                dict(h="Tail calls and stack space", md="""A tail-recursive function can reuse its frame, because nothing in the old frame is needed after the call. A compiler that does this **tail-call optimisation** runs the recursion in O(1) stack space, like a loop. Without the optimisation the stack still grows to depth n. In exam questions on space, state clearly which assumption you are making; the safe default is that the stack depth equals the number of pending calls.

Mutual recursion terminates in the same way: each step must move toward a base case, even though two functions are involved."""),
                dict(h="Tree recursion and repeated work", md="""Naive `fib(n) = fib(n - 1) + fib(n - 2)` makes two calls on nearly the same size, so T(n) = T(n - 1) + T(n - 2) + 1 and the number of calls grows like 1.618^n. The same value is recomputed many times; **memoisation** stores each fib(k) once and brings the time down to O(n), with O(n) extra space.

The **number of calls** can be counted exactly: C(n) = C(n - 1) + C(n - 2) + 1 with C(0) = C(1) = 1, which gives 1, 1, 3, 5, 9, 15, 25, ... , and C(n) = 2 fib(n + 1) - 1.""")],
         examples=[Ex("Counting fib calls", "How many calls (including the first) does naive `fib(5)` make, if `fib(0) = 0` and `fib(1) = 1` return directly?", ["C(0) = C(1) = 1 and C(n) = C(n-1) + C(n-2) + 1.", "C(2) = 3, C(3) = 5, C(4) = 9, C(5) = 15."], "**15**", verify=lambda: out('fib(5); printf("%d", calls);', 'int calls = 0;\nint fib(int n) { calls++; return n < 2 ? n : fib(n - 1) + fib(n - 2); }')),
                   Ex("Mutual recursion", "What does `isEven(6)` return, with `isEven(n)` = `n == 0 ? 1 : isOdd(n - 1)` and `isOdd(n)` = `n == 0 ? 0 : isEven(n - 1)`?", ["The calls alternate: even(6), odd(5), even(4), odd(3), even(2), odd(1), even(0).", "even(0) returns 1."], "**1**", verify=lambda: out('printf("%d", isEven(6));', 'int isOdd(int);\nint isEven(int n) { return n == 0 ? 1 : isOdd(n - 1); }\nint isOdd(int n) { return n == 0 ? 0 : isEven(n - 1); }')),
                   Ex("Tail recursion value", "What does `g(5, 1)` return?\n```c\nint g(int n, int acc) { return n <= 1 ? acc : g(n - 1, acc * n); }\n```", ["acc multiplies by 5, 4, 3, 2 in turn.", "1 x 5 x 4 x 3 x 2 = 120."], "**120**", verify=lambda: out('printf("%d", g(5, 1));', 'int g(int n, int acc) { return n <= 1 ? acc : g(n - 1, acc * n); }')),
                   Ex("Ackermann small case", "What does `A(2, 2)` return?\n```c\nint A(int m, int n) { return m == 0 ? n + 1 : n == 0 ? A(m - 1, 1) : A(m - 1, A(m, n - 1)); }\n```", ["A(1, n) = n + 2 and A(2, n) = 2n + 3.", "A(2, 2) = 7."], "**7**", verify=lambda: out('printf("%d", A(2, 2));', 'int A(int m, int n) { return m == 0 ? n + 1 : n == 0 ? A(m - 1, 1) : A(m - 1, A(m, n - 1)); }'))],
         traps=[("n * f(n-1) is not tail recursive", "The multiplication still has to run after the call returns."),
                ("Assuming tail calls are free", "O(1) space needs a compiler that performs tail-call optimisation; otherwise depth stays n."),
                ("Tree recursion cost", "Two calls on n - 1 and n - 2 is exponential, not quadratic."),
                ("Counting calls versus counting additions", "fib(5) makes 15 calls but only 7 additions; read what the question counts.")],
         quick=[("Which is tail recursive?", ["return n * f(n-1);", "return f(n-1) + 1;", "return f(n-1, acc*n);", "return 2 * f(n/2);"], 2, "Only the accumulator version has the call as its last action."),
                ("Naive Fibonacci recursion takes time", ["O(n)", "O(n log n)", "O(n^2)", "exponential"], 3, "T(n) = T(n-1) + T(n-2) + 1."),
                ("f calls g and g calls f is", ["direct recursion", "indirect recursion", "tail recursion only", "iteration"], 1, "Recursion through another function."),
                ("Memoising fib(n) reduces time to", ["O(1)", "O(log n)", "O(n)", "O(2^n)"], 2, "Each fib(k) is computed once.")],
         summary=["Direct recursion calls itself; indirect recursion goes through other functions.", "A call is tail recursive only if nothing remains to do after it returns.", "Tail-call optimisation gives O(1) stack, but only when the compiler applies it.", "Two recursive calls per invocation give tree recursion, often exponential.", "Memoisation turns the exponential Fibonacci recursion into O(n)."],
         subs=["Recursive functions", "Counting calls"], weight=5)

# =============================================================================================== 2.5
A.chapter("Function and Recursion Analysis", "2.5 Function and Recursion Analysis")

A.lesson("pds-rec-analysis", "Predicting output and counting calls",
         key="Output questions on functions and recursion are solved by hand-tracing with a clear method: write each call with its arguments, track static and global variables in one shared place, and keep automatic variables per call. For counting questions, form a recurrence for the number of calls and solve it.",
         analogy=("📒", "Keeping a ledger", "Every call is a ledger line with its own private columns for locals. Shared columns for statics and globals are updated by every line, so you must read the ledger in the exact order lines were written."),
         defs=[("Trace table", "A table with one row per call or step recording the arguments, local variables and output in the order they occur."),
               ("Call tree", "A diagram with one node per call, children being the calls it makes, used to count calls and see evaluation order."),
               ("Shared state", "Variables, such as globals and static locals, that every call reads and writes, in contrast with per-call automatic variables."),
               ("Call count recurrence", "An equation for the number of calls made by f(n) in terms of the counts for the smaller inputs it calls.")],
         parts=[dict(h="A reliable tracing method", md="""1. Write the call as `f(args)` and decide if it is a base case.
2. For a recursive case, execute statements **in order**. At the recursive call, descend; resume at the next statement when it returns.
3. Keep a separate list for output so that prints appear in time order.
4. Keep one cell for each global and static variable; give each automatic variable a new cell per call.

Draw the **call tree** for tree recursion. The order of visits is a depth-first, left-to-right walk, so the output of a print before the calls is a pre-order walk and after the calls a post-order walk."""),
                dict(h="Shared variables and counters", md="""```c
int count = 0;
int f(int n) { count++; if (n <= 1) return 1; return f(n - 1) + f(n - 2); }
```

Here `count` is shared: after `f(4)` it equals the total calls, 9. If `count` were an automatic variable, each call would see its own copy and the answer printed in `main` would not change.

A static variable in a recursive function is the same cell for every call, which is a common trick for printing a total after unwinding."""),
                dict(h="Counting calls with recurrences", md="""Write `C(n)` for the number of calls made by `f(n)`, including itself. Then add 1 plus the counts of the calls it makes:

| Code shape | Recurrence | Value |
|---|---|---|
| one call on n - 1 | C(n) = C(n - 1) + 1 | n |
| one call on n / 2 | C(n) = C(n / 2) + 1 | about log2 n + 1 |
| two calls on n - 1 | C(n) = 2 C(n - 1) + 1 | 2^n - 1 |
| calls on n - 1 and n - 2 | C(n) = C(n - 1) + C(n - 2) + 1 | 2 fib(n + 1) - 1 |

To find the return value use a different recurrence, the one that describes what is returned, not what is counted.""")],
         examples=[Ex("Static counter in recursion", "What does this print?\n```c\nint f(int n) {\n    static int c = 0;\n    c++;\n    if (n > 0) f(n - 1);\n    return c;\n}\nint main(void) { printf(\"%d\", f(4)); }\n```", ["The static c is shared by all five calls f(4)...f(0).", "It reaches 5 before any call returns, so every call returns 5."], "**5**", verify=lambda: out('printf("%d", f(4));', 'int f(int n) { static int c = 0; c++; if (n > 0) f(n - 1); return c; }')),
                   Ex("Pre-order and post-order prints", "What does `p(3)` print?\n```c\nvoid p(int n) {\n    if (n == 0) return;\n    printf(\"%d\", n);\n    p(n - 1);\n    p(n - 2);\n    printf(\"%d\", n);\n}\n```", ["p(3) prints 3, then p(2) prints 2, then p(1) prints 1, calls p(0) and p(-1) (both return), prints 1.", "Back in p(2): p(0) returns and 2 is printed; back in p(3): p(1) prints 1 1; finally 3. Output 3 2 1 1 2 1 1 3."], "**32112113**", verify=lambda: out('p(3);', 'void p(int n) { if (n <= 0) return; printf("%d", n); p(n - 1); p(n - 2); printf("%d", n); }')),
                   Ex("Number of calls", "How many calls does `h(8)` make, counting itself, if `h(n)` calls `h(n/2)` twice for n > 1 and returns for n <= 1?", ["C(1) = 1 and C(n) = 2 C(n/2) + 1.", "C(2) = 3, C(4) = 7, C(8) = 15."], "**15**", verify=lambda: out('printf("%d", h(8));', 'int h(int n) { static int c = 0; c++; if (n > 1) { h(n / 2); h(n / 2); } return c; }')),
                   Ex("Global counter", "What does this print?\n```c\nint calls = 0;\nint f(int n) { calls++; return n <= 1 ? 1 : f(n - 1) + f(n - 2); }\nint main(void) { f(5); printf(\"%d\", calls); }\n```", ["C(n) = C(n-1) + C(n-2) + 1 with C(0) = C(1) = 1.", "C(5) = 15."], "**15**", verify=lambda: out('f(5); printf("%d", calls);', 'int calls = 0;\nint f(int n) { calls++; return n <= 1 ? 1 : f(n - 1) + f(n - 2); }'))],
         traps=[("Treating a static as a local", "A static in a recursive function is shared by every call, so its value is the global total, not per level."),
                ("Reading output in the wrong order", "Prints before a call are pre-order, after it post-order; draw the call tree."),
                ("Counting the first call twice or not at all", "Decide once whether the count includes the initial call and apply it consistently."),
                ("Mixing return value and call count", "They satisfy different recurrences even for the same function.")],
         quick=[("A static variable inside a recursive function is", ["created per call", "shared by all calls", "reset on return", "stored on the stack"], 1, "It has one cell for the whole run."),
                ("Calls made by f(n) = f(n-1) + f(n-1) with f(0) returning, counting itself, is", ["2n", "n^2", "2^(n+1) - 1", "n!"], 2, "C(n) = 2C(n-1) + 1 with C(0) = 1."),
                ("A print placed before two recursive calls gives", ["post-order", "pre-order", "level order", "random order"], 1, "The node is visited before its children."),
                ("The best structure to count calls is a", ["call tree", "linked list", "hash table", "truth table"], 0, "Nodes are calls; edges are calls made.")],
         summary=["Trace with a table: one row per call, shared cells for globals and statics.", "Draw the call tree for tree recursion; pre-order output is before the calls, post-order after.", "A static or global counter is shared by every call.", "Write the call-count recurrence from the code and solve it.", "Return values and call counts follow different recurrences."],
         subs=["Recursion traces", "Counting calls"], weight=5)
