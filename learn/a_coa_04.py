"""Computer Organization & Architecture · Module 4: Pipelining (chapters 16-20)."""
import math

from content.g_coa import pipeline_cycles
from learn import Ex
from learn.author import Author

A = Author("COA")
A.section("4. Pipelining")


def pipe_time(n, k, t):
    return (k + n - 1) * t


def two_bit(seq, state=0):
    """2-bit saturating predictor: states 0,1 predict not-taken; 2,3 predict taken. Returns number of mispredictions."""
    miss = 0
    for taken in seq:
        pred = state >= 2
        miss += pred != taken
        state = min(3, state + 1) if taken else max(0, state - 1)
    return miss


# =============================================================================================== 4.1
A.chapter("Pipeline Fundamentals", "4.1 Pipeline Fundamentals")

A.lesson("coa-pipeline-basics", "Pipelining: stages, throughput, latency and ideal speedup",
         key="A k-stage pipeline overlaps instructions so that, once full, one instruction completes every clock. Time for n instructions is (k + n - 1) clock periods, against n x k periods unpipelined, so speedup = n k / (k + n - 1), which approaches k for large n. Pipelining raises throughput but does not shorten the latency of a single instruction.",
         analogy=("🧺", "A laundry line", "While the first load dries, the second is in the washer and the third is being sorted. Each load still takes the same total time, but a finished load now comes out every wash cycle."),
         defs=[("Pipeline", "A technique that divides an instruction into stages and executes different stages of several instructions at the same time."),
               ("Throughput", "The number of instructions completed per unit time; for an ideal pipeline, one per clock period."),
               ("Latency", "The total time one instruction takes to pass through all stages.")],
         parts=[dict(h="Timing formulas", md="""| Quantity | Formula |
|---|---|
| clock period | slowest stage + latch (register) delay |
| time for n instructions | (k + n - 1) x t |
| time without pipeline | n x k x t (if stages are equal) |
| speedup | n k / (k + n - 1) |
| maximum speedup | k (as n grows) |
| ideal CPI | 1 |
| throughput | 1 / t once full |
| efficiency | speedup / k |

The first instruction takes `k` clocks; each later one finishes one clock after the previous. The **classic five stages** are IF (fetch), ID (decode and register read), EX (execute or address), MEM (memory access) and WB (write back)."""),
               dict(h="Why it does not reach k", md="""Real speedup is below k because of: stage delays that are not equal (the clock follows the slowest); latch overhead added to every stage; pipeline fill and drain (the factor `k + n - 1`); and **hazards**, which insert stall cycles. A pipeline deeper than needed may hurt: more stages mean more hazards and more latch overhead. With stalls the effective CPI is `1 + average stall cycles per instruction`."""),
               dict(h="Unbalanced stages", md="""When stage delays are unequal, the unpipelined time per instruction is the **sum** of the stage delays, but the pipelined clock is the **maximum** delay plus latch delay. Speedup (large n) = (sum of stage delays) / (max stage delay + latch delay). For stage delays 5, 7, 10, 8, 6 ns and latch delay 1 ns the sum is 36 ns and the clock is 11 ns, so the speedup is 36/11 = 3.27, much less than 5.""")],
         examples=[Ex("Time for n instructions", "How many clock cycles does a 5-stage pipeline need to run 100 instructions with no stalls?", ["(k + n - 1) = 5 + 99 = 104."], "**104**", verify=lambda: 5 + 100 - 1),
                   Ex("Speedup", "Equal stages: what is the speedup of a 5-stage pipeline for 100 instructions (two decimals)?", ["Unpipelined 500 cycles, pipelined 104.", "500 / 104 = 4.81."], "**4.81**", verify=lambda: round(5 * 100 / (5 + 100 - 1), 2)),
                   Ex("Unbalanced stages", "Stage delays are 5, 7, 10, 8 and 6 ns and the latch delay is 1 ns. What is the clock period in ns and the steady-state speedup (two decimals) over the unpipelined machine?", ["Clock = 10 + 1 = 11 ns.", "Unpipelined = 36 ns; speedup 36/11 = 3.27."], "**11 ns and 3.27**", verify=lambda: "%d ns and %.2f" % (10 + 1, (5 + 7 + 10 + 8 + 6) / 11)),
                   Ex("Time in ns", "A 6-stage pipeline has a 2 ns clock. How long does it take to execute 50 instructions, in ns?", ["(6 + 49) x 2 = 110."], "**110**", verify=lambda: pipe_time(50, 6, 2)),
                   Ex("Throughput", "At 1 GHz with no stalls, how many million instructions per second does a pipeline complete once full?", ["One per ns = 1000 million per second."], "**1000**", verify=lambda: 1e9 / 1e6)],
         traps=[("Using n x k for the pipelined time", "The pipelined time is k + n - 1 periods."),
                ("Believing latency falls", "Latency per instruction stays the same or rises slightly because of latches."),
                ("Using the average stage delay for the clock", "The slowest stage plus latch delay sets the clock.")],
         quick=[("The ideal CPI of a pipeline is", ["0.5", "1", "k", "n"], 1, "One instruction per clock."),
                ("Pipelined time for n instructions with k stages is", ["n k", "n + k", "k + n - 1", "n - k"], 2, "Fill time plus n - 1."),
                ("The maximum speedup of a k-stage pipeline is", ["k", "k + 1", "k^2", "2k"], 0, "As n tends to infinity."),
                ("A pipeline improves", ["latency", "throughput", "both equally", "neither"], 1, "More instructions per unit time.")],
         summary=["n instructions take (k + n - 1) clocks.", "Speedup = n k / (k + n - 1) tends to k.", "Clock = slowest stage + latch delay.", "Pipelining raises throughput, not latency.", "Stalls raise CPI above 1."],
         widget="pipeline", hint="Step an instruction stream through the stages.", subs=["Pipeline speedup"], weight=5)

# =============================================================================================== 4.2
A.chapter("Structural Hazards", "4.2 Structural Hazards")

A.lesson("coa-structural-hazard", "Structural hazards: resource conflicts and their cost",
         key="A structural hazard occurs when two instructions need the same hardware resource in the same cycle, such as a single memory port used for an instruction fetch and a data access. The later instruction stalls. CPI = 1 + (fraction of conflicting instructions x stall cycles). It is removed by duplicating the resource, for example separate instruction and data caches.",
         defs=[("Structural hazard", "A conflict in which the hardware cannot support all combinations of overlapped instructions in the same cycle."),
               ("Stall (bubble)", "A cycle in which a pipeline stage does no useful work because an instruction must wait."),
               ("Reservation table", "A table showing which pipeline stage uses which resource in which cycle, used to detect conflicts.")],
         parts=[dict(h="Typical sources", md="""| Source | Fix |
|---|---|
| one memory for instructions and data | split I-cache and D-cache |
| one register-file write port | write port per result, or write in the first half and read in the second |
| a non-pipelined unit such as a divider | duplicate or pipeline the unit |
| one ALU used for address and data | extra adder |

With a single memory port, whenever a load or store reaches MEM, the instruction that is in IF must wait one cycle: that is one stall per memory instruction. With 30% loads and stores the CPI is `1 + 0.3 x 1 = 1.3`."""),
               dict(h="Counting stalls", md="""Mark the cycles in which each instruction uses each resource; a stall is needed whenever two instructions want the same resource in the same cycle, and the **later** instruction in program order is delayed. If a non-pipelined unit of latency L is used by consecutive instructions, they must be L cycles apart, giving L - 1 stall cycles for each pair. Draw the diagram carefully: a stall also delays all instructions behind it."""),
               dict(h="Cost-benefit", md="""Duplicating a resource costs area but removes stalls. For a machine with 30% memory instructions, the speedup from removing the structural hazard is `1.3 / 1.0 = 1.3` if the clock is unchanged. A designer compares this with the extra cost (and possibly a longer cycle). A reservation table with a collision at distance d forbids starting a new operation d cycles after the previous one.""")],
         examples=[Ex("CPI with one memory port", "30% of instructions are loads or stores and each causes a 1-cycle stall because of a single memory port. What is the CPI?", ["1 + 0.3 x 1 = 1.3."], "**1.3**", verify=lambda: 1 + 0.3 * 1),
                   Ex("Speedup from split caches", "Removing that hazard changes the CPI from 1.3 to 1.0 at the same clock. What is the speedup (two decimals)?", ["1.3 / 1.0 = 1.3."], "**1.3**", verify=lambda: round(1.3 / 1.0, 2)),
                   Ex("Execution time", "A program of 2 x 10^6 instructions runs with CPI 1.3 on a 2 GHz pipeline. What is the time in ms?", ["Cycles 2.6 x 10^6.", "Time = 2.6 x 10^6 / 2 x 10^9 = 1.3 ms."], "**1.3**", verify=lambda: 2e6 * 1.3 / 2e9 * 1000),
                   Ex("Non-pipelined unit", "A floating-point unit of latency 4 cycles is not pipelined. Two consecutive instructions both use it. How many stall cycles does the second one need?", ["The second must wait 4 - 1 = 3 cycles."], "**3**", verify=lambda: 4 - 1),
                   Ex("Stalls per hundred", "In 100 instructions, 25 are memory accesses with 1 stall each in a single-port design. How many extra cycles are lost?", ["25 stalls."], "**25**", verify=lambda: 25 * 1)],
         traps=[("Stalling the earlier instruction", "In program order, the later instruction waits."),
                ("Ignoring that a stall delays all instructions behind", "The whole pipeline behind the stalled one waits."),
                ("Counting a hazard for every instruction", "Only the conflicting instructions create stalls.")],
         quick=[("A structural hazard arises from", ["data dependence", "a resource conflict", "a branch", "a cache hit"], 1, "Two uses of one resource in one cycle."),
                ("A common remedy is", ["splitting the I-cache and D-cache", "removing registers", "adding stalls", "slowing the clock"], 0, "Duplicate the resource."),
                ("With 40% memory instructions and one stall each, CPI is", ["1.0", "1.4", "2.0", "0.6"], 1, "1 + 0.4."),
                ("The instruction that stalls is", ["the older one", "the later one", "both", "none"], 1, "Older instructions keep priority.")],
         summary=["Structural hazard = resource conflict.", "Single memory port: one stall per load or store.", "CPI = 1 + (conflict fraction x stall cycles).", "Remedy: duplicate or pipeline the resource.", "The later instruction stalls."],
         widget="pipeline", hint="", subs=["Structural hazards", "Concepts"], weight=4)

# =============================================================================================== 4.3
A.chapter("Data Hazards and Forwarding", "4.3 Data Hazards and Forwarding")

A.lesson("coa-data-hazard", "Data hazards: RAW, WAR, WAW, forwarding and load-use stalls",
         key="A data hazard arises when an instruction needs a result that a previous instruction has not yet produced. The dangerous kind in an in-order pipeline is read-after-write (RAW). Without forwarding the consumer waits until the producer has written the register; with forwarding the result is passed from the EX or MEM stage, leaving only a one-cycle stall for a load followed by a use.",
         defs=[("RAW hazard", "Read after write: a later instruction reads a register that an earlier instruction has yet to write; a true dependence."),
               ("Forwarding (bypassing)", "Passing a result from a pipeline register directly to the ALU input of a later instruction without waiting for the register file write."),
               ("Load-use hazard", "A RAW hazard in which an instruction uses the result of the immediately preceding load, which a bypass cannot fully hide.")],
         parts=[dict(h="Hazard types", md="""| Type | Meaning | In a 5-stage in-order pipeline |
|---|---|---|
| RAW | read after write (true dependence) | the real problem |
| WAR | write after read (anti dependence) | cannot occur |
| WAW | write after write (output dependence) | cannot occur (writes are in order) |

WAR and WAW matter in out-of-order machines and are removed by **register renaming**. For the five-stage pipeline assume the register file writes in the first half of a cycle and reads in the second, so a consumer may be in ID in the same cycle in which the producer is in WB."""),
               dict(h="Stalls without and with forwarding", md="""A dependent instruction that follows a producer directly (distance 1) needs: **2 stall cycles** without forwarding; **0 stalls** with forwarding for an ALU result; **1 stall** with forwarding for a load. At distance 2, an ALU producer costs 1 stall without forwarding and none with it. At distance 3 or more there is no stall. In general, without forwarding the stalls are `max(0, 3 - d)` for distance d (with the half-cycle write and read), and with forwarding they are `1 - (d - 1)` for a load and 0 for ALU results."""),
               dict(h="Counting cycles for a sequence", md="""For m instructions with s total stall cycles in a 5-stage pipeline, the time is `5 + (m - 1) + s` cycles. Process the instructions in order, track the cycle in which each reaches ID, and delay each consumer until its operand is available. A stall also pushes every later instruction back. Compilers reduce the stalls by **scheduling**: moving independent instructions between a load and its use.""")],
         examples=[Ex("Stalls without forwarding", "In a 5-stage pipeline with no forwarding (register file written in the first half-cycle, read in the second), how many stall cycles occur between ADD R1,R2,R3 and an immediately following SUB R4,R1,R5?", ["The consumer in ID must wait until the producer's WB.", "Distance 1 gives 2 stalls."], "**2**", verify=lambda: max(0, 3 - 1)),
                   Ex("Cycles without forwarding", "How many cycles does this sequence take with no forwarding? LW R1,0(R2); ADD R3,R1,R4; ADD R5,R3,R1.", ["Dependences force stalls after each instruction.", "Simulation gives 11 cycles."], "**11**", verify=lambda: pipeline_cycles([("LW", "R1", ["R2"]), ("ADD", "R3", ["R1", "R4"]), ("ADD", "R5", ["R3", "R1"])], False)),
                   Ex("Cycles with forwarding", "The same sequence with full forwarding takes how many cycles?", ["One load-use stall.", "5 + 2 + 1 = 8."], "**8**", verify=lambda: pipeline_cycles([("LW", "R1", ["R2"]), ("ADD", "R3", ["R1", "R4"]), ("ADD", "R5", ["R3", "R1"])], True)),
                   Ex("Chain of ALU instructions", "Four instructions: ADD R1,R2,R3; ADD R4,R1,R5; ADD R6,R4,R7; ADD R8,R9,R10. How many cycles with forwarding?", ["No stalls with forwarding.", "5 + 3 = 8."], "**8**", verify=lambda: pipeline_cycles([("ADD", "R1", ["R2", "R3"]), ("ADD", "R4", ["R1", "R5"]), ("ADD", "R6", ["R4", "R7"]), ("ADD", "R8", ["R9", "R10"])], True)),
                   Ex("The same chain without forwarding", "How many cycles without forwarding?", ["Each dependent pair adds 2 stalls (the third also depends on the second).", "8 + 4 = 12."], "**12**", verify=lambda: pipeline_cycles([("ADD", "R1", ["R2", "R3"]), ("ADD", "R4", ["R1", "R5"]), ("ADD", "R6", ["R4", "R7"]), ("ADD", "R8", ["R9", "R10"])], False))],
         traps=[("Thinking forwarding removes every stall", "A load followed by a dependent instruction still stalls one cycle."),
                ("Counting WAR and WAW hazards in a simple pipeline", "Only RAW occurs in the classic in-order five-stage pipeline."),
                ("Not delaying later instructions after a stall", "A stall pushes back everything behind it.")],
         quick=[("The hazard that can happen in an in-order 5-stage pipeline is", ["RAW", "WAR", "WAW", "none"], 0, "Writes occur in order."),
                ("A load followed immediately by a user needs, with forwarding,", ["no stall", "1 stall", "2 stalls", "3 stalls"], 1, "The value exists after MEM."),
                ("Forwarding passes data from", ["the register file", "pipeline registers to the ALU input", "memory to the cache", "the PC"], 1, "Bypass paths."),
                ("Compiler scheduling reduces stalls by", ["adding instructions", "moving independent instructions into the gap", "removing registers", "disabling forwarding"], 1, "It fills the delay.")],
         summary=["Only RAW hazards occur in a classic in-order pipeline.", "No forwarding: dependent neighbour costs 2 stalls.", "With forwarding: ALU 0 stalls, load-use 1 stall.", "Time = 5 + (m - 1) + stalls.", "Scheduling and renaming reduce hazards."],
         widget="pipeline", hint="", subs=["Hazards (cycle-accurate)"], weight=5)

# =============================================================================================== 4.4
A.chapter("Control Hazards and Branch Prediction", "4.4 Control Hazards and Branch Prediction")

A.lesson("coa-control-hazard", "Control hazards: branch penalty, prediction and delay slots",
         key="A control hazard arises because a branch changes the PC and the pipeline has already fetched following instructions. The branch penalty is the number of cycles lost when the guess is wrong. CPI = 1 + (branch frequency x misprediction rate x penalty). Remedies are prediction (static or dynamic), early resolution of branches and delayed branches.",
         defs=[("Branch penalty", "The number of cycles wasted when a branch is resolved after wrongly fetched instructions have entered the pipeline."),
               ("Branch prediction", "Guessing the direction (and target) of a branch so that fetch can continue without waiting."),
               ("Delay slot", "An instruction slot after a branch that is always executed; the compiler fills it with a useful instruction.")],
         parts=[dict(h="Penalty and CPI", md="""Without prediction, if the branch is resolved in stage `s` (counting IF as 1), the penalty is `s - 1` cycles: 2 cycles if resolved in ID, 3 if in EX, 4 if in MEM. Effective CPI = `1 + f_b x p_m x penalty`, where f_b is the branch fraction and p_m the fraction of branches that cause the penalty. With 20% branches, all taken, 3-cycle penalty: CPI = 1 + 0.2 x 3 = 1.6."""),
               dict(h="Prediction schemes", md="""| Scheme | Idea |
|---|---|
| predict not taken | keep fetching sequentially; flush if taken |
| predict taken | fetch the target (needs the target early) |
| static by direction | backward branches (loops) taken, forward not taken |
| 1-bit dynamic | remember the last outcome; two misses per loop |
| 2-bit saturating counter | change prediction only after two misses; one miss per loop |
| branch target buffer | caches target addresses |

A loop executed n times with a 1-bit predictor mispredicts the exit and the first iteration of the next execution: 2 per loop run. A 2-bit predictor mispredicts only the exit when trained. Reducing the penalty: compute the target and condition early (in ID) so the penalty is 1."""),
               dict(h="Delayed branches", md="""With a one-slot delayed branch, the instruction after the branch always executes, so a compiler moves a useful independent instruction there. If it cannot, a NOP fills the slot. The benefit is the fraction of slots filled usefully: if 60% are filled, the effective penalty falls from 1 to 0.4. Deeper pipelines have longer penalties and rely on accurate predictors; modern predictors reach over 95% accuracy.""")],
         examples=[Ex("Branch CPI", "20% of instructions are branches, all taken, with a 3-cycle penalty and no prediction. What is the CPI?", ["1 + 0.2 x 3 = 1.6."], "**1.6**", verify=lambda: 1 + 0.2 * 3),
                   Ex("Misprediction rate", "20% branches, 90% predicted correctly, penalty 4 cycles. What is the CPI (two decimals)?", ["1 + 0.2 x 0.1 x 4 = 1.08."], "**1.08**", verify=lambda: round(1 + 0.2 * 0.1 * 4, 2)),
                   Ex("Penalty by stage", "Branches resolve in the MEM stage (stage 4) of a 5-stage pipeline with no prediction. What is the penalty in cycles?", ["Resolved in stage 4: 4 - 1 = 3."], "**3**", verify=lambda: 4 - 1),
                   Ex("2-bit predictor", "A 2-bit saturating predictor starts in state 0 (strongly not taken). The outcomes are T T T N T T T N (T = taken, N = not taken). How many mispredictions occur?", ["Starting at 0: miss, miss (state 1 predicts N), then state 2 predicts T...", "Simulation gives 4 misses."], "**4**", verify=lambda: two_bit([1, 1, 1, 0, 1, 1, 1, 0])),
                   Ex("Delay slot", "60% of delay slots are filled with useful instructions, the rest with NOPs. A branch has a 1-cycle penalty without the slot. What is the average penalty per branch?", ["Unfilled slots waste 1 cycle: 0.4 x 1 = 0.4."], "**0.4**", verify=lambda: round((1 - 0.6) * 1, 1))],
         traps=[("Using the stage number as the penalty", "The penalty is the stage number minus 1."),
                ("Forgetting that only mispredicted branches pay", "Correct predictions cost nothing."),
                ("Assuming a 1-bit predictor is accurate on loops", "It misses twice per loop execution.")],
         quick=[("The 2-bit predictor changes its prediction after", ["one miss", "two consecutive misses", "never", "three misses"], 1, "It has hysteresis."),
                ("If branches resolve in EX (stage 3), the penalty is", ["1", "2", "3", "4"], 1, "3 - 1."),
                ("A delay slot is filled by", ["the hardware", "the compiler", "the OS", "the cache"], 1, "Software scheduling."),
                ("Predict-not-taken fetches", ["the target", "the next sequential instruction", "nothing", "two paths"], 1, "Taken branches flush.")],
         summary=["Branch penalty = resolution stage - 1.", "CPI = 1 + f_b x miss rate x penalty.", "1-bit predictor: 2 misses per loop; 2-bit: 1.", "Resolve branches early to cut the penalty.", "Delay slots help if filled with useful instructions."],
         widget="pipeline", hint="", subs=["Branch prediction"], weight=5)

# =============================================================================================== 4.5
A.chapter("Pipeline Performance and Dependences", "4.5 Pipeline Performance and Dependences")

A.lesson("coa-pipeline-perf", "Pipeline performance with stalls, dependences and deeper pipelines",
         key="With stall cycles per instruction s, the CPI is 1 + s and the speedup over an unpipelined machine of equal clock is k / (1 + s) for a k-stage pipeline. Dependences are data, name or control; only true (data) dependences force order. Execution time = IC x (1 + s) x clock period, and deeper pipelines trade a shorter clock for more stalls.",
         defs=[("Data dependence", "An instruction uses a value produced by an earlier one; it must wait for it."),
               ("Name dependence", "Two instructions use the same register or memory name without passing data; renaming removes it."),
               ("Pipeline depth", "The number of stages; deeper pipelines can have shorter clock periods but longer hazard penalties.")],
         parts=[dict(h="Performance with stalls", md="""For an ideal pipeline, speedup equals the depth k. With `s` average stall cycles per instruction:

`speedup = (unpipelined time per instruction) / ((1 + s) x pipelined clock)`. If the unpipelined machine has CPI 1 and the same cycle time as the pipelined one divided by k, the speedup is `k / (1 + s)`. With k = 5 and s = 0.5, speedup = 3.33. The total time of N instructions is `(N - 1 + k + stalls) x t`, approaching `N x (1 + s) x t`."""),
               dict(h="Kinds of dependence", md="""| Dependence | Example | Effect |
|---|---|---|
| true (RAW) | ADD R1,R2,R3 then SUB R4,R1,R5 | must wait |
| anti (WAR) | read R1, then write R1 | order matters in out-of-order machines |
| output (WAW) | two writes to R1 | order matters |
| control | instruction after a branch | executed only if the branch goes that way |

Name dependences are removed by renaming; true dependences set the **limit of parallelism**, the length of the longest dependence chain (critical path) of the code."""),
               dict(h="Deeper pipelines and superpipelining", md="""If stage logic can be split, a deeper pipeline lowers the cycle time `t`, but it increases the branch and load penalties in cycles. The best depth balances them. A **superpipelined** processor has stages shorter than the basic operation; a **superscalar** processor issues more than one instruction per clock (see module 8). Latency of one instruction in ns equals `k x t`, which can grow when k increases and t shrinks little because of latch overhead.""")],
         examples=[Ex("Speedup with stalls", "A 5-stage pipeline has an average of 0.5 stall cycles per instruction. What is its speedup over the unpipelined machine (same clock rate divided by 5, CPI 1)? (two decimals)", ["5 / (1 + 0.5) = 3.33."], "**3.33**", verify=lambda: round(5 / 1.5, 2)),
                   Ex("Time", "A program of 10^7 instructions runs on a pipeline with CPI 1.4 and a 1 ns clock. What is its running time in ms?", ["10^7 x 1.4 x 1 ns = 14 ms."], "**14**", verify=lambda: 1e7 * 1.4 * 1e-9 * 1000),
                   Ex("CPI from mix", "On a pipeline 25% of instructions are loads, 40% of which are followed by a dependent instruction (1 stall), and 20% are branches with 30% mispredicted (2 stalls). What is the CPI?", ["Load stalls 0.25 x 0.4 x 1 = 0.10.", "Branch stalls 0.2 x 0.3 x 2 = 0.12.", "CPI = 1.22."], "**1.22**", verify=lambda: round(1 + 0.25 * 0.4 * 1 + 0.2 * 0.3 * 2, 2)),
                   Ex("Deeper pipeline", "Pipeline A has 5 stages with a 2 ns clock and CPI 1.2. Pipeline B has 10 stages with a 1.1 ns clock and CPI 1.5. What is the time per instruction of the faster one in ns?", ["A: 1.2 x 2 = 2.4 ns.", "B: 1.5 x 1.1 = 1.65 ns, which is faster."], "**1.65**", verify=lambda: round(min(1.2 * 2, 1.5 * 1.1), 2)),
                   Ex("Dependence chain", "In a code fragment the longest chain of true dependences has 6 instructions, each taking 1 cycle. What is the minimum number of cycles, however wide the machine?", ["The chain must run in sequence: 6 cycles."], "**6**", verify=lambda: 6)],
         traps=[("Assuming speedup equals the number of stages", "Stalls reduce it to k/(1 + s)."),
                ("Comparing pipelines by CPI alone", "The clock period also changes with depth."),
                ("Believing WAR and WAW limit parallelism permanently", "Renaming removes name dependences.")],
         quick=[("Speedup with s stalls per instruction is", ["k x (1 + s)", "k / (1 + s)", "k + s", "k - s"], 1, "Each stall wastes a slot."),
                ("A dependence removable by renaming is", ["true dependence", "name dependence", "control dependence", "branch"], 1, "No data flows."),
                ("The length of the longest dependence chain sets", ["the clock", "the minimum execution time", "the cache size", "the pipeline depth"], 1, "It cannot be parallelised."),
                ("Deeper pipelines tend to", ["raise hazard penalties", "remove hazards", "remove latches", "lower the CPI always"], 0, "More stages mean more cycles lost per hazard.")],
         summary=["CPI = 1 + stalls per instruction.", "Speedup = k / (1 + s) for equal clock scaling.", "True dependences limit parallelism; name dependences can be renamed.", "Time = IC x CPI x clock.", "Depth trades clock period against penalties."],
         widget="pipeline", hint="", subs=["Dependences", "Pipeline performance"], weight=4)
