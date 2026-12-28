"""Computer Organization & Architecture · Module 2: Instruction Set Architecture (chapters 6-10)."""
import math

from learn import Ex
from learn.author import Author

A = Author("COA")
A.section("2. Instruction Set Architecture")


def lg(x):
    return int(math.ceil(math.log2(x)))


# =============================================================================================== 2.1
A.chapter("Instruction Formats", "2.1 Instruction Formats")

A.lesson("coa-formats", "Instruction formats: opcode, operand fields and address-count classes",
         key="An instruction has an opcode field and zero to three operand fields. The number of opcode bits is ceil(log2 of the number of instructions); a register operand needs ceil(log2 of the number of registers) bits; a memory operand needs the address width. Instruction length is the sum of the fields, rounded up to a byte or word as the machine requires.",
         defs=[("Opcode", "The field of an instruction that says which operation to perform."),
               ("Address-count class", "Instructions are called 0-, 1-, 2- or 3-address according to how many operands they name explicitly."),
               ("Instruction length", "The number of bits (or bytes) an instruction occupies; fixed-length formats simplify decoding while variable-length formats save space.")],
         parts=[dict(h="Sizing the fields", md="""| Field | Bits needed |
|---|---|
| opcode for n instructions | ceil(log2 n) |
| register specifier for r registers | ceil(log2 r) |
| memory address for M locations | log2 M |
| immediate | as many bits as the range requires |
| mode field for m addressing modes | ceil(log2 m) |

Example: 60 instructions need 6 opcode bits; 32 registers need 5; a 3-register instruction therefore needs 6 + 15 = 21 bits and a 32-bit format has 11 bits left for other fields."""),
               dict(h="Address-count classes", md="""A **3-address** instruction names two sources and a destination (`ADD R1, R2, R3`). A **2-address** instruction overwrites one source (`ADD R1, R2` means R1 = R1 + R2). A **1-address** instruction uses an accumulator, the implicit second source and the destination. A **0-address** instruction uses a stack. The expression `X = (A + B) x (C + D)` needs 3, 4, 6 and 8 instructions or more depending on the class; for a stack machine you count push, pop and arithmetic operations."""),
               dict(h="Fixed and variable length", md="""Fixed-length formats (RISC: 32 bits) simplify fetch and pipelining but waste space. Variable-length formats (x86: 1 to 15 bytes) are compact but harder to decode. A processor with a 32-bit instruction, an opcode of 8 bits and two operand fields has 24 bits for them. If each field must be at least as wide as needed, the leftover bits may be used as an immediate or as an extension of the opcode (see 2.3).""")],
         examples=[Ex("Opcode bits", "A processor has 100 instructions. How many opcode bits does it need?", ["ceil(log2 100) = 7, since 2^7 = 128."], "**7**", verify=lambda: lg(100)),
                   Ex("Instruction length", "An instruction has a 7-bit opcode and three register fields for 32 registers. How many bits long is it?", ["Each register field takes 5 bits: 15.", "7 + 15 = 22."], "**22**", verify=lambda: 7 + 3 * lg(32)),
                   Ex("Free bits", "In a 32-bit format with a 6-bit opcode, a 4-bit mode and two 5-bit register fields, how many bits remain for an immediate?", ["6 + 4 + 5 + 5 = 20 used.", "32 - 20 = 12."], "**12**", verify=lambda: 32 - (6 + 4 + 5 + 5)),
                   Ex("Memory operand", "A one-address instruction in a machine with 64K words uses an 8-bit opcode. How long is the instruction?", ["Address field log2 64K = 16 bits.", "8 + 16 = 24."], "**24**", verify=lambda: 8 + 16),
                   Ex("Program size", "A program has 500 instructions of 4 bytes each and 300 of 2 bytes each. What is the code size in bytes?", ["500 x 4 = 2000 and 300 x 2 = 600.", "Total 2600."], "**2600**", verify=lambda: 500 * 4 + 300 * 2)],
         traps=[("Using log2 n without rounding up", "A field is a whole number of bits, so round up."),
                ("Counting the destination of a 2-address instruction twice", "The destination overwrites one source and has no separate field."),
                ("Forgetting the mode bits", "Each operand may need its own mode field.")],
         quick=[("Opcode bits for 40 instructions", ["4", "5", "6", "40"], 2, "2^6 = 64 >= 40."),
                ("A register field for 64 registers needs", ["5 bits", "6 bits", "7 bits", "64 bits"], 1, "log2 64."),
                ("A zero-address instruction uses", ["a stack", "an accumulator", "two registers", "a memory pair"], 0, "Operands are implicit at the stack top."),
                ("Fixed-length instructions mainly help", ["code density", "decoding and pipelining", "variable immediates", "larger address space"], 1, "Simple fetch and decode.")],
         summary=["Opcode bits = ceil(log2 instructions).", "Register field = ceil(log2 registers).", "Instruction length is the sum of its fields.", "3-, 2-, 1- and 0-address classes differ in explicit operands.", "Fixed length eases pipelining; variable length saves space."],
         widget="none", hint="", subs=["Instruction encoding"], weight=4)

# =============================================================================================== 2.2
A.chapter("Addressing Modes", "2.2 Addressing Modes")


def eff(mode, field, regs, mem):
    return {"imm": None, "direct": field, "indirect": mem[field], "reg": None, "regind": mem[regs["R"]], "disp": regs["R"] + field,
            "rel": regs["PC"] + field, "base": regs["B"] + field, "index": regs["X"] + field}[mode]


A.lesson("coa-addressing-modes", "Addressing modes: how the effective address is formed",
         key="An addressing mode says how the operand is found from the instruction's address field. The effective address (EA) is the memory address finally used. Immediate has no EA, direct EA = A, indirect EA = M[A], register indirect EA = R, displacement EA = A + R (index, base, relative differ only in which register), and auto-increment uses R then increments it.",
         defs=[("Effective address (EA)", "The memory address of the operand after all address calculation of the mode has been done."),
               ("Displacement addressing", "EA = A + (register); with the PC it is relative, with a base register it is base-register, with an index register it is indexed."),
               ("Indirect addressing", "The address field points to a memory word that holds the address of the operand.")],
         parts=[dict(h="Modes and effective addresses", md="""| Mode | Operand or EA | Memory references for the operand |
|---|---|---|
| immediate | operand is in the instruction | 0 |
| register | operand is in register R | 0 |
| direct (absolute) | EA = A | 1 |
| indirect | EA = M[A] | 2 |
| register indirect | EA = (R) | 1 |
| displacement | EA = A + (R) | 1 |
| relative | EA = PC + A | 1 |
| base register | EA = (B) + A | 1 |
| indexed | EA = A + (X) | 1 |
| auto-increment | EA = (R), then R = R + size | 1 |
| auto-decrement | R = R - size, then EA = (R) | 1 |"""),
               dict(h="Uses and limits", md="""Immediate suits constants but the value is limited by the field width. Direct is simple but the range is limited by the field width. Indirect gives a larger address space (the pointer word can be as wide as a memory word) at the cost of an extra access. **Relative** addressing makes code position independent and is used by branches: target = PC + offset (the PC already points to the next instruction). **Base-register** addressing supports relocation. **Indexed** addressing walks arrays: A is the array base and X the element offset. Auto-increment steps through arrays and implements stacks."""),
               dict(h="How to solve questions", md="""Write the EA formula first, then read memory contents exactly as the question gives them. Watch two traps: whether the PC has already been incremented, and whether a memory value or a register value is meant. With a branch at address a of length L and offset d, the target is `a + L + d` when PC points to the next instruction. The range of a signed k-bit offset is `-2^(k-1)` to `2^(k-1) - 1` locations.""")],
         examples=[Ex("Indexed", "An instruction uses indexed addressing with A = 500 and index register X = 24. What is the effective address?", ["EA = A + (X) = 500 + 24."], "**524**", verify=lambda: 500 + 24),
                   Ex("Indirect", "Memory location 300 holds 450 and location 450 holds 99. A load uses indirect addressing with A = 300. What value is loaded?", ["EA = M[300] = 450.", "The operand is M[450] = 99."], "**99**", verify=lambda: {300: 450, 450: 99}[{300: 450}[300]]),
                   Ex("Relative branch", "A branch instruction at address 2000 is 4 bytes long and has relative offset +36 from the next instruction. What is the target address?", ["PC after fetch = 2004.", "Target = 2004 + 36 = 2040."], "**2040**", verify=lambda: 2000 + 4 + 36),
                   Ex("Memory references", "How many memory references does an instruction make if it fetches one word and uses indirect addressing for a source operand (the result goes to a register)?", ["Fetch 1, pointer 1, operand 1."], "**3**", verify=lambda: 1 + 1 + 1),
                   Ex("Offset range", "A relative branch has an 8-bit signed offset in words. How many words forward can it jump at most?", ["Maximum positive offset is 2^7 - 1 = 127."], "**127**", verify=lambda: 2 ** 7 - 1),
                   Ex("Auto-increment", "R holds 1000 and each access is a 4-byte word. After the load `LD (R)+`, what does R hold and from which address was the operand read? Give R then the address.", ["Operand read from 1000.", "R becomes 1004."], "**R = 1004, address 1000**", verify=lambda: "R = %d, address %d" % (1000 + 4, 1000))],
         traps=[("Using the instruction's own address for relative mode", "The PC already points to the next instruction when the offset is added."),
                ("Counting immediate as a memory access", "The operand is part of the instruction."),
                ("Mixing indirect and register indirect", "Indirect reads memory for the pointer; register indirect reads a register.")],
         quick=[("For indexed addressing EA =", ["A", "(X)", "A + (X)", "M[A]"], 2, "Constant plus index register."),
                ("Which mode gives position-independent branches", ["direct", "relative", "immediate", "indirect"], 1, "Target is PC plus offset."),
                ("Indirect addressing needs", ["one memory access for the operand", "two memory accesses for the operand", "no memory access", "a pipeline stall"], 1, "Pointer then operand."),
                ("Auto-increment changes", ["the opcode", "the register after use", "the PC only", "memory contents"], 1, "R is incremented after addressing.")],
         summary=["EA is the address finally used to reach the operand.", "Direct EA = A; indirect EA = M[A]; register indirect EA = (R).", "Displacement modes: EA = A + (register).", "Relative: EA = PC + A, with PC after fetch.", "Immediate and register modes need no memory access."],
         widget="addr", hint="Set A, R and memory and read the EA.", subs=["Addressing modes"], weight=5)

# =============================================================================================== 2.3
A.chapter("Expanding Opcodes", "2.3 Expanding Opcodes")


def spare_after(total, used):
    return total - used


A.lesson("coa-expanding-opcode", "Expanding opcode encoding for instructions of different address counts",
         key="With a fixed instruction length, unused codes of a short opcode field can be given to instructions with fewer operands by extending the opcode into the freed operand bits. Count it level by level: instructions of the first level use some of the 2^k codes; every unused code expands into 2^f codes at the next level, where f is the number of bits freed.",
         defs=[("Expanding opcode", "A scheme where the opcode field grows into operand bits for instructions that need fewer operands, so more operations fit in a fixed-length word."),
               ("Escape code", "An unused value of the opcode field that signals that the next field is part of the opcode."),
               ("Level", "A group of instructions with the same number of operands and the same opcode length.")],
         parts=[dict(h="The counting method", md="""Suppose a 16-bit instruction has a 4-bit opcode and three 4-bit operands. Level 1 has `2^4 = 16` codes. If 15 are used by 3-address instructions, one code (1111) remains as an escape. For 2-address instructions the opcode grows by 4 bits into one operand: `1 x 2^4 = 16` codes. If 14 are used, 2 remain, giving `2 x 2^4 = 32` codes for 1-address instructions, and so on. At each level `remaining x 2^(freed bits)`."""),
               dict(h="Maximum and minimum questions", md="""| Question | Method |
|---|---|
| maximum 1-address instructions | give the minimum codes to higher levels and expand all the rest |
| minimum possible at a level | each level must keep at least one escape code if lower levels exist |
| total instructions | add the used codes at all levels |
| unused codes | multiply spare codes by the expansion factor of the levels below |

A level that uses all its codes leaves no escape and so blocks all lower levels."""),
               dict(h="Design checks", md="""The decoder tests the top bits first. A 3-address instruction is recognised from its 4-bit opcode; 1111 followed by a 4-bit field recognises a 2-address one. The scheme keeps the word length fixed at the cost of a more complex decoder and variable operand counts. Huffman-like ideas apply: the most frequent instructions get the shortest opcodes.""")],
         examples=[Ex("Escape codes", "A 16-bit instruction has a 4-bit opcode and three 4-bit operand fields. If 13 three-address instructions are used, how many one-address instructions can exist at most, using 2-address instructions as the next level with 4 more opcode bits then 4 more?", ["3 codes remain; for two-address: 3 x 16 = 48 codes.", "If the two-address level uses 0 of them, one-address instructions get 48 x 16 = 768 codes."], "**768**", verify=lambda: (16 - 13) * 16 * 16),
                   Ex("Two-address count", "In the same machine, 13 three-address and 40 two-address instructions are used. How many two-address codes are left to expand into one-address instructions?", ["3 x 16 = 48 two-address codes.", "48 - 40 = 8 remain."], "**8**", verify=lambda: (16 - 13) * 16 - 40),
                   Ex("One-address count", "Continuing, how many one-address instructions can be defined using all 8 leftover codes?", ["Each leftover code expands by 4 bits: 8 x 16 = 128."], "**128**", verify=lambda: ((16 - 13) * 16 - 40) * 16),
                   Ex("Maximum with escapes", "A 12-bit instruction has a 4-bit opcode and two 4-bit operand fields. If 15 two-address instructions are defined, how many one-address instructions fit (opcode extended by 4 bits)?", ["One code remains: 1 x 16 = 16."], "**16**", verify=lambda: (16 - 15) * 16),
                   Ex("Total instructions", "With 15 two-address and 16 one-address instructions in that machine, how many instructions are defined in total?", ["15 + 16 = 31."], "**31**", verify=lambda: 15 + 16)],
         traps=[("Using all codes of a level for instructions", "At least one code must remain as an escape for lower levels."),
                ("Multiplying by the wrong expansion factor", "Multiply by 2^(freed bits), not by the number of bits."),
                ("Counting codes of the lower level twice", "Codes expanded to the next level no longer exist at the top level.")],
         quick=[("If a level uses all its codes then", ["more codes appear", "no lower level can exist", "the opcode shrinks", "operands double"], 1, "No escape remains."),
                ("An escape code is", ["an error code", "an unused code that extends the opcode", "a branch opcode", "a no-op"], 1, "It signals more opcode bits."),
                ("Codes at the next level = remaining codes x", ["number of freed bits", "2^(freed bits)", "freed bits squared", "1"], 1, "Each remaining code expands."),
                ("Expanding opcodes allow", ["variable word length", "more instructions in a fixed word", "no decoder", "fewer registers"], 1, "That is the purpose.")],
         summary=["Unused codes at a level become escapes.", "Next-level codes = spare codes x 2^(freed bits).", "Keep at least one spare code to allow a lower level.", "Total instructions add all levels' used codes.", "Fixed length stays; the decoder gets more complex."],
         widget="none", hint="", subs=["Expanding opcodes"], weight=4)

# =============================================================================================== 2.4
A.chapter("RISC and CISC Design", "2.4 RISC and CISC Design")

A.lesson("coa-risc-cisc", "RISC and CISC: design principles, trade-offs and instruction-set metrics",
         key="RISC uses a small set of simple, fixed-length instructions, load/store memory access, many registers and pipelining, giving a low CPI but more instructions. CISC uses many complex, variable-length instructions with memory operands and microcode, giving fewer instructions but higher and varying CPI. Performance is judged by T = IC x CPI x cycle time.",
         defs=[("RISC", "Reduced instruction set computer: simple fixed-length instructions, register-to-register operation and load/store access to memory."),
               ("CISC", "Complex instruction set computer: rich variable-length instructions that may operate directly on memory operands."),
               ("Load/store architecture", "An architecture in which only load and store instructions access memory; all other instructions work on registers.")],
         parts=[dict(h="Comparison", md="""| Feature | RISC | CISC |
|---|---|---|
| instruction count of a program | larger | smaller |
| instruction length | fixed (e.g. 32 bits) | variable (1 to 15 bytes) |
| addressing modes | few and simple | many |
| memory operands | only in load/store | allowed in most instructions |
| registers | many (32 or more) | few |
| control unit | hardwired | often microprogrammed |
| CPI | close to 1 | higher and varying |
| pipelining | easy | harder |
| code size | larger | smaller |

Examples: MIPS, ARM, RISC-V (RISC); x86, VAX (CISC)."""),
               dict(h="Why RISC works", md="""Studies found that compilers use only a few simple instructions most of the time, so complex ones are rarely used. A fixed format makes decode cheap, lets the register read start before the opcode is fully known, and makes hazards easy to detect. The large register file reduces memory traffic; **register windows** (SPARC) cut the cost of procedure calls by overlapping windows of registers. The price is a longer program and more instruction fetch bandwidth."""),
               dict(h="Counting trade-offs", md="""Comparing two designs: T = IC x CPI / f. If design R has IC 1.3 times larger, CPI 1.4 and the same clock, while design C has CPI 3.0, the ratio of times is `(1.3 x 1.4) / 3.0 = 0.61`, so R is faster. When the instruction mix is given per class, compute the CPI of each machine and compare the products IC x CPI at equal clock rates.""")],
         examples=[Ex("Time ratio", "Machine R runs a program with 1.5 times as many instructions as machine C, with CPI 1.2 versus CPI 2.7. At equal clock rates, how many times faster is R than C? (two decimals)", ["T_R/T_C = (1.5 x 1.2)/(1 x 2.7) = 0.667.", "R is 1/0.667 = 1.5 times faster."], "**1.5**", verify=lambda: round(2.7 / (1.5 * 1.2), 2)),
                   Ex("Code size", "A RISC program has 2 x 10^6 instructions of 4 bytes; the CISC version has 1.2 x 10^6 instructions averaging 3.5 bytes. What is the RISC code size in MB and the CISC code size in MB? (decimal MB)", ["RISC 8 x 10^6 bytes = 8 MB.", "CISC 4.2 x 10^6 bytes = 4.2 MB."], "**8 MB and 4.2 MB**", verify=lambda: "%g MB and %g MB" % (2e6 * 4 / 1e6, 1.2e6 * 3.5 / 1e6)),
                   Ex("Loads and stores", "A load/store machine computes C = A + B with memory operands in 4 instructions (load A, load B, add, store C). How many memory accesses (including instruction fetches) does it make?", ["4 instruction fetches.", "3 data accesses: 2 loads and 1 store.", "Total 7."], "**7**", verify=lambda: 4 + 3),
                   Ex("CISC version", "A CISC machine does the same with ADD C, A, B (one instruction, three memory operands, one word). How many memory accesses in total?", ["1 fetch + 2 reads + 1 write = 4."], "**4**", verify=lambda: 1 + 2 + 1),
                   Ex("Average CPI", "A RISC machine has 50% ALU (CPI 1), 30% load/store (CPI 2) and 20% branches (CPI 2). What is the average CPI?", ["0.5 + 0.6 + 0.4 = 1.5."], "**1.5**", verify=lambda: round(0.5 * 1 + 0.3 * 2 + 0.2 * 2, 2))],
         traps=[("Assuming RISC always has the shorter program", "RISC programs are usually longer, but the CPI is lower."),
                ("Saying CISC cannot be pipelined", "Modern CISC chips translate to simpler micro-operations and pipeline them."),
                ("Comparing CPI alone", "Both IC and CPI (and clock) must be considered.")],
         quick=[("A load/store architecture lets memory be accessed by", ["any ALU instruction", "only load and store", "only branches", "only I/O"], 1, "That defines it."),
                ("RISC machines typically have", ["variable length instructions", "fixed length instructions", "no registers", "microcoded control only"], 1, "Easier decode and pipelining."),
                ("Compared with CISC, a RISC program usually has", ["fewer instructions", "more instructions", "the same number", "no loads"], 1, "Simple operations need more instructions."),
                ("Register windows reduce the cost of", ["interrupts", "procedure calls", "cache misses", "branch prediction"], 1, "Parameters pass through overlapped registers.")],
         summary=["RISC: simple, fixed-length, load/store, many registers, low CPI.", "CISC: complex, variable-length, memory operands, high CPI.", "RISC programs have more instructions and larger code.", "T = IC x CPI / f decides which is faster.", "Register windows speed up procedure calls."],
         widget="none", hint="", subs=["RISC vs CISC", "Concepts"], weight=3)

# =============================================================================================== 2.5
A.chapter("Stack Organisation and Procedure Calls", "2.5 Stack Organisation and Procedure Calls")

A.lesson("coa-stack-calls", "Stack organisation, procedure calls and activation frames in the CPU",
         key="A hardware stack is addressed by a stack pointer; PUSH writes then moves SP, POP reads then moves SP the other way. A procedure call pushes the return address, a return pops it, and an activation record on the stack holds parameters, saved registers and locals. Expressions on a stack machine are evaluated in reverse Polish form.",
         defs=[("Stack pointer (SP)", "A register that holds the address of the top of the stack."),
               ("Activation record", "The block of stack memory for one procedure call, holding the return address, parameters, saved registers and local variables."),
               ("Reverse Polish notation", "A postfix form where each operator follows its operands, which a stack machine evaluates directly.")],
         parts=[dict(h="Stack operations", md="""For a stack growing downwards with SP pointing to the top item: `PUSH x`: SP <- SP - w; M[SP] <- x. `POP x`: x <- M[SP]; SP <- SP + w (w is the word size). For a stack growing upwards the signs change. A call `CALL f` pushes the return address (the address of the next instruction) and jumps to f; `RET` pops it into the PC. Interrupts push the PC and the status register in the same way."""),
               dict(h="Evaluating expressions", md="""A zero-address machine evaluates postfix expressions: operands are pushed, an operator pops two values and pushes the result. For `(A + B) x C` the code is `PUSH A, PUSH B, ADD, PUSH C, MUL, POP X`: 6 instructions. The maximum stack depth during evaluation of a postfix expression is found by scanning: +1 for an operand and -1 for a binary operator; the largest running total is the depth needed."""),
               dict(h="Procedure calls and recursion", md="""Each call creates a new activation record, so recursion needs one record per active call. The depth of the stack after n nested calls of a function with a frame of f words (return address included) is `n x f` words. Saving registers (caller-save or callee-save conventions) increases the frame. Stack overflow occurs when the depth exceeds the stack segment. Stacks are also used for parameter passing in many ABIs, whereas RISC machines pass the first few arguments in registers.""")],
         examples=[Ex("Push and pop", "A downward-growing stack has SP = 5000 and word size 4 bytes. After 3 PUSH operations and 1 POP, what is SP?", ["Each push subtracts 4: 5000 - 12 = 4988.", "Pop adds 4: 4992."], "**4992**", verify=lambda: 5000 - 3 * 4 + 4),
                   Ex("Stack depth", "Evaluate the postfix expression A B + C D + x using a stack. What is the maximum depth reached?", ["Push A (1), push B (2), add (1), push C (2), push D (3), add (2), multiply (1).", "Maximum depth 3."], "**3**", verify=lambda: max(1, 2, 1, 2, 3, 2, 1)),
                   Ex("Stack machine code", "How many instructions does a zero-address machine need for X = (A + B) x (C + D), counting PUSH, POP and arithmetic operations?", ["PUSH A, PUSH B, ADD, PUSH C, PUSH D, ADD, MUL, POP X.", "8 instructions."], "**8**", verify=lambda: len("PUSH A,PUSH B,ADD,PUSH C,PUSH D,ADD,MUL,POP X".split(","))),
                   Ex("Recursion", "A recursive function uses a 6-word activation record. How many words of stack are needed for 40 nested calls?", ["40 x 6 = 240."], "**240**", verify=lambda: 40 * 6),
                   Ex("Return address", "A CALL instruction at address 800 is 4 bytes long. What return address is pushed?", ["The next instruction: 800 + 4 = 804."], "**804**", verify=lambda: 800 + 4)],
         traps=[("Pushing the address of the CALL itself", "The return address is the next instruction."),
                ("Adjusting SP in the wrong direction", "Check whether the stack grows downward or upward."),
                ("Counting only operators when sizing the stack", "Depth depends on the pushes before the pops.")],
         quick=[("RET restores the PC from", ["a register only", "the stack", "the cache", "the TLB"], 1, "The return address was pushed."),
                ("On a downward-growing stack PUSH", ["increases SP", "decreases SP", "leaves SP", "clears SP"], 1, "The new item goes below."),
                ("The postfix form of (A + B) x C is", ["A B + C x", "A + B C x", "x A B + C", "A B C + x"], 0, "Operators follow operands."),
                ("Recursion depth n needs", ["one frame in total", "n frames", "2 frames", "log n frames"], 1, "One per active call.")],
         summary=["PUSH decrements SP then writes (downward stack); POP reads then increments.", "CALL pushes the address of the next instruction.", "Activation record: return address, parameters, saved registers, locals.", "Postfix expressions are evaluated with one stack.", "Stack depth is one frame per active call."],
         widget="none", hint="", subs=["Stack and calls"], weight=3)
