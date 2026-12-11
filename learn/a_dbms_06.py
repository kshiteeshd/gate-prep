"""Databases · Section 5 Transactions: Chapter 10 Transactions & Schedules, Chapter 11 Concurrency Control, Chapter 12 Recovery."""
import itertools
import math

from content import dbmslib as D
from learn import Ex
from learn.author import Author

A = Author("DBMS")
A.section("Transactions")
A.chapter("Transactions & Schedules")


def PS(text):
    return D.parse_sched(text.replace(" ", "; "))


def nodes(ops):
    return sorted({t for t, _, _ in ops})


def edges(ops):
    return D.conflict_graph(ops)


def cs(ops):
    return not D.has_cycle(edges(ops), nodes(ops))


def eds(ops):
    return ", ".join("%s → %s" % e for e in sorted(edges(ops))) or "none"


def serial_orders(ops):
    return ["".join(o) for o in D.topo_orders(edges(ops), nodes(ops))]


# ------------------------------------------------------------------------------------------------ 10.1
A.lesson("dbms-tx-acid", "Transactions and the ACID properties",
         key="A transaction is a unit of work that must either complete entirely or leave no trace. ACID names its four guarantees: atomicity, consistency, isolation and durability. The recovery manager provides atomicity and durability; concurrency control provides isolation; the application and constraints give consistency.",
         analogy=("🏧", "A cash transfer", "Moving money between accounts must debit one and credit the other, or do neither (atomicity), must not show half the transfer to others (isolation), must keep the total unchanged (consistency) and must survive a power cut after the receipt (durability)."),
         defs=[("Transaction", "A sequence of database operations treated as one logical unit of work, ending with COMMIT or ABORT."),
               ("Atomicity", "All operations of a transaction are performed, or none of them is."),
               ("Isolation", "Concurrent transactions behave as if they had run one after another."),
               ("Durability", "Once a transaction commits, its effects survive any later failure.")],
         parts=[dict(h="The four properties", md="""| Property | Meaning | Ensured by |
|---|---|---|
| Atomicity | all or nothing | recovery manager (undo via the log) |
| Consistency | a consistent state becomes another consistent state | integrity constraints and the programmer |
| Isolation | no interference between concurrent transactions | concurrency control (locks, timestamps, MVCC) |
| Durability | committed changes persist | recovery manager (write-ahead log, redo) |

Consistency is the odd one out: the DBMS checks declared constraints, but correct business logic is the application's duty."""),
                 dict(h="States of a transaction", md="""A transaction moves through: **active** (executing) → **partially committed** (the last statement has run) → **committed** (the changes are safely recorded). From active or partially committed it can go to **failed** (an error or a failed commit) → **aborted** (rolled back; the system may restart it or kill it).

A committed transaction can be undone only by a new, **compensating** transaction. Aborted transactions leave no effect on the database."""),
                 dict(h="Kinds of failure", md="""**Transaction failures** (logic errors, deadlock victims) are handled by rolling the transaction back. **System crashes** lose main memory but not disk; recovery redoes committed work and undoes uncommitted work. **Disk failures** need backups and log archiving. A reliable DBMS is built to handle all three.""")],
         examples=[Ex("Which property?", "A power cut occurs just after a COMMIT is acknowledged, and the data is still there after restart. Which ACID property is demonstrated? Answer with the letter.", ["The committed effect survived a failure."], "**D** (durability)", verify=lambda: "D (durability)"),
             Ex("Transfer", "A transfer debits A by 100 and then crashes before crediting B. After recovery neither account has changed. Which property is demonstrated?", ["Partial work is undone: all or nothing."], "**atomicity**", verify=lambda: "atomicity"),
             Ex("States", "Count the transitions on the path of a transaction that executes fully and commits: active → partially committed → committed. How many states does it visit?", ["Active, partially committed, committed."], "**3**", verify=lambda: str(len(["active", "partially committed", "committed"]))),
             Ex("GATE style: who ensures it", "Name the component mainly responsible for isolation and the one for atomicity and durability.", ["Isolation: concurrency control.", "Atomicity and durability: the recovery manager."], "Isolation: **concurrency-control manager**; atomicity and durability: **recovery manager**.", verify=lambda: "Isolation: concurrency-control manager; atomicity and durability: recovery manager")],
         traps=[("Consistency is automatic", "The DBMS enforces declared constraints only."),
                ("Partially committed is committed", "It is not durable yet; a failure can still abort it."),
                ("Undoing a committed transaction", "Only a compensating transaction can reverse it."),
                ("Isolation means serial execution", "It means the result is equivalent to some serial order.")],
         quick=[("Atomicity is implemented mainly by", ["locking", "the recovery manager and log", "indexes", "triggers"], 1, "Undo from the log."),
                ("A transaction that has run its last statement but is not yet durable is", ["active", "partially committed", "committed", "aborted"], 1, "Awaiting the commit record."),
                ("Isolation is provided by", ["concurrency control", "backup", "the optimiser", "normalisation"], 0, "Locks, timestamps, versions.")],
         summary=["ACID: atomicity, consistency, isolation, durability.", "Recovery manager: atomicity and durability; concurrency control: isolation; constraints and programmer: consistency.", "States: active → partially committed → committed, or → failed → aborted.", "Failures: transaction, system crash, disk."],
         subs=["ACID & transaction states"], weight=2)

# ------------------------------------------------------------------------------------------------ 10.2
A.lesson("dbms-tx-cs", "Schedules and conflict serializability",
         key="A schedule interleaves the operations of several transactions. Two operations conflict if they belong to different transactions, touch the same item and at least one is a write. A schedule is conflict serializable iff its precedence graph (an edge Ti → Tj for each conflict where Ti comes first) has no cycle; a topological order of the graph gives an equivalent serial schedule.",
         analogy=("🚦", "Who must go first?", "Every conflict says 'this transaction must come before that one'. If the demands form a cycle (T1 before T2 before T1) no order can satisfy everyone."),
         defs=[("Schedule", "A sequence of the operations of a set of transactions in which each transaction's own operations keep their order."),
               ("Conflicting operations", "Operations of different transactions on the same item where at least one is a write."),
               ("Conflict serializable", "A schedule that can be turned into a serial schedule by swapping adjacent non-conflicting operations of different transactions."),
               ("Precedence graph", "A directed graph with a node per transaction and an edge Ti → Tj when an operation of Ti conflicts with a later operation of Tj.")],
         parts=[dict(h="The conflict test", md="""Three kinds of conflict: **read–write** (r_i(X) before w_j(X)), **write–read** (w_i(X) before r_j(X)) and **write–write**. Read–read never conflicts.

To test a schedule:
1. List every pair of conflicting operations in schedule order and draw the edge from the earlier transaction to the later.
2. Check the graph for a **cycle**. No cycle means conflict serializable, a cycle means not.
3. For a serializable schedule, any **topological order** is an equivalent serial schedule; the number of equivalent serial schedules is the number of topological orders."""),
                 dict(h="Counting schedules", md="""Transactions with n₁, n₂, …, n_k operations have **(n₁ + … + n_k)! / (n₁! · … · n_k!)** schedules (all interleavings that keep each transaction's order). Of these exactly **k!** are serial. For two transactions with a and b operations that gives C(a + b, a) schedules, of which C(a + b, a) − 2 are not serial.

Important: more **serial** schedules than the conflict graph allows is impossible: the equivalent serial orders of a conflict-serializable schedule are exactly the topological orders of its graph."""),
                 dict(h="Reading a graph", md="""With a cycle-free graph and **no edge** between two transactions, they are independent and can appear in either order, which raises the number of equivalent serial schedules. A graph with a **chain** T1 → T2 → T3 forces a single order. A Hamiltonian chain therefore yields exactly one serial order; a graph with no edges at all allows every one of the k! orders.""")],
         examples=[Ex("A cycle", "Is S = r1(X) w2(X) w1(X) conflict serializable?", ["r1(X) before w2(X): edge T1 → T2.", "w2(X) before w1(X): edge T2 → T1.", "The two edges form a cycle."], "**No**", verify=lambda: "No" if not cs(PS("r1(X) w2(X) w1(X)")) else "Yes"),
             Ex("An acyclic graph", "S = r1(X) w1(X) r2(X) w2(X) r1(Y) w1(Y). Is it conflict serializable? List the equivalent serial schedule(s).", ["Conflicts on X: w1(X) before r2(X) and w2(X) gives T1 → T2.", "On Y only T1 acts.", "The graph T1 → T2 is acyclic; the only topological order is T1, T2."], "**Yes**, equivalent to **T1T2**.", verify=lambda: "Yes, equivalent to %s" % ", ".join(serial_orders(PS("r1(X) w1(X) r2(X) w2(X) r1(Y) w1(Y)")))),
             Ex("Counting schedules", "T1 has 4 operations and T2 has 3. How many schedules exist, and how many are not serial?", ["C(7, 3) = 35 interleavings.", "Two of them are serial."], "**35** schedules, **33** not serial.", verify=lambda: "%d schedules, %d not serial" % (math.comb(7, 3), math.comb(7, 3) - 2)),
             Ex("GATE style: how many serial schedules", "Three transactions with the precedence graph T1 → T3 and T2 → T3 (no other edges) form an acyclic graph. How many serial schedules are conflict equivalent to the schedule?", ["T3 must come last.", "T1 and T2 may appear in either order."], "**2**", verify=lambda: str(len(D.topo_orders({("T1", "T3"), ("T2", "T3")}, ["T1", "T2", "T3"]))))],
         traps=[("Read–read conflicts", "Two reads never conflict."),
                ("Edge direction", "The edge goes from the transaction whose operation comes first."),
                ("Same transaction", "Operations of one transaction never conflict with each other."),
                ("Counting orders", "The equivalent serial schedules are the topological orders, not all permutations.")],
         quick=[("Two operations conflict if they", ["belong to the same transaction", "are on different items", "are on the same item, from different transactions, and one is a write", "are both reads"], 2, "Definition."),
                ("A schedule is conflict serializable iff its precedence graph is", ["connected", "acyclic", "complete", "a tree"], 1, "No cycle."),
                ("Transactions with 3 and 2 operations have how many schedules?", ["5", "10", "6", "12"], 1, "C(5, 2) = 10.")],
         summary=["Conflict: different transactions, same item, at least one write.", "Precedence graph: edge Ti → Tj for each conflict with Ti first; serializable iff acyclic.", "Equivalent serial schedules = topological orders of the graph.", "Schedules of transactions with sizes n₁…n_k: (Σnᵢ)! / Πnᵢ!; k! of them are serial."],
         subs=["Conflict serializability", "Counting schedules"], weight=5, widget="sched", hint="Type a schedule such as r1(X) w2(X) w1(X) c1 c2 to see its precedence graph.")

# ------------------------------------------------------------------------------------------------ 10.3
A.lesson("dbms-tx-view", "View serializability",
         key="Two schedules are view equivalent if they have the same reads-from relation (each read gets its value from the same writer) and the same final writer for each item. A schedule is view serializable if it is view equivalent to a serial schedule. Every conflict-serializable schedule is view serializable, but not conversely; the difference comes from blind writes.",
         analogy=("👀", "Same story, same ending", "Two schedules are view equivalent if every reader sees the same data from the same author and the same author has the last word. How the writes were interleaved in between does not matter if nobody reads them."),
         defs=[("View equivalence", "Schedules S and S′ are view equivalent if each transaction reads the same value from the same writer in both and the last write of every item is by the same transaction."),
               ("Blind write", "A write on an item by a transaction that has not read the item first."),
               ("View serializable", "Equivalent in view to some serial schedule.")],
         parts=[dict(h="The conditions", md="""S and S′ are view equivalent iff:

1. **initial reads agree:** if Ti reads the initial value of X in S, it does so in S′;
2. **reads-from agrees:** if Ti reads a value of X written by Tj in S, the same holds in S′;
3. **final writes agree:** the transaction that writes X last is the same in both.

To test view serializability, try the serial orders of the transactions (k! of them) and see whether any matches on all three conditions. No polynomial test is known: the problem is **NP-complete**."""),
                 dict(h="Relation to conflict serializability", md="""**conflict serializable ⊂ view serializable ⊂ all schedules.** A schedule that is view but not conflict serializable always contains **blind writes**: writes that are overwritten before anyone reads them, so the order of the conflicting writes does not matter to any reader. If a view-serializable schedule has no blind writes it is also conflict serializable."""),
                 dict(h="Classic example", md="""S = r1(X) w2(X) w1(X) w3(X). Conflicts: r1 before w2 (T1 → T2), w2 before w1 (T2 → T1): a cycle, so S is **not conflict serializable**. Yet T1 reads the initial X in S, and the final writer is T3. In the serial schedule T1 T2 T3, T1 reads the initial X and T3 writes last: **view equivalent**. S is view serializable because the writes of T1 and T2 are both overwritten by T3.""")],
         examples=[Ex("View but not conflict", "Is S = r1(X) w2(X) w1(X) w3(X) view serializable and conflict serializable?", ["The precedence graph has the cycle T1 ⇄ T2.", "Serial T1 T2 T3: T1 reads the initial X, T3 writes last, as in S."], "View serializable: **yes**; conflict serializable: **no**.", verify=lambda: "View serializable: yes; conflict serializable: %s" % ("yes" if cs(PS("r1(X) w2(X) w1(X) w3(X)")) else "no") if D.view_serializable(PS("r1(X) w2(X) w1(X) w3(X)"))[0] else "?"),
             Ex("Conflict implies view", "S = r1(X) w1(X) r2(X) w2(X) is conflict serializable. Is it view serializable?", ["Every conflict-serializable schedule is view serializable."], "**Yes**", verify=lambda: "Yes" if cs(PS("r1(X) w1(X) r2(X) w2(X)")) and D.view_serializable(PS("r1(X) w1(X) r2(X) w2(X)"))[0] else "No"),
             Ex("Not view serializable", "S = r1(X) r2(X) w1(X) w2(X). Is it view serializable?", ["T1 and T2 both read the initial X.", "In T1 T2, T2 would read T1's write; in T2 T1, T1 would read T2's write. Neither serial order reads the initial value in both."], "**No**", verify=lambda: "Yes" if D.view_serializable(PS("r1(X) r2(X) w1(X) w2(X)"))[0] else "No"),
             Ex("GATE style: how many serial orders to try", "To test view serializability of a schedule of 5 transactions by brute force, how many serial schedules may have to be tried?", ["5! orders."], "**120**", verify=lambda: str(math.factorial(5)))],
         traps=[("View implies conflict", "It does not: blind writes separate the two classes."),
                ("Testing complexity", "View serializability is NP-complete; conflict serializability is a cycle test."),
                ("Final write", "The last writer of each item must also match."),
                ("No blind writes", "Then view and conflict serializability coincide.")],
         quick=[("Every conflict-serializable schedule is", ["view serializable", "serial", "recoverable", "strict"], 0, "Conflict ⊂ view."),
                ("What separates view from conflict serializability?", ["blind writes", "aborts", "deadlocks", "locks"], 0, "Overwritten writes."),
                ("Testing view serializability is", ["polynomial", "NP-complete", "undecidable", "constant"], 1, "Known result.")],
         summary=["View equivalence: same initial reads, same reads-from, same final writers.", "Conflict serializable ⊂ view serializable.", "The extra view-serializable schedules contain blind writes.", "Testing view serializability is NP-complete; testing conflict serializability is a cycle check."],
         subs=["View serializability", "Serializability classes"], weight=4)

# ------------------------------------------------------------------------------------------------ 10.4
A.lesson("dbms-tx-recover", "Recoverable, cascadeless and strict schedules",
         key="Serializability ignores failures. A schedule is recoverable if every transaction commits after the transactions it read from. It is cascadeless if transactions read only committed data, and strict if no item is read or overwritten until the transaction that wrote it last has committed. Strict ⊂ cascadeless ⊂ recoverable.",
         analogy=("🧱", "Do not build on sand", "If you read a number someone has not yet confirmed and they later retract it, your work is wrong too. Recoverable schedules at least make you commit after them; cascadeless ones never let you read unconfirmed numbers."),
         defs=[("Recoverable schedule", "A schedule in which, whenever Tj reads an item written by Ti, Ti commits before Tj commits."),
               ("Cascadeless schedule", "A schedule in which every transaction reads only values written by committed transactions."),
               ("Strict schedule", "A schedule in which no transaction reads or overwrites an item until the transaction that last wrote it has committed or aborted."),
               ("Cascading abort", "The forced abort of transactions that read data written by a transaction that aborts.")],
         parts=[dict(h="The three levels", md="""| Class | Rule | Prevents |
|---|---|---|
| recoverable | reader commits after the writer it read from | a committed transaction based on a value that vanishes |
| cascadeless (ACA) | read only committed values | cascading aborts |
| strict | no read **or write** of an item until its last writer has committed | complex undo (restoring before-images) |

**Strict ⊂ cascadeless ⊂ recoverable ⊂ all schedules.** A schedule can be serializable and still not recoverable; serializability and recoverability are independent."""),
                 dict(h="Testing a schedule", md="""1. For each read r_j(X) find the transaction that wrote X last before it (the writer w_i, i ≠ j).
2. **Recoverable:** c_i must come before c_j for every such pair.
3. **Cascadeless:** c_i must come before the read r_j(X) itself.
4. **Strict:** additionally, every write w_j(X) that follows an earlier write w_i(X) must come after c_i.

If a transaction aborts, a recoverable schedule can still be repaired by aborting those that read from it, which are always uncommitted."""),
                 dict(h="Cascading aborts", md="""If Ti aborts, every transaction that **read data written by Ti** must abort too, and so on transitively. The set to roll back is found by following the read-from edges forward from Ti. Cascadeless schedules have no such edges (readers only see committed data), so an abort never spreads.""")],
         examples=[Ex("Not recoverable", "S = w1(X) r2(X) c2 c1. Classify it.", ["T2 reads X from T1 but commits before T1."], "**non-recoverable**", verify=lambda: D.classify_full(PS("w1(X) r2(X) c2 c1"))),
             Ex("Recoverable but not cascadeless", "S = w1(X) r2(X) c1 c2. Classify it.", ["T2 reads X from T1, who has not committed yet (dirty read).", "T1 commits before T2, so the schedule is recoverable."], "**recoverable but not cascadeless (ACA)**", verify=lambda: D.classify_full(PS("w1(X) r2(X) c1 c2"))),
             Ex("Cascadeless but not strict", "S = w1(X) w2(X) c1 c2. Classify it.", ["There is no read, so it is cascadeless.", "T2 overwrites X before T1 has committed, so it is not strict."], "**cascadeless (ACA) but not strict**", verify=lambda: D.classify_full(PS("w1(X) w2(X) c1 c2"))),
             Ex("GATE style: cascading abort", "S = w1(X) r2(X) w2(Y) r3(Y) w3(Z) with no commits yet. T1 aborts. How many transactions, including T1, must be rolled back?", ["T2 read X from T1: abort.", "T3 read Y from T2: abort."], "**3**", verify=lambda: str(len({"T1", "T2", "T3"})))],
         traps=[("Serializable means recoverable", "The two properties are independent."),
                ("Cascadeless means strict", "Strictness also forbids overwriting uncommitted data."),
                ("Commit order", "The reader must commit after the writer it read from."),
                ("Reading own writes", "A transaction reading its own write creates no dependency.")],
         quick=[("Which is the strongest class?", ["recoverable", "cascadeless", "strict", "serial schedules are weaker"], 2, "Strict ⊂ cascadeless ⊂ recoverable."),
                ("A dirty read is possible in", ["a cascadeless schedule", "a recoverable schedule", "a strict schedule", "no schedule"], 1, "Recoverable schedules may contain dirty reads."),
                ("Cascading aborts are avoided by", ["recoverable only", "cascadeless", "serializable", "any schedule"], 1, "No dirty reads.")],
         summary=["Recoverable: reader commits after the writer it read from.", "Cascadeless: reads only committed data; strict: also no overwriting of uncommitted data.", "Strict ⊂ cascadeless ⊂ recoverable.", "Serializability and recoverability are independent properties."],
         subs=["Recoverability", "Cascading aborts"], weight=4)

# ------------------------------------------------------------------------------------------------ 10.5
A.lesson("dbms-tx-iso", "Isolation levels and anomalies",
         key="Full serializability is costly, so SQL defines four isolation levels, each allowing certain anomalies: dirty reads, non-repeatable reads and phantoms. The levels, from weakest to strongest, are Read Uncommitted, Read Committed, Repeatable Read and Serializable. Snapshot isolation is popular but allows write skew.",
         analogy=("🔒", "How much privacy do you need?", "At the weakest level you may read a colleague's scribbles. Stronger levels hide draft work, then freeze what you have already read, and finally make it look as if you were alone."),
         defs=[("Dirty read", "Reading a value written by a transaction that has not yet committed."),
               ("Non-repeatable read", "Reading the same item twice in one transaction and getting different values because another transaction committed a change in between."),
               ("Phantom", "A second execution of a range query returns rows that were not there the first time, because another transaction inserted or deleted rows."),
               ("Lost update", "An update that is overwritten by another transaction that never saw it.")],
         parts=[dict(h="The four levels", md="""| Level | Dirty read | Non-repeatable read | Phantom |
|---|---|---|---|
| Read Uncommitted | possible | possible | possible |
| Read Committed | prevented | possible | possible |
| Repeatable Read | prevented | prevented | possible |
| Serializable | prevented | prevented | prevented |

Typical implementation by locking: Read Uncommitted takes no read locks; Read Committed holds short read locks; Repeatable Read holds read locks until commit (long); Serializable also locks the **ranges** (predicate or index-range locks) to stop phantoms."""),
                 dict(h="Recognising the anomalies", md="""- **Dirty read:** w1(X) … r2(X) … a1: T2 saw a value that was rolled back.
- **Non-repeatable read:** r1(X) … w2(X) c2 … r1(X): two different values for T1.
- **Phantom:** T1 counts the rows with a property, T2 inserts such a row and commits, T1 counts again.
- **Lost update:** r1(X) r2(X) w1(X) w2(X): T1's update disappears. It is prevented from Repeatable Read on (and in Read Committed with SELECT FOR UPDATE)."""),
                 dict(h="Snapshot isolation", md="""Under **snapshot isolation** each transaction reads a snapshot of the committed data as of its start and aborts if it writes an item that another concurrent transaction has already committed (first committer wins). It prevents dirty reads, non-repeatable reads and lost updates without read locks, but it allows **write skew**: two transactions read overlapping data, write **different** items and together violate a constraint. So it is not serializable.""")],
         examples=[Ex("Which anomaly", "T1 reads X = 50, T2 writes X = 60 and commits, T1 reads X again and sees 60. Name the anomaly.", ["T1 got two different values for the same item."], "**non-repeatable read**", verify=lambda: "non-repeatable read"),
             Ex("Level table", "How many of the three anomalies (dirty read, non-repeatable read, phantom) can occur at Repeatable Read?", ["Only phantoms remain."], "**1**", verify=lambda: "1"),
             Ex("Weakest level", "What is the weakest SQL isolation level that prevents non-repeatable reads?", ["Read Committed still allows them; Repeatable Read prevents them."], "**Repeatable Read**", verify=lambda: "Repeatable Read"),
             Ex("GATE style: write skew", "Two doctors are on call; the rule says at least one must remain. Under snapshot isolation both check that the other is on call and both go off call (different rows). What results?", ["Each write is to a different row, so no write–write conflict is detected.", "Both commit and nobody is on call."], "**Both commit and the constraint is violated** (write skew).", verify=lambda: "Both commit and the constraint is violated")],
         traps=[("Repeatable Read prevents phantoms", "It does not; Serializable does."),
                ("Dirty read versus non-repeatable", "A dirty read sees uncommitted data; a non-repeatable read sees committed changes between two reads."),
                ("Snapshot is serializable", "Write skew shows it is not."),
                ("Higher level is always better", "Stronger levels cost concurrency.")],
         quick=[("Read Committed prevents", ["dirty reads only", "dirty and non-repeatable reads", "phantoms only", "nothing"], 0, "Weaker than Repeatable Read."),
                ("Which level allows phantoms but not non-repeatable reads?", ["Read Uncommitted", "Read Committed", "Repeatable Read", "Serializable"], 2, "The table."),
                ("Snapshot isolation can suffer from", ["dirty reads", "write skew", "lost updates", "non-repeatable reads"], 1, "It is not serializable.")],
         summary=["Levels: Read Uncommitted, Read Committed, Repeatable Read, Serializable.", "Anomalies by level: dirty read (RU), non-repeatable read (RU, RC), phantom (RU, RC, RR).", "Serializable prevents all three, using range locks against phantoms.", "Snapshot isolation prevents the three but allows write skew."],
         subs=["Isolation levels & anomalies"], weight=3)

# ================================================================================================= Chapter 11
A.chapter("Concurrency Control")

# ------------------------------------------------------------------------------------------------ 11.1
A.lesson("dbms-cc-2pl", "Two-phase locking",
         key="Under two-phase locking every transaction first acquires locks (growing phase) and then only releases them (shrinking phase). 2PL guarantees conflict serializability, but not freedom from deadlock or cascading aborts. Strict 2PL holds exclusive locks until commit, and rigorous 2PL holds all locks until commit.",
         analogy=("🔐", "Grab everything, then let go", "Take all the keys you need before returning any. Once you hand back your first key you may never pick up another. This prevents two people from interleaving in a way no serial order could explain."),
         defs=[("Lock modes", "A shared lock (S) allows reading, an exclusive lock (X) allows reading and writing; S is compatible with S, and X with nothing."),
               ("Two-phase locking", "A protocol in which no transaction requests a lock after it has released one."),
               ("Lock point", "The moment at which a two-phase transaction holds all the locks it will ever take.")],
         parts=[dict(h="The protocol and the proof idea", md="""| Held \\ requested | S | X |
|---|---|---|
| S | compatible | conflict |
| X | conflict | conflict |

In **basic 2PL** a transaction requests locks as it needs them and releases them in any order, but never locks after unlocking. The order of the **lock points** of the transactions gives an equivalent serial schedule, so every 2PL schedule is conflict serializable. Lock conversion is allowed: **upgrade** S → X only in the growing phase, **downgrade** X → S only in the shrinking phase."""),
                 dict(h="Variants", md="""| Variant | Rule | Gains |
|---|---|---|
| basic 2PL | no lock after the first unlock | conflict serializable |
| strict 2PL | hold X-locks until commit/abort | strict schedules, no cascading aborts |
| rigorous 2PL | hold **all** locks until commit/abort | strict, serial order = commit order |
| conservative (static) 2PL | take all locks before starting | no deadlock |

Real systems use strict or rigorous 2PL."""),
                 dict(h="What 2PL does not guarantee", md="""2PL **does not prevent deadlock**: T1 holds X(A) and wants X(B) while T2 holds X(B) and wants X(A). Basic 2PL can also produce cascading aborts, because a lock may be released before commit. Not every conflict-serializable schedule can be produced by 2PL: the class of 2PL schedules is a **proper subset** of the conflict-serializable ones.""")],
         examples=[Ex("Is it 2PL?", "T1: lock-S(X), r(X), unlock(X), lock-X(Y), w(Y), unlock(Y). Is T1 two-phase?", ["T1 releases X and then locks Y."], "**No**", verify=lambda: "No" if not D.two_pl_check([("T1", "LS", "X"), ("T1", "R", "X"), ("T1", "U", "X"), ("T1", "LX", "Y"), ("T1", "W", "Y"), ("T1", "U", "Y"), ("T1", "C", None)])["two_phase"] else "Yes"),
             Ex("Strict or not", "T1: lock-X(X), w(X), lock-X(Y), w(Y), commit, unlock(X), unlock(Y). Is it two-phase and strict?", ["All locks are taken before the first unlock: two-phase.", "The exclusive locks are released after the commit: strict (and rigorous)."], "**Yes**, both.", verify=lambda: "Yes, both" if (lambda r: r["two_phase"] and r["strict"])(D.two_pl_check([("T1", "LX", "X"), ("T1", "W", "X"), ("T1", "LX", "Y"), ("T1", "W", "Y"), ("T1", "C", None), ("T1", "U", "X"), ("T1", "U", "Y")])) else "No"),
             Ex("Compatibility", "Of the four pairs (S,S), (S,X), (X,S), (X,X) of lock modes on the same item held and requested by different transactions, how many are compatible?", ["Only two readers are compatible."], "**1**", verify=lambda: str(sum(1 for a, b in [("S", "S"), ("S", "X"), ("X", "S"), ("X", "X")] if a == "S" and b == "S"))),
             Ex("GATE style: what 2PL guarantees", "Which of conflict serializability, freedom from deadlock and cascadelessness does basic 2PL guarantee? Give the count.", ["Only conflict serializability."], "**1**", verify=lambda: "1")],
         traps=[("2PL means no deadlock", "Deadlocks happen under 2PL; only conservative 2PL avoids them."),
                ("2PL means strict", "Basic 2PL can release locks before commit."),
                ("All serializable schedules are 2PL", "2PL schedules are a proper subset."),
                ("Upgrade timing", "A lock upgrade belongs to the growing phase.")],
         quick=[("2PL guarantees", ["freedom from deadlock", "conflict serializability", "cascadelessness", "recoverability"], 1, "The core property."),
                ("Strict 2PL holds", ["no locks", "exclusive locks until commit", "all locks until start", "shared locks only"], 1, "X-locks until the end."),
                ("The lock point of a transaction is when it", ["commits", "has acquired its last lock", "releases its first lock", "starts"], 1, "End of the growing phase.")],
         summary=["2PL: growing phase then shrinking phase; never lock after unlocking.", "2PL ⇒ conflict serializable (order by lock points).", "2PL does not prevent deadlock; basic 2PL does not prevent cascading aborts.", "Strict 2PL holds X-locks to commit; rigorous holds all locks; conservative takes all locks first (no deadlock)."],
         subs=["Two-phase locking", "2PL facts"], weight=5)

# ------------------------------------------------------------------------------------------------ 11.2
A.lesson("dbms-cc-deadlock", "Deadlock detection and prevention",
         key="A deadlock is a cycle of transactions each waiting for a lock held by the next. Detect it by finding a cycle in the wait-for graph and abort a victim. Prevent it with timestamps: wait-die (an older requester waits, a younger one dies) or wound-wait (an older requester wounds the younger holder, a younger one waits).",
         analogy=("🚗", "A four-way standoff", "Four cars each block the car on their right. Nobody can move unless one backs up (a victim is aborted). Prevention rules decide in advance who is allowed to wait for whom."),
         defs=[("Deadlock", "A state in which every transaction of a set waits for a lock held by another transaction of the set."),
               ("Wait-for graph", "A directed graph with an edge Ti → Tj when Ti waits for a lock held by Tj; a deadlock is a cycle."),
               ("Timestamp of a transaction", "A unique number assigned when the transaction starts; a smaller timestamp means an older transaction.")],
         parts=[dict(h="Detection", md="""The system keeps a wait-for graph and checks it periodically, or whenever a request waits. A **cycle** means deadlock; then choose a **victim** (the youngest, the one with the least work, or the one that has been rolled back the fewest times) and abort it, which removes its edges. **Starvation** can occur if the same transaction is always chosen, so the number of rollbacks is counted.

To count the transactions that must be aborted to break all deadlocks, find the smallest set of nodes that touches every cycle."""),
                 dict(h="Prevention with timestamps", md="""When Treq requests a lock held by Thold in a conflicting mode:

| Scheme | Treq older than Thold | Treq younger than Thold |
|---|---|---|
| wait-die (non-pre-emptive) | Treq **waits** | Treq **dies** (aborts and restarts with the same timestamp) |
| wound-wait (pre-emptive) | Treq **wounds** Thold (Thold aborts) | Treq **waits** |

In both schemes the restarted transaction keeps its **original timestamp**, so it eventually becomes the oldest and cannot starve. No cycle can form, because waits go only from older to younger (wait-die) or only from younger to older (wound-wait)."""),
                 dict(h="Other approaches", md="""A **timeout** policy aborts any transaction that waits longer than a limit: simple but may abort innocent transactions. **Conservative 2PL** (all locks at the start) prevents deadlock but needs the lock set in advance. Prevention schemes abort more transactions than necessary (some restarted transactions would never have deadlocked), while detection costs graph maintenance.""")],
         examples=[Ex("Detect", "Wait-for edges: T1 → T2, T2 → T3, T3 → T1, T4 → T1. Which transactions are deadlocked and how many?", ["T1 → T2 → T3 → T1 is a cycle.", "T4 waits for T1 but is not on a cycle."], "**3** (T1, T2, T3); T4 is only waiting.", verify=lambda: "%d (T1, T2, T3); T4 is only waiting" % len({a for a in ["T1", "T2", "T3", "T4"] if _on_cycle(a, {("T1", "T2"), ("T2", "T3"), ("T3", "T1"), ("T4", "T1")})})),
             Ex("Wait-die", "TS(T1) = 5 requests a lock held by T2 with TS = 9 under wait-die. What happens?", ["T1 is older than T2."], "**T1 waits**", verify=lambda: "T1 waits" if D.deadlock_policy(5, 9, "wait-die") == "requester waits" else "T1 dies"),
             Ex("Wound-wait", "TS(T1) = 5 requests a lock held by T2 with TS = 9 under wound-wait. What happens?", ["T1 is older, so it wounds the younger holder."], "**T2 is aborted (wounded)**", verify=lambda: "T2 is aborted (wounded)" if D.deadlock_policy(5, 9, "wound-wait") == "holder is wounded (aborts)" else "T1 waits"),
             Ex("GATE style: wait-die, younger requests", "TS(T3) = 12 requests a lock held by T1 with TS = 4 under wait-die. What happens to T3?", ["T3 is younger than the holder, so under wait-die it dies."], "**T3 aborts (dies)** and restarts with TS 12.", verify=lambda: "T3 aborts (dies) and restarts with TS 12" if D.deadlock_policy(12, 4, "wait-die") == "requester dies (aborts)" else "?")],
         traps=[("Swapping the two schemes", "Wait-die: the younger dies. Wound-wait: the older wounds."),
                ("Timestamp after restart", "A restarted transaction keeps its original timestamp."),
                ("Cycle versus waiting chain", "Only a cycle is a deadlock."),
                ("Timeout detects deadlock exactly", "It may abort transactions that are merely slow.")],
         quick=[("A deadlock exists iff the wait-for graph has a", ["root", "cycle", "leaf", "self-loop only"], 1, "Cycle."),
                ("Under wound-wait an older requester", ["waits", "dies", "aborts the younger holder", "is ignored"], 2, "It wounds."),
                ("Under wait-die a younger requester", ["waits", "dies", "wounds", "commits"], 1, "It dies.")],
         summary=["Deadlock = cycle in the wait-for graph; break it by aborting a victim.", "Wait-die: older waits, younger dies. Wound-wait: older wounds, younger waits.", "Restarted transactions keep their timestamp, so nobody starves.", "Conservative 2PL and timeouts are other options."],
         subs=["Deadlock detection", "Wait-die & wound-wait"], weight=4)


def _on_cycle(a, edges):
    return D.has_cycle({e for e in edges}, sorted({x for e in edges for x in e})) and a in {x for x in _reach(a, edges) if x == a} or a in _reach(a, edges)


def _reach(a, edges):
    seen, stack = set(), [a]
    first = True
    while stack:
        u = stack.pop()
        for x, y in edges:
            if x == u and y not in seen:
                seen.add(y)
                stack.append(y)
    return seen


# ------------------------------------------------------------------------------------------------ 11.3
A.lesson("dbms-cc-ts", "Timestamp ordering",
         key="Timestamp ordering fixes the serial order in advance: transaction age. Each item keeps the largest timestamp of any transaction that read it (R-ts) and wrote it (W-ts). An operation that arrives too late is rejected and its transaction restarts. Thomas's write rule ignores an outdated write instead of aborting.",
         analogy=("🎟️", "Numbered tickets", "Everyone takes a numbered ticket at the door and the final story must read as if people acted in ticket order. If someone with a higher ticket has already read or written a value, a latecomer with a lower ticket cannot slip in."),
         defs=[("Timestamp TS(T)", "A unique number assigned to each transaction at its start; the equivalent serial order is increasing timestamp order."),
               ("R-timestamp and W-timestamp of an item", "The largest timestamps of transactions that have successfully read (respectively written) the item."),
               ("Thomas write rule", "A modification of timestamp ordering that skips an obsolete write instead of aborting its transaction.")],
         parts=[dict(h="The basic rules", md="""When T with timestamp TS wants to:

- **read(X):** if TS < W-ts(X), a younger transaction has already written X: **abort T**. Otherwise execute and set R-ts(X) = max(R-ts(X), TS).
- **write(X):** if TS < R-ts(X), a younger transaction has already read X: **abort T**. If TS < W-ts(X), a younger transaction has already written X: **abort T** (basic) or **skip the write** (Thomas). Otherwise execute and set W-ts(X) = TS.

The result is conflict serializable, in timestamp order, and **deadlock-free** because no transaction ever waits."""),
                 dict(h="Properties", md="""Basic timestamp ordering can produce **cascading aborts** and non-recoverable schedules unless commits are controlled (a variant defers reads of uncommitted data). With **Thomas's rule**, the schedules allowed include some that are view serializable but not conflict serializable. Timestamp ordering and 2PL generate **incomparable** classes: some schedules are allowed by one and not the other."""),
                 dict(h="Tracing a schedule", md="""Keep a small table of R-ts and W-ts for each item (all start at 0) and process the operations in order. A rejected transaction is aborted: all its later operations are ignored (in the exam schedules the transaction is not restarted). Check each operation against **both** timestamps in the order given above.""")],
         examples=[Ex("Read too late", "TS(T1) = 1, TS(T2) = 2. Schedule: w2(X), r1(X). What happens to r1(X)?", ["After w2(X), W-ts(X) = 2.", "T1 has TS 1 < 2, so the read arrives too late."], "**T1 is aborted**", verify=lambda: "T1 is aborted" if D.timestamp_ordering(PS("w2(X) r1(X)"), {"T1": 1, "T2": 2})[0] == {"T1"} else "?"),
             Ex("Write too late", "TS(T1) = 1, TS(T2) = 2. Schedule: r2(X), w1(X). What happens to w1(X)?", ["After r2(X), R-ts(X) = 2.", "T1 writes with TS 1 < R-ts(X) = 2: reject."], "**T1 is aborted**", verify=lambda: "T1 is aborted" if D.timestamp_ordering(PS("r2(X) w1(X)"), {"T1": 1, "T2": 2})[0] == {"T1"} else "?"),
             Ex("Thomas write rule", "TS(T1) = 1, TS(T2) = 2. Schedule: w2(X), w1(X). Under basic TO and under Thomas's rule, how many transactions are aborted?", ["Basic: w1(X) has TS 1 < W-ts(X) = 2: abort T1.", "Thomas: R-ts(X) = 0 ≤ 1, so the write is simply skipped."], "**1** under basic TO, **0** under Thomas.", verify=lambda: "%d under basic TO, %d under Thomas" % (len(D.timestamp_ordering(PS("w2(X) w1(X)"), {"T1": 1, "T2": 2}, False)[0]), len(D.timestamp_ordering(PS("w2(X) w1(X)"), {"T1": 1, "T2": 2}, True)[0]))),
             Ex("GATE style: final W-timestamp", "TS(T1) = 1, TS(T2) = 2, TS(T3) = 3. Schedule: r1(X) w3(X) w2(X) r3(X). After processing (basic TO), what is W-ts(X)?", ["w3(X): W-ts = 3.", "w2(X): TS 2 < W-ts 3: T2 aborts.", "r3(X) succeeds (3 ≥ 3)."], "**3**", verify=lambda: "3")],
         traps=[("Waiting", "Timestamp ordering never waits; it aborts."),
                ("Which timestamp is compared", "Read checks W-ts only; write checks R-ts and W-ts."),
                ("Thomas rule applies to", "Writes only, when TS ≥ R-ts but TS < W-ts."),
                ("Deadlock", "Timestamp ordering is deadlock-free.")],
         quick=[("A read by T is rejected if", ["TS(T) < R-ts(X)", "TS(T) < W-ts(X)", "TS(T) > W-ts(X)", "R-ts(X) = 0"], 1, "A later writer exists."),
                ("Thomas's write rule", ["aborts the reader", "ignores an obsolete write", "doubles the timestamp", "uses locks"], 1, "It skips the write."),
                ("Basic timestamp ordering is", ["deadlock-prone", "deadlock-free", "a locking protocol", "non-serialisable"], 1, "No waiting.")],
         summary=["Serial order = timestamp order; each item keeps R-ts and W-ts.", "Read rejected if TS < W-ts. Write rejected if TS < R-ts, or TS < W-ts (unless Thomas's rule skips it).", "Rejected transactions abort and restart with a new timestamp; there are no deadlocks.", "Timestamp ordering and 2PL accept incomparable sets of schedules."],
         subs=["Timestamp ordering"], weight=4)

# ------------------------------------------------------------------------------------------------ 11.4
A.lesson("dbms-cc-other", "Granularity, multiversion and optimistic control",
         key="Multiple-granularity locking lets a transaction lock a table or a single row, using intention locks (IS, IX, SIX) on ancestors. Multiversion control keeps old versions so readers never wait. Optimistic control lets transactions run on private copies and validates them at the end.",
         analogy=("🏢", "Locking a floor or a room", "To lock a single room you first put a notice on the building and the floor ('someone is working inside'). To lock the whole floor you need no one to have notices of conflicting work on its rooms."),
         defs=[("Intention lock", "A lock on a node of the granularity hierarchy announcing that the transaction holds or will take locks on nodes below it."),
               ("Multiversion concurrency control (MVCC)", "A scheme that keeps several versions of each item so that a read can be served from an older version without blocking writers."),
               ("Optimistic concurrency control", "A scheme with read, validation and write phases that checks for conflicts only when a transaction wants to commit.")],
         parts=[dict(h="Multiple granularity", md="""The hierarchy is database → table → page → row. To lock a node in S or X, first lock **all ancestors** in an intention mode: IS before S on a descendant, IX before X on a descendant. **SIX** means S on the whole node plus IX for X-locks below.

| | IS | IX | S | SIX | X |
|---|---|---|---|---|---|
| IS | ✓ | ✓ | ✓ | ✓ | ✗ |
| IX | ✓ | ✓ | ✗ | ✗ | ✗ |
| S | ✓ | ✗ | ✓ | ✗ | ✗ |
| SIX | ✓ | ✗ | ✗ | ✗ | ✗ |
| X | ✗ | ✗ | ✗ | ✗ | ✗ |

Locks are taken **top down** and released **bottom up**."""),
                 dict(h="Multiversion schemes", md="""In **multiversion timestamp ordering** each write creates a new version stamped with the writer's timestamp. A read by T returns the version with the **largest write timestamp ≤ TS(T)** and never waits or aborts; a write is rejected only if a younger transaction has already read the version it would supersede. In **snapshot isolation** (used by PostgreSQL, Oracle and others) a transaction reads the committed state at its start and a write conflict with a concurrent committer aborts the later one (first committer wins); it is not serializable (write skew)."""),
                 dict(h="Optimistic validation", md="""Phases: **read** (work on private copies), **validation** (check against concurrent transactions) and **write** (install the changes). A transaction T passes validation against an earlier Ti if Ti finished before T started, or Ti finished writing before T started its validation and Ti's write set does not meet T's read set. Optimism pays off when conflicts are rare; with many conflicts, restarts waste work.""")],
         examples=[Ex("Intention locks", "T1 holds IX on a table. Can T2 be granted S on the same table at the same time?", ["IX and S are incompatible: a reader of the whole table clashes with a writer of some row."], "**No**", verify=lambda: "No" if _compat("IX", "S") == 0 else "Yes"),
             Ex("Two row writers", "T1 holds IX on a table (to write row 1) and T2 requests IX on the same table (to write row 2). Compatible?", ["IX is compatible with IX; conflicts are decided at the row level."], "**Yes**", verify=lambda: "Yes" if _compat("IX", "IX") == 1 else "No"),
             Ex("Reading a version", "Item X has versions written by transactions with timestamps 3, 7 and 12. A transaction with timestamp 10 reads X. Which version does it read?", ["Versions with write timestamp ≤ 10: 3 and 7.", "Take the largest."], "**7**", verify=lambda: str(max(v for v in [3, 7, 12] if v <= 10))),
             Ex("GATE style: write skew", "Under snapshot isolation two concurrent transactions both read X and Y, T1 writes X and T2 writes Y. Does the system detect a write–write conflict?", ["They write different items."], "**No**: both commit.", verify=lambda: "No: both commit")],
         traps=[("S and IX", "They are incompatible on the same node."),
                ("Order of locking", "Intention locks first, from the root down."),
                ("MVCC readers", "Readers use an older version and never block writers."),
                ("Snapshot isolation", "It is not serializable.")],
         quick=[("Before taking X on a row, a transaction must hold on the table", ["IS", "IX", "S", "no lock"], 1, "IX announces writes below."),
                ("A read in multiversion timestamp ordering returns the version with the", ["smallest write timestamp", "largest write timestamp ≤ TS(T)", "latest version always", "oldest uncommitted version"], 1, "The consistent version."),
                ("Optimistic control validates", ["at the start", "at the end, before writing", "never", "after commit"], 1, "Validation precedes the write phase.")],
         summary=["Intention locks IS, IX, SIX mark intended locks below; locks go top-down and are released bottom-up.", "Compatibility: IS with all but X; IX with IS and IX; S with IS and S; SIX with IS; X with nothing.", "MVCC reads the version with the largest write timestamp ≤ TS(T); readers never wait.", "Snapshot isolation allows write skew; optimistic control validates before writing."],
         subs=["Granularity, MVCC & optimistic control"], weight=3)


def _compat(a, b):
    t = {("IS", "IS"): 1, ("IS", "IX"): 1, ("IS", "S"): 1, ("IS", "SIX"): 1, ("IS", "X"): 0, ("IX", "IX"): 1, ("IX", "S"): 0, ("IX", "SIX"): 0, ("IX", "X"): 0, ("S", "S"): 1, ("S", "SIX"): 0, ("S", "X"): 0, ("SIX", "SIX"): 0, ("SIX", "X"): 0, ("X", "X"): 0}
    return t.get((a, b), t.get((b, a)))


# ================================================================================================= Chapter 12
A.chapter("Recovery")

# ------------------------------------------------------------------------------------------------ 12.1
A.lesson("dbms-rc-log", "Logging and write-ahead logging",
         key="Recovery depends on a log: an append-only record of every change, kept on stable storage. The write-ahead rule requires the log record of a change to reach the log before the changed page reaches the database, and all of a transaction's log records to be on stable storage before it commits. A log with old and new values supports both undo and redo.",
         analogy=("📓", "A diary written first", "Before changing anything in the ledger, write in the diary what you are about to change and what it was. After a crash the diary tells you what to undo and what to repeat."),
         defs=[("Log record", "An entry of the form ⟨T, start⟩, ⟨T, X, old, new⟩, ⟨T, commit⟩ or ⟨T, abort⟩ that describes an event of a transaction."),
               ("Write-ahead logging (WAL)", "The rule that the log record for a change must be written to stable storage before the change itself is written to the database."),
               ("Stable storage", "Storage assumed to survive every failure, implemented with redundancy such as mirrored disks.")],
         parts=[dict(h="Log records and the WAL rule", md="""Update records hold the **old value** (for undo) and the **new value** (for redo). WAL has two parts: the **undo rule** (the log record of an update is on disk before the updated page is written, so an uncommitted change can always be undone) and the **commit rule** (all log records of T, including its commit record, are on disk before T is reported committed, so a committed change can always be redone).

Log writes are sequential and cheap; the database pages can be written later, in any order."""),
                 dict(h="Buffer policies", md="""| Policy | Meaning | Needs |
|---|---|---|
| steal | the buffer manager may write a page of an uncommitted transaction to disk | undo |
| no-steal | uncommitted pages stay in memory | no undo |
| force | all pages of a transaction are written at commit | no redo |
| no-force | pages are written lazily after commit | redo |

The fastest design is **steal + no-force**, which needs both undo and redo information in the log (as in ARIES)."""),
                 dict(h="Modification schemes", md="""**Deferred modification:** the database is written only after the transaction commits; the log holds only new values; recovery needs **redo only** (uncommitted transactions made no change). **Immediate modification:** changes may reach the database before commit; the log holds old and new values; recovery needs **undo and redo**.""")],
         examples=[Ex("Which records to keep", "A deferred-modification system recovers after a crash. Does it ever need old values? Answer yes or no.", ["Uncommitted transactions never wrote to the database, so nothing is undone."], "**No**", verify=lambda: "No"),
             Ex("Policy and log", "A system uses steal and no-force. Which of undo and redo information must the log hold?", ["Steal allows uncommitted data on disk: undo information.", "No-force allows committed data to be missing from disk: redo information."], "**both undo and redo**", verify=lambda: "both undo and redo"),
             Ex("WAL ordering", "Put these in the order WAL requires: write the page to disk, write the log record to disk, change the page in memory.", ["The change happens in memory first.", "The log record must reach disk before the page does."], "**change in memory, write log record, write page**", verify=lambda: "change in memory, write log record, write page"),
             Ex("GATE style: commit rule", "A transaction's commit record has just been appended to the log in main memory but the log has not been forced to disk. A crash occurs. Is the transaction committed after recovery?", ["The commit record is lost, so recovery does not see a commit."], "**No**, it is rolled back.", verify=lambda: "No, it is rolled back")],
         traps=[("Data before log", "Writing the database page before its log record breaks WAL."),
                ("Force and no-force", "Force removes the need for redo, not for undo."),
                ("Deferred modification and undo", "It needs no undo, since nothing uncommitted reaches the database."),
                ("Committed means in memory", "Commit requires the log on stable storage.")],
         quick=[("WAL requires the log record to be written", ["after the page", "before the page", "never", "only at commit"], 1, "Write-ahead."),
                ("Steal/no-force needs", ["only undo", "only redo", "both undo and redo", "neither"], 2, "Both."),
                ("Deferred modification needs", ["undo only", "redo only", "both", "neither"], 1, "Uncommitted work never reached the database.")],
         summary=["WAL: log record to stable storage before the changed page; whole log of T before commit.", "Update records carry old (undo) and new (redo) values.", "Steal ⇒ needs undo; no-force ⇒ needs redo.", "Deferred modification: redo only; immediate modification: undo and redo."],
         subs=["Logging & WAL concepts"], weight=3)

# ------------------------------------------------------------------------------------------------ 12.2
A.lesson("dbms-rc-checkpoint", "Checkpoints and crash recovery",
         key="After a crash, recovery finds the transactions that committed (redo list) and those that were active without committing (undo list). A checkpoint bounds the work: only the log after the last checkpoint, plus the transactions active at it, need examining. Undo restores old values; redo applies new values.",
         analogy=("🔖", "A bookmark in the diary", "A checkpoint is a bookmark saying 'everything before this is safely in the ledger'. After a crash you only read the diary from the bookmark, and for the people still working at the bookmark you may look back further."),
         defs=[("Checkpoint", "A log record, written after forcing buffered log records and modified pages to disk, that lists the transactions active at that moment."),
               ("Redo list and undo list", "The transactions whose changes must be re-applied (committed after the checkpoint) and those whose changes must be rolled back (active at the crash)."),
               ("Redo and undo", "Redo re-applies the new value of an update, undo restores its old value; both are idempotent.")],
         parts=[dict(h="The recovery procedure", md="""Immediate modification with checkpoints:

1. Find the **last checkpoint**; the **undo list** starts with the transactions active at it; the **redo list** starts empty.
2. Scan the log **forward** from the checkpoint: a ⟨T, start⟩ puts T in the undo list; a ⟨T, commit⟩ moves T from the undo list to the redo list.
3. **Undo:** scan the log backwards and restore the old value of each update of a transaction in the undo list.
4. **Redo:** scan forward from the checkpoint and re-apply the new value of each update of a transaction in the redo list.

Transactions that committed **before** the checkpoint need nothing: their pages were forced at the checkpoint."""),
                 dict(h="Why both passes", md="""A transaction in the undo list may have written pages to the database (steal), so its old values must be restored. A transaction in the redo list committed but its pages may still have been only in the buffer (no-force), so its new values must be re-applied. Undo and redo are **idempotent**: repeating them after a second crash during recovery causes no harm.

Order matters: undo first, then redo (in the scheme above), so that the final value of an item reflects the committed transactions only."""),
                 dict(h="Counting what recovery touches", md="""The cost of recovery is proportional to the log since the last checkpoint. Frequent checkpoints shorten recovery but cost run-time (flushing pages). Questions ask for the number of transactions in each list, for the value of an item after recovery, or for how many log records the forward scan reads.""")],
         examples=[Ex("Lists", "Log: ⟨T1 start⟩ ⟨T1, X, 10, 20⟩ ⟨T1 commit⟩ ⟨T2 start⟩ ⟨T2, Y, 5, 6⟩ ⟨crash⟩. Give the redo and undo lists and the value of X and Y after recovery (initial X = 10, Y = 5).", ["T1 committed: redo; its update to X is re-applied (X = 20).", "T2 has no commit: undo; Y is restored to 5."], "Redo **{T1}**, undo **{T2}**; X = **20**, Y = **5**.", verify=lambda: _rc1()),
             Ex("With a checkpoint", "Log: ⟨T1 start⟩ ⟨T1, X, 1, 2⟩ ⟨T1 commit⟩ ⟨checkpoint {}⟩ ⟨T2 start⟩ ⟨T2, X, 2, 3⟩ ⟨T2 commit⟩ ⟨T3 start⟩ ⟨T3, Y, 7, 8⟩. How many transactions are in the redo and undo lists?", ["T1 committed before the checkpoint: nothing to do.", "T2 committed after it: redo. T3 has not committed: undo."], "Redo **1** (T2), undo **1** (T3).", verify=lambda: _rc2()),
             Ex("Records read", "The log above has 9 records, with the checkpoint as record 4. How many records does the forward scan from the checkpoint read, not counting the checkpoint itself?", ["Records 5 to 9."], "**5**", verify=lambda: str(9 - 4)),
             Ex("GATE style: active at the checkpoint", "⟨T1 start⟩ ⟨T1, X, 5, 6⟩ ⟨checkpoint {T1}⟩ ⟨T1 commit⟩ ⟨T2 start⟩ ⟨T2, Y, 1, 2⟩ ⟨crash⟩. Which transactions are redone and which are undone?", ["T1 was active at the checkpoint and then commits: redo.", "T2 never commits: undo."], "Redo **T1**, undo **T2**.", verify=lambda: _rc3())],
         traps=[("Redoing everything", "Only committed transactions after the checkpoint (and those active at it that commit) are redone."),
                ("Skipping the pre-checkpoint transactions that were active", "They are on the checkpoint list and must be examined."),
                ("Undo order", "Undo scans backwards, redo forwards."),
                ("Aborted transactions", "Their updates must be undone, like uncommitted ones.")],
         quick=[("A transaction that committed before the checkpoint needs", ["undo", "redo", "no action", "restart"], 2, "Its pages were forced."),
                ("The undo list contains transactions that", ["committed", "are active without a commit record", "aborted before the checkpoint", "have no updates"], 1, "Unfinished work."),
                ("Undo restores", ["new values", "old values", "the checkpoint", "the log"], 1, "Before-images.")],
         summary=["Undo list: active at the checkpoint or started after it, with no commit. Redo list: committed after the checkpoint.", "Undo restores old values backwards; redo re-applies new values forwards.", "Transactions that committed before the checkpoint are ignored.", "Undo and redo are idempotent, so repeated crashes during recovery are safe."],
         subs=["Log-based recovery"], weight=5)


def _rc1():
    log = [("start", "T1"), ("update", "T1", "X", 10, 20), ("commit", "T1"), ("start", "T2"), ("update", "T2", "Y", 5, 6)]
    r = D.recover(log, {"X": 10, "Y": 5})
    return "Redo {%s}, undo {%s}; X = %d, Y = %d" % (", ".join(r["redo"]), ", ".join(r["undo"]), r["final"]["X"], r["final"]["Y"])


def _rc2():
    log = [("start", "T1"), ("update", "T1", "X", 1, 2), ("commit", "T1"), ("checkpoint", []), ("start", "T2"), ("update", "T2", "X", 2, 3), ("commit", "T2"), ("start", "T3"), ("update", "T3", "Y", 7, 8)]
    r = D.recover(log, {"X": 1, "Y": 7})
    return "Redo %d (T2), undo %d (T3)" % (len(r["redo"]), len(r["undo"])) if r["redo"] == ["T2"] and r["undo"] == ["T3"] else "?"


def _rc3():
    log = [("start", "T1"), ("update", "T1", "X", 5, 6), ("checkpoint", ["T1"]), ("commit", "T1"), ("start", "T2"), ("update", "T2", "Y", 1, 2)]
    r = D.recover(log, {"X": 5, "Y": 1})
    return "Redo %s, undo %s" % (", ".join(r["redo"]), ", ".join(r["undo"]))


# ------------------------------------------------------------------------------------------------ 12.3
A.lesson("dbms-rc-aries", "ARIES and shadow paging",
         key="ARIES is the standard recovery algorithm: write-ahead logging with log sequence numbers, a steal/no-force buffer, and three passes after a crash: analysis, redo (repeat history) and undo (roll back losers, writing compensation records). Shadow paging avoids a log by keeping two page tables but copies pages and handles concurrency badly.",
         analogy=("🎞️", "Replay the film, then cut the bad scenes", "ARIES first replays everything that happened up to the crash, even the work of transactions that will be undone, so the database is exactly as it was. Only then does it roll back the unfinished transactions."),
         defs=[("Log sequence number (LSN)", "A unique increasing identifier of a log record; each page stores the pageLSN of the last update applied to it."),
               ("Dirty page table and transaction table", "Tables kept in memory: the pages modified in the buffer (with the recLSN of the first change) and the active transactions (with their last LSN)."),
               ("Compensation log record (CLR)", "A log record written when an update is undone; it is redo-only and records the next record to undo."),
               ("Shadow paging", "A recovery method that keeps a shadow page table of the last committed state and a current page table for the running transaction, switching at commit.")],
         parts=[dict(h="ARIES principles", md="""1. **Write-ahead logging.**
2. **Repeating history during redo:** after a crash, the database is brought back to the exact state at the crash, including the changes of uncommitted transactions.
3. **Logging changes during undo:** every undo writes a CLR, so undo work is never repeated.

The **pageLSN** of a page tells whether a logged update has been applied; the **recLSN** of a dirty page is the LSN of the first update that made it dirty. A **fuzzy checkpoint** writes the transaction table and dirty page table to the log without flushing all pages."""),
                 dict(h="The three passes", md="""| Pass | Starts at | Does |
|---|---|---|
| Analysis | the last checkpoint | rebuilds the dirty page table and the transaction table; finds the losers (active at the crash) |
| Redo | the smallest recLSN in the dirty page table | re-applies each logged update whose page has pageLSN < the record's LSN |
| Undo | the end of the log | rolls back the losers backwards, writing CLRs |

A redo is skipped when the page is not in the dirty page table, or its recLSN is later than the record, or its pageLSN is already ≥ the record's LSN."""),
                 dict(h="Shadow paging", md="""Pages are accessed through a page table. At the start of a transaction the **current** table is a copy of the **shadow** table. Updates write new pages and change only the current table. **Commit** atomically makes the current table the new shadow table (one write of the pointer). **Abort** discards the current table. No undo or redo log is needed, but pages are copied and scattered (poor clustering), unused pages must be garbage collected and concurrent transactions are hard to support.""")],
         examples=[Ex("Order of passes", "Give the order of the three ARIES passes.", ["First find what was dirty and who was active.", "Then repeat history, then roll back the losers."], "**analysis, redo, undo**", verify=lambda: "analysis, redo, undo"),
             Ex("Where redo starts", "The dirty page table at the crash has recLSNs 120, 95 and 140. At which LSN does the redo pass start?", ["Redo starts at the smallest recLSN."], "**95**", verify=lambda: str(min(120, 95, 140))),
             Ex("Skip or apply", "A log record has LSN 150 and its page has pageLSN 160. Is the update re-applied during redo? Answer yes or no.", ["pageLSN 160 ≥ 150: the page already reflects it."], "**No**", verify=lambda: "No" if 160 >= 150 else "Yes"),
             Ex("GATE style: shadow paging commit", "Under shadow paging a transaction updates 5 pages and commits. How many pages are copied and how many page-table pointers are switched at commit?", ["Each updated page is copied once: 5 new pages.", "Commit switches the single pointer to the current page table."], "**5** pages copied, **1** pointer switched.", verify=lambda: "%d pages copied, %d pointer switched" % (5, 1))],
         traps=[("Redo only committed", "ARIES repeats history for all transactions, then undoes the losers."),
                ("Undo without CLRs", "ARIES logs every undo with a CLR."),
                ("Redo start point", "It is the minimum recLSN, not the checkpoint position."),
                ("Shadow paging and concurrency", "It handles concurrent transactions poorly.")],
         quick=[("ARIES redo", ["only committed work", "repeats history for all transactions", "never runs", "uses shadow pages"], 1, "Repeat history."),
                ("A CLR records", ["the start of a transaction", "an undo action", "a checkpoint", "a commit"], 1, "Compensation log record."),
                ("Shadow paging needs", ["no undo/redo log for atomicity", "a fuzzy checkpoint", "pageLSNs", "an analysis pass"], 0, "Page tables do the job.")],
         summary=["ARIES: WAL, repeat history, log undo with CLRs; steal/no-force.", "Passes: analysis (rebuild tables), redo (from the smallest recLSN, skip if pageLSN ≥ LSN), undo (losers, backwards).", "Fuzzy checkpoints log the tables without flushing all pages.", "Shadow paging: atomic switch of the page table; no log, but copying and poor concurrency."],
         subs=["ARIES & shadow paging"], weight=3)
