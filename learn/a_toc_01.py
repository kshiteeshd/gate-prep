"""Theory of Computation · Module 1: Finite Automata (chapters 1-5)."""
import itertools
import re

from content.toc_util import DFA, kmp_dfa, mod_dfa, nfa_accepts, subset_states
from learn import Ex
from learn.author import Author

A = Author("TOC")
A.section("1. Finite Automata")

# =============================================================================================== 1.1
A.chapter("Alphabets, Strings and Languages", "1.1 Alphabets, Strings and Languages")

A.lesson("toc-strings", "Alphabets, strings, languages and the problem of recognition",
         key="An alphabet is a finite set of symbols, a string is a finite sequence of them, and a language is any set of strings over the alphabet. Over an alphabet of k symbols there are k^n strings of length n and Σ* is countably infinite, while the set of all languages is uncountable. Automata are machines that decide membership of a language.",
         analogy=("🔤", "Words and dictionaries", "Letters form words and a dictionary is a set of allowed words. An automaton is a machine that reads a word letter by letter and says yes or no, so it is a membership test for one particular dictionary."),
         defs=[("Alphabet", "A finite, non-empty set of symbols, usually written Σ, such as {0, 1} or {a, b}."),
               ("Language", "Any set of strings over an alphabet Σ; that is, any subset of Σ*."),
               ("Kleene star", "For a language L, L* is the set of all strings formed by concatenating zero or more strings from L; it always contains ε.")],
         parts=[dict(h="Strings and operations", md="""| Notion | Meaning | Example over {a, b} |
|---|---|---|
| ε | the empty string, length 0 | ε |
| len(w) | length of w | len(abba) = 4 |
| concatenation uv | u followed by v | ab . ba = abba |
| w^R | reversal | (abb)^R = bba |
| prefix | initial segment | a, ab are prefixes of abb |
| suffix | final segment | b, bb are suffixes of abb |
| substring | contiguous part | bb is a substring of abba |
| subsequence | symbols in order, gaps allowed | aa is a subsequence of aba |

The empty string is a prefix, suffix and substring of every string. A string of length n has at most n(n + 1)/2 + 1 distinct substrings including ε, and exactly n + 1 prefixes."""),
               dict(h="Counting strings and languages", md="""Over Σ with |Σ| = k there are k^n strings of length exactly n and (k^(n+1) - 1)/(k - 1) strings of length at most n. The set Σ* is infinite but **countable**: list the strings by length, then alphabetically. A language is a subset of Σ*, so there are as many languages as subsets of a countable set; by Cantor's diagonal argument that is **uncountable**. Since there are only countably many machines (each is a finite description), some languages have no machine at all."""),
               dict(h="Operations on languages", md="""Because languages are sets, union, intersection and complement (relative to Σ*) apply. In addition: **concatenation** L1 L2 = { uv : u in L1, v in L2 }; **star** L* = L^0 union L^1 union L^2 ..., with L^0 = {ε}; **plus** L+ = L L*; **reversal** L^R. Two facts: the empty language ∅ differs from {ε}; ∅* = {ε}; and ∅ concatenated with anything is ∅. The size of L1 L2 is at most |L1| x |L2|, with equality only when every product is distinct.""")],
         examples=[Ex("Counting strings", "How many strings of length at most 4 exist over {a, b}, including ε?", ["Sum 2^0 + 2^1 + 2^2 + 2^3 + 2^4.", "1 + 2 + 4 + 8 + 16 = 31."], "**31**", verify=lambda: sum(2 ** i for i in range(5))),
                   Ex("Distinct substrings", "How many distinct substrings, counting ε, does the string abaab have?", ["List all substrings of each length and remove repeats.", "Length 0: 1; length 1: a, b (2); length 2: ab, ba, aa (3); length 3: aba, baa, aab (3); length 4: abaa, baab (2); length 5: 1.", "Total 12."], "**12**", verify=lambda: len({"abaab"[i:j] for i in range(6) for j in range(i, 6)})),
                   Ex("Concatenation", "L1 = {a, ab} and L2 = {b, ba, aa}. How many distinct strings does L1 L2 contain?", ["Form all six products: ab, aba, aaa, abb, abba, abaa.", "All are distinct, so the size is 6."], "**6**", verify=lambda: len({u + v for u in ["a", "ab"] for v in ["b", "ba", "aa"]})),
                   Ex("Concatenation with repeats", "L1 = {a, ab} and L2 = {b, bb}. How many distinct strings does L1 L2 contain?", ["Products: ab, abb, abb, abbb.", "abb appears twice, so 3 distinct strings."], "**3**", verify=lambda: len({u + v for u in ["a", "ab"] for v in ["b", "bb"]})),
                   Ex("Prefixes", "How many prefixes (including ε and the string itself) does a string of length 7 have?", ["One prefix of each length 0 to 7.", "That is 8."], "**8**", verify=lambda: len({"abcdefg"[:i] for i in range(8)}))],
         traps=[("Confusing ∅ with {ε}", "∅ has no strings; {ε} has one string, the empty one."),
                ("Thinking Σ* is uncountable", "Σ* is countable; the set of languages is uncountable."),
                ("Assuming |L1 L2| = |L1| x |L2| always", "Different pairs can give the same string, so the size can be smaller.")],
         quick=[("Number of strings of length 3 over a 3-symbol alphabet", ["9", "27", "6", "81"], 1, "3^3."),
                ("Which set is countable", ["Σ*", "all languages over Σ", "both", "neither"], 0, "Strings can be listed by length."),
                ("∅* equals", ["∅", "{ε}", "Σ*", "undefined"], 1, "Zero copies of anything gives ε."),
                ("A string of length n has how many prefixes including ε", ["n", "n + 1", "n^2", "2^n"], 1, "One of each length 0..n.")],
         summary=["k^n strings of length n over k symbols.", "Σ* is countable; the set of languages is uncountable.", "L* contains ε always; ∅* = {ε}.", "A string of length n has n + 1 prefixes.", "A language is any subset of Σ*; automata decide membership."],
         widget="none", hint="", subs=["Strings and languages", "Concepts"], weight=3)

# =============================================================================================== 1.2
A.chapter("DFA Design", "1.2 DFA Design")


def tab(start, table, acc):
    return DFA(start, lambda s, c: table[(s, c)], lambda s: s in acc)


A.lesson("toc-dfa-design", "Deterministic finite automata: definition, design patterns and counting",
         key="A DFA is a 5-tuple (Q, Σ, δ, q0, F) with exactly one transition per state and symbol. It accepts w if the run from q0 ends in F. Design by deciding what each state remembers: a suffix of the input, a remainder, or a count. A complete DFA over k symbols with n states has k n transitions.",
         analogy=("🚦", "A turnstile with memory", "The machine stands in one state at a time and only remembers what the state encodes. Each input symbol moves it to exactly one next state, so there is never a choice."),
         defs=[("DFA", "A deterministic finite automaton (Q, Σ, δ, q0, F) where δ maps each (state, symbol) pair to exactly one state."),
               ("Dead (trap) state", "A non-accepting state from which every transition returns to itself, used to reject strings that can never be accepted."),
               ("Regular language", "A language accepted by some DFA, equivalently by an NFA or described by a regular expression.")],
         parts=[dict(h="Design patterns", md="""| Language | What a state remembers | States |
|---|---|---|
| ends with pattern p | longest suffix that is a prefix of p | len(p) + 1 |
| contains pattern p | same, plus an absorbing accept state | len(p) + 1 |
| value divisible by k (binary) | remainder mod k | k |
| length divisible by m | length mod m | m |
| no two consecutive 1s | last symbol, plus a dead state | 3 |
| number of a's mod m and b's mod k both 0 | a pair of counters | m x k |

For a binary number read MSB first, appending bit b maps remainder r to (2r + b) mod k. A DFA must be **complete**: add a dead state when a transition would otherwise be missing."""),
               dict(h="Testing and counting", md="""To check a string, follow the transitions. To count accepted strings of length n, keep a vector with one entry per state (the number of strings that reach it) and apply the transitions n times; the answer is the sum over accepting states. For 'no two consecutive 1s' the counts of length n are the Fibonacci numbers 2, 3, 5, 8, 13...

Closure by construction: to get the complement of a complete DFA swap accepting and non-accepting states; for intersection or union run two DFAs in parallel on pairs of states, with m x n states."""),
               dict(h="Typical mistakes", md="""Leaving transitions undefined, forgetting the start state may be accepting (when ε is in the language), swapping the bit order of a number, and confusing 'ends with' with 'contains'. For 'contains' the accepting state is absorbing; for 'ends with' it is not, since later symbols can destroy the match. A DFA for 'ends with 01' has 3 states; for 'contains 01' also 3, but the transitions differ.""")],
         examples=[Ex("Minimal DFA for a suffix", "How many states does the minimal complete DFA over {0,1} for strings ending in 101 have?", ["Track the longest suffix that is a prefix of 101: states for lengths 0, 1, 2, 3.", "That is 4 states."], "**4**", verify=lambda: kmp_dfa("101", "ends").minimize()),
                   Ex("Divisibility", "How many states are in the minimal DFA accepting binary strings (MSB first) divisible by 5?", ["One state per remainder 0 to 4, all distinguishable.", "5 states."], "**5**", verify=lambda: mod_dfa(5).minimize()),
                   Ex("Counting", "How many binary strings of length 6 contain no two consecutive 1s?", ["Track the last symbol with a dead state; apply the transitions six times.", "The counts follow 2, 3, 5, 8, 13, 21."], "**21**", verify=lambda: DFA(0, lambda s, c: 2 if s == 2 else (1 if c == "1" else 0) if s != 1 or c == "0" else 2, lambda s: s != 2).count(6)),
                   Ex("Product automaton", "A DFA must accept strings over {a, b} with an even number of a's and a number of b's divisible by 3. How many states does the minimal DFA have?", ["Pair of counters (a mod 2, b mod 3).", "2 x 3 = 6 states."], "**6**", verify=lambda: DFA((0, 0), lambda s, c: ((s[0] + (c == "a")) % 2, (s[1] + (c == "b")) % 3), lambda s: s == (0, 0), "ab").minimize()),
                   Ex("Transitions", "A complete DFA over {0, 1, 2} has 7 states including a dead state. How many transitions does it have?", ["3 symbols x 7 states."], "**21**", verify=lambda: 3 * 7)],
         traps=[("Forgetting the dead state", "A complete DFA needs a transition for every pair, so impossible prefixes go to a trap state."),
                ("Using the same DFA for 'ends with' and 'contains'", "Contains has an absorbing accepting state; ends-with does not."),
                ("Reading a binary number LSB first", "The remainder update (2r + b) mod k assumes MSB first.")],
         quick=[("A complete DFA over {a, b} with 5 states has how many transitions", ["5", "7", "10", "25"], 2, "|Σ| x |Q|."),
                ("To complement a complete DFA you", ["reverse transitions", "swap accepting and non-accepting states", "add a dead state", "remove ε"], 1, "Complement flips acceptance."),
                ("A product DFA for two DFAs of m and n states has", ["m + n states", "m x n states", "max(m, n) states", "2^(m+n) states"], 1, "Pairs of states."),
                ("A DFA for strings divisible by 7 in binary needs", ["3 states", "7 states", "14 states", "2^7 states"], 1, "One per remainder.")],
         summary=["A DFA has exactly one transition per state and symbol.", "Design by choosing what a state remembers.", "Divisible by k needs k states; ends-with p needs |p| + 1.", "Count accepted strings by iterating the transition matrix.", "Complement: swap F and Q - F on a complete DFA."],
         widget="automata", hint="Run strings through the machine.", subs=["Counting accepted strings", "DFA design"], weight=6)

# =============================================================================================== 1.3
A.chapter("NFA and Epsilon-NFA", "1.3 NFA and Epsilon-NFA")

A.lesson("toc-nfa", "Nondeterministic finite automata and epsilon-moves",
         key="An NFA may have zero, one or several transitions on a symbol and may move on ε without reading input. It accepts w if at least one path from the start consumes w and ends in an accepting state. NFAs are easier to design than DFAs yet accept exactly the regular languages. The ε-closure of a state is every state reachable by ε-moves alone.",
         defs=[("NFA", "A finite automaton in which δ(q, a) is a set of states, possibly empty, so several moves are possible."),
               ("ε-transition", "A move that changes state without consuming an input symbol."),
               ("ε-closure", "The set of states reachable from a given state using only ε-transitions, including the state itself.")],
         parts=[dict(h="Acceptance", md="""An NFA is often pictured as exploring all paths at once. Track the **set of current states**: start with the ε-closure of q0; on symbol a, take every state reachable by one a-move from any current state, then close under ε. The string is accepted if the final set contains an accepting state. A path that dies (no move) simply disappears. This view is exactly what the subset construction turns into a DFA."""),
               dict(h="Why NFAs help", md="""Some languages need far fewer states with nondeterminism. 'The k-th symbol from the end is 1' has an NFA with k + 1 states (guess the position), but every DFA needs 2^k states. Union of two NFAs, concatenation and star need only a few new ε-edges: union adds a new start with ε-moves to both starts; concatenation adds ε from each accepting state of the first to the start of the second; star adds a new start and ε-loops back. These are the Thompson constructions."""),
               dict(h="Counting and limits", md="""NFAs add no computing power: the language class stays regular. But the number of states can differ exponentially: an n-state NFA may need up to 2^n DFA states. Deciding membership in an NFA takes time O(|w| x |Q|^2) by tracking sets. Reversing a language is easy for NFAs (reverse every edge, swap start and accept, add ε-edges), but costs states for DFAs.""")],
         examples=[Ex("Acceptance", "An NFA over {a, b} has states q0, q1, q2, start q0, accepting q2 and moves: q0 on a to {q0, q1}; q0 on b to {q0}; q1 on b to {q2}. Does it accept abab? Answer yes or no.", ["Track sets: {q0}, after a {q0, q1}, after b {q0, q2}, after a {q0, q1}, after b {q0, q2}.", "The last set contains q2: accepted."], "**yes**", verify=lambda: "yes" if nfa_accepts({("q0", "a"): {"q0", "q1"}, ("q0", "b"): {"q0"}, ("q1", "b"): {"q2"}}, "q0", {"q2"}, "abab") else "no"),
                   Ex("Rejection", "For the same NFA, does it accept the string aba? Answer yes or no.", ["Sets: {q0}, {q0, q1}, {q0, q2}, then a from q0 gives {q0, q1}.", "The final set {q0, q1} has no q2."], "**no**", verify=lambda: "yes" if nfa_accepts({("q0", "a"): {"q0", "q1"}, ("q0", "b"): {"q0"}, ("q1", "b"): {"q2"}}, "q0", {"q2"}, "aba") else "no"),
                   Ex("Blow-up", "The language 'the 4th symbol from the end is 1' has an NFA with 5 states. What is the minimum number of states of any DFA for it?", ["A DFA must remember the last 4 symbols.", "2^4 = 16."], "**16**", verify=lambda: len(set(itertools.product("01", repeat=4)))),
                   Ex("ε-closure", "ε-moves: q0 to q1, q1 to q2, q3 to q0. How many states are in the ε-closure of q0?", ["From q0 reach q1, then q2.", "Closure is {q0, q1, q2}."], "**3**", verify=lambda: len({"q0", "q1", "q2"})),
                   Ex("Union", "NFAs with 4 and 6 states are combined by the standard union construction (new start state, ε to both old starts). How many states does the result have?", ["4 + 6 + 1 new start."], "**11**", verify=lambda: 4 + 6 + 1)],
         traps=[("Thinking NFAs accept more languages", "They accept exactly the regular languages."),
                ("Forgetting the closure after each step", "ε-moves can happen before and after every symbol."),
                ("Treating a dead path as a rejection", "Only if all paths fail is the string rejected.")],
         quick=[("An NFA accepts w if", ["all paths accept", "some path accepts", "the first path accepts", "no path rejects"], 1, "Existential acceptance."),
                ("NFAs recognise", ["more than regular languages", "exactly the regular languages", "only finite languages", "context-free languages"], 1, "Equal power to DFAs."),
                ("An n-state NFA can need DFA states up to", ["n", "2n", "n^2", "2^n"], 3, "Subset construction."),
                ("The Thompson union construction adds", ["one new start state", "two new final states", "no states", "a dead state"], 0, "New start with two ε-moves.")],
         summary=["An NFA may have many or no moves per symbol and ε-moves.", "Accept if some path ends in an accepting state.", "Track the set of current states with ε-closure.", "NFAs and DFAs have equal power but NFAs can be exponentially smaller.", "Union, concatenation and star are easy with ε-edges."],
         widget="automata", hint="", subs=["NFA basics", "Complexity of automata"], weight=5)

# =============================================================================================== 1.4
A.chapter("NFA to DFA Conversion", "1.4 NFA to DFA Conversion")

A.lesson("toc-subset", "The subset construction and the cost of determinising",
         key="The subset construction builds a DFA whose states are sets of NFA states: the start state is the ε-closure of q0, the move on a goes to the union of the a-moves of every state in the set, and a set accepts if it contains an accepting NFA state. Only the sets reachable from the start are needed; the worst case is 2^n.",
         defs=[("Subset construction", "A method that converts an NFA into an equivalent DFA whose states are subsets of the NFA states."),
               ("Reachable subset", "A subset of NFA states that occurs as a DFA state during the construction starting from the start set."),
               ("Empty set state", "The subset ∅, which acts as the dead state of the DFA when it is reachable.")],
         parts=[dict(h="The algorithm", md="""1. Start with S0 = ε-closure({q0}). 2. For each unprocessed set S and each symbol a compute T = ε-closure of the union of δ(q, a) over q in S. 3. If T is new, add it. 4. Repeat until no new sets appear. 5. Mark a set accepting if it contains an NFA accepting state. Write the table row by row and give each set a name (A, B, C...) so the DFA table is clear. The empty set, if it appears, is the trap state and counts as a state."""),
               dict(h="Size of the result", md="""An n-state NFA yields at most 2^n DFA states, but typically only a few are reachable. The bound is tight: the NFA for 'the n-th symbol from the end is 1' has n + 1 states and forces 2^n DFA states. When the NFA is already deterministic, nothing grows. Conversion also gives the answer to 'how many states in the DFA' questions: build the table, count the distinct sets reached, then minimise if the question asks for the minimal DFA."""),
               dict(h="Using the result", md="""After conversion, the DFA may not be minimal, so check pairs of states for distinguishability (next chapter). To complement an NFA language, determinise first, complete the DFA, then swap acceptance; complementing the NFA directly is wrong because acceptance is existential. Intersection and difference also use DFAs. Always remember the empty set: if some move leads nowhere, the subset ∅ is reachable and counts toward the answer unless the question says otherwise.""")],
         examples=[Ex("Reachable subsets", "An NFA over {a, b} has states 0, 1, 2, start 0 and moves: 0 on a to {0, 1}, 0 on b to {0}, 1 on a to {2}, 1 on b to {2}, 2 has none. How many subsets are reachable (including ∅ if reachable)?", ["Start {0}. On a {0, 1}; on b {0}.", "From {0, 1}: on a {0, 1, 2}; on b {0, 2}.", "From {0, 1, 2} on a {0, 1, 2}, on b {0, 2}; from {0, 2}: on a {0, 1}, on b {0}.", "Reachable: {0}, {0, 1}, {0, 1, 2}, {0, 2}."], "**4**", verify=lambda: len(subset_states({(0, "a"): {0, 1}, (0, "b"): {0}, (1, "a"): {2}, (1, "b"): {2}}, 0))),
                   Ex("Worst case", "An NFA has 6 states. What is the maximum number of states in the DFA from the subset construction?", ["Every subset of 6 states: 2^6."], "**64**", verify=lambda: 2 ** 6),
                   Ex("Trap state", "An NFA over {a} has states 0 and 1, start 0, and the single move 0 on a to {1}. How many reachable subsets are there including ∅?", ["{0}, then on a {1}, then on a ∅, then on a ∅.", "Three subsets."], "**3**", verify=lambda: len(subset_states({(0, "a"): {1}}, 0, "a"))),
                   Ex("Accepting subsets", "An NFA has 3 states of which exactly one (state 2) is accepting. In the full 8-subset DFA, how many subsets contain state 2 and so accept?", ["Subsets containing a given element: 2^2 = 4."], "**4**", verify=lambda: sum(1 for m in range(8) if m & 4)),
                   Ex("DFA size for a string pattern", "How many states does the subset construction give for the NFA of 'contains ab' over {a, b} (states 0, 1, 2: 0 loops on a, b; 0 on a to 1; 1 on b to 2; 2 loops on a, b), counting only reachable sets?", ["{0}; on a {0, 1}; on b from {0} stays {0}.", "{0, 1} on a stays; on b {0, 2}.", "{0, 2} loops to {0, 1, 2} on a and {0, 2} on b; {0, 1, 2} on b {0, 2}.", "Sets: {0}, {0, 1}, {0, 2}, {0, 1, 2}."], "**4**", verify=lambda: len(subset_states({(0, "a"): {0, 1}, (0, "b"): {0}, (1, "b"): {2}, (2, "a"): {2}, (2, "b"): {2}}, 0)))],
         traps=[("Building all 2^n subsets", "Only the subsets reachable from the start are DFA states."),
                ("Dropping the empty set", "∅ is a real DFA state (the trap) when it is reachable."),
                ("Complementing the NFA by swapping states", "Determinise and complete first.")],
         quick=[("DFA states from an n-state NFA are at most", ["n", "n^2", "2^n", "n!"], 2, "Power set bound."),
                ("A subset is accepting if", ["it contains an NFA accepting state", "it contains all NFA states", "it is empty", "it contains the start state"], 0, "Some path accepts."),
                ("The start state of the DFA is", ["{q0}", "ε-closure of {q0}", "∅", "all states"], 1, "Include ε-moves."),
                ("The empty subset in the result acts as", ["start state", "accepting state", "dead state", "new alphabet"], 2, "No NFA path survives.")],
         summary=["DFA states are sets of NFA states.", "Start with the ε-closure of q0 and expand reachable subsets only.", "A subset accepts if it holds an NFA accepting state.", "Worst case 2^n states; usually far fewer.", "∅ is a legitimate trap state."],
         widget="automata", hint="", subs=["Subset construction", "Subset bounds"], weight=6)

# =============================================================================================== 1.5
A.chapter("DFA Minimisation and Myhill-Nerode", "1.5 DFA Minimisation and Myhill-Nerode")

A.lesson("toc-minimise", "DFA minimisation and the Myhill-Nerode theorem",
         key="Two states are equivalent if no string leads one to an accepting state and the other to a rejecting one. Minimisation removes unreachable states and merges equivalent ones by partition refinement. By Myhill-Nerode, the number of states of the minimal DFA equals the number of equivalence classes of the relation x ~ y; a language is regular exactly when that number is finite.",
         defs=[("Equivalent states", "States p and q such that for every string w, δ*(p, w) is accepting exactly when δ*(q, w) is accepting."),
               ("Distinguishing string", "A string w that leads one of two states to an accepting state and the other to a non-accepting state."),
               ("Myhill-Nerode relation", "For strings x and y, x ~ y when for every z both xz and yz are in the language or both are not.")],
         parts=[dict(h="Table-filling and refinement", md="""**Partition refinement:** split states into accepting and non-accepting; then repeatedly split a block when two of its states go to different blocks on some symbol; stop when no block splits. Each final block is one state of the minimal DFA. Remove unreachable states first. **Table-filling:** mark pairs (p, q) distinguishable if one is accepting; mark a pair if on some symbol it leads to a marked pair; unmarked pairs are equivalent. A complete DFA has a unique minimal form up to renaming."""),
               dict(h="Myhill-Nerode theorem", md="""The relation x ~ y partitions Σ* into classes. **Theorem:** L is regular iff the number of classes is finite, and then it equals the number of states of the minimal DFA. To show a language is not regular, exhibit infinitely many strings pairwise distinguishable: for {a^n b^n}, the strings a^i for different i are pairwise distinguishable by the suffix b^i. For 'length divisible by 4' the classes are the four residues."""),
               dict(h="Counting quickly", md="""Typical results: strings ending in a pattern of length m need m + 1 classes; divisible by k needs k; the language of strings with a at position 3 needs 5 or fewer. A DFA for the complement has the same number of states. The minimal DFA for the reversal can be exponentially larger. If a DFA is given with n states, minimisation tells you how many are redundant: n minus the number of blocks. Different-looking DFAs for the same language minimise to the same graph.""")],
         examples=[Ex("Refinement", "A DFA over {0,1} has states A to F with start A, accepting {C, F}. Transitions on 0 and 1: A:(B,C), B:(A,D), C:(E,F), D:(E,F), E:(E,F), F:(F,F). How many states has the minimal DFA?", ["Split by acceptance: {A, B, D, E} and {C, F}.", "Refine: B goes to A, D on 0 and 1 (non-accepting), A and D differ on symbol 1 into C or F, and C, F separate.", "Only D and E remain equivalent, so the blocks are {A}, {B}, {C}, {F}, {D, E}."], "**5**", verify=lambda: tab("A", {("A", "0"): "B", ("A", "1"): "C", ("B", "0"): "A", ("B", "1"): "D", ("C", "0"): "E", ("C", "1"): "F", ("D", "0"): "E", ("D", "1"): "F", ("E", "0"): "E", ("E", "1"): "F", ("F", "0"): "F", ("F", "1"): "F"}, {"C", "F"}).minimize()),
                   Ex("Myhill-Nerode classes", "How many Myhill-Nerode equivalence classes does the language of strings over {a, b} whose length is divisible by 5 have?", ["Classes are the lengths mod 5."], "**5**", verify=lambda: DFA(0, lambda s, c: (s + 1) % 5, lambda s: s == 0, "ab").minimize()),
                   Ex("Suffix language", "How many classes does 'strings over {0,1} ending in 0110' have?", ["Pattern length 4 gives 5 classes."], "**5**", verify=lambda: kmp_dfa("0110", "ends").minimize()),
                   Ex("Redundant states", "A DFA with 9 states minimises to 5 states. How many states were redundant?", ["9 - 5 = 4."], "**4**", verify=lambda: 9 - 5),
                   Ex("Non-regular witness", "To prove {a^n b^n} is not regular by Myhill-Nerode, how many pairwise distinguishable strings of the form a^i with i from 0 to 9 can you exhibit?", ["Every a^i is distinguished from a^j by the suffix b^i.", "All 10."], "**10**", verify=lambda: len({i for i in range(10)}))],
         traps=[("Merging states with the same acceptance only", "They must also agree on every future behaviour."),
                ("Skipping unreachable states", "Delete them first; they never matter for the language."),
                ("Minimising an incomplete DFA", "Complete it with a dead state before comparing.")],
         quick=[("The minimal DFA state count equals", ["number of NFA states", "number of Myhill-Nerode classes", "size of Σ", "number of final states"], 1, "The theorem."),
                ("A language is regular iff Myhill-Nerode classes are", ["finite", "infinite", "even", "prime"], 0, "Finitely many classes."),
                ("In refinement, the initial partition is", ["by symbol", "accepting versus non-accepting", "by distance", "random"], 1, "The first split."),
                ("Complementing a minimal complete DFA gives", ["a larger DFA", "the same number of states", "one more state", "an NFA"], 1, "Only acceptance flips.")],
         summary=["Equivalent states agree on every continuation.", "Refine from accepting versus non-accepting until stable.", "Myhill-Nerode: classes = minimal DFA states.", "Infinite pairwise distinguishable strings prove non-regularity.", "Remove unreachable states and use a complete DFA."],
         widget="automata", hint="", subs=["Minimal DFA", "Myhill-Nerode classes"], weight=6)
