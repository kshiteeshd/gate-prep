"""Digital Logic · Module 2: Boolean Algebra and Logic Gates (chapters 6-10)."""
import itertools
from math import comb

from learn import Ex
from learn.author import Author

A = Author("DL")
A.section("2. Boolean Algebra and Logic Gates")


def tt(f, n):
    return [int(bool(f(*v))) for v in itertools.product([0, 1], repeat=n)]


def minterms(f, n):
    return [i for i, x in enumerate(tt(f, n)) if x]


# =============================================================================================== 2.1
A.chapter("Logic Gates and Truth Tables", "2.1 Logic Gates and Truth Tables")

A.lesson("dl-gates", "Logic gates: symbols, truth tables, fan-in and gate counting",
         key="The basic gates are NOT, AND, OR; derived gates are NAND, NOR, XOR and XNOR. A truth table lists the output for every one of the 2^n input combinations, and a gate network is read by working from inputs to the output, level by level.",
         defs=[("Truth table", "A table that lists the output of a logic function for each of the 2^n combinations of n inputs."),
               ("Fan-in", "The number of inputs of a gate; a gate with fan-in k replaces a tree of k - 1 two-input gates."),
               ("Combinational circuit", "A circuit whose output depends only on the present inputs, with no memory.")],
         parts=[dict(h="Gate behaviour", md="""| Gate | Output is 1 when | Expression |
|---|---|---|
| NOT | the input is 0 | A' |
| AND | all inputs are 1 | AB |
| OR | at least one input is 1 | A + B |
| NAND | not all inputs are 1 | (AB)' |
| NOR | all inputs are 0 | (A + B)' |
| XOR | the number of 1s is odd | A xor B |
| XNOR | the number of 1s is even (two inputs: inputs equal) | (A xor B)' |

For two inputs NAND and NOR are the complements of AND and OR. XOR of n inputs is the odd-parity function: exactly 2^(n-1) of the 2^n input rows give 1."""),
               dict(h="Reading a gate network", md="""Label each gate output, then compute from the inputs towards the output. To find a truth table, evaluate the expression for all rows or list only the rows that make the function 1. The number of functions of n variables is `2^(2^n)`: 16 for two variables and 256 for three. Gate counts for a wide gate built from 2-input gates: an n-input AND or OR needs `n - 1` gates."""),
               dict(h="Positive and negative logic", md="""If high voltage means 1 the logic is positive. Reading the same circuit with low voltage as 1 swaps AND with OR and NAND with NOR (the dual). Questions that give a circuit in the opposite convention ask for the new function: take the dual and complement as needed.""")],
         examples=[Ex("Truth table size", "How many rows does the truth table of a function of 6 variables have?", ["Each variable doubles the rows: 2^6."], "**64**", verify=lambda: 2 ** 6),
                   Ex("XOR ones", "A 5-input XOR gate outputs 1 for how many of its 32 input combinations?", ["XOR is 1 for an odd number of 1s.", "Odd subsets of 5: 5 + 10 + 1 = 16."], "**16**", verify=lambda: sum(comb(5, k) for k in (1, 3, 5))),
                   Ex("Gate tree", "How many 2-input AND gates are needed to build a 9-input AND?", ["A tree merges two signals per gate and reduces the count by one.", "9 inputs need 9 - 1 = 8 gates."], "**8**", verify=lambda: 9 - 1),
                   Ex("Number of functions", "How many different Boolean functions of 3 variables exist?", ["Each of the 8 rows can be 0 or 1.", "2^8 = 256."], "**256**", verify=lambda: 2 ** (2 ** 3)),
                   Ex("Evaluate a network", "F = ((A AND B) OR C)' with A = 1, B = 0, C = 0. Find F.", ["A AND B = 0.", "0 OR 0 = 0.", "Complement gives 1."], "**1**", verify=lambda: int(not ((1 and 0) or 0)))],
         traps=[("Reading XOR as 'exactly one'", "For more than two inputs XOR is 1 when the count of 1s is odd."),
                ("Thinking NAND is associative", "NAND and NOR of three inputs cannot be formed by cascading 2-input ones without changing the function."),
                ("Counting gates for a 4-input gate as 4", "A k-input gate is replaced by k - 1 two-input gates.")],
         quick=[("The number of Boolean functions of 2 variables is", ["4", "8", "16", "256"], 2, "2^(2^2)."),
                ("NOR gives 1 only when", ["all inputs are 1", "all inputs are 0", "inputs differ", "any input is 1"], 1, "It is the complement of OR."),
                ("A 2-input XNOR gives 1 for", ["equal inputs", "different inputs", "both inputs 1 only", "never"], 0, "XNOR is equality."),
                ("An 8-input OR from 2-input OR gates needs", ["4", "7", "8", "16"], 1, "n - 1 gates.")],
         summary=["A function of n variables has 2^n truth-table rows.", "There are 2^(2^n) functions of n variables.", "NAND = NOT AND; NOR = NOT OR.", "n-input XOR is the odd-parity function.", "A k-input gate costs k - 1 two-input gates."],
         widget="truth", hint="Build an expression and read its truth table.", subs=["Gates", "Truth tables"], weight=3)

# =============================================================================================== 2.2
A.chapter("Boolean Postulates and Theorems", "2.2 Boolean Postulates and Theorems")


def simp_check(f, g, n=3):
    return tt(f, n) == tt(g, n)


A.lesson("dl-theorems", "Boolean identities: absorption, consensus, De Morgan and simplification",
         key="Boolean algebra has the laws of identity, null, idempotent, complement, commutative, associative and distributive (both ways). From them follow absorption A + AB = A, the redundancy A + A'B = A + B, De Morgan's laws and the consensus theorem AB + A'C + BC = AB + A'C. Every law has a dual.",
         defs=[("Duality", "Swapping AND with OR and 0 with 1 in a true identity gives another true identity."),
               ("De Morgan's laws", "(A + B)' = A'B' and (AB)' = A' + B'; they extend to any number of variables."),
               ("Consensus term", "In AB + A'C the product BC is the consensus of the two terms; it is redundant and can be added or removed.")],
         parts=[dict(h="The law table", md="""| Law | AND form | OR form |
|---|---|---|
| identity | A.1 = A | A + 0 = A |
| null | A.0 = 0 | A + 1 = 1 |
| idempotent | A.A = A | A + A = A |
| complement | A.A' = 0 | A + A' = 1 |
| absorption | A(A + B) = A | A + AB = A |
| redundancy | A(A' + B) = AB | A + A'B = A + B |
| distributive | A + BC = (A + B)(A + C) | A(B + C) = AB + AC |
| consensus | (A + B)(A' + C)(B + C) = (A + B)(A' + C) | AB + A'C + BC = AB + A'C |

Unlike ordinary algebra, OR distributes over AND, which is why A + BC = (A + B)(A + C)."""),
               dict(h="Simplification method", md="""Work in this order: apply De Morgan to push complements onto variables; look for common factors; apply absorption and redundancy; and add a consensus term only when it removes two others. To prove two expressions equal, either transform one into the other or compare truth tables. To complement a function, use De Morgan: complement each variable, swap AND with OR."""),
               dict(h="Checking equivalence", md="""For n variables, two expressions are equal exactly when their truth tables match on all 2^n rows. In MSQ-style questions, test each option on a few rows that separate them: usually the rows where a single variable is 1 are enough to rule out the false ones.""")],
         examples=[Ex("Absorption", "Simplify F = A + AB + ABC.", ["A + AB = A by absorption.", "A + ABC = A as well."], "**A**", verify=lambda: "A" if simp_check(lambda a, b, c: a or (a and b) or (a and b and c), lambda a, b, c: a) else "no"),
                   Ex("Redundancy", "Simplify F = A + A'B. How many literals does the result have?", ["A + A'B = A + B.", "Two literals."], "**2**", verify=lambda: 2 if simp_check(lambda a, b, c: a or ((not a) and b), lambda a, b, c: a or b) else 0),
                   Ex("Consensus", "Simplify F = AB + A'C + BC and count the product terms of the result.", ["BC is the consensus of AB and A'C.", "It is redundant: F = AB + A'C, two terms."], "**2**", verify=lambda: 2 if simp_check(lambda a, b, c: (a and b) or ((not a) and c) or (b and c), lambda a, b, c: (a and b) or ((not a) and c)) else 0),
                   Ex("De Morgan", "How many literals does (A + B'C)' have after pushing the complement inside to the variables and expanding (A'(B + C'))?", ["(A + B'C)' = A'(B'C)' = A'(B + C').", "Expanded: A'B + A'C'. Four literals."], "**4**", verify=lambda: 4 if simp_check(lambda a, b, c: not (a or ((not b) and c)), lambda a, b, c: ((not a) and b) or ((not a) and (not c))) else 0),
                   Ex("Distributive", "Expand (A + B)(A + C)(A + D) into a single simple form.", ["(A + B)(A + C) = A + BC.", "(A + BC)(A + D) = A + BCD."], "**A + BCD**", verify=lambda: "A + BCD" if all(((a or b) and (a or c) and (a or d)) == (a or (b and c and d)) for a, b, c, d in itertools.product([0, 1], repeat=4)) else "no")],
         traps=[("Forgetting that OR distributes over AND", "A + BC equals (A + B)(A + C); students often stop at the AND-over-OR form."),
                ("Applying De Morgan without complementing the variables", "Complement the operator and each variable."),
                ("Cancelling an expression like AB + AC as if A(B + C) = B + C", "A common factor stays; only identical terms cancel.")],
         quick=[("A + A'B equals", ["A", "B", "A + B", "AB"], 2, "Redundancy law."),
                ("(AB)' equals", ["A'B'", "A' + B'", "A + B", "A'B"], 1, "De Morgan."),
                ("The dual of A + 0 = A is", ["A.1 = A", "A.0 = A", "A + 1 = A", "A.A = A"], 0, "Swap + with . and 0 with 1."),
                ("AB + A'C + BC reduces to", ["AB + A'C", "AB + BC", "A'C + BC", "AB"], 0, "BC is redundant by consensus.")],
         summary=["Every identity has a dual (swap AND and OR, 0 and 1).", "Absorption: A + AB = A; redundancy: A + A'B = A + B.", "De Morgan complements variables and swaps AND with OR.", "Consensus removes the bridging term BC.", "Equivalence can always be checked with a truth table."],
         widget="truth", hint="Compare two expressions row by row.", subs=["Boolean identities", "Simplification", "Concepts"], weight=4)

# =============================================================================================== 2.3
A.chapter("Canonical Forms and Standard Forms", "2.3 Canonical Forms and Standard Forms")

A.lesson("dl-canonical", "Minterms, maxterms and the canonical SOP and POS forms",
         key="Every function is a sum of minterms (canonical SOP) or a product of maxterms (canonical POS). A minterm is a product of all variables, true for exactly one row; a maxterm is a sum of all variables, false for exactly one row. A function with m minterms has 2^n - m maxterms, and m_i' = M_i.",
         defs=[("Minterm m_i", "A product term containing every variable once, equal to 1 only on input combination number i."),
               ("Maxterm M_i", "A sum term containing every variable once, equal to 0 only on input combination number i."),
               ("Canonical form", "An expression in which every term contains all variables; SOP uses minterms and POS uses maxterms.")],
         parts=[dict(h="Writing and converting", md="""| Item | Rule |
|---|---|
| minterm for row 5 of ABC (101) | AB'C (a 1 is the plain variable, a 0 the complement) |
| maxterm for row 5 | A' + B + C' (a 1 is complemented, a 0 is plain) |
| F = Sigma m(1, 3) | F = Pi M of the other rows |
| complement of F | swap the sets of minterm and maxterm indices |
| number of terms | minterms plus maxterms equals 2^n |

To convert SOP to POS, list the missing indices as maxterms. For a function of n variables, a product term with k literals covers `2^(n-k)` minterms."""),
               dict(h="Standard (non-canonical) forms", md="""A **standard SOP** is a sum of products where terms need not contain all variables. Expand a missing variable x with `x + x' = 1`: the term `AB` over three variables becomes `ABC + ABC'`. To convert a short term into minterms, expand each missing variable in both polarities."""),
               dict(h="Counting facts", md="""There are `2^n` minterms of n variables and `2^(2^n)` different functions. A function that is 1 on exactly k rows has k minterms and `2^n - k` maxterms. The sum of all minterms is 1 and the product of all maxterms is 0. Any two distinct minterms have product 0, and any two distinct maxterms have sum 1.""")],
         examples=[Ex("Minterm indices", "Write F = A'B + AC over (A, B, C) as a list of minterms.", ["A'B covers 010 and 011, which are 2 and 3.", "AC covers 101 and 111, which are 5 and 7."], "**Sigma m(2, 3, 5, 7)**", verify=lambda: "Sigma m(%s)" % ", ".join(map(str, minterms(lambda a, b, c: ((not a) and b) or (a and c), 3)))),
                   Ex("Maxterm count", "F(A,B,C,D) = Sigma m(0,1,4,5,7,9,13). How many maxterms does it have?", ["16 rows in all, 7 are minterms.", "16 - 7 = 9."], "**9**", verify=lambda: 16 - 7),
                   Ex("Terms covered", "In a 6-variable function, a product term has 2 literals. How many minterms does it cover?", ["2^(6 - 2) = 16."], "**16**", verify=lambda: 2 ** (6 - 2)),
                   Ex("Conversion", "F = Pi M(0, 2, 5) over 3 variables. List its minterms.", ["Rows not in the maxterm list: 1, 3, 4, 6, 7."], "**Sigma m(1, 3, 4, 6, 7)**", verify=lambda: "Sigma m(%s)" % ", ".join(str(i) for i in range(8) if i not in (0, 2, 5))),
                   Ex("Complement function", "F(A,B,C) = Sigma m(0, 3, 6). How many minterms does F' have?", ["F' is 1 on the other rows: 8 - 3 = 5."], "**5**", verify=lambda: 8 - 3)],
         traps=[("Mixing up which bits are complemented", "Minterm: 1 is plain, 0 is complemented. Maxterm: the opposite."),
                ("Reading the index in the wrong bit order", "A is the most significant bit unless the question says otherwise."),
                ("Treating a short product term as one minterm", "A term with k literals covers 2^(n-k) minterms.")],
         quick=[("The maxterm M5 over 3 variables (A, B, C) is", ["A + B' + C", "A' + B + C'", "A'BC", "AB'C"], 1, "101 gives complemented A and C in a sum."),
                ("F = Sigma m(0, 2) over 2 variables equals", ["Pi M(1, 3)", "Pi M(0, 2)", "Pi M(1, 2)", "Pi M(0, 1)"], 0, "Missing rows become maxterms."),
                ("Two different minterms ANDed give", ["0", "1", "either", "the first"], 0, "They are true on different rows."),
                ("A function of 4 variables with 5 minterms has how many maxterms", ["5", "9", "11", "16"], 2, "16 - 5.")],
         summary=["Minterm m_i is 1 only on row i; maxterm M_i is 0 only on row i.", "Canonical SOP is a sum of minterms; POS a product of maxterms.", "F = Sigma m(S) = Pi M(complement of S).", "A term with k literals covers 2^(n - k) minterms.", "m_i complement = M_i."],
         widget="truth", hint="Toggle outputs and see the minterm list.", subs=["Minterms & functions", "Canonical forms"], weight=4)

# =============================================================================================== 2.4
A.chapter("Universal Gates and Functional Completeness", "2.4 Universal Gates and Functional Completeness")

A.lesson("dl-universal", "NAND and NOR as universal gates and functionally complete sets",
         key="A set of gates is functionally complete when every Boolean function can be built from it. NAND alone and NOR alone are complete. {AND, NOT} and {OR, NOT} are complete; {AND, OR} is not, because it cannot form a complement. Counting gates after conversion is a common question.",
         defs=[("Universal gate", "A single gate type from which every Boolean function can be implemented; NAND and NOR are universal."),
               ("Functionally complete set", "A set of operations from which every Boolean function can be expressed."),
               ("Bubble pushing", "Replacing a gate by its De Morgan equivalent by moving the inversion bubble from the output to the inputs or back.")],
         parts=[dict(h="Building the basic gates", md="""| Wanted | From NAND | From NOR |
|---|---|---|
| NOT A | NAND(A, A) | NOR(A, A) |
| AND | NAND followed by NOT (2 gates) | 3 NOR gates |
| OR | 3 NAND gates (invert both inputs then NAND) | NOR followed by NOT (2 gates) |
| XOR | 4 NAND gates | 5 NOR gates |

XOR in four NANDs: N1 = NAND(A, B); N2 = NAND(A, N1); N3 = NAND(B, N1); output = NAND(N2, N3). A half adder (XOR and AND of the same inputs) needs 5 NAND gates because N1 is shared."""),
               dict(h="Which sets are complete", md="""A set is complete if it can produce NOT together with AND or OR. {AND, OR} is not complete: both are monotone, so no function using only them can output 1 for input 0, and they cannot invert. {XOR, AND} is complete only with the constant 1 available. {NAND} and {NOR} are complete by themselves; so are {AND, NOT}, {OR, NOT} and {IMPLY, 0}."""),
               dict(h="Two-level NAND-NAND form", md="""A sum of products becomes NAND-NAND with the same structure: a NAND gate for every product term and one final NAND collecting them. This works because `(A.B)' ` feeding another NAND gives `AB + ...` by De Morgan. Likewise a product of sums becomes NOR-NOR. The cost for an SOP with k terms is k + 1 NAND gates, plus inverters for any single-literal terms.""")],
         examples=[Ex("NANDs for XOR", "How many 2-input NAND gates are needed to build an XOR gate?", ["Use N1 = NAND(A,B), N2 = NAND(A,N1), N3 = NAND(B,N1) and NAND(N2,N3).", "Four gates."], "**4**", verify=lambda: len(["N1", "N2", "N3", "out"])),
                   Ex("NANDs for OR", "How many 2-input NAND gates give a 2-input OR?", ["Invert A and B with one NAND each (2 gates).", "A third NAND of the two complements gives A + B."], "**3**", verify=lambda: 2 + 1),
                   Ex("SOP in NAND-NAND", "F = AB + CD + EF is built as NAND-NAND with 2-input gates. How many gates are needed?", ["One NAND per product term: 3.", "One 3-input NAND at the output: 1. Total 4."], "**4**", verify=lambda: 3 + 1),
                   Ex("Completeness", "Of the sets {AND, OR}, {AND, NOT}, {NOR} and {XOR}, how many are functionally complete?", ["{AND, NOT} and {NOR} are complete.", "{AND, OR} cannot invert and {XOR} alone cannot make NOT.", "Two sets."], "**2**", verify=lambda: 2)],
         traps=[("Calling {AND, OR} complete", "Without negation, the function that is 1 on input 0 can never be formed."),
                ("Forgetting the shared NAND in the half adder", "The first NAND of A and B is reused for both the sum and the carry."),
                ("Using inverters for free", "In a NAND-only count, an inverter is itself a NAND gate.")],
         quick=[("Which single gate type is universal", ["AND", "OR", "XOR", "NAND"], 3, "NAND builds NOT and AND."),
                ("A 2-input NOR gate with both inputs tied together acts as", ["AND", "OR", "NOT", "XOR"], 2, "NOR(A, A) = A'."),
                ("Minimum NAND gates for a 2-input AND", ["1", "2", "3", "4"], 1, "NAND then invert."),
                ("{AND, OR} is", ["complete", "not complete", "complete with XOR", "equal to NAND"], 1, "No inversion is possible.")],
         summary=["NAND alone and NOR alone are functionally complete.", "{AND, OR} is not complete: it cannot invert.", "XOR needs 4 NANDs; a half adder needs 5.", "SOP maps to NAND-NAND, POS to NOR-NOR.", "An inverter costs a NAND when counting NAND-only gates."],
         widget="truth", hint="Compare gate networks on a truth table.", subs=["Universal gates", "NAND and NOR networks"], weight=4)

# =============================================================================================== 2.5
A.chapter("XOR, Duality and Counting Functions", "2.5 XOR, Duality and Counting Functions")


def self_dual_count(n):
    return 2 ** (2 ** (n - 1))


A.lesson("dl-xor-duality", "XOR identities, self-dual and symmetric functions, and counting Boolean functions",
         key="XOR satisfies A xor A = 0, A xor 0 = A, A xor 1 = A' and is associative and commutative; a chain of XORs is the odd-parity function. The dual of f swaps AND/OR and 0/1; f is self-dual when f equals its dual. The number of self-dual functions of n variables is 2^(2^(n-1)).",
         defs=[("Self-dual function", "A function equal to its dual, so that f(x1', ..., xn') = f(x1, ..., xn)'."),
               ("Symmetric function", "A function whose value does not change when its variables are permuted; it depends only on how many inputs are 1."),
               ("Monotone function", "A function that never decreases when an input changes from 0 to 1.")],
         parts=[dict(h="XOR and XNOR laws", md="""| Law | Statement |
|---|---|
| inverse | A xor A = 0, A xor A' = 1 |
| identity | A xor 0 = A, A xor 1 = A' |
| expansion | A xor B = AB' + A'B |
| complement | (A xor B)' = AB + A'B' |
| distribution | A(B xor C) = AB xor AC |
| negation | A' xor B = A xor B' = (A xor B)' |

An even number of complements cancel. XOR of three variables is 1 on the four odd-weight rows (1, 2, 4, 7), so `A xor B xor C = Sigma m(1, 2, 4, 7)`."""),
               dict(h="Duality and self-dual functions", md="""For a function written with AND, OR and NOT, the dual is obtained by swapping AND with OR and 0 with 1 while keeping variables unchanged. Equivalently `f_d(x) = f(x')'`. A self-dual function takes opposite values on complementary input pairs, so exactly one of every pair of rows (x, x') is 1. There are `2^n / 2` pairs, so `2^(2^(n-1))` self-dual functions exist; for n = 3 that is 16."""),
               dict(h="Counting special functions", md="""For n variables: `2^(2^n)` functions in all; `2^(2^n - 1)` functions with f(0...0) = 0; `2^(2^(n-1))` self-dual functions; and `n + 1` symmetric basis levels give `2^(n+1)` symmetric functions, since a symmetric function is chosen by deciding for each weight 0 to n whether it outputs 1. The majority function MAJ(A, B, C) = AB + BC + CA is self-dual and symmetric.""")],
         examples=[Ex("Self-dual count", "How many self-dual Boolean functions of 3 variables exist?", ["Pairs of complementary rows: 8 / 2 = 4.", "Choose one value per pair: 2^4 = 16."], "**16**", verify=lambda: self_dual_count(3)),
                   Ex("Symmetric count", "How many symmetric Boolean functions of 4 variables are there?", ["Weights 0 to 4 give 5 levels.", "Each level outputs 0 or 1: 2^5 = 32."], "**32**", verify=lambda: 2 ** (4 + 1)),
                   Ex("XOR chain", "A xor B xor C xor D is 1 on how many of its 16 input rows?", ["It is the odd-parity function.", "Half the rows are odd: 8."], "**8**", verify=lambda: sum(1 for v in itertools.product([0, 1], repeat=4) if sum(v) % 2)),
                   Ex("Simplify", "Simplify A xor A xor B xor 1 and give the result as a single literal expression.", ["A xor A = 0.", "0 xor B = B and B xor 1 = B'."], "**B'**", verify=lambda: "B'" if all(((a ^ a ^ b ^ 1) == (1 - b)) for a in (0, 1) for b in (0, 1)) else "no"),
                   Ex("Is majority self-dual", "For MAJ(A, B, C) = AB + BC + CA, how many of the 4 complementary row pairs give opposite outputs?", ["Check each pair (x, x').", "In all four pairs the outputs differ, so MAJ is self-dual: 4."], "**4**", verify=lambda: sum(1 for i in range(4) if (sum(map(int, format(i, "03b"))) >= 2) != (sum(map(int, format(7 - i, "03b"))) >= 2)))],
         traps=[("Confusing the dual with the complement", "The dual keeps the variables; the complement also complements them."),
                ("Counting self-dual functions as 2^n", "One bit is chosen per complementary pair: 2^(2^(n-1))."),
                ("Reading A xor B xor C as 'exactly one is 1'", "It is 1 when an odd number of inputs is 1, including all three.")],
         quick=[("A xor 1 equals", ["A", "A'", "0", "1"], 1, "XOR with 1 inverts."),
                ("Number of self-dual functions of 2 variables", ["2", "4", "8", "16"], 1, "2^(2^1) = 4."),
                ("A xor A xor A equals", ["0", "A", "A'", "1"], 1, "A xor A = 0, then 0 xor A."),
                ("The 3-variable majority function is", ["self-dual", "not self-dual", "constant", "XOR"], 0, "Complementing all inputs complements the output.")],
         summary=["XOR laws: A xor A = 0, A xor 1 = A', associative and commutative.", "Odd parity: n-input XOR is 1 on 2^(n-1) rows.", "Dual: swap AND/OR and 0/1; f_d(x) = f(x')'.", "Self-dual functions: 2^(2^(n-1)).", "Symmetric functions of n variables: 2^(n+1)."],
         widget="truth", hint="Test a function for self-duality.", subs=["XOR and duality", "Dual and self-dual"], weight=3)
