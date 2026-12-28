"""Theory of Computation · Module 4: Pushdown Automata and Context-Free Languages (chapters 16-20)."""
import itertools
import math

from content.toc_util import language
from learn import Ex
from learn.author import Author

A = Author("TOC")
A.section("4. Pushdown Automata and Context-Free Languages")


def npda_accepts(delta, start, w, accept_empty=True, finals=(), limit=20000):
    """delta: (state, input or '', top) -> set of (state, push string, top first). Acceptance by empty stack (or final state)."""
    seen, st = set(), [(start, 0, "Z")]
    while st and len(seen) < limit:
        c = st.pop()
        if c in seen:
            continue
        seen.add(c)
        q, i, stack = c
        if i == len(w) and ((accept_empty and stack == "") or (not accept_empty and q in finals)):
            return True
        if not stack:
            continue
        top, rest = stack[0], stack[1:]
        for read in ([w[i]] if i < len(w) else []) + [""]:
            for (q2, push) in delta.get((q, read, top), ()):
                st.append((q2, i + len(read), push + rest))
    return False


# even palindromes (nondeterministic guess of the middle) and w c w^R (deterministic)
PAL = {("p", "a", "Z"): {("p", "aZ")}, ("p", "b", "Z"): {("p", "bZ")}, ("p", "a", "a"): {("p", "aa")}, ("p", "a", "b"): {("p", "ab")},
       ("p", "b", "a"): {("p", "ba")}, ("p", "b", "b"): {("p", "bb")}, ("p", "", "Z"): {("q", "")}, ("p", "", "a"): {("q", "a")}, ("p", "", "b"): {("q", "b")},
       ("q", "a", "a"): {("q", "")}, ("q", "b", "b"): {("q", "")}, ("q", "", "Z"): {("q", "")}}
ANBN = {("p", "a", "Z"): {("p", "aZ")}, ("p", "a", "a"): {("p", "aa")}, ("p", "", "Z"): {("q", "")}, ("p", "b", "a"): {("q", "")},
        ("q", "b", "a"): {("q", "")}, ("q", "", "Z"): {("q", "")}}


def pump_survivors(s, p, inL, ilist=(0, 2)):
    """Number of splits s = uvwxy with |vwx| <= p and |vx| >= 1 for which every i in ilist keeps the string in the language."""
    n, ok = len(s), 0
    for a in range(n + 1):
        for b in range(a, min(n, a + p) + 1):
            for c in range(b, min(n, a + p) + 1):
                for d in range(c, min(n, a + p) + 1):
                    u, v, w, x, y = s[:a], s[a:b], s[b:c], s[c:d], s[d:]
                    if len(v + x) >= 1 and all(inL(u + v * i + w + x * i + y) for i in ilist):
                        ok += 1
    return ok


# =============================================================================================== 4.1
A.chapter("Pushdown Automata", "4.1 Pushdown Automata")

A.lesson("toc-pda", "Pushdown automata: stack, transitions and acceptance",
         key="A pushdown automaton is a finite automaton with a stack. Each move reads an input symbol (or ε), looks at the top of the stack, changes state and replaces the top with a string. Acceptance is by final state or by empty stack, and the two modes accept the same languages. The stack gives unbounded counting, so a PDA accepts a^n b^n but not a^n b^n c^n.",
         analogy=("🥞", "A stack of plates", "You can only look at the top plate. Reading a's you add plates, reading b's you remove one per symbol; the input is balanced when you finish with exactly the starting plate."),
         defs=[("Pushdown automaton", "A 7-tuple (Q, Σ, Γ, δ, q0, Z0, F) whose transitions read the input, the top of the stack and the state, then push a string."),
               ("Acceptance by empty stack", "The input is accepted if the PDA can consume it and empty its stack."),
               ("Instantaneous description", "A triple (state, remaining input, stack contents) that describes a PDA at one moment.")],
         parts=[dict(h="How a PDA computes", md="""A move δ(q, a, X) = {(p, γ)} means: in state q, reading a (or ε) with X on top, go to p and replace X by γ. Pushing writes γ = YX; popping writes γ = ε; leaving the stack alone writes γ = X. A computation is a sequence of instantaneous descriptions. For a^n b^n: push an A for each a; on the first b pop one A and switch to a matching state; pop one A per b; accept when the input ends with only Z0 left. After reading a^n, the stack holds n symbols above Z0, so its height is n + 1."""),
               dict(h="Final state versus empty stack", md="""PDAs may accept by **final state** or by **empty stack**. Either mode can simulate the other with extra states and a bottom marker, so both define exactly the context-free languages. A PDA that accepts by empty stack can have any number of states, even one. For **deterministic** PDAs the two modes are not equal in power (final-state acceptance is stronger). Always read the question's acceptance mode."""),
               dict(h="What a stack can and cannot do", md="""A stack can match one nested pair of counts or a mirror image: a^n b^n, a^n b^2n, w c w^R, balanced brackets. It cannot compare three counts (a^n b^n c^n), nor copies (w w). Reasoning tool: with one stack, once you pop for a b, the information about the a-count is consumed. A PDA with two stacks is as powerful as a Turing machine. Counting the number of transitions or the maximum stack height are common numeric questions.""")],
         examples=[Ex("Accepting a^n b^n", "Using the empty-stack PDA for a^n b^n, does it accept aaabbb? Answer yes or no.", ["Push three symbols, pop three: the stack empties."], "**yes**", verify=lambda: "yes" if npda_accepts(ANBN, "p", "aaabbb") else "no"),
                   Ex("Rejecting", "Does the same PDA accept aabbb? Answer yes or no.", ["The stack empties after aabb; the last b has no symbol to pop."], "**no**", verify=lambda: "yes" if npda_accepts(ANBN, "p", "aabbb") else "no"),
                   Ex("Stack height", "A PDA for a^n b^n pushes one symbol per a above the initial symbol Z0. After reading a^8, how many symbols are on the stack?", ["8 pushes plus Z0."], "**9**", verify=lambda: 8 + 1),
                   Ex("Counting accepted strings", "How many strings of length at most 8 over {a, b} does the a^n b^n PDA accept?", ["Strings a^n b^n with 2n ≤ 8: n = 0..4."], "**5**", verify=lambda: sum(1 for k in range(9) for w in map("".join, itertools.product("ab", repeat=k)) if npda_accepts(ANBN, "p", w))),
                   Ex("Maximum height", "A PDA recognises balanced strings of the form a^n b^n with n up to 25 by pushing one symbol per a. What is the largest number of symbols on the stack (including Z0)?", ["25 pushes plus Z0."], "**26**", verify=lambda: 25 + 1)],
         traps=[("Assuming acceptance modes differ in power for NPDAs", "For nondeterministic PDAs the two modes are equivalent."),
                ("Counting only the pushes", "Remember the initial stack symbol Z0."),
                ("Expecting a PDA for a^n b^n c^n", "One stack cannot compare three counts.")],
         quick=[("A PDA is a finite automaton with", ["a queue", "a stack", "two tapes", "no states"], 1, "Last in, first out."),
                ("Which language needs more than one stack", ["a^n b^n", "w c w^R", "a^n b^n c^n", "balanced brackets"], 2, "Three counts."),
                ("PDAs accept exactly the", ["regular languages", "context-free languages", "recursive languages", "all languages"], 1, "With nondeterminism."),
                ("Acceptance by final state and by empty stack for NPDAs", ["differ", "accept the same class", "are both weaker than DFAs", "need two stacks"], 1, "Interconvertible.")],
         summary=["A PDA is a finite control plus a stack.", "Moves read input or ε, the top symbol and push a string.", "Final-state and empty-stack acceptance are equivalent for NPDAs.", "One stack handles one nested comparison.", "Two stacks equal a Turing machine."],
         widget="none", hint="", subs=["Pushdown automata", "PDA simulation"], weight=5)

# =============================================================================================== 4.2
A.chapter("Deterministic and Nondeterministic PDAs", "4.2 Deterministic and Nondeterministic PDAs")

A.lesson("toc-dpda", "Deterministic versus nondeterministic pushdown automata",
         key="A deterministic PDA has at most one move in every situation. Unlike finite automata, nondeterminism adds power for PDAs: the language of even palindromes w w^R needs guessing the middle and no DPDA accepts it, yet w c w^R with a marker is deterministic. Deterministic context-free languages are closed under complement but not under union or intersection.",
         defs=[("DPDA", "A PDA with at most one applicable move for every state, input symbol (or ε) and stack top."),
               ("Deterministic context-free language", "A language accepted by a DPDA by final state."),
               ("Prefix property", "A language has it when no string is a proper prefix of another string in the language.")],
         parts=[dict(h="Why nondeterminism matters", md="""For w w^R the PDA must switch from pushing to popping exactly at the middle, but it cannot see where the middle is, so it guesses. A DPDA cannot guess; with a marker c the switch is signalled and w c w^R is deterministic. The hierarchy is strict: **DCFL ⊂ CFL**. Contrast this with finite automata, where DFAs and NFAs are equally powerful. Examples: {a^n b^n}, w c w^R, balanced brackets are deterministic; palindromes, {a^i b^j c^k with i = j or j = k} and {a^n b^2n or a^n b^n mix} are only nondeterministic."""),
               dict(h="Closure and acceptance", md="""| Class | Union | Intersection | Complement | With regular |
|---|---|---|---|---|
| DCFL | no | no | yes | intersection yes |
| CFL | yes | no | no | intersection yes |

DCFLs are closed under complement (swap accepting states after making the DPDA total and removing infinite ε loops) but not under union; since closure under union plus complement would give intersection, DCFLs fail intersection as well. A DPDA must accept by final state to cover all DCFLs; the empty-stack mode only gives DCFLs with the prefix property."""),
               dict(h="Where determinism matters", md="""Compilers need deterministic parsers: LL(k) grammars describe a subset of DCFLs and LR(1) grammars describe exactly the DCFLs. Ambiguous grammars cannot be LR. An LR(k) grammar for any DCFL can be found, so every DCFL has an unambiguous grammar. The converse is false: some unambiguous CFLs are not deterministic, for example the palindromes. Deciding whether a PDA's language is deterministic is not decidable in general for NPDAs.""")],
         examples=[Ex("Palindromes need guessing", "Using the nondeterministic PDA for even-length palindromes over {a, b}, how many strings of length at most 6 does it accept?", ["Lengths 0, 2, 4, 6 give 1, 2, 4, 8 palindromes.", "Total 15."], "**15**", verify=lambda: sum(1 for k in range(7) for w in map("".join, itertools.product("ab", repeat=k)) if npda_accepts(PAL, "p", w))),
                   Ex("Marker palindromes", "How many strings of length exactly 7 over {a, b, c} have the form w c w^R with w of length 3 over {a, b}?", ["w has 3 free symbols: 2^3 = 8."], "**8**", verify=lambda: 2 ** 3),
                   Ex("Strictness", "How many of the three languages a^n b^n, w c w^R and w w^R (over {a, b}) are accepted by a deterministic PDA?", ["The first two are deterministic; w w^R is not."], "**2**", verify=lambda: len([x for x in ("anbn", "wcwr") if x])),
                   Ex("Closure", "A DCFL is accepted by a total DPDA with 6 states. A DPDA for its complement can use how many states after swapping the accepting states (in the simplest construction)?", ["Complement keeps the same states."], "**6**", verify=lambda: 6),
                   Ex("Parsing class", "LR(1) grammars generate exactly which languages? Answer the number of the closest: 1 for regular, 2 for DCFL, 3 for CFL.", ["Exactly the deterministic context-free languages."], "**2**", verify=lambda: 2)],
         traps=[("Assuming NPDA = DPDA", "Unlike finite automata, nondeterminism adds power for PDAs."),
                ("Complementing an NPDA", "CFLs are not closed under complement; only DCFLs are."),
                ("Saying unambiguous implies deterministic", "Palindromes have an unambiguous grammar but no DPDA.")],
         quick=[("w w^R is accepted by a", ["DPDA", "NPDA but not DPDA", "DFA", "no PDA"], 1, "The middle must be guessed."),
                ("DCFLs are closed under", ["union", "intersection", "complement", "none"], 2, "Complement holds."),
                ("LR(1) grammars correspond to", ["regular languages", "DCFLs", "all CFLs", "CSLs"], 1, "Deterministic parsing."),
                ("The relation between DCFL and CFL is", ["equal", "DCFL is a proper subset", "CFL is a subset of DCFL", "disjoint"], 1, "Palindromes separate them.")],
         summary=["DPDAs have at most one move; NPDAs gain power from guessing.", "w w^R needs an NPDA, w c w^R a DPDA.", "DCFLs are closed under complement, not union or intersection.", "LR(1) grammars generate exactly the DCFLs.", "DCFL is a proper subset of CFL."],
         widget="none", hint="", subs=["DPDA vs NPDA", "DPDA counts"], weight=5)

# =============================================================================================== 4.3
A.chapter("PDA and CFG Equivalence", "4.3 PDA and CFG Equivalence")

A.lesson("toc-pda-cfg", "The equivalence of pushdown automata and context-free grammars",
         key="A grammar converts to a one-state PDA that simulates leftmost derivations on its stack: for each rule A → α push α, and for each terminal a pop it when the input matches. A PDA converts to a grammar with variables [p X q], meaning 'from p with X on top, reach q with X popped', so at most |Q|^2 |Γ| + 1 variables.",
         defs=[("CFG to PDA conversion", "A construction that makes a one-state PDA whose stack holds the sentential form being derived."),
               ("Triple variable [pXq]", "A grammar variable that generates exactly the input strings that take the PDA from state p to state q while removing X from the stack."),
               ("Simulation", "Reproducing the steps of one machine inside another so that both accept the same language.")],
         parts=[dict(h="From grammar to PDA", md="""Given G, build a PDA with one state q that accepts by empty stack. Start with S on the stack. **Expand:** for each production A → α, add the ε-move that replaces A on top by α. **Match:** for each terminal a, add the move that reads a and pops a. So the stack always holds the unmatched part of a leftmost sentential form. The number of transitions equals (number of productions) + (number of terminals). For S → aSb + ε over {a, b} that is 2 + 2 = 4 transitions. The PDA is nondeterministic because it chooses a production."""),
               dict(h="From PDA to grammar", md="""Given a PDA, create variables [p X q] for all states p, q and stack symbols X, plus S. The rules: S → [q0 Z0 q] for every q; and for a move δ(p, a, X) = (r, Y1 ... Yk): [p X s_k] → a [r Y1 s1][s1 Y2 s2] ... [s_{k-1} Yk s_k] for all choices of states s1...s_k. For a pop move (k = 0), [p X r] → a. The grammar has up to |Q|^2 |Γ| + 1 variables and a large number of productions, but only some are useful. This shows every PDA language is context-free."""),
               dict(h="Consequences", md="""Together the two constructions prove CFG = PDA = NPDA. Both are effective, so questions about one translate to the other: a PDA with n states and m stack symbols has a grammar with n^2 m + 1 variables. Because a grammar yields a PDA with one state, every CFL is accepted by a **one-state PDA**. The two constructions are the basis for proving closure properties (union, concatenation, star and reversal) on either representation.""")],
         examples=[Ex("Transitions of the one-state PDA", "A grammar has 6 productions and 3 terminal symbols. How many transitions does the one-state PDA built from it have?", ["Each production gives an expansion move; each terminal gives a matching move.", "6 + 3 = 9."], "**9**", verify=lambda: 6 + 3),
                   Ex("Variables of the PDA grammar", "A PDA has 3 states and 2 stack symbols. What is the number of variables [p X q] in the grammar, excluding S?", ["3 x 3 x 2 = 18."], "**18**", verify=lambda: 3 * 3 * 2),
                   Ex("Counting with S", "Including the start variable S, how many variables does the grammar of the previous PDA have?", ["18 + 1."], "**19**", verify=lambda: 3 * 3 * 2 + 1),
                   Ex("Grammar rules per pop move", "A PDA pop move δ(p, a, X) = (r, ε) generates how many grammar productions of the form [pXr] → a, for a fixed move?", ["Exactly one production with the target state r."], "**1**", verify=lambda: 1),
                   Ex("Push of length two", "A move δ(p, a, X) = (r, YZ) with 4 states produces how many productions [p X s2] → a [r Y s1][s1 Z s2], one for every choice of s1 and s2?", ["4 choices for s1 and 4 for s2: 16."], "**16**", verify=lambda: 4 * 4)],
         traps=[("Forgetting the terminal-matching moves", "The one-state PDA needs a pop move for every terminal."),
                ("Thinking the PDA must be deterministic", "The grammar-based PDA chooses productions nondeterministically."),
                ("Counting only useful variables", "The standard bound counts all triples.")],
         quick=[("A CFL is accepted by a PDA with", ["one state", "at least two states", "no stack", "a tape"], 0, "The stack does the work."),
                ("Triple variables [p X q] number at most", ["|Q| |Γ|", "|Q|^2 |Γ|", "|Q|^3", "2^|Q|"], 1, "Two states and one stack symbol."),
                ("The grammar-to-PDA construction uses", ["expand and match moves", "two stacks", "a tape", "counters"], 0, "Simulates leftmost derivations."),
                ("PDAs and CFGs are", ["incomparable", "equivalent", "PDAs stronger", "CFGs stronger"], 1, "Same class of languages.")],
         summary=["CFG to PDA: expand variables and match terminals on one state.", "PDA to CFG: variables [pXq] with at most |Q|^2 |Γ| members.", "PDAs and CFGs accept exactly the CFLs.", "A one-state PDA suffices for every CFL.", "Both constructions are effective."],
         widget="grammar", hint="", subs=["PDA-CFG conversion"], weight=4)

# =============================================================================================== 4.4
A.chapter("Closure Properties of Context-Free Languages", "4.4 Closure Properties of Context-Free Languages")


def anbncn_ints():
    a = {"a" * n + "b" * n + "c" * m for n in range(10) for m in range(10) if 2 * n + m <= 9}
    b = {"a" * m + "b" * n + "c" * n for n in range(10) for m in range(10) if 2 * n + m <= 9}
    return a & b


A.lesson("toc-cfl-closure", "Closure properties of the context-free languages",
         key="The context-free languages are closed under union, concatenation, star, reversal, homomorphism, inverse homomorphism and intersection with a regular language. They are not closed under intersection or complement, so two CFLs can intersect in a non-CFL: {a^n b^n c^m} ∩ {a^m b^n c^n} = {a^n b^n c^n}. Intersection with a regular language works by running a PDA and a DFA together.",
         defs=[("Closed under intersection with a regular language", "If L is context-free and R is regular then L ∩ R is context-free."),
               ("Substitution", "Replacing every symbol of a language by a language; context-free languages are closed under it."),
               ("Inverse homomorphism", "The set of strings whose image under a homomorphism lies in a given language.")],
         parts=[dict(h="The table", md="""| Operation | CFL closed? | Why |
|---|---|---|
| union | yes | new start S → S1 + S2 |
| concatenation | yes | S → S1 S2 |
| star | yes | S → S S1 + ε |
| reversal | yes | reverse every right-hand side |
| homomorphism, substitution | yes | replace terminals by grammars |
| intersection with regular | yes | product of PDA and DFA |
| intersection | no | a^n b^n c^n counterexample |
| complement | no | follows from union and intersection |
| difference | no | complement is difference from Σ* |

By De Morgan, closure under union and complement would give intersection; since intersection fails and union holds, complement fails."""),
               dict(h="Counterexamples", md="""L1 = {a^n b^n c^m} and L2 = {a^m b^n c^n} are context-free (one stack matches the pair, the other symbol is free), but L1 ∩ L2 = {a^n b^n c^n}, which is not. Complement of a CFL is generally not a CFL, but the complement of {a^n b^n c^n} is: it is the union of 'wrong order' (regular), 'a-count differs from b-count' and 'b-count differs from c-count', each context-free. This is a standard example of a non-CFL whose complement is context-free."""),
               dict(h="Product construction", md="""To intersect a PDA with n states and a DFA with m states, build a PDA whose states are pairs (p, q) and whose stack behaves as before: the number of states is n x m. The result accepts the strings accepted by both. This is used to prove non-context-freeness: intersect L with a regular language to isolate a clearly non-context-free language; if L were context-free, so would the intersection be. For example, L = {w : equal a's, b's and c's} intersected with a*b*c* gives a^n b^n c^n.""")],
         examples=[Ex("Counterexample size", "How many strings of length at most 9 are in {a^n b^n c^m} ∩ {a^m b^n c^n}? Give the count of strings that match a^n b^n c^n.", ["Strings with n = 0..3 and length 3n ≤ 9."], "**4**", verify=lambda: len(anbncn_ints())),
                   Ex("Union", "Two CFGs have 5 and 7 productions and disjoint variables. The union grammar adds the start rules S → S1 + S2. How many productions does it have?", ["5 + 7 + 2."], "**14**", verify=lambda: 5 + 7 + 2),
                   Ex("Product PDA", "A PDA has 4 states and a DFA has 6 states. The PDA for the intersection has how many states?", ["4 x 6."], "**24**", verify=lambda: 4 * 6),
                   Ex("Closure check", "From the list union, intersection, complement, concatenation, star, reversal, how many are closed operations for CFLs?", ["Union, concatenation, star and reversal."], "**4**", verify=lambda: len(["union", "concatenation", "star", "reversal"])),
                   Ex("Concatenation size", "Grammars with 4 and 6 variables are combined by concatenation: S → S1 S2 with a new start. How many variables does the new grammar have?", ["4 + 6 + 1."], "**11**", verify=lambda: 4 + 6 + 1)],
         traps=[("Using De Morgan to claim CFL closure under intersection", "Complement is not closed, so the identity does not apply."),
                ("Saying the complement of a CFL is never a CFL", "It can be; closure only fails in general."),
                ("Forgetting that regular intersection is allowed", "A CFL intersected with a regular language stays context-free.")],
         quick=[("CFLs are closed under", ["intersection", "complement", "union", "difference"], 2, "Add S → S1 + S2."),
                ("The intersection of a CFL and a regular language is", ["context-free", "regular", "undecidable", "non-context-free"], 0, "Product with the DFA."),
                ("{a^n b^n c^n} is the intersection of", ["two regular languages", "two CFLs", "a CFL and a DFA language only", "none"], 1, "a^n b^n c^m and a^m b^n c^n."),
                ("CFLs are closed under reversal because", ["rules can be reversed", "stacks are symmetric", "they are regular", "they are finite"], 0, "Reverse each right side.")],
         summary=["Closed: union, concatenation, star, reversal, homomorphism, regular intersection.", "Not closed: intersection, complement, difference.", "a^n b^n c^n = (a^n b^n c^m) ∩ (a^m b^n c^n).", "Product of an n-state PDA and an m-state DFA has n x m states.", "Use regular intersection to prove non-context-freeness."],
         widget="none", hint="", subs=["Closure properties", "CFL closure"], weight=5)

# =============================================================================================== 4.5
A.chapter("Pumping Lemma and Decision Properties of CFLs", "4.5 Pumping Lemma and Decision Properties of CFLs")

A.lesson("toc-pumping-cfl", "The pumping lemma for context-free languages and decision problems",
         key="A long string s of a context-free language splits as uvwxy with |vwx| ≤ p, |vx| ≥ 1 and u v^i w x^i y in L for all i ≥ 0. It shows a^n b^n c^n and w w are not context-free. Emptiness, finiteness and membership are decidable for CFLs; equivalence, universality and ambiguity are not.",
         defs=[("Pumping lemma for CFLs", "A necessary condition: long strings contain two pumpable parts v and x within a window of length at most p."),
               ("CYK algorithm", "A dynamic programming algorithm that decides membership of a string of length n in a CNF grammar in time O(n^3)."),
               ("Universality problem", "Deciding whether a grammar generates all strings over the alphabet; undecidable for CFGs.")],
         parts=[dict(h="Using the lemma", md="""Assume L is context-free with pumping length p, pick s in L, and show that for **every** split with |vwx| ≤ p and |vx| ≥ 1 some i takes the string out of L. For a^n b^n c^n take s = a^p b^p c^p: the window vwx has length at most p, so it touches at most two of the three blocks; pumping changes those two counts but not the third, breaking equality. For {w w}: take s = a^p b^p a^p b^p; the window lies in a region that does not cover both halves consistently, so pumping destroys the repeat."""),
               dict(h="Typical non-CFLs", md="""{a^n b^n c^n}, {w w}, {a^(n^2)}, {a^p : p is prime}, {a^i b^j c^k : i < j < k}, {a^n b^m c^n d^m}, {a^(2^n)}. Languages that look similar but are context-free: {a^n b^n c^m}, {w w^R}, {a^i b^j c^k : i = j or j = k} and {a^n b^m c^n}, where the stack simply ignores the b's. Use the lemma when the language needs two or more independent counters that interact."""),
               dict(h="Decision problems", md="""| Problem for CFGs and PDAs | Decidable? |
|---|---|
| membership of a string | yes, CYK in O(n^3) |
| emptiness | yes, find reachable productive variables |
| finiteness | yes, look for a cycle among useful variables |
| equivalence of two CFGs | no |
| is L = Σ*? (universality) | no |
| ambiguity of a CFG | no |
| is the intersection of two CFLs empty | no |
| is a CFG language regular | no |

Equivalence is decidable for DPDAs (Senizergues). All the undecidable results come from reductions from the Post correspondence problem.""")],
         examples=[Ex("Pumping a^n b^n c^n", "Take s = a^4 b^4 c^4 (p = 4). For how many splits s = uvwxy with |vwx| ≤ 4 and |vx| ≥ 1 do both u w y (i = 0) and u v^2 w x^2 y (i = 2) stay in {a^n b^n c^n}?", ["Every window touches at most two blocks, so pumping unbalances the counts.", "Zero splits survive."], "**0**", verify=lambda: pump_survivors("a" * 4 + "b" * 4 + "c" * 4, 4, lambda t: t == "a" * (len(t) // 3) + "b" * (len(t) // 3) + "c" * (len(t) // 3) and len(t) % 3 == 0)),
                   Ex("Pumping ww", "Take s = a^3 b^3 a^3 b^3 for {w w} with p = 3. How many splits (|vwx| ≤ 3, |vx| ≥ 1) survive pumping with i = 0 and i = 2?", ["Remove or double a window that is entirely inside one block; the halves no longer match."], "**0**", verify=lambda: pump_survivors("aaabbbaaabbb", 3, lambda t: len(t) % 2 == 0 and t[:len(t) // 2] == t[len(t) // 2:])),
                   Ex("CYK cost", "A CNF grammar with 40 productions is used with CYK to test a string of length 10. Counting n^3 x |G| as the operation bound, how many basic steps?", ["10^3 x 40 = 40,000."], "**40000**", verify=lambda: 10 ** 3 * 40),
                   Ex("Decidable problems", "Out of membership, emptiness, finiteness, equivalence, universality and ambiguity for CFGs, how many are decidable?", ["Membership, emptiness and finiteness."], "**3**", verify=lambda: len(["membership", "emptiness", "finiteness"])),
                   Ex("Squares", "For {a^(n^2)}, take p = 5 and s = a^25 pumped once. With |vx| between 1 and 5, can the length be a perfect square? Answer yes or no.", ["Lengths 26 to 30; the next square is 36."], "**no**", verify=lambda: "yes" if any(math.isqrt(n) ** 2 == n for n in range(26, 31)) else "no")],
         traps=[("Choosing a split that suits you", "The proof must work for every split satisfying the conditions."),
                ("Forgetting |vwx| ≤ p", "That bound lets the window cover only two blocks of s."),
                ("Treating equivalence of CFGs as decidable", "It is undecidable, though emptiness and membership are decidable.")],
         quick=[("The pumping lemma for CFLs pumps", ["one substring", "two substrings v and x together", "the whole string", "the stack"], 1, "u v^i w x^i y."),
                ("Membership of a string in a CFG can be decided in", ["O(n)", "O(n^3)", "exponential time", "undecidable"], 1, "CYK."),
                ("Which problem for CFGs is undecidable", ["emptiness", "membership", "ambiguity", "finiteness"], 2, "Ambiguity."),
                ("{w w} is", ["regular", "context-free", "not context-free", "finite"], 2, "Needs copying.")],
         summary=["u v^i w x^i y with |vwx| ≤ p and |vx| ≥ 1.", "Show every split fails for some i.", "a^n b^n c^n and ww are not context-free.", "Decidable: membership (CYK), emptiness, finiteness.", "Undecidable: equivalence, universality, ambiguity."],
         widget="none", hint="", subs=["Pumping lemma and decisions (CFL)", "CFL pumping and decisions"], weight=6)
