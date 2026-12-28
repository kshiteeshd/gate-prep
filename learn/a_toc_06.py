"""Theory of Computation · Module 6: Decidability and Undecidability (chapters 26-30)."""
from collections import deque

from content.toc_util import DFA
from learn import Ex
from learn.author import Author

A = Author("TOC")
A.section("6. Decidability and Undecidability")


def reachable(delta, start):
    seen, q = {start}, [start]
    while q:
        s = q.pop()
        for t in delta.get(s, ()):
            if t not in seen:
                seen.add(t)
                q.append(t)
    return seen


def productive(rules):
    """Variables of a grammar that derive a terminal string."""
    ok, ch = set(), True
    while ch:
        ch = False
        for v, rhss in rules.items():
            if v not in ok and any(all((not c.isupper()) or c in ok for c in r) for r in rhss):
                ok.add(v)
                ch = True
    return ok


def pcp_solve(dominoes, limit=8):
    """Shortest list of domino indices (1-based) whose tops and bottoms spell the same string, searching sequences up to the limit."""
    q = deque([((), "", "")])
    while q:
        seq, t, b = q.popleft()
        if seq and t == b:
            return [i + 1 for i in seq]
        if len(seq) >= limit:
            continue
        for i, (x, y) in enumerate(dominoes):
            nt, nb = t + x, b + y
            if nt.startswith(nb) or nb.startswith(nt):
                q.append((seq + (i,), nt, nb))
    return None


# =============================================================================================== 6.1
A.chapter("Decidable Problems", "6.1 Decidable Problems")

A.lesson("toc-decidable", "Decidable problems for automata and grammars",
         key="A problem is decidable if some Turing machine halts with the right yes-or-no answer on every instance. For finite automata and context-free grammars most basic questions are decidable: membership, emptiness and (for DFAs) equivalence. For regular languages everything is decidable; for CFLs only membership, emptiness and finiteness are; for Turing machines almost nothing is.",
         defs=[("Decidable problem", "A yes-or-no question for which an algorithm exists that halts on every instance with the correct answer."),
               ("A_DFA", "The language of pairs (D, w) such that the DFA D accepts the string w; it is decidable by simulation."),
               ("E_CFG", "The language of grammars G with L(G) = ∅; it is decidable by marking productive variables.")],
         parts=[dict(h="The standard table", md="""| Problem | DFA, NFA, regex | CFG, PDA | TM |
|---|---|---|---|
| membership | decidable | decidable (CYK) | undecidable |
| emptiness | decidable | decidable | undecidable |
| finiteness | decidable | decidable | undecidable |
| equivalence | decidable | undecidable | undecidable |
| universality | decidable | undecidable | undecidable |
| subset | decidable | undecidable | undecidable |
| is the language regular | trivial | undecidable | undecidable |

DPDAs are special: equivalence of deterministic PDAs is decidable (a deep result), while for general CFGs it is not."""),
               dict(h="Algorithms", md="""**Emptiness of a DFA:** is an accepting state reachable from the start? **Equivalence of DFAs:** build the symmetric-difference automaton and test emptiness, or minimise and compare. **Membership in a CFG:** convert to CNF and run CYK in O(n^3), or search all derivations of length at most 2n - 1. **Emptiness of a CFG:** mark variables that derive a terminal string (start with those having a terminal-only rule, repeat) and check whether S is marked. **Finiteness of a CFL:** after cleaning the grammar, check whether the dependency graph of useful variables has a cycle."""),
               dict(h="Efficiency and meaning", md="""Decidable does not mean efficient: equivalence of two NFAs is PSPACE-complete and membership in a context-sensitive grammar is PSPACE-complete. Always check the input form: the problem 'is L(M) empty' is decidable if M is a DFA or PDA but not if M is a Turing machine. A common source of mistakes is the representation: finite automata, grammars and machines are all given by finite descriptions. The language A_TM = {(M, w) : M accepts w} is the prototype of an undecidable (but semi-decidable) problem.""")],
         examples=[Ex("Emptiness of a DFA", "A DFA has start state s, accepting state f and transitions s to a, a to b, b to a, c to f (c unreachable). Is its language empty? Answer yes or no.", ["Reachable states from s: s, a, b.", "f is not reachable."], "**yes**", verify=lambda: "yes" if not ({"f"} & reachable({"s": ["a"], "a": ["b"], "b": ["a"], "c": ["f"]}, "s")) else "no"),
                   Ex("Emptiness of a CFG", "Grammar: S → AB, A → aA, B → b. Is its language empty? Answer yes or no.", ["A never derives a terminal string.", "S is unproductive."], "**yes**", verify=lambda: "yes" if "S" not in productive({"S": ["AB"], "A": ["aA"], "B": ["b"]}) else "no"),
                   Ex("Productive variables", "Grammar: S → AB + C, A → a, B → bB, C → cC + c. How many variables are productive?", ["A derives a; C derives c; S derives C; B never ends."], "**3**", verify=lambda: len(productive({"S": ["AB", "C"], "A": ["a"], "B": ["bB"], "C": ["cC", "c"]}))),
                   Ex("Equivalence product", "Equivalence of DFAs with 6 and 9 states is tested by a symmetric-difference automaton with at most how many states?", ["6 x 9."], "**54**", verify=lambda: 6 * 9),
                   Ex("Counting decidable", "Out of emptiness of a DFA, equivalence of two CFGs, membership in a CFG and emptiness of a TM's language, how many are decidable?", ["The first and the third."], "**2**", verify=lambda: 2)],
         traps=[("Treating equivalence of CFGs as decidable", "Only for DFAs and regular expressions."),
                ("Confusing decidable with efficient", "Decidable only means an algorithm exists."),
                ("Ignoring the input representation", "The same question can be decidable for DFAs and undecidable for TMs.")],
         quick=[("Emptiness of a context-free grammar is", ["undecidable", "decidable", "NP-complete only", "regular"], 1, "Mark productive variables."),
                ("Equivalence of two DFAs is", ["undecidable", "decidable", "only for equal sizes", "open"], 1, "Symmetric difference."),
                ("Membership for CFGs can be decided by", ["CYK", "halting problem", "Rice's theorem", "pumping"], 0, "O(n^3)."),
                ("A_TM is", ["decidable", "undecidable", "regular", "finite"], 1, "Semi-decidable only.")],
         summary=["All basic questions on regular languages are decidable.", "CFGs: membership, emptiness, finiteness decidable; equivalence and universality are not.", "Emptiness of a DFA is reachability; of a CFG is productive-variable marking.", "TM questions are mostly undecidable.", "Decidable does not mean fast."],
         widget="none", hint="", subs=["Decidable problems", "Decidability"], weight=6)

# =============================================================================================== 6.2
A.chapter("The Halting Problem and Undecidability", "6.2 The Halting Problem and Undecidability")


def diagonal(rows):
    return "".join("1" if r[i] == "0" else "0" for i, r in enumerate(rows))


A.lesson("toc-halting", "The halting problem and the diagonal argument",
         key="The halting problem asks whether a given Turing machine halts on a given input. It is undecidable: assume a decider H exists, build a machine D that does the opposite of what H predicts on its own description, and D(<D>) contradicts H. The proof is Cantor's diagonal argument; it also shows that there are languages no machine recognises.",
         defs=[("Halting problem", "The language HALT = {(M, w) : M halts on w}; it is recursively enumerable but not recursive."),
               ("Diagonal language", "L_d = {<M> : M does not accept <M>}, a language that no Turing machine accepts."),
               ("Semi-decidable", "A problem is semi-decidable if a machine halts and says yes on all yes-instances, but may loop on no-instances.")],
         parts=[dict(h="The diagonal argument", md="""List all languages as an infinite table: row i is the characteristic string of the i-th machine's language, column j says whether the machine accepts the j-th string. Flip the diagonal: build the language L_d containing the j-th string exactly when machine j rejects it. L_d differs from every row in at least one position, so no machine accepts it. A counting argument gives the same idea: there are countably many machines and uncountably many languages, so most languages have no machine."""),
               dict(h="Proof for halting", md="""Suppose H(<M>, w) decides whether M halts on w. Define D(<M>): run H(<M>, <M>); if H says 'halts', loop forever; if it says 'does not halt', stop. Run D on <D>. If D halts on <D>, then H said 'does not halt', so D should loop; if D loops, H said 'halts', so D should halt. Contradiction, so H cannot exist. HALT is nevertheless semi-decidable: simulate M on w and accept if it stops."""),
               dict(h="Other undecidable problems", md="""Undecidable via reduction from halting or A_TM: does M accept w; is L(M) empty; is L(M) infinite; do M1 and M2 accept the same language; does M halt on the empty tape; is L(M) context-free; is L(M) regular. For grammars: CFG equivalence, universality, ambiguity, and whether the intersection of two CFLs is empty (from PCP). The pattern: any non-trivial question about what a general program computes is undecidable (Rice's theorem, next chapter).""")],
         examples=[Ex("Diagonal flip", "Rows of a table of languages: 01101, 11010, 00111, 10001, 01110. The flipped diagonal gives the string of a language different from all rows. What is it?", ["Diagonal bits: 0, 1, 1, 0, 0.", "Flip: 1, 0, 0, 1, 1."], "**10011**", verify=lambda: diagonal(["01101", "11010", "00111", "10001", "01110"])),
                   Ex("Differs from every row", "Does the flipped string 10011 differ from every one of the five rows? Answer yes or no.", ["It differs from row i at position i, by construction."], "**yes**", verify=lambda: "yes" if all(diagonal(["01101", "11010", "00111", "10001", "01110"])[i] != r[i] for i, r in enumerate(["01101", "11010", "00111", "10001", "01110"])) else "no"),
                   Ex("Semi-decidable", "A procedure simulates a machine for 1, 2, 3, ... steps and accepts if it halts. How many of these problems become semi-decidable by this idea: halting, acceptance, emptiness of L(M), non-halting?", ["Halting and acceptance only."], "**2**", verify=lambda: 2),
                   Ex("Counting undecidable", "Among halting on a given input, membership in a DFA language, emptiness of a CFG and emptiness of L(M) for a TM, how many are undecidable?", ["The first and the last."], "**2**", verify=lambda: 2),
                   Ex("Counting machines", "How many binary strings of length at most 8 can serve as machine descriptions (all of them are candidates)?", ["2^9 - 1 = 511."], "**511**", verify=lambda: sum(2 ** k for k in range(9)))],
         traps=[("Saying the halting problem is not semi-decidable", "It is RE; its complement is not."),
                ("Thinking halting is undecidable for every machine", "It is decidable for any particular machine class such as DFAs; undecidable in general."),
                ("Using the diagonal argument on a finite table only", "The idea works on the infinite table by construction.")],
         quick=[("The halting problem is", ["decidable", "undecidable but RE", "not RE", "regular"], 1, "Semi-decidable."),
                ("The proof of undecidability uses", ["pumping", "diagonalisation", "Arden's theorem", "CYK"], 1, "Cantor's idea."),
                ("The set of all languages over {0, 1} is", ["countable", "uncountable", "finite", "regular"], 1, "Subsets of a countable set."),
                ("HALT is", ["not RE", "RE but not recursive", "recursive", "context-free"], 1, "Simulate and wait.")],
         summary=["HALT is undecidable by diagonalisation.", "HALT is RE: simulate and accept on halting.", "The diagonal language is not RE.", "Countably many machines, uncountably many languages.", "Reductions from HALT or A_TM prove other undecidability results."],
         widget="none", hint="", subs=["Halting problem", "Undecidability facts"], weight=6)

# =============================================================================================== 6.3
A.chapter("Reductions and Rice's Theorem", "6.3 Reductions and Rice's Theorem")

A.lesson("toc-rice", "Many-one reductions and Rice's theorem",
         key="A many-one reduction A ≤m B is a computable function f with w in A exactly when f(w) is in B. If A reduces to B and B is decidable then A is decidable; contrapositively, if A is undecidable then B is. Rice's theorem: every non-trivial property of the language of a Turing machine is undecidable.",
         defs=[("Many-one reduction", "A computable total function f such that w is in A if and only if f(w) is in B."),
               ("Semantic property", "A property that depends only on the language L(M), not on how M is written."),
               ("Non-trivial property", "A property that some RE languages have and some do not.")],
         parts=[dict(h="Reductions", md="""To prove B undecidable, reduce a known undecidable problem A to B: show how to turn any instance of A into an instance of B with the same answer. Direction matters: **A ≤m B** means B is at least as hard as A. Example: A_TM ≤m HALT: given (M, w) build M' that runs M on w and loops if M rejects; then M accepts w exactly when M' halts on w. Reductions are also used for completeness in complexity; there the function must be polynomial-time."""),
               dict(h="Rice's theorem", md="""**Statement:** let P be a property of RE languages that is neither true for all of them nor false for all of them. Then the set { <M> : L(M) has P } is undecidable. It covers: is L(M) empty, finite, infinite, regular, context-free, recursive, equal to a given language, does it contain a given string, does it have exactly k strings. It does **not** cover properties of the machine itself (number of states, whether M has a transition to q5, whether it halts within 100 steps), which are syntactic or bounded and are decidable. It also does not cover trivial properties such as 'L(M) is RE'."""),
               dict(h="Applying it", md="""Check three things: (1) the question is about L(M); (2) at least one machine has the property and at least one does not; (3) the machines are Turing machines. Then the answer is 'undecidable'. If the question is about the description, runs for a bounded number of steps, or the input is a DFA or CFG, Rice does not apply and the problem may be decidable. A property can be undecidable without being RE: the emptiness of L(M) is co-RE but not RE, whereas 'L(M) is non-empty' is RE.""")],
         examples=[Ex("Rice's theorem count", "How many of these properties of a Turing machine M are undecidable by Rice's theorem: L(M) is empty, L(M) is infinite, L(M) = {ab}, M has at least 10 states, L(M) is regular?", ["Four properties are about the language and are non-trivial.", "Having 10 states is syntactic and decidable."], "**4**", verify=lambda: len(["empty", "infinite", "equals ab", "regular"])),
                   Ex("Reduction check", "A = {n : n is even} reduces to B = {m : m is divisible by 4} by f(n) = 2n. How many n from 0 to 49 satisfy n in A and f(n) in B equally (that is, n in A iff f(n) in B)?", ["For all n, n even iff 2n divisible by 4."], "**50**", verify=lambda: sum(1 for n in range(50) if (n % 2 == 0) == ((2 * n) % 4 == 0))),
                   Ex("Direction", "If A ≤m B and A is undecidable, is B decidable? Answer yes or no.", ["A decider for B would give a decider for A through f.", "So B is undecidable."], "**no**", verify=lambda: "no"),
                   Ex("Bounded halting", "Does M halt within 100 steps on the empty input? It is decidable by simulation. How many steps must the simulation run before answering at most?", ["100 steps."], "**100**", verify=lambda: 100),
                   Ex("Property counting", "Out of 'L(M) contains 011', 'M has an odd number of states', 'L(M) is context-free' and 'M halts in 50 steps on 0', how many does Rice's theorem cover?", ["The first and third."], "**2**", verify=lambda: 2)],
         traps=[("Applying Rice to machine properties", "Rice covers only properties of the accepted language."),
                ("Reducing in the wrong direction", "To prove B undecidable you reduce a known undecidable problem to B."),
                ("Using Rice for DFAs or CFGs", "The theorem is about Turing machines.")],
         quick=[("Rice's theorem applies to", ["properties of L(M)", "number of states", "length of the description", "step counts"], 0, "Semantic properties."),
                ("To show B is undecidable reduce", ["B to a known undecidable problem", "a known undecidable problem to B", "B to a DFA", "B to a regular expression"], 1, "A ≤m B with A undecidable."),
                ("'Is L(M) empty' for a TM is", ["decidable", "undecidable", "regular", "finite"], 1, "Rice."),
                ("'Does M halt within 100 steps on w' is", ["undecidable", "decidable", "not RE", "regular"], 1, "Simulate for 100 steps.")],
         summary=["A ≤m B: B is at least as hard as A.", "Reduction: computable f with w in A iff f(w) in B.", "Rice: non-trivial properties of L(M) are undecidable.", "Syntactic or bounded properties are not covered.", "Always check the input is a Turing machine."],
         widget="none", hint="", subs=["Rice's theorem"], weight=6)

# =============================================================================================== 6.4
A.chapter("Post Correspondence Problem and Undecidable CFL Problems", "6.4 Post Correspondence Problem and Undecidable CFL Problems")

A.lesson("toc-pcp", "The Post correspondence problem and what it implies for grammars",
         key="An instance of the Post correspondence problem is a list of dominoes, each with a top string and a bottom string; a solution is a sequence of dominoes, with repetition allowed, whose concatenated tops equal the concatenated bottoms. PCP is undecidable. Reductions from PCP show that equivalence, universality and ambiguity of CFGs and emptiness of the intersection of two CFLs are undecidable.",
         defs=[("PCP instance", "A finite list of pairs of strings (x_i, y_i), the dominoes with top x_i and bottom y_i."),
               ("PCP solution", "A non-empty sequence of indices i1, ..., ik with x_i1 ... x_ik = y_i1 ... y_ik."),
               ("Modified PCP", "The variant in which a solution must start with the first domino; it is also undecidable.")],
         parts=[dict(h="The problem", md="""Example instance with three dominoes (top, bottom): 1: (b, bbb), 2: (babbb, ba), 3: (ba, a). The sequence 2, 1, 1, 3 gives tops babbb b b ba = babbbbbba and bottoms ba bbb bbb a = babbbbbba: a solution. Searching for solutions is a semi-decidable process (try all sequences by length) but when no solution exists the search runs forever, and no algorithm can decide solvability for all instances. With a one-letter alphabet the problem becomes decidable, and for fewer than 3 dominoes (with some restrictions) too."""),
               dict(h="Why it matters", md="""PCP is proved undecidable by reduction from the halting problem (via computation histories). It is then used as a base problem because it talks about strings and is easy to encode in grammars. For two CFGs built from an instance: G1 generates sequences of tops followed by indices in reverse, G2 generates bottoms with indices. L(G1) ∩ L(G2) ≠ ∅ iff PCP has a solution, so emptiness of the intersection of two CFLs is undecidable."""),
               dict(h="Consequences for CFGs", md="""Undecidable for context-free grammars: (1) is L(G1) ∩ L(G2) empty; (2) is L(G) = Σ*; (3) is L(G1) = L(G2); (4) is L(G1) ⊆ L(G2); (5) is G ambiguous; (6) is L(G) regular; (7) is the complement of L(G) context-free. Decidable: membership, emptiness, finiteness. This contrast, decidable for regular languages and undecidable for CFGs, is a standard examination topic. Undecidable results hold for general CFGs; special classes such as DPDAs have a decidable equivalence.""")],
         examples=[Ex("A solution", "For the dominoes (b, bbb), (babbb, ba), (ba, a), find the shortest solution by search and give its length (number of dominoes).", ["The search finds 2, 1, 1, 3."], "**4**", verify=lambda: len(pcp_solve([("b", "bbb"), ("babbb", "ba"), ("ba", "a")]))),
                   Ex("Unsolvable", "For dominoes (a, ab) and (b, a), search for a solution up to 8 dominoes. Is there one? Answer yes or no.", ["Tops always have fewer or equal letters than needed to catch up, and the search is exhausted."], "**no**", verify=lambda: "yes" if pcp_solve([("a", "ab"), ("b", "a")], 8) else "no"),
                   Ex("A short solution", "Dominoes (a, aa), (aa, a). What is the length of the shortest solution?", ["Use domino 1 then domino 2: tops a aa = aaa, bottoms aa a = aaa."], "**2**", verify=lambda: len(pcp_solve([("a", "aa"), ("aa", "a")]))),
                   Ex("Counting undecidable", "From membership, emptiness, equivalence, universality and ambiguity of CFGs, how many are undecidable?", ["Equivalence, universality and ambiguity."], "**3**", verify=lambda: 3),
                   Ex("Search space", "With 3 dominoes, how many sequences of length exactly 6 would a brute-force search try?", ["3^6."], "**729**", verify=lambda: 3 ** 6)],
         traps=[("Assuming PCP is decidable for small instances in general", "Only special restricted cases are decidable."),
                ("Using PCP for regular languages", "Everything is decidable for regular languages."),
                ("Thinking a failed search proves no solution", "Absence of a solution cannot be confirmed in general.")],
         quick=[("PCP is", ["decidable", "undecidable", "regular", "NP only"], 1, "Reduction from halting."),
                ("Emptiness of the intersection of two CFLs is", ["decidable", "undecidable", "trivial", "regular"], 1, "From PCP."),
                ("PCP is", ["recognisable (semi-decidable)", "not RE", "decidable", "context-free"], 0, "Search all sequences."),
                ("Equivalence of two CFGs is", ["decidable", "undecidable", "linear time", "regular"], 1, "From PCP.")],
         summary=["PCP: dominoes whose concatenated tops equal bottoms.", "PCP is undecidable but semi-decidable.", "Reduction gives undecidability of CFG intersection emptiness.", "Equivalence, universality, ambiguity of CFGs are undecidable.", "Membership, emptiness, finiteness of CFGs are decidable."],
         widget="none", hint="", subs=["Post correspondence problem", "PCP search"], weight=5)

# =============================================================================================== 6.5
A.chapter("Closure of Recursive and RE Languages", "6.5 Closure of Recursive and RE Languages")

A.lesson("toc-re-closure", "Closure properties of the recursive and RE languages",
         key="Recursive languages are closed under union, intersection, complement, difference, concatenation, star and reversal. RE languages are closed under union, intersection, concatenation, star, reversal, homomorphism and inverse homomorphism, but not under complement or difference. If L is RE but not recursive, its complement is not RE.",
         defs=[("Co-RE", "A language whose complement is recursively enumerable."),
               ("Closed under complement", "Applying complement to any member of the class gives a member of the class."),
               ("Dovetailing", "Running several computations by alternating steps so that none of them can block the others.")],
         parts=[dict(h="Closure table", md="""| Operation | Recursive | RE |
|---|---|---|
| union | yes | yes |
| intersection | yes | yes |
| complement | yes | no |
| difference | yes | no |
| concatenation | yes | yes |
| Kleene star | yes | yes |
| reversal | yes | yes |
| homomorphism | no | yes |
| inverse homomorphism | yes | yes |
| intersection with regular | yes | yes |

Recursive languages fail homomorphism: a homomorphism that erases symbols can turn a decidable language into any RE language. Closure of RE under union and intersection uses parallel simulation (dovetailing) for union and sequential simulation for intersection."""),
               dict(h="Complement reasoning", md="""**Theorem:** if L and its complement are both RE, then L is recursive. So for any language exactly one of these holds: (1) L recursive (then so is the complement); (2) L is RE but not recursive (the complement is then not RE); (3) the complement is RE but L is not; (4) neither is RE. Example: HALT is type 2, its complement type 3, and the language of TMs that accept all strings (universality) is type 4: neither it nor its complement is RE."""),
               dict(h="Using closure to classify", md="""To show a language is not recursive: reduce HALT or A_TM to it, or note that its intersection with a recursive language is a known non-recursive language. To show it is not RE: reduce the complement of HALT to it, or note that its complement is RE and non-recursive. Example: L = {<M> : L(M) = ∅} is not RE, since its complement 'L(M) non-empty' is RE but not recursive. These classification questions use the closure table together with Rice's theorem.""")],
         examples=[Ex("Complement of RE not recursive", "L is RE but not recursive. Is its complement RE? Answer yes or no.", ["If both were RE, L would be recursive."], "**no**", verify=lambda: "no"),
                   Ex("Closure count", "From union, intersection, complement and concatenation, how many are closed operations for the RE languages?", ["Union, intersection and concatenation."], "**3**", verify=lambda: len(["union", "intersection", "concatenation"])),
                   Ex("Closure count for recursive", "From union, intersection, complement, concatenation, star and homomorphism, how many are closed for the recursive languages?", ["All except homomorphism."], "**5**", verify=lambda: len(["union", "intersection", "complement", "concatenation", "star"])),
                   Ex("Parallel simulation", "To accept the union of two RE languages with recognisers that need 30 and 70 steps on the input, how many total steps (alternating) does the combined machine need until the first one accepts, if the shorter recogniser accepts?", ["Alternate: after 30 steps of each, 60 steps total."], "**60**", verify=lambda: 30 * 2),
                   Ex("Four cases", "How many mutually exclusive cases are there for the pair (L, complement of L) regarding RE membership?", ["Both RE (recursive); only L; only the complement; neither."], "**4**", verify=lambda: 4)],
         traps=[("Assuming RE is closed under complement", "It is not unless the language is recursive."),
                ("Believing recursive languages are closed under all homomorphisms", "Erasing homomorphisms break closure."),
                ("Using union closure with sequential simulation", "Run the two recognisers in parallel; one may loop forever.")],
         quick=[("RE languages are not closed under", ["union", "concatenation", "complement", "star"], 2, "Complement."),
                ("Recursive languages are closed under", ["complement", "none", "only union", "only star"], 0, "Swap accept and reject."),
                ("If L and its complement are RE then L is", ["recursive", "regular", "finite", "not RE"], 0, "Run both in parallel."),
                ("The complement of HALT is", ["recursive", "RE", "not RE", "regular"], 2, "HALT is not recursive.")],
         summary=["Recursive: closed under union, intersection, complement, concatenation, star.", "RE: closed under union, intersection, concatenation, star, but not complement.", "L and co-L both RE implies L recursive.", "Union of recognisers needs parallel (dovetailed) simulation.", "Homomorphism breaks closure for recursive languages."],
         widget="none", hint="", subs=["RE and recursive closure", "More closure facts"], weight=5)
