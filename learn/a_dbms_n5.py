"""Databases · Module 13 Query Processing and Optimization."""
from content import qplib as Q
from learn import Ex
from learn.author import Author

A = Author("DBMS")

A.lesson("dbms-qp-steps", "How a query is processed",
         key="A query passes through parsing and translation (to relational algebra), optimisation (choosing an evaluation plan), and evaluation (executing the plan). The optimiser uses the system catalogue's statistics to estimate costs and picks the cheapest plan, which is why the same SQL can run in very different ways.",
         analogy=("🧭", "Planning a trip", "You say where you want to go (SQL). A planner turns that into possible routes (algebra), estimates the time of each using traffic data (statistics), and picks one route (the plan) that the driver follows (the evaluator)."),
         defs=[("Query evaluation plan", "A relational-algebra expression in which every operation is annotated with the algorithm used to run it."),
               ("Query optimisation", "Choosing, from many equivalent plans, the one with the lowest estimated cost.")],
         parts=[dict(h="The three stages", md="""1. **Parsing and translation**: the parser checks syntax and relation names against the data dictionary and builds a parse tree, which is translated into a relational-algebra expression (an expression tree).
2. **Optimisation**: the optimiser enumerates equivalent expressions and algorithms, estimates the cost of each from the catalogue, and chooses a plan.
3. **Evaluation**: the execution engine runs the plan and returns the result.

An SQL block such as SELECT A FROM R WHERE B < 10 may become π_A(σ_{B<10}(R)) or σ_{B<10}(π_{A,B}(R)); both are correct, and the optimiser decides."""),
                 dict(h="What the optimiser uses", md="""The **catalogue** stores statistics: number of tuples n_r, number of blocks b_r, tuple size, blocking factor, number of distinct values V(A, r) of an attribute, and the height and number of leaf blocks of each index. With them the optimiser estimates the **size of intermediate results** and the **cost** of each algorithm. Cost is mostly **disk block transfers**, plus seeks and sometimes CPU time."""),
                 dict(h="Plans, trees and the cost model", md="""An expression tree has relations at the leaves and operators at internal nodes. Operations can be **materialised** (each result written to disk) or **pipelined** (each result tuple is passed to the parent immediately). A cost-based optimiser tries many plans; a heuristic one applies rules such as 'do selections first'. Real systems combine both.""")],
         examples=[Ex("Stage", "Which stage turns SQL into a relational-algebra expression: parsing and translation, optimisation or evaluation?", ["The parser builds a tree.", "Translation produces the algebra expression."], "**parsing and translation**", verify=lambda: "parsing and translation"),
                   Ex("Equivalent plans", "How many ways can the two operations σ and π be ordered in π_A(σ_B(R)) assuming both orders are valid? Answer a number.", ["Selection then projection, or projection (keeping B) then selection."], "**2**", verify=lambda: "2"),
                   Ex("Statistics", "Which of these is NOT kept in the catalogue for the optimiser: the number of tuples of a relation, the values of V(A, r), or the text of the last user's query? Answer the last.", ["Row counts and distinct-value counts are standard statistics.", "A user's query text is not a statistic."], "**the text of the last user's query**", verify=lambda: "the text of the last user's query"),
                   Ex("GATE style: cost", "Which resource usually dominates the cost estimate of a query plan: CPU time or disk block transfers? Answer one.", ["A block transfer is far slower than CPU operations."], "**disk block transfers**", verify=lambda: "disk block transfers")],
         traps=[("Optimisation is not SQL rewriting by the user", "The system chooses the plan; the user states the result."),
                ("The cheapest plan is an estimate", "Statistics can be stale, so the chosen plan is not always the best."),
                ("Evaluation is not optimisation", "Evaluation only executes the chosen plan.")],
         quick=[("The optimiser picks a plan using", ["catalogue statistics", "the user's cursor", "the schema colours", "the log"], 0, "Sizes and distinct counts."),
                ("Pipelining passes tuples", ["to the parent operator immediately", "to disk first", "to the user", "nowhere"], 0, "No materialisation of intermediate results."),
                ("The first stage of query processing is", ["parsing and translation", "evaluation", "optimisation", "recovery"], 0, "Syntax and names are checked first."),
                ("A plan is a relational-algebra expression with", ["algorithms chosen for each operation", "no operators", "only joins", "only selections"], 0, "Each operator gets a method.")],
         summary=["Stages: parse and translate, optimise, evaluate.", "A plan is an algebra expression annotated with algorithms.", "The optimiser estimates costs from catalogue statistics.", "Disk block transfers dominate the cost."],
         subs=["Query processing steps"], weight=2)

A.lesson("dbms-qp-cost", "Cost estimation: block transfers, selectivity and result sizes",
         key="Cost counts disk block transfers (and seeks). Statistics n_r, b_r and V(A, r) let the optimiser estimate selectivity and the size of results: an equality selection on A returns about n_r / V(A, r) tuples, and a join on A returns about n_r × n_s / max(V(A, r), V(A, s)) tuples.",
         analogy=("🧮", "Guessing before counting", "Before walking to every shelf, a librarian estimates how many books match from the number of sections. Good estimates decide the route."),
         defs=[("Blocking factor", "The number of tuples that fit in one block: bf = ⌊block size / tuple size⌋."),
               ("Selectivity", "The fraction of tuples that satisfy a condition; the expected result size is n_r × selectivity."),
               ("V(A, r)", "The number of distinct values of attribute A in relation r.")],
         parts=[dict(h="Basic quantities", md="""- **n_r** tuples, tuple size s, block size B → **bf = ⌊B / s⌋** and **b_r = ⌈n_r / bf⌉**.
- **Selection** σ_{A=v}(r): estimated size **n_r / V(A, r)** (assuming uniform values). If A is a key, the size is at most 1.
- **Range** σ_{A ≤ v}(r): about n_r × (v − min) / (max − min) for uniform data.
- **Conjunction** of independent conditions: multiply the selectivities. **Disjunction**: n_r × (1 − Π(1 − sᵢ)). **Negation**: n_r − size.
- **Projection** without duplicate elimination keeps n_r tuples."""),
                 dict(h="Join size", md="""For r ⋈ s on a common attribute A:

- if A is a **key of r** and a foreign key in s, the size is at most **n_s**;
- in general the estimate is **n_r × n_s / max(V(A, r), V(A, s))**;
- with no common attributes the join is a Cartesian product of size **n_r × n_s**.

The number of blocks of the result is ⌈size / bf_result⌉, where the result tuple is larger (size of r's tuple plus s's tuple minus the common attribute)."""),
                 dict(h="Transfers and seeks", md="""A simple model charges **t_T** per block transfer and **t_S** per seek: cost = transfers × t_T + seeks × t_S. GATE questions usually ask for the **number of block transfers** only; state which one is asked. Reading b contiguous blocks costs one seek and b transfers.""")],
         examples=[Ex("Blocks", "A relation has 10,000 tuples of 100 bytes each; blocks are 4,000 bytes. How many blocks does it occupy?", ["bf = ⌊4000 / 100⌋ = 40.", "b = ⌈10000 / 40⌉."], "**250**", verify=lambda: str(Q.cdiv(10000, 4000 // 100))),
                   Ex("Selection size", "r has 6,000 tuples and V(dept, r) = 40. What is the estimated size of σ_{dept = 'CSE'}(r)?", ["Uniform assumption: n_r / V."], "**150**", verify=lambda: str(Q.eq_selection_size(6000, 40))),
                   Ex("Join size", "r has 5,000 tuples with V(A, r) = 100 and s has 2,000 tuples with V(A, s) = 400. Estimate the size of r ⋈ s.", ["n_r × n_s / max(V) = 5000 × 2000 / 400."], "**25000**", verify=lambda: str(Q.join_size(5000, 2000, 100, 400))),
                   Ex("GATE style: key join", "A is the primary key of r (n_r = 1,000) and a foreign key in s (n_s = 8,000). What is the size of r ⋈ s?", ["Each s tuple matches exactly one r tuple."], "**8000**", verify=lambda: str(8000))],
         traps=[("Block count uses ceiling", "A partly filled block still costs a transfer."),
                ("Uniformity is an assumption", "Skewed data breaks the estimate n_r / V."),
                ("Join size uses the larger V", "The denominator is max(V(A, r), V(A, s)).")],
         quick=[("The blocking factor is", ["⌊block size / tuple size⌋", "⌈n / b⌉", "n × b", "V(A, r)"], 0, "Tuples per block."),
                ("The estimated size of an equality selection is", ["n_r / V(A, r)", "n_r × V(A, r)", "V(A, r)", "b_r"], 0, "Uniform distribution assumption."),
                ("A join with no common attributes has size", ["n_r × n_s", "n_r + n_s", "max(n_r, n_s)", "0"], 0, "A Cartesian product."),
                ("Cost in GATE questions is usually counted in", ["block transfers", "CPU cycles", "tuples", "indexes"], 0, "Disk access dominates.")],
         summary=["b_r = ⌈n_r / bf⌉ with bf = ⌊B / s⌋.", "Equality selection ≈ n_r / V(A, r); conjunction multiplies selectivities.", "Join ≈ n_r n_s / max(V(A, r), V(A, s)); key-foreign key join ≤ n_s.", "Cost is mostly block transfers plus seeks."],
         subs=["Cost estimation"], weight=4)

A.lesson("dbms-qp-select", "Selection algorithms: scans and indexes",
         key="A selection can be done by a linear scan (b_r transfers, or about b_r/2 on average for a key), a binary search on a sorted file (⌈log₂ b_r⌉ plus extra blocks for duplicates), or an index (h transfers to reach the leaf plus the data blocks). The best choice depends on the file organisation and selectivity.",
         analogy=("📚", "Finding a book", "You can scan every shelf, binary-search an alphabetically ordered shelf, or look the title up in the catalogue and walk straight to the book."),
         defs=[("Linear search", "Scanning every block of the file and testing each tuple."),
               ("Index scan", "Using an index to reach only the blocks that hold qualifying tuples.")],
         parts=[dict(h="Equality selection", md="""| Algorithm | Cost in block transfers | Condition |
|---|---|---|
| Linear scan, key equality | average (b_r + 1) / 2, worst b_r | any file |
| Linear scan, non-key | b_r (must read to the end) | any file |
| Binary search, key | ⌈log₂ b_r⌉ | file sorted on A |
| Binary search, non-key | ⌈log₂ b_r⌉ + (blocks holding the matches − 1) | file sorted on A |
| Primary index, key | h + 1 | index on a sorted file |
| Primary index, non-key | h + (blocks holding the matches) | matches are contiguous |
| Secondary index, key | h + 1 | |
| Secondary index, non-key | h + n (n matching tuples) | each match may lie in a different block |

Here **h** is the height of the index tree (levels traversed to reach the leaf)."""),
                 dict(h="Range and complex selections", md="""A range σ_{A ≥ v} on a **sorted** file: find the first match (binary search or primary index), then scan forward. On a **secondary** index the cost is h plus one block per qualifying tuple, so a scan may be cheaper when many tuples qualify. A **conjunction** uses the most selective index and tests the other conditions in memory; a **disjunction** needs an index on every condition or a full scan."""),
                 dict(h="Choosing", md="""Use an index when the selectivity is low (few matches). If a secondary index would return, say, 30% of the tuples, a linear scan costing b_r is cheaper than about 0.3 × n_r random block reads, because blocks hold many tuples. The optimiser estimates this with the statistics.""")],
         examples=[Ex("Linear search", "A file of 1,000 blocks has no index. What are the average and worst-case block transfers to find a key value by linear search?", ["Average (b + 1)/2, worst b."], "**500.5 and 1000**", verify=lambda: "%s and %d" % (Q.linear_eq_key(1000)[0], Q.linear_eq_key(1000)[1])),
                   Ex("Binary search", "A file of 1,024 blocks is sorted on A. How many block transfers does binary search need to find one key value?", ["⌈log₂ 1024⌉ = 10."], "**10**", verify=lambda: str(Q.binary_search(1024))),
                   Ex("Secondary index", "A secondary B+ tree index has height 3. A non-key equality returns 20 tuples, each in a different block. Block transfers?", ["h + n = 3 + 20."], "**23**", verify=lambda: str(Q.index_eq(3, 20))),
                   Ex("GATE style: primary index", "A primary index has height 2 and the file is 500 blocks. A key equality selection via the index costs how many transfers?", ["h + 1 = 3."], "**3**", verify=lambda: str(Q.index_eq(2, 1)))],
         traps=[("Non-key linear search reads everything", "Duplicates may be anywhere, so you cannot stop early."),
                ("Secondary index on a non-key", "Each match can cost a separate block."),
                ("Counting h", "Say whether h counts the leaf; the usual convention is h blocks on the path, then the data block.")],
         quick=[("Binary search needs the file to be", ["sorted on the search key", "hashed", "unsorted", "indexed on another field"], 0, "Otherwise halving is invalid."),
                ("A linear scan for a key value costs on average", ["about half the blocks", "all blocks", "one block", "log b blocks"], 0, "(b + 1)/2."),
                ("Cost of a secondary-index non-key equality is", ["h + number of matching tuples", "h + 1", "b_r", "log b_r"], 0, "Each match may need a block."),
                ("When many tuples qualify, a secondary index is often", ["worse than a linear scan", "better than anything", "free", "illegal"], 0, "Random block reads add up.")],
         summary=["Linear scan: b_r (worst), (b_r + 1)/2 average for a key.", "Binary search: ⌈log₂ b_r⌉ (+ extra blocks for duplicates).", "Primary index: h + 1 for a key; h + matching blocks otherwise; secondary non-key: h + n.", "Prefer a scan over a secondary index when many tuples qualify."],
         subs=["Selection algorithms"], weight=4)

A.lesson("dbms-qp-sort", "External merge sort",
         key="When the data does not fit in memory, sort in passes: pass 0 sorts M-block chunks into ⌈b/M⌉ runs, and each merge pass merges M − 1 runs at a time (one buffer block for output). The number of passes is 1 + ⌈log_{M−1}⌈b/M⌉⌉ and each pass reads and writes every block once.",
         analogy=("🃏", "Sorting a huge deck", "You can only hold 10 cards. Sort them in handfuls of 10, then merge handfuls using your hands and a table, repeating until one sorted pile remains."),
         defs=[("Run", "A sorted sequence of blocks produced by one pass."),
               ("M-way merge", "Merging several runs by repeatedly taking the smallest head element; with M buffer blocks you can merge M − 1 runs and keep one block for output.")],
         parts=[dict(h="The algorithm", md="""Let **b** be the number of blocks and **M** the number of buffer blocks.

1. **Pass 0 (run creation)**: read M blocks at a time, sort them in memory, write a run. The number of initial runs is **⌈b / M⌉**.
2. **Merge passes**: merge **M − 1** runs into one using M − 1 input buffers and 1 output buffer. Repeat until a single run remains.
3. Number of merge passes: **⌈log_{M−1}(⌈b / M⌉)⌉**."""),
                 dict(h="Cost", md="""Every pass reads and writes all b blocks, so the total transfers are **2b × (1 + ⌈log_{M−1}⌈b / M⌉⌉)**, counting the final write. Some books omit the final write (the sorted output may be pipelined to the next operator): subtract b. Example: b = 1000, M = 10: runs = 100, merge passes = ⌈log₉ 100⌉ = 3, total passes = 4, cost = 2 × 1000 × 4 = 8000."""),
                 dict(h="Effects of memory", md="""More buffer means fewer runs and fewer passes. If M ≥ b the sort is in memory: 1 pass. If M − 1 ≥ ⌈b / M⌉ (about M² ≥ b) a single merge pass suffices: two-pass sorting. Doubling M can remove a whole pass, which is why the optimiser values memory.""")],
         examples=[Ex("Runs", "A file of 1,000 blocks is sorted with 10 buffer blocks. How many initial runs does pass 0 create?", ["⌈1000 / 10⌉."], "**100**", verify=lambda: str(Q.sort_runs(1000, 10))),
                   Ex("Merge passes", "With the same file and M = 10, how many merge passes are needed?", ["Each pass merges 9 runs: 100 → 12 → 2 → 1.", "That is ⌈log₉ 100⌉."], "**3**", verify=lambda: str(Q.merge_passes(1000, 10))),
                   Ex("Total cost", "What is the total number of block transfers (including the final write)?", ["Passes = 1 + 3 = 4; each pass moves 2 × 1000 transfers."], "**8000**", verify=lambda: str(Q.external_sort(1000, 10))),
                   Ex("GATE style: one merge pass", "With b = 100 blocks and M = 11, how many passes in total (run creation + merges)?", ["Runs = ⌈100 / 11⌉ = 10.", "A merge of 10 runs fits (M − 1 = 10): one merge pass."], "**2**", verify=lambda: str(1 + Q.merge_passes(100, 11)))],
         traps=[("Merge fan-in is M − 1", "One buffer is reserved for output."),
                ("Pass 0 counts as a pass", "Total passes = 1 + merge passes."),
                ("Final write", "Check whether the question counts it.")],
         quick=[("The fan-in of one merge pass with M buffers is", ["M − 1", "M", "M + 1", "2"], 0, "One block holds the output."),
                ("The number of initial runs is", ["⌈b / M⌉", "b × M", "M − 1", "log b"], 0, "Each run is M blocks."),
                ("Each pass reads and writes", ["every block once", "no block", "half the blocks", "only runs"], 0, "Hence 2b transfers per pass."),
                ("If everything fits in memory the sort takes", ["one pass", "log passes", "two passes", "no passes"], 0, "Only run creation.")],
         summary=["Pass 0 makes ⌈b / M⌉ sorted runs.", "Each merge pass merges M − 1 runs; passes = ⌈log_{M−1}⌈b / M⌉⌉.", "Cost = 2b × (1 + merge passes) transfers.", "More memory means fewer passes."],
         subs=["External sorting"], weight=4)

A.lesson("dbms-qp-join", "Nested-loop joins",
         key="A tuple nested-loop join costs n_r × b_s + b_r transfers, a block nested-loop join costs ⌈b_r / (M − 2)⌉ × b_s + b_r, and an indexed nested-loop join costs b_r + n_r × c where c is the cost of one index lookup. Put the smaller relation as the outer relation of a block nested-loop join.",
         analogy=("🔁", "Matching two decks", "For each card of the first deck you search the second deck: slow. If you take a whole handful of the first deck and scan the second deck once for the handful, you scan far less often."),
         defs=[("Outer and inner relation", "In a nested-loop join the outer relation is scanned once and for each of its units the inner relation is scanned."),
               ("Block nested-loop join", "A nested-loop join that processes a whole group of outer blocks (M − 2 blocks) against each pass of the inner relation.")],
         parts=[dict(h="Three algorithms", md="""For r ⋈ s with r as the outer relation (n tuples, b blocks):

| Algorithm | Transfers |
|---|---|
| Tuple nested-loop | **n_r × b_s + b_r** |
| Block nested-loop (M buffers) | **⌈b_r / (M − 2)⌉ × b_s + b_r** (M − 2 blocks for the outer, 1 for the inner, 1 for the output) |
| Block nested-loop, worst case M = 3 | **b_r × b_s + b_r** |
| Indexed nested-loop | **b_r + n_r × c** |

If the smaller relation fits entirely in memory (b_s ≤ M − 2) the cost is just b_r + b_s with s as the inner relation read once."""),
                 dict(h="Which relation goes outside", md="""In the block nested-loop formula the inner relation is read ⌈b_outer / (M − 2)⌉ times, so choose the **smaller** relation as the outer one to reduce the number of passes over the other. For tuple nested-loop use the one with fewer **tuples** outside. Example: b_r = 100, b_s = 400, M = 52: outer r gives ⌈100/50⌉ × 400 + 100 = 900; outer s gives ⌈400/50⌉ × 100 + 400 = 1200."""),
                 dict(h="Indexed nested-loop", md="""If the inner relation has an index on the join attribute, each outer tuple does one lookup costing **c** (index height plus data blocks). Total = b_r + n_r × c. This wins when n_r is small: a few outer tuples against a big, indexed inner relation.""")],
         examples=[Ex("Tuple nested loop", "r has 1,000 tuples in 100 blocks and s has 5,000 tuples in 400 blocks. With r outer, how many transfers does a tuple nested-loop join need?", ["n_r × b_s + b_r = 1000 × 400 + 100."], "**400100**", verify=lambda: str(Q.nlj_tuple(1000, 100, 400))),
                   Ex("Block nested loop", "Same relations with M = 52 buffer blocks and r outer: transfers?", ["⌈100 / 50⌉ = 2 passes over s.", "2 × 400 + 100."], "**900**", verify=lambda: str(Q.bnlj(100, 400, 52))),
                   Ex("Smaller outer", "With s as the outer relation instead (M = 52), what is the cost?", ["⌈400 / 50⌉ = 8 passes over r.", "8 × 100 + 400."], "**1200**", verify=lambda: str(Q.bnlj(400, 100, 52))),
                   Ex("GATE style: indexed", "r has 200 blocks and 2,000 tuples; each lookup in s costs 4 transfers. Indexed nested-loop join cost with r outer?", ["b_r + n_r × c = 200 + 2000 × 4."], "**8200**", verify=lambda: str(Q.inlj(200, 2000, 4)))],
         traps=[("M − 2, not M", "Two buffers are reserved: one for the inner relation and one for the output."),
                ("Choose the smaller outer", "It minimises the passes over the inner relation."),
                ("Counting the outer scan once", "The + b_r term is the single scan of the outer relation.")],
         quick=[("The block nested-loop join uses how many outer blocks per pass with M buffers?", ["M − 2", "M", "M − 1", "1"], 0, "One for inner, one for output."),
                ("Tuple nested loop costs", ["n_r × b_s + b_r", "b_r + b_s", "3(b_r + b_s)", "n_r + n_s"], 0, "Scan s for every tuple of r."),
                ("The best outer relation of a block nested loop is the", ["smaller one", "larger one", "indexed one", "either, always equal"], 0, "Fewer passes over the inner relation."),
                ("Indexed nested loop is attractive when", ["n_r is small and s is indexed", "both relations are huge", "no index exists", "M = 3"], 0, "Few cheap lookups.")],
         summary=["Tuple NLJ: n_r × b_s + b_r.", "Block NLJ: ⌈b_r / (M − 2)⌉ × b_s + b_r; smaller relation outside.", "Indexed NLJ: b_r + n_r × c.", "If the inner relation fits in memory the cost is b_r + b_s."],
         subs=["Nested-loop joins"], weight=4)

A.lesson("dbms-qp-join2", "Sort-merge join and hash join",
         key="Sort-merge join sorts both inputs on the join attribute and merges them in one pass over each: b_r + b_s transfers when already sorted. Hash join partitions both relations with a hash function and then joins matching partitions: about 3(b_r + b_s) transfers when no partition overflows. Both handle equi-joins; sort-merge also handles sorted output.",
         analogy=("🗂️", "Two ways of pairing socks", "Sort both piles and walk down them together (merge), or throw socks into drawers by colour and pair within each drawer (hash)."),
         defs=[("Sort-merge join", "A join that sorts both relations on the join attribute and merges them with two synchronised scans."),
               ("Hash join", "A join that partitions both relations with the same hash function and joins each pair of matching partitions in memory.")],
         parts=[dict(h="Sort-merge join", md="""After sorting, the two sorted files are scanned **once each**. Cost with sorted inputs: **b_r + b_s**. If they must be sorted first, add the external-sort costs: **sort(r) + sort(s) + b_r + b_s** (the sorted files are written, then read for the merge). Duplicates of the join value need the matching group to be kept in memory. Best when inputs are already sorted (an index scan) or the result must be sorted anyway. Works only for equi-joins and natural joins (and some range conditions)."""),
                 dict(h="Hash join", md="""1. **Partition**: read r and s and write each into partitions using hash h₁ on the join attribute. Cost: 2(b_r + b_s) (read and write all blocks).
2. **Probe**: for each partition pair, build an in-memory hash table on the smaller one (the **build** relation) with hash h₂, and scan the other (the **probe** relation). Cost: b_r + b_s.

Total: **3(b_r + b_s)** transfers if the partitions fit in memory (about √(smaller relation) buffer blocks are enough). If a partition is too big, **recursive partitioning** adds more passes. If the smaller relation fits in memory (b_s ≤ M − 2), no partitioning is needed: b_r + b_s."""),
                 dict(h="Comparing the algorithms", md="""| Algorithm | Transfers | Needs |
|---|---|---|
| Block nested loop | ⌈b_r/(M−2)⌉ b_s + b_r | nothing |
| Indexed nested loop | b_r + n_r c | index on inner |
| Sort-merge | b_r + b_s (+ sorting) | equi-join; sorted inputs help |
| Hash join | 3(b_r + b_s) | equi-join only |

For large inputs with enough memory hash join or sort-merge beat nested loops by orders of magnitude.""")],
         examples=[Ex("Merge only", "r has 500 blocks and s has 300 blocks, both already sorted on the join attribute. Sort-merge join cost?", ["One pass over each: b_r + b_s."], "**800**", verify=lambda: str(Q.sort_merge_join(500, 300))),
                   Ex("Hash join", "Same relations with enough memory for partitioning. Hash join cost?", ["3 × (500 + 300)."], "**2400**", verify=lambda: str(Q.hash_join(500, 300))),
                   Ex("Sort first", "r has 100 blocks and s has 100 blocks, unsorted, with M = 11. Sort-merge cost including sorting?", ["Each sort: runs ⌈100/11⌉ = 10, one merge pass (fan-in 10): 2 × 100 × 2 = 400.", "Total: 400 + 400 + 100 + 100."], "**1000**", verify=lambda: str(Q.sort_merge_join(100, 100, sorted_inputs=False, M=11))),
                   Ex("GATE style: choose", "Which join algorithm only works for equality conditions: block nested loop, hash join or tuple nested loop? Answer one.", ["Hashing sends equal values to the same partition and says nothing about order."], "**hash join**", verify=lambda: "hash join")],
         traps=[("Hash join is not 2(b_r + b_s)", "The probe phase reads everything again: 3(b_r + b_s)."),
                ("Build on the smaller relation", "The hash table must fit in memory."),
                ("Merge join output is sorted", "A useful side effect for later operators.")],
         quick=[("Hash join costs about", ["3(b_r + b_s)", "b_r + b_s", "b_r × b_s", "2 b_r"], 0, "Partition (2×) then probe (1×)."),
                ("Sort-merge with sorted inputs costs", ["b_r + b_s", "3(b_r + b_s)", "b_r × b_s", "n_r b_s"], 0, "Each is read once."),
                ("Hash join supports", ["equi-joins only", "any join", "only inequalities", "only Cartesian products"], 0, "Equal keys hash to the same partition."),
                ("The build relation of a hash join is", ["the smaller one", "the larger one", "always r", "the one on disk"], 0, "It must fit in memory.")],
         summary=["Sort-merge: b_r + b_s with sorted inputs, plus sorting costs otherwise.", "Hash join: 3(b_r + b_s) without recursive partitioning.", "Hash join is for equi-joins; sort-merge gives sorted output.", "Pick the algorithm by memory, indexes and sortedness."],
         subs=["Sort-merge & hash join"], weight=4)

A.lesson("dbms-qp-opt", "Equivalence rules and heuristic optimisation",
         key="Two algebra expressions are equivalent if they give the same result on every database. The optimiser rewrites expressions with equivalence rules: it splits and pushes selections down, pushes projections down, and combines selections with Cartesian products into joins, because early filtering shrinks intermediate results.",
         analogy=("🧹", "Filter before you cook", "Peel and discard what you do not need before chopping and cooking, not after. Removing rows and columns early means every later step handles less."),
         defs=[("Equivalent expressions", "Algebra expressions that produce the same relation for every valid database instance."),
               ("Heuristic optimisation", "Rewriting a query tree with rules that nearly always reduce cost, such as pushing selections down.")],
         parts=[dict(h="The main equivalence rules", md="""1. **Cascade of selections**: σ_{c₁ ∧ c₂}(E) = σ_{c₁}(σ_{c₂}(E)).
2. **Selections commute**: σ_{c₁}(σ_{c₂}(E)) = σ_{c₂}(σ_{c₁}(E)).
3. **Cascade of projections**: only the last projection matters: π_{L₁}(π_{L₂}(E)) = π_{L₁}(E) when L₁ ⊆ L₂.
4. **σ with ×/⋈**: σ_c(E₁ × E₂) = E₁ ⋈_c E₂; if c involves only E₁'s attributes, σ_c(E₁ ⋈ E₂) = σ_c(E₁) ⋈ E₂.
5. **Joins commute and associate** (natural joins): E₁ ⋈ E₂ = E₂ ⋈ E₁; (E₁ ⋈ E₂) ⋈ E₃ = E₁ ⋈ (E₂ ⋈ E₃).
6. **σ and π commute** when π keeps the attributes of the condition.
7. **Set operations**: ∪ and ∩ are commutative and associative; σ distributes over ∪, ∩ and −."""),
                 dict(h="Heuristic steps", md="""1. Break conjunctive selections into a cascade.
2. **Push selections** as far down the tree as possible (toward the leaves).
3. Combine selections above Cartesian products into **joins**.
4. Rearrange the leaves so that the most restrictive selections run first and avoid Cartesian products.
5. **Push projections** down, keeping only needed attributes (those used above).
6. Identify subtrees that can be **pipelined**.

Selections reduce the number of tuples, projections reduce tuple width; both shrink the intermediate sizes."""),
                 dict(h="A worked reduction", md="""π_{name}(σ_{dept='CSE' ∧ emp.did=dept.did}(emp × dept)) becomes π_{name}(σ_{dept='CSE'}(emp) ⋈ dept) only after the selection on a **dept** attribute is pushed to the relation that holds it. The Cartesian product of two large relations becomes a join, and the selection runs on the smaller input first.""")],
         examples=[Ex("Selection cascade", "In how many orders can two selections σ_{c1} and σ_{c2} be applied to the same relation? Answer a number.", ["They commute, giving c1 then c2 or c2 then c1."], "**2**", verify=lambda: "2"),
                   Ex("Pushing down", "r has 10,000 tuples and s has 10,000 tuples. σ_{r.A=5} keeps 100 tuples of r. Compared with joining first, how many tuples of r enter the join after pushing the selection down? Answer a number.", ["Selection first leaves 100 tuples of r."], "**100**", verify=lambda: "100"),
                   Ex("Projection", "π_{A}(π_{A,B}(R)) is equal to which single projection: π_{A}(R) or π_{B}(R)? Answer one.", ["Cascade of projections: the last list wins when it is a subset."], "**π_{A}(R)**", verify=lambda: "π_{A}(R)"),
                   Ex("GATE style: legal rewriting", "Is σ_{c}(E₁ − E₂) = σ_{c}(E₁) − E₂ a valid equivalence? Answer yes or no.", ["Selection distributes over difference: keep tuples of E₁ satisfying c that are not in E₂.", "Tuples of E₁ not satisfying c cannot be in the result of either side."], "**yes**", verify=lambda: "yes")],
         traps=[("σ over ∪ and −", "σ distributes over ∪, ∩ and −, but projection does not distribute over − or ∩."),
                ("Pushing a projection too far", "Keep the attributes needed by later selections and joins."),
                ("Joins are not always associative when outer", "The rule is for natural (inner) joins.")],
         quick=[("Heuristic optimisation pushes selections", ["towards the leaves", "to the root", "out of the query", "into the log"], 0, "Filtering early shrinks inputs."),
                ("σ_c(E₁ × E₂) with c a join condition equals", ["E₁ ⋈_c E₂", "E₁ ∪ E₂", "E₁ − E₂", "π(E₁)"], 0, "Combining σ and × gives a join."),
                ("Natural joins are", ["commutative and associative", "only commutative", "only associative", "neither"], 0, "So join order can change."),
                ("Pushing projections down reduces", ["tuple width", "relation names", "the number of relations", "keys"], 0, "Fewer attributes per tuple.")],
         summary=["Equivalent expressions give the same result on all databases.", "Cascade selections, push them down, turn σ over × into a join.", "Push projections down but keep attributes needed later.", "Natural joins commute and associate; σ distributes over ∪, ∩, −."],
         subs=["Equivalence rules"], weight=4)

A.lesson("dbms-qp-plans", "Join ordering, cost-based optimisation, pipelining and materialisation",
         key="A cost-based optimiser enumerates join orders and algorithms, estimates the cost of each plan and picks the cheapest. The number of join orders grows quickly: (2(n−1))! / (n−1)! for n relations over all trees. Intermediate results may be materialised on disk or pipelined between operators.",
         analogy=("🛣️", "Choosing among many routes", "With n cities there are many orders to visit them. The planner prices each partial route and keeps only the best way to reach each set of cities, instead of examining all of them."),
         defs=[("Left-deep join tree", "A join tree whose right input at every join is a base relation, which allows pipelining and indexed joins."),
               ("Materialisation", "Writing the result of an operation to disk (a temporary relation) before the next operation reads it."),
               ("Pipelining", "Passing each result tuple directly to the next operator without writing it to disk.")],
         parts=[dict(h="Counting join orders", md="""For **n relations** the number of different **join trees** (all shapes, commutativity counted) is **(2(n − 1))! / (n − 1)!**. For n = 3 that is 12; for n = 4, 120; for n = 5, 1,680. Considering only **left-deep trees** gives **n!** orders (6, 24, 120 for n = 3, 4, 5). The optimiser cannot try everything for large n, so it uses **dynamic programming**: for each subset S of relations it keeps only the cheapest plan to join S, building up from single relations (the cost of subsets is shared by many larger plans)."""),
                 dict(h="Cost-based optimisation", md="""For each candidate plan the optimiser sums the estimated costs of all operations, using catalogue statistics for sizes. It also remembers **interesting orders** (a result sorted on a join attribute may make a later sort-merge join cheaper). The heuristics of the previous sub-chapter prune the search; the cost model picks among what is left. Good plans keep intermediate results small."""),
                 dict(h="Pipelining versus materialisation", md="""| | Materialised | Pipelined |
|---|---|---|
| intermediate result | written to disk, read back | tuples passed on at once |
| extra I/O | 2 × size of the intermediate result | none |
| memory | small | each operator needs buffers |
| possible for | all operators | not for blocking operators such as sort (needs all input) |

**Demand-driven** (pull) pipelines call *next()* on the child; **producer-driven** (push) pipelines push tuples up. A **blocking** operator (sorting, the build phase of a hash join) must read all its input before producing output, so pipelining stops there.""")],
         examples=[Ex("Number of join trees", "How many join trees exist for 4 relations (all shapes, order of children counted)?", ["(2(n − 1))! / (n − 1)! with n = 4: 6! / 3!."], "**120**", verify=lambda: str(__import__("math").factorial(6) // __import__("math").factorial(3))),
                   Ex("Left-deep trees", "How many left-deep join orders exist for 5 relations?", ["n! = 5!."], "**120**", verify=lambda: str(__import__("math").factorial(5))),
                   Ex("Materialisation cost", "An intermediate result occupies 400 blocks. How many extra block transfers does materialising it cause compared with pipelining it (write once and read once)?", ["Write 400 blocks, then read them back."], "**800**", verify=lambda: str(2 * 400)),
                   Ex("GATE style: blocking", "Can the output of an external sort be pipelined to the parent before the sort has read all its input? Answer yes or no.", ["Sorting must see every tuple before it can output the smallest."], "**no**", verify=lambda: "no")],
         traps=[("Left-deep count is n!, all trees is bigger", "Do not mix them."),
                ("Pipelining is not free of memory", "Each operator keeps buffers."),
                ("Blocking operators break the pipeline", "Sort and hash build must finish first.")],
         quick=[("Left-deep join orders for n relations number", ["n!", "2^n", "n²", "n"], 0, "Any order of relations."),
                ("Pipelining avoids", ["writing intermediate results to disk", "joins", "indexes", "sorting always"], 0, "Tuples flow to the parent."),
                ("Dynamic programming in join ordering keeps", ["the best plan for each subset of relations", "all plans", "one random plan", "the first plan"], 0, "Sharing sub-plans."),
                ("Which operator blocks a pipeline?", ["sort", "selection", "projection", "scan"], 0, "It needs all input.")],
         summary=["n relations have (2(n−1))!/(n−1)! join trees and n! left-deep orders.", "Optimisers use dynamic programming over subsets and interesting orders.", "Pipelining passes tuples on; materialisation writes and re-reads them.", "Blocking operators (sort, hash build) stop pipelining."],
         subs=["Join ordering & pipelining"], weight=4)
