"""Compiler Design helpers shared by lessons and generators."""
from content.g_cd import (GRAMMARS, G, count_reductions, first_follow, gtxt, live_in, ll1_table, lr0, lr_conflicts, nts,  # noqa: F401
                          su_label, tokens, value_numbering)
from content.toc_util import kmp_dfa  # noqa: F401


def ff(text, start=None):
    """FIRST and FOLLOW sets (as sorted lists) of a grammar written like 'E → T Ep ; Ep → + T Ep | ε'."""
    g = G(text)
    first, follow, nullable = first_follow(g, start or g[0][0])
    return ({k: sorted(v) for k, v in first.items()}, {k: sorted(v) for k, v in follow.items()}, nullable)


def eval_postfix(s):
    st = []
    for t in s.split():
        if t in "+-*/":
            b, a = st.pop(), st.pop()
            st.append({"+": a + b, "-": a - b, "*": a * b, "/": a // b}[t])
        else:
            st.append(int(t))
    return st[0]


def reaching(blocks, succ):
    """Reaching definitions. blocks: {B: [(var, defid), ...]} in order; returns IN sets."""
    gen = {b: {} for b in blocks}
    for b, ds in blocks.items():
        for v, d in ds:
            gen[b][v] = d
    allby = {}
    for b, ds in blocks.items():
        for v, d in ds:
            allby.setdefault(v, set()).add(d)
    pred = {b: [p for p in blocks if b in succ.get(p, ())] for b in blocks}
    out = {b: set(gen[b].values()) for b in blocks}
    IN = {b: set() for b in blocks}
    ch = True
    while ch:
        ch = False
        for b in blocks:
            IN[b] = set().union(*[out[p] for p in pred[b]]) if pred[b] else set()
            kill = set().union(*[allby[v] for v in gen[b]]) if gen[b] else set()
            o = set(gen[b].values()) | (IN[b] - kill)
            if o != out[b]:
                out[b] = o
                ch = True
    return IN, out


def dominators(succ, entry):
    nodes = set(succ) | {x for v in succ.values() for x in v}
    dom = {n: set(nodes) for n in nodes}
    dom[entry] = {entry}
    pred = {n: [p for p in nodes if n in succ.get(p, ())] for n in nodes}
    ch = True
    while ch:
        ch = False
        for n in nodes - {entry}:
            new = {n} | (set.intersection(*[dom[p] for p in pred[n]]) if pred[n] else set())
            if new != dom[n]:
                dom[n] = new
                ch = True
    return dom


def color_k(edges, nodes, k):
    """Exact graph colouring check with k colours (small graphs)."""
    nodes = list(nodes)
    adj = {n: set() for n in nodes}
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    col = {}

    def go(i):
        if i == len(nodes):
            return True
        n = nodes[i]
        for c in range(k):
            if all(col.get(m) != c for m in adj[n]):
                col[n] = c
                if go(i + 1):
                    return True
                del col[n]
        return False
    return go(0)


def chromatic(edges, nodes):
    k = 1
    while not color_k(edges, nodes, k):
        k += 1
    return k


def ll1_parse(g, start, toks):
    """Table-driven predictive parse. Returns (accepted, expansions, matches)."""
    table, _ = ll1_table(g, start)
    N = nts(g)
    stack, i, exp, mat = ["$", start], 0, 0, 0
    toks = list(toks) + ["$"]
    while stack:
        top = stack.pop()
        a = toks[i]
        if top == "$":
            return (a == "$"), exp, mat
        if top in N:
            ent = table.get((top, a))
            if not ent:
                return False, exp, mat
            l, rhs = g[min(ent)]
            stack.extend(reversed(rhs))
            exp += 1
        elif top == a:
            i += 1
            mat += 1
        else:
            return False, exp, mat
    return False, exp, mat


def remove_left_recursion(rules, order):
    """rules: {A: [[sym...], ...]}. Standard algorithm; returns new rules (ε as [])."""
    rules = {a: [list(r) for r in rs] for a, rs in rules.items()}
    for i, Ai in enumerate(order):
        for Aj in order[:i]:
            new = []
            for r in rules[Ai]:
                if r and r[0] == Aj:
                    new += [d + r[1:] for d in rules[Aj]]
                else:
                    new.append(r)
            rules[Ai] = new
        rec = [r[1:] for r in rules[Ai] if r and r[0] == Ai]
        non = [r for r in rules[Ai] if not (r and r[0] == Ai)]
        if rec:
            ap = Ai + "'"
            rules[Ai] = [r + [ap] for r in non]
            rules[ap] = [r + [ap] for r in rec] + [[]]
    return rules


def lr1_info(g, start):
    """Returns dict: clr_states, lalr_states, clr_conflict, lalr_conflict (bool) for the grammar."""
    N = nts(g)
    prods = [("S'", [start])] + g
    first, _, nullable = first_follow(g, start)
    from content.g_cd import first_of

    def fs(seq, la):
        f, nl = first_of(seq, first, nullable, N)
        return (f | {la}) if nl else f

    def closure(items):
        items = set(items)
        ch = True
        while ch:
            ch = False
            for (p, d, la) in list(items):
                rhs = prods[p][1]
                if d < len(rhs) and rhs[d] in N:
                    for b in fs(rhs[d + 1:], la):
                        for j, (l, _) in enumerate(prods):
                            if l == rhs[d] and (j, 0, b) not in items:
                                items.add((j, 0, b))
                                ch = True
        return frozenset(items)

    def goto(I, X):
        return closure({(p, d + 1, la) for (p, d, la) in I if d < len(prods[p][1]) and prods[p][1][d] == X})
    I0 = closure({(0, 0, "$")})
    states, q = [I0], [I0]
    while q:
        I = q.pop(0)
        for X in sorted({prods[p][1][d] for (p, d, _) in I if d < len(prods[p][1])}):
            J = goto(I, X)
            if J not in states:
                states.append(J)
                q.append(J)

    def conflict(I):
        red = {}
        sh = {prods[p][1][d] for (p, d, _) in I if d < len(prods[p][1]) and prods[p][1][d] not in N}
        for (p, d, la) in I:
            if d == len(prods[p][1]) and p != 0:
                red.setdefault(la, set()).add(p)
        return any(len(v) > 1 for v in red.values()) or bool(set(red) & sh)

    clr_conf = any(conflict(I) for I in states)
    cores = {}
    for I in states:
        core = frozenset((p, d) for (p, d, _) in I)
        cores.setdefault(core, set()).update(I)
    lalr_conf = any(conflict(frozenset(v)) for v in cores.values())
    return dict(clr_states=len(states), lalr_states=len(cores), clr_conflict=clr_conf, lalr_conflict=lalr_conf)


def classify(text):
    """Highest-power check: which of LL(1), LR(0), SLR(1), LALR(1), CLR(1) accept the grammar."""
    g = G(text)
    st = g[0][0]
    n, c0, cs = lr_conflicts(g, st)
    info = lr1_info(g, st)
    return dict(ll1=ll1_table(g, st)[1] == 0, lr0=c0 == 0, slr=cs == 0, lalr=not info["lalr_conflict"], clr=not info["clr_conflict"], lr0_states=n, clr_states=info["clr_states"], lalr_states=info["lalr_states"])


def back_edges(succ, entry):
    dom = dominators(succ, entry)
    return [(a, b) for a, vs in succ.items() for b in vs if b in dom[a]]


def natural_loop(succ, a, b):
    """Nodes of the natural loop of back edge a -> b."""
    pred = {}
    for x, vs in succ.items():
        for y in vs:
            pred.setdefault(y, []).append(x)
    loop, st = {b, a}, [a]
    while st:
        n = st.pop()
        for p in pred.get(n, ()):
            if p not in loop:
                loop.add(p)
                st.append(p)
    return loop


def leaders(code):
    """code: list of strings; jumps look like 'goto L3' or 'if x < y goto L3'; labels 'L3: ...'. Returns sorted leader indices."""
    labels = {}
    for i, ln in enumerate(code):
        if ln.split(":")[0].startswith("L") and ":" in ln:
            labels[ln.split(":")[0]] = i
    lead = {0}
    for i, ln in enumerate(code):
        if "goto" in ln:
            lead.add(labels[ln.split("goto")[1].strip()])
            if i + 1 < len(code):
                lead.add(i + 1)
    return sorted(lead)


def fib_depth(n):
    return 1 if n < 2 else 1 + max(fib_depth(n - 1), fib_depth(n - 2))
