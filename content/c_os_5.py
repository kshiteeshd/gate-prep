"""Operating Systems · Module 5 (deadlocks): curated conceptual questions."""
from content.kit import C

S = "OS"

C(S, "Deadlock Conditions & RAG", "Deadlock conditions", [
    ("e", 1, "s", "Which is NOT a necessary condition for deadlock?", ["Preemption", "Mutual exclusion", "Hold and wait", "Circular wait"], 0, "No preemption is required, not preemption."),
    ("e", 1, "s", "A deadlock is", ["a set of processes each waiting for a resource held by another in the set", "a very long wait", "a CPU overload", "a page fault"], 0, "A permanent circular blocking."),
    ("m", 1, "m", "Which of these must hold simultaneously for a deadlock? (select all)", ["Mutual exclusion", "Hold and wait", "No preemption", "Circular wait"], [0, 1, 2, 3], "All four Coffman conditions."),
    ("m", 1, "s", "Most general-purpose operating systems handle deadlock by", ["ignoring it", "prevention", "avoidance", "detection every second"], 0, "The ostrich algorithm."),
    ("m", 1, "s", "Hold and wait means", ["a process holds some resources while waiting for others", "a process waits for the CPU", "a process holds no resource", "a process waits for I/O"], 0, "Partial holding."),
    ("m", 1, "s", "Which resource type most naturally satisfies mutual exclusion?", ["A printer", "A read-only file", "Code pages shared by processes", "A constant"], 0, "Non-shareable device."),
    ("h", 2, "s", "A deadlock is possible only if the system satisfies", ["all four conditions at once", "any one condition", "any two conditions", "exactly three conditions"], 0, "They are jointly necessary."),
    ("h", 2, "s", "Which of these is a logical (software) resource that can be involved in deadlock?", ["A mutex lock", "No, only hardware", "The clock", "The CPU register file"], 0, "Locks and semaphores can deadlock."),
    ("m", 1, "s", "Deadlock detection and recovery approaches deadlock by", ["allowing it and then correcting it", "never allowing it", "ignoring it", "refusing all requests"], 0, "Reactive."),
    ("m", 1, "s", "Deadlock avoidance, compared with prevention, typically", ["allows more concurrency by checking each request", "restricts requests more", "needs no advance information", "ignores safety"], 0, "Prevention is conservative."),
    ("h", 2, "s", "Which statement is TRUE?", ["Deadlock needs at least two processes (or one self-blocking)", "Deadlock needs three CPUs", "Deadlock only occurs on disks", "A single running process can never block itself"], 0, "A set of waiters forms the cycle."),
])

C(S, "Deadlock Conditions & RAG", "Resource allocation graph", [
    ("e", 1, "s", "In a resource allocation graph an edge from a resource to a process means", ["the resource is assigned to the process", "the process requests the resource", "the resource is released", "a future claim"], 0, "Assignment edge."),
    ("e", 1, "s", "No cycle in the resource allocation graph implies", ["no deadlock", "deadlock", "starvation", "unsafe state"], 0, "Circular wait is absent."),
    ("m", 1, "s", "With single-instance resources, a cycle in the RAG implies", ["deadlock", "no deadlock", "an unsafe state only", "starvation"], 0, "A permanent circular wait."),
    ("m", 1, "s", "With multiple instances per resource type, a cycle implies", ["possible deadlock", "certain deadlock", "no deadlock ever", "safe state"], 0, "Necessary, not sufficient."),
    ("m", 1, "s", "A wait-for graph is obtained from the RAG by", ["removing resource nodes", "removing process nodes", "adding claim edges", "reversing all edges"], 0, "Pi → Pj when Pi waits for Pj."),
    ("m", 1, "s", "A dashed claim edge Pi ⇢ Rj indicates", ["Pi may request Rj in the future", "Rj is assigned to Pi", "Pi is deadlocked", "Rj has failed"], 0, "Used for avoidance."),
    ("h", 2, "s", "Resource R has two instances, held by P1 and P4. P1 waits for S held by P2, and P2 waits for R. P4 requests nothing. The system is", ["not deadlocked", "deadlocked", "unsafe forever", "starving P4"], 0, "P4 will release an instance."),
    ("h", 2, "s", "A resource allocation graph with 5 processes has the edges P1→R1, R1→P2, P2→R2, R2→P1 (single instances). Which processes are deadlocked?", ["P1 and P2", "all five", "none", "P1 only"], 0, "They form the cycle."),
    ("m", 1, "s", "The time to detect a cycle in a wait-for graph of n vertices is about", ["O(n²)", "O(n)", "O(log n)", "O(1)"], 0, "Standard result for the textbook algorithm."),
    ("m", 1, "s", "In avoidance with a RAG, a request is granted only if converting the request edge to an assignment edge", ["does not create a cycle", "creates a cycle", "removes a claim edge", "is made by a root process"], 0, "No cycle means safe."),
])

C(S, "Deadlock Prevention", "Prevention", [
    ("e", 1, "s", "Resource ordering prevents", ["circular wait", "mutual exclusion", "no preemption", "hold and wait"], 0, "A cycle needs decreasing numbers."),
    ("e", 1, "s", "Requiring a process to request all its resources at once removes", ["hold and wait", "circular wait", "mutual exclusion", "preemption"], 0, "Nothing is held while waiting."),
    ("m", 1, "s", "Which condition is generally impossible to remove for devices such as printers?", ["Mutual exclusion", "Circular wait", "Hold and wait", "No preemption"], 0, "They cannot be shared."),
    ("m", 1, "s", "A drawback of requesting all resources before starting is", ["low resource utilisation and possible starvation", "more memory is required", "more CPUs needed", "no deadlock protection"], 0, "Resources are held idle."),
    ("m", 1, "s", "Allowing resources to be taken from waiting processes removes", ["no preemption", "mutual exclusion", "hold and wait", "circular wait"], 0, "Preemption is allowed."),
    ("m", 1, "s", "Preempting a resource is practical for", ["CPU registers and memory pages", "printers", "tape drives", "locks held in a critical section"], 0, "Their state can be saved."),
    ("h", 2, "s", "Resources are numbered and a process holding resource 7 requests resource 4. This request is", ["not allowed by the ordering rule", "allowed", "always granted", "an error of the hardware"], 0, "Only higher numbers can be requested."),
    ("h", 2, "s", "The reason ordered requests cannot form a cycle is that", ["a cycle would need F(R) < F(R) for some resource", "all resources are shared", "every process holds one resource", "the OS preempts"], 0, "A contradiction."),
    ("m", 1, "s", "Which prevention method is considered the most practical?", ["Ordering resources", "Removing mutual exclusion", "Spooling every device", "Disabling multiprogramming"], 0, "Lock ordering is widely used."),
    ("m", 1, "s", "Deadlock prevention is said to be conservative because", ["it restricts requests even when no deadlock would occur", "it requires a lot of memory", "it needs maximum claims", "it detects cycles"], 0, "It limits behaviour in advance."),
])

C(S, "Deadlock Avoidance & Safe States", "Safe state", [
    ("e", 1, "s", "A safe state is one in which", ["a sequence exists that lets every process finish", "no resource is allocated", "every request is granted", "no process waits"], 0, "A safe sequence exists."),
    ("e", 1, "s", "A safe state", ["can never lead to deadlock", "always leads to deadlock", "means deadlock has occurred", "means all resources are free"], 0, "Safe ∩ deadlock = ∅."),
    ("m", 1, "s", "An unsafe state", ["may lead to deadlock", "is always a deadlock", "is always safe later", "has no processes"], 0, "Depends on future requests."),
    ("m", 1, "s", "Deadlock avoidance requires knowing", ["the maximum resource need of every process", "the arrival times", "the CPU burst times", "page sizes"], 0, "Maximum claims."),
    ("m", 1, "s", "Which relation is correct?", ["Deadlock ⊂ Unsafe", "Unsafe ⊂ Deadlock", "Safe ⊂ Deadlock", "Safe = Unsafe"], 0, "Every deadlocked state is unsafe."),
    ("m", 1, "s", "A safe sequence", ["need not be unique", "is always unique", "contains only one process", "is empty"], 0, "Many orders can exist."),
    ("h", 2, "s", "12 units; P0 5/10, P1 2/4, P2 2/9 (allocated/maximum). Is the state safe?", ["Yes, ⟨P1, P0, P2⟩", "No", "Only with 13 units", "Cannot be said"], 0, "Available 3; P1 → 5; P0 → 10; P2."),
    ("h", 2, "s", "In the previous system P2 is granted one more unit. Is the new state safe?", ["No", "Yes", "Only P0 matters", "Yes with P2 first"], 0, "Available 2; P1 finishes → 4; P0 needs 5, P2 needs 6."),
    ("m", 1, "s", "When a request would lead to an unsafe state, an avoidance algorithm", ["makes the requester wait", "grants it", "kills the process", "preempts the OS"], 0, "The request is delayed."),
    ("h", 2, "s", "Which is TRUE about an unsafe state?", ["Deadlock is possible, but processes may release resources before asking for their maximum", "Deadlock has already occurred", "No process can run", "It is the same as starvation"], 0, "Unsafe is not certain deadlock."),
])

C(S, "Deadlock Avoidance & Safe States", "Safety algorithm", [
    ("e", 1, "s", "In the Banker's algorithm, Need equals", ["Max − Allocation", "Allocation − Max", "Available − Max", "Max + Allocation"], 0, "Remaining demand."),
    ("e", 1, "s", "The safety algorithm starts with Work equal to", ["Available", "Max", "Allocation", "Need"], 0, "The free pool."),
    ("m", 1, "s", "A process can be marked finished in the safety algorithm if its Need is", ["≤ Work", "≥ Work", "= Max", "= Allocation"], 0, "Element-wise ≤."),
    ("m", 1, "s", "After a process finishes in the safety algorithm, Work becomes", ["Work + Allocation of that process", "Work − Allocation", "Work + Need", "Work + Max"], 0, "Its allocation is released."),
    ("m", 1, "s", "The safety algorithm has time complexity", ["O(m·n²)", "O(n)", "O(m·n)", "O(n³)"], 0, "n passes of n processes with m comparisons."),
    ("m", 1, "s", "Total instances of a resource in the system equal", ["Available + sum of Allocation for that resource", "Available only", "Max only", "Need only"], 0, "Free plus held."),
    ("h", 2, "s", "A state is safe, and the safety algorithm finds the sequence P1, P3, P4, P0, P2. Another valid sequence", ["may exist", "cannot exist", "is the reverse", "is the same only"], 0, "Safe sequences are not unique."),
    ("h", 2, "s", "If at some step no unfinished process has Need ≤ Work, the state is", ["unsafe", "safe", "deadlocked now", "finished"], 0, "Not every process can complete."),
    ("m", 1, "s", "Which matrix does the Banker's algorithm NOT need?", ["Page table", "Allocation", "Max", "Available"], 0, "Memory paging is unrelated."),
    ("h", 2, "s", "Available = (0,0,0) and every process has Need ≠ 0. The state is", ["unsafe", "safe", "deadlocked only if all request", "finished"], 0, "No process can start."),
])

C(S, "Banker's Algorithm Problems", "Resource request", [
    ("e", 1, "s", "A request greater than the process's Need is", ["an error: the process exceeded its maximum claim", "made to wait", "granted", "ignored"], 0, "Step 1 of the algorithm."),
    ("m", 1, "s", "A request within Need but greater than Available", ["makes the process wait", "is an error", "is granted", "preempts others"], 0, "Step 2."),
    ("m", 1, "s", "The resource-request algorithm grants a request only if", ["the state after pretend allocation is safe", "Available is large", "the process has high priority", "Need is zero"], 0, "Step 3."),
    ("m", 1, "s", "In the pretend allocation, Allocation[i] is", ["increased by the request", "decreased by the request", "unchanged", "set to Max"], 0, "The process now holds more."),
    ("m", 1, "s", "In the pretend allocation, Need[i] is", ["decreased by the request", "increased by the request", "unchanged", "set to zero"], 0, "Max − Allocation."),
    ("m", 1, "s", "If the pretend state is unsafe, the system", ["restores the old state and makes the process wait", "keeps the new state", "terminates the process", "reboots"], 0, "Rollback."),
    ("h", 2, "s", "Available = (3,3,2); P1 Need = (1,2,2) requests (1,0,2) and the resulting state is safe. The request is", ["granted", "an error", "made to wait because Available is small", "denied"], 0, "Textbook example."),
    ("h", 2, "s", "A safe state can become unsafe after", ["granting a request without checking safety", "a process finishes", "a process releases resources", "time passes"], 0, "That is why the check exists."),
    ("m", 1, "s", "Which algorithm is used to decide whether a request leaves the system safe?", ["The safety algorithm", "The detection algorithm", "The clock algorithm", "The elevator algorithm"], 0, "Applied to the pretend state."),
    ("h", 2, "s", "After a request is granted, the new state", ["becomes the current state for later requests", "is discarded", "is safe only temporarily", "resets Max"], 0, "Allocations are real."),
])

C(S, "Banker's Algorithm Problems", "Resource counting", [
    ("e", 1, "s", "n processes each need at most k units of a resource. The minimum number of units guaranteeing no deadlock is", ["n(k − 1) + 1", "n·k", "n(k − 1)", "k(n − 1)"], 0, "Pigeonhole."),
    ("m", 1, "s", "Three processes each need 3 units. The smallest number of units that makes deadlock impossible is", ["7", "9", "6", "3"], 0, "3 × 2 + 1."),
    ("m", 1, "s", "With 10 units and processes needing at most 4 each, the maximum number of processes for deadlock freedom is", ["3", "2", "4", "10"], 0, "3n < 10."),
    ("m", 1, "s", "The condition that makes deadlock impossible for one resource type is", ["Σ(maxᵢ − 1) < total units", "Σ maxᵢ < total units", "total units = n", "total units is even"], 0, "The worst case leaves everyone one short."),
    ("h", 2, "s", "A system has 6 units; each process needs 2 units (requested one at a time). How many processes can run without any chance of deadlock?", ["5", "3", "6", "2"], 0, "n(1) < 6 gives n ≤ 5."),
    ("h", 2, "s", "4 units; processes need at most 2 each. The largest number of processes that is deadlock-free is", ["3", "4", "2", "1"], 0, "n < 4."),
    ("h", 2, "s", "5 processes each need at most 3 units. Minimum units for deadlock freedom?", ["11", "15", "10", "5"], 0, "5 × 2 + 1."),
    ("m", 1, "s", "The worst case in the pigeonhole argument is where", ["every process holds one fewer than it needs", "one process holds everything", "no process holds anything", "all processes finish"], 0, "Everyone waits for the last unit."),
    ("m", 1, "s", "Needs of 2, 3 and 4 units: minimum total for deadlock freedom?", ["7", "9", "6", "4"], 0, "(1 + 2 + 3) + 1."),
    ("m", 1, "s", "The counting formulas assume", ["resources are requested one unit at a time and held until finished", "all resources are released immediately", "processes request everything first", "a single process exists"], 0, "Hold and wait with incremental requests."),
])

C(S, "Deadlock Detection & Recovery", "Deadlock detection", [
    ("e", 1, "s", "The detection algorithm for several instances uses", ["the current Request matrix", "the Max matrix", "page numbers", "the quantum"], 0, "Outstanding requests."),
    ("m", 1, "s", "In the detection algorithm, a process that holds no resources is", ["marked finished at the start", "always deadlocked", "preempted", "terminated"], 0, "It cannot be in a cycle."),
    ("m", 1, "s", "At the end of the detection algorithm, the processes not marked finished are", ["deadlocked", "safe", "terminated", "idle"], 0, "They can never proceed."),
    ("m", 1, "s", "For single-instance resources, deadlock is detected by finding", ["a cycle in the wait-for graph", "a safe sequence", "a free frame", "an idle CPU"], 0, "Cycle ⇔ deadlock."),
    ("m", 1, "s", "Detection can be invoked", ["when a request cannot be granted immediately or periodically", "never", "only at boot", "only by the user"], 0, "Frequency is a trade-off."),
    ("m", 1, "s", "A disadvantage of running detection rarely is", ["many processes may be deadlocked before it is found", "high CPU cost", "no recovery is possible", "it needs more memory"], 0, "Delay in detection."),
    ("h", 2, "s", "The detection algorithm is more optimistic than the safety algorithm because it", ["uses current requests, not maximum possible needs", "uses a larger Work", "ignores Allocation", "needs no Available"], 0, "A non-requesting process is assumed to finish."),
    ("h", 2, "s", "Available (0,0,0). P0 holds (0,1,0) and requests nothing; every other process requests something non-zero. Can the algorithm mark P0 finished?", ["Yes, and it releases (0,1,0)", "No", "Only if P1 finishes first", "Only with a timeout"], 0, "Request (0,0,0) ≤ Work."),
    ("m", 1, "s", "Time complexity of detection with m resource types and n processes is", ["O(m·n²)", "O(n)", "O(m)", "O(log n)"], 0, "Same as the safety algorithm."),
    ("m", 1, "s", "If CPU utilisation drops sharply, it may be time to", ["run deadlock detection", "increase the quantum", "reduce the disk", "page out"], 0, "Many processes may be blocked."),
])

C(S, "Deadlock Detection & Recovery", "Deadlock recovery", [
    ("e", 1, "s", "A simple recovery method is to", ["terminate one or more deadlocked processes", "add more CPUs", "increase the quantum", "reboot only the disk"], 0, "Breaks the cycle."),
    ("m", 1, "s", "Aborting processes one at a time until the deadlock disappears requires", ["re-running detection after each abort", "no detection", "preemption of memory", "sorting"], 0, "Overhead per abort."),
    ("m", 1, "s", "A cost factor for choosing a victim is", ["priority of the process", "colour of the window", "its PID parity", "its file name"], 0, "Priority, work done, resources held."),
    ("m", 1, "s", "After preempting a resource from a process, the process must be", ["rolled back to a safe state", "left unchanged", "made the parent", "swapped to disk forever"], 0, "It lost state."),
    ("m", 1, "s", "Starvation during preemption-based recovery is avoided by", ["including the number of rollbacks in the cost", "choosing the same victim", "random delays", "stopping detection"], 0, "A process is picked a limited number of times."),
    ("m", 1, "s", "Aborting all deadlocked processes", ["definitely breaks the deadlock but loses much work", "keeps all computation", "avoids the deadlock", "needs no kill"], 0, "Expensive."),
    ("h", 2, "s", "Which recovery strategy is used by database systems?", ["Abort a transaction (victim) and roll it back", "Disable concurrency", "Add resources", "Ignore"], 0, "Transactions can be undone using logs."),
    ("h", 2, "s", "A process terminated in the middle of updating a file may", ["leave the file inconsistent", "improve the file", "have no effect", "lock the CPU"], 0, "A reason to choose victims carefully."),
    ("m", 1, "s", "A combined approach in large systems", ["classifies resources into ordered classes and applies the best method to each class", "uses only prevention", "uses only recovery", "ignores resources"], 0, "Silberschatz's suggestion."),
    ("m", 1, "s", "Recovery by preemption does NOT involve", ["increasing the physical memory", "selecting a victim", "rollback", "avoiding starvation"], 0, "The three issues are victim, rollback and starvation."),
])
