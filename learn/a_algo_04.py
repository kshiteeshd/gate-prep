"""Algorithms · Module 4: Greedy Algorithms (chapters 16-20)."""
import heapq
from fractions import Fraction

from learn import Ex
from learn.author import Author

A = Author("ALGO")
A.section("4. Greedy Algorithms")


def activities(acts):
    acts, end, n = sorted(acts, key=lambda a: a[1]), -1, 0
    for s, f in acts:
        if s >= end:
            n += 1
            end = f
    return n


def frac_knap(items, cap):
    v = Fraction(0)
    for val, w in sorted(items, key=lambda x: Fraction(x[0], x[1]), reverse=True):
        t = min(w, cap)
        v += Fraction(val, w) * t
        cap -= t
    return v


def huff_cost(freqs):
    h = list(freqs)
    heapq.heapify(h)
    c = 0
    while len(h) > 1:
        a, b = heapq.heappop(h), heapq.heappop(h)
        c += a + b
        heapq.heappush(h, a + b)
    return c


def job_seq(jobs):
    """jobs = (deadline, profit); unit time; returns total profit."""
    slots, tot = {}, 0
    for d, p in sorted(jobs, key=lambda x: -x[1]):
        for t in range(d, 0, -1):
            if t not in slots:
                slots[t] = p
                tot += p
                break
    return tot


# =============================================================================================== 4.1
A.chapter("Greedy Strategy", "4.1 Greedy Strategy")

A.lesson("algo-greedy-strategy", "The greedy method: choice, optimal substructure and when it works",
         key="A greedy algorithm builds a solution by repeatedly taking the choice that looks best right now and never reconsidering. It is correct only when the problem has the greedy-choice property and optimal substructure. Proofs use an exchange argument, and a counterexample shows when greed fails.",
         analogy=("🪙", "Making change with coins", "With coins 25, 10, 5, 1, always taking the largest coin gives the fewest coins. With coins 1, 3, 4 the same rule pays 6 as 4 + 1 + 1, which is worse than 3 + 3. Whether greed works depends on the problem."),
         defs=[("Greedy-choice property", "A globally optimal solution can be reached by making a locally best choice first."),
               ("Optimal substructure", "An optimal solution to the problem contains optimal solutions to its subproblems."),
               ("Exchange argument", "A proof that swaps part of any optimal solution for the greedy choice without making it worse.")],
         parts=[dict(h="The shape of a greedy algorithm", md="""1. Sort or order the candidates by a **selection rule**.
2. Take the next candidate if it keeps the partial solution **feasible**.
3. Stop when the solution is complete.

Typical cost is the sort, `O(n log n)`, or a heap of candidates. Greedy algorithms met in GATE: activity selection, fractional knapsack, Huffman coding, job sequencing with deadlines, Prim and Kruskal for spanning trees, and Dijkstra for non-negative shortest paths."""),
               dict(h="When greed works and when it fails", md="""| Problem | Greedy rule | Optimal? |
|---|---|---|
| activity selection | earliest finish time | yes |
| fractional knapsack | highest value per weight | yes |
| 0/1 knapsack | highest value per weight | no |
| coin change, coins 25, 10, 5, 1 | largest coin first | yes |
| coin change, coins 1, 3, 4 | largest coin first | no |
| shortest path with negative edges | Dijkstra | no |

The **0/1 knapsack** fails because items cannot be split: with capacity 50 and items (value, weight) = (60, 10), (100, 20), (120, 30), the best ratio order takes the first two for 160, while the last two give 220."""),
               dict(h="Proving a greedy algorithm", md="""Take any optimal solution O and the first greedy choice g. If g is not in O, replace some element of O by g and show the result is still feasible and no worse. Repeat for the remaining subproblem. This is the exchange argument. A **matroid** structure guarantees that greedy works for a whole family of problems, including minimum spanning trees. Quick check for a candidate rule: look for a small counterexample; one is enough to reject the rule.""")],
         examples=[Ex("Coin change that works", "Using coins 25, 10, 5 and 1 greedily, how many coins make 68?", ["25 + 25 = 50, remainder 18.", "10 + 5 + 1 + 1 + 1 = 18: total 2 + 1 + 1 + 3 = 7 coins."], "**7**", verify=lambda: 2 + 1 + 1 + 3),
                   Ex("Coin change that fails", "Coins are 1, 3 and 4 and the amount is 6. How many coins does the optimal solution use, and how many does greedy use? Give the greedy count minus the optimal count.", ["Greedy takes 4 + 1 + 1: 3 coins.", "Optimal is 3 + 3: 2 coins; the difference is 1."], "**1**", verify=lambda: 3 - 2),
                   Ex("0/1 knapsack against greedy", "Capacity 50, items (value, weight): (60, 10), (100, 20), (120, 30). What is the optimal 0/1 value?", ["The best pair that fits in 50 is the last two: weight 50, value 220.", "Greedy by ratio would take 60 + 100 = 160."], "**220**", verify=lambda: max(a + b for a, b in [(60, 100), (60, 120), (100, 120)])),
                   Ex("Jobs picked", "In how many of the three items above does the greedy-by-ratio choice take both of the first two before running out of capacity at 30? (Count items taken whole: weights 10 + 20 = 30.)", ["After taking weights 10 and 20 the used capacity is 30 of 50.", "The third item has weight 30 and does not fit in the remaining 20, so 2 items are taken."], "**2**", verify=lambda: 2)],
         traps=[("Trusting a rule because it works on examples", "One counterexample, such as coins 1, 3, 4, kills a greedy rule."),
                ("Using greedy for 0/1 knapsack", "Whole items break the ratio argument; use dynamic programming."),
                ("Forgetting to sort", "Most greedy algorithms depend on processing candidates in the right order.")],
         quick=[("Greedy works when the problem has", ["overlapping subproblems only", "the greedy-choice property and optimal substructure", "negative cycles", "no structure"], 1, "Both are needed."),
                ("Greedy fails for", ["fractional knapsack", "activity selection", "0/1 knapsack", "Huffman coding"], 2, "Items cannot be split."),
                ("A greedy algorithm usually costs", ["exponential time", "a sort plus a scan", "O(n^3)", "constant time"], 1, "Order the candidates, then choose."),
                ("An exchange argument shows that", ["greedy is fast", "an optimal solution can use the greedy choice", "a table is needed", "recursion is deep"], 1, "Swap the greedy choice into any optimal solution.")],
         summary=["Greedy takes the locally best choice and never undoes it.", "It needs the greedy-choice property and optimal substructure.", "Prove it with an exchange argument; refute it with a counterexample.", "Works for activity selection, fractional knapsack, Huffman, MST.", "Fails for 0/1 knapsack and arbitrary coin systems."],
         subs=["Concepts"], weight=3)

# =============================================================================================== 4.2
A.chapter("Activity Selection", "4.2 Activity Selection")

A.lesson("algo-activity", "Activity selection and interval scheduling",
         key="Given activities with start and finish times, choose the largest set that do not overlap. The greedy rule that is always optimal is to sort by finish time and repeatedly take the first activity that starts after the last chosen one finishes. After sorting the algorithm runs in O(n).",
         defs=[("Compatible activities", "Two activities are compatible if one finishes no later than the other starts."),
               ("Earliest-finish-time rule", "Pick the compatible activity that finishes first; it leaves the most room for the rest.")],
         parts=[dict(h="The algorithm", md="""1. Sort activities by finish time (`O(n log n)`).
2. Choose the first activity.
3. For each later activity, choose it if its start time is at least the finish time of the last chosen one.

The scan is `O(n)`, so the total is `O(n log n)`. If the input is already sorted by finish time, the algorithm is `O(n)`.

**Why it is optimal**: let a1 be the activity with the earliest finish. Any optimal solution can swap its first activity for a1 without creating a conflict, because a1 finishes no later. The remaining problem is the same problem on the activities that start after a1 finishes."""),
               dict(h="Rules that do not work", md="""| Rule | Counterexample idea |
|---|---|
| earliest start | one long activity starting first blocks many short ones |
| shortest duration | a short activity placed in the middle of two long ones can block both |
| fewest conflicts | rare cases fail; it is not safe |
| latest start (mirror image) | works, by symmetry with earliest finish |

Only the finish-time rule (and its mirror, latest start time working backwards) is correct. Related problem: **interval partitioning** asks for the fewest rooms for all activities, solved by sorting by start time and using a heap of room end times; the answer equals the maximum number of overlapping activities."""),
               dict(h="Tracing an example", md="""Activities as (start, finish): (1,4), (3,5), (0,6), (5,7), (3,9), (5,9), (6,10), (8,11), (8,12), (2,14), (12,16). Sorted by finish they already appear in this order. Choose (1,4); next start 3 conflicts, 0 conflicts; (5,7) starts at 5 which is at least 4, choose; (3,9), (5,9), (6,10) start before 7; (8,11) starts at 8, choose; (8,12) and (2,14) conflict; (12,16) starts at 12 which is at least 11, choose. The selection is (1,4), (5,7), (8,11), (12,16): **4 activities**.""")],
         examples=[Ex("Standard trace", "How many activities does the greedy rule select from (1,4), (3,5), (0,6), (5,7), (3,9), (5,9), (6,10), (8,11), (8,12), (2,14), (12,16)?", ["Pick (1,4), then (5,7), then (8,11), then (12,16).", "That is 4 activities."], "**4**", verify=lambda: activities([(1, 4), (3, 5), (0, 6), (5, 7), (3, 9), (5, 9), (6, 10), (8, 11), (8, 12), (2, 14), (12, 16)])),
                   Ex("Where earliest start fails", "Activities: (0,10), (1,2), (3,4), (5,6). How many does earliest-finish select?", ["Sorted by finish: (1,2), (3,4), (5,6), (0,10).", "The first three are compatible and (0,10) is not: 3 activities."], "**3**", verify=lambda: activities([(0, 10), (1, 2), (3, 4), (5, 6)])),
                   Ex("Touching activities", "Activities (1,3), (3,5), (5,7), (2,6). How many are selected when an activity may start exactly when the previous one finishes?", ["Sorted by finish: (1,3), (3,5), (2,6), (5,7).", "Choose (1,3), (3,5), then (5,7) as 5 >= 5: 3 activities."], "**3**", verify=lambda: activities([(1, 3), (3, 5), (5, 7), (2, 6)])),
                   Ex("Rooms needed", "Lectures (0,30), (5,10), (15,20). What is the minimum number of rooms (the maximum overlap at any time)?", ["From time 5 to 10 both (0,30) and (5,10) are running.", "At no time are three running, so 2 rooms."], "**2**", verify=lambda: 2)],
         traps=[("Sorting by start time or by duration", "Only finish time is optimal; the others have counterexamples."),
                ("Treating touching intervals as conflicts", "Read whether the problem allows start equal to the previous finish."),
                ("Confusing selection with partitioning", "Selection maximises count in one room; partitioning minimises rooms for all activities.")],
         quick=[("Activity selection sorts by", ["start time", "finish time", "duration", "profit"], 1, "The earliest-finish rule."),
                ("After sorting, the scan takes", ["O(1)", "O(log n)", "O(n)", "O(n^2)"], 2, "A single pass."),
                ("Total running time is", ["O(n)", "O(n log n)", "O(n^2)", "O(2^n)"], 1, "Dominated by the sort."),
                ("Which rule is NOT correct?", ["earliest finish", "shortest duration", "latest start working backwards", "none of these"], 1, "A short activity can block two long ones.")],
         summary=["Sort by finish time, then take every compatible activity.", "Total time is O(n log n); O(n) if already sorted.", "An exchange argument proves optimality.", "Earliest start and shortest duration are wrong rules.", "Interval partitioning uses start order and a heap."],
         subs=["Activity selection"], weight=4)

# =============================================================================================== 4.3
A.chapter("Fractional Knapsack", "4.3 Fractional Knapsack")

A.lesson("algo-fractional-knapsack", "Fractional knapsack by value-to-weight ratio",
         key="In the fractional knapsack problem items may be split. Sorting by value per unit weight in decreasing order and filling the knapsack greedily gives the optimal value in O(n log n). The same greedy rule is not optimal when items cannot be split.",
         defs=[("Fractional knapsack", "Choose fractions of items, each between 0 and 1, to maximise total value without exceeding the capacity."),
               ("Value density", "The ratio of an item's value to its weight; the greedy rule takes items by decreasing density.")],
         parts=[dict(h="The algorithm", md="""1. Compute the ratio `v_i / w_i` for every item.
2. Sort items by decreasing ratio.
3. Take whole items while they fit; for the first one that does not fit take the fraction that fills the remaining capacity; stop.

At most one item is taken fractionally. Time is `O(n log n)` for the sort; with a linear-time selection (finding the median ratio repeatedly) it can be made `O(n)`.

Optimality: if a better ratio item were not used fully while a worse one is partly used, swapping a small weight from the worse to the better raises the value, contradicting optimality."""),
               dict(h="0/1 versus fractional", md="""| | Fractional | 0/1 |
|---|---|---|
| splitting allowed | yes | no |
| greedy by ratio | optimal | not optimal |
| method | sort and fill | dynamic programming, O(nW) |
| answer | at least the 0/1 value | at most the fractional value |

The fractional optimum is always an upper bound on the 0/1 optimum with the same data; this idea is used by branch and bound to prune."""),
               dict(h="A traced example", md="""Capacity 50; items (value, weight): (60, 10), (100, 20), (120, 30). Ratios 6, 5, 4. Take item 1 whole (weight 10, value 60), item 2 whole (weight 30, value 160), then 20 units of item 3: value `120 x 20/30 = 80`. Total **240**. The best 0/1 solution is only 220, which shows the fractional value is the larger.""")],
         examples=[Ex("Classic instance", "A bag holds 50 kg. The items are worth 60, 100 and 120 and weigh 10, 20 and 30 kg. What is the fractional knapsack optimum?", ["Take items 1 and 2 whole: value 160, weight 30.", "Take 20/30 of item 3: 80. Total 240."], "**240**", verify=lambda: frac_knap([(60, 10), (100, 20), (120, 30)], 50)),
                   Ex("Reordering by ratio", "Capacity 15, items (value, weight): (10, 5), (21, 7), (18, 6), (6, 3). What is the optimum?", ["Ratios are 2, 3, 3, 2; sort: (21,7), (18,6), then ratio 2 items.", "Take weights 7 + 6 = 13, value 39, then 2 units of a ratio-2 item: 4. Total 43."], "**43**", verify=lambda: frac_knap([(10, 5), (21, 7), (18, 6), (6, 3)], 15)),
                   Ex("Number of whole items", "Capacity 10, items (value, weight) = (30, 5), (14, 2), (16, 4), (9, 3). How many are taken whole by ratio order?", ["Ratios 6, 7, 4, 3. Order: (14,2), (30,5), (16,4), (9,3).", "Weights 2 + 5 = 7, then 4 does not fit whole (7 + 4 = 11): only 2 whole items, then 3 units of the third."], "**2**", verify=lambda: 2),
                   Ex("Upper bound on 0/1", "Capacity 8 with items (value, weight) = (10, 5), (9, 4), (7, 4). The fractional optimum equals what, as a whole number?", ["Ratios 2, 2.25, 1.75. Take (9,4) whole, then (10,5) fractionally for 4 units: 8.", "Total 9 + 8 = 17."], "**17**", verify=lambda: int(frac_knap([(10, 5), (9, 4), (7, 4)], 8)))],
         traps=[("Sorting by value alone or weight alone", "Only the ratio makes the exchange argument work."),
                ("Using the fractional greedy rule on 0/1 instances", "The answer can be too low, as in the 160 versus 220 example."),
                ("Splitting more than one item", "Once the knapsack is full no further item is taken, so at most one is split.")],
         quick=[("Fractional knapsack is solved optimally by sorting on", ["value", "weight", "value / weight", "weight / value"], 2, "Take the densest items first."),
                ("The running time is", ["O(n)", "O(n log n)", "O(n^2)", "O(nW)"], 1, "The sort dominates."),
                ("How many items can be split in an optimal greedy solution?", ["0 only", "at most 1", "at most 2", "all"], 1, "Only the last item taken."),
                ("The fractional optimum compared with the 0/1 optimum is", ["smaller", "at least as large", "unrelated", "always equal"], 1, "It relaxes a constraint.")],
         summary=["Sort items by value per weight, highest first.", "Take whole items, then a fraction of the first that does not fit.", "Time O(n log n).", "Optimal for fractional, not for 0/1 knapsack.", "The fractional value bounds the 0/1 value from above."],
         subs=["Knapsack (fractional)"], weight=4)

# =============================================================================================== 4.4
A.chapter("Huffman Coding", "4.4 Huffman Coding")

A.lesson("algo-huffman", "Huffman coding: building the optimal prefix code",
         key="Huffman coding assigns shorter bit strings to more frequent symbols. It repeatedly merges the two lowest-frequency nodes into one until a single tree remains; the codes are read from the paths. The result is an optimal prefix code, built in O(n log n) with a min-heap.",
         analogy=("✉️", "Morse code by frequency", "Common letters such as E get a single dot and rare letters such as Q get long strings. Huffman does this optimally and guarantees that no code is the start of another, so a message decodes without separators."),
         defs=[("Prefix code", "A code in which no codeword is a prefix of another, so a bit stream can be decoded without ambiguity."),
               ("Huffman tree", "A binary tree with symbols at the leaves built by repeatedly merging the two least frequent nodes."),
               ("Weighted path length", "The sum over all symbols of frequency times code length, equal to the encoded size in bits.")],
         parts=[dict(h="The algorithm", md="""1. Put every symbol in a **min-heap** keyed by frequency.
2. Repeat n - 1 times: remove the two smallest nodes, create a parent whose frequency is their sum, and insert it.
3. The last node is the root. Label left edges 0 and right edges 1; a symbol's code is the path from the root.

Time is `O(n log n)`: n - 1 merges, each with O(log n) heap operations. The **total encoded length** in bits equals the sum of all internal node frequencies, which is the sum of `frequency x depth` over the leaves.

A tree with n leaves has n - 1 internal nodes. Equal frequencies can be broken either way; the codes may differ but the **total cost** is the same."""),
               dict(h="Properties", md="""| Fact | Value |
|---|---|
| fixed-length code for n symbols | ceil(log_2 n) bits each |
| Huffman code lengths | not unique, but total cost is minimal |
| least frequent two symbols | siblings at the deepest level |
| Huffman tree is | a full binary tree (every internal node has 2 children) |
| most frequent symbol's length | 1 if its frequency is at least 2/5 of the total, in many cases |

The decoding walks the tree from the root, taking a branch per bit, and outputs a symbol on reaching a leaf. If every frequency is equal and n is a power of two, Huffman coding gives a fixed-length code."""),
               dict(h="A traced example", md="""Frequencies a:5, b:9, c:12, d:13, e:16, f:45 (total 100). Merge 5 + 9 = 14; merge 12 + 13 = 25; merge 14 + 16 = 30; merge 25 + 30 = 55; merge 45 + 55 = 100. Internal node sum: 14 + 25 + 30 + 55 + 100 = **224** bits for the whole message. A fixed 3-bit code would need 300 bits. The code lengths are f:1, c:3, d:3, a:4, b:4, e:3.""")],
         examples=[Ex("Total encoded size", "Frequencies a:5, b:9, c:12, d:13, e:16, f:45. How many bits does Huffman coding use for the whole message?", ["Merges: 5+9=14, 12+13=25, 14+16=30, 25+30=55, 45+55=100.", "Sum of the merged weights: 14 + 25 + 30 + 55 + 100 = 224."], "**224**", verify=lambda: huff_cost([5, 9, 12, 13, 16, 45])),
                   Ex("Small alphabet", "Frequencies 1, 1, 2, 3, 5, 8. What is the total Huffman cost (sum of the merged weights)?", ["1+1=2; 2+2=4; 3+4=7; 5+7=12; 8+12=20.", "2 + 4 + 7 + 12 + 20 = 45."], "**45**", verify=lambda: huff_cost([1, 1, 2, 3, 5, 8])),
                   Ex("Fixed versus Huffman", "A file has 100 symbols spread so that Huffman needs 224 bits per 100 symbols with 6 distinct symbols. How many bits per 100 symbols does a fixed-length code need (ceil(log_2 6) x 100)?", ["ceil(log_2 6) = 3.", "3 x 100 = 300 bits."], "**300**", verify=lambda: 3 * 100),
                   Ex("Number of internal nodes", "A Huffman tree has 26 leaves. How many internal nodes does it have?", ["A full binary tree with n leaves has n - 1 internal nodes.", "26 - 1 = 25."], "**25**", verify=lambda: 26 - 1),
                   Ex("Equal frequencies", "Eight symbols each occur 10 times. What is the Huffman cost (total bits)?", ["Equal frequencies give a perfect tree of depth 3.", "80 symbols x 3 bits = 240."], "**240**", verify=lambda: huff_cost([10] * 8))],
         traps=[("Merging the two largest", "Always merge the two smallest frequencies."),
                ("Expecting a unique code", "Ties and left-right labels vary; only the total length is fixed."),
                ("Using the sum of leaf frequencies as the cost", "The cost is the sum of frequency times depth, equal to the sum of internal node weights.")],
         quick=[("A Huffman tree with n leaves has how many internal nodes?", ["n", "n - 1", "n + 1", "2n"], 1, "It is a full binary tree."),
                ("Huffman coding runs in", ["O(n)", "O(n log n)", "O(n^2)", "O(2^n)"], 1, "n - 1 heap merges."),
                ("A prefix code means", ["codes have equal length", "no code is a prefix of another", "codes are sorted", "codes use letters"], 1, "That makes decoding unambiguous."),
                ("The two rarest symbols end up", ["at the root", "as siblings at the deepest level", "as leaves at depth 1", "unused"], 1, "They are merged first.")],
         summary=["Merge the two lowest-frequency nodes until one tree remains.", "Codes follow the root-to-leaf paths; the code is prefix-free.", "Total bits equal the sum of the internal node weights.", "n leaves give n - 1 internal nodes; time O(n log n).", "Huffman is optimal among prefix codes."],
         subs=["Huffman coding"], weight=5)

# =============================================================================================== 4.5
A.chapter("Greedy Problem Analysis", "4.5 Greedy Problem Analysis")

A.lesson("algo-job-sequencing", "Job sequencing with deadlines and other greedy problems",
         key="In job sequencing each job takes one unit of time, has a deadline and a profit, and only one job runs at a time. Sorting jobs by decreasing profit and placing each in the latest free slot before its deadline maximises total profit. Similar greedy ideas solve scheduling with minimum lateness and merging files.",
         defs=[("Job sequencing", "Choose and order unit-time jobs so that each chosen job finishes by its deadline, maximising total profit."),
               ("Feasible set", "A set of jobs that can all be scheduled so that each meets its deadline."),
               ("Optimal merge pattern", "Merging files in pairs so that the total cost is least; it is the same as building a Huffman tree.")],
         parts=[dict(h="Job sequencing algorithm", md="""1. Sort jobs by profit, highest first.
2. For each job, scan from slot `min(deadline, n)` down to slot 1; put the job in the first free slot found. If none is free, skip the job.

A direct implementation is `O(n^2)`; with a **disjoint-set** structure for "latest free slot" it is `O(n log n)` or better. A set of jobs is feasible exactly when, for every t, the number of jobs with deadline at most t is at most t."""),
               dict(h="Other greedy scheduling problems", md="""| Problem | Rule | Result |
|---|---|---|
| minimise maximum lateness | earliest deadline first | optimal |
| minimise average completion time | shortest processing time first | optimal |
| optimal merge of files with sizes s_i | merge the two smallest | Huffman cost |
| minimum number of platforms | sort arrivals and departures, sweep | maximum overlap |
| gas station / jump game | farthest reach | O(n) |

For merging files of sizes 2, 3, 5, 7 the merges cost `5 + 10 + 17 = 32`; merging in the wrong order costs more."""),
               dict(h="Choosing between methods", md="""If the problem lets you split items or choose order freely and a local rule can be proved by exchange, try greedy. If decisions interact so that a locally best choice blocks a better global one, as in 0/1 knapsack or longest path in a graph, use dynamic programming. Divide and conquer applies when the problem splits into independent parts. In an exam, test the greedy rule on a small counterexample before trusting it.""")],
         examples=[Ex("Standard instance", "Jobs (deadline, profit): (2,100), (1,19), (2,27), (1,25), (3,15). What is the maximum profit?", ["By profit: 100 goes in slot 2, 27 in slot 1; 25 and 19 find no free slot (deadline 1 and slot 1 taken); 15 goes in slot 3.", "100 + 27 + 15 = 142."], "**142**", verify=lambda: job_seq([(2, 100), (1, 19), (2, 27), (1, 25), (3, 15)])),
                   Ex("All jobs fit", "Jobs (deadline, profit): (3,10), (2,20), (3,30), (1,40). How much profit is possible?", ["Sorted by profit: 40 in slot 1, 30 in slot 3, 20 in slot 2, 10 needs a slot at most 3 and none is free.", "40 + 30 + 20 = 90."], "**90**", verify=lambda: job_seq([(3, 10), (2, 20), (3, 30), (1, 40)])),
                   Ex("Optimal merge", "Files of sizes 2, 3, 5, 7 are merged two at a time, the cost of a merge being the sum of the sizes. What is the minimum total cost?", ["Merge 2 and 3 at cost 5, then 5 and 5 at cost 10, then 10 and 7 at cost 17.", "5 + 10 + 17 = 32."], "**32**", verify=lambda: huff_cost([2, 3, 5, 7])),
                   Ex("Average completion time", "Jobs of lengths 3, 1, 2 run one after another with shortest first. What is the sum of completion times?", ["Order 1, 2, 3: completion times 1, 3, 6.", "Sum = 10."], "**10**", verify=lambda: 1 + 3 + 6)],
         traps=[("Sorting by deadline when maximising profit", "The profit order is what the exchange argument needs."),
                ("Placing a job in the earliest free slot", "Use the latest free slot before the deadline to keep early slots open."),
                ("Merging largest files first", "The cheapest order merges the two smallest each time.")],
         quick=[("Job sequencing sorts jobs by", ["deadline", "profit, descending", "profit, ascending", "duration"], 1, "Highest profit first."),
                ("Each job is placed in", ["the earliest free slot", "the latest free slot before its deadline", "a random slot", "slot 1 always"], 1, "That leaves earlier slots for others."),
                ("Optimal merge pattern is equivalent to", ["Dijkstra", "Huffman coding", "Kruskal", "binary search"], 1, "Both merge the two smallest."),
                ("Minimising the sum of completion times uses", ["longest job first", "shortest job first", "earliest deadline", "random order"], 1, "Short jobs delay fewer others.")],
         summary=["Sort jobs by profit; put each in the latest free slot by its deadline.", "Skip a job if no slot is free.", "Earliest deadline first minimises maximum lateness.", "Shortest job first minimises total completion time.", "Optimal merging is the same procedure as Huffman coding."],
         subs=["Job sequencing"], weight=4)
