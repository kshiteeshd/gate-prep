"""Operating Systems · Module 2: Process Management & Threads (chapters 6-10)."""
from content import oslib as O
from learn import Ex
from learn.author import Author

A = Author("OS")
A.section("Module 2 · Process Management & Threads")

# =============================================================================================== Chapter 6
A.chapter("Process Concept & States")

A.lesson("os-proc", "Program, process and the PCB",
         key="A program is a passive file of instructions; a process is a program in execution, with a program counter, registers, a stack, data and open resources. The kernel tracks each process in a process control block (PCB), which is everything it needs to stop the process and later resume it exactly where it was.",
         analogy=("🍳", "Recipe and cooking", "A recipe (program) sits in a book and does nothing. Cooking it (process) needs a kitchen, ingredients, a place in the steps and a timer. Two cooks can cook the same recipe at once: two processes of one program."),
         defs=[("Process", "A program in execution, together with its current activity: program counter, registers, stack, data section and allocated resources."),
               ("Process control block (PCB)", "The kernel data structure that stores all the information about one process; also called the task control block."),
               ("Process image", "The memory contents of a process: its code (text), data, heap and stack."),
               ("Process identifier (PID)", "A unique number the kernel assigns to each process.")],
         parts=[dict(h="Program versus process", md="""A **program** is passive: a file on disk. A **process** is active: it has a state, a position (program counter) and resources. The same program can run as several processes (many users running the same editor); each has its own PCB, stack and data, but they can share the read-only code pages.

A process in memory has four regions:

| Region | Contents | Grows? |
|---|---|---|
| Text | machine code (read-only, shareable) | no |
| Data | global and static variables | fixed |
| Heap | dynamic memory (`malloc`) | upward |
| Stack | function frames, local variables, return addresses | downward |"""),
                 dict(h="What the PCB holds", md="""The PCB is created when the process is created and deleted when it terminates. Typical fields:

- **identity:** PID, parent PID, user and group ids;
- **state:** new, ready, running, waiting, terminated;
- **CPU context:** program counter, stack pointer, general registers, status flags (saved at a context switch);
- **scheduling information:** priority, queue pointers, accounting (CPU time used);
- **memory management information:** base/limit registers or page-table pointer;
- **I/O and file information:** open-file table, devices allocated.

The kernel keeps all PCBs in a **process table**. The size of the PCB matters for context-switch cost, since the register part is copied on every switch."""),
                 dict(h="Process image and address space", md="""Because each process has its own **address space**, one process cannot read another's data unless the OS arranges sharing. The **stack frame** of a function call holds parameters, the return address and locals; recursion depth is limited by the stack size. The heap grows when the program asks for memory, and the OS maps new pages for it on demand. In questions, remember that **local variables live on the stack, `malloc` memory on the heap, globals in the data section, and the code in text**.""")],
         examples=[Ex("Where does it live?", "A C program has: a global `int g`, a local `int x` in main, a block from `malloc(100)`, and the machine code of main. Name the region of each.", ["Globals sit in the data section; locals on the stack.", "malloc returns heap memory; code is in the text segment."], "g: **data**; x: **stack**; malloc block: **heap**; main: **text**", verify=lambda: "g: data; x: stack; malloc block: heap; main: text"),
             Ex("Same program, how many processes?", "Three users each start the same text editor. How many processes and how many programs are there?", ["One program file on disk.", "Each execution is its own process with its own PCB."], "**1 program, 3 processes**", verify=lambda: "%d program, %d processes" % (1, 3)),
             Ex("PCB or not?", "Which of these is stored in the PCB: (1) the program counter, (2) the process's heap data, (3) the process state, (4) the open-file table? Give the numbers.", ["The PCB keeps the CPU context, state and resource tables.", "The heap contents belong to the address space, not to the PCB."], "**1, 3 and 4**", verify=lambda: "1, 3 and 4")],
         traps=[("Process equals program", "A program is a file; a process is its running instance. One program can have many processes."),
                ("PCB holds the process's data", "It holds control information (state, registers, pointers); the data lives in the address space."),
                ("The stack and heap grow in the same direction", "Conventionally the stack grows downward and the heap upward, toward each other.")],
         quick=[("The PCB of a process is created", ["when the process is created", "at boot", "when it terminates", "only for system processes"], 0, "Each process has its PCB from creation to termination."),
                ("Local variables are stored in the", ["stack", "heap", "text", "PCB"], 0, "They live in the stack frame."),
                ("Which is NOT stored in the PCB?", ["the program's source file", "the program counter", "the process state", "priority"], 0, "The source file stays on disk."),
                ("Two processes from the same program share", ["read-only code pages (possibly)", "their stacks", "their heaps", "their PCBs"], 0, "Code can be shared; data cannot.")],
         summary=["A program is passive; a process is a program in execution with its own context.", "Memory image: text, data, heap (grows up), stack (grows down).", "The PCB stores PID, state, registers, scheduling, memory and I/O information.", "The process table holds all PCBs; its register part is saved on every context switch.", "One program can give rise to many independent processes."],
         subs=["Process basics"], weight=2)

A.lesson("os-states", "Process states and transitions",
         key="Every process is in one of a few states: new, ready, running, waiting (blocked) or terminated. Transitions are triggered by the scheduler, by I/O requests and completions, and by the timer. At most one process per CPU is running; the others are ready or waiting.",
         analogy=("🚦", "Queue at a bank", "Ready: standing in line for a teller. Running: at the counter. Waiting: sent away to fetch a missing document. When the document is found you rejoin the line, not the counter."),
         defs=[("Ready state", "The process is in memory and could run if given the CPU."),
               ("Running state", "The process is currently executing on a CPU."),
               ("Waiting (blocked) state", "The process cannot proceed until an event such as I/O completion occurs."),
               ("Suspended state", "A process swapped out of main memory, either ready-suspended or blocked-suspended.")],
         parts=[dict(h="The five-state model", md="""| Transition | Cause |
|---|---|
| new → ready | admitted by the long-term scheduler |
| ready → running | **dispatch**: scheduler picks it |
| running → ready | **preemption**: timer interrupt, or a higher-priority process arrives |
| running → waiting | the process requests I/O or waits for an event |
| waiting → ready | the I/O or event completes (never directly to running) |
| running → terminated | exit or a fatal error |

Two points are constantly tested: a process that finishes I/O goes to **ready**, not to running, and the **only** way to reach running is from ready. There is no transition ready → waiting, because a process that is not running cannot ask for I/O."""),
                 dict(h="Suspension and the seven-state model", md="""When memory is short, the **medium-term scheduler** swaps a process out. A *ready* process becomes **ready-suspended**; a *blocked* one becomes **blocked-suspended**. A blocked-suspended process moves to ready-suspended when its event occurs, and from there is swapped back in to ready. Suspension reduces the degree of multiprogramming and relieves memory pressure; it is not the same as *waiting* (blocked), where the process stays in memory."""),
                 dict(h="Counting processes in states", md="""On a uniprocessor at most **1** process is running. With *n* processes in the system, the number ready or waiting can be anything from 0 to *n* − 1. So with *n* processes the **maximum number in the ready queue is n − 1** (one runs), the maximum waiting is *n* (all blocked, none running, CPU idle). With *m* CPUs at most *m* run. These bounds are the basis of many one-line questions.""")],
         examples=[Ex("Legal transition?", "Which of these transitions is impossible: (a) ready → running, (b) waiting → running, (c) running → waiting, (d) running → ready?", ["A process unblocked by I/O re-enters the ready queue first.", "So waiting → running is not allowed; the other three occur."], "**(b)**", verify=lambda: "(b)"),
             Ex("Maximum in ready", "A uniprocessor system has 12 processes in memory (none terminated). What are the maximum numbers that can be in ready, running and waiting?", ["Running ≤ 1 on one CPU.", "If one runs, up to 11 can be ready; if none runs and all block, up to 12 wait."], "ready **11**, running **1**, waiting **12**", verify=lambda: "ready %d, running %d, waiting %d" % (12 - 1, 1, 12)),
             Ex("Event sequence", "A process does: dispatch, compute, request disk read, disk interrupt, dispatch, exit. Write its state sequence starting after admission (ready).", ["ready → running at dispatch; the read request moves it to waiting.", "The interrupt makes it ready; the second dispatch runs it, then it terminates."], "**ready, running, waiting, ready, running, terminated**", verify=lambda: "ready, running, waiting, ready, running, terminated")],
         traps=[("Waiting leads directly to running", "Event completion moves a process to ready; only the scheduler dispatches it."),
                ("Ready and waiting are the same", "A ready process can run immediately; a waiting process is blocked until an event happens."),
                ("Suspended means waiting for I/O", "Suspended processes are swapped out of memory; waiting processes remain in memory.")],
         quick=[("A running process requests disk I/O. Its next state is", ["waiting", "ready", "terminated", "new"], 0, "It blocks until the I/O finishes."),
                ("On a single CPU with 8 processes, the maximum number in the ready state is", ["7", "8", "1", "0"], 0, "One may be running, so at most 7 ready."),
                ("Which transition is caused by a timer interrupt?", ["running → ready", "ready → running", "waiting → ready", "new → ready"], 0, "Preemption returns the running process to the ready queue."),
                ("Moving a process from memory to disk to free memory is handled by the", ["medium-term scheduler", "short-term scheduler", "long-term scheduler", "dispatcher"], 0, "Swapping is a medium-term decision.")],
         summary=["States: new, ready, running, waiting, terminated (plus ready-suspended and blocked-suspended).", "ready → running by dispatch; running → ready by preemption; running → waiting by blocking.", "Waiting → ready on event completion, never directly to running.", "Uniprocessor: at most 1 running; with n processes at most n−1 ready.", "Suspended processes are swapped out; waiting processes are still in memory."],
         subs=["Process states"], weight=3)

# =============================================================================================== Chapter 7
A.chapter("Process Creation & fork()")

A.lesson("os-fork", "fork(): creating and counting processes",
         key="fork() creates a new process that is a copy of the caller. It is called once and returns twice: 0 in the child and the child's PID in the parent. Every executed fork doubles the number of processes that execute the code after it, so counting processes means counting how many processes reach each fork.",
         analogy=("🧬", "Cell division", "A cell divides into two identical cells, each continuing from the same point. The only difference between them is a label: the parent is told the child's id, the child is told 0."),
         defs=[("fork()", "The UNIX system call that creates a child process, a duplicate of the calling process, and returns 0 to the child and the child's PID to the parent."),
               ("Parent and child", "The creating process is the parent; the new process is the child. They run concurrently with separate address spaces after the call."),
               ("Process tree", "The hierarchy of processes formed by parent–child relationships.")],
         parts=[dict(h="What fork() does", md="""After `fork()` there are two processes with identical code, data, stack and open files (the child gets a **copy**, usually copy-on-write). Both continue at the **next statement**. The return value tells them apart:

```c
pid = fork();
if (pid == 0)      { /* child  */ }
else if (pid > 0)  { /* parent */ }
else               { /* fork failed (−1) */ }
```

A variable changed by the child is **not** seen by the parent, because their address spaces are separate. Output order is not defined: the scheduler decides who prints first."""),
                 dict(h="The counting rule", md="""If a straight-line program calls `fork()` *n* times in a row, every existing process executes the next fork, so the process count doubles: the total is **2ⁿ**, and the number of **children created is 2ⁿ − 1**.

For code in a loop, `for (i = 0; i < n; i++) fork();` also creates 2ⁿ processes in total. With **conditions** the count changes: in `if (fork() == 0) fork();` only the child executes the second fork, so the total is 3 (not 4). Always ask: *which processes reach this fork, and do they all?*

For `fork() && fork()`, the second fork is run only by processes for which the first returned non-zero (the parent): total 3 processes. For `fork() || fork()`, the second runs only where the first returned 0 (the child): total 3."""),
                 dict(h="Tracing a program", md="""A reliable method is to draw the process tree. Mark each fork with its executed count, then:

1. Start with one process.
2. At each fork, every process that arrives there splits into two (parent continues with the PID, child with 0).
3. Follow conditions separately for the two copies.
4. At the end, the total is the number of leaves of the tree (every process that reaches the program's end), including the original.

Printing statements: count how many processes execute each `printf`. A `printf` before any fork prints once; after *k* unconditional forks it prints 2ᵏ times.""")],
         examples=[Ex("Three forks", "How many processes (including the original) exist after `fork(); fork(); fork();`?", ["Each fork doubles the process count.", "1 → 2 → 4 → 8."], "**8**", verify=lambda: str(O.forks([("x", ("f",))] * 3) + 1)),
             Ex("Fork in a condition", "How many processes exist after `if (fork() == 0) fork();`?", ["The first fork makes 2 processes.", "Only the child (return 0) executes the second fork, adding one more: 3."], "**3**", verify=lambda: str(1 + O.forks([("if", ("f",), [("x", ("f",))])]))),
             Ex("Short-circuit AND", "How many processes exist after `fork() && fork();` (C short-circuit evaluation)?", ["The first fork returns non-zero in the parent and 0 in the child.", "The second fork runs only where the first returned non-zero: the parent. Total 3."], "**3**", verify=lambda: str(1 + O.forks([("x", ("and", ("f",), ("f",)))]))),
             Ex("Loop and a print", "`for (i = 0; i < 3; i++) { fork(); } printf(\"x\");` How many times is x printed?", ["The loop forks 3 times: 2³ = 8 processes.", "Every process prints once after the loop."], "**8**", verify=lambda: str(1 + O.forks([("x", ("f",))] * 3)))],
         traps=[("Counting children instead of processes", "n sequential forks give 2ⁿ processes in total, but 2ⁿ − 1 children. Read whether the question includes the original."),
                ("Forgetting conditions", "A fork guarded by if (fork() == 0) is executed by the child only; && and || short-circuit."),
                ("Assuming the child and parent share variables", "After fork the address spaces are separate; a write in one is invisible in the other.")],
         quick=[("fork() returns to the child", ["0", "the parent's PID", "−1", "the child's PID"], 0, "The child sees 0."),
                ("After 5 unconditional fork() calls in sequence the number of processes is", ["32", "10", "25", "16"], 0, "2⁵ = 32."),
                ("`if (fork()) fork();` creates a total of how many processes?", ["3", "2", "4", "5"], 0, "The parent (non-zero) forks again: 3 in all."),
                ("The parent and child after a fork", ["have separate address spaces", "share all variables", "share the stack", "cannot both run"], 0, "Writes are private (copy-on-write).")],
         summary=["fork() is called once and returns twice: 0 to the child, the child's PID to the parent.", "n unconditional sequential forks give 2ⁿ processes (2ⁿ−1 children).", "Conditions and short-circuit operators decide which processes execute a given fork.", "Draw the process tree; the total is the number of processes reaching the end.", "Parent and child have separate address spaces; output order is not defined."],
         subs=["fork() counting"], weight=4)

A.lesson("os-exec", "exec, wait, exit and the life of a process",
         key="After fork, a child usually calls exec to replace its program with a new one, and the parent calls wait to collect the child's exit status. A child that has exited but is not yet waited for is a zombie; a child whose parent has died is an orphan, adopted by init.",
         analogy=("👪", "A family business", "A child (fork) takes a new job (exec) and, when done, reports to the parent (exit status). Until the parent reads the report (wait), the file stays open in the records office: a zombie."),
         defs=[("exec family", "System calls that replace the memory image of the calling process with a new program; the PID does not change."),
               ("wait()", "A system call that blocks the parent until a child terminates and returns the child's exit status."),
               ("Zombie process", "A process that has terminated but whose entry remains in the process table because its parent has not yet called wait."),
               ("Orphan process", "A process whose parent has terminated; init (PID 1) adopts it.")],
         parts=[dict(h="fork, exec, wait together", md="""The UNIX shell does this to run a command:

```c
pid = fork();
if (pid == 0) { execlp("ls", "ls", "-l", NULL); /* only returns on error */ }
else          { wait(NULL); }
```

`exec` does **not** create a process; it loads a new program into the *same* process, keeping the PID, the open files and the environment. If `exec` succeeds, **the code after it never runs**. `fork + exec` is why creating a process in UNIX is cheap: the child needs no full copy because copy-on-write defers copying until a page is written."""),
                 dict(h="Termination", md="""A process ends with `exit(status)` (or by returning from `main`, or when killed by a signal). The kernel frees its memory and open files, but keeps its **PCB entry (status and accounting)** until the parent calls `wait`. This entry is the **zombie**. If many zombies pile up, the process table can fill up. A zombie cannot be killed (it is already dead); it disappears when the parent waits or itself dies, when init adopts and reaps it.

If a **parent exits first**, its running children become **orphans** and are re-parented to init, which waits for them so they never stay zombies. A parent may also terminate children itself (`kill`, `abort`); some systems use *cascading termination*, where children die with the parent."""),
                 dict(h="Blocking and sequencing", md="""`wait()` blocks the parent until **one** child exits; with several children, call it repeatedly (or use `waitpid` for a specific child). If the parent has no children, `wait` returns −1 at once. This gives a way to **order** output: if the parent prints after `wait`, the child's output comes first. Without `wait`, the order depends on scheduling.

`vfork` shares the parent's address space until exec or exit (the parent is suspended): an optimisation for the fork+exec pattern. `clone` (Linux) lets caller choose what to share, and is how threads are built.""")],
         examples=[Ex("After exec", "In `if (fork() == 0) { execl(\"/bin/ls\", \"ls\", NULL); printf(\"A\"); } else { wait(NULL); printf(\"B\"); }` with ls found and successful, what is printed (excluding ls output)?", ["The child's exec replaces its program, so printf(\"A\") never runs.", "The parent waits and prints B."], "**B**", verify=lambda: "B"),
             Ex("Ordering with wait", "`if (fork() == 0) printf(\"C\"); else { wait(NULL); printf(\"P\"); }` What is the output order?", ["The parent waits for the child first.", "The child prints C, then the parent prints P."], "**CP**", verify=lambda: "CP"),
             Ex("Zombie or orphan?", "(a) The child exits and the parent sleeps forever without wait. (b) The parent exits while the child is still running. Name the child in each case.", ["(a) The child's entry stays because nobody reaped it: zombie.", "(b) The child lost its parent and is adopted by init: orphan."], "(a) **zombie**, (b) **orphan**", verify=lambda: "(a) zombie, (b) orphan")],
         traps=[("exec creates a new process", "exec replaces the program in the same process; fork creates the process."),
                ("Code after a successful exec runs", "It never runs, because the old image is gone; it executes only if exec fails."),
                ("Killing a zombie removes it", "A zombie is already dead; only the parent's wait (or the parent's death) removes the entry.")],
         quick=[("A terminated process whose parent has not called wait is a", ["zombie", "orphan", "daemon", "thread"], 0, "Its exit status is still held."),
                ("After a successful exec, the process ID is", ["unchanged", "new", "0", "the parent's PID"], 0, "Only the program image changes."),
                ("An orphan process is adopted by", ["init", "the shell", "its sibling", "the kernel scheduler"], 0, "PID 1 becomes the new parent."),
                ("wait() in the parent", ["blocks until a child terminates", "kills the child", "creates a child", "never blocks"], 0, "It returns the exit status of a finished child.")],
         summary=["fork creates; exec replaces the program image in the same process; exit terminates.", "wait blocks the parent until a child ends and collects its status.", "Zombie: dead child not yet waited for; orphan: living child whose parent died, adopted by init.", "Code after a successful exec never runs.", "Copy-on-write makes fork+exec cheap."],
         subs=["exec, wait & termination"], weight=3)

# =============================================================================================== Chapter 8
A.chapter("Schedulers, Queues & Context Switch")

A.lesson("os-sched-types", "Scheduling queues and the three schedulers",
         key="Processes move among queues: the job queue (all processes), the ready queue (waiting for the CPU) and device queues (waiting for I/O). Three schedulers manage the flow: the long-term scheduler admits jobs, the short-term scheduler picks the next process to run, and the medium-term scheduler swaps processes in and out.",
         analogy=("🏨", "A hotel and its guests", "Reservations (long-term) decide who is admitted. The receptionist (short-term) hands out the one open table each minute. Storage (medium-term) holds bags of guests who are away."),
         defs=[("Long-term scheduler (job scheduler)", "Selects which processes from the job pool are loaded into memory, thereby controlling the degree of multiprogramming."),
               ("Short-term scheduler (CPU scheduler)", "Selects, very frequently, which ready process runs next on the CPU."),
               ("Medium-term scheduler", "Swaps processes out of memory and back in to reduce memory load."),
               ("Dispatcher", "The module that gives the CPU to the process chosen by the short-term scheduler: context switch, switch to user mode, jump to the right location.")],
         parts=[dict(h="The queues", md="""The **job queue** holds all processes in the system. The **ready queue** holds processes in memory that are ready; it is usually a linked list of PCBs with head and tail pointers. Each device has a **device queue** of processes waiting for that device. A running process leaves the CPU in one of four ways: it issues I/O (to a device queue), its time slice expires (back to ready), it forks a child and waits (waits for the child), or it is interrupted and waits for the interrupt to be handled. After the event the process returns to the ready queue."""),
                 dict(h="The three schedulers", md="""| Scheduler | Runs | Controls | Speed |
|---|---|---|---|
| Long-term (job) | rarely (seconds–minutes) | degree of multiprogramming; the mix of I/O-bound and CPU-bound jobs | slow, may be absent |
| Short-term (CPU) | very often (every few ms) | which ready process runs | must be very fast |
| Medium-term | when memory is short | swapping out/in | in between |

Time-sharing systems often have **no long-term scheduler**; every new process goes straight to memory. The long-term scheduler should keep a **good mix** of I/O-bound and CPU-bound processes; with only CPU-bound ones the ready queue fills and devices idle, with only I/O-bound ones the CPU idles."""),
                 dict(h="Dispatcher and dispatch latency", md="""The dispatcher runs every time the CPU is handed over. Its cost, the **dispatch latency**, is pure overhead: saving the old context, loading the new one, switching to user mode and jumping to the new program counter. The *scheduler* makes a decision; the *dispatcher* carries it out. Do not confuse them: the scheduler picks, the dispatcher switches.""")],
         examples=[Ex("Which scheduler?", "Name the scheduler responsible for: (a) choosing the next process to run every 10 ms, (b) limiting how many jobs are in memory, (c) swapping a blocked process to disk.", ["(a) is the CPU (short-term) scheduler: frequent and fast.", "(b) admitting jobs is long-term; (c) swapping is medium-term."], "(a) **short-term**, (b) **long-term**, (c) **medium-term**", verify=lambda: "(a) short-term, (b) long-term, (c) medium-term"),
             Ex("Scheduler overhead", "The short-term scheduler runs for 2 ms every 20 ms of useful work. What fraction of the CPU time is overhead?", ["Cycle = 20 + 2 = 22 ms of which 2 ms is overhead.", "2 / 22."], "**≈ 9.09%**", verify=lambda: "%.2f%%" % (2 / 22 * 100)),
             Ex("Scheduler or dispatcher?", "In 'it chooses P3 and then saves P1's registers, loads P3's registers and jumps to P3', which part is the scheduler and which the dispatcher?", ["Choosing P3 is the decision: scheduler.", "Saving, loading and jumping are the hand-over: dispatcher."], "Choosing: **scheduler**; the rest: **dispatcher**", verify=lambda: "Choosing: scheduler; the rest: dispatcher")],
         traps=[("Scheduler and dispatcher are the same", "The scheduler decides; the dispatcher performs the switch and its time is dispatch latency."),
                ("The long-term scheduler runs every few milliseconds", "It runs rarely; the short-term scheduler runs most often."),
                ("Swapping is done by the short-term scheduler", "Swapping is the medium-term scheduler's work.")],
         quick=[("The scheduler that controls the degree of multiprogramming is the", ["long-term scheduler", "short-term scheduler", "dispatcher", "medium-term only"], 0, "It decides how many processes enter memory."),
                ("Which scheduler runs most frequently?", ["short-term", "long-term", "medium-term", "disk"], 0, "Every few milliseconds."),
                ("A mix of I/O-bound and CPU-bound jobs is aimed for by the", ["long-term scheduler", "dispatcher", "timer", "loader"], 0, "It balances device and CPU use."),
                ("Dispatch latency is the time to", ["stop one process and start another", "load a file", "compile code", "boot the kernel"], 0, "It is the switching overhead.")],
         summary=["Queues: job queue, ready queue, device queues; processes move among them.", "Long-term admits jobs and sets the degree of multiprogramming; short-term picks the CPU user; medium-term swaps.", "Keep a mix of I/O-bound and CPU-bound processes.", "The scheduler decides; the dispatcher switches and its time is dispatch latency.", "Time-sharing systems often have no long-term scheduler."],
         subs=["Schedulers & queues"], weight=2)

A.lesson("os-ctx", "Context switching and its cost",
         key="A context switch saves the state of the running process in its PCB and loads the saved state of the next one. It is pure overhead, because no user work is done while it happens. Its cost depends on hardware support, the number of registers and memory-management state, and it limits how short a time quantum can usefully be.",
         analogy=("📚", "Switching homework subjects", "Closing one book at the right page, noting where you were, taking out another book and finding its bookmark takes time. Switching every minute leaves little time for actual work."),
         defs=[("Context", "The state needed to resume a process: program counter, registers, stack pointer and memory-management information."),
               ("Context switch", "Saving the context of the current process and restoring the context of another so the CPU can run it."),
               ("Switching overhead", "The CPU time spent on the switch itself, during which no process makes progress.")],
         parts=[dict(h="What is saved and restored", md="""On a switch from P1 to P2 the kernel (1) saves P1's PC, registers and flags into PCB₁, (2) updates P1's state (ready or waiting) and moves its PCB to the right queue, (3) picks P2, (4) restores P2's registers, stack pointer and memory-management registers (page-table base), flushing or retagging the **TLB** if needed, and (5) resumes P2. A **mode switch** (user ↔ kernel for a system call) is cheaper than a context switch because the address space does not change. **Thread switches** within the same process are cheaper than process switches for the same reason: no change of address space, no TLB flush."""),
                 dict(h="Cost and efficiency", md="""If a time quantum is *q* and a context switch costs *s*, a CPU-bound process gets useful time *q* in every *q + s*:

$$\\text{efficiency} = \\frac{q}{q + s}, \\qquad \\text{overhead} = \\frac{s}{q + s}.$$

For *q* = 10 ms and *s* = 1 ms efficiency is 10/11 ≈ 90.9%. A tiny quantum wastes the CPU on switching; a huge one makes round robin behave like FCFS. Some hardware has multiple register sets so a switch needs only to change a pointer (very low *s*)."""),
                 dict(h="Counting switches", md="""When a question asks for the **number of context switches**, state what is counted. A common convention: the switch from the last process finishing, and the initial dispatch, are not counted; with *k* time slices in total there are *k* − 1 switches. A switch also happens when a process blocks for I/O or terminates, not only when its quantum expires. If the same process is chosen again (the only ready process), no real switch is needed.""")],
         examples=[Ex("Efficiency", "A system uses q = 4 ms and each switch costs 0.5 ms. Find the CPU efficiency for CPU-bound processes, in percent.", ["Useful time per cycle = 4 ms, cycle length = 4 + 0.5 = 4.5 ms.", "4 / 4.5."], "**88.89%**", verify=lambda: "%.2f%%" % (4 / 4.5 * 100)),
             Ex("Switches per second", "A system performs 400 context switches per second; each takes 25 µs. What percentage of CPU time is lost to switching?", ["Time per second = 400 × 25 µs = 10 000 µs = 10 ms.", "10 ms out of 1000 ms."], "**1%**", verify=lambda: "%g%%" % (400 * 25e-6 * 100)),
             Ex("How many switches?", "Three CPU-bound processes arrive at time 0 with bursts 5, 8 and 3 ms and are scheduled round robin with quantum 4 ms. Count slices (a process needing 8 ms takes two 4 ms slices). How many context switches occur, not counting the first dispatch and the end?", ["Slices needed: ⌈5/4⌉ + ⌈8/4⌉ + ⌈3/4⌉ = 2 + 2 + 1 = 5.", "Switches = slices − 1."], "**4**", verify=lambda: str(sum(-(-b // 4) for b in (5, 8, 3)) - 1))],
         traps=[("Context switch time does useful work", "It is pure overhead; the more switches, the lower the throughput."),
                ("Mode switch equals context switch", "A system call changes the mode but not the running process, so it saves much less."),
                ("A smaller quantum always improves response", "Below a point the switching overhead dominates and the response gets worse.")],
         quick=[("Efficiency of RR with quantum q and switch cost s is", ["q/(q+s)", "s/(q+s)", "q+s", "q·s"], 0, "Useful time over the whole cycle."),
                ("Which switch is cheapest?", ["between threads of one process", "between two processes", "with TLB flush", "between users"], 0, "The address space is unchanged."),
                ("The PCB is used in a context switch to", ["store and reload process state", "hold the disk blocks", "schedule I/O", "map pages"], 0, "State is saved there."),
                ("A very large quantum makes round robin behave like", ["FCFS", "SJF", "priority", "SRTF"], 0, "Processes finish within one quantum.")],
         summary=["A context switch saves one process's context in its PCB and restores another's.", "It is pure overhead and depends on registers, memory-management state and the TLB.", "Efficiency = q/(q + s); overhead = s/(q + s).", "Mode switches and thread switches are cheaper than process switches.", "Switches occur on quantum expiry, blocking, termination and preemption."],
         subs=["Context switch"], weight=3)

# =============================================================================================== Chapter 9
A.chapter("Threads & Multithreading")

A.lesson("os-thr", "Threads: what they are and what they share",
         key="A thread is a lightweight unit of execution inside a process. Threads of one process share the code, data, heap and open files, but each has its own program counter, registers and stack. Because they share an address space, creating and switching threads is cheap and communication is easy, but a bug in one thread can damage the others.",
         analogy=("👷", "Workers in one workshop", "They share the tools, the materials and the floor (address space) but each holds a separate task sheet and has a personal workbench (stack and registers)."),
         defs=[("Thread", "A basic unit of CPU utilisation: a program counter, a register set and a stack within a process."),
               ("Multithreading", "Running several threads within one process so that work proceeds concurrently."),
               ("Thread control block (TCB)", "The per-thread data holding registers, stack pointer and state, linked to the process's PCB.")],
         parts=[dict(h="What is shared and what is private", md="""| Shared by all threads of a process | Private to each thread |
|---|---|
| code (text) | program counter |
| global/static data | registers |
| heap | stack (local variables, return addresses) |
| open files, signal handlers | thread id, state, priority |
| address space | thread-local storage |

A process with one thread is the traditional process. Because the stack is private but the heap is shared, a local variable is safe from other threads while a global needs synchronisation."""),
                 dict(h="Why use threads", md="""**Responsiveness:** a GUI keeps running while another thread loads a file. **Resource sharing:** threads share memory and files by default, with no IPC needed. **Economy:** creating a thread is far cheaper than a process (no new address space) and a thread switch needs no memory-management change. **Scalability:** threads of one process can run in parallel on different cores. The costs are the risk of races, the need for locks, and that one crashing thread kills the whole process."""),
                 dict(h="Process versus thread", md="""| | Process | Thread |
|---|---|---|
| address space | own | shared with siblings |
| creation and switch cost | high | low |
| communication | IPC (pipes, messages, shared memory) | shared variables |
| isolation | strong | none |
| if one fails | others unaffected | whole process dies |
| data per unit | PCB, page tables | TCB, stack |

**fork() and threads:** in POSIX, a `fork` in a multithreaded program copies **only the calling thread** into the child. Memory use: a process with *t* threads needs *t* stacks, one set of code/data.""")],
         examples=[Ex("Shared or private?", "Which are private to a thread: (1) heap, (2) stack, (3) registers, (4) global variables, (5) program counter? Give the numbers.", ["Stack, registers and program counter belong to each thread's execution context.", "The heap and globals are part of the shared address space."], "**2, 3 and 5**", verify=lambda: "2, 3 and 5"),
             Ex("Stack memory", "A process has 8 threads, each with a 2 MB stack, and a shared 6 MB of code, data and heap. How much memory does the process need in total (MB)?", ["Stacks: 8 × 2 = 16 MB.", "Shared part 6 MB."], "**22 MB**", verify=lambda: "%d MB" % (8 * 2 + 6)),
             Ex("Memory for processes versus threads", "A server needs 5 workers. As processes, each worker needs 10 MB; as threads, the process shares 8 MB and each thread adds a 1 MB stack. Compare total memory.", ["Processes: 5 × 10 = 50 MB.", "Threads: 8 + 5 × 1 = 13 MB."], "Processes **50 MB**, threads **13 MB**", verify=lambda: "Processes %d MB, threads %d MB" % (5 * 10, 8 + 5 * 1))],
         traps=[("Threads have separate heaps", "All threads of a process share one heap and the same global data."),
                ("Thread switching changes the address space", "Threads of one process share it, so a thread switch needs no page-table change."),
                ("A crashed thread leaves the others running", "A fatal fault (such as a bad pointer) usually terminates the entire process.")],
         quick=[("Which resource is NOT shared between threads of one process?", ["stack", "heap", "code", "open files"], 0, "Each thread has its own stack."),
                ("Thread creation is cheaper than process creation because", ["no new address space is created", "threads have no stack", "threads need no CPU", "threads share registers"], 0, "Memory is shared."),
                ("Communication between threads of one process uses", ["shared variables", "pipes only", "sockets only", "signals only"], 0, "They share memory."),
                ("A process has 4 threads. How many program counters are needed?", ["4", "1", "2", "8"], 0, "Each thread has its own PC.")],
         summary=["A thread = PC, registers, stack; the rest of the process is shared.", "Threads share code, data, heap, open files; stacks and registers are private.", "Benefits: responsiveness, resource sharing, economy, use of multiple cores.", "Threads are cheaper to create and switch than processes but offer no isolation.", "Shared data in threads need synchronisation."],
         subs=["Thread basics"], weight=3)

A.lesson("os-thr-models", "User-level and kernel-level threads, and the multithreading models",
         key="Threads can be managed by a user-space library (user-level threads) or by the kernel (kernel-level threads). User threads are cheap but invisible to the kernel, so one blocking call blocks them all and they cannot use several cores. Kernel threads are scheduled individually. The mapping models are many-to-one, one-to-one and many-to-many.",
         analogy=("🎭", "Actors and stage managers", "User threads are actors who take turns on a stage that the theatre sees as one performer. Kernel threads are separately booked performers: each can leave the stage or perform in a different room."),
         defs=[("User-level thread", "A thread implemented and scheduled by a library in user space, unknown to the kernel."),
               ("Kernel-level thread", "A thread known to and scheduled by the operating-system kernel."),
               ("Many-to-one model", "Many user threads are mapped onto a single kernel thread."),
               ("One-to-one model", "Each user thread is mapped to its own kernel thread.")],
         parts=[dict(h="User versus kernel threads", md="""| | User-level | Kernel-level |
|---|---|---|
| Managed by | thread library (user space) | kernel |
| Create / switch | very fast, no system call | slower, needs a system call |
| Kernel sees | one process | each thread |
| Blocking system call | **blocks the whole process** | blocks only that thread |
| Multiprocessor use | **no** (one kernel thread) | yes |
| Scheduling | custom per application | by the kernel scheduler |

Because the kernel does not know about user threads, one blocking call (such as a read) in any user thread blocks every thread of the process under many-to-one."""),
                 dict(h="Multithreading models", md="""**Many-to-one.** Many user threads share one kernel thread. Cheap, but no parallelism and one blocking call blocks all. (Solaris green threads, early Java.)

**One-to-one.** Each user thread has a kernel thread. Allows true parallelism and blocking of single threads; the cost is a kernel thread per user thread, so the number of threads is limited. (Linux, Windows.)

**Many-to-many.** *m* user threads are multiplexed onto *n* ≤ *m* kernel threads. Parallelism without one kernel thread per user thread. A **two-level** variant also allows binding a user thread to a kernel thread. It is hard to implement, and modern systems prefer one-to-one."""),
                 dict(h="Related ideas", md="""A **thread pool** creates a fixed set of worker threads in advance, reusing them for tasks instead of creating a thread per request; this bounds resource use and removes creation delay. **Lightweight processes (LWPs)** are the intermediate structure in the many-to-many model. **Cancellation** may be asynchronous or deferred; **thread-local storage** gives each thread private copies of data; the **signal** for a multithreaded process may be delivered to one specific thread or to all. POSIX Pthreads is a specification, not an implementation, and may be user- or kernel-level.""")],
         examples=[Ex("Blocking behaviour", "A process under the many-to-one model has 5 user threads. One thread issues a blocking read. How many threads can still run? And under one-to-one?", ["Many-to-one: the single kernel thread blocks, taking all user threads with it.", "One-to-one: only that kernel thread blocks; the other 4 continue."], "Many-to-one **0**, one-to-one **4**", verify=lambda: "Many-to-one %d, one-to-one %d" % (0, 5 - 1)),
             Ex("Parallelism", "A process has 6 user threads on a 4-core machine. What is the maximum number running in parallel under (a) many-to-one, (b) one-to-one?", ["(a) A single kernel thread can use one core only.", "(b) 6 kernel threads on 4 cores: min(6, 4)."], "(a) **1**, (b) **4**", verify=lambda: "(a) %d, (b) %d" % (1, min(6, 4))),
             Ex("Which model?", "A runtime maps 100 user threads onto 8 kernel threads. Name the model and say how many kernel threads exist at most.", ["Many user threads multiplexed onto fewer kernel threads: many-to-many.", "At most the 8 kernel threads."], "**Many-to-many; 8**", verify=lambda: "Many-to-many; 8")],
         traps=[("User-level threads run in parallel on multicore CPUs", "Only kernel-visible threads are spread over cores; many user threads on one kernel thread run one at a time."),
                ("A thread library needs system calls to switch", "User-level switches happen entirely in user space, which makes them fast."),
                ("One-to-one has no cost", "Each user thread needs a kernel thread, so the number of threads is limited by kernel resources.")],
         quick=[("Which model lets one blocking call block the whole process?", ["many-to-one", "one-to-one", "many-to-many", "none"], 0, "The one kernel thread blocks."),
                ("Windows and Linux use", ["one-to-one", "many-to-one", "many-to-many only", "no threads"], 0, "Each user thread has a kernel thread."),
                ("A kernel thread switch is slower than a user thread switch because", ["it needs a system call", "it has no registers", "it has no stack", "it needs a disk"], 0, "It crosses into the kernel."),
                ("A thread pool is used to", ["reuse a fixed set of threads for tasks", "create more processes", "swap threads", "avoid memory"], 0, "It limits creation cost and thread count.")],
         summary=["User threads: library-managed, fast, kernel sees one process, one block stops all.", "Kernel threads: kernel-managed, slower, true parallelism, independent blocking.", "Many-to-one: cheap, no parallelism. One-to-one: parallel, thread count limited. Many-to-many: m user onto n kernel threads.", "Thread pools bound the number of threads and avoid per-request creation.", "Linux and Windows use one-to-one."],
         subs=["Threading models"], weight=3)

# =============================================================================================== Chapter 10
A.chapter("Inter-Process Communication")

A.lesson("os-ipc", "Shared memory and message passing",
         key="Cooperating processes need to exchange data. There are two fundamental models. In shared memory the processes map a common region and read and write it directly (fast, but they must synchronise). In message passing they exchange send and receive operations through the kernel (simpler and safe, but slower).",
         analogy=("📋", "Whiteboard or letters", "A shared whiteboard is quick to write and read but everyone must take care not to scribble over each other. Letters through the post office need no shared space but each message costs a trip."),
         defs=[("Inter-process communication (IPC)", "The mechanisms that let processes exchange data and synchronise their actions."),
               ("Shared memory", "A region of memory mapped into the address spaces of several processes, which communicate by reading and writing it."),
               ("Message passing", "Communication through send(message) and receive(message) operations provided by the kernel.")],
         parts=[dict(h="Shared memory", md="""The kernel is needed only to **set up** the region (`shmget`, `shmat`, or `mmap`). After that, communication is ordinary memory access with no system call, so it is **fast**. The price: the processes themselves must avoid races (semaphores or mutexes), and it suits processes on one machine only. The classic example is the **producer–consumer** problem with a bounded buffer in shared memory."""),
                 dict(h="Message passing", md="""Two operations: `send(P, message)` and `receive(Q, message)`. Every message goes through the kernel, so each costs a system call and a copy, but no shared variables exist, so there are no races, and it works across machines. Design choices:

| Choice | Options |
|---|---|
| Naming | **direct** (name the peer: send(P, m)) or **indirect** (mailbox/port: send(A, m)) |
| Synchronisation | **blocking** (synchronous) or **non-blocking** (asynchronous) send and receive |
| Buffering | **zero capacity** (rendezvous: sender waits for receiver), **bounded** capacity, **unbounded** |

When both send and receive are blocking and the capacity is zero, the sender and receiver meet at a **rendezvous**. A mailbox may be shared by several receivers; the OS decides who gets each message."""),
                 dict(h="Comparison", md="""| | Shared memory | Message passing |
|---|---|---|
| Speed | faster (no kernel after setup) | slower (kernel on each message) |
| Synchronisation | by the processes | built in (blocking) |
| Suitable for | large data, same machine | small data, distributed systems |
| Race conditions | possible | none |
| Implementation difficulty | harder for the programmer | easier |

On a multicore CPU, shared memory suffers from cache-coherence traffic, so message passing can be competitive.""")],
         examples=[Ex("Choose the model", "Two processes on one machine must exchange a 200 MB video frame buffer 60 times a second. Which model suits better, and why?", ["Copying 200 MB through the kernel 60 times a second is far too costly.", "A shared region avoids the copies."], "**Shared memory**", verify=lambda: "Shared memory"),
             Ex("Rendezvous", "Both send and receive are blocking and the link has zero capacity. P calls send at time 5 s and Q calls receive at time 9 s. When does P resume?", ["P blocks until a receiver is ready.", "The rendezvous happens when Q calls receive, at 9 s."], "**9 s**", verify=lambda: str(max(5, 9)) + " s"),
             Ex("Naming", "Process P sends to a mailbox M and three processes can receive from M. Is this direct or indirect communication?", ["The sender names a mailbox, not a process.", "Naming a mailbox is indirect communication."], "**Indirect**", verify=lambda: "Indirect")],
         traps=[("Shared memory needs no synchronisation", "Processes must prevent races themselves, for example with semaphores."),
                ("Message passing is always faster", "Each message involves the kernel; shared memory is usually faster for large data."),
                ("Blocking and synchronous are different ideas", "A blocking (synchronous) send waits until the message is received; non-blocking (asynchronous) continues at once.")],
         quick=[("Which IPC model avoids the kernel after setup?", ["shared memory", "message passing", "both", "neither"], 0, "Ordinary loads and stores are used."),
                ("Zero-capacity link with blocking send and receive is called", ["rendezvous", "mailbox", "pipe", "semaphore"], 0, "Sender and receiver must meet."),
                ("Which is natural for distributed systems?", ["message passing", "shared memory", "both equally", "neither"], 0, "No common memory exists across machines."),
                ("Send(A, m) where A is a mailbox is", ["indirect communication", "direct communication", "shared memory", "a signal"], 0, "A mailbox sits between sender and receiver.")],
         summary=["IPC models: shared memory and message passing.", "Shared memory is fast after setup but needs synchronisation and suits one machine.", "Message passing uses send/receive through the kernel; it is safer and works across machines.", "Naming: direct or indirect (mailbox); synchronisation: blocking or non-blocking.", "Buffering: zero capacity (rendezvous), bounded, unbounded."],
         subs=["IPC mechanisms"], weight=2)

A.lesson("os-pipe", "Pipes, FIFOs, sockets and signals",
         key="Pipes are one-way byte channels between related processes; named pipes (FIFOs) allow unrelated ones. Sockets are two-way endpoints that work across a network. Signals are small asynchronous notifications delivered to a process. Each has its own place in UNIX IPC and shows up in GATE questions about fork, pipe and dup.",
         analogy=("🚰", "Plumbing and doorbells", "A pipe is a water pipe: water flows one way. A socket is a telephone line between two houses. A signal is a doorbell: it carries no message but makes you stop and answer."),
         defs=[("Pipe", "A unidirectional kernel buffer connecting a writing end and a reading end, created by pipe() and normally used between a parent and its child."),
               ("Named pipe (FIFO)", "A pipe with a name in the file system, so that unrelated processes can use it."),
               ("Socket", "A communication endpoint identified by an address and port, supporting two-way communication locally or over a network."),
               ("Signal", "A short asynchronous notification sent to a process, such as SIGINT or SIGKILL.")],
         parts=[dict(h="Ordinary pipes", md="""`int fd[2]; pipe(fd);` creates a buffer with `fd[0]` for reading and `fd[1]` for writing. After `fork`, parent and child both hold both descriptors; each should **close the end it does not use**. Data is a **byte stream**; reading from an empty pipe **blocks** until data arrives or all write ends are closed (then it returns 0 = end of file); writing to a full pipe blocks. Pipes are one-way: a two-way dialogue needs **two pipes**. The shell command `ls | wc -l` forks two processes and connects the standard output of the first to the standard input of the second using `dup2`."""),
                 dict(h="Named pipes and sockets", md="""A **FIFO** is created with `mkfifo`; any process with permission can open it by name; it is bidirectional on some systems and half-duplex on others, and survives after the creating processes exit. **Sockets** are identified by an IP address and port; **stream** sockets (TCP) give a reliable byte stream, **datagram** sockets (UDP) unreliable packets. UNIX-domain sockets work between processes on one machine. **Remote procedure calls (RPC)** make a call to another machine look like a local function call, with stubs marshalling the parameters."""),
                 dict(h="Signals", md="""A signal interrupts a process asynchronously. Examples: `SIGINT` (Ctrl-C), `SIGTERM` (polite terminate), `SIGKILL` (cannot be caught or ignored), `SIGSTOP` (cannot be caught), `SIGCHLD` (child ended), `SIGSEGV` (invalid memory access), `SIGALRM` (timer). A process may **ignore** a signal, **catch** it with a handler, or take the **default** action. Signals carry no data except the signal number. `kill(pid, sig)` sends one; the kernel delivers it when the target next runs. A signal handler should do little, because it can interrupt the program at any instruction.""")],
         examples=[Ex("Pipe reads", "A pipe is created, the parent writes 12 bytes and closes its write end, and the child (also having closed its own write end) reads with a 20-byte buffer in a loop until read returns 0. How many bytes does the first read return?", ["Only 12 bytes are available, so read returns what is there without waiting for more.", "A later read returns 0 because all write ends are closed."], "**12**", verify=lambda: str(min(12, 20))),
             Ex("Pipes needed", "A parent and child must exchange messages in both directions. How many ordinary pipes are required, and how many file descriptors does the parent finally use for them (after closing unused ends)?", ["A pipe is one-way, so two pipes give two directions.", "The parent keeps one end of each: one write end, one read end."], "**2 pipes; 2 descriptors**", verify=lambda: "%d pipes; %d descriptors" % (2, 2)),
             Ex("Signal that cannot be caught", "Name two signals a process cannot catch or ignore.", ["Without them an unresponsive process could never be stopped.", "SIGKILL and SIGSTOP."], "**SIGKILL and SIGSTOP**", verify=lambda: "SIGKILL and SIGSTOP")],
         traps=[("Pipes are two-way", "An ordinary pipe is half-duplex; use two pipes for a two-way dialogue."),
                ("Forgetting to close unused ends", "If the writer's end stays open in the reader, the reader never sees end-of-file and blocks forever."),
                ("Signals carry data", "A signal carries only its number; to send data use a pipe, message or shared memory.")],
         quick=[("pipe(fd) returns the read end in", ["fd[0]", "fd[1]", "fd[2]", "both"], 0, "fd[0] is for reading, fd[1] for writing."),
                ("Reading from a pipe whose write ends are all closed and is empty returns", ["0 (end of file)", "−1 and blocks", "a random byte", "nothing, it hangs"], 0, "End of file."),
                ("Which allows unrelated processes to communicate through a file-system name?", ["a FIFO", "an ordinary pipe", "a signal", "a thread"], 0, "A named pipe."),
                ("SIGKILL can be", ["neither caught nor ignored", "caught", "ignored", "blocked by handlers"], 0, "It always terminates the process.")],
         summary=["Pipe: one-way byte stream between related processes; fd[0] read, fd[1] write.", "Close unused ends; read returns 0 when all write ends are closed and the pipe is empty.", "Two-way dialogue needs two pipes; a FIFO has a file-system name for unrelated processes.", "Sockets give two-way communication over a network (TCP stream, UDP datagram).", "Signals are asynchronous notifications; SIGKILL and SIGSTOP cannot be caught."],
         subs=["Pipes & signals"], weight=2)
