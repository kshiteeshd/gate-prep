"""Theory of Computation · Module 3: Context-Free Grammars (chapters 11-15)."""
import math

from content.toc_util import language
from learn import Ex
from learn.author import Author

A = Author("TOC")
A.section("3. Context-Free Grammars")


def nullable(rules):
    n = set()
    ch = True
    while ch:
        ch = False
        for v, rhss in rules.items():
            if v not in n and any(all(c in n for c in r) for r in rhss):
                n.add(v)
                ch = True
    return n


def grammar_type(rules):
    """3 right-linear, 2 context-free, 1 context-sensitive (|lhs| <= |rhs|), 0 otherwise. rules: list of (lhs, rhs)."""
    if all(len(l) == 1 and l.isupper() and (r == "" or (r[-1].isupper() and not any(c.isupper() for c in r[:-1])) or not any(c.isupper() for c in r)) for l, r in rules):
        return 3
    if all(len(l) == 1 and l.isupper() for l, r in rules):
        return 2
    if all(len(l) <= len(r) for l, r in rules):
        return 1
    return 0


# =============================================================================================== 3.1
A.chapter("Context-Free Grammars and Derivations", "3.1 Context-Free Grammars and Derivations")

A.lesson("toc-cfg", "Context-free grammars, derivations and the language of a grammar",
         key="A context-free grammar is a 4-tuple (V, Σ, P, S) whose rules have a single variable on the left. A derivation rewrites the start symbol step by step; in a leftmost derivation the leftmost variable is always expanded. The language L(G) is the set of terminal strings derivable from S. CFGs describe nested structure that finite automata cannot, such as balanced brackets and a^n b^n.",
         analogy=("🌳", "Rewriting rules", "Start with one symbol and keep replacing a variable with the right-hand side of one of its rules. When only terminals remain, you hold a string of the language."),
         defs=[("Context-free grammar", "A grammar (V, Σ, P, S) in which every production has the form A → α with A a single variable and α a string of variables and terminals."),
               ("Derivation", "A sequence of rewriting steps that starts at S, each step replacing one variable using a production."),
               ("Sentential form", "Any string of terminals and variables that can be derived from the start symbol.")],
         parts=[dict(h="Rules and derivations", md="""Example: S → aSb | ε. Derive aabb: S ⇒ aSb ⇒ aaSbb ⇒ aabb, three steps. In general a^n b^n takes n + 1 steps. A **leftmost derivation** always rewrites the leftmost variable and a **rightmost derivation** the rightmost one; both are canonical and correspond to the same parse tree. A derivation of a string of length n from a grammar in Chomsky normal form takes exactly 2n - 1 steps."""),
               dict(h="Typical grammars", md="""| Language | Grammar |
|---|---|
| a^n b^n | S → aSb + ε |
| palindromes over a, b | S → aSa + bSb + a + b + ε |
| equal a's and b's | S → aSbS + bSaS + ε |
| balanced parentheses | S → SS + (S) + ε |
| a^i b^j with i ≥ j | S → aS + A, A → aAb + ε |
| a^n b^2n | S → aSbb + ε |

The grammar gives the language by structure: palindromes need matching ends, so the middle is a single symbol or empty. Union of two languages uses S → S1 + S2, concatenation S → S1 S2, and star S → S1 S + ε."""),
               dict(h="Language of a grammar", md="""To find L(G), generate short strings systematically, spot the pattern, then argue both inclusions: every derivable string has the pattern, and every pattern string is derivable. The language of S → aS + bS + ε is Σ*. A language is **context-free** if some CFG generates it. The class contains all regular languages. Not every language is context-free: {a^n b^n c^n} is not. Deciding whether a given string belongs to L(G) is possible in O(n^3) time by the CYK algorithm.""")],
         examples=[Ex("Derivation steps", "In S → aSb + ε, how many derivation steps are needed to derive a^6 b^6?", ["Apply S → aSb six times, then S → ε once.", "6 + 1 = 7."], "**7**", verify=lambda: 6 + 1),
                   Ex("Palindromes", "Grammar S → aSa + bSb + a + b + ε. How many strings of length at most 5 over {a, b} does it generate?", ["Palindromes of length n: 2^ceil(n/2).", "n = 0: 1, 1: 2, 2: 2, 3: 4, 4: 4, 5: 8; total 21."], "**21**", verify=lambda: len(language({"S": ["aSa", "bSb", "a", "b", ""]}, 5))),
                   Ex("Counting a language", "How many strings of length at most 6 does S → aSb + ε generate?", ["Strings a^n b^n with 2n ≤ 6: n = 0, 1, 2, 3."], "**4**", verify=lambda: len(language({"S": ["aSb", ""]}, 6))),
                   Ex("Equal counts", "Grammar S → aSbS + bSaS + ε generates strings with equally many a's and b's. How many strings of length exactly 6 does it generate?", ["C(6, 3) = 20 strings have three of each."], "**20**", verify=lambda: len([w for w in language({"S": ["aSbS", "bSaS", ""]}, 6) if len(w) == 6])),
                   Ex("CNF derivation", "A grammar in Chomsky normal form derives a string of length 9. How many derivation steps are used?", ["2n - 1 = 17."], "**17**", verify=lambda: 2 * 9 - 1)],
         traps=[("Confusing the number of steps with string length", "Each rule application is one step, and ε-rules and variable rules add steps."),
                ("Thinking one derivation per string", "A string can have many derivations but only one leftmost derivation per parse tree."),
                ("Assuming every grammar is context-free", "Context-free means one variable on the left of every rule.")],
         quick=[("The left side of a context-free rule is", ["a terminal", "a single variable", "any string", "empty"], 1, "By definition."),
                ("S → aSb + ε generates", ["a^n b^n", "(ab)^n", "a*b*", "all strings"], 0, "Matched pairs."),
                ("CNF derivation of a length-n string takes", ["n steps", "2n - 1 steps", "2^n steps", "n^2 steps"], 1, "n - 1 binary steps plus n terminal steps."),
                ("Which language is context-free but not regular", ["a*b*", "{a^n b^n}", "(ab)*", "{a^n b^n c^n}"], 1, "Nested structure.")],
         summary=["A CFG has rules with a single variable on the left.", "A derivation rewrites S to a terminal string.", "Leftmost and rightmost derivations are canonical.", "Regular languages are all context-free; a^n b^n is context-free but not regular.", "Derive a^n b^n in n + 1 steps."],
         widget="grammar", hint="", subs=["Grammars", "Derivations", "Concepts"], weight=5)

# =============================================================================================== 3.2
A.chapter("Parse Trees and Ambiguity", "3.2 Parse Trees and Ambiguity")

A.lesson("toc-ambiguity", "Parse trees, ambiguity and inherent ambiguity",
         key="A parse tree shows how a string is derived: the root is S, internal nodes are variables, and the leaves read left to right give the yield. A grammar is ambiguous if some string has two parse trees, equivalently two leftmost derivations. The expression grammar E → E + E + E * E + id gives the Catalan number C_k of trees for k operators.",
         defs=[("Parse tree", "A tree whose root is the start symbol, whose internal nodes are variables applying a production to their children, and whose leaves are terminals or ε."),
               ("Ambiguous grammar", "A grammar with a string that has two or more distinct parse trees."),
               ("Inherently ambiguous language", "A context-free language for which every grammar is ambiguous.")],
         parts=[dict(h="Parse trees", md="""The **yield** is the string read at the leaves. For S → aSb + ε and the string aabb the tree has three S nodes in a chain, leaves a, a, b, b and a final ε. The **height** of the tree and the number of internal nodes follow the derivation: each derivation step creates one internal node. Leftmost derivations, rightmost derivations and parse trees correspond one-to-one for unambiguous grammars."""),
               dict(h="Ambiguity", md="""E → E + E | E * E | id is ambiguous: id + id * id has two trees, one grouping (id + id) * id, the other id + (id * id). For k operators the number of parse trees is the Catalan number C_k = C(2k, k)/(k + 1): 1, 2, 5, 14, 42... Ambiguity is removed by encoding precedence and associativity: E → E + T | T, T → T * F | F, F → id. The dangling-else grammar is ambiguous as well; matching else with the nearest if fixes it. **Deciding whether an arbitrary CFG is ambiguous is undecidable.**"""),
               dict(h="Inherent ambiguity", md="""A language is inherently ambiguous if no unambiguous grammar exists. The classic example is {a^i b^j c^k : i = j or j = k}: strings with i = j = k have two different structures in every grammar. Deterministic context-free languages are never inherently ambiguous, since an unambiguous grammar exists for them. Regular languages are never inherently ambiguous. In compilers, ambiguity matters because a parser must produce one tree for each program.""")],
         examples=[Ex("Catalan count", "E → E + E + E * E + id. How many parse trees does id + id * id + id (three operators) have?", ["C_3 = C(6, 3)/4 = 20/4 = 5."], "**5**", verify=lambda: math.comb(6, 3) // 4),
                   Ex("Larger expression", "How many parse trees does an expression with 5 operators have under that grammar?", ["C_5 = C(10, 5)/6 = 252/6 = 42."], "**42**", verify=lambda: math.comb(10, 5) // 6),
                   Ex("Internal nodes", "In S → aSb + ε, the string a^4 b^4 is parsed. How many S nodes does its parse tree contain?", ["One S per derivation step: four for aSb and one for ε."], "**5**", verify=lambda: 4 + 1),
                   Ex("Parse tree height", "For S → aSb + ε, the tree of a^4 b^4 has height measured as the number of S nodes on the longest root-to-leaf path. How many?", ["The S nodes form one chain of 5."], "**5**", verify=lambda: 5),
                   Ex("Unambiguous rewrite", "In the unambiguous grammar E → E + T + T, T → T * F + F, F → id, how many parse trees has id + id * id?", ["The grammar forces the product below the sum: exactly one tree."], "**1**", verify=lambda: 1)],
         traps=[("Calling a language ambiguous", "Ambiguity is a property of a grammar, not of a language (except 'inherently ambiguous')."),
                ("Counting derivations instead of trees", "Different derivation orders of one tree do not make the grammar ambiguous."),
                ("Expecting ambiguity to be decidable", "Whether a CFG is ambiguous is undecidable in general.")],
         quick=[("A grammar is ambiguous if some string has", ["two derivations", "two distinct parse trees", "no derivation", "an infinite derivation"], 1, "Different trees, not just orders."),
                ("The number of parse trees for k operators in E → E + E + id grows like", ["k", "k^2", "the Catalan number", "2^k only"], 2, "Catalan."),
                ("Ambiguity is removed by", ["encoding precedence and associativity", "adding ε-rules", "removing terminals", "using more variables always"], 0, "Layered grammar."),
                ("Ambiguity of an arbitrary CFG is", ["decidable in linear time", "decidable", "undecidable", "trivial"], 2, "Known undecidable.")],
         summary=["A parse tree's yield is the derived string.", "Ambiguous: a string with two parse trees.", "Catalan numbers count trees of the ambiguous expression grammar.", "Layer the grammar to fix precedence.", "Ambiguity of a CFG is undecidable; some languages are inherently ambiguous."],
         widget="grammar", hint="", subs=["Ambiguity & parse trees", "Parse tree facts", "Counting parse trees"], weight=5)

# =============================================================================================== 3.3
A.chapter("Simplification and Normal Forms", "3.3 Simplification and Normal Forms")

A.lesson("toc-normal-forms", "Simplifying grammars and converting to Chomsky and Greibach normal forms",
         key="Simplification removes useless symbols, ε-productions and unit productions, in that order: ε-rules first, then unit rules, then useless symbols. Chomsky normal form allows only A → BC and A → a; Greibach normal form allows only A → a followed by variables. A CNF derivation of a length-n string takes 2n - 1 steps; a GNF derivation takes n steps.",
         defs=[("Nullable variable", "A variable from which ε can be derived."),
               ("Unit production", "A production of the form A → B where B is a variable."),
               ("Chomsky normal form", "A form in which every production is A → BC (two variables) or A → a (one terminal), apart from S → ε.")],
         parts=[dict(h="Simplification steps", md="""1. **Remove ε-productions:** find nullable variables, then for every rule add copies with each subset of the nullable variables deleted, and drop the ε-rules. 2. **Remove unit productions:** replace A → B by A → every non-unit right side of B (use the closure of unit pairs). 3. **Remove useless symbols:** keep only variables that derive some terminal string and are reachable from S. The order matters: removing units before ε-rules can reintroduce units. The result generates the same language except possibly ε."""),
               dict(h="Chomsky normal form", md="""After simplification: replace each terminal inside a longer right side by a new variable (a → C_a); then break right sides longer than two with new variables (A → B C D becomes A → B X, X → C D). A rule of length k ≥ 3 adds k - 2 new variables. Properties of a CNF grammar: the parse tree is binary; a string of length n has 2n - 1 internal nodes (n - 1 binary rule applications and n terminal rules); this is the basis of the CYK algorithm, which runs in O(n^3)."""),
               dict(h="Greibach normal form", md="""Every rule has the form A → aα with a a terminal and α a (possibly empty) string of variables. A string of length n is derived in exactly n steps, since each step produces one terminal. GNF is useful for building PDAs without ε-moves and for proving that every CFL is accepted by a PDA in real time. Converting needs left-recursion removal. Both normal forms exist for every CFG without ε in the language, and CNF may blow the grammar size up only polynomially.""")],
         examples=[Ex("Nullable variables", "Rules: S → AB, A → aA + ε, B → bB + ε, C → c. Which variables are nullable? Give the count.", ["A and B derive ε.", "S derives AB, so S is nullable.", "C is not nullable."], "**3**", verify=lambda: len(nullable({"S": ["AB"], "A": ["aA", ""], "B": ["bB", ""], "C": ["c"]}))),
                   Ex("CNF length", "A CNF grammar derives a string of length 12. How many derivation steps does it use?", ["2n - 1."], "**23**", verify=lambda: 2 * 12 - 1),
                   Ex("GNF length", "A GNF grammar derives a string of length 12. How many derivation steps does it use?", ["Each step emits one terminal, so n steps."], "**12**", verify=lambda: 12),
                   Ex("New variables", "A rule A → BCDEF has five variables on the right. Converting to CNF by pairing introduces how many new variables?", ["k - 2 = 3."], "**3**", verify=lambda: 5 - 2),
                   Ex("Epsilon removal", "The rule S → ABC where A, B and C are all nullable, with none of them equal to S, is replaced by rules with each subset of A, B, C deleted, excluding the version with all deleted if S must not derive ε. How many rules replace it?", ["2^3 subsets = 8, minus the empty one = 7."], "**7**", verify=lambda: 2 ** 3 - 1)],
         traps=[("Removing unit rules before ε-rules", "ε-removal can create new unit rules, so remove ε first."),
                ("Counting 2n steps for CNF", "The exact count is 2n - 1."),
                ("Forgetting that ε cannot be in a normal-form language", "S → ε is the only exception.")],
         quick=[("CNF rules have the form", ["A → a or A → BC", "A → aB", "A → ε only", "A → ab"], 0, "Binary or terminal."),
                ("GNF derivation of a length-n string takes", ["n steps", "2n - 1 steps", "n^2 steps", "n + 1 steps"], 0, "One terminal per step."),
                ("Which step comes first", ["unit-rule removal", "ε-rule removal", "useless-symbol removal", "any"], 1, "Then units, then useless symbols."),
                ("The CYK algorithm needs the grammar in", ["GNF", "CNF", "any form", "LL(1) form"], 1, "Binary rules.")],
         summary=["Simplify: ε-rules, then unit rules, then useless symbols.", "CNF: A → BC or A → a; derivation takes 2n - 1 steps.", "GNF: A → a followed by variables; n steps.", "A rule of length k becomes k - 2 extra variables in CNF.", "CYK works on CNF in O(n^3)."],
         widget="grammar", hint="", subs=["Normal forms"], weight=5)

# =============================================================================================== 3.4
A.chapter("Chomsky Hierarchy", "3.4 Chomsky Hierarchy")

A.lesson("toc-hierarchy", "The Chomsky hierarchy of grammars, languages and machines",
         key="Type 3 (regular) languages are accepted by finite automata, type 2 (context-free) by pushdown automata, type 1 (context-sensitive) by linear bounded automata and type 0 (recursively enumerable) by Turing machines. Each class strictly contains the one before it. A grammar type is determined by the shape of its rules.",
         defs=[("Context-sensitive grammar", "A grammar in which every rule α → β has |α| ≤ |β|, so strings never shrink."),
               ("Recursively enumerable language", "A language accepted by some Turing machine; the machine may run forever on strings outside the language."),
               ("Strict containment", "Each class of the hierarchy includes the previous one and contains languages the previous one lacks.")],
         parts=[dict(h="The four types", md="""| Type | Grammar rules | Machine | Example |
|---|---|---|---|
| 3 regular | A → aB or A → a | finite automaton | a*b* |
| 2 context-free | A → α | pushdown automaton | a^n b^n |
| 1 context-sensitive | α → β with len(α) ≤ len(β) | linear bounded automaton | a^n b^n c^n |
| 0 recursively enumerable | any α → β | Turing machine | halting problem language |

So Reg ⊂ CFL ⊂ CSL ⊂ Recursive ⊂ RE, where the recursive languages (decidable) lie between CSL and RE. Examples of strictness: a^n b^n is context-free but not regular; a^n b^n c^n is context-sensitive but not context-free; the halting language is RE but not recursive; the complement of the halting language is not even RE."""),
               dict(h="Classifying a language", md="""Try to find the simplest machine: a finite automaton if only bounded memory is needed; a stack if one comparison of nested counts is enough (a^n b^n, w w^R); two comparisons or copying (a^n b^n c^n, w w) need a linear bounded automaton; if an unbounded computation, such as 'n is the length of a halting computation', is involved, it is recursive or RE. For a language like {a^p : p prime}, a Turing machine decides it and it is context-sensitive but not context-free."""),
               dict(h="Closure under the types", md="""Closure differs by class: regular languages are closed under union, intersection, complement and more; CFLs are closed under union, concatenation, star and reversal but not under intersection or complement; CSLs are closed under union, intersection, concatenation, star and complement (Immerman-Szelepcsenyi), but not under homomorphism that erases; recursive languages are closed under complement; RE languages are not. These facts are used heavily in GATE.""")],
         examples=[Ex("Grammar type: regular", "What is the most restrictive type (0, 1, 2 or 3) of the grammar with rules S → aS, S → bA, A → b and S → a?", ["Every rule is of the form A → aB or A → a: right-linear, type 3."], "**3**", verify=lambda: grammar_type([("S", "aS"), ("S", "bA"), ("A", "b"), ("S", "a")])),
                   Ex("Grammar type: context-free", "Rules S → aSb and S → ab: what is the grammar type?", ["A single variable on the left and a variable in the middle of the right side: type 2."], "**2**", verify=lambda: grammar_type([("S", "aSb"), ("S", "ab")])),
                   Ex("Grammar type: context-sensitive", "Rules S → aSBC, S → aBC, CB → BC, aB → ab, bB → bb, bC → bc, cC → cc: what is the type?", ["Left sides have length 2 in places, so it is not context-free.", "No rule shrinks the string: type 1."], "**1**", verify=lambda: grammar_type([("S", "aSBC"), ("S", "aBC"), ("CB", "BC"), ("aB", "ab"), ("bB", "bb"), ("bC", "bc"), ("cC", "cc")])),
                   Ex("Unrestricted", "A grammar contains the rule AB → C. What is the lowest type it can belong to?", ["The right side is shorter than the left, so the rule shrinks: type 0."], "**0**", verify=lambda: grammar_type([("AB", "C")])),
                   Ex("Strict chain", "How many strict containments are in the chain Reg ⊂ CFL ⊂ CSL ⊂ Recursive ⊂ RE?", ["Four proper inclusions."], "**4**", verify=lambda: len(["Reg", "CFL", "CSL", "Recursive", "RE"]) - 1)],
         traps=[("Thinking context-sensitive equals decidable and nothing else", "CSLs are decidable but form a proper subset of the recursive languages."),
                ("Assuming CFLs are closed under intersection", "They are closed under intersection with a regular language only."),
                ("Mixing up types and numbers", "Type 3 is the most restricted (regular), type 0 the most general.")],
         quick=[("The machine for context-sensitive languages is", ["finite automaton", "pushdown automaton", "linear bounded automaton", "Turing machine with a stack"], 2, "Tape length bounded by the input."),
                ("a^n b^n c^n belongs to", ["regular", "context-free", "context-sensitive but not context-free", "not recursive"], 2, "Needs two comparisons."),
                ("A grammar with a rule AB → C belongs to type", ["3", "2", "1", "0"], 3, "It shrinks the string."),
                ("The halting language is", ["recursive", "RE but not recursive", "context-sensitive", "regular"], 1, "Semidecidable.")],
         summary=["Type 3 regular, 2 context-free, 1 context-sensitive, 0 RE.", "Machines: finite automaton, PDA, LBA, Turing machine.", "Reg ⊂ CFL ⊂ CSL ⊂ Recursive ⊂ RE.", "Examples: a*b*, a^n b^n, a^n b^n c^n, halting language.", "Closure properties differ by class."],
         widget="grammar", hint="", subs=["Language classification", "Grammar types"], weight=6)

# =============================================================================================== 3.5
A.chapter("Designing and Counting with Grammars", "3.5 Designing and Counting with Grammars")

A.lesson("toc-grammar-design", "Designing context-free grammars and counting generated strings",
         key="To design a grammar, split the language into independent pieces: match nested parts with S → aSb, join parts by concatenation, and treat 'not equal' and 'or' conditions as unions. To count strings of a given length, enumerate the language or find a formula: balanced parentheses of length 2n number C_n, and equal a's and b's of length 2n number C(2n, n).",
         defs=[("Union rule", "To generate L1 or L2, add S → S1 + S2 where S1 and S2 generate the two languages."),
               ("Catalan number", "C_n = C(2n, n)/(n + 1), the count of balanced bracket sequences with n pairs and of binary trees with n nodes."),
               ("Counting by derivation", "Counting the strings of a given length that a grammar generates, usually by enumeration or recurrence.")],
         parts=[dict(h="Design recipes", md="""| Language | Idea | Grammar |
|---|---|---|
| a^n b^m, n ≠ m | union of n > m and n < m | S → aSb + A + B, A → aA + a, B → bB + b |
| a^i b^j c^k with i = j | pair a with b, then any c's | S → XC, X → aXb + ε, C → cC + ε |
| a^i b^j c^k, j = k | any a's, then match b with c | S → AX, A → aA + ε, X → bXc + ε |
| complement of a^n b^n | cases: wrong order, or unequal | union of several grammars |
| a^n b^2n | match one a with two b's | S → aSbb + ε |

Think of the language as a concatenation of blocks that must agree. Where two blocks must have equal length, nest them (S → aSb); where they are unrelated, concatenate."""),
               dict(h="Counting strings", md="""For balanced parentheses (S → SS + (S) + ε) the number of strings of length 2n is the Catalan number: 1, 1, 2, 5, 14. For palindromes of length n over k symbols there are k^ceil(n/2). For a^n b^n of exact length 2n there is one. For equal numbers of a's and b's of length 2n there are C(2n, n). For strings generated by S → aSb + ε with length exactly L: 1 if L is even, else 0. A systematic method is a recurrence on the length by splitting on the first rule used."""),
               dict(h="Proof of correctness", md="""To prove a grammar generates exactly L: show every string derived is in L (induct on derivation length) and every string of L is derived (induct on string length). For S → aSbS + bSaS + ε and equal counts: a nonempty balanced string starts with a or b; say a; scan to the first point where the counts return to equal, giving a S1 b S2 with both parts balanced. The same style of argument applies to Dyck words and other nested languages.""")],
         examples=[Ex("Balanced parentheses", "How many balanced parenthesis strings of length 6 does S → SS + (S) + ε generate? (use a for open and b for close in the generator)", ["Catalan C_3 = 5."], "**5**", verify=lambda: len([w for w in language({"S": ["SS", "aSb", ""]}, 6) if len(w) == 6])),
                   Ex("Palindromes", "How many palindromes of length 7 over {a, b} exist?", ["Choose the first 4 symbols: 2^4 = 16."], "**16**", verify=lambda: len([w for w in language({"S": ["aSa", "bSb", "a", "b", ""]}, 7) if len(w) == 7])),
                   Ex("a^n b^2n", "How many strings of length at most 12 does S → aSbb + ε generate?", ["Lengths 3n ≤ 12 gives n = 0..4."], "**5**", verify=lambda: len(language({"S": ["aSbb", ""]}, 12))),
                   Ex("Unequal counts", "Grammar S → aSb + A + B, A → aA + a, B → bB + b generates a^i b^j with i ≠ j. How many such strings of length 5 exist?", ["i + j = 5 gives pairs (0..5, 5..0); remove i = j which is impossible for odd length.", "6 strings."], "**6**", verify=lambda: len([w for w in language({"S": ["aSb", "A", "B"], "A": ["aA", "a"], "B": ["bB", "b"]}, 5) if len(w) == 5])),
                   Ex("Dyck words", "How many strings of length 8 have equal numbers of a's and b's in a way that every prefix has at least as many a's as b's?", ["Catalan C_4 = 14."], "**14**", verify=lambda: math.comb(8, 4) // 5)],
         traps=[("Using one grammar for 'not equal' without a union", "Treat n > m and n < m as two cases and join them."),
                ("Counting palindromes of even length as 2^n", "Only the first half is free: 2^(n/2)."),
                ("Mixing Dyck words with all equal-count strings", "Dyck words (prefix condition) are Catalan; all equal-count strings are binomial.")],
         quick=[("Balanced strings of length 2n number", ["2^n", "C(2n, n)", "the Catalan number C_n", "n!"], 2, "Dyck words."),
                ("Palindromes of length 6 over 3 symbols", ["9", "27", "36", "729"], 1, "3^3."),
                ("a^n b^2n is generated by", ["S → aSb + ε", "S → aSbb + ε", "S → aaSb + ε", "S → SS"], 1, "Two b's per a."),
                ("Language with unequal a and b counts can be built using", ["union of two cases", "a single rule S → aSb", "a DFA", "no grammar"], 0, "Cases n > m and n < m.")],
         summary=["Match nested parts with S → aSb; join with concatenation.", "'Or' and 'not equal' become unions.", "Balanced strings of length 2n: Catalan C_n.", "Equal-count strings: C(2n, n).", "Prove a grammar by induction in both directions."],
         widget="grammar", hint="", subs=["Counting strings", "Grammar design counts"], weight=5)
