"""Digital Logic · Module 5: Selection Logic and Programmable Memories (chapters 21-25)."""
import math

from learn import Ex
from learn.author import Author

A = Author("DL")
A.section("5. Selection Logic and Programmable Devices")


def mux_tree(n, k):
    """number of k:1 muxes needed to build an n:1 mux (n a power of k)."""
    total, cur = 0, n
    while cur > 1:
        cur = -(-cur // k)
        total += cur
    return total


# =============================================================================================== 5.1
A.chapter("Multiplexers", "5.1 Multiplexers")

A.lesson("dl-mux", "Multiplexers: select lines, equations and building larger multiplexers",
         key="A 2^k : 1 multiplexer has 2^k data inputs, k select lines and one output; it passes the input numbered by the select value. Its equation is Y = sum of m_i I_i. Larger multiplexers are built from smaller ones as a tree, and a 2:1 multiplexer is itself universal with constants and an inverter.",
         defs=[("Multiplexer", "A combinational circuit that selects one of 2^k data inputs, using k select lines, and sends it to a single output."),
               ("Select lines", "The k control inputs that choose which data input is connected to the output."),
               ("Mux tree", "A multi-level arrangement of small multiplexers that behaves as one larger multiplexer.")],
         parts=[dict(h="Equations and sizes", md="""For a 4:1 multiplexer with selects S1 S0: `Y = S1'S0' I0 + S1'S0 I1 + S1S0' I2 + S1S0 I3`. A 2:1 multiplexer is `Y = S'I0 + S I1`. A 2^k:1 multiplexer needs k select lines and `2^k` AND gates plus one OR gate at gate level. Number of data inputs equals the number of minterms of the select variables.

| Multiplexer | Select lines | Data inputs |
|---|---|---|
| 2:1 | 1 | 2 |
| 4:1 | 2 | 4 |
| 8:1 | 3 | 8 |
| 16:1 | 4 | 16 |"""),
               dict(h="Building larger multiplexers", md="""An n:1 multiplexer built from 2:1 multiplexers needs `n - 1` of them in a tree with `log2 n` levels, the selects of one level tied together. From 4:1 multiplexers, a 16:1 needs 4 + 1 = 5, and a 64:1 needs 16 + 4 + 1 = 21. In general an n:1 mux from k:1 muxes needs `(n - 1)/(k - 1)` multiplexers when n is a power of k. A **mux with enable** adds an input that forces the output to 0 when it is inactive."""),
               dict(h="A multiplexer as a data selector", md="""Multiplexers route data buses, form parallel-to-serial converters (a counter drives the selects while the data lines hold the word), and implement logic functions, shown in 5.4. The propagation delay of a multiplexer tree is the number of levels times the delay of one multiplexer.""")],
         examples=[Ex("Select lines", "How many select lines does a 32:1 multiplexer have?", ["2^5 = 32.", "5 select lines."], "**5**", verify=lambda: int(math.log2(32))),
                   Ex("From 2:1 muxes", "How many 2:1 multiplexers build a 16:1 multiplexer?", ["n - 1 = 15."], "**15**", verify=lambda: mux_tree(16, 2)),
                   Ex("From 4:1 muxes", "How many 4:1 multiplexers build a 64:1 multiplexer?", ["Level one 16, level two 4, level three 1."], "**21**", verify=lambda: mux_tree(64, 4)),
                   Ex("Output value", "A 4:1 mux has inputs I0 to I3 = 1, 0, 0, 1 and selects S1 S0 = 10. What is the output?", ["Select 10 is input 2, which is 0."], "**0**", verify=lambda: [1, 0, 0, 1][0b10]),
                   Ex("Mux depth", "A 64:1 multiplexer built as a tree of 2:1 multiplexers with 0.5 ns per mux has what delay in ns?", ["log2 64 = 6 levels.", "6 x 0.5 = 3."], "**3 ns**", verify=lambda: 6 * 0.5)],
         traps=[("Using n select lines for n inputs", "A 2^k:1 multiplexer has k select lines, not 2^k."),
                ("Counting the tree of 2:1 muxes as log n", "The tree has n - 1 multiplexers; log n is its depth."),
                ("Mixing select order", "S1 is the high-order select bit unless told otherwise.")],
         quick=[("A 16:1 multiplexer has", ["2 select lines", "4 select lines", "8 select lines", "16 select lines"], 1, "log2 16 = 4."),
                ("A 8:1 mux from 2:1 muxes needs", ["3", "4", "7", "8"], 2, "n - 1."),
                ("The output of a 4:1 mux when S1 S0 = 01 is", ["I0", "I1", "I2", "I3"], 1, "01 = 1."),
                ("Multiplexers can be used to", ["only route data", "build logic functions", "only store data", "clock registers"], 1, "They realise any function of the selects.")],
         summary=["A 2^k:1 mux has k select lines.", "Y = sum over i of m_i I_i.", "An n:1 mux from 2:1 muxes needs n - 1 of them.", "From k:1 muxes: (n - 1)/(k - 1).", "Delay of a tree is levels times one mux delay."],
         widget="none", hint="", subs=["MUX / Decoder", "Multiplexers"], weight=4)

# =============================================================================================== 5.2
A.chapter("Decoders and Demultiplexers", "5.2 Decoders and Demultiplexers")

A.lesson("dl-decoder", "Decoders and demultiplexers: outputs, enables and cascading",
         key="An n-to-2^n decoder activates exactly one output line for each n-bit input; each output is a minterm. A demultiplexer sends one data input to one of 2^n outputs, and a decoder with enable acts as a demultiplexer. Larger decoders are cascaded from smaller ones using enable inputs.",
         defs=[("Decoder", "A circuit with n inputs and 2^n outputs in which output i is 1 only for input combination i."),
               ("Demultiplexer", "A circuit that routes a single data input to one of 2^n outputs chosen by n select lines."),
               ("Enable input", "A control input that must be active for the circuit to operate; when inactive all outputs are 0 (or 1 for active-low outputs).")],
         parts=[dict(h="Properties", md="""| Decoder | Inputs | Outputs | AND gates |
|---|---|---|---|
| 2-to-4 | 2 | 4 | 4 (2-input) |
| 3-to-8 | 3 | 8 | 8 (3-input) |
| 4-to-16 | 4 | 16 | 16 (4-input) |

Output `D_i` is the minterm m_i of the inputs, so a decoder generates **all minterms** and an OR gate then forms any function. A decoder with enable E: `D_i = E . m_i`. Using the data line as the enable turns a decoder into a demultiplexer, and a 1-to-2^n demultiplexer is the same circuit."""),
               dict(h="Cascading decoders", md="""To build a larger decoder from smaller ones with enables, use the high-order inputs to enable one of several smaller decoders. A 5-to-32 decoder from 3-to-8 decoders needs 4 decoders for the 32 outputs and one more decoder (using 2 of the 3 inputs) to drive their enables: 5 in total. A 4-to-16 decoder from 2-to-4 decoders needs 4 + 1 = 5. In general an n-to-2^n decoder from k-to-2^k decoders needs about `2^(n-k) + ...` decoders; count level by level."""),
               dict(h="Active-low and BCD decoders", md="""Many chips such as the 74138 3-to-8 decoder have active-low outputs and several enables; the selected output is 0 and all others 1. A **BCD-to-decimal decoder** has 4 inputs and 10 outputs (the six unused codes give no output). A **7-segment decoder** converts BCD to the 7 segment lines; its inputs 1010 to 1111 are don't-cares.""")],
         examples=[Ex("Output lines", "How many output lines does a 6-to-64 decoder have?", ["2^6 = 64."], "**64**", verify=lambda: 2 ** 6),
                   Ex("Cascade", "How many 3-to-8 decoders (with enable) form a 5-to-32 decoder?", ["Four give 32 outputs.", "One more decodes the top two inputs to enable them: 5."], "**5**", verify=lambda: 4 + 1),
                   Ex("4 to 16 from 2 to 4", "How many 2-to-4 decoders form a 4-to-16 decoder?", ["Four for the outputs and one to select: 5."], "**5**", verify=lambda: 4 + 1),
                   Ex("Active output", "A 3-to-8 decoder has inputs 101. Which output line number is active?", ["101 in binary is 5."], "**5**", verify=lambda: 0b101),
                   Ex("Function with a decoder", "A 3-to-8 decoder and one OR gate implement F = Sigma m(1, 2, 4, 7). How many inputs does the OR gate have?", ["One decoder output per minterm: 4 inputs."], "**4**", verify=lambda: len([1, 2, 4, 7]))],
         traps=[("Forgetting the enable decoder in a cascade", "The high-order inputs need a decoder of their own to enable the others."),
                ("Reading an active-low output as 1", "A selected active-low output is 0."),
                ("Calling a decoder a demultiplexer without enable", "Use the data line as the enable input for demultiplexing.")],
         quick=[("A 4-to-16 decoder has how many outputs", ["4", "8", "16", "32"], 2, "2^4."),
                ("A decoder output equals a", ["maxterm", "minterm", "sum of minterms", "constant"], 1, "Exactly one input pattern activates it."),
                ("A decoder with enable can act as a", ["multiplexer", "demultiplexer", "comparator", "counter"], 1, "The data line drives the enable."),
                ("A BCD-to-decimal decoder has", ["4 inputs and 10 outputs", "10 inputs and 4 outputs", "4 inputs and 16 outputs", "3 inputs and 8 outputs"], 0, "BCD digits 0 to 9.")],
         summary=["An n-to-2^n decoder gives all minterms.", "A decoder with enable is a demultiplexer.", "5-to-32 from 3-to-8 decoders needs 5 decoders.", "Active-low outputs are 0 for the selected line.", "A decoder plus an OR gate realises any function."],
         widget="none", hint="", subs=["Decoders", "Decoder construction"], weight=4)

# =============================================================================================== 5.3
A.chapter("Encoders and Priority Encoders", "5.3 Encoders and Priority Encoders")

A.lesson("dl-encoder", "Encoders, priority encoders and code converters",
         key="A 2^n-to-n encoder turns a single active input into its n-bit index. It assumes only one input is active. A priority encoder gives the index of the highest-priority active input and adds a valid output V that tells whether any input is active. Encoders are the reverse of decoders.",
         defs=[("Encoder", "A circuit with 2^n inputs and n outputs that outputs the binary index of the single active input."),
               ("Priority encoder", "An encoder that, when several inputs are active, encodes the highest-priority one."),
               ("Valid output", "An extra output V that is 1 when at least one input is active, distinguishing input 0 from no input.")],
         parts=[dict(h="Simple encoders", md="""For an 8-to-3 encoder with inputs D0 to D7: `A2 = D4 + D5 + D6 + D7`, `A1 = D2 + D3 + D6 + D7`, `A0 = D1 + D3 + D5 + D7`. Each output is an OR of the inputs whose index has that bit set, so each output uses 2^(n-1) inputs of the OR, here 4. D0 has no gate; an all-zero output cannot tell D0 from no input. If two inputs are on at once, the output is the OR of both indices, which is wrong."""),
               dict(h="Priority encoders", md="""Give D7 the highest priority. Then `A2 = D7 + D6 + D5 + D4`, `A1 = D7 + D6 + D5'D4'D3 + D5'D4'D2`, and so on, with lower inputs masked by the higher ones. `V = D0 + D1 + ... + D7`. For a 4-to-2 priority encoder with D3 highest: A1 = D3 + D2 and A0 = D3 + D2'D1, V = D3 + D2 + D1 + D0. Priority encoders are used in interrupt controllers."""),
               dict(h="Related converters", md="""A **code converter** such as BCD to excess-3 or binary to Gray is a combinational circuit designed from truth tables with don't-cares. A binary-to-Gray converter needs `n - 1` XOR gates. A **decimal-to-BCD encoder** takes 10 lines to 4 outputs. A 16-to-4 priority encoder shows the mapping used for interrupt numbers.""")],
         examples=[Ex("Encoder outputs", "How many output lines does a 64-to-n encoder have?", ["n = log2 64 = 6."], "**6**", verify=lambda: int(math.log2(64))),
                   Ex("OR gate size", "In an 8-to-3 encoder, how many inputs does the OR gate for A0 have?", ["A0 is 1 for odd input numbers 1, 3, 5, 7."], "**4**", verify=lambda: len([d for d in range(8) if d & 1])),
                   Ex("Priority", "A 4-to-2 priority encoder has D3 as the highest priority. If D2 and D1 are active, what is the output A1 A0 and V?", ["D2 wins: index 2 = 10.", "V = 1."], "**A1 A0 = 10, V = 1**", verify=lambda: "A1 A0 = %s, V = 1" % format(2, "02b")),
                   Ex("All inputs low", "For a priority encoder with all inputs 0, what is V?", ["No input is active."], "**0**", verify=lambda: 0),
                   Ex("Binary to Gray", "How many XOR gates convert a 6-bit binary number to Gray code?", ["The top bit is copied; each other bit is an XOR: 5."], "**5**", verify=lambda: 6 - 1)],
         traps=[("Using a simple encoder when several inputs may be active", "Output is the OR of the indices; use a priority encoder."),
                ("Ignoring the valid output", "All-zero output could mean input 0 or no input; V tells them apart."),
                ("Counting 2^n inputs of the OR gate", "Each output ORs only the inputs whose index has that bit set: 2^(n-1).")],
         quick=[("An 8-to-3 encoder has how many outputs", ["3", "8", "4", "2"], 0, "log2 8."),
                ("A priority encoder outputs the index of the", ["lowest active input", "highest-priority active input", "first inactive input", "all active inputs"], 1, "Priority decides."),
                ("The valid output V is", ["AND of all inputs", "OR of all inputs", "the first input", "always 1"], 1, "It signals at least one active input."),
                ("An encoder is the reverse of a", ["multiplexer", "decoder", "adder", "latch"], 1, "Decoder: index to line; encoder: line to index.")],
         summary=["An encoder outputs the index of the active input.", "Each encoder output ORs the inputs with that bit set.", "A priority encoder resolves several active inputs.", "V = 1 when any input is active.", "Binary to Gray needs n - 1 XORs."],
         widget="none", hint="", subs=["Encoders", "Code conversion"], weight=3)

# =============================================================================================== 5.4
A.chapter("Implementing Functions with MUX and Decoders", "5.4 Implementing Functions with MUX and Decoders")


def mux_inputs(minterms, n):
    """data inputs of a 2^(n-1):1 mux (n-variable function, last variable on data lines): 0, 1, x or x'."""
    out = []
    for i in range(2 ** (n - 1)):
        a, b = (2 * i) in minterms, (2 * i + 1) in minterms
        out.append({(0, 0): "0", (1, 1): "1", (0, 1): "x", (1, 0): "x'"}[(int(a), int(b))])
    return out


A.lesson("dl-mux-function", "Implementing Boolean functions with multiplexers and decoders",
         key="Any n-variable function can be built on a 2^n:1 multiplexer by tying inputs to the truth-table values, or on a 2^(n-1):1 multiplexer by using n - 1 variables as selects and feeding each data input with 0, 1, the last variable or its complement. A decoder with an OR gate realises the sum of its minterm outputs.",
         defs=[("Data input value", "For a multiplexer implementation, the constant 0, constant 1, the remaining variable x or its complement x', chosen from the pair of truth-table rows."),
               ("Shannon expansion", "F = x'F(x=0) + xF(x=1); a multiplexer with select x and data inputs F(x=0), F(x=1) implements it."),
               ("Decoder implementation", "Connect the decoder outputs of the required minterms to an OR gate, or use NAND if outputs are active low.")],
         parts=[dict(h="The reduction method", md="""Put the last variable x on the data lines. For each pair of rows `(2i, 2i + 1)`: both 0 gives data input 0; both 1 gives 1; (0, 1) gives x; (1, 0) gives x'. Take `F(A, B, C) = Sigma m(1, 2, 4, 7)` with A, B as selects. Rows 0, 1 are (0, 1) so C; rows 2, 3 are (1, 0) so C'; rows 4, 5 are (1, 0) so C'; rows 6, 7 are (0, 1) so C. The inputs C, C', C', C on a 4:1 multiplexer implement F, a 3-input XOR."""),
               dict(h="Other sizes", md="""| Function size | Smallest multiplexer if the last variable feeds data |
|---|---|
| 2 variables | 2:1 |
| 3 variables | 4:1 |
| 4 variables | 8:1 |
| n variables | 2^(n-1) : 1 |

A function of n variables can be implemented on a `2^(n-2) : 1` multiplexer plus a few gates by letting two variables appear on the data inputs."""),
               dict(h="Using decoders", md="""A decoder gives all minterms, so an n-variable function with k minterms needs an n-to-2^n decoder and a k-input OR gate. If a function has more than half its rows as 1s, implement the complement with the OR and use a NOR at the output, or use active-low decoder outputs with a NAND gate. Several functions of the same variables can share one decoder, each with its own OR gate, which is why decoder-based designs suit multiple-output circuits such as an adder.""")],
         examples=[Ex("Mux data inputs", "Implement F(A,B,C) = Sigma m(1, 2, 4, 7) with a 4:1 multiplexer with selects A and B. Give the inputs I0 to I3.", ["Rows (0,1) = (0,1) gives C.", "Rows (2,3) = (1,0) gives C'; rows (4,5) = (1,0) gives C'; rows (6,7) = (0,1) gives C."], "**C, C', C', C**", verify=lambda: ", ".join(x.replace("x", "C") for x in mux_inputs([1, 2, 4, 7], 3))),
                   Ex("Data inputs for a majority function", "Implement the 3-input majority function Sigma m(3, 5, 6, 7) with a 4:1 mux (selects A and B). Give I0 to I3.", ["Pair rows (0,1): both 0 gives 0; (2,3) is (0,1) gives C.", "(4,5) is (0,1) gives C; (6,7) both 1 gives 1."], "**0, C, C, 1**", verify=lambda: ", ".join(x.replace("x", "C") for x in mux_inputs([3, 5, 6, 7], 3))),
                   Ex("Size of mux", "What is the smallest multiplexer that can implement any 4-variable function with the last variable on the data lines?", ["2^(n-1) = 8 data inputs."], "**8:1**", verify=lambda: "%d:1" % 2 ** (4 - 1)),
                   Ex("Decoder and OR", "A function of 4 variables has 6 minterms. How many outputs of the 4-to-16 decoder feed the OR gate?", ["One decoder line for each minterm."], "**6**", verify=lambda: 6),
                   Ex("Sharing a decoder", "A full adder (Sum and Cout) is built on one 3-to-8 decoder and two OR gates. What are the OR gate sizes in order (Sum, Cout)?", ["Sum = Sigma m(1, 2, 4, 7): 4 inputs.", "Cout = Sigma m(3, 5, 6, 7): 4 inputs."], "**4 and 4**", verify=lambda: "%d and %d" % (len([1, 2, 4, 7]), len([3, 5, 6, 7])))],
         traps=[("Using the wrong order of pair rows", "The pair is (2i, 2i + 1), with the data variable the least significant bit."),
                ("Forgetting the complement case", "Rows (1, 0) give x', which needs an inverter."),
                ("Using a bigger decoder than needed", "A 3-variable function needs a 3-to-8 decoder; 4-to-16 is only for 4 variables.")],
         quick=[("A 3-variable function fits on a multiplexer of at least", ["2:1", "4:1", "8:1", "16:1"], 1, "2^(3-1) with the last variable on the data lines."),
                ("Data input for rows (1, 0) of a pair is", ["0", "1", "x", "x'"], 3, "True for x = 0, false for x = 1."),
                ("A decoder with an OR gate sums its", ["maxterms", "minterms", "select lines", "carries"], 1, "Outputs are minterms."),
                ("Several functions of the same variables can share", ["one decoder", "one OR gate", "one multiplexer", "no hardware"], 0, "Every output is a minterm.")],
         summary=["Pair rows (2i, 2i + 1): 0, 1, x or x'.", "n variables fit on a 2^(n-1):1 multiplexer.", "A decoder plus OR gates implements sums of minterms.", "Shannon expansion is a 2:1 multiplexer.", "One decoder can serve many output functions."],
         widget="none", hint="", subs=["Function implementation", "Mux data inputs"], weight=5)

# =============================================================================================== 5.5
A.chapter("ROM, PLA and PAL", "5.5 ROM, PLA and PAL")

A.lesson("dl-rom-pla", "ROM, PLA and PAL: sizes and function realisation",
         key="A ROM with k address lines and w data bits stores 2^k x w bits and realises w functions of k variables as a fixed AND array (a decoder) and a programmable OR array. A PLA has a programmable AND plane and a programmable OR plane, so it implements sum-of-products with shared terms. A PAL has a programmable AND plane and a fixed OR plane.",
         defs=[("ROM", "A read-only memory whose address decoder produces all 2^k minterms and whose stored words give the output functions."),
               ("PLA", "Programmable logic array: both the AND plane (product terms) and the OR plane (sums) are programmable."),
               ("PAL", "Programmable array logic: the AND plane is programmable and the OR plane is fixed.")],
         parts=[dict(h="Comparing the devices", md="""| Device | AND plane | OR plane | Notes |
|---|---|---|---|
| ROM | fixed (full decoder) | programmable | 2^k product terms, size 2^k x w |
| PLA | programmable | programmable | few shared product terms |
| PAL | programmable | fixed | cheaper and faster, less flexible |

A ROM implements any w functions of k variables but with all 2^k minterms; a PLA implements only the product terms that are needed, so it is much smaller for functions with few terms."""),
               dict(h="Sizes and word counts", md="""A ROM with `k` address lines and `w` outputs holds `2^k` words of `w` bits, so `2^k x w` bits. A 1K x 8 ROM has 10 address lines and 8 outputs. To implement a function of k variables you need `2^k` words. A **look-up table** of an n-input function is a ROM of `2^n` bits. A PLA is described by the number of inputs, product terms and outputs: its size is given as `inputs x product terms x outputs`, and the programmable crosspoints number `2 x inputs x terms + terms x outputs`."""),
               dict(h="Programming a PLA", md="""Minimise all the output functions together so that product terms are shared. Each distinct product term is one line of the AND plane; each output ORs the terms it needs. In the **programmed form** use a table: for each product term list the input pattern (1, 0 or -), and for each output mark a 1 if the term is included. Minimising each function alone may waste terms that sharing would save.""")],
         examples=[Ex("ROM size", "A ROM has 12 address lines and 8 data lines. How many bits does it store?", ["2^12 x 8 = 4096 x 8 = 32768."], "**32768**", verify=lambda: 2 ** 12 * 8),
                   Ex("ROM for a function", "How many words are needed in a ROM that implements a 5-variable function?", ["One word per input combination: 2^5."], "**32**", verify=lambda: 2 ** 5),
                   Ex("Address lines", "A 4K x 16 ROM needs how many address lines?", ["4K = 2^12 words."], "**12**", verify=lambda: int(math.log2(4096))),
                   Ex("PLA crosspoints", "A PLA has 4 inputs, 6 product terms and 3 outputs. How many programmable crosspoints does it have if each input and its complement is available?", ["AND plane: 2 x 4 x 6 = 48.", "OR plane: 6 x 3 = 18.", "Total 66."], "**66**", verify=lambda: 2 * 4 * 6 + 6 * 3),
                   Ex("Shared terms", "Two functions F1 = AB + C and F2 = AB + D are built on a PLA. How many product terms are needed with sharing?", ["Terms: AB, C, D.", "AB is shared: 3."], "**3**", verify=lambda: len({"AB", "C", "D"}))],
         traps=[("Using a ROM as if it stored only product terms", "A ROM includes all 2^k minterms; a PLA stores only the needed products."),
                ("Treating a PAL like a PLA", "In a PAL the OR plane is fixed."),
                ("Counting only the AND plane crosspoints", "The OR plane has its own programmable points.")],
         quick=[("A ROM with k address lines has how many words", ["k", "2k", "2^k", "k^2"], 2, "One per address."),
                ("In a PLA", ["only the OR plane is programmable", "only the AND plane is programmable", "both planes are programmable", "neither is programmable"], 2, "That is its definition."),
                ("A PAL has", ["a fixed AND plane", "a fixed OR plane", "no planes", "two fixed planes"], 1, "Only the AND plane is programmable."),
                ("A 1K x 8 ROM has address lines", ["8", "10", "13", "1024"], 1, "1K = 2^10.")],
         summary=["ROM: 2^k words of w bits; fixed AND plane, programmable OR plane.", "PLA: both planes programmable; terms can be shared.", "PAL: programmable AND plane, fixed OR plane.", "A look-up table of n inputs is a 2^n-bit ROM.", "Minimise functions together to share PLA terms."],
         widget="none", hint="", subs=["ROM and PLA"], weight=3)
