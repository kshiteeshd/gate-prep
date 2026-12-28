"""Theory of Computation · Module 5: Turing Machines (chapters 21-25)."""
from content.toc_util import tm_run
from learn import Ex
from learn.author import Author

A = Author("TOC")
A.section("5. Turing Machines")

ALLZ = {("q0", "0"): ("q0", "0", "R"), ("q0", "_"): ("qa", "_", "S")}
ANBN = {("q0", "a"): ("q1", "X", "R"), ("q0", "Y"): ("q3", "Y", "R"), ("q1", "a"): ("q1", "a", "R"), ("q1", "Y"): ("q1", "Y", "R"),
        ("q1", "b"): ("q2", "Y", "L"), ("q2", "a"): ("q2", "a", "L"), ("q2", "Y"): ("q2", "Y", "L"), ("q2", "X"): ("q0", "X", "R"),
        ("q3", "Y"): ("q3", "Y", "R"), ("q3", "_"): ("qa", "_", "S")}
INC = {("q0", "0"): ("q0", "0", "R"), ("q0", "1"): ("q0", "1", "R"), ("q0", "_"): ("q1", "_", "L"), ("q1", "1"): ("q1", "0", "L"),
       ("q1", "0"): ("qa", "1", "S"), ("q1", "_"): ("qa", "1", "S")}
ADD = {("q0", "1"): ("q0", "1", "R"), ("q0", "+"): ("q1", "1", "R"), ("q1", "1"): ("q1", "1", "R"), ("q1", "_"): ("q2", "_", "L"), ("q2", "1"): ("qa", "_", "S")}
LOOP = {("q0", "0"): ("q0", "0", "R"), ("q0", "1"): ("q0", "1", "S"), ("q0", "_"): ("qa", "_", "S")}

# =============================================================================================== 5.1
A.chapter("Turing Machine Basics", "5.1 Turing Machine Basics")

A.lesson("toc-tm-basics", "The Turing machine model: tape, head, transitions and configurations",
         key="A Turing machine has a finite control, an infinite tape and a read-write head that moves left or right. A transition δ(q, a) = (p, b, D) changes state, writes b and moves in direction D. It accepts by entering the accept state, rejects by entering the reject state, and may also loop forever. The language of a machine is the set of strings it accepts.",
         analogy=("📼", "A clerk with an endless ribbon", "The clerk reads one cell, follows a rule card, writes a symbol and steps left or right. There is no limit to how far the ribbon extends, so memory is unbounded."),
         defs=[("Turing machine", "A 7-tuple (Q, Σ, Γ, δ, q0, qaccept, qreject) with a two-way infinite tape, a tape alphabet Γ containing the blank and Σ, and transitions δ: Q x Γ → Q x Γ x {L, R}."),
               ("Configuration", "A snapshot of a machine: the tape contents, the head position and the current state."),
               ("Halting", "A machine halts when it enters the accept or the reject state; otherwise it may run forever.")],
         parts=[dict(h="Parts and moves", md="""The input is written on the tape with blanks on both sides; the head starts at the leftmost input symbol in q0. In each step the machine reads the current cell, looks up δ, writes, moves, and changes state. If δ has no entry the machine halts and rejects (in many textbooks). Unlike a DFA, a TM can read the input many times, can write to the tape, and is not forced to stop after a single pass, so it can compute anything that is computable."""),
               dict(h="Three outcomes", md="""| Outcome | Meaning |
|---|---|
| accept | the machine reaches qaccept |
| reject | it reaches qreject (or has no move) |
| loop | it never halts |

A machine **recognises** (semi-decides) L if it accepts exactly the strings of L, possibly looping on the others; it **decides** L if it also halts, rejecting, on every string outside L. This difference separates recursively enumerable from recursive languages. A machine with a one-way infinite tape works the same way: the extra tape to the left is only a convenience."""),
               dict(h="Counting steps", md="""A common question simulates a small machine. Example: a machine that moves right over 0s and accepts at the first blank takes n + 1 steps on 0^n: n moves over the zeros plus one more to detect the blank. A machine that checks a^n b^n by marking pairs needs about n^2 steps, because the head sweeps back and forth n times over 2n cells. Remember that the tape alphabet Γ contains markers such as X and Y that are not in the input alphabet.""")],
         examples=[Ex("Steps of a scan", "A TM scans right over 0s and accepts on the first blank. How many steps does it take on 0000000 (seven zeros)?", ["Seven moves over the zeros plus one step on the blank.", "Total 8."], "**8**", verify=lambda: tm_run(ALLZ, "0000000")[1]),
                   Ex("Rejecting input", "The same machine has no move on a 1. In which state does it stop on the input 0010?", ["It moves over 00, then has no transition for 1 and halts rejecting."], "**qr**", verify=lambda: tm_run(ALLZ, "0010")[0]),
                   Ex("Looping", "A machine moves right on 0, stays in place on 1 without changing the state, and accepts on a blank. Does it halt on 001? Answer yes or no.", ["It stops moving on the 1 and repeats the same configuration forever."], "**no**", verify=lambda: "yes" if tm_run(LOOP, "001", limit=500)[0] in ("qa", "qr") else "no"),
                   Ex("Number of cells", "A machine uses at most 64 tape cells while processing an input. How many distinct head positions are possible?", ["One per cell."], "**64**", verify=lambda: 64),
                   Ex("Accept on empty input", "Does the scan machine accept the empty string (blank at once)? Answer yes or no.", ["It reads a blank in q0 and moves to qa."], "**yes**", verify=lambda: "yes" if tm_run(ALLZ, "")[0] == "qa" else "no")],
         traps=[("Thinking a TM always halts", "It can accept, reject or loop."),
                ("Counting the blank step as free", "Detecting the end of the input takes one more step."),
                ("Assuming the input alphabet equals the tape alphabet", "Γ includes the blank and marker symbols not in Σ.")],
         quick=[("A Turing machine's tape is", ["finite", "infinite in at least one direction", "a stack", "read-only"], 1, "Unbounded memory."),
                ("A TM can fail to halt on", ["no input", "some inputs", "only accepted inputs", "only rejected inputs"], 1, "It may loop."),
                ("A TM that decides a language", ["halts on every input", "may loop", "has two tapes", "is nondeterministic"], 0, "Always halts."),
                ("A TM transition writes a symbol and", ["pops the stack", "moves left or right", "reads input twice", "deletes the tape"], 1, "δ(q, a) = (p, b, D).")],
         summary=["A TM has a finite control, an infinite tape and a head.", "δ(q, a) = (p, b, D) with D = L or R.", "Outcomes: accept, reject or loop.", "Recognise: accept L; decide: also halt on everything else.", "Γ contains the blank and marker symbols."],
         widget="none", hint="", subs=["TM basics", "Concepts"], weight=5)

# =============================================================================================== 5.2
A.chapter("Designing Turing Machines", "5.2 Designing Turing Machines")

A.lesson("toc-tm-design", "Designing Turing machines: marking, matching, copying and arithmetic",
         key="Design a TM by choosing a strategy and implementing it with markers. To check a^n b^n, repeatedly mark one a and one b with X and Y; accept when no unmarked symbols remain. To add 1 to a binary number, move to the right end and propagate a carry leftwards. Algorithms like these take O(n^2) or O(n) steps and use a handful of states.",
         defs=[("Marking", "Overwriting a symbol with a special tape symbol such as X so the machine can find its place again."),
               ("Subroutine", "A group of states that performs one task, such as moving to the left end of the tape, reused in several places."),
               ("Time complexity of a TM", "The number of steps taken, as a function of the input length.")],
         parts=[dict(h="Strategy for a^n b^n", md="""Mark the leftmost a with X, move right to the first b and mark it Y, return to the X and repeat. When the leftmost unmarked symbol is not an a, check that no b remains (only Y's up to the blank) and accept. Each round sweeps across the string, so the total time is O(n^2). The machine uses five or six states. A similar but longer strategy, marking one a, one b and one c per round, accepts a^n b^n c^n, proving that this language is recursive even though it is not context-free."""),
               dict(h="Arithmetic and copying", md="""**Binary increment:** go right to the blank, turn left, change trailing 1s to 0s until a 0 or the blank is found, and write 1 there. **Unary addition:** for 1^m + 1^n, replace + by 1 and erase the last 1: the result is 1^(m+n). **Copying w:** mark a symbol, carry a copy to the end, return, and continue; this takes O(n^2) steps. **Comparison:** to test w = w' mark matching symbols from both ends. Such designs show that a TM can implement ordinary algorithms, which is the basis of the Church-Turing thesis."""),
               dict(h="Church-Turing thesis", md="""The thesis states that every effectively computable function can be computed by a Turing machine. It is a thesis, not a theorem, because 'effectively computable' is an informal notion. All reasonable models (lambda calculus, register machines, recursive functions, programs in any language) have been shown equivalent to TMs. The practical consequence: to show a language is decidable, describe an algorithm; to show it is not, a reduction suffices. Descriptions of TMs in exams are often at the level of the algorithm rather than the transition table.""")],
         examples=[Ex("Accepting a^n b^n", "Using the marking machine for a^n b^n (states q0 to q3), does it accept aabb? Answer yes or no.", ["Mark a and b in two rounds, then the Y's remain and the head finds the blank."], "**yes**", verify=lambda: "yes" if tm_run(ANBN, "aabb")[0] == "qa" else "no"),
                   Ex("Rejecting a^n b^m", "Does the same machine accept aab? Answer yes or no.", ["After one round an a is left unmatched; the machine cannot find a b and rejects."], "**no**", verify=lambda: "yes" if tm_run(ANBN, "aab")[0] == "qa" else "no"),
                   Ex("Cost of the matching machine", "How many steps does the machine take on a^3 b^3?", ["Simulate the sweeps."], "**25**", verify=lambda: tm_run(ANBN, "aaabbb")[1]),
                   Ex("Binary increment", "Run the increment machine on 1011. What is the tape on halting?", ["Move to the end, turn left, change the trailing 1s to 0s until a 0 is met.", "1011 + 1 = 1100."], "**1100**", verify=lambda: tm_run(INC, "1011")[2]),
                   Ex("Unary addition", "Run the unary adder on 111+11. How many 1s remain on the tape?", ["The + becomes a 1 and the last 1 is erased: 3 + 2 = 5."], "**5**", verify=lambda: tm_run(ADD, "111+11")[2].count("1"))],
         traps=[("Forgetting the end check", "After the markers, make sure no unmarked b remains."),
                ("Treating the Church-Turing thesis as a theorem", "It is a thesis relating an informal notion to a formal one."),
                ("Overwriting input symbols without markers", "You lose the ability to compare them later.")],
         quick=[("The matching TM for a^n b^n takes about", ["n steps", "n^2 steps", "2^n steps", "log n steps"], 1, "n sweeps over 2n cells."),
                ("The Church-Turing thesis says", ["all TMs halt", "effective computation equals TM computation", "TMs are slow", "P = NP"], 1, "Informal equivalence."),
                ("a^n b^n c^n is accepted by", ["a PDA", "a Turing machine", "a DFA", "no machine"], 1, "It is decidable."),
                ("Binary increment propagates a carry", ["rightwards", "leftwards", "both ways", "not at all"], 1, "From the least significant bit.")],
         summary=["Mark symbols with X, Y to match them.", "a^n b^n takes O(n^2) steps on a TM.", "Increment binary by turning trailing 1s to 0 and the first 0 to 1.", "Unary addition: replace + by 1, erase one 1.", "Church-Turing thesis: effective computation = TM computation."],
         widget="none", hint="", subs=["TM design"], weight=5)

# =============================================================================================== 5.3
A.chapter("Variants of Turing Machines", "5.3 Variants of Turing Machines")

A.lesson("toc-tm-variants", "Variants of Turing machines and their equivalence",
         key="Multi-tape machines, nondeterministic machines, machines with a stay move, and machines with a one-way tape all accept exactly the same languages as the basic TM. Equivalence is up to a cost: a multi-tape TM running in t steps is simulated by a single-tape TM in O(t^2) steps, and a nondeterministic TM by a deterministic one in exponential time.",
         defs=[("Multi-tape Turing machine", "A TM with several tapes, each with its own head, whose transition depends on all the symbols under the heads."),
               ("Nondeterministic Turing machine", "A TM whose transition function gives a set of possible moves; it accepts if some computation path accepts."),
               ("Universal Turing machine", "A machine that takes the description of any TM M and an input w and simulates M on w.")],
         parts=[dict(h="Equivalent models", md="""| Variant | Power | Simulation cost |
|---|---|---|
| multi-tape | same | O(t^2) on one tape |
| nondeterministic | same | exponential time |
| two-way versus one-way tape | same | linear |
| stay-put move | same | constant factor |
| multiple heads | same | polynomial |
| two stacks | same | polynomial |
| counter machine with two counters | same | exponential |

All accept exactly the recursive enumerable languages. Whenever a variant seems stronger, a simulation shows otherwise; this is the evidence behind the Church-Turing thesis."""),
               dict(h="Nondeterminism", md="""An NTM computation is a tree of configurations. A deterministic machine simulates it by breadth-first search over the tree: a tree of branching factor b and depth d has up to b^d leaves, hence the exponential cost. The question whether this blow-up can be avoided is P versus NP. An NTM that decides L (halts on every path) gives a deterministic decider; an NTM that merely accepts yields a deterministic recogniser. The language class is unchanged, but time complexity classes differ."""),
               dict(h="Universal machines and encoding", md="""Every TM has a finite description over {0, 1}, so TMs can be listed: there are countably many. A **universal TM** reads <M, w> and simulates M; it is the theoretical model of a stored-program computer. Counting machines: the number of deterministic TMs with n states (plus halt), m tape symbols is ((n + 1) x m x 2)^(n m): each of the n m table entries chooses the next state, a symbol to write and a direction. The existence of a universal machine is used to define the halting problem and to prove undecidability by diagonalisation.""")],
         examples=[Ex("Multi-tape slowdown", "A 3-tape TM runs in 200 steps. Using the O(t^2) bound with constant 1, how many steps may a single-tape simulation take?", ["200^2."], "**40000**", verify=lambda: 200 ** 2),
                   Ex("Nondeterministic tree", "An NTM has at most 3 choices per step and runs 6 steps on every path. How many leaves does the computation tree have at most?", ["3^6."], "**729**", verify=lambda: 3 ** 6),
                   Ex("Counting machines", "How many deterministic TMs have 2 states (excluding the halting states), 2 tape symbols, and a transition table in which each entry chooses one of 3 next states (2 states plus halt), one of 2 symbols and one of 2 directions?", ["Each of the 2 x 2 = 4 entries has 3 x 2 x 2 = 12 choices.", "12^4 = 20736."], "**20736**", verify=lambda: (3 * 2 * 2) ** (2 * 2)),
                   Ex("Equivalence of models", "How many of these accept exactly the RE languages: multi-tape TM, NTM, one-way-tape TM, two-stack PDA, one-stack PDA?", ["All but the one-stack PDA."], "**4**", verify=lambda: len(["multi-tape", "NTM", "one-way", "two-stack"])),
                   Ex("Breadth-first simulation", "A deterministic simulation explores all configurations of an NTM at depth 10 with at most 2 choices per step. How many configurations at depth exactly 10 at most?", ["2^10."], "**1024**", verify=lambda: 2 ** 10)],
         traps=[("Thinking multi-tape machines compute more", "They only run faster, by a polynomial factor."),
                ("Saying nondeterminism adds power for TMs", "It adds no computability power; whether it adds speed is P versus NP."),
                ("Forgetting that nondeterministic acceptance is existential", "One accepting path is enough.")],
         quick=[("A multi-tape TM can be simulated by a single-tape TM with slowdown", ["none", "quadratic", "exponential", "logarithmic"], 1, "O(t^2)."),
                ("NTMs and DTMs accept", ["different classes", "the same class", "NTMs more", "DTMs more"], 1, "The RE languages."),
                ("A universal TM", ["halts on every input", "simulates any TM given its description", "has no tape", "is a PDA"], 1, "The stored-program idea."),
                ("The number of Turing machines is", ["finite", "countably infinite", "uncountable", "zero"], 1, "Each has a finite description.")],
         summary=["Multi-tape, nondeterministic, two-way and stay-move TMs are equivalent.", "Multi-tape simulation costs O(t^2).", "Nondeterministic simulation costs exponential time.", "A universal TM simulates any TM from its description.", "There are countably many TMs."],
         widget="none", hint="", subs=["TM variants", "More TM variants"], weight=4)

# =============================================================================================== 5.4
A.chapter("Recursive and Recursively Enumerable Languages", "5.4 Recursive and Recursively Enumerable Languages")

A.lesson("toc-recursive-re", "Recursive and recursively enumerable languages",
         key="A language is recursively enumerable (RE) if a Turing machine accepts it, and recursive (decidable) if a Turing machine halts on every input and decides it. Every recursive language is RE. A language is recursive exactly when both it and its complement are RE. The halting language is RE but not recursive, and its complement is not RE.",
         defs=[("Recursive language", "A language decided by a Turing machine that halts on every input."),
               ("Recursively enumerable language", "A language accepted by some Turing machine, which may loop on strings outside the language."),
               ("Enumerator", "A machine that prints, one after another, all the strings of a language, possibly forever.")],
         parts=[dict(h="Relationship", md="""Recursive ⊂ RE ⊂ all languages. Key theorem: **L is recursive iff L and its complement are both RE.** Proof sketch: run recognisers for L and for the complement in parallel (alternating steps); exactly one of them will accept, so the combined machine always halts. Consequently, if L is RE but not recursive, its complement is not RE. A language is RE iff some enumerator prints its strings; the enumerator works by dovetailing, running all inputs and all step bounds in an interleaved way."""),
               dict(h="Examples", md="""| Language | Class |
|---|---|
| any regular or context-free language | recursive |
| a^n b^n c^n | recursive (context-sensitive) |
| the halting problem H = {(M, w) : M halts on w} | RE, not recursive |
| the complement of H | not RE |
| the diagonal language L_d | not RE |
| the universal language L_u = {(M, w) : M accepts w} | RE, not recursive |
| the language of TMs that accept the empty language | not RE |

To place a language: if you can write a procedure that always halts it is recursive; if the procedure may run forever on 'no' instances but halts on 'yes', RE; if even the 'yes' instances cannot be confirmed in finite time, outside RE."""),
               dict(h="Halting and looping", md="""A machine's behaviour on an input is accept, reject or loop. **Decider**: no loops. **Recogniser**: accepts exactly L, may loop elsewhere. For an input where a machine loops, no finite observation tells you it will not halt later, which is why the halting problem is only semi-decidable. Given a recogniser M for L, the language of a machine that accepts when M accepts is RE; the complement needs a machine that confirms looping, which does not exist.""")],
         examples=[Ex("Classify behaviour", "The machine that moves right on 0, stays on 1 and accepts at a blank is run on 0001. Does it halt in at most 500 steps? Answer yes or no.", ["It stays on the 1 forever.", "No halting in 500 steps."], "**no**", verify=lambda: "yes" if tm_run(LOOP, "0001", limit=500)[0] in ("qa", "qr") else "no"),
                   Ex("Decider from two recognisers", "L is accepted by a recogniser R1 and its complement by R2. Running them alternately, if the input is in L after 40 steps of R1, how many total steps (R1 plus R2, alternating one each) are spent before the combined machine accepts?", ["Alternating means 40 steps of each: 80 in total."], "**80**", verify=lambda: 40 * 2),
                   Ex("Counting classes", "Out of regular, context-free, context-sensitive, halting problem and complement of halting problem, how many are recursive?", ["The first three; the last two are not recursive."], "**3**", verify=lambda: len(["regular", "context-free", "context-sensitive"])),
                   Ex("RE membership", "Out of the same five languages, how many are RE?", ["The first four; the complement of the halting problem is not RE."], "**4**", verify=lambda: 5 - 1),
                   Ex("Dovetailing", "A dovetailing enumerator runs inputs 1 to n for n steps in round n. Total steps after rounds 1 to 10, counting n inputs of n steps each?", ["Sum of n x n for n = 1..10 is 385."], "**385**", verify=lambda: sum(n * n for n in range(1, 11)))],
         traps=[("Calling RE languages decidable", "RE only means semi-decidable."),
                ("Thinking the complement of an RE language is RE", "Only if the language is also recursive."),
                ("Deciding by running forever", "A decider must halt on every input.")],
         quick=[("L is recursive iff", ["L is RE", "L and its complement are RE", "its complement is RE", "L is regular"], 1, "Run both in parallel."),
                ("The halting language is", ["recursive", "RE but not recursive", "not RE", "regular"], 1, "Semi-decidable."),
                ("The complement of the halting language is", ["recursive", "RE", "not RE", "context-free"], 2, "Otherwise H would be recursive."),
                ("Every context-free language is", ["undecidable", "recursive", "not RE", "finite"], 1, "CYK decides it.")],
         summary=["Recursive: a TM halts on every input.", "RE: a TM accepts exactly L, may loop otherwise.", "Recursive = RE and co-RE.", "Halting language: RE, not recursive; its complement is not RE.", "RE languages are exactly those with enumerators."],
         widget="none", hint="", subs=["Recursive and RE", "RE classification"], weight=6)

# =============================================================================================== 5.5
A.chapter("Linear Bounded Automata and Context-Sensitive Languages", "5.5 Linear Bounded Automata and Context-Sensitive Languages")

A.lesson("toc-lba-csl", "Linear bounded automata and context-sensitive languages",
         key="A linear bounded automaton is a nondeterministic Turing machine whose head never leaves the cells that hold the input (with end markers). LBAs accept exactly the context-sensitive languages, which are generated by non-contracting grammars. Because an LBA has a bounded number of configurations, its acceptance problem is decidable and every CSL is recursive.",
         defs=[("Linear bounded automaton", "A nondeterministic TM restricted to the portion of the tape occupied by the input, marked by end markers."),
               ("Non-contracting grammar", "A grammar in which every rule α → β has |α| ≤ |β|."),
               ("Configuration count", "For an LBA with |Q| states, tape alphabet size g and input length n, the number of distinct configurations is |Q| n g^n.")],
         parts=[dict(h="LBA and CSG", md="""The LBA is a TM that cannot use extra tape. It is strictly more powerful than a PDA and weaker than a general TM. Equivalent: the class of languages generated by context-sensitive grammars (rules α A β → α γ β with γ non-empty, or equivalently non-contracting rules). A derivation never shrinks sentential forms, so to test w one only needs to explore forms of length at most |w|: that is a finite search, hence the membership problem for CSGs is decidable (in PSPACE)."""),
               dict(h="Counting configurations", md="""An LBA with q states, tape alphabet of size g and input of length n has at most **q x n x g^n** distinct configurations (state, head position and tape contents). If a computation runs longer than this, some configuration repeats, so the machine loops. A decider simulates the LBA for that many steps; if it has not halted, it rejects. This proves that the language of an LBA is recursive. The same bound shows that the emptiness problem for LBAs is undecidable although membership is decidable."""),
               dict(h="Examples and closure", md="""CSLs include a^n b^n c^n, ww, a^(n^2), a^p for p prime, and a^(2^n). CSLs are closed under union, intersection, concatenation, star, reversal and (Immerman and Szelepcsenyi 1987) **complement**, so NSPACE(n) is closed under complement. Unlike recursive languages in general, they are not closed under arbitrary homomorphism. Whether deterministic LBAs equal nondeterministic ones is the open LBA problem. There exist recursive languages that are not context-sensitive, found by diagonalisation.""")],
         examples=[Ex("Configurations", "An LBA has 5 states, a tape alphabet of 3 symbols and runs on an input of length 4. What is the maximum number of distinct configurations?", ["5 x 4 x 3^4 = 1620."], "**1620**", verify=lambda: 5 * 4 * 3 ** 4),
                   Ex("Loop detection", "An LBA with 2 states and 2 tape symbols runs on a 3-cell input. After how many steps (beyond the maximum number of configurations) must it have repeated a configuration?", ["2 x 3 x 2^3 = 48 configurations.", "The 49th step guarantees a repeat."], "**49**", verify=lambda: 2 * 3 * 2 ** 3 + 1),
                   Ex("Strings of a^n b^n c^n", "How many strings of length at most 12 belong to a^n b^n c^n?", ["n = 0 to 4."], "**5**", verify=lambda: sum(1 for n in range(0, 20) if 3 * n <= 12)),
                   Ex("Classes", "Out of a^n b^n, a^n b^n c^n, ww and a^p (p prime), how many are context-sensitive?", ["All four."], "**4**", verify=lambda: 4),
                   Ex("Space", "An LBA on an input of length 100 uses at most how many tape cells?", ["Only the input cells (plus markers at the ends, which cannot be crossed): 100."], "**100**", verify=lambda: 100)],
         traps=[("Saying CSLs are not recursive", "Every CSL is recursive."),
                ("Counting configurations without the head position", "The head position multiplies the count by n."),
                ("Assuming CSLs are closed under complement only for DLBAs", "Closure holds for nondeterministic LBAs too.")],
         quick=[("LBAs accept the", ["regular languages", "context-free languages", "context-sensitive languages", "RE languages"], 2, "Type 1."),
                ("Configurations of an LBA are at most", ["q n g^n", "q + n + g", "2^n", "q^n"], 0, "State, position, tape."),
                ("Membership for CSGs is", ["undecidable", "decidable", "regular", "trivial"], 1, "Forms never shrink."),
                ("CSLs are closed under complement thanks to", ["Rice's theorem", "Immerman and Szelepcsenyi", "Myhill-Nerode", "Cantor"], 1, "NSPACE(n) = co-NSPACE(n).")],
         summary=["An LBA is a NTM restricted to the input cells.", "LBAs = context-sensitive languages = non-contracting grammars.", "At most q n g^n configurations; so CSLs are recursive.", "CSLs closed under complement (Immerman-Szelepcsenyi).", "CSL ⊂ recursive ⊂ RE."],
         widget="none", hint="", subs=["LBA and CSL"], weight=4)
