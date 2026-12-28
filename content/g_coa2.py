"""COA (8 modules x 5 chapters) - generators written for the new chapters."""
import math

from content.g_coa import pipeline_cycles
from content.kit import *

S = "COA"
T = ["Organization versus Architecture", "Instruction Cycle and Registers", "Performance Metrics and CPI", "Amdahl's Law and Speedup",
     "Memory Addressing and Word Organization",
     "Instruction Formats", "Addressing Modes", "Expanding Opcodes", "RISC and CISC Design", "Stack Organisation and Procedure Calls",
     "Datapath and Register Transfer", "Hardwired Control", "Microprogrammed Control", "Microinstruction Formats and Control Store",
     "Single-Cycle and Multi-Cycle Execution",
     "Pipeline Fundamentals", "Structural Hazards", "Data Hazards and Forwarding", "Control Hazards and Branch Prediction",
     "Pipeline Performance and Dependences",
     "Memory Hierarchy and Locality", "Cache Mapping and Address Breakdown", "Cache Performance and AMAT", "Replacement and Write Policies",
     "Multilevel Caches and Cache Misses",
     "Main Memory Organisation", "Memory Interleaving and Bandwidth", "Virtual Memory and Paging", "TLB and Effective Access Time",
     "Secondary Storage and RAID",
     "I/O Interfaces and Programmed I/O", "Interrupt-Driven I/O", "Direct Memory Access", "Buses and Arbitration", "I/O Performance",
     "Integer Multiplication and Booth's Algorithm", "Division and Floating-Point Arithmetic", "Instruction-Level Parallelism",
     "Parallel Architectures and Flynn's Taxonomy", "Multiprocessors and Cache Coherence"]
(ORG, CYC, PRF, AMD, ADW, FMT, ADM, EXP, RSC, STK, DPT, HWC, MIC, MFM, SCM, PLF, STR, DAT, CTL, PPF,
 HIE, MAP, AMT, REP, MLC, MEM, INT, VMM, TLB, DSK, PIO, ITR, DMA, BUS, IOP, BTH, DIV, ILP, FLY, COH) = T
lg = lambda x: int(math.ceil(math.log2(x)))


def p(x):
    return fmt(x)


# ------------------------------------------------------------------ module 1
@gen(S, ORG, "Organization vs architecture", n=40, diff="easy")
def o_org(r):
    kind = r.choice(["cls", "lines", "mar", "bus", "cap"])
    if kind == "cls":
        arch = ["The number of general registers visible to the programmer", "The instruction set", "The addressing modes available", "The data types supported"]
        org = ["The control signals used", "The memory technology", "The width of the internal data path", "Whether a cache is present"]
        x, a = r.choice([(t, "Architecture") for t in arch] + [(t, "Organization") for t in org])
        return mcq(r, "Is the following an architectural or an organizational attribute? %s." % x, a, ["Organization" if a == "Architecture" else "Architecture", "Both", "Neither"], "Architecture is what the programmer sees; organization is how it is implemented.")
    if kind == "lines":
        k = r.randint(8, 32)
        return nat(r, "A processor has a %d-bit address bus. How many memory locations can it address?" % k, 2 ** k, "2^%d locations." % k)
    if kind == "mar":
        n = r.choice([1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 4096])
        return nat(r, "A memory has %d K words. How many bits does the memory address register need?" % n, lg(n * 1024), "log2 of %d K." % n)
    if kind == "bus":
        w, f = r.choice([8, 16, 32, 64, 128]), r.choice([33, 50, 66, 100, 133, 200, 400])
        return nat(r, "A data bus is %d bits wide and carries one transfer per cycle at %d MHz. What is the bandwidth in MB/s?" % (w, f), w // 8 * f, "bytes per transfer times transfers per second.")
    n, w = r.choice([1, 2, 4, 8, 16, 32, 64]), r.choice([8, 16, 32, 64])
    return nat(r, "A memory has %d address lines and %d data lines. What is its capacity in bytes? (use 8 bits per byte)" % (lg(n * 1024), w), n * 1024 * w // 8, "2^a words times w/8 bytes.")


@gen(S, ORG, "Address and data width", n=60, diff="easy")
def o_org2(r):
    kind = r.choice(["cap", "lines", "words", "trans"])
    a, w = r.randint(10, 32), r.choice([8, 16, 32, 64])
    if kind == "cap":
        return nat(r, "A processor has %d address lines and %d data lines. What is the maximum memory capacity in KB (one word of %d bits per address)?" % (a, w, w), 2 ** a * w // 8 / 1024, "2^a words times the word size in bytes.")
    if kind == "lines":
        k = r.choice([2, 4, 8, 16, 32, 64, 128, 256, 512])
        return nat(r, "How many address lines are needed to address a memory of %d MB with byte addressing?" % k, lg(k * 2 ** 20), "log2 of the capacity in bytes.")
    if kind == "words":
        a, w = r.randint(2, 20), r.choice([2, 4, 8])
        return nat(r, "A memory has %d address bits with one byte per address. How many %d-byte words does it hold?" % (a, w), 2 ** a // w, "Locations divided by the word size.")
    n, w = r.choice([64, 128, 256]), r.choice([16, 32, 64])
    return nat(r, "A %d-bit bus transfers one word per cycle. How many cycles does it take to move %d bytes?" % (w, n), math.ceil(n * 8 / w), "ceil(bits / bus width).")


@gen(S, CYC, "Instruction cycle", n=45, diff="easy")
def o_cyc(r):
    kind = r.choice(["acc", "ind", "stages", "regs", "mem2mem", "pc", "ir", "cyc"])
    if kind == "acc":
        n = r.choice([1, 2, 3])
        return nat(r, "An instruction occupies %d memory word(s) and has one direct memory operand that is read. How many memory accesses does its execution need in total, including the instruction fetch?" % n, n + 1, "One fetch per word plus one operand read.")
    if kind == "ind":
        lv = r.randint(1, 4)
        return nat(r, "An instruction has an operand with %d levels of indirection (memory-indirect addressing). Ignoring the instruction fetch, how many memory accesses are needed to read the operand value?" % lv, lv + 1, "Each level reads one address, then one read for the data.")
    if kind == "stages":
        return mcq(r, "In the basic instruction cycle, the register that holds the address of the next instruction is the", "Program counter", ["Instruction register", "Memory data register", "Accumulator"], "The PC holds the next instruction address.")
    if kind == "regs":
        x = r.choice([("MAR", "holds the address for the memory access"), ("MDR", "holds the data being read or written"), ("IR", "holds the instruction being decoded"), ("PC", "holds the address of the next instruction")])
        return mcq(r, "Which register %s?" % x[1], x[0], [y for y in ["MAR", "MDR", "IR", "PC"] if y != x[0]], "Standard register roles.")
    if kind == "mem2mem":
        src = r.randint(1, 3)
        return nat(r, "A one-word instruction reads %d direct memory operand(s) and writes one result to memory. How many memory accesses does it need including its fetch?" % src, src + 2, "Fetch, the reads and one write.")
    if kind == "pc":
        a, ln = r.choice([100, 200, 1000, 4000]), r.choice([2, 4, 6, 8])
        return nat(r, "A byte-addressable machine fetches a %d-byte instruction from address %d. What is the PC after the fetch (no branch)?" % (ln, a), a + ln, "The PC advances by the instruction length.")
    if kind == "ir":
        op, rg, ad = r.choice([6, 8, 10]), r.choice([3, 4, 5]), r.choice([12, 16, 20])
        return nat(r, "An instruction has a %d-bit opcode, one %d-bit register field and a %d-bit address field. How many bits must the instruction register hold at least?" % (op, rg, ad), op + rg + ad, "Sum of the fields.")
    n, c = r.choice([10, 20, 50, 100]), r.choice([3, 4, 5, 6])
    return nat(r, "Each instruction takes %d cycles from fetch to completion without overlap. How many cycles do %d instructions take?" % (c, n), n * c, "Cycles per instruction times the count.")


@gen(S, CYC, "Cycle timing", n=60, diff="easy")
def o_cyc2(r):
    kind = r.choice(["fetch", "total", "branch", "regs"])
    f, d, x, m = r.randint(1, 4), r.randint(1, 3), r.randint(1, 5), r.randint(1, 4)
    if kind == "fetch":
        return nat(r, "An instruction takes %d cycles to fetch, %d to decode, %d to execute and %d for memory access and write back. How many cycles in all, without overlap?" % (f, d, x, m), f + d + x + m, "Add the phases.")
    if kind == "total":
        n = r.choice([10, 50, 100, 500])
        return nat(r, "Each of %d instructions needs %d memory accesses at %d ns each. What is the total memory time in ns?" % (n, f + 1, 10 * m), n * (f + 1) * 10 * m, "Instructions x accesses x time per access.")
    if kind == "branch":
        a, off = r.choice([100, 200, 400, 1000]), r.choice([8, 12, 20, 40, 100])
        return nat(r, "A relative branch at address %d (instruction length 4 bytes) has offset %d added to the PC after the fetch. What is the target address?" % (a, off), a + 4 + off, "PC after fetch plus the offset.")
    n = r.choice([8, 16, 32, 64])
    return nat(r, "A machine has %d general registers. How many bits does the instruction need to name one register?" % n, lg(n), "log2 of the register count.")


@gen(S, PRF, "CPI and MIPS", n=70, diff="medium")
def o_cpi(r):
    kind = r.choice(["avg", "mips", "time", "cmp", "freq"])
    if kind == "avg":
        f = r.choice([[0.5, 0.3, 0.2], [0.4, 0.4, 0.2], [0.6, 0.3, 0.1]])
        c = r.sample([1, 2, 3, 4, 5], 3)
        return nat(r, "Instruction classes with frequencies %s have CPIs %s. What is the average CPI? (2 decimals)" % (f, c), round(sum(a * b for a, b in zip(f, c)), 2), "Sum of frequency times CPI.", tol=0.01)
    if kind == "mips":
        cpi, f = r.choice([1, 1.25, 2, 2.5, 4]), r.choice([500, 1000, 2000, 2500])
        return nat(r, "A %d MHz processor has an average CPI of %s. What is the MIPS rate? (2 decimals)" % (f, p(cpi)), round(f / cpi, 2), "MIPS = clock in MHz / CPI.", tol=0.01)
    if kind == "time":
        ic, cpi, f = r.choice([10 ** 6, 5 * 10 ** 6, 10 ** 7]), r.choice([1.5, 2, 3]), r.choice([1, 2, 2.5])
        return nat(r, "A program has %d instructions, CPI %s, on a %s GHz clock. Execution time in milliseconds? (2 decimals)" % (ic, p(cpi), p(f)), round(ic * cpi / (f * 1e9) * 1000, 2), "IC x CPI / f.", tol=0.01)
    if kind == "cmp":
        a, b = r.choice([(2.0, 1.5), (1.5, 1.2), (3, 2.4)])
        fa, fb = r.choice([(2, 2.5), (3, 2), (2.5, 2)])
        return nat(r, "Machine A: CPI %s at %s GHz. Machine B: CPI %s at %s GHz, same program and instruction count. How many times faster is the faster machine than the slower? (2 decimals)" % (p(a), p(fa), p(b), p(fb)),
                   round(max(a / fa, b / fb) / min(a / fa, b / fb), 2), "Compare CPI / f for each machine.", tol=0.01)
    ic, t = r.choice([2, 4, 5]) * 10 ** 6, r.choice([10, 20, 50])
    return nat(r, "A program of %d instructions runs in %d ms on a 1 GHz processor. What is the average CPI?" % (ic, t), round(t * 1e-3 * 1e9 / ic, 3), "Cycles = time x frequency, divided by IC.", tol=0.01)


@gen(S, AMD, "Amdahl's law", n=70, diff="medium")
def o_amd(r):
    kind = r.choice(["sp", "max", "frac", "n", "two"])
    f, s = r.choice([0.5, 0.6, 0.7, 0.8, 0.9, 0.95]), r.choice([2, 4, 5, 10, 20])
    if kind == "sp":
        return nat(r, "A fraction %s of a program's execution time is sped up by a factor of %d. What is the overall speedup? (2 decimals)" % (p(f), s), round(1 / ((1 - f) + f / s), 2), "1 / ((1 - f) + f/s).", tol=0.01)
    if kind == "max":
        return nat(r, "%d%% of a program can be parallelised and the rest is serial. What is the maximum possible speedup with unlimited processors? (2 decimals)" % round(f * 100), round(1 / (1 - f), 2), "Limit is 1/(1 - f).", tol=0.01)
    if kind == "frac":
        sp = round(1 / ((1 - f) + f / s), 2)
        return nat(r, "Part of a program is made %d times faster and the overall speedup is %s. What fraction of the original time did that part take? (2 decimals)" % (s, p(sp)), f, "Solve 1/S = (1 - f) + f/s for f.", tol=0.02)
    if kind == "n":
        n = r.choice([4, 8, 16, 64])
        return nat(r, "A program is %d%% parallelisable. What speedup does Amdahl's law give on %d processors? (2 decimals)" % (round(f * 100), n), round(1 / ((1 - f) + f / n), 2), "1 / ((1 - f) + f/n).", tol=0.01)
    a, b = r.choice([0.3, 0.4]), r.choice([0.2, 0.3])
    return nat(r, "Enhancement X speeds up %d%% of the time by 4 and enhancement Y speeds up another %d%% by 2. Combined overall speedup? (2 decimals)" % (round(a * 100), round(b * 100)),
               round(1 / ((1 - a - b) + a / 4 + b / 2), 2), "Add the fractions of time that remain.", tol=0.01)


@gen(S, ADW, "Word addressing", n=45, diff="easy")
def o_word(r):
    kind = r.choice(["bytes", "word", "off", "bits"])
    w = r.choice([2, 4, 8])
    if kind == "bytes":
        k = r.randint(3, 40)
        return nat(r, "Memory is byte-addressable and a word is %d bytes. At what byte address does word number %d (numbered from 0) begin?" % (w, k), w * k, "Word k starts at byte w x k.")
    if kind == "word":
        a = r.randint(20, 400)
        return nat(r, "Memory is byte-addressable with %d-byte words. Which word number (from 0) contains byte address %d?" % (w, a), a // w, "Integer division of the byte address by the word size.")
    if kind == "off":
        a = r.randint(20, 400)
        return nat(r, "Memory is byte-addressable with %d-byte words. What is the byte offset within its word of byte address %d?" % (w, a), a % w, "Remainder of the address divided by the word size.")
    m = r.choice([16, 64, 256, 1024])
    return nat(r, "A byte-addressable memory of %d KB is organised in %d-byte words. How many address bits select the word?" % (m, w), lg(m * 1024 // w), "log2 of the number of words.")


# ------------------------------------------------------------------ module 2
@gen(S, RSC, "RISC vs CISC", n=60, diff="medium")
def o_risc(r):
    kind = r.choice(["cls", "ic", "time", "cpi", "regs"])
    if kind == "cls":
        a = r.choice([("Load/store architecture", "RISC"), ("Variable-length instructions", "CISC"), ("Fixed-length instructions", "RISC"), ("Microprogrammed control is common", "CISC"),
                      ("Many addressing modes", "CISC"), ("Large register file", "RISC"), ("Hardwired control is common", "RISC"), ("Memory operands in arithmetic instructions", "CISC")])
        return mcq(r, "%s is a characteristic of" % a[0], a[1], ["CISC" if a[1] == "RISC" else "RISC", "Both equally", "Neither"], "Standard RISC versus CISC contrast.")
    if kind == "ic":
        n, k = r.choice([100, 150, 200, 250, 500, 800]), r.choice([1.2, 1.3, 1.5, 1.8, 2, 2.5])
        return nat(r, "A task needs %d CISC instructions or %s times as many RISC instructions. How many RISC instructions is that?" % (n, p(k)), n * k, "Multiply by the ratio.")
    if kind == "time":
        ci, cc, ri, rc = r.choice([50, 100, 200, 300]), r.choice([3, 4, 5, 6]), r.choice([100, 150, 250, 400]), r.choice([1.1, 1.2, 1.3, 1.5])
        a, b = ci * cc, ri * rc
        return nat(r, "CISC runs %d instructions at CPI %s; RISC runs %d instructions at CPI %s on the same clock. How many times faster is the faster one? (2 decimals)" % (ci, p(cc), ri, p(rc)), round(max(a, b) / min(a, b), 2), "Compare IC x CPI.", tol=0.01)
    if kind == "cpi":
        return nat(r, "In a load/store RISC machine 30%% of instructions are loads/stores with CPI 2 and the rest have CPI 1. What is the average CPI?", 1.3, "0.3 x 2 + 0.7 x 1.", tol=0.01)
    n = r.choice([8, 16, 32, 64, 128])
    return nat(r, "A RISC instruction names two source registers and one destination from a file of %d registers. How many register bits does one instruction need?" % n, 3 * lg(n), "Three fields of log2 R bits.")


@gen(S, STK, "Stack and calls", n=60, diff="medium")
def o_stack(r):
    kind = r.choice(["sp", "depth", "rec", "ret", "rpn"])
    if kind == "sp":
        sp, w, k = r.choice([1000, 2000, 4000]), r.choice([2, 4, 8]), r.randint(2, 6)
        return nat(r, "A stack grows downward in a byte-addressable memory with SP = %d and %d-byte words. After %d pushes, what is SP?" % (sp, w, k), sp - w * k, "Each push subtracts the word size.")
    if kind == "depth":
        n = r.randint(3, 9)
        return nat(r, "A recursive function calls itself until n = 0, starting from n = %d. Including the first call, how many activation records exist at the deepest point?" % n, n + 1, "Calls for n, n-1, ..., 0.")
    if kind == "rec":
        n, b = r.randint(3, 8), r.choice([8, 12, 16, 24])
        return nat(r, "Each activation record of a recursive function takes %d bytes. A call with n = %d recurses down to n = 0. How many bytes of stack are used at the deepest point?" % (b, n), (n + 1) * b, "(n + 1) frames of the given size.")
    if kind == "ret":
        return mcq(r, "On a procedure call the processor saves the return address on", "the stack", ["the cache", "the disk", "the ALU"], "The return address is pushed so that returns nest correctly.")
    ops = r.choice([("3 4 + 2 *", 14), ("5 1 2 + 4 * + 3 -", 14), ("2 3 4 * +", 14), ("6 2 / 3 +", 6), ("10 2 8 * + 3 -", 23)])
    return nat(r, "Evaluate the postfix expression %s." % ops[0], ops[1], "Process left to right with a stack.")


# ------------------------------------------------------------------ module 3
@gen(S, DPT, "Datapath", n=60, diff="medium")
def o_dpath(r):
    kind = r.choice(["steps", "sig", "clk", "bus", "regs"])
    if kind == "steps":
        k = r.choice([1, 2, 3])
        return nat(r, "On a one-bus datapath, how many register-transfer steps does ADD R1, R2 take in the execute phase if the instruction is already decoded (R1 <- R1 + R2) and the operands pass through temporary registers? Assume each bus transfer is one step: R1 to Y, R2 to ALU with add into Z, Z to R1.", 3, "Three bus transfers.")
    if kind == "sig":
        x = r.choice([("Z out", "Z drives the bus"), ("PC in", "PC loads from the bus"), ("MAR in", "MAR loads from the bus"), ("Read", "memory read is requested")])
        return mcq(r, "Which control signal does the following: %s?" % x[1], x[0], [y for y in ["Z out", "PC in", "MAR in", "Read", "IR in"] if y != x[0]][:4], "Control signals gate registers onto and off the bus.")
    if kind == "clk":
        a, b, c = r.sample([20, 30, 40, 50, 60], 3)
        return nat(r, "A single-cycle datapath has component delays of %d ns (fetch), %d ns (ALU) and %d ns (memory access) for the slowest instruction, which uses all three in sequence. What is the minimum clock period in ns?" % (a, b, c), a + b + c, "The slowest instruction path sets the period.")
    if kind == "bus":
        n = r.choice([1, 2, 3])
        return nat(r, "A %d-bus datapath can transfer how many register values onto buses in a single cycle at most?" % n, n, "One value per bus per cycle.")
    n, w = r.choice([8, 16, 32]), r.choice([16, 32, 64])
    return nat(r, "A register file has %d registers of %d bits with two read ports. How many bits does it store in total?" % (n, w), n * w, "Registers times width.")


@gen(S, HWC, "Hardwired control", n=60, diff="medium")
def o_hard(r):
    kind = r.choice(["dec", "cnt", "gates", "cmp", "state"])
    if kind == "dec":
        n = r.randint(2, 8)
        return nat(r, "A hardwired control unit decodes a %d-bit opcode into separate lines, one per opcode. How many output lines does the decoder have?" % n, 2 ** n, "n inputs give 2^n outputs.")
    if kind == "cnt":
        n = r.randint(3, 30)
        return nat(r, "A control step counter must count %d steps per instruction. How many flip-flops does it need at least?" % n, lg(n), "ceil(log2 steps).")
    if kind == "gates":
        return mcq(r, "A hardwired control signal is generated by", "combinational logic of the opcode, step counter and flags", ["a lookup in a control store", "software", "the cache"], "Logic gates produce each signal directly.")
    if kind == "cmp":
        a = r.choice([("Speed", "Hardwired"), ("Flexibility to change the instruction set", "Microprogrammed"), ("Ease of designing a complex instruction set", "Microprogrammed"), ("Lower cost for a simple instruction set", "Hardwired")])
        return mcq(r, "Which control unit is better for: %s?" % a[0], a[1], ["Hardwired" if a[1] == "Microprogrammed" else "Microprogrammed", "Both equal", "Neither"], "Hardwired is fast and rigid; microprogrammed is flexible and slower.")
    s, o = r.randint(3, 12), r.choice([4, 8, 16, 32, 64])
    return nat(r, "A hardwired unit has %d opcodes and %d steps per instruction. How many distinct (opcode, step) combinations can the logic distinguish?" % (o, s), o * s, "Opcode times step.")


@gen(S, MIC, "Microprogrammed control", n=60, diff="medium")
def o_micro(r):
    kind = r.choice(["size", "cw", "next", "cmp", "time"])
    if kind == "size":
        w, s = r.choice([16, 24, 32, 48]), r.choice([256, 512, 1024])
        return nat(r, "A control store holds %d microinstructions of %d bits each. What is its size in bytes?" % (s, w), s * w // 8, "words x bits / 8.")
    if kind == "cw":
        n = r.randint(8, 40)
        return nat(r, "A horizontal microinstruction has one bit per control signal. For %d control signals, what is the control field width in bits?" % n, n, "One bit per signal.")
    if kind == "next":
        s = r.choice([128, 256, 512, 1024])
        return nat(r, "A control store has %d words. How many bits does the next-address field need?" % s, lg(s), "log2 of the control store size.")
    if kind == "cmp":
        a = r.choice([("Wider microinstructions", "Horizontal"), ("Needs decoders for the fields", "Vertical"), ("More parallelism in micro-operations", "Horizontal"), ("Shorter control words", "Vertical")])
        return mcq(r, "%s describes which microinstruction format?" % a[0], a[1], ["Vertical" if a[1] == "Horizontal" else "Horizontal", "Both", "Neither"], "Horizontal: one bit per signal; vertical: encoded fields.")
    n, t = r.choice([6, 8, 10]), r.choice([10, 20])
    return nat(r, "Each instruction takes %d microinstructions and each takes one %d ns clock. What is the instruction time in ns?" % (n, t), n * t, "Number of microinstructions times the clock.")


@gen(S, SCM, "Single and multi cycle", n=60, diff="medium")
def o_cycle(r):
    kind = r.choice(["single", "multi", "speed", "steps", "cpi"])
    d = {"load": r.choice([700, 800, 900, 1000, 1100]), "store": r.choice([600, 650, 700]), "alu": r.choice([450, 500, 550, 600]), "branch": r.choice([300, 350, 400])}
    if kind == "single":
        return nat(r, "A single-cycle machine runs instruction classes with times load %d ps, store %d ps, ALU %d ps and branch %d ps. What is the clock period in ps?" % (d["load"], d["store"], d["alu"], d["branch"]), max(d.values()), "The longest instruction sets the single clock.")
    if kind == "multi":
        s = r.choice([150, 200, 250, 300, 400])
        return nat(r, "In a multi-cycle design the clock is %d ps and a load takes 5 cycles. How long does a load take in ps?" % s, 5 * s, "Cycles times the clock period.")
    if kind == "speed":
        f = r.choice([(0.25, 0.1, 0.5, 0.15)])
        cpi = 5 * f[0] + 4 * f[1] + 4 * f[2] + 3 * f[3]
        return nat(r, "A multi-cycle machine has a 200 ps clock. Loads (25%%) take 5 cycles, stores (10%%) 4, ALU (50%%) 4 and branches (15%%) 3. What is the average CPI? (2 decimals)", round(cpi, 2), "Weighted sum of cycles.", tol=0.01)
    if kind == "steps":
        return mcq(r, "The main advantage of a multi-cycle design over single-cycle is", "shorter clock and less waste on simple instructions", ["fewer registers", "no control unit", "no memory"], "Instructions use only the cycles they need.")
    n, t = r.choice([500, 1000, 2000, 5000]), r.choice([8, 10, 12, 20])
    return nat(r, "A single-cycle machine has CPI 1. What is its execution time in ns for %d instructions with a %d ns clock?" % (n, t), n * t, "IC x CPI x period.")


# ------------------------------------------------------------------ module 4
@gen(S, STR, "Structural hazards", n=60, diff="medium")
def o_struct(r):
    kind = r.choice(["cpi", "speed", "unit", "fix", "cycles"])
    f, st = r.choice([0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4]), r.choice([1, 1, 2, 3])
    if kind == "cpi":
        return nat(r, "A pipeline has a single memory port. %d%% of instructions access data and each causes %d stall cycle(s). What is the CPI? (2 decimals)" % (round(f * 100), st), round(1 + f * st, 2), "1 + fraction x stalls.", tol=0.01)
    if kind == "speed":
        return nat(r, "Splitting the cache removes a hazard that gave CPI %s. At the same clock, what is the speedup of the new design over the old? (2 decimals)" % p(round(1 + f * st, 2)), round(1 + f * st, 2), "Ratio of CPIs 1.x / 1.", tol=0.01)
    if kind == "unit":
        l = r.randint(2, 12)
        return nat(r, "A non-pipelined functional unit has a latency of %d cycles. Two back-to-back instructions use it. How many stall cycles does the second need?" % l, l - 1, "Wait for the unit for latency - 1 extra cycles.")
    if kind == "fix":
        return mcq(r, "A common cure for the instruction/data memory conflict is", "separate instruction and data caches", ["more registers", "a faster clock", "a longer pipeline"], "Duplicate the contended resource.")
    n = r.choice([50, 100, 200, 400, 500, 1000])
    return nat(r, "Out of %d instructions, %d%% access memory and each such access stalls the pipeline one cycle because of a single port. How many extra cycles are lost?" % (n, round(f * 100)), n * f, "Count x fraction x stalls.")


@gen(S, CTL, "Branch prediction", n=70, diff="medium")
def o_branch(r):
    kind = r.choice(["cpi", "pen", "two", "rate", "slot"])
    fb, pen = r.choice([0.15, 0.2, 0.25]), r.choice([1, 2, 3, 4])
    if kind == "cpi":
        m = r.choice([0.1, 0.2, 0.3, 1])
        return nat(r, "%d%% of instructions are branches and %s of them are mispredicted, each costing %d cycles. What is the CPI? (2 decimals)" % (round(fb * 100), p(m), pen), round(1 + fb * m * pen, 2), "1 + branch fraction x miss rate x penalty.", tol=0.01)
    if kind == "pen":
        s = r.choice([2, 3, 4])
        return nat(r, "Branches are resolved in stage %d of a pipeline (IF is stage 1) with no prediction. What is the branch penalty in cycles?" % s, s - 1, "Stage number minus one.")
    if kind == "two":
        seq = [r.randint(0, 1) for _ in range(r.randint(6, 10))]
        st, miss = 0, 0
        for t in seq:
            miss += (st >= 2) != bool(t)
            st = min(3, st + 1) if t else max(0, st - 1)
        return nat(r, "A 2-bit saturating counter starts at state 0 (states 2 and 3 predict taken). The outcomes are %s (1 = taken). How many mispredictions occur?" % " ".join(map(str, seq)), miss, "Simulate the counter step by step.")
    if kind == "rate":
        acc = r.choice([0.8, 0.9, 0.95])
        return nat(r, "A predictor is right %d%% of the time. Of 1000 branches, how many are mispredicted?" % round(acc * 100), round(1000 * (1 - acc)), "Branches x (1 - accuracy).")
    fill = r.choice([0.5, 0.6, 0.7, 0.8])
    return nat(r, "A branch with one delay slot loses 1 cycle if the slot holds a NOP. If %d%% of slots are filled usefully, what is the average penalty per branch in cycles? (2 decimals)" % round(fill * 100), round(1 - fill, 2), "Unfilled fraction times one cycle.", tol=0.01)


@gen(S, PPF, "Pipeline performance", n=60, diff="medium")
def o_ppf(r):
    kind = r.choice(["sp", "time", "mix", "depth", "chain"])
    k = r.choice([4, 5, 6, 8])
    s = r.choice([0.2, 0.25, 0.5, 0.75, 1])
    if kind == "sp":
        return nat(r, "A %d-stage pipeline averages %s stall cycles per instruction. What is the speedup over an unpipelined machine? (2 decimals)" % (k, p(s)), round(k / (1 + s), 2), "k / (1 + s).", tol=0.01)
    if kind == "time":
        ic, c = r.choice([10 ** 6, 10 ** 7]), r.choice([1, 2])
        return nat(r, "A program of %d instructions has CPI %s on a %d GHz clock. What is the run time in ms?" % (ic, p(1 + s), c), round(ic * (1 + s) / (c * 1e9) * 1000, 3), "IC x CPI / f.", tol=0.001)
    if kind == "mix":
        a, b = r.choice([0.2, 0.25]), r.choice([0.1, 0.2])
        return nat(r, "A fraction %s of instructions are loads followed by a dependent instruction (1 stall) and %s are branches with 2 stall cycles each. What is the CPI? (2 decimals)" % (p(a), p(b)), round(1 + a + 2 * b, 2), "1 + sum of stall contributions.", tol=0.01)
    if kind == "depth":
        ta, ca, tb, cb = r.choice([(2, 1.2, 1.1, 1.5), (3, 1.1, 1.5, 1.3), (2.5, 1.0, 1.2, 1.4)])
        return nat(r, "Pipeline A: clock %s ns, CPI %s. Pipeline B: clock %s ns, CPI %s. What is the time per instruction in ns of the faster one? (2 decimals)" % (p(ta), p(ca), p(tb), p(cb)), round(min(ta * ca, tb * cb), 2), "Time per instruction = clock x CPI.", tol=0.01)
    return nat(r, "A critical dependence chain has %d instructions of 1 cycle each. What is the minimum number of cycles in which they can execute, whatever the machine width?" % k, k, "A chain runs in sequence.")


# ------------------------------------------------------------------ module 5
@gen(S, HIE, "Memory hierarchy", n=60, diff="easy")
def o_hier(r):
    kind = r.choice(["scan", "hit", "blocks", "loc", "cost"])
    if kind == "scan":
        n, b = r.choice([1024, 2048, 4096, 8192]), r.choice([4, 8, 16, 32])
        return nat(r, "A program reads %d consecutive words once with a cold cache and %d-word blocks. How many misses occur?" % (n, b), n // b, "One miss per block.")
    if kind == "hit":
        a, h = r.choice([1000, 2000, 5000]), r.choice([0.9, 0.95, 0.98])
        return nat(r, "Out of %d references, %d hit in the cache. What is the hit ratio? (2 decimals)" % (a, round(a * h)), h, "Hits divided by references.", tol=0.01)
    if kind == "blocks":
        c, b = r.choice([8, 16, 32, 64]), r.choice([16, 32, 64])
        return nat(r, "How many blocks of %d bytes fit in a %d KB cache?" % (b, c), c * 1024 // b, "Capacity / block size.")
    if kind == "loc":
        x = r.choice([("Repeated use of a loop counter", "Temporal"), ("Reading an array element by element", "Spatial"), ("Executing instructions in a loop body again and again", "Temporal"), ("Fetching consecutive instructions", "Spatial")])
        return mcq(r, "%s is an example of which locality?" % x[0], x[1], ["Spatial" if x[1] == "Temporal" else "Temporal", "Both", "Neither"], "Temporal means the same item again, spatial means neighbours.")
    return mcq(r, "Moving down the memory hierarchy, the cost per bit", "decreases", ["increases", "stays the same", "doubles"], "Lower levels are larger, slower and cheaper per bit.")


@gen(S, REP, "Write policies", n=60, diff="medium")
def o_write(r):
    kind = r.choice(["wt", "wb", "dirty", "cls", "lru"])
    if kind == "wt":
        w, b = r.choice([4, 6, 8]), r.choice([20, 50, 100])
        return nat(r, "A program writes %d times to each of %d blocks that stay in the cache. How many memory writes does write-through generate?" % (w, b), w * b, "Every write goes to memory.")
    if kind == "wb":
        b = r.choice([20, 50, 100])
        return nat(r, "A program writes many times to each of %d blocks, each evicted exactly once. How many block writes to memory does write-back generate?" % b, b, "One write-back per dirty eviction.")
    if kind == "dirty":
        n = r.choice([128, 256, 512, 1024])
        return nat(r, "A write-back cache has %d lines. How many dirty bits are needed?" % n, n, "One per line.")
    if kind == "cls":
        x = r.choice([("Memory always up to date", "Write-through"), ("Needs a dirty bit", "Write-back"), ("Lower memory traffic for repeated writes", "Write-back"), ("Benefits from a write buffer", "Write-through")])
        return mcq(r, "%s describes" % x[0], x[1], ["Write-back" if x[1] == "Write-through" else "Write-through", "Both", "Neither"], "Write-through updates memory each time; write-back only on eviction.")
    seq = [r.randint(0, 5) for _ in range(r.randint(8, 12))]
    st, h = [], 0
    for b in seq:
        if b in st:
            h += 1
            st.remove(b)
        elif len(st) == 3:
            st.pop(0)
        st.append(b)
    return nat(r, "A fully associative cache of 3 blocks with LRU replacement receives block numbers %s. How many hits occur?" % " ".join(map(str, seq)), h, "Keep blocks in LRU order.")


@gen(S, MLC, "Multilevel caches", n=70, diff="medium")
def o_multi(r):
    kind = r.choice(["amat", "glob", "none", "cls", "ratio"])
    h1, m1, h2, m2, pen = r.choice([1, 2]), r.choice([0.02, 0.04, 0.05, 0.08, 0.1]), r.choice([8, 10, 12, 15]), r.choice([0.1, 0.2, 0.25, 0.3, 0.4]), r.choice([60, 80, 100, 120, 150])
    if kind == "amat":
        return nat(r, "L1 hit time %d cycle(s), L1 miss rate %s, L2 hit time %d cycles, L2 local miss rate %s, memory penalty %d cycles. What is the AMAT in cycles? (2 decimals)" % (h1, p(m1), h2, p(m2), pen), round(h1 + m1 * (h2 + m2 * pen), 2), "H1 + M1 (H2 + M2 P).", tol=0.01)
    if kind == "glob":
        return nat(r, "L1 miss rate %s and L2 local miss rate %s. What is the global L2 miss rate? (3 decimals)" % (p(m1), p(m2)), round(m1 * m2, 3), "Product of the miss rates.", tol=0.001)
    if kind == "none":
        return nat(r, "Without an L2, L1 (hit %d cycles, miss rate %s) goes to memory with a %d cycle penalty. What is the AMAT? (2 decimals)" % (h1, p(m1), pen), round(h1 + m1 * pen, 2), "H1 + M1 x P.", tol=0.01)
    if kind == "cls":
        x = r.choice([("First reference to a block", "Compulsory"), ("Working set larger than the cache", "Capacity"), ("Too many blocks map to one set", "Conflict"), ("A fully associative cache never has", "Conflict")])
        if x[0].startswith("A fully"):
            return mcq(r, "A fully associative cache never suffers which kind of miss?", "Conflict", ["Compulsory", "Capacity", "All of them"], "Any block can sit in any line.")
        return mcq(r, "%s causes which kind of miss?" % x[0], x[1], [y for y in ["Compulsory", "Capacity", "Conflict", "Coherence"] if y != x[1]][:3], "The three Cs.")
    a = round(h1 + m1 * pen, 2)
    b = round(h1 + m1 * (h2 + m2 * pen), 2)
    return nat(r, "Adding an L2 reduces AMAT from %s to %s cycles (L1 hit %d, miss rate %s, memory penalty %d, L2 hit %d, local miss rate %s). By what factor does AMAT improve? (2 decimals)" % (p(a), p(b), h1, p(m1), pen, h2, p(m2)), round(a / b, 2), "Ratio of the two AMATs.", tol=0.01)


# ------------------------------------------------------------------ module 6
@gen(S, INT, "Interleaving and bandwidth", n=60, diff="medium")
def o_inter(r):
    kind = r.choice(["mod", "batch", "seq", "bw", "stride"])
    m = r.choice([2, 4, 8, 16])
    if kind == "mod":
        a = r.randint(10, 200)
        return nat(r, "Memory is %d-way low-order interleaved. In which module (0 based) is word address %d?" % (m, a), a % m, "Address mod number of modules.")
    if kind == "batch":
        n, t = r.choice([32, 64, 128]), r.choice([40, 60, 80])
        return nat(r, "A %d-way interleaved memory with an access time of %d ns per module reads %d consecutive words in batches. How long does it take in ns?" % (m, t, n), math.ceil(n / m) * t, "ceil(n/m) batches of one access time.")
    if kind == "seq":
        n, t = r.choice([32, 64]), r.choice([40, 80])
        return nat(r, "The same words read from a single module without overlap (%d words, %d ns each) take how many ns?" % (n, t), n * t, "n x access time.")
    if kind == "bw":
        w, f = r.choice([32, 64, 128]), r.choice([100, 200, 400])
        return nat(r, "A bus is %d bits wide and runs at %d MHz with one transfer per cycle. What is the peak bandwidth in MB/s?" % (w, f), w // 8 * f, "bytes x MHz.")
    s = r.choice([m, 2 * m, 3 * m])
    return mcq(r, "In a %d-way low-order interleaved memory a program accesses every %dth word. How is the interleaving affected?" % (m, s), "It gains nothing because every access goes to one module", ["It doubles the bandwidth", "It is fully used", "All modules work in parallel"], "A stride that is a multiple of the number of modules always hits one module.")


@gen(S, VMM, "Virtual memory", n=70, diff="medium")
def o_vm(r):
    kind = r.choice(["pages", "pt", "pfn", "lvl", "eat"])
    v, pg = r.choice([32, 36, 40, 44, 48, 64]), r.choice([1, 2, 4, 8, 16, 64])
    k = lg(pg * 1024)
    if kind == "pages":
        return nat(r, "A system has %d-bit virtual addresses and %d KB pages. How many bits form the virtual page number?" % (v, pg), v - k, "Address bits minus offset bits.")
    if kind == "pt":
        e = r.choice([4, 8])
        return nat(r, "With %d-bit virtual addresses, %d KB pages and %d-byte entries, what is the size in MB of a single-level page table? (when the result is a fraction give 2 decimals)" % (32, pg, e), round(2 ** (32 - k) * e / 2 ** 20, 2), "Entries x entry size.", tol=0.01)
    if kind == "pfn":
        pa = r.choice([32, 34, 36, 40, 44, 48])
        return nat(r, "Physical addresses have %d bits and pages are %d KB. How many bits does the frame number have?" % (pa, pg), pa - k, "Physical bits minus offset bits.")
    if kind == "lvl":
        b = r.randint(6, 13)
        return nat(r, "A two-level page table indexes the top level with %d bits. How many entries does the top-level table have?" % b, 2 ** b, "2 to the number of index bits.")
    p_ = r.choice([1e-5, 1e-6, 1e-4])
    ff = r.choice([5, 8, 10])
    return nat(r, "Memory access takes 100 ns and a page fault costs %d ms. With a fault rate of %s per access, what is the effective access time in ns? (nearest integer)" % (ff, "%g" % p_), round((1 - p_) * 100 + p_ * ff * 1e6), "(1 - p) x t_m + p x t_fault.", tol=1)


@gen(S, TLB, "TLB and EAT", n=70, diff="medium")
def o_tlb(r):
    kind = r.choice(["eat", "eat2", "reach", "need", "asid"])
    tt, tm, h = r.choice([0, 5, 10, 20]), r.choice([60, 80, 100, 120]), r.choice([0.8, 0.85, 0.9, 0.95, 0.98])
    if kind == "eat":
        return nat(r, "TLB access %d ns, memory access %d ns, TLB hit ratio %s and a single-level page table. What is the effective access time in ns? (2 decimals)" % (tt, tm, p(h)), round(h * (tt + tm) + (1 - h) * (tt + 2 * tm), 2), "Hit: t_tlb + t_m; miss adds one table access.", tol=0.01)
    if kind == "eat2":
        return nat(r, "The same machine with a two-level page table (TLB %d ns, memory %d ns, hit ratio %s). What is the EAT in ns? (2 decimals)" % (tt, tm, p(h)), round(h * (tt + tm) + (1 - h) * (tt + 3 * tm), 2), "A miss reads two table entries and then the data.", tol=0.01)
    if kind == "reach":
        e, pg = r.choice([16, 32, 64, 128, 256, 512]), r.choice([4, 8, 16, 32])
        return nat(r, "A TLB has %d entries and the page size is %d KB. What is the TLB reach in KB?" % (e, pg), e * pg, "Entries x page size.")
    if kind == "need":
        e = r.choice([110, 120, 130])
        return nat(r, "With TLB time 0 and memory time 100 ns, what hit ratio gives an effective access time of %d ns with a single-level page table? (2 decimals)" % e, round(1 - (e - 100) / 100, 2), "EAT = 100 + (1 - h) x 100.", tol=0.01)
    return mcq(r, "Address-space identifiers (ASIDs) in TLB entries allow", "the TLB to be kept across context switches", ["bigger pages", "faster memory", "no page faults"], "Entries are tagged with the owning process.")


@gen(S, DSK, "Disk and RAID", n=70, diff="medium")
def o_disk(r):
    kind = r.choice(["lat", "acc", "cap", "raid5", "raid1"])
    if kind == "lat":
        rpm = r.choice([3600, 4200, 5400, 7200, 10000, 12000, 15000])
        return nat(r, "A disk rotates at %d rpm. What is the average rotational latency in ms? (2 decimals)" % rpm, round(30 / rpm * 1000, 2), "Half a revolution.", tol=0.01)
    if kind == "acc":
        sk, rl, rate, bs = r.choice([4, 6, 8, 10, 12]), r.choice([2, 3, 4, 5]), r.choice([80, 100, 150, 200]), r.choice([4, 8, 16, 32])
        return nat(r, "Seek %d ms, average rotational latency %d ms, transfer rate %d MB/s, block %d KB (1 KB = 1000 bytes, 1 MB = 10^6 bytes). What is the access time in ms? (2 decimals)" % (sk, rl, rate, bs), round(sk + rl + bs * 1000 / (rate * 1e6) * 1000, 2), "Seek + latency + transfer.", tol=0.01)
    if kind == "cap":
        h, t, s = r.choice([2, 4, 8, 16]), r.choice([500, 1000, 2000]), r.choice([200, 400, 800])
        return nat(r, "A disk has %d surfaces, %d tracks per surface, %d sectors per track and 512 bytes per sector. What is its capacity in MB (1 MB = 10^6 bytes)? (3 decimals)" % (h, t, s), round(h * t * s * 512 / 1e6, 3), "Product of the geometry.", tol=0.001)
    if kind == "raid5":
        n, c = r.randint(3, 12), r.choice([1, 2, 4, 8])
        return nat(r, "A RAID 5 array has %d disks of %d TB each. What is the usable capacity in TB?" % (n, c), (n - 1) * c, "One disk of capacity goes to parity.")
    n, c = r.choice([2, 4, 6, 8, 10, 12]), r.choice([1, 2, 4, 8])
    return nat(r, "A RAID 1 array uses %d disks of %d TB each. How many TB of data can it hold?" % (n, c), n // 2 * c, "Half the disks are mirrors.")


# ------------------------------------------------------------------ module 7
@gen(S, PIO, "Programmed I/O", n=50, diff="easy")
def o_pio(r):
    kind = r.choice(["ports", "space", "poll", "cls", "time"])
    if kind == "ports":
        b = r.choice([6, 8, 10, 16])
        return nat(r, "An isolated I/O system has %d-bit port addresses. How many ports can it address?" % b, 2 ** b, "2^bits.")
    if kind == "space":
        a, k = r.choice([16, 20, 24]), r.choice([4, 8, 16])
        return nat(r, "A %d-bit address bus and memory-mapped I/O that reserves %d KB for ports. How many KB remain for memory?" % (a, k), 2 ** a // 1024 - k, "Total space minus the I/O range.")
    if kind == "poll":
        n, c = r.choice([100, 200, 500]), r.choice([100, 200, 400])
        return nat(r, "A device is polled %d times per second and each poll takes %d cycles on a 1 GHz CPU. What percentage of the CPU is spent polling? (3 decimals)" % (n, c), round(n * c / 1e9 * 100, 3), "Cycles per second used divided by the clock.", tol=0.001)
    if kind == "cls":
        x = r.choice([("Uses special IN and OUT instructions", "Isolated I/O"), ("Uses ordinary load and store instructions for ports", "Memory-mapped I/O"), ("Reduces the memory address space", "Memory-mapped I/O"), ("Needs an IO/M control line", "Isolated I/O")])
        return mcq(r, "%s describes" % x[0], x[1], ["Memory-mapped I/O" if x[1] == "Isolated I/O" else "Isolated I/O", "Both", "Neither"], "The two ways of addressing device registers.")
    w, c, f = r.choice([(250, 12, 600), (500, 10, 500), (1000, 8, 800)])
    return nat(r, "A block is moved by programmed I/O in %d words, each needing %d CPU cycles on a %d MHz clock. How many microseconds does the CPU spend? (2 decimals)" % (w, c, f), round(w * c / f, 2), "cycles / MHz gives microseconds.", tol=0.01)


@gen(S, ITR, "Interrupts", n=60, diff="medium")
def o_int(r):
    kind = r.choice(["frac", "rate", "vec", "chain", "lat"])
    if kind == "frac":
        n, t = r.choice([500, 1000, 2000, 5000]), r.choice([10, 20, 40])
        return nat(r, "A device interrupts %d times a second and each interrupt takes %d microseconds. What percentage of the CPU does it use? (2 decimals)" % (n, t), round(n * t * 1e-6 * 100, 2), "Rate x time per interrupt.", tol=0.01)
    if kind == "rate":
        t, b = r.choice([(5, 4), (10, 2), (4, 4), (20, 8)])
        return nat(r, "Each interrupt takes %d microseconds and moves %d bytes. What is the maximum sustainable data rate in MB/s (10^6 bytes)? (2 decimals)" % (t, b), round(b / (t * 1e-6) / 1e6, 2), "Bytes per interrupt / time per interrupt.", tol=0.01)
    if kind == "vec":
        v, s = r.randint(5, 40), r.choice([2, 4, 8])
        return nat(r, "A vector table starts at address 0 with %d-byte entries. At which address is the entry for vector number %d?" % (s, v), v * s, "Number times entry size.")
    if kind == "chain":
        d = sorted(r.sample(range(1, 7), 3))
        return nat(r, "Devices D1 to D6 are daisy-chained with D1 nearest the CPU. Devices %s request together. Which is served first? (device number)" % ", ".join("D%d" % x for x in r.sample(d, 3)), d[0], "The nearest device to the CPU wins.")
    a, b, c = r.choice([(12, 20, 5), (8, 16, 4), (10, 30, 6)])
    return nat(r, "The longest instruction takes %d cycles, saving state takes %d cycles and loading the vector %d cycles. What is the worst-case interrupt latency in cycles?" % (a, b, c), a + b + c, "Finish the instruction, then save and vector.")


@gen(S, DMA, "DMA transfers", n=60, diff="medium")
def o_dma(r):
    kind = r.choice(["time", "frac", "ovh", "steal", "mode"])
    if kind == "time":
        kb, bw = r.choice([16, 32, 64, 128]), r.choice([200, 400, 800])
        return nat(r, "A DMA controller moves %d KB (1 KB = 1024 bytes) over a bus of %d MB/s (10^6 bytes per second). What is the transfer time in microseconds? (1 decimal)" % (kb, bw), round(kb * 1024 / (bw * 1e6) * 1e6, 1), "Bytes / bandwidth.", tol=0.1)
    if kind == "frac":
        d, b = r.choice([(20, 200), (40, 400), (10, 200), (50, 500)])
        return nat(r, "A device streams %d MB/s through cycle-stealing DMA on a %d MB/s bus. What fraction of the bus does it use? (2 decimals)" % (d, b), round(d / b, 2), "Rate over bus bandwidth.", tol=0.01)
    if kind == "ovh":
        s, c, n, w = r.choice([(500, 1500, 4096, 300), (400, 1000, 2048, 250), (600, 1400, 8192, 200)])
        return nat(r, "Setting up a DMA transfer costs %d cycles and the completion interrupt %d cycles. Moving the same %d-byte block with an interrupt per 4 bytes at %d cycles each would cost how many cycles more than DMA?" % (s, c, n, w), n // 4 * w - (s + c), "Interrupt cost minus DMA cost.")
    if kind == "steal":
        w, k = r.choice([256, 512, 1024]), r.choice([1, 2, 3])
        return nat(r, "In cycle stealing each word takes %d bus cycle(s). How many bus cycles does the CPU lose when %d words are moved?" % (k, w), w * k, "Words x cycles per word.")
    x = r.choice([("Holds the bus for the whole block", "Burst mode"), ("Takes one bus cycle per word", "Cycle stealing"), ("Uses only cycles the CPU does not need", "Transparent mode")])
    return mcq(r, "Which DMA mode is described: %s?" % x[0], x[1], [y for y in ["Burst mode", "Cycle stealing", "Transparent mode"] if y != x[1]] + ["Polling"], "The three DMA modes.")


@gen(S, BUS, "Buses", n=60, diff="medium")
def o_bus(r):
    kind = r.choice(["bw", "burst", "eff", "lines", "arb"])
    w, f = r.choice([32, 64, 128]), r.choice([100, 200, 266, 400])
    if kind == "bw":
        return nat(r, "A bus has %d data lines at %d MHz with one transfer per cycle. What is the peak bandwidth in MB/s?" % (w, f), w // 8 * f, "bytes x MHz.")
    a, wt, n = r.choice([1, 2]), r.choice([2, 3, 4]), r.choice([4, 8, 16])
    if kind == "burst":
        return nat(r, "A read burst needs %d address cycle(s), %d wait cycles and then one word per cycle. How many bus cycles for %d words?" % (a, wt, n), a + wt + n, "Address + wait + n.")
    if kind == "eff":
        return nat(r, "For that burst on a %d-bit bus at %d MHz, what is the effective bandwidth in MB/s? (1 decimal)" % (w, f), round(w // 8 * n / (a + wt + n) * f, 1), "Bytes moved / cycles x frequency.", tol=0.1)
    if kind == "lines":
        m = r.randint(3, 9)
        return nat(r, "A centralised parallel arbiter serves %d masters with one request and one grant line each. How many lines does it need?" % m, 2 * m, "Two lines per master.")
    d = sorted(r.sample(range(1, 7), 2))
    return nat(r, "Masters M1 to M6 are daisy-chained with M1 nearest the arbiter. M%d and M%d request. Which wins? (number)" % (d[1], d[0]), d[0], "The nearest requester receives the grant first.")


@gen(S, IOP, "I/O performance", n=60, diff="medium")
def o_iop(r):
    kind = r.choice(["int", "min", "iops", "dma", "amd"])
    if kind == "int":
        n, t = r.choice([(10 ** 5, 4), (5 * 10 ** 4, 6), (2 * 10 ** 5, 2)])
        return nat(r, "A card receives %d packets per second and each interrupt costs %d microseconds. What fraction of the CPU is used? (2 decimals)" % (n, t), round(n * t * 1e-6, 2), "Rate x cost per interrupt.", tol=0.01)
    if kind == "min":
        a, b, c = r.sample([80, 100, 150, 200, 400, 800], 3)
        return nat(r, "A device delivers %d MB/s, the bus carries %d MB/s and the memory %d MB/s. What throughput in MB/s can the chain sustain?" % (a, b, c), min(a, b, c), "The slowest stage limits it.")
    if kind == "iops":
        t = r.choice([5, 8, 10, 12.5, 20])
        return nat(r, "A disk has an average access time of %s ms per request. How many requests per second can it serve?" % p(t), round(1000 / t, 2), "1 / access time.", tol=0.01)
    if kind == "dma":
        s, bl, rate = r.choice([(20, 64, 100), (10, 32, 64), (25, 128, 200)])
        return nat(r, "DMA costs %d microseconds of CPU time per %d KB block (1 KB = 1000 bytes). A device moves %d MB/s. What fraction of the CPU does DMA use? (3 decimals)" % (s, bl, rate), round(rate * 1e6 / (bl * 1000) * s * 1e-6, 3), "Blocks per second x cost per block.", tol=0.001)
    f = r.choice([0.1, 0.2, 0.25, 0.4])
    return nat(r, "I/O takes %s of a program's run time and cannot be sped up. What is the maximum speedup from making everything else infinitely fast? (2 decimals)" % p(f), round(1 / f, 2), "Amdahl's limit 1/f.", tol=0.01)


# ------------------------------------------------------------------ module 8
@gen(S, BTH, "Booth multiplication", n=70, diff="hard", marks=2)
def o_booth(r):
    kind = r.choice(["ops", "prod", "width", "worst", "cls"])
    n = r.choice([4, 6, 8])
    if kind == "ops":
        m = r.randint(1, 2 ** (n - 1) - 1)
        mm = (m << 1)
        ops = sum(1 for i in range(n) if ((mm >> i) & 1) != ((mm >> (i + 1)) & 1))
        return nat(r, "How many add or subtract operations does Booth's algorithm perform for the %d-bit multiplier %s?" % (n, format(m, "0%db" % n)), ops, "Count transitions in the string with an appended 0.")
    if kind == "prod":
        a, b = r.randint(-7, 7), r.randint(-7, 7)
        return nat(r, "Multiplying the 4-bit 2's complement numbers %d and %d with Booth's algorithm gives what decimal product?" % (a, b), a * b, "The product of the two signed values.")
    if kind == "width":
        return nat(r, "Two %d-bit numbers are multiplied. How many bits does the full product need?" % n, 2 * n, "Double length.")
    if kind == "worst":
        return nat(r, "What is the maximum number of add/subtract operations for an %d-bit multiplier in Booth's algorithm?" % n, n, "Alternating bits give a change at every position.")
    return mcq(r, "In Booth's algorithm the multiplier bit pair (Q0, Q-1) = %s means" % r.choice(["10"]), "subtract the multiplicand", ["add the multiplicand", "shift only", "stop"], "10 starts a run of 1s: subtract.")


@gen(S, DIV, "Floating-point arithmetic", n=60, diff="medium")
def o_div(r):
    kind = r.choice(["steps", "q", "shift", "exp", "assoc"])
    if kind == "steps":
        n = r.choice([8, 16, 32, 64])
        return nat(r, "How many steps does restoring division need for an %d-bit dividend?" % n, n, "One quotient bit per step.")
    if kind == "q":
        a, b = r.randint(20, 250), r.randint(3, 12)
        return nat(r, "Dividing %d by %d with integer division gives remainder what?" % (a, b), a % b, "The remainder of the division.")
    if kind == "shift":
        e1, e2 = r.randint(5, 12), r.randint(0, 4)
        return nat(r, "In a floating-point addition the exponents are %d and %d. By how many places is the smaller mantissa shifted right?" % (e1, e2), e1 - e2, "Exponent difference.")
    if kind == "exp":
        a, b = r.randint(120, 135), r.randint(120, 135)
        return nat(r, "In IEEE single precision the stored exponents of two operands are %d and %d. What is the stored exponent of their product before normalisation?" % (a, b), a + b - 127, "Add the stored exponents and subtract the bias once.")
    return mcq(r, "Floating-point addition is", "not always associative", ["always associative", "always exact", "unaffected by rounding"], "Rounding makes the order of additions matter.")


@gen(S, ILP, "Instruction-level parallelism", n=60, diff="medium")
def o_ilp(r):
    kind = r.choice(["cpi", "time", "ipc", "ratio", "vliw"])
    w = r.randint(2, 8)
    if kind == "cpi":
        return nat(r, "What is the ideal CPI of a %d-issue superscalar processor? (2 decimals)" % w, round(1 / w, 2), "1 / width.", tol=0.01)
    if kind == "time":
        ic, ipc, f = r.choice([4, 6, 8, 12, 16, 24]), r.choice([1, 2, 3, 4]), r.choice([2, 3, 4])
        return nat(r, "A program of %d x 10^9 instructions runs at IPC %d on a %d GHz machine. What is the time in seconds? (2 decimals)" % (ic, ipc, f), round(ic / ipc / f, 2), "IC / IPC / f.", tol=0.01)
    if kind == "ipc":
        c = r.randint(3, 10)
        n = c * r.randint(2, 5)
        return nat(r, "A window of %d instructions has a longest dependence chain of %d single-cycle instructions. What is the maximum IPC?" % (n, c), round(n / c, 2), "Instructions / critical path.", tol=0.01)
    if kind == "ratio":
        a = r.choice([1.0, 1.2, 1.4, 1.6, 1.8, 2.0])
        b = round(a * r.choice([1.25, 1.5, 1.6]), 2)
        return nat(r, "A 2-issue machine achieves IPC %s and a 4-issue machine IPC %s on the same code and clock. What is the speedup of the 4-issue machine? (2 decimals)" % (p(a), p(b)), round(b / a, 2), "Ratio of IPCs.", tol=0.01)
    s, f = r.choice([4, 6, 8, 12, 16]), r.choice([0.4, 0.5, 0.6, 0.75, 0.8])
    return nat(r, "A VLIW instruction has %d slots and %d%% are filled on average. How many useful operations does it hold on average? (2 decimals)" % (s, round(f * 100)), round(s * f, 2), "Slots x fill fraction.", tol=0.01)


@gen(S, FLY, "Parallel architectures", n=60, diff="medium")
def o_fly(r):
    kind = r.choice(["cls", "sp", "vec", "cube", "mesh"])
    if kind == "cls":
        x = r.choice([("A GPU applying one instruction to many elements", "SIMD"), ("A multicore processor running different programs", "MIMD"), ("A classic uniprocessor", "SISD"), ("A vector processor", "SIMD"), ("A cluster of independent computers", "MIMD")])
        return mcq(r, "In Flynn's taxonomy, %s is" % x[0], x[1], [y for y in ["SISD", "SIMD", "MISD", "MIMD"] if y != x[1]], "Count instruction and data streams.")
    if kind == "sp":
        t1, p_ = r.choice([100, 120, 160, 200, 240]), r.choice([4, 8, 16, 32])
        tp = round(t1 / p_ * r.choice([1.2, 1.5, 2]), 1)
        return nat(r, "A program takes %d s on one processor and %s s on %d processors. What is the efficiency in percent? (nearest integer)" % (t1, p(tp), p_), round(t1 / tp / p_ * 100), "(T1/Tp)/p.", tol=1)
    if kind == "vec":
        n, v = r.choice([300, 500, 1000, 1500, 2000, 5000]), r.choice([16, 32, 64, 128, 256])
        return nat(r, "How many vector instructions with %d-element registers are needed to add two arrays of %d elements?" % (v, n), math.ceil(n / v), "ceil(n / vector length).")
    if kind == "cube":
        d = r.randint(3, 12)
        return nat(r, "How many nodes does a %d-dimensional hypercube have?" % d, 2 ** d, "2^d.")
    n = r.randint(3, 20)
    return nat(r, "What is the diameter of an %d x %d 2D mesh (no wrap-around links)?" % (n, n), 2 * (n - 1), "Corner to corner distance.")


@gen(S, COH, "Multiprocessor coherence", n=80, diff="medium")
def o_coh(r):
    kind = r.choice(["rd", "wr", "state", "bus", "dir", "sim", "sim"])
    if kind == "sim":
        st = {"A": "I", "B": "I"}
        ops, inval = [], 0
        for _ in range(r.randint(3, 6)):
            c, o = r.choice("AB"), r.choice(["reads", "writes"])
            d = "B" if c == "A" else "A"
            if o == "reads":
                if st[c] == "I":
                    if st[d] != "I":
                        st[d] = "S"
                        st[c] = "S"
                    else:
                        st[c] = "E"
            else:
                if st[d] != "I":
                    st[d] = "I"
                    inval += 1
                st[c] = "M"
            ops.append("core %s %s" % (c, o))
        who = r.choice("AB")
        names = {"M": "Modified", "E": "Exclusive", "S": "Shared", "I": "Invalid"}
        return mcq(r, "Two cores share one block, initially Invalid in both caches. Under MESI with write-invalidate, the operations occur in order: %s. What state is core %s's copy in at the end?" % ("; ".join(ops), who), names[st[who]], [v for v in names.values() if v != names[st[who]]], "Apply the MESI transitions one operation at a time.")
    if kind == "rd":
        return mcq(r, "In MESI, a core reads a block that no other cache holds. Its copy enters state", "Exclusive", ["Shared", "Modified", "Invalid"], "Only one clean copy exists.")
    if kind == "wr":
        return mcq(r, "In MESI, a core writes a block it holds in the Shared state. It must", "invalidate the other copies and move to Modified", ["do nothing", "write to memory only", "move to Exclusive"], "Write-invalidate removes the other copies.")
    if kind == "state":
        x = r.choice([("dirty and the only copy", "Modified"), ("clean and the only copy", "Exclusive"), ("clean and possibly in other caches", "Shared"), ("not valid", "Invalid")])
        return mcq(r, "Which MESI state means the block is %s?" % x[0], x[1], [y for y in ["Modified", "Exclusive", "Shared", "Invalid"] if y != x[1]], "The four MESI states.")
    if kind == "bus":
        n = r.choice([10, 50, 100])
        return nat(r, "A core writes %d times in a row to a block it holds in the Modified state. How many bus transactions do these writes cause?" % n, 0, "Writes to M need no bus traffic.")
    pp, bl = r.choice([(32, 2 ** 20), (64, 2 ** 20), (16, 2 ** 22)])
    return nat(r, "A directory keeps one presence bit per processor for each memory block. For %d processors and %d blocks, how many MB of directory bits are needed (1 MB = 2^20 bytes)?" % (pp, bl), pp * bl / 8 / 2 ** 20, "Processors x blocks / 8 bytes.")
