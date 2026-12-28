"""Algorithms question generators for the 8-module layout. Answers come from reference implementations in this file."""
import heapq
import math
import re
from collections import deque
from itertools import permutations

from content import kit
from content.g_pds_c import rr
from content.kit import mcq, nat

S = "ALGO"


def family(topic, sub, templates, n=40, diff="medium", marks=1):
    def f(r):
        q = r.choice(templates)(r)
        if len(q.get("expl", "")) < 60:
            ans = q["answer"][0] if q.get("answer") else kit.fmt(q.get("numeric"))
            q["expl"] = (q.get("expl", "") + " The answer is %s." % ans).strip()
        return q
    f.__name__ = "algo2_" + re.sub(r"\W+", "_", topic + "_" + sub)
    kit.gen(S, topic, sub, n=n, diff=diff, marks=marks)(f)


def bank(items, expl="Standard fact."):
    """Template that serves one of fixed (question, answer, wrongs[, explanation]) items."""
    def t(r):
        it = r.choice(items)
        return mcq(r, it[0], it[1], it[2], it[3] if len(it) > 3 else expl)
    return t


# ============================================================ 1.1 Algorithm Fundamentals / Concepts
def t_lin(r):
    n = rr(r, 20, 900)
    k = r.choice(["worst", "best", "avg"])
    if k == "worst":
        return nat(r, "A key is searched with linear search in an array of %d items and is not present. How many comparisons are made?" % n, n, "Every item is compared once.")
    if k == "best":
        return nat(r, "What is the number of comparisons for the best case of linear search on %d items?" % n, 1, "The key is the first item.")
    return nat(r, "Linear search on %d items with the key equally likely at any position. What is the average number of comparisons for a successful search? (give the integer part of (n + 1)/2)" % (n | 1), (n | 1) + 1 >> 1 if False else ((n | 1) + 1) // 2, "(n + 1)/2 for odd n.")


FUND = bank([("Which property is NOT required of an algorithm?", "that it runs in linear time", ["that it halts", "that each step is precise", "that it has an output"], "Speed is a quality, not part of the definition."),
             ("A loop invariant is a property that holds", "before every iteration and at exit", ["only at exit", "only before the first iteration", "only inside recursion"], "Initialisation, maintenance, termination."),
             ("Which design strategy stores answers to overlapping subproblems?", "dynamic programming", ["greedy", "backtracking", "brute force"], "Tables avoid recomputation."),
             ("Which design strategy never revisits an earlier choice?", "greedy", ["dynamic programming", "backtracking", "divide and conquer"], "It commits to the locally best choice."),
             ("The cost measure usually quoted in GATE problems when no case is named is the", "worst case", ["best case", "average case", "median case"], "It is the guarantee."),
             ("An algorithm that needs only O(1) extra memory is called", "in place", ["stable", "greedy", "recursive"], "It rearranges the input without a large buffer."),
             ("Merge sort is an example of", "divide and conquer", ["greedy", "dynamic programming", "backtracking"], "Split, sort the halves, merge."),
             ("Input size for a number N is measured in", "the number of bits needed to write it", ["the value of N", "N squared", "log log N bits"], "Complexity is in the length of the input.")])
family("Algorithm Fundamentals", "Concepts", [t_lin, FUND], n=45, diff="easy")


def t_corr(r):
    n = rr(r, 5, 40)
    v = rr(r, 2, 9)
    return nat(r, "A loop keeps s equal to the sum of the first i items of an array in which every item is %d. When the loop exits with i = %d, what is s?" % (v, n), v * n, "The invariant gives s = i x item at exit.")


def t_strategy(r):
    items = [("n-queens", "backtracking"), ("Huffman coding", "greedy"), ("longest common subsequence", "dynamic programming"), ("merge sort", "divide and conquer"), ("subset sum by trying all subsets", "brute force"),
             ("activity selection", "greedy"), ("matrix chain multiplication", "dynamic programming"), ("binary search", "divide and conquer"), ("graph colouring with pruning", "backtracking"), ("Kruskal's algorithm", "greedy"), ("0/1 knapsack table", "dynamic programming")]
    p, a = r.choice(items)
    return mcq(r, "Which design strategy does %s illustrate?" % p, a, [x for x in ["brute force", "greedy", "dynamic programming", "divide and conquer", "backtracking"] if x != a][:3], "Match the algorithm with its standard design strategy.")


family("Algorithm Fundamentals", "Correctness and design", [t_corr, t_strategy], n=40, diff="easy")

# ============================================================ 1.3 Time and space complexity
def t_double(r):
    k, name = r.choice([(2, "linear"), (4, "quadratic"), (8, "cubic")])
    t, n = rr(r, 2, 20), rr(r, 3, 50) * 10
    return nat(r, "A %s-time algorithm takes %d seconds on n = %d. How many seconds does it take on n = %d?" % (name, t, n, 2 * n), t * k, "Doubling n multiplies the time by %d." % k)


def t_feas(r):
    kind, ops = r.choice([("n^2", lambda n: n * n), ("n^3", lambda n: n ** 3), ("2^n", lambda n: 2 ** n), ("n log2 n", lambda n: n * math.log2(n))])
    budget = r.choice([10 ** 6, 10 ** 8, 10 ** 9])
    n = 1
    while ops(n + 1) <= budget:
        n += 1
        if n > 10 ** 8:
            break
    if kind == "n log2 n":
        return None
    return nat(r, "An algorithm performs %s basic steps on input size n. What is the largest n for which it finishes within %s steps?" % (kind, format(budget, ",")), n, "Solve the inequality for the largest integer n.")


def t_feas_ok(r):
    q = None
    while q is None:
        q = t_feas(r)
    return q


def t_avg(r):
    n = rr(r, 10, 200)
    return nat(r, "A key is equally likely to be at any of the %d positions of an array. What is the average number of comparisons for a successful linear search? Give the value of (n + 1)/2 rounded down." % n, (n + 1) // 2, "(n + 1)/2 comparisons on average.")


def t_stack(r):
    n, b = rr(r, 10, 300), r.choice([8, 16, 24, 32])
    return nat(r, "A recursive function f(n) calls f(n - 1) until n = 0 and uses %d bytes per frame. How many bytes of stack does f(%d) need at its deepest point?" % (b, n), (n + 1) * b, "There are n + 1 frames at the deepest point.")


def t_cases(r):
    items = [("quick sort with the first element as pivot on sorted input", "O(n^2)"), ("insertion sort on sorted input", "O(n)"), ("merge sort in any case", "O(n log n)"), ("binary search worst case", "O(log n)"),
             ("heap sort worst case", "O(n log n)"), ("linear search worst case", "O(n)"), ("bubble sort with an early-exit flag on sorted input", "O(n)"), ("selection sort best case", "O(n^2)"), ("building a binary heap", "O(n)")]
    p, a = r.choice(items)
    return mcq(r, "What is the running time of %s?" % p, a, [x for x in ["O(1)", "O(log n)", "O(n)", "O(n log n)", "O(n^2)", "O(2^n)"] if x != a][:3], "Recall the case analysis of the algorithm.")


def t_space(r):
    items = [("merge sort", "O(n)"), ("heap sort", "O(1)"), ("iterative binary search", "O(1)"), ("recursive binary search", "O(log n)"), ("insertion sort", "O(1)"), ("counting sort on n keys in 0..k", "O(n + k)"),
             ("quick sort, average stack depth", "O(log n)"), ("recursive linear traversal of a list of n nodes", "O(n)")]
    p, a = r.choice(items)
    return mcq(r, "What extra space does %s use?" % p, a, [x for x in ["O(1)", "O(log n)", "O(n)", "O(n log n)", "O(n^2)"] if x != a][:3], "Count extra memory only, including the recursion stack.")


family("Time and Space Complexity", "Growth rates", [t_double, t_feas_ok, t_avg], n=50, diff="easy")
family("Time and Space Complexity", "Space and best-worst cases", [t_stack, t_cases, t_space], n=50, diff="medium")

# ============================================================ 1.5 Complexity of recursive algorithms / 2.1 Forming recurrences
def calls(rec, n):
    memo = {}

    def c(m):
        if m not in memo:
            memo[m] = rec(m, c)
        return memo[m]
    return c(n)


def t_calls(r):
    kind = r.choice(["fib", "dec2", "half", "tri", "dec3"])
    if kind == "fib":
        n = rr(r, 4, 14)
        return nat(r, "A function f(n) returns n for n < 2 and otherwise calls f(n - 1) and f(n - 2). How many calls (including the first) does f(%d) make?" % n, calls(lambda m, c: 1 if m < 2 else c(m - 1) + c(m - 2) + 1, n), "C(n) = C(n - 1) + C(n - 2) + 1 with C(0) = C(1) = 1.")
    if kind == "dec2":
        n = rr(r, 3, 12)
        return nat(r, "A function f(n) with f(0) a base case calls f(n - 1) twice for n >= 1. How many calls does f(%d) make, counting the first?" % n, 2 ** (n + 1) - 1, "C(n) = 2C(n - 1) + 1 gives 2^(n + 1) - 1.")
    if kind == "half":
        n = rr(r, 10, 5000)
        c, m = 0, n
        while m >= 1:
            c += 1
            m //= 2
        return nat(r, "f(n) calls f(n / 2) (integer division) while n >= 1. How many calls does f(%d) make, including the first and the final call with n = 0 not counted?" % n, c, "Count the halvings until n reaches 0.")
    if kind == "dec3":
        n = rr(r, 3, 10)
        return nat(r, "A function f(n) calls f(n - 1), f(n - 1) and f(n - 2) for n >= 2 and makes no calls for n < 2. How many calls does f(%d) make in total, counting itself?" % n, calls(lambda m, cc: 1 if m < 2 else 2 * cc(m - 1) + cc(m - 2) + 1, n), "Write C(n) = 2C(n - 1) + C(n - 2) + 1.")
    n = rr(r, 3, 12)
    return nat(r, "A function f(n) calls f(n - 1) once and then runs a loop of n steps. For n down to 1 (f(0) does nothing), how many loop steps run in total for f(%d)?" % n, n * (n + 1) // 2, "n + (n - 1) + ... + 1.")


def t_depth(r):
    n = rr(r, 20, 5000)
    kind = r.choice(["lin", "half"])
    if kind == "lin":
        return nat(r, "A function f(n) calls f(n - 1) until n = 0. What is the maximum number of active frames for f(%d)?" % n, n + 1, "n + 1 frames at the deepest point.")
    m, d = n, 0
    while m >= 1:
        d += 1
        m //= 2
    return nat(r, "A function f(n) calls f(n / 2) while n >= 1 (integer division). What is the maximum number of active frames for f(%d)?" % n, d, "The frames are the values n, n/2, ..., 1.")


family("Complexity of Recursive Algorithms", "Recursive cost", [t_calls, t_depth], n=60, diff="medium")


def t_form(r):
    items = [("binary search", "T(n) = T(n/2) + 1"), ("merge sort", "T(n) = 2T(n/2) + n"), ("Tower of Hanoi", "T(n) = 2T(n-1) + 1"), ("quick sort in the worst case", "T(n) = T(n-1) + n"),
             ("Strassen matrix multiplication", "T(n) = 7T(n/2) + n^2"), ("finding the maximum of an array by recursing on the first n - 1 items", "T(n) = T(n-1) + 1"),
             ("naive recursive Fibonacci", "T(n) = T(n-1) + T(n-2) + 1"), ("quick sort with perfectly balanced partitions", "T(n) = 2T(n/2) + n"), ("fast exponentiation by squaring", "T(n) = T(n/2) + 1")]
    p, a = r.choice(items)
    wr = [x for _, x in items if x != a]
    r.shuffle(wr)
    return mcq(r, "Which recurrence describes the running time of %s?" % p, a, wr[:3], "Count the calls, their sizes and the extra work.")


def t_eval(r):
    kind = r.choice(["lin", "half", "merge", "hanoi"])
    if kind == "lin":
        a, b, n = rr(r, 1, 5), rr(r, 1, 4), rr(r, 3, 12)
        return nat(r, "T(n) = T(n - 1) + %d with T(0) = %d. What is T(%d)?" % (b, a, n), a + b * n, "Each step adds %d." % b)
    if kind == "half":
        k = rr(r, 3, 9)
        return nat(r, "T(n) = T(n/2) + n with T(1) = 1. What is T(%d)?" % (2 ** k), 2 ** (k + 1) - 1, "n + n/2 + ... + 1 = 2n - 1.")
    if kind == "merge":
        k = rr(r, 2, 8)
        return nat(r, "T(n) = 2T(n/2) + n with T(1) = 0. What is T(%d)?" % (2 ** k), k * 2 ** k, "T(n) = n log2 n for powers of two.")
    n = rr(r, 3, 12)
    return nat(r, "T(n) = 2T(n - 1) + 1 with T(0) = 0. What is T(%d)?" % n, 2 ** n - 1, "T(n) = 2^n - 1.")


family("Recurrence Relations", "Forming recurrences", [t_form, t_eval], n=60, diff="medium")

# ============================================================ 2.3 Recursion tree
def t_tree(r):
    a, b = r.choice([(2, 2), (3, 2), (4, 2), (3, 3), (2, 4), (4, 4), (8, 2), (9, 3)])
    k = rr(r, 2, 6)
    n = b ** k
    kind = r.choice(["leaves", "levels", "nodes"])
    if kind == "leaves":
        return nat(r, "The recursion tree of T(n) = %dT(n/%d) + n with n = %d stops at size 1. How many leaves does it have?" % (a, b, n), a ** k, "Depth is log_b n = %d and each level multiplies the node count by %d." % (k, a))
    if kind == "levels":
        return nat(r, "The recursion tree of T(n) = %dT(n/%d) + n for n = %d has levels from size n down to size 1. How many levels (counting the root level) does it have?" % (a, b, n), k + 1, "log_b n + 1 levels.")
    return nat(r, "In the recursion tree of T(n) = %dT(n/%d) + n for n = %d, how many nodes are at depth %d?" % (a, b, n, rr(r, 1, k) if False else k - 1), a ** (k - 1), "Depth i has a^i nodes.")


def t_levelcost(r):
    a, b = r.choice([(2, 2), (3, 4), (4, 2), (3, 2), (1, 2)])
    k = rr(r, 1, 4)
    n = b ** (k + 2)
    cost = Fr(a, b) ** k * n if False else a ** k * (n // b ** k)
    return nat(r, "For T(n) = %dT(n/%d) + n with n = %d, what is the total cost of all nodes at depth %d of the recursion tree?" % (a, b, n, k), cost, "Depth i has a^i nodes, each costing n / b^i.")


family("Recursion Tree Method", "Tree levels", [t_tree, t_levelcost], n=50, diff="medium")

# ============================================================ 3.1 Searching
def t_bs(r):
    n = rr(r, 8, 5000)
    kind = r.choice(["w", "h", "trace"])
    if kind == "w":
        return nat(r, "What is the maximum number of comparisons binary search makes on a sorted array of %d items?" % n, int(math.log2(n)) + 1, "floor(log2 n) + 1.")
    if kind == "h":
        k = rr(r, 3, 14)
        return nat(r, "Binary search needs at most %d comparisons. What is the largest array size it can handle (2^k - 1)?" % k, 2 ** k - 1, "A decision tree of height k holds 2^k - 1 nodes.")
    a = sorted(r.sample(range(1, 60), 9))
    t = r.choice(a)
    lo, hi, c = 0, len(a) - 1, 0
    while lo <= hi:
        m = (lo + hi) // 2
        c += 1
        if a[m] == t:
            break
        if a[m] < t:
            lo = m + 1
        else:
            hi = m - 1
    return nat(r, "Binary search (middle = floor((lo + hi)/2) on indexes 0..8) looks for %d in %s. How many comparisons (one per probed item) are made?" % (t, a), c, "Trace the probes.")


def t_lins(r):
    n = rr(r, 10, 300)
    return nat(r, "A sentinel linear search on %d items fails to find the key. How many item comparisons are made if the sentinel is placed in position %d and counted too?" % (n, n + 1), n + 1, "The scan reaches the sentinel after n items.")


def t_sel(r):
    items = [("A sorted array of 10^6 items searched many times.", "binary search"), ("An unsorted list searched once.", "linear search"), ("Uniformly distributed sorted keys.", "interpolation search"),
             ("A linked list.", "linear search"), ("Fast average lookup by key with no ordering.", "hashing"), ("Searching a sorted array with random access.", "binary search")]
    p, a = r.choice(items)
    return mcq(r, "Which search suits this case? %s" % p, a, [x for x in ["linear search", "binary search", "interpolation search", "hashing"] if x != a][:3], "Match the data layout to the algorithm.")


family("Searching Algorithms", "Search costs", [t_bs, t_lins, t_sel], n=55, diff="easy")

# ============================================================ 3.4 sorting properties & 3.x extras
def t_lb(r):
    n = rr(r, 3, 12)
    return nat(r, "What is the least number of comparisons that can sort %d distinct items in the worst case, using ceil(log2(n!))?" % n, math.ceil(math.log2(math.factorial(n))), "The decision tree needs n! leaves.")


def t_cs(r):
    n, k = rr(r, 100, 2000), rr(r, 10, 500)
    return nat(r, "Counting sort sorts %d integers in the range 0..%d. About how many basic steps (n + k) does it need?" % (n, k - 1), n + k, "The cost is n + k.")


def t_props(r):
    items = [("merge sort", "stable but not in place"), ("heap sort", "in place but not stable"), ("insertion sort", "stable and in place"), ("quick sort", "in place but not stable"), ("selection sort", "in place but not stable"),
             ("counting sort", "stable but not in place"), ("bubble sort", "stable and in place")]
    p, a = r.choice(items)
    return mcq(r, "Which statement is true of %s (standard version)?" % p, a, [x for _, x in items if x != a][:3], "Stability and in-place behaviour are independent properties.")


def t_max(r):
    n = rr(r, 5, 300)
    return nat(r, "How many comparisons are needed to find the maximum of %d distinct items?" % n, n - 1, "Every other item must lose once.")


family("Sorting Properties", "Concepts", [t_props, t_max], n=40, diff="easy")
family("Sorting Properties", "Lower bounds", [t_lb, t_cs, t_max], n=40, diff="medium")

# ============================================================ 4.1 Greedy strategy; 8.3 computational complexity concepts; 8.x
def t_coin(r):
    coins = r.choice([[25, 10, 5, 1], [1, 3, 4], [1, 5, 10, 25, 50], [1, 6, 10], [1, 2, 5, 10], [1, 3, 4, 5]])
    amt = rr(r, 6, 80)
    g, a = 0, amt
    for c in sorted(coins, reverse=True):
        g += a // c
        a %= c
    best = [0] + [10 ** 9] * amt
    for x in range(1, amt + 1):
        for c in coins:
            if c <= x:
                best[x] = min(best[x], best[x - c] + 1)
    if r.random() < 0.5:
        return nat(r, "Coins of values %s are available. How many coins does the greedy method (largest first) use to pay %d?" % (coins, amt), g, "Take the largest coin that fits, repeatedly.")
    return nat(r, "Coins of values %s are available. By how many coins does the greedy method exceed the optimum for the amount %d? (0 if greedy is optimal)" % (coins, amt), g - best[amt], "Compare the greedy count with the dynamic-programming optimum.")


def t_greedy_ok(r):
    items = [("activity selection by earliest finish time", "always optimal"), ("fractional knapsack by value per weight", "always optimal"), ("0/1 knapsack by value per weight", "not always optimal"),
             ("Huffman coding by merging the two smallest", "always optimal"), ("coin change with coins 1, 3, 4 and largest-first", "not always optimal"), ("Dijkstra's algorithm with a negative edge", "not always correct"),
             ("Kruskal's algorithm for a minimum spanning tree", "always optimal"), ("job sequencing by decreasing profit with latest free slot", "always optimal")]
    p, a = r.choice(items)
    return mcq(r, "The greedy method %s is" % p, a, [x for x in ["always optimal", "not always optimal", "not always correct", "never optimal"] if x != a][:3], "Check whether the greedy-choice property holds.")


family("Greedy Strategy", "Concepts", [t_coin, t_greedy_ok], n=50, diff="medium")


def t_cc(r):
    items = [("Which of these is a decision problem?", "Does the graph have a clique of size k?", ["Find a maximum clique.", "Sort the numbers.", "Print the shortest path."]),
             ("The input size of a number N is measured in", "bits, about log2 N", ["its value N", "N squared", "digits in unary"]),
             ("An algorithm that runs in O(nW) for knapsack, where W is the capacity as a number, is", "pseudo-polynomial", ["polynomial in the bit length", "logarithmic", "linear in the input length always"]),
             ("The halting problem is", "undecidable", ["in P", "NP-complete", "decidable in exponential time"]),
             ("Time that is polynomial in n is closed under", "addition, multiplication and composition", ["division only", "none of these", "subtraction only"]),
             ("A polynomial-time reduction from A to B shows that if B is in P then", "A is in P", ["B is in NP-complete", "A is undecidable", "P = NP"])]
    q, a, w = r.choice(items)
    return mcq(r, q, a, w, "Basic complexity-theory definitions.")


def t_brute(r):
    kind = r.choice(["sub", "tour", "assign"])
    n = rr(r, 8, 22)
    if kind == "sub":
        return nat(r, "A brute-force subset-sum solver tests every subset of %d numbers. How many subsets does it test?" % n, 2 ** n, "Each number is in or out.")
    if kind == "tour":
        m = rr(r, 5, 11)
        return nat(r, "A brute-force travelling-salesman solver fixes the start city and tries every order of the others, for %d cities. How many tours does it test?" % m, math.factorial(m - 1), "(m - 1)! orders.")
    m = rr(r, 4, 10)
    return nat(r, "A brute-force solver assigns %d jobs to %d workers, one job each, trying all one-to-one assignments. How many assignments does it test?" % (m, m), math.factorial(m), "m! permutations.")


family("Computational Complexity", "Concepts", [t_cc, t_brute], n=50, diff="medium")

# ============================================================ 6.2 BFS / 6.3 DFS
LABELS = "ABCDEFGHI"


def rand_graph(r, n=None, directed=False, extra=None):
    n = n or rr(r, 6, 8)
    edges = set()
    for i in range(1, n):
        j = rr(r, 0, i - 1)
        edges.add((j, i))
    for _ in range(extra if extra is not None else rr(r, 1, 4)):
        a, b = r.sample(range(n), 2)
        if (a, b) not in edges and (b, a) not in edges:
            edges.add((a, b) if directed or a < b else (b, a))
    edges = sorted(edges)
    adjl = {i: [] for i in range(n)}
    for a, b in edges:
        adjl[a].append(b)
        if not directed:
            adjl[b].append(a)
    return n, edges, {k: sorted(v) for k, v in adjl.items()}


def gtext(edges, directed=False):
    sep = "->" if directed else "-"
    return ", ".join("%s%s%s" % (LABELS[a], sep, LABELS[b]) for a, b in edges)


def bfs_order(adjl, s=0):
    seen, out, q = {s}, [], deque([s])
    while q:
        u = q.popleft()
        out.append(u)
        for v in adjl[u]:
            if v not in seen:
                seen.add(v)
                q.append(v)
    return out, seen


def dfs_order(adjl, s=0):
    seen, out = set(), []

    def go(u):
        seen.add(u)
        out.append(u)
        for v in adjl[u]:
            if v not in seen:
                go(v)
    go(s)
    return out


def word(o):
    return "".join(LABELS[i] for i in o)


def order_q(r, kind):
    for _ in range(40):
        n, edges, adjl = rand_graph(r)
        o = bfs_order(adjl)[0] if kind == "bfs" else dfs_order(adjl)
        alt = bfs_order(adjl)[0] if kind == "dfs" else dfs_order(adjl)
        if len(o) == n and word(o) != word(alt):
            break
    wrong = list({word(alt), word(sorted(o)), word(o[::-1]), word(o[1:] + o[:1])} - {word(o)})
    r.shuffle(wrong)
    name = "breadth-first" if kind == "bfs" else "depth-first"
    return mcq(r, "An undirected graph has the edges %s. Neighbours are visited in alphabetical order. What is the %s traversal order from A?" % (gtext(edges), name), word(o), wrong[:3] + [word(sorted(o, reverse=True))] * (3 - len(wrong[:3])) if len(wrong) < 3 else wrong[:3],
               "Visit by the %s rule with neighbours in alphabetical order." % ("queue" if kind == "bfs" else "recursion stack"))


def t_bfs_order(r):
    return order_q(r, "bfs")


def t_bfs_dist(r):
    n, edges, adjl = rand_graph(r)
    dist, q = {0: 0}, deque([0])
    while q:
        u = q.popleft()
        for v in adjl[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    t = r.choice([k for k in dist if k != 0])
    return nat(r, "An undirected graph has the edges %s. How many edges are on a shortest path from A to %s?" % (gtext(edges), LABELS[t]), dist[t], "BFS levels give the distances.")


def t_bfs_cnt(r):
    n, edges, adjl = rand_graph(r)
    dist, q = {0: 0}, deque([0])
    while q:
        u = q.popleft()
        for v in adjl[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    L = max(dist.values())
    return nat(r, "An undirected graph has the edges %s. BFS runs from A. How many vertices are at level %d (distance %d from A)?" % (gtext(edges), L, L), sum(1 for v in dist.values() if v == L), "Count the vertices at the largest distance.")


def t_bfs_facts(r):
    items = [("The data structure used by breadth-first search is a", "queue", ["stack", "heap", "tree"]), ("BFS on adjacency lists runs in", "O(V + E)", ["O(V)", "O(V^2)", "O(E log V)"]),
             ("BFS gives shortest paths in", "unweighted graphs", ["graphs with negative edges", "weighted graphs", "directed graphs only"]), ("BFS on an adjacency matrix runs in", "O(V^2)", ["O(V + E)", "O(V)", "O(E)"]),
             ("The BFS traversal of a rooted tree is its", "level order", ["inorder", "preorder", "postorder"])]
    q, a, w = r.choice(items)
    return mcq(r, q, a, w, "Standard BFS facts.")


family("Breadth-First Search", "BFS traversal", [t_bfs_order, t_bfs_dist, t_bfs_cnt, t_bfs_facts], n=70, diff="medium")


def t_dfs_order(r):
    return order_q(r, "dfs")


def t_dfs_times(r):
    n, edges, adjl = rand_graph(r, rr(r, 5, 7))
    seen, t, d, f = set(), [0], {}, {}

    def go(u):
        seen.add(u)
        t[0] += 1
        d[u] = t[0]
        for v in adjl[u]:
            if v not in seen:
                go(v)
        t[0] += 1
        f[u] = t[0]
    go(0)
    v = r.choice([x for x in d])
    which = r.choice(["d", "f"])
    return nat(r, "An undirected graph has the edges %s. DFS starts at A, visits neighbours in alphabetical order and uses one clock that increases by 1 at every discovery and every finish. What is the %s time of %s?" % (gtext(edges), "discovery" if which == "d" else "finish", LABELS[v]),
               (d if which == "d" else f)[v], "Run DFS and count clock ticks.")


def t_dfs_edges(r):
    n, edges, adjl = rand_graph(r, rr(r, 5, 7), True, rr(r, 2, 4))
    color, kinds = {}, {"tree": 0, "back": 0, "forward": 0, "cross": 0}
    d, t = {}, [0]
    fin = set()

    def go(u):
        color[u] = 1
        t[0] += 1
        d[u] = t[0]
        for v in adjl[u]:
            if v not in color:
                kinds["tree"] += 1
                go(v)
            elif color[v] == 1:
                kinds["back"] += 1
            elif d[v] > d[u]:
                kinds["forward"] += 1
            else:
                kinds["cross"] += 1
        color[u] = 2
    for u in range(n):
        if u not in color:
            go(u)
    k = r.choice(["back", "tree", "cross", "forward"])
    return nat(r, "A directed graph has the edges %s. DFS starts at A and, when stuck, restarts at the next unvisited vertex in alphabetical order, visiting neighbours alphabetically. How many %s edges does it find?" % (gtext(edges, True), k), kinds[k], "Classify each edge by the colour of its head when it is examined.")


def t_dfs_cyc(r):
    n, edges, adjl = rand_graph(r, rr(r, 5, 7), True, rr(r, 0, 3))
    color, back = {}, [0]

    def go(u):
        color[u] = 1
        for v in adjl[u]:
            if v not in color:
                go(v)
            elif color[v] == 1:
                back[0] += 1
        color[u] = 2
    for u in range(n):
        if u not in color:
            go(u)
    ans = "yes" if back[0] else "no"
    return mcq(r, "Does the directed graph with the edges %s contain a directed cycle?" % gtext(edges, True), ans, ["no" if ans == "yes" else "yes", "only if it is connected", "cannot be decided"], "A directed graph has a cycle exactly when DFS finds a back edge.")


family("Depth-First Search", "DFS traversal", [t_dfs_order, t_dfs_times, t_dfs_edges, t_dfs_cyc], n=70, diff="medium", marks=2)

# ============================================================ 7.2 Prim / 7.3 Kruskal / 7.4 Dijkstra / 7.5 Floyd
def wgraph(r, n=None):
    n = n or rr(r, 5, 7)
    ws = r.sample(range(1, 40), 3 * n)
    edges, k = {}, 0
    for i in range(1, n):
        j = rr(r, 0, i - 1)
        edges[(j, i)] = ws[k]
        k += 1
    for _ in range(rr(r, n - 2, n + 1)):
        a, b = sorted(r.sample(range(n), 2))
        if (a, b) not in edges:
            edges[(a, b)] = ws[k]
            k += 1
    return n, [(a, b, w) for (a, b), w in sorted(edges.items())]


def wtext(edges):
    return ", ".join("%s-%s %d" % (LABELS[a], LABELS[b], w) for a, b, w in edges)


def mst_kruskal(n, edges):
    par = list(range(n))

    def f(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x
    out = []
    for a, b, w in sorted(edges, key=lambda e: e[2]):
        if f(a) != f(b):
            par[f(a)] = f(b)
            out.append((a, b, w))
    return out


def mst_prim(n, edges, s=0):
    g = {i: [] for i in range(n)}
    for a, b, w in edges:
        g[a].append((b, w))
        g[b].append((a, w))
    seen, h, picked = set(), [(0, s, -1)], []
    while h:
        w, u, p = heapq.heappop(h)
        if u in seen:
            continue
        seen.add(u)
        if p >= 0:
            picked.append((p, u, w))
        for v, x in g[u]:
            if v not in seen:
                heapq.heappush(h, (x, v, u))
    return picked


def t_mst_w(r):
    n, edges = wgraph(r)
    return nat(r, "A weighted undirected graph has the edges %s. What is the weight of its minimum spanning tree?" % wtext(edges), sum(w for _, _, w in mst_kruskal(n, edges)), "Run Kruskal: sort the edges and skip those that close a cycle.")


def t_prim_order(r):
    n, edges = wgraph(r)
    p = mst_prim(n, edges)
    k = rr(r, 2, len(p))
    return mcq(r, "A weighted undirected graph has the edges %s. Prim's algorithm starts at A. Which vertex is added to the tree at step %d (the start vertex is step 1)?" % (wtext(edges), k + 1) if False else "A weighted undirected graph has the edges %s. Prim's algorithm starts at A. Which vertex is the %s to join the tree after A?" % (wtext(edges), ["first", "second", "third", "fourth", "fifth", "sixth"][k - 1]),
               LABELS[p[k - 1][1]], [LABELS[x] for x in range(n) if x != p[k - 1][1] and x != 0][:3], "Always add the cheapest edge leaving the current tree.")


def t_prim_edge(r):
    n, edges = wgraph(r)
    p = mst_prim(n, edges)
    k = rr(r, 1, len(p))
    return nat(r, "A weighted undirected graph has the edges %s. Prim's algorithm starts at A. What is the weight of the edge added in step %d (step 1 adds the first edge)?" % (wtext(edges), k), p[k - 1][2], "Always add the cheapest edge leaving the current tree.")


family("Prim's Algorithm", "Prim trace", [t_prim_edge, t_prim_order, t_mst_w], n=70, diff="medium", marks=2)


def t_kr_edge(r):
    n, edges = wgraph(r)
    m = mst_kruskal(n, edges)
    k = rr(r, 1, len(m))
    return nat(r, "A weighted undirected graph has the edges %s. Kruskal's algorithm picks edges in order of weight, skipping those that form a cycle. What is the weight of the %s edge it adds?" % (wtext(edges), ["first", "second", "third", "fourth", "fifth", "sixth"][k - 1]), m[k - 1][2], "Sort and use union-find.")


def t_kr_skip(r):
    n, edges = wgraph(r)
    par = list(range(n))

    def f(x):
        while par[x] != x:
            x = par[x]
        return x
    rej, picked = 0, 0
    for a, b, w in sorted(edges, key=lambda e: e[2]):
        if picked == n - 1:
            break
        if f(a) != f(b):
            par[f(a)] = f(b)
            picked += 1
        else:
            rej += 1
    return nat(r, "A weighted undirected graph has the edges %s. Kruskal's algorithm examines edges in increasing order of weight and stops when the tree is complete. How many examined edges are rejected because they would form a cycle?" % wtext(edges), rej, "Count the edges skipped before the tree has V - 1 edges.")


def t_mst_facts(r):
    items = [("If all edge weights are distinct, the minimum spanning tree is", "unique", ["not unique", "a path", "empty"]), ("Kruskal's algorithm uses which structure to test for cycles?", "disjoint sets (union-find)", ["a heap", "a stack", "a queue"]),
             ("Kruskal's running time with sorting is", "O(E log V)", ["O(V)", "O(V^3)", "O(E^2)"]), ("Prim's algorithm with a binary heap runs in", "O(E log V)", ["O(V^3)", "O(V)", "O(E^2)"]),
             ("Prim's algorithm with an adjacency matrix runs in", "O(V^2)", ["O(V log V)", "O(E)", "O(V^3)"]), ("A spanning tree of a connected graph with V vertices has how many edges?", "V - 1", ["V", "V + 1", "E"])]
    q, a, w = r.choice(items)
    return mcq(r, q, a, w, "Standard MST facts.")


family("Kruskal's Algorithm", "Kruskal trace", [t_kr_edge, t_kr_skip, t_mst_facts], n=70, diff="medium", marks=2)


def dijk(n, edges, directed=False):
    g = {i: [] for i in range(n)}
    for a, b, w in edges:
        g[a].append((b, w))
        if not directed:
            g[b].append((a, w))
    d, h = {0: 0}, [(0, 0)]
    while h:
        du, u = heapq.heappop(h)
        if du > d[u]:
            continue
        for v, w in g[u]:
            if du + w < d.get(v, 10 ** 9):
                d[v] = du + w
                heapq.heappush(h, (d[v], v))
    return d


def t_dij(r):
    n, edges = wgraph(r)
    d = dijk(n, edges)
    t = r.choice([k for k in d if k])
    return nat(r, "A weighted undirected graph has the edges %s. What is the shortest distance from A to %s?" % (wtext(edges), LABELS[t]), d[t], "Run Dijkstra from A.")


def t_dij_order(r):
    n, edges = wgraph(r)
    d = dijk(n, edges)
    order = sorted(d, key=lambda k: (d[k], k))
    k = rr(r, 1, len(order) - 1)
    return mcq(r, "A weighted undirected graph has the edges %s. Dijkstra's algorithm runs from A. Which vertex is settled number %d (A is settled first)?" % (wtext(edges), k + 1), LABELS[order[k]], [LABELS[x] for x in order if x != order[k] and x != 0][:3], "Vertices are settled in order of final distance.")


def t_sssp_facts(r):
    items = [("Dijkstra's algorithm requires edge weights to be", "non-negative", ["integers only", "distinct", "positive and even"]), ("Bellman-Ford runs in", "O(VE)", ["O(V + E)", "O(E log V)", "O(V^3)"]),
             ("How many passes over all edges does Bellman-Ford need before it can stop on V vertices?", "V - 1", ["V", "E", "log V"]), ("Shortest paths on a DAG can be found in", "O(V + E)", ["O(VE)", "O(V^2)", "O(E log V)"]),
             ("A negative cycle reachable from the source makes shortest paths", "undefined", ["longer", "unique", "faster to compute"]), ("The operation d[v] = min(d[v], d[u] + w) is called", "relaxation", ["contraction", "rotation", "hashing"])]
    q, a, w = r.choice(items)
    return mcq(r, q, a, w, "Standard shortest-path facts.")


def t_bf(r):
    n = rr(r, 5, 9)
    vals = [rr(r, 1, 9) for _ in range(n - 1)]
    return nat(r, "A path of %d vertices has directed edges with weights %s from the first vertex to the last. What is the shortest distance from the first vertex to the last?" % (n, vals), sum(vals), "On a path the distance is the sum of the weights.")


family("Single-Source Shortest Paths", "Dijkstra trace", [t_dij, t_dij_order], n=60, diff="medium", marks=2)
family("Single-Source Shortest Paths", "Shortest paths", [t_sssp_facts, t_bf, t_dij], n=60, diff="medium")


def floyd(n, edges):
    INF = 10 ** 9
    D = [[0 if i == j else INF for j in range(n)] for i in range(n)]
    for a, b, w in edges:
        D[a][b] = w
    for k in range(n):
        for i in range(n):
            for j in range(n):
                D[i][j] = min(D[i][j], D[i][k] + D[k][j])
    return D


def t_fw(r):
    n = rr(r, 4, 5)
    edges = {}
    for _ in range(rr(r, n + 2, n + 5)):
        a, b = r.sample(range(n), 2)
        edges[(a, b)] = rr(r, 1, 20)
    el = [(a, b, w) for (a, b), w in sorted(edges.items())]
    D = floyd(n, el)
    cand = [(i, j) for i in range(n) for j in range(n) if i != j and D[i][j] < 10 ** 8]
    if not cand:
        return t_fw(r)
    i, j = r.choice(cand)
    return nat(r, "A directed graph on vertices 1..%d has the edges (from, to, weight) %s. What is the shortest distance from %d to %d?" % (n, ", ".join("(%d,%d,%d)" % (a + 1, b + 1, w) for a, b, w in el), i + 1, j + 1), D[i][j], "Floyd-Warshall gives all pairs.")


def t_fw_cnt(r):
    n = rr(r, 4, 5)
    edges = {}
    for _ in range(rr(r, n + 2, n + 5)):
        a, b = r.sample(range(n), 2)
        edges[(a, b)] = rr(r, 1, 20)
    el = [(a, b, w) for (a, b), w in sorted(edges.items())]
    D = floyd(n, el)
    cnt = sum(1 for i in range(n) for j in range(n) if i != j and D[i][j] < 10 ** 8)
    return nat(r, "A directed graph on vertices 1..%d has the edges (from, to, weight) %s. For how many ordered pairs (i, j) with i different from j does a path from i to j exist?" % (n, ", ".join("(%d,%d,%d)" % (a + 1, b + 1, w) for a, b, w in el), ), cnt, "Count the finite entries off the diagonal of the final matrix.")


def t_fw_facts(r):
    n = rr(r, 5, 60)
    kind = r.choice(["ops", "mem"])
    if kind == "ops":
        return nat(r, "How many (i, j, k) triples does Floyd-Warshall examine on %d vertices?" % n, n ** 3, "Three nested loops.")
    return nat(r, "Floyd-Warshall stores one n x n matrix. How many matrix cells does it need for n = %d?" % n, n * n, "n squared cells.")


family("All-Pairs Shortest Paths", "Floyd-Warshall", [t_fw, t_fw_cnt, t_fw_facts], n=60, diff="medium", marks=2)

# ============================================================ 8.1 Backtracking, 8.2 Bounds, 8.5 string matching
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


def t_queens(r):
    n = rr(r, 4, 8)
    return nat(r, "How many distinct ways can %d queens be placed on a %d x %d board so that no two attack each other?" % (n, n, n), queens(n), "Count the solutions of the n-queens problem.")


def t_subsets(r):
    a = sorted(r.sample(range(2, 20), rr(r, 6, 8)))
    t = rr(r, 10, 40)
    n = sum(1 for m in range(1 << len(a)) if sum(x for i, x in enumerate(a) if m >> i & 1) == t)
    return nat(r, "How many subsets of %s add up to exactly %d?" % (a, t), n, "Enumerate subsets, pruning when the sum exceeds the target.")


def t_colour(r):
    n = rr(r, 3, 6)
    kind = r.choice(["path", "cycle", "complete"])
    m = rr(r, 2, 4)
    if kind == "path":
        return nat(r, "In how many ways can a path of %d vertices be properly coloured with %d colours (adjacent vertices differ)?" % (n, m), m * (m - 1) ** (n - 1), "First vertex m choices, each next m - 1.")
    if kind == "cycle":
        n = rr(r, 3, 6)
        return nat(r, "In how many ways can a cycle of %d vertices be properly coloured with %d colours?" % (n, m), (m - 1) ** n + (-1) ** n * (m - 1), "The chromatic polynomial of a cycle is (m - 1)^n + (-1)^n (m - 1).")
    n = rr(r, 3, 5)
    m = rr(r, n, n + 2)
    return nat(r, "In how many ways can the complete graph K%d be properly coloured with %d colours?" % (n, m), math.perm(m, n), "Every vertex needs a different colour: m(m - 1)...(m - n + 1).")


def t_bt_facts(r):
    items = [("Backtracking explores the state-space tree", "depth first", ["breadth first", "randomly", "by weight"]), ("Abandoning a partial solution that already violates a constraint is called", "pruning", ["hashing", "relaxation", "rotation"]),
             ("The worst-case time of backtracking for subset sum on n items is", "O(2^n)", ["O(n)", "O(n^2)", "O(n log n)"]), ("The full search tree for n-queens placing one queen per row has how many leaves before pruning?", "n^n", ["n", "2^n", "n log n"])]
    q, a, w = r.choice(items)
    return mcq(r, q, a, w, "Backtracking basics.")


family("Backtracking", "Backtracking counts", [t_queens, t_subsets, t_colour, t_bt_facts], n=50, diff="medium")


def frac_knap(items, cap):
    from fractions import Fraction
    v = Fraction(0)
    for val, w in sorted(items, key=lambda x: Fraction(x[0], x[1]), reverse=True):
        t = min(w, cap)
        v += Fraction(val, w) * t
        cap -= t
    return v


def t_bound(r):
    n = rr(r, 4, 6)
    items = [(rr(r, 5, 60), rr(r, 2, 15)) for _ in range(n)]
    cap = rr(r, 10, 30)
    v = frac_knap(items, cap)
    return nat(r, "Capacity %d; items (value, weight) = %s. What is the fractional-knapsack upper bound at the root of the branch-and-bound tree (the integer part)?" % (cap, items), int(v), "Take items by decreasing value per weight, splitting the last one.")


def knap01(items, cap):
    best = [0] * (cap + 1)
    for v, w in items:
        for c in range(cap, w - 1, -1):
            best[c] = max(best[c], best[c - w] + v)
    return best[cap]


def t_bound_gap(r):
    items = [(rr(r, 5, 60), rr(r, 2, 15)) for _ in range(rr(r, 4, 6))]
    cap = rr(r, 10, 30)
    return nat(r, "Capacity %d; items (value, weight) = %s. What is the optimal 0/1 knapsack value?" % (cap, items), knap01(items, cap), "Exact optimum by dynamic programming; the branch-and-bound search reaches the same value.")


def t_prune(r):
    inc, b = rr(r, 20, 90), rr(r, 20, 90)
    return mcq(r, "In a maximisation branch-and-bound search the incumbent value is %d. A node has the upper bound %d. What does the search do with the node?" % (inc, b), "expand it" if b > inc else "prune it", ["prune it" if b > inc else "expand it", "stop the whole search", "set the incumbent to the bound"], "A node is pruned when its bound cannot beat the incumbent.")


def tsp_cost(d):
    n = len(d)
    return min(sum(d[a][b] for a, b in zip((0,) + pm, pm + (0,))) for pm in permutations(range(1, n)))


def t_tsp(r):
    n = rr(r, 4, 5)
    d = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            d[i][j] = d[j][i] = rr(r, 3, 30)
    return nat(r, "The distance matrix of %d cities (symmetric) is %s. What is the cost of the cheapest round trip visiting every city once?" % (n, d), tsp_cost(d), "Compare all tours (the branch-and-bound search finds the same minimum).")


family("Branch and Bound", "Bounds", [t_bound, t_bound_gap, t_prune, t_tsp], n=60, diff="medium", marks=2)


def pi_table(p):
    f = [0] * len(p)
    k = 0
    for i in range(1, len(p)):
        while k and p[i] != p[k]:
            k = f[k - 1]
        if p[i] == p[k]:
            k += 1
        f[i] = k
    return f


def rpat(r):
    m = rr(r, 6, 9)
    base = "".join(r.choice("ab") for _ in range(rr(r, 2, 3)))
    p = (base * 4)[:m]
    if r.random() < 0.5:
        p = "".join(r.choice("abc") for _ in range(m))
    return p


def t_pi(r):
    p = rpat(r)
    t = pi_table(p)
    k = rr(r, 0, len(p) - 1)
    if r.random() < 0.5:
        return nat(r, "What is the value at index %d (counting from 0) of the KMP prefix table (failure function) of the pattern %s?" % (k, p), t[k], "Longest proper prefix of P[0..i] that is also a suffix.")
    return nat(r, "What is the sum of all entries of the KMP prefix table of the pattern %s?" % p, sum(t), "Build the table entry by entry.")


def naive_cmps(t, p):
    c = 0
    for i in range(len(t) - len(p) + 1):
        for j in range(len(p)):
            c += 1
            if t[i + j] != p[j]:
                break
    return c


def t_naive(r):
    n, m = rr(r, 8, 16), rr(r, 2, 4)
    kind = r.choice(["rand", "worst"])
    if kind == "worst":
        t, p = "a" * n, "a" * (m - 1) + "b"
    else:
        t = "".join(r.choice("ab") for _ in range(n))
        p = "".join(r.choice("ab") for _ in range(m))
    return nat(r, "The naive string-matching algorithm searches for %s in %s, comparing characters left to right and moving to the next shift at the first mismatch. How many character comparisons are made in total over all shifts?" % (p, t), naive_cmps(t, p), "Count comparisons shift by shift.")


def t_match_facts(r):
    n, m = rr(r, 20, 500), rr(r, 3, 15)
    kind = r.choice(["shifts", "kmp", "fact"])
    if kind == "shifts":
        return nat(r, "How many shifts does a text of %d characters allow for a pattern of %d characters?" % (n, m), n - m + 1, "Shifts run from 0 to n - m.")
    if kind == "kmp":
        return nat(r, "KMP builds a prefix table of the pattern in O(m) and matches in O(n). For n = %d and m = %d, what is n + m?" % (n, m), n + m, "Total work is n + m.")
    items = [("The worst-case time of the naive matching algorithm is", "O(nm)", ["O(n + m)", "O(n)", "O(m)"]), ("The worst-case time of Rabin-Karp is", "O(nm)", ["O(n + m)", "O(n)", "O(log n)"]),
             ("KMP never moves the pointer in the", "text backwards", ["pattern forwards", "table backwards", "hash forwards"])]
    q, a, w = r.choice(items)
    return mcq(r, q, a, w, "String matching facts.")


family("String Matching Algorithms", "Prefix table", [t_pi], n=50, diff="medium")
family("String Matching Algorithms", "Matching cost", [t_naive, t_match_facts], n=50, diff="medium")


# ============================================================ extra depth for thin topics
def t_topo_count(r):
    n = rr(r, 3, 6)
    ed = set()
    for _ in range(rr(r, 2, n + 1)):
        a, b = sorted(r.sample(range(n), 2))
        ed.add((a, b))
    ed = sorted(ed)
    cnt = 0
    for pm in permutations(range(n)):
        pos = {v: i for i, v in enumerate(pm)}
        if all(pos[a] < pos[b] for a, b in ed):
            cnt += 1
    return nat(r, "A DAG on the vertices %s has the edges %s. How many topological orders does it have?" % (", ".join(LABELS[:n]), gtext(ed, True)), cnt, "Count the permutations in which every edge goes forward.")


def t_topo_kahn(r):
    n = rr(r, 5, 7)
    ed = set()
    for _ in range(rr(r, n, n + 3)):
        a, b = sorted(r.sample(range(n), 2))
        ed.add((a, b))
    ed = sorted(ed)
    indeg = [0] * n
    for a, b in ed:
        indeg[b] += 1
    out = []
    while len(out) < n:
        u = min(x for x in range(n) if indeg[x] == 0 and x not in out)
        out.append(u)
        for a, b in ed:
            if a == u:
                indeg[b] -= 1
    k = rr(r, 1, n)
    return mcq(r, "A DAG has the edges %s. Kahn's algorithm always removes the alphabetically smallest vertex of in-degree 0. Which vertex is removed in step %d?" % (gtext(ed, True), k), LABELS[out[k - 1]], [LABELS[x] for x in range(n) if x != out[k - 1]][:3], "Remove a source, update in-degrees, repeat.")


def t_topo_facts(r):
    items = [("A topological order exists for a directed graph exactly when it", "has no directed cycle", ["is connected", "is a tree", "is bipartite"]), ("Topological sorting by DFS outputs the vertices in", "reverse finishing order", ["discovery order", "alphabetical order", "BFS order"]),
             ("Topological sorting takes", "O(V + E)", ["O(V)", "O(V^2)", "O(E log V)"]), ("The longest path in a DAG can be found in", "O(V + E)", ["O(VE)", "O(V^3)", "NP-hard time"]),
             ("A DAG on n vertices with no edges has how many topological orders?", "n!", ["1", "n", "2^n"])]
    q, a, w = r.choice(items)
    return mcq(r, q, a, w, "Topological sorting facts.")


family("Topological Sorting", "Topological order", [t_topo_count, t_topo_kahn, t_topo_facts], n=60, diff="medium")


def t_adv_dp(r):
    items = [("The problem has overlapping subproblems and optimal substructure.", "dynamic programming"), ("Independent subproblems of half size are combined cheaply.", "divide and conquer"),
             ("A locally best choice can be proved safe by an exchange argument.", "greedy"), ("0/1 knapsack with integer weights.", "dynamic programming"), ("Merging two sorted halves.", "divide and conquer"),
             ("Fractional knapsack.", "greedy"), ("Longest common subsequence.", "dynamic programming"), ("Huffman coding.", "greedy"), ("Binary search.", "divide and conquer"), ("Edit distance between two strings.", "dynamic programming"),
             ("Activity selection.", "greedy"), ("Counting the ways to climb n stairs taking 1 or 2 steps.", "dynamic programming")]
    p, a = r.choice(items)
    return mcq(r, "Which method fits best? %s" % p, a, [x for x in ["greedy", "dynamic programming", "divide and conquer", "backtracking"] if x != a][:3], "Match the problem structure to the method.")


def t_adv_calc(r):
    k = r.choice(["stairs", "grid", "coin"])
    if k == "stairs":
        n = rr(r, 4, 20)
        a, b = 1, 2
        for _ in range(n - 1):
            a, b = b, a + b
        return nat(r, "In how many ways can a person climb %d stairs taking 1 or 2 steps at a time?" % n, b if n > 1 else 1, "The count follows the Fibonacci recurrence W(n) = W(n - 1) + W(n - 2).")
    if k == "grid":
        m, n = rr(r, 2, 8), rr(r, 2, 8)
        return nat(r, "A robot moves only right or down from the top-left to the bottom-right cell of a %d x %d grid. How many different paths exist?" % (m, n), math.comb(m + n - 2, m - 1), "Choose which of the m + n - 2 moves go down.")
    coins = r.choice([[1, 2, 5], [1, 3, 4], [2, 3, 5], [1, 5, 10]])
    amt = rr(r, 5, 25)
    ways = [1] + [0] * amt
    for c in coins:
        for x in range(c, amt + 1):
            ways[x] += ways[x - c]
    return nat(r, "In how many ways can the amount %d be paid with coins %s (unlimited supply, order does not matter)?" % (amt, coins), ways[amt], "Coin-change counting DP over the coins.")


family("Advanced DP Analysis", "Choosing DP, greedy or D&C", [t_adv_dp, t_adv_calc], n=60, diff="medium", marks=2)


def t_more_bt(r):
    n = rr(r, 4, 9)
    kind = r.choice(["perm", "sub", "tree"])
    if kind == "perm":
        return nat(r, "Backtracking generates all permutations of %d distinct items. How many complete permutations (leaves) does it produce?" % n, math.factorial(n), "n! leaves.")
    if kind == "sub":
        return nat(r, "Backtracking lists every subset of %d items by deciding in or out for each. How many leaves does the decision tree have?" % n, 2 ** n, "Two choices per item.")
    return nat(r, "A complete state-space tree for placing %d items in order has two children per internal node. How many nodes does it have in total (2^(n + 1) - 1)?" % n, 2 ** (n + 1) - 1, "Sum of 2^i for i from 0 to n.")


family("Backtracking", "Backtracking counts", [t_more_bt], n=40, diff="easy")


def t_more_gs(r):
    items = [(rr(r, 2, 9), rr(r, 2, 9)) for _ in range(rr(r, 3, 5))]
    cap = rr(r, 8, 20)
    gv, w = 0, 0
    for v, wt in sorted(items, key=lambda x: x[0] / x[1], reverse=True):
        if w + wt <= cap:
            gv += v
            w += wt
    return nat(r, "Capacity %d; items (value, weight) = %s. The greedy method takes whole items in decreasing value-per-weight order, skipping any that does not fit. What total value does it collect?" % (cap, items), gv, "Follow the ratio order and keep items that fit.")


family("Greedy Strategy", "Concepts", [t_more_gs], n=40, diff="medium")


def t_more_cc(r):
    items = [("Is 2-SAT in P?", "yes", ["no, it is NP-complete", "no, it is undecidable", "unknown"]), ("Is 3-SAT NP-complete?", "yes", ["no, it is in P", "no, it is undecidable", "unknown"]),
             ("Is the halting problem in NP?", "no", ["yes", "yes, it is NP-complete", "unknown"]), ("Is every problem in P also in NP?", "yes", ["no", "only decision problems on graphs", "unknown"]),
             ("Is shortest path in a graph with non-negative weights in P?", "yes", ["no", "unknown", "only for trees"]), ("Is the Hamiltonian cycle problem NP-complete?", "yes", ["no, it is in P", "no, it is undecidable", "unknown"])]
    q, a, w = r.choice(items)
    return mcq(r, q, a, w, "Standard complexity classifications.")


family("Computational Complexity", "Concepts", [t_more_cc, t_brute], n=40, diff="easy")
