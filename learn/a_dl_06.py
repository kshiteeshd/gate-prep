"""Digital Logic · Module 6: Sequential Circuits (chapters 26-30)."""
import math

from learn import Ex
from learn.author import Author

A = Author("DL")
A.section("6. Sequential Circuits")


def jk(q, j, k):
    return (j & (1 - q)) | ((1 - k) & q)


# =============================================================================================== 6.1
A.chapter("Latches and SR/D Flip-Flops", "6.1 Latches and SR/D Flip-Flops")

A.lesson("dl-latches", "Latches and flip-flops: SR latch, gated latch, D latch and edge triggering",
         key="A sequential circuit has memory: its output depends on the present inputs and the stored state. A latch is level sensitive, a flip-flop is edge triggered. The SR latch sets with S = 1, resets with R = 1, holds at S = R = 0, and S = R = 1 is forbidden (NOR form). The D flip-flop copies D to Q on the clock edge: Q+ = D.",
         analogy=("📷", "A latch versus a camera", "A latch is a window that lets the outside change what you see for as long as it is open. A flip-flop is a camera: it takes one snapshot at the clock edge and shows that picture until the next one."),
         defs=[("Latch", "A level-sensitive storage element whose output follows its data inputs while the enable is active."),
               ("Flip-flop", "An edge-triggered storage element that samples its inputs only at the active clock edge."),
               ("Characteristic equation", "An equation giving the next state Q+ in terms of the present state Q and the inputs.")],
         parts=[dict(h="SR latch and D latch", md="""| S | R | Q+ (NOR latch) |
|---|---|---|
| 0 | 0 | Q (hold) |
| 0 | 1 | 0 (reset) |
| 1 | 0 | 1 (set) |
| 1 | 1 | forbidden (both outputs 0, unpredictable after release) |

An SR latch from NAND gates has inverted inputs: S' = R' = 0 is forbidden and S' = R' = 1 holds. Characteristic equation: `Q+ = S + R'Q` with `SR = 0`. A **gated** SR latch adds an enable. The **D latch** has D and an enable: when the enable is 1, Q = D and when 0, it holds. Setting S = D and R = D' removes the forbidden state: `Q+ = D`."""),
               dict(h="Edge-triggered flip-flops", md="""A D flip-flop captures D at the active edge, usually the rising edge, and holds it. It is built as a **master-slave** pair of D latches with opposite enables: the master follows D while the clock is low and the slave copies it when the clock goes high. Its characteristic equation is `Q+ = D`. Edge triggering avoids the **race-through** of a latch, where changes flow through while the enable is high. A flip-flop uses two latches, so it needs 2 latches; in NAND gates a master-slave D flip-flop uses about 8 gates."""),
               dict(h="Asynchronous inputs and symbols", md="""Preset and clear inputs set or reset a flip-flop immediately, independent of the clock, and have priority over the data inputs. A small circle at a clock input marks the active-low (falling) edge; a triangle marks edge triggering. A level-triggered device shows no triangle. State is stored in the flip-flop, so k flip-flops can hold `2^k` different states.""")],
         examples=[Ex("SR next state", "A NOR-based SR latch has Q = 0. S = 1 and R = 0 are applied. What is Q+?", ["S = 1, R = 0 sets the latch."], "**1**", verify=lambda: 1),
                   Ex("Characteristic equation", "For an SR latch with Q = 1, S = 0 and R = 0, evaluate Q+ = S + R'Q.", ["0 + 1.1 = 1."], "**1**", verify=lambda: (0 | ((1 - 0) & 1))),
                   Ex("D flip-flop", "A D flip-flop has Q = 1 and D = 0 at the rising edge. What is Q+?", ["Q+ = D."], "**0**", verify=lambda: 0),
                   Ex("States stored", "How many distinct states can a register of 6 flip-flops hold?", ["2^6 = 64."], "**64**", verify=lambda: 2 ** 6),
                   Ex("Latches in a flip-flop", "A master-slave D flip-flop is made from how many D latches?", ["One master and one slave."], "**2**", verify=lambda: 2)],
         traps=[("Treating a latch as edge triggered", "A latch is transparent while its enable is active."),
                ("Using S = R = 1 in a NOR latch", "It is forbidden because the next state is unpredictable."),
                ("Forgetting the active-low inputs of a NAND latch", "A NAND latch sets with S' = 0.")],
         quick=[("A D flip-flop has Q+ equal to", ["D'", "D", "Q", "Q'"], 1, "It stores D."),
                ("The forbidden input of a NOR SR latch is", ["S = 0, R = 0", "S = 1, R = 1", "S = 1, R = 0", "S = 0, R = 1"], 1, "Both outputs are forced to 0."),
                ("A flip-flop differs from a latch because it is", ["level triggered", "edge triggered", "asynchronous only", "combinational"], 1, "It samples at the clock edge."),
                ("A master-slave flip-flop avoids", ["storage", "race-through", "the clock", "the output"], 1, "Only one stage is transparent at a time.")],
         summary=["Latch: level sensitive. Flip-flop: edge triggered.", "SR: set, reset, hold; S = R = 1 forbidden (NOR).", "D latch: Q = D while enabled, else hold.", "D flip-flop: Q+ = D.", "k flip-flops hold 2^k states."],
         widget="none", hint="", subs=["Latches", "Concepts", "Latch simulation"], weight=4)

# =============================================================================================== 6.2
A.chapter("JK and T Flip-Flops and Conversions", "6.2 JK and T Flip-Flops and Conversions")

A.lesson("dl-jk-t", "JK and T flip-flops: characteristic and excitation tables and conversions",
         key="The JK flip-flop has Q+ = JQ' + K'Q: hold at 00, reset at 01, set at 10, toggle at 11. The T flip-flop has Q+ = T xor Q and toggles when T = 1. The excitation table lists the inputs needed for each wanted transition Q to Q+, and is used to design circuits and to convert one flip-flop type into another.",
         defs=[("Excitation table", "A table listing, for each present state and next state, the flip-flop inputs that cause the transition."),
               ("Toggle", "Changing Q to its complement at the clock edge."),
               ("Conversion", "Building one type of flip-flop from another by adding gates in front of the inputs.")],
         parts=[dict(h="Characteristic and excitation tables", md="""| Q to Q+ | S R | J K | D | T |
|---|---|---|---|---|
| 0 to 0 | 0 X | 0 X | 0 | 0 |
| 0 to 1 | 1 0 | 1 X | 1 | 1 |
| 1 to 0 | 0 1 | X 1 | 0 | 1 |
| 1 to 1 | X 0 | X 0 | 1 | 0 |

Characteristic equations: `D: Q+ = D`, `T: Q+ = T xor Q`, `JK: Q+ = JQ' + K'Q`, `SR: Q+ = S + R'Q`. X means don't-care, which is why JK and SR designs use K-maps with don't-cares."""),
               dict(h="Converting flip-flops", md="""To build flip-flop X from flip-flop Y: write the characteristic equation of X, the excitation table of Y, and solve for Y's inputs as functions of X's inputs and Q. Results to remember: **JK to T** by joining J and K (J = K = T); **JK to D** with J = D and K = D'; **D to T** with D = T xor Q; **D to JK** with D = JQ' + K'Q; **SR to JK** with S = JQ' and R = KQ. A T flip-flop made by tying J and K is the basic cell of counters."""),
               dict(h="Race-around and the clock rate", md="""When J = K = 1 in a level-triggered JK flip-flop, the output toggles repeatedly while the clock is high; this is **race-around**. It is avoided by master-slave construction or edge triggering, or by keeping the clock pulse shorter than the propagation delay. A toggle flip-flop with T = 1 divides the clock frequency by 2.""")],
         examples=[Ex("JK next state", "A JK flip-flop has Q = 1, J = 1 and K = 1. What is Q+?", ["J = K = 1 toggles: 0."], "**0**", verify=lambda: jk(1, 1, 1)),
                   Ex("Another JK", "A JK flip-flop has Q = 0, J = 1, K = 0. What is Q+?", ["J = 1, K = 0 sets the flip-flop."], "**1**", verify=lambda: jk(0, 1, 0)),
                   Ex("T from JK", "A T flip-flop is built from a JK flip-flop. What are J and K in terms of T?", ["Q+ = T xor Q = TQ' + T'Q.", "Compare with JQ' + K'Q: J = T, K = T."], "**J = K = T**", verify=lambda: "J = K = T" if all(jk(q, t, t) == q ^ t for q in (0, 1) for t in (0, 1)) else "no"),
                   Ex("D from T", "A D flip-flop is made from a T flip-flop. What must T be?", ["The next state must be D.", "T = Q xor D."], "**T = D xor Q**", verify=lambda: "T = D xor Q" if all((q ^ (d ^ q)) == d for q in (0, 1) for d in (0, 1)) else "no"),
                   Ex("Frequency division", "A clock of 64 MHz drives a chain of 3 toggle flip-flops, each clocked by the output of the previous. What is the frequency at the last output in MHz?", ["Each stage halves: 64 / 8 = 8."], "**8**", verify=lambda: 64 / 2 ** 3)],
         traps=[("Using J = K = 1 in a level-triggered JK flip-flop", "That causes race-around."),
                ("Misreading X in an excitation table", "X is a don't-care and may be used as 0 or 1."),
                ("Mixing the excitation and characteristic tables", "Characteristic: inputs to next state. Excitation: wanted transition to inputs.")],
         quick=[("For a JK flip-flop the input J = 0, K = 1 gives", ["set", "reset", "toggle", "hold"], 1, "K = 1 clears Q."),
                ("The characteristic equation of a T flip-flop is", ["Q+ = T", "Q+ = T xor Q", "Q+ = TQ", "Q+ = T + Q"], 1, "It toggles when T = 1."),
                ("To go from Q = 0 to Q+ = 1 a JK flip-flop needs", ["J = 0, K = X", "J = 1, K = X", "J = X, K = 1", "J = X, K = 0"], 1, "Set or toggle."),
                ("A D flip-flop is built from a JK flip-flop by", ["J = K", "J = D, K = D'", "J = D', K = D", "J = 1, K = 0"], 1, "Q+ = DQ' + DQ = D.")],
         summary=["JK: hold, reset, set, toggle; Q+ = JQ' + K'Q.", "T: Q+ = T xor Q; D: Q+ = D.", "Excitation tables use X for don't-care.", "JK to T: J = K = T; JK to D: J = D, K = D'.", "J = K = 1 in a level-triggered JK causes race-around."],
         widget="none", hint="", subs=["Flip-flops", "JK and T flip-flops"], weight=5)

# =============================================================================================== 6.3
A.chapter("Registers and Shift Registers", "6.3 Registers and Shift Registers")


def shift_left(bits, n, c, fb=lambda s: 0):
    s = 0
    for _ in range(c):
        s = ((s << 1) | fb(s)) & (2 ** n - 1)
    return s


A.lesson("dl-registers", "Registers, shift registers, ring and Johnson counters",
         key="A register is a group of flip-flops that stores a word; a shift register moves its bits one place per clock. Serial-in loading takes n clocks for n bits. A ring counter circulates a single 1 and has n states; a Johnson (twisted-ring) counter feeds back the complement of the last bit and has 2n states.",
         defs=[("Register", "A group of n flip-flops sharing a clock that stores an n-bit word."),
               ("Shift register", "A register whose flip-flops are connected in a chain so that each clock moves the stored bits one position."),
               ("Johnson counter", "A shift register whose last output is complemented and fed back to the first input; it cycles through 2n states.")],
         parts=[dict(h="Types of shift registers", md="""| Type | Loading | Reading | Clock pulses for n bits |
|---|---|---|---|
| SISO | serial | serial | n to load, n to read out |
| SIPO | serial | parallel | n |
| PISO | parallel | serial | 1 load + n |
| PIPO | parallel | parallel | 1 |

Shifting left by one place doubles an unsigned number; shifting right halves it. A universal shift register has a mode select for shift left, shift right, parallel load and hold. An n-bit register built from D flip-flops needs n flip-flops, and the clock pulse count for serial loading is n."""),
               dict(h="Ring and Johnson counters", md="""A **ring counter** feeds the last output to the first input, initialised to one hot 1000...: it has n states and needs n flip-flops for n states, which is inefficient but needs no decoding. A **Johnson counter** feeds back Q' of the last flip-flop. Starting at 0000 it goes 0000, 0001, 0011, 0111, 1111, 1110, 1100, 1000, back to 0000: **2n states**, and each state is decoded by a single 2-input AND gate. A Johnson counter of n flip-flops can count to 2n; the self-start problem is solved by feeding back from the complement outputs."""),
               dict(h="Uses and timing", md="""Shift registers convert between serial and parallel data, delay a signal by n clocks, and make pseudo-random sequences (linear feedback shift registers). The maximum length of an LFSR sequence of n flip-flops is `2^n - 1` states. A serial adder adds two shift-register operands with one full adder and one carry flip-flop in n clocks.""")],
         examples=[Ex("Serial load", "How many clock pulses load a 12-bit word into a serial-in shift register?", ["One bit per pulse: 12."], "**12**", verify=lambda: 12),
                   Ex("Ring counter states", "A ring counter built from 10 flip-flops has how many different states in its normal cycle?", ["n states for n flip-flops."], "**10**", verify=lambda: 10),
                   Ex("Johnson states", "A Johnson counter built from 10 flip-flops has how many states?", ["2n = 20."], "**20**", verify=lambda: 2 * 10),
                   Ex("Johnson after pulses", "A 4-bit Johnson counter starts at 0000 and shifts left with the complement of the MSB fed back. What is the value (decimal) after 6 pulses?", ["Sequence: 0001, 0011, 0111, 1111, 1110, 1100.", "1100 = 12."], "**12**", verify=lambda: shift_left(None, 4, 6, lambda s: 1 - ((s >> 3) & 1))),
                   Ex("LFSR period", "A maximal-length LFSR of 8 flip-flops has what sequence length?", ["2^8 - 1 = 255."], "**255**", verify=lambda: 2 ** 8 - 1)],
         traps=[("Counting n states for a Johnson counter", "A Johnson counter has 2n states."),
                ("Forgetting to initialise a ring counter", "It must start with a single 1, otherwise it never reaches the one-hot sequence."),
                ("Using n clocks for parallel loading", "Parallel load needs only one clock.")],
         quick=[("A 5-bit Johnson counter has how many states", ["5", "10", "25", "32"], 1, "2n."),
                ("Serial loading of an 8-bit word takes", ["1 pulse", "8 pulses", "16 pulses", "64 pulses"], 1, "One bit per clock."),
                ("A ring counter's feedback is from", ["Q' of the last to the first", "Q of the last to the first", "the clock", "the middle"], 1, "The 1 simply circulates."),
                ("Shifting a binary number left by one bit", ["doubles it", "halves it", "negates it", "squares it"], 0, "Each position doubles in weight.")],
         summary=["Registers hold n bits in n flip-flops.", "SISO takes n clocks; PIPO takes one.", "Ring counter: n states; Johnson counter: 2n states.", "A Johnson state is decoded by a 2-input AND.", "A maximal LFSR has 2^n - 1 states."],
         widget="none", hint="", subs=["Shift registers"], weight=4)

# =============================================================================================== 6.4
A.chapter("Counters", "6.4 Counters")


def ripple_period(n, tpd):
    return n * tpd


A.lesson("dl-counters", "Asynchronous and synchronous counters, modulus and counter design",
         key="An n-bit binary counter has 2^n states. In an asynchronous (ripple) counter each flip-flop is clocked by the previous one, so delays add up and the period must be at least n times the flip-flop delay. A synchronous counter clocks all flip-flops together. A mod-N counter needs ceil(log2 N) flip-flops and a reset or feedback to skip states.",
         defs=[("Modulus", "The number of distinct states in the counting cycle of a counter."),
               ("Ripple (asynchronous) counter", "A counter in which each flip-flop is clocked by the output of the previous one."),
               ("Synchronous counter", "A counter in which all flip-flops receive the same clock and the next-state logic decides which toggle.")],
         parts=[dict(h="Binary counters", md="""A **ripple up counter** uses T (or JK with J = K = 1) flip-flops, each clocked by the Q' of the previous stage; the frequency halves at each stage, so `f_out = f / 2^k` at stage k. The settling time after a clock is `n x t_pd`, which limits the clock rate: `T_clk >= n x t_pd`. In a **synchronous counter**, flip-flop i toggles when all lower bits are 1: `T_i = Q_0 Q_1 ... Q_(i-1)`. The delay is only one flip-flop plus one AND gate (a chain of ANDs adds a little)."""),
               dict(h="Mod-N counters", md="""To count modulo N, use `ceil(log2 N)` flip-flops. For a ripple counter, detect state N with a NAND gate and use it to clear all flip-flops: a mod-10 (decade) counter uses 4 flip-flops and resets when the count 1010 is seen. A synchronous design goes through the steps: choose flip-flop type, make the state table, fill the excitation inputs and minimise with K-maps (unused states are don't-cares). Unused states should lead into the sequence so that the counter is **self-starting**."""),
               dict(h="Up/down, frequency and cascading", md="""A down counter toggles when all lower bits are 0. An up/down counter selects between the two with a control input. Cascading counters multiplies the moduli: mod-6 then mod-10 gives a mod-60 counter, as in a clock. The output frequency of a mod-N counter is `f / N`. Glitches arise in ripple counters when decoding intermediate states, so synchronous designs are preferred for decoding.""")],
         examples=[Ex("Flip-flops for mod N", "How many flip-flops are needed for a mod-100 counter?", ["ceil(log2 100) = 7, since 2^6 = 64 < 100 <= 128."], "**7**", verify=lambda: math.ceil(math.log2(100))),
                   Ex("Ripple period", "A 6-bit ripple counter has flip-flops with propagation delay 12 ns. What is the minimum clock period for all outputs to settle?", ["6 x 12 = 72 ns."], "**72 ns**", verify=lambda: ripple_period(6, 12)),
                   Ex("Output frequency", "A 5-bit ripple counter is clocked at 64 MHz. What is the frequency of the MSB output in MHz?", ["64 / 2^5 = 2."], "**2**", verify=lambda: 64 / 2 ** 5),
                   Ex("After pulses", "A 4-bit binary up counter holds 11. What is its value after 20 clock pulses?", ["(11 + 20) mod 16 = 31 mod 16 = 15."], "**15**", verify=lambda: (11 + 20) % 16),
                   Ex("Cascade", "A mod-12 counter drives a mod-5 counter. What is the overall modulus?", ["12 x 5 = 60."], "**60**", verify=lambda: 12 * 5),
                   Ex("Toggle condition", "In a synchronous 4-bit up counter, flip-flop 3 toggles when Q0 Q1 Q2 = 1. For which count values (0 to 15) does it toggle?", ["Lower bits all 1 means counts 7 and 15."], "**7 and 15**", verify=lambda: " and ".join(str(i) for i in range(16) if i & 7 == 7))],
         traps=[("Using the full ripple delay for a synchronous counter", "A synchronous counter's delay does not grow with n in the same way."),
                ("Rounding log2 N down", "The number of flip-flops is ceil(log2 N)."),
                ("Leaving unused states unspecified", "They are don't-cares in design, but check that the counter returns to the sequence.")],
         quick=[("A mod-16 counter needs", ["3 flip-flops", "4 flip-flops", "8 flip-flops", "16 flip-flops"], 1, "2^4 = 16."),
                ("The MSB of an n-bit ripple counter has frequency", ["f", "f / n", "f / 2^n", "2f"], 2, "Each stage halves."),
                ("In a synchronous up counter T_i is", ["always 1", "the AND of all lower bits", "the OR of all lower bits", "Q_i"], 1, "A bit toggles when all lower bits are 1."),
                ("A decade counter has", ["4 flip-flops and 10 states", "10 flip-flops", "3 flip-flops and 10 states", "5 flip-flops"], 0, "ceil(log2 10) = 4.")],
         summary=["n flip-flops give 2^n states; mod N needs ceil(log2 N).", "Ripple counter period >= n times the flip-flop delay.", "Stage k of a ripple counter has frequency f / 2^k.", "Synchronous counter: T_i = Q_0 ... Q_(i-1).", "Cascading counters multiplies their moduli."],
         widget="none", hint="", subs=["Counters & registers", "Counter design"], weight=5)

# =============================================================================================== 6.5
A.chapter("State Machines and Sequential Timing", "6.5 State Machines and Sequential Timing")

A.lesson("dl-fsm-timing", "Moore and Mealy machines, state counting and register timing",
         key="A finite state machine has a state register and next-state and output logic. A Moore machine's output depends only on the state; a Mealy machine's output depends on the state and the input and so needs fewer states. A synchronous circuit works when T_clk >= t_clk-to-Q + t_logic + t_setup and hold times are met.",
         defs=[("Moore machine", "A finite state machine whose outputs depend only on the present state."),
               ("Mealy machine", "A finite state machine whose outputs depend on the present state and the present inputs."),
               ("Setup and hold time", "Setup is how long data must be stable before the clock edge; hold is how long it must stay stable after it.")],
         parts=[dict(h="Moore versus Mealy", md="""| Property | Moore | Mealy |
|---|---|---|
| output depends on | state | state and input |
| outputs change | after the clock edge | as soon as the input changes |
| states for the same task | usually more | usually fewer |
| output delay | one clock later | immediate |

A sequence detector for a pattern of length L needs about **L states in a Mealy machine and L + 1 in a Moore machine**. With s states, the number of flip-flops is `ceil(log2 s)`. Redundant states are merged by **state minimisation**: two states are equivalent if they give the same outputs and lead to equivalent states."""),
               dict(h="Designing a machine", md="""Draw the state diagram, then the state table, assign binary codes to the states, fill the next-state table using the excitation table of the chosen flip-flop, and minimise with K-maps (unused codes are don't-cares). For the overlapping detector of 101, the Mealy machine has 3 states (no progress, seen 1, seen 10); a transition on input 1 from the last state outputs 1 and goes back to the "seen 1" state. A Moore machine adds a state that has output 1."""),
               dict(h="Timing rules", md="""For flip-flops connected through combinational logic: `T_clk >= t_cq + t_logic + t_setup` (add skew if given). The maximum frequency is `1 / T_clk,min`. A **hold violation** occurs when `t_cq + t_logic(min) < t_hold + skew`; it cannot be fixed by slowing the clock, only by adding delay to the data path. Setup violations are cured by slowing the clock or shortening the logic.""")],
         examples=[Ex("Flip-flops", "A state machine has 20 states. How many flip-flops are needed for a binary encoding?", ["ceil(log2 20) = 5."], "**5**", verify=lambda: math.ceil(math.log2(20))),
                   Ex("Moore detector", "How many states does a Moore machine need to detect the overlapping sequence 1011?", ["A Mealy machine needs 4 states; Moore needs 4 + 1 = 5."], "**5**", verify=lambda: 4 + 1),
                   Ex("Mealy detector", "How many states does a Mealy machine need for the sequence 1011?", ["One state per prefix: empty, 1, 10, 101."], "**4**", verify=lambda: 4),
                   Ex("Clock period", "Flip-flops have clock-to-Q 1 ns and setup 0.5 ns, with 8.5 ns of logic between them. What is the minimum clock period in ns?", ["1 + 8.5 + 0.5 = 10."], "**10 ns**", verify=lambda: 1 + 8.5 + 0.5),
                   Ex("Maximum frequency", "For the 10 ns clock period, what is the maximum frequency in MHz?", ["1 / 10 ns = 100 MHz."], "**100 MHz**", verify=lambda: 1000 / 10),
                   Ex("Hold check", "Clock-to-Q min 1 ns, minimum logic delay 0.2 ns, hold time 1 ns and no skew. By how much (ns) does the data path exceed the hold requirement?", ["Data change arrives after 1 + 0.2 = 1.2 ns.", "Margin 1.2 - 1.0 = 0.2 ns."], "**0.2 ns**", verify=lambda: round(1 + 0.2 - 1.0, 1))],
         traps=[("Using more states for Mealy than Moore", "A Mealy machine generally needs fewer."),
                ("Trying to cure hold violations with a slower clock", "Hold depends on the data path delay, not on the clock period."),
                ("Forgetting setup time in the clock period", "T_clk >= t_cq + t_logic + t_setup.")],
         quick=[("A Moore machine's output depends on", ["the input only", "the state only", "the clock only", "the state and the input"], 1, "That is the definition."),
                ("A hold violation is fixed by", ["a slower clock", "adding delay in the data path", "removing flip-flops", "a faster clock"], 1, "Data must not change too early."),
                ("A machine with 9 states needs how many flip-flops", ["3", "4", "5", "9"], 1, "ceil(log2 9)."),
                ("The maximum clock frequency is limited by", ["the shortest path", "the longest path", "the number of inputs", "the supply voltage only"], 1, "Setup on the slowest path.")],
         summary=["Moore: output from the state; Mealy: from the state and input.", "Detector of length L: L states (Mealy), L + 1 (Moore).", "Flip-flops needed = ceil(log2 states).", "T_clk >= t_cq + t_logic + t_setup.", "Hold violations need extra data-path delay."],
         widget="none", hint="", subs=["Timing & FSM", "State machines"], weight=5)
