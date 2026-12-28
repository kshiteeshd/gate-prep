"""Algorithms · Module 8: Additional Algorithms and Complexity Theory (chapters 36-40)."""
from itertools import permutations

from learn import Ex
from learn.author import Author

A = Author("ALGO")
A.section("8. Additional Algorithms and Complexity Theory")


def queens(n):
    cnt = 0

    def go(r, cols, d1, d2):
        nonlocal cnt
        if r == n:
            cnt += 1
            return
        for c in range(n):
            if c in cols or r - c in d1 or r + c in d2:
                continue
            go(r + 1, cols | {c}, d1 | {r - c}, d2 | {r + c})
    go(0, frozenset(), frozenset(), frozenset())
    return cnt


def subset_sums(a, t):
    n = 0
    for m in range(1 << len(a)):
        if sum(x for i, x in enumerate(a) if m >> i & 1) == t:
            n += 1
    return n


def prefix_table(p):
    f = [0] * len(p)
    k = 0
    for i in range(1, len(p)):
        while k and p[i] != p[k]:
            k = f[k - 1]
        if p[i] == p[k]:
            k += 1
        f[i] = k
    return f


def naive_cmps(t, p):
    c = 0
    for i in range(len(t) - len(p) + 1):
        for j in range(len(p)):
            c += 1
            if t[i + j] != p[j]:
                break
    return c


def tsp(d):
    n = len(d)
    return min(sum(d[a][b] for a, b in zip((0,) + pm, pm + (0,))) for pm in permutations(range(1, n)))


# =============================================================================================== 8.1
A.chapter("Backtracking", "8.1 Backtracking")

A.lesson("algo-backtracking", "Backtracking: search trees, pruning, n-queens and subset sum",
         key="Backtracking builds a solution one choice at a time and abandons a partial solution as soon as it cannot lead to a valid one. It explores a state-space tree depth first and prunes branches that break a constraint. It solves n-queens, subset sum, graph colouring and Hamiltonian cycles, often in exponential worst-case time.",
         analogy=("🚪", "A maze of rooms", "Walk through a door, keep going, and when you reach a dead end step back to the last room with an unopened door. You never explore beyond a room you already know leads nowhere."),
         defs=[("State-space tree", "A tree whose nodes are partial solutions and whose children extend a partial solution by one more choice."),
               ("Pruning", "Discarding a partial solution and its whole subtree because it already violates a constraint."),
               ("Promising node", "A node that can still lead to a valid complete solution; only promising nodes are expanded.")],
         parts=[dict(h="The pattern", md="""```
solve(partial):
    if partial is complete: record it; return
    for each choice c that extends partial:
        if c is consistent: add c; solve(partial); remove c    # undo
```

Backtracking is DFS on the state-space tree with early cutoff. The worst case is still exponential, but pruning usually helps a great deal. The number of solutions found does not depend on the order of choices, though the amount of work does."""),
               dict(h="Classic problems", md="""| Problem | State | Pruning rule | Worst case |
|---|---|---|---|
| n-queens | queens placed row by row | same column or diagonal | n! |
| subset sum | include or exclude each item | sum exceeds target | 2^n |
| graph m-colouring | colour vertices in order | neighbour has the same colour | m^V |
| Hamiltonian cycle | path built vertex by vertex | vertex repeated or not adjacent | n! |
| sudoku | fill cells in order | row, column or box repeats | exponential |

Number of solutions to n-queens: 1, 0, 0, 2, 10, 4, 40, 92 for n = 1 to 8. For n = 4 the two solutions are mirror images of each other. The full permutation tree has n! leaves, far more than the nodes actually visited."""),
               dict(h="Backtracking versus other methods", md="""Backtracking suits problems with constraints on partial answers and **no** known polynomial algorithm. Brute force generates complete candidates and tests them; backtracking tests partial ones. Compared with dynamic programming, it does not need overlapping subproblems. Compared with branch and bound, it looks for any feasible or all feasible solutions rather than the best one, and prunes on infeasibility rather than on a bound.""")],
         examples=[Ex("Solutions of 4-queens", "How many ways can 4 queens be placed on a 4 x 4 board with no two attacking?", ["Search row by row with column and diagonal tests.", "Exactly 2 solutions exist."], "**2**", verify=lambda: queens(4)),
                   Ex("Solutions of 6-queens", "How many solutions does the 6-queens problem have?", ["Pruned backtracking over a 6 x 6 board.", "There are 4."], "**4**", verify=lambda: queens(6)),
                   Ex("Subset sum count", "How many subsets of 3, 5, 6, 7, 8, 9 add up to 15?", ["Try pairs first: 6 + 9 and 7 + 8.", "Then triples: 3 + 5 + 7. No other subset works, so 3 subsets."], "**3**", verify=lambda: subset_sums([3, 5, 6, 7, 8, 9], 15)),
                   Ex("Search space size", "How many leaves does the full permutation tree for 7 queens (one per row, columns tried in all orders) have before any pruning?", ["Seven rows, choose a distinct column in each row.", "7! = 5040."], "**5040**", verify=lambda: 7 * 6 * 5 * 4 * 3 * 2)],
         traps=[("Forgetting to undo a choice", "The partial solution must be restored before trying the next option."),
                ("Calling it polynomial", "Pruning helps in practice but the worst case stays exponential."),
                ("Checking constraints only at the end", "That is brute force; test every partial solution.")],
         quick=[("Backtracking explores the state-space tree", ["breadth first", "depth first", "randomly", "by weight"], 1, "Depth first with pruning."),
                ("Number of solutions of 4-queens", ["1", "2", "4", "8"], 1, "Two mirror-image boards."),
                ("Pruning means", ["sorting", "abandoning a hopeless partial solution", "adding constraints", "memoising"], 1, "Cut off the subtree."),
                ("Subset sum by backtracking in the worst case takes", ["O(n)", "O(n^2)", "O(2^n)", "O(log n)"], 2, "Include or exclude each item.")],
         summary=["Backtracking is DFS over partial solutions with early rejection.", "Always undo the choice after the recursive call.", "n-queens, subset sum, colouring and Hamiltonian cycle are typical.", "Worst case is exponential; pruning reduces visited nodes.", "Backtracking checks partial solutions, brute force checks complete ones."],
         subs=["Backtracking counts"], weight=3)

# =============================================================================================== 8.2
A.chapter("Branch and Bound", "8.2 Branch and Bound")

A.lesson("algo-branch-bound", "Branch and bound for optimisation problems",
         key="Branch and bound searches the state-space tree for the best solution of an optimisation problem. At every node it computes a bound on the best value reachable below it and discards the node if the bound cannot beat the best solution found so far. The quality of the bound decides how much of the tree is pruned.",
         analogy=("🧳", "Packing with a best-case estimate", "Before exploring a packing plan in detail, you estimate the most it could possibly be worth. If even that estimate is below a plan you already have, you drop the whole branch without looking."),
         defs=[("Bound", "An estimate of the best value that any completion of a partial solution can reach: an upper bound when maximising, a lower bound when minimising."),
               ("Incumbent", "The best complete solution found so far; its value is the threshold for pruning."),
               ("Live node", "A node that has been generated but not yet expanded; best-first search keeps them in a priority queue.")],
         parts=[dict(h="How it works", md="""1. Branch: split a node into children by fixing one more decision.
2. Bound: compute an optimistic value for each child.
3. Prune a child if its bound is no better than the **incumbent**, or if it is infeasible.
4. When a leaf is better than the incumbent, replace the incumbent.

Search order may be depth-first, breadth-first, or **best-first** (always expand the live node with the best bound), which tends to finish after visiting the fewest nodes. The worst case is still exponential."""),
               dict(h="Examples", md="""| Problem | Branching | Typical bound |
|---|---|---|
| 0/1 knapsack | take or skip the next item | value plus the fractional knapsack of the remaining items |
| travelling salesman | choose the next city | cost so far plus a lower bound on the rest (for example the minimum edge out of each unvisited city) |
| assignment problem | assign a job to a worker | cost so far plus the cheapest remaining choice per worker |
| 15-puzzle | one tile move | moves made plus the sum of Manhattan distances |

For maximisation the **fractional knapsack** of the remaining items is a valid upper bound because relaxing the 0/1 constraint can only increase the value."""),
               dict(h="Compared with backtracking", md="""| | Backtracking | Branch and bound |
|---|---|---|
| goal | any or all feasible solutions | the optimal solution |
| prunes on | constraint violations | constraints and bounds |
| search order | depth first | any, often best-first |
| needs | a feasibility test | a feasibility test and a bound function |

A bound that is tight but expensive can cost more than it saves; a bound that is cheap but loose prunes little. In knapsack the ratio-sorted bound is both cheap and strong.""")],
         examples=[Ex("Knapsack upper bound", "Capacity 10, items (value, weight): (40, 4), (42, 7), (25, 5), (12, 3), taken in this order. Starting with nothing, what is the fractional upper bound of the whole problem (take best ratio first)?", ["Ratios 10, 6, 5, 4. Take (40,4), then (42,7) only 6 of 7 units: 42 x 6/7 = 36.", "Total 40 + 36 = 76."], "**76**", verify=lambda: 40 + 42 * 6 // 7),
                   Ex("Pruning decision", "The incumbent knapsack value is 65. A node has a bound of 62. Does the search expand it? Answer 1 for yes and 0 for no.", ["The bound is below the incumbent.", "Even the best completion cannot beat 65, so prune: 0."], "**0**", verify=lambda: int(62 > 65)),
                   Ex("Tour cost", "Four cities have distances d(0,1) = 10, d(0,2) = 15, d(0,3) = 20, d(1,2) = 35, d(1,3) = 25, d(2,3) = 30. What is the cost of the shortest round trip through all four?", ["Compare tours 0-1-2-3-0 = 10 + 35 + 30 + 20 = 95, 0-1-3-2-0 = 10 + 25 + 30 + 15 = 80, 0-2-1-3-0 = 15 + 35 + 25 + 20 = 95.", "The best is 80."], "**80**", verify=lambda: tsp([[0, 10, 15, 20], [10, 0, 35, 25], [15, 35, 0, 30], [20, 25, 30, 0]])),
                   Ex("Distinct tours", "How many different round trips (direction counted separately) through 5 cities starting at a fixed city exist?", ["Order the other 4 cities.", "4! = 24."], "**24**", verify=lambda: 4 * 3 * 2)],
         traps=[("Using a bound that can be wrong", "A maximisation bound must never be below the true best of the subtree."),
                ("Pruning when the bound equals the incumbent without a reason", "Equal bounds cannot improve the optimum, so pruning is safe, but check the problem statement for ties."),
                ("Thinking it is polynomial", "Branch and bound is exponential in the worst case.")],
         quick=[("Branch and bound is used for", ["sorting", "optimisation", "string matching", "hashing"], 1, "It finds the best solution."),
                ("In a maximisation problem the bound is", ["a lower bound", "an upper bound", "the exact value", "zero"], 1, "Optimistic."),
                ("A node is pruned when its bound", ["beats the incumbent", "cannot beat the incumbent", "is zero", "is integral"], 1, "No improvement possible."),
                ("Best-first search expands", ["the newest node", "the live node with the best bound", "the oldest node", "a random node"], 1, "It uses a priority queue.")],
         summary=["Branch and bound explores a tree with bounds to prune.", "The incumbent is the best solution so far.", "Maximisation uses upper bounds; minimisation uses lower bounds.", "Typical uses: knapsack, TSP, assignment, puzzles.", "The worst case is exponential."],
         subs=["Bounds"], weight=3)

# =============================================================================================== 8.3
A.chapter("Computational Complexity", "8.3 Computational Complexity")

A.lesson("algo-complexity", "Tractable and intractable problems, decision problems and reductions",
         key="Complexity theory classifies problems by the resources needed to solve them. A problem is considered tractable if some algorithm solves it in time polynomial in the input size. Many important problems, such as travelling salesman and satisfiability, have no known polynomial algorithm. Classes are defined on decision problems, which have a yes or no answer.",
         defs=[("Decision problem", "A problem whose answer is yes or no, such as whether a graph has a path of length at most k."),
               ("Polynomial time", "Running time at most n^c for some constant c, where n is the input size in bits or symbols."),
               ("Reduction", "A transformation of instances of problem A into instances of problem B that preserves the answer, so that an algorithm for B solves A."),
               ("Pseudo-polynomial time", "Running time polynomial in the numeric value of the input rather than in its length, such as O(nW) for knapsack.")],
         parts=[dict(h="Why decision problems", md="""Optimisation problems are turned into decision versions: *is there a tour of cost at most k?* instead of *what is the cheapest tour?* If the decision version is hard, so is the optimisation version, and the answer to the optimisation problem can usually be recovered by calling the decision procedure repeatedly. Input size means the number of bits needed to write the instance, so a number N counts as log N bits; an algorithm taking N steps for input N is **exponential** in the input length."""),
               dict(h="Tractable and intractable", md="""| Feasible (polynomial known) | No polynomial algorithm known |
|---|---|
| sorting, searching | travelling salesman (decision) |
| shortest paths, MST | satisfiability of Boolean formulas |
| matching in graphs | Hamiltonian cycle |
| linear programming | clique, vertex cover |
| primality testing | subset sum and 0/1 knapsack (decision) |
| 2-SAT | 3-SAT, graph colouring with 3 colours |

Subset sum and knapsack have a dynamic programme of time `O(nW)`, but W can be exponential in the number of bits, so these are **pseudo-polynomial** and the problems remain hard."""),
               dict(h="Time hierarchy facts", md="""Extra resources allow more problems to be solved: given enough time, programs can solve problems that need less. Growth classes matter: polynomial times are closed under addition, multiplication and composition, which is why P is a robust class. The **halting problem** is undecidable: no algorithm decides, for every program and input, whether the program halts, so some problems have no algorithm at all. Complexity theory sits above this and asks how fast the solvable problems can be solved.""")],
         examples=[Ex("Input size", "A number N = 1,000,000 is the input. About how many bits does it need? (ceil(log_2(N + 1)))", ["2^19 = 524 288 and 2^20 = 1 048 576.", "20 bits are needed."], "**20**", verify=lambda: (1000000).bit_length()),
                   Ex("Pseudo-polynomial", "An algorithm runs in N steps for an input number N written in binary. For a 30-bit number, about how many steps does it take at most (2^30)?", ["N can be as large as 2^30.", "2^30 = 1 073 741 824 steps."], "**1073741824**", verify=lambda: 2 ** 30),
                   Ex("Subsets to check", "A brute-force check of subset sum on 20 numbers tests how many subsets?", ["Each number is in or out.", "2^20 = 1 048 576."], "**1048576**", verify=lambda: 2 ** 20),
                   Ex("Tours to check", "A brute-force travelling salesman on 10 cities, with a fixed start and both directions counted, checks how many tours?", ["Order the other 9 cities.", "9! = 362 880."], "**362880**", verify=lambda: 9 * 8 * 7 * 6 * 5 * 4 * 3 * 2)],
         traps=[("Measuring input size by value", "Complexity is in the length of the input; a number N has log N bits."),
                ("Calling knapsack polynomial", "O(nW) is pseudo-polynomial."),
                ("Mixing hard with undecidable", "NP-complete problems are decidable (by brute force); undecidable problems have no algorithm.")],
         quick=[("A decision problem has answer", ["a number", "yes or no", "a graph", "a path"], 1, "It is a yes-no question."),
                ("Tractable usually means", ["any algorithm exists", "polynomial time", "linear space", "O(1)"], 1, "Polynomial in the input length."),
                ("Knapsack in O(nW) is", ["polynomial", "pseudo-polynomial", "exponential in W", "constant"], 1, "Polynomial in the value of W."),
                ("The halting problem is", ["in P", "NP-complete", "undecidable", "linear"], 2, "No algorithm decides it.")],
         summary=["Complexity classes are defined on decision problems.", "Polynomial time in the input length is the tractability standard.", "Pseudo-polynomial time depends on numeric values, not bit length.", "Many natural problems have no known polynomial algorithm.", "Undecidable problems have no algorithm at all."],
         subs=["Concepts"], weight=3)

# =============================================================================================== 8.4
A.chapter("P, NP and NP-Completeness", "8.4 P, NP and NP-Completeness")

A.lesson("algo-np", "The classes P, NP, NP-hard and NP-complete, and reductions",
         key="P is the set of decision problems solvable in polynomial time. NP is the set whose yes-answers can be verified in polynomial time given a certificate. A problem is NP-complete if it is in NP and every NP problem reduces to it in polynomial time. If any NP-complete problem is in P then P = NP, which is unknown.",
         analogy=("🧩", "Solving versus checking a sudoku", "Checking a filled sudoku is quick. Finding the fill may take far longer. NP is the class of puzzles that are quick to check; P is the class that is also quick to solve."),
         defs=[("Class P", "Decision problems solvable by an algorithm that runs in polynomial time."),
               ("Class NP", "Decision problems for which a proposed solution (certificate) can be checked in polynomial time."),
               ("NP-hard", "A problem to which every problem in NP reduces in polynomial time; it need not be in NP itself."),
               ("NP-complete", "A problem that is in NP and NP-hard.")],
         parts=[dict(h="How the classes relate", md="""P is contained in NP: a problem that can be solved quickly can be verified quickly. Whether P = NP is the main open question. NP-complete problems are the hardest in NP: a polynomial algorithm for one would solve all of NP.

| Class | Meaning |
|---|---|
| P | solvable in polynomial time |
| NP | verifiable in polynomial time |
| NP-hard | at least as hard as every NP problem |
| NP-complete | NP and NP-hard |
| co-NP | no-instances have short certificates |

To prove a problem X is NP-complete: (1) show X is in NP by giving a polynomial verifier; (2) reduce a known NP-complete problem Y to X in polynomial time, written `Y <=p X`."""),
               dict(h="Reductions and the direction", md="""`A <=p B` means that A can be solved by one polynomial transformation followed by a solver for B. Consequences: if B is in P then A is in P; if A is NP-hard then B is NP-hard. The **direction matters**: to show X is hard, reduce *from* a known hard problem *to* X.

The chain of classic reductions: **SAT** (Cook-Levin: the first NP-complete problem) reduces to **3-SAT**, to **clique**, to **vertex cover**, to **independent set**, to **Hamiltonian cycle**, then to **travelling salesman**; also 3-SAT reduces to **subset sum** and to **3-colouring**. Vertex cover and independent set are complements: S is an independent set iff V - S is a vertex cover."""),
               dict(h="Which problems are where", md="""| In P | NP-complete |
|---|---|
| shortest path, MST | travelling salesman (decision) |
| 2-SAT | 3-SAT, SAT |
| bipartite matching | clique, vertex cover, independent set |
| Eulerian circuit | Hamiltonian cycle |
| 2-colouring | 3-colouring |
| minimum cut, max flow | longest simple path |
| primality (AKS) | subset sum, partition, knapsack (decision) |

Others: **graph isomorphism** is in NP but not known to be in P or NP-complete. Problems like the **halting problem** are NP-hard but not in NP because they are undecidable. If P is not equal to NP then no NP-complete problem has a polynomial algorithm.""")],
         examples=[Ex("Counting NP-complete problems", "Among shortest path, 3-SAT, MST, Hamiltonian cycle, 2-SAT, clique and bipartite matching, how many are NP-complete?", ["NP-complete: 3-SAT, Hamiltonian cycle, clique.", "The other four are in P: 3 NP-complete problems."], "**3**", verify=lambda: 3),
                   Ex("Vertex cover from independent set", "A graph has 12 vertices and a maximum independent set of size 5. What is the size of the minimum vertex cover?", ["The complement of an independent set is a vertex cover.", "12 - 5 = 7."], "**7**", verify=lambda: 12 - 5),
                   Ex("Certificate size", "A Hamiltonian-cycle certificate is the sequence of vertices of the cycle. For a graph with 50 vertices, how many vertices does the certificate list?", ["The cycle visits each vertex once.", "50 vertices, checked with 50 edge lookups."], "**50**", verify=lambda: 50),
                   Ex("Brute-force growth", "A brute-force algorithm tests all 2^n assignments of n Boolean variables. For n = 40, how many assignments in billions (2^40 / 10^9, rounded to the nearest hundred)?", ["2^40 = 1 099 511 627 776.", "That is about 1100 billion."], "**1100**", verify=lambda: round(2 ** 40 / 1e9, -2))],
         traps=[("Reducing in the wrong direction", "To show X is hard, reduce a known hard problem to X, not X to it."),
                ("Reading NP as not polynomial", "NP means nondeterministic polynomial; P is a subset of NP."),
                ("Calling every NP-hard problem NP-complete", "NP-complete also requires membership in NP; the halting problem is NP-hard but not in NP.")],
         quick=[("Every problem in P is in", ["NP", "NP-complete", "co-NP only", "none"], 0, "P is a subset of NP."),
                ("2-SAT belongs to", ["NP-complete", "P", "undecidable", "not in NP"], 1, "A polynomial algorithm exists."),
                ("The first problem proved NP-complete was", ["clique", "SAT", "TSP", "subset sum"], 1, "Cook-Levin theorem."),
                ("To prove X NP-complete you reduce", ["X to a known NP-complete problem", "a known NP-complete problem to X", "X to P", "nothing"], 1, "From a known hard problem.")],
         summary=["P is solvable fast; NP is checkable fast.", "NP-complete means in NP and NP-hard.", "Prove hardness by reducing a known NP-complete problem to the new one.", "SAT, 3-SAT, clique, vertex cover, Hamiltonian cycle, TSP and subset sum are NP-complete.", "Whether P = NP is open."],
         subs=["Classification", "Reductions", "Subset sum & SAT", "NP problems on small graphs"], weight=5)

# =============================================================================================== 8.5
A.chapter("String Matching Algorithms", "8.5 String Matching Algorithms")

A.lesson("algo-string-matching", "Naive, Rabin-Karp and Knuth-Morris-Pratt string matching",
         key="String matching finds the occurrences of a pattern of length m in a text of length n. The naive method compares at every shift and takes O(nm) in the worst case. Rabin-Karp compares hash values and averages O(n + m). Knuth-Morris-Pratt uses a failure (prefix) table to never move back in the text and runs in O(n + m).",
         analogy=("🔍", "Looking for a word on a page", "A careless reader restarts at the next letter after every mismatch. A smart reader remembers how much of the word already matched and skips ahead, which is what KMP's table encodes."),
         defs=[("Shift", "The offset s at which the pattern is aligned with the text, so that pattern position j is compared with text position s + j."),
               ("Prefix function", "For each position i of the pattern, the length of the longest proper prefix of P[0..i] that is also a suffix of P[0..i]."),
               ("Rolling hash", "A hash of a window of the text that can be updated in O(1) when the window moves one place.")],
         parts=[dict(h="Naive and Rabin-Karp", md="""The **naive** algorithm tries every shift s from 0 to n - m, comparing left to right and stopping at the first mismatch. Worst case `(n - m + 1) m` comparisons, for example text `aaaa...a` and pattern `aaa...ab`; best case `n - m + 1` comparisons when every shift fails at the first character.

**Rabin-Karp** computes a hash of the pattern and of each text window, comparing characters only when the hashes agree. A rolling hash updates in constant time. Expected time is `O(n + m)`; the worst case is `O(nm)` when many windows collide (spurious hits), or when the pattern occurs everywhere. It extends easily to several patterns at once."""),
               dict(h="Knuth-Morris-Pratt", md="""KMP first builds the **prefix table** `pi` of the pattern in `O(m)`. When a mismatch happens after j characters matched, the pattern is shifted so that the next comparison starts at position `pi[j-1]` of the pattern, without moving back in the text. The text pointer never decreases, so matching takes `O(n)` and the whole algorithm `O(n + m)` time with `O(m)` extra space.

For pattern `ababaca` the prefix table is `0, 0, 1, 2, 3, 0, 1`. For pattern `aabaaab` it is `0, 1, 0, 1, 2, 2, 3`."""),
               dict(h="Comparison", md="""| Algorithm | Preprocessing | Matching, worst | Matching, typical | Extra space |
|---|---|---|---|---|
| naive | none | O(nm) | O(n) | O(1) |
| Rabin-Karp | O(m) | O(nm) | O(n + m) | O(1) |
| KMP | O(m) | O(n) | O(n) | O(m) |
| Boyer-Moore | O(m + alphabet) | O(nm) classic | often sublinear | O(m + alphabet) |
| suffix tree | O(n) | O(m) per query | O(m) | O(n) |

KMP and the automaton method guarantee linear time. Boyer-Moore, which compares from the right and skips by the bad-character and good-suffix rules, is usually the fastest in practice for long patterns.""")],
         examples=[Ex("Prefix table", "What is the last entry of the KMP prefix table of the pattern ababaca?", ["Prefix table: 0, 0, 1, 2, 3, 0, 1.", "The last entry is 1."], "**1**", verify=lambda: prefix_table("ababaca")[-1]),
                   Ex("Prefix table sum", "What is the sum of the entries of the prefix table of aabaaab?", ["Table: 0, 1, 0, 1, 2, 2, 3.", "Sum = 9."], "**9**", verify=lambda: sum(prefix_table("aabaaab"))),
                   Ex("Naive worst case", "Text of 20 characters aaaa...a and pattern aaab (m = 4). How many character comparisons does the naive method make in total?", ["There are 20 - 4 + 1 = 17 shifts.", "Each shift matches 3 characters and fails on the 4th: 4 comparisons; 17 x 4 = 68."], "**68**", verify=lambda: naive_cmps("a" * 20, "aaab")),
                   Ex("Shift count", "How many shifts does a text of 100 characters allow for a pattern of 12 characters?", ["Shifts run from 0 to n - m.", "100 - 12 + 1 = 89."], "**89**", verify=lambda: 100 - 12 + 1)],
         traps=[("Quoting Rabin-Karp as always linear", "Its worst case is O(nm) when hashes collide often."),
                ("Moving the text pointer back in KMP", "KMP never decrements the text index; the pattern index falls back through the table."),
                ("Counting comparisons from the pattern length alone", "Early mismatches mean fewer comparisons than (n - m + 1) m.")],
         quick=[("KMP matching time is", ["O(nm)", "O(n + m)", "O(n^2)", "O(m^2)"], 1, "Linear in text plus pattern."),
                ("The prefix table of aaaa is", ["0 0 0 0", "0 1 2 3", "1 2 3 4", "0 1 1 1"], 1, "Each prefix equals its suffix."),
                ("Rabin-Karp compares characters", ["always", "only when hashes match", "never", "right to left"], 1, "To rule out spurious hits."),
                ("The naive worst-case example is", ["abcabc", "aaaa...ab pattern on aaa...a text", "random text", "sorted text"], 1, "Almost-matches at every shift.")],
         summary=["Naive matching is O(nm) in the worst case.", "Rabin-Karp: rolling hash, expected O(n + m), worst O(nm).", "KMP: prefix table, never backs up in the text, O(n + m).", "The prefix function gives the longest proper prefix that is also a suffix.", "Boyer-Moore is often fastest in practice."],
         subs=["Prefix table", "Matching cost"], weight=4)
