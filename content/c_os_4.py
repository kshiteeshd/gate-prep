"""Operating Systems · Module 4 (synchronisation): curated conceptual questions."""
from content.kit import C

S = "OS"

C(S, "Race Conditions & Critical Section", "Race conditions", [
    ("e", 1, "s", "A race condition occurs when", ["the result depends on the order of unsynchronised access to shared data", "a process runs too fast", "two processes have the same priority", "memory is full"], 0, "Order-dependent results."),
    ("e", 1, "s", "Which of the following is a typical cause of a race condition?", ["Two threads updating a shared counter without a lock", "Using local variables only", "Reading constants", "Running one thread"], 0, "Shared mutable data."),
    ("m", 1, "s", "`count++` compiled to three machine instructions is", ["not atomic", "always atomic", "atomic on one CPU only", "atomic in kernel mode only"], 0, "Load, add, store."),
    ("m", 1, "s", "Can a race condition occur on a single-CPU machine?", ["Yes, because of preemption", "No", "Only with hyperthreading", "Only with DMA"], 0, "A timer interrupt can switch processes at any instruction."),
    ("m", 1, "s", "Check-then-act code such as `if (p != NULL) use(p)` shared between threads is", ["a potential race", "always safe", "atomic by definition", "a deadlock"], 0, "The check and the use are separate steps."),
    ("m", 1, "m", "Which of these can cause a race on shared data? (select all)", ["Producer and consumer both updating count", "Two threads appending to one list", "Two threads reading a constant", "Two processes creating the same file name"], [0, 1, 3], "Constant reads do not conflict."),
    ("h", 2, "s", "Two processes each execute `x = x + 1` once, x = 0, non-atomic. The possible final values are", ["1 and 2", "only 2", "only 1", "0, 1 and 2"], 0, "A lost update leaves 1."),
    ("h", 2, "s", "x = 5; P1 does x++ and P2 does x-- (each load, modify, store). The final value could be", ["4, 5 or 6", "only 5", "5 or 6", "4 or 6 only"], 0, "Serial order gives 5; lost updates give 4 or 6."),
    ("m", 1, "s", "Which statement about a data race is TRUE?", ["It needs at least one write to a shared location with no synchronisation", "It needs two CPUs", "It needs two writes", "It is the same as deadlock"], 0, "Conflicting access without ordering."),
    ("m", 1, "s", "The best way to remove a race condition on a shared counter is to", ["make the update atomic (lock or atomic instruction)", "add a sleep", "run it more often", "reduce the quantum"], 0, "Timing hacks do not give correctness."),
    ("m", 1, "s", "The result of a program with a race can differ between runs because", ["the scheduler interleaves instructions differently", "the memory changes size", "the compiler rewrites it", "the disk is slow"], 0, "Scheduling is nondeterministic."),
    ("h", 2, "s", "Two processes each execute `for (i = 0; i < 2; i++) x++` (non-atomic), x = 0. Which value is impossible as a final result?", ["1", "2", "3", "4"], 0, "Values 2, 3 and 4 are reachable; 1 is not for k ≥ 2."),
])

C(S, "Race Conditions & Critical Section", "Critical section requirements", [
    ("e", 1, "s", "Which is NOT a requirement for a solution to the critical-section problem?", ["Processes must run at the same speed", "Mutual exclusion", "Progress", "Bounded waiting"], 0, "No assumption about relative speed."),
    ("e", 1, "s", "Mutual exclusion means", ["at most one process in its critical section at a time", "every process runs in turn", "no process waits", "all processes share a lock"], 0, "Exclusive access."),
    ("m", 1, "s", "Progress means that", ["a process outside its critical section cannot block others from entering", "a process finishes quickly", "processes make equal progress", "the CPU is never idle"], 0, "No needless blocking."),
    ("m", 1, "s", "Bounded waiting prevents", ["starvation", "mutual exclusion", "preemption", "paging"], 0, "A finite limit on how often others enter first."),
    ("m", 1, "s", "A solution that lets two processes into the critical section simultaneously violates", ["mutual exclusion", "progress", "bounded waiting", "none"], 0, "More than one inside."),
    ("m", 1, "s", "Disabling interrupts as a critical-section solution works", ["only on a single-CPU system and only in the kernel", "on all multiprocessors", "for user programs safely", "with no side effects"], 0, "Other CPUs are unaffected."),
    ("m", 1, "s", "The code between the entry and exit sections is the", ["critical section", "remainder section", "dispatcher", "interrupt handler"], 0, "Where shared data is accessed."),
    ("h", 2, "s", "A solution ensures mutual exclusion but a process can wait forever while the critical section is empty and the other process is in its remainder section. What is violated?", ["Progress", "Mutual exclusion", "Bounded waiting only", "Nothing"], 0, "Needless blocking by a non-interested process."),
    ("h", 2, "s", "In a preemptive kernel, race conditions on kernel data", ["must be prevented with locks", "cannot happen", "occur only on user data", "are harmless"], 0, "A process may be preempted in kernel mode."),
    ("m", 1, "s", "A non-preemptive kernel is free of race conditions on kernel data on a", ["single processor", "multiprocessor", "never", "any system"], 0, "Only one kernel thread runs at a time."),
    ("m", 1, "s", "The remainder section is the part of code", ["not involved with the shared resource", "inside the lock", "run by the kernel only", "of the interrupt handler"], 0, "Outside the critical section."),
])

C(S, "Software Solutions", "Naive solutions", [
    ("e", 1, "s", "A single shared lock variable (`while (lock); lock = 1;`) does not provide", ["mutual exclusion", "busy waiting", "a flag", "a loop"], 0, "Test and set are separate."),
    ("m", 1, "s", "Strict alternation using a turn variable satisfies", ["mutual exclusion but not progress", "progress but not mutual exclusion", "both", "neither"], 0, "A slow process outside the CS blocks the other."),
    ("m", 1, "s", "Each process sets its own flag and then waits while the other's flag is set. This can lead to", ["deadlock", "violation of mutual exclusion", "no problem", "starvation of one process only"], 0, "Both wait for each other."),
    ("m", 1, "s", "Strict alternation forces the processes to run at the speed of", ["the slower process", "the faster process", "the kernel", "the disk"], 0, "Each waits for the other's turn."),
    ("m", 1, "s", "Busy waiting is", ["repeatedly testing a condition in a loop", "blocking the process", "swapping out", "a timer interrupt"], 0, "It consumes CPU while waiting."),
    ("h", 2, "s", "In the scheme `while (flag[j]); flag[i] = true; CS; flag[i] = false;`, which requirement is violated?", ["Mutual exclusion", "Progress only", "Bounded waiting only", "No requirement"], 0, "Both may test before either sets its flag."),
    ("h", 2, "s", "Which statement about strict alternation is true?", ["Bounded waiting holds but progress does not", "Mutual exclusion does not hold", "It works for any number of processes unchanged", "It uses atomic instructions"], 0, "Each process is overtaken at most once."),
    ("m", 1, "s", "Which of these needs only software (no special hardware) and fails mutual exclusion?", ["Lock variable", "Peterson", "Test-and-set", "Semaphore"], 0, "Test then set is not atomic."),
    ("m", 1, "s", "A problem shared by all of these software attempts is", ["busy waiting", "high memory use", "need for disk", "paging"], 0, "They spin."),
    ("h", 2, "s", "With strict alternation, P0 needs the critical section three times in a row while P1 stays in its remainder section after one entry. How many entries can P0 complete?", ["2", "3", "1", "0"], 0, "P0 enters, P1 enters once, P0 enters again, then the turn goes to P1 which never returns."),
])

C(S, "Software Solutions", "Peterson & Dekker", [
    ("e", 1, "s", "Peterson's algorithm is a solution for", ["two processes", "any number of processes", "one process", "interrupts"], 0, "Two processes with flags and turn."),
    ("e", 1, "s", "Peterson's algorithm uses", ["flag array and turn variable", "semaphores", "test-and-set", "monitors"], 0, "Pure software."),
    ("m", 1, "s", "Peterson's algorithm satisfies", ["mutual exclusion, progress and bounded waiting", "mutual exclusion only", "progress only", "none"], 0, "All three."),
    ("m", 1, "s", "In Peterson's algorithm P_i waits while", ["flag[j] is true and turn == j", "flag[i] is true", "turn == i", "flag[j] is false"], 0, "The other is interested and it is its turn."),
    ("m", 1, "s", "On modern processors Peterson's algorithm can fail because of", ["instruction and memory reordering", "its use of flags", "too few variables", "two processes"], 0, "Barriers are needed."),
    ("m", 1, "s", "The first correct software solution to mutual exclusion for two processes was", ["Dekker's algorithm", "Peterson's algorithm", "the bakery algorithm", "monitors"], 0, "Dekker came earlier."),
    ("m", 1, "s", "Which algorithm solves mutual exclusion for n processes in software?", ["Lamport's bakery algorithm", "Peterson's two-process algorithm", "strict alternation", "test-and-set"], 0, "Numbered tickets."),
    ("h", 2, "s", "In Peterson's algorithm, if P0 sets flag[0] = true and turn = 1, and P1 is not interested (flag[1] = false), then P0", ["enters immediately", "waits until P1 sets its flag", "deadlocks", "starves"], 0, "The wait condition is false."),
    ("h", 2, "s", "If both processes execute `flag[i] = true; turn = j;` simultaneously and P0 writes turn last (turn = 1), who enters first?", ["P1", "P0", "Both", "Neither"], 0, "P0 waits because turn = 1; P1 sees turn == 1 (its own) and passes."),
    ("h", 2, "s", "Swapping the order to `turn = j; flag[i] = true;` in Peterson's algorithm", ["can violate mutual exclusion", "has no effect", "removes deadlock", "gives bounded waiting only"], 0, "The other may pass while the flag is still false."),
])

C(S, "Hardware Support & Locks", "Atomic instructions", [
    ("e", 1, "s", "test_and_set(lock) returns", ["the old value of lock and sets it to true", "the new value", "true always", "false always"], 0, "It reads and sets atomically."),
    ("m", 1, "s", "A spinlock implemented with test_and_set guarantees", ["mutual exclusion and progress but not bounded waiting", "all three requirements", "bounded waiting only", "none"], 0, "A fast process may win again and again."),
    ("m", 1, "s", "compare_and_swap(&v, expected, new) changes v only if", ["v equals expected", "new is greater than v", "v is zero", "interrupts are disabled"], 0, "That is the compare part."),
    ("m", 1, "s", "The ABA problem concerns", ["compare-and-swap seeing the same value after hidden changes", "deadlock", "paging", "page replacement"], 0, "A → B → A looks unchanged."),
    ("m", 1, "s", "Atomic hardware instructions work on multiprocessors because", ["the memory system serialises them", "interrupts are masked on all CPUs", "they are slow", "they use the disk"], 0, "The bus or cache coherence makes them indivisible."),
    ("m", 1, "s", "Lock-free updates with CAS use", ["a retry loop", "a blocking wait", "interrupts", "a semaphore"], 0, "Retry until no interference."),
    ("h", 2, "s", "With n processes, the bounded-waiting test-and-set solution lets a waiting process enter after at most", ["n − 1 turns", "n turns", "1 turn", "2n turns"], 0, "Cyclic scan."),
    ("m", 1, "s", "Which is true about busy waiting with atomic instructions?", ["It wastes CPU while waiting", "It sleeps the process", "It needs no memory", "It prevents interrupts"], 0, "The spinner keeps executing."),
    ("h", 2, "s", "A lock is initially false and three processes call test_and_set one after another without releasing. The values returned are", ["false, true, true", "false, false, false", "true, true, true", "false, false, true"], 0, "Only the first sees false."),
    ("m", 1, "s", "An atomic swap exchanges", ["a register and a memory word indivisibly", "two processes", "two pages", "two files"], 0, "Used to build locks."),
])

C(S, "Hardware Support & Locks", "Mutex & spinlocks", [
    ("e", 1, "s", "A mutex lock must be released by", ["the thread that acquired it", "any thread", "the kernel only", "the scheduler"], 0, "Ownership."),
    ("m", 1, "s", "A spinlock is most appropriate when", ["the lock is held for a very short time on a multiprocessor", "the lock is held for seconds", "there is a single CPU", "a thread performs I/O in the CS"], 0, "Waiting is cheaper than a context switch."),
    ("m", 1, "s", "On a uniprocessor a spinlock is generally", ["wasteful or useless", "optimal", "required", "faster than a mutex"], 0, "The holder cannot run while the waiter spins."),
    ("m", 1, "s", "The cost of blocking a thread on a lock is about", ["two context switches", "one disk access", "zero", "one page fault"], 0, "Switch out and switch back in."),
    ("m", 1, "s", "Acquiring locks A and B in opposite orders in two threads can cause", ["deadlock", "starvation only", "livelock only", "nothing"], 0, "Circular wait."),
    ("m", 1, "s", "A thread acquires a non-recursive mutex twice. The result is", ["self-deadlock", "no problem", "a page fault", "a timer interrupt"], 0, "The second acquire waits forever."),
    ("m", 1, "s", "Spinlocks are used inside interrupt handlers because", ["handlers cannot sleep", "they are slower", "they use memory", "they need no CPU"], 0, "Blocking is not allowed there."),
    ("h", 2, "s", "Context switch = 6 µs; lock held 9 µs. The cheaper waiting strategy is", ["spin", "sleep", "both equal", "neither works"], 0, "9 < 12."),
    ("h", 2, "s", "Priority inheritance solves", ["priority inversion", "deadlock", "livelock", "thrashing"], 0, "The lock holder runs at the waiter's priority."),
    ("m", 1, "s", "An adaptive mutex", ["spins if the holder is running, otherwise sleeps", "always spins", "always sleeps", "ignores the owner"], 0, "A hybrid."),
])

C(S, "Semaphores", "Semaphore basics", [
    ("e", 1, "s", "wait(S) on a semaphore with S ≤ 0 (busy-waiting version) will", ["loop until S > 0", "decrement and continue", "terminate the process", "signal S"], 0, "It spins."),
    ("e", 1, "s", "A binary semaphore has values", ["0 and 1", "any integer", "only positive integers", "only negative integers"], 0, "Used as a mutex."),
    ("m", 1, "s", "In the blocking implementation, a negative semaphore value means", ["|value| processes are blocked", "an error", "the semaphore is destroyed", "no process is waiting"], 0, "Counting blocked waiters."),
    ("m", 1, "s", "Counting semaphores are used for", ["controlling access to a pool of identical resources", "only mutual exclusion", "disk scheduling", "paging"], 0, "Initialised to the number of units."),
    ("m", 1, "s", "Which is the correct use of S for mutual exclusion?", ["wait(S); CS; signal(S) with S = 1", "signal(S); CS; wait(S) with S = 1", "wait(S); CS; wait(S)", "signal(S); CS; signal(S)"], 0, "Wait before, signal after."),
    ("m", 1, "s", "Semaphores differ from mutex locks because semaphores", ["have no owner, so any process can signal", "need hardware support", "cannot block", "cannot count"], 0, "Ownership is the difference."),
    ("h", 2, "s", "A semaphore starts at 2. Five processes do wait and one process does signal. How many processes remain blocked?", ["2", "3", "4", "0"], 0, "Value = 2 − 5 + 1 = −2."),
    ("h", 2, "s", "wait and signal must be executed atomically because", ["two processes could otherwise modify the counter together and corrupt it", "they are slow", "they use disk", "they need the kernel stack"], 0, "The counter is itself shared data."),
    ("m", 1, "s", "Executing signal twice on a binary semaphore that is 0 leaves the value", ["1", "2", "0", "−1"], 0, "A binary semaphore saturates."),
    ("m", 1, "s", "Using wait(S) twice in a row with S = 1 inside one process causes", ["the process to block itself", "nothing", "a signal", "an interrupt"], 0, "The second wait sees zero."),
    ("m", 1, "s", "Semaphores are implemented without busy waiting by", ["blocking the process on a queue", "disabling the CPU", "using larger quanta", "swapping"], 0, "wait puts the process to sleep."),
])

C(S, "Semaphores", "Semaphore problems", [
    ("e", 1, "s", "To make statement B (in P2) execute after statement A (in P1), the semaphore is initialised to", ["0", "1", "2", "−1"], 0, "P2 must block until signalled."),
    ("m", 1, "s", "Two processes acquire S1 then S2 in the same order. Deadlock is", ["impossible from these semaphores", "certain", "likely", "possible only with three processes"], 0, "No circular wait."),
    ("m", 1, "s", "A semaphore initialised to 3 allows at most", ["3 processes to pass wait without a signal", "1 process", "2 processes", "any number"], 0, "Three waits succeed."),
    ("h", 2, "s", "P1: wait(S); x = x + 1; signal(S). P2: signal(S); x = x + 1; wait(S). S = 1. Which is true?", ["Mutual exclusion can fail", "It is always correct", "Deadlock is certain", "S becomes negative"], 0, "P2's signal first makes S = 2."),
    ("h", 2, "s", "Three processes A, B, C print their letters in an infinite loop with S_A = 1, S_B = 0, S_C = 0 (each signals the next). The output pattern is", ["A B C A B C …", "A A A …", "C B A C B A …", "Random"], 0, "A ring."),
    ("h", 2, "s", "A barrier for n processes can be built using", ["a counter with a mutex and a semaphore initialised to 0", "a single binary semaphore initialised to 1", "no semaphore", "n mutexes"], 0, "The last arriving process releases the others."),
    ("m", 1, "s", "A process that forgets to signal(S) after its critical section", ["blocks every other process that needs S", "has no effect", "causes a race", "crashes the kernel"], 0, "S stays at zero."),
    ("h", 2, "s", "S = 0 initially. P1: wait(S); A. P2: B; signal(S). Which orders of A and B are possible?", ["B before A only", "A before B only", "Either", "Neither"], 0, "P1 blocks until P2 signals."),
    ("h", 2, "s", "Two semaphores, both 0, P1: wait(X); signal(Y). P2: wait(Y); signal(X). What happens?", ["Deadlock", "Alternation", "Both run", "Race"], 0, "Each waits for the other's signal."),
    ("m", 1, "s", "Using semaphores to enforce an execution order between processes is called", ["signalling / synchronisation", "paging", "scheduling", "spooling"], 0, "Not just exclusion."),
])

C(S, "Monitors & Classical Problems", "Monitors", [
    ("e", 1, "s", "A monitor ensures that", ["only one process is active inside it at a time", "all processes run in parallel", "no process waits", "all variables are global"], 0, "Automatic mutual exclusion."),
    ("m", 1, "s", "Condition variable x.wait()", ["suspends the caller and releases the monitor", "keeps the monitor locked", "increments a counter", "terminates the process"], 0, "Others can then enter."),
    ("m", 1, "s", "x.signal() when no process is waiting on x", ["has no effect", "is remembered", "blocks", "causes deadlock"], 0, "No counter exists."),
    ("m", 1, "s", "Mesa-style monitors require waiting code to", ["recheck the condition in a loop", "use if", "avoid signals", "disable interrupts"], 0, "The condition may be false again."),
    ("m", 1, "s", "Hoare semantics: after P signals Q, who runs?", ["Q immediately", "P continues", "neither", "a random process"], 0, "The signaller yields."),
    ("m", 1, "s", "Monitors are", ["a language-level construct", "a hardware instruction", "a disk structure", "a scheduling algorithm"], 0, "Java synchronized is similar."),
    ("m", 1, "s", "Compared with semaphores, condition variables", ["do not remember signals", "count signals", "need no lock", "are atomic instructions"], 0, "No stored count."),
    ("h", 2, "s", "A monitor can be implemented using", ["semaphores", "only hardware", "only interrupts", "page tables"], 0, "A mutex plus a semaphore per condition."),
    ("h", 2, "s", "Nested monitor calls can lead to", ["deadlock if the outer monitor is held while waiting", "faster execution", "no problem", "paging faults"], 0, "The outer lock stays held."),
    ("m", 1, "s", "Java's wait() and notify() follow", ["Mesa semantics", "Hoare semantics", "no semantics", "kernel semantics"], 0, "The notified thread must recheck."),
])

C(S, "Monitors & Classical Problems", "Classical problems", [
    ("e", 1, "s", "In the producer–consumer problem with semaphores, `full` is initialised to", ["0", "N", "1", "−1"], 0, "No items at the start."),
    ("m", 1, "s", "In the bounded buffer solution, which order avoids deadlock for the producer?", ["wait(empty) then wait(mutex)", "wait(mutex) then wait(empty)", "wait(full) then wait(mutex)", "signal(mutex) then wait(empty)"], 0, "Never hold the mutex while waiting for a slot."),
    ("m", 1, "s", "The first readers–writers solution (reader preference) can starve", ["writers", "readers", "both", "neither"], 0, "Readers keep arriving."),
    ("m", 1, "s", "In the readers–writers solution the reader that locks out writers is", ["the first reader", "the last reader", "every reader", "the writer"], 0, "First in locks, last out unlocks."),
    ("m", 1, "s", "The naive dining-philosophers solution deadlocks when", ["every philosopher holds the left chopstick", "no one is hungry", "one philosopher eats", "chopsticks break"], 0, "Circular wait."),
    ("m", 1, "m", "Which remedies avoid deadlock in the dining philosophers problem? (select all)", ["Allow at most N − 1 at the table", "Pick up both chopsticks atomically", "Odd philosophers take left first, even take right first", "Make everyone take the left chopstick first"], [0, 1, 2], "The last one keeps the circular wait."),
    ("m", 1, "s", "In a bounded buffer, the semaphore `mutex` is needed to", ["protect the buffer and pointers", "count empty slots", "count full slots", "order producers"], 0, "Slot semaphores do not stop concurrent modification."),
    ("h", 2, "s", "A buffer of 5 slots has 3 items. The values of empty and full are", ["2 and 3", "3 and 2", "5 and 0", "0 and 5"], 0, "empty + full = N."),
    ("h", 2, "s", "Which of these removes the circular-wait condition for dining philosophers?", ["Numbering the chopsticks and always taking the lower number first", "Adding a second table", "Allowing 5 philosophers", "Longer thinking times"], 0, "Resource ordering."),
    ("h", 2, "s", "A writer-priority readers–writers solution can starve", ["readers", "writers", "neither", "the kernel"], 0, "Waiting writers block new readers."),
])

C(S, "Monitors & Classical Problems", "Liveness failures", [
    ("e", 1, "s", "Processes waiting for each other in a cycle forever is", ["deadlock", "starvation", "livelock", "thrashing"], 0, "Circular wait."),
    ("e", 1, "s", "Indefinite postponement of one process while others proceed is", ["starvation", "deadlock", "livelock", "inversion"], 0, "Unfair policy."),
    ("m", 1, "s", "In livelock the processes are", ["running but making no progress", "blocked", "terminated", "swapped out"], 0, "They keep changing state."),
    ("m", 1, "s", "Random exponential back-off helps against", ["livelock", "deadlock", "inversion", "fragmentation"], 0, "It breaks symmetry."),
    ("m", 1, "s", "Priority inversion is solved by", ["priority inheritance", "aging", "back-off", "paging"], 0, "The lock holder inherits the waiter's priority."),
    ("m", 1, "s", "Aging is used against", ["starvation", "deadlock", "livelock", "inversion"], 0, "Waiting raises priority."),
    ("h", 2, "s", "Which statement is true?", ["A deadlocked process is also starved, but a starved process need not be deadlocked", "A starved process is always deadlocked", "Deadlock and livelock are the same", "Livelock needs blocking"], 0, "Deadlock implies indefinite waiting."),
    ("h", 2, "s", "A low-priority thread holds a lock, a medium-priority thread preempts it and a high-priority thread waits for the lock. This is", ["priority inversion", "deadlock", "livelock", "starvation of the medium thread"], 0, "The high thread waits on the medium one indirectly."),
    ("m", 1, "s", "Spinning on a lock held by a running thread is", ["not deadlock", "deadlock", "livelock", "thrashing"], 0, "The holder will release it."),
    ("m", 1, "s", "Lock ordering prevents", ["deadlock from circular wait", "starvation", "livelock", "inversion"], 0, "A global acquisition order."),
])
