"""Computer Organization & Architecture · Module 1: Fundamentals and Performance (chapters 1-5)."""
import math

from learn import Ex
from learn.author import Author

A = Author("COA")
A.section("1. Computer Fundamentals and Performance")


def lg(x):
    return int(math.log2(x))


# =============================================================================================== 1.1
A.chapter("Organization versus Architecture", "1.1 Organization versus Architecture")

A.lesson("coa-org-arch", "Computer organization and architecture, functional units and address space",
         key="Computer architecture is what a programmer sees: the instruction set, data types, addressing modes and registers. Computer organization is how it is built: control signals, bus widths, memory technology and pipelines. A von Neumann machine keeps instructions and data in one memory; a Harvard machine uses separate memories. With k address lines a machine reaches 2^k locations.",
         analogy=("🚗", "A car and its driver", "The pedals, gears and steering wheel are the architecture: they stay the same across models. The engine and gearbox inside are the organization, and they may change without the driver having to learn anything new."),
         defs=[("Computer architecture", "The attributes of a machine visible to the programmer, such as the instruction set, the number of registers and the addressing modes."),
               ("Computer organization", "The operational units and their interconnection that realise the architecture, invisible to the programmer."),
               ("Stored-program concept", "Instructions and data are held in the same memory as bit patterns, and the CPU fetches instructions from it one after another.")],
         parts=[dict(h="Functional units", md="""| Unit | Role |
|---|---|
| ALU | arithmetic and logic operations |
| control unit | decodes instructions, issues control signals |
| registers | fast storage inside the CPU |
| main memory | holds programs and data |
| I/O modules | connect devices |
| buses | address, data and control lines joining the units |

The **address bus** carries the location, the **data bus** carries the value, and the **control bus** carries read, write, interrupt and clock signals. The address bus is one-way (CPU to memory); the data bus is two-way."""),
               dict(h="Von Neumann and Harvard", md="""A von Neumann machine has one memory and one bus pair for instructions and data, so an instruction fetch and a data access cannot occur in the same cycle (the **von Neumann bottleneck**). A Harvard machine has separate instruction and data memories and buses, allowing both in one cycle; modern CPUs use it at the cache level (split instruction and data caches). Both are **stored-program** machines in the sense that programs can be loaded as data."""),
               dict(h="Address space and capacity", md="""A CPU with a k-bit address bus can address `2^k` locations. With byte addressing this is `2^k` bytes: 16 bits give 64 KB, 20 bits give 1 MB, 32 bits give 4 GB. The number of address lines needed for N locations is `ceil(log2 N)`. The data bus width equals the word read per access; the memory capacity does not depend on it unless the machine is word addressed, in which case capacity is `2^k x word size`.""")],
         examples=[Ex("Address space", "A CPU has a 32-bit address bus and is byte addressable. What is the maximum memory size in GB?", ["2^32 bytes.", "2^30 bytes is 1 GB, so 2^32 = 4 GB."], "**4**", verify=lambda: 2 ** 32 // 2 ** 30),
                   Ex("Address lines", "How many address lines are needed for a byte-addressable memory of 64 MB?", ["64 MB = 2^26 bytes.", "26 lines."], "**26**", verify=lambda: lg(64 * 2 ** 20)),
                   Ex("Word-addressable memory", "A machine is word addressable with 24 address bits and a 16-bit word. What is the memory capacity in MB?", ["2^24 words x 2 bytes = 2^25 bytes.", "2^25 bytes = 32 MB."], "**32**", verify=lambda: 2 ** 24 * 2 // 2 ** 20),
                   Ex("Locations from lines", "A memory has 18 address lines. How many locations can it address?", ["2^18 = 262144."], "**262144**", verify=lambda: 2 ** 18),
                   Ex("Bus width", "A 64-bit data bus transfers a word each cycle. How many bytes move in 100 cycles?", ["8 bytes per cycle x 100 = 800."], "**800**", verify=lambda: 64 // 8 * 100)],
         traps=[("Confusing organization with architecture", "The instruction set is architecture; the pipeline depth and bus widths are organization."),
                ("Using the data bus width to find memory size", "Capacity follows from the address lines, not the data lines."),
                ("Treating the address bus as two-way", "Addresses flow from the CPU to the memory; only data lines are bidirectional.")],
         quick=[("Which is part of the architecture", ["number of cache levels", "the instruction set", "bus clock frequency", "ALU circuit design"], 1, "It is visible to programmers."),
                ("A 20-bit address bus addresses", ["64 KB", "512 KB", "1 MB", "4 MB"], 2, "2^20 bytes."),
                ("The von Neumann bottleneck is caused by", ["a single memory path for instructions and data", "separate caches", "a pipelined ALU", "DMA"], 0, "Fetch and data access compete."),
                ("The data bus is", ["one-way CPU to memory", "bidirectional", "one-way memory to CPU", "unused for writes"], 1, "Reads and writes use it.")],
         summary=["Architecture is programmer-visible; organization is the implementation.", "Von Neumann: one memory; Harvard: separate memories.", "k address lines address 2^k locations.", "Address bus is one-way, data bus two-way.", "Capacity depends on address lines, not data width."],
         widget="none", hint="", subs=["Organization vs architecture"], weight=3)

# =============================================================================================== 1.2
A.chapter("Instruction Cycle and Registers", "1.2 Instruction Cycle and Registers")

A.lesson("coa-instruction-cycle", "The fetch, decode and execute cycle, special registers and micro-operations",
         key="Every instruction goes through fetch, decode, operand fetch (with indirect steps if needed) and execute. Fetch is MAR <- PC, MDR <- M[MAR], IR <- MDR and PC <- PC + length. The number of memory accesses per instruction is one for the fetch plus one for each memory operand and each indirection.",
         defs=[("Program counter (PC)", "The register holding the address of the next instruction to fetch."),
               ("Instruction register (IR)", "The register holding the instruction being decoded and executed."),
               ("MAR and MDR", "The memory address register holds the address of the access; the memory data register holds the data read or to be written.")],
         parts=[dict(h="The cycle step by step", md="""| Step | Register transfers |
|---|---|
| fetch | MAR <- PC; MDR <- M[MAR]; IR <- MDR; PC <- PC + 1 |
| decode | control unit reads the opcode in IR |
| indirect (if used) | MAR <- address field; MDR <- M[MAR]; use MDR as the address |
| operand fetch | MAR <- operand address; MDR <- M[MAR] |
| execute | ALU operation; result to register or memory |
| interrupt check | at the end, test for pending interrupts |

PC is incremented by the instruction length in bytes (4 for a fixed 32-bit instruction on a byte-addressable machine). MAR width equals the address bus width and MDR width equals the data bus width."""),
               dict(h="Counting memory accesses", md="""Memory accesses for one instruction = 1 (instruction fetch) + 1 per extra instruction word + 1 per memory operand read + 1 per indirection level + 1 if the result is written to memory. An `ADD X` with direct addressing reads one operand: 2 accesses. With indirect addressing it needs 3. A memory-to-memory instruction with two direct source operands and a memory destination makes 1 + 2 + 1 = 4."""),
               dict(h="Cycle timing", md="""If a memory access takes `t_m` and register-to-register transfers are negligible, an instruction with `a` memory accesses needs about `a x t_m`. The **machine cycle** is the time for one such step; the **instruction cycle** is the time for all steps. Interrupts are checked after the execute phase, so an interrupt waits until the current instruction finishes.""")],
         examples=[Ex("PC after instructions", "A program starts at address 1000 with fixed 4-byte instructions and no jumps. What is the PC after 25 instructions?", ["PC increases by 4 each time.", "1000 + 25 x 4 = 1100."], "**1100**", verify=lambda: 1000 + 25 * 4),
                   Ex("Memory accesses", "An instruction has one word and one direct memory operand (read only). How many memory accesses does it need?", ["Fetch 1, operand 1."], "**2**", verify=lambda: 1 + 1),
                   Ex("Indirect addressing", "The same instruction uses one level of indirect addressing for the operand. How many accesses?", ["Fetch 1, indirect pointer 1, operand 1."], "**3**", verify=lambda: 1 + 1 + 1),
                   Ex("Memory to memory", "An instruction ADD X, Y, Z (Z = X + Y, all direct, one word long) needs how many memory accesses?", ["Fetch 1, read X and Y 2, write Z 1."], "**4**", verify=lambda: 1 + 2 + 1),
                   Ex("Time", "Each memory access takes 20 ns. An instruction with 2-word encoding, one indirect operand and a memory write has how many accesses and how long (ns) is it?", ["Fetch 2 words = 2, pointer 1, operand 1, write 1: 5 accesses.", "5 x 20 = 100 ns."], "**5 accesses, 100 ns**", verify=lambda: "%d accesses, %d ns" % (2 + 1 + 1 + 1, (2 + 1 + 1 + 1) * 20))],
         traps=[("Forgetting the instruction fetch in the count", "Every instruction costs at least one memory access for the fetch."),
                ("Adding 1 to PC for a 4-byte instruction", "On a byte-addressable machine PC increases by the instruction length in bytes."),
                ("Checking interrupts mid-instruction", "Interrupts are recognised at the end of the instruction.")],
         quick=[("The PC holds", ["the current instruction", "the next instruction address", "the last data word", "the stack top"], 1, "It points to what is fetched next."),
                ("Indirect addressing adds", ["one memory access", "no accesses", "two registers", "a pipeline stage"], 0, "The pointer must be read first."),
                ("MDR holds", ["an address", "data read from or written to memory", "the opcode only", "the status flags"], 1, "It is the data buffer register."),
                ("Interrupts are checked", ["before fetch", "during decode", "at the end of an instruction", "never by hardware"], 2, "The instruction is completed first.")],
         summary=["Fetch: MAR <- PC, MDR <- M[MAR], IR <- MDR, PC <- PC + length.", "Each memory operand or indirection adds one access.", "PC advances by the instruction length in bytes.", "MAR width = address bus width; MDR width = data bus width.", "Interrupts are served after the instruction finishes."],
         widget="none", hint="", subs=["Instruction cycle"], weight=3)

# =============================================================================================== 1.3
A.chapter("Performance Metrics and CPI", "1.3 Performance Metrics and CPI")

A.lesson("coa-performance", "CPU time, CPI, MIPS and the performance equation",
         key="CPU time = instruction count x CPI / clock rate = IC x CPI x clock period. CPI is the average clock cycles per instruction, computed as the weighted sum of the CPIs of the instruction classes. MIPS = clock rate in MHz / CPI. Performance is the reciprocal of execution time, so machine X is n times faster than Y when Y takes n times longer.",
         defs=[("CPI", "The average number of clock cycles per instruction, equal to total cycles divided by instruction count."),
               ("MIPS", "Millions of instructions per second, equal to the clock rate in MHz divided by CPI."),
               ("Execution time", "The time to run a program: instruction count times CPI times the clock cycle time.")],
         parts=[dict(h="The performance equation", md="""`T = IC x CPI / f` where f is the clock frequency. Three factors control T: the number of instructions (set by the compiler and ISA), CPI (organisation and ISA), and clock rate (technology and organisation). Reducing one factor often raises another: a RISC machine increases IC but lowers CPI.

For a mix of classes with fractions `p_i` and cycle counts `c_i`: `CPI = sum p_i c_i`. Total cycles = IC x CPI. Time units: 1 MHz = 10^6 cycles per second; 1 GHz = 10^9; a clock of 500 MHz has a 2 ns period."""),
               dict(h="Comparing machines", md="""| Quantity | Formula |
|---|---|
| speedup of X over Y | T_Y / T_X |
| relative performance | 1 / T |
| MIPS | f (MHz) / CPI |
| native MIPS vs real speed | misleading across different ISAs |
| average CPI | total cycles / total instructions |

MIPS is a poor cross-machine measure because instructions differ in work. Compare using execution time of the same program. When the clock rate changes but the code does not, time scales with the period."""),
               dict(h="Common GATE patterns", md="""You will be given instruction classes with frequencies and CPIs and asked for the average CPI, the time for a stated number of instructions, or the change in time after a change such as replacing a slower class. Always compute **total cycles** first, then divide by frequency. If a modification adds instructions (say an extra compare), update both IC and CPI before using the formula.""")],
         examples=[Ex("Average CPI", "A program has 40% of instructions with CPI 1, 30% with CPI 2, 20% with CPI 3 and 10% with CPI 5. What is the average CPI?", ["0.4 + 0.6 + 0.6 + 0.5."], "**2.1**", verify=lambda: round(0.4 * 1 + 0.3 * 2 + 0.2 * 3 + 0.1 * 5, 2)),
                   Ex("Execution time", "A program of 2 x 10^9 instructions has average CPI 1.5 on a 3 GHz processor. What is the execution time in seconds?", ["Cycles = 3 x 10^9.", "Time = 3 x 10^9 / 3 x 10^9 = 1 s."], "**1**", verify=lambda: 2e9 * 1.5 / 3e9),
                   Ex("MIPS", "A 1.5 GHz processor has average CPI 2.5. What is its MIPS rating?", ["1500 MHz / 2.5 = 600."], "**600**", verify=lambda: 1500 / 2.5),
                   Ex("Speedup", "Machine X takes 12 s and machine Y takes 30 s for the same program. How many times faster is X than Y?", ["30 / 12 = 2.5."], "**2.5**", verify=lambda: 30 / 12),
                   Ex("Changing CPI", "A program has 10^6 instructions, CPI 2 on a 500 MHz clock. A compiler change cuts instructions by 20% but raises CPI to 2.4. What is the new execution time in ms?", ["New IC = 0.8 x 10^6.", "Cycles = 0.8 x 10^6 x 2.4 = 1.92 x 10^6; at 500 MHz time = 3.84 ms."], "**3.84**", verify=lambda: 0.8e6 * 2.4 / 500e6 * 1000)],
         traps=[("Averaging the CPIs without weights", "CPI is a weighted mean by instruction frequency."),
                ("Comparing MIPS of different ISAs", "Different instructions do different work, so use execution time."),
                ("Mixing MHz and GHz", "Convert to a single unit before dividing.")],
         quick=[("CPU time equals", ["IC x f / CPI", "IC x CPI / f", "CPI x f / IC", "IC / (CPI x f)"], 1, "Cycles divided by cycles per second."),
                ("The period of a 2 GHz clock is", ["0.2 ns", "0.5 ns", "2 ns", "5 ns"], 1, "1 / 2 GHz."),
                ("MIPS equals", ["f(MHz) x CPI", "f(MHz) / CPI", "CPI / f", "IC / f"], 1, "Instructions per microsecond."),
                ("If X is 2 times faster than Y, then", ["T_X = 2 T_Y", "T_Y = 2 T_X", "T_X = T_Y", "f_X = 2 f_Y always"], 1, "Execution time is shorter.")],
         summary=["T = IC x CPI / f.", "CPI = weighted sum of class CPIs.", "MIPS = f (MHz) / CPI.", "Speedup = T_old / T_new.", "Compute total cycles first, then divide by frequency."],
         widget="none", hint="", subs=["CPU performance", "CPI and MIPS"], weight=5)

# =============================================================================================== 1.4
A.chapter("Amdahl's Law and Speedup", "1.4 Amdahl's Law and Speedup")

A.lesson("coa-amdahl", "Amdahl's law: speedup from improving a fraction of the work",
         key="If a fraction f of the execution time is made s times faster, the overall speedup is 1 / ((1 - f) + f/s). Even with infinite s the speedup cannot exceed 1/(1 - f). The part that is not improved dominates, so the law shows diminishing returns and the value of improving the common case.",
         analogy=("🍳", "Cooking a meal", "If chopping takes 40% of the time, a faster knife cannot cut the meal time by more than 40%. The rest, boiling and baking, still takes as long as before."),
         defs=[("Amdahl's law", "The overall speedup from speeding up a fraction f of the time by a factor s is 1 / ((1 - f) + f/s)."),
               ("Speedup", "The ratio of old execution time to new execution time."),
               ("Serial fraction", "The part of the work that cannot be improved or parallelised, which limits the maximum speedup.")],
         parts=[dict(h="The formula and its limits", md="""`S = 1 / ((1 - f) + f/s)`. With s = 2 and f = 0.5, S = 1 / (0.5 + 0.25) = 1.33. The **upper bound** as s grows is `1/(1 - f)`: if 90% can be sped up, the best possible speedup is 10, however large s is. For n processors with a parallel fraction f, `S = 1 / ((1 - f) + f/n)`, and the efficiency is `S / n`."""),
               dict(h="Working with times", md="""Write the original time as 1 (or 100). New time = `(1 - f) + f/s`. The speedup is the reciprocal. If several parts are improved independently, add the new times of every part: `S = 1 / (sum f_i/s_i)` with the unimproved parts having s = 1. To find the fraction needed for a target speedup S with improvement s, solve `f = (1 - 1/S) / (1 - 1/s)`."""),
               dict(h="What the law implies", md="""A small fraction cannot repay a large factor: speeding 10% of a program by 1000 gives only 1.11. Therefore designers improve the most frequent case (and the most time-consuming) first. The law ignores overheads such as communication, so real parallel speedup is lower. **Gustafson's law** notes that when the problem size grows with the machine, the speedup is nearer `n - a(n - 1)` for serial fraction a.""")],
         examples=[Ex("Speedup", "40% of a program's time is made 4 times faster. What is the overall speedup?", ["New time = 0.6 + 0.4/4 = 0.7.", "Speedup = 1/0.7 = 1.43."], "**1.43**", verify=lambda: round(1 / (0.6 + 0.4 / 4), 2)),
                   Ex("Upper limit", "80% of a program can be sped up arbitrarily. What is the maximum possible speedup?", ["1/(1 - 0.8) = 5."], "**5**", verify=lambda: 1 / (1 - 0.8)),
                   Ex("Processors", "A program is 90% parallel. What speedup does 10 processors give?", ["1 / (0.1 + 0.9/10) = 1 / 0.19 = 5.26."], "**5.26**", verify=lambda: round(1 / (0.1 + 0.9 / 10), 2)),
                   Ex("Needed fraction", "An improvement makes a part 5 times faster. What fraction of time must it cover to give an overall speedup of 2?", ["f = (1 - 1/2) / (1 - 1/5) = 0.5 / 0.8.", "f = 0.625."], "**0.625**", verify=lambda: (1 - 1 / 2) / (1 - 1 / 5)),
                   Ex("Two improvements", "30% of the time is made 3 times faster and a different 20% is made 2 times faster. What is the overall speedup?", ["New time = 0.5 + 0.3/3 + 0.2/2 = 0.7.", "1/0.7 = 1.43."], "**1.43**", verify=lambda: round(1 / (0.5 + 0.3 / 3 + 0.2 / 2), 2))],
         traps=[("Using f as a fraction of instructions", "f must be the fraction of the original execution time."),
                ("Forgetting the unimproved part", "The (1 - f) term stays at full cost."),
                ("Expecting a speedup above 1/(1 - f)", "No amount of improvement beats the bound.")],
         quick=[("Amdahl's law gives S =", ["1 / ((1 - f) + f/s)", "(1 - f) + f/s", "s / f", "1 / (f + s)"], 0, "The new time is the denominator."),
                ("If f = 0.5 and s is huge, S tends to", ["1", "2", "5", "infinity"], 1, "1/(1 - f)."),
                ("To raise the speedup most, improve", ["the rarest case", "the most time-consuming part", "the part with the largest s only", "the cache only"], 1, "Make the common case fast."),
                ("Gustafson's law differs from Amdahl's because it", ["fixes the problem size", "scales the problem with the machine", "ignores serial work", "needs a cache"], 1, "The parallel part grows.")],
         summary=["S = 1 / ((1 - f) + f/s).", "The limit is 1/(1 - f).", "Use fractions of the original time.", "Several parts: add their new times.", "Improve the common and long-running case first."],
         widget="none", hint="", subs=["Amdahl's law"], weight=5)

# =============================================================================================== 1.5
A.chapter("Memory Addressing and Word Organization", "1.5 Memory Addressing and Word Organization")

A.lesson("coa-addressing-words", "Byte and word addressing, endianness and alignment",
         key="A byte-addressable memory gives each byte its own address, so a 4-byte word occupies four consecutive addresses. Big-endian stores the most significant byte at the lowest address; little-endian stores the least significant byte there. An aligned access starts at an address that is a multiple of the access size.",
         defs=[("Byte addressable", "Each address names one byte; larger items occupy consecutive addresses."),
               ("Endianness", "The order in which the bytes of a multi-byte value are placed in memory."),
               ("Alignment", "A rule that an item of size s starts at an address that is a multiple of s, so it never crosses a word boundary.")],
         parts=[dict(h="Endianness", md="""The 32-bit value `0x12345678` stored at address 100:

| Address | 100 | 101 | 102 | 103 |
|---|---|---|---|---|
| big-endian | 12 | 34 | 56 | 78 |
| little-endian | 78 | 56 | 34 | 12 |

Within a byte the bit order does not change. Network protocols use big-endian (network byte order), and x86 uses little-endian. Reading a word written with the other order reverses the bytes."""),
               dict(h="Word organization and alignment", md="""The address of a word of size w bytes is aligned when `address mod w = 0`. A misaligned word spans two memory words, so the hardware needs two accesses (or traps). Padding in structures follows from alignment. In a word-addressable machine the address counts words, so a memory of 2^k words with word size w bytes holds `2^k x w` bytes. Converting: byte address = word address x w."""),
               dict(h="Memory dimensions", md="""A memory chip of size `M x N` has M words of N bits. A system of `W x B` bits is built from chips of `M x N` bits using `(W/M) x (B/N)` chips: the first factor is the number of chips in a column to extend the address, the second the number side by side to widen the word. Address lines needed: `log2 W`; of these, `log2 M` go to every chip and the rest go to a decoder that selects a row of chips.""")],
         examples=[Ex("Little endian byte", "A 32-bit value 0xA1B2C3D4 is stored little-endian at address 200. What byte (hex) is at address 200?", ["Little-endian puts the least significant byte first.", "Byte at 200 is D4."], "**D4**", verify=lambda: format(0xA1B2C3D4 & 0xFF, "X")),
                   Ex("Big endian byte", "For the same value stored big-endian at address 200, which byte is at address 203?", ["Big-endian puts the most significant byte first.", "The byte at 203 is the least significant: D4."], "**D4**", verify=lambda: format(0xA1B2C3D4 & 0xFF, "X")),
                   Ex("Alignment", "Which of the addresses 1000, 1002, 1006 and 1012 are aligned for a 4-byte word? Give the count.", ["Multiples of 4: 1000 and 1012.", "Two."], "**2**", verify=lambda: sum(1 for a in (1000, 1002, 1006, 1012) if a % 4 == 0)),
                   Ex("Chip count", "How many 256K x 8 chips build a 1M x 32 memory?", ["Rows: 1M/256K = 4.", "Columns: 32/8 = 4.", "4 x 4 = 16 chips."], "**16**", verify=lambda: (2 ** 20 // 2 ** 18) * (32 // 8)),
                   Ex("Word address", "A word-addressable machine has 4-byte words. A byte address of 4660 corresponds to which word address?", ["4660 / 4 = 1165."], "**1165**", verify=lambda: 4660 // 4)],
         traps=[("Reversing bits instead of bytes", "Endianness changes the byte order, not the bit order inside a byte."),
                ("Treating misaligned access as free", "It may need two memory accesses."),
                ("Dividing chips by the wrong dimension", "Chips in a column widen the address range; chips side by side widen the word.")],
         quick=[("In little-endian storage the lowest address holds", ["the most significant byte", "the least significant byte", "the sign bit", "the parity"], 1, "That is the definition."),
                ("An aligned 8-byte access has an address divisible by", ["2", "4", "8", "16"], 2, "Its own size."),
                ("A 64K x 16 system from 16K x 8 chips needs", ["4 chips", "8 chips", "16 chips", "2 chips"], 1, "4 rows x 2 columns."),
                ("Word address 25 with 4-byte words is byte address", ["25", "50", "100", "6"], 2, "25 x 4.")],
         summary=["Big-endian: most significant byte at the lowest address.", "Little-endian: least significant byte at the lowest address.", "Aligned means address mod size = 0.", "Chips needed = (W/M) x (B/N).", "Word address x word size = byte address."],
         widget="none", hint="", subs=["Endianness", "Word addressing"], weight=4)
