"""Computer Organization & Architecture · Module 3: Processor Datapath and Control (chapters 11-15)."""
import math

from learn import Ex
from learn.author import Author

A = Author("COA")
A.section("3. Processor Datapath and Control")


def lg(x):
    return int(math.ceil(math.log2(x)))


# =============================================================================================== 3.1
A.chapter("Datapath and Register Transfer", "3.1 Datapath and Register Transfer")

A.lesson("coa-datapath", "The single-bus datapath, register transfers and control steps",
         key="In a single-bus datapath only one register-to-bus transfer happens per clock step, so an instruction is split into control steps, each issuing a few control signals such as R1out, R2in or Add. A two-operand ALU needs one operand held in a temporary register Y. The number of control steps of an instruction is the number of sequential bus transfers it needs.",
         defs=[("Datapath", "The registers, ALU and buses through which data moves during instruction execution."),
               ("Control step", "One clock period in which a set of control signals is active and one bus transfer (or ALU operation) occurs."),
               ("Register transfer", "Moving the contents of one register to another, written R2 <- R1 and implemented by R1out and R2in on a bus.")],
         parts=[dict(h="One-bus organisation", md="""All registers connect to a single internal bus. A register is placed on the bus with its **out** signal (tri-state gate) and loads from the bus with its **in** signal (clock enable). The ALU has two inputs: one is the bus and the other is the temporary register **Y**; its output goes to **Z**. Hence an ALU operation needs: (1) put the first operand into Y; (2) put the second operand on the bus, select the ALU function and load Z; (3) move Z to the destination."""),
               dict(h="Control steps for common operations", md="""| Instruction | Control steps |
|---|---|
| fetch | 1: PCout, MARin, Read, Yin (or Select4, Add, Zin); 2: Zout, PCin, Wait for memory; 3: MDRout, IRin |
| ADD R3, R1, R2 (register) | R1out, Yin; R2out, Add, Zin; Zout, R3in = 3 steps |
| MOV R2, R1 | R1out, R2in = 1 step |
| LOAD R1, (R2) | R2out, MARin, Read; wait; MDRout, R1in = 3 steps |

The number of control signals of a one-bus machine with n general registers is at least `2n` (one in and one out per register) plus ALU and memory signals. A three-bus organisation, with two source buses and one destination bus, completes an ADD in one step."""),
               dict(h="Timing considerations", md="""The clock period must be longer than the slowest step: bus delay, ALU delay plus setup. Memory reads take several cycles, so the control unit inserts wait steps until the memory function completed (MFC) signal arrives. Increasing the number of buses cuts the number of steps but raises the cost and wiring. Registers are edge-triggered, so a register can be read and written in the same step without race-around when the output is on the bus and the input is latched at the end.""")],
         examples=[Ex("Steps for ADD", "In a single-bus datapath how many control steps does ADD R3, R1, R2 (all registers) need after the instruction is fetched?", ["R1out, Yin.", "R2out, Add, Zin.", "Zout, R3in.", "3 steps."], "**3**", verify=lambda: 3),
                   Ex("Steps with memory operand", "A one-bus machine executes MOV R1, (R2) (load from the address in R2) after the fetch. The steps are: R2out, MARin, Read; wait for memory (MFC); MDRout, R1in. How many control steps does it need?", ["Address step 1, wait step 1, transfer step 1."], "**3**", verify=lambda: 1 + 1 + 1),
                   Ex("Control signals", "A one-bus datapath has 16 general registers, each with an in and an out signal. How many control signals do the registers need?", ["2 x 16 = 32."], "**32**", verify=lambda: 2 * 16),
                   Ex("Three-bus machine", "A 3-bus datapath does the register ADD in a single step. By how many steps is it faster than the one-bus machine (3 steps)?", ["3 - 1 = 2."], "**2**", verify=lambda: 3 - 1),
                   Ex("Clock period", "The bus takes 2 ns, the ALU 4 ns and the register setup 1 ns, one after the other in the slowest step. What is the shortest clock period in ns?", ["2 + 4 + 1 = 7 ns."], "**7**", verify=lambda: 2 + 4 + 1)],
         traps=[("Forgetting the temporary register Y", "A single bus cannot present two operands to the ALU at once."),
                ("Counting the memory wait as zero steps", "Memory reads need extra cycles until MFC is set."),
                ("Mixing in and out signals", "Out puts a register on the bus; in loads it from the bus.")],
         quick=[("The register Y in a one-bus datapath holds", ["the result", "the first ALU operand", "the PC", "the opcode"], 1, "It lets the second operand use the bus."),
                ("A 3-bus register ADD takes", ["1 step", "2 steps", "3 steps", "5 steps"], 0, "Two sources and a destination at once."),
                ("R1out means", ["load R1 from the bus", "put R1 on the bus", "clear R1", "read memory"], 1, "Out enables the tri-state output."),
                ("MFC signals", ["memory function complete", "memory fault", "machine flag clear", "multi-fetch control"], 0, "The read is finished.")],
         summary=["One bus: one transfer per step.", "ALU needs the temporary register Y.", "Register ADD takes 3 steps on one bus and 1 on three buses.", "Memory reads add wait steps until MFC.", "Each register needs an in and an out control signal."],
         widget="none", hint="", subs=["Datapath"], weight=4)

# =============================================================================================== 3.2
A.chapter("Hardwired Control", "3.2 Hardwired Control")

A.lesson("coa-hardwired", "Hardwired control unit: step counter, instruction decoder and logic",
         key="A hardwired control unit generates control signals with combinational logic from the step counter, the decoded opcode, condition codes and external inputs. It is fast and used in RISC machines but costly to change. The step counter needs ceil(log2 s) flip-flops for s steps and its decoder has s outputs; the opcode decoder has one output per instruction.",
         defs=[("Hardwired control", "A control unit realised as fixed logic gates that turn the opcode, step and flags into control signals."),
               ("Control step counter", "A counter that tracks the current step of the instruction, reset at the end of each instruction."),
               ("Control signal equation", "A Boolean expression, such as Zin = T1 + T6.ADD + T4.BR, listing the steps and instructions in which the signal is active.")],
         parts=[dict(h="Structure", md="""The IR feeds an **instruction decoder** (outputs INS1 to INSm); the step counter feeds a **step decoder** (T1 to Ts). A control-signal generator combines them with condition codes and external signals. At the end of each instruction, the counter is reset to T1. Each signal is an OR of AND terms, for example: `PCin = T1.Branch_taken + T3.JMP`. The size is set by: step decoder outputs = number of steps; instruction decoder outputs = number of instructions."""),
               dict(h="Design effort and speed", md="""| Property | Hardwired | Microprogrammed |
|---|---|---|
| speed | fast (gate delays only) | slower (control-store access) |
| flexibility | hard to change | easy to change |
| design | complex logic minimisation | systematic microcode |
| used in | RISC | CISC and complex instructions |
| cost for complex ISAs | high | lower |

Fewer and simpler instructions make hardwired control practical. Faster control can be achieved by minimising logic with PLAs."""),
               dict(h="Counting hardware", md="""If the longest instruction needs s steps, the step counter has `ceil(log2 s)` flip-flops. The number of AND terms in the control logic is roughly the number of (instruction, step) pairs in which a signal is active. A PLA implementation has `n` inputs (opcode bits plus step bits plus flags), `p` product terms and `m` outputs equal to the number of control signals.""")],
         examples=[Ex("Step counter", "The longest instruction needs 11 control steps. How many flip-flops does the step counter need?", ["ceil(log2 11) = 4."], "**4**", verify=lambda: lg(11)),
                   Ex("Decoder outputs", "A machine has 45 instructions and a maximum of 8 steps per instruction. How many outputs do the instruction decoder and the step decoder have in total?", ["45 + 8 = 53."], "**53**", verify=lambda: 45 + 8),
                   Ex("Control signal", "Signal Zin is active in step T2 of every instruction and in T4 of ADD only. If there are 6 instructions, in how many (instruction, step) pairs is Zin active?", ["T2 gives 6 pairs.", "T4.ADD adds 1."], "**7**", verify=lambda: 6 + 1),
                   Ex("PLA size", "A hardwired PLA has 6 opcode bits, 4 step-counter bits and 2 flag bits as inputs. How many input lines does the PLA have, counting true and complemented lines?", ["12 inputs.", "True and complement lines 2 x 12 = 24."], "**24**", verify=lambda: 2 * (6 + 4 + 2)),
                   Ex("Gate delay", "The step decoder takes 2 gate delays, the opcode decoder 3 in parallel and the signal OR tree 2 more. What is the control delay in gate delays?", ["The decoders work in parallel; the slower is 3.", "3 + 2 = 5."], "**5**", verify=lambda: max(2, 3) + 2)],
         traps=[("Using the instruction count for the step counter", "The step counter depends on the number of steps of the longest instruction."),
                ("Saying hardwired control is easy to modify", "Changing it means redesigning logic."),
                ("Ignoring condition codes", "Branch signals depend on flags.")],
         quick=[("Hardwired control is generally", ["slower than microprogrammed", "faster than microprogrammed", "unable to branch", "without a clock"], 1, "Only gate delays."),
                ("The step counter is reset", ["every cycle", "at the end of each instruction", "on interrupt only", "never"], 1, "The next instruction starts at T1."),
                ("Which uses hardwired control", ["VAX", "RISC processors", "all CISC", "no machines"], 1, "Simple instructions suit fixed logic."),
                ("A control signal is expressed as", ["a product only", "an OR of AND terms of steps and instructions", "a register", "a memory address"], 1, "Boolean sum of products.")],
         summary=["Control signals = f(step, opcode, flags).", "Step counter flip-flops = ceil(log2 steps).", "Instruction decoder outputs = number of instructions.", "Hardwired is fast but inflexible.", "RISC machines use hardwired control."],
         widget="none", hint="", subs=["Hardwired control", "Concepts"], weight=3)

# =============================================================================================== 3.3
A.chapter("Microprogrammed Control", "3.3 Microprogrammed Control")

A.lesson("coa-microprogram", "Microprogrammed control: control store, microprogram counter and sequencing",
         key="A microprogrammed control unit stores a microroutine for every instruction in a control store (ROM). The microprogram counter or control address register selects the next microinstruction, whose bits are the control signals. Instruction execution time equals the number of microinstructions times the control-store cycle time, and control-store size equals words times word width.",
         defs=[("Microinstruction", "One word of the control store specifying the control signals for one step and how to find the next microinstruction."),
               ("Control store", "A fast memory, usually ROM, that holds all microroutines."),
               ("Microprogram counter (muPC)", "The register that holds the address of the microinstruction to be executed next.")],
         parts=[dict(h="Operation", md="""The fetch microroutine is shared by all instructions. After the instruction is in IR, the opcode is mapped to the starting address of its microroutine (by a decoder or by `muPC <- opcode x k`). The muPC then increments through the microroutine, with branches for conditions and a final jump back to fetch. Because the same routine serves all instructions, the control store can be shorter than a full hardwired design."""),
               dict(h="Sequencing techniques", md="""| Technique | How the next address is found |
|---|---|
| incrementing | muPC <- muPC + 1 |
| branch field | the microinstruction holds an explicit address |
| mapping | the opcode selects the start address |
| subroutine | microsubroutines for shared routines (such as address calculation) |
| conditional | status flags choose between two addresses |

Each microroutine may be fixed in length (padding) or variable with a branch field. With fixed-length routines of r microinstructions, the start address of instruction i is `i x r`."""),
               dict(h="Cost and time", md="""Control-store capacity: `words x bits per word`. If the control store has 2048 words of 40 bits, it holds 80 Kbits = 10 KB. Execution time of an instruction = (number of microinstructions executed) x (control-store cycle). An instruction that needs 6 microinstructions with a 20 ns store takes 120 ns of control time. Microprogramming slows execution but makes complex instruction sets and corrections easy, and allows emulation of other machines.""")],
         examples=[Ex("Control store size", "A control store has 2048 words of 40 bits. What is its size in KB (1 KB = 1024 bytes)?", ["2048 x 40 = 81920 bits.", "81920 / 8 = 10240 bytes = 10 KB."], "**10**", verify=lambda: 2048 * 40 / 8 / 1024),
                   Ex("Start address", "Each instruction's microroutine occupies exactly 8 words. Where does the routine of opcode 13 (counting from 0) start in the control store?", ["13 x 8 = 104."], "**104**", verify=lambda: 13 * 8),
                   Ex("Execution time", "An instruction needs 4 fetch microinstructions and 5 execute microinstructions. The control store cycle is 25 ns. What is the control time in ns?", ["9 microinstructions x 25 = 225 ns."], "**225**", verify=lambda: (4 + 5) * 25),
                   Ex("Control store words", "A processor has 64 opcodes, each routine is exactly 6 microinstructions, and the shared fetch routine is 4. How many words does the control store need?", ["64 x 6 = 384.", "384 + 4 = 388."], "**388**", verify=lambda: 64 * 6 + 4),
                   Ex("Address bits", "How many bits does the control address register need for a control store with 388 words?", ["ceil(log2 388) = 9."], "**9**", verify=lambda: lg(388))],
         traps=[("Counting only execute routines", "The shared fetch routine also occupies the control store."),
                ("Using bytes for width", "Control words are given in bits."),
                ("Assuming microprogrammed control is faster", "An extra control store access makes it slower than hardwired logic.")],
         quick=[("The control store usually is", ["RAM only", "a fast ROM", "the main memory", "a cache"], 1, "It holds fixed microroutines."),
                ("The muPC normally", ["is incremented", "is cleared each step", "stays fixed", "is a pointer into the cache"], 0, "Unless a branch occurs."),
                ("Routine start address for fixed 8-word routines is opcode x", ["2", "4", "8", "16"], 2, "The routine length."),
                ("A benefit of microprogramming is", ["higher speed", "easy modification", "lower memory", "no decoding"], 1, "Change the microcode, not the circuit.")],
         summary=["Each instruction has a microroutine in the control store.", "muPC selects the next microinstruction.", "Start address = opcode x routine length for fixed routines.", "Control-store size = words x word width.", "Microprogramming is flexible but slower than hardwired control."],
         widget="none", hint="", subs=["Microprogrammed control"], weight=4)

# =============================================================================================== 3.4
A.chapter("Microinstruction Formats and Control Store", "3.4 Microinstruction Formats and Control Store")

A.lesson("coa-micro-format", "Horizontal and vertical microinstructions and sizing the control word",
         key="A horizontal microinstruction has one bit per control signal, so it is wide, fast and highly parallel. A vertical microinstruction encodes mutually exclusive signals into fields, so it is narrow but needs decoders and is slower. A field that selects one of n exclusive signals needs ceil(log2(n + 1)) bits if 'no signal' is allowed, otherwise ceil(log2 n).",
         defs=[("Horizontal microinstruction", "A control word with one bit per control signal and little or no encoding."),
               ("Vertical microinstruction", "A control word whose signals are grouped into encoded fields, each decoded to select one signal."),
               ("Mutually exclusive signals", "Signals that are never active in the same step, so they can share an encoded field.")],
         parts=[dict(h="Width calculations", md="""| Format | Control bits for 3 groups of 7, 15 and 4 exclusive signals |
|---|---|
| horizontal | 7 + 15 + 4 = 26 |
| vertical with a no-signal code | ceil(log2 8) + ceil(log2 16) + ceil(log2 5) = 3 + 4 + 3 = 10 |
| vertical without a no-signal code | 3 + 4 + 2 = 9 |

Add the **next-address field**, `ceil(log2 control-store words)` bits, and any condition-select bits. Total control word = control bits + next-address bits + condition bits."""),
               dict(h="Trade-offs", md="""| Property | Horizontal | Vertical |
|---|---|---|
| width | wide | narrow |
| control-store size | large | smaller |
| parallelism | high | low |
| decoding delay | none | decoder per field |
| speed | faster | slower |
| flexibility | more | less |

Real designs use **nanoprogramming** (two-level control store) or mixed formats to balance size and speed. In a horizontal format an entire routine may need fewer words because several transfers happen in one step."""),
               dict(h="Sizing the control store", md="""Control-store size = number of microinstructions x width. The number of microinstructions = sum of routine lengths (fetch plus one routine per instruction, shared pieces counted once). Example: 90 microinstructions with a 26-bit control field and a 7-bit next-address field give `90 x 33 = 2970` bits. When a question asks for the next-address field width, use `ceil(log2 words)` and include extra bits for condition selection if branching on flags is described.""")],
         examples=[Ex("Horizontal width", "A machine has 3 groups of mutually exclusive signals of sizes 7, 15 and 4 and a 9-bit next-address field. Width of a horizontal microinstruction in bits?", ["7 + 15 + 4 = 26 control bits.", "26 + 9 = 35."], "**35**", verify=lambda: 7 + 15 + 4 + 9),
                   Ex("Vertical width", "For the same groups, with each field also having a no-signal code, and the 9-bit next-address field, how many bits is a vertical microinstruction?", ["Fields: ceil(log2 8) = 3, ceil(log2 16) = 4, ceil(log2 5) = 3 gives 10.", "10 + 9 = 19."], "**19**", verify=lambda: lg(8) + lg(16) + lg(5) + 9),
                   Ex("Bits saved", "How many bits per word does vertical encoding save compared with horizontal for that machine?", ["35 - 19 = 16."], "**16**", verify=lambda: 35 - 19),
                   Ex("Control store bits", "A control store with 512 words uses 40-bit microinstructions. How many bits does it hold, and how many address bits does the next-address field need?", ["512 x 40 = 20480 bits.", "log2 512 = 9 address bits."], "**20480 bits, 9 address bits**", verify=lambda: "%d bits, %d address bits" % (512 * 40, lg(512))),
                   Ex("Field width", "One field must select exactly one of 20 exclusive signals and also allow no signal. How many bits does the field need?", ["21 codes are required.", "ceil(log2 21) = 5."], "**5**", verify=lambda: lg(21))],
         traps=[("Forgetting the no-signal code in an encoded field", "A field with n signals and an idle state needs n + 1 codes."),
                ("Leaving out the next-address field", "The control word includes it."),
                ("Encoding signals that are used together", "Only mutually exclusive signals can share a field.")],
         quick=[("Horizontal microinstructions are", ["narrow and slow", "wide and fast", "narrow and fast", "wide and slow"], 1, "One bit per signal."),
                ("Encoding signals together requires them to be", ["always active", "mutually exclusive", "in different registers", "of equal count"], 1, "Only one can be active at a time."),
                ("Nanoprogramming uses", ["two control stores", "no ROM", "a stack", "a cache"], 0, "A second-level store for the control words."),
                ("A field for 8 signals plus idle needs", ["3 bits", "4 bits", "8 bits", "9 bits"], 1, "9 codes need 4 bits.")],
         summary=["Horizontal: one bit per signal; vertical: encoded fields.", "Field width = ceil(log2(n + 1)) with a no-signal code.", "Control word = control bits + next-address + condition bits.", "Control store bits = words x width.", "Vertical saves space and loses parallelism and speed."],
         widget="none", hint="", subs=["Microprogrammed control"], weight=5)

# =============================================================================================== 3.5
A.chapter("Single-Cycle and Multi-Cycle Execution", "3.5 Single-Cycle and Multi-Cycle Execution")

A.lesson("coa-cycle-designs", "Single-cycle and multi-cycle processors: clock period, CPI and total time",
         key="In a single-cycle design every instruction takes one clock whose period equals the longest instruction path, so CPI = 1 and time = IC x longest delay. In a multi-cycle design the period equals the slowest stage and each instruction uses as many cycles as it has stages, so the CPI is the weighted average and the time is IC x CPI x stage delay.",
         defs=[("Single-cycle datapath", "A design in which each instruction completes in exactly one clock cycle, so the clock period is set by the slowest instruction."),
               ("Multi-cycle datapath", "A design in which each instruction is split into several short steps, each one clock cycle, and instructions take different numbers of cycles."),
               ("Critical path", "The longest delay through the datapath, which sets the clock period of the single-cycle design.")],
         parts=[dict(h="Stage delays and the clock", md="""Take stage delays IF 200 ps, ID 100 ps, EX 200 ps, MEM 200 ps, WB 100 ps. The instruction path delays are:

| Instruction | Stages used | Single-cycle path |
|---|---|---|
| load (lw) | IF ID EX MEM WB | 800 ps |
| store (sw) | IF ID EX MEM | 700 ps |
| ALU (add) | IF ID EX WB | 600 ps |
| branch (beq) | IF ID EX | 500 ps |

Single-cycle period = 800 ps (the load). Multi-cycle period = 200 ps (the slowest stage). Cycles per instruction: load 5, store 4, ALU 4, branch 3."""),
               dict(h="Comparing the designs", md="""Time for N instructions: single-cycle `N x 800 ps`; multi-cycle `N x CPI x 200 ps`. With mix 25% lw, 10% sw, 45% add, 20% beq, the multi-cycle CPI = 0.25 x 5 + 0.10 x 4 + 0.45 x 4 + 0.20 x 3 = 4.05, so the time per instruction is 810 ps: slightly worse than the single cycle 800 ps, because every stage is padded to the longest one and registers add overhead. Pipelining improves both: one instruction per 200 ps once full."""),
               dict(h="Why choose one", md="""The single-cycle design wastes time on short instructions; the multi-cycle design reuses hardware (one ALU, one memory) but needs extra registers and a more complex control. Real processors are pipelined, which keeps the short clock of the multi-cycle design with the throughput of one instruction per cycle. Unbalanced stage delays lower pipeline speedup, as shown in module 4.""")],
         examples=[Ex("Single-cycle period", "Stage delays IF 200, ID 100, EX 200, MEM 200 and WB 100 ps. What is the single-cycle clock period (the load instruction path) in ps?", ["200 + 100 + 200 + 200 + 100 = 800."], "**800**", verify=lambda: 200 + 100 + 200 + 200 + 100),
                   Ex("Multi-cycle CPI", "A mix has 25% loads (5 cycles), 10% stores (4 cycles), 45% ALU (4 cycles) and 20% branches (3 cycles). What is the average CPI?", ["1.25 + 0.4 + 1.8 + 0.6 = 4.05."], "**4.05**", verify=lambda: round(0.25 * 5 + 0.10 * 4 + 0.45 * 4 + 0.20 * 3, 2)),
                   Ex("Multi-cycle time", "With a 200 ps clock, what is the average time per instruction in ps for the mix above?", ["4.05 x 200 = 810."], "**810**", verify=lambda: round(4.05 * 200)),
                   Ex("Total time", "How long does a single-cycle processor with an 800 ps clock need for 10^6 instructions, in ms?", ["10^6 x 800 ps = 800 microseconds = 0.8 ms."], "**0.8**", verify=lambda: 1e6 * 800e-12 * 1000),
                   Ex("Speedup of single over multi", "Using the totals above, how many times faster is the single-cycle design than the multi-cycle one? (two decimals)", ["810 / 800 = 1.0125."], "**1.01**", verify=lambda: round(810 / 800, 2))],
         traps=[("Using the average delay for the single-cycle clock", "The clock must fit the slowest instruction."),
                ("Thinking multi-cycle always wins", "Unequal stage delays and register overhead can remove its advantage."),
                ("Forgetting that the load uses all 5 stages", "It sets the single-cycle clock.")],
         quick=[("The single-cycle clock period is set by", ["the fastest instruction", "the slowest instruction", "the average", "the memory size"], 1, "Every instruction must finish in one cycle."),
                ("In a multi-cycle design the clock period equals", ["the slowest stage", "the sum of stages", "the fastest stage", "a fixed 1 ns"], 0, "Each step is one stage."),
                ("The CPI of a single-cycle machine is", ["1", "2", "3", "5"], 0, "One cycle each."),
                ("A load uses", ["3 stages", "4 stages", "5 stages", "2 stages"], 2, "IF ID EX MEM WB.")],
         summary=["Single-cycle: CPI = 1, period = longest instruction path.", "Multi-cycle: period = slowest stage, CPI = weighted number of stages.", "Time = IC x CPI x period.", "Short instructions waste time in the single-cycle design.", "Pipelining combines the short clock with high throughput."],
         widget="none", hint="", subs=["Single and multi cycle"], weight=4)
