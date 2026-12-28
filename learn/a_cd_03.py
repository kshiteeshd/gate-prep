"""Compiler Design · Module 3: Bottom-Up Parsing (chapters 11-15)."""
from content.cd_util import G, classify, count_reductions, lr0, lr_conflicts
from learn import Ex
from learn.author import Author

A = Author("CD")
A.section("3. Bottom-Up Parsing")

LEFT = "E → E + T | T ; T → T * F | F ; F → ( E ) | id"
G5 = "S → L = R | R ; L → * R | id ; R → L"
G6 = "S → C C ; C → c C | d"

# =============================================================================================== 3.1
A.chapter("Shift-Reduce Parsing and Handles", "3.1 Shift-Reduce Parsing and Handles")

A.lesson("cd-shift-reduce", "Shift-reduce parsing, handles and viable prefixes",
         key="A bottom-up parser builds the parse tree from the leaves to the root, tracing a rightmost derivation in reverse. It keeps a stack and uses four actions: shift the next token, reduce by a production, accept, or report an error. At each reduction it replaces a handle, the right side of a production whose reduction leads back to the start symbol.",
         defs=[("Handle", "A substring that matches the right side of a production and whose reduction to the left side is one step of a reverse rightmost derivation."),
               ("Viable prefix", "A prefix of a right-sentential form that does not extend beyond the right end of its handle; these are exactly the stack contents of a valid parse."),
               ("Shift-reduce conflict", "A parser state in which the parser cannot decide whether to shift the next token or reduce.")],
         parts=[dict(h="The four actions", md="""The stack starts with $ and the input ends with $. **Shift** pushes the next token. **Reduce** pops the symbols of a handle and pushes the left side. **Accept** happens when the stack holds $ and the start symbol and the input is $. **Error** is reported when no action applies. For E → E + T | T, T → T * F | F, F → ( E ) | id and the input `id + id`, the actions are: shift id, reduce F, reduce T, reduce E, shift +, shift id, reduce F, reduce T, reduce E (by E + T), accept."""),
               dict(h="Counting steps", md="""Every input token is shifted exactly once, so the number of shifts equals the number of tokens (not counting $). The number of reductions equals the number of internal nodes of the parse tree, that is the number of productions used. For the expression grammar, `id + id * id` has 5 shifts and 8 reductions: three F nodes, two unit steps T → F, one T → T * F, one E → T and one E → E + T. Always count with the same grammar the question gives; a different grammar changes the number of reductions but not the number of shifts."""),
               dict(h="Handles and conflicts", md="""A handle is the leftmost substring that can be reduced as part of a rightmost derivation read backwards; it is always at the top of the stack, so the parser never needs to look deeper. Choosing between shifting and reducing is the difficulty. A **shift-reduce conflict** arises in ambiguous grammars such as E → E + E | id: after E + E with + next, the parser can reduce (left associative) or shift (right associative). A **reduce-reduce conflict** arises when two different productions have the same right side in the current state.""")],
         examples=[Ex("Shifts", "How many shift actions parse id + id * id with the expression grammar?", ["One shift per token: id, +, id, *, id."], "**5**", verify=lambda: 5),
                   Ex("Reductions", "How many reductions (not counting accept) parse id + id * id with E → E + T | T, T → T * F | F, F → ( E ) | id?", ["Three F → id, two T → F, one T → T * F, one E → T and one E → E + T."], "**8**", verify=lambda: count_reductions(["id", "+", "id", "*", "id"])),
                   Ex("With brackets", "How many reductions parse ( id ) with the same grammar?", ["F → id, T → F, E → T, F → ( E ), T → F, E → T."], "**6**", verify=lambda: count_reductions(["(", "id", ")"])),
                   Ex("Stack content", "After shifting id in the start of a parse, the parser reduces the top of the stack by F → id. What is on the stack after that reduction (besides $)?", ["id is replaced by its left side."], "**F**", verify=lambda: "F")],
         traps=[("Counting accept as a reduction", "Accept is a separate action."),
                ("Thinking the handle can be anywhere in the stack", "It is always at the top."),
                ("Mixing shifts with reductions in the count", "Shifts equal tokens; reductions equal tree nodes.")],
         quick=[("Bottom-up parsing traces", ["a leftmost derivation", "a rightmost derivation in reverse", "a random derivation", "the symbol table"], 1, "Reverse rightmost."),
                ("The handle is found", ["anywhere in the stack", "at the top of the stack", "at the bottom", "in the input"], 1, "Top."),
                ("Shifts needed for n tokens", ["n", "n - 1", "2n", "n + 1"], 0, "One per token."),
                ("A reduce-reduce conflict means", ["two possible reductions", "shift versus reduce", "a missing token", "an empty stack"], 0, "Two productions fit.")],
         summary=["Shift, reduce, accept, error.", "The handle is at the top of the stack.", "Shifts equal the number of tokens.", "Reductions equal the number of tree nodes.", "Conflicts arise from ambiguity or insufficient lookahead."],
         widget="grammar", hint="", subs=["Shift-reduce counts", "Handles and conflicts"], weight=6)

# =============================================================================================== 3.2
A.chapter("Operator Precedence Parsing", "3.2 Operator Precedence Parsing")

A.lesson("cd-operator-precedence", "Operator-precedence parsing",
         key="An operator grammar has no ε rules and no two adjacent non-terminals on any right side. The parser uses a table of precedence relations between terminals: a <· b means a yields precedence to b (shift), a ·> b means a takes precedence (reduce), and a ≐ b means they are in the same handle. It is simple but handles only a small class of grammars.",
         defs=[("Operator grammar", "A grammar with no ε productions in which no right side has two consecutive non-terminals."),
               ("Precedence relation", "One of <·, ≐, ·> between two terminals that tells the parser whether to shift or reduce."),
               ("Operator-precedence parser", "A shift-reduce parser driven by a table of relations between consecutive terminals rather than by states.")],
         parts=[dict(h="Relations", md="""For E → E + E | E * E | id with * above + and both left associative, the table over the terminals + * id $ is built from two rules. If operator a has lower precedence than b, then a <· b and b ·> a. For equal precedence with left associativity, a ·> a. The end marker $ gives $ <· every terminal and every terminal ·> $. The identifier id is ·> every operator and $; every operator and $ is <· id. The table has (t + 1)^2 entries for t terminals plus the end marker, with a few entries empty, where an empty entry means error."""),
               dict(h="Parsing", md="""The parser compares the topmost terminal on the stack with the next input terminal. If the relation is <· or ≐, it shifts. If it is ·>, it reduces: it pops until the relation between the stack's top terminal and the terminal below it is <·. The popped symbols are the handle. For id + id * id the parser shifts id, reduces it (id ·> +), shifts + and id, reduces id; sees + <· *, so shifts *, shifts id and reduces; then * ·> $ reduces the product, and + ·> $ reduces the sum. Precedence thus appears directly in the table."""),
               dict(h="Limits and precedence functions", md="""The method cannot handle a unary minus well, because the same token has two roles, and it does not check that the non-terminals are right: it may accept some invalid input. It is used for expressions in hand-written compilers. **Precedence functions** f and g replace the table by two integer vectors with f(a) < g(b) when a <· b, f(a) > g(b) when a ·> b; they save space but lose the ability to detect some errors.""")],
         examples=[Ex("Table size", "An operator grammar has 4 terminals. Including the end marker $, how many entries does the full precedence table have?", ["(4 + 1) x (4 + 1)."], "**25**", verify=lambda: 5 * 5),
                   Ex("Relation", "With * binding tighter than +, what is the relation between + and *: <, > or =?", ["+ has lower precedence than *, so + yields to *."], "**<**", verify=lambda: "<"),
                   Ex("Left associativity", "For left-associative -, what is the relation of - to a following -: <, > or =?", ["Reduce the first - before shifting the second."], "**>**", verify=lambda: ">"),
                   Ex("Operator grammar test", "Is E → E A E | id, A → + | * an operator grammar? Answer yes or no.", ["In E A E the symbols E and A are adjacent non-terminals.", "So the grammar is not an operator grammar."], "**no**", verify=lambda: "no")],
         traps=[("Putting ε rules in an operator grammar", "They are forbidden."),
                ("Reading <· as less than in value", "It is a parser instruction: shift."),
                ("Forgetting the relation of $", "$ <· every terminal and every terminal ·> $.")],
         quick=[("a ·> b tells the parser to", ["shift", "reduce", "accept", "stop"], 1, "Handle ends here."),
                ("An operator grammar may not have", ["terminals", "two adjacent non-terminals", "recursion", "alternatives"], 1, "By definition."),
                ("For + below * the relation of + to * is", ["·>", "<·", "≐", "undefined"], 1, "Shift the higher operator."),
                ("The relation of id to + is", ["<·", "·>", "≐", "none"], 1, "Reduce the operand.")],
         summary=["Operator grammars: no ε and no adjacent non-terminals.", "Three relations: <·, ≐, ·>.", "<· shifts, ·> reduces.", "Lower precedence yields to higher.", "Simple but limited."],
         widget="grammar", hint="", subs=["Operator precedence"], weight=3)

# =============================================================================================== 3.3
A.chapter("LR(0) and SLR(1) Parsers", "3.3 LR(0) and SLR(1) Parsers")

A.lesson("cd-lr0-slr", "LR(0) items, the canonical collection and SLR(1) tables",
         key="An LR parser reads input left to right and produces a rightmost derivation in reverse, using a deterministic automaton of item sets as its state. An LR(0) item is a production with a dot. SLR(1) builds the same automaton but reduces by A → α only when the next token is in FOLLOW(A), which removes many LR(0) conflicts.",
         defs=[("LR(0) item", "A production with a dot marking how much of its right side has been seen, such as A → α · β."),
               ("Closure and goto", "Closure adds items for every non-terminal after a dot; goto(I, X) moves the dot over X in all items of I that allow it and takes the closure."),
               ("SLR(1) parser", "An LR parser that places a reduce action for A → α under every terminal in FOLLOW(A).")],
         parts=[dict(h="Building the automaton", md="""Augment the grammar with S' → S. Start with closure({S' → ·S}). For each set I and each symbol X after a dot, compute goto(I, X); new sets become new states. For S → C C, C → c C | d the automaton has 7 states (I0 to I6). The number of states is the number of distinct item sets, so any variation in the grammar changes the count. A state with an item A → α· (a complete item) calls for a reduction; a state with an item A → α · a β calls for a shift on a."""),
               dict(h="Conflicts", md="""In an **LR(0)** parser a state with a complete item and any other item conflicts, since no lookahead is used: either two reductions (reduce-reduce) or a reduction beside a shift (shift-reduce). **SLR(1)** resolves reductions by FOLLOW: A → α· reduces only on tokens in FOLLOW(A). A conflict remains if FOLLOW(A) overlaps the shift tokens of the state or the FOLLOW set of another reducible item. For S → L = R | R, L → * R | id, R → L the state with S → L · = R and R → L · conflicts, because = is in FOLLOW(R); so the grammar is not SLR(1)."""),
               dict(h="Parser tables", md="""The ACTION table has a row per state and a column per terminal (plus $), with entries shift s, reduce r, accept or blank; the GOTO table has a column per non-terminal. A table with a state of 12 rows for the expression grammar needs 12 x (terminals + 1) action cells and 12 x non-terminals goto cells. Parsing cost is linear in the input. An LR parser can detect a syntax error as soon as it appears, no later than reading the offending token, because a blank cell is an error.""")],
         examples=[Ex("LR(0) states", "How many states does the canonical LR(0) automaton have for S → C C, C → c C | d (augmented)?", ["Build closure and goto sets."], "**7**", verify=lambda: lr0(G(G6), "S")[1].__len__()),
                   Ex("Expression grammar states", "How many LR(0) states does E → E + T | T, T → T * F | F, F → ( E ) | id have?", ["Twelve item sets."], "**12**", verify=lambda: len(lr0(G(LEFT), "E")[1])),
                   Ex("SLR check", "Is S → L = R | R, L → * R | id, R → L SLR(1)? Answer yes or no.", ["The state after L has S → L · = R and R → L ·, and = is in FOLLOW(R)."], "**no**", verify=lambda: "yes" if classify(G5)["slr"] else "no"),
                   Ex("LR(0) conflict states", "In how many LR(0) states of the expression grammar does the plain LR(0) rule give a conflict?", ["The state after E (S' → E ·, E → E · + T) and the state after T (E → T ·, T → T · * F) conflict."], "**2**", verify=lambda: lr_conflicts(G(LEFT), "E")[1])],
         traps=[("Forgetting the augmented production", "The accept state needs S' → S ·."),
                ("Using FOLLOW of the wrong non-terminal", "Use FOLLOW of the left side of the reduced production."),
                ("Counting states of the wrong grammar", "State counts depend on the exact productions.")],
         quick=[("An item A → α · is", ["a shift item", "a complete item", "an error", "an ε rule"], 1, "Dot at the end."),
                ("SLR(1) reduces A → α on tokens in", ["FIRST(A)", "FOLLOW(A)", "FIRST(α)", "all tokens"], 1, "FOLLOW."),
                ("LR(0) parsers use lookahead of", ["0 tokens", "1 token", "2 tokens", "all tokens"], 0, "None."),
                ("The accept state contains", ["S' → S ·", "S → · S'", "ε", "no items"], 0, "Augmented rule complete.")],
         summary=["LR(0) items put a dot in a production.", "Closure and goto build the automaton.", "Complete items call for reduction.", "SLR(1) reduces only on FOLLOW tokens.", "Conflicts remain when FOLLOW overlaps shift tokens."],
         widget="grammar", hint="", subs=["LR parsing", "LR items"], weight=7)

# =============================================================================================== 3.4
A.chapter("CLR(1) and LALR(1) Parsers", "3.4 CLR(1) and LALR(1) Parsers")

A.lesson("cd-clr-lalr", "Canonical LR(1) and LALR(1) parsers",
         key="A canonical LR(1) item carries a lookahead: [A → α · β, a] means that after reducing to A the next token will be a. This makes CLR(1) the most powerful of the deterministic table methods but gives many states. LALR(1) merges CLR(1) states with the same core and the union of lookaheads, giving as few states as SLR(1) with almost the power of CLR(1).",
         defs=[("LR(1) item", "An LR(0) item together with a terminal lookahead that may follow the production once it is reduced."),
               ("Core of an item set", "The set of LR(0) items obtained by dropping the lookaheads from an LR(1) item set."),
               ("LALR(1) parser", "An LR parser whose states are CLR(1) states merged whenever their cores are equal.")],
         parts=[dict(h="Lookahead propagation", md="""The closure of [A → α · B β, a] adds [B → · γ, b] for every b in FIRST(β a). The start item is [S' → · S, $]. Because lookaheads are part of the item, two states with the same core but different lookaheads are different CLR(1) states, which can make the automaton several times larger than the LR(0) one. For S → C C, C → c C | d the LR(0) automaton has 7 states, but the CLR(1) automaton has 10, because states for C → d · and C → c C · exist with lookahead c|d and with lookahead $."""),
               dict(h="Merging for LALR", md="""LALR(1) merges states with equal cores. For the grammar above, the CLR(1) pairs merge into one state each, giving 7 states, the same number as LR(0) and SLR(1). Merging cannot create a shift-reduce conflict (shifts depend on the core only) but it can create a **reduce-reduce** conflict, when two merged states reduce by different productions on the same lookahead. So LALR(1) is slightly weaker than CLR(1); in practice the difference rarely matters and yacc and bison use LALR(1)."""),
               dict(h="Comparison", md="""| Method | States | Power | Table size |
|---|---|---|---|
| LR(0) | few | weakest | small |
| SLR(1) | same as LR(0) | more than LR(0) | small |
| LALR(1) | same as LR(0) | more than SLR(1) | small |
| CLR(1) | many | strongest | large |

For the grammar S → L = R | R, L → * R | id, R → L, SLR(1) fails, but LALR(1) and CLR(1) succeed with 10 and 14 states respectively.""")],
         examples=[Ex("CLR states", "How many states does the canonical LR(1) automaton have for S → C C, C → c C | d?", ["Items with different lookaheads give different states."], "**10**", verify=lambda: classify(G6)["clr_states"]),
                   Ex("LALR states", "How many LALR(1) states does the same grammar have?", ["Merge CLR states with equal cores."], "**7**", verify=lambda: classify(G6)["lalr_states"]),
                   Ex("LALR but not SLR", "Is S → L = R | R, L → * R | id, R → L LALR(1)? Answer yes or no.", ["The merged states have no reduce-reduce conflict and lookahead separates the = case."], "**yes**", verify=lambda: "yes" if classify(G5)["lalr"] else "no"),
                   Ex("Grammar with extra states", "How many CLR(1) states does S → L = R | R, L → * R | id, R → L have?", ["Lookaheads split several LR(0) states."], "**14**", verify=lambda: classify(G5)["clr_states"])],
         traps=[("Thinking LALR merging can add shift-reduce conflicts", "Only reduce-reduce conflicts can appear."),
                ("Expecting LALR(1) to have more states than CLR(1)", "Merging only reduces the count."),
                ("Using a lookahead of FOLLOW in LR(1) items", "LR(1) uses exact, more precise lookaheads.")],
         quick=[("LALR(1) has the same number of states as", ["CLR(1)", "LR(0)", "LL(1)", "regular"], 1, "Cores are merged."),
                ("Which method gives the largest tables?", ["SLR(1)", "LALR(1)", "CLR(1)", "LR(0)"], 2, "Most states."),
                ("Merging states can create a", ["shift-reduce conflict", "reduce-reduce conflict", "new token", "left recursion"], 1, "Only that."),
                ("yacc and bison generate", ["LL(1)", "SLR(1)", "LALR(1)", "CLR(1)"], 2, "A good trade-off.")],
         summary=["LR(1) items carry a lookahead.", "CLR(1) is the most powerful and the largest.", "LALR(1) merges states with equal cores.", "Merging can add reduce-reduce conflicts only.", "LALR(1) has as many states as LR(0)."],
         widget="grammar", hint="", subs=["CLR and LALR"], weight=7)

# =============================================================================================== 3.5
A.chapter("Parser Hierarchy and Conflicts", "3.5 Parser Hierarchy and Conflicts")

A.lesson("cd-parser-hierarchy", "The hierarchy of parsers and how to classify a grammar",
         key="The grammar classes nest as LR(0) ⊂ SLR(1) ⊂ LALR(1) ⊂ CLR(1) = LR(1), and LL(1) ⊂ LR(1). Every LL(1) grammar is LR(1) but not conversely. Ambiguous grammars are never LR(1). To classify a grammar, build the automaton and test for conflicts in the order LR(0), SLR(1), LALR(1), CLR(1).",
         defs=[("LR(k) grammar", "A grammar for which a deterministic left-to-right bottom-up parser with k tokens of lookahead can always choose the correct action."),
               ("Deterministic CFL", "A language accepted by a deterministic pushdown automaton; the languages of LR(1) grammars are exactly these."),
               ("Conflict", "A table entry with more than one possible action.")],
         parts=[dict(h="The nesting", md="""Parser power in increasing order: LR(0), SLR(1), LALR(1), CLR(1). Languages: every class from SLR(1) upward can parse all deterministic CFLs only with CLR(1). LL(1) grammars form a subset of LR(1) but are not comparable to SLR(1) or LALR(1) grammars one by one: some LL(1) grammars are not LR(0), and some LR(0) grammars are not LL(1). A grammar with ε rules such as S → ( S ) S | ε is LL(1) and SLR(1) but not LR(0)."""),
               dict(h="Classifying a grammar", md="""1. Check for ambiguity or left recursion: those rule out LL(1) at once.
2. Build the LR(0) automaton; if no state has a conflict, the grammar is LR(0).
3. Add FOLLOW sets; if no conflict remains, it is SLR(1).
4. Compute LR(1) items and merge by cores; if no reduce-reduce conflict appears, it is LALR(1).
5. Otherwise check CLR(1); if it also fails, the grammar is not LR(1).

Typical answers: S → C C, C → c C | d is LR(0); the expression grammar with left recursion is SLR(1) but not LL(1); S → L = R | R is LALR(1) but not SLR(1); E → E + E | id is not LR(1) at all."""),
               dict(h="Resolving conflicts", md="""Parser generators accept ambiguous grammars if the user supplies precedence and associativity. For a shift-reduce conflict on `+` after E + E, declaring + left associative picks the reduce; right associative picks the shift. A conflict between operators of different precedence is resolved in favour of the higher-precedence operator. The dangling else is resolved by always shifting, which attaches else to the nearest if. Reduce-reduce conflicts are resolved by choosing the production listed first, but they usually show a real grammar problem.""")],
         examples=[Ex("Expression grammar class", "Is E → E + T | T, T → T * F | F, F → ( E ) | id SLR(1)? Answer yes or no.", ["No state has a FOLLOW-based conflict."], "**yes**", verify=lambda: "yes" if classify(LEFT)["slr"] else "no"),
                   Ex("LL(1) too?", "Is the same grammar LL(1)? Answer yes or no.", ["It is left recursive."], "**no**", verify=lambda: "yes" if classify(LEFT)["ll1"] else "no"),
                   Ex("Ambiguous grammar", "Is E → E + E | id LALR(1)? Answer yes or no.", ["Ambiguous grammars are never LR(1)."], "**no**", verify=lambda: "yes" if classify("E → E + E | id")["lalr"] else "no"),
                   Ex("LR(0) check", "Is S → a S b | a b LR(0)? Answer yes or no.", ["No state mixes a complete item with another item."], "**yes**", verify=lambda: "yes" if classify("S → a S b | a b")["lr0"] else "no")],
         traps=[("Assuming every SLR(1) grammar is LL(1)", "Left recursion is SLR but not LL."),
                ("Assuming LL(1) implies LR(0)", "ε rules can break LR(0)."),
                ("Thinking an ambiguous grammar can be LALR(1)", "It cannot; conflicts always remain.")],
         quick=[("Which class contains all the others?", ["LR(0)", "SLR(1)", "LALR(1)", "CLR(1)"], 3, "Strongest."),
                ("LL(1) grammars are a subset of", ["LR(1)", "LR(0)", "SLR(0)", "regular grammars"], 0, "Every LL(1) is LR(1)."),
                ("An ambiguous grammar is", ["never LR(1)", "sometimes LR(1)", "always LR(1)", "always LL(1)"], 0, "A conflict always remains."),
                ("The dangling else is resolved by", ["reducing", "shifting", "error", "ignoring"], 1, "Attach to the nearest if.")],
         summary=["LR(0) ⊂ SLR(1) ⊂ LALR(1) ⊂ CLR(1).", "LL(1) ⊂ LR(1) but LL(1) and LR(0) are incomparable.", "Ambiguous grammars are never LR(1).", "Classify by building the automaton step by step.", "Precedence declarations resolve shift-reduce conflicts."],
         widget="grammar", hint="", subs=["Parser classification", "Concepts"], weight=7)
