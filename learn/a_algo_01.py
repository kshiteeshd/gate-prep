"""Algorithms · Module 1: Algorithm Analysis and Complexity (chapters 1-5)."""
import math

from learn import Ex
from learn.author import Author

A = Author("ALGO")
A.section("1. Algorithm Analysis and Complexity")

# =============================================================================================== 1.1
A.chapter("Algorithm Fundamentals", "1.1 Algorithm Fundamentals")

A.lesson("algo-fundamentals", "What an algorithm is, how it is judged and how it is designed",
         key="An algorithm is a finite, unambiguous procedure that turns input into output. It is judged on correctness first, then on the resources it uses: time and memory, counted against the input size n. The main design strategies are brute force, divide and conquer, greedy choice, dynamic programming and backtracking.",
         analogy=("🍳", "A recipe", "A recipe lists exact steps and ends. Two recipes can make the same dish, yet one takes ten minutes and the other two hours. Analysis compares recipes by how their effort grows when you cook for ten people, then a thousand."),
         defs=[("Algorithm", "A finite sequence of well-defined steps that solves a problem and halts for every valid input."),
               ("Input size", "The quantity n that measures how large an instance is, such as the number of items or the number of bits."),
               ("Correctness", "An algorithm is correct when it halts and produces the required output for every valid input."),
               ("Loop invariant", "A property that holds before every iteration of a loop and, at exit, yields the result.")],
         parts=[dict(h="Properties and measures", md="""A proper algorithm has **input**, **output**, **definiteness** (each step is precise), **finiteness** (it stops) and **effectiveness** (each step is doable).

Two kinds of cost are measured as functions of n:

- **Time**: the number of basic steps, such as comparisons or assignments.
- **Space**: the extra memory used beyond the input.

Cost is stated for the **worst case** (the longest running time over all inputs of size n), the **best case**, or the **average case** over a stated input distribution. GATE questions usually ask for the worst case unless they say otherwise."""),
               dict(h="Design strategies", md="""| Strategy | Idea | Typical example |
|---|---|---|
| brute force | try every candidate | linear search |
| divide and conquer | split, solve parts, combine | merge sort |
| greedy | take the best local choice and never revisit | Huffman coding |
| dynamic programming | store answers of overlapping subproblems | longest common subsequence |
| backtracking | extend a partial answer, undo on failure | n-queens |

A strategy is a **method**, not a guarantee: greedy choices are right only for problems with the greedy-choice property, and dynamic programming needs overlapping subproblems with optimal substructure."""),
               dict(h="Proving correctness", md="""For loops use a **loop invariant**: show it is true before the first iteration (initialisation), stays true after one iteration (maintenance), and together with the exit condition gives the answer (termination). For recursion use induction on the input size: the base case is right, and if the recursive calls are right then the combined result is right.""")],
         examples=[Ex("Counting basic steps", "How many comparisons does linear search make in the worst case on an array of 40 items?", ["The worst case is a missing key or a key in the last place.", "Every one of the 40 items is compared once: 40."], "**40**", verify=lambda: 40),
                   Ex("Space used", "An algorithm copies an input of n = 1000 integers into a second array and then sorts the copy in place. How many extra integers does it use?", ["The copy holds n items.", "In-place sorting adds only O(1) more, so the extra memory is the copy: 1000 integers."], "**1000**", verify=lambda: 1000),
                   Ex("Invariant at exit", "A loop sums a[0..i-1] into s with i going from 0 to n. For n = 6 and every a[i] = 5, what is s at exit?", ["The invariant is: s equals the sum of the first i items.", "At exit i = 6, so s = 6 x 5 = 30."], "**30**", verify=lambda: 6 * 5)],
         traps=[("Confusing the strategy with the guarantee", "Using a greedy rule does not make an algorithm correct; the problem must allow it."),
                ("Measuring in seconds", "Analysis counts steps against n so that machines and languages do not matter."),
                ("Forgetting the case", "An answer such as O(1) may be a best case; read whether the question asks for the worst, best or average case.")],
         quick=[("Which is NOT required of an algorithm?", ["finiteness", "definiteness", "a fast running time", "an output"], 2, "Speed is a quality, not part of the definition."),
                ("A loop invariant must hold", ["only at exit", "before every iteration", "only before the loop", "only inside recursion"], 1, "It is true before each iteration and at exit."),
                ("Merge sort is an example of", ["greedy", "divide and conquer", "backtracking", "brute force"], 1, "It splits, sorts halves and merges."),
                ("The usual cost measured in GATE problems is the", ["best case", "worst case", "median case", "lucky case"], 1, "Unless the question names another case.")],
         summary=["An algorithm is finite, precise and correct for every valid input.", "Cost is measured as steps and memory against input size n.", "State the case: worst, best or average.", "Main strategies: brute force, divide and conquer, greedy, dynamic programming, backtracking.", "Prove loops with invariants and recursion with induction."],
         subs=["Concepts"], weight=2)

# =============================================================================================== 1.2
A.chapter("Asymptotic Notations", "1.2 Asymptotic Notations")

A.lesson("algo-asymptotic", "Big-O, Omega, Theta and the small-o and small-omega relatives",
         key="Asymptotic notation compares growth rates for large n and ignores constants and lower-order terms. Big-O is an upper bound, Omega a lower bound, Theta both at once. To compare two functions, look at the limit of f(n)/g(n) as n grows.",
         analogy=("🚗", "Long-distance races", "Over a short sprint a scooter may beat a bus. Over a thousand kilometres only the speed counts, not the head start. Asymptotics asks who wins when n is huge."),
         defs=[("Big-O", "f(n) is O(g(n)) if there are constants c > 0 and n0 such that f(n) is at most c times g(n) for all n at least n0."),
               ("Big-Omega", "f(n) is Omega(g(n)) if f(n) is at least c times g(n) for some c > 0 and all large n."),
               ("Big-Theta", "f(n) is Theta(g(n)) if it is both O(g(n)) and Omega(g(n)); the two grow at the same rate."),
               ("Small-o", "f(n) is o(g(n)) if f(n)/g(n) tends to 0, so f grows strictly slower than g.")],
         parts=[dict(h="The limit test", md="""Let L be the limit of f(n)/g(n) as n tends to infinity.

| Value of L | Conclusion |
|---|---|
| 0 | f is o(g), so also O(g) but not Theta(g) |
| a finite positive constant | f is Theta(g) |
| infinity | f is omega(g), so also Omega(g) but not O(g) |

If the limit gives an indeterminate form, apply L'Hopital's rule or take logarithms. This one test settles most GATE comparisons."""),
               dict(h="Rules and the usual order", md="""Drop constants and keep the fastest-growing term: `3n^2 + 10n + 7` is Theta(n^2). The standard order, slowest to fastest, is

`1 < log n < sqrt(n) < n < n log n < n^2 < n^3 < 2^n < n! < n^n`.

Useful facts: logarithms of different bases differ by a constant, so `log_2 n` and `log_10 n` are Theta of each other; but `2^(2n)` is **not** O(2^n), because the ratio is 2^n, which grows without bound. Polynomials beat any power of a logarithm: `(log n)^k` is o(n) for every fixed k."""),
               dict(h="Using the notations correctly", md="""O is an upper bound, so `n` is O(n^2) is true though loose. Theta is the tight statement. Saying that an algorithm is "at least O(n^2)" is meaningless; say Omega(n^2) instead. Properties: the notations are transitive, Theta is symmetric, and O and Omega are mirror images (f is O(g) exactly when g is Omega(f)).""")],
         examples=[Ex("Constant factor", "Find the smallest integer c such that 5n + 20 is at most c times n for all n at least 20.", ["For n at least 20: 5n + 20 is at most 5n + n = 6n.", "So c = 6 works; with c = 5 the inequality fails for every n."], "**6**", verify=lambda: 6),
                   Ex("Comparing by limit", "What is the limit of (3n^2 + 5n) / n^2 as n tends to infinity?", ["Divide every term by n^2: 3 + 5/n.", "As n grows, 5/n goes to 0, so the limit is 3, a positive constant: the functions are Theta of each other."], "**3**", verify=lambda: 3),
                   Ex("Base of a logarithm", "log_2 n = c x log_10 n. What is c, correct to 2 decimals?", ["Change of base: log_2 n = log_10 n / log_10 2.", "c = 1 / 0.30103 = 3.32, a constant, so the bases do not change the class."], "**3.32**", verify=lambda: round(1 / math.log10(2), 2)),
                   Ex("Is 2^(2n) O(2^n)?", "At n = 10, what is 2^(2n) / 2^n?", ["The ratio is 2^n.", "At n = 10 it is 1024 and it keeps growing, so no constant works: 2^(2n) is not O(2^n)."], "**1024**", verify=lambda: 2 ** 20 // 2 ** 10)],
         traps=[("Using O as if it were tight", "n is O(n^3) is true; use Theta when the exact rate is wanted."),
                ("Dropping an exponent base", "2^(2n) = 4^n and 2^n differ by an exponential factor, unlike log bases."),
                ("Comparing at one value of n", "Asymptotics concerns large n; a constant c and a threshold n0 are what matter.")],
         quick=[("3n^2 + 10n is", ["Theta(n)", "Theta(n^2)", "Theta(n^3)", "Theta(2^n)"], 1, "The n^2 term dominates."),
                ("Which is true for all large n?", ["n log n is O(n)", "n is O(n log n)", "2^n is O(n^3)", "n! is O(2^n)"], 1, "n grows no faster than n log n."),
                ("log_2 n and log_10 n are", ["Theta of each other", "different classes", "exponentially apart", "incomparable"], 0, "They differ by a constant factor."),
                ("f(n)/g(n) tends to 0 means", ["f is omega(g)", "f is o(g)", "f is Theta(g)", "nothing"], 1, "f grows strictly slower.")],
         summary=["O is an upper bound, Omega a lower bound and Theta the tight bound.", "Drop constants and lower-order terms.", "The limit of f/g decides the relationship.", "Order: 1, log n, n, n log n, n^2, 2^n, n!, n^n.", "Logarithm bases do not matter; exponent bases do."],
         widget="growth", hint="Compare the curves of several growth functions as n increases.", subs=["Asymptotic notation"], weight=5)

# =============================================================================================== 1.3
A.chapter("Time and Space Complexity", "1.3 Time and Space Complexity")

A.lesson("algo-time-space", "Growth rates, best, worst and average cases, and space",
         key="Time complexity counts basic operations as a function of n; space complexity counts extra memory. Practical limits follow from growth rates: for about 10^8 simple steps per second, O(n^2) handles n near 10^4 while O(n log n) handles n near 10^6. Worst, best and average cases can differ for the same algorithm.",
         defs=[("Time complexity", "The number of basic operations an algorithm performs, expressed as a function of the input size."),
               ("Space complexity", "The amount of memory an algorithm needs beyond its input, expressed as a function of the input size."),
               ("Worst case", "The maximum running time over all inputs of a given size."),
               ("In-place algorithm", "An algorithm that uses only O(1) extra memory besides the input.")],
         parts=[dict(h="Which growth rate is feasible", md="""Assume a machine doing 10^8 basic steps per second. How large an n fits in one second?

| Complexity | Largest practical n |
|---|---|
| O(log n) | astronomically large |
| O(n) | about 10^8 |
| O(n log n) | about 5 x 10^6 |
| O(n^2) | about 10^4 |
| O(n^3) | about 450 |
| O(2^n) | about 26 |
| O(n!) | about 11 |

Doubling n multiplies time by 2 for linear, 4 for quadratic and 8 for cubic algorithms; for exponential 2^n it squares the time. These doubling rules answer many GATE questions quickly."""),
               dict(h="Best, worst and average cases", md="""For linear search the best case is 1 comparison (key first), the worst case is n (key last or missing), and the average with the key equally likely anywhere is about (n + 1)/2. Insertion sort is O(n) on sorted input and O(n^2) on reverse-sorted input. Quick sort with the first element as pivot is O(n log n) on average but O(n^2) on sorted input.

Different cases need different input shapes; the *worst case* is the guarantee, the *average case* needs an assumption about the input distribution."""),
               dict(h="Space, including the recursion stack", md="""Count extra memory only. Merge sort needs O(n) for the merge buffer, heap sort needs O(1), and a recursive function that goes n calls deep needs O(n) stack space even if it allocates nothing else. Quick sort uses O(log n) stack on average but O(n) in the worst case. Trading space for time is common: a table of precomputed answers makes later queries fast.""")],
         examples=[Ex("Doubling the input", "An algorithm runs in time proportional to n^2. If n = 300 takes 9 seconds, how many seconds does n = 600 take?", ["Doubling n multiplies n^2 by 4.", "9 x 4 = 36 seconds."], "**36**", verify=lambda: 9 * 4),
                   Ex("Average comparisons", "A key is equally likely to be at any of the 99 positions of an array. What is the average number of comparisons for a successful linear search?", ["The average position is (n + 1)/2.", "(99 + 1)/2 = 50."], "**50**", verify=lambda: (99 + 1) // 2),
                   Ex("Largest feasible n", "An O(n^2) algorithm performs n^2 steps and the machine does 10^8 steps per second. What is the largest n finished within 1 second?", ["Solve n^2 = 10^8.", "n = 10^4 = 10000."], "**10000**", verify=lambda: int(1e8 ** 0.5)),
                   Ex("Stack space", "A recursive function f(n) calls f(n - 1) until n = 0 and uses 16 bytes per frame. How many bytes of stack does f(100) need at its deepest point (n = 100 down to 0)?", ["There are 101 active frames at the deepest point.", "101 x 16 = 1616 bytes."], "**1616**", verify=lambda: 101 * 16)],
         traps=[("Calling quick sort O(n log n) without qualification", "That is its average and best case; the worst case is O(n^2)."),
                ("Ignoring the recursion stack", "Recursion depth counts as space even when no arrays are allocated."),
                ("Mixing average and worst", "Average-case claims need an input distribution; without one use the worst case.")],
         quick=[("If an O(n^3) algorithm takes 2 s at n, at 2n it takes about", ["4 s", "8 s", "16 s", "6 s"], 2, "Cubic time multiplies by 8."),
                ("Heap sort uses extra space of", ["O(1)", "O(log n)", "O(n)", "O(n log n)"], 0, "It works in place."),
                ("Insertion sort on already sorted input takes", ["O(1)", "O(n)", "O(n log n)", "O(n^2)"], 1, "One comparison per element."),
                ("Which grows fastest?", ["n^3", "2^n", "n log n", "n^10"], 1, "Exponential beats every polynomial.")],
         summary=["Time counts basic steps; space counts extra memory.", "Doubling n multiplies cost by 2, 4, 8 for linear, quadratic, cubic.", "Worst case is the guarantee; best and average need care.", "Recursion depth counts toward space.", "About 10^8 steps per second fixes the practical size of n."],
         widget="growth", hint="Slide n and watch how fast each curve grows.", subs=["Growth rates", "Space and best-worst cases"], weight=4)

# =============================================================================================== 1.4
A.chapter("Complexity of Iterative Algorithms", "1.4 Complexity of Iterative Algorithms")

A.lesson("algo-iterative", "Counting the work done by loops",
         key="To analyse a loop, count how many times its body runs and multiply by the body's cost. Nested loops multiply when independent, but add up as a sum when the inner bound depends on the outer variable. A loop whose control variable doubles or halves runs about log n times.",
         analogy=("🪜", "Climbing stairs", "Taking one step at a time to the top of n stairs costs n steps. Doubling the size of your stride each time reaches the top in about log n strides."),
         defs=[("Iteration count", "The number of times a loop body is executed, written as a function of n."),
               ("Dependent loops", "Nested loops where the inner bound depends on the outer variable, so the counts form a sum rather than a product."),
               ("Logarithmic loop", "A loop whose control variable is multiplied or divided by a constant factor each pass, running about log n times.")],
         parts=[dict(h="Standard loop shapes", md="""| Loop | Iterations |
|---|---|
| `for (i = 1; i <= n; i++)` | n |
| `for (i = 1; i <= n; i += 3)` | about n / 3 |
| `for (i = 1; i <= n; i *= 2)` | about log_2 n |
| `for (i = n; i >= 1; i /= 2)` | about log_2 n |
| `for (i = 1; i * i <= n; i++)` | about sqrt(n) |
| `for (i = 2; i <= n; i = i * i)` | about log_2 log_2 n |

Independent nested loops multiply: an outer loop of n and an inner of log n gives n log n. Consecutive loops add, and the larger term wins."""),
               dict(h="Dependent loops and sums", md="""When the inner bound uses the outer variable, add the counts. For `for i = 1..n, for j = 1..i` the body runs `1 + 2 + ... + n = n(n + 1)/2`, which is Theta(n^2). For `for i = 1..n, for j = 1; j <= i; j *= 2` the inner loop runs about log i times, giving the sum of log i, which is Theta(n log n).

Useful sums: the sum of i for 1 to n is n(n + 1)/2; the sum of i^2 is n(n + 1)(2n + 1)/6; a geometric series 1 + 2 + 4 + ... + n is about 2n."""),
               dict(h="Early exits and conditions", md="""A `break`, a `return` or an `if` guarding the work changes the count: the worst case assumes the condition never stops the loop early. When an inner loop runs only under a condition that holds for a fraction of the values, count how often it holds. For `for (i = 1; i <= n; i++) if (i % 2 == 0) for (j = 1; j <= n; j++)` the inner loop runs n / 2 times, so the total is n^2 / 2, still Theta(n^2).""")],
         examples=[Ex("Independent nested loops", "How many times does the statement run? `for (i = 1; i <= 20; i++) for (j = 1; j <= 30; j++) x++;`", ["The loops are independent, so multiply.", "20 x 30 = 600."], "**600**", verify=lambda: sum(1 for i in range(1, 21) for j in range(1, 31))),
                   Ex("Triangular loop", "How many times does `x++` run? `for (i = 1; i <= 10; i++) for (j = 1; j <= i; j++) x++;`", ["The inner loop runs i times for each i.", "1 + 2 + ... + 10 = 55."], "**55**", verify=lambda: sum(i for i in range(1, 11))),
                   Ex("Doubling loop", "How many times does the body run? `for (i = 1; i <= 1000; i *= 2) x++;`", ["i takes the values 1, 2, 4, ..., 512.", "That is 10 values."], "**10**", verify=lambda: len([2 ** k for k in range(20) if 2 ** k <= 1000])),
                   Ex("Square-root loop", "How many iterations? `for (i = 1; i * i <= 400; i++) x++;`", ["The loop stops when i * i exceeds 400, so i runs from 1 to 20.", "20 iterations."], "**20**", verify=lambda: sum(1 for i in range(1, 100) if i * i <= 400)),
                   Ex("Log inside a loop", "How many times does `x++` run? `for (i = 1; i <= 8; i++) for (j = 1; j <= i; j *= 2) x++;`", ["The inner loop runs floor(log_2 i) + 1 times: i = 1 gives 1, i = 2 and 3 give 2, i = 4 to 7 give 3, i = 8 gives 4.", "1 + 2 + 2 + 3 + 3 + 3 + 3 + 4 = 21."], "**21**", verify=lambda: sum(1 for i in range(1, 9) for j in [1, 2, 4, 8, 16] if j <= i))],
         traps=[("Multiplying when loops depend on each other", "A triangular nest is a sum, n(n + 1)/2, not n x n."),
                ("Counting log loops as linear", "A control variable that doubles runs about log n times."),
                ("Off-by-one in the exact count", "Check whether the bound is inclusive and where the variable starts.")],
         quick=[("`for (i = 1; i < n; i *= 3)` runs about", ["n times", "log_3 n times", "n / 3 times", "sqrt(n) times"], 1, "i is multiplied by 3 each pass."),
                ("Two loops one after another, of n and n^2 steps, cost", ["Theta(n)", "Theta(n^2)", "Theta(n^3)", "Theta(n^2 + n) = Theta(n)"], 1, "The larger term wins."),
                ("i from 1 to n with j from 1 to i costs", ["n", "n log n", "n(n + 1)/2", "2^n"], 2, "The sum of the first n integers."),
                ("`for (i = n; i > 0; i /= 2)` runs about", ["n", "log n", "n / 2", "1"], 1, "The value halves every time.")],
         summary=["Count iterations, then multiply by the body cost.", "Independent loops multiply; dependent loops form a sum.", "A variable that doubles or halves gives log n iterations.", "i * i <= n gives about sqrt(n) iterations.", "Consecutive loops add; keep the largest term."],
         subs=["Loop analysis"], weight=5)

# =============================================================================================== 1.5
A.chapter("Complexity of Recursive Algorithms", "1.5 Complexity of Recursive Algorithms")

A.lesson("algo-recursive-cost", "Analysing recursive algorithms: calls, depth and the cost recurrence",
         key="A recursive algorithm's cost is described by a recurrence: T(n) equals the cost of the calls it makes plus the work done outside them. The number of calls, the depth of recursion and the work per level together give the total cost; stack space equals the depth.",
         analogy=("🪆", "Nested dolls", "Opening a doll reveals a smaller doll, until the last one cannot be opened. The number of dolls is the number of calls, and the number of dolls open at once is the stack depth."),
         defs=[("Recursive call count", "The total number of times a recursive function is invoked, including the first call."),
               ("Recursion depth", "The largest number of calls waiting on the stack at the same time; it sets the stack space."),
               ("Overlapping subproblems", "The same subproblem is solved again and again by different branches of the recursion.")],
         parts=[dict(h="Reading the shape of the recursion", md="""| Pattern | Calls | Depth | Time |
|---|---|---|---|
| `f(n-1)` once plus O(1) work | n | n | O(n) |
| `f(n/2)` once plus O(1) work | log n | log n | O(log n) |
| `f(n-1)` twice plus O(1) work | 2^n | n | O(2^n) |
| `f(n/2)` twice plus O(n) work | n | log n | O(n log n) |
| `f(n-1)` plus O(n) work | n | n | O(n^2) |

Write the recurrence first, then solve it by the methods of the next module. For counting calls only, ignore the non-recursive work."""),
               dict(h="Fibonacci and wasted work", md="""The plain recursive Fibonacci, `fib(n) = fib(n-1) + fib(n-2)`, makes `C(n) = C(n-1) + C(n-2) + 1` calls with `C(0) = C(1) = 1`. This grows like the golden ratio to the power n, roughly 1.618^n, so it is exponential even though only n different values exist. **Memoisation** stores each answer after the first computation and brings the cost to O(n); that is the first step of dynamic programming."""),
               dict(h="Space of recursion", md="""Each active call keeps a frame on the stack. The space is the **depth** times the frame size, not the number of calls. Plain recursion on a list of n items has depth n, so O(n) stack; binary search has depth log n; merge sort has depth log n plus an O(n) buffer. A **tail call** that does nothing after the recursive call can reuse its frame in compilers that optimise it.""")],
         examples=[Ex("Counting calls", "A function has f(0) = f(1) = 1 call and f(n) makes one call each to f(n-1) and f(n-2) plus itself. How many calls does a call to f(6) make in total?", ["C(0) = C(1) = 1, C(2) = 3, C(3) = 5, C(4) = 9, C(5) = 15.", "C(6) = C(5) + C(4) + 1 = 15 + 9 + 1 = 25."], "**25**", verify=lambda: (lambda c: c(c, 6))(lambda c, n: 1 if n < 2 else c(c, n - 1) + c(c, n - 2) + 1)),
                   Ex("Halving recursion", "A recursive function calls itself on n / 2 (integer division) until n = 1. How many calls does it make starting from n = 1000, counting the first?", ["The values are 1000, 500, 250, 125, 62, 31, 15, 7, 3, 1.", "That is 10 calls."], "**10**", verify=lambda: len([1000, 500, 250, 125, 62, 31, 15, 7, 3, 1])),
                   Ex("Binary recursion", "A function f(n) calls f(n - 1) twice for n at least 1, and f(0) calls nothing. How many calls does f(5) make, counting itself?", ["Call counts: C(0) = 1, C(n) = 2 C(n - 1) + 1.", "That gives 1, 3, 7, 15, 31, 63, so C(5) = 63, which equals 2^6 - 1."], "**63**", verify=lambda: 2 ** 6 - 1),
                   Ex("Stack depth", "A recursive linear function f(n) calls f(n - 1) until n = 0 and uses 24 bytes per frame. How many bytes does f(50) need at the deepest point?", ["There are 51 frames (n = 50 down to 0).", "51 x 24 = 1224 bytes."], "**1224**", verify=lambda: 51 * 24)],
         traps=[("Counting calls as the same as depth", "Space follows the deepest chain of waiting calls, not the total number of calls."),
                ("Thinking Fibonacci recursion is O(n)", "Without memoisation it recomputes subproblems and is exponential."),
                ("Forgetting the non-recursive work", "Time is the sum of the work at every call, not only the number of calls.")],
         quick=[("`T(n) = T(n/2) + 1` describes", ["linear search", "binary search", "merge sort", "Fibonacci"], 1, "One half-size call and constant work."),
                ("Naive recursive Fibonacci takes", ["O(n)", "O(n log n)", "O(2^n)", "O(1)"], 2, "Exponential in n."),
                ("Stack space of a recursion is set by", ["the number of calls", "the depth", "the output size", "the input values"], 1, "Only waiting calls occupy the stack."),
                ("`T(n) = 2T(n/2) + n` gives", ["O(n)", "O(n log n)", "O(n^2)", "O(log n)"], 1, "Merge-sort shape.")],
         summary=["Cost is a recurrence: work outside calls plus the cost of the calls.", "Calls count the nodes of the recursion tree; depth sets stack space.", "Naive Fibonacci is exponential because subproblems repeat.", "Memoisation turns repeated work into a table lookup.", "Halving recursion has depth log n."],
         widget="rectree", hint="Expand a recursion tree and count calls per level.", subs=["Recursive cost"], weight=5)
