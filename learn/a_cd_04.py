"""Compiler Design · Module 4: Syntax-Directed Translation and Semantic Analysis (chapters 16-20)."""
import itertools

from learn import Ex
from learn.author import Author

A = Author("CD")
A.section("4. Syntax-Directed Translation and Semantic Analysis")


def postfix(expr):
    prec, out, st = {"+": 1, "-": 1, "*": 2, "/": 2}, [], []
    for t in expr.split():
        if t in prec:
            while st and st[-1] in prec and prec[st[-1]] >= prec[t]:
                out.append(st.pop())
            st.append(t)
        else:
            out.append(t)
    return " ".join(out + st[::-1])


def topo_orders(nodes, edges):
    n = 0
    for perm in itertools.permutations(nodes):
        pos = {x: i for i, x in enumerate(perm)}
        if all(pos[a] < pos[b] for a, b in edges):
            n += 1
    return n


# =============================================================================================== 4.1
A.chapter("Syntax-Directed Definitions", "4.1 Syntax-Directed Definitions")

A.lesson("cd-sdd", "Syntax-directed definitions and annotated parse trees",
         key="A syntax-directed definition attaches attributes to grammar symbols and semantic rules to productions. A synthesised attribute of a node is computed from its children; an inherited attribute from its parent and siblings. An annotated parse tree shows the attribute values at each node, and evaluating them gives the translation.",
         defs=[("Attribute", "A value attached to a grammar symbol, such as the value of an expression or the type of an identifier."),
               ("Synthesised attribute", "An attribute of a node computed from the attributes of its children, so information flows up the tree."),
               ("Inherited attribute", "An attribute of a node computed from its parent and left or right siblings, so information flows down or sideways.")],
         parts=[dict(h="An example", md="""Desk calculator: E → E1 + T gives E.val = E1.val + T.val; E → T gives E.val = T.val; T → T1 * F gives T.val = T1.val x F.val; T → F gives T.val = F.val; F → ( E ) gives F.val = E.val; F → digit gives F.val = digit.lexval. All attributes are synthesised. For `3 + 4 * 2` the tree has root E.val = 11, the left E has 3 and the T under the right branch has 8. Each production's rule uses only attributes of the children, so a bottom-up pass evaluates the tree."""),
               dict(h="Inherited attributes", md="""Declarations need information to flow down: D → T L, with rules L.in = T.type; T → int gives T.type = int; L → L1 , id gives L1.in = L.in and addtype(id.entry, L.in). Here L.in is inherited because its value comes from the sibling T. Another example: converting a binary string such as 1101 with L → L B | B, B → 0 | 1: the synthesised rule L.val = 2 x L1.val + B.val yields 13 for 1101, and L.count = L1.count + 1 counts the bits (4)."""),
               dict(h="Evaluating and counting", md="""To evaluate a definition: build the parse tree, then compute attributes in an order that respects the dependencies. A parse tree with n nodes and a attributes per node has up to n x a attribute instances, and the annotated tree stores each one. Semantic rules must be free of side effects, or the evaluation order matters. A definition is **well defined** if its dependency graph has no cycle for any parse tree.""")],
         examples=[Ex("Expression value", "What is the value attribute at the root for 3 + 4 * 2 under the standard grammar?", ["4 * 2 = 8, then 3 + 8."], "**11**", verify=lambda: 3 + 4 * 2),
                   Ex("Binary value", "L → L B | B with L.val = 2 x L1.val + B.val. What is L.val for the string 1101?", ["Process bits left to right: 1, 3, 6, 13."], "**13**", verify=lambda: int("1101", 2)),
                   Ex("Bit count", "With L.count = L1.count + 1 and L.count = 1 for L → B, what is L.count for 101101?", ["One per bit."], "**6**", verify=lambda: len("101101")),
                   Ex("Kind of attribute", "In D → T L with L.in = T.type, is L.in synthesised or inherited?", ["The value comes from the sibling T."], "**inherited**", verify=lambda: "inherited")],
         traps=[("Calling a sibling-based attribute synthesised", "Information from siblings or parents is inherited."),
                ("Evaluating in any order", "Dependencies fix a partial order."),
                ("Letting semantic rules change global state without care", "Side effects make the order of evaluation matter.")],
         quick=[("A synthesised attribute depends on", ["children", "parent", "siblings only", "nothing"], 0, "Up the tree."),
                ("In D → T L, L.in = T.type is", ["synthesised", "inherited", "constant", "illegal"], 1, "From a sibling."),
                ("An annotated parse tree shows", ["only tokens", "attribute values at nodes", "the symbol table", "object code"], 1, "By definition."),
                ("A definition is well defined if its dependency graph", ["is empty", "has no cycle", "is a tree", "has a cycle"], 1, "Acyclic.")],
         summary=["SDD = grammar + attributes + semantic rules.", "Synthesised: from children.", "Inherited: from parent or siblings.", "Annotated trees show attribute values.", "Dependency graphs must be acyclic."],
         widget="grammar", hint="", subs=["Synthesized attributes", "Attribute facts"], weight=5)

# =============================================================================================== 4.2
A.chapter("Attribute Evaluation Order", "4.2 Attribute Evaluation Order")

A.lesson("cd-attr-order", "Dependency graphs, S-attributed and L-attributed definitions",
         key="The dependency graph has a node per attribute instance and an edge from each attribute used to the one defined. Any topological order is a valid evaluation order. An S-attributed definition uses only synthesised attributes and suits bottom-up parsing. An L-attributed definition lets an inherited attribute depend only on its parent and left siblings, so one left-to-right depth-first pass evaluates it.",
         defs=[("Dependency graph", "A directed graph whose nodes are attribute instances and whose edges show which attributes each semantic rule uses."),
               ("S-attributed definition", "A syntax-directed definition that uses only synthesised attributes."),
               ("L-attributed definition", "A definition in which every inherited attribute of a right-side symbol depends only on the parent's inherited attributes and attributes of symbols to its left.")],
         parts=[dict(h="Orders", md="""A topological sort of the dependency graph gives an evaluation order; if the graph has a cycle, no order exists. The number of valid orders is the number of linear extensions of the partial order. For a chain a → b → c there is one order. For a node with two independent children c1, c2 feeding a parent p, there are two: c1 c2 p and c2 c1 p. Counting such orders is a typical GATE question on small graphs."""),
               dict(h="S-attributed versus L-attributed", md="""Every S-attributed definition is L-attributed, but not the reverse. S-attributed rules can be evaluated during bottom-up parsing: when a reduction happens, the children are already on the stack and the new value is computed at that point. L-attributed rules are evaluated during a top-down parse or a depth-first traversal. In A → X Y Z, an inherited attribute of Y may use A.inh and X's attributes but not Z's. A rule that makes Y.inh depend on Z.syn breaks the left-to-right requirement."""),
               dict(h="Checking a rule", md="""Test each inherited attribute: list the symbols it depends on, check that all are the parent (inherited attributes only) or siblings to the left. A synthesised attribute may use anything below it. For A → B C with C.inh = B.syn the definition is L-attributed; with B.inh = C.syn it is not. Left-to-right dependence is also what makes top-down parsers, which build the tree from the left, able to evaluate the attributes on the fly.""")],
         examples=[Ex("Orders", "Attributes a, b are independent and both feed c. How many valid evaluation orders are there for {a, b, c}?", ["a b c and b a c."], "**2**", verify=lambda: topo_orders(["a", "b", "c"], [("a", "c"), ("b", "c")])),
                   Ex("Chain with fork", "Edges: a → b, a → c, b → d, c → d. How many valid orders exist?", ["a first, d last; b and c in either order."], "**2**", verify=lambda: topo_orders(["a", "b", "c", "d"], [("a", "b"), ("a", "c"), ("b", "d"), ("c", "d")])),
                   Ex("Four independent", "Four attributes have no dependencies among them. How many evaluation orders are possible?", ["4 factorial."], "**24**", verify=lambda: topo_orders(["a", "b", "c", "d"], [])),
                   Ex("L-attributed test", "In A → B C the rule is B.inh = C.syn. Is the definition L-attributed? Answer yes or no.", ["B depends on C, a symbol to its right."], "**no**", verify=lambda: "no")],
         traps=[("Assuming every L-attributed definition is S-attributed", "L-attributed allows inherited attributes."),
                ("Allowing dependence on right siblings", "That breaks the left-to-right pass."),
                ("Ignoring cycles", "A cyclic graph has no evaluation order.")],
         quick=[("S-attributed definitions use", ["only inherited attributes", "only synthesised attributes", "both", "no attributes"], 1, "By definition."),
                ("An evaluation order is a", ["post-order", "topological order", "random order", "reverse order"], 1, "Of the dependency graph."),
                ("Which is evaluated during LR parsing?", ["any L-attributed", "S-attributed", "cyclic graphs", "none"], 1, "At reductions."),
                ("A cyclic dependency graph means", ["a fast parse", "no valid order", "an S-attributed grammar", "a unique order"], 1, "Circular definition.")],
         summary=["The dependency graph guides evaluation.", "Topological order = valid evaluation order.", "S-attributed ⊂ L-attributed.", "L-attributed: inherited depends on parent and left siblings.", "Cycles make a definition ill-defined."],
         widget="grammar", hint="", subs=["Attribute dependencies", "Concepts"], weight=5)

# =============================================================================================== 4.3
A.chapter("Translation Schemes", "4.3 Translation Schemes")

A.lesson("cd-sdt-schemes", "Syntax-directed translation schemes and postfix output",
         key="A translation scheme embeds semantic actions in braces inside the right side of a production; an action runs when the parser reaches that point. With actions at the very end of rules, the scheme is a postfix SDT and works in a bottom-up parser. Printing the operator after its operands gives postfix notation.",
         defs=[("Translation scheme", "A context-free grammar with semantic actions inserted at chosen positions in the right sides of the productions."),
               ("Postfix SDT", "A scheme in which every action is at the right end of its production, so it can run at the moment of reduction."),
               ("Marker non-terminal", "An ε-production added to run an action in the middle of a rule during bottom-up parsing.")],
         parts=[dict(h="Postfix generation", md="""E → E1 + T {print('+')}, E → T, T → T1 * F {print('*')}, T → F, F → id {print(id.name)} outputs the postfix form. For a + b * c the actions fire in the order of the reductions: print a, print b, print c, print '*', print '+', giving `a b c * +`. For (a + b) * c, the output is `a b + c *`, since the sum is reduced before the product. The number of print actions equals the number of operators plus operands: each operand and each operator prints once."""),
               dict(h="Actions in the middle", md="""An action in the middle of a right side runs when the parser has recognised the symbols to its left. A top-down parser can run it directly. A bottom-up parser cannot know where it is in a rule until it reduces, so it uses marker non-terminals M → ε whose reduction executes the action; this may introduce conflicts. An action that uses an inherited attribute of the left side or of a symbol to its left must be placed after the symbol that defines it and before the symbol that uses it."""),
               dict(h="Evaluating while parsing", md="""For a bottom-up parser, an S-attributed definition is evaluated by keeping attribute values on the stack next to the grammar symbols; a reduction by A → X Y Z pops three values and pushes A's value. In an LL parser, a stack of records is kept for inherited attributes. Typical GATE exercises give a scheme and an input and ask for the printed string or the number of times an action runs; the answer is the number of reductions that carry an action.""")],
         examples=[Ex("Postfix", "What does the scheme print for a + b * c ?", ["Operands print on reduction of F; * prints before +."], "**a b c * +**", verify=lambda: postfix("a + b * c")),
                   Ex("Left to right", "What does the same scheme print for a - b - c, with - left associative?", ["The first - is reduced first."], "**a b - c -**", verify=lambda: postfix("a - b - c")),
                   Ex("Number of prints", "How many print actions run for a + b * c - d (3 operators and 4 operands)?", ["One print per operand and one per operator."], "**7**", verify=lambda: len(postfix("a + b * c - d").split())),
                   Ex("Mixed", "What does the scheme print for a * b + c * d ?", ["Each product is printed before the sum."], "**a b * c d * +**", verify=lambda: postfix("a * b + c * d"))],
         traps=[("Printing the operator before its operands", "That gives prefix, not postfix."),
                ("Forgetting that actions run in reduction order", "Their position in the rule fixes the order."),
                ("Using inherited attributes in a bottom-up scheme without markers", "The attribute may not be ready yet.")],
         quick=[("A postfix SDT has all actions", ["at the start", "at the end of rules", "in the middle", "outside the grammar"], 1, "On reduction."),
                ("The postfix form of a + b * c is", ["a b + c *", "a b c * +", "+ a * b c", "a + b c *"], 1, "* first."),
                ("Marker non-terminals are", ["ε-rules for actions", "new tokens", "keywords", "errors"], 0, "To place actions."),
                ("A top-down parser can run a mid-rule action", ["only at the end", "when it reaches it", "never", "twice"], 1, "Left to right.")],
         summary=["Actions sit in braces inside rules.", "Postfix SDT: actions at the end.", "Operands and operators print once each.", "Marker non-terminals allow mid-rule actions.", "Bottom-up parsers keep attribute values on the stack."],
         widget="grammar", hint="", subs=["Translation schemes"], weight=5)

# =============================================================================================== 4.4
A.chapter("Type Checking", "4.4 Type Checking")

A.lesson("cd-types", "Type expressions, equivalence and array layout",
         key="Type checking verifies that each operation is applied to operands of compatible types. A type expression describes a type: basic types, arrays, records, pointers and functions. Two types are structurally equivalent if they have the same structure, and name equivalent if they have the same name. Arrays are laid out row by row in memory, which fixes the address formula.",
         defs=[("Type expression", "An expression built from basic types and constructors such as array, pointer, record and function arrows."),
               ("Structural equivalence", "Two types are equivalent when they are built from the same constructors applied to equivalent types."),
               ("Coercion", "An implicit conversion of one type to another inserted by the compiler, such as int to float.")],
         parts=[dict(h="Checking rules", md="""The type of E1 + E2 is int if both are int, float if either is float (with a coercion inserted). The rule for a function call E1(E2) requires E1 to have type s → t and E2 to have type s; the result has type t. An array index must be an integer. Static checking happens at compile time; dynamic checking at run time, which costs time but allows more flexible languages. A strongly typed language guarantees no type error at run time."""),
               dict(h="Name and structural equivalence", md="""With `type A = int[10]; type B = int[10]; A x; B y;` the variables x and y have structurally equivalent types, so assignment is legal; under name equivalence A and B are different names and the assignment is illegal. C uses name equivalence for struct and structural equivalence for most others. Overloading lets one name denote several functions chosen by the argument types; polymorphism lets one function work for many types."""),
               dict(h="Array layout and addresses", md="""For an array with n elements of width w starting at base, the address of A[i] with lower bound 0 is base + i x w. For a 2D array with n2 columns in **row-major** order, the address of A[i][j] is base + (i x n2 + j) x w. Column-major order uses the other formula: base + (j x n1 + i) x w. The total size of int A[10][20] with 4-byte ints is 10 x 20 x 4 = 800 bytes. Records place fields one after another, with offsets summing the field widths (plus padding).""")],
         examples=[Ex("Row-major address", "A is int A[10][20] with 4-byte ints starting at 1000, row-major, lower bounds 0. What is the address of A[3][5]?", ["(3 x 20 + 5) x 4 = 260; 1000 + 260."], "**1260**", verify=lambda: 1000 + (3 * 20 + 5) * 4),
                   Ex("Column-major", "For the same array stored column-major, what is the address of A[3][5]?", ["(5 x 10 + 3) x 4 = 212."], "**1212**", verify=lambda: 1000 + (5 * 10 + 3) * 4),
                   Ex("Array size", "How many bytes does int A[10][20] occupy with 4-byte ints?", ["10 x 20 x 4."], "**800**", verify=lambda: 10 * 20 * 4),
                   Ex("Coercion", "An expression adds an int to a float. What is its type: int or float?", ["The int is coerced to float."], "**float**", verify=lambda: "float")],
         traps=[("Mixing row-major and column-major formulas", "The index that varies fastest is last in row-major."),
                ("Using structural equivalence in a language that uses names", "Names matter for structs in C."),
                ("Starting indices at 1 without adjusting", "Subtract the lower bound.")],
         quick=[("Row-major address of A[i][j] with n2 columns is", ["base + (i x n2 + j) w", "base + (j x n2 + i) w", "base + (i + j) w", "base + i w"], 0, "Row first."),
                ("Name equivalence compares", ["structure", "type names", "sizes", "values"], 1, "Names."),
                ("Coercion is", ["an error", "an implicit conversion", "a loop", "a keyword"], 1, "Inserted by the compiler."),
                ("A call E1(E2) needs E1 of type", ["int", "s → t", "array", "record"], 1, "A function type.")],
         summary=["Type checking applies rules to expressions.", "Type expressions: basic, array, record, pointer, function.", "Structural versus name equivalence.", "Coercion inserts implicit conversions.", "Row-major address: base + (i n2 + j) w."],
         widget="none", hint="", subs=["Type checking"], weight=4)

# =============================================================================================== 4.5
A.chapter("Scope and Semantic Analysis", "4.5 Scope and Semantic Analysis")

A.lesson("cd-scope", "Static and dynamic scope and semantic checks",
         key="Scope rules decide which declaration a name refers to. Static (lexical) scoping uses the program text: a name refers to the nearest enclosing declaration where the procedure is written. Dynamic scoping uses the call chain: a name refers to the most recent binding in execution. Semantic analysis also checks declarations, types, control flow and argument counts.",
         defs=[("Static scoping", "A rule in which the binding of a name is decided by the nesting of blocks and procedures in the source text."),
               ("Dynamic scoping", "A rule in which a name refers to the most recent active binding on the call stack at run time."),
               ("Semantic analysis", "The phase that checks context-sensitive rules such as declaration before use, type compatibility and the number of arguments.")],
         parts=[dict(h="The standard example", md="""Program: global x = 10; procedure f prints x; procedure g declares local x = 20 and calls f; main calls g. With **static scoping**, f's x is the global one, so 10 is printed. With **dynamic scoping**, the most recent binding of x on the stack is g's local x, so 20 is printed. C, Java and Python use static scoping; some older languages (early Lisp, shell scripts) use dynamic scoping. Questions usually give a short program and ask for the output under one rule or the other."""),
               dict(h="Nested blocks", md="""In nested blocks the innermost declaration hides outer ones with the same name; when the block ends, the outer binding becomes visible again. The symbol table implements this with a stack of tables or a single table with undo information. Declarations in the same block must be unique, and a name must be declared before use in languages like C. The compiler must also distinguish a declaration, which creates a binding, from a use, which looks one up."""),
               dict(h="Other semantic checks", md="""Semantic analysis also verifies that: break and continue appear inside a loop; return types match function types; the number and types of arguments match the declaration; an lvalue stands on the left of an assignment; array indices are integers; goto labels exist. Errors found here are reported with line numbers but compilation usually continues to find more. Checks that depend on run-time values, like array bounds, are done by inserted code, not by the compiler itself.""")],
         examples=[Ex("Static output", "Global x = 10. f prints x. g has local x = 20 and calls f. main calls g. What does the program print under static scoping?", ["f refers to the global x."], "**10**", verify=lambda: 10),
                   Ex("Dynamic output", "For the same program, what is printed under dynamic scoping?", ["The most recent binding of x is g's local one."], "**20**", verify=lambda: 20),
                   Ex("Hidden variable", "Block 1 declares x = 1. Inside it Block 2 declares x = 2 and prints x, then Block 2 ends and Block 1 prints x. What are the two outputs in order?", ["The inner block hides the outer; after it ends the outer is visible."], "**2 1**", verify=lambda: "2 1"),
                   Ex("Counting bindings", "A program declares x in the global block and again in two different functions (one each). How many distinct bindings of x exist in the source?", ["One per declaration."], "**3**", verify=lambda: 3)],
         traps=[("Using the call chain under static scoping", "Static scope looks at where code is written."),
                ("Forgetting that an inner declaration hides the outer one", "The outer value is unchanged and reappears afterwards."),
                ("Expecting the compiler to check run-time values", "Only the form of the program is checked.")],
         quick=[("C uses", ["dynamic scoping", "static scoping", "no scoping", "global scoping only"], 1, "Lexical."),
                ("Under dynamic scoping a free name is resolved through", ["the text", "the call chain", "the symbol table only", "types"], 1, "Most recent binding."),
                ("Which check belongs to semantic analysis?", ["balanced brackets", "type compatibility", "token length", "register choice"], 1, "Context-sensitive."),
                ("An inner declaration of x", ["deletes the outer x", "hides the outer x", "changes the outer x", "is illegal"], 1, "Until the block ends.")],
         summary=["Static scope follows the program text.", "Dynamic scope follows the call chain.", "Inner declarations hide outer ones.", "Semantic analysis checks declarations, types and arguments.", "Run-time values are not checked at compile time."],
         widget="none", hint="", subs=["Scope and semantics"], weight=4)
