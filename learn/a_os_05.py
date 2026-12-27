"""Operating Systems · Module 5: Deadlocks (chapters 21-25)."""
from content import oslib as O
from learn import Ex
from learn.author import Author

A = Author("OS")
A.section("Module 5 · Deadlocks")


def mat(rows):
    return "\n".join("| P%d | %s |" % (i, " | ".join(str(x) for x in r)) for i, r in enumerate(rows))


def need_of(mx, al):
    return [[mx[i][j] - al[i][j] for j in range(len(mx[i]))] for i in range(len(mx))]


BANK_AL = [[0, 1, 0], [2, 0, 0], [3, 0, 2], [2, 1, 1], [0, 0, 2]]
BANK_MX = [[7, 5, 3], [3, 2, 2], [9, 0, 2], [2, 2, 2], [4, 3, 3]]
BANK_NEED = need_of(BANK_MX, BANK_AL)
BANK_AV = [3, 3, 2]
ORDER = lambda o: " → ".join("P%d" % i for i in o)

# =============================================================================================== Chapter 21
A.chapter("Deadlock Conditions & RAG")

A.lesson("os-dl-cond", "What a deadlock is: the four necessary conditions",
         key="A deadlock is a set of processes each holding a resource and waiting for one held by another in the set. It can occur only if all four Coffman conditions hold together: mutual exclusion, hold and wait, no preemption and circular wait. Breaking any one of them prevents deadlock.",
         analogy=("🚧", "Gridlocked crossroads", "Four cars each block the one in front. Each holds its own patch of road (hold), needs another that is occupied (wait), nobody can be lifted away (no preemption) and the chain forms a circle."),
         defs=[("Deadlock", "A situation in which every process in a set is waiting for a resource held by another process in the set, so none can proceed."),
               ("Hold and wait", "A process holds at least one resource while waiting to acquire additional resources held by others."),
               ("Circular wait", "A set of processes P0 … Pn exists where each Pi waits for a resource held by P(i+1) and Pn waits for one held by P0.")],
         parts=[dict(h="The four conditions", md="""| Condition | Meaning |
|---|---|
| **Mutual exclusion** | at least one resource is non-shareable: only one process may use it at a time |
| **Hold and wait** | a process holds some resources while waiting for others |
| **No preemption** | a resource can be released only voluntarily by its holder |
| **Circular wait** | a closed chain of processes, each waiting for a resource of the next |

All four are **necessary**. They are also sufficient when every resource type has **one instance** (a cycle in the graph then means deadlock). With multiple instances a cycle is necessary but not sufficient."""),
                 dict(h="Handling deadlocks", md="""Operating systems take one of four approaches:
1. **Prevention:** make at least one condition impossible by design.
2. **Avoidance:** use advance knowledge of maximum needs and grant requests only if the system stays in a safe state (Banker's algorithm).
3. **Detection and recovery:** allow deadlock, find it periodically, then recover.
4. **Ignore it** (the *ostrich algorithm*): used by most general-purpose systems such as UNIX and Windows, because deadlocks are rare and the other methods are costly. The application programmer must avoid them."""),
                 dict(h="Deadlock versus other conditions", md="""Deadlock is a **permanent** state: without outside intervention no process in the set can ever proceed. It is not the same as a long wait, or as starvation (where only one process is postponed). The resources may be **physical** (printers, tape drives) or **logical** (locks, semaphores, database records, messages). Deadlock can occur with consumable resources (a message that has not yet been sent) as well as reusable ones. In system-call terms, a process requests a resource, uses it and releases it; the first step may block.""")],
         examples=[Ex("Which condition is missing?", "Processes can take resources only all at once (no process holds a resource while waiting for another). Which condition is broken?", ["A process never holds one resource while requesting more.", "That removes hold and wait."], "**Hold and wait**", verify=lambda: "Hold and wait"),
             Ex("Single-instance cycle", "Resources R1 and R2 have one instance each. P1 holds R1 and requests R2; P2 holds R2 and requests R1. Is there a deadlock?", ["The graph P1 → R2 → P2 → R1 → P1 is a cycle.", "With single instances a cycle means deadlock."], "**Yes**", verify=lambda: "Yes"),
             Ex("How many conditions", "How many of the four Coffman conditions must hold simultaneously for a deadlock to be possible?", ["All of mutual exclusion, hold and wait, no preemption and circular wait are needed."], "**4**", verify=lambda: "%d" % 4)],
         traps=[("Any three conditions can cause deadlock", "All four conditions must hold together."),
                ("A cycle in the graph always means deadlock", "It does only when every resource type has a single instance."),
                ("Deadlock and starvation are the same", "Starvation postpones one process; deadlock blocks a whole set permanently.")],
         quick=[("Which is NOT a Coffman condition?", ["Preemption", "Mutual exclusion", "Hold and wait", "Circular wait"], 0, "No preemption is the condition."),
                ("The ostrich algorithm means", ["ignoring deadlocks", "preventing deadlocks", "detecting deadlocks", "avoiding deadlocks"], 0, "Used by most general-purpose systems."),
                ("Sufficient for deadlock when each resource has one instance", ["a cycle in the resource allocation graph", "mutual exclusion alone", "hold and wait alone", "a safe state"], 0, "Cycle ⇒ deadlock."),
                ("Deadlock avoidance needs", ["advance information about maximum needs", "no information", "a larger memory", "faster CPU"], 0, "To keep the system in a safe state.")],
         summary=["Deadlock: a set of processes each waiting for a resource held by another in the set.", "Four necessary conditions: mutual exclusion, hold and wait, no preemption, circular wait.", "Single-instance resources: cycle ⇔ deadlock; multiple instances: cycle is only necessary.", "Strategies: prevention, avoidance, detection and recovery, ignore.", "Most general-purpose operating systems ignore deadlock."],
         subs=["Deadlock conditions"], weight=5)

A.lesson("os-rag", "Resource allocation graphs",
         key="A resource allocation graph shows processes as circles and resource types as rectangles with dots for instances. A request edge goes from process to resource; an assignment edge goes from an instance to the process holding it. No cycle means no deadlock. A cycle means deadlock for single-instance resources, and only possible deadlock for multiple instances.",
         analogy=("🗺️", "A who-waits-for-whom map", "Draw an arrow from each person to what they need and from each thing to its owner. Following arrows round in a circle shows who is stuck."),
         defs=[("Resource allocation graph (RAG)", "A directed graph with process and resource-type vertices, request edges Pi → Rj and assignment edges Rj → Pi."),
               ("Wait-for graph", "A graph with only process vertices where an edge Pi → Pj means Pi waits for a resource held by Pj; used for single-instance resources.")],
         parts=[dict(h="Reading a RAG", md="""- **Request edge** P → R: P is waiting for an instance of R.
- **Assignment edge** R → P: an instance of R is allocated to P.
- **Claim edge** P ⇢ R (dashed): P may request R in the future (used for avoidance); it becomes a request edge when P asks and an assignment edge when granted.

Rules: **no cycle ⇒ no deadlock.** **Cycle:** if every resource in the cycle has one instance ⇒ **deadlock**. If some resource has several instances ⇒ **possible** deadlock; check whether a process outside the cycle can release an instance and break it. Example: P1 and P3 in a cycle through R2 with two instances, where P4 holds the other instance and can finish, releasing it: no deadlock."""),
                 dict(h="Wait-for graph", md="""For single-instance resources, collapse the RAG by removing the resource vertices: an edge Pi → Pj if Pi requests a resource held by Pj. **A deadlock exists iff the wait-for graph has a cycle.** The system maintains this graph and runs a cycle-detection algorithm periodically; the cost of finding a cycle in a graph with *n* vertices is **O(n²)**."""),
                 dict(h="Procedure for multi-instance graphs", md="""1. List, for each resource type, the instances allocated and available.
2. Find a process whose outstanding requests can all be satisfied by currently available instances (it is not blocked). Pretend it finishes and releases its resources.
3. Repeat. If every process can finish, there is **no deadlock**; otherwise the processes that can never finish are deadlocked.
This is exactly the **detection algorithm** and works for any number of instances.""")],
         examples=[Ex("Single instances", "RAG: P1 → R1, R1 → P2, P2 → R2, R2 → P1 (single instances). Is there a deadlock?", ["Cycle P1 → R1 → P2 → R2 → P1.", "All resources have one instance."], "**Yes**", verify=lambda: "Yes"),
             Ex("Cycle but no deadlock", "R has 2 instances: one held by P1, one by P4. P1 requests S (held by P2). P2 requests R. P4 requests nothing. Cycle P1 → S → P2 → R → P1 exists. Is it a deadlock?", ["P4 is not waiting and will release its instance of R.", "P2 then gets R, finishes, and releases S for P1."], "**No**", verify=lambda: "No"),
             Ex("Wait-for graph", "P1 requests a resource held by P2, P2 requests one held by P3 and P3 requests one held by P1. All single-instance. Is the system deadlocked?", ["Wait-for edges: P1 → P2 → P3 → P1.", "A cycle in the wait-for graph means deadlock."], "**Yes**", verify=lambda: "Yes")],
         traps=[("A cycle always means deadlock", "With multiple instances a cycle may be harmless."),
                ("Request and assignment edges have the same direction", "Request: process → resource; assignment: resource → process."),
                ("Wait-for graphs work for any instance count", "They apply to single-instance resources only.")],
         quick=[("A request edge is drawn from", ["process to resource", "resource to process", "resource to resource", "process to process"], 0, "P → R."),
                ("No cycle in a RAG means", ["no deadlock", "deadlock", "safe state unknown", "starvation"], 0, "A necessary condition fails."),
                ("A wait-for graph is derived for", ["single-instance resources", "any resources", "memory pages", "files only"], 0, "Resource nodes are removed."),
                ("A claim edge represents", ["a possible future request", "a granted resource", "a waiting process", "a released resource"], 0, "Used in avoidance.")],
         summary=["Request edge P → R; assignment edge R → P.", "No cycle ⇒ no deadlock.", "Cycle with single instances ⇒ deadlock; with multiple instances, only possible.", "Wait-for graph: single instances; cycle ⇔ deadlock; detection O(n²).", "Multi-instance graphs: test with the detection algorithm."],
         subs=["Resource allocation graph"], weight=4)

# =============================================================================================== Chapter 22
A.chapter("Deadlock Prevention")

A.lesson("os-prevent", "Preventing deadlock by breaking a condition",
         key="Prevention designs the system so that at least one Coffman condition can never hold. Mutual exclusion usually cannot be removed. Hold and wait is broken by requesting everything at once or only when holding nothing. No preemption is broken by taking resources away. Circular wait is broken by numbering resources and requesting them in increasing order.",
         analogy=("📋", "Rules at a workshop", "Take all tools in one go or none (no hold-and-wait); give back what you hold if you must wait (preemption); always pick up tools in the numbered order on the wall (no circle)."),
         defs=[("Deadlock prevention", "A set of methods that ensure at least one of the four necessary conditions for deadlock cannot hold."),
               ("Resource ordering", "A scheme in which every resource type has a unique number and processes may request resources only in increasing order of number.")],
         parts=[dict(h="Breaking each condition", md="""| Condition | Method | Drawback |
|---|---|---|
| Mutual exclusion | share what can be shared (read-only files) | printers, tape drives are inherently exclusive |
| **Hold and wait** | (a) request all resources before starting; or (b) request only when holding none | low utilisation; starvation (a process needing popular resources may wait forever) |
| **No preemption** | if a request cannot be granted, the process releases everything it holds and restarts later; or a waiting process's resources can be taken by a requester | works only for state that can be saved and restored (CPU registers, memory), not printers |
| **Circular wait** | impose a total order on resource types; request in increasing order | the order may not match natural use; programmers must obey it |"""),
                 dict(h="Why resource ordering works", md="""Number the resources, e.g. F(tape) = 1, F(disk) = 5, F(printer) = 12. A process holding resource *Ri* may request only *Rj* with F(*Rj*) > F(*Ri*). Suppose a cycle existed: P0 holds R0 and waits for R1, P1 holds R1 and waits for R2, … Pn holds Rn and waits for R0. Then F(R0) < F(R1) < … < F(Rn) < F(R0), a contradiction. So **circular wait is impossible**. Lock hierarchies in kernels (Linux's lock ordering) and the dining philosophers' 'lower chopstick first' rule are the same idea."""),
                 dict(h="Which method is used where", md="""Circular-wait prevention by ordering is the **most practical** prevention technique. Hold-and-wait removal wastes resources; preemption works for CPU and memory; mutual exclusion cannot usually be given up. A common examination format lists several policies and asks which condition each removes. Remember: **prevention is conservative** — it restricts requests even when no deadlock would happen — whereas avoidance allows more concurrency by checking each request against the current state.""")],
         examples=[Ex("Identify the condition", "A process must release all its resources and re-request them if a request would make it wait. Which condition is broken?", ["Resources are taken away from a process that has to wait.", "That is the no-preemption condition."], "**No preemption**", verify=lambda: "No preemption"),
             Ex("Ordering rule", "Resources are numbered Tape = 1, Disk = 5, Printer = 12. A process holds the Disk. Which of Tape, Printer may it request?", ["Requests must be to higher numbers only.", "Printer 12 > 5 allowed; Tape 1 < 5 not allowed."], "**Printer** only", verify=lambda: "Printer only"),
             Ex("Why no cycle", "Under ordering F(R) with processes waiting as P0 holds R3 → wants R5, P1 holds R5 → wants R3. Is this possible?", ["P1 holds R5 and may only request a number greater than 5.", "Requesting R3 violates the rule, so this state cannot arise."], "**No**", verify=lambda: "No")],
         traps=[("Prevention removes mutual exclusion in general", "Many resources are inherently non-shareable, so mutual exclusion is rarely removed."),
                ("Requesting all resources at the start has no drawback", "It lowers utilisation and may starve processes that need popular resources."),
                ("Ordering lets a process request any lower-numbered resource later", "Only higher-numbered requests are allowed (release first to go lower).")],
         quick=[("Resource ordering prevents", ["circular wait", "mutual exclusion", "hold and wait", "no preemption"], 0, "No cycle can form."),
                ("Requesting all resources at the start removes", ["hold and wait", "circular wait", "mutual exclusion", "preemption"], 0, "A process never holds while waiting."),
                ("Which condition is hardest to break in practice?", ["Mutual exclusion", "Circular wait", "Hold and wait", "No preemption"], 0, "Some resources are non-shareable."),
                ("A drawback of prevention is", ["low resource utilisation", "high memory use", "needs more CPUs", "needs a bigger disk"], 0, "It is conservative.")],
         summary=["Prevention breaks one of the four conditions by design.", "Mutual exclusion cannot usually be removed.", "Hold and wait: allocate all at once (low utilisation, starvation).", "No preemption: take resources away; only for savable state.", "Circular wait: global ordering of resource types; the practical choice."],
         subs=["Prevention"], weight=4)

# =============================================================================================== Chapter 23
A.chapter("Deadlock Avoidance & Safe States")

A.lesson("os-safe", "Safe states, unsafe states and avoidance",
         key="A state is safe if there is an order in which every process can obtain its maximum remaining demand and finish, using the available resources plus those released by earlier finishers. An unsafe state is not yet a deadlock, but it may lead to one. Avoidance grants a request only if the resulting state is safe.",
         analogy=("🏦", "A banker with limited cash", "The banker lends only if, afterwards, some customer can still be fully funded, repay, and so fund the next. A state where nobody can complete is unsafe."),
         defs=[("Safe state", "A state in which there exists a sequence of all processes such that each can complete using the resources available plus those released by the earlier processes in the sequence."),
               ("Unsafe state", "A state that is not safe; it may lead to deadlock, but does not necessarily do so."),
               ("Maximum claim", "The most of each resource type that a process declares it may ever need.")],
         parts=[dict(h="The relationships", md="""$$\\text{Deadlock} \\subset \\text{Unsafe} \\qquad \\text{Safe} \\cap \\text{Deadlock} = \\varnothing.$$

- **Safe ⇒ no deadlock** (and the system can always finish).
- **Deadlock ⇒ unsafe.**
- **Unsafe ⇒ deadlock possible** (depends on whether processes actually request their maximum).
The avoidance algorithm keeps the system in safe states: when a process requests, grant it only if the new state is safe, otherwise make the process wait. A **safe sequence** ⟨P1, …, Pn⟩ requires for each Pi: its remaining need ≤ available + resources held by all earlier Pj."""),
                 dict(h="Single-resource intuition", md="""A single resource type with 12 units. Allocation/maximum: P0 5/10, P1 2/4, P2 2/9. Available = 12 − 9 = 3. Needs: P0 5, P1 2, P2 7. P1 can finish (needs 2 ≤ 3), releases 4 → available 5; then P0 (needs 5 ≤ 5) finishes → available 10; then P2 (7 ≤ 10). Safe sequence ⟨P1, P0, P2⟩. If P2 had been given one more unit (allocation 3), available would be 2; P1 (needs 2) still fits, then P0 (needs 5, available 4) fails and P2 (needs 6) fails: **unsafe**. Granting that request turned a safe state into an unsafe one."""),
                 dict(h="Avoidance in practice", md="""Avoidance requires **a priori knowledge** of each process's maximum claim, a fixed number of resources and processes, and that processes release resources. For **single-instance** resources use the RAG with **claim edges**: a request is granted only if converting the request edge into an assignment edge creates **no cycle** (cycle detection cost O(n²)). For **multiple instances** use the **Banker's algorithm** (next lessons). Avoidance allows more concurrency than prevention but costs computation on every request.""")],
         examples=[Ex("Safe or unsafe", "12 units of one resource. Allocated/maximum: P0 5/10, P1 2/4, P2 2/9. Is the state safe?", ["Available = 12 − (5 + 2 + 2) = 3; needs are 5, 2, 7.", "P1 (2 ≤ 3) → available 5; P0 (5 ≤ 5) → available 10; P2 (7 ≤ 10)."], "**Safe**: ⟨P1, P0, P2⟩", verify=lambda: "Safe: ⟨P1, P0, P2⟩" if O.safe_seq([3], [[5], [2], [2]], [[5], [2], [7]]) == (True, [1, 0, 2]) else "?"),
             Ex("One unit later", "Same system; P2 is granted one more unit (3/9). Is the new state safe?", ["Available = 12 − (5 + 2 + 3) = 2; needs: P0 5, P1 2, P2 6.", "P1 (2 ≤ 2) finishes and releases its 2 units, so available becomes 4. Then P0 needs 5 > 4 and P2 needs 6 > 4: nobody else can finish."], "**Unsafe**", verify=lambda: "Unsafe" if not O.safe_seq([2], [[5], [2], [3]], [[5], [2], [6]])[0] else "Safe"),
             Ex("Deadlock versus unsafe", "A system is in an unsafe state. Is it necessarily deadlocked?", ["Unsafe means no guaranteed order exists.", "Processes may release resources before asking for their maximum, so deadlock may never occur."], "**No**", verify=lambda: "No")],
         traps=[("Unsafe means deadlock", "Unsafe means deadlock is possible, not certain."),
                ("A safe sequence is unique", "Several safe sequences may exist; one is enough."),
                ("Avoidance needs no advance information", "It needs each process's maximum claim in advance.")],
         quick=[("Which is true?", ["Every deadlocked state is unsafe", "Every unsafe state is deadlocked", "Safe states may deadlock", "Deadlock implies safe"], 0, "Deadlock ⊂ unsafe."),
                ("A safe state guarantees", ["that all processes can complete", "no resource requests", "unlimited resources", "a deadlock"], 0, "A safe sequence exists."),
                ("In avoidance, a request that leads to an unsafe state is", ["delayed (the process waits)", "granted", "ignored", "terminated"], 0, "It is not granted yet."),
                ("Avoidance for single-instance resources can use", ["the RAG with claim edges", "a bitmap", "paging", "FIFO"], 0, "Grant only if no cycle forms.")],
         summary=["Safe: some order lets every process finish using available plus released resources.", "Safe ⇒ no deadlock; deadlock ⇒ unsafe; unsafe ⇒ deadlock possible.", "Avoidance grants a request only if the new state is safe.", "It requires each process's maximum claim in advance.", "Single instances: RAG with claim edges; multiple instances: Banker's algorithm."],
         subs=["Safe state"], weight=5)

A.lesson("os-bank-safe", "Banker's algorithm: the safety algorithm",
         key="The Banker's algorithm keeps matrices Available, Max, Allocation and Need = Max − Allocation. To test safety, start with Work = Available and repeatedly pick any unfinished process whose Need is at most Work, add its Allocation to Work and mark it finished. If all processes finish, the state is safe and the order found is a safe sequence.",
         analogy=("🧮", "A ledger of loans", "For each customer: what they hold (Allocation), what they may ever need (Max), and the remainder (Need). The banker tries to fund the customers one at a time and recover their loans."),
         defs=[("Available", "A vector with the number of free instances of each resource type."),
               ("Need", "For each process, the remaining resources it may still request: Need = Max − Allocation."),
               ("Safe sequence", "An ordering of the processes in which each can finish with the resources available at its turn.")],
         parts=[dict(h="Data structures and procedure", md="""With *n* processes and *m* resource types:

- **Available[m]**, **Max[n][m]**, **Allocation[n][m]**, **Need[n][m] = Max − Allocation**.

**Safety algorithm:**
1. Work = Available; Finish[i] = false for all i.
2. Find *i* with Finish[i] = false and Need[i] ≤ Work (element by element). If none, go to 4.
3. Work = Work + Allocation[i]; Finish[i] = true; go to 2.
4. If Finish[i] is true for all i the state is **safe**.

Complexity is **O(m·n²)**. Several safe sequences may exist; choosing the lowest index each time gives a canonical one."""),
                 dict(h="Worked example", md="""Five processes, three resource types (A, B, C), Available = (3, 3, 2):

| Process | Allocation | Max | Need |
|---|---|---|---|
| P0 | 0 1 0 | 7 5 3 | 7 4 3 |
| P1 | 2 0 0 | 3 2 2 | 1 2 2 |
| P2 | 3 0 2 | 9 0 2 | 6 0 0 |
| P3 | 2 1 1 | 2 2 2 | 0 1 1 |
| P4 | 0 0 2 | 4 3 3 | 4 3 1 |

Work = (3,3,2). P0 (7,4,3) no; **P1** (1,2,2) yes → Work (5,3,2). P2 (6,0,0) no; **P3** (0,1,1) yes → (7,4,3). **P4** (4,3,1) yes → (7,4,5). **P0** (7,4,3) yes → (7,5,5). **P2** yes → (10,5,7). Safe sequence ⟨P1, P3, P4, P0, P2⟩."""),
                 dict(h="Exam shortcuts", md="""For counting questions, compute Need first, then **write Work after each step** so errors are visible. Total of a resource = Available + column sum of Allocation. If the question asks *how many safe sequences exist*, branch: at each step list every eligible process and count the orderings (their number depends on which processes become eligible). The test for the **minimum** extra available units that makes a state safe is found by trying values of Work upward.""")],
         examples=[Ex("Safety check", "Available = (3,3,2); the five-process table above. Is the state safe? Give a safe sequence (lowest index first).", ["Need = (7,4,3), (1,2,2), (6,0,0), (0,1,1), (4,3,1).", "Iterating gives P1, P3, P4, P0, P2."], "**Safe**: " + ORDER([1, 3, 4, 0, 2]), verify=lambda: "Safe: " + ORDER(O.safe_seq(BANK_AV, BANK_AL, BANK_NEED)[1])),
             Ex("Total resources", "From the table, what are the totals of A, B and C in the system?", ["Column sums of Allocation: A = 7, B = 2, C = 5.", "Add Available (3, 3, 2)."], "**(10, 5, 7)**", verify=lambda: str(tuple(sum(r[j] for r in BANK_AL) + BANK_AV[j] for j in range(3)))),
             Ex("An unsafe case", "Same table but Available = (0, 0, 0). Can any process be chosen at the start?", ["Every process has a non-zero Need (for example P3 needs (0,1,1)), so none is ≤ (0,0,0).", "No process can ever be chosen."], "**Unsafe**", verify=lambda: "Unsafe" if not O.safe_seq([0, 0, 0], BANK_AL, BANK_NEED)[0] else "Safe")],
         traps=[("Need = Allocation − Max", "Need is Max minus Allocation."),
                ("Compare Need with the total resources", "Compare Need with the current Work (available) vector."),
                ("Only one safe sequence exists", "There may be several; finding one proves safety.")],
         quick=[("Need[i][j] equals", ["Max[i][j] − Allocation[i][j]", "Allocation − Max", "Available − Max", "Max + Allocation"], 0, "Remaining demand."),
                ("In the safety algorithm Work is initially", ["Available", "Max", "Allocation", "0"], 0, "Start from the free pool."),
                ("A process can be chosen if its Need is", ["≤ Work in every column", "≥ Work", "= Allocation", "= 0 only"], 0, "Element-wise comparison."),
                ("The safety algorithm runs in", ["O(m·n²)", "O(n)", "O(m)", "O(2ⁿ)"], 0, "n passes over n processes with m comparisons.")],
         summary=["Matrices: Available, Max, Allocation, Need = Max − Allocation.", "Safety algorithm: Work = Available; repeatedly finish any process with Need ≤ Work and add its Allocation.", "All finish ⇒ safe; the order is a safe sequence.", "Cost O(m·n²); several safe sequences may exist.", "Write Work after every step to avoid arithmetic slips."],
         subs=["Safety algorithm"], weight=5)

# =============================================================================================== Chapter 24
A.chapter("Banker's Algorithm Problems")

A.lesson("os-bank-req", "Banker's algorithm: resource-request algorithm",
         key="When process Pi requests a vector Request, the system checks three things in order: the request does not exceed Pi's Need, it does not exceed Available, and pretending to grant it leaves the system in a safe state. Only if all three hold is the request granted; otherwise Pi waits and the state is restored.",
         analogy=("✅", "Three checks before lending", "Is the borrower asking for more than they said they would ever need? Does the bank have the cash today? And after lending, can someone still be fully paid and repay?"),
         defs=[("Resource-request algorithm", "The part of the Banker's algorithm that decides whether a specific request can be granted safely."),
               ("Pretend allocation", "Tentatively applying a request to Available, Allocation and Need, running the safety algorithm, and rolling back if the result is unsafe.")],
         parts=[dict(h="The algorithm", md="""For a request vector **R** by process *Pi*:

1. If R > Need[i], **error**: the process has exceeded its declared maximum.
2. If R > Available, Pi **must wait** (resources not free).
3. Otherwise pretend to allocate:
   - Available = Available − R
   - Allocation[i] = Allocation[i] + R
   - Need[i] = Need[i] − R

   Run the **safety algorithm**. If safe, the request is **granted**. If unsafe, Pi waits and the old state is restored."""),
                 dict(h="Worked example", md="""Using the table of the previous lesson (Available = (3,3,2)), **P1 requests (1,0,2)**.
1. (1,0,2) ≤ Need[1] = (1,2,2): yes.
2. (1,0,2) ≤ Available (3,3,2): yes.
3. New state: Available (2,3,0); Allocation[1] = (3,0,2); Need[1] = (0,2,0). The safety algorithm finds ⟨P1, P3, P4, P0, P2⟩: safe, so **granted**.

Next, **P4 requests (3,3,0)**: within Need (4,3,1)? yes. ≤ Available (2,3,0)? No: **wait**. **P0 requests (0,2,0)**: ≤ Need, ≤ Available (2,3,0); new Available (2,1,0); no process can run (all Needs exceed it): **unsafe, denied**."""),
                 dict(h="Common traps", md="""The three tests have a fixed order and different outcomes: step 1 failing is an **error** (not a wait), step 2 failing is a **wait**, step 3 failing is a **wait with rollback**. A state can be safe before the request and unsafe after; the algorithm exists to stop that. Always **recompute Need** after the pretend allocation. If a request is granted, the new state becomes the current one and later requests build on it.""")],
         examples=[Ex("Grant or not?", "In the example (Available (3,3,2)), P1 requests (1,0,2). Is it granted?", ["Request ≤ Need (1,2,2) and ≤ Available.", "After allocation the state is safe (sequence P1, P3, P4, P0, P2)."], "**Granted**", verify=lambda: O.bank_request(BANK_AV, BANK_AL, BANK_NEED, 1, [1, 0, 2]).capitalize()),
             Ex("Not available", "P4 requests (3,3,0) at Available (2,3,0) after the previous grant. Result?", ["Request is within Need.", "(3,3,0) is more than Available (2,3,0) in the first column, so P4 waits."], "**Must wait** (not available)", verify=lambda: "Must wait (not available)" if O.bank_request([2, 3, 0], [[0, 1, 0], [3, 0, 2], [3, 0, 2], [2, 1, 1], [0, 0, 2]], need_of(BANK_MX, [[0, 1, 0], [3, 0, 2], [3, 0, 2], [2, 1, 1], [0, 0, 2]]), 4, [3, 3, 0]) == "not available" else "?"),
             Ex("Another request", "Available = (3,3,2) at the original state. P0 requests (0,2,0). Result?", ["Within Need (7,4,3) and Available.", "After the pretend allocation Available = (3,1,2); P1 and P3 can still run in turn, so the state remains safe."], "**Granted**", verify=lambda: O.bank_request(BANK_AV, BANK_AL, BANK_NEED, 0, [0, 2, 0]).capitalize())],
         traps=[("A request above Need just waits", "A request beyond the declared maximum is an error."),
                ("Skipping the safety check when resources are available", "Availability is only the second check; safety must still be verified."),
                ("Forgetting to roll back an unsafe pretend allocation", "If the new state is unsafe the old state is restored and the process waits.")],
         quick=[("A request exceeding Need[i] is", ["an error", "made to wait", "granted", "ignored silently"], 0, "Exceeds the declared maximum."),
                ("A request not exceeding Need but exceeding Available makes the process", ["wait", "terminate", "be granted", "be preempted"], 0, "Resources are not free."),
                ("A request is finally granted only if the resulting state is", ["safe", "unsafe", "deadlocked", "empty"], 0, "Avoidance keeps safety."),
                ("After a pretend allocation, Need[i]", ["decreases by the request", "increases", "is unchanged", "becomes Max"], 0, "Allocation grows, Need shrinks.")],
         summary=["Checks in order: R ≤ Need, R ≤ Available, resulting state safe.", "Pretend allocation: Available −= R; Allocation += R; Need −= R.", "Failure of check 1: error; check 2 or 3: process waits (state restored).", "A safe state can become unsafe after granting; that is what the algorithm prevents.", "Granted requests update the real state."],
         subs=["Resource request"], weight=5)

A.lesson("os-dl-count", "Counting problems: how many resources prevent deadlock",
         key="A common question asks for the minimum number of resource units that guarantees no deadlock for n processes each needing up to k units: n(k − 1) + 1. Equivalently, for R units and processes needing k each, deadlock is impossible when n(k − 1) < R. The worst case gives every process k − 1 units while all wait for one more.",
         analogy=("🍽️", "Seating with one spare", "Give every diner one fewer fork than needed; if even one extra fork exists, someone can complete and free theirs, and the chain unwinds."),
         defs=[("Worst-case allocation", "The distribution of resources in which every process holds as many units as it can without being able to finish."),
               ("Deadlock-free condition", "The inequality on the number of units that makes it impossible for all processes to be stuck simultaneously.")],
         parts=[dict(h="The pigeonhole argument", md="""*n* processes, each needing at most *k* units of **one** resource type, *R* identical units in total. The worst case: every process holds *k* − 1 units and needs one more, so *n*(*k* − 1) units are used and all wait. This state is a deadlock if **R = n(k − 1)**. With one more unit, **R = n(k − 1) + 1**, some process can always get its last unit, finish and release at least *k* units, so deadlock is impossible.

$$R_{\\min} = n(k-1) + 1 \\quad\\Longleftrightarrow\\quad n(k-1) < R.$$

Also: the largest *n* for given *R*, *k* is ⌊(R − 1)/(k − 1)⌋."""),
                 dict(h="Variants", md="""**Different needs:** if process *i* needs at most *kᵢ*, then R_min = Σ(kᵢ − 1) + 1. **Several resource types:** apply the argument to each type; deadlock-free if for every type the sum of (need − 1) is less than the number of units, and the processes request one resource at a time. **Each needs exactly one more:** if every process has requested its maximum except holding fewer, check with the safety algorithm when allocations are given. These formulas assume processes request units one by one and hold them until finished."""),
                 dict(h="Using the safety algorithm for counting", md="""For a *given* allocation, a one-resource system is safe if sorting the needs in increasing order allows each in turn to be met with available plus the allocations already released. The **minimum available** units needed to make a state safe equals the smallest *x* for which the safety algorithm succeeds. Equivalent form: for each *k*, available + (sum of allocations of the *k−1* cheapest finishers) ≥ the *k*-th smallest need.""")],
         examples=[Ex("Minimum units", "4 processes each need at most 3 units of a resource. What is the minimum number of units that guarantees freedom from deadlock?", ["Worst case: each holds 2 units, 4 × 2 = 8 used and all wait.", "One more unit: 8 + 1."], "**9**", verify=lambda: "%d" % O.min_for_deadlock_free(4, 3)),
             Ex("Maximum processes", "There are 11 units of a resource; each process needs at most 3. What is the largest number of processes for which deadlock is impossible?", ["Need n(3 − 1) < 11, i.e. 2n < 11.", "n ≤ 5."], "**5**", verify=lambda: "%d" % O.max_procs_deadlock_free(11, 3)),
             Ex("Unequal needs", "Three processes need at most 2, 3 and 4 units. Minimum units for deadlock freedom?", ["Σ(kᵢ − 1) = 1 + 2 + 3 = 6.", "Add 1."], "**7**", verify=lambda: "%d" % (sum(k - 1 for k in (2, 3, 4)) + 1))],
         traps=[("R = n·k is required", "The condition is n(k − 1) + 1, much smaller than n·k."),
                ("The formula works when processes can request several resource types in any order", "It assumes each process only waits for units of the same single resource type."),
                ("R = n(k − 1) is enough", "That exact number can deadlock; one extra unit is needed.")],
         quick=[("n processes each need at most k units; minimum for no deadlock", ["n(k − 1) + 1", "n·k", "n(k − 1)", "k(n − 1) + 1"], 0, "Pigeonhole."),
                ("3 processes each need 4 units. The minimum number of units that guarantees no deadlock", ["10", "12", "9", "11"], 0, "3 × 3 + 1."),
                ("With R = 10 and k = 3, the largest n guaranteeing no deadlock", ["4", "5", "3", "9"], 0, "2n < 10 gives 4."),
                ("The extra unit works because", ["some process can then finish and release all its units", "all processes finish together", "it prevents requests", "it makes resources shareable"], 0, "It unwinds the chain.")],
         summary=["Worst case: every process holds k − 1 units and waits for one more.", "Minimum units for no deadlock: n(k − 1) + 1.", "Largest n: ⌊(R − 1)/(k − 1)⌋.", "Unequal needs: Σ(kᵢ − 1) + 1.", "Assumes one resource type and incremental requests."],
         subs=["Resource counting"], weight=4)

# =============================================================================================== Chapter 25
A.chapter("Deadlock Detection & Recovery")

A.lesson("os-detect", "Deadlock detection algorithms",
         key="If prevention and avoidance are not used, the system lets deadlocks happen and detects them. For single-instance resources a cycle in the wait-for graph shows deadlock. For several instances a variant of the Banker's algorithm uses Allocation and the current Request matrix instead of Need: processes that cannot finish are deadlocked.",
         analogy=("🔍", "Periodic roll call", "Every so often the banker checks who could still be paid given the cash and what is outstanding. Those who can never be satisfied are the stuck group."),
         defs=[("Deadlock detection", "Periodically examining the system state to determine whether a deadlock exists and which processes are involved."),
               ("Request matrix", "A matrix in which Request[i][j] is the number of instances of resource j currently requested by process i.")],
         parts=[dict(h="Multi-instance detection", md="""Data: **Available**, **Allocation**, **Request** (current outstanding requests).
1. Work = Available. Finish[i] = false if Allocation[i] ≠ 0, else true (a process holding nothing cannot be in deadlock).
2. Find *i* with Finish[i] = false and **Request[i] ≤ Work**. If none, go to 4.
3. Work += Allocation[i]; Finish[i] = true; go to 2.
4. Any process with Finish[i] = false is **deadlocked**.

Unlike the safety algorithm it uses the **current request**, not the maximum possible need: optimistic, because a process not currently requesting is assumed to finish. Cost: **O(m·n²)**."""),
                 dict(h="Worked example", md="""Available = (0,0,0). P0 holds (0,1,0), P1 (2,0,0), P2 (3,0,3), P3 (2,1,1), P4 (0,0,2). Requests: P0 (0,0,0), P1 (2,0,2), P2 (0,0,0), P3 (1,0,0), P4 (0,0,2). **P0** requests nothing → finishes, Work (0,1,0). **P2** → Work (3,1,3). **P3** (1,0,0) ≤ Work → (5,2,4). **P1** (2,0,2) → (7,2,4). **P4** (0,0,2) → (7,2,6). All finish: **no deadlock**. If P2 had requested (0,0,1) instead, nobody could ever proceed except P0: **P1, P2, P3, P4 are deadlocked**."""),
                 dict(h="When to run it", md="""Run detection whenever a **request cannot be granted immediately** (finds the deadlock early and identifies the culprit), or **periodically** (say once an hour) or when **CPU utilisation drops** below a threshold. Running too often costs time; running rarely means many processes may be deadlocked and the deadlock cycle cannot be traced to the process that caused it. For single instances maintain the wait-for graph and search for a cycle in O(n²).""")],
         examples=[Ex("Detect", "Available (0,0,0); Allocation P0 (0,1,0), P1 (2,0,0), P2 (3,0,3), P3 (2,1,1), P4 (0,0,2); Requests P0 (0,0,0), P1 (2,0,2), P2 (0,0,0), P3 (1,0,0), P4 (0,0,2). Is the system deadlocked?", ["P0 and P2 request nothing and finish, releasing (3,1,3).", "Then P3, P1 and P4 all fit in turn."], "**No deadlock**", verify=lambda: "No deadlock" if not O.deadlocked([0, 0, 0], [[0, 1, 0], [2, 0, 0], [3, 0, 3], [2, 1, 1], [0, 0, 2]], [[0, 0, 0], [2, 0, 2], [0, 0, 0], [1, 0, 0], [0, 0, 2]]) else "Deadlock"),
             Ex("Make it deadlock", "Change P2's request to (0,0,1). Which processes are deadlocked?", ["Only P0 can finish (it holds nothing outstanding); Work becomes (0,1,0).", "No other request fits (0,1,0)."], "**P1, P2, P3, P4**", verify=lambda: ", ".join("P%d" % i for i in O.deadlocked([0, 0, 0], [[0, 1, 0], [2, 0, 0], [3, 0, 3], [2, 1, 1], [0, 0, 2]], [[0, 0, 0], [2, 0, 2], [0, 0, 1], [1, 0, 0], [0, 0, 2]]))),
             Ex("Cost", "How does the cost of the multi-instance detection algorithm depend on n processes and m resource types?", ["Each pass scans n processes comparing m values; up to n passes."], "**O(m·n²)**", verify=lambda: "O(m·n²)")],
         traps=[("Detection uses Need = Max − Allocation", "Detection uses the current Request matrix, not Max."),
                ("A process holding nothing can be deadlocked", "A process with no allocation can never be part of a deadlock cycle."),
                ("Running detection rarely is free", "Rare detection lets many processes get stuck and loses the identity of the cause.")],
         quick=[("Detection for several instances uses", ["Available, Allocation and Request", "Max only", "Need only", "Page tables"], 0, "Current requests."),
                ("A process that holds no resources", ["cannot be in a deadlock", "is always deadlocked", "is safe only", "is starved"], 0, "It can be marked finished at the start."),
                ("Single-instance detection searches", ["the wait-for graph for a cycle", "the page table", "the file table", "the ready queue"], 0, "Cycle ⇔ deadlock."),
                ("Complexity of the detection algorithm", ["O(m·n²)", "O(n)", "O(m)", "O(n³ m²)"], 0, "Like the safety algorithm.")],
         summary=["Detection for multiple instances: Work = Available; finish any process with Request ≤ Work and release its Allocation.", "Unfinished processes at the end are deadlocked.", "Uses current requests, not maximum needs.", "Single instances: cycle in the wait-for graph, O(n²).", "Run on failed requests or periodically; cost versus delay trade-off."],
         subs=["Deadlock detection"], weight=4)

A.lesson("os-recover", "Recovering from deadlock",
         key="After a deadlock is detected, the system recovers either by terminating processes (all of them, or one at a time until the cycle breaks) or by preempting resources from some processes and rolling them back. Victims are chosen by priority, work done, resources held and number of rollbacks, and starvation is avoided by counting rollbacks in the cost.",
         analogy=("🚑", "Clearing a gridlock", "Either tow some cars away (terminate) or back some cars up and let others through (preempt and roll back). Choose the cheapest cars to move, and don't always pick the same driver."),
         defs=[("Process termination", "Recovering from deadlock by aborting processes and reclaiming their resources."),
               ("Rollback", "Returning a process to a safe state (a checkpoint or its start) after resources have been taken from it."),
               ("Victim selection", "Choosing which process to terminate or preempt so that the total cost of recovery is minimal.")],
         parts=[dict(h="Process termination", md="""- **Abort all deadlocked processes:** certain to break the deadlock, but expensive: the work done is lost.
- **Abort one process at a time** until the cycle is gone: less loss but each abort is followed by a **re-run of the detection algorithm** (overhead).

Which to abort (cost factors): priority; computing done so far and remaining; resources held (and their type); resources still needed; number of processes that must be terminated; interactive or batch. Aborting a process in the middle of an update (file write) can leave data inconsistent."""),
                 dict(h="Resource preemption", md="""Three issues arise.
1. **Selecting a victim:** minimise cost (number of resources held, time consumed).
2. **Rollback:** the victim cannot continue normally; return it to a safe state and restart it from there. Simplest: **total rollback** (abort and restart); better: roll back only as far as necessary, which needs checkpoints.
3. **Starvation:** the same process may be picked repeatedly; include the **number of rollbacks** in the cost factor so that a process is picked only a limited number of times."""),
                 dict(h="Choosing a recovery approach", md="""Termination is simple and dominant in practice (a 'kill' of one process breaks the cycle); preemption is used for resources whose state can be saved (memory, CPU). Database systems use **transaction abort and rollback** with a victim chosen by the cost of the undo log, and avoid starvation by age. Combined approaches (prevention for some resources, avoidance for others, detection for the rest) are used in large systems: classify resources into ordered classes and use the best method within each class.""")],
         examples=[Ex("Abort or preempt?", "Which recovery method requires the victim to be rolled back to a safe state?", ["Preemption takes resources from a running process.", "It must restart from a consistent point."], "**Resource preemption**", verify=lambda: "Resource preemption"),
             Ex("Aborting one at a time", "A deadlock involves 5 processes and aborting any single one breaks it. How many detection runs are needed if we abort one process at a time, in the best case?", ["Abort one, then run detection once to confirm no deadlock remains.", "That is one detection run."], "**1**", verify=lambda: "%d" % 1),
             Ex("Starvation of a victim", "The system always picks the process holding the fewest resources as the victim, and the same process keeps being chosen. What fix is standard?", ["Add the number of times a process has been rolled back to its cost.", "Frequently chosen processes become expensive victims."], "Include the **number of rollbacks** in the cost", verify=lambda: "Include the number of rollbacks in the cost")],
         traps=[("Abort-one-at-a-time has no extra cost", "After each abort the detection algorithm must be rerun."),
                ("Preempting resources needs no rollback", "The victim must return to a safe state, often a checkpoint."),
                ("Victim choice can ignore history", "Without counting rollbacks the same process may starve.")],
         quick=[("Recovery by aborting all deadlocked processes", ["surely breaks the deadlock but wastes work", "keeps all work", "needs no detection", "prevents deadlock"], 0, "Costly but certain."),
                ("Victim selection should minimise", ["total cost of recovery", "arrival time", "memory size only", "process id"], 0, "Priority, work done, resources."),
                ("Starvation during preemption is avoided by", ["counting rollbacks in the cost", "choosing random victims", "waiting longer", "ignoring priority"], 0, "Limit repeated selection."),
                ("A common practical recovery is", ["killing one or more processes", "adding RAM", "increasing the quantum", "swapping the disk"], 0, "Simple and effective.")],
         summary=["Recovery: terminate processes (all, or one at a time) or preempt resources.", "One-at-a-time abort requires re-running detection after each abort.", "Preemption needs victim selection, rollback to a safe state and starvation control.", "Cost factors: priority, work done, resources held, rollbacks.", "Large systems combine prevention, avoidance and detection by resource class."],
         subs=["Deadlock recovery"], weight=3)
