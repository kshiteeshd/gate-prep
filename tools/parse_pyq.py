"""Parse the PW 'GATE CSE topic-wise PYQs 2008-2023' text (tools/pdf_cols.py output) into question records.
   usage: python tools/parse_pyq.py data_check/txt/pw_cols.txt content/pyq_cs.json
   Only cleanly parsed questions are kept (options present, answer found, no figure/table dependence, no garbled math)."""
import hashlib
import json
import re
import sys
import unicodedata

SUBJ_ORDER = [("DBMS", 5), ("OS", 5), ("CN", 6), ("COA", 5), ("PDS", 8), ("ALGO", 6), ("CD", 7), ("TOC", 6), ("DL", 4), ("ENGM", 4)]

QH = re.compile(r"^\s*(\d+)\s*\.\s*\[\s*(MCQ|NAT|MSQ)\s*\]\s*\[\s*GATE\s*-\s*([\d\s]+?)\s*(?:\([^)]*\))?\s*:\s*(\d)\s*M\s*\]\s*$")
AH = re.compile(r"^\s*(\d+)\s*\.\s*\(\s*([a-dA-D](?:\s*[,;&]\s*[a-dA-D])*|[-+]?\d[\d.,]*(?:\s*to\s*[-+]?\d[\d.,]*)?)\s*\)\s*(.*)$")
CH = re.compile(r"^\s*C\s*H\s*A\s*P\s*T\s*E\s*R\s*$")
NOISE = re.compile(r"GATE Wallah|^\s*\d+\.\d+\s*$|^<<PAGE|^\s*Key Concepts\s*$|^\f|Embedded QR", re.I)
BAD = re.compile(r"[�-]|figure|diagram|graph shown|shown below|following graph|image|picture|table below|following table|given below in the table|as shown|following (circuit|network|tree|dfa|nfa|automaton|pda|machine|flow ?chart|code fragment is shown)", re.I)
HEAD = re.compile(r"^(?:[A-Z][A-Za-z&/()\-]*)(?:\s+(?:[A-Z][A-Za-z&/()\-]*|of|and|in|the|to|for|on|with|from|vs|&|\(.*\)))+$")


VOCAB = {}


def build_vocab(paths):
    from collections import Counter
    c = Counter()
    for p in paths:
        for w in re.findall(r"[A-Za-z]{2,}", open(p, encoding="utf-8").read().lower()):
            c[w] += 1
    VOCAB.update(c)


def fix_spaces(t):
    """re-join words split by the PDF extractor ('sur gery', 'orde r', 'in dustrial')"""
    if not VOCAB:
        return t
    toks = t.split(" ")
    out, i = [], 0
    while i < len(toks):
        a = toks[i]
        if i + 1 < len(toks) and a.isalpha() and toks[i + 1].isalpha():
            b = toks[i + 1]
            j = (a + b).lower()
            fa, fb, fj = VOCAB.get(a.lower(), 0), VOCAB.get(b.lower(), 0), VOCAB.get(j, 0)
            if fj >= 3 and fj >= 0.5 * min(max(fa, 1), max(fb, 1)) and (min(fa, fb) < 40 or min(len(a), len(b)) <= 2) and not (fa > 400 and fb > 400):
                out.append(a + b)
                i += 2
                continue
        out.append(a)
        i += 1
    return " ".join(out)


def norm(s):
    s = fix_spaces(unicodedata.normalize("NFKC", s))
    s = s.replace("→", "→")
    s = re.sub(r"[ \t]+", " ", s).strip()
    return s


def load(path):
    return [l.rstrip("\n") for l in open(path, encoding="utf-8").read().split("\n")]


SUBJ_HDR = [("DBMS", r"Database Management System"), ("OS", r"Operating Systems?"), ("CN", r"Computer Networks?"), ("COA", r"Computer Organi[sz]ation(?: and Architecture)?"),
            ("PDS", r"Programming and|Programming and Data Structures?|Data Structures?"), ("ALGO", r"Algorithms?"), ("CD", r"Compiler(?: Design)?"),
            ("TOC", r"Theory of Computation"), ("DL", r"Digital Logic"), ("ENGM", r"Discrete Mathematics")]


def segments(lines):
    """[(subject, chapter_lines)] — walks the known chapter sequence (subject, chapter no.) of the book"""
    expected = [(c, n) for c, k in SUBJ_ORDER for n in range(1, k + 1)]
    segs, cur, e = [], None, 0
    for i, l in enumerate(lines):
        if CH.match(l) and e < len(expected):
            seen, j = [], i + 1
            while j < len(lines) and len(seen) < 3:
                if lines[j].strip():
                    seen.append(lines[j].strip())
                j += 1
            hit = next((k for k in range(e, min(e + 3, len(expected))) if str(expected[k][1]) in seen), None)
            if hit is not None:
                cur = (expected[hit][0], [])
                segs.append(cur)
                e = hit + 1
                continue
        if cur is not None:
            cur[1].append(l)
    return segs


def split_blocks(chapter):
    """returns (questions {n: (type, year, marks, lines)}, answers {n: (ans, explanation lines)})"""
    qs, ans = {}, {}
    cur = None
    expanded = []
    for l in chapter:
        parts = re.split(r"(?<=\S)\s+(?=\d(?:\s?\d)?\s*\.\s*\[\s*(?:MCQ|NAT|MSQ)\s*\]\s*\[\s*GATE)", l)
        expanded.extend(parts)
    for l in expanded:
        if NOISE.search(l):
            continue
        m = QH.match(l)
        if m:
            n = int(m.group(1))
            year = int(re.sub(r"\s", "", m.group(3))[:4]) if re.sub(r"\s", "", m.group(3))[:4].isdigit() else 0
            cur = ("q", n)
            qs[n] = {"type": m.group(2), "year": year, "marks": int(m.group(4)), "lines": []}
            continue
        a = AH.match(l)
        if a and (cur is None or cur[0] != "q" or True):
            n = int(a.group(1))
            # an answer header is only accepted when it looks like a solution (not an option line such as "1. (a)")
            if n not in ans and n in qs or n in qs and not ans.get(n):
                cur = ("a", n)
                ans[n] = {"ans": a.group(2), "lines": [a.group(3)] if a.group(3) else []}
                continue
        if cur:
            (qs[cur[1]] if cur[0] == "q" else ans[cur[1]])["lines"].append(l)
    return qs, ans


def split_options(text_lines):
    text = "\n".join(text_lines)
    text = re.sub(r"[ \t]+", " ", text)
    # find option markers (a) (b) (c) (d) in order
    pos, last = [], -1
    for letter in "abcd":
        m = re.search(r"(?:^|[\s)])\(\s*%s\s*\)\s" % letter, text[last + 1:])
        if not m:
            return text.strip(), None
        s = last + 1 + m.start()
        # position of the '(' itself
        s = text.index("(", s)
        pos.append(s)
        last = s
    stem = text[:pos[0]].strip()
    opts = []
    for i, s in enumerate(pos):
        e = pos[i + 1] if i + 1 < len(pos) else len(text)
        o = re.sub(r"^\(\s*[a-d]\s*\)\s*", "", text[s:e].strip())
        opts.append(o)
    # strip a trailing sub-topic heading glued to the last option
    ol = opts[-1].split("\n")
    if len(ol) > 1 and HEAD.match(ol[-1].strip()) and len(ol[-1].split()) >= 2 and not ol[-1].strip().endswith((".", "?", ")")) :
        ol = ol[:-1]
    opts[-1] = "\n".join(ol)
    opts = [norm(re.sub(r"\s*\n\s*", " ", o)) for o in opts]
    # the last option may have page footers / next-section headings glued on: keep only its first logical line
    last = opts[-1]
    last = re.split(r"\s+\d+\s*\.\s*\d+(?:\s|$)|\s+of springs|\s+System C all|\s+Common [Dd]ata|\s+[A-Z]{2}\s+[A-Z]{2}\s|\s+[❑□]|\s+\d+\s*\.\s*\(|\s+\d\s*\.\s*\[", last)[0]
    last = re.sub(r"[\s❑□]*\d?\s*$", "", last).strip()
    # a trailing run of capitalised words with no punctuation after a complete sentence/option is a section heading
    m = re.match(r"^(.*[.)\]}'\"\d])\s+([A-Z][\w&/()-]*(?:\s+[A-Za-z&/()-]+){1,5})$", last)
    if m and m.group(2).split()[0][0].isupper() and len(m.group(2).split()) >= 2 and not re.search(r"\b(is|are|the|a|an|to|of)\b$", m.group(2)):
        if re.search(r"(Analysis|Syntax|Database|Network|Algorithm|Process|Memory|Transaction|Trees?|Graph|Flow|Solution|Operating|Computer|Systems?|Synchroni\w*)", m.group(2)):
            last = m.group(1)
    others = max(len(o) for o in opts[:-1]) if opts[:-1] else 0
    if others and len(last) > max(70, 3 * others):
        return stem, None
    opts[-1] = last
    return stem, opts


def clean_stem(s):
    s = re.sub(r"\n\s*\n", "\n", s)
    ls = [norm(x) for x in s.split("\n") if x.strip()]
    while ls and re.fullmatch(r"\d{1,3}", ls[-1]):
        ls.pop()
    return "\n".join(ls).strip()


def truncated(stem, qtype):
    return qtype == "NAT" and not re.search(r"(\?|\.|:|_|\)|;|-)\s*$", stem.rstrip())


KEYS = {
    "DBMS": [("Log-Based Recovery", r"crash|checkpoint|redo|undo list|log record|recover"),
             ("Concurrency Protocols", r"two.phase|2pl|timestamp|deadlock|locking|wait.die|wound"),
             ("Serializability", r"schedule|serializab|acid|transaction|isolation"),
             ("B-Trees & B+ Trees", r"b\+? ?tree|b-tree|index|clustering"),
             ("Hashing", r"hash|disk|block size|file organi|blocking factor|record size"),
             ("Boyce-Codd Normal Form", r"bcnf|3 ?nf|2 ?nf|normal form|decomposition|lossless|dependency preserving"),
             ("Functional Dependencies", r"functional dependenc|closure|minimal cover|fd set"),
             ("Advanced SQL", r"not in|exists|nested|subquer|trigger"),
             ("SQL Fundamentals", r"select |sql|group by|inner join|outer join"),
             ("Advanced Operations", r"relational algebra|calculus|natural join|projection|division"),
             ("Entities", r"entity|er model|er diagram|relationship set|cardinality|participation|weak entity"),
             ("Relational Model", r"relational model|relation scheme|foreign key|primary key|prime attribute|super ?key|candidate key")],
    "OS": [("Deadlock Conditions & RAG", r"deadlock|banker|resource allocation|safe state"),
           ("Semaphores", r"semaphore|mutex|critical section|peterson|monitor|race condition|test.and.set|wait\(|signal\("),
           ("Scheduling Fundamentals", r"schedul|turnaround|waiting time|round robin|sjf|fcfs|priority|quantum|burst"),
           ("Disk Structure & Scheduling", r"disk|file system|inode|sector|cylinder|seek|raid|block pointer|directory|fat "),
           ("Paging", r"page|frame|tlb|segment|virtual|memory|thrash|fragmentation|swap|translation|belady"),
           ("Process Concept & States", r"fork|process|thread|system call|interrupt|context switch|kernel|zombie|orphan")],
    "CN": [("IP Addressing & Subnetting", r"subnet|ip address|cidr|netmask|ipv4|ipv6|fragment|mtu|header length|datagram|nat |arp|dhcp|icmp|class [abc]"),
           ("Routing", r"routing|rip |ospf|bgp|distance vector|link state|bellman|dijkstra|router"),
           ("Transport Layer (TCP/UDP)", r"tcp|udp|congestion|window|slow start|sequence number|handshake|port|segment|rtt"),
           ("MAC & Ethernet", r"ethernet|csma|aloha|collision|mac |token|switch|bridge|vlan|backoff|frame size|slot"),
           ("Data Link & Error Control", r"crc|hamming|parity|checksum|sliding window|go.back|selective repeat|stop.and.wait|error|framing|stuffing|generator polynomial"),
           ("Application Layer & Security", r"http|smtp|dns|ftp|pop|imap|rsa|aes|des |cipher|encrypt|signature|hash|firewall|ssl|tls|email|e-mail|url|cookie"),
           ("Layering & Physical Layer", r"osi|layer|bandwidth|latency|propagation|transmission delay|nyquist|shannon|snr|baud|encoding|manchester|multiplex|throughput")],
    "COA": [("Control Hazards and Branch Prediction", r"branch|delay slot|predict"),
            ("Data Hazards and Forwarding", r"forwarding|raw|war|waw|data hazard|dependen"),
            ("Pipeline Performance and Dependences", r"pipelin|hazard|stall|speedup|stage"),
            ("TLB and Effective Access Time", r"tlb|translation"),
            ("Virtual Memory and Paging", r"virtual memory|page table|paging|page fault"),
            ("Secondary Storage and RAID", r"raid|disk|seek|rotational"),
            ("Memory Interleaving and Bandwidth", r"interleav|memory bank"),
            ("Replacement and Write Policies", r"write.?back|write.?through|lru|fifo|replacement"),
            ("Cache Performance and AMAT", r"amat|average memory access|effective access|hit ratio"),
            ("Cache Mapping and Address Breakdown", r"cache|tag|associative|block size|miss"),
            ("Main Memory Organisation", r"main memory|dram|sram|refresh"),
            ("Direct Memory Access", r"dma|cycle steal"),
            ("Interrupt-Driven I/O", r"interrupt|isr|vector|daisy"),
            ("I/O Interfaces and Programmed I/O", r"i/o|io device|polling|bus |transfer rate"),
            ("Microprogrammed Control", r"microprogram|control (word|store)|microinstruction"),
            ("Hardwired Control", r"hardwired|control unit"),
            ("Datapath and Register Transfer", r"datapath|register transfer|micro-?operation|control signal"),
            ("Addressing Modes", r"addressing mode|effective address"),
            ("Expanding Opcodes", r"expanding|escape opcode"),
            ("Performance Metrics and CPI", r"cpi|mips|clock|execution time"),
            ("Instruction Formats", r"instruction format|opcode|operand|register|instruction|isa|risc|cisc")],
    "PDS": [("Binary Heaps", r"hash|heap|priority queue|collision|probing|chaining"),
            ("Binary Search Trees", r"binary tree|bst|search tree|avl|tree|inorder|preorder|postorder|traversal|height"),
            ("Graph Representation", r"adjacency|incidence|graph"),
            ("Singly Linked Lists", r"linked list|node|pointer to|next pointer|list"),
            ("Stacks", r"stack|queue|array|push|pop|enqueue|dequeue|circular"),
            ("Recursion Fundamentals", r"recurs|function call|f\(n\)|factorial|fibonacci"),
            ("Introduction to C", r"printf|int |char |pointer|\*p|malloc|struct|union|static|void|main\(|#define|sizeof|output of|program")],
    "ALGO": [("P, NP and NP-Completeness", r"np-?(hard|complete)|p = np|polynomial time|reduction|sat\b|decidab|vertex cover|clique|hamiltonian"),
             ("Graph Properties and Analysis", r"dijkstra|bellman|floyd|bfs|dfs|breadth|depth first|spanning|prim|kruskal|shortest path|topological|strongly connected|graph"),
             ("DP Fundamentals", r"dynamic programming|knapsack|matrix chain|lcs|longest common|memoiz|optimal substructure|edit distance|subproblem"),
             ("Greedy Strategy", r"greedy|huffman|activity selection|job sequencing|fractional"),
             ("Efficient Sorting", r"sort|merge|quick|binary search|heap|selection|insertion|bubble|median|partition|comparison"),
             ("Substitution and Iteration Methods", r"recurrence|master theorem|divide and conquer|t\(n\)|strassen|closest pair"),
             ("Asymptotic Notations", r"asymptotic|big.?o|θ|ω|growth|time complexity|order of|o\(|loop")],
    "CD": [("Code Generation and Register Allocation", r"register|sethi|graph colou?ring"), ("Loop Optimization", r"loop|induction|invariant|strength"),
           ("Data Flow Analysis", r"live|reaching|available expression|data.?flow|dead"), ("Basic Blocks and Flow Graphs", r"basic block|leader|flow graph|control flow"),
           ("Local Optimization and DAGs", r"dag|common subexpression|optimi|peephole|constant folding"), ("Runtime Environments", r"activation|stack frame|display|access link|static link|runtime|run.time"),
           ("Parameter Passing and Storage", r"call by|pass(ed)? by|parameter|dynamic scop|static scop"), ("Control Flow and Backpatching", r"backpatch|short.circuit|jump|goto|while"),
           ("Three-Address Code", r"three.address|quadruple|triple"), ("Intermediate Representations", r"intermediate|postfix|syntax tree"), ("Type Checking", r"type|array|offset|address of"),
           ("Attribute Evaluation Order", r"l-attributed|s-attributed|dependency|inherited"), ("Translation Schemes", r"translation scheme|print|action"),
           ("Syntax-Directed Definitions", r"attribute|synthesi|sdd|syntax.directed"), ("CLR(1) and LALR(1) Parsers", r"clr|lalr|lr\(1\)|canonical"), ("LR(0) and SLR(1) Parsers", r"slr|lr\(0\)|items?\b|augment"),
           ("Operator Precedence Parsing", r"operator precedence|operator grammar"), ("Shift-Reduce Parsing and Handles", r"shift|reduce|handle|bottom.up"),
           ("Recursive Descent and Predictive Parsers", r"recursive descent|predictive"), ("LL(1) Parsing", r"ll\(1\)|parsing table|top.down"), ("FIRST and FOLLOW", r"first|follow"),
           ("Grammar Transformations", r"left recursion|left factor"), ("Grammars for Programming Languages", r"ambiguous|precedence|associativ|grammar"),
           ("Symbol Tables and Error Handling", r"symbol table|error"), ("Finite Automata for Scanners", r"dfa|nfa|regular|automat|buffer"),
           ("Lexical Analysis and Tokens", r"token|lexeme|lexical|lexer|scanner"), ("Compiler Structure and Phases", r"phase|compiler|interpreter|pass")],
    "TOC": [("Post Correspondence Problem and Undecidable CFL Problems", r"post correspondence|pcp"), ("Reductions and Rice's Theorem", r"rice|reduction"),
            ("The Halting Problem and Undecidability", r"halting|undecidab"), ("Linear Bounded Automata and Context-Sensitive Languages", r"linear bounded|context.sensitive"),
            ("Recursive and Recursively Enumerable Languages", r"recursively enumerable|recursive language"), ("Decidable Problems", r"decidab"),
            ("Turing Machine Basics", r"turing"), ("Pumping Lemma and Decision Properties of CFLs", r"pumping.*(cfl|context.free)"),
            ("Pumping Lemma and Decision Properties of Regular Languages", r"pumping"), ("Closure Properties of Context-Free Languages", r"(cfl|context.free).*(closed|closure|intersection|complement)"),
            ("Closure Properties of Regular Languages", r"closed under|closure|homomorphism"), ("Parse Trees and Ambiguity", r"ambiguous|parse tree"),
            ("Simplification and Normal Forms", r"chomsky normal|greibach|useless|unit production"), ("Chomsky Hierarchy", r"chomsky|type [0-3]"),
            ("Deterministic and Nondeterministic PDAs", r"deterministic pushdown|dpda|npda"), ("Pushdown Automata", r"pushdown|pda|stack"),
            ("Context-Free Grammars and Derivations", r"grammar|derivation|cfg"), ("DFA Minimisation and Myhill-Nerode", r"minimal|myhill|equivalent states"),
            ("Regular Expressions", r"regular expression|regex"), ("NFA and Epsilon-NFA", r"nfa|epsilon"), ("DFA Design", r"dfa|finite automat")],
    "DL": [("Counters", r"counter|ripple|modulo|mod-"), ("Registers and Shift Registers", r"shift register|ring|johnson|register"),
           ("State Machines and Sequential Timing", r"state machine|mealy|moore|setup|hold|clock period|frequency|sequence detector|fsm"),
           ("JK and T Flip-Flops and Conversions", r"flip.?flop|jk|\bt flip|excitation|toggle"), ("Latches and SR/D Flip-Flops", r"latch|sr "),
           ("Floating-Point Representation", r"ieee|floating|mantissa|exponent"), ("Binary Codes and Error Detection", r"bcd|gray|excess|hamming|parity|ascii|code"),
           ("Signed Number Representations", r"complement|overflow|sign|range of"), ("Positional Number Systems and Base Conversion", r"radix|base|decimal|hexadecimal|octal|binary number"),
           ("ROM, PLA and PAL", r"\brom\b|pla|pal|programmable"), ("Multiplexers", r"multiplexer|mux"), ("Decoders and Demultiplexers", r"decoder|demultiplex"),
           ("Encoders and Priority Encoders", r"encoder|priority"), ("Subtractors and Overflow", r"subtractor|borrow"),
           ("Ripple-Carry and Carry-Lookahead Adders", r"carry|lookahead|ripple|adder"), ("Comparators, Parity and Multipliers", r"comparator|multiplier|parity"),
           ("Prime Implicants and Essential Prime Implicants", r"prime implicant|essential"), ("Quine-McCluskey Method", r"quine|mccluskey|tabular"),
           ("Karnaugh Maps", r"k-?map|karnaugh|minimi|sop|pos"), ("Canonical Forms and Standard Forms", r"minterm|maxterm|canonical"),
           ("Universal Gates and Functional Completeness", r"nand|nor|universal|functionally complete"), ("Logic Gates and Truth Tables", r"gate|truth table"),
           ("Boolean Postulates and Theorems", r"boolean|simplif|expression|identity|de morgan")],
    "ENGM": [("Partial Orders & Lattices", r"lattice|poset|partial order|hasse|lub|glb|maximal element"),
             ("Groups & Monoids", r"group|monoid|subgroup|abelian|cyclic|semigroup|isomorphi"),
             ("Propositional & First-Order Logic", r"propositional|predicate|logic|tautolog|satisf|∀|∃|quantifier|valid|implies|equivalent|modus"),
             ("Graph Theory", r"graph|vertex|vertices|edge|degree|planar|chromatic|tree|euler|hamilton|connected|bipartite|matching"),
             ("Combinatorics & Recurrences", r"permutation|combination|ways|arrange|recurrence|pigeonhole|inclusion|binomial|generating function|counting|derangement|choose"),
             ("Sets, Relations & Functions", r"relation|function|set|reflexive|symmetric|transitive|equivalence|injective|surjective|bijective|cardinality|partition|power set")],
}
DEFAULT_TOPIC = {"DBMS": "Entities", "OS": "Process Concept & States", "CN": "Layering & Physical Layer", "COA": "Instruction Formats",
                 "PDS": "Introduction to C", "ALGO": "Asymptotic Notations", "CD": "LL(1) Parsing", "TOC": "DFA Design",
                 "DL": "Boolean Postulates and Theorems", "ENGM": "Sets, Relations & Functions"}


def garbled(stem, options):
    txt = [stem] + options
    if any(re.fullmatch(r"[\d\s]+", ln.strip()) and len(ln.strip()) <= 14 for ln in stem.split("\n")):
        return True
    for t in txt:
        if re.search(r"(?:^|\s)(?:[A-Za-z0-9]\s){2,}[A-Za-z0-9]?(?:\s|$)", t) and not re.search(r"O\(|\d\s*[+*/-]", t[:0]):
            return True
        if re.search(r"(?:\s[a-z0-9]){3,}\s*$", t):
            return True
        if re.search(r"[a-z]{3,} (?:s|ed|es|ing|ly|ion|ent|er|ers|ant)", t):
            return True
        if t.count("{") != t.count("}") or t.count("(") != t.count(")") or t.count("[") != t.count("]"):
            return True
        if re.search(r"\[\s*(MCQ|NAT|MSQ)\s*\]|GATE\s*-", t):
            return True
    return False


def clean_expl(lines):
    t = " ".join(norm(x) for x in lines if x.strip())
    t = re.sub(r"\s+", " ", t).strip()
    if 25 <= len(t) <= 700 and not garbled(t, []) and not BAD.search(t):
        return t
    return ""


def topic_of(subject, text):
    t = text.lower()
    best, bs = None, 0
    for name, pat in KEYS.get(subject, []):
        n = len(re.findall(pat, t))
        if n > bs:
            best, bs = name, n
    return best or DEFAULT_TOPIC[subject]


def parse_answer(raw, qtype, options):
    raw = raw.strip()
    if qtype == "NAT":
        m = re.fullmatch(r"([-+]?\d[\d.,]*)(?:\s*to\s*([-+]?\d[\d.,]*))?", raw)
        if not m:
            return None
        try:
            lo = float(m.group(1).replace(",", ""))
            hi = float(m.group(2).replace(",", "")) if m.group(2) else lo
        except ValueError:
            return None
        return {"numeric": (lo + hi) / 2, "tol": abs(hi - lo) / 2 + 1e-9}
    letters = [x.lower() for x in re.findall(r"[a-dA-D]", raw)]
    if not letters or not options:
        return None
    if qtype == "MCQ" and len(letters) != 1:
        return None
    return {"answer": [options["abcd".index(x)] for x in letters]}


def main(src, dst):
    build_vocab([src.replace("pw_cols", "pw_cols"), src.replace("pw_cols", "ma_cols")])
    lines = load(src)
    segs = segments(lines)
    out, stats = [], {"seen": 0, "no_opts": 0, "no_ans": 0, "bad": 0, "garbled": 0, "chapters": len(segs)}
    for subject, ch in segs:
        qs, ans = split_blocks(ch)
        for n, q in sorted(qs.items()):
            stats["seen"] += 1
            stem_raw = q["lines"]
            if q["type"] == "NAT":
                stem, options = clean_stem("\n".join(stem_raw)), []
            else:
                stem, options = split_options(stem_raw)
                if options is None:
                    stats["no_opts"] += 1
                    continue
                stem = clean_stem(stem)
            full = stem + " " + " ".join(options)
            if truncated(stem, q["type"]) or stem.split("\n")[0].strip().isdigit():
                stats["bad"] += 1
                continue
            if garbled(stem, options):
                stats["garbled"] += 1
                continue
            if re.search(r"Hardware Solution|Operators$|Syntax Analysis|Data Flow Analysis|Common Data|^255\.255\.$|p t hat", options[-1] if options else ""):
                stats["bad"] += 1
                continue
            if BAD.search(full) or len(stem) < 25 or any(len(o) == 0 for o in options):
                stats["bad"] += 1
                continue
            if n not in ans:
                stats["no_ans"] += 1
                continue
            pa = parse_answer(ans[n]["ans"], q["type"], options)
            if not pa:
                stats["no_ans"] += 1
                continue
            topic = topic_of(subject, full)
            marks = q["marks"]
            rec = {"qtype": {"MCQ": "single", "MSQ": "multiple", "NAT": "numerical"}[q["type"]], "text": stem, "options": options,
                   "answer": pa.get("answer", []), "subject": subject, "topic": topic, "subtopic": "GATE %d" % q["year"],
                   "diff": "medium" if marks == 1 else "hard", "marks": marks, "src": "GATE %d" % q["year"],
                   "neg": 0 if q["type"] != "MCQ" else (0.33 if marks == 1 else 0.66), "pool": "test",
                   "expl": "Official GATE %d answer: %s." % (q["year"], (" / ".join(options["abcd".index(x)] for x in re.findall("[a-d]", ans[n]["ans"].lower())) if options else ans[n]["ans"].strip().replace(" to ", " – ")))}
            ce = clean_expl(ans[n]["lines"])
            if ce:
                rec["expl"] += " " + ce
            if "numeric" in pa:
                rec["numeric"], rec["tol"] = pa["numeric"], pa["tol"]
            rec["id"] = "pyq" + hashlib.sha1((subject + stem + "|".join(options)).encode("utf-8")).hexdigest()[:10]
            out.append(rec)
    json.dump(out, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(stats, "kept", len(out))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
