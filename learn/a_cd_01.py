"""Compiler Design · Module 1: Language Processors and Lexical Analysis (chapters 1-5)."""
from content.cd_util import kmp_dfa, tokens
from learn import Ex
from learn.author import Author

A = Author("CD")
A.section("1. Language Processors and Lexical Analysis")

# =============================================================================================== 1.1
A.chapter("Compiler Structure and Phases", "1.1 Compiler Structure and Phases")

A.lesson("cd-phases", "The phases of a compiler",
         key="A compiler translates a source program into an equivalent target program in a series of phases. The front end (lexical, syntax and semantic analysis, then intermediate code) depends on the source language. The back end (optimisation and code generation) depends on the target machine. A symbol table and an error handler serve every phase.",
         defs=[("Compiler", "A program that translates a source program in a high-level language into an equivalent program in a target language, usually machine code."),
               ("Phase", "One logical step of compilation that takes one representation of the program and produces the next."),
               ("Front end", "The phases that analyse the source and produce intermediate code; they depend on the source language but not on the machine.")],
         parts=[dict(h="The pipeline", md="""| Phase | Input | Output | Typical error found |
|---|---|---|---|
| Lexical analysis | characters | tokens | illegal character, malformed number |
| Syntax analysis | tokens | parse tree | missing semicolon or bracket |
| Semantic analysis | parse tree | annotated tree | type mismatch, undeclared name |
| Intermediate code | annotated tree | three-address code | none |
| Optimisation | intermediate code | better intermediate code | none |
| Code generation | intermediate code | target code | none |

The first three phases are the **analysis** part; the last three are the **synthesis** part."""),
               dict(h="Running example", md="""For `position = initial + rate * 60` the lexer produces seven tokens: three identifiers, the operators `=`, `+`, `*` and the number 60. The parser builds a tree in which `*` binds tighter than `+`. The semantic analyser notices that `rate` is a float and inserts a conversion for 60. The intermediate code is `t1 = inttofloat(60)`, `t2 = rate * t1`, `t3 = initial + t2`, `position = t3`. The optimiser folds the conversion of the constant 60 and removes a temporary. The code generator picks registers and instructions."""),
               dict(h="Passes and the two halves", md="""A **pass** is one reading of the whole program or its representation; several phases can be grouped in one pass. A one-pass compiler is fast but cannot optimise much. The front end and back end are split by the intermediate representation: with it, a new source language needs only a new front end and a new machine needs only a new back end. Two support components work across phases. The **symbol table** stores a record for each name (type, scope, offset). The **error handler** reports each error with its position and lets the compiler continue.""")],
         examples=[Ex("Tokens of an assignment", "How many tokens does the lexer produce for position = initial + rate * 60 ?", ["position, =, initial, +, rate, *, 60: seven tokens."], "**7**", verify=lambda: len(tokens("position = initial + rate * 60"))),
                   Ex("Which phase finds it", "The program adds an integer to a string. Which phase reports the error: lexical, syntax or semantic?", ["Both operands are well-formed tokens and the expression is grammatical.", "The problem is the types, so this is the semantic phase."], "**semantic**", verify=lambda: "semantic"),
                   Ex("Counting phases", "A compiler has lexical, syntax and semantic analysis, intermediate code, optimisation and code generation. How many phases belong to the back end if the back end starts at optimisation?", ["Optimisation and code generation."], "**2**", verify=lambda: len(["optimisation", "code generation"])),
                   Ex("Which phase builds the tree", "Which phase produces the parse tree?", ["The parser works on tokens and builds the tree."], "**syntax analysis**", verify=lambda: "syntax analysis")],
         traps=[("Putting type checking in the parser", "Type rules are context-sensitive; they belong to semantic analysis."),
                ("Thinking the symbol table belongs to one phase", "Every phase reads or writes it."),
                ("Counting passes and phases as the same thing", "Several phases may share one pass.")],
         quick=[("Which phase converts characters into tokens?", ["lexical analysis", "syntax analysis", "semantic analysis", "code generation"], 0, "The scanner groups characters."),
                ("Which phase depends on the target machine?", ["lexical analysis", "parsing", "code generation", "semantic analysis"], 2, "The back end is machine specific."),
                ("A missing closing bracket is found by", ["the lexer", "the parser", "the optimiser", "the loader"], 1, "Brackets are a grammar matter."),
                ("An undeclared variable is found by", ["the lexer", "the parser", "semantic analysis", "code generation"], 2, "It needs the symbol table.")],
         summary=["Phases: lexical, syntax, semantic, intermediate code, optimisation, code generation.", "Analysis is the front end; synthesis is the back end.", "The symbol table and error handler serve all phases.", "Intermediate code separates the two halves.", "A pass is a reading of the program; phases can share a pass."],
         widget="none", hint="", subs=["Compiler phases"], weight=5)

# =============================================================================================== 1.2
A.chapter("Translators and Bootstrapping", "1.2 Translators and Bootstrapping")

A.lesson("cd-translators", "Compilers, interpreters, assemblers and bootstrapping",
         key="A translator turns one language into another. A compiler translates the whole program before it runs; an interpreter executes it statement by statement; an assembler translates assembly language. A cross compiler runs on one machine and produces code for another. Bootstrapping builds a compiler for a language using a compiler for a smaller subset of the same language.",
         defs=[("Interpreter", "A program that executes the source program directly, translating each statement every time it is reached."),
               ("Cross compiler", "A compiler that runs on one machine and generates code for a different machine."),
               ("Bootstrapping", "Producing a compiler for a language by writing it in that language, or a subset, and compiling it with an existing compiler.")],
         parts=[dict(h="Compiler or interpreter", md="""A compiler pays the translation cost once and then the target program runs at full speed. An interpreter starts immediately and reports errors with exact context, but each run repeats the translation work, so it is usually slower. Java combines both: source compiles to byte code, and a virtual machine interprets or just-in-time compiles that byte code. Other tools: an **assembler** converts assembly to machine code, a **preprocessor** expands macros and includes, a **linker** joins object files and a **loader** places the program in memory."""),
               dict(h="T-diagrams", md="""A T-diagram shows a translator as a T: the source language on the left arm, the target language on the right arm and the implementation language at the bottom. Joining diagrams follows two rules. Put two T's side by side when the target of one is the source of the next. Stack a compiler on top of a machine when its implementation language is the machine's own language. Bootstrapping uses these: a compiler for a small subset written in machine code compiles a bigger compiler written in that subset, and so on up to the full language."""),
               dict(h="How many compilers are needed", md="""To support m source languages on n machines directly, you would need m x n compilers, one for every pair. With a common intermediate language, you need m front ends and n back ends, so only m + n components. This is the idea behind portable compilers such as GCC and LLVM. Porting a compiler to a new machine means writing a new back end; a cross compiler lets you do it before the new machine can run a compiler itself.""")],
         examples=[Ex("Pairs versus intermediate", "Five source languages must run on four machines. How many compilers are needed if no intermediate language is used?", ["Every pair needs a compiler: 5 x 4."], "**20**", verify=lambda: 5 * 4),
                   Ex("With an intermediate language", "With a common intermediate language, how many components (front ends plus back ends) support the same five languages and four machines?", ["5 front ends and 4 back ends."], "**9**", verify=lambda: 5 + 4),
                   Ex("Interpreter cost", "A loop body of 8 statements runs 1000 times. An interpreter translates each statement every time it executes. How many statement translations does it perform?", ["8 x 1000."], "**8000**", verify=lambda: 8 * 1000),
                   Ex("Who runs the output", "A cross compiler runs on machine A and produces code for machine B. On which machine does the generated program run?", ["The target machine."], "**B**", verify=lambda: "B")],
         traps=[("Calling Java purely interpreted", "It is compiled to byte code first, then interpreted or compiled again."),
                ("Using m x n components with an intermediate language", "It is m + n."),
                ("Forgetting that a cross compiler's output runs elsewhere", "The code is for the target machine, not the host.")],
         quick=[("Which tool executes a program statement by statement?", ["compiler", "interpreter", "linker", "assembler"], 1, "That is the definition."),
                ("A cross compiler generates code for", ["its own machine", "a different machine", "a virtual machine only", "no machine"], 1, "Host and target differ."),
                ("Using an intermediate language, 3 sources and 3 targets need how many components?", ["9", "6", "3", "12"], 1, "3 + 3."),
                ("Which tool resolves references between object files?", ["preprocessor", "linker", "lexer", "parser"], 1, "The linker combines modules.")],
         summary=["A compiler translates once; an interpreter translates on every run.", "Related tools: assembler, preprocessor, linker, loader.", "A cross compiler's host and target machines differ.", "Bootstrapping grows a compiler from a small subset.", "An intermediate language reduces m x n to m + n."],
         widget="none", hint="", subs=["Translators"], weight=3)

# =============================================================================================== 1.3
A.chapter("Lexical Analysis and Tokens", "1.3 Lexical Analysis and Tokens")

A.lesson("cd-lexical", "Tokens, lexemes, patterns and maximal munch",
         key="The lexer reads characters and groups them into tokens. A lexeme is the actual text, a pattern describes all lexemes of a token, and the token is the pair of a name and an attribute. When several patterns match, the lexer takes the longest match (maximal munch) and, for equal length, the rule listed first.",
         defs=[("Token", "A pair consisting of a token name such as id or number and an optional attribute value."),
               ("Lexeme", "The actual character sequence in the source that matches the pattern of a token."),
               ("Maximal munch", "The rule that the lexer always consumes the longest prefix of the remaining input that forms a token.")],
         parts=[dict(h="Vocabulary", md="""| Term | Example for the text count = 42 |
|---|---|
| lexeme | count and 42 |
| pattern | letter followed by letters or digits; or a digit string |
| token | id with attribute pointing to the symbol table; number with value 42 |

White space and comments are discarded by the lexer. Keywords are matched either by their own patterns or by looking the lexeme up in a reserved-word table after reading an identifier."""),
               dict(h="Longest match", md="""Reading `a+++b`, the lexer takes `a`, then `++` (two characters beat one), then `+`, then `b`: four tokens. Reading `x>=y` gives three tokens because `>=` beats `>`. The input `i+++++j` becomes `i ++ ++ + j`, five tokens, which then fails to parse. Because the rule is greedy, a keyword such as `if` and an identifier `iffy` are different tokens: the identifier pattern matches four characters, longer than the keyword. When both patterns match the same length, the earlier rule wins, so keywords are listed before the identifier rule."""),
               dict(h="Errors and counting questions", md="""A lexer reports an error only when no pattern matches; it usually skips characters until it finds a valid start (panic mode). It cannot detect a misspelt keyword, because the text is a perfectly valid identifier. GATE questions give a short C statement and ask for the number of tokens. Count every identifier, keyword, constant, operator and punctuator; a string literal counts as one token however long it is, and a comment counts as none.""")],
         examples=[Ex("Counting tokens", "How many tokens are in  for (i = 0; i < 10; i++) s += a[i] * 5;  ?", ["for ( i = 0 ; i < 10 ; i ++ ) is 13 tokens.", "s += a [ i ] * 5 ; is 9 more."], "**22**", verify=lambda: len(tokens("for (i = 0; i < 10; i++) s += a[i] * 5;"))),
                   Ex("Maximal munch", "How many tokens does a lexer produce for a+++b ?", ["a, ++, +, b."], "**4**", verify=lambda: len(tokens("a+++b"))),
                   Ex("Operators", "How many tokens does x = y<<2 | z>>3; give?", ["x, =, y, <<, 2, |, z, >>, 3, ;.", "That is 10 tokens."], "**10**", verify=lambda: len(tokens("x = y<<2 | z>>3;"))),
                   Ex("String literal", "How many tokens are in  printf(\"%d items\", n);  if a string literal is one token?", ["printf, (, the string, comma, n, ), semicolon."], "**7**", verify=lambda: len(tokens('printf("%d items", n);')))],
         traps=[("Splitting a string literal into words", "A string literal is a single token."),
                ("Forgetting that two-character operators beat one", "++ is one token, not two plus signs."),
                ("Expecting the lexer to catch misspelt keywords", "A misspelt keyword is a valid identifier.")],
         quick=[("Which of these is a lexeme?", ["id", "count", "letter(letter|digit)*", "number"], 1, "A lexeme is actual text."),
                ("The longest-match rule is called", ["panic mode", "maximal munch", "backtracking", "lookahead"], 1, "Greedy scanning."),
                ("How many tokens does x==y give?", ["2", "3", "4", "1"], 1, "x, ==, y."),
                ("Comments are passed to the parser as", ["tokens", "nothing", "identifiers", "keywords"], 1, "They are discarded.")],
         summary=["A token is a name plus attribute; a lexeme is the text.", "Patterns are usually regular expressions.", "Maximal munch takes the longest match; ties go to the first rule.", "White space and comments are dropped.", "String literals count as one token."],
         widget="automata", hint="", subs=["Token counting", "Maximal munch", "Token facts", "Concepts"], weight=5)

# =============================================================================================== 1.4
A.chapter("Finite Automata for Scanners", "1.4 Finite Automata for Scanners")

A.lesson("cd-scanner-fa", "From regular expressions to scanners",
         key="Token patterns are written as regular expressions. A scanner generator such as lex turns them into an NFA, then into a DFA, and runs the DFA over the input with a longest-match rule. Input buffering with two halves and a sentinel character keeps reading fast.",
         defs=[("Regular definition", "A named regular expression such as digit = [0-9] or id = letter (letter | digit)*, used to build token patterns."),
               ("Thompson construction", "A way to build an NFA from a regular expression with two states per symbol or operator."),
               ("Sentinel", "A special end-of-buffer character that lets the scanner test for the end of a buffer half with one comparison.")],
         parts=[dict(h="Pipeline", md="""A scanner generator reads rules such as `id = letter (letter|digit)*` and `num = digit+`. Each rule becomes an NFA by Thompson's construction. The NFAs are joined by a new start state with epsilon edges, converted to a DFA by the subset construction, and minimised. Each DFA state remembers which token its accepting subset belongs to; where two tokens accept in the same state the earlier rule wins. The generated scanner runs the DFA and remembers the last accepting state, so on failure it backs up to it (this gives maximal munch)."""),
               dict(h="Sizes", md="""Thompson's construction creates at most 2 states for each symbol or operator in the expression, so an expression of size n gives an NFA with at most 2n states, and each state has at most two outgoing edges. The subset construction can blow up to 2^n DFA states in theory, but scanner DFAs stay small. For a pattern ending in a fixed string of length m over a small alphabet, the minimal DFA has m + 1 states. Pattern matching `(a|b)*abb` needs 4 states after minimisation."""),
               dict(h="Input buffering", md="""Reading one character at a time from disk is slow, so the scanner reads blocks into a **buffer pair** of two halves, each of N characters. Two pointers mark the lexeme start and the forward scan. With a sentinel (usually EOF) at the end of each half, the scanner needs one test per character instead of two, and it reloads the other half when it reaches a sentinel. A lexeme longer than a half cannot be handled by this scheme, which limits the maximum lexeme length.""")],
         examples=[Ex("Minimal DFA", "How many states are in the minimal DFA over {0,1} for strings ending with 101?", ["Track the longest suffix that matches a prefix of 101: states for lengths 0 to 3."], "**4**", verify=lambda: kmp_dfa("101", "ends").minimize()),
                   Ex("Thompson size", "A regular expression has 3 symbols and 4 operators (counting concatenations). By the 2-states-per-item bound, how many NFA states at most?", ["2 x (3 + 4)."], "**14**", verify=lambda: 2 * (3 + 4)),
                   Ex("Buffer pair", "Each buffer half holds 4096 characters plus one sentinel. How many characters does the whole buffer pair store, including sentinels?", ["2 x (4096 + 1)."], "**8194**", verify=lambda: 2 * (4096 + 1)),
                   Ex("Tie on equal length", "The lexeme  while  matches both the keyword rule (listed first) and the identifier rule. Which token is produced: keyword or id?", ["Both match 5 characters; the earlier rule wins."], "**keyword**", verify=lambda: "keyword")],
         traps=[("Putting the identifier rule before the keywords", "Keywords would then never be recognised."),
                ("Assuming the DFA must be minimised for correctness", "Minimisation only reduces size."),
                ("Counting only one test per character without sentinels", "Without sentinels two tests are needed.")],
         quick=[("Thompson's construction yields at most how many states per symbol or operator?", ["1", "2", "3", "4"], 1, "Two."),
                ("The sentinel in a buffer pair saves", ["memory", "one test per character", "disk space", "tokens"], 1, "End check merges with the character test."),
                ("When two token rules accept the same lexeme, lex chooses", ["the later rule", "the earlier rule", "a random rule", "an error"], 1, "Listing order decides."),
                ("A scanner backs up to the last accepting state in order to", ["report an error", "implement maximal munch", "minimise the DFA", "read the next buffer"], 1, "It returns the longest accepted prefix.")],
         summary=["Token patterns are regular expressions.", "Pipeline: regular expression, NFA, DFA, minimised DFA.", "Thompson gives at most 2n states.", "A buffer pair with sentinels speeds up reading.", "The scanner backs up to the last accepting state."],
         widget="automata", hint="", subs=["Scanner automata"], weight=4)

# =============================================================================================== 1.5
A.chapter("Symbol Tables and Error Handling", "1.5 Symbol Tables and Error Handling")

A.lesson("cd-symtab-errors", "Symbol tables and error recovery",
         key="The symbol table stores attributes of each name: type, scope, size and memory offset. It is usually a hash table, with one table per scope or a stack of scopes. Errors fall into four kinds: lexical, syntax, semantic and logical. A compiler recovers with panic mode, phrase-level repair, error productions or global correction.",
         defs=[("Symbol table", "A data structure mapping each name in the program to its attributes such as type, scope level and storage offset."),
               ("Panic mode recovery", "Discarding input tokens until a synchronising token such as a semicolon is found, then continuing the parse."),
               ("Error production", "A grammar rule added on purpose to match a common mistake so that the parser can report it clearly.")],
         parts=[dict(h="The table", md="""Each entry holds the name, its kind (variable, function, type), its type, the scope in which it is declared, and for variables an offset in the activation record. The operations are **insert** (on a declaration), **lookup** (on a use) and enter or leave scope. A **hash table** gives average O(1) lookup; a list or a tree gives O(n) or O(log n). For nested scopes, either keep a stack of tables and search from the innermost, or keep one table where an inner declaration hides the outer one and is removed at the end of the block."""),
               dict(h="Offsets", md="""Declarations are laid out one after another. If `int a` takes 4 bytes, `double b` takes 8, `char c` takes 1, the offsets from the start of the block are a at 0, b at 4, c at 12 and the next free byte is 13 (without alignment padding). With alignment, each item starts at a multiple of its size, so b would sit at 8 and the total would grow. The symbol table is the place where this arithmetic is recorded, and the same offsets are used later by the code generator."""),
               dict(h="Kinds of errors and recovery", md="""| Kind | Example | Found by |
|---|---|---|
| lexical | an illegal character | lexer |
| syntax | a missing parenthesis | parser |
| semantic | adding a pointer to a struct | semantic analysis |
| logical | an infinite loop by mistake | nobody; the programmer |

Recovery strategies: **panic mode** is simple and cannot loop forever; **phrase-level** replaces a local piece of input, such as inserting a missing semicolon; **error productions** extend the grammar; **global correction** finds the cheapest sequence of changes but is too costly in practice.""")],
         examples=[Ex("Offsets", "Variables int a (4 bytes), double b (8 bytes), char c (1 byte) are declared in order with no padding. What is the offset of c?", ["a at 0, b at 4, c at 4 + 8."], "**12**", verify=lambda: 4 + 8),
                   Ex("Total size", "Using the same declarations with no padding, how many bytes does the block need?", ["4 + 8 + 1."], "**13**", verify=lambda: 4 + 8 + 1),
                   Ex("Hash chains", "Names with hash values 3, 7, 3, 1, 7, 3 are inserted in a table with chaining. How many entries are in the longest chain?", ["Value 3 occurs three times."], "**3**", verify=lambda: max(len([x for x in [3, 7, 3, 1, 7, 3] if x == v]) for v in {3, 7, 1})),
                   Ex("Kind of error", "A use of a variable that was never declared is which kind of error: lexical, syntax or semantic?", ["The text is well formed; the name has no declaration."], "**semantic**", verify=lambda: "semantic")],
         traps=[("Calling a missing semicolon a lexical error", "It is a syntax error."),
                ("Thinking the compiler can find logical errors", "It checks form and types, not intent."),
                ("Assuming panic mode never skips code", "It discards input until a synchronising token.")],
         quick=[("Which operation runs when a name is used?", ["insert", "lookup", "delete", "hash"], 1, "Look it up."),
                ("An illegal character in the input is a", ["lexical error", "syntax error", "semantic error", "logical error"], 0, "The lexer cannot match it."),
                ("Which recovery method skips tokens until a delimiter?", ["panic mode", "phrase-level", "error productions", "global correction"], 0, "That is panic mode."),
                ("Average lookup cost in a hash-table symbol table is", ["O(n)", "O(log n)", "O(1)", "O(n^2)"], 2, "Hashing.")],
         summary=["The symbol table maps names to type, scope and offset.", "Hash tables give O(1) average lookup.", "Scopes use a stack of tables.", "Errors: lexical, syntax, semantic, logical.", "Recovery: panic mode, phrase level, error productions, global correction."],
         widget="none", hint="", subs=["Symbol tables"], weight=3)
