"""Compiler Design · Module 6: Code Generation and Optimization (chapters 26-30)."""
from content.cd_util import (back_edges, chromatic, dominators, leaders, live_in, natural_loop, reaching, su_label,
                             value_numbering)
from learn import Ex
from learn.author import Author

A = Author("CD")
A.section("6. Code Generation and Optimization")

CODE = ["i = 0", "L1: t = i * 4", "if t > 40 goto L2", "i = i + 1", "goto L1", "L2: x = 0"]
CFG = {"B1": ["B2"], "B2": ["B3", "B4"], "B3": ["B5"], "B4": ["B5"], "B5": ["B2", "B6"], "B6": []}

# =============================================================================================== 6.1
A.chapter("Basic Blocks and Flow Graphs", "6.1 Basic Blocks and Flow Graphs")

A.lesson("cd-basic-blocks", "Basic blocks, leaders and control flow graphs",
         key="A basic block is a maximal sequence of instructions with one entry at the top and one exit at the bottom. Find the blocks by marking leaders: the first instruction, every jump target and every instruction right after a jump. A control flow graph has a node per block and an edge from B1 to B2 when control can go from the end of B1 to the start of B2.",
         defs=[("Basic block", "A maximal run of consecutive instructions in which control enters only at the first instruction and leaves only at the last."),
               ("Leader", "The first instruction of a basic block: the program entry, a jump target, or an instruction following a jump."),
               ("Control flow graph", "A directed graph whose nodes are basic blocks and whose edges are possible transfers of control.")],
         parts=[dict(h="Finding blocks", md="""Rule 1: the first instruction is a leader. Rule 2: the target of any jump is a leader. Rule 3: the instruction immediately after a jump is a leader. A block runs from one leader up to, but not including, the next. In `i = 0; L1: t = i * 4; if t > 40 goto L2; i = i + 1; goto L1; L2: x = 0` the leaders are instructions 1, 2, 4 and 6, giving four blocks."""),
               dict(h="Edges", md="""Add an edge from B1 to B2 if B2 follows B1 in the program and B1 does not end in an unconditional jump, or if B1 ends in a jump (conditional or not) to the first instruction of B2. A conditional jump gives two successors: the target and the fall-through. A graph with an extra **entry** node adds one edge to the first block. Edges drive every data-flow analysis and every loop analysis."""),
               dict(h="Dominators", md="""Node d **dominates** n if every path from the entry to n passes through d. Every node dominates itself and the entry dominates all nodes. The dominators are found by iterating Dom(n) = {n} ∪ intersection of Dom(p) over the predecessors p, starting with all nodes everywhere except the entry. The **immediate dominator** of n is the closest strict dominator; these form the dominator tree. Dominators are the basis for recognising loops.""")],
         examples=[Ex("Leaders", "How many basic blocks does this code have: i = 0; L1: t = i * 4; if t > 40 goto L2; i = i + 1; goto L1; L2: x = 0?", ["Leaders: instruction 1, L1 (2), the one after the if (4), and L2 (6)."], "**4**", verify=lambda: len(leaders(CODE))),
                   Ex("Dominators of B5", "In the flow graph B1 → B2; B2 → B3, B4; B3 → B5; B4 → B5; B5 → B2, B6, how many nodes dominate B5 (including B5)?", ["B1, B2 and B5 itself; B3 and B4 are alternatives."], "**3**", verify=lambda: len(dominators(CFG, "B1")["B5"])),
                   Ex("Edges", "How many edges does that flow graph have?", ["1 + 2 + 1 + 1 + 2."], "**7**", verify=lambda: sum(len(v) for v in CFG.values())),
                   Ex("Successors", "A block ends with a conditional jump. How many successors does it have?", ["The target and the fall-through."], "**2**", verify=lambda: 2)],
         traps=[("Forgetting the instruction after a jump", "It is a leader even if nothing jumps to it."),
                ("Giving an unconditional jump a fall-through edge", "Control never falls through."),
                ("Thinking a node dominates only its predecessors", "Domination is about all paths.")],
         quick=[("A leader is", ["the last instruction of a block", "the first instruction of a block", "a jump", "a label only"], 1, "Start."),
                ("A basic block has", ["many entries", "one entry and one exit", "no exit", "two entries"], 1, "Single entry and exit."),
                ("The entry node dominates", ["nothing", "only itself", "every node", "its successors only"], 2, "All paths start there."),
                ("The target of a jump is", ["always a leader", "never a leader", "sometimes", "an error"], 0, "Rule 2.")],
         summary=["Leaders: first, targets, after jumps.", "A block runs between leaders.", "Edges follow jumps and fall-through.", "Dominators use all paths from the entry.", "Flow graphs drive the analyses."],
         widget="none", hint="", subs=["Basic blocks", "Flow graph facts"], weight=5)

# =============================================================================================== 6.2
A.chapter("Local Optimization and DAGs", "6.2 Local Optimization and DAGs")

A.lesson("cd-local-opt", "Local optimisation inside a basic block",
         key="Local optimisations work inside one basic block: common-subexpression elimination, copy propagation, dead-code elimination, constant folding and algebraic simplification. A DAG built by value numbering finds common subexpressions: operators with the same operands share one node. Optimisations must preserve the meaning of the program.",
         defs=[("Common subexpression", "An expression computed more than once with the same operands and with no change to those operands in between."),
               ("Constant folding", "Evaluating an expression whose operands are constants at compile time."),
               ("Dead code", "Code whose result is never used or that can never be executed.")],
         parts=[dict(h="The list", md="""| Optimisation | Before | After |
|---|---|---|
| constant folding | x = 3 * 4 | x = 12 |
| algebraic simplification | y = x * 1 | y = x |
| strength reduction | z = x * 2 | z = x + x |
| copy propagation | a = b; c = a + 1 | c = b + 1 |
| common subexpression | t1 = b + c; t2 = b + c | t1 = b + c; t2 = t1 |
| dead-code elimination | t = a + b (unused) | removed |

Each is safe only when the operands are unchanged between the two places."""),
               dict(h="DAG construction", md="""Process each statement x = y op z in order. Find or create nodes for y and z (a leaf for an operand not yet defined in the block). Find an existing node with operator op and the same children, or create one, and attach x to it. For the block t1 = b - c, t2 = a * t1, t3 = a + t2, t4 = b - c, t5 = t4 * d, t6 = t3 + t5, the statement t4 = b - c reuses the node of t1, so the DAG has 9 nodes instead of 11."""),
               dict(h="Peephole optimisation", md="""A peephole optimiser slides a small window over the code and rewrites patterns: it deletes a store followed by a load of the same value, removes jumps to the next instruction, replaces x + 0 by x, and swaps expensive operations for cheaper ones. It works on the target code and often leads to more opportunities after one change, so it repeats until no pattern matches. Local optimisations are cheap and safe because the block has a single path.""")],
         examples=[Ex("DAG size", "Block: t1 = b - c; t2 = a * t1; t3 = a + t2; t4 = b - c; t5 = t4 * d; t6 = t3 + t5. How many DAG nodes?", ["Leaves a, b, c, d and operators -, *, +, *, +."], "**9**", verify=lambda: value_numbering([("t1", "-", "b", "c"), ("t2", "*", "a", "t1"), ("t3", "+", "a", "t2"), ("t4", "-", "b", "c"), ("t5", "*", "t4", "d"), ("t6", "+", "t3", "t5")])),
                   Ex("Commutative sharing", "Block: t1 = a + b; t2 = b + a; t3 = t1 * t2. With + commutative, how many DAG nodes are there?", ["a + b and b + a are the same node: leaves a, b; one +; one *."], "**4**", verify=lambda: value_numbering([("t1", "+", "a", "b"), ("t2", "+", "b", "a"), ("t3", "*", "t1", "t2")])),
                   Ex("Folding", "After constant folding, what is x in x = 3 * 4 + 2?", ["3 * 4 = 12; 12 + 2."], "**14**", verify=lambda: 3 * 4 + 2),
                   Ex("Live variables", "For the block a = b + c; d = a * 2 with d live out and nothing else, which variables are live on entry (count)?", ["b and c are used; a is defined inside."], "**2**", verify=lambda: len(live_in([("a", ["b", "c"]), ("d", ["a"])], {"d"})))],
         traps=[("Sharing a subexpression after an operand changed", "Value numbering respects redefinitions."),
                ("Treating subtraction as commutative", "Only + and * may swap operands."),
                ("Removing code whose result is used later", "Liveness must be checked first.")],
         quick=[("Replacing x * 2 by x + x is", ["constant folding", "strength reduction", "copy propagation", "dead code"], 1, "Cheaper operation."),
                ("A DAG helps find", ["syntax errors", "common subexpressions", "labels", "tokens"], 1, "Shared nodes."),
                ("Computing 3 * 4 at compile time is", ["folding", "inlining", "hoisting", "spilling"], 0, "Constant folding."),
                ("Dead code is code whose result is", ["unused", "constant", "shared", "negative"], 0, "Never used.")],
         summary=["Local optimisation stays inside a block.", "DAGs find common subexpressions.", "Folding, simplification, strength reduction.", "Copy propagation and dead-code removal.", "Peephole optimisation rewrites small patterns."],
         widget="none", hint="", subs=["Common subexpressions (DAG)", "Local optimization"], weight=5)

# =============================================================================================== 6.3
A.chapter("Data Flow Analysis", "6.3 Data Flow Analysis")

A.lesson("cd-dataflow", "Reaching definitions, live variables and available expressions",
         key="Data-flow analysis computes facts at program points by solving equations over the control flow graph. Reaching definitions and available expressions are forward problems; live variables is a backward problem. Each uses gen and kill sets per block, a meet operator (union or intersection) and an iteration until nothing changes.",
         defs=[("Reaching definition", "A definition d of variable x reaches a point p if there is a path from d to p along which x is not redefined."),
               ("Live variable", "A variable x is live at a point p if its value may be used along some path starting at p before x is redefined."),
               ("Available expression", "An expression x op y is available at p if on every path to p it is computed and neither x nor y is redefined afterwards.")],
         parts=[dict(h="Equations", md="""| Analysis | Direction | Meet | Equation |
|---|---|---|---|
| reaching definitions | forward | union | OUT = gen ∪ (IN − kill) |
| available expressions | forward | intersection | OUT = gen ∪ (IN − kill) |
| live variables | backward | union | IN = use ∪ (OUT − def) |
| very busy expressions | backward | intersection | IN = use ∪ (OUT − kill) |

Union means 'may' (some path); intersection means 'must' (every path). Initialisation: IN of the entry is empty; other OUT sets start empty for union problems and full for intersection problems, so that the iteration converges to the greatest fixed point."""),
               dict(h="Iteration", md="""Visit the blocks repeatedly, recomputing IN from the predecessors (or OUT from the successors for backward problems) and OUT from IN, until no set changes. Visiting forward problems in reverse post-order and backward problems in post-order makes it converge in few rounds; the number of rounds is bounded by the loop nesting depth plus a small constant. For reaching definitions on the graph B1 defines d1 (x) and d2 (y), B2 defines d3 (x) and B3 uses both, the definitions d2 and d3 reach B3 and d1 is killed on the path through B2."""),
               dict(h="Uses", md="""Reaching definitions support constant and copy propagation and detect uses of undefined variables. Live variables drive dead-code elimination and register allocation: a variable that is not live need not occupy a register. Available expressions support global common-subexpression elimination. Very busy expressions support code hoisting. Because a variable can be live in a loop even when it is not used in the loop body, always consider the back edge.""")],
         examples=[Ex("Live on entry", "Block: a = b + c; d = a + e; with live-out {d, f}. How many variables are live on entry?", ["Backward: d is redefined, so it is not live on entry.", "The live set is b, c, e and f."], "**4**", verify=lambda: len(live_in([("a", ["b", "c"]), ("d", ["a", "e"])], {"d", "f"}))),
                   Ex("Reaching definitions", "Blocks: B1 defines x (d1) and y (d2); B2 defines x (d3); B3 follows both B1 and B2 (edges B1 → B3, B2 → B3, B1 → B2). How many definitions reach the start of B3?", ["d1 from B1 directly, d2 and d3: d1 stays since B1 → B3 does not kill."], "**3**", verify=lambda: len(reaching({"B1": [("x", "d1"), ("y", "d2")], "B2": [("x", "d3")], "B3": []}, {"B1": ["B2", "B3"], "B2": ["B3"]})[0]["B3"])),
                   Ex("Meet type", "Is the meet operator of available expressions union or intersection?", ["It is a 'must' problem."], "**intersection**", verify=lambda: "intersection"),
                   Ex("Direction", "Is live-variable analysis forward or backward?", ["It looks at later uses."], "**backward**", verify=lambda: "backward")],
         traps=[("Using union for available expressions", "It needs every path, so intersection."),
                ("Running live variables forward", "Uses come later in the program."),
                ("Starting intersection problems with empty sets", "Start with the full set to converge correctly.")],
         quick=[("Reaching definitions use", ["union", "intersection", "difference", "product"], 0, "May analysis."),
                ("Live-variable analysis is", ["forward", "backward", "bidirectional", "static"], 1, "Backward."),
                ("Dead-code elimination uses", ["live variables", "dominators", "tokens", "types"], 0, "Unused results."),
                ("IN for live variables is", ["gen ∪ (OUT − kill)", "use ∪ (OUT − def)", "OUT ∩ use", "def"], 1, "Standard equation.")],
         summary=["Forward: reaching definitions, available expressions.", "Backward: live variables, very busy expressions.", "Union is a 'may' meet; intersection is a 'must' meet.", "Iterate until no set changes.", "Results drive propagation, elimination and allocation."],
         widget="none", hint="", subs=["Liveness", "Data flow problems", "Concepts"], weight=6)

# =============================================================================================== 6.4
A.chapter("Loop Optimization", "6.4 Loop Optimization")

A.lesson("cd-loops", "Natural loops and loop optimisations",
         key="A back edge is an edge a → b where b dominates a. The natural loop of the back edge is b together with all nodes that can reach a without passing through b. Loops are where programs spend their time, so compilers apply code motion, strength reduction and induction-variable elimination to them.",
         defs=[("Back edge", "An edge of the flow graph whose head dominates its tail."),
               ("Natural loop", "The set of nodes consisting of the loop header b and all nodes that can reach the tail of a back edge a → b without going through b."),
               ("Induction variable", "A variable that is increased or decreased by a constant every time the loop runs, such as a loop counter.")],
         parts=[dict(h="Finding loops", md="""Compute dominators, then list every edge a → b with b in Dom(a). For the graph B1 → B2; B2 → B3, B4; B3 → B5; B4 → B5; B5 → B2, B6, the edge B5 → B2 is a back edge, because B2 dominates B5. The natural loop is {B2, B3, B4, B5}: starting from B5 and walking backwards without passing B2 reaches B3 and B4. A loop with a single entry (the header) is called **reducible**; flow graphs of structured programs are reducible. Nested loops share a header or are contained in one another."""),
               dict(h="Transformations", md="""**Loop-invariant code motion** moves a computation whose operands do not change in the loop into a pre-header placed before the loop. **Strength reduction** replaces an expensive operation in the loop, such as i * 4, by a cheaper one maintained incrementally: t = t + 4 each iteration. **Induction-variable elimination** removes a variable that can be computed from another. **Loop unrolling** copies the body several times to cut the cost of the test and jump. **Loop fusion** and **interchange** act on adjacent loops and on nested loops."""),
               dict(h="Savings", md="""Moving an invariant computation out of a loop that runs n times saves n - 1 evaluations (the computation still happens once). Strength-reducing a multiplication saves one multiplication per iteration at the cost of one addition. Unrolling a loop of n iterations by a factor k reduces the number of loop tests from n to n / k. These counts are often asked for directly. A code motion is legal only if the expression is invariant and the block that holds it dominates all exits where its value is used.""")],
         examples=[Ex("Back edges", "How many back edges does the flow graph B1 → B2; B2 → B3, B4; B3 → B5; B4 → B5; B5 → B2, B6 have?", ["Only B5 → B2, since B2 dominates B5."], "**1**", verify=lambda: len(back_edges(CFG, "B1"))),
                   Ex("Loop size", "How many nodes are in the natural loop of that back edge?", ["B2, B3, B4 and B5."], "**4**", verify=lambda: len(natural_loop(CFG, "B5", "B2"))),
                   Ex("Code motion", "An invariant expression is computed in a loop that runs 100 times. After code motion, how many evaluations are saved?", ["It is computed once instead of 100 times."], "**99**", verify=lambda: 100 - 1),
                   Ex("Unrolling", "A loop of 120 iterations is unrolled by a factor of 4. How many loop tests remain?", ["120 / 4."], "**30**", verify=lambda: 120 // 4)],
         traps=[("Moving an expression whose operands change in the loop", "It must be invariant."),
                ("Treating any cycle as a natural loop", "It needs a back edge to a dominating header."),
                ("Counting unrolling as removing computations", "It removes tests and jumps only.")],
         quick=[("A back edge a → b means", ["a dominates b", "b dominates a", "no dominance", "a is the entry"], 1, "Head dominates tail."),
                ("Strength reduction replaces", ["a loop by a call", "multiplication by addition", "variables by constants", "jumps by calls"], 1, "Cheaper op."),
                ("Loop-invariant code is moved to", ["the exit", "the pre-header", "the middle", "the data segment"], 1, "Before the loop."),
                ("The natural loop contains the header and", ["only the tail", "nodes reaching the tail without the header", "all nodes", "the entry"], 1, "By definition.")],
         summary=["Back edge: head dominates tail.", "Natural loop: header plus nodes reaching the tail.", "Code motion, strength reduction, induction-variable elimination.", "Unrolling reduces tests by the factor.", "Optimise the inner loops first."],
         widget="none", hint="", subs=["Loop optimization"], weight=5)

# =============================================================================================== 6.5
A.chapter("Code Generation and Register Allocation", "6.5 Code Generation and Register Allocation")

A.lesson("cd-codegen", "Code generation, Sethi-Ullman numbering and graph colouring",
         key="The code generator maps intermediate code to target instructions, choosing instructions, registers and order. The Sethi-Ullman algorithm gives the minimum number of registers to evaluate an expression tree without spilling: label leaves and combine children with max, adding one when both labels are equal. Register allocation by graph colouring gives each variable a register so that variables live at the same time get different ones.",
         defs=[("Register allocation", "The assignment of program variables and temporaries to a limited set of machine registers."),
               ("Interference graph", "A graph with a node per variable and an edge between two variables that are live at the same time."),
               ("Spilling", "Storing a variable in memory because there are not enough registers for it.")],
         parts=[dict(h="Sethi-Ullman labels", md="""For an expression tree, label each leaf 1 if it is a left child and 0 if it is a right child that can be used from memory. For an interior node with children labelled l1 and l2: if l1 = l2, the label is l1 + 1; otherwise it is the maximum. The label of the root is the number of registers needed. For (a + b) * (c + d), each sum has labels 1 and 0, so its label is 1. The product has equal children and needs 2 registers. Evaluate the child with the larger need first."""),
               dict(h="Graph colouring", md="""Build the interference graph from liveness: two variables conflict if one is live where the other is defined. Colour the graph with k colours, one per register. If the graph needs more than k colours, spill a variable (usually the one with fewest uses or the highest degree) and try again. Finding the minimum colours is NP-complete, so compilers use heuristics such as Chaitin's: remove nodes of degree less than k, stack them, and colour them in reverse order. A graph with a triangle needs at least 3 colours; a cycle of 5 nodes needs 3."""),
               dict(h="Instruction selection and ordering", md="""For each three-address instruction the generator picks a machine instruction or a short sequence, using the cheapest addressing mode that fits. Instruction ordering can reduce the number of registers: computing the larger subtree first reduces temporaries. A simple code generator keeps a register descriptor (what each register holds) and an address descriptor (where each variable's value is available) and emits loads and stores only when needed. At the end of a basic block, live variables are stored back to memory.""")],
         examples=[Ex("Sethi-Ullman", "How many registers does (a + b) * (c + d) need, using left leaf 1 and right leaf 0?", ["Each sum is labelled 1; equal children give 1 + 1."], "**2**", verify=lambda: su_label((("leaf", "leaf"), ("leaf", "leaf")))),
                   Ex("Left-leaning chain", "How many registers does ((a + b) + c) + d need under the same labelling?", ["The left leaf is 1 and every right leaf is 0, so the label stays 1."], "**1**", verify=lambda: su_label(((("leaf", "leaf"), "leaf"), "leaf"))),
                   Ex("Colouring", "Variables a, b, c, d interfere as a-b, b-c, c-a, c-d. What is the minimum number of registers needed?", ["The triangle a-b-c needs 3 colours; d can reuse one."], "**3**", verify=lambda: chromatic([("a", "b"), ("b", "c"), ("c", "a"), ("c", "d")], "abcd")),
                   Ex("Five-cycle", "An interference graph is a cycle of 5 nodes. What is the minimum number of colours?", ["An odd cycle needs 3."], "**3**", verify=lambda: chromatic([(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)], range(5)))],
         traps=[("Labelling right leaves 1 in the simple model", "A right leaf can come from memory and costs 0."),
                ("Assuming 2 colours suffice for any graph without 4-cliques", "Triangles and odd cycles need 3."),
                ("Spilling a variable that is used in the inner loop", "Spill rarely used variables first.")],
         quick=[("Equal child labels l give the parent label", ["l", "l + 1", "2l", "0"], 1, "Add one."),
                ("Interfering variables must get", ["the same register", "different registers", "memory only", "no register"], 1, "They are live together."),
                ("Graph colouring for registers is", ["linear time exactly", "NP-complete in general", "impossible", "trivial"], 1, "Heuristics are used."),
                ("Spilling means", ["deleting a variable", "storing a variable in memory", "adding a register", "reordering code"], 1, "Out of registers.")],
         summary=["The code generator selects instructions and registers.", "Sethi-Ullman: label, then max or +1.", "Interference graph: edge when live together.", "Colouring with k colours = k registers.", "Spill when colouring fails."],
         widget="none", hint="", subs=["Register need (Sethi–Ullman)", "Register allocation"], weight=5)
