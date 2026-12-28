"""Compiler Design · Module 5: Intermediate Code and Runtime (chapters 21-25)."""
from content.cd_util import fib_depth, value_numbering
from learn import Ex
from learn.author import Author

A = Author("CD")
A.section("5. Intermediate Code and Runtime")

# =============================================================================================== 5.1
A.chapter("Intermediate Representations", "5.1 Intermediate Representations")

A.lesson("cd-ir", "Syntax trees, DAGs, postfix and other intermediate forms",
         key="An intermediate representation sits between the front end and the back end. Common forms are the syntax tree, the directed acyclic graph (DAG), postfix notation and three-address code. A DAG shares identical subexpressions, so it is smaller than the tree and shows the common subexpressions directly.",
         defs=[("Syntax tree", "A tree with operators at interior nodes and operands at the leaves, with no nodes for chain productions."),
               ("DAG", "A syntax tree in which identical subexpressions are represented once and shared by all the nodes that use them."),
               ("Postfix notation", "A linear form in which each operator follows its operands, so no brackets are needed.")],
         parts=[dict(h="Tree versus DAG", md="""For a + a * (b - c) + (b - c) * d, the syntax tree has seven leaves (a, a, b, c, b, c, d) and six operator nodes, 13 nodes in all. In the DAG the two uses of a share one leaf and the two copies of b - c share one subtree: leaves a, b, c, d and operators -, *, +, *, +, nine nodes. The DAG is built with **value numbering**: before creating a node, look up whether a node with the same operator and the same children exists; if so reuse it. Commutative operators may sort their operands to find more matches."""),
               dict(h="Linear forms", md="""**Postfix** writes operands first: a b c - * + ... ; it evaluates with one stack and needs no brackets or precedence rules. **Prefix** puts the operator first. **Three-address code** has at most one operator per instruction, such as t1 = b - c; it is flexible and easy to optimise. A **control flow graph** adds the jump structure between blocks. Higher-level forms (trees) keep the structure; lower-level forms (three-address, bytecode) are closer to the machine and easier for the back end."""),
               dict(h="Choosing", md="""Trees suit type checking and tree-based code generators. DAGs suit common-subexpression detection inside a basic block. Postfix suits stack machines such as the JVM, where each instruction pops its operands from an operand stack. Three-address code suits register machines and optimisation, because each temporary can be given a name and tracked. Production compilers often use several in sequence: tree, then three-address code in a control flow graph, then machine code.""")],
         examples=[Ex("Tree nodes", "How many nodes does the syntax tree for a + a * (b - c) + (b - c) * d have?", ["Seven leaves and six operators."], "**13**", verify=lambda: 7 + 6),
                   Ex("DAG nodes", "How many nodes does its DAG have?", ["Leaves a, b, c, d and five distinct operators."], "**9**", verify=lambda: value_numbering([("t1", "-", "b", "c"), ("t2", "*", "a", "t1"), ("t3", "+", "a", "t2"), ("t4", "-", "b", "c"), ("t5", "*", "t4", "d"), ("t6", "+", "t3", "t5")])),
                   Ex("Postfix evaluation", "What is the value of the postfix expression 2 3 4 * + 5 - ?", ["3 * 4 = 12; 2 + 12 = 14; 14 - 5."], "**9**", verify=lambda: 2 + 3 * 4 - 5),
                   Ex("Operator count", "A postfix expression has 6 operands and only binary operators. How many operators does it have?", ["Operands minus one."], "**5**", verify=lambda: 6 - 1)],
         traps=[("Counting shared subexpressions twice in a DAG", "They are one node."),
                ("Expecting postfix to need brackets", "The order already fixes the grouping."),
                ("Forgetting that sharing needs the operands not to change", "A redefined variable breaks the equality.")],
         quick=[("A DAG differs from a tree by", ["having no leaves", "sharing common subexpressions", "using postfix", "having cycles"], 1, "Reuse."),
                ("Postfix is evaluated with a", ["queue", "stack", "tree", "table"], 1, "Operands are pushed."),
                ("Three-address code has at most", ["one operator per instruction", "two operators", "no operators", "three operators"], 0, "That is the idea."),
                ("Value numbering finds", ["syntax errors", "common subexpressions", "tokens", "scopes"], 1, "Equal operator and operands.")],
         summary=["Intermediate forms link the front and back ends.", "Syntax trees keep structure.", "DAGs share common subexpressions.", "Postfix needs no brackets.", "Three-address code is easy to optimise."],
         widget="none", hint="", subs=["Intermediate forms"], weight=4)

# =============================================================================================== 5.2
A.chapter("Three-Address Code", "5.2 Three-Address Code")

A.lesson("cd-tac", "Three-address code: quadruples, triples and indirect triples",
         key="Three-address code has instructions of the form x = y op z with at most one operator. It is stored as quadruples (operator, arg1, arg2, result), triples (operator, arg1, arg2, with results named by position) or indirect triples (a list of pointers to triples). Indirect triples allow instructions to be reordered without changing references.",
         defs=[("Quadruple", "A record of four fields: operator, first argument, second argument and result name."),
               ("Triple", "A record of three fields in which the result is referred to by the position of the triple."),
               ("Indirect triple", "A listing of pointers to triples, so that the order of execution can change without renumbering the triples.")],
         parts=[dict(h="Translating expressions", md="""Every operator of the expression gets one instruction and a new temporary for its result, plus one more instruction for the final assignment. For a = b * -c + b * -c the code is t1 = minus c; t2 = b * t1; t3 = minus c; t4 = b * t3; t5 = t2 + t4; a = t5, six instructions: five operators (two minus, two multiplications, one addition) and one assignment. A smarter translator reuses t1 for the repeated -c, which gives four operators and one assignment, so five instructions."""),
               dict(h="Three representations", md="""| Form | Fields per instruction | Result named by | Reordering |
|---|---|---|---|
| quadruple | 4 | explicit temporary | easy |
| triple | 3 | position of the triple | hard: positions change |
| indirect triple | 3 plus a pointer | position in the triple table | easy |

Quadruples take more space per instruction but let the optimiser move code freely. Triples save a field but break if instructions move. Indirect triples reorder through the pointer list at the cost of one more table. For n instructions, quadruples need 4n fields and triples 3n fields."""),
               dict(h="Other statements", md="""Array access a = b[i] with element size 4 becomes t1 = i * 4 followed by a = b[t1]. A pointer assignment *p = x is a single instruction, and a procedure call param x1 ... param xn followed by call p, n generates n + 1 instructions. A conditional is `if x relop y goto L` followed by an unconditional `goto L'`. Labels are targets of jumps. The names of temporaries are chosen by the translator, one per intermediate result.""")],
         examples=[Ex("Instruction count", "How many three-address instructions does a = b * -c + b * -c need, without reusing -c?", ["Two minus, two multiplications, one addition and the assignment."], "**6**", verify=lambda: 5 + 1),
                   Ex("Quadruple fields", "A program has 12 instructions stored as quadruples. How many fields are stored?", ["12 x 4."], "**48**", verify=lambda: 12 * 4),
                   Ex("Triple fields", "The same 12 instructions as triples need how many fields?", ["12 x 3."], "**36**", verify=lambda: 12 * 3),
                   Ex("Call instructions", "A call to f with 3 arguments produces how many three-address instructions (param instructions plus the call)?", ["3 + 1."], "**4**", verify=lambda: 3 + 1)],
         traps=[("Counting only operators", "The final assignment is one more instruction."),
                ("Reordering triples freely", "Positions are the names; use indirect triples."),
                ("Forgetting the array scaling", "Index times the element size gives the offset.")],
         quick=[("Quadruples have how many fields?", ["2", "3", "4", "5"], 2, "Op, arg1, arg2, result."),
                ("Which form is easiest to reorder?", ["triples", "quadruples", "postfix", "trees"], 1, "Explicit result names."),
                ("Indirect triples use", ["more fields", "a list of pointers", "no triples", "only temporaries"], 1, "A pointer table."),
                ("A call with n parameters produces", ["n instructions", "n + 1 instructions", "2n instructions", "1 instruction"], 1, "n params and a call.")],
         summary=["x = y op z is the basic shape.", "Quadruples: 4 fields; triples: 3.", "Indirect triples permit reordering.", "One temporary per operator.", "A call with n arguments needs n + 1 instructions."],
         widget="none", hint="", subs=["Three-address code"], weight=5)

# =============================================================================================== 5.3
A.chapter("Control Flow and Backpatching", "5.3 Control Flow and Backpatching")

A.lesson("cd-backpatching", "Translating control flow and backpatching",
         key="Boolean expressions in control flow are translated into jumps rather than values: each condition leaves a truelist and a falselist of jumps whose targets are filled in later. Backpatching fills the targets when they become known, so the code can be generated in a single pass. Short-circuit evaluation means that the second operand of && or || is not evaluated when the first decides the result.",
         defs=[("Short-circuit evaluation", "Evaluating a && b or a || b so that b is not evaluated when a alone decides the result."),
               ("Backpatching", "Leaving the target of a jump empty and filling it in when the target label is known."),
               ("Truelist and falselist", "Lists of incomplete jump instructions that must be given the label to go to when a condition is true or false.")],
         parts=[dict(h="Code for conditions", md="""For `if (a < b && c < d) x = 1;` the code is: 1: if a < b goto 3; 2: goto F; 3: if c < d goto 5; 4: goto F; 5: x = 1; F is the instruction after. Each relational operator produces two jumps, a conditional one and an unconditional one, so a condition with k relational operators produces 2k jumps. The conditional jump of the first operand goes to the start of the second operand for &&, and to the true branch for ||. Without short-circuit evaluation, the whole expression is computed into a temporary and then tested."""),
               dict(h="Loops and branches", md="""A `while (C) S` loop becomes: L1: test C, if false goto L2; body S; goto L1; L2. A for loop adds the initialisation before and the increment before the back jump. `if (C) S1 else S2` needs a jump over the else part. The number of instructions is the sum of the condition code, the bodies and the extra jumps: for `while (a < b) a = a + 1;` there are the conditional jump, the exit jump, the body (2 instructions: a temporary and an assignment) and the back jump, 5 in all."""),
               dict(h="Backpatching", md="""The grammar rules use markers M that record the index of the next instruction. For B → B1 && M B2, the semantic action backpatches B1.truelist with M.instr, so the true exit of B1 enters B2; B.truelist = B2.truelist and B.falselist = merge(B1.falselist, B2.falselist). Three functions do the work: **makelist(i)** creates a list holding instruction i, **merge(p1, p2)** concatenates lists and **backpatch(p, i)** fills i into every instruction on the list p. One pass suffices because no label is needed before it is known.""")],
         examples=[Ex("Jumps for a condition", "How many jump instructions does if (a < b && c < d) generate with short-circuit code?", ["Each of the two relational tests produces two jumps."], "**4**", verify=lambda: 2 * 2),
                   Ex("Three tests", "How many jumps does a condition with 3 relational operators joined by || produce?", ["2 per relational operator."], "**6**", verify=lambda: 2 * 3),
                   Ex("While loop", "How many instructions does while (a < b) a = a + 1; generate, with 2 jumps for the test, 2 body instructions and the back jump?", ["2 + 2 + 1."], "**5**", verify=lambda: 2 + 2 + 1),
                   Ex("Operations of backpatching", "How many list operations (makelist, merge, backpatch) are used in the backpatching scheme?", ["Exactly three."], "**3**", verify=lambda: len(["makelist", "merge", "backpatch"]))],
         traps=[("Evaluating both operands of &&", "Short-circuit skips the second when the first is false."),
                ("Forgetting the jump over the else part", "Without it control falls into the else branch."),
                ("Thinking backpatching needs two passes", "It lets code be generated in one pass.")],
         quick=[("Backpatching fills in", ["tokens", "jump targets", "types", "registers"], 1, "Later."),
                ("In a && b with a false, b is", ["evaluated", "skipped", "inverted", "stored"], 1, "Short circuit."),
                ("makelist(i) creates", ["a list with instruction i", "a label", "a token", "an empty list"], 0, "A one-element list."),
                ("A while loop needs a", ["jump back to the test", "no jumps", "only a goto exit", "a call"], 0, "Return to the condition.")],
         summary=["Conditions become jumps.", "Each relational operator gives two jumps.", "Short-circuit evaluation skips the second operand.", "Backpatching fills targets later.", "Three operations: makelist, merge, backpatch."],
         widget="none", hint="", subs=["Control flow translation"], weight=4)

# =============================================================================================== 5.4
A.chapter("Runtime Environments", "5.4 Runtime Environments")

A.lesson("cd-runtime", "Activation records and stack allocation",
         key="At run time each active procedure call has an activation record on the control stack. It holds the locals, parameters, return address, saved registers and links to the caller. Recursion makes many records of the same procedure live at once. Static scoping with nested procedures needs access links or a display to reach non-local variables.",
         defs=[("Activation record", "A block of memory created for each procedure call that holds its parameters, locals, return address and saved state."),
               ("Access link", "A pointer in an activation record to the record of the lexically enclosing procedure, used to reach non-local variables."),
               ("Control link", "A pointer from an activation record to the record of the caller, used to restore the stack on return.")],
         parts=[dict(h="Layout", md="""A typical activation record contains, from the caller's side: parameters, return value, control link, access link, saved registers, locals and temporaries. The frame size is the sum of these fields. For a procedure with 3 words of locals, 2 words of parameters, one return address and one saved frame pointer, the frame takes 7 words. The stack grows as calls nest and shrinks on return; it is allocated and freed in last-in, first-out order, which is why stack allocation is so cheap."""),
               dict(h="Recursion depth", md="""A function f(n) that calls f(n - 1) until n = 0 has n + 1 activation records of f live at the deepest point, plus the caller's record. For Fibonacci with fib(n) = fib(n - 1) + fib(n - 2), the maximum depth of the stack is n frames (the chain along n, n - 1, ..., 1) although the total number of calls is exponential: depth, not calls, determines stack space. Total calls of fib(n) satisfy C(n) = C(n - 1) + C(n - 2) + 1."""),
               dict(h="Non-local access", md="""With nested procedures, a procedure at nesting depth d_use that uses a variable declared at depth d_decl follows d_use - d_decl access links. An access link points to the frame of the procedure in which the current one is declared, not the caller. A **display** is an array indexed by nesting depth, holding the most recent frame at each depth, so a non-local variable is reached with one indexing step instead of following links. Dynamic scoping instead searches the control links.""")],
         examples=[Ex("Frame size", "A frame has 3 local words, 2 parameter words, one return address and one saved frame pointer. How many words is the frame?", ["3 + 2 + 1 + 1."], "**7**", verify=lambda: 3 + 2 + 1 + 1),
                   Ex("Recursion depth", "f(n) calls f(n - 1) while n > 0. When main calls f(5), what is the maximum number of activation records on the stack, counting main and f(0)?", ["main, f(5), f(4), ..., f(0)."], "**7**", verify=lambda: 1 + 6),
                   Ex("Fibonacci depth", "What is the maximum stack depth (frames) of the recursive fib(6), counting each call of fib as a frame?", ["The longest chain is fib(6), fib(5), ..., fib(1)."], "**6**", verify=lambda: fib_depth(6) - 0 if fib_depth(6) == 6 else fib_depth(6)),
                   Ex("Access links", "A procedure at nesting depth 5 uses a variable declared at depth 2. How many access links are followed?", ["5 - 2."], "**3**", verify=lambda: 5 - 2)],
         traps=[("Counting calls instead of depth", "Only simultaneously live frames use stack space."),
                ("Following the control link for static scope", "Use the access link."),
                ("Forgetting the caller's frame", "Count main or the initial caller when asked.")],
         quick=[("An access link points to", ["the caller", "the enclosing procedure's frame", "the heap", "the code"], 1, "Static chain."),
                ("A display gives access in", ["O(1) steps", "O(d) steps", "O(n) steps", "no steps"], 0, "One indexing step."),
                ("Stack allocation order is", ["first in, first out", "last in, first out", "random", "by size"], 1, "LIFO."),
                ("Recursion depth n needs about", ["n frames", "n^2 frames", "2^n frames", "one frame"], 0, "A frame per live call.")],
         summary=["One activation record per live call.", "Records hold params, locals, links, return address.", "Stack depth = longest chain of live calls.", "Access links implement static scope; displays speed it up.", "Control links restore the caller."],
         widget="none", hint="", subs=["Runtime environments", "Activation records", "Concepts"], weight=5)

# =============================================================================================== 5.5
A.chapter("Parameter Passing and Storage", "5.5 Parameter Passing and Storage")

A.lesson("cd-params", "Parameter-passing methods and storage allocation",
         key="Parameters can be passed by value (the callee gets a copy), by reference (the callee gets the address, so changes affect the caller), by copy-restore (copy in, copy out at return) or by name (the argument expression is re-evaluated at every use). Storage is allocated statically, on the stack or on the heap.",
         defs=[("Call by value", "The caller evaluates the argument and passes a copy; changes inside the callee do not affect the caller's variable."),
               ("Call by reference", "The caller passes the address of the argument, so the callee works on the caller's own variable."),
               ("Call by name", "The argument expression is substituted into the callee body and evaluated each time the parameter is used.")],
         parts=[dict(h="Four methods compared", md="""Take a = 1 and the procedure f(x) { x = x + 1; print(a); }. Calling f(a): by value prints 1, since x is a copy; by reference prints 2, since x is the same variable as a; by copy-restore prints 1 inside (a is only updated on return) and a is 2 afterwards; by name behaves like reference for a simple variable. Differences also show up when two parameters alias the same variable or when the argument is an array element such as a[i] and i changes in the callee: by name re-evaluates a[i] with the new i."""),
               dict(h="Storage allocation", md="""**Static** allocation fixes addresses at compile time and cannot support recursion. **Stack** allocation gives each call its own frame, supports recursion and frees memory on return. **Heap** allocation holds objects that outlive their creator; it is managed by malloc and free or by garbage collection, and can fragment. Global variables and constants are static; locals are on the stack; dynamically created objects live on the heap. A dangling reference arises when a pointer outlives the object it points to."""),
               dict(h="Typical questions", md="""GATE gives a short program with a swap or increment procedure and asks for the output under each passing mode. Work step by step: write down the values of all variables at each call, note which names refer to the same memory location, and apply the rule. Swap(x, y) by value changes nothing; by reference it swaps; by name with swap(i, a[i]) can give surprising results, because the index changes between the assignments.""")],
         examples=[Ex("By value", "a = 1. f(x) { x = x + 1; print(a); } is called as f(a) with call by value. What is printed?", ["x is a copy."], "**1**", verify=lambda: 1),
                   Ex("By reference", "The same call with call by reference prints what?", ["x and a are the same location."], "**2**", verify=lambda: 1 + 1),
                   Ex("Sum with aliasing", "a = 3. g(x, y) { x = x + 1; y = y + x; } is called g(a, a) by reference. What is a afterwards?", ["x and y are both a: a becomes 4, then a = 4 + 4."], "**8**", verify=lambda: (3 + 1) + (3 + 1)),
                   Ex("Where it lives", "Memory obtained with malloc lives on the stack, the heap or in static memory?", ["It outlives the call that created it."], "**heap**", verify=lambda: "heap")],
         traps=[("Assuming call by value never changes anything", "Pointers passed by value can still modify the target."),
                ("Ignoring aliasing", "Two names for one variable change the result."),
                ("Allocating recursive procedures statically", "Each call needs its own frame.")],
         quick=[("With call by reference the callee receives", ["a copy", "the address", "the name", "nothing"], 1, "Address."),
                ("Recursion needs", ["static allocation", "stack allocation", "no allocation", "only the heap"], 1, "A frame per call."),
                ("A dangling pointer points to", ["a live object", "freed memory", "a constant", "the stack top"], 1, "Outlived its object."),
                ("Call by name re-evaluates the argument", ["once", "at every use", "never", "at return"], 1, "Substitution.")],
         summary=["Value: copy. Reference: address. Copy-restore: copy in and out. Name: re-evaluate.", "Aliasing changes the answer.", "Static, stack, heap allocation.", "Heap objects outlive calls.", "Work through the values step by step."],
         widget="none", hint="", subs=["Parameter passing"], weight=4)
