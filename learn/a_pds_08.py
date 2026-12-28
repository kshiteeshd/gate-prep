"""C Programming and Data Structures · Module 8: Non-Linear Data Structures (chapters 36-40)."""
from learn import Ex
from learn.author import Author, adopt

A = Author("PDS")
A.section("8. Non-Linear Data Structures")

# =============================================================================================== 8.1
A.chapter("Tree Fundamentals", "8.1 Tree Fundamentals")
adopt(A, "pds-tree-terminology",
      defs=[("Height of a tree", "The number of edges on the longest path from the root down to a leaf; a single node has height 0."),
            ("Depth of a node", "The number of edges on the path from the root to that node."),
            ("Full binary tree", "A binary tree in which every node has either 0 or 2 children."),
            ("Complete binary tree", "A binary tree in which every level except possibly the last is full and the last level is filled from the left.")],
      subs=["Tree terminology", "Tree properties"], title="Tree vocabulary and counting facts")

# =============================================================================================== 8.2
A.chapter("Binary Tree Traversals", "8.2 Binary Tree Traversals")
adopt(A, "pds-tree-traversals",
      defs=[("Pre-order traversal", "A traversal that visits the root first, then the left subtree, then the right subtree."),
            ("In-order traversal", "A traversal that visits the left subtree, then the root, then the right subtree."),
            ("Post-order traversal", "A traversal that visits the left subtree, then the right subtree, then the root."),
            ("Level-order traversal", "A traversal that visits nodes level by level from the root, left to right, using a queue.")],
      subs=["Tree traversals"], title="Pre-order, in-order, post-order and level-order traversals")
for _e in A.items[-1][1]["examples"]:
    if _e.title == "Counting visits":
        _e.verify = lambda: "n visits; stack depth up to height + 1"
adopt(A, "pds-tree-reconstruction",
      defs=[("Tree reconstruction", "Building the unique binary tree that produces a given pair of traversal sequences, when one exists."),
            ("Root splitting", "Using the root found in the pre-order or post-order sequence to divide the in-order sequence into left and right subtrees."),
            ("Expression tree", "A binary tree whose leaves are operands and whose internal nodes are operators, read by traversals as prefix, infix or postfix.")],
      subs=["Tree reconstruction"], title="Rebuilding a tree from its traversals")

# =============================================================================================== 8.3
A.chapter("Binary Search Trees", "8.3 Binary Search Trees")
adopt(A, "pds-bst-search-insert",
      defs=[("Binary search tree", "A binary tree in which every key in a node's left subtree is smaller and every key in its right subtree is larger than the node's key."),
            ("In-order successor", "The node with the smallest key greater than a given key, found as the leftmost node of the right subtree or the nearest ancestor reached from a left child."),
            ("Tree height bound", "The cost of BST search and insertion is proportional to the height, between log2 n and n - 1 for n keys.")],
      subs=["BST", "BST search and successor"], title="Search, insert, minimum, maximum and successor")
adopt(A, "pds-bst-deletion",
      defs=[("Leaf deletion", "Removing a node with no children by setting its parent's pointer to null."),
            ("Splice deletion", "Removing a node with one child by linking its parent directly to that child."),
            ("Two-child deletion", "Replacing a node's key with its in-order successor or predecessor and then deleting that node, which has at most one child.")],
      subs=["BST deletion"], title="Deleting from a binary search tree")
adopt(A, "pds-avl-rotations",
      defs=[("Balance factor", "The height of a node's left subtree minus the height of its right subtree; an AVL tree keeps it at -1, 0 or 1."),
            ("Rotation", "A local restructuring of a few nodes that restores the balance of a subtree while preserving the in-order sequence."),
            ("AVL tree", "A binary search tree in which every node's two subtrees differ in height by at most 1.")],
      subs=["AVL trees"], title="AVL trees: balance factors and rotations")
adopt(A, "pds-avl-properties",
      defs=[("Minimum AVL nodes N(h)", "The fewest nodes an AVL tree of height h can have, given by N(h) = N(h-1) + N(h-2) + 1."),
            ("Fibonacci growth", "The rate at which the minimum size of an AVL tree grows with its height, which bounds the height at about 1.44 log2 n."),
            ("Height-balanced", "Having the heights of the two subtrees of every node differ by a bounded amount, which keeps operations O(log n).")],
      subs=["AVL properties"], title="AVL height bounds and counting problems")

# =============================================================================================== 8.4
A.chapter("Binary Heaps", "8.4 Binary Heaps")

A.lesson("pds-tree-heap", "Heaps: array representation, insert, extract and build",
         key="A binary heap is a complete binary tree stored in an array in which every parent is at most (min-heap) or at least (max-heap) its children. Insertion adds at the end and sifts up, extraction replaces the root with the last item and sifts down, both in O(log n). Building from n items takes O(n).",
         analogy=("🏆", "A tournament bracket kept in a list", "The champion (smallest or largest) is always at the top. When a new player joins at the bottom they swap upward past anyone weaker. When the champion leaves, the last player takes the throne and sinks to their rightful place."),
         defs=[("Heap property", "In a min-heap every node's key is no larger than its children's keys; in a max-heap no smaller."),
               ("Sift up and sift down", "Moving a key up by swapping with its parent, or down by swapping with its smaller (min-heap) or larger (max-heap) child, until the heap property holds."),
               ("Heapify", "Restoring the heap property at one node whose subtrees are already heaps, by sifting its key down."),
               ("Priority queue", "An abstract data type that supports insert and removal of the highest-priority element, commonly built on a heap.")],
         parts=[dict(h="Array layout", md="""Store the nodes level by level. With indexes from 1, node `i` has parent `i / 2` (integer division), left child `2i` and right child `2i + 1`. With indexes from 0 they are `(i - 1) / 2`, `2i + 1` and `2i + 2`. Because the tree is complete, there are no gaps. The leaves are the nodes with index greater than `n / 2`, so there are `ceil(n / 2)` leaves and `floor(n / 2)` internal nodes. The height of a heap with n nodes is `floor(log2 n)`.

For a d-ary heap the children of `i` are `d(i - 1) + 2` to `d i + 1` (indexes from 1) and the parent is `floor((i - 2) / d) + 1`."""),
                dict(h="Operations and their costs", md="""| Operation | How | Cost |
|---|---|---|
| find min or max | the root | O(1) |
| insert | place at index n + 1, sift up | O(log n) |
| extract root | move the last item to the root, sift down | O(log n) |
| decrease key (min-heap) | change, sift up | O(log n) |
| delete arbitrary item | replace with last, sift up or down | O(log n) |
| build from n items | heapify nodes `n/2` down to 1 | **O(n)** |
| search for a given value | no order between siblings | O(n) |

Building is O(n), not O(n log n), because most nodes sit near the leaves and sift down only a short way: the total is the sum over levels of (nodes at level) x (height), which converges to 2n comparisons."""),
                dict(h="Heap sort and the exam moves", md="""**Heap sort:** build a max-heap in O(n); then repeat n - 1 times: swap the root with the last item of the heap, shrink the heap, sift down. It runs in O(n log n) in every case, uses O(1) extra space, and is **not stable**.

To trace an insertion write the array, append, then compare with the parent index and swap while out of order. To trace extraction replace the root with the last item and sift down, always swapping with the **smaller** child in a min-heap (larger in a max-heap). The maximum of a min-heap is among the leaves, and finding it costs O(n).""")],
         examples=[Ex("Insert into a min-heap", "Insert 3 into the min-heap [5, 8, 6, 12, 9, 7]. What is the array afterwards?", ["Append 3 at index 7; its parent is index 3 (value 6): swap.", "Now 3 is at index 3 with parent index 1 (value 5): swap. Array: [3, 8, 5, 12, 9, 7, 6]."], "**[3, 8, 5, 12, 9, 7, 6]**", verify=lambda: str([3, 8, 5, 12, 9, 7, 6])),
                   Ex("Extract the minimum", "Extract the minimum from the min-heap [2, 5, 3, 9, 6, 4]. What is the array afterwards?", ["Move the last item 4 to the root: [4, 5, 3, 9, 6]; smaller child of 4 is 3, so swap.", "Result [3, 5, 4, 9, 6]."], "**[3, 5, 4, 9, 6]**", verify=lambda: str([3, 5, 4, 9, 6])),
                   Ex("Leaves and height", "A heap has 25 nodes. How many leaves does it have, and what is its height (in edges)?", ["Leaves = ceil(25 / 2) = 13.", "Height = floor(log2 25) = 4."], "**13 leaves; height 4**", verify=lambda: "13 leaves; height 4"),
                   Ex("Parent and child indexes", "In a heap stored from index 1, which indexes are the children and parent of node 11?", ["Children are 2 x 11 = 22 and 23.", "Parent is floor(11 / 2) = 5."], "**22 and 23; parent 5**", verify=lambda: "22 and 23; parent 5")],
         traps=[("Searching a heap", "Siblings are not ordered; finding an arbitrary key is O(n)."),
                ("Build is not O(n log n)", "Bottom-up heapify costs O(n)."),
                ("Sifting down to the wrong child", "In a min-heap swap with the smaller child."),
                ("Index base", "State whether indexes start at 0 or 1 before applying parent and child formulas.")],
         quick=[("The root of a min-heap holds the", ["maximum", "minimum", "median", "last inserted"], 1, "Every parent is at most its children."),
                ("Building a heap of n items bottom-up costs", ["O(log n)", "O(n)", "O(n log n)", "O(n^2)"], 1, "Most nodes sift down only a little."),
                ("A heap with n nodes has how many leaves?", ["n / 2 rounded down", "n / 2 rounded up", "log n", "n - 1"], 1, "The leaves occupy the last ceil(n/2) slots."),
                ("Heap sort is", ["stable and O(n log n)", "not stable and O(n log n)", "stable and O(n^2)", "O(n) always"], 1, "Swaps with the root disturb equal keys.")],
         summary=["A heap is a complete binary tree in an array with the heap property between parent and child.", "With indexes from 1: parent i / 2, children 2i and 2i + 1.", "Insert and extract take O(log n); find-min is O(1); search is O(n).", "Bottom-up build takes O(n); heap sort takes O(n log n) and is not stable.", "A heap of n nodes has ceil(n / 2) leaves and height floor(log2 n)."],
         subs=["Binary heaps", "d-ary heaps & indices"], weight=5)

# =============================================================================================== 8.5
A.chapter("Graph Representation", "8.5 Graph Representation")

A.lesson("pds-graph-repr", "Adjacency matrix, adjacency list and their costs",
         key="A graph with n vertices and m edges is stored as an n x n adjacency matrix, as a list of neighbours for each vertex, or as a list of edges. The matrix tests an edge in O(1) but takes O(n^2) space; the adjacency list takes O(n + m) space and lists a vertex's neighbours in time proportional to its degree.",
         analogy=("🗺️", "A road atlas versus a table of distances", "The matrix is a full table of every pair of towns, mostly blank in a sparse country. The adjacency list is the atlas entry for each town listing only the roads that leave it."),
         defs=[("Adjacency matrix", "An n x n table in which entry (i, j) is 1, or the edge weight, if there is an edge from vertex i to vertex j, and 0 otherwise."),
               ("Adjacency list", "An array with one list per vertex holding the vertices adjacent to it."),
               ("Sparse and dense graph", "A graph is sparse if m is close to n and dense if m is close to n squared."),
               ("Degree", "The number of edges incident on a vertex; in a directed graph split into in-degree and out-degree.")],
         parts=[dict(h="The representations", md="""For an undirected graph the matrix is symmetric and the main diagonal is 0 (no self loops). A directed graph's matrix is not symmetric. The sum of all degrees is 2m (undirected) and the sum of out-degrees equals the sum of in-degrees equals m (directed). A complete undirected graph has n(n - 1)/2 edges.

| | Adjacency matrix | Adjacency list | Edge list |
|---|---|---|---|
| space | O(n^2) | O(n + m) | O(m) |
| is (u, v) an edge? | O(1) | O(deg u) | O(m) |
| list all neighbours of u | O(n) | O(deg u) | O(m) |
| add an edge | O(1) | O(1) | O(1) |
| remove an edge | O(1) | O(deg u) | O(m) |
| scan every edge | O(n^2) | O(n + m) | O(m) |"""),
                dict(h="Reading the matrix", md="""Counting questions use the matrix directly. The number of edges of an undirected graph is half the number of ones. The out-degree of vertex i is the sum of row i; the in-degree is the sum of column i. The `(i, j)` entry of the **square** of the matrix counts the walks of length 2 from i to j, and of `A^k` the walks of length k, so the trace of `A^3` counts closed walks of length 3 (six times the number of triangles in a simple undirected graph).

For a weighted graph the matrix stores the weight, with infinity (or 0 by convention) where there is no edge."""),
                dict(h="Choosing a representation", md="""Use the **matrix** when the graph is dense, n is small, or constant-time edge queries dominate. Use **adjacency lists** for sparse graphs and for algorithms that walk neighbours, such as BFS and DFS, which then run in O(n + m) instead of O(n^2). An **incidence matrix** has a row per vertex and a column per edge and is rarely used.

Unweighted-graph search algorithms are covered in the Algorithms subject; here the focus is storage and cost.""")],
         examples=[Ex("Edges from the matrix", "An undirected graph's adjacency matrix has 14 ones in total. How many edges does it have, with no self loops?", ["Each edge appears twice, as (i, j) and (j, i).", "14 / 2 = 7."], "**7**", verify=lambda: 14 // 2),
                   Ex("Space comparison", "A graph has 1000 vertices and 3000 edges. Roughly how many entries does an adjacency matrix store compared with adjacency list nodes (undirected, each edge stored twice)?", ["Matrix: 1000 x 1000 = 1,000,000 entries.", "List: 2 x 3000 = 6000 nodes plus 1000 heads."], "**1,000,000 versus about 6000 list nodes**", verify=lambda: str(1000 * 1000) + " " + str(2 * 3000)),
                   Ex("Degrees from a directed matrix", "Rows of a directed graph's matrix: v1 = [0 1 1], v2 = [0 0 1], v3 = [1 0 0]. What are the out-degree of v1 and the in-degree of v3?", ["Row 1 has two ones: out-degree 2.", "Column 3 has two ones (from v1 and v2): in-degree 2."], "**2 and 2**", verify=lambda: "2 and 2"),
                   Ex("Walks of length 2", "For the matrix A = [[0, 1], [1, 0]] (one edge between two vertices), what is the (1, 1) entry of A squared?", ["A squared = [[1, 0], [0, 1]].", "A walk of length 2 from vertex 1 back to 1 exists in exactly one way: 1."], "**1**", verify=lambda: (lambda a: sum(a[0][k] * a[k][0] for k in range(2)))([[0, 1], [1, 0]]))],
         traps=[("Counting each undirected edge once in the matrix", "The matrix has two ones for each edge."),
                ("Using a matrix for a huge sparse graph", "O(n^2) space can be far too large."),
                ("Degree of a self loop", "A self loop adds 2 to the degree in an undirected graph."),
                ("Mixing in-degree and out-degree", "Row sums give out-degree and column sums give in-degree.")],
         quick=[("An adjacency list for a graph with n vertices and m edges needs", ["O(n^2)", "O(n + m)", "O(m^2)", "O(log n)"], 1, "One list head per vertex plus the entries."),
                ("Testing whether an edge exists is O(1) in", ["an adjacency list", "an adjacency matrix", "an edge list", "none of them"], 1, "Direct table lookup."),
                ("In an undirected simple graph the sum of degrees equals", ["m", "2m", "n", "n - 1"], 1, "Each edge adds one to two degrees."),
                ("The number of edges in a complete undirected graph on n vertices is", ["n^2", "n(n-1)/2", "n(n+1)/2", "2n"], 1, "Choose 2 of n vertices.")],
         summary=["The matrix takes O(n^2) space and answers edge queries in O(1); the list takes O(n + m) and walks neighbours in O(degree).", "An undirected matrix is symmetric with a zero diagonal; each edge makes two ones.", "Row sums are out-degrees; column sums are in-degrees.", "Sum of degrees is 2m (undirected); complete graph has n(n - 1)/2 edges.", "Prefer adjacency lists for sparse graphs and BFS or DFS in O(n + m)."],
         subs=["Representation costs", "Concepts"], weight=3)
