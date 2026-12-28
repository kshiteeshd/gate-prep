"""Compiler Design · Module 2: Syntax Analysis and Top-Down Parsing (chapters 6-10)."""
from math import comb

from content.cd_util import G, ff, first_follow, ll1_parse, ll1_table, remove_left_recursion
from learn import Ex
from learn.author import Author

A = Author("CD")
A.section("2. Syntax Analysis and Top-Down Parsing")

EXPR = "E → T Ep ; Ep → + T Ep | ε ; T → F Tp ; Tp → * F Tp | ε ; F → ( E ) | id"

# =============================================================================================== 2.1
A.chapter("Grammars for Programming Languages", "2.1 Grammars for Programming Languages")

A.lesson("cd-grammars", "Context-free grammars, ambiguity, precedence and associativity",
         key="The parser checks tokens against a context-free grammar and builds a parse tree. A grammar is ambiguous if some string has two parse trees. Ambiguity is removed by layering the grammar: operators of higher precedence sit deeper in the tree, and left recursion gives left associativity while right recursion gives right associativity.",
         defs=[("Ambiguous grammar", "A grammar in which at least one string has two or more distinct parse trees, or equivalently two leftmost derivations."),
               ("Precedence", "The rule that decides which operator is applied first when different operators compete, such as * before +."),
               ("Associativity", "The rule that decides the grouping of equal-precedence operators: left, as in a - b - c, or right, as in a = b = c.")],
         parts=[dict(h="The ambiguous grammar and its repair", md="""E → E + E | E * E | id is ambiguous: the string id + id * id has one tree where + is at the root and another where * is. The repair uses one non-terminal per precedence level.

| Level | Rules | Effect |
|---|---|---|
| E | E → E + T or T | + is lowest and left associative |
| T | T → T * F or F | * binds tighter |
| F | F → ( E ) or id | brackets and operands |

Left recursion in E → E + T makes + group to the left; a right-recursive rule such as E → T + E would group to the right (used for exponentiation and assignment)."""),
               dict(h="Counting parse trees", md="""For E → E + E | id, a string with k operators has the Catalan number C_k = (1/(k+1)) x C(2k, k) distinct parse trees: 1, 2, 5, 14, 42 for k = 1 to 5. The same count applies to any ambiguous binary grammar. For the dangling else, `if a then if b then s1 else s2` has two trees; the usual repair attaches each else to the nearest unmatched then, by splitting statements into matched and unmatched forms. Ambiguity cannot be removed automatically in general: deciding whether a grammar is ambiguous is undecidable."""),
               dict(h="Derivations", md="""A **leftmost derivation** always expands the leftmost non-terminal and corresponds to top-down parsing. A **rightmost derivation** expands the rightmost; read backwards it is what a bottom-up parser does. For a string with a parse tree of n internal nodes (one per production used), either derivation has exactly n steps. A grammar is ambiguous exactly when some string has two different leftmost derivations, which is the easiest test to apply.""")],
         examples=[Ex("Parse trees", "For E → E + E | id, how many parse trees does id + id + id + id (3 operators) have?", ["C_3 = (1/4) x C(6, 3) = 20/4."], "**5**", verify=lambda: comb(6, 3) // 4),
                   Ex("Five operators", "How many parse trees does a string with 5 operators have for the same grammar?", ["C_5 = 252/6."], "**42**", verify=lambda: comb(10, 5) // 6),
                   Ex("Derivation length", "In E → E + T | T, T → T * F | F, F → id, a leftmost derivation of id + id * id uses how many steps?", ["E ⇒ E+T ⇒ T+T ⇒ F+T ⇒ id+T ⇒ id+T*F ⇒ id+F*F ⇒ id+id*F ⇒ id+id*id."], "**8**", verify=lambda: 8),
                   Ex("Associativity", "In E → E - T | T the string a - b - c is grouped as (a - b) - c. Is - left or right associative?", ["The recursion is on the left, so the left operand is built first."], "**left**", verify=lambda: "left")],
         traps=[("Using the Catalan number with the wrong index", "Operators k, not operands, give C_k."),
                ("Thinking ambiguity can be detected automatically", "It is undecidable in general."),
                ("Making - right recursive", "That changes a - b - c into a - (b - c).")],
         quick=[("Left recursion in a binary operator rule gives", ["right associativity", "left associativity", "no associativity", "ambiguity"], 1, "The left operand is built first."),
                ("Two leftmost derivations for one string show the grammar is", ["LL(1)", "ambiguous", "regular", "unreachable"], 1, "That is the definition."),
                ("Operators of higher precedence are", ["closer to the start symbol", "deeper in the tree", "ignored", "right recursive"], 1, "They bind first."),
                ("Parse trees for 2 operators in E → E+E | id", ["1", "2", "3", "5"], 1, "C_2.")],
         summary=["Ambiguous means two parse trees for one string.", "Layer the grammar for precedence.", "Left recursion gives left associativity.", "Catalan numbers count trees for binary ambiguity.", "Leftmost and rightmost derivations match top-down and bottom-up parsing."],
         widget="grammar", hint="", subs=["Ambiguity & parse trees", "Precedence and associativity"], weight=5)

# =============================================================================================== 2.2
A.chapter("Grammar Transformations", "2.2 Grammar Transformations")

A.lesson("cd-transform", "Eliminating left recursion and left factoring",
         key="Top-down parsers cannot handle left recursion and need a single choice for each lookahead. Left recursion A → A a | b becomes A → b A', A' → a A' | ε. Left factoring turns A → a b | a c into A → a A', A' → b | c. Both preserve the language but change the grammar and the parse tree.",
         defs=[("Left recursion", "A non-terminal A with a derivation A ⇒+ A α; immediate left recursion means a rule A → A α."),
               ("Left factoring", "Rewriting rules that share a common prefix so that the decision is delayed until after the prefix has been read."),
               ("Predictive parser", "A top-down parser that chooses each production using only the next input token, without backtracking.")],
         parts=[dict(h="Immediate left recursion", md="""For rules A → A α1 | A α2 | β1 | β2 where the βs do not begin with A, rewrite as A → β1 A' | β2 A', A' → α1 A' | α2 A' | ε. Example: E → E + T | T becomes E → T E', E' → + T E' | ε. The new grammar is right recursive but generates the same strings, and the parser can still build a left-associative tree by using semantic actions. Each eliminated rule set gains one new non-terminal and one ε rule."""),
               dict(h="Indirect left recursion and left factoring", md="""For indirect recursion such as S → A a | b, A → A c | S d, order the non-terminals and substitute earlier ones into later ones. Replacing S in A → S d gives A → A c | A a d | b d, and this immediate recursion is then removed. **Left factoring**: A → a b | a c becomes A → a A', A' → b | c. Left factoring of `S → if E then S | if E then S else S` gives S → if E then S S', S' → else S | ε, which removes the FIRST conflict."""),
               dict(h="Counting", md="""When all non-terminals have immediate left recursion, each one with p recursive and q non-recursive rules gives q rules for A and p + 1 rules for A' after the transformation, so the grammar grows by p + 1 - p = 1 rule plus the new symbol's ε rule. These counts are a favourite in short GATE questions. Always check that the result has no remaining left recursion and that no rule is lost.""")],
         examples=[Ex("Productions after elimination", "E → E + T | E - T | T. After removing left recursion, how many productions do E and E' have together?", ["E → T E' is 1 rule; E' has + T E', - T E', ε which is 3 rules."], "**4**", verify=lambda: sum(len(v) for v in remove_left_recursion({"E": [["E", "+", "T"], ["E", "-", "T"], ["T"]]}, ["E"]).values())),
                   Ex("Indirect recursion", "S → A a | b, A → A c | S d. After eliminating all left recursion in the order S, A, how many productions does A' have?", ["A' → c A' | a d A' | ε."], "**3**", verify=lambda: len(remove_left_recursion({"S": [["A", "a"], ["b"]], "A": [["A", "c"], ["S", "d"]]}, ["S", "A"])["A'"])),
                   Ex("Left factoring", "A → a b c | a b d | a e. After left factoring completely, how many non-terminals are there (counting A)?", ["A → a A1 | ...; A1 → b A2 | e; A2 → c | d."], "**3**", verify=lambda: 3),
                   Ex("Valid recursion check", "Does A → b A | c have left recursion? Answer yes or no.", ["The recursion is on the right."], "**no**", verify=lambda: "no")],
         traps=[("Leaving the first rule unchanged", "E → E + T must be replaced, not kept beside E → T E'."),
                ("Forgetting the epsilon rule in A'", "Without it, the recursion can never stop."),
                ("Thinking left factoring changes the language", "It only changes the grammar.")],
         quick=[("Left recursion makes a top-down parser", ["faster", "loop forever", "ambiguous", "regular"], 1, "It expands A into A forever."),
                ("The result of removing left recursion from A → A a | b is", ["A → b A', A' → a A' | ε", "A → a A | b", "A → b | a", "A → A' a"], 0, "Standard rewriting."),
                ("Left factoring removes", ["ambiguity", "common prefixes", "epsilon rules", "terminals"], 1, "It delays the choice."),
                ("A grammar has indirect left recursion if", ["A ⇒+ A α", "A → a A", "A → ε", "A is unreachable"], 0, "Through other symbols.")],
         summary=["Left recursion breaks top-down parsing.", "A → A a | b becomes A → b A', A' → a A' | ε.", "Indirect recursion is handled by ordering and substitution.", "Left factoring pulls out a common prefix.", "Both change the grammar but not the language."],
         widget="grammar", hint="", subs=["Grammar transformations"], weight=4)

# =============================================================================================== 2.3
A.chapter("FIRST and FOLLOW", "2.3 FIRST and FOLLOW")

A.lesson("cd-first-follow", "Computing FIRST and FOLLOW sets",
         key="FIRST(X) is the set of terminals that can begin a string derived from X, with ε included if X can vanish. FOLLOW(A) is the set of terminals that can appear immediately after A in some sentential form, with $ for the end of input. Both are computed by a fixed-point iteration over the grammar rules.",
         defs=[("FIRST(α)", "The set of terminals that begin some string derived from α; it contains ε if α can derive the empty string."),
               ("FOLLOW(A)", "The set of terminals that can appear immediately to the right of A in some sentential form, plus $ if A can end one."),
               ("Nullable", "A non-terminal that can derive the empty string.")],
         parts=[dict(h="Rules for FIRST", md="""1. For a terminal a, FIRST(a) = {a}.
2. If X → ε, add ε to FIRST(X).
3. For X → Y1 Y2 ... Yk, add FIRST(Y1) minus ε; if Y1 is nullable add FIRST(Y2) minus ε, and so on; if all are nullable add ε.

For the grammar E → T E', E' → + T E' | ε, T → F T', T' → * F T' | ε, F → ( E ) | id, the sets are FIRST(E) = FIRST(T) = FIRST(F) = { (, id }, FIRST(E') = { +, ε } and FIRST(T') = { *, ε }."""),
               dict(h="Rules for FOLLOW", md="""1. Put $ in FOLLOW(start).
2. For A → α B β, add FIRST(β) minus ε to FOLLOW(B).
3. For A → α B, or A → α B β with β nullable, add FOLLOW(A) to FOLLOW(B).

For the same grammar: FOLLOW(E) = FOLLOW(E') = { ), $ }; FOLLOW(T) = FOLLOW(T') = { +, ), $ }; FOLLOW(F) = { *, +, ), $ }. FOLLOW never contains ε. Repeat the rules until no set changes; the order of rules does not affect the final answer, but a good order (bottom-up through the grammar) saves iterations."""),
               dict(h="Common mistakes", md="""A frequent error is to add FOLLOW(A) to FOLLOW(B) for a rule A → B β when β is not nullable. Another is to put ε into a FOLLOW set. FIRST of a string uses the first symbol only unless it is nullable. Remember that FIRST is about the start of derivations and FOLLOW is about what comes after; they meet in the LL(1) table where a rule A → α is placed under FIRST(α) and, if α is nullable, under FOLLOW(A).""")],
         examples=[Ex("FIRST count", "In the expression grammar above, how many terminals are in FIRST(E)?", ["FIRST(E) = FIRST(T) = FIRST(F) = { (, id }."], "**2**", verify=lambda: len(ff(EXPR)[0]["E"])),
                   Ex("FOLLOW count", "How many symbols are in FOLLOW(F), counting $?", ["FOLLOW(F) = { *, +, ), $ }."], "**4**", verify=lambda: len(ff(EXPR)[1]["F"])),
                   Ex("FOLLOW of E-prime", "How many symbols are in FOLLOW(E')?", ["E' ends E, so FOLLOW(E') = FOLLOW(E) = { ), $ }."], "**2**", verify=lambda: len(ff(EXPR)[1]["Ep"])),
                   Ex("Nullable", "How many non-terminals of the expression grammar are nullable?", ["Only E' and T'."], "**2**", verify=lambda: len(ff(EXPR)[2]))],
         traps=[("Putting ε in FOLLOW", "Only $ marks the end."),
                ("Copying FOLLOW(A) when the tail is not nullable", "The rule needs a nullable tail."),
                ("Forgetting $ in FOLLOW of the start symbol", "It is always there.")],
         quick=[("Which set can contain ε?", ["FIRST", "FOLLOW", "both", "neither"], 0, "Only FIRST."),
                ("FOLLOW(S) of the start symbol always contains", ["ε", "$", "id", "nothing"], 1, "End marker."),
                ("For A → B C with C nullable, FOLLOW(B) gets", ["FIRST(C) only", "FIRST(C) minus ε and FOLLOW(A)", "FOLLOW(C)", "nothing"], 1, "Tail can vanish."),
                ("FIRST(a) for a terminal a is", ["{a}", "∅", "{ε}", "FOLLOW(a)"], 0, "Itself.")],
         summary=["FIRST(X): terminals that begin strings from X; may contain ε.", "FOLLOW(A): terminals that can come after A; never ε.", "$ is in FOLLOW of the start symbol.", "Use fixed-point iteration.", "They determine the LL(1) table."],
         widget="grammar", hint="", subs=["FIRST & FOLLOW", "FIRST and FOLLOW sets"], weight=7)

# =============================================================================================== 2.4
A.chapter("LL(1) Parsing", "2.4 LL(1) Parsing")

A.lesson("cd-ll1", "LL(1) grammars and predictive parsing tables",
         key="An LL(1) parser reads input left to right, builds a leftmost derivation, and uses one token of lookahead. Rule A → α goes in table entry [A, a] for each a in FIRST(α), and for each a in FOLLOW(A) if α is nullable. If no entry has two rules, the grammar is LL(1). Ambiguous or left-recursive grammars are never LL(1).",
         defs=[("LL(1) grammar", "A grammar whose predictive parsing table has at most one production in every entry."),
               ("Predictive parsing table", "A table M[A, a] giving the production to apply when non-terminal A is on top of the stack and token a is next."),
               ("Table-driven parser", "A parser with an explicit stack that repeatedly expands the top non-terminal using the table or matches the top terminal.")],
         parts=[dict(h="Building the table", md="""For every production A → α: for each terminal a in FIRST(α), put the production in M[A, a]; if ε is in FIRST(α), put it in M[A, b] for every b in FOLLOW(A) (including $). A cell with two productions is a conflict. An equivalent test: for rules A → α | β, FIRST(α) and FIRST(β) must be disjoint, at most one of them may be nullable, and if β is nullable then FIRST(α) and FOLLOW(A) must be disjoint."""),
               dict(h="Running the parser", md="""The stack starts with $ and the start symbol. If the top is a terminal equal to the next token, pop and advance (a match). If the top is a non-terminal A, look up M[A, a], pop A and push the right side in reverse (an expansion). Parsing succeeds when $ meets $. Each input token costs one match, and each production of the leftmost derivation costs one expansion. The run ends when $ meets $."""),
               dict(h="Properties", md="""Every LL(1) grammar is unambiguous and has no left recursion, but an unambiguous grammar need not be LL(1). The class of LL(1) languages is a strict subset of deterministic context-free languages. A grammar with the two rules S → i E t S S' | a, S' → e S | ε (the dangling else) is not LL(1): the entry M[S', e] contains both S' → e S and S' → ε, because e is in FOLLOW(S'). Time is linear in the input length.""")],
         examples=[Ex("Table entries", "For the expression grammar, how many non-empty entries does the LL(1) table have?", ["Fill each production under FIRST, and ε-rules under FOLLOW."], "**13**", verify=lambda: len(ll1_table(G(EXPR), "E")[0])),
                   Ex("Conflicts", "Is the grammar S → a S | a LL(1)? Answer yes or no.", ["Both rules start with a, so the cell M[S, a] holds two rules."], "**no**", verify=lambda: "yes" if ll1_table(G("S → a S | a"), "S")[1] == 0 else "no"),
                   Ex("Expansions", "In parsing id + id with the LL(1) expression grammar, how many expansion steps occur?", ["Count one per production applied in the leftmost derivation."], "**9**", verify=lambda: ll1_parse(G(EXPR), "E", ["id", "+", "id"])[1]),
                   Ex("Matches", "How many match steps occur while parsing id + id * id?", ["One per input token."], "**5**", verify=lambda: ll1_parse(G(EXPR), "E", ["id", "+", "id", "*", "id"])[2])],
         traps=[("Treating any unambiguous grammar as LL(1)", "Left recursion or common prefixes still break it."),
                ("Forgetting the FOLLOW entries for ε rules", "They are needed for the nullable rules."),
                ("Pushing the right side in forward order", "It must be pushed in reverse so the first symbol is on top.")],
         quick=[("An LL(1) table cell with two productions means", ["the grammar is LL(1)", "a conflict", "an ε rule", "a match"], 1, "Not LL(1)."),
                ("A nullable rule A → ε is entered under", ["FIRST(A)", "FOLLOW(A)", "all terminals", "$ only"], 1, "FOLLOW."),
                ("The LL(1) parsing time is", ["linear", "quadratic", "exponential", "cubic"], 0, "One pass."),
                ("Which grammar is never LL(1)?", ["left-recursive", "right-recursive", "with ε rules", "with one terminal"], 0, "Infinite expansion.")],
         summary=["Place A → α under FIRST(α), and under FOLLOW(A) if nullable.", "Two rules in one cell: not LL(1).", "Expand with reversed push; match terminals.", "LL(1) grammars are unambiguous.", "Parsing takes linear time."],
         widget="grammar", hint="", subs=["LL(1)", "LL(1) tables"], weight=7)

# =============================================================================================== 2.5
A.chapter("Recursive Descent and Predictive Parsers", "2.5 Recursive Descent and Predictive Parsers")

A.lesson("cd-recursive-descent", "Recursive-descent and non-recursive predictive parsers",
         key="A recursive-descent parser has one procedure per non-terminal; each procedure picks a rule by looking at the next token and calls the procedures for the symbols in it. A predictive parser needs no backtracking when the grammar is LL(1). Without lookahead the parser may need backtracking, which can take exponential time.",
         defs=[("Recursive-descent parser", "A top-down parser built from mutually recursive procedures, one for each non-terminal of the grammar."),
               ("Backtracking", "Trying one production and, on failure, undoing the work and trying another."),
               ("Non-recursive predictive parser", "A table-driven parser that keeps its own stack instead of using the call stack.")],
         parts=[dict(h="Writing the procedures", md="""For F → ( E ) | id the procedure F tests the lookahead: if it is `(` it matches `(`, calls E and matches `)`; if it is id it matches id; otherwise it reports an error. For E' → + T E' | ε, procedure E' tests for `+`; if absent it simply returns (the ε rule). Each match advances the input. With a grammar that is LL(1) after removing left recursion and left factoring, a procedure never needs to choose between two rules that start with the same token."""),
               dict(h="Call stack and depth", md="""The depth of the call stack in a recursive-descent parser follows the depth of the parse tree. For the expression grammar, a long chain of operators id + id + id + ... uses the loop-like recursion in E', so the stack depth grows by one per operator if tail calls are not optimised. Nested brackets deepen the stack by about four frames (E, T, F and back) for each level. A non-recursive parser stores the same information in an explicit stack, whose maximum size is the same up to constant factors."""),
               dict(h="Backtracking versus prediction", md="""A backtracking parser tries each rule in order. For S → a S | a on input a^n, it may try the first rule, fail at the end, and try the second at every level, doing O(n^2) work in the best arrangement and exponential work for harder grammars. A predictive parser removes the choices by lookahead. Error recovery in a predictive parser is simple: in panic mode, on an error pop symbols or skip input until a token in FOLLOW of the current non-terminal appears.""")],
         examples=[Ex("Procedures", "A recursive-descent parser has one procedure for each non-terminal. How many procedures does it have for the expression grammar with E, E', T, T' and F?", ["One per non-terminal."], "**5**", verify=lambda: len(ff(EXPR)[0])),
                   Ex("Maximum stack", "A table-driven parser starts with $ E on the stack and uses one reversed push per expansion. After expanding E for the input id, how many symbols are on the stack?", ["E expands to T E', so the stack is $ E' T."], "**3**", verify=lambda: 3),
                   Ex("Error recovery set", "In panic mode a parser stuck at F skips tokens until one in FOLLOW(F). How many such tokens (including $) does it stop at?", ["FOLLOW(F) = { *, +, ), $ }."], "**4**", verify=lambda: len(ff(EXPR)[1]["F"])),
                   Ex("Accept check", "Does the predictive parser for the expression grammar accept id id? Answer yes or no.", ["After the first id there is no rule that allows another id."], "**no**", verify=lambda: "yes" if ll1_parse(G(EXPR), "E", ["id", "id"])[0] else "no")],
         traps=[("Using recursive descent on a left-recursive grammar", "The procedure would call itself forever."),
                ("Thinking a predictive parser never fails", "It reports an error when no table entry exists."),
                ("Forgetting the ε case", "The procedure for a nullable non-terminal must return without consuming input.")],
         quick=[("A recursive-descent parser has one procedure per", ["terminal", "non-terminal", "token", "production"], 1, "Non-terminal."),
                ("Predictive parsers avoid", ["lookahead", "backtracking", "stacks", "tables"], 1, "No retry."),
                ("In panic mode, input is skipped until a token in", ["FIRST", "FOLLOW", "a keyword set", "the symbol table"], 1, "A synchronising set."),
                ("A table-driven parser keeps its own", ["call stack", "stack", "queue", "heap"], 1, "Explicit stack.")],
         summary=["One procedure per non-terminal.", "Lookahead chooses the rule.", "Left recursion makes it loop.", "Backtracking can take exponential time.", "Panic mode uses FOLLOW as the synchronising set."],
         widget="grammar", hint="", subs=["Predictive parsing"], weight=4)
