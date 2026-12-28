"""Programming & Data Structures (8 modules x 5 chapters): moves every question group written for the first PDS layout into its new chapter."""
from content import kit

CP, RE, ASQ, LL, TR, HH, GR = ("C Programming & Pointers", "Recursion", "Arrays, Stacks & Queues", "Linked Lists", "Trees & BST", "Heaps & Hashing", "Graph Representation")
MAP = {
    (CP, "Concepts"): "Introduction to C", (CP, "Operators & arithmetic"): "Operators", (CP, "Loops & control flow"): "Control Flow",
    (CP, "Macros & scope"): "Preprocessor Directives", (CP, "Pointers & arrays"): "Pointers and Arrays", (CP, "Structs & memory"): "Structure Memory and Unions",
    (RE, "Concepts"): "Recursion Fundamentals", (RE, "Recursive functions"): "Advanced Recursion", (RE, "Recursion traces"): "Function and Recursion Analysis",
    (ASQ, "Concepts"): "Data Structure Fundamentals", (ASQ, "Expression evaluation"): "Stacks", (ASQ, "Stack permutations"): "Stacks", (ASQ, "Queues"): "Queues",
    (LL, "Concepts"): "Singly Linked Lists", (LL, "List operations"): "Singly Linked Lists", (LL, "Cycle detection"): "Advanced Linked Lists",
    (TR, "Concepts"): "Tree Fundamentals", (TR, "Tree terminology"): "Tree Fundamentals", (TR, "Tree properties"): "Tree Fundamentals",
    (TR, "Tree traversals"): "Binary Tree Traversals", (TR, "Tree reconstruction"): "Binary Tree Traversals",
    (TR, "BST"): "Binary Search Trees", (TR, "BST deletion"): "Binary Search Trees", (TR, "BST search and successor"): "Binary Search Trees",
    (TR, "AVL trees"): "Binary Search Trees", (TR, "AVL properties"): "Binary Search Trees",
    (HH, "Concepts"): "Binary Heaps", (HH, "Binary heaps"): "Binary Heaps", (HH, "d-ary heaps & indices"): "Binary Heaps",
    (GR, "Concepts"): "Graph Representation", (GR, "Representation costs"): "Graph Representation", (GR, "Traversals"): "Graph Representation",
}
for g in kit.REG + kit.CUR:
    if g["subject"] == "PDS" and (g["topic"], g["sub"]) in MAP:
        g["topic"] = MAP[(g["topic"], g["sub"])]
    elif g["subject"] == "PDS" and g["topic"] == HH and g["sub"] == "Hash tables":
        g["subject"], g["topic"] = "ALGO", "Hashing"
