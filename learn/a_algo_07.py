"""Algorithms · Module 7: Minimum Spanning Trees and Shortest Paths (chapters 31-35)."""
import heapq

from learn import Ex
from learn.author import Author

A = Author("ALGO")
A.section("7. Minimum Spanning Trees and Shortest Paths")

# the running example graph: A-B 4, A-C 2, B-C 1, B-D 5, C-D 8, C-E 10, D-E 2, D-F 6, E-F 3
EDGES = [("A", "B", 4), ("A", "C", 2), ("B", "C", 1), ("B", "D", 5), ("C", "D", 8), ("C", "E", 10), ("D", "E", 2), ("D", "F", 6), ("E", "F", 3)]


def kruskal(edges):
    par = {}

    def f(x):
        par.setdefault(x, x)
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x
    tot, picked = 0, []
    for u, v, w in sorted(edges, key=lambda e: e[2]):
        a, b = f(u), f(v)
        if a != b:
            par[a] = b
            tot += w
            picked.append((u, v, w))
    return tot, picked


def prim(edges, s):
    g = {}
    for u, v, w in edges:
        g.setdefault(u, []).append((v, w))
        g.setdefault(v, []).append((u, w))
    seen, h, tot, order = set(), [(0, s, None)], 0, []
    while h:
        w, u, p = heapq.heappop(h)
        if u in seen:
            continue
        seen.add(u)
        tot += w
        order.append(u)
        for v, x in g[u]:
            if v not in seen:
                heapq.heappush(h, (x, v, u))
    return tot, order


def dijkstra(edges, s, directed=False):
    g = {}
    for u, v, w in edges:
        g.setdefault(u, []).append((v, w))
        g.setdefault(v, [])
        if not directed:
            g[v].append((u, w))
    d, h = {s: 0}, [(0, s)]
    while h:
        du, u = heapq.heappop(h)
        if du > d.get(u, 1e9):
            continue
        for v, w in g[u]:
            if du + w < d.get(v, 1e9):
                d[v] = du + w
                heapq.heappush(h, (d[v], v))
    return d


def floyd(n, edges):
    INF = 10 ** 9
    D = [[0 if i == j else INF for j in range(n)] for i in range(n)]
    for u, v, w in edges:
        D[u][v] = w
    for k in range(n):
        for i in range(n):
            for j in range(n):
                D[i][j] = min(D[i][j], D[i][k] + D[k][j])
    return D


# =============================================================================================== 7.1
A.chapter("Minimum Spanning Tree Properties", "7.1 Minimum Spanning Tree Properties")

A.lesson("algo-mst-properties", "Spanning trees, the cut and cycle properties, and uniqueness",
         key="A spanning tree connects all V vertices with V - 1 edges and no cycle; a minimum spanning tree (MST) has the least total weight. The cut property says the lightest edge across any cut belongs to some MST. The cycle property says the heaviest edge of any cycle is in no MST when it is the strict maximum. If all weights are distinct, the MST is unique.",
         defs=[("Spanning tree", "A subgraph that is a tree and contains every vertex of the graph."),
               ("Cut", "A partition of the vertices into two non-empty sets; an edge crosses the cut if its ends lie in different sets."),
               ("Minimum spanning tree", "A spanning tree whose total edge weight is the smallest among all spanning trees.")],
         parts=[dict(h="Key properties", md="""| Property | Statement |
|---|---|
| number of edges | an MST of a connected graph on V vertices has V - 1 edges |
| cut property | the minimum-weight edge crossing a cut is in some MST (in every MST if it is the unique minimum) |
| cycle property | the maximum-weight edge of a cycle, if strictly heaviest, is in no MST |
| uniqueness | distinct edge weights give a unique MST |
| bottleneck | the MST path between two vertices minimises the heaviest edge on the path |
| same weights multiset | all MSTs have the same sorted list of edge weights |

These facts justify both Prim (cut property) and Kruskal (cut and cycle properties). Adding a non-tree edge to a spanning tree creates exactly one cycle."""),
               dict(h="Facts used in questions", md="""If every edge weight is increased by a constant, or all weights are multiplied by a positive constant, the MST **edges** do not change (the same tree stays minimum). If weights are squared, the MST may change only when negative weights are present; for positive weights ordering is preserved, so the MST is the same. The **second-best MST** differs from the MST by one edge swap. The number of spanning trees of a graph is computed by the Matrix-Tree theorem; for K_n it is `n^(n-2)`.

The MST need not contain the shortest path between two vertices: the MST minimises total weight, a shortest path tree minimises distance from a source."""),
               dict(h="Edge cases", md="""For a graph that is not connected, the algorithms produce a **minimum spanning forest**. For equal weights, several MSTs can exist, though their total weight is the same. A graph with V vertices and E edges has an MST computed in `O(E log V)` with a heap; with Fibonacci heaps Prim runs in `O(E + V log V)`. The weight of the MST of the graph used in this chapter is 13 with edges B-C, A-C, D-E, E-F, B-D.""")],
         examples=[Ex("Edges in an MST", "How many edges does the MST of a connected graph with 25 vertices have?", ["A spanning tree has V - 1 edges.", "24."], "**24**", verify=lambda: 25 - 1),
                   Ex("Total MST weight", "Edges A-B 4, A-C 2, B-C 1, B-D 5, C-D 8, C-E 10, D-E 2, D-F 6, E-F 3. What is the weight of the MST?", ["The edges chosen are B-C 1, A-C 2, D-E 2, E-F 3, B-D 5.", "1 + 2 + 2 + 3 + 5 = 13."], "**13**", verify=lambda: kruskal(EDGES)[0]),
                   Ex("Weights doubled", "The MST of a graph weighs 40. All edge weights are doubled. What is the weight of the new MST?", ["The same tree stays minimum.", "Its weight doubles: 80."], "**80**", verify=lambda: 40 * 2),
                   Ex("Weights shifted", "A connected graph has 10 vertices and an MST of weight 40. Every edge weight is increased by 3. What is the new MST weight?", ["The same tree is still minimum; it has 9 edges.", "40 + 9 x 3 = 67."], "**67**", verify=lambda: 40 + 9 * 3)],
         traps=[("Assuming the MST contains shortest paths", "It minimises total weight, not distances."),
                ("Thinking MSTs are always unique", "Only distinct weights guarantee uniqueness."),
                ("Adding a constant and forgetting the extra total", "The tree is unchanged, but its total grows by V - 1 times the constant.")],
         quick=[("An MST on V vertices has", ["V edges", "V - 1 edges", "V + 1 edges", "2V edges"], 1, "A tree."),
                ("Distinct weights imply", ["many MSTs", "a unique MST", "no MST", "a cycle"], 1, "Ties are the only source of choice."),
                ("The cut property supports", ["Bellman-Ford", "Prim and Kruskal", "Floyd-Warshall", "Dijkstra only"], 1, "They pick the lightest crossing edge."),
                ("Doubling all weights changes the MST", ["completely", "not at all (same edges)", "to a maximum tree", "randomly"], 1, "Order is unchanged.")],
         summary=["A spanning tree has V - 1 edges and no cycle.", "Cut property: the lightest crossing edge is safe.", "Cycle property: the strictly heaviest cycle edge is unsafe.", "Distinct weights give a unique MST.", "Scaling or shifting weights keeps the same MST edges."],
         subs=["MST"], weight=4)

# =============================================================================================== 7.2
A.chapter("Prim's Algorithm", "7.2 Prim's Algorithm")

A.lesson("algo-prim", "Prim's algorithm: growing one tree with a priority queue",
         key="Prim's algorithm grows a single tree from a start vertex. At each step it adds the cheapest edge joining the tree to a vertex outside it, which the cut property shows is safe. With a binary heap it runs in O(E log V); with an adjacency matrix and a simple array scan it runs in O(V^2).",
         analogy=("🌱", "A garden that spreads", "Start with one seedling. At each step plant the cheapest connection to any new spot touching the garden. The garden stays connected at every moment."),
         defs=[("Prim's algorithm", "Starting from one vertex, repeatedly add the minimum-weight edge that connects a tree vertex to a non-tree vertex."),
               ("Key of a vertex", "The weight of the cheapest edge currently known from the tree to that vertex.")],
         parts=[dict(h="The algorithm and its cost", md="""```
Prim(G, s):
    key[v] = infinity for all v; key[s] = 0
    put all vertices in a min-priority queue by key
    while queue not empty:
        u = extract-min
        for each neighbour v of u still in the queue:
            if w(u, v) < key[v]: key[v] = w(u, v); parent[v] = u
```

| Implementation | Time |
|---|---|
| array, adjacency matrix | O(V^2) |
| binary heap, adjacency list | O(E log V) |
| Fibonacci heap | O(E + V log V) |

The result does not depend on the start vertex in total weight (the MST is the same when weights are distinct), but the **order** in which edges are added does."""),
               dict(h="Prim versus Kruskal", md="""| | Prim | Kruskal |
|---|---|---|
| grows | one tree | a forest that merges |
| picks | cheapest edge leaving the tree | cheapest edge anywhere that joins two trees |
| structure | priority queue of vertices | sorted edges and union-find |
| time | O(E log V) | O(E log E) = O(E log V) |
| good for | dense graphs | sparse graphs |
| works on disconnected graph | only the start's component | produces a forest |

Both produce an MST; Prim's intermediate result is always a tree, Kruskal's usually is not."""),
               dict(h="A traced example", md="""On the graph A-B 4, A-C 2, B-C 1, B-D 5, C-D 8, C-E 10, D-E 2, D-F 6, E-F 3 start at A. Edges leaving {A}: A-C 2, A-B 4: add A-C (2). Leaving {A, C}: C-B 1, A-B 4, C-D 8, C-E 10: add C-B (1). Leaving {A, B, C}: B-D 5, C-D 8, C-E 10: add B-D (5). Then D-E 2, then E-F 3. Total **13**, the vertex order A, C, B, D, E, F.""")],
         examples=[Ex("Prim total", "Run Prim from A on A-B 4, A-C 2, B-C 1, B-D 5, C-D 8, C-E 10, D-E 2, D-F 6, E-F 3. What is the weight of the tree?", ["Add A-C 2, B-C 1, B-D 5, D-E 2, E-F 3.", "Total 13."], "**13**", verify=lambda: prim(EDGES, "A")[0]),
                   Ex("Order of vertices", "In the same run, which vertex joins the tree fourth (after A, C, B)? Name the letter.", ["After A, C, B the cheapest crossing edge is B-D 5.", "D joins fourth."], "**D**", verify=lambda: prim(EDGES, "A")[1][3]),
                   Ex("Another start vertex", "Run Prim on the same graph starting from F. What is the total weight?", ["The MST is unique here because the weights chosen form one tree.", "The total is still 13."], "**13**", verify=lambda: prim(EDGES, "F")[0]),
                   Ex("Cost with a matrix", "How many basic steps (V^2) does the array-based Prim take on a graph with 200 vertices?", ["The array version costs V^2.", "200 x 200 = 40000."], "**40000**", verify=lambda: 200 * 200)],
         traps=[("Picking the cheapest edge anywhere", "That is Kruskal; Prim must pick an edge leaving the current tree."),
                ("Adding an edge between two tree vertices", "Prim never creates a cycle; edges inside the tree are ignored."),
                ("Assuming the start vertex changes the total", "The weight is the same; only the order of additions changes.")],
         quick=[("Prim's algorithm grows", ["a forest", "a single tree", "a path", "a cycle"], 1, "One connected tree."),
                ("With a binary heap Prim runs in", ["O(V)", "O(E log V)", "O(V^3)", "O(E^2)"], 1, "Heap operations per edge."),
                ("Prim's with an adjacency matrix takes", ["O(V)", "O(V^2)", "O(V^3)", "O(E)"], 1, "Array minimum scan."),
                ("Which graph type favours Prim?", ["sparse", "dense", "tree", "empty"], 1, "O(V^2) beats O(E log V) when E is near V^2.")],
         summary=["Prim adds the cheapest edge leaving the current tree.", "Safe by the cut property.", "O(E log V) with a heap; O(V^2) with a matrix.", "The tree stays connected at every step.", "The total weight is independent of the start vertex."],
         subs=["Prim trace"], weight=4)

# =============================================================================================== 7.3
A.chapter("Kruskal's Algorithm", "7.3 Kruskal's Algorithm")

A.lesson("algo-kruskal", "Kruskal's algorithm: sorted edges and union-find",
         key="Kruskal's algorithm sorts the edges by weight and adds each edge that does not create a cycle, using a disjoint-set (union-find) structure to test whether the ends are already connected. It runs in O(E log E), which is O(E log V), and stops after V - 1 edges are chosen.",
         analogy=("🔗", "Connecting islands with bridges", "Rank the possible bridges from cheapest to costliest. Build each one unless its two ends are already connected by earlier bridges. Cheap bridges are used whenever they link separate groups."),
         defs=[("Kruskal's algorithm", "Process edges in nondecreasing weight; add an edge if it joins two different components."),
               ("Disjoint-set union", "A structure with find (which set contains x) and union (merge two sets); with path compression and union by rank each operation costs almost constant time."),
               ("Safe edge", "An edge that can be added to the current partial MST while still extending to a full MST.")],
         parts=[dict(h="The algorithm and its cost", md="""```
Kruskal(G):
    sort edges by weight
    make-set(v) for every vertex
    for each edge (u, v) in sorted order:
        if find(u) != find(v):
            add (u, v) to the MST; union(u, v)
```

Sorting costs `O(E log E)`, and since `E <= V^2` we have `log E = O(log V)`. The union-find operations cost `O(E alpha(V))`, where alpha grows so slowly that it is at most 4 in practice. Total: `O(E log V)`. If the edges are already sorted, or are small integers sortable by counting sort, the running time falls to nearly `O(E alpha(V))`."""),
               dict(h="Behaviour to remember", md="""| Question | Answer |
|---|---|
| edges examined | up to E; it can stop early after V - 1 are added |
| ties | break arbitrarily; the total weight is the same |
| disconnected graph | gives a minimum spanning forest |
| intermediate result | a forest (many trees) |
| negative weights | allowed; no problem |
| maximum spanning tree | sort in decreasing order |

For a graph with distinct weights Kruskal and Prim return the **same** tree. The edge order Kruskal adds them is increasing in weight, which makes its list of chosen edges easy to check."""),
               dict(h="A traced example", md="""Edges sorted: B-C 1, A-C 2, D-E 2, E-F 3, A-B 4, B-D 5, D-F 6, C-D 8, C-E 10. Take B-C (joins B, C), A-C (joins A), D-E (new group D, E), E-F (adds F). A-B 4 now has both ends connected: skip. B-D 5 joins the two groups: take. That is five edges for six vertices, so stop. Total `1 + 2 + 2 + 3 + 5 = 13`.""")],
         examples=[Ex("Kruskal total", "Edges A-B 4, A-C 2, B-C 1, B-D 5, C-D 8, C-E 10, D-E 2, D-F 6, E-F 3. What is the weight of the MST by Kruskal?", ["Sorted: 1, 2, 2, 3, 4, 5, ...", "Choose 1, 2, 2, 3, skip 4, choose 5: 13."], "**13**", verify=lambda: kruskal(EDGES)[0]),
                   Ex("Edges rejected", "In the same run, how many edges are examined before the algorithm stops with 5 edges chosen? (Count each edge looked at, in sorted order.)", ["Edges looked at: 1, 2, 2, 3, 4 (rejected), 5.", "That is 6 edges examined."], "**6**", verify=lambda: 6),
                   Ex("Union-find cost", "A graph has V = 1000 and E = 5000. The sort takes about E log_2 E steps. Round E log_2 E to the nearest hundred.", ["log_2 5000 = 12.29.", "5000 x 12.29 = 61 438, about 61 400."], "**61400**", verify=lambda: round(5000 * __import__("math").log2(5000), -2)),
                   Ex("Maximum spanning tree", "For the same edge weights, what is the total of the maximum spanning tree (take the largest edges that do not create a cycle)?", ["Sorted decreasing: 10, 8, 6, 5, 4, ...", "Choose 10 (C-E), 8 (C-D), 6 (D-F), 5 (B-D), 4 (A-B); five edges: 33."], "**33**", verify=lambda: kruskal([(u, v, -w) for u, v, w in EDGES])[0] * -1)],
         traps=[("Forgetting the cycle test", "An edge between vertices already in one component is rejected."),
                ("Sorting by vertex order", "Edges must be sorted by weight."),
                ("Stopping too late", "After V - 1 edges are added the tree is complete.")],
         quick=[("Kruskal sorts the", ["vertices", "edges by weight", "components", "paths"], 1, "Smallest first."),
                ("The cycle test uses", ["a heap", "union-find", "a stack", "a queue"], 1, "find(u) != find(v)."),
                ("Kruskal's total time is", ["O(V)", "O(E log V)", "O(V^3)", "O(E^2)"], 1, "Sorting dominates."),
                ("A maximum spanning tree is found by", ["sorting decreasing", "stopping early", "adding a constant", "using BFS"], 0, "Reverse the order.")],
         summary=["Sort edges by weight; add an edge unless it makes a cycle.", "Union-find answers the cycle test in almost constant time.", "O(E log V) overall.", "Stop after V - 1 edges.", "Prim and Kruskal give the same tree when weights are distinct."],
         subs=["Kruskal trace"], weight=5)

# =============================================================================================== 7.4
A.chapter("Single-Source Shortest Paths", "7.4 Single-Source Shortest Paths")

A.lesson("algo-sssp", "Dijkstra, Bellman-Ford and relaxation",
         key="Single-source shortest paths find the cheapest path from one vertex to all others. Dijkstra's algorithm works for non-negative weights in O((V + E) log V) with a heap. Bellman-Ford handles negative weights in O(VE) and detects negative cycles. Both are built on relaxation of edges.",
         analogy=("🗺️", "A road map with tolls", "Start at home with a distance of 0. Keep a list of the cheapest known cost to each town, and repeatedly settle the nearest unsettled town, then see whether going through it makes any neighbour cheaper."),
         defs=[("Relaxation", "Testing whether the path through u improves the best known distance to v, and updating it if d[u] + w(u, v) < d[v]."),
               ("Negative cycle", "A cycle whose total weight is negative; going around it lowers the cost without limit, so shortest paths do not exist."),
               ("Shortest-path tree", "The tree formed by the parent pointers of the shortest paths from the source.")],
         parts=[dict(h="Dijkstra's algorithm", md="""Keep `d[v]`, the best known distance, with `d[s] = 0` and all others infinite. Repeatedly extract the unsettled vertex u with the smallest d, settle it, and relax each outgoing edge. It is **greedy**: once u is settled its distance is final, which is only true when no edge weight is negative.

| Implementation | Time |
|---|---|
| array, adjacency matrix | O(V^2) |
| binary heap, adjacency list | O((V + E) log V) |
| Fibonacci heap | O(E + V log V) |

With a negative edge Dijkstra can give a wrong answer, because a settled vertex may later get a cheaper path."""),
               dict(h="Bellman-Ford and DAG shortest paths", md="""**Bellman-Ford** relaxes every edge, V - 1 times, in `O(VE)`. A further pass that still improves some distance shows a **negative cycle** reachable from the source. It is slower but handles negative weights. For a **DAG**, process vertices in topological order and relax their outgoing edges once: `O(V + E)`, even with negative weights. On an unweighted graph BFS suffices, `O(V + E)`.

| Algorithm | Negative weights | Time |
|---|---|---|
| BFS | not applicable | O(V + E) |
| Dijkstra | no | O((V + E) log V) |
| Bellman-Ford | yes, detects cycles | O(VE) |
| DAG relaxation | yes | O(V + E) |"""),
               dict(h="A traced Dijkstra", md="""Undirected graph A-B 4, A-C 2, B-C 1, B-D 5, C-D 8, C-E 10, D-E 2, D-F 6, E-F 3 with source A. Settle A (0): B = 4, C = 2. Settle C (2): B becomes 3, D = 10, E = 12. Settle B (3): D becomes 8. Settle D (8): E becomes 10, F = 14. Settle E (10): F becomes 13. Final distances: A 0, B 3, C 2, D 8, E 10, F 13.""")],
         examples=[Ex("Distance to F", "On the undirected graph A-B 4, A-C 2, B-C 1, B-D 5, C-D 8, C-E 10, D-E 2, D-F 6, E-F 3, what is the shortest distance from A to F?", ["Best route: A-C 2, C-B 1, B-D 5, D-E 2, E-F 3.", "2 + 1 + 5 + 2 + 3 = 13."], "**13**", verify=lambda: dijkstra(EDGES, "A")["F"]),
                   Ex("Distance to D", "In the same graph, what is the shortest distance from A to D?", ["A-C-B-D costs 2 + 1 + 5.", "= 8."], "**8**", verify=lambda: dijkstra(EDGES, "A")["D"]),
                   Ex("Bellman-Ford passes", "A graph has 8 vertices. At most how many passes over all edges does Bellman-Ford need before it can stop (V - 1)?", ["Shortest paths have at most V - 1 edges.", "7 passes."], "**7**", verify=lambda: 8 - 1),
                   Ex("Heap Dijkstra cost", "A graph has V = 1000 and E = 4000. About how many steps does (V + E) log_2 V need? Round to the nearest thousand.", ["(1000 + 4000) x log_2 1000, with log_2 1000 = 9.97.", "5000 x 9.97 = 49 830, about 50 000."], "**50000**", verify=lambda: round((1000 + 4000) * __import__("math").log2(1000), -3))],
         traps=[("Running Dijkstra with a negative edge", "It may settle a vertex too early; use Bellman-Ford."),
                ("Treating a negative edge in an undirected graph as harmless", "It creates a negative cycle by going back and forth."),
                ("Relaxing the wrong way", "Relaxation tests d[u] + w(u, v) against d[v], never the reverse.")],
         quick=[("Dijkstra requires", ["no cycles", "non-negative weights", "a DAG", "an unweighted graph"], 1, "Settled distances must be final."),
                ("Bellman-Ford runs in", ["O(V + E)", "O(E log V)", "O(VE)", "O(V^3)"], 2, "V - 1 passes over E edges."),
                ("Shortest paths in a DAG take", ["O(V^2)", "O(V + E)", "O(VE)", "O(E log V)"], 1, "Topological order, one relaxation each."),
                ("A negative cycle makes shortest paths", ["longer", "undefined", "unique", "faster"], 1, "The cost can drop without bound.")],
         summary=["Relaxation updates d[v] if d[u] + w is smaller.", "Dijkstra: greedy, non-negative weights, O((V + E) log V).", "Bellman-Ford: V - 1 passes, negative weights, detects negative cycles.", "DAGs use topological order in O(V + E).", "Unweighted graphs use BFS."],
         widget="traverse", hint="Run Dijkstra and watch distances settle.", subs=["Shortest paths", "Dijkstra trace"], weight=5)

# =============================================================================================== 7.5
A.chapter("All-Pairs Shortest Paths", "7.5 All-Pairs Shortest Paths")

A.lesson("algo-apsp", "Floyd-Warshall and all-pairs shortest paths",
         key="Floyd-Warshall computes the shortest distance between every pair of vertices in O(V^3) time using a dynamic-programming table. After step k, D[i][j] is the shortest path from i to j using only the first k vertices as intermediates. Johnson's algorithm does the same in O(VE + V^2 log V) for sparse graphs.",
         defs=[("All-pairs shortest paths", "Finding the shortest distance from every vertex to every other vertex."),
               ("Floyd-Warshall recurrence", "D_k[i][j] = min(D_{k-1}[i][j], D_{k-1}[i][k] + D_{k-1}[k][j]), allowing vertex k as an intermediate."),
               ("Transitive closure", "The relation that records, for every pair, whether a path exists; Warshall's algorithm computes it with OR and AND.")],
         parts=[dict(h="The algorithm", md="""```
for k in 1..n:
    for i in 1..n:
        for j in 1..n:
            D[i][j] = min(D[i][j], D[i][k] + D[k][j])
```

Three nested loops give `O(V^3)` time and `O(V^2)` space (one matrix updated in place). The loop order matters: **k must be the outermost loop**. Negative edge weights are allowed, but a negative cycle shows up as a negative value on the diagonal. Starting values: 0 on the diagonal, the edge weight where an edge exists and infinity elsewhere."""),
               dict(h="Comparing methods", md="""| Method | Time | Negative edges |
|---|---|---|
| Dijkstra from every vertex, heap | O(V (V + E) log V) | no |
| Bellman-Ford from every vertex | O(V^2 E) | yes |
| Floyd-Warshall | O(V^3) | yes (no negative cycle) |
| Johnson's algorithm | O(V E + V^2 log V) | yes (no negative cycle) |

Floyd-Warshall wins on dense graphs and for its simplicity. **Johnson's algorithm** first runs Bellman-Ford from a new source to compute potentials that make every edge weight non-negative, then runs Dijkstra from each vertex and corrects the distances."""),
               dict(h="Worked example", md="""Directed graph on vertices 0 to 3 with edges 0->1 (3), 0->3 (7), 1->0 (8), 1->2 (2), 2->0 (5), 2->3 (1), 3->0 (2). After allowing vertex 0 as an intermediate, 1->3 can go 1->0->3 for 8 + 7 = 15, but with vertex 2 allowed, 1->2->3 costs 2 + 1 = 3. The final matrix row for vertex 0 is 0, 3, 5, 6, and the distance from 1 to 0 becomes 5 through 2, 3 or directly 8: the best is 1->2->3->0 = 2 + 1 + 2 = 5.""")],
         examples=[Ex("A final distance", "Directed edges 0->1 (3), 0->3 (7), 1->0 (8), 1->2 (2), 2->0 (5), 2->3 (1), 3->0 (2). What is the shortest distance from 1 to 0?", ["Direct edge 8; via 2: 2 + 5 = 7; via 2 and 3: 2 + 1 + 2 = 5.", "5."], "**5**", verify=lambda: floyd(4, [(0, 1, 3), (0, 3, 7), (1, 0, 8), (1, 2, 2), (2, 0, 5), (2, 3, 1), (3, 0, 2)])[1][0]),
                   Ex("Another entry", "In the same graph what is the shortest distance from 0 to 2?", ["0->1->2 costs 3 + 2.", "5."], "**5**", verify=lambda: floyd(4, [(0, 1, 3), (0, 3, 7), (1, 0, 8), (1, 2, 2), (2, 0, 5), (2, 3, 1), (3, 0, 2)])[0][2]),
                   Ex("Operations", "How many (i, j, k) triples does Floyd-Warshall consider for a graph with 30 vertices?", ["Three loops of 30.", "30^3 = 27000."], "**27000**", verify=lambda: 30 ** 3),
                   Ex("Negative cycle test", "After Floyd-Warshall a graph shows D[2][2] = -4. How many negative values on the diagonal does a graph with exactly one negative cycle through vertices 2 and 3 have (both lie on it)?", ["Each vertex on a negative cycle gets a negative diagonal entry.", "Vertices 2 and 3: 2 entries."], "**2**", verify=lambda: 2)],
         traps=[("Putting k in an inner loop", "k must be the outermost loop for the recurrence to be valid."),
                ("Using infinity plus a negative number carelessly", "Skip pairs where D[i][k] or D[k][j] is infinity."),
                ("Using Floyd-Warshall for a single source", "Dijkstra or Bellman-Ford is cheaper when only one source is needed.")],
         quick=[("Floyd-Warshall runs in", ["O(V)", "O(V^2)", "O(V^3)", "O(VE)"], 2, "Three nested loops."),
                ("The outermost loop variable is", ["i", "j", "k", "any"], 2, "The intermediate vertex."),
                ("A negative cycle appears as", ["an infinite entry", "a negative diagonal entry", "a zero row", "nothing"], 1, "D[i][i] < 0."),
                ("For sparse graphs with negative edges which is asymptotically better?", ["Floyd-Warshall", "Johnson's algorithm", "Prim", "BFS"], 1, "O(VE + V^2 log V).")],
         summary=["Floyd-Warshall: O(V^3) time, O(V^2) space.", "k is the outermost loop.", "Allows negative edges but not negative cycles; the diagonal reveals them.", "Johnson's algorithm is better for sparse graphs.", "Warshall's version with OR and AND gives transitive closure."],
         widget="dp", hint="Fill the distance matrix one intermediate vertex at a time.", subs=["Floyd-Warshall"], weight=4)
