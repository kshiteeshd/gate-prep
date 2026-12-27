"""Operating Systems · Module 4: Process Synchronization & Concurrency (chapters 16-20)."""
from learn import Ex
from learn.author import Author

A = Author("OS")
A.section("Module 4 · Process Synchronization")


def counter_range(n, k):
    """n threads each do k times: load, add 1, store (non-atomic). Min and max final value of the shared counter."""
    lo = 2 if n >= 2 and k >= 1 else n * k
    return lo, n * k


# =============================================================================================== Chapter 16
A.chapter("Race Conditions & Critical Section")

A.lesson("os-race", "Race conditions and why updates get lost",
         key="A race condition occurs when the result depends on the order in which concurrent processes access shared data. An innocent statement such as counter++ is really three machine steps (load, add, store), so two processes can interleave them and one update is lost. The cure is to make such sequences mutually exclusive.",
         analogy=("🏦", "Two clerks, one ledger", "Both clerks read the balance 100, each adds 10 on a private note and writes back 110. Two deposits were made, but the ledger shows only one."),
         defs=[("Race condition", "A situation in which the outcome of concurrent operations on shared data depends on the order in which they are interleaved."),
               ("Shared variable", "A variable that more than one process or thread can read and write."),
               ("Atomic operation", "An operation that executes as one indivisible step, so no other process can see it half done.")],
         parts=[dict(h="Why counter++ is not atomic", md="""On most machines `counter++` compiles to:

```
R1 = counter      (load)
R1 = R1 + 1       (add)
counter = R1      (store)
```

A context switch can occur after any instruction. If P1 loads 5, is preempted, P2 runs its whole increment (5 → 6), and then P1 resumes with its stale register value 5 and stores 6, then **two increments produced only +1**. Races also arise from `counter--`, from linked-list updates, from check-then-act code such as `if (x==0) x=1`, and from unlocked file creation."""),
                 dict(h="Counting the possible results", md="""For *n* processes each executing the non-atomic increment *k* times on a counter starting at 0, the **maximum** is *n·k* (no interference). The **minimum** needs adversarial scheduling. With two processes each doing one increment the minimum is 1. With *k* ≥ 2 increments each it is possible, remarkably, to drive the final value down to **2** (not 1, because each process's last store must still write at least a 1 after the other's last read). With three or more processes the minimum for large *k* is still 2. GATE questions give these as known results: *max* = n·k, *min* = 2 when k ≥ 2 and n ≥ 2.

Values in between are all possible too, except 1 for k ≥ 2."""),
                 dict(h="Where races hide", md="""Races occur wherever shared state is touched without protection: producer–consumer buffers (`count++` and `count--` in different processes), reference counts, file-system metadata, kernel data structures (a process-id counter in `fork()`), and signal handlers sharing data with main code. A **data race** is the specific case of two threads accessing the same location, at least one writing, with no synchronisation. Detection is hard because the failure appears only under rare interleavings, which is why the code must be correct *by construction* rather than by testing.""")],
         examples=[Ex("Lost update", "count = 5. P1 executes count++ and P2 executes count-- , each as load/modify/store. Name all possible final values.", ["Correct serial results: 5 (either order).", "Interleaving: both load 5; P1 stores 6 last gives 6; P2 stores 4 last gives 4."], "**4, 5 or 6**", verify=lambda: "4, 5 or 6"),
             Ex("Maximum and minimum", "Two processes each execute `for i in 1..10: x++` (non-atomic) with x = 0. What are the maximum and minimum final values of x?", ["Maximum when no interleaving damages anything: 2 × 10 = 20.", "Minimum, by the classic adversarial schedule for k ≥ 2, is 2."], "max **20**, min **2**", verify=lambda: "max %d, min %d" % (counter_range(2, 10)[1], counter_range(2, 10)[0])),
             Ex("Is it a race?", "Thread A: `if (p != NULL) use(p)`; thread B: `p = NULL`. Is there a race?", ["A can test p, then B sets p to NULL, then A uses p.", "The check and the use are not atomic (check-then-act)."], "**Yes**, a check-then-act race", verify=lambda: "Yes, a check-then-act race")],
         traps=[("A single C statement is atomic", "counter++ is three machine instructions; a context switch can fall between them."),
                ("The minimum for two processes with many increments is 1", "For k ≥ 2 the minimum is 2; only with k = 1 is it 1."),
                ("Races need two CPUs", "A single CPU with preemption (timer interrupt) can interleave the same way.")],
         quick=[("A race condition is caused by", ["unsynchronised access to shared data", "too much memory", "a slow disk", "a large quantum only"], 0, "The result depends on interleaving."),
                ("counter++ on a typical machine is", ["not atomic", "atomic", "always atomic on one CPU", "atomic only in C"], 0, "It is load, add, store."),
                ("Two processes each increment x once (x = 0, non-atomic). Possible final values", ["1 or 2", "only 2", "only 1", "0 or 2"], 0, "A lost update gives 1."),
                ("Maximum value after n processes each increment k times", ["n·k", "k", "n", "n + k"], 0, "When there is no interference.")],
         summary=["A race condition: the result depends on the interleaving of unsynchronised accesses to shared data.", "counter++ is load, add, store, so updates can be lost.", "n processes × k increments: max n·k; min 2 when n ≥ 2 and k ≥ 2.", "Check-then-act sequences are races too.", "Races happen even on one CPU because of preemption."],
         subs=["Race conditions"], weight=3)

A.lesson("os-cs", "The critical-section problem and its three requirements",
         key="A critical section is code that accesses shared data and must run by at most one process at a time. A correct solution has an entry section, an exit section and satisfies three requirements: mutual exclusion, progress and bounded waiting. Each requirement is tested separately, and a solution can fail any one of them.",
         analogy=("🚻", "A single-occupancy toilet", "Only one person inside (mutual exclusion). If it is free and someone wants it, they get in without a pointless argument (progress). Nobody is made to wait forever while others keep cutting in (bounded waiting)."),
         defs=[("Critical section", "A segment of code in which a process accesses shared resources and which must not be executed by more than one process at a time."),
               ("Mutual exclusion", "The property that at most one process is in its critical section at any time."),
               ("Progress", "If no process is in its critical section and some want to enter, only the processes outside their remainder sections decide who enters next, and the decision cannot be postponed indefinitely."),
               ("Bounded waiting", "There is a bound on how many times others may enter their critical sections after a process has requested entry and before that request is granted.")],
         parts=[dict(h="Structure and the three requirements", md="""Each process looks like:

```
do {
    entry section        // ask permission
        critical section
    exit section         // release
        remainder section
} while (true);
```

| Requirement | Informal meaning | Violation looks like |
|---|---|---|
| **Mutual exclusion** | never two inside | both processes in the critical section together |
| **Progress** | no needless blocking; a process in its *remainder* must not stop others | a process outside the CS blocks one that wants in; or both wait forever (deadlock) |
| **Bounded waiting** | no starvation | one process can be overtaken indefinitely |

No assumption is made about **relative speeds** or the number of CPUs; only that each process runs at non-zero speed."""),
                 dict(h="Kernel-level considerations", md="""On a single CPU a kernel can protect a critical section by **disabling interrupts**, so no preemption occurs. This is not scalable: on a multiprocessor, disabling interrupts on one CPU does not stop another CPU, and the message must be passed to all processors (slow). The kernel may be **preemptive** (a process can be preempted in kernel mode; needs locks everywhere but gives better response) or **non-preemptive** (a kernel-mode process runs until it exits kernel mode, blocks or yields, which is free of kernel race conditions on one CPU). Real systems use atomic hardware instructions and locks built on them."""),
                 dict(h="How to check a proposed solution", md="""Test each requirement with a concrete interleaving.
1. **Mutual exclusion:** try to find a schedule in which both processes pass their entry section.
2. **Progress:** consider one process P0 in its remainder section (not interested); can P1 still enter alone? Also check whether both can get stuck waiting (deadlock).
3. **Bounded waiting:** can P0 leave and re-enter repeatedly while P1 waits?
A single violating interleaving is enough to reject a solution; proving correctness needs an argument for all schedules.""")],
         examples=[Ex("Which requirement fails?", "Two processes use a shared variable `turn` initialised to 0. P0: `while (turn != 0); CS; turn = 1;`. P1: `while (turn != 1); CS; turn = 0;`. P0 finishes the CS, sets turn = 1 and stays in its remainder section for a long time. Which requirement fails?", ["P1 enters and leaves, setting turn = 0. P1 then wants in again, but turn = 0 and P0 is in its remainder section.", "P1 is blocked by a process not in its critical section: progress fails. (Mutual exclusion holds.)"], "**Progress** fails", verify=lambda: "Progress fails"),
             Ex("Mutual exclusion test", "Two processes use a flag: `while (lock == 1); lock = 1; CS; lock = 0;`. Does it ensure mutual exclusion?", ["P0 tests lock == 0 and exits the loop.", "Before it sets lock = 1, P1 tests lock == 0 as well; both enter."], "**No**", verify=lambda: "No"),
             Ex("Bounded waiting", "Process P0 can leave its critical section and immediately re-enter, and the entry code always lets it win over a waiting P1. Which requirement fails?", ["P1 may wait while P0 enters any number of times.", "That violates the bound on how often others enter first."], "**Bounded waiting**", verify=lambda: "Bounded waiting")],
         traps=[("Progress means speed", "Progress concerns whether the choice of next entrant is blocked by processes that are not interested."),
                ("Bounded waiting needs fairness to all CPUs equally", "It only demands a finite bound on bypasses after a request has been made."),
                ("Disabling interrupts is a general solution", "It works on one CPU only and is unsafe for user programs.")],
         quick=[("Which is NOT a requirement of a critical-section solution?", ["Equal CPU speed of processes", "Mutual exclusion", "Progress", "Bounded waiting"], 0, "No assumption about speeds is made."),
                ("Starvation relates to violation of", ["bounded waiting", "mutual exclusion", "atomicity", "paging"], 0, "A process may wait forever."),
                ("A solution lets both processes into the CS together. Violated", ["mutual exclusion", "progress", "bounded waiting", "none"], 0, "More than one in the CS."),
                ("Disabling interrupts as a lock is", ["unsuitable on multiprocessors", "ideal for user programs", "the same as a semaphore", "impossible on one CPU"], 0, "Other CPUs are unaffected.")],
         summary=["Critical section: shared-data code; entry, exit and remainder sections surround it.", "Mutual exclusion: at most one process inside.", "Progress: undecided entry is not blocked by processes in their remainder section.", "Bounded waiting: a limit on how often others overtake a waiting process.", "Disabling interrupts only works on one CPU and only for the kernel."],
         subs=["Critical section requirements"], weight=4)

# =============================================================================================== Chapter 17
A.chapter("Software Solutions")

A.lesson("os-lock-var", "Naive solutions: lock variable, strict alternation, flags",
         key="Before Peterson's algorithm, several natural attempts fail. A single lock variable fails mutual exclusion because test and set are separate steps. Strict alternation with turn satisfies mutual exclusion but not progress. Two intent flags satisfy mutual exclusion but can deadlock, violating progress. Knowing exactly how each fails is a favourite exam topic.",
         analogy=("🚪", "Three bad door rules", "'Check if the door is unlocked, then lock it' (two people can do it together); 'take strict turns' (your turn comes even if you are away); 'I will go in if you are not waiting' (both say 'after you' forever)."),
         defs=[("Strict alternation", "A scheme in which two processes enter the critical section only in turn, controlled by a shared variable turn."),
               ("Busy waiting", "Repeatedly testing a condition in a loop while using CPU time until it becomes true.")],
         parts=[dict(h="Attempt 1: a single lock variable", md="""```
while (lock != 0);   // wait
lock = 1;            // take
   CS
lock = 0;
```
**Fails mutual exclusion.** P0 sees lock = 0 and is preempted before setting lock = 1; P1 also sees 0 and sets it to 1 and enters; P0 resumes, sets 1 and enters too. The test and the set must be one atomic action."""),
                 dict(h="Attempt 2: strict alternation", md="""```
P0: while (turn != 0); CS; turn = 1;
P1: while (turn != 1); CS; turn = 0;
```
**Mutual exclusion holds** (turn has one value). **Progress fails**: if P0 is slow in its remainder section, P1 completes one CS, sets turn = 0 and cannot enter again, although nobody is in the CS. It also forces the faster process to the speed of the slower. Bounded waiting holds (each waits for at most one entry by the other) but is of no use without progress."""),
                 dict(h="Attempt 3: intent flags", md="""```
P0: flag[0] = true; while (flag[1]); CS; flag[0] = false;
P1: flag[1] = true; while (flag[0]); CS; flag[1] = false;
```
**Mutual exclusion holds** (setting the flag first closes the earlier hole). **Progress fails**: if both set their flags at once, each waits for the other forever, a **deadlock**. The variant that tests the other flag *before* setting its own (`while (flag[1]); flag[0] = true;`) violates mutual exclusion instead. Peterson's idea combines the flags with `turn` to break the tie.""")],
         examples=[Ex("Spot the failure", "P0: `flag[0]=true; while(flag[1]); CS; flag[0]=false;` and P1 symmetric. Which requirement can fail and how?", ["Both processes set their flags before either tests the other flag.", "Each loops forever on the other's flag: nobody enters although the CS is empty."], "**Progress** (deadlock)", verify=lambda: "Progress (deadlock)"),
             Ex("Strict alternation", "Two processes use turn alternation. P0 needs the CS 5 times in a row while P1 needs it once and then idles. How many times can P0 enter?", ["P0 enters once, sets turn = 1 and must wait for P1.", "P1 enters once, sets turn = 0, P0 enters again, then turn = 1 and P1 never returns."], "**2** times", verify=lambda: "2 times"),
             Ex("Lock variable race", "Lock variable lock = 0. Order: P0 reads lock (0), P1 reads lock (0), P0 sets 1, P1 sets 1. How many processes are in the CS?", ["Both passed the test because each read 0.", "Both then execute the CS."], "**2** (mutual exclusion violated)", verify=lambda: "2 (mutual exclusion violated)")],
         traps=[("Strict alternation violates mutual exclusion", "It satisfies mutual exclusion; the violated requirement is progress."),
                ("Setting the flag after the test is fine", "Test-then-set leaves a gap in which both pass; set the flag first."),
                ("Deadlock with flags is a bounded-waiting issue", "Both waiting forever with an empty critical section violates progress.")],
         quick=[("Strict alternation violates", ["progress", "mutual exclusion", "both", "neither"], 0, "A process outside the CS can block the other."),
                ("The lock-variable solution violates", ["mutual exclusion", "progress only", "bounded waiting only", "nothing"], 0, "Test and set are not atomic."),
                ("The two-flag solution (set flag, then wait while other's flag is set) can", ["deadlock", "violate mutual exclusion", "starve both always", "run faster"], 0, "Both wait for each other."),
                ("Busy waiting means", ["spinning in a loop using the CPU", "sleeping", "blocking in the kernel", "waiting for disk"], 0, "The process keeps testing the condition.")],
         summary=["Lock variable: test and set are separate, so mutual exclusion fails.", "Strict alternation: mutual exclusion holds, progress fails.", "Intent flags set first: mutual exclusion holds but both can wait forever (progress fails).", "Test before setting the flag: mutual exclusion fails.", "All use busy waiting."],
         subs=["Naive solutions"], weight=3)

A.lesson("os-peterson", "Peterson's and Dekker's algorithms",
         key="Peterson's algorithm solves the two-process critical-section problem in software using a flag array and a turn variable. A process sets its flag, gives the turn to the other and waits only while the other wants in and holds the turn. It satisfies mutual exclusion, progress and bounded waiting, but needs sequentially consistent memory.",
         analogy=("🤝", "Polite doorway", "Each person says 'I want to go in' and then 'after you'. If both say it, the one who spoke last (gave away the turn last) goes second, so exactly one steps through."),
         defs=[("Peterson's algorithm", "A software solution for two processes that uses a shared flag array and a turn variable."),
               ("Dekker's algorithm", "The first known correct software solution for two processes, using flags and a turn variable with a back-off step.")],
         parts=[dict(h="The algorithm", md="""```
flag[2] = {false, false};   int turn;

P0:                                P1:
 flag[0] = true;                    flag[1] = true;
 turn = 1;                          turn = 0;
 while (flag[1] && turn == 1);      while (flag[0] && turn == 0);
     CS                                 CS
 flag[0] = false;                   flag[1] = false;
```
A process **announces interest** (flag), then **gives the turn to the other**. It waits only while the other is interested **and** it is the other's turn. If both arrive together, whichever wrote `turn` last waits, because turn then names the other process."""),
                 dict(h="Why it works", md="""**Mutual exclusion:** suppose both are in the CS. Both flags are true, so each passed only because turn named itself; but turn holds a single value, so the later of the two tests must have failed. **Progress:** if P1 is not interested (flag[1] false), P0 enters at once. **Bounded waiting:** after P1 exits and sets its flag false, even if it immediately re-requests it sets turn = 0, letting P0 in; so P0 waits for at most one entry by P1. The solution does not use a hardware instruction but assumes loads and stores are executed in program order; modern CPUs and compilers reorder them, so **memory barriers** are needed in practice."""),
                 dict(h="Generalisation and Dekker", md="""**Dekker's algorithm** (1960s) is the first correct solution: flags plus turn, but a process that finds the other wants in and the turn is not its own must *lower its flag*, wait for its turn and raise it again. For *n* processes use **Lamport's bakery algorithm** (take a numbered ticket; the lowest ticket enters, ties by process id) or the filter lock. Peterson's requires only two processes, a shared turn and two flags, in total one shared integer and two Booleans.""")],
         examples=[Ex("Both arrive together", "In Peterson's algorithm both processes set their flags. P0 sets turn = 1, then P1 sets turn = 0. Who enters first?", ["After both writes turn = 0.", "P0 tests flag[1] && turn == 1: turn is 0, so P0 passes; P1 tests turn == 0 and waits."], "**P0**", verify=lambda: "P0"),
             Ex("Swap two lines", "If P0 executes `turn = 1; flag[0] = true;` (swapped), can mutual exclusion fail?", ["P0 sets turn = 1. P1 sets flag[1] = true, turn = 0 and tests flag[0] (still false): enters.", "P0 then sets flag[0] = true, tests flag[1] && turn == 1: turn is 0, so it also enters."], "**Yes**", verify=lambda: "Yes"),
             Ex("Shared state size", "How many shared variables (counting each array element) does Peterson's algorithm need?", ["flag[0], flag[1].", "turn."], "**3**", verify=lambda: "%d" % (2 + 1))],
         traps=[("Peterson's works for n processes unchanged", "It is for two processes; use the bakery algorithm or a filter lock for n."),
                ("Order of the first two statements is irrelevant", "Setting turn before the flag breaks mutual exclusion."),
                ("It works on every real CPU as written", "Modern processors reorder memory operations; barriers or atomics are required.")],
         quick=[("Peterson's algorithm satisfies", ["mutual exclusion, progress and bounded waiting", "mutual exclusion only", "progress only", "bounded waiting only"], 0, "All three."),
                ("In Peterson's, a process waits while", ["other's flag is true and turn is the other's", "turn is its own", "its flag is false", "the other is in the remainder section"], 0, "Both parts must hold."),
                ("Peterson's algorithm uses", ["a flag array and a turn variable", "a semaphore", "test-and-set", "interrupts"], 0, "Pure software."),
                ("For n processes the classic software solution is", ["Lamport's bakery algorithm", "Peterson with one flag", "strict alternation", "a single lock variable"], 0, "Ticket numbers decide order.")],
         summary=["Peterson's: set flag[i] = true, then turn = j, wait while flag[j] and turn == j.", "Satisfies mutual exclusion, progress and bounded waiting for two processes.", "Needs memory ordering guarantees; real CPUs need barriers.", "Dekker's algorithm was the first correct software solution.", "Bakery algorithm generalises to n processes."],
         subs=["Peterson & Dekker"], weight=4)

# =============================================================================================== Chapter 18
A.chapter("Hardware Support & Locks")

A.lesson("os-hw", "Atomic instructions: test-and-set, swap, compare-and-swap",
         key="Hardware provides instructions that read and modify a memory word as one indivisible step. Test-and-set returns the old value and sets the word to true. Compare-and-swap writes a new value only if the word equals an expected one. Locks built on them give mutual exclusion on multiprocessors, but a naive spinning lock may starve a process.",
         analogy=("🔑", "Grabbing the only key", "The key hangs on one hook. Taking it and leaving a note happen in one motion that nobody can interrupt; whoever already holds it sees the note and walks away."),
         defs=[("Test-and-set", "An atomic instruction that returns the current value of a memory word and sets the word to true."),
               ("Compare-and-swap (CAS)", "An atomic instruction that sets a word to a new value only if it currently equals an expected value, returning the old value."),
               ("Atomic swap (exchange)", "An atomic instruction that exchanges the contents of a register and a memory word.")],
         parts=[dict(h="The instructions", md="""```
boolean test_and_set(boolean *t) { boolean r = *t; *t = true; return r; }
int compare_and_swap(int *v, int exp, int nw) { int r = *v; if (*v == exp) *v = nw; return r; }
```
(each body executes atomically). **Lock with test-and-set:**

```
while (test_and_set(&lock));   // spin until it returns false
    CS
lock = false;
```
This guarantees **mutual exclusion** and **progress**, but **not bounded waiting**: a process leaving and re-entering quickly can win the race every time while another spins forever."""),
                 dict(h="Bounded-waiting lock", md="""To get bounded waiting, the exiting process scans the array `waiting[]` in cyclic order starting after itself and passes the lock to the first waiting process; only if none waits does it set lock = false. The entry code spins on `waiting[i] && key` where key comes from test_and_set. Then any waiting process enters within *n* − 1 turns, i.e. **bounded waiting** with n processes. The CAS-based version is the same with `compare_and_swap(&lock, 0, 1)` replacing test_and_set."""),
                 dict(h="Using atomics in practice", md="""Atomic instructions also implement **lock-free** updates: a counter increment is `do { old = x; } while (CAS(&x, old, old+1) != old);` (retry until no one interfered). The weakness is the **ABA problem**: a value changes A → B → A and CAS cannot tell. Atomic variables, `fetch_and_add`, and memory barriers are the basis of the language-level atomics. Spin locks waste CPU if held long, so they are used only for very short critical sections or when waiting costs less than a context switch.""")],
         examples=[Ex("Trace test-and-set", "lock = false initially. P0 calls test_and_set, then P1. What do they get, and who enters?", ["P0 receives false (old value) and sets lock = true: enters.", "P1 receives true: keeps spinning."], "P0 gets **false** and enters; P1 gets **true**", verify=lambda: "P0 gets false and enters; P1 gets true"),
             Ex("CAS retry", "x = 5. Thread A reads old = 5, then thread B changes x to 6. A executes CAS(&x, 5, 6). Does the CAS succeed? What does A do?", ["x is now 6, not 5 (the expected value), so CAS fails.", "A re-reads and retries with the new old value."], "**Fails**; A retries", verify=lambda: "Fails; A retries"),
             Ex("Bounded waiting bound", "With 6 processes and the bounded-waiting test-and-set lock, what is the maximum number of times others can enter before a waiting process enters?", ["The exit scan is cyclic, so each other process can enter at most once.", "That is 6 − 1."], "**5**", verify=lambda: "%d" % (6 - 1))],
         traps=[("Test-and-set locks guarantee bounded waiting", "The simple spinlock gives mutual exclusion and progress only."),
                ("CAS always succeeds eventually for each thread", "Lock-free means some thread succeeds; an individual thread may retry indefinitely."),
                ("Atomic means the instruction is fast", "Atomic means indivisible; it may be slow and cause cache-line contention.")],
         quick=[("test_and_set returns", ["the old value of the variable", "the new value", "always true", "always false"], 0, "It reads, then sets."),
                ("The simple test-and-set lock does NOT guarantee", ["bounded waiting", "mutual exclusion", "progress", "atomicity"], 0, "A fast process can keep winning."),
                ("CAS writes the new value only if", ["the current value equals the expected value", "the new value is larger", "the lock is free", "interrupts are off"], 0, "Compare, then swap."),
                ("The ABA problem is a weakness of", ["compare-and-swap", "semaphores", "Peterson", "paging"], 0, "A value returning to A hides intermediate changes.")],
         summary=["Atomic instructions (test-and-set, swap, CAS) read-modify-write in one step.", "Test-and-set returns the old value and sets the word to true.", "A simple spinlock gives mutual exclusion and progress, not bounded waiting.", "A cyclic hand-off scan gives bounded waiting (n − 1).", "CAS enables lock-free updates; ABA is its classic hazard."],
         subs=["Atomic instructions"], weight=4)

A.lesson("os-mutex", "Mutex locks and spinlocks",
         key="A mutex lock is a binary lock with acquire() and release(). A spinlock busy-waits and is efficient only for very short critical sections on multiprocessors; a sleeping mutex blocks the waiting thread and wakes it on release. Blocking costs two context switches, so spinning wins when the lock is held for less than that.",
         analogy=("📞", "Redial or leave a message", "Redialling a busy line (spin) is good if the call will end in seconds. For a long call, leave a message and wait to be called back (sleep)."),
         defs=[("Mutex lock", "A lock that provides mutual exclusion through acquire() before and release() after the critical section; only the holder may release it."),
               ("Spinlock", "A lock whose waiters repeatedly test it in a loop (busy waiting) until it becomes available."),
               ("Priority inheritance", "A rule that temporarily raises a lock holder's priority to that of the highest-priority waiter.")],
         parts=[dict(h="Mutex versus spinlock", md="""| | Spinlock | Sleeping mutex |
|---|---|---|
| Waiting | busy loop, CPU wasted | thread blocked, CPU used by others |
| Cost per contended wait | none to start | two context switches |
| Good when | critical section shorter than a context switch; multiprocessor | long or unknown hold times |
| Single CPU | useless (the holder cannot run while the spinner spins) | works |
| Can be used in interrupt handlers | yes | no (cannot sleep) |

A common compromise is the **adaptive mutex**: spin if the holder is running on another CPU, sleep otherwise."""),
                 dict(h="Properties and pitfalls", md="""A mutex has an **owner**: only the thread that acquired it may release. Pitfalls: **forgetting to release** (every other thread blocks), **double acquire** by the same thread (self-deadlock unless the mutex is *recursive*), **lock ordering** (two threads taking locks A and B in opposite order can deadlock), and **priority inversion** (solved by priority inheritance). Lock **granularity** is a trade-off: a coarse lock is simple but serialises the program; fine locks give parallelism but raise the risk of bugs."""),
                 dict(h="Spinning cost arithmetic", md="""If a context switch costs *s* and the lock will be held for *h*, a spinner wastes *h* of CPU while a sleeper wastes about 2*s*. **Spin if *h* < 2*s*** (on average). With *s* = 5 µs and a hold time of 4 µs, spinning is cheaper (4 < 10). With several waiters, spinning wastes *h* for each waiting CPU; a **test-and-test-and-set** loop spins on a local cached copy to avoid flooding the bus with atomic operations.""")],
         examples=[Ex("Spin or sleep?", "A context switch costs 8 µs. A lock is held for 12 µs on average. Should a waiter spin or sleep?", ["Sleeping costs about 2 × 8 = 16 µs of overhead.", "Spinning costs 12 µs, which is less."], "**Spin** (12 µs < 16 µs)", verify=lambda: "Spin (%d µs < %d µs)" % (12, 2 * 8) if 12 < 16 else "Sleep"),
             Ex("Single CPU", "Why is a spinlock useless on a single-CPU system without preemption of the holder?", ["The spinner occupies the only CPU.", "The lock holder cannot run to release the lock until the spinner is preempted."], "The **holder cannot run** while the spinner spins", verify=lambda: "The holder cannot run while the spinner spins"),
             Ex("Self-deadlock", "A thread calls acquire(m) twice with a non-recursive mutex. What happens?", ["The second acquire waits for the lock the same thread already holds.", "Nobody can release it."], "**Deadlock** (self-deadlock)", verify=lambda: "Deadlock (self-deadlock)")],
         traps=[("Spinlocks are always bad", "They are best for very short critical sections on multiprocessors."),
                ("Any thread may release a mutex", "Only the owner releases a mutex (a semaphore has no owner)."),
                ("Locks guarantee fairness", "A plain lock gives no order; starvation is possible without queueing.")],
         quick=[("A spinlock is appropriate when", ["the critical section is very short", "the lock is held for seconds", "there is one CPU", "I/O is performed inside"], 0, "Waiting is shorter than a context switch."),
                ("Only the thread that locked a mutex may", ["unlock it", "read it", "destroy the process", "change priority"], 0, "A mutex has an owner."),
                ("Acquiring locks A, B in opposite orders in two threads can cause", ["deadlock", "starvation only", "thrashing", "no problem"], 0, "A circular wait."),
                ("Spinning wastes", ["CPU cycles", "memory", "disk", "nothing"], 0, "Busy waiting.")],
         summary=["Mutex: acquire/release, owned by the holder.", "Spinlock busy-waits; good for short holds on multiprocessors; useless on one CPU.", "Sleeping mutex costs about two context switches.", "Spin if hold time < context-switch cost.", "Beware of forgetting to release, double acquire and lock-order deadlocks."],
         subs=["Mutex & spinlocks"], weight=3)

# =============================================================================================== Chapter 19
A.chapter("Semaphores")

A.lesson("os-sem", "Semaphores: wait, signal and the counting rule",
         key="A semaphore is an integer variable accessed only through the atomic operations wait (P) and signal (V). Wait decrements the value and blocks if the result is negative; signal increments it and wakes a waiter if the value is not positive. A binary semaphore gives mutual exclusion; a counting semaphore controls access to n identical resources.",
         analogy=("🎟️", "Tickets at a car park", "The counter shows free spaces. A car takes a ticket (wait) if there is a space, otherwise queues. Leaving returns a ticket (signal) and lets the first queued car in."),
         defs=[("Semaphore", "A shared integer accessed only through the atomic operations wait(P) and signal(V), used to control access to shared resources and to synchronise processes."),
               ("Binary semaphore", "A semaphore whose value is restricted to 0 or 1, used as a mutual-exclusion lock."),
               ("Counting semaphore", "A semaphore whose value ranges over the non-negative integers, initialised to the number of available resource units.")],
         parts=[dict(h="Definition with blocking", md="""```
wait(S):   S.value--;  if (S.value < 0) { add process to S.list; block(); }
signal(S): S.value++;  if (S.value <= 0) { remove a process P from S.list; wakeup(P); }
```
In this implementation **a negative value equals the number of blocked processes**. With the classic busy-waiting definition (`while (S <= 0); S--;`) the value never goes negative. Both are atomic. Initial value rules:

- **mutual exclusion:** S = 1 (wait before, signal after the CS);
- **resource pool of n units:** S = n;
- **ordering/signalling:** S = 0 (the waiter blocks until the other signals)."""),
                 dict(h="Counting rule for questions", md="""A semaphore starting at *s* after *W* wait operations and *G* signal operations (none blocked beyond the count) has value ***s* − *W* + *G***. If this is negative, |value| processes are blocked. At most *s* processes can be past a wait with no matching signal: for example a semaphore initialised to 3 lets 3 processes into the section simultaneously; the 4th blocks. For **binary** semaphores signalling twice leaves the value 1 (it saturates), a source of lost wake-ups, whereas counting semaphores remember every signal."""),
                 dict(h="Pitfalls", md="""Semaphores have no owner, so any process may signal, which makes errors easy: **wait(S) … wait(S)** (self-block), **signal … wait** (reversed, no mutual exclusion), omitting one of them, or taking two semaphores in inconsistent orders (deadlock). They are also too low level to read; **monitors** structure the same ideas. Semaphores implemented with blocking avoid busy waiting, but the wait/signal bodies themselves need atomicity (interrupts disabled or a spinlock).""")],
         examples=[Ex("Counting the value", "A semaphore S is initialised to 3. Eight wait operations and two signal operations are executed (all complete in the order given). What is the final value and how many processes are blocked?", ["Value = 3 − 8 + 2 = −3.", "The magnitude is the number of blocked processes."], "Value **−3**, **3** blocked", verify=lambda: "Value %d, %d blocked" % (3 - 8 + 2, abs(3 - 8 + 2))),
             Ex("Initial value for ordering", "P2's statement B must execute after P1's statement A. Which initial value of S makes `P1: A; signal(S)` and `P2: wait(S); B` correct?", ["P2 must block until P1 signals.", "That requires S = 0."], "**0**", verify=lambda: "0"),
             Ex("Reversed order", "Mutual exclusion with S = 1: P uses `signal(S); CS; wait(S);` (reversed). What goes wrong?", ["signal makes S = 2 first, so two processes can pass.", "The wait afterwards cannot restore exclusion."], "**Mutual exclusion is lost**", verify=lambda: "Mutual exclusion is lost")],
         traps=[("A semaphore value never goes negative", "In the blocking definition a negative value counts the blocked processes."),
                ("Any semaphore initial value works for a mutex", "Mutual exclusion needs S = 1."),
                ("A semaphore has an owner", "Any process can signal; that flexibility is also a source of bugs.")],
         quick=[("A binary semaphore is initialised to", ["1 for a mutex", "0 for a mutex", "−1", "any value"], 0, "One process may enter."),
                ("Value after S=2, five waits, one signal", ["−2", "−3", "2", "−4"], 0, "2 − 5 + 1 = −2."),
                ("Signal increments S, and wakes a process if", ["S ≤ 0 after the increment", "S > 0", "S = 1", "always"], 0, "Someone was blocked."),
                ("Counting semaphore with initial value n is used for", ["n identical resources", "ordering of two events only", "disk scheduling", "memory paging"], 0, "n units of a resource.")],
         summary=["wait(P): decrement, block if negative. signal(V): increment, wake one if value ≤ 0.", "Mutex: S = 1; ordering: S = 0; n resources: S = n.", "Value = s − W + G; negative value = number of blocked processes.", "Binary semaphores saturate at 1; counting ones remember every signal.", "Misordering of waits/signals causes lost exclusion or deadlock."],
         subs=["Semaphore basics"], weight=5)

A.lesson("os-sem-use", "Solving problems with semaphores",
         key="Semaphore questions ask what outputs are possible, how many processes can be in a section, whether the code can deadlock, or how to order operations. The method is to assign each semaphore a meaning, trace the counter and blocked processes, and use ordering semaphores initialised to 0 to force sequences.",
         analogy=("🚦", "Traffic lights as counters", "Each light is a small counter: green lets one car through and decrements; red means wait. Chaining lights in the right order produces any desired sequence of cars."),
         defs=[("Ordering semaphore", "A semaphore initialised to 0 so that one process blocks at wait until another executes signal."),
               ("Mutual exclusion semaphore", "A semaphore initialised to 1 that surrounds a critical section with wait and signal.")],
         parts=[dict(h="Forcing an output sequence", md="""To print in a given order, give each *edge* A → B its own semaphore initialised to 0: A ends with signal(S), B starts with wait(S). For the sequence `ABCABC...` with three processes use S_A = 1, S_B = 0, S_C = 0 with process A: `wait(S_A); print A; signal(S_B)`, B: `wait(S_B); print B; signal(S_C)`, C: `wait(S_C); print C; signal(S_A)`. For each process executing *k* iterations the output has exactly *k* copies of its letter. If the initial values are wrong the processes either deadlock immediately or interleave in other ways."""),
                 dict(h="Counting how many can be inside", md="""With a mutex semaphore S = 1, one process is inside. With S = *n*, up to *n* processes pass wait before any signal. If a process executes `wait(S); wait(S)` with S = 1, it blocks itself (deadlock). **Two semaphores with opposing orders** (`wait(A); wait(B)` in one process and `wait(B); wait(A)` in the other) can deadlock; the same order in both cannot. **Barrier** with *n* processes: a counter protected by a mutex plus a turnstile semaphore initialised to 0 released *n* − 1 times by the last arrival."""),
                 dict(h="Checklist for exam problems", md="""1. Write the initial value of every semaphore.
2. Decide which wait is first; **trace** until every process is blocked or finished.
3. To test deadlock look for a state where each live process is blocked at a wait whose semaphore is 0.
4. For sets of possible outputs, enumerate the legal interleavings: a process runs until it blocks, but the scheduler may switch anywhere.
5. Count the *signals available*: a process can only pass the *k*-th wait if enough signals have been issued.""")],
         examples=[Ex("Printing order", "Processes: P1 `wait(A); print 1; signal(B)`, P2 `wait(B); print 2; signal(A)` with A = 1, B = 0, each in an infinite loop. What does the output look like?", ["P1 prints 1 and signals B; P2 prints 2 and signals A.", "They alternate strictly."], "**1 2 1 2 1 2 …**", verify=lambda: "1 2 1 2 1 2 …"),
             Ex("Deadlock?", "S1 = 1, S2 = 1. P: `wait(S1); wait(S2); CS; signal(S2); signal(S1)`. Q: `wait(S2); wait(S1); CS; signal(S1); signal(S2)`. Can they deadlock?", ["P takes S1, Q takes S2 (interleaved).", "P waits for S2 and Q waits for S1: circular wait."], "**Yes**", verify=lambda: "Yes"),
             Ex("Final output count", "Three semaphores S = 1, T = 0, U = 0; P1: `wait(S); print A; signal(T)`, P2: `wait(T); print B; signal(U)`, P3: `wait(U); print C; signal(S)`, each looped twice. How many letters print and in what order?", ["Each loop of the cycle prints A, B, C.", "Two loops give six letters."], "**6**: A B C A B C", verify=lambda: "6: A B C A B C")],
         traps=[("Initial value 1 for every ordering semaphore", "An ordering semaphore must start at 0, otherwise the second process does not wait."),
                ("Consistent order of waits is unimportant", "The same acquisition order in all processes prevents this deadlock."),
                ("signal may be omitted on the last iteration", "A missing signal leaves other processes blocked forever.")],
         quick=[("To force P2's step after P1's step, use a semaphore initialised to", ["0", "1", "2", "−1"], 0, "P2 must block first."),
                ("Opposite order of two semaphores in two processes may cause", ["deadlock", "starvation only", "livelock", "nothing"], 0, "Circular wait."),
                ("A semaphore initialised to 3 allows at most", ["3 processes in the section", "1 process", "6 processes", "2 processes"], 0, "Three waits pass."),
                ("A process does wait(S), wait(S) with S = 1", ["blocks itself forever", "continues", "decrements to 1", "frees S"], 0, "The second wait sees 0.")],
         summary=["Ordering: give each A → B edge a semaphore initialised to 0.", "Mutex: S = 1; k units: S = k.", "Opposite acquisition orders can deadlock; use a global order.", "To test for deadlock, trace until all live processes are blocked at wait on 0.", "Barriers combine a counter, a mutex and a turnstile semaphore."],
         subs=["Semaphore problems"], weight=5)

# =============================================================================================== Chapter 20
A.chapter("Monitors & Classical Problems")

A.lesson("os-monitor", "Monitors and condition variables",
         key="A monitor is a language construct that bundles shared data with the procedures that access it, and guarantees that only one process is active inside at a time. Condition variables, with wait and signal, let a process sleep inside the monitor until a condition holds, releasing the monitor while it waits.",
         analogy=("🏨", "A hotel front desk", "Only one guest is served at the desk at a time. If a guest finds the room not ready, they step aside to the lounge (wait on a condition), freeing the desk, and are called back when it is ready (signal)."),
         defs=[("Monitor", "A synchronisation construct that encapsulates shared data and procedures and allows only one process to be active inside it at a time."),
               ("Condition variable", "A queue of processes waiting inside a monitor, manipulated by wait and signal, with no stored count."),
               ("Hoare semantics", "A monitor rule in which the signaller yields to the awakened process immediately."),
               ("Mesa semantics", "A monitor rule in which the signalled process only becomes ready and the signaller continues, so the condition must be rechecked in a loop.")],
         parts=[dict(h="Structure", md="""```
monitor BoundedBuffer {
    int count = 0; condition notFull, notEmpty;
    void put(item) { while (count == N) notFull.wait();
                     insert(item); count++; notEmpty.signal(); }
    item get()     { while (count == 0) notEmpty.wait();
                     x = remove(); count--; notFull.signal(); return x; }
}
```
Mutual exclusion on the monitor's procedures is automatic. **x.wait()** suspends the caller and **releases the monitor**; **x.signal()** resumes one waiting process (does nothing if none waits). Unlike a semaphore, a condition variable has **no memory**: a signal with no waiter is lost."""),
                 dict(h="Semantics: Hoare versus Mesa", md="""When P signals and Q was waiting, who runs? **Hoare:** Q runs immediately, P waits until Q leaves (or waits). The condition is guaranteed true when Q resumes, so `if` suffices. **Mesa** (used by Java, Pthreads): P continues; Q becomes ready and may find the condition false again by the time it runs, so Q must use `while (!cond) wait();`. Always write the `while` loop, which is correct in both. Java's `wait()/notify()` and Pthreads' `pthread_cond_wait` implement Mesa semantics (with a mutex)."""),
                 dict(h="Monitors versus semaphores", md="""| | Semaphore | Monitor |
|---|---|---|
| Mutual exclusion | programmer's wait/signal | automatic |
| Memory of signals | yes (counter) | no (lost if nobody waits) |
| Level | low, error-prone | structured, language support |
| Waiting inside critical section | awkward | wait releases the monitor |

Any monitor can be built from semaphores (a mutex, plus a semaphore per condition and a counter) and the reverse. Monitors reduce but do not remove deadlock (nested monitor calls hold the outer monitor while waiting).""")],
         examples=[Ex("Lost signal", "A monitor procedure calls x.signal() when no process waits on x. Later a process calls x.wait(). What happens?", ["A condition variable has no stored count.", "The earlier signal had no effect, so the waiter blocks."], "The waiter **blocks** (the signal was lost)", verify=lambda: "The waiter blocks (the signal was lost)"),
             Ex("if or while", "Under Mesa semantics why must a consumer use `while (count == 0) wait();` instead of `if`?", ["After being signalled it only becomes ready.", "Another consumer may have taken the item before it runs, so it must recheck."], "The **condition may be false again** when it resumes", verify=lambda: "The condition may be false again when it resumes"),
             Ex("Active processes", "At most how many processes can be active inside one monitor (not counting those waiting on conditions)?", ["The monitor enforces mutual exclusion on its procedures.", "Only one is active."], "**1**", verify=lambda: "1")],
         traps=[("A condition variable counts signals", "It has no counter; a signal with no waiters is lost."),
                ("wait() keeps the monitor locked", "wait() releases the monitor so another process can enter."),
                ("if is enough everywhere", "It is enough only under Hoare semantics; with Mesa, use a while loop.")],
         quick=[("Condition variables are used", ["inside monitors", "only for disk I/O", "instead of processes", "for paging"], 0, "Together with the monitor lock."),
                ("x.signal() with no waiting process", ["has no effect", "is remembered", "blocks the caller", "causes deadlock"], 0, "Unlike semaphores."),
                ("Mesa semantics requires", ["rechecking the condition in a while loop", "a binary semaphore", "no signal", "disabling interrupts"], 0, "The condition may change before resuming."),
                ("Mutual exclusion inside a monitor is", ["automatic", "programmer-implemented", "absent", "optional"], 0, "One active process.")],
         summary=["A monitor allows one active process at a time; the compiler enforces it.", "Condition variables: wait releases the monitor; signal wakes one waiter.", "Signals are not remembered if no process waits.", "Hoare: signaller yields. Mesa: signaller continues; use while loops.", "Monitors and semaphores can each implement the other."],
         subs=["Monitors"], weight=3)

A.lesson("os-classic", "Classical problems: producer–consumer, readers–writers, dining philosophers",
         key="Three problems model most synchronisation issues. Bounded buffer: producers and consumers share N slots, needing mutex, empty = N and full = 0 semaphores. Readers–writers: many readers or one writer, with a choice of priority. Dining philosophers: five philosophers need two chopsticks each, and a naive solution deadlocks.",
         analogy=("🍜", "Restaurant scenarios", "A conveyor belt with N plates (bounded buffer), a library where many may read but only one may edit (readers–writers), and philosophers sharing chopsticks (dining philosophers)."),
         defs=[("Bounded buffer problem", "Producers insert items into a buffer of fixed size N and consumers remove them, without overflow, underflow or interference."),
               ("Readers–writers problem", "Any number of readers may access shared data together, but a writer needs exclusive access."),
               ("Dining philosophers problem", "N philosophers alternate between thinking and eating and need both adjacent chopsticks to eat.")],
         parts=[dict(h="Bounded buffer", md="""```
semaphore mutex = 1, empty = N, full = 0;
Producer: wait(empty); wait(mutex); insert; signal(mutex); signal(full);
Consumer: wait(full);  wait(mutex); remove; signal(mutex); signal(empty);
```
`empty` counts free slots, `full` counts filled ones, `mutex` protects the buffer. **Order matters:** doing `wait(mutex)` before `wait(empty)` can deadlock (a producer holds the mutex while waiting for an empty slot the consumer cannot free). Without the semaphores, a shared `count` has the race of lesson 1."""),
                 dict(h="Readers–writers", md="""```
semaphore rw = 1, mutex = 1; int readcount = 0;
Writer: wait(rw); write; signal(rw);
Reader: wait(mutex); readcount++; if (readcount == 1) wait(rw); signal(mutex);
        read;
        wait(mutex); readcount--; if (readcount == 0) signal(rw); signal(mutex);
```
This is the **first readers–writers (reader preference)** solution: the first reader locks out writers and the last unlocks them. **Writers can starve** while readers keep arriving. The second problem (writer preference) can starve readers. A fair version queues requests in arrival order."""),
                 dict(h="Dining philosophers", md="""Naive: `wait(chopstick[i]); wait(chopstick[(i+1)%5]); eat; signal both;` Deadlock when all five pick up their left chopstick at once (circular wait). Remedies:

- allow at most **N − 1 = 4** philosophers at the table (semaphore initialised to 4);
- pick up both chopsticks **atomically** (inside a mutex or monitor);
- **asymmetric**: odd philosophers take left first, even take right first;
- **resource ordering**: always take the lower-numbered chopstick first.
These break hold-and-wait or circular wait. Avoiding starvation needs extra fairness.""")],
         examples=[Ex("Initial values", "A bounded buffer holds 8 items. Give the initial values of mutex, empty and full.", ["empty counts free slots: 8.", "full counts filled slots: 0; mutex = 1."], "mutex **1**, empty **8**, full **0**", verify=lambda: "mutex 1, empty %d, full %d" % (8, 0)),
             Ex("Deadlock in the buffer", "A producer executes `wait(mutex); wait(empty);` with the buffer full. What happens to the consumer?", ["The producer holds the mutex while blocked on empty.", "The consumer's wait(mutex) blocks forever."], "**Deadlock**", verify=lambda: "Deadlock"),
             Ex("Philosophers limit", "With 6 philosophers and the 'limit the number at the table' rule, what is the largest number allowed at the table without deadlock risk?", ["Allow at most N − 1 so at least one can get two chopsticks.", "6 − 1."], "**5**", verify=lambda: "%d" % (6 - 1))],
         traps=[("Swapping wait(mutex) and wait(empty) is harmless", "It can deadlock with a full buffer."),
                ("Readers–writers (reader preference) is starvation-free", "Writers can starve while readers keep arriving."),
                ("Five philosophers need five extra semaphores to avoid deadlock", "Limiting to four at the table or ordering resources avoids it.")],
         quick=[("In the bounded-buffer solution, `empty` is initialised to", ["N", "0", "1", "N − 1"], 0, "All slots free at the start."),
                ("In the first readers–writers solution, starvation threatens", ["writers", "readers", "no one", "the mutex"], 0, "Readers keep entering."),
                ("A naive dining-philosophers solution can", ["deadlock", "never block", "run faster", "starve nobody"], 0, "All take the left chopstick."),
                ("Which breaks circular wait for philosophers?", ["numbering chopsticks and taking the lower first", "adding more philosophers", "removing the mutex", "longer thinking"], 0, "Resource ordering.")],
         summary=["Bounded buffer: mutex = 1, empty = N, full = 0; wait on empty/full before mutex.", "Readers–writers: first reader locks, last reader unlocks; reader preference can starve writers.", "Dining philosophers: naive left-then-right deadlocks.", "Remedies: at most N−1 at the table, atomic pick-up, asymmetric or ordered pick-up.", "Each remedy breaks one of the deadlock conditions."],
         subs=["Classical problems"], weight=5)

A.lesson("os-live", "Deadlock, starvation, livelock and priority inversion",
         key="Four distinct liveness failures are often confused. Deadlock: processes wait for each other forever and none can run. Starvation: one process waits indefinitely while others progress. Livelock: processes keep changing state in response to each other but make no progress. Priority inversion: a high-priority process waits for a low-priority one.",
         analogy=("🚶", "Corridor encounters", "Two people block each other and neither moves (deadlock). One person is always waved behind (starvation). Both step aside the same way again and again (livelock)."),
         defs=[("Deadlock", "A state in which every process in a set waits for an event that only another process in the set can cause."),
               ("Starvation", "The indefinite postponement of a process although the system as a whole keeps making progress."),
               ("Livelock", "A state in which processes keep running and changing state in response to each other but never make useful progress.")],
         parts=[dict(h="Distinguishing the four", md="""| | Deadlock | Starvation | Livelock | Priority inversion |
|---|---|---|---|---|
| Are the processes running? | blocked | blocked or ready, never chosen | running (spinning/retrying) | high priority blocked |
| Does the system progress? | affected processes: no | yes, for others | no useful work | yes, but delayed |
| Typical cause | circular wait on locks | unfair scheduling or lock policy | symmetric retry with no randomness | lock held by low-priority task |
| Cure | order locks, avoid, detect | aging, fair queues | random back-off | priority inheritance |
Every deadlocked process is also starved, but a starving process need not be in a deadlock."""),
                 dict(h="Examples in code", md="""**Deadlock:** two threads lock A then B and B then A. **Starvation:** a reader-preference lock where readers keep arriving; a simple TAS spinlock. **Livelock:** two processes each *try* a lock, fail, release everything and retry at the same moment, forever; Ethernet fixes this with **random exponential back-off**. **Priority inversion:** Mars Pathfinder (1997) kept resetting until priority inheritance was enabled on its mutex."""),
                 dict(h="Reasoning questions", md="""To decide which failure occurs, ask: (1) is anyone **runnable**? If all are blocked and cyclic: deadlock. (2) Is somebody being **bypassed** while others complete? Starvation. (3) Is the CPU busy but no real work done? Livelock. Remember that **spinning with the test-and-set lock** and a spinning thread waiting for a lock held by a preempted lower-priority thread are not deadlock: the holder will eventually run. Deadlock requires a **cycle**; without a cycle a waiting chain ends and resolves.""")],
         examples=[Ex("Name the failure", "Two threads each try to lock A, then B. When the second lock is busy, a thread releases the first lock and immediately retries. Both repeat forever, never succeeding. Name the failure.", ["Both threads are running and changing state.", "No progress is made, but nobody is blocked."], "**Livelock**", verify=lambda: "Livelock"),
             Ex("Name the failure (2)", "A low-priority thread holds a mutex and is preempted by a medium-priority thread. A high-priority thread waits for the mutex. Name the failure.", ["The high-priority thread effectively waits for the medium one.", "This is the classic inversion."], "**Priority inversion**", verify=lambda: "Priority inversion"),
             Ex("Starvation or deadlock", "In a system with SJF scheduling, a long job never gets the CPU because short jobs keep arriving. Which?", ["Other jobs complete normally.", "Only the long job waits forever."], "**Starvation**", verify=lambda: "Starvation")],
         traps=[("Starvation implies deadlock", "A starved process can wait while the system progresses; no cycle is needed."),
                ("Livelock means blocked", "Livelocked processes are running, not blocked."),
                ("Spinlock waiting is deadlock", "A spinner waits for a holder who will release; deadlock needs a cycle.")],
         quick=[("Processes continuously change state but make no progress", ["livelock", "deadlock", "starvation", "thrashing"], 0, "They are active, not blocked."),
                ("Aging is a cure for", ["starvation", "deadlock", "livelock", "inversion"], 0, "It raises waiting priority."),
                ("Random back-off is used against", ["livelock", "deadlock", "inversion", "paging"], 0, "It breaks the symmetry."),
                ("Deadlock requires", ["a cycle of waiting processes", "a priority scheduler", "preemptive scheduling", "more than 4 CPUs"], 0, "Circular wait.")],
         summary=["Deadlock: circular wait, all blocked. Starvation: one process indefinitely bypassed.", "Livelock: running but no progress; cured by randomisation.", "Priority inversion: high waits for low; cured by priority inheritance.", "Deadlocked processes are starved, but not vice versa.", "Cures: lock ordering (deadlock), aging (starvation), back-off (livelock)."],
         subs=["Liveness failures"], weight=3)
