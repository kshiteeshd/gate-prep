"""Computer Organization & Architecture · Module 5: Cache Memory (chapters 21-25)."""
import math
from collections import OrderedDict

from learn import Ex
from learn.author import Author

A = Author("COA")
A.section("5. Cache Memory")


def lg(x):
    return int(math.log2(x))


def simulate(addrs, sets, ways, block, policy="LRU"):
    """Returns the number of hits for a set-associative cache (policy LRU or FIFO), addresses in bytes."""
    cache = [OrderedDict() for _ in range(sets)]
    hits = 0
    for a in addrs:
        b = a // block
        s = cache[b % sets]
        if b in s:
            hits += 1
            if policy == "LRU":
                s.move_to_end(b)
        else:
            if len(s) >= ways:
                s.popitem(last=False)
            s[b] = 1
    return hits


# =============================================================================================== 5.1
A.chapter("Memory Hierarchy and Locality", "5.1 Memory Hierarchy and Locality")

A.lesson("coa-hierarchy", "The memory hierarchy, locality of reference and block transfer",
         key="Memory is arranged in levels: registers, cache, main memory and disk, each larger, slower and cheaper per byte than the one above. It works because programs show temporal locality (an item used now is used again soon) and spatial locality (nearby items are used soon), so most accesses hit in the small fast levels.",
         analogy=("📚", "A desk, a shelf and a library", "You keep the book you are reading open on the desk, the course books on a shelf and the rest in the library. Most of the time you find what you need on the desk, so the library trip is rare."),
         defs=[("Temporal locality", "A recently accessed item is likely to be accessed again soon."),
               ("Spatial locality", "Items near a recently accessed item are likely to be accessed soon."),
               ("Block (line)", "The unit of data moved between two adjacent levels of the hierarchy, such as a cache line.")],
         parts=[dict(h="The levels", md="""| Level | Typical size | Typical access time |
|---|---|---|
| registers | under 1 KB | under 1 ns |
| L1 cache | 32 KB | 1 to 2 ns |
| L2 or L3 cache | 256 KB to 32 MB | 4 to 40 ns |
| main memory (DRAM) | GBs | 50 to 100 ns |
| disk or SSD | TBs | 0.1 ms to 10 ms |

Moving down: capacity grows, speed falls and cost per bit falls. Data is copied up in blocks: a miss at one level fetches a whole block from the next level, exploiting spatial locality. The hierarchy gives an access time close to the fastest level at a cost close to the cheapest."""),
               dict(h="Locality in code", md="""A loop over an array shows spatial locality in the array and temporal locality in the loop code and the loop variables. A scan of N words with a block of b words has about `N / b` misses (one per block) if the array is not cached at the start. Walking a matrix by rows (the layout in C) uses each fetched block fully; walking by columns touches a different block each time and has many more misses when the row is longer than the cache."""),
               dict(h="Hit and miss terms", md="""A **hit** is an access found in the level; the **hit ratio** is hits divided by accesses; the **miss ratio** is `1 - hit ratio`. The **miss penalty** is the extra time to bring the block from the next level. The **hit time** is the time to access the level when it hits. Inclusion means every block in the cache is also in the next level. Data written to a block must eventually reach the lower levels (see 5.4).""")],
         examples=[Ex("Misses when scanning", "A program reads 4096 consecutive words once. The block size is 16 words and the cache starts empty. How many misses occur?", ["One miss per block.", "4096 / 16 = 256."], "**256**", verify=lambda: 4096 // 16),
                   Ex("Hit ratio", "Out of 5000 memory references, 4750 are found in the cache. What is the hit ratio?", ["4750 / 5000 = 0.95."], "**0.95**", verify=lambda: 4750 / 5000),
                   Ex("Hit ratio of a scan", "A loop reads each word of an array twice in a row, with 8-word blocks and an empty cache. What is the hit ratio for the 8 reads of one block (16 accesses)?", ["Only the first access to the block misses: 1 miss.", "Hits = 15 out of 16 = 0.9375."], "**0.9375**", verify=lambda: 15 / 16),
                   Ex("Blocks", "How many blocks of 64 bytes are there in a 32 KB cache?", ["32768 / 64 = 512."], "**512**", verify=lambda: 32 * 1024 // 64),
                   Ex("Column walk", "A 1024 x 1024 integer matrix (4-byte ints, row major) is read down a column with 64-byte blocks and a cache too small to hold all rows. How many accesses in one column pass miss in the worst case (every access)?", ["Each access is in a different row, so a different block.", "1024 misses."], "**1024**", verify=lambda: 1024)],
         traps=[("Mixing up temporal and spatial locality", "Temporal: the same item again; spatial: nearby items."),
                ("Counting one miss per access in a sequential scan", "A block fetch serves b consecutive words."),
                ("Using access time of the lower level as the hit time", "Hit time belongs to the level that hits.")],
         quick=[("Spatial locality is exploited by", ["bigger blocks", "write-back", "smaller registers", "LRU only"], 0, "A block brings neighbours."),
                ("A loop variable accessed repeatedly shows", ["spatial locality", "temporal locality", "no locality", "stride access"], 1, "Same item reused."),
                ("Moving down the hierarchy, cost per byte", ["rises", "falls", "stays", "doubles"], 1, "Cheaper and slower."),
                ("Miss ratio equals", ["hit ratio", "1 - hit ratio", "hit ratio squared", "hits x misses"], 1, "Complement.")],
         summary=["Hierarchy: registers, cache, memory, disk.", "It works because of temporal and spatial locality.", "Blocks move between levels.", "Sequential scans miss once per block.", "Miss ratio = 1 - hit ratio."],
         widget="cache", hint="", subs=["Memory hierarchy", "Concepts"], weight=3)

# =============================================================================================== 5.2
A.chapter("Cache Mapping and Address Breakdown", "5.2 Cache Mapping and Address Breakdown")

A.lesson("coa-cache-mapping", "Direct, associative and set-associative mapping and the address fields",
         key="A memory address splits into tag, index (set) and block offset. Offset bits = log2 of the block size; index bits = log2 of the number of sets; the tag takes the rest. Direct mapped means one line per set, fully associative means one set containing every line, and k-way set associative means k lines per set. The number of sets = cache size / (block size x associativity).",
         defs=[("Tag", "The high-order address bits stored with a cache line and compared with the address to detect a hit."),
               ("Set index", "The address bits that select the set in which the block may be placed."),
               ("Associativity", "The number of cache lines in a set, that is, the number of places a block may occupy.")],
         parts=[dict(h="Address breakdown", md="""For a physical address of A bits, block size B bytes, cache size C bytes and associativity k:

| Field | Bits |
|---|---|
| block offset | log2 B |
| number of sets S | C / (B k) |
| index | log2 S |
| tag | A - index - offset |

Direct mapped: k = 1, S = number of lines. Fully associative: S = 1, no index, tag = A - offset. Total tag storage = number of lines x tag bits; add 1 valid bit per line (and a dirty bit for write-back)."""),
               dict(h="Placement and comparison", md="""A block with block number `m` goes to set `m mod S`. Direct mapped needs one comparator and has the fastest access but conflict misses; fully associative needs a comparator for every line and has the fewest conflicts; set associative needs k comparators. Doubling associativity at fixed capacity halves the number of sets, removing one index bit and adding one tag bit."""),
               dict(h="Sizing the cache", md="""**Total bits of storage** = lines x (data bits + tag bits + status bits). For a 32 KB direct-mapped cache with 64-byte lines and 32-bit addresses: lines = 512, offset 6 bits, index 9 bits, tag 17 bits; tag array = 512 x (17 + 1 valid) bits = 9216 bits, data 262144 bits. Questions often ask for the tag size, the number of tag comparators, or which address maps where.""")],
         examples=[Ex("Tag bits", "A direct-mapped cache of 16 KB has 32-byte blocks and a 32-bit address. How many tag bits are there?", ["Lines = 16384 / 32 = 512, so 9 index bits.", "Offset 5 bits.", "Tag = 32 - 9 - 5 = 18."], "**18**", verify=lambda: 32 - lg(16384 // 32) - lg(32)),
                   Ex("Set-associative sets", "A 4-way set-associative cache has 64 KB capacity and 64-byte blocks. How many sets does it have?", ["64 KB / (64 x 4) = 65536 / 256 = 256."], "**256**", verify=lambda: 65536 // (64 * 4)),
                   Ex("Tag bits of the set-associative cache", "With a 32-bit address, how many tag bits does that cache need?", ["Offset 6 bits, index 8 bits.", "Tag = 32 - 14 = 18."], "**18**", verify=lambda: 32 - lg(256) - lg(64)),
                   Ex("Fully associative", "A fully associative cache has 4 KB capacity, 16-byte blocks and 32-bit addresses. How many tag bits does each line need?", ["Offset 4 bits, no index.", "Tag = 28."], "**28**", verify=lambda: 32 - lg(16)),
                   Ex("Tag store", "A direct-mapped cache has 256 lines, an 18-bit tag, and 1 valid bit per line. How many bits are in the tag store?", ["256 x 19 = 4864."], "**4864**", verify=lambda: 256 * (18 + 1)),
                   Ex("Where does a block go", "A direct-mapped cache has 128 lines. Block number 1000 maps to which line?", ["1000 mod 128 = 104."], "**104**", verify=lambda: 1000 % 128)],
         traps=[("Using bits of the block offset as part of the index", "Offset bits come first, then the index."),
                ("Dividing by block size only to find the sets", "Divide by block size times associativity."),
                ("Forgetting the valid bit in the tag store", "Each line has at least a valid bit.")],
         quick=[("Offset bits for 64-byte blocks", ["4", "5", "6", "8"], 2, "log2 64."),
                ("A fully associative cache has", ["many sets", "one set", "no tags", "no offset"], 1, "Any block anywhere."),
                ("Doubling associativity at fixed capacity", ["adds one index bit", "removes one index bit", "leaves the tag", "removes the offset"], 1, "Half the sets."),
                ("Block 77 in a direct-mapped cache of 16 lines goes to line", ["13", "5", "77", "0"], 0, "77 mod 16.")],
         summary=["Address = tag + index + offset.", "Offset = log2 block size; index = log2 sets.", "Sets = capacity / (block size x associativity).", "Direct: 1-way; fully associative: 1 set.", "Tag store = lines x (tag + status bits)."],
         widget="cache", hint="Change sizes and watch the address split.", subs=["Cache address breakdown"], weight=5)

# =============================================================================================== 5.3
A.chapter("Cache Performance and AMAT", "5.3 Cache Performance and AMAT")

A.lesson("coa-amat", "Average memory access time and the effect of the cache on CPI",
         key="Average memory access time AMAT = hit time + miss rate x miss penalty. The CPU time including memory stalls is IC x (CPI_base + memory references per instruction x miss rate x miss penalty) x clock period. Lowering the miss rate, the miss penalty or the hit time all lower AMAT.",
         defs=[("AMAT", "Average memory access time: the hit time plus the miss rate times the miss penalty."),
               ("Miss penalty", "The extra time needed to fetch a block from the next level when a miss occurs."),
               ("Memory stall cycles", "Cycles per instruction that the CPU waits for the memory system.")],
         parts=[dict(h="Formulas", md="""| Quantity | Formula |
|---|---|
| AMAT | hit time + miss rate x miss penalty |
| AMAT (alternative) | hit rate x hit time + miss rate x (hit time + miss penalty) |
| stall cycles per instruction | references per instruction x miss rate x miss penalty (cycles) |
| CPI with memory stalls | CPI_base + stall cycles per instruction |
| effective access time (no overlap, cache then memory) | h x t_c + (1 - h) x t_m or with simultaneous access: h t_c + (1 - h)(t_c + t_m) |

Read the question for the access scheme. **Simultaneous (parallel) access** starts the memory read with the cache read and uses t_m on a miss. **Hierarchical (sequential) access** first looks in the cache and on a miss reads the memory, so the miss costs t_c + t_m."""),
               dict(h="Typical computation", md="""Given hit time 1 cycle, miss rate 4% and miss penalty 100 cycles: AMAT = 1 + 0.04 x 100 = 5 cycles. If 30% of instructions are loads or stores, there are 1.3 references per instruction (one fetch plus 0.3 data); with base CPI 1 the CPI is `1 + 1.3 x 0.04 x 100 = 6.2`. If the clock is 2 GHz, time per instruction is 3.1 ns."""),
               dict(h="Improving AMAT", md="""| Goal | Technique |
|---|---|
| reduce the miss rate | larger cache, larger blocks (up to a limit), higher associativity, prefetching |
| reduce the miss penalty | multilevel caches, critical-word-first, read priority over writes |
| reduce the hit time | small and simple cache, avoid address translation in the hit path |

Larger blocks lower compulsory misses but raise the miss penalty and may raise conflict misses, so there is an optimum block size.""")],
         examples=[Ex("AMAT", "Hit time 2 ns, miss rate 5%, miss penalty 80 ns. What is the AMAT in ns?", ["2 + 0.05 x 80 = 6."], "**6**", verify=lambda: 2 + 0.05 * 80),
                   Ex("CPI with memory stalls", "Base CPI 1.2, 1.3 memory references per instruction, miss rate 3%, miss penalty 50 cycles. What is the CPI?", ["Stalls = 1.3 x 0.03 x 50 = 1.95.", "CPI = 3.15."], "**3.15**", verify=lambda: round(1.2 + 1.3 * 0.03 * 50, 2)),
                   Ex("Parallel access", "Cache access 10 ns, memory access 100 ns, hit ratio 0.9, with the memory read started in parallel with the cache lookup. What is the average access time in ns?", ["0.9 x 10 + 0.1 x 100 = 19."], "**19**", verify=lambda: round(0.9 * 10 + 0.1 * 100, 1)),
                   Ex("Sequential access", "The same system accesses memory only after a cache miss. What is the average access time in ns?", ["0.9 x 10 + 0.1 x (10 + 100) = 9 + 11 = 20."], "**20**", verify=lambda: round(0.9 * 10 + 0.1 * (10 + 100), 1)),
                   Ex("Execution time", "A program of 10^6 instructions has CPI 3.15 (with memory stalls) on a 1 GHz machine. What is the time in ms?", ["10^6 x 3.15 ns = 3.15 ms."], "**3.15**", verify=lambda: 1e6 * 3.15 / 1e9 * 1000)],
         traps=[("Applying the miss penalty to every access", "Only the missing fraction pays it."),
                ("Forgetting data references", "Per instruction there is one fetch plus any loads and stores."),
                ("Ignoring the access scheme", "Parallel and sequential schemes give different averages.")],
         quick=[("AMAT equals", ["hit time + miss rate x penalty", "miss rate x hit time", "hit rate x penalty", "penalty - hit time"], 0, "Standard formula."),
                ("Reducing the miss penalty can be done by", ["a second-level cache", "a smaller block", "fewer sets", "a slower clock"], 0, "L2 catches L1 misses."),
                ("1.4 references per instruction with a 2% miss rate and 50-cycle penalty add", ["1.4 cycles", "0.7 cycles", "1.0 cycles", "2.8 cycles"], 0, "1.4 x 0.02 x 50."),
                ("Larger blocks always", ["reduce misses", "increase penalty and may raise conflicts", "remove tags", "reduce the hit time"], 1, "There is an optimum.")],
         summary=["AMAT = hit time + miss rate x miss penalty.", "CPI = base CPI + references per instruction x miss rate x penalty.", "Parallel access: h t_c + (1 - h) t_m.", "Sequential access: h t_c + (1 - h)(t_c + t_m).", "Cut miss rate, penalty or hit time."],
         widget="cache", hint="", subs=["AMAT"], weight=5)

# =============================================================================================== 5.4
A.chapter("Replacement and Write Policies", "5.4 Replacement and Write Policies")

A.lesson("coa-replacement-write", "Replacement policies (LRU, FIFO) and write policies (write-through, write-back)",
         key="When a set is full a replacement policy picks the victim: LRU removes the least recently used block, FIFO the oldest loaded, random any. On a write, write-through updates both cache and memory, while write-back updates only the cache and sets a dirty bit, writing the block back when it is evicted. Write-allocate fetches the block on a write miss; no-write-allocate does not.",
         defs=[("LRU", "Least recently used: the replaced block is the one that has gone unused for the longest time."),
               ("Write-back", "A write policy in which a store updates only the cache and the modified (dirty) block is written to memory when it is replaced."),
               ("Write-through", "A write policy in which every store updates both the cache and the next level of memory.")],
         parts=[dict(h="Replacement", md="""| Policy | Rule | Notes |
|---|---|---|
| LRU | evict the least recently used block | good, needs age bits |
| FIFO | evict the block that has been in the cache longest | simple, may evict hot blocks |
| random | pick any | cheap, close to LRU in practice |
| optimal (Belady) | evict the block used farthest in the future | impossible in practice, the benchmark |

To simulate, keep each set as an ordered list. On a hit LRU moves the block to the most recent position while FIFO does not. Direct-mapped caches need no policy because there is one candidate."""),
               dict(h="Write policies", md="""| Property | Write-through | Write-back |
|---|---|---|
| memory updated | on every write | when the dirty block is evicted |
| traffic | high (a write buffer hides it) | low |
| consistency | memory always up to date | memory may be stale |
| extra bit | none | dirty bit |
| write miss handling | usually no-write-allocate | usually write-allocate |

With write-back, evicting a clean block needs no memory write. With write-through, a **write buffer** lets the CPU continue; it stalls only when the buffer is full. Memory traffic for a write-back cache = (misses + dirty evictions) x block size."""),
               dict(h="Counting traffic", md="""Suppose a program makes 1000 writes to the same block, and the block is evicted once. Write-through issues 1000 memory writes (word-sized). Write-back issues 1 block write. For streaming writes that never revisit a block, write-back moves each block once, write-through writes every word, so the difference depends on the number of words per block and on rewriting.""")],
         examples=[Ex("LRU hits", "A 4-line fully associative cache with 16-byte lines is empty. Byte addresses are accessed in this order: 0, 16, 32, 48, 0, 64, 16. With LRU how many hits occur?", ["Accesses 0 to 48 fill the cache (4 misses).", "0 hits; 64 evicts the LRU line, which is 16.", "Then 16 misses; total hits are 1."], "**1**", verify=lambda: simulate([0, 16, 32, 48, 0, 64, 16], 1, 4, 16, "LRU")),
                   Ex("FIFO hits", "The same sequence with FIFO replacement: how many hits?", ["FIFO order is 0, 16, 32, 48.", "Access 0 hits; 64 evicts 0, then 16 hits."], "**2**", verify=lambda: simulate([0, 16, 32, 48, 0, 64, 16], 1, 4, 16, "FIFO")),
                   Ex("Direct mapped", "A direct-mapped cache has 4 lines of 16 bytes. Byte addresses 0, 64, 0, 64, 0 are accessed. How many hits?", ["0 and 64 map to line 0, so each access evicts the other.", "No hits."], "**0**", verify=lambda: simulate([0, 64, 0, 64, 0], 4, 1, 16)),
                   Ex("Write traffic", "A program writes 8 times to each of 100 blocks (each block fits in the cache and is evicted once). How many memory writes of a whole word or block does write-through make versus write-back? Answer as write-through then write-back.", ["Write-through: 8 x 100 = 800 word writes.", "Write-back: 100 block writes."], "**800 and 100**", verify=lambda: "%d and %d" % (8 * 100, 100)),
                   Ex("Dirty bit", "A write-back cache with 512 lines needs how many extra bits for the dirty bits?", ["One per line."], "**512**", verify=lambda: 512)],
         traps=[("Updating LRU order on a FIFO hit", "FIFO order depends only on load time."),
                ("Thinking write-through needs a dirty bit", "Memory is always updated, so no dirty bit is needed."),
                ("Evicting in a direct-mapped cache by policy", "There is only one candidate line.")],
         quick=[("LRU evicts", ["the oldest loaded block", "the least recently used block", "a random block", "the largest block"], 1, "By recent use."),
                ("A dirty bit is needed for", ["write-through", "write-back", "both", "neither"], 1, "To know whether memory is stale."),
                ("Write-allocate on a write miss", ["fetches the block into the cache", "writes only to memory", "drops the write", "flushes the cache"], 0, "The block is brought in first."),
                ("A write buffer mainly helps", ["write-through", "write-back only", "LRU", "tags"], 0, "It hides the write latency.")],
         summary=["LRU evicts the least recently used, FIFO the oldest loaded.", "Write-through updates memory on every write.", "Write-back sets a dirty bit and writes on eviction.", "Write-back saves traffic when blocks are rewritten.", "Direct-mapped caches need no replacement policy."],
         widget="cache", hint="", subs=["Cache simulation", "Write policies"], weight=5)

# =============================================================================================== 5.5
A.chapter("Multilevel Caches and Cache Misses", "5.5 Multilevel Caches and Cache Misses")

A.lesson("coa-multilevel", "Multilevel caches, local and global miss rates and the three kinds of miss",
         key="A second-level cache catches the misses of L1 and lowers the miss penalty. The local miss rate of L2 is its misses over its own accesses; the global miss rate is its misses over all CPU references, equal to L1 miss rate times L2 local miss rate. AMAT = hit(L1) + miss(L1) x [hit(L2) + local miss(L2) x penalty(memory)]. Misses are compulsory, capacity or conflict.",
         defs=[("Local miss rate", "Misses in a cache divided by the accesses made to that cache."),
               ("Global miss rate", "Misses in a cache divided by the total number of memory references issued by the CPU."),
               ("Three Cs", "Compulsory (first reference), capacity (working set larger than the cache) and conflict (too many blocks for one set) misses.")],
         parts=[dict(h="Two-level formulas", md="""`AMAT = H1 + M1 x (H2 + M2 x P)` where H1, H2 are hit times, M1 is the L1 miss rate, M2 the **local** L2 miss rate and P the memory penalty. The global L2 miss rate is `M1 x M2`. Example: H1 = 1, M1 = 0.05, H2 = 10, M2 = 0.2, P = 100 gives AMAT = 1 + 0.05 x (10 + 20) = 2.5 cycles; the global L2 miss rate is 0.01. Without L2 the AMAT would be 1 + 0.05 x 100 = 6."""),
               dict(h="The three Cs", md="""| Kind | Cause | Remedy |
|---|---|---|
| compulsory | first access to a block | larger blocks, prefetch |
| capacity | the cache cannot hold the working set | larger cache |
| conflict | blocks compete for the same set | higher associativity |

A fully associative cache has no conflict misses. **Coherence** misses appear in multiprocessors. Doubling the associativity usually helps conflict misses most; doubling the size helps capacity misses."""),
               dict(h="Design choices", md="""L1 is small, fast and often split (I and D) with low associativity; L2 is larger, unified and more associative; L3 is shared. An **inclusive** hierarchy keeps every L1 block also in L2, an **exclusive** one does not duplicate. Because L2 sees only L1 misses, its local miss rate looks high even when the global miss rate is small, so compare caches with the global rate or the AMAT.""")],
         examples=[Ex("Two-level AMAT", "H1 = 1 cycle, L1 miss rate 5%, H2 = 10 cycles, L2 local miss rate 20%, memory penalty 100 cycles. What is the AMAT in cycles?", ["1 + 0.05 x (10 + 0.2 x 100) = 1 + 0.05 x 30 = 2.5."], "**2.5**", verify=lambda: 1 + 0.05 * (10 + 0.2 * 100)),
                   Ex("Global miss rate", "For the same system, what is the global L2 miss rate?", ["0.05 x 0.2 = 0.01."], "**0.01**", verify=lambda: round(0.05 * 0.2, 4)),
                   Ex("AMAT without L2", "What would the AMAT be without L2, with the same L1?", ["1 + 0.05 x 100 = 6."], "**6**", verify=lambda: 1 + 0.05 * 100),
                   Ex("Speedup of AMAT", "How many times lower is the AMAT with the L2 cache (two decimals)?", ["6 / 2.5 = 2.4."], "**2.4**", verify=lambda: round(6 / 2.5, 2)),
                   Ex("Kinds of misses", "A direct-mapped cache of 4 lines receives block numbers 0, 4, 0, 4. How many of the 4 accesses are misses, and how many of them are conflict misses? Answer misses then conflict misses.", ["Blocks 0 and 4 map to line 0; all four accesses miss.", "The first two are compulsory; the next two are conflict misses."], "**4 and 2**", verify=lambda: "%d and %d" % (4 - simulate([0, 4, 0, 4], 4, 1, 1), 2))],
         traps=[("Using the local L2 miss rate as the global one", "Multiply by the L1 miss rate."),
                ("Adding the L2 penalty to every access", "Only L1 misses reach L2."),
                ("Calling all repeated misses capacity misses", "A set conflict is a conflict miss even if the cache is not full.")],
         quick=[("Global L2 miss rate =", ["M1 + M2", "M1 x M2", "M2 / M1", "1 - M2"], 1, "Misses per CPU reference."),
                ("Conflict misses are removed in", ["direct-mapped caches", "fully associative caches", "small caches", "write-through caches"], 1, "Any block can go anywhere."),
                ("Compulsory misses can be reduced by", ["larger blocks and prefetching", "smaller cache", "write-back", "LRU"], 0, "Fetch ahead."),
                ("L2 is usually", ["smaller and faster than L1", "larger and slower than L1", "split like L1 always", "not a cache"], 1, "It trades speed for capacity.")],
         summary=["AMAT = H1 + M1 (H2 + M2 P).", "Global miss rate = M1 x M2.", "Compulsory, capacity and conflict are the three Cs.", "Larger blocks cut compulsory misses; associativity cuts conflicts.", "L2 lowers the miss penalty seen by L1."],
         widget="cache", hint="", subs=["Multilevel caches"], weight=4)
