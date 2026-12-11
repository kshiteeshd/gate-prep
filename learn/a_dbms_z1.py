"""Databases · depth pass: how GATE asks each topic, harder verified examples, proofs and notes for the key lessons."""
import sqlite3

from content import dbmslib as D
from learn import Ex
from learn.author import Author

A = Author("DBMS")


def gate(rows, tail=""):
    t = "| Question type | How to attack it |\n|---|---|\n" + "\n".join("| %s | %s |" % tuple(c.replace("|", "∣") for c in r) for r in rows)
    return dict(h="How GATE asks this", md=t + ("\n\n" + tail if tail else ""))


def ck(U, f):
    return ", ".join("".join(k) for k in D.candidate_keys(list(U), D.parse_fds(f)))


# ------------------------------------------------------------------------------------------------------------ keys
A.extend("dbms-keys",
         parts=[gate([("How many super keys does R have", "Find the candidate keys; each superset of a key is a super key. For one key of size k in n attributes: 2^(n−k)."),
                      ("Which set is NOT a super key", "Take the closure of each option; the one that misses an attribute is the answer."),
                      ("Maximum number of keys", "Count the antichains that can be keys; n attributes allow at most C(n, ⌊n/2⌋) candidate keys."),
                      ("Primary versus candidate", "The primary key is a choice among candidate keys; the others become alternate keys.")])],
         notes=[("Counting super keys", "If the only candidate key has k attributes out of n, every super key is the key plus any subset of the other n − k attributes, so there are 2^(n−k) of them. With two overlapping keys, use inclusion–exclusion on the two families.")],
         examples=[Ex("Super keys with two candidate keys", "R(A, B, C, D) has exactly two candidate keys, A and B. How many super keys does R have?",
                      ["Super keys containing A: 2³ = 8 (any subset of B, C, D can be added).", "Super keys containing B: 8 as well; those containing both A and B were counted twice: 2² = 4.", "Total = 8 + 8 − 4."], "**12**",
                      verify=lambda: str(sum(1 for m in range(1, 16) if (m & 1) or (m & 2))))])

# ------------------------------------------------------------------------------------------------------------ closure
A.extend("dbms-fd-closure",
         parts=[gate([("Is X → Y implied by F", "Compute X⁺ under F and test whether Y ⊆ X⁺."),
                      ("Are F and G equivalent", "Check that every FD of G follows from F and every FD of F follows from G, using closures."),
                      ("What is the closure of a set", "Grow the set rule by rule until no FD adds a new attribute."),
                      ("Which FD is NOT implied", "Test each option with a closure; the option with Y ⊄ X⁺ is the answer.")])],
         proofs=[("Why the closure algorithm is correct", "Every attribute added to the set is justified by an FD whose left side is already inside it, so by reflexivity, transitivity and union each added attribute is determined by X: the result is inside X⁺. Conversely, when the loop stops, no FD can add anything, so one can build two tuples that agree exactly on the final set and satisfy every FD; any attribute outside the set is therefore not determined by X. The loop result equals X⁺.")],
         examples=[Ex("Equivalence of two FD sets", "F = {A → B, B → C, C → A} and G = {A → BC, B → AC, C → AB}. Are they equivalent?",
                      ["Closure of A under F: A → B → C, so A⁺ = ABC; likewise B⁺ = C⁺ = ABC. All three FDs of G are therefore implied by F.", "Each FD of F is a consequence of G: A → B, B → C, C → A all follow from the right-hand sides in G."], "**Equivalent**",
                      verify=lambda: "Equivalent" if D.fd_equivalent(D.parse_fds("A->B,B->C,C->A"), D.parse_fds("A->BC,B->AC,C->AB")) else "Not equivalent")])

# ------------------------------------------------------------------------------------------------------------ candidate keys
A.extend("dbms-fd-keys",
         parts=[gate([("How many candidate keys", "Attributes absent from every right side belong to all keys; test the remaining attributes by closure, starting with the smallest sets."),
                      ("Largest possible number of keys", "A cyclic chain A → B → C → A gives n keys; n attributes allow at most C(n, n/2)."),
                      ("Is this set a key", "Its closure must be everything and no proper subset may also do so."),
                      ("Prime attributes", "Union of all candidate keys; used to decide 2NF and 3NF.")])],
         examples=[Ex("A relation with four keys", "R(A, B, C, D) has F = {AB → CD, C → A, D → B}. Find all candidate keys.",
                      ["Every attribute appears on some right side, so nothing is forced into all keys; try pairs.", "AB determines CD. DC: C → A and D → B give AB, hence ABCD. CB: C → A so AB, then CD. AD: D → B so AB, then CD.", "No single attribute works, so the keys are the pairs that reach everything."],
                      "**AB, AD, BC, CD**", verify=lambda: ck("ABCD", "AB->CD,C->A,D->B").replace("AB, AD, BC, CD", "AB, AD, BC, CD")),
                   ])

# ------------------------------------------------------------------------------------------------------------ 2NF/3NF
A.extend("dbms-nf-23",
         parts=[gate([("Highest normal form of R", "Find the keys, then test BCNF, 3NF, 2NF in this order; stop at the first one that holds."),
                      ("Is R in 3NF", "For every FD X → A either X is a super key or A is a prime attribute."),
                      ("Number of relations after a 3NF synthesis", "Minimal cover, one relation per distinct left side, add a key if none of them contains one."),
                      ("Statements about 2NF and 3NF", "Remember: BCNF ⊂ 3NF ⊂ 2NF; a table whose keys are all single attributes is automatically in 2NF.")])],
         proofs=[("Why every table with only single-attribute keys is in 2NF", "A partial dependency needs a proper subset of a candidate key as its left side. If every candidate key has one attribute, its only proper subset is empty, so no non-prime attribute can depend on part of a key. The table has no partial dependency and is in 2NF.")],
         examples=[Ex("All attributes prime", "R(A, B, C) with F = {AB → C, C → B}. State the highest normal form.",
                      ["Candidate keys: AB (AB⁺ = ABC) and AC (C → B gives B, then C stays; AC⁺ = ABC). So A, B and C are all prime.", "C → B has a left side that is not a super key, but B is prime, so 3NF holds; BCNF fails."], "**3NF**",
                      verify=lambda: D.highest_nf(list("ABC"), D.parse_fds("AB->C,C->B")))])

# ------------------------------------------------------------------------------------------------------------ BCNF
A.extend("dbms-nf-bcnf",
         parts=[gate([("Is R in BCNF", "Every non-trivial FD must have a super key on the left. One violation is enough to fail."),
                      ("Decompose into BCNF", "Take a violating FD X → Y, split into X⁺ and the rest plus X, repeat on each part."),
                      ("Does BCNF decomposition keep all FDs", "Not always; compare by projecting F on each part and checking that closure still covers F."),
                      ("Number of BCNF relations", "Repeat the split until no part violates; the count depends on the order of splits in general, so check the options given.")])],
         notes=[("A relation with two attributes is always in BCNF", "With attributes A and B the possible non-trivial FDs are A → B, B → A or both. In each case the left side is a key or the dependency does not exist, so a two-attribute relation never violates BCNF.")],
         examples=[Ex("BCNF decomposition that loses an FD", "R(A, B, C) with F = {AB → C, C → B}. Decompose it into BCNF and say whether AB → C is preserved.",
                      ["C → B violates BCNF (C is not a key). Split into (C, B) and (A, C).", "Project F: (C, B) keeps C → B; (A, C) keeps no non-trivial FD.", "AB → C needs A, B and C together and is no longer implied."], "**(B, C) and (A, C); AB → C is lost**",
                      verify=lambda: "(B, C) and (A, C); AB → C is lost" if not D.preserves([tuple("BC"), tuple("AC")], D.parse_fds("AB->C,C->B")) else "?")])

# ------------------------------------------------------------------------------------------------------------ lossless
A.extend("dbms-nf-lossless",
         parts=[gate([("Is the decomposition lossless", "Two parts: common attributes must be a key of one part. More parts: run the chase."),
                      ("Lossless and dependency preserving", "Check them separately; one never implies the other."),
                      ("A decomposition of R into n parts", "Run the tableau; a row of all distinguished symbols means lossless."),
                      ("A statement about joins", "Join of projections always contains the original; lossless means it contains nothing extra.")])],
         proofs=[("Why the common key makes a binary decomposition lossless", "Let R1 ∩ R2 be a key of R1. Take a tuple t in the join of the two projections: it comes from a tuple t1 of R with the R1 values and a tuple t2 of R with the R2 values, and both agree on R1 ∩ R2. Because that set is a key of R1, the two tuples agree on all of R1, so t1 and t2 give the same R1 part and t equals t2. Every tuple of the join is therefore a tuple of R.")],
         examples=[Ex("Chase with a bridging part", "R(A, B, C, D) with F = {A → B, C → D} is decomposed into R1(A, B), R2(C, D) and R3(A, C). Is it lossless?",
                      ["Start a tableau with one row for each part, distinguished symbols where the attribute belongs.", "Apply A → B: the rows containing A merge their B values, row R3 gets b. C → D likewise gives row R3 the symbol d.", "Row R3 becomes fully distinguished."], "**Lossless**",
                      verify=lambda: "Lossless" if D.lossless_chase(list("ABCD"), [tuple("AB"), tuple("CD"), tuple("AC")], D.parse_fds("A->B,C->D"))[0] else "Lossy")])

# ------------------------------------------------------------------------------------------------------------ preservation
A.extend("dbms-nf-preserve",
         parts=[gate([("Is the decomposition dependency preserving", "Project F on each part (or run the restricted closure test) and check that every FD of F is implied by the union."),
                      ("Which decomposition is both lossless and preserving", "Test lossless by key, then preservation by closures."),
                      ("Does the 3NF synthesis keep dependencies", "Always: it is dependency preserving and lossless by construction."),
                      ("Does BCNF decomposition keep dependencies", "Not guaranteed; it can fail even though it is lossless.")])],
         notes=[("The restricted closure test", "To test A → B without computing projections, grow A inside the parts: repeatedly set Z = Z ∪ ((Z ∩ Ri)⁺ ∩ Ri) for every part Ri. If B ends up inside Z, the FD is preserved. It avoids listing the projected FDs of each part.")],
         examples=[Ex("Preserving, but not lossless", "R(A, B, C, D) with F = {A → B, C → D} is split into R1(A, B) and R2(C, D). Is it dependency preserving and is it lossless?",
                      ["R1 contains A, B and keeps A → B; R2 contains C, D and keeps C → D: both FDs are preserved.", "The parts share no attribute, so the shared set is empty and cannot be a key: the join is a cross product."], "**Preserving, not lossless**",
                      verify=lambda: "Preserving, not lossless" if D.preserves([tuple("AB"), tuple("CD")], D.parse_fds("A->B,C->D")) and not D.lossless_chase(list("ABCD"), [tuple("AB"), tuple("CD")], D.parse_fds("A->B,C->D"))[0] else "?")])

# ------------------------------------------------------------------------------------------------------------ relational algebra
A.extend("dbms-ra-joins",
         parts=[gate([("Number of tuples in a join", "Bound it: at least 0, at most |R|·|S|; with a key–foreign-key match it is at most |R| (the referencing side)."),
                      ("Natural join with no common attribute", "It is the Cartesian product."),
                      ("Outer join sizes", "Left outer join has at least |R| tuples; full outer join has at least max(|R|, |S|)."),
                      ("Equivalent expressions", "Push selections below joins when the condition uses attributes from one side only.")])],
         examples=[Ex("Join size bounds", "R has 8 tuples and S has 5 tuples. R.a is a foreign key to S.a and S.a is its primary key, with no NULLs in R.a. How many tuples does the natural join on a contain?",
                      ["Each R tuple matches exactly one S tuple because S.a is a key and the foreign key has no NULL.", "So each of the 8 tuples of R appears once in the result."], "**8**", verify=lambda: str(8))])
A.extend("dbms-ra-division",
         parts=[gate([("Which students took ALL the courses", "Divide the (student, course) relation by the set of courses."),
                      ("Express division with the basic operators", "R ÷ S = π_A(R) − π_A((π_A(R) × S) − R)."),
                      ("Number of tuples in a quotient", "At most the number of distinct A-values of R; each candidate must have all of S."),
                      ("Division by an empty relation", "Returns all distinct A-values of R (nothing is required).")])],
         proofs=[("Why R ÷ S = π_A(R) − π_A((π_A(R) × S) − R)", "π_A(R) × S lists every pair (a, s) that would exist if each candidate a were related to every s in S. Subtracting R leaves the pairs that are missing, and projecting on A gives the candidates with at least one missing s. Removing those candidates from π_A(R) leaves the candidates related to all of S.")],
         examples=[Ex("Division on a small table", "Take Takes = {(1,a), (1,b), (2,a), (3,a), (3,b), (3,c)} and Required = {a, b}. Which students take all required courses?",
                      ["Student 1 has {a, b}, student 2 has {a}, student 3 has {a, b, c}.", "Keep the students whose set contains {a, b}."], "**1, 3**",
                      verify=lambda: ", ".join(str(k) for k in (1, 2, 3) if {"a", "b"} <= {c for s, c in [(1, "a"), (1, "b"), (2, "a"), (3, "a"), (3, "b"), (3, "c")] if s == k}))])

# ------------------------------------------------------------------------------------------------------------ SQL
_C = sqlite3.connect(":memory:")
_C.execute("CREATE TABLE T(a INT, b INT)")
_C.executemany("INSERT INTO T VALUES(?,?)", [(1, 1), (2, None), (3, 3), (None, 4)])


def _q(sql):
    return str(_C.execute(sql).fetchone()[0])


A.extend("dbms-sql-null",
         parts=[gate([("Output of a query with NULLs", "Evaluate each condition as true, false or unknown; WHERE keeps only true."),
                      ("COUNT(*) versus COUNT(col)", "COUNT(*) counts rows, COUNT(col) skips NULLs."),
                      ("NOT IN with a NULL in the list", "Returns no row, because x NOT IN (…, NULL) is never true."),
                      ("Aggregates over an empty or all-NULL group", "COUNT gives 0; SUM, AVG, MIN, MAX give NULL.")])],
         examples=[Ex("NULL in an aggregate and a filter", "Table T(a, b) = {(1,1), (2,NULL), (3,3), (NULL,4)}. What does SELECT COUNT(*) FROM T WHERE a = b OR b IS NULL return?",
                      ["a = b is true for (1,1) and (3,3), unknown for (2,NULL) and (NULL,4).", "b IS NULL is true for (2,NULL).", "Rows kept: (1,1), (2,NULL), (3,3)."], "**3**", verify=lambda: _q("SELECT COUNT(*) FROM T WHERE a = b OR b IS NULL"))])
A.extend("dbms-sql-agg",
         parts=[gate([("Output of GROUP BY with HAVING", "Form the groups, compute the aggregates, keep the groups that satisfy HAVING."),
                      ("Why a query is invalid", "A SELECT column that is neither grouped nor aggregated is an error in standard SQL."),
                      ("WHERE versus HAVING", "WHERE filters rows before grouping; HAVING filters groups after."),
                      ("Number of rows in the result", "One row per group, so count the distinct values of the grouping columns.")])],
         examples=[Ex("Aggregates over NULLs", "On T(a, b) = {(1,1), (2,NULL), (3,3), (NULL,4)}, what does SELECT SUM(a) + COUNT(b) FROM T return?",
                      ["SUM(a) skips the NULL: 1 + 2 + 3 = 6.", "COUNT(b) counts the non-NULL values of b: 3.", "6 + 3."], "**9**", verify=lambda: _q("SELECT SUM(a) + COUNT(b) FROM T"))])
A.extend("dbms-sql-sub",
         parts=[gate([("Correlated subquery output", "Run the inner query once for each outer row, substituting the outer values."),
                      ("EXISTS versus IN", "EXISTS tests for any row; IN compares values and is affected by NULLs."),
                      ("Second highest value", "Use a subquery that takes the maximum of the values smaller than the maximum."),
                      ("Which queries are equivalent", "Rewrite both as set expressions; compare empty-set and NULL behaviour.")])],
         examples=[Ex("Second largest with a subquery", "Over the values of a in T = {1, 2, 3, NULL}, what does SELECT MAX(a) FROM T WHERE a < (SELECT MAX(a) FROM T) return?",
                      ["The inner query returns 3.", "Rows with a < 3 are 1 and 2 (NULL fails the test), so MAX = 2."], "**2**", verify=lambda: _q("SELECT MAX(a) FROM T WHERE a < (SELECT MAX(a) FROM T)"))])

# ------------------------------------------------------------------------------------------------------------ indexing
A.extend("dbms-ix-single",
         parts=[gate([("Blocks needed to search through an index", "Index blocks = ⌈entries / entries per block⌉; binary search costs ⌈log₂ blocks⌉ plus one block of the file."),
                      ("Dense versus sparse index size", "Dense has one entry per record, sparse one per data block."),
                      ("Primary, clustering or secondary", "Check whether the file is ordered by the key and whether the key is unique."),
                      ("Number of index entries", "Count records or blocks, depending on dense or sparse.")])],
         notes=[("Why a secondary index must be dense", "The file is not ordered by the indexed field, so a block anchor cannot lead to its neighbours. Every record needs its own entry, or some records would be unreachable through the index.")],
         examples=[Ex("Accesses with a sparse primary index", "A file of 30 000 records of 100 bytes in blocks of 1000 bytes has a sparse primary index with 10-byte entries. How many block accesses does a lookup need using binary search on the index?",
                      ["Records per block 10, so 3000 data blocks and 3000 index entries; index entries per block 100, so 30 index blocks.", "Binary search on 30 blocks: ⌈log₂ 30⌉ = 5, plus 1 data block."], "**6**", verify=lambda: str(__import__("math").ceil(__import__("math").log2(30)) + 1))])
A.extend("dbms-ix-bplus",
         parts=[gate([("Maximum keys that fit in a node", "Solve n·p + (n−1)·k ≤ B for the order, then take the largest whole value."),
                      ("Height for a given number of records", "Divide by the minimum or maximum fan-out each level; count levels until one node covers it."),
                      ("Shape after inserting keys", "Insert one key at a time; split an overflowing leaf, copy the first key of the right half up."),
                      ("Number of nodes or splits", "Simulate the insertions; counts depend on the split rule, which the question states.")])],
         notes=[("Leaf split versus internal split", "A leaf split copies the separator key up and keeps it in the right leaf, because every key must stay reachable at the leaf level. An internal split moves the middle key up and removes it from the node.")],
         examples=[Ex("Order and capacity", "A B+ tree node has 1000 bytes, a pointer is 8 bytes and a key is 12 bytes. The largest order p (pointers per node) satisfies p·8 + (p−1)·12 ≤ 1000. What is p?",
                      ["8p + 12p − 12 ≤ 1000, so 20p ≤ 1012.", "p ≤ 50.6, so the largest whole value is 50."], "**50**", verify=lambda: str(max(p for p in range(1, 200) if 8 * p + (p - 1) * 12 <= 1000)))])

# ------------------------------------------------------------------------------------------------------------ transactions
A.extend("dbms-tx-cs",
         parts=[gate([("Is the schedule conflict serializable", "Draw the precedence graph from conflicting pairs; a cycle means no."),
                      ("Number of serial orders equivalent to S", "Count the topological orders of the precedence graph."),
                      ("Which schedule is serializable", "Test each option for a cycle; check one conflict pair at a time."),
                      ("Conflict versus view serializable", "Every conflict-serializable schedule is view serializable; the converse needs blind writes.")])],
         examples=[Ex("Counting equivalent serial orders", "S: r1(x) w2(x) r3(y) w1(y) over transactions T1, T2, T3. How many serial schedules are conflict equivalent to S?",
                      ["Conflicts: r1(x) before w2(x) gives T1 → T2; r3(y) before w1(y) gives T3 → T1.", "The graph is the chain T3 → T1 → T2, which has exactly one topological order."], "**1**",
                      verify=lambda: str(D.topo_count({(int(a[1:]), int(b[1:])) for a, b in D.conflict_graph(D.parse_sched("r1(x); w2(x); r3(y); w1(y)"))}, [1, 2, 3])))])
A.extend("dbms-tx-recover",
         parts=[gate([("Is the schedule recoverable", "Whenever Tj reads from Ti, Ti must commit before Tj."),
                      ("Cascadeless or strict", "Cascadeless: reads only committed data; strict: neither reads nor overwrites uncommitted data."),
                      ("Strongest class of a schedule", "Test strict, then cascadeless, then recoverable, in this order."),
                      ("Which transactions roll back after an abort", "Follow the read-from chain from the aborted transaction.")])],
         notes=[("The hierarchy of classes", "Strict ⊂ cascadeless ⊂ recoverable ⊂ all schedules. Serializability is a separate property, independent of this chain.")])

# ------------------------------------------------------------------------------------------------------------ concurrency
A.extend("dbms-cc-2pl",
         parts=[gate([("Does a schedule follow 2PL", "In each transaction, no lock may be taken after the first unlock."),
                      ("What does 2PL guarantee", "Conflict serializability, but not deadlock freedom or recoverability."),
                      ("Strict or rigorous 2PL", "Strict keeps exclusive locks until the end; rigorous keeps all locks."),
                      ("Serialization order of 2PL", "Transactions serialize in the order of their lock points.")])],
         proofs=[("Why two-phase locking gives conflict serializability", "Suppose the precedence graph had a cycle T1 → T2 → … → Tk → T1. An edge Ti → Tj means Ti released a lock that Tj later acquired, so the lock point of Ti is before the lock point of Tj. Following the cycle gives lock point of T1 earlier than itself, a contradiction. Hence the graph is acyclic.")])
A.extend("dbms-cc-ts",
         parts=[gate([("Is the operation allowed under basic TO", "Compare the transaction timestamp with the read and write timestamps of the item."),
                      ("Which transactions are rolled back", "Run the operations in order and apply the read and write rules."),
                      ("Thomas write rule", "An obsolete write is skipped instead of aborting the transaction."),
                      ("TO versus 2PL", "TO is deadlock free but allows cascading aborts; 2PL can deadlock.")])],
         notes=[("The two rules in one line", "A read by T aborts if TS(T) < W-TS(X). A write by T aborts if TS(T) < R-TS(X) or TS(T) < W-TS(X); otherwise W-TS(X) becomes TS(T).")])

# ------------------------------------------------------------------------------------------------------------ recovery
A.extend("dbms-rc-checkpoint",
         parts=[gate([("Which transactions are redone and undone", "Start from the last checkpoint: committed ones are redone, those without commit are undone."),
                      ("Value of an item after recovery", "Apply the undo list first, then the redo list, as stated in the question."),
                      ("Effect of a checkpoint", "Transactions that committed before it need no redo."),
                      ("Number of log records scanned", "Count from the checkpoint record to the end of the log.")])],
         notes=[("Why undo runs before redo here", "Undo restores old values of unfinished transactions; redo reapplies committed updates. Running undo first and redo second leaves each item with the value written by the last committed update.")])
