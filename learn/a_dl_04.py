"""Digital Logic · Module 4: Arithmetic and Timing of Combinational Circuits (chapters 16-20)."""
import itertools

from learn import Ex
from learn.author import Author

A = Author("DL")
A.section("4. Arithmetic Circuits and Combinational Timing")


def fa(a, b, c):
    return (a ^ b ^ c, (a & b) | (c & (a ^ b)))


def ripple(x, y, n, cin=0):
    carries, s, c = [cin], 0, cin
    for i in range(n):
        bit, c = fa((x >> i) & 1, (y >> i) & 1, c)
        s |= bit << i
        carries.append(c)
    return s, carries


# =============================================================================================== 4.1
A.chapter("Half and Full Adders", "4.1 Half and Full Adders")

A.lesson("dl-adders", "Half adder and full adder: equations, gate counts and construction",
         key="A half adder adds two bits: Sum = A xor B and Carry = AB. A full adder adds two bits and a carry-in: Sum = A xor B xor Cin and Cout = AB + Cin(A xor B). A full adder is two half adders plus an OR gate, which is 5 two-input gates.",
         defs=[("Half adder", "A circuit that adds two single bits and produces a sum bit and a carry bit."),
               ("Full adder", "A circuit that adds two bits and an incoming carry, producing a sum bit and an outgoing carry."),
               ("Carry-out", "The bit passed to the next more significant stage when a stage's sum is 2 or 3.")],
         parts=[dict(h="Equations and truth table", md="""| A | B | Cin | Sum | Cout |
|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 |
| 0 | 0 | 1 | 1 | 0 |
| 0 | 1 | 0 | 1 | 0 |
| 0 | 1 | 1 | 0 | 1 |
| 1 | 0 | 0 | 1 | 0 |
| 1 | 0 | 1 | 0 | 1 |
| 1 | 1 | 0 | 0 | 1 |
| 1 | 1 | 1 | 1 | 1 |

Sum is the odd-parity function, 1 when an odd number of inputs are 1; Cout is the majority function, `AB + BCin + ACin`. A half adder is the first four rows with Cin fixed at 0."""),
               dict(h="Building a full adder", md="""**From two half adders:** the first adds A and B to give a partial sum S1 = A xor B and carry C1 = AB; the second adds S1 and Cin to give Sum and carry C2 = S1.Cin; then `Cout = C1 + C2`. Gate count: 2 XOR + 2 AND + 1 OR = 5 gates, and the longest path for the sum is 2 XOR gates. In NAND gates a half adder needs 5 and a full adder 9 gates."""),
               dict(h="Counting and sizing", md="""An n-bit adder made of full adders needs n of them (n - 1 full adders and one half adder if there is no carry-in). The sum of two n-bit numbers needs n + 1 bits. The total number of input rows of an n-bit adder with carry-in is `2^(2n+1)`. A full adder gives the count of 1s among its three inputs in binary: Cout Sum is the 2-bit number of ones.""")],
         examples=[Ex("Full adder gates", "How many 2-input gates build a full adder from two half adders and an OR gate?", ["Each half adder has one XOR and one AND: 4 gates.", "Plus one OR gate: 5."], "**5**", verify=lambda: 2 * 2 + 1),
                   Ex("Carry rows", "For how many of the 8 input rows does a full adder produce Cout = 1?", ["Cout is the majority function.", "Rows with two or three 1s: 3 + 1 = 4."], "**4**", verify=lambda: sum(1 for v in itertools.product([0, 1], repeat=3) if fa(*v)[1])),
                   Ex("Sum rows", "For how many of the 8 input rows is the Sum of a full adder 1?", ["Sum is the odd-parity function.", "Odd subsets of 3: 3 + 1 = 4."], "**4**", verify=lambda: sum(1 for v in itertools.product([0, 1], repeat=3) if fa(*v)[0])),
                   Ex("Counting ones", "A full adder has inputs 1, 1, 1. What are Cout and Sum written as the 2-bit number Cout Sum?", ["There are three 1s, which is 3 = 11 in binary."], "**11**", verify=lambda: "%d%d" % tuple(reversed(fa(1, 1, 1)))),
                   Ex("Adder width", "How many full adders (with carry-in) are needed to add two 16-bit numbers, and how many bits does the sum have?", ["One full adder per bit: 16.", "The sum needs 17 bits."], "**16 adders, 17 bits**", verify=lambda: "%d adders, %d bits" % (16, 16 + 1))],
         traps=[("Mixing Cout with Sum", "Sum is parity (XOR); carry is majority."),
                ("Counting 3 gates for a full adder", "Two half adders plus the OR is five 2-input gates."),
                ("Forgetting the extra sum bit", "n-bit addition may need n + 1 bits.")],
         quick=[("Half adder Sum is", ["A AND B", "A XOR B", "A OR B", "A NAND B"], 1, "Sum is the XOR."),
                ("Full adder Cout is the", ["parity", "majority", "AND of all", "OR of all"], 1, "1 when two or three inputs are 1."),
                ("A full adder needs how many half adders", ["1", "2", "3", "4"], 1, "Plus an OR."),
                ("Adding two n-bit numbers gives a result of up to", ["n bits", "n + 1 bits", "2n bits", "n - 1 bits"], 1, "A final carry is possible.")],
         summary=["Half adder: Sum = A xor B, Carry = AB.", "Full adder: Sum = A xor B xor Cin; Cout is the majority.", "Full adder = two half adders + OR (5 gates).", "Sum and Cout together count the 1s on the inputs.", "n-bit addition needs an (n + 1)-bit result."],
         widget="truth", hint="Toggle inputs and read sum and carry.", subs=["Half and full adders", "Concepts"], weight=4)

# =============================================================================================== 4.2
A.chapter("Ripple-Carry and Carry-Lookahead Adders", "4.2 Ripple-Carry and Carry-Lookahead Adders")

A.lesson("dl-cla", "Ripple-carry delay, generate and propagate, and carry-lookahead adders",
         key="In a ripple-carry adder each stage waits for the carry from the previous one, so the worst-case delay grows linearly with n. A carry-lookahead adder computes generate G = AB and propagate P = A xor B for every bit and forms carries as C(i+1) = G(i) + P(i)C(i) in parallel, giving a delay that does not grow with n for a fixed lookahead block.",
         analogy=("🚦", "Passing a message down a queue", "In a ripple adder each person tells the next only after hearing it. Lookahead is like a loudspeaker: every position works out from the start whether the message will reach it."),
         defs=[("Generate", "A stage generates a carry by itself when both inputs are 1, G = AB."),
               ("Propagate", "A stage passes an incoming carry on when exactly one input is 1, P = A xor B."),
               ("Carry lookahead", "Computing several carries directly from G, P and the first carry-in, instead of waiting for them to ripple.")],
         parts=[dict(h="Ripple-carry timing", md="""If the carry takes `t_c` to pass through one full adder, the final carry of an n-bit ripple adder arrives after `n x t_c`, and the last sum bit shortly after that. With 2 gate delays per carry, a 16-bit adder needs 32 gate delays for the carry. Cost: n full adders, which is the cheapest adder but also the slowest."""),
               dict(h="Lookahead equations", md="""With `G_i = A_i B_i` and `P_i = A_i xor B_i`, the carries are:

`C1 = G0 + P0 C0`, `C2 = G1 + P1 G0 + P1 P0 C0`, `C3 = G2 + P2 G1 + P2 P1 G0 + P2 P1 P0 C0`.

All carries come from one AND-OR level after G and P are formed, so a 4-bit lookahead adder needs: 1 gate delay for P and G, 2 gate delays for the carries and 1 more for the sum XOR, a total of 4 gate delays, whatever the width of the block. Larger adders chain 4-bit blocks (ripple between blocks) or add a second level of group generate and propagate."""),
               dict(h="Trade-offs", md="""| Adder | Delay | Gates |
|---|---|---|
| ripple-carry | O(n) | smallest |
| carry-lookahead (single level) | constant for small n | grows quickly with fan-in |
| block lookahead | O(n / block) | moderate |
| carry-select | about half of ripple | about twice |

Fan-in limits make single-level lookahead impractical beyond about 4 bits: the highest carry needs a gate with n + 1 inputs.""")],
         examples=[Ex("Ripple delay", "A 16-bit ripple-carry adder has a carry delay of 2 gate delays per stage. How many gate delays to the final carry?", ["16 stages x 2 = 32."], "**32**", verify=lambda: 16 * 2),
                   Ex("Simulate", "A ripple-carry adder adds 0110 and 0111 with carry-in 0. What is the 4-bit sum and the final carry?", ["6 + 7 = 13 = 1101, which fits in 4 bits.", "No carry out."], "**sum 1101, carry 0**", verify=lambda: "sum %s, carry %d" % (format(ripple(6, 7, 4)[0], "04b"), ripple(6, 7, 4)[1][-1])),
                   Ex("Generate and propagate", "For A = 1011 and B = 0110, what is the propagate vector P = A xor B as 4 bits?", ["1011 xor 0110 = 1101."], "**1101**", verify=lambda: format(0b1011 ^ 0b0110, "04b")),
                   Ex("Carry C1", "In a lookahead adder G0 = 0, P0 = 1 and C0 = 1. What is C1?", ["C1 = G0 + P0 C0 = 0 + 1.1 = 1."], "**1**", verify=lambda: 0 | (1 & 1)),
                   Ex("Lookahead delay", "A 4-bit lookahead adder needs 1 gate delay for P and G, 2 for the carries and 1 for the sum. How many gate delays in all?", ["1 + 2 + 1 = 4."], "**4**", verify=lambda: 1 + 2 + 1),
                   Ex("Highest fan-in", "In a single-level lookahead adder, the final carry C4 needs an AND gate with how many inputs for its last product term P3 P2 P1 P0 C0?", ["Five variables appear in the term."], "**5**", verify=lambda: 5)],
         traps=[("Saying lookahead delay is independent of n for any width", "That holds only for a block whose fan-in is realistic; wide adders need several levels."),
                ("Using A + B for propagate", "Both forms work in the carry equation, but the sum needs the XOR version."),
                ("Counting the carry-in as the first carry", "C0 is the input; C1 is the first computed carry.")],
         quick=[("Ripple-carry delay grows", ["with log n", "linearly with n", "with n squared", "not at all"], 1, "Each carry waits for the previous one."),
                ("Generate G_i equals", ["A xor B", "AB", "A + B", "A'B"], 1, "Both inputs 1 produce a carry."),
                ("C2 equals", ["G1 + P1 G0 + P1 P0 C0", "G1 + G0", "P1 P0", "G0 + P1"], 0, "Expand C2 = G1 + P1 C1."),
                ("Compared with ripple carry, a lookahead adder is", ["slower and smaller", "faster and larger", "same speed", "smaller and slower"], 1, "It spends gates to save delay.")],
         summary=["Ripple-carry delay is n times the per-stage carry delay.", "G = AB and P = A xor B.", "C(i+1) = G(i) + P(i) C(i), expanded for lookahead.", "A 4-bit lookahead adder has delay of about 4 gate delays.", "Wide lookahead needs large fan-in, so adders are built in blocks."],
         widget="none", hint="", subs=["Adders", "Carry lookahead"], weight=4)

# =============================================================================================== 4.3
A.chapter("Subtractors and Overflow", "4.3 Subtractors and Overflow")

A.lesson("dl-subtractor", "Subtractors, the adder-subtractor and overflow detection",
         key="A half subtractor gives Diff = A xor B and Borrow = A'B. One adder performs both A + B and A - B when each B bit goes through an XOR gate with a control M and M also feeds the carry-in. Signed overflow is V = C(n) xor C(n-1), the carry into and out of the sign bit.",
         defs=[("Borrow", "The bit that records that a subtraction digit needed to take one from the next more significant digit."),
               ("Adder-subtractor", "An adder whose second operand is conditionally inverted by an XOR with a control M and whose carry-in is M."),
               ("Overflow flag", "A flag set when the signed result does not fit in n bits.")],
         parts=[dict(h="Subtractor equations", md="""| Circuit | Difference | Borrow |
|---|---|---|
| half subtractor | A xor B | A'B |
| full subtractor | A xor B xor Bin | A'B + A'Bin + B Bin |

A full subtractor is built from two half subtractors and an OR gate (5 gates), the same size as a full adder. The borrow expression is the majority function with A complemented. The difference bit equals the full adder sum."""),
               dict(h="The adder-subtractor", md="""Connect each B_i to an XOR gate whose other input is M, and set the carry-in to M. When M = 0 the circuit computes A + B. When M = 1, each B bit is inverted and the carry-in is 1, so it computes A + (2's complement of B) = A - B. An n-bit adder-subtractor therefore needs n full adders and n XOR gates. The same trick makes a circuit that increments (B = 0, Cin = 1) or negates (A = 0, M = 1)."""),
               dict(h="Overflow and flags", md="""For signed numbers, overflow V = `C_n xor C_(n-1)`; equivalently, it occurs when A and B have the same sign and the sum has the opposite sign. The carry flag (unsigned overflow) is C_n alone; in subtraction it means no borrow. Zero Z is a NOR of all result bits, and negative N is the sign bit. BCD addition adds 6 to a digit sum above 9, which is done with a second 4-bit adder and a correction detector.""")],
         examples=[Ex("Borrow", "A half subtractor computes A - B with A = 0 and B = 1. Give the difference and borrow as the pair Diff Borrow.", ["Diff = 0 xor 1 = 1.", "Borrow = A'B = 1.1 = 1."], "**11**", verify=lambda: "%d%d" % (0 ^ 1, (1 - 0) & 1)),
                   Ex("Adder-subtractor", "In an n-bit adder-subtractor, how many XOR gates are needed?", ["One XOR for each bit of B."], "**n**", verify=lambda: "n"),
                   Ex("Subtract with adder", "Using an adder-subtractor with M = 1, 4-bit A = 0111 and B = 0101. What is the output?", ["B inverted is 1010; carry-in 1.", "0111 + 1010 + 1 = 1 0010, discard the carry: 0010 = 2."], "**0010**", verify=lambda: format((7 + ((~5) & 15) + 1) & 15, "04b")),
                   Ex("Overflow", "4-bit signed addition 0101 + 0100 = 1001. What are the carries into and out of the sign bit, and is there overflow?", ["Bit 2: 1 + 1 gives a carry into the sign bit = 1.", "Sign bit: 0 + 0 + 1 = 1 with no carry out.", "1 xor 0 = 1: overflow."], "**overflow**", verify=lambda: "overflow" if (ripple(5, 4, 4)[1][3] ^ ripple(5, 4, 4)[1][4]) else "no"),
                   Ex("BCD sum", "Add the BCD digits 8 and 7. What correction is added to the binary sum 1111?", ["The sum 15 is above 9.", "Add 6: 15 + 6 = 21 = 1 0101, which is 15 in BCD."], "**6**", verify=lambda: 6)],
         traps=[("Using the carry flag for signed overflow", "Signed overflow is C_n xor C_(n-1), not C_n."),
                ("Forgetting the carry-in M in the subtractor", "Inverting B alone gives the 1's complement; M also supplies the +1."),
                ("Confusing Borrow with Carry", "Borrow = A'B for the half subtractor; Carry = AB for the half adder.")],
         quick=[("Half subtractor borrow is", ["AB", "A'B", "AB'", "A xor B"], 1, "Borrow when A = 0 and B = 1."),
                ("To subtract, an adder-subtractor sets Cin to", ["0", "1", "B", "A"], 1, "M = 1 supplies the +1."),
                ("Signed overflow equals", ["C_n", "C_n xor C_(n-1)", "C_(n-1) only", "the sign bit"], 1, "Carry into and out of the MSB differ."),
                ("In BCD addition a digit sum above 9 is corrected by adding", ["3", "6", "9", "10"], 1, "6 skips the six unused codes.")],
         summary=["Half subtractor: Diff = A xor B, Borrow = A'B.", "Adder-subtractor: XOR each B bit with M and set Cin = M.", "Signed overflow V = C_n xor C_(n-1).", "Unsigned overflow is the carry out of the MSB.", "BCD addition corrects sums above 9 by adding 6."],
         widget="none", hint="", subs=["Subtractors", "Adders & arithmetic circuits"], weight=4)

# =============================================================================================== 4.4
A.chapter("Comparators, Parity and Multipliers", "4.4 Comparators, Parity and Multipliers")

A.lesson("dl-comparators", "Magnitude comparators, parity circuits and array multipliers",
         key="A 1-bit comparator uses A'B (less), AB' (greater) and XNOR (equal). An n-bit equality test XNORs each bit pair and ANDs the results. A parity generator is a tree of n - 1 XOR gates. An n x m array multiplier forms n.m partial-product bits with AND gates and adds them; the product has n + m bits.",
         defs=[("Magnitude comparator", "A circuit that compares two numbers and reports whether A < B, A = B or A > B."),
               ("Parity generator", "A circuit of XOR gates that outputs the parity bit of a data word."),
               ("Partial product", "One row of an AND-gate array: the multiplicand multiplied by a single bit of the multiplier.")],
         parts=[dict(h="Comparators", md="""For one bit: `A > B = AB'`, `A < B = A'B`, `A = B = (A xor B)'`. For n bits, scan from the most significant bit: A > B if at the first differing position A has the 1. Equality needs n XNOR gates and an n-input AND. A 4-bit comparator can be cascaded using inputs for the results of the lower bits. Counting: an n-bit equality comparator has `2^n` input pairs with A = B out of `2^(2n)`."""),
               dict(h="Parity circuits", md="""An n-bit even-parity generator is an XOR tree: it needs `n - 1` two-input XOR gates and the depth is `ceil(log2 n)`. A parity checker for n + 1 bits (data plus parity) needs `n` XOR gates and outputs 1 when an error is detected. Odd parity is the complement of even parity, obtained by an inverter or an XNOR at the end."""),
               dict(h="Multipliers", md="""Binary multiplication adds shifted copies of the multiplicand. In an **array multiplier** for an n-bit by m-bit product, `n x m` AND gates generate the partial products and about `n(m - 1)` full adders add them (for 4 x 4: 16 ANDs and 12 adders in a simple count). The delay is roughly proportional to `n + m`. The product of an n-bit and an m-bit number needs `n + m` bits. Shift-and-add multipliers do the same job sequentially with one adder over several clock cycles; Booth's algorithm reduces the number of additions for runs of 1s.""")],
         examples=[Ex("Equality gates", "How many 2-input gates build a 4-bit equality comparator using XNORs and ANDs?", ["4 XNOR gates, one per bit pair.", "A 4-input AND needs 3 two-input ANDs.", "Total 4 + 3 = 7."], "**7**", verify=lambda: 4 + (4 - 1)),
                   Ex("Parity gates", "How many 2-input XOR gates generate the parity of an 8-bit word?", ["A tree combines 8 inputs into 1 with 8 - 1 = 7 gates."], "**7**", verify=lambda: 8 - 1),
                   Ex("Product width", "How many bits does the product of a 6-bit and an 8-bit unsigned number need?", ["Largest product (2^6 - 1)(2^8 - 1) < 2^14.", "6 + 8 = 14."], "**14**", verify=lambda: (63 * 255).bit_length()),
                   Ex("Partial products", "A 4 x 4 array multiplier forms partial-product bits with AND gates. How many ANDs?", ["Each of the 4 multiplier bits meets the 4 multiplicand bits: 4 x 4 = 16."], "**16**", verify=lambda: 4 * 4),
                   Ex("Comparison", "Is 1011 greater than 1001? Find the first differing bit from the left and give the answer as yes or no.", ["Bit 3 is equal (1 and 1).", "Bit 2 is 0 and 0; bit 1 is 1 versus 0, so A is larger."], "**yes**", verify=lambda: "yes" if 0b1011 > 0b1001 else "no")],
         traps=[("Comparing from the least significant bit", "The most significant differing bit decides."),
                ("Counting n XOR gates for n-bit parity", "A tree of n inputs needs n - 1 two-input gates."),
                ("Giving an n x m product n bits", "The product needs n + m bits.")],
         quick=[("A < B for one bit is", ["AB'", "A'B", "A xor B", "AB"], 1, "A is 0 and B is 1."),
                ("An 8-bit parity generator needs how many 2-input XORs", ["4", "7", "8", "16"], 1, "n - 1."),
                ("The product of two 8-bit numbers needs", ["8 bits", "9 bits", "16 bits", "64 bits"], 2, "n + m bits."),
                ("The depth of an n-input XOR tree is", ["n", "log2 n (rounded up)", "n - 1", "1"], 1, "A balanced binary tree.")],
         summary=["1-bit comparator: AB' (greater), A'B (less), XNOR (equal).", "Compare from the most significant differing bit.", "Parity of n bits uses n - 1 XOR gates.", "An n x m multiplier forms n.m partial products.", "The product width is n + m bits."],
         widget="none", hint="", subs=["Comparators and multipliers"], weight=3)

# =============================================================================================== 4.5
A.chapter("Gate Delay and Combinational Timing", "4.5 Gate Delay and Combinational Timing")

A.lesson("dl-comb-timing", "Propagation delay, critical path and the speed of combinational logic",
         key="The propagation delay of a combinational circuit is the longest sum of gate delays along any path from an input to the output, the critical path. The shortest path gives the contamination delay. Output is guaranteed valid only after the propagation delay, so the delay limits how fast a circuit can be used.",
         defs=[("Propagation delay", "The time from an input change until the output is guaranteed to have settled."),
               ("Critical path", "The input-to-output path with the largest total delay, which sets the circuit's propagation delay."),
               ("Contamination delay", "The time from an input change until the output may first begin to change, taken along the shortest path.")],
         parts=[dict(h="Finding the critical path", md="""Label each gate with its delay and add along every path; the maximum is the propagation delay and the minimum is the contamination delay. Gates in parallel do not add. A two-level SOP has the delay of one AND level plus one OR level, plus an inverter if complemented inputs are needed. Delay of a tree of k-input gates grows as `log_k n`, so wide gates are shallower but each gate is slower."""),
               dict(h="Typical calculations", md="""| Circuit | Delay |
|---|---|
| n-input AND by a binary tree of 2-input gates | ceil(log2 n) x t |
| n-bit ripple adder carry | n x t_carry |
| n:1 multiplexer tree of 2:1 muxes | log2 n x t_mux |
| decoder with enable followed by AND-OR | decoder + 2 gates |

If a circuit with propagation delay `t_p` feeds a register, the clock period must be at least `t_clk-to-q + t_p + t_setup`. Reducing `t_p` raises the maximum clock frequency."""),
               dict(h="Fan-out and loading", md="""A gate driving several inputs slows down because of the extra load; fan-out is the number of gate inputs a gate drives. Questions often ignore loading, but state that delay includes it when they give delay per gate for a given fan-out. Always read the unit (ns, ps or gate delays) and whether inverters count as gates.""")],
         examples=[Ex("Critical path", "A circuit has two paths from input to output: AND (2 ns) then OR (3 ns), and NOT (1 ns), AND (2 ns), OR (3 ns). What is the propagation delay?", ["First path: 2 + 3 = 5 ns.", "Second path: 1 + 2 + 3 = 6 ns.", "The critical path is the second."], "**6 ns**", verify=lambda: max(2 + 3, 1 + 2 + 3)),
                   Ex("Contamination delay", "For the same circuit, what is the contamination delay?", ["The shortest path is 5 ns."], "**5 ns**", verify=lambda: min(2 + 3, 1 + 2 + 3)),
                   Ex("AND tree", "A 16-input AND is built as a balanced tree of 2-input ANDs with 1 ns each. What is the delay?", ["log2 16 = 4 levels."], "**4 ns**", verify=lambda: 4),
                   Ex("Clock limit", "Logic with propagation delay 8 ns lies between two flip-flops with clock-to-Q 2 ns and setup 1 ns. What is the minimum clock period?", ["2 + 8 + 1 = 11 ns."], "**11 ns**", verify=lambda: 2 + 8 + 1),
                   Ex("Maximum frequency", "For the 11 ns period, what is the maximum clock frequency in MHz (rounded to the nearest whole number)?", ["1/11 ns = 90.9 MHz."], "**91 MHz**", verify=lambda: round(1000 / 11))],
         traps=[("Adding the delays of parallel gates", "Only gates in series along one path add."),
                ("Using the shortest path for timing", "The clock period is set by the longest path."),
                ("Confusing contamination with propagation delay", "Contamination is the minimum, propagation the maximum.")],
         quick=[("Propagation delay is set by the", ["shortest path", "longest path", "average path", "number of gates"], 1, "The slowest signal decides."),
                ("A balanced tree of 2-input gates for 32 inputs has depth", ["5", "16", "31", "32"], 0, "log2 32."),
                ("Higher fan-out generally", ["speeds up a gate", "slows a gate", "has no effect", "removes hazards"], 1, "Larger load."),
                ("The minimum clock period needs", ["only the logic delay", "clock-to-Q + logic + setup", "setup only", "hold only"], 1, "The whole register-to-register path.")],
         summary=["Propagation delay is the longest path; contamination delay the shortest.", "Gates in series add; gates in parallel do not.", "A balanced tree of k-input gates is log_k n levels deep.", "Clock period >= clock-to-Q + logic delay + setup.", "Fan-out increases delay."],
         widget="none", hint="", subs=["Delay and critical path"], weight=3)
