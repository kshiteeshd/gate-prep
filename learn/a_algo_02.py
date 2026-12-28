"""Algorithms · Module 2: Recurrence Relations and Divide & Conquer (chapters 6-10)."""
import math

from learn import Ex
from learn.author import Author

A = Author("ALGO")
A.section("2. Recurrence Relations and Divide & Conquer")

# =============================================================================================== 2.1
A.chapter("Recurrence Relations", "2.1 Recurrence Relations")

A.lesson("algo-recurrence-form", "Forming recurrences from recursive code and from problems",
         key="A recurrence expresses the running time T(n) of a recursive algorithm in terms of T on smaller inputs. To form one, count the recursive calls, the size of each subproblem, and the work done outside the calls. A base case such as T(1) = c completes the definition.",
         defs=[("Recurrence relation", "An equation that defines a function of n using its own values at smaller arguments, together with base values."),
               ("Base case", "The smallest input, for which the cost is given directly and no recursion happens."),
               ("Divide-and-conquer recurrence", "A recurrence of the form T(n) = a T(n/b) + f(n): a subproblems of size n/b plus f(n) work to divide and combine.")],
         parts=[dict(h="From code to recurrence", md="""Read the function and note three things: **how many** recursive calls it makes (a), **how large** their arguments are (n/b or n - k), and **what else** it does (f(n)).

| Code shape | Recurrence |
|---|---|
| one call on n - 1, O(1) extra | T(n) = T(n-1) + 1 |
| one call on n - 1, O(n) extra | T(n) = T(n-1) + n |
| one call on n / 2, O(1) extra | T(n) = T(n/2) + 1 |
| two calls on n / 2, O(n) merge | T(n) = 2T(n/2) + n |
| two calls on n - 1, O(1) extra | T(n) = 2T(n-1) + 1 |
| calls on n - 1 and n - 2 | T(n) = T(n-1) + T(n-2) + 1 |"""),
               dict(h="Classic algorithms and their recurrences", md="""**Binary search** halves the range and does one comparison: `T(n) = T(n/2) + 1`, so O(log n). **Merge sort** sorts two halves and merges in linear time: `T(n) = 2T(n/2) + n`, so O(n log n). **Quick sort** partitions in linear time into parts of sizes k and n - k - 1: `T(n) = T(k) + T(n-k-1) + n`; the worst split k = 0 gives `T(n) = T(n-1) + n`, which is O(n^2). **Tower of Hanoi** moves n - 1 discs twice and one disc once: `T(n) = 2T(n-1) + 1`, giving 2^n - 1 moves.

Matrix multiplication by Strassen's method uses seven half-size products plus quadratic work: `T(n) = 7T(n/2) + n^2`."""),
               dict(h="Details that change the answer", md="""A ceiling or floor inside `T(n/2)` rarely changes the growth rate, so it is dropped in the Master theorem, but it matters when evaluating exact values. A recurrence needs a base case; without one the solution is not defined. The extra work must include everything outside the recursive calls: copying arrays, merging, even a loop that runs once per call.""")],
         examples=[Ex("Tower of Hanoi", "How many moves does the recurrence T(n) = 2T(n-1) + 1 with T(0) = 0 give for n = 5?", ["T(1) = 1, T(2) = 3, T(3) = 7, T(4) = 15.", "T(5) = 2 x 15 + 1 = 31."], "**31**", verify=lambda: (lambda t: t(t, 5))(lambda t, n: 0 if n == 0 else 2 * t(t, n - 1) + 1)),
                   Ex("Evaluating a linear recurrence", "T(n) = T(n-1) + n with T(1) = 1. What is T(6)?", ["T(2) = 3, T(3) = 6, T(4) = 10, T(5) = 15.", "T(6) = 15 + 6 = 21."], "**21**", verify=lambda: sum(range(1, 7))),
                   Ex("Merge sort exact value", "T(n) = 2T(n/2) + n with T(1) = 0. What is T(16)?", ["T(2) = 2, T(4) = 8, T(8) = 24.", "T(16) = 2 x 24 + 16 = 64, which equals n log_2 n = 16 x 4."], "**64**", verify=lambda: (lambda t: t(t, 16))(lambda t, n: 0 if n == 1 else 2 * t(t, n // 2) + n)),
                   Ex("Reading code", "A function does a loop of n steps and then calls itself once on n / 2. Which recurrence describes the time, and what is T(8) if T(1) = 1?", ["T(n) = T(n/2) + n.", "T(2) = 3, T(4) = 7, T(8) = 15."], "**15**", verify=lambda: (lambda t: t(t, 8))(lambda t, n: 1 if n == 1 else t(t, n // 2) + n))],
         traps=[("Leaving out the combine step", "The work outside the recursive calls is part of the recurrence."),
                ("Using the wrong subproblem size", "Check whether the argument is n/2 or n - 1; the solutions are very different."),
                ("Dropping the base case", "A recurrence with no base value has no definite solution.")],
         quick=[("Binary search has recurrence", ["T(n) = T(n/2) + 1", "T(n) = 2T(n/2) + 1", "T(n) = T(n-1) + 1", "T(n) = T(n/2) + n"], 0, "One half-size call and constant work."),
                ("Tower of Hanoi needs", ["n moves", "n^2 moves", "2^n - 1 moves", "n! moves"], 2, "T(n) = 2T(n-1) + 1."),
                ("Quick sort's worst-case recurrence is", ["T(n) = 2T(n/2) + n", "T(n) = T(n-1) + n", "T(n) = T(n/2) + 1", "T(n) = 2T(n-1)"], 1, "A split of 0 and n - 1."),
                ("Strassen's algorithm has recurrence", ["T(n) = 8T(n/2) + n^2", "T(n) = 7T(n/2) + n^2", "T(n) = 2T(n/2) + n", "T(n) = 7T(n-1)"], 1, "Seven half-size products.")],
         summary=["Count the calls, the size of each, and the extra work.", "Add a base case.", "Binary search, merge sort, quick sort and Hanoi have standard recurrences.", "Divide-and-conquer form is T(n) = aT(n/b) + f(n).", "Floors and ceilings rarely change the growth rate."],
         subs=["Forming recurrences"], weight=4)

# =============================================================================================== 2.2
A.chapter("Substitution and Iteration Methods", "2.2 Substitution and Iteration Methods")

A.lesson("algo-substitution", "Solving recurrences by unrolling and by guess and verify",
         key="Two basic ways solve a recurrence. Iteration (unrolling) expands T(n) repeatedly until the base case and adds up the terms. Substitution guesses the form of the solution and proves it by induction, adjusting constants until the induction step works.",
         analogy=("🔁", "Unfolding a letter", "To read a letter folded many times you unfold it layer by layer and note what each fold hides. Unrolling does the same to a recurrence, and the sum of what you find is the answer."),
         defs=[("Iteration method", "Repeatedly replace T on the right side by its own definition, spot the pattern after k steps, and stop when the argument reaches the base case."),
               ("Substitution method", "Guess a bound, then prove by induction that it satisfies the recurrence for suitable constants.")],
         parts=[dict(h="Iteration, step by step", md="""Solve `T(n) = T(n-1) + n` with `T(1) = 1`:

`T(n) = T(n-2) + (n-1) + n = T(n-3) + (n-2) + (n-1) + n = ...`

After k expansions `T(n) = T(n-k) + n + (n-1) + ... + (n-k+1)`. Taking k = n - 1 gives the sum 1 + 2 + ... + n = n(n + 1)/2, which is Theta(n^2).

For a halving recurrence `T(n) = T(n/2) + 1` the argument shrinks to 1 after k = log_2 n steps, each adding 1, so `T(n) = log_2 n + T(1)`."""),
               dict(h="A divide-and-conquer example", md="""Solve `T(n) = 2T(n/2) + n` with n a power of 2. After k expansions `T(n) = 2^k T(n/2^k) + k n`. At k = log_2 n the argument is 1, so `T(n) = n T(1) + n log_2 n`, which is Theta(n log n).

Common closed forms:

| Recurrence | Solution |
|---|---|
| T(n) = T(n-1) + 1 | Theta(n) |
| T(n) = T(n-1) + n | Theta(n^2) |
| T(n) = T(n/2) + 1 | Theta(log n) |
| T(n) = T(n/2) + n | Theta(n) |
| T(n) = 2T(n-1) + 1 | Theta(2^n) |
| T(n) = T(n/2) + n log n | Theta(n log n) |"""),
               dict(h="Substitution (guess and verify)", md="""To show that `T(n) = 2T(n/2) + n` is O(n log n), guess `T(n) <= c n log n`. Assume it for n / 2: `T(n) <= 2 c (n/2) log(n/2) + n = c n log n - c n + n`. This is at most `c n log n` once c is at least 1, so the induction works. If the guess is too small, such as `c n`, the proof fails, which tells you to guess a larger class.

A change of variable such as `n = 2^m` turns `T(n) = 2T(sqrt(n)) + log n` into `S(m) = 2S(m/2) + m`.""")],
         examples=[Ex("Unrolling a linear recurrence", "T(n) = T(n-1) + 3 with T(0) = 2. What is T(10)?", ["Each step adds 3 and there are 10 steps.", "T(10) = 2 + 30 = 32."], "**32**", verify=lambda: 2 + 3 * 10),
                   Ex("Halving with linear work", "T(n) = T(n/2) + n with T(1) = 1, n = 16. What is T(16)?", ["T(16) = 16 + 8 + 4 + 2 + T(1).", "= 30 + 1 = 31."], "**31**", verify=lambda: (lambda t: t(t, 16))(lambda t, n: 1 if n == 1 else t(t, n // 2) + n)),
                   Ex("Exponential recurrence", "T(n) = 2T(n-1) + 1 with T(0) = 1. What is T(5)?", ["T(1) = 3, T(2) = 7, T(3) = 15, T(4) = 31.", "T(5) = 63, so T(n) = 2^(n+1) - 1."], "**63**", verify=lambda: 2 ** 6 - 1),
                   Ex("Number of levels", "In unrolling T(n) = 2T(n/2) + n for n = 1024, how many halvings reach the argument 1?", ["Each step halves n.", "1024 = 2^10, so 10 halvings."], "**10**", verify=lambda: int(math.log2(1024)))],
         traps=[("Stopping before the base case", "The unrolled sum must run until the argument reaches the base value."),
                ("Proving an exact bound by induction without adjusting constants", "A tight guess may need a lower-order term subtracted for the induction to close."),
                ("Using n as an exact power of two", "State the assumption; the growth rate usually holds for all n.")],
         quick=[("T(n) = T(n-1) + n has solution", ["Theta(n)", "Theta(n log n)", "Theta(n^2)", "Theta(2^n)"], 2, "The sum of the first n integers."),
                ("T(n) = T(n/2) + n has solution", ["Theta(n)", "Theta(n log n)", "Theta(log n)", "Theta(n^2)"], 0, "A geometric series n + n/2 + ... = 2n."),
                ("T(n) = 2T(n-1) + 1 has solution", ["Theta(n)", "Theta(n^2)", "Theta(2^n)", "Theta(log n)"], 2, "Doubling at every level."),
                ("The substitution method requires", ["a guess", "a table", "a graph", "no proof"], 0, "You guess and then prove by induction.")],
         summary=["Unroll k times, find the pattern, stop at the base case.", "Sum the terms to get the closed form.", "Substitution guesses a bound and proves it by induction.", "T(n) = T(n-1) + n is quadratic; T(n) = T(n/2) + n is linear.", "A change of variable can simplify unusual recurrences."],
         subs=["Recurrence evaluation"], weight=5)

# =============================================================================================== 2.3
A.chapter("Recursion Tree Method", "2.3 Recursion Tree Method")

A.lesson("algo-rectree", "Recursion trees: work per level and the total",
         key="A recursion tree draws every call as a node labelled with the work done there. The total running time is the sum of the work over all levels. The tree shows at a glance whether the root, the leaves or every level dominates.",
         analogy=("🌳", "A family tree of tasks", "Each task hands its children smaller tasks. Adding up the effort generation by generation, rather than person by person, gives the total with far less bookkeeping."),
         defs=[("Recursion tree", "A tree with one node per recursive call, each labelled with the non-recursive work of that call."),
               ("Level cost", "The sum of the work over all nodes at the same depth of the recursion tree.")],
         parts=[dict(h="Building and summing the tree", md="""For `T(n) = a T(n/b) + f(n)`: level 0 has one node of cost f(n); level i has a^i nodes, each of size n / b^i, so the level cost is `a^i f(n / b^i)`. The tree has about `log_b n` levels, and the leaves number `a^(log_b n) = n^(log_b a)`. Add the level costs to get T(n).

Example `T(n) = 2T(n/2) + n`: every level costs n and there are log_2 n + 1 levels, so the total is n log_2 n + n."""),
               dict(h="Three shapes of tree", md="""| Level costs | Dominant part | Result |
|---|---|---|
| equal at every level | all levels | f(n) x number of levels |
| shrink geometrically down the tree | the root | Theta(f(n)) |
| grow geometrically down the tree | the leaves | Theta(number of leaves) |

For `T(n) = 3T(n/4) + n`, level i costs `(3/4)^i n`, a decreasing geometric series with sum at most 4n, so T(n) is Theta(n). For `T(n) = 4T(n/2) + n`, level i costs `2^i n`, which grows, so the leaves dominate: n^2 leaves, Theta(n^2)."""),
               dict(h="Unequal subproblems", md="""When the pieces are different sizes, the depth is set by the longest path. For `T(n) = T(n/3) + T(2n/3) + n` each level costs at most n, and the longest path shrinks by 2/3 each step, so the depth is log_(3/2) n; the total is O(n log n), and the shortest path shows it is also Omega(n log n). Recursion trees are a good way to *guess* a bound that is then confirmed by substitution.""")],
         examples=[Ex("Merge sort levels", "T(n) = 2T(n/2) + n with n = 32 and T(1) = 0. What is the total work counting the levels with n work each?", ["The tree has log_2 32 = 5 levels of internal nodes, each costing 32.", "5 x 32 = 160."], "**160**", verify=lambda: 5 * 32),
                   Ex("Leaves of a tree", "How many leaves does the recursion tree of T(n) = 4T(n/2) + n have for n = 64 when it stops at size 1?", ["Depth is log_2 64 = 6, each level multiplies the node count by 4.", "4^6 = 4096 leaves."], "**4096**", verify=lambda: 4 ** 6),
                   Ex("Geometric level costs", "For T(n) = 3T(n/4) + n with n = 64, what are the costs of levels 0, 1 and 2 added together?", ["Level i costs (3/4)^i x 64.", "64 + 48 + 36 = 148."], "**148**", verify=lambda: 64 + 48 + 36),
                   Ex("Depth of an unequal split", "For T(n) = T(n/3) + T(2n/3) + n, the longest path divides by 3/2 each step. For n = 81 about how many levels along it? (use (3/2)^k at most 81, floor)", ["Find the largest k with (3/2)^k <= 81.", "(3/2)^10 = 57.7 and (3/2)^11 = 86.5, so k = 10."], "**10**", verify=lambda: max(k for k in range(40) if 1.5 ** k <= 81))],
         traps=[("Counting leaves wrongly", "The leaves number n^(log_b a), not n."),
                ("Adding costs per node instead of per level", "Sum node costs level by level; the pattern is clearer."),
                ("Treating a guess as a proof", "A recursion tree suggests the answer; use substitution to prove it.")],
         quick=[("T(n) = 2T(n/2) + n has levels costing", ["n at every level", "n then n/2 then n/4", "doubling each level", "1 each"], 0, "Two nodes of size n/2 each cost n/2 at the next level."),
                ("T(n) = 3T(n/4) + n is dominated by", ["the leaves", "the root", "every level", "the middle"], 1, "Level costs shrink by 3/4."),
                ("The number of levels of T(n) = aT(n/b) + f(n) is about", ["n", "log_b n", "a", "b"], 1, "The size is divided by b per level."),
                ("T(n) = 4T(n/2) + n is", ["Theta(n)", "Theta(n log n)", "Theta(n^2)", "Theta(n^3)"], 2, "The leaves dominate.")],
         summary=["Draw the tree, cost each level, then add the levels.", "Level i has a^i nodes of size n / b^i.", "Equal levels give f(n) log n; shrinking levels give the root; growing levels give the leaves.", "Leaves number n^(log_b a).", "Use the tree to guess, substitution to prove."],
         widget="rectree", hint="Expand the tree and read the cost of each level.", subs=["Tree levels"], weight=4)

# =============================================================================================== 2.4
A.chapter("Master's Theorem", "2.4 Master's Theorem")

A.lesson("algo-master", "The Master theorem and its three cases",
         key="For T(n) = a T(n/b) + f(n) with a at least 1 and b greater than 1, compare f(n) with n to the power log_b a. If f is polynomially smaller the leaves win; if equal every level contributes and a log factor appears; if polynomially larger the root wins.",
         analogy=("⚖️", "Two forces in tug of war", "Splitting work creates more subproblems; combining work costs at each level. Whichever force is stronger decides the total, and when they tie you pay the strength times the number of rounds."),
         defs=[("Critical exponent", "The number log_b a, whose power n^(log_b a) equals the number of leaves of the recursion tree."),
               ("Polynomially larger or smaller", "f(n) is polynomially larger than g(n) if f(n) is at least n^e times g(n) for some constant e > 0."),
               ("Regularity condition", "In case 3, a f(n/b) must be at most c f(n) for some constant c < 1 and large n.")],
         parts=[dict(h="The three cases", md="""Let `p = log_b a`.

| Case | Condition | Solution |
|---|---|---|
| 1 | f(n) = O(n^(p - e)) for some e > 0 | T(n) = Theta(n^p) |
| 2 | f(n) = Theta(n^p (log n)^k), k >= 0 | T(n) = Theta(n^p (log n)^(k+1)) |
| 3 | f(n) = Omega(n^(p + e)) and regularity holds | T(n) = Theta(f(n)) |

Case 2 with k = 0 is the common form: f(n) = Theta(n^p) gives `Theta(n^p log n)`."""),
               dict(h="Worked classics", md="""| Recurrence | p | Case | Answer |
|---|---|---|---|
| T(n) = 2T(n/2) + n | 1 | 2 | Theta(n log n) |
| T(n) = T(n/2) + 1 | 0 | 2 | Theta(log n) |
| T(n) = 8T(n/2) + n^2 | 3 | 1 | Theta(n^3) |
| T(n) = 7T(n/2) + n^2 | about 2.81 | 1 | Theta(n^2.81) |
| T(n) = 3T(n/2) + n^2 | about 1.58 | 3 | Theta(n^2) |
| T(n) = 2T(n/2) + n log n | 1 | 2 with k = 1 | Theta(n log^2 n) |

Strassen's `7T(n/2) + n^2` has p = log_2 7, about 2.807, which beats the cubic algorithm."""),
               dict(h="When the theorem does not apply", md="""The theorem needs a constant number a of equal subproblems of size n / b and a polynomially comparable f. It fails for `T(n) = 2T(n/2) + n / log n` (the gap is only a log factor, falling between case 1 and 2), for `T(n) = T(n/3) + T(2n/3) + n` (unequal parts), for `T(n) = 2^n T(n/2) + n^n` (a is not constant), and for `T(n) = T(n-1) + n` (not a division). Use a recursion tree or substitution there.""")],
         examples=[Ex("Case 2", "Solve T(n) = 4T(n/2) + n^2. Using p = log_2 4, what is the exponent of n in the answer's Theta(n^p log n)?", ["p = log_2 4 = 2.", "f(n) = n^2 = n^p, so case 2 gives Theta(n^2 log n); the exponent is 2."], "**2**", verify=lambda: round(math.log(4, 2))),
                   Ex("Case 1", "Solve T(n) = 8T(n/2) + n. What is the exponent of n in the answer?", ["p = log_2 8 = 3.", "f(n) = n is polynomially smaller than n^3, so T(n) = Theta(n^3)."], "**3**", verify=lambda: round(math.log(8, 2))),
                   Ex("Case 3", "Solve T(n) = 2T(n/2) + n^2. What exponent does the answer have?", ["p = log_2 2 = 1.", "f(n) = n^2 is polynomially larger and 2 (n/2)^2 = n^2 / 2 satisfies regularity, so T(n) = Theta(n^2)."], "**2**", verify=lambda: 2),
                   Ex("Strassen exponent", "What is log_2 7 correct to 2 decimals (the exponent in Strassen's running time)?", ["log_2 7 = ln 7 / ln 2.", "= 1.9459 / 0.6931 = 2.81."], "**2.81**", verify=lambda: round(math.log2(7), 2))],
         traps=[("Applying case 3 without regularity", "Check a f(n/b) <= c f(n) for some c < 1."),
                ("Comparing f with n instead of n^(log_b a)", "The comparison is always with n to the power log_b a."),
                ("Using the theorem for unequal splits", "T(n) = T(n/3) + T(2n/3) + n is not of the form aT(n/b) + f(n).")],
         quick=[("T(n) = 2T(n/2) + n is", ["Theta(n)", "Theta(n log n)", "Theta(n^2)", "Theta(log n)"], 1, "Case 2 with p = 1."),
                ("T(n) = T(n/2) + 1 is", ["Theta(1)", "Theta(log n)", "Theta(n)", "Theta(n log n)"], 1, "Case 2 with p = 0."),
                ("T(n) = 9T(n/3) + n is", ["Theta(n)", "Theta(n log n)", "Theta(n^2)", "Theta(n^3)"], 2, "p = 2 and f(n) = n is smaller."),
                ("Which recurrence is outside the theorem?", ["T(n) = 3T(n/2) + n", "T(n) = T(n-1) + n", "T(n) = 4T(n/2) + n^2", "T(n) = 2T(n/4) + sqrt(n)"], 1, "It is a subtraction, not a division.")],
         summary=["Compute p = log_b a and compare f(n) with n^p.", "f smaller: Theta(n^p). Equal: Theta(n^p log n). Larger with regularity: Theta(f(n)).", "Extended case 2 gives an extra log factor power.", "Strassen: 7T(n/2) + n^2 is Theta(n^2.81).", "The theorem does not cover unequal splits or subtraction."],
         widget="master", hint="Enter a, b and f(n) to see which case applies.", subs=["Master theorem"], weight=5)

# =============================================================================================== 2.5
A.chapter("Divide and Conquer", "2.5 Divide and Conquer")

A.lesson("algo-divide-conquer", "The divide-and-conquer pattern: binary search, merge sort, maximum and closest pair",
         key="Divide and conquer splits a problem into independent subproblems of the same kind, solves each recursively, and combines the answers. Its cost is a recurrence T(n) = a T(n/b) + f(n), solved by the Master theorem. Binary search, merge sort, Strassen and finding the maximum are standard cases.",
         analogy=("📚", "Sorting a stack of exams", "Split the pile in two, give each half to a helper, and merge the two sorted halves. Each helper does the same, so the work spreads evenly."),
         defs=[("Divide and conquer", "A design strategy that divides a problem into smaller independent instances, solves them recursively and combines the results."),
               ("Combine step", "The work that merges the answers of subproblems into the answer of the whole; it is the f(n) of the recurrence.")],
         parts=[dict(h="The standard examples", md="""| Algorithm | Divide | Combine | Recurrence | Time |
|---|---|---|---|---|
| binary search | halve the range | none | T(n) = T(n/2) + 1 | O(log n) |
| merge sort | halve the array | merge, O(n) | T(n) = 2T(n/2) + n | O(n log n) |
| maximum and minimum | halve | 2 comparisons | T(n) = 2T(n/2) + 2 | 3n/2 - 2 comparisons |
| power x^n | halve the exponent | one multiplication | T(n) = T(n/2) + 1 | O(log n) |
| Strassen matrix product | 7 half-size products | O(n^2) additions | T(n) = 7T(n/2) + n^2 | O(n^2.81) |
| closest pair of points | split by a vertical line | strip check, O(n) | T(n) = 2T(n/2) + n | O(n log n) |

Finding the maximum and minimum together by this method needs `3n/2 - 2` comparisons for n a power of 2, fewer than the `2n - 2` of two separate scans."""),
               dict(h="Binary search in detail", md="""On a sorted array of n items, compare the key with the middle item and discard half. The range shrinks n, n/2, n/4, ..., 1, so at most `floor(log_2 n) + 1` comparisons are needed. Iterative and recursive versions have the same time; the iterative one uses O(1) space, the recursive one O(log n) stack. Binary search requires random access, so it fails on linked lists."""),
               dict(h="When divide and conquer helps", md="""It pays when the combine step is cheap compared with solving the whole directly, and when subproblems are **independent** and can run in parallel. It does not pay for overlapping subproblems (as in Fibonacci), where dynamic programming is better, and the overhead of recursion hurts for small n, so practical sorts switch to insertion sort below a threshold. Also note that the number of subproblems matters more than their size: splitting into 7 pieces instead of 8 turns O(n^3) into O(n^2.81).""")],
         examples=[Ex("Binary search comparisons", "At most how many comparisons does binary search make on a sorted array of 1000 items?", ["The bound is floor(log_2 n) + 1.", "log_2 1000 is about 9.97, so floor is 9 and the answer is 10."], "**10**", verify=lambda: int(math.log2(1000)) + 1),
                   Ex("Maximum and minimum", "How many comparisons does the divide-and-conquer method need to find the maximum and minimum of 16 items?", ["The formula is 3n/2 - 2.", "3 x 16 / 2 - 2 = 22."], "**22**", verify=lambda: (lambda t: t(t, 16))(lambda t, n: 1 if n == 2 else 2 * t(t, n // 2) + 2)),
                   Ex("Merge sort comparisons bound", "In the worst case merge sort of 8 items makes at most n log_2 n - n + 1 comparisons. What is the value?", ["8 x 3 - 8 + 1.", "= 17."], "**17**", verify=lambda: 8 * 3 - 8 + 1),
                   Ex("Fast power", "How many multiplications does computing x^16 by repeated squaring need?", ["x^2, x^4, x^8, x^16 each need one squaring.", "That is 4 multiplications."], "**4**", verify=lambda: int(math.log2(16)))],
         traps=[("Using binary search on unsorted data", "The halving argument needs the array to be sorted."),
                ("Assuming a larger split count is worse", "Strassen splits into more pieces yet wins because the number of multiplications drops."),
                ("Applying it to overlapping subproblems", "If the same subproblem repeats, memoise or use dynamic programming.")],
         quick=[("Merge sort's recurrence is", ["T(n) = T(n/2) + 1", "T(n) = 2T(n/2) + n", "T(n) = 2T(n-1) + 1", "T(n) = T(n-1) + n"], 1, "Two halves and a linear merge."),
                ("Binary search needs the data to be", ["sorted", "unique", "a linked list", "of even length"], 0, "The comparison must discard half."),
                ("Strassen's matrix product runs in about", ["O(n^2)", "O(n^2.81)", "O(n^3)", "O(n log n)"], 1, "7T(n/2) + n^2."),
                ("Recursive binary search uses stack space of", ["O(1)", "O(log n)", "O(n)", "O(n log n)"], 1, "Depth is log n.")],
         summary=["Divide, solve recursively, combine.", "Time follows T(n) = aT(n/b) + f(n).", "Binary search takes floor(log_2 n) + 1 comparisons.", "Max and min together need 3n/2 - 2 comparisons.", "Overlapping subproblems call for dynamic programming instead."],
         widget="sort", hint="Watch merge sort split and merge.", subs=["Binary search / merge", "Divide and conquer"], weight=5)
