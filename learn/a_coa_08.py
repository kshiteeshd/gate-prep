"""Computer Organization & Architecture · Module 8: Computer Arithmetic and Advanced Architectures (chapters 36-40)."""
import math

from learn import Ex
from learn.author import Author

A = Author("COA")
A.section("8. Computer Arithmetic and Advanced Architectures")


def booth_ops(multiplier, bits):
    """Number of add/subtract operations Booth's algorithm performs (transitions between adjacent bits, with an appended 0)."""
    m = (multiplier & (2 ** bits - 1)) << 1
    return sum(1 for i in range(bits) if ((m >> i) & 1) != ((m >> (i + 1)) & 1))


def booth_mul(a, b, bits):
    A_, Q, q1, M = 0, b & (2 ** bits - 1), 0, a & (2 ** bits - 1)
    mask = 2 ** bits - 1
    for _ in range(bits):
        q0 = Q & 1
        if (q0, q1) == (1, 0):
            A_ = (A_ - M) & mask
        elif (q0, q1) == (0, 1):
            A_ = (A_ + M) & mask
        q1 = q0
        sign = A_ >> (bits - 1)
        Q = (Q >> 1) | ((A_ & 1) << (bits - 1))
        A_ = (A_ >> 1) | (sign << (bits - 1))
    r = (A_ << bits) | Q
    return r - 2 ** (2 * bits) if r >> (2 * bits - 1) else r


# =============================================================================================== 8.1
A.chapter("Integer Multiplication and Booth's Algorithm", "8.1 Integer Multiplication and Booth's Algorithm")

A.lesson("coa-booth", "Shift-and-add multiplication and Booth's algorithm for signed numbers",
         key="Binary multiplication adds shifted copies of the multiplicand, one for each 1 in the multiplier. Booth's algorithm handles 2's complement numbers: scan the multiplier bits Q0 and Q-1; the pair 10 subtracts the multiplicand, 01 adds it, 00 and 11 only shift. The number of add or subtract steps equals the number of transitions in the multiplier bit string.",
         defs=[("Partial product", "The multiplicand multiplied by one multiplier bit, shifted to the position of that bit."),
               ("Booth's algorithm", "A signed multiplication method that recodes runs of 1s in the multiplier as one subtraction at the start and one addition after the end of the run."),
               ("Booth recoding", "Replacing each pair of adjacent multiplier bits (Q0, Q-1) by an operation: 10 subtract, 01 add, 00 or 11 nothing.")],
         parts=[dict(h="Shift-and-add", md="""For n-bit operands the product has 2n bits. A sequential multiplier has registers A (accumulator, n bits), Q (multiplier, n bits) and M (multiplicand) and repeats n times: if Q0 = 1 then A <- A + M; shift A and Q right together. It takes n cycles and about n additions in the worst case (each 1 in the multiplier). An **array multiplier** adds all partial products in parallel using `n^2` AND gates and about `n(n - 1)` full adders, finishing in a time proportional to n."""),
               dict(h="Booth's algorithm", md="""Registers: A = 0, Q = multiplier, an extra bit Q-1 = 0, M = multiplicand. Repeat n times: look at (Q0, Q-1). **10**: A <- A - M. **01**: A <- A + M. **00 or 11**: no arithmetic. Then **arithmetic shift right** A, Q and Q-1 together (the sign of A is kept). After n steps the 2n-bit product is in A:Q. The method works for negative multipliers and multiplicands directly. A long run of 1s needs only two operations, so numbers like 0111110 are fast."""),
               dict(h="Counting operations", md="""Number of add/subtract steps = number of times adjacent bits of the multiplier (with an appended 0 at the right) differ. Multiplier `0110` has pattern 0110|0, transitions at positions: 0-1 differ, 1-1 same, 1-0 differ, 0-0 same: 2 operations (subtract then add). For `0101` there are 4 operations, the worst case. **Bit-pair (radix-4) recoding** halves the number of steps by examining three bits and giving digits -2, -1, 0, +1, +2.""")],
         examples=[Ex("Booth steps", "How many add or subtract operations does Booth's algorithm perform for the 8-bit multiplier 01110110?", ["Append a 0 on the right: 011101100.", "Count adjacent bit changes: 0-1, 1-0, 0-1, 1-0 gives 4."], "**4**", verify=lambda: booth_ops(0b01110110, 8)),
                   Ex("Worst case", "For an 8-bit multiplier, what is the maximum number of add/subtract steps in Booth's algorithm?", ["The pattern 01010101 changes at every position: 8 operations."], "**8**", verify=lambda: max(booth_ops(m, 8) for m in range(256))),
                   Ex("Signed product", "Using Booth's algorithm with 4-bit operands, multiply -3 by 5 (multiplicand -3, multiplier 5). What is the 8-bit result as a decimal value?", ["Running the algorithm for 4 steps gives A:Q = 11110001.", "That pattern is -15."], "**-15**", verify=lambda: booth_mul(-3, 5, 4)),
                   Ex("Another product", "Multiply -7 by -6 with 4-bit Booth multiplication. What is the decimal result? (the true result needs 6 bits so use 4-bit operands that can hold -7 and -6)", ["The 8-bit product is 00101010.", "That is 42."], "**42**", verify=lambda: booth_mul(-7, -6, 4)),
                   Ex("Array multiplier", "How many AND gates does a 16 x 16 array multiplier use to form the partial products?", ["16 x 16 = 256."], "**256**", verify=lambda: 16 * 16)],
         traps=[("Using a logical right shift in Booth's algorithm", "The shift is arithmetic: the sign bit is replicated."),
                ("Swapping the add and subtract cases", "10 means a run of 1s begins: subtract."),
                ("Counting the number of 1s as the operation count", "Booth counts transitions, not 1s.")],
         quick=[("In Booth's algorithm, bit pair 01 means", ["subtract M", "add M", "shift only", "stop"], 1, "A run of 1s has ended."),
                ("Product width of two n-bit numbers is", ["n", "n + 1", "2n", "n^2"], 2, "Double length."),
                ("The shifts in Booth's algorithm are", ["logical", "arithmetic", "rotates", "none"], 1, "Sign must be preserved."),
                ("Booth's algorithm is fastest for multipliers with", ["alternating bits", "long runs of 1s", "all zeros only", "random bits"], 1, "Few transitions.")],
         summary=["Product of n-bit numbers has 2n bits.", "Shift-and-add: add M when Q0 = 1, then shift.", "Booth: 10 subtract, 01 add, 00 or 11 shift only.", "Booth's shifts are arithmetic.", "Number of operations = transitions in the multiplier."],
         widget="none", hint="", subs=["Booth multiplication"], weight=4)

# =============================================================================================== 8.2
A.chapter("Division and Floating-Point Arithmetic", "8.2 Division and Floating-Point Arithmetic")

A.lesson("coa-division-fp", "Restoring and non-restoring division and floating-point addition and multiplication",
         key="Restoring division of an n-bit dividend takes n steps: shift the remainder and quotient left, subtract the divisor, and restore the remainder if it goes negative. Floating-point addition aligns the smaller exponent with the larger by shifting its mantissa, adds the mantissas, normalises and rounds; multiplication adds exponents and multiplies mantissas.",
         defs=[("Restoring division", "A division method that subtracts the divisor and adds it back (restores) when the result is negative, producing one quotient bit per step."),
               ("Normalisation", "Shifting the mantissa so that its leading bit is 1 and adjusting the exponent to keep the value."),
               ("Guard bits", "Extra bits kept beyond the mantissa during alignment and addition so that rounding is accurate.")],
         parts=[dict(h="Division", md="""Registers: A (remainder, n bits, starts at 0), Q (dividend, then quotient), M (divisor). Repeat n times: shift AQ left one bit; A <- A - M; if A < 0 then Q0 <- 0 and A <- A + M (restore) else Q0 <- 1. At the end Q holds the quotient and A the remainder. **Non-restoring division** avoids the restore: if A was negative, add M next time instead of subtracting. Both take n steps. Division is slower than multiplication."""),
               dict(h="Floating-point addition", md="""Steps: (1) compare exponents; (2) shift the mantissa of the smaller number right by the exponent difference; (3) add or subtract the mantissas; (4) normalise the result (shift and adjust the exponent); (5) round; (6) check for overflow or underflow. Example: `1.01 x 2^3 + 1.10 x 2^1`: shift the second right by 2 to get `0.0110 x 2^3`; add: `1.0100 + 0.0110 = 1.1010 x 2^3`.

For multiplication: add the exponents (subtract the bias once in IEEE), multiply the mantissas, normalise and round, XOR the signs. Division subtracts exponents and divides mantissas."""),
               dict(h="Errors and ranges", md="""Rounding gives errors up to half a unit in the last place (ulp). Floating-point addition is **not associative**: `(a + b) + c` may differ from `a + (b + c)`, as when a is huge and b, c are small. Cancellation in subtraction of nearly equal numbers loses significant digits. IEEE single precision has about 7 decimal digits of precision and range up to about `3.4 x 10^38`. Overflow gives infinity; underflow gives a denormal or zero.""")],
         examples=[Ex("Division steps", "How many steps does restoring division need for a 16-bit dividend?", ["One quotient bit per step: 16."], "**16**", verify=lambda: 16),
                   Ex("Restoring division", "Divide 13 (1101) by 3 (0011) with 4-bit restoring division. What are the quotient and remainder?", ["13 = 4 x 3 + 1.", "Quotient 4, remainder 1."], "**quotient 4, remainder 1**", verify=lambda: "quotient %d, remainder %d" % divmod(13, 3)),
                   Ex("FP alignment", "In the addition 1.01 x 2^5 + 1.11 x 2^2 (binary mantissas), by how many places is the smaller number's mantissa shifted right?", ["Exponent difference 5 - 2 = 3."], "**3**", verify=lambda: 5 - 2),
                   Ex("FP addition result", "Add 1.1 x 2^2 (6) and 1.0 x 2^1 (2) in binary floating point. What is the sum as a decimal?", ["Shift 1.0 x 2^1 to 0.1 x 2^2.", "1.1 + 0.1 = 10.0 x 2^2 = 8."], "**8**", verify=lambda: 6 + 2),
                   Ex("FP multiplication exponent", "In IEEE single precision the stored exponents of two operands are 130 and 125. What is the stored exponent of the product before normalisation?", ["130 + 125 - 127 = 128."], "**128**", verify=lambda: 130 + 125 - 127)],
         traps=[("Shifting the larger mantissa", "The mantissa with the smaller exponent is the one shifted right."),
                ("Adding biased exponents without subtracting the bias", "The bias must be removed once in multiplication."),
                ("Assuming floating-point addition is associative", "Rounding makes the order matter.")],
         quick=[("Restoring division produces", ["one quotient bit per step", "the quotient in one step", "no remainder", "two bits per step"], 0, "n steps for n bits."),
                ("Before adding two floating-point numbers you", ["align the exponents", "square them", "multiply them", "negate them"], 0, "Equalise the exponents."),
                ("Non-restoring division avoids", ["the shift", "the restore step", "the subtraction", "the quotient"], 1, "It adds the divisor in the next step instead."),
                ("Cancellation occurs when", ["adding large numbers", "subtracting nearly equal numbers", "multiplying", "dividing by one"], 1, "Leading digits vanish.")],
         summary=["Division takes n steps for n bits.", "Restoring division restores the remainder when it goes negative.", "FP add: align, add, normalise, round.", "FP multiply: add exponents (minus bias), multiply mantissas.", "FP addition is not associative."],
         widget="ieee", hint="", subs=["Floating-point arithmetic"], weight=4)

# =============================================================================================== 8.3
A.chapter("Instruction-Level Parallelism", "8.3 Instruction-Level Parallelism")

A.lesson("coa-ilp", "Superscalar, VLIW and dynamic scheduling: instruction-level parallelism",
         key="Instruction-level parallelism (ILP) executes several instructions at once. A superscalar processor issues up to w instructions per cycle by hardware, so its ideal CPI is 1/w. A VLIW processor packs independent operations into a long instruction chosen by the compiler. The achievable speedup is limited by dependences and branches.",
         defs=[("Superscalar", "A processor that can issue and complete more than one instruction per clock cycle, found dynamically by hardware."),
               ("VLIW", "Very long instruction word: one wide instruction that holds several independent operations, scheduled by the compiler."),
               ("Out-of-order execution", "Executing instructions in an order different from program order when their operands are ready, while retiring results in order.")],
         parts=[dict(h="Issue width and IPC", md="""For an issue width `w`, the ideal IPC (instructions per cycle) is w and the ideal CPI is `1/w`. A 4-wide machine at 3 GHz can reach 12 billion instructions per second. Real IPC is lower because of dependences, branch mispredictions, cache misses and structural limits. Execution time = `IC x CPI / f` with CPI = 1/IPC. For an average IPC of 2.5, CPI = 0.4."""),
               dict(h="Dynamic scheduling and renaming", md="""Hardware techniques: **register renaming** removes WAR and WAW hazards by giving each result a new physical register; a **reservation station** holds instructions until operands arrive (Tomasulo's algorithm); a **reorder buffer** lets instructions finish out of order but commit in order, which keeps exceptions precise; **speculation** executes instructions beyond a predicted branch and discards them if the prediction was wrong. A **scoreboard** tracks hazards without renaming."""),
               dict(h="VLIW and limits", md="""| Aspect | Superscalar | VLIW |
|---|---|---|
| scheduling | hardware (run time) | compiler (compile time) |
| hardware complexity | high | low |
| code compatibility | binary compatible across designs | tied to one machine |
| code size | normal | larger (empty slots) |

The **dependence chain** and the number of independent instructions in a window bound the ILP. A critical path of length `L` cycles gives a minimum time of `L` however wide the machine. With a window of `W` instructions and a dependence graph, the maximum IPC = instructions / critical-path length.""")],
         examples=[Ex("Ideal CPI", "What is the ideal CPI of a 4-issue superscalar processor?", ["1 / 4 = 0.25."], "**0.25**", verify=lambda: 1 / 4),
                   Ex("Execution time", "A program of 6 x 10^9 instructions runs at an average IPC of 2 on a 3 GHz machine. What is the time in seconds?", ["Cycles = 3 x 10^9.", "Time = 1 s."], "**1**", verify=lambda: 6e9 / 2 / 3e9),
                   Ex("Maximum IPC", "A code window of 12 instructions has a longest dependence chain of 4 instructions (each 1 cycle). What is the maximum IPC?", ["12 instructions in at least 4 cycles.", "IPC = 3."], "**3**", verify=lambda: 12 / 4),
                   Ex("Speedup from width", "A 2-issue machine has an IPC of 1.6 and a 4-issue machine has 2.4 on the same code and clock. What is the speedup of the 4-issue machine over the 2-issue one?", ["2.4 / 1.6 = 1.5."], "**1.5**", verify=lambda: 2.4 / 1.6),
                   Ex("VLIW slots", "A VLIW instruction has 4 slots and 60% of slots are filled on average. How many useful operations per instruction on average?", ["4 x 0.6 = 2.4."], "**2.4**", verify=lambda: 4 * 0.6)],
         traps=[("Thinking IPC can exceed the issue width", "IPC is bounded by w."),
                ("Ignoring dependences when computing the speedup", "The critical path sets a minimum time."),
                ("Believing VLIW hardware finds parallelism", "The compiler does it, which is why VLIW code is less portable.")],
         quick=[("A superscalar processor issues", ["one instruction per cycle", "several instructions per cycle", "no instructions", "only branches"], 1, "Width greater than one."),
                ("Register renaming removes", ["RAW hazards", "WAR and WAW hazards", "structural hazards", "branches"], 1, "Name dependences."),
                ("In VLIW, scheduling is done by", ["the hardware", "the compiler", "the OS", "the cache"], 1, "At compile time."),
                ("A reorder buffer ensures", ["in-order commit", "faster clocks", "bigger caches", "no branches"], 0, "Exceptions stay precise.")],
         summary=["Issue width w gives ideal IPC w and CPI 1/w.", "Dynamic scheduling uses renaming, reservation stations and a reorder buffer.", "VLIW relies on the compiler.", "Dependences limit IPC: IPC <= instructions / critical path.", "Speculation executes beyond predicted branches."],
         widget="none", hint="", subs=["Instruction-level parallelism"], weight=3)

# =============================================================================================== 8.4
A.chapter("Parallel Architectures and Flynn's Taxonomy", "8.4 Parallel Architectures and Flynn's Taxonomy")

A.lesson("coa-flynn", "Flynn's classification, vector and SIMD machines and parallel speedup",
         key="Flynn classifies machines by instruction streams and data streams: SISD (one of each, a uniprocessor), SIMD (one instruction on many data, vector or GPU), MISD (rare) and MIMD (many instruction streams on many data, multiprocessors and clusters). Speedup S = T1/Tp, efficiency E = S/p, and Amdahl's law limits both.",
         defs=[("SIMD", "Single instruction, multiple data: one instruction operates on many data elements at the same time."),
               ("MIMD", "Multiple instruction, multiple data: several processors execute their own instructions on their own data."),
               ("Efficiency", "The speedup divided by the number of processors: how much of each processor is usefully employed.")],
         parts=[dict(h="Flynn's four classes", md="""| Class | Instruction streams | Data streams | Example |
|---|---|---|---|
| SISD | 1 | 1 | classic uniprocessor |
| SIMD | 1 | many | vector unit, GPU, array processor |
| MISD | many | 1 | rare (fault-tolerant pipelines) |
| MIMD | many | many | multicore, cluster |

MIMD machines are **shared memory** (one address space, such as multicore, and further split into UMA and NUMA) or **distributed memory** (message passing). SIMD needs one control unit and many processing elements; a vector processor applies one instruction to a whole vector register."""),
               dict(h="Speedup and efficiency", md="""`S = T_1 / T_p`; `E = S / p`. **Amdahl**: `S = 1 / ((1 - f) + f/p)`. **Gustafson**: `S = p - a(p - 1)` for serial fraction a of the parallel run time. Vector machines save time by amortising instruction fetch and decode over `n` elements: a vector add of length n takes `startup + n` cycles rather than `n x (loop cost)`. With 64-element vector registers, a 1000-element loop needs `ceil(1000/64) = 16` vector operations."""),
               dict(h="Communication and scaling", md="""Parallel programs also pay for **communication**, **synchronisation** and **load imbalance**; speedup can fall below Amdahl's prediction. **Strong scaling** fixes the problem size and adds processors; **weak scaling** grows the problem with the processors. An interconnection network is judged by diameter, bisection width and degree: a hypercube of `2^d` nodes has diameter d and degree d; a 2D mesh of `n x n` has diameter `2(n - 1)`.""")],
         examples=[Ex("Classify", "A GPU applies the same instruction to thousands of data elements. Which Flynn class is it? (answer the four-letter code)", ["One instruction stream, many data streams."], "**SIMD**", verify=lambda: "SIMD"),
                   Ex("Parallel speedup", "A program takes 100 s on one processor and 16 s on 8 processors. What are the speedup and the efficiency (as a percent)? Answer as 'speedup, efficiency'.", ["S = 100/16 = 6.25.", "E = 6.25/8 = 78.125 percent, about 78."], "**6.25 and 78**", verify=lambda: "%.2f and %d" % (100 / 16, round(6.25 / 8 * 100))),
                   Ex("Vector operations", "How many vector instructions with 64-element registers are needed to add two arrays of 1000 elements?", ["ceil(1000/64) = 16."], "**16**", verify=lambda: math.ceil(1000 / 64)),
                   Ex("Hypercube", "How many nodes does a 6-dimensional hypercube have and what is its diameter? Answer as 'nodes and diameter'.", ["2^6 = 64 nodes.", "Diameter equals the dimension, 6."], "**64 and 6**", verify=lambda: "%d and %d" % (2 ** 6, 6)),
                   Ex("Mesh diameter", "What is the diameter of a 2D mesh of 8 x 8 nodes (without wrap-around)?", ["2 (n - 1) = 2 x 7 = 14."], "**14**", verify=lambda: 2 * (8 - 1))],
         traps=[("Calling a multicore PC SIMD", "Multicore processors are MIMD (each core runs its own instructions)."),
                ("Expecting linear speedup", "Serial parts and communication limit it."),
                ("Confusing UMA and NUMA", "UMA has the same access time to all memory; NUMA does not.")],
         quick=[("Flynn's MIMD means", ["one instruction on many data", "many instructions on many data", "one instruction one datum", "many instructions on one datum"], 1, "Independent processors."),
                ("Efficiency =", ["speedup x p", "speedup / p", "p / speedup", "speedup + p"], 1, "Fraction of ideal."),
                ("A vector processor saves", ["instruction fetch and decode for many elements", "all memory accesses", "the clock", "the cache"], 0, "One instruction covers a vector."),
                ("A hypercube of dimension d has diameter", ["d", "2d", "2^d", "d^2"], 0, "One hop per differing address bit.")],
         summary=["Flynn: SISD, SIMD, MISD, MIMD.", "Multicores and clusters are MIMD; GPUs and vector units are SIMD.", "S = T1/Tp; E = S/p.", "Amdahl limits speedup by the serial fraction.", "Hypercube diameter = dimension; mesh diameter = 2(n - 1)."],
         widget="none", hint="", subs=["Parallel architectures"], weight=3)

# =============================================================================================== 8.5
A.chapter("Multiprocessors and Cache Coherence", "8.5 Multiprocessors and Cache Coherence")

A.lesson("coa-coherence", "Shared-memory multiprocessors, snooping and the MESI protocol",
         key="In a shared-memory multiprocessor each core has a private cache, so several caches may hold copies of one block. A coherence protocol keeps the copies consistent. Snooping protocols watch a shared bus; in MESI each block is Modified, Exclusive, Shared or Invalid. A write to a shared block invalidates the other copies (write-invalidate).",
         defs=[("Cache coherence", "The requirement that all processors see the same value for a memory location, so that a write is eventually seen by all and writes to one location are seen in one order."),
               ("Snooping", "A coherence mechanism in which every cache watches the bus for accesses to blocks it holds."),
               ("False sharing", "A loss of performance when unrelated variables in the same cache block are written by different cores, so the block bounces between caches.")],
         parts=[dict(h="MESI states", md="""| State | Meaning | Memory up to date? | Other copies? |
|---|---|---|---|
| Modified (M) | dirty, only this cache has it | no | none |
| Exclusive (E) | clean, only this cache has it | yes | none |
| Shared (S) | clean, possibly in other caches | yes | maybe |
| Invalid (I) | not valid | n/a | n/a |

Main transitions: a **read miss** with no other copy gives E; with another copy gives S (and an M copy must write back or supply the data and drop to S). A **write** to S sends an invalidate and becomes M; a write to E becomes M silently (no bus traffic); a snooped write makes any copy I."""),
               dict(h="Protocol choices", md="""| Choice | Options |
|---|---|
| write handling | write-invalidate (common) or write-update |
| scheme | snooping (bus, few cores) or directory (scalable) |
| memory | write-back with M state; write-through simplifies |

A **directory** keeps for every block a record of which caches hold it, avoiding broadcast, so it scales to many processors. The cost of coherence appears as extra misses ("coherence misses") and bus traffic. **Synchronisation** needs atomic instructions such as test-and-set or compare-and-swap, and **memory consistency models** define the order in which writes are seen."""),
               dict(h="Interconnect and false sharing", md="""Shared bus: simple, limited to a few cores. Crossbar and mesh networks scale further. **Uniform memory access (UMA)** gives all processors equal memory latency; **non-uniform (NUMA)** has local and remote memory. False sharing is avoided by padding variables to separate cache lines. Counting bus transactions: in a write-invalidate system, `n` consecutive writes by one processor to a block it already owns in M cause no further bus traffic.""")],
         examples=[Ex("MESI state after read", "Core A reads a block that no other cache holds. What state does A's copy enter? (write the letter)", ["No other copy exists: Exclusive."], "**E**", verify=lambda: "E"),
                   Ex("Second reader", "Core B then reads the same block. What state does A's copy enter? (write the letter)", ["Another cache now holds it: both copies Shared."], "**S**", verify=lambda: "S"),
                   Ex("Write", "Core B (holding S) now writes the block. What state does B enter and what state does A's copy enter? Answer as 'B then A'.", ["B invalidates other copies and becomes M; A becomes I."], "**M then I**", verify=lambda: "M then I"),
                   Ex("Bus transactions", "A core writes 50 times in a row to a block that it holds in the M state. How many bus transactions do these writes cause?", ["Writes to M need no bus transaction."], "**0**", verify=lambda: 0),
                   Ex("Directory size", "A directory with a full bit vector for each block of a shared memory uses one bit per processor. For 64 processors and 1,048,576 blocks, how many MB of directory bits are needed (1 MB = 2^20 bytes)?", ["64 x 2^20 bits = 2^26 bits = 2^23 bytes = 8 MB."], "**8**", verify=lambda: 64 * 2 ** 20 // 8 // 2 ** 20)],
         traps=[("Saying MESI needs memory to be updated on every write", "M means memory is stale."),
                ("Forgetting the invalidation on a write to S", "The other copies must become I."),
                ("Treating false sharing as a coherence bug", "It is correct but slow.")],
         quick=[("In MESI a clean block held only by one cache is", ["M", "E", "S", "I"], 1, "Exclusive."),
                ("Write-invalidate means a write", ["updates all copies", "invalidates other copies", "writes to memory only", "stalls the bus"], 1, "Others drop the block."),
                ("A directory protocol is used for", ["few cores on a bus", "many processors", "single processors", "DMA only"], 1, "It avoids broadcast."),
                ("False sharing is caused by", ["unrelated variables in the same block", "a TLB miss", "page faults", "branch misprediction"], 0, "The block ping-pongs.")],
         summary=["Coherence keeps private cache copies consistent.", "MESI: Modified, Exclusive, Shared, Invalid.", "A write to S invalidates other copies; E to M is silent.", "Snooping uses a bus; directories scale.", "False sharing hurts performance, not correctness."],
         widget="none", hint="", subs=["Multiprocessor coherence"], weight=3)
