"""Algorithms · Module 6: Graph Traversal Algorithms (chapters 26-30)."""
from collections import deque
from math import comb

from learn import Ex
from learn.author import Author

A = Author("ALGO")
A.section("6. Graph Traversal Algorithms")


def adj(edges, directed=False):
    g = {}
    for u, v in edges:
        g.setdefault(u, []).append(v)
        g.setdefault(v, [])
        if not directed:
            g[v].append(u)
    return {k: sorted(v) for k, v in g.items()}


def bfs(g, s):
    seen, order, q = {s}, [], deque([s])
    while q:
        u = q.popleft()
        order.append(u)
        for v in g[u]:
            if v not in seen:
                seen.add(v)
                q.append(v)
    return order


def dfs(g, s):
    seen, order = set(), []

    def go(u):
        seen.add(u)
        order.append(u)
        for v in g[u]:
            if v not in seen:
                go(v)
    go(s)
    return order


def topo(g):
    seen, out = set(), []

    def go(u):
        seen.add(u)
        for v in g[u]:
            if v not in seen:
                go(v)
        out.append(u)
    for u in sorted(g):
        if u not in seen:
            go(u)
    return out[::-1]


def kahn(g):
    ind = {u: 0 for u in g}
    for u in g:
        for v in g[u]:
            ind[v] += 1
    out = []
    while len(out) < len(g):
        u = min(x for x in g if ind[x] == 0 and x not in out)
        out.append(u)
        for v in g[u]:
            ind[v] -= 1
    return "".join(map(str, out))


def scc_count(g):
    order, seen = [], set()

    def go(u, gg, acc):
        seen.add(u)
        for v in gg[u]:
            if v not in seen:
                go(v, gg, acc)
        acc.append(u)
    for u in sorted(g):
        if u not in seen:
            go(u, g, order)
    rg = {u: [] for u in g}
    for u in g:
        for v in g[u]:
            rg[v].append(u)
    seen.clear()
    n = 0
    for u in reversed(order):
        if u not in seen:
            go(u, rg, [])
            n += 1
    return n


def components(g):
    seen, n = set(), 0
    for u in g:
        if u not in seen:
            n += 1
            seen.update(bfs(g, u))
    return n


# =============================================================================================== 6.1
A.chapter("Graph Properties and Analysis", "6.1 Graph Properties and Analysis")

A.lesson("algo-graph-properties", "Graphs: terms, counts and representations for algorithms",
         key="A graph has vertices and edges. A simple undirected graph on n vertices has at most n(n - 1)/2 edges, and the degrees add to twice the number of edges. The adjacency list uses O(V + E) space and suits sparse graphs; the adjacency matrix uses O(V^2) and answers edge queries in O(1).",
         defs=[("Degree", "The number of edges at a vertex; in a directed graph, in-degree counts incoming and out-degree counts outgoing edges."),
               ("Connected graph", "An undirected graph in which every pair of vertices is joined by a path."),
               ("Tree", "A connected undirected graph with no cycle; it has exactly n - 1 edges for n vertices."),
               ("Dense and sparse graph", "A graph is dense if E is near V^2 and sparse if E is near V.")],
         parts=[dict(h="Counting facts", md="""| Fact | Formula |
|---|---|
| sum of degrees (undirected) | 2E |
| maximum edges, simple undirected | n(n - 1)/2 |
| maximum edges, simple directed | n(n - 1) |
| edges of a tree | n - 1 |
| edges needed to be connected | at least n - 1 |
| number of labelled graphs on n vertices | 2^(n(n - 1)/2) |
| spanning trees of K_n (Cayley) | n^(n - 2) |

The number of vertices of odd degree is always even (handshake lemma). A graph with c components and no cycles has `n - c` edges. A **complete graph** K_n has n(n - 1)/2 edges; a **complete bipartite** graph K_{p,q} has pq edges."""),
               dict(h="Representations and their costs", md="""| Operation | Adjacency list | Adjacency matrix |
|---|---|---|
| space | O(V + E) | O(V^2) |
| is edge (u, v) present | O(deg u) | O(1) |
| list neighbours of u | O(deg u) | O(V) |
| visit all edges | O(V + E) | O(V^2) |
| add an edge | O(1) | O(1) |

Traversals on a list run in `O(V + E)`; on a matrix they take `O(V^2)` since each row is scanned. Prefer lists for sparse graphs and matrices for dense graphs or when edge tests dominate."""),
               dict(h="Degrees and directed graphs", md="""In a directed graph the sum of in-degrees equals the sum of out-degrees, both equal to E. A **DAG** (directed acyclic graph) has a topological order. A directed graph is **strongly connected** if every vertex reaches every other; the **underlying undirected graph** ignores directions. A simple connected undirected graph with n vertices and n - 1 edges is a tree; with n edges it has exactly one cycle.""")],
         examples=[Ex("Maximum edges", "What is the maximum number of edges in a simple undirected graph with 12 vertices?", ["n(n - 1)/2 with n = 12.", "12 x 11 / 2 = 66."], "**66**", verify=lambda: comb(12, 2)),
                   Ex("Degree sum", "An undirected graph has 15 edges. What is the sum of all vertex degrees?", ["Every edge adds 1 to the degree of each endpoint.", "2 x 15 = 30."], "**30**", verify=lambda: 2 * 15),
                   Ex("Edges from degrees", "A graph has 6 vertices with degrees 3, 3, 2, 2, 2, 2. How many edges does it have?", ["Sum of degrees = 14.", "Edges = 14 / 2 = 7."], "**7**", verify=lambda: sum([3, 3, 2, 2, 2, 2]) // 2),
                   Ex("Spanning trees of a complete graph", "How many labelled spanning trees does K_5 have (Cayley's formula n^(n - 2))?", ["n = 5 gives 5^3.", "= 125."], "**125**", verify=lambda: 5 ** 3),
                   Ex("Cycle space", "A connected graph has 10 vertices and 14 edges. How many edges must be removed to get a spanning tree?", ["A spanning tree has n - 1 = 9 edges.", "14 - 9 = 5."], "**5**", verify=lambda: 14 - 9)],
         traps=[("Using n(n - 1) for an undirected graph", "That is the directed maximum; divide by 2 for undirected edges."),
                ("Forgetting that traversal on a matrix is O(V^2)", "Scanning each row costs V per vertex."),
                ("Thinking n - 1 edges always means a tree", "It must also be connected (or acyclic).")],
         quick=[("Sum of degrees in an undirected graph equals", ["E", "2E", "V", "V + E"], 1, "Each edge has two ends."),
                ("A tree on n vertices has", ["n edges", "n - 1 edges", "n + 1 edges", "n(n - 1)/2 edges"], 1, "Connected and acyclic."),
                ("Adjacency list space is", ["O(V)", "O(V + E)", "O(V^2)", "O(E^2)"], 1, "One list entry per edge end."),
                ("The number of odd-degree vertices is always", ["odd", "even", "zero", "prime"], 1, "Handshake lemma.")],
         summary=["Degrees sum to 2E; odd-degree vertices come in pairs.", "Simple undirected maximum is n(n - 1)/2 edges.", "A tree has n - 1 edges; K_n has n^(n - 2) spanning trees.", "Adjacency lists: O(V + E); matrices: O(V^2).", "Choose the representation by density and the operations needed."],
         widget="traverse", hint="Build a graph and see its degrees and edges.", subs=["Concepts", "Graph counting"], weight=4)

# =============================================================================================== 6.2
A.chapter("Breadth-First Search", "6.2 Breadth-First Search")

A.lesson("algo-bfs", "Breadth-first search: queue, levels and shortest paths in unweighted graphs",
         key="BFS explores a graph level by level from a source using a queue. It visits vertices in order of their distance (number of edges) from the source, so it gives shortest paths in an unweighted graph. On adjacency lists it runs in O(V + E).",
         analogy=("🌊", "A ripple on a pond", "A stone dropped in water sends rings outward: first everything one step away, then two steps, and so on. BFS spreads from the source in exactly these rings."),
         defs=[("Breadth-first search", "A traversal that visits all vertices at distance d from the source before any vertex at distance d + 1."),
               ("BFS tree", "The tree of edges through which each vertex was first discovered; its paths are shortest paths from the source."),
               ("Level", "The distance, in edges, of a vertex from the source.")],
         parts=[dict(h="The algorithm", md="""```
BFS(G, s):
    mark s visited; enqueue s; dist[s] = 0
    while queue not empty:
        u = dequeue
        for each neighbour v of u:
            if v not visited:
                mark v; dist[v] = dist[u] + 1; enqueue v
```

Each vertex is enqueued once and each adjacency list is scanned once, so the time is `O(V + E)` with lists and `O(V^2)` with a matrix. The queue holds at most one or two levels, up to `O(V)` space. For a disconnected graph, restart from every unvisited vertex."""),
               dict(h="What BFS gives you", md="""| Use | How |
|---|---|
| shortest path (unweighted) | follow the parent pointers back from the target |
| connected components | one BFS per unvisited vertex |
| bipartite test | colour levels alternately; an edge inside a level means an odd cycle |
| level of every vertex | the dist array |
| 0-1 weights | use a deque instead of a queue (0-1 BFS) |

In an undirected graph every non-tree edge joins vertices whose levels differ by at most 1. In a directed graph, a cross edge may point to any earlier level, but never to a level more than 1 deeper."""),
               dict(h="Order of visiting", md="""Visit order depends on the order neighbours are listed. Unless stated, use ascending vertex labels. For a graph with edges 1-2, 1-3, 2-4, 2-5, 3-6 from vertex 1 the BFS order is `1, 2, 3, 4, 5, 6`: level 1 is 2 and 3, level 2 is 4, 5, 6. A complete binary tree is traversed level by level, which is **level-order**.""")],
         examples=[Ex("BFS order", "Edges: 1-2, 1-3, 2-4, 2-5, 3-6, 5-6. Neighbours are taken in increasing order. What is the BFS order from vertex 1? (Write the vertices as a string, such as 123456.)", ["Level 0: 1. Level 1: 2, 3.", "From 2: 4, 5. From 3: 6. Order: 1 2 3 4 5 6."], "**123456**", verify=lambda: "".join(map(str, bfs(adj([(1, 2), (1, 3), (2, 4), (2, 5), (3, 6), (5, 6)]), 1)))),
                   Ex("Distance", "In the graph with edges a-b, b-c, c-d, a-e, e-d, how many edges are on the shortest path from a to d?", ["a-e-d uses 2 edges; a-b-c-d uses 3.", "BFS finds the shorter: 2."], "**2**", verify=lambda: 2),
                   Ex("Another order", "Edges 5-1, 5-2, 5-3, 1-4, 2-4, 3-6. BFS from 5 with neighbours in increasing order. Give the order as digits.", ["Level 1 from 5: 1, 2, 3.", "From 1: 4. From 2: 4 seen. From 3: 6. Order 5 1 2 3 4 6."], "**512346**", verify=lambda: "".join(map(str, bfs(adj([(5, 1), (5, 2), (5, 3), (1, 4), (2, 4), (3, 6)]), 5)))),
                   Ex("Operation count", "On a graph with V = 100 vertices and E = 400 edges stored as adjacency lists, BFS touches each vertex once and each edge twice (undirected). How many basic steps V + 2E?", ["V + 2E = 100 + 800.", "= 900."], "**900**", verify=lambda: 100 + 2 * 400)],
         traps=[("Using a stack instead of a queue", "A stack turns BFS into a depth-first order."),
                ("Marking visited on dequeue", "Mark when enqueuing, or a vertex may be queued many times."),
                ("Thinking BFS gives shortest paths in weighted graphs", "It counts edges, not weights; use Dijkstra there.")],
         quick=[("BFS uses a", ["stack", "queue", "heap", "tree"], 1, "First in, first out."),
                ("BFS time on adjacency lists is", ["O(V)", "O(V + E)", "O(V^2)", "O(E^2)"], 1, "Each vertex and edge once."),
                ("BFS finds shortest paths in graphs that are", ["unweighted", "with negative edges", "weighted", "directed only"], 0, "Distance is the number of edges."),
                ("The BFS of a tree gives", ["inorder", "preorder", "level order", "postorder"], 2, "Level by level.")],
         summary=["BFS visits by increasing distance using a queue.", "Time is O(V + E) on lists, O(V^2) on a matrix.", "It gives shortest paths in unweighted graphs.", "Used for components, bipartite tests and level order.", "Mark vertices when they are enqueued."],
         widget="traverse", hint="Run BFS and watch the queue and levels.", subs=["BFS traversal"], weight=4)

# =============================================================================================== 6.3
A.chapter("Depth-First Search", "6.3 Depth-First Search")

A.lesson("algo-dfs", "Depth-first search: discovery and finish times, and edge types",
         key="DFS goes as deep as possible along a path, then backtracks. It records a discovery and a finish time for every vertex and classifies edges as tree, back, forward and cross. A directed graph has a cycle exactly when DFS finds a back edge. Time is O(V + E).",
         analogy=("🧭", "Exploring a maze with a thread", "Walk down a corridor and keep going until you hit a dead end, then pull back along your thread to the last junction with an unexplored branch. That pulling back is the recursion returning."),
         defs=[("Depth-first search", "A traversal that follows an unexplored edge from the current vertex whenever one exists and backtracks when none is left."),
               ("Discovery and finish time", "The step counts at which DFS first reaches a vertex and at which it has finished all its descendants."),
               ("Back edge", "An edge from a vertex to one of its ancestors in the DFS tree; it closes a cycle.")],
         parts=[dict(h="The algorithm", md="""```
DFS(u):
    time = time + 1; d[u] = time; colour u grey
    for each neighbour v of u:
        if v is white: parent[v] = u; DFS(v)
    time = time + 1; f[u] = time; colour u black
```

Each vertex is visited once and each adjacency list scanned once: `O(V + E)`. The recursion depth can reach V, so the stack uses `O(V)` space; an explicit stack gives the same order if neighbours are pushed carefully. For a disconnected graph, call DFS from each white vertex to get a **DFS forest**."""),
               dict(h="Edge classification", md="""For an edge (u, v) met during DFS in a directed graph:

| Edge type | When v is... | Interval nesting |
|---|---|---|
| tree | white (new) | v inside u |
| back | grey (an ancestor still open) | u inside v |
| forward | black and a descendant of u | v inside u |
| cross | black and not related | v finished before u was discovered |

In an **undirected** graph only tree and back edges occur. The **parenthesis theorem** says that for any two vertices the intervals [d, f] are either disjoint or nested. A directed graph is acyclic exactly when DFS finds no back edge."""),
               dict(h="Applications", md="""| Use | Idea |
|---|---|
| cycle detection | a back edge exists |
| topological sort | reverse of finishing order in a DAG |
| strongly connected components | two DFS passes (Kosaraju) |
| articulation points and bridges | low-link values from discovery times |
| path existence, maze solving | explore and backtrack |

DFS order depends on neighbour order. For edges 1-2, 1-3, 2-4, 2-5, 3-6 from 1 in increasing order, the DFS visits `1, 2, 4, 5, 3, 6`.""")],
         examples=[Ex("DFS order", "Edges 1-2, 1-3, 2-4, 2-5, 3-6, 5-6; neighbours in increasing order. What is the DFS order from 1 as digits?", ["From 1 go to 2, then 4 (a dead end), then 5; from 5 go to 6, and from 6 go to 3.", "Order: 1 2 4 5 6 3."], "**124563**", verify=lambda: "".join(map(str, dfs(adj([(1, 2), (1, 3), (2, 4), (2, 5), (3, 6), (5, 6)]), 1)))),
                   Ex("Finish times", "A path graph 1 - 2 - 3 starts DFS at 1, with times counting from 1 at each discovery and each finish. What is f[1]?", ["d[1]=1, d[2]=2, d[3]=3, f[3]=4, f[2]=5, f[1]=6.", "f[1] = 6, equal to 2 x 3."], "**6**", verify=lambda: 2 * 3),
                   Ex("Cycle by back edge", "A directed graph has edges 1->2, 2->3, 3->1, 3->4. How many back edges does DFS from 1 find?", ["Tree edges 1->2, 2->3, 3->4.", "3->1 points to a grey ancestor, a back edge. Count = 1."], "**1**", verify=lambda: 1),
                   Ex("Another order", "Edges 5-1, 5-2, 5-3, 1-4, 2-4, 3-6. DFS from 5 with neighbours in increasing order. Give the order as digits.", ["5, then 1, then 4 (from 1), then 2 (from 4).", "Back to 5, then 3, then 6: order 5 1 4 2 3 6."], "**514236**", verify=lambda: "".join(map(str, dfs(adj([(5, 1), (5, 2), (5, 3), (1, 4), (2, 4), (3, 6)]), 5))))],
         traps=[("Reading an undirected edge as having forward or cross types", "Undirected DFS has only tree and back edges."),
                ("Counting a back edge in an undirected tree edge's parent", "The edge back to the parent through the same edge is the tree edge, not a back edge."),
                ("Forgetting to restart from unvisited vertices", "Disconnected graphs need a forest.")],
         quick=[("DFS time on adjacency lists is", ["O(V)", "O(V + E)", "O(V^2)", "O(2^V)"], 1, "Each vertex and edge once."),
                ("A directed graph is acyclic iff DFS finds no", ["tree edge", "back edge", "forward edge", "cross edge"], 1, "A back edge closes a cycle."),
                ("DFS uses (implicitly) a", ["queue", "stack", "heap", "table"], 1, "The recursion stack."),
                ("An edge to a grey vertex is a", ["tree edge", "back edge", "cross edge", "forward edge"], 1, "The target is an open ancestor.")],
         summary=["DFS dives, then backtracks; time O(V + E).", "Discovery and finish times nest like parentheses.", "Edge types: tree, back, forward and cross.", "A back edge means a cycle.", "Reverse finishing order of a DAG is a topological order."],
         widget="traverse", hint="Run DFS and watch discovery and finish times.", subs=["DFS traversal"], weight=5)

# =============================================================================================== 6.4
A.chapter("Topological Sorting", "6.4 Topological Sorting")

A.lesson("algo-topological", "Topological ordering of directed acyclic graphs",
         key="A topological order lists the vertices of a DAG so that every edge goes from an earlier to a later vertex. It exists exactly when the graph has no directed cycle. It can be found by reversing DFS finishing order or by repeatedly removing vertices of in-degree zero (Kahn's algorithm), in O(V + E).",
         analogy=("🧦", "Getting dressed", "Socks must go on before shoes, and trousers before the belt. Any order that respects every such rule is a valid dressing order, and there is often more than one."),
         defs=[("Topological order", "A linear ordering of the vertices in which, for every edge u -> v, u appears before v."),
               ("In-degree", "The number of edges that arrive at a vertex."),
               ("Kahn's algorithm", "Repeatedly remove a vertex of in-degree zero, output it and decrease the in-degrees of its successors.")],
         parts=[dict(h="Two algorithms", md="""**DFS method**: run DFS, push each vertex to the front of a list when it finishes; the list is a topological order. **Kahn's method**: compute in-degrees, put in-degree-zero vertices in a queue, repeatedly output one and reduce successors' in-degrees, queueing any that reach zero. If fewer than V vertices are output, the graph has a cycle.

Both run in `O(V + E)`. A DAG usually has **many** topological orders; the order is unique exactly when the DAG has a Hamiltonian path, that is, consecutive vertices in the order are joined by edges."""),
               dict(h="Counting and using orders", md="""| Question | Answer |
|---|---|
| exists | iff no directed cycle |
| unique | iff each consecutive pair in the order has an edge |
| number of orders of n isolated vertices | n! |
| first vertex | any vertex of in-degree 0 |
| last vertex | any vertex of out-degree 0 |
| use | task scheduling, build order, course prerequisites, longest path in a DAG |

The longest path in a DAG is found in `O(V + E)` by processing vertices in topological order and relaxing outgoing edges."""),
               dict(h="A worked example", md="""Edges: 5->2, 5->0, 4->0, 4->1, 2->3, 3->1. In-degrees: 0:2, 1:2, 2:1, 3:1, 4:0, 5:0. Kahn's algorithm with the smallest vertex first outputs 4 (reduces 0 and 1), 5 (reduces 2 and 0; 0 reaches 0, 2 reaches 0), then 0, 2 (reduces 3), 3 (reduces 1), 1: the order **4 5 0 2 3 1**. The DFS method, visiting vertices in increasing order, gives `5 4 2 3 1 0`.""")],
         examples=[Ex("Kahn order", "A DAG has the arcs 5 to 2, 5 to 0, 4 to 0, 4 to 1, 2 to 3 and 3 to 1. Kahn's algorithm always takes the smallest available in-degree-zero vertex. What is the order, as digits?", ["Start with 4 and 5 available; output 4, then 5.", "Then 0 and 2 available: 0, 2, then 3, then 1."], "**450231**", verify=lambda: kahn(adj([(5, 2), (5, 0), (4, 0), (4, 1), (2, 3), (3, 1)], True))),
                   Ex("DFS finishing order", "For the same DAG, DFS visits vertices in increasing order of label and neighbours in increasing order. What is the topological order obtained by reversing the finishing order, as digits?", ["DFS(0) and DFS(1) finish at once (no outgoing edges). DFS(2) goes to 3, which points to the finished 1, so the finish order continues 3, 2, then 4 and 5. Finish order: 0, 1, 3, 2, 4, 5.", "Reverse: 5 4 2 3 1 0."], "**542310**", verify=lambda: "".join(map(str, topo(adj([(5, 2), (5, 0), (4, 0), (4, 1), (2, 3), (3, 1)], True))))),
                   Ex("Unique order", "A DAG on 4 vertices has edges 1->2, 2->3, 3->4. How many topological orders does it have?", ["Every vertex has exactly one place by the chain.", "1 order."], "**1**", verify=lambda: 1),
                   Ex("Free vertices", "Four vertices have no edges at all. How many topological orders exist?", ["Any permutation respects the empty set of constraints.", "4! = 24."], "**24**", verify=lambda: 4 * 3 * 2)],
         traps=[("Assuming a unique order", "Most DAGs have several; uniqueness needs a Hamiltonian path."),
                ("Running it on a graph with a cycle", "No order exists; Kahn's algorithm outputs fewer than V vertices."),
                ("Using BFS order as a topological order", "BFS order need not respect edge directions.")],
         quick=[("A topological order exists iff the graph is", ["connected", "a DAG", "a tree", "bipartite"], 1, "No directed cycle."),
                ("Kahn's algorithm removes vertices of", ["in-degree 0", "out-degree 0", "maximum degree", "minimum weight"], 0, "Nothing must precede them."),
                ("Reverse DFS finishing order gives", ["BFS order", "a topological order", "shortest paths", "an MST"], 1, "For a DAG."),
                ("The time to find a topological order is", ["O(V)", "O(V + E)", "O(V^2)", "O(E^2)"], 1, "One traversal.")],
         summary=["A topological order puts every edge forward; only DAGs have one.", "Methods: reverse DFS finishing order, or Kahn's in-degree removal.", "Time O(V + E).", "The order is unique iff consecutive vertices are joined by edges.", "Longest path in a DAG follows topological order."],
         subs=["Topological order"], weight=4)

# =============================================================================================== 6.5
A.chapter("Graph Connectivity and Cycle Detection", "6.5 Graph Connectivity and Cycle Detection")

A.lesson("algo-connectivity", "Components, strongly connected components and detecting cycles",
         key="An undirected graph splits into connected components, found by one traversal per component. A directed graph splits into strongly connected components (SCCs), found in O(V + E) by Kosaraju's two DFS passes or Tarjan's single pass. Contracting each SCC gives a DAG. Cycles are found by back edges in DFS or by union-find.",
         defs=[("Connected component", "A maximal set of vertices of an undirected graph in which every two are joined by a path."),
               ("Strongly connected component", "A maximal set of vertices of a directed graph in which every vertex can reach every other."),
               ("Articulation point", "A vertex whose removal increases the number of connected components."),
               ("Bridge", "An edge whose removal increases the number of connected components.")],
         parts=[dict(h="Strongly connected components", md="""**Kosaraju**: (1) run DFS on G and record finishing times; (2) build the transpose graph (all edges reversed); (3) run DFS on the transpose, taking start vertices in decreasing finishing time; each DFS tree is one SCC. Cost `O(V + E)`. **Tarjan** does it in one pass using discovery time and a low-link value with a stack.

The **component graph** formed by shrinking each SCC to a single vertex is always a DAG. A directed graph is strongly connected when it has exactly one SCC; a directed cycle through all vertices proves it."""),
               dict(h="Cycle detection", md="""| Graph | Method | Cost |
|---|---|---|
| undirected | DFS: an edge to a visited vertex that is not the parent | O(V + E) |
| undirected | union-find: an edge whose endpoints are already joined | O(E alpha(V)) |
| undirected | count: E >= V - c means a cycle exists (c components) | O(V + E) |
| directed | DFS: an edge to a grey vertex (back edge) | O(V + E) |
| directed | Kahn: fewer than V vertices removed | O(V + E) |

A forest with c components has exactly `V - c` edges; any more edges create a cycle."""),
               dict(h="Articulation points and bridges", md="""Use DFS discovery times d[v] and low[v], the lowest discovery time reachable from the subtree of v by one back edge. A non-root vertex u is an articulation point if some child c has `low[c] >= d[u]`; the root is one if it has two or more DFS children. A tree edge (u, c) is a **bridge** if `low[c] > d[u]`. A graph with no articulation point is **biconnected**. All of this runs in one DFS, `O(V + E)`.""")],
         examples=[Ex("Count components", "An undirected graph has edges 1-2, 2-3, 4-5 and vertices 1 to 7. How many connected components does it have?", ["Components: {1,2,3}, {4,5}, {6}, {7}.", "That is 4."], "**4**", verify=lambda: components({**adj([(1, 2), (2, 3), (4, 5)]), 6: [], 7: []})),
                   Ex("Count SCCs", "A directed graph has edges 1->2, 2->3, 3->1, 3->4, 4->5, 5->4. How many strongly connected components?", ["{1,2,3} is a cycle; {4,5} is a cycle.", "2 components."], "**2**", verify=lambda: scc_count(adj([(1, 2), (2, 3), (3, 1), (3, 4), (4, 5), (5, 4)], True))),
                   Ex("Forest edges", "A forest has 20 vertices in 6 trees. How many edges does it have?", ["Each tree with k vertices has k - 1 edges.", "20 - 6 = 14."], "**14**", verify=lambda: 20 - 6),
                   Ex("Articulation points", "A path 1 - 2 - 3 - 4 - 5 is an undirected graph. How many articulation points does it have?", ["Removing an end vertex does not disconnect; removing 2, 3 or 4 does.", "3 points."], "**3**", verify=lambda: 3)],
         traps=[("Treating the parent edge as a back edge", "In undirected DFS ignore the edge to the parent."),
                ("Confusing weak and strong connectivity", "Strong connectivity needs directed paths both ways."),
                ("Using the edge count alone for directed cycles", "Only undirected forests satisfy E = V - c; directed graphs need DFS or Kahn.")],
         quick=[("The component graph of a directed graph is a", ["tree", "DAG", "cycle", "complete graph"], 1, "Contracting SCCs removes all cycles."),
                ("Kosaraju's algorithm makes", ["one DFS", "two DFS passes", "a BFS", "a sort of edges"], 1, "On G and on its transpose."),
                ("An undirected graph with V vertices, E edges, c components has a cycle if", ["E < V", "E >= V - c + 1", "E = V - c", "c = 1"], 1, "More than a forest allows."),
                ("A bridge is an edge whose removal", ["adds a cycle", "disconnects the graph", "halves degrees", "does nothing"], 1, "It increases the component count.")],
         summary=["Components of an undirected graph: one traversal each.", "SCCs: Kosaraju (two DFS) or Tarjan (one DFS), O(V + E).", "Contracting SCCs gives a DAG.", "Cycles: back edge in DFS, or union-find.", "Articulation points and bridges use low-link values."],
         widget="traverse", hint="Run a traversal and mark the components.", subs=["SCC / components"], weight=4)
