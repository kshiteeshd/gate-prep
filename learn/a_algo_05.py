"""Algorithms · Module 5: Dynamic Programming (chapters 21-25). The seven hand-written DP lessons are re-placed into the new chapters."""
from learn.author import Author, adopt

A = Author("ALGO")
A.section("5. Dynamic Programming")

A.chapter("DP Fundamentals", "5.1 DP Fundamentals")
adopt(A, "algo-dp-method",
      defs=[("Overlapping subproblems", "The same smaller problem is needed again and again by different branches of the recursion."),
            ("Optimal substructure", "An optimal answer is built from optimal answers to smaller subproblems."),
            ("Memoisation and tabulation", "Memoisation stores results of a top-down recursion; tabulation fills a table bottom-up in dependency order.")],
      subs=["Concepts", "DP states and cost"])

A.chapter("Knapsack and Coin Change", "5.2 Knapsack and Coin Change")
adopt(A, "algo-dp-knapsack",
      defs=[("0/1 knapsack", "Choose whole items to maximise value without exceeding the weight capacity W; each item is taken or left."),
            ("Subset sum", "Decide whether some subset of the given integers adds up exactly to a target.")],
      subs=["0/1 Knapsack", "Knapsack table"])
adopt(A, "algo-dp-1d",
      defs=[("Coin change", "Find the fewest coins, or the number of ways, that add up to an amount using given denominations."),
            ("Longest increasing subsequence", "The longest subsequence of a sequence whose values are strictly increasing; it need not be contiguous.")],
      subs=["Coin change / LIS", "Coin change table"])

A.chapter("Sequence-Based Problems", "5.3 Sequence-Based Problems")
adopt(A, "algo-dp-lcs",
      defs=[("Subsequence", "A sequence obtained from another by deleting zero or more elements without changing the order of the rest."),
            ("Longest common subsequence", "The longest sequence that is a subsequence of both input strings.")],
      subs=["LCS", "LCS table", "LIS table"])
adopt(A, "algo-dp-edit",
      defs=[("Edit distance", "The smallest number of insertions, deletions and substitutions needed to turn one string into another.")],
      subs=["Edit distance", "Edit distance table"])

A.chapter("Matrix Chain Multiplication", "5.4 Matrix Chain Multiplication")
adopt(A, "algo-dp-matrix-chain",
      defs=[("Matrix-chain multiplication", "Choose the parenthesisation of a product of matrices that needs the fewest scalar multiplications."),
            ("Interval DP", "A dynamic program whose states are intervals [i, j] filled in order of increasing interval length.")],
      subs=["Matrix chain", "Matrix chain table"])

A.chapter("Advanced DP Analysis", "5.5 Advanced DP Analysis")
adopt(A, "algo-dp-problem-set",
      defs=[("Choosing a method", "Use dynamic programming for overlapping subproblems with optimal substructure, greedy when a proved local rule exists, and divide and conquer when subproblems are independent.")],
      subs=["Choosing DP, greedy or D&C"])
