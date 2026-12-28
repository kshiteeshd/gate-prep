"""Theory of Computation · Module 2: Regular Languages (chapters 6-10)."""
import itertools
import math
import re

from content.toc_util import DFA, mod_dfa, rx, rx_accepts, rx_count
from learn import Ex
from learn.author import Author

A = Author("TOC")
A.section("2. Regular Languages")


def same_lang(r1, r2, alpha="01", n=8):
    return all(rx_accepts(r1, "".join(w)) == rx_accepts(r2, "".join(w)) for k in range(n + 1) for w in itertools.product(alpha, repeat=k))


# =============================================================================================== 2.1
A.chapter("Regular Expressions", "2.1 Regular Expressions")

A.lesson("toc-regex", "Regular expressions: syntax, language and identities",
         key="A regular expression is built from ∅, ε and symbols using union (+), concatenation and star (*). Star binds tightest, then concatenation, then union. L(R) is the set of strings the expression describes. Many expressions describe the same language, so equivalence is tested through identities or automata, and counting questions reduce to enumerating strings of a given length.",
         defs=[("Regular expression", "An expression over Σ built from ∅, ε and the symbols of Σ with union, concatenation and Kleene star."),
               ("Union", "R1 + R2 describes the strings that belong to L(R1) or L(R2)."),
               ("Equivalent expressions", "Two regular expressions with the same language.")],
         parts=[dict(h="Meaning and precedence", md="""| Expression | Language |
|---|---|
| ∅ | no string |
| ε | only the empty string |
| a | the single string a |
| R + S | union |
| RS | concatenation |
| R* | zero or more repetitions of strings of R |

Precedence is star, then concatenation, then union, so 0 + 10* means 0 or 1 followed by any number of 0s. Parentheses override. R+ means RR*. In GATE the symbol + is union, so read each question's convention first."""),
               dict(h="Useful identities", md="""Hold these as rules: R + R = R; R + ∅ = R; R∅ = ∅; Rε = R; ∅* = ε; ε* = ε; (R*)* = R*; R*R* = R*; RR* = R*R; (R + S)* = (R*S*)* = (R* + S*)*; R(SR)* = (RS)*R. They let you simplify an expression and prove equivalence. Note that (R + S)* is different from R* + S*, which contains only strings made entirely from R or entirely from S, and S*R* differs from R*S*."""),
               dict(h="Describing languages", md="""Common patterns over {0, 1}: strings with at least one 1: (0+1)*1(0+1)*; ending in 01: (0+1)*01; even number of 0s: 1*(01*01*)*; containing 00: (0+1)*00(0+1)*; no two consecutive 1s: (0+10)*(1+ε); length divisible by 3: ((0+1)(0+1)(0+1))*. For a count of strings of length n, enumerate or use the matching DFA. The shortest string in a language is found by trying the star-free skeleton with every star taken zero times.""")],
         examples=[Ex("Counting", "How many strings of length 5 belong to (0+1)*00(0+1)*, strings with the substring 00?", ["Total 32 strings; subtract those with no 00 (13).", "32 - 13 = 19."], "**19**", verify=lambda: rx_count("(0+1)*00(0+1)*", 5)),
                   Ex("Shortest string", "What is the length of the shortest string in 1(0+1)*0 + 0*11?", ["First part needs 1 and a final 0 so at least length 2; second part needs 11.", "Shortest has length 2."], "**2**", verify=lambda: min(len(w) for k in range(5) for w in map("".join, itertools.product("01", repeat=k)) if rx_accepts("1(0+1)*0+0*11", w))),
                   Ex("Equivalence", "Are (0+1)* and (0*1*)* equivalent? Answer yes or no.", ["Both generate all strings over {0, 1}.", "Checking every string up to length 8 agrees."], "**yes**", verify=lambda: "yes" if same_lang("(0+1)*", "(0*1*)*") else "no"),
                   Ex("Non-equivalence", "Are (0+1)* and 0*+1* equivalent? Answer yes or no.", ["The second excludes 01."], "**no**", verify=lambda: "yes" if same_lang("(0+1)*", "0*+1*") else "no"),
                   Ex("Counting a structured language", "How many strings of length 6 belong to 0*10*10*, strings with exactly two 1s?", ["Choose 2 positions out of 6: C(6, 2) = 15."], "**15**", verify=lambda: rx_count("0*10*10*", 6))],
         traps=[("Reading + as one-or-more", "In GATE regular expressions + is union unless the question defines it otherwise."),
                ("Treating (R + S)* as R* + S*", "The first allows mixing R and S strings; the second does not."),
                ("Assuming ∅* = ∅", "∅* = {ε}.")],
         quick=[("Which binds tightest", ["union", "concatenation", "star", "all equal"], 2, "Star first."),
                ("R + R equals", ["R", "RR", "R*", "∅"], 0, "Union is idempotent."),
                ("(R*)* equals", ["R", "R*", "R+", "ε"], 1, "Star is idempotent."),
                ("(0+1)* describes", ["all strings over {0, 1}", "only 01", "no string", "only 0s"], 0, "Any mix repeated.")],
         summary=["Operations: union, concatenation, star; star binds tightest.", "∅* = ε and Rε = R, R∅ = ∅.", "(R + S)* = (R*S*)* differs from R* + S*.", "Count strings by enumeration or by a matching DFA.", "Equivalence can be tested by identities or automata."],
         widget="automata", hint="", subs=["Regular expressions", "RE identities"], weight=5)

# =============================================================================================== 2.2
A.chapter("Regular Expressions and Finite Automata", "2.2 Regular Expressions and Finite Automata")

A.lesson("toc-re-fa", "Converting between regular expressions and finite automata",
         key="Every regular expression has an equivalent NFA with ε-moves by Thompson's construction, which gives at most 2 states per symbol or operator. A finite automaton converts back to an expression by state elimination or by solving equations with Arden's theorem: if R = Q + RP and ε is not in P, then R = QP*.",
         defs=[("Thompson construction", "A recursive method that builds an ε-NFA with one start and one accepting state from a regular expression."),
               ("Arden's theorem", "If P does not contain ε, the equation R = Q + RP has the unique solution R = QP*."),
               ("State elimination", "A method that removes the states of a generalised automaton one by one, relabelling edges with regular expressions, until one edge remains.")],
         parts=[dict(h="From expression to automaton", md="""Build NFAs bottom-up: a symbol a gives two states joined by an a-edge; **union** adds a new start and new accept with ε-moves; **concatenation** links the first accept to the second start by ε; **star** adds a new start and accept with ε-edges allowing zero or many repeats. The resulting NFA has at most 2(n + something) states where n counts symbols and operators; a common bound is 2 x (number of symbols). Removing ε-moves and determinising then gives a DFA."""),
               dict(h="From automaton to expression", md="""**State elimination.** Add a new start and a new accept state, then delete the other states one at a time: for a deleted state q with in-edge p to q labelled R1, self-loop S, out-edge q to r labelled R2, add the edge p to r labelled R1 S* R2 (union it with any existing edge). **Arden's method.** Write one equation per state, X_i = sum of (symbol) X_j + (ε if accepting), solve from the last using R = Q + RP implies R = QP*, and substitute back. The final answer is the equation of the start state."""),
               dict(h="Checking the answer", md="""Different methods give different but equivalent expressions. To check, test short strings, or compare minimal DFAs. For the DFA of 'even number of 0s' with states E and O: E = ε + 1E + 0O, O = 0E + 1O. Solve O = 1*0E (Arden), E = ε + 1E + 01*0E, so E = (1 + 01*0)*. Check: strings 0, 1, 00, 11, 010 behave correctly. For the language L(M) of a DFA with n states, the shortest accepted string has length at most n - 1.""")],
         examples=[Ex("Arden's result", "For the DFA with E (start, accepting) and O where 1 loops on both states and 0 switches, the expression for 'even number of 0s' is (1 + 01*0)*. Does it accept 0110 (two zeros)? Answer yes or no.", ["Count zeros: two, which is even.", "The expression matches 0, then 11 as the 1* part, then the second 0."], "**yes**", verify=lambda: "yes" if rx_accepts("(1+01*0)*", "0110") else "no"),
                   Ex("Equivalence of two answers", "Are 1*(01*01*)* and (1+01*0)* equivalent as expressions for 'even number of 0s'? Answer yes or no.", ["Both describe an even number of 0s.", "Brute force on all strings up to length 8 agrees."], "**yes**", verify=lambda: "yes" if same_lang("1*(01*01*)*", "(1+01*0)*") else "no"),
                   Ex("NFA size", "A regular expression has 7 symbols and uses union, concatenation and star. The Thompson construction yields at most how many states if each symbol contributes 2 states and each union or star adds 2 more, with 3 operators of union/star? (use 2 x 7 + 2 x 3)", ["14 states for the symbols.", "6 more for the operators.", "Total 20."], "**20**", verify=lambda: 2 * 7 + 2 * 3),
                   Ex("Shortest accepted string", "A DFA has 5 states and accepts a non-empty language. What is the largest possible length of the shortest accepted string?", ["The shortest accepted path visits each state at most once.", "At most 4 transitions."], "**4**", verify=lambda: 5 - 1),
                   Ex("Union of languages", "The expression 0*1 + 1*0 over strings of length at most 3: how many distinct strings does it contain?", ["From 0*1: 1, 01, 001.", "From 1*0: 0, 10, 110.", "All six are distinct."], "**6**", verify=lambda: sum(1 for k in range(4) for w in map("".join, itertools.product("01", repeat=k)) if rx_accepts("0*1+1*0", w)))],
         traps=[("Applying Arden's theorem when ε is in P", "The solution is unique only when P does not contain ε."),
                ("Forgetting the self-loop in state elimination", "The loop becomes S* between the in and out labels."),
                ("Expecting one unique expression", "Many equivalent expressions exist; compare languages, not text.")],
         quick=[("Arden's theorem solves", ["R = Q + RP", "R = QP", "R = P*", "R = Q*"], 0, "Gives R = QP*."),
                ("Thompson's construction yields", ["a DFA", "an ε-NFA", "a PDA", "a Turing machine"], 1, "With ε-moves."),
                ("State elimination replaces a removed state with", ["nothing", "a new alphabet", "edges labelled R1 S* R2", "a dead state"], 2, "In, loop, out."),
                ("The shortest accepted string of a DFA with n states has length at most", ["n - 1", "n", "2n", "2^n"], 0, "No repeated state on the shortest path.")],
         summary=["Expression to NFA: Thompson's construction.", "Automaton to expression: state elimination or Arden's theorem.", "R = Q + RP with ε not in P gives R = QP*.", "Equivalent expressions can look different.", "Shortest accepted string is shorter than the number of states."],
         widget="automata", hint="", subs=["RE and FA conversion"], weight=6)

# =============================================================================================== 2.3
A.chapter("Regular Grammars and Machines with Output", "2.3 Regular Grammars and Machines with Output")


def mealy(delta, start, w):
    s, out = start, ""
    for c in w:
        s, o = delta[(s, c)]
        out += o
    return out


A.lesson("toc-regular-grammar", "Regular grammars, Moore and Mealy machines",
         key="A right-linear grammar has rules A → aB or A → a, and every regular language has one; a DFA gives one rule per transition plus A → ε for each accepting state. A Moore machine outputs a symbol on each state (length n + 1 for n inputs); a Mealy machine outputs on each transition (length n).",
         defs=[("Right-linear grammar", "A grammar whose rules have the form A → wB or A → w with w a string of terminals and B a variable."),
               ("Moore machine", "A finite automaton with an output symbol attached to every state."),
               ("Mealy machine", "A finite automaton with an output symbol attached to every transition.")],
         parts=[dict(h="Regular grammars", md="""| Type | Rule shapes | Language class |
|---|---|---|
| right-linear | A → aB, A → a, A → ε | regular |
| left-linear | A → Ba, A → a, A → ε | regular |
| mixing left and right rules | any | can be non-regular |

From a DFA, create a variable per state, a rule q → a p for every transition δ(q, a) = p, and q → ε when q is accepting. For a DFA with n states and k symbols this gives n k rules plus one per accepting state. Converting a right-linear grammar to an NFA reverses the idea: variables become states, and a final state is added for terminating rules."""),
               dict(h="Moore and Mealy machines", md="""These are transducers: they compute a function of the input rather than accepting. For an input of length n, a **Moore** machine produces n + 1 outputs (the start state's output comes first), whereas a **Mealy** machine produces exactly n outputs. They are equivalent in power up to the extra initial output. Typical examples: a 1's complement generator (a one-state Mealy machine), a serial adder (two states: carry 0 and carry 1), a pattern detector that outputs 1 when the pattern is complete."""),
               dict(h="Typical questions", md="""Count the outputs of a given input (n for Mealy, n + 1 for Moore), compute the output string by running it, or count the ones in the output. A Mealy machine for 'output 1 whenever the last two inputs are 01' needs 2 or 3 states depending on the design; converting a Mealy machine to Moore can increase the number of states, by up to a factor of the output alphabet size. Remember these machines have no accepting states, only outputs.""")],
         examples=[Ex("Grammar from a DFA", "A DFA has 4 states, alphabet {a, b}, and 2 accepting states. How many productions does the equivalent right-linear grammar have?", ["One per transition: 4 x 2 = 8.", "One ε-rule per accepting state: 2.", "Total 10."], "**10**", verify=lambda: 4 * 2 + 2),
                   Ex("Moore length", "A Moore machine reads an input of length 9. How many output symbols does it produce including the initial one?", ["n + 1."], "**10**", verify=lambda: 9 + 1),
                   Ex("Serial adder", "A Mealy serial adder (LSB first, states carry 0 and carry 1) adds 0110 and 0011 given as pairs of bits. How many 1s are in the output sum 1001 read LSB first?", ["6 + 3 = 9, written 1001; the output has two 1s."], "**2**", verify=lambda: bin(6 + 3).count("1")),
                   Ex("Pattern detector", "A Mealy machine outputs 1 when the last two input bits are 01. For the input 0101101 how many outputs equal 1?", ["Count the occurrences of 01 ending at each position.", "Positions: 01, 01, and 01 near the end: 3."], "**3**", verify=lambda: sum(1 for i in range(1, 7) if "0101101"[i - 1:i + 1] == "01")),
                   Ex("Mealy transducer", "A Mealy machine with the single state s outputs the complement of each input bit. What is the output for 10110?", ["Flip each bit: 01001."], "**01001**", verify=lambda: mealy({("s", "0"): ("s", "1"), ("s", "1"): ("s", "0")}, "s", "10110"))],
         traps=[("Counting the same output length for Moore and Mealy", "Moore gives n + 1, Mealy gives n."),
                ("Mixing left and right linear rules in one grammar", "The result may not be regular."),
                ("Looking for accepting states in a transducer", "Mealy and Moore machines have outputs, not acceptance.")],
         quick=[("A Mealy machine outputs on", ["states", "transitions", "the stack", "the tape"], 1, "Output is on edges."),
                ("A Moore machine for input length n outputs", ["n", "n + 1", "n - 1", "2n"], 1, "Includes the start state output."),
                ("Every regular language has a", ["right-linear grammar", "only left-linear grammar", "no grammar", "context-sensitive grammar only"], 0, "Also a left-linear one."),
                ("A grammar mixing left and right linear rules is", ["always regular", "possibly non-regular", "always finite", "ambiguous"], 1, "The mixture can generate a^n b^n.")],
         summary=["Right- and left-linear grammars generate regular languages.", "DFA to grammar: one rule per transition, ε-rule for accepting states.", "Moore output length n + 1, Mealy n.", "Transducers compute functions with no accepting states.", "Mixed-linear grammars can leave the regular class."],
         widget="grammar", hint="", subs=["Grammars and transducers"], weight=3)

# =============================================================================================== 2.4
A.chapter("Closure Properties of Regular Languages", "2.4 Closure Properties of Regular Languages")


def prod_min(m, k, op):
    d = DFA((0, 0), lambda s, c: ((s[0] + 1) % m, (s[1] + 1) % k), lambda s: (s[0] == 0) == (s[1] == 0) if op == "xor" else ((s[0] == 0) and (s[1] == 0) if op == "and" else (s[0] == 0) or (s[1] == 0)), "a")
    return d.minimize()


A.lesson("toc-regular-closure", "Closure properties of the regular languages",
         key="The regular languages are closed under union, intersection, complement, difference, concatenation, star, reversal, homomorphism, inverse homomorphism, quotient and prefix, suffix and substring closure. They are not closed under infinite union. Closure is proved by construction on automata and used to show non-regularity: if applying an operation to L gives a non-regular result, L is non-regular.",
         defs=[("Closed under an operation", "A class of languages is closed under an operation if applying it to members always yields a member."),
               ("Homomorphism", "A map from symbols to strings extended to strings; applying it to a language replaces every symbol by its image."),
               ("Quotient", "L1 / L2 is the set of strings x such that xy is in L1 for some y in L2.")],
         parts=[dict(h="The table", md="""| Operation | Regular | How |
|---|---|---|
| union, intersection | yes | product automaton |
| complement, difference | yes | swap accepting states of a complete DFA |
| concatenation, star | yes | ε-edges on NFAs |
| reversal | yes | reverse the edges |
| homomorphism | yes | replace labels by strings |
| inverse homomorphism | yes | run the DFA on the image |
| quotient with any language | yes | change the accepting states |
| prefix, suffix, substring | yes | adjust start or accepting states |
| infinite union | no | each singleton is regular, but their union can be any language |"""),
               dict(h="Sizes of constructions", md="""The product automaton for union or intersection of DFAs with m and n states has m x n states. It cannot generally be reduced: when m and n are coprime, 'length divisible by m and by n' needs exactly m x n states. Complement keeps the same size. Reversal can need 2^n states in the worst case. Concatenation and star of NFAs add only a few states, but determinising afterwards is exponential."""),
               dict(h="Using closure to prove non-regularity", md="""Suppose L is regular and some operation with a regular language R gives a known non-regular language: contradiction. Example: L = {w with equal numbers of 0s and 1s}. Intersect with the regular language 0*1* to get {0^n 1^n}, which is not regular, so L is not regular. Similarly, complement or reversal of a non-regular language is non-regular. Remember closure fails for infinite operations and for subsets: a subset of a regular language need not be regular.""")],
         examples=[Ex("Product size", "L1 = strings over {a} with length divisible by 3, and L2 = strings with length divisible by 5. How many states has the minimal DFA for the intersection?", ["Length divisible by 15 needs 15 states."], "**15**", verify=lambda: prod_min(3, 5, "and")),
                   Ex("Union of unary languages", "Minimal DFA states for the union of 'length divisible by 2' and 'length divisible by 3' over {a}?", ["Track length mod 6; states 0, 2, 3, 4 accept, others reject; all six are distinguishable."], "**6**", verify=lambda: prod_min(2, 3, "or")),
                   Ex("Complement", "A minimal complete DFA for L has 8 states. How many states does the minimal DFA for the complement have?", ["Same states, acceptance swapped."], "**8**", verify=lambda: 8),
                   Ex("Reversal blow-up", "A DFA for L has 4 states. What is the maximum number of states of the minimal DFA for the reversal of L?", ["Worst case is exponential: 2^4."], "**16**", verify=lambda: 2 ** 4),
                   Ex("Closure proof", "To show that {w : #0(w) = #1(w)} is not regular, you intersect it with 0*1*. How many strings of length at most 6 does the intersection contain?", ["The strings are 0^n 1^n with n = 0..3.", "That is 4 strings."], "**4**", verify=lambda: sum(1 for k in range(7) for w in map("".join, itertools.product("01", repeat=k)) if re.fullmatch("0*1*", w) and w.count("0") == w.count("1")))],
         traps=[("Claiming regular languages are closed under infinite union", "Every language is the infinite union of its singletons."),
                ("Assuming every subset of a regular language is regular", "Subsets can be arbitrary, for example non-regular subsets of a*."),
                ("Complementing an incomplete DFA", "Complete it first, otherwise missing transitions are lost.")],
         quick=[("Intersection of regular languages is", ["regular", "context-free only", "non-regular", "finite"], 0, "Product automaton."),
                ("Complement preserves the number of states of a", ["complete DFA", "NFA", "PDA", "regex"], 0, "Swap accepting states."),
                ("Reversal can blow up a DFA by up to", ["n", "n^2", "2^n", "n!"], 2, "Exponential in the worst case."),
                ("An infinite union of regular languages is", ["always regular", "not necessarily regular", "always finite", "empty"], 1, "Closure only holds for finite unions.")],
         summary=["Closed under union, intersection, complement, concatenation, star, reversal, homomorphism.", "Product automaton uses m x n states.", "Complement keeps the state count of a complete DFA.", "Not closed under infinite union or subsets.", "Closure plus a known non-regular language proves non-regularity."],
         widget="none", hint="", subs=["Regular closure", "Concepts"], weight=5)

# =============================================================================================== 2.5
A.chapter("Pumping Lemma and Decision Properties of Regular Languages", "2.5 Pumping Lemma and Decision Properties of Regular Languages")

A.lesson("toc-pumping-regular", "The pumping lemma for regular languages and decidable questions",
         key="If L is regular there is a pumping length p such that every string s in L with |s| ≥ p can be written s = xyz with |xy| ≤ p, |y| ≥ 1 and xy^i z in L for all i ≥ 0. It is used only to prove non-regularity by contradiction. Emptiness, finiteness, membership and equivalence are all decidable for regular languages.",
         defs=[("Pumping length", "A constant p, depending on the language, such that long strings in the language can be split and pumped; the number of states of a DFA works."),
               ("Pumping lemma", "A necessary condition for regularity stating that long strings can be pumped within their first p symbols."),
               ("Decision problem", "A yes-or-no question about inputs; it is decidable if an algorithm always halts with the right answer.")],
         parts=[dict(h="Using the lemma", md="""Proof pattern: assume L is regular with pumping length p; choose a string s in L of length at least p (the choice is yours and should be clever); consider **every** split with |xy| ≤ p and |y| ≥ 1; show some i makes xy^i z leave L. For {a^n b^n}: take s = a^p b^p; y lies inside the a-block, so xy^2 z has more a's than b's, which is not in L. For {a^(n^2)}: s = a^(p^2), pump once: the new length p^2 + |y| lies strictly between p^2 and (p + 1)^2, so it is not a square."""),
               dict(h="Limits of the lemma", md="""The lemma gives a **necessary** condition: satisfying it does not prove a language regular. For example {a^i b^j c^k : i = 1 or j = k} can be pumped but is not regular. Always argue about all splits, never one particular y. Another way to show non-regularity is Myhill-Nerode (infinitely many distinguishable strings) or closure properties. Typical non-regular languages: {a^n b^n}, {w w^R}, {a^(2^n)}, {a^p : p prime}, equal numbers of a's and b's."""),
               dict(h="Decision algorithms", md="""For regular languages given as DFAs: **emptiness** - is an accepting state reachable? **Finiteness** - is there a cycle on a path from the start to an accepting state? **Membership** - run the string. **Equivalence** - minimise both and compare, or test the symmetric difference for emptiness. **Universality** - is the complement empty? **Subset** - is L1 intersect complement(L2) empty? All run in polynomial time on DFAs; for NFAs equivalence and universality are PSPACE-complete.""")],
         examples=[Ex("Pumping for a^n b^n", "Take s = a^5 b^5 with p = 5 and a split where |y| = 2 lies in the a-block. How many a's does xy^2 z have, and how many b's?", ["The a-count becomes 5 + 2 = 7, the b-count stays 5.", "Counts differ, so the string is outside L."], "**7 a's and 5 b's**", verify=lambda: "%d a's and %d b's" % (5 + 2, 5)),
                   Ex("Squares", "Language {a^(n^2)}. Take p = 6 and s = a^36. After pumping y once more with 1 ≤ |y| ≤ 6, which lengths could result? Is any of them a perfect square? Answer yes or no.", ["Lengths 37 to 42.", "The next square is 49, so none of them is a square."], "**no**", verify=lambda: "yes" if any(math.isqrt(n) ** 2 == n for n in range(37, 43)) else "no"),
                   Ex("Shortest accepted string", "A DFA has 6 states and accepts some string. What is the maximum length of the shortest accepted string?", ["No state repeats on a shortest path: at most 5 transitions."], "**5**", verify=lambda: 6 - 1),
                   Ex("Finiteness", "A DFA with 4 states accepts a finite language. What is the length of the longest string it can accept?", ["The longest accepted path visits states without cycles: at most 3 transitions."], "**3**", verify=lambda: 4 - 1),
                   Ex("Equivalence test", "Two DFAs have 5 and 7 states. The product automaton for checking equivalence through the symmetric difference has how many states?", ["5 x 7."], "**35**", verify=lambda: 5 * 7)],
         traps=[("Using the lemma to prove a language is regular", "It is only a necessary condition."),
                ("Checking only one split", "The contradiction must hold for every split with |xy| ≤ p and |y| ≥ 1."),
                ("Choosing the string after the split", "The adversary picks the split after your string.")],
         quick=[("The pumping lemma can show a language is", ["regular", "non-regular", "context-free", "decidable"], 1, "Only by contradiction."),
                ("The condition |xy| ≤ p means y is within the", ["last p symbols", "first p symbols", "middle", "whole string"], 1, "Near the start."),
                ("Emptiness of a DFA is decided by", ["running every string", "reachability of an accepting state", "complementing", "pumping"], 1, "Graph search."),
                ("Equivalence of two DFAs is", ["undecidable", "decidable", "only for finite languages", "NP-hard"], 1, "Compare minimal DFAs.")],
         summary=["Pumping lemma: xyz with |xy| ≤ p, |y| ≥ 1, xy^i z in L.", "Prove non-regularity by contradiction on every split.", "It is a necessary condition only.", "Emptiness, finiteness, membership, equivalence are decidable.", "Shortest accepted string has fewer symbols than the DFA has states."],
         widget="automata", hint="", subs=["Pumping lemma and decisions"], weight=6)
