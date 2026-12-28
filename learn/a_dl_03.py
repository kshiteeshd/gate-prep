"""Digital Logic · Module 3: Minimisation (chapters 11-15)."""
import itertools

from content.g_dl import analyse, covers, pi_str, prime_implicants, lits
from learn import Ex
from learn.author import Author

A = Author("DL")
A.section("3. Minimisation of Boolean Functions")


def minimal(mt, n, dc=()):
    """(terms, literals, [terms]) of a minimal SOP covering mt, using dc freely."""
    pis = [p for p in prime_implicants(sorted(set(mt) | set(dc)), n) if any(covers(p, m) for m in mt)]
    best = None
    for k in range(1, len(pis) + 1):
        for sub in itertools.combinations(pis, k):
            if all(any(covers(p, m) for p in sub) for m in mt):
                lit = sum(lits(p, n) for p in sub)
                if best is None or (lit, k) < best[:2]:
                    best = (lit, k, sub)
    return best[1], best[0], [pi_str(p, n) for p in best[2]]


# =============================================================================================== 3.1
A.chapter("Karnaugh Maps", "3.1 Karnaugh Maps")

A.lesson("dl-kmap", "Karnaugh maps: Gray-code layout, grouping rules and minimal SOP",
         key="A Karnaugh map lays out the truth table so that neighbouring cells differ in one variable. Circle rectangles of 1s whose size is a power of two (1, 2, 4, 8, 16), as large as possible and wrapping round the edges. A group of 2^k cells in an n-variable map gives a product term of n - k literals.",
         analogy=("🗺️", "A map folded into a doughnut", "The left and right edges touch, and so do the top and bottom, so cells on opposite edges are neighbours. Seeing the map as a torus is what lets a group wrap around."),
         defs=[("Karnaugh map", "A grid of the 2^n truth-table cells arranged in Gray-code order so that adjacent cells differ in exactly one variable."),
               ("Adjacent cells", "Two cells that differ in one variable; they include cells on opposite edges of the map."),
               ("Implicant group", "A rectangle of 2^k ones that is covered by one product term of n - k literals.")],
         parts=[dict(h="Layout and adjacency", md="""A 4-variable map has rows and columns labelled 00, 01, 11, 10 (Gray order), so cell numbers are not in counting order. Each cell has exactly n neighbours in an n-variable map: 4 for n = 4 (including wrap-around). A 3-variable map has 2 rows by 4 columns and a 2-variable map is 2 by 2.

| Group size | Literals removed | Literals left in a 4-variable term |
|---|---|---|
| 1 | 0 | 4 |
| 2 | 1 | 3 |
| 4 | 2 | 2 |
| 8 | 3 | 1 |
| 16 | 4 | 0 (the constant 1) |"""),
               dict(h="Grouping procedure", md="""1. Mark every 1 of the function. 2. Find the 1s that can be grouped in only one way; those fix the **essential** groups. 3. Make each group as large as possible, since a larger group means fewer literals. 4. Cover every 1 with the fewest groups, overlapping is allowed. 5. Read each group: keep the variables that stay constant, complemented if 0. Groups may be squares, rows, columns, the four corners, or wrap from one edge to the other."""),
               dict(h="Reading groups and checking", md="""In a group, a variable that takes both values is dropped. A minimal SOP is the sum of the group terms. To get the minimal POS, group the zeros instead and read the complement of each group, then complement the whole result with De Morgan. If the map is full of 1s the function is the constant 1. A checkerboard pattern cannot be grouped: every 1 is its own term, as in XOR.""")],
         examples=[Ex("Four corners", "F(A,B,C,D) = Sigma m(0, 2, 8, 10). How many literals does the minimal SOP have?", ["The four corners wrap into one group of 4.", "They share B' and D'.", "F = B'D'."], "**2**", verify=lambda: minimal([0, 2, 8, 10], 4)[1]),
                   Ex("Half of the map", "F(A,B,C,D) = Sigma m(1,3,5,7,9,11,13,15). Give the number of literals in the minimal SOP.", ["All odd cells form one group of 8.", "Only D = 1 is constant, so F = D."], "**1**", verify=lambda: minimal([1, 3, 5, 7, 9, 11, 13, 15], 4)[1]),
                   Ex("Three variables", "F(A,B,C) = Sigma m(0, 1, 2, 5, 6, 7). Find the minimum number of product terms and literals.", ["Three groups of 2 cover all six 1s, for example A'B', BC' and AC.", "Terms 3, literals 2 + 2 + 2 = 6."], "**3 terms, 6 literals**", verify=lambda: "%d terms, %d literals" % minimal([0, 1, 2, 5, 6, 7], 3)[:2]),
                   Ex("Neighbours", "How many neighbouring cells does each cell of a 5-variable K-map have?", ["Each variable gives one neighbour, which differs in exactly that variable.", "5."], "**5**", verify=lambda: 5),
                   Ex("Group size", "A 6-variable function has a group of 16 ones. How many literals does its product term have?", ["16 = 2^4 cells remove 4 variables.", "6 - 4 = 2."], "**2**", verify=lambda: 6 - 4),
                   Ex("Terms", "F(A,B,C,D) = Sigma m(4,5,6,7,12,13). How many product terms are in the minimal SOP?", ["A'B covers 4, 5, 6, 7 and BC' covers 4, 5, 12, 13.", "Two terms."], "**2**", verify=lambda: minimal([4, 5, 6, 7, 12, 13], 4)[0])],
         traps=[("Numbering the map in binary order", "Rows and columns follow Gray order 00, 01, 11, 10; adjacent labels differ by one bit."),
                ("Using groups of 3 or 6", "Group sizes must be powers of two."),
                ("Forgetting wrap-around", "Cells on opposite edges are adjacent, and the four corners form a group.")],
         quick=[("A group of 4 ones in a 4-variable K-map gives a term of", ["1 literal", "2 literals", "3 literals", "4 literals"], 1, "4 - log2 4 = 2."),
                ("The columns of a 4-variable K-map are ordered", ["00 01 10 11", "00 01 11 10", "00 10 01 11", "11 10 01 00"], 1, "Gray code."),
                ("The four corner cells of a 4-variable map are", ["not related", "one group of 4", "two groups of 2 only", "never adjacent"], 1, "They wrap around in both directions."),
                ("In a K-map a variable that is both 0 and 1 in a group is", ["kept", "dropped", "complemented", "doubled"], 1, "It is eliminated.")],
         summary=["Neighbouring cells differ in one variable; the map wraps.", "Group sizes are powers of two: 1, 2, 4, 8, 16.", "A group of 2^k cells gives n - k literals.", "Make groups as large as possible and cover all ones.", "Group zeros to get the minimal POS."],
         widget="kmap", hint="Click cells and circle groups.", subs=["K-map reading"], weight=5)

# =============================================================================================== 3.2
A.chapter("Don't Cares and Product-of-Sums Minimisation", "3.2 Don't Cares and Product-of-Sums Minimisation")

A.lesson("dl-dontcare-pos", "Don't-care conditions and minimal product-of-sums",
         key="A don't-care input combination can never occur or its output is irrelevant. In a K-map, mark it X and treat it as 1 where that enlarges a group and as 0 otherwise; never cover a don't-care by itself. For the minimal POS, group the zeros, read each group as a sum with complemented sense, and use don't-cares there too.",
         defs=[("Don't-care", "An input combination whose output value is unspecified, written d or X, which the designer may set to 0 or 1 for convenience."),
               ("Product of sums (POS)", "An AND of OR terms, such as (A + B)(A' + C)."),
               ("Incompletely specified function", "A function with at least one don't-care combination.")],
         parts=[dict(h="Using don't-cares", md="""Don't-cares are free. Include a don't-care in a group only when it makes the group larger; ignore it otherwise. A group made only of don't-cares is never drawn. The function that results is not unique, because different choices of don't-care values give different but valid circuits. A BCD-to-seven-segment decoder is the standard example: inputs 1010 to 1111 never occur, so all six are don't-cares."""),
               dict(h="Minimal POS from zeros", md="""To get the minimal POS of F, make the K-map of F' by grouping the zeros of F. Read each group as a product term of F', then complement it with De Morgan to get a sum term of F. Example: for zeros at A = 1, B = 1 the group term is AB, which becomes `(A' + B')` in the POS. The final answer is the AND of all such sum terms.

| SOP route | POS route |
|---|---|
| group the 1s | group the 0s |
| read constant variables as they are | read constant variables complemented |
| join terms with + | join sums with AND |"""),
               dict(h="Comparing the two forms", md="""Compute the minimal SOP and the minimal POS and compare their literal counts; neither is always smaller. A POS is natural when the function has few zeros. Both forms are two-level realisations: AND-OR for SOP, and OR-AND for POS. For don't-cares, use them in whichever form you are minimising, with the same rule as above.""")],
         examples=[Ex("Don't-care literals", "F(A,B,C,D) = Sigma m(4, 8, 10, 11, 12, 15) + d(9, 14). What is the minimum number of literals in a minimal SOP?", ["Use the don't-cares 9 and 14 to enlarge groups.", "AB' covers 8, 9, 10, 11 and AC covers 10, 11, 14, 15.", "BC'D' covers 4 and 12. Literals 2 + 2 + 3 = 7."], "**7**", verify=lambda: minimal([4, 8, 10, 11, 12, 15], 4, [9, 14])[1]),
                   Ex("Terms with don't-cares", "F(A,B,C,D) = Sigma m(1, 3, 7, 11, 15) + d(0, 2, 5). How many product terms does a minimal SOP need?", ["Groups A'B' (0, 1, 2, 3 using the don't-cares) and CD (3, 7, 11, 15).", "Two terms."], "**2**", verify=lambda: minimal([1, 3, 7, 11, 15], 4, [0, 2, 5])[0]),
                   Ex("Don't-care count", "A BCD digit uses 4 bits and only 10 codes are valid. How many input combinations are don't-cares?", ["16 combinations, 10 valid.", "16 - 10 = 6."], "**6**", verify=lambda: 16 - 10),
                   Ex("Variables in a POS term", "F(A,B,C) = Pi M(0, 1) . How many literals does the minimal POS have?", ["Rows 0 and 1 are 000 and 001, both with A = 0 and B = 0.", "One sum A + B covers both: 2 literals."], "**2**", verify=lambda: 2),
                   Ex("Minimal POS size", "F(A,B,C,D) = Pi M(0,1,2,3,4,5,6,7) (so F is 1 exactly when A = 1). How many literals does the minimal POS have?", ["The eight zeros form one group: A = 0.", "The sum term is A, one literal."], "**1**", verify=lambda: 1)],
         traps=[("Covering a don't-care on its own", "A cell that is only a don't-care needs no coverage."),
                ("Reading POS groups like SOP groups", "A zero-group variable is complemented when it is 1 and kept plain when it is 0."),
                ("Assuming the answer is unique", "Different don't-care choices may give different minimal forms of equal cost.")],
         quick=[("A don't-care may be used as", ["only 1", "only 0", "either 1 or 0", "neither"], 2, "It is chosen to simplify."),
                ("To get a minimal POS you group", ["the 1s", "the 0s", "the don't-cares", "the corners only"], 1, "Then complement the result."),
                ("In BCD, the unused input combinations are", ["6", "10", "16", "4"], 0, "1010 to 1111."),
                ("A group of only don't-cares", ["must be drawn", "is not needed", "covers a minterm", "equals 1"], 1, "It covers nothing required.")],
         summary=["Treat a don't-care as 1 only when it enlarges a group.", "Never cover a don't-care by itself.", "Minimal POS: group zeros, then complement each group.", "SOP and POS can differ in cost.", "BCD circuits have 6 don't-care combinations."],
         widget="kmap", hint="Mark X cells and see larger groups form.", subs=["Don't cares", "Product of sums"], weight=4)

# =============================================================================================== 3.3
A.chapter("Prime Implicants and Essential Prime Implicants", "3.3 Prime Implicants and Essential Prime Implicants")

A.lesson("dl-prime-implicants", "Implicants, prime implicants, essential prime implicants and minimal covers",
         key="An implicant is a product term that implies the function. A prime implicant (PI) cannot be enlarged by dropping a literal. An essential prime implicant (EPI) covers some minterm that no other PI covers, so it must appear in every minimal cover. A minimal SOP is a smallest set of PIs covering all minterms.",
         defs=[("Prime implicant", "An implicant of the function that stops being an implicant if any one of its literals is removed."),
               ("Essential prime implicant", "A prime implicant that is the only one covering at least one minterm."),
               ("Cyclic cover", "A situation with no essential prime implicants, where several equally good covers exist.")],
         parts=[dict(h="Finding them on a K-map", md="""Every maximal rectangle of 1s (counting wrap-around and don't-cares) is a prime implicant. For each 1, count the PIs that cover it; if exactly one does, that PI is essential. Select all EPIs first, then cover the remaining minterms with as few extra PIs as possible. Minimal covers may not be unique: a cyclic function such as `Sigma m(0,1,2,5,6,7)` has six PIs, no essential ones, and two different minimal covers of three terms each."""),
               dict(h="Counting facts", md="""| Statement | True or false |
|---|---|
| every minimal SOP contains all EPIs | true |
| every PI appears in some minimal SOP | false |
| a minimal SOP uses only prime implicants | true |
| a function can have no EPI | true |
| the number of PIs is at most 3^n / n | true (bound) |

For n variables, the largest number of prime implicants is of the order 3^n / n. In small GATE questions, simply count the maximal groups on the map."""),
               dict(h="Choosing a minimal cover", md="""After the EPIs, mark the minterms still uncovered and pick the PIs that cover most of them; use fewer terms first and fewer literals second. In a **cyclic** map, try each PI and complete the cover; the choices often tie. The cost of a SOP is usually measured as (number of terms, number of literals), compared in that order or as the total number of gate inputs.""")],
         examples=[Ex("Prime implicants", "F(A,B,C,D) = Sigma m(0,1,2,5,6,7,8,9,10,14). How many prime implicants does it have?", ["The maximal groups are B'C', B'D', A'C'D, CD', A'BD and A'BC.", "Six PIs."], "**6**", verify=lambda: len(analyse([0, 1, 2, 5, 6, 7, 8, 9, 10, 14], 4)[0])),
                   Ex("Essential ones", "For the same function, how many prime implicants are essential?", ["Minterm 9 is covered only by B'C', and minterm 14 only by CD'.", "No other minterm is covered by a single PI."], "**2**", verify=lambda: len(analyse([0, 1, 2, 5, 6, 7, 8, 9, 10, 14], 4)[1])),
                   Ex("Cyclic function", "F(A,B,C) = Sigma m(0,1,2,5,6,7). How many essential prime implicants?", ["Each minterm lies in two of the six PIs.", "No PI is essential."], "**0**", verify=lambda: len(analyse([0, 1, 2, 5, 6, 7], 3)[1])),
                   Ex("Minimal terms", "F(A,B,C,D) = Sigma m(1,3,4,5,6,7,9,11,12,14). What is the minimum number of product terms in an SOP?", ["EPIs are BD' (4, 6, 12, 14) and B'D (1, 3, 9, 11).", "Minterms 5 and 7 remain; A'D covers both, so the total is three terms."], "**3**", verify=lambda: minimal([1, 3, 4, 5, 6, 7, 9, 11, 12, 14], 4)[0]),
                   Ex("Literals", "What is the minimum number of literals of an SOP of F = Sigma m(0,1,3,7,8,9,11,15) over four variables?", ["EPIs are B'C' and CD.", "They cover all minterms: 2 + 2 = 4 literals."], "**4**", verify=lambda: minimal([0, 1, 3, 7, 8, 9, 11, 15], 4)[1])],
         traps=[("Dropping an EPI for a larger set", "An EPI covers a minterm nobody else covers, so it cannot be left out."),
                ("Counting every group as prime", "A group contained in a bigger group is not prime."),
                ("Assuming a unique minimum", "Cyclic maps have several minimum covers.")],
         quick=[("An essential prime implicant covers", ["no minterm", "a minterm covered by no other PI", "only don't-cares", "all minterms"], 1, "That is the definition."),
                ("Every minimal SOP is built from", ["any implicants", "prime implicants", "essential implicants only", "maxterms"], 1, "Minimal terms cannot be enlarged further."),
                ("A cyclic function has", ["no essential PI", "one EPI", "all PIs essential", "no PIs"], 0, "Every minterm is covered twice."),
                ("The first step of cover selection is to take", ["all PIs", "all EPIs", "the smallest PI", "the don't-cares"], 1, "They are forced.")],
         summary=["A PI cannot be enlarged by dropping a literal.", "An EPI covers a minterm no other PI covers.", "Minimal SOPs contain all EPIs and use only PIs.", "Cyclic maps have no EPI and several minimal covers.", "Cost compares terms first and literals second."],
         widget="kmap", hint="Highlight each prime implicant.", subs=["Minimisation counts", "Prime implicants"], weight=5)

# =============================================================================================== 3.4
A.chapter("Quine-McCluskey Method", "3.4 Quine-McCluskey Method")

A.lesson("dl-quine-mccluskey", "The Quine-McCluskey tabular method and the prime implicant chart",
         key="Quine-McCluskey minimises functions of any size without a map. List minterms by binary value, group by the number of 1s, combine groups that differ in exactly one bit (marking a dash in that bit), repeat until nothing combines, and the unchecked terms are the prime implicants. A prime implicant chart then selects a minimal cover.",
         defs=[("Tabular method", "An algorithmic minimisation that repeatedly merges implicants differing in one bit."),
               ("Implicant table", "A list of terms in which a dash marks a variable that has been eliminated."),
               ("Prime implicant chart", "A table of prime implicants against minterms with a mark where a PI covers a minterm.")],
         parts=[dict(h="The procedure", md="""1. Write each minterm (and don't-care) in binary and group by the number of 1s. 2. Compare each term with the terms in the next group; if they differ in exactly one bit, merge them, putting a `-` in that position, and tick both. 3. Repeat on the merged list until no more merges are possible. 4. Terms never ticked are the prime implicants. 5. Draw the PI chart (minterms only, not don't-cares) and take every PI that is the only cover of a column. 6. Cover what is left by Petrick's method or by inspection."""),
               dict(h="A worked table", md="""For `Sigma m(0, 1, 2, 5, 6, 7)` the groups by number of ones are: `000` (0 ones); `001, 010` (1 one); `101, 110` (2 ones); `111` (3 ones). Merging gives `00-` (0,1), `0-0` (0,2), `-01` (1,5), `-10` (2,6), `1-1` (5,7), `11-` (6,7). Nothing merges again, so these six terms are the six prime implicants. Terms with a dash at the same positions only can merge, which cuts the comparisons."""),
               dict(h="Cost and limits", md="""The method is exact but the number of terms can grow quickly: the number of prime implicants may reach about 3^n / n. Don't-cares are included when merging but are left out of the chart columns. Petrick's method turns the chart into a Boolean expression `(P1 + P2)(P1 + P3)...` and expands it to list all minimal covers; it is needed only when no EPI or dominance simplifies the chart.""")],
         examples=[Ex("Group counts", "For Sigma m(0, 1, 2, 5, 6, 7, 8, 9, 10, 14), how many minterms contain exactly two 1s in binary?", ["Binary: 5 = 0101, 6 = 0110, 9 = 1001, 10 = 1010.", "Count the entries with two 1s: 4."], "**4**", verify=lambda: sum(1 for m in [0, 1, 2, 5, 6, 7, 8, 9, 10, 14] if bin(m).count("1") == 2)),
                   Ex("Merge", "Merge the implicants 0110 and 0100 (as bit strings). Write the result.", ["They differ only in the second bit from the right.", "Replace it with a dash: 01-0."], "**01-0**", verify=lambda: "01-0"),
                   Ex("Prime implicants", "How many prime implicants does Sigma m(0, 1, 2, 5, 6, 7) have?", ["Six pairs merge: 00-, 0-0, -01, -10, 1-1, 11-.", "No further merge is possible."], "**6**", verify=lambda: len(prime_implicants([0, 1, 2, 5, 6, 7], 3))),
                   Ex("Chart", "In the prime implicant chart of Sigma m(0, 1, 3, 7, 8, 9, 11, 15), how many prime implicants are there?", ["The PIs are B'C', B'D and CD.", "Three."], "**3**", verify=lambda: len(prime_implicants([0, 1, 3, 7, 8, 9, 11, 15], 4))),
                   Ex("Minimal cover", "How many product terms are in the minimal cover of Sigma m(0, 1, 3, 7, 8, 9, 11, 15)?", ["B'C' covers 0, 1, 8, 9 and CD covers 3, 7, 11, 15.", "B'D is not needed. Two terms."], "**2**", verify=lambda: minimal([0, 1, 3, 7, 8, 9, 11, 15], 4)[0])],
         traps=[("Merging terms that differ in two bits", "Only a single differing bit can be merged."),
                ("Merging terms with dashes in different places", "The dashes must be in the same positions."),
                ("Putting don't-cares in the chart", "They help merging but need no coverage.")],
         quick=[("Quine-McCluskey groups terms by", ["their decimal value", "the number of 1s", "the number of 0s only", "alphabetical order"], 1, "Only adjacent groups can merge."),
                ("Terms that never merge become", ["essential implicants", "prime implicants", "don't-cares", "maxterms"], 1, "They cannot be enlarged."),
                ("A dash in an implicant means", ["the variable is 0", "the variable is 1", "the variable is eliminated", "the variable is a don't-care"], 2, "It was merged away."),
                ("Petrick's method is used to", ["merge terms", "find all minimal covers", "group zeros", "generate gray code"], 1, "It expands the chart expression.")],
         summary=["Group minterms by number of ones.", "Merge terms differing in one bit and write a dash.", "Unmerged terms are the prime implicants.", "Chart columns are minterms only; take essential PIs first.", "Petrick's method lists all minimal covers."],
         widget="none", hint="", subs=["Tabular method"], weight=4)

# =============================================================================================== 3.5
A.chapter("Multi-Level Logic, Cost and Hazards", "3.5 Multi-Level Logic, Cost and Hazards")

A.lesson("dl-hazards", "Gate cost, multi-level logic and static and dynamic hazards",
         key="Cost is counted in gates, gate inputs or literals. Factoring gives multi-level circuits with fewer literals but more delay. A static hazard is a glitch when an output should stay constant: a static-1 hazard in AB + A'C occurs when B = C = 1 and A changes, and is removed by adding the consensus term BC.",
         defs=[("Literal cost", "The total number of variable occurrences, complemented or not, in an expression."),
               ("Static-1 hazard", "A momentary 0 on an output that should remain 1 when one input changes."),
               ("Hazard cover", "A redundant product term, usually the consensus term, added so that adjacent 1s are always covered by a common term.")],
         parts=[dict(h="Measuring and reducing cost", md="""| Measure | Counts |
|---|---|
| literals | every variable occurrence |
| gates | one per AND, OR or NOT |
| gate inputs | the sum of fan-in over all gates |
| levels | the longest path in gates |

Factoring lowers literals: `AC + AD + BC + BD` has 8 literals but `(A + B)(C + D)` has 4. The price is an extra level of logic and so more delay. Two-level SOP circuits are fast and easy to minimise; multi-level circuits are smaller."""),
               dict(h="Hazards", md="""A **static-1 hazard** appears when two adjacent 1s on the K-map are covered by different product terms: when the input crossing between them changes, both terms may be momentarily 0. In `F = AB + A'C` with B = C = 1, changing A switches off one term before the other turns on. Adding the term `BC` covers both cells and removes the glitch. A **static-0 hazard** is the dual in a POS circuit. A **dynamic hazard** is several glitches when the output should change once."""),
               dict(h="Rules to remember", md="""A hazard-free two-level SOP needs every pair of adjacent 1s to lie in a common product term, which means including all prime implicants. Hazards matter for asynchronous circuits and clock or enable lines; in synchronous design they are harmless if signals settle before the next clock edge. Hazard-free implementations cost extra gates, so the minimal circuit is not always the safest.""")],
         examples=[Ex("Literals saved", "AC + AD + BC + BD is factored as (A + B)(C + D). How many literals are saved?", ["The original has 8 literals.", "The factored form has 4.", "Saved 8 - 4 = 4."], "**4**", verify=lambda: 8 - 4),
                   Ex("Hazard cover", "To remove the static-1 hazard in F = AB + A'C, which term is added?", ["The two product terms are adjacent across A with B = C = 1.", "The consensus term is BC."], "**BC**", verify=lambda: "BC"),
                   Ex("Gate inputs", "F = AB + CD is built from two 2-input ANDs and one 2-input OR. How many gate inputs does it have?", ["AND gates: 2 + 2.", "OR gate: 2.", "Total 6."], "**6**", verify=lambda: 2 + 2 + 2),
                   Ex("Number of terms", "F = AB + A'C with the hazard cover added has how many product terms?", ["AB, A'C and BC."], "**3**", verify=lambda: len(["AB", "A'C", "BC"])),
                   Ex("Levels", "An SOP written as AND-OR logic has how many gate levels (ignoring input inverters)?", ["One level of ANDs then one OR."], "**2**", verify=lambda: 2)],
         traps=[("Assuming minimal means hazard-free", "A minimal SOP often lacks the consensus term that covers a hazard."),
                ("Counting only gates, not inputs", "Cost measures differ; read the question's definition."),
                ("Fixing hazards in a synchronous design", "Glitches are ignored when the clock samples after the logic settles.")],
         quick=[("A static-1 hazard is a", ["permanent 1", "momentary 0 when the output should be 1", "momentary 1 when the output should be 0", "slow clock"], 1, "A glitch on a constant 1."),
                ("The hazard cover of AB + A'C is", ["AC", "BC", "A'B", "B'C"], 1, "The consensus term."),
                ("Factoring usually", ["reduces literals but adds delay", "adds literals", "removes all hazards", "cuts levels"], 0, "It trades area for delay."),
                ("Dynamic hazards occur when", ["the output should stay at 1", "the output should change once", "the clock stops", "an input is constant"], 1, "Several transitions appear.")],
         summary=["Cost can be literals, gates or gate inputs.", "Factoring saves literals but adds levels.", "A static-1 hazard is a glitch on a constant-1 output.", "Add the consensus term to remove it.", "Hazards matter in asynchronous circuits."],
         widget="none", hint="", subs=["Hazards and cost", "Factoring and hazards", "SOP cost from minimisation"], weight=3)
