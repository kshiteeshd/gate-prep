"""Algorithms · Module 3: Searching, Sorting and Hashing (chapters 11-15)."""
import math

from learn import Ex
from learn.author import Author

A = Author("ALGO")
A.section("3. Searching, Sorting and Hashing")


def bubble_swaps(a):
    a, s = list(a), 0
    for i in range(len(a)):
        for j in range(len(a) - 1 - i):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                s += 1
    return s


def sel_swaps(a):
    a, s = list(a), 0
    for i in range(len(a) - 1):
        m = min(range(i, len(a)), key=lambda k: a[k])
        if m != i:
            a[i], a[m] = a[m], a[i]
            s += 1
    return s


def ins_shifts(a):
    a, s = list(a), 0
    for i in range(1, len(a)):
        k, j = a[i], i - 1
        while j >= 0 and a[j] > k:
            a[j + 1] = a[j]
            j -= 1
            s += 1
        a[j + 1] = k
    return s


def probe_slot(keys, k, m):
    t = [None] * m
    for x in keys + [k]:
        i = next((x % m + j) % m for j in range(m) if t[(x % m + j) % m] is None)
        t[i] = x
    return i


# =============================================================================================== 3.1
A.chapter("Searching Algorithms", "3.1 Searching Algorithms")

A.lesson("algo-searching", "Linear search, binary search and interpolation search",
         key="Linear search scans items one by one and works on any list in O(n). Binary search halves a sorted array each step and takes O(log n). Interpolation search guesses the position from the key's value and averages O(log log n) on uniformly spread keys but can degrade to O(n).",
         analogy=("📖", "Finding a word in a dictionary", "You never read from page one. You open near the middle, see whether your word comes before or after, and repeat. If the word starts with Z you open near the end instead: that is interpolation."),
         defs=[("Linear search", "Compare the key with each item in turn until it is found or the list ends."),
               ("Binary search", "On a sorted array, compare the key with the middle item and continue in the half that can contain it."),
               ("Interpolation search", "A variant of binary search that probes the position estimated from the key's value relative to the end values.")],
         parts=[dict(h="Costs of the three searches", md="""| Search | Needs | Best | Worst | Average |
|---|---|---|---|---|
| linear | nothing | 1 | n | (n + 1)/2 if found |
| binary | sorted, random access | 1 | floor(log_2 n) + 1 | about log_2 n |
| interpolation | sorted, uniform values | 1 | n | about log_2 log_2 n |

A **sentinel** (placing the key at the end) removes the bounds test from each linear step. For an unsuccessful binary search on n items the number of comparisons is about log_2(n + 1) rounded up, and a successful one on average needs about log_2 n - 1."""),
               dict(h="Binary search on structures", md="""The decision tree of binary search is a balanced binary tree with n nodes; its height `floor(log_2 n) + 1` is the worst-case comparison count. A search among n items has at least n + 1 outcomes (n positions plus not found), so no comparison-based search can beat `ceil(log_2(n + 1))` comparisons in the worst case. Binary search tree search is the same idea on a linked tree; it is O(log n) only if the tree is balanced.

For an unsorted array, no algorithm can do better than n comparisons in the worst case without extra structure, since the key might be anywhere."""),
               dict(h="Choosing a search", md="""Use linear search for small or unsorted data, or when you search once. Sort once and use binary search when many queries follow: the cost of sorting, O(n log n), is repaid after about log n queries. Use hashing for average O(1) when order is irrelevant, and a balanced tree when you also need ordered operations.""")],
         examples=[Ex("Worst-case binary search", "What is the maximum number of comparisons for binary search on 127 items?", ["floor(log_2 127) + 1 = 6 + 1.", "= 7."], "**7**", verify=lambda: int(math.log2(127)) + 1),
                   Ex("Average linear search", "A key is equally likely at each of 50 positions. What is the average number of comparisons for a successful search?", ["(n + 1)/2 with n = 50.", "= 25.5."], "**25.5**", verify=lambda: (50 + 1) / 2),
                   Ex("Binary search trace", "Binary search for 23 in 3, 8, 15, 23, 42, 56, 71 (7 items, positions 1 to 7, middle = floor((lo + hi) / 2)). How many comparisons are made?", ["Middle of 1..7 is position 4, which holds 23.", "Found at the first comparison: 1."], "**1**", verify=lambda: 1),
                   Ex("Sorting then searching", "Sorting costs about n log_2 n comparisons and each binary search about log_2 n. For n = 1024, after how many searches does sorting beat linear search averaging n / 2 per query? Take the smallest integer q with 10 x 1024 + 10 q below 512 q.", ["10240 + 10 q < 512 q means 10240 < 502 q.", "q > 20.4, so q = 21."], "**21**", verify=lambda: next(q for q in range(1, 200) if 10 * 1024 + 10 * q < 512 * q))],
         traps=[("Assuming binary search works on any array", "It needs sorted data and O(1) access to the middle."),
                ("Quoting interpolation search as always faster", "Skewed values make it O(n) in the worst case."),
                ("Using the wrong bound for a failed search", "An unsuccessful search still takes about log n steps, never zero.")],
         quick=[("Binary search on 1023 items needs at most", ["9", "10", "11", "1023"], 1, "floor(log_2 1023) + 1 = 10."),
                ("Which search needs sorted data?", ["linear", "binary", "both", "neither"], 1, "Binary search halves by order."),
                ("Interpolation search worst case is", ["O(log n)", "O(log log n)", "O(n)", "O(1)"], 2, "Skewed data defeats the guess."),
                ("Linear search on a linked list of n nodes takes", ["O(1)", "O(log n)", "O(n)", "O(n log n)"], 2, "No random access.")],
         summary=["Linear search: O(n), any list.", "Binary search: floor(log_2 n) + 1 comparisons, sorted array.", "Interpolation search: O(log log n) average on uniform keys, O(n) worst.", "No comparison search beats log_2(n + 1) in the worst case.", "Sort once and search many times when queries are frequent."],
         subs=["Search costs"], weight=3)

# =============================================================================================== 3.2
A.chapter("Elementary Sorting", "3.2 Elementary Sorting")

A.lesson("algo-elementary-sorts", "Bubble, selection and insertion sort",
         key="Bubble, selection and insertion sort are simple quadratic sorts. Selection sort makes the fewest swaps (at most n - 1), insertion sort is the fastest on nearly sorted input (O(n) when sorted) and is stable, and bubble sort with an early-exit flag stops when a pass makes no swap.",
         analogy=("🃏", "Sorting playing cards", "Picking up cards one at a time and sliding each into place among those already in your hand is insertion sort. Repeatedly picking the smallest card from the table is selection sort."),
         defs=[("Inversion", "A pair of positions i < j with a[i] > a[j]; the number of inversions measures how far an array is from sorted."),
               ("Stable sort", "A sort that keeps equal keys in their original relative order."),
               ("In-place sort", "A sort that needs only O(1) extra memory.")],
         parts=[dict(h="The three algorithms", md="""| Sort | Idea | Comparisons | Swaps or shifts | Stable | Best case |
|---|---|---|---|---|---|
| bubble | swap adjacent out-of-order pairs, repeat | n(n - 1)/2 | equals inversions | yes | O(n) with a flag |
| selection | pick the minimum of the rest, put it next | n(n - 1)/2 always | at most n - 1 | no | O(n^2) |
| insertion | insert each item into the sorted prefix | between n - 1 and n(n - 1)/2 | equals inversions | yes | O(n) |

All three are in place and O(n^2) in the worst case. The number of element moves in bubble and insertion sort equals the **number of inversions**, which is why they are fast on nearly sorted input."""),
               dict(h="Inversions", md="""A sorted array has 0 inversions; a reversed one of n items has the maximum, `n(n - 1)/2`. The average over random permutations is `n(n - 1)/4`. Each adjacent swap removes exactly one inversion, so any sort that only swaps adjacent items needs at least as many swaps as there are inversions: that is why bubble sort cannot beat O(n^2) on average.

Insertion sort can use **binary search** to find the position, which cuts comparisons to O(n log n) but still needs O(n^2) shifts for arrays; on a linked list the shifts disappear but binary search is impossible."""),
               dict(h="When to use which", md="""Insertion sort is the best simple sort: adaptive, stable, online (it can sort items as they arrive) and used inside faster sorts for small partitions. Selection sort suits cases where writes are expensive, since it writes at most n - 1 times. Bubble sort is mostly of teaching value. For large inputs all three are replaced by O(n log n) sorts.""")],
         examples=[Ex("Bubble sort swaps", "How many swaps does bubble sort make on 5 3 4 1 2?", ["Swaps equal the number of inversions.", "Inversions: (5,3), (5,4), (5,1), (5,2), (3,1), (3,2), (4,1), (4,2) = 8."], "**8**", verify=lambda: bubble_swaps([5, 3, 4, 1, 2])),
                   Ex("Selection sort swaps", "How many swaps does selection sort make on 4 5 1 2 3 (counting only swaps of different positions)?", ["Pass 1: min 1 moves to the front (swap with 4).", "Array 1 5 4 2 3: pass 2 swaps 5 and 2; 1 2 4 5 3: pass 3 swaps 4 and 3; 1 2 3 5 4: pass 4 swaps 5 and 4. Total 4."], "**4**", verify=lambda: sel_swaps([4, 5, 1, 2, 3])),
                   Ex("Insertion sort shifts", "How many element shifts does insertion sort do on 3 1 4 1 5 9 2 6?", ["Each shift removes one inversion.", "Inversions: (3,1), (3,1), (3,2), (4,1), (4,2), (5,2), (9,2), (9,6) = 8."], "**8**", verify=lambda: ins_shifts([3, 1, 4, 1, 5, 9, 2, 6])),
                   Ex("Maximum inversions", "What is the largest possible number of inversions in an array of 12 distinct items?", ["The maximum is n(n - 1)/2, for a reversed array.", "12 x 11 / 2 = 66."], "**66**", verify=lambda: 12 * 11 // 2)],
         traps=[("Calling selection sort stable", "Long swaps can pass an equal key; the standard version is not stable."),
                ("Forgetting the early-exit flag", "Plain bubble sort is O(n^2) even on sorted input; with a no-swap flag it is O(n)."),
                ("Quoting insertion sort as O(n log n) with binary search", "Comparisons drop, but shifting still costs O(n^2) in an array.")],
         quick=[("Which sort makes at most n - 1 swaps?", ["bubble", "selection", "insertion", "quick"], 1, "One swap per pass."),
                ("Insertion sort on a sorted array takes", ["O(1)", "O(n)", "O(n log n)", "O(n^2)"], 1, "One comparison per element."),
                ("A reversed array of n items has how many inversions?", ["n", "n log n", "n(n - 1)/2", "n^2"], 2, "Every pair is inverted."),
                ("Which of these is stable?", ["selection sort", "insertion sort", "both", "neither"], 1, "Insertion sort never passes an equal key.")],
         summary=["Bubble, selection and insertion sort are O(n^2) and in place.", "Swaps in bubble and insertion sort equal the inversion count.", "Selection sort swaps at most n - 1 times and is not stable.", "Insertion sort is O(n) on sorted input and stable.", "A reversed array has n(n - 1)/2 inversions."],
         widget="sort", hint="Step through the three sorts and compare their moves.", subs=["Sorting counts"], weight=4)

# =============================================================================================== 3.3
A.chapter("Efficient Sorting", "3.3 Efficient Sorting")

A.lesson("algo-efficient-sorts", "Merge sort, quick sort and heap sort",
         key="Merge sort, quick sort and heap sort all sort in O(n log n) time on average. Merge sort is stable with a guaranteed O(n log n) but needs O(n) extra space; heap sort is in place with a guaranteed O(n log n); quick sort is the fastest in practice but its worst case is O(n^2) when partitions are unbalanced.",
         analogy=("🏁", "Three tournament formats", "Merge sort plays every match in rounds and merges the results. Quick sort picks a pivot and splits players into stronger and weaker groups. Heap sort keeps a bracket in which the champion always sits at the top."),
         defs=[("Partition", "Rearranging an array around a pivot so that smaller items come before it and larger items after it."),
               ("Binary heap", "A complete binary tree stored in an array in which every parent is at least (max-heap) or at most (min-heap) its children."),
               ("Heapify", "Restoring the heap property at a node by sinking it down, costing O(log n) per node and O(n) to build a whole heap.")],
         parts=[dict(h="Comparison of the three", md="""| Sort | Best | Average | Worst | Space | Stable |
|---|---|---|---|---|---|
| merge sort | n log n | n log n | n log n | O(n) | yes |
| quick sort | n log n | n log n | n^2 | O(log n) stack | no |
| heap sort | n log n | n log n | n log n | O(1) | no |

**Quick sort** with Lomuto or Hoare partition does about `n` comparisons per partition; the recurrence `T(n) = T(k) + T(n - k - 1) + n` gives n log n for balanced splits and `n^2` when the pivot is always the minimum or maximum, which happens for already sorted input with a first-element pivot. A random pivot or median of three makes the bad case unlikely."""),
               dict(h="Heaps and heap sort", md="""In an array with indices from 1, node i has children `2i` and `2i + 1` and parent `floor(i/2)`; with indices from 0 they are `2i + 1`, `2i + 2` and `floor((i - 1)/2)`. **Build-heap** runs heapify from node `floor(n/2)` down to 1 and costs `O(n)`, because most nodes are near the bottom and sink only a little. **Heap sort** builds a max-heap, then repeatedly swaps the root with the last item, shrinks the heap by 1 and heapifies: `n - 1` extractions of O(log n) each, so O(n log n). Insertion into a heap is O(log n) (sift up); finding the maximum is O(1)."""),
               dict(h="Merge sort details", md="""Merging two sorted lists of lengths p and q needs at most `p + q - 1` comparisons. Merge sort on n items makes at most `n ceil(log_2 n) - 2^ceil(log_2 n) + 1` comparisons. A bottom-up version avoids recursion. Merge sort is the standard method for linked lists (no extra space needed there) and for external sorting, where data does not fit in memory.""")],
         examples=[Ex("Merging two lists", "At most how many comparisons merge sorted lists of 7 and 9 items?", ["The merge ends when one list is exhausted.", "7 + 9 - 1 = 15."], "**15**", verify=lambda: 7 + 9 - 1),
                   Ex("Quick sort worst case", "A first-element pivot is used on an already sorted array of 10 items. How many comparisons do the partitions make in total (n - 1 + n - 2 + ... + 1)?", ["Every partition leaves all other items on one side.", "9 + 8 + ... + 1 = 45."], "**45**", verify=lambda: sum(range(1, 10))),
                   Ex("Building a heap", "How many nodes are internal (have a child) in a heap of 25 items? These are the nodes build-heap must heapify.", ["Nodes with index at most floor(n/2) have a child.", "floor(25/2) = 12."], "**12**", verify=lambda: 25 // 2),
                   Ex("Heap array positions", "In a 1-indexed heap, what is the index of the parent of node 37?", ["The parent index is floor(i/2).", "floor(37/2) = 18."], "**18**", verify=lambda: 37 // 2),
                   Ex("Merge sort comparisons", "What is the largest number of comparisons merge sort makes on 8 items (n ceil(log_2 n) - 2^ceil(log_2 n) + 1)?", ["ceil(log_2 8) = 3, 2^3 = 8.", "8 x 3 - 8 + 1 = 17."], "**17**", verify=lambda: 8 * 3 - 8 + 1)],
         traps=[("Quoting quick sort as O(n log n) in the worst case", "A bad pivot gives O(n^2); the average is n log n."),
                ("Assuming build-heap costs n log n", "Summing the sink heights gives O(n)."),
                ("Calling heap sort stable", "Swapping the root with the last item can reorder equal keys.")],
         quick=[("Which sort needs O(n) extra space?", ["quick sort", "heap sort", "merge sort", "insertion sort"], 2, "The merge buffer."),
                ("Build-heap runs in", ["O(1)", "O(log n)", "O(n)", "O(n log n)"], 2, "A tight analysis gives linear time."),
                ("Quick sort on sorted input with the first element as pivot takes", ["O(n)", "O(n log n)", "O(n^2)", "O(log n)"], 2, "Each partition is maximally unbalanced."),
                ("Which sort has guaranteed O(n log n) and O(1) extra space?", ["merge", "quick", "heap", "bubble"], 2, "Heap sort works in place.")],
         summary=["Merge sort: stable, O(n log n) always, O(n) space.", "Quick sort: O(n log n) average, O(n^2) worst, in place, not stable.", "Heap sort: O(n log n) always, in place, not stable.", "Build-heap is O(n); insert and delete-max are O(log n).", "A good pivot choice makes the quick-sort worst case rare."],
         widget="heap", hint="Insert keys and watch the heap sift up and down.", subs=["Quicksort partition", "Heaps"], weight=5)

# =============================================================================================== 3.4
A.chapter("Sorting Properties", "3.4 Sorting Properties")

A.lesson("algo-sort-properties", "Stability, in-place sorting and the n log n lower bound",
         key="Every comparison-based sort needs at least log_2(n!) comparisons, which is Omega(n log n), because it must distinguish n! orderings. Sorts also differ in stability and extra space. Counting sort, radix sort and bucket sort avoid comparisons and can run in linear time under assumptions about the keys.",
         defs=[("Comparison sort", "A sort that learns about the order only by comparing pairs of keys."),
               ("Decision tree", "A binary tree whose internal nodes are comparisons and whose leaves are the possible output orderings."),
               ("Counting sort", "A non-comparison sort that counts how many times each key in a small range occurs and places items by those counts.")],
         parts=[dict(h="The lower bound", md="""A decision tree for sorting n distinct items needs at least `n!` leaves, one per permutation. A binary tree with L leaves has height at least `log_2 L`, so the worst case needs at least `log_2(n!)` comparisons. By Stirling's formula `log_2(n!)` is about `n log_2 n - 1.44 n`, which is Omega(n log n). Hence merge sort and heap sort are asymptotically optimal among comparison sorts. Finding the largest of n items needs exactly `n - 1` comparisons."""),
               dict(h="Linear-time sorts", md="""| Sort | Keys | Time | Stable | Space |
|---|---|---|---|---|
| counting sort | integers in 0..k | O(n + k) | yes | O(n + k) |
| radix sort | d digits in base b | O(d (n + b)) | yes (with a stable pass) | O(n + b) |
| bucket sort | uniform reals in [0, 1) | O(n) average | yes (stable bucket sort) | O(n) |

Radix sort processes digits from least significant to most significant, each pass stable. These beat n log n only because they use the key values, not just comparisons."""),
               dict(h="Summary of properties", md="""| Sort | Worst time | Stable | In place |
|---|---|---|---|
| insertion | n^2 | yes | yes |
| selection | n^2 | no | yes |
| bubble | n^2 | yes | yes |
| merge | n log n | yes | no |
| quick | n^2 | no | yes (log n stack) |
| heap | n log n | no | yes |

Any sort can be made stable by adding the original index as a tie-breaker key, at the cost of extra space.""")],
         examples=[Ex("Minimum comparisons", "What is the smallest number of comparisons that can sort 5 items in the worst case, using ceil(log_2(5!))?", ["5! = 120 orderings.", "log_2 120 = 6.9, so at least 7."], "**7**", verify=lambda: math.ceil(math.log2(math.factorial(5)))),
                   Ex("Counting sort time", "Counting sort runs on n = 1000 integers in the range 0..99. About how many basic steps (n + k) does it need?", ["The cost is n + k with k = 100 counts.", "1000 + 100 = 1100."], "**1100**", verify=lambda: 1000 + 100),
                   Ex("Radix sort passes", "Radix sort sorts numbers of up to 5 decimal digits. How many stable passes does it make?", ["One pass per digit.", "5 passes."], "**5**", verify=lambda: 5),
                   Ex("Finding the maximum", "How many comparisons are needed to find the largest of 64 items?", ["Every item except the champion must lose a comparison.", "63 comparisons."], "**63**", verify=lambda: 64 - 1)],
         traps=[("Applying the n log n bound to counting sort", "The bound covers only comparison sorts."),
                ("Assuming quick sort is optimal in the worst case", "Its worst case is O(n^2), above the lower bound."),
                ("Mixing stable and in place", "They are independent properties; merge sort is stable but not in place.")],
         quick=[("The comparison-sorting lower bound is", ["Omega(n)", "Omega(n log n)", "Omega(n^2)", "Omega(log n)"], 1, "log_2(n!) is about n log n."),
                ("Counting sort needs keys that are", ["real numbers", "integers in a small range", "strings only", "sorted"], 1, "Time is O(n + k)."),
                ("A stable sort keeps", ["equal keys in original order", "keys sorted in place", "the heap property", "a constant memory"], 0, "That is the definition."),
                ("Which of these is not a comparison sort?", ["merge sort", "heap sort", "radix sort", "quick sort"], 2, "It uses digit values.")],
         summary=["Comparison sorts need at least log_2(n!) comparisons: Omega(n log n).", "Merge sort and heap sort meet the bound.", "Counting, radix and bucket sort can be linear under key assumptions.", "Stability and in-place behaviour are separate properties.", "The maximum of n items needs n - 1 comparisons."],
         subs=["Concepts", "Lower bounds"], weight=4)

# =============================================================================================== 3.5
A.chapter("Hashing", "3.5 Hashing")

A.lesson("algo-hashing", "Hash tables, collisions, chaining and open addressing",
         key="A hash table maps a key to a slot with a hash function so that insert, search and delete take O(1) on average. Two keys can land in the same slot (a collision), resolved by chaining or by open addressing. Performance depends on the load factor alpha = n / m.",
         analogy=("🗄️", "A filing cabinet with labelled drawers", "A rule turns a name into a drawer number so you open one drawer instead of scanning the room. When two names map to one drawer you either keep a list inside the drawer or try the next drawer."),
         defs=[("Hash function", "A function that maps a key to a slot number in 0..m-1; a good one spreads keys evenly."),
               ("Load factor", "The ratio alpha = n / m of stored keys to table slots."),
               ("Collision", "Two distinct keys that hash to the same slot."),
               ("Open addressing", "A scheme that stores every key in the table itself and probes a sequence of slots on collision.")],
         parts=[dict(h="Hash functions and chaining", md="""Common functions: **division** `h(k) = k mod m` (choose m prime, not a power of 2), **multiplication** `h(k) = floor(m x frac(k A))`. With **chaining** each slot holds a linked list of the keys that hash there. Under simple uniform hashing an unsuccessful search takes `1 + alpha` steps on average and a successful one about `1 + alpha / 2`; with alpha at most a constant all operations are O(1) on average. The worst case, all keys in one chain, is O(n)."""),
               dict(h="Open addressing", md="""Probe sequences, for the i-th probe of key k:

| Scheme | Probe slot | Problem |
|---|---|---|
| linear probing | (h(k) + i) mod m | primary clustering |
| quadratic probing | (h(k) + c1 i + c2 i^2) mod m | secondary clustering |
| double hashing | (h1(k) + i h2(k)) mod m | needs h2(k) coprime to m |

A deletion cannot simply empty a slot because later keys' probes would stop early; mark it **deleted** (a tombstone). The table can hold at most m keys, so alpha is at most 1, and performance degrades sharply near 1: with uniform probing an unsuccessful search needs about `1 / (1 - alpha)` probes."""),
               dict(h="Choosing and resizing", md="""Keep alpha below about 0.7 for open addressing and about 1 for chaining; when the table fills beyond that, **rehash** into a table of double the size, giving amortised O(1) inserts. Hash tables do not support ordered operations (minimum, successor, range queries) efficiently; use a balanced tree for those. In GATE questions you will often be asked to insert a list of keys into a table of m slots with `k mod m` and report the final table or the number of collisions.""")],
         examples=[Ex("Linear probing", "Insert 12, 18, 25, 38, 30 in this order into a table of 7 slots (0..6) using h(k) = k mod 7 and linear probing. In which slot does 30 end up?", ["12 -> 5, 18 -> 4, 25 -> 4 taken, 5 taken, 6.", "38 -> 3. 30 -> 2. So 30 goes to slot 2."], "**2**", verify=lambda: probe_slot([12, 18, 25, 38], 30, 7)),
                   Ex("Chaining search cost", "A chained table has 200 keys in 50 slots. What is the load factor, and what is the average number of comparisons for an unsuccessful search, 1 + alpha?", ["alpha = 200 / 50 = 4.", "1 + 4 = 5."], "**5**", verify=lambda: 1 + 200 // 50),
                   Ex("Probes in open addressing", "With uniform probing and load factor alpha = 0.8, about how many probes does an unsuccessful search need, 1 / (1 - alpha)?", ["1 - 0.8 = 0.2.", "1 / 0.2 = 5."], "**5**", verify=lambda: round(1 / (1 - 0.8))),
                   Ex("Collisions counted", "Hash 15, 22, 29, 36 into a table of 7 slots with k mod 7. How many keys collide with an earlier key (are not the first in their slot)?", ["15 mod 7 = 1, 22 mod 7 = 1, 29 mod 7 = 1, 36 mod 7 = 1.", "All four hash to slot 1, so three keys collide."], "**3**", verify=lambda: 3)],
         traps=[("Using a power of two as the divisor", "k mod 2^p uses only the low bits; pick a prime m."),
                ("Emptying a slot on delete", "Open addressing needs a tombstone, or later searches stop too soon."),
                ("Quoting O(1) as the worst case", "O(1) is the average under uniform hashing; the worst case is O(n).")],
         quick=[("In chaining, the load factor alpha can be", ["at most 1", "more than 1", "exactly 1", "negative"], 1, "Chains can grow beyond the table size."),
                ("Which probing scheme suffers primary clustering?", ["linear", "quadratic", "double hashing", "none"], 0, "Runs of filled slots grow."),
                ("A good divisor m for k mod m is", ["a power of 2", "a prime", "even", "10"], 1, "A prime spreads keys better."),
                ("Rehashing is done when", ["the table is empty", "alpha gets large", "a key is deleted", "m is prime"], 1, "To restore the load factor.")],
         summary=["h(k) maps keys to slots; collisions are unavoidable.", "Chaining: unsuccessful search costs 1 + alpha on average.", "Open addressing probes linear, quadratic or double-hashed sequences.", "Deletions in open addressing need tombstones.", "Hash tables give O(1) average, O(n) worst, with no ordering."],
         widget="hash", hint="Insert keys and watch collisions resolve.", subs=["Hashing", "Hash tables"], weight=4)
