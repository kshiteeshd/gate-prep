"""Algorithms (8 modules x 5 chapters): moves every question group written for the first Algorithms layout into its new chapter."""
from content import kit

AS, RC, SS, GR, DP, GA_, CC = ("Asymptotic Analysis", "Recurrences & Divide and Conquer", "Sorting & Searching", "Greedy Algorithms",
                               "Dynamic Programming", "Graph Algorithms", "Complexity Classes")
MAP = {
    (AS, "Concepts"): "Algorithm Fundamentals", (AS, "Asymptotic notation"): "Asymptotic Notations", (AS, "Growth rates"): "Time and Space Complexity",
    (AS, "Loop analysis"): "Complexity of Iterative Algorithms",
    (RC, "Recurrence evaluation"): "Substitution and Iteration Methods", (RC, "Master theorem"): "Master's Theorem",
    (RC, "Binary search / merge"): "Divide and Conquer", (RC, "Divide and conquer"): "Divide and Conquer",
    (SS, "Concepts"): "Sorting Properties", (SS, "Sorting counts"): "Elementary Sorting", (SS, "Quicksort partition"): "Efficient Sorting",
    (SS, "Heaps"): "Efficient Sorting", (SS, "Lower bounds"): "Sorting Properties", (SS, "Hashing"): "Hashing",
    (GR, "Concepts"): "Greedy Strategy", (GR, "Activity selection"): "Activity Selection", (GR, "Knapsack (fractional)"): "Fractional Knapsack",
    (GR, "Huffman coding"): "Huffman Coding", (GR, "Job sequencing"): "Greedy Problem Analysis",
    (DP, "Concepts"): "DP Fundamentals", (DP, "DP states and cost"): "DP Fundamentals", (DP, "0/1 Knapsack"): "Knapsack and Coin Change",
    (DP, "Knapsack table"): "Knapsack and Coin Change", (DP, "Coin change / LIS"): "Knapsack and Coin Change", (DP, "Coin change table"): "Knapsack and Coin Change",
    (DP, "LCS"): "Sequence-Based Problems", (DP, "LCS table"): "Sequence-Based Problems", (DP, "Edit distance"): "Sequence-Based Problems",
    (DP, "Edit distance table"): "Sequence-Based Problems", (DP, "LIS table"): "Sequence-Based Problems",
    (DP, "Matrix chain"): "Matrix Chain Multiplication", (DP, "Matrix chain table"): "Matrix Chain Multiplication",
    (DP, "Choosing DP, greedy or D&C"): "Advanced DP Analysis",
    (GA_, "Concepts"): "Graph Properties and Analysis", (GA_, "Graph counting"): "Graph Properties and Analysis", (GA_, "MST"): "Minimum Spanning Tree Properties",
    (GA_, "SCC / components"): "Graph Connectivity and Cycle Detection", (GA_, "Shortest paths"): "Single-Source Shortest Paths", (GA_, "Topological order"): "Topological Sorting",
    (CC, "Concepts"): "Computational Complexity", (CC, "Classification"): "P, NP and NP-Completeness", (CC, "NP problems on small graphs"): "P, NP and NP-Completeness",
    (CC, "Reductions"): "P, NP and NP-Completeness", (CC, "Subset sum & SAT"): "P, NP and NP-Completeness",
}
for g in kit.REG + kit.CUR:
    if g["subject"] == "ALGO" and (g["topic"], g["sub"]) in MAP:
        g["topic"] = MAP[(g["topic"], g["sub"])]
