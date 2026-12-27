"""Operating Systems · Module 2 (processes and threads): curated conceptual questions."""
from content.kit import C

S = "OS"

C(S, "Process Concept & States", "Process basics", [
    ("e", 1, "s", "A process is best defined as", ["a program in execution", "a file on disk", "a compiled program", "a CPU instruction"], 0, "A program is passive; a process is its running instance."),
    ("e", 1, "s", "Local variables of a function are stored in the process's", ["stack", "heap", "text segment", "data segment"], 0, "Each call has a stack frame."),
    ("e", 1, "s", "Memory obtained by malloc() comes from the", ["heap", "stack", "text segment", "PCB"], 0, "Dynamic allocation uses the heap."),
    ("m", 1, "s", "Which of the following is NOT part of the process control block?", ["The program's source code listing", "Program counter", "CPU registers", "Process state"], 0, "The PCB stores control information, not source."),
    ("m", 1, "s", "Initialised global variables are placed in the", ["data section", "stack", "heap", "text section"], 0, "Globals and statics form the data section."),
    ("m", 1, "s", "Two processes created from the same program", ["have separate PCBs and address spaces", "share one PCB", "share all variables", "cannot run at the same time"], 0, "Each execution is an independent process."),
    ("m", 1, "m", "Which items does the PCB contain? (select all)", ["Process state", "Page-table pointer", "Open-file information", "The contents of the heap"], [0, 1, 2], "Heap contents are part of the address space, not the PCB."),
    ("m", 1, "s", "The text section of a process is usually", ["read-only and can be shared", "writable", "stored on the stack", "private always"], 0, "Code pages are read-only and sharable."),
    ("m", 1, "s", "The structure that stores all PCBs in the kernel is the", ["process table", "page table", "inode table", "interrupt vector"], 0, "One PCB per process."),
    ("h", 2, "s", "A recursive function with no base case eventually causes", ["stack overflow", "heap overflow", "a context switch deadlock", "an interrupt vector error"], 0, "Each call adds a frame to the finite stack."),
    ("m", 1, "s", "Which statement about the process address space is TRUE?", ["The stack and heap grow towards each other", "The text segment grows with each call", "Globals are on the stack", "The PCB is part of the user address space"], 0, "Stack grows down, heap up."),
    ("m", 1, "s", "The unique number identifying a process is the", ["PID", "PCB", "PSW", "PID table index only"], 0, "The process identifier."),
])

C(S, "Process Concept & States", "Process states", [
    ("e", 1, "s", "A process that is waiting for the CPU is in the", ["ready state", "waiting state", "running state", "terminated state"], 0, "Ready processes are runnable but not running."),
    ("e", 1, "s", "A process waiting for an I/O operation to finish is in the", ["waiting (blocked) state", "ready state", "running state", "new state"], 0, "It cannot proceed without the event."),
    ("m", 1, "s", "Which state transition is NOT possible?", ["Waiting → Running", "Ready → Running", "Running → Waiting", "Running → Ready"], 0, "A process whose I/O completes moves to ready first."),
    ("m", 1, "s", "A timer interrupt moves a process from", ["running to ready", "ready to running", "waiting to ready", "new to ready"], 0, "That is preemption."),
    ("m", 1, "s", "An I/O completion interrupt moves a process from", ["waiting to ready", "running to ready", "ready to running", "waiting to running"], 0, "Unblocked processes join the ready queue."),
    ("m", 1, "s", "Which transition is caused by the scheduler (dispatch)?", ["Ready → Running", "Running → Waiting", "Waiting → Ready", "New → Ready"], 0, "The scheduler chooses a ready process."),
    ("m", 1, "s", "A swapped-out process that is waiting for an event is in the", ["blocked-suspended state", "ready-suspended state", "running state", "new state"], 0, "It is both blocked and not in memory."),
    ("m", 1, "s", "On a single-CPU system with n processes, the maximum number in the ready queue is", ["n − 1", "n", "1", "n + 1"], 0, "One may be running."),
    ("m", 1, "s", "The state of a process that has just been created but not yet admitted to the ready pool is", ["new", "ready", "waiting", "suspended"], 0, "The long-term scheduler admits it."),
    ("h", 2, "m", "Which transitions are triggered by a running process itself (not by the OS or hardware)? (select all)", ["Running → Waiting (I/O request)", "Running → Terminated (exit)", "Running → Ready (timer)", "Waiting → Ready (I/O done)"], [0, 1], "A process voluntarily blocks or exits; preemption and I/O completion come from hardware or the scheduler."),
    ("m", 1, "s", "Which statement is correct for a non-preemptive scheduler?", ["There is no running → ready transition caused by the scheduler", "Processes never block", "No ready queue exists", "Interrupts are disabled"], 0, "A non-preemptive scheduler leaves the CPU only on blocking or termination."),
    ("m", 1, "s", "The number of processes in the waiting state on a uniprocessor can be at most", ["the total number of processes", "1", "zero", "the number of CPUs"], 0, "All can be blocked."),
])

C(S, "Process Creation & fork()", "exec, wait & termination", [
    ("e", 1, "s", "The system call that replaces a process's program with a new one is", ["exec", "fork", "wait", "pipe"], 0, "exec loads a new image into the same process."),
    ("m", 1, "s", "A terminated child whose parent has not yet called wait() is a", ["zombie", "orphan", "daemon", "thread"], 0, "Its exit status is retained."),
    ("m", 1, "s", "A child whose parent has terminated first is a(n)", ["orphan, adopted by init", "zombie", "thread", "daemon of the parent"], 0, "init becomes its parent."),
    ("m", 1, "s", "If exec succeeds, the statements after it in the same program", ["are never executed", "are executed after the new program", "are executed in the parent", "are executed twice"], 0, "The old image has been replaced."),
    ("m", 1, "s", "wait() returns −1 immediately when the caller", ["has no child processes", "has one running child", "is the parent", "is root"], 0, "There is nothing to wait for."),
    ("m", 1, "s", "Which statement about a zombie is FALSE?", ["It consumes CPU time", "It holds an entry in the process table", "It has already exited", "It disappears when the parent waits"], 0, "A zombie uses no CPU; it only occupies a table entry."),
    ("m", 1, "s", "What does exit() do?", ["Terminates the process and releases its resources, leaving the status for the parent", "Creates a child", "Starts a new program", "Waits for a child"], 0, "The exit status is kept until the parent calls wait."),
    ("h", 2, "s", "How does exec differ from fork?", ["exec does not create a new process, it replaces the current program", "exec creates two processes", "exec returns twice", "exec only works on threads"], 0, "The PID stays the same after exec."),
])

C(S, "Process Creation & fork()", "fork() counting", [
    ("e", 1, "s", "fork() returns which value to the child process?", ["0", "the parent's PID", "−1", "the child's PID"], 0, "The child sees 0 and the parent sees the child's PID."),
    ("m", 1, "s", "Immediately after fork(), the child's address space is", ["a (copy-on-write) copy of the parent's", "shared with the parent for writing", "empty", "the same stack but a different code"], 0, "Writes by either are private."),
    ("m", 1, "s", "After `int x = 5; if (fork() == 0) x = 10;`, the parent's value of x is", ["5", "10", "undefined", "0"], 0, "The child has its own copy."),
    ("m", 1, "s", "Which statement about the order of printing after fork() is true?", ["It is not defined unless wait() or other synchronisation is used", "The parent always prints first", "The child always prints first", "They alternate"], 0, "Scheduling decides."),
    ("h", 2, "s", "`fork() || fork();` is executed by one process. How many processes exist afterwards?", ["3", "2", "4", "5"], 0, "The first fork returns 0 in the child, which then executes the second fork; the parent (non-zero) skips it: 2 forks, 3 processes."),
    ("h", 2, "s", "A fork() fails when", ["the system has run out of process-table entries or memory (returns −1)", "the program is too short", "the parent has a child", "the code is read-only"], 0, "It returns −1 and sets errno."),
])

C(S, "Schedulers, Queues & Context Switch", "Schedulers & queues", [
    ("e", 1, "s", "The scheduler that selects the next process to run on the CPU is the", ["short-term scheduler", "long-term scheduler", "medium-term scheduler", "disk scheduler"], 0, "The CPU scheduler runs most frequently."),
    ("e", 1, "s", "The long-term scheduler controls the", ["degree of multiprogramming", "time quantum", "disk head", "page size"], 0, "It decides how many processes enter memory."),
    ("m", 1, "s", "Swapping processes out of and into memory is the job of the", ["medium-term scheduler", "short-term scheduler", "dispatcher", "interrupt handler"], 0, "It reduces the degree of multiprogramming temporarily."),
    ("m", 1, "s", "The dispatcher", ["performs the context switch to the selected process", "selects a process by priority", "admits jobs", "swaps pages"], 0, "The scheduler decides; the dispatcher gives the CPU."),
    ("m", 1, "s", "Dispatch latency is", ["the time taken to stop one process and start another", "the time to boot", "the disk seek time", "the quantum"], 0, "It is switching overhead."),
    ("m", 1, "s", "An I/O-bound process typically", ["has many short CPU bursts", "has few long CPU bursts", "never blocks", "uses no I/O"], 0, "It spends most time waiting for I/O."),
    ("m", 1, "s", "If all processes are CPU-bound, the ready queue is usually", ["full while I/O devices are idle", "empty while the CPU is idle", "balanced", "irrelevant"], 0, "Devices go unused."),
    ("m", 1, "s", "Which scheduler may be absent in a time-sharing system?", ["long-term scheduler", "short-term scheduler", "dispatcher", "all of them"], 0, "New processes are loaded directly."),
    ("m", 1, "s", "The ready queue is commonly implemented as", ["a linked list of PCBs", "an array of page tables", "a hash of file names", "a stack of interrupts"], 0, "PCBs are linked together."),
    ("m", 1, "s", "The mix of I/O-bound and CPU-bound jobs is controlled by the", ["long-term scheduler", "dispatcher", "TLB", "timer"], 0, "Admission decides the mix."),
    ("h", 2, "m", "Which statements about schedulers are correct? (select all)", ["The short-term scheduler must be fast", "The long-term scheduler is invoked infrequently", "The medium-term scheduler can reduce the degree of multiprogramming", "The dispatcher decides which process runs next"], [0, 1, 2], "Choosing the process is the scheduler's job, not the dispatcher's."),
    ("m", 1, "s", "When a process makes an I/O request it moves to the", ["device queue", "job queue", "ready queue", "terminated list"], 0, "Each device has its own queue."),
])

C(S, "Threads & Multithreading", "Thread basics", [
    ("e", 1, "s", "Which resource is private to each thread?", ["stack", "heap", "global data", "code"], 0, "Each thread has its own stack."),
    ("e", 1, "s", "Threads of the same process share", ["code, data and heap", "stacks", "registers", "program counters"], 0, "They share the address space."),
    ("m", 1, "s", "Compared with process creation, thread creation is", ["faster and cheaper", "slower", "identical", "impossible in UNIX"], 0, "No new address space is set up."),
    ("m", 1, "s", "A thread switch within a process is faster than a process switch because", ["no change of address space is needed", "threads have no registers", "threads have no stack", "threads run on separate CPUs"], 0, "Memory-management context stays the same."),
    ("m", 1, "s", "If one thread of a process crashes with an invalid memory access, usually", ["the whole process terminates", "only that thread terminates", "the OS restarts the thread", "nothing happens"], 0, "They share one address space and fault domain."),
    ("m", 1, "s", "Which is an advantage of multithreading?", ["Responsiveness and resource sharing", "Stronger isolation among threads", "Simpler programming without locks", "Lower memory per thread than none"], 0, "Isolation is weaker, not stronger."),
    ("m", 1, "s", "A multithreaded process with 5 threads has how many separate stacks?", ["5", "1", "6", "0"], 0, "One stack per thread."),
    ("m", 1, "s", "Global variables in a multithreaded program", ["are shared by all threads and need synchronisation", "are private to each thread", "are stored on the stack", "exist only in the main thread"], 0, "Races are possible."),
    ("m", 1, "s", "The data structure that stores a thread's registers and state is the", ["thread control block", "inode", "page table", "FAT"], 0, "Each thread has a TCB."),
    ("h", 2, "m", "Which of these are shared among threads of one process? (select all)", ["Open files", "Heap", "Registers", "Global variables"], [0, 1, 3], "Registers belong to each thread."),
])

C(S, "Threads & Multithreading", "Threading models", [
    ("e", 1, "s", "In which model are many user threads mapped to a single kernel thread?", ["many-to-one", "one-to-one", "many-to-many", "two-level"], 0, "That is the definition."),
    ("m", 1, "s", "Under many-to-one, a blocking system call by one thread", ["blocks all threads of the process", "blocks only that thread", "has no effect", "kills the process"], 0, "The kernel sees one thread."),
    ("m", 1, "s", "Which model can run threads of one process in parallel on a multiprocessor?", ["one-to-one", "many-to-one", "user-level only", "none"], 0, "Each user thread has its own kernel thread."),
    ("m", 1, "s", "A disadvantage of one-to-one is that", ["creating a user thread requires creating a kernel thread", "no parallelism", "one blocking call blocks all", "threads cannot be scheduled"], 0, "The number of threads is limited."),
    ("m", 1, "s", "User-level threads are scheduled by", ["a library in user space", "the kernel", "the hardware", "the shell"], 0, "The kernel is unaware of them."),
    ("m", 1, "s", "Switching between user-level threads", ["needs no system call", "always needs a system call", "needs a page-table change", "needs I/O"], 0, "It happens in the library."),
    ("m", 1, "s", "A thread pool is used to", ["limit threads and avoid repeated creation cost", "increase stack size", "create processes", "avoid scheduling"], 0, "Worker threads are reused."),
    ("h", 2, "s", "A many-to-many model with 8 user threads and 3 kernel threads on a 4-core CPU runs at most how many user threads at once?", ["3", "4", "8", "1"], 0, "At most the number of kernel threads (3 < 4 cores)."),
    ("m", 1, "s", "Linux implements threads using the", ["one-to-one model", "many-to-one model", "two-level only", "no model"], 0, "Each thread is a task known to the kernel."),
    ("m", 1, "s", "Which statement is TRUE about kernel-level threads?", ["The kernel can schedule them on different CPUs", "They are invisible to the OS", "They cannot block independently", "They need no stack"], 0, "The kernel sees and schedules each of them."),
])

C(S, "Inter-Process Communication", "IPC mechanisms", [
    ("e", 1, "s", "Which two basic models of IPC exist?", ["Shared memory and message passing", "Pipes and files only", "Threads and processes", "Signals and interrupts"], 0, "These are the two fundamental models."),
    ("m", 1, "s", "Which IPC method is generally the fastest on one machine?", ["Shared memory", "Message passing", "Sockets", "Files"], 0, "After setup, no kernel involvement."),
    ("m", 1, "s", "In message passing, a blocking send", ["waits until the message is received", "returns immediately", "never returns", "drops the message"], 0, "Synchronous send."),
    ("m", 1, "s", "Communication through a mailbox is", ["indirect communication", "direct communication", "shared memory", "a signal"], 0, "The sender names a mailbox, not a process."),
    ("m", 1, "s", "A link with zero capacity and blocking send and receive gives", ["a rendezvous", "an unbounded queue", "a pipe", "a signal"], 0, "Sender waits for the receiver."),
    ("m", 1, "s", "Which statement about shared memory is true?", ["Processes must synchronise their accesses themselves", "The OS synchronises all accesses automatically", "It works across machines", "It needs no initial system call"], 0, "The kernel only sets it up."),
    ("m", 1, "s", "Message passing is easier than shared memory for", ["distributed systems", "large data on one machine", "performance-critical code", "single threads"], 0, "No shared address space is needed."),
    ("m", 1, "s", "The producer–consumer problem with a bounded buffer is an example of", ["cooperating processes", "independent processes", "a deadlock", "a zombie"], 0, "The producer and consumer share information."),
    ("h", 2, "s", "With bounded capacity n in message passing, the sender blocks when", ["the link already holds n messages", "the receiver is blocked", "the link is empty", "the message is empty"], 0, "The queue is full."),
    ("m", 1, "s", "Remote procedure call (RPC) is an IPC mechanism that", ["makes a call to another machine look like a local procedure call", "uses signals", "uses shared pages", "is only for threads"], 0, "Stubs marshal the parameters."),
    ("m", 1, "s", "Which of the following is NOT a method of IPC?", ["Compiling", "Pipes", "Sockets", "Shared memory"], 0, "Compiling is not communication between processes."),
    ("m", 1, "s", "Cooperating processes need IPC mainly for", ["information sharing, speed-up and modularity", "removing the kernel", "reducing disk use", "creating zombies"], 0, "Classic reasons for cooperation."),
])

C(S, "Inter-Process Communication", "Pipes & signals", [
    ("e", 1, "s", "An ordinary pipe is", ["unidirectional", "bidirectional", "named in the file system", "a signal"], 0, "Data flows one way."),
    ("m", 1, "s", "After pipe(fd), the descriptor for reading is", ["fd[0]", "fd[1]", "fd[2]", "stdin always"], 0, "fd[0] read, fd[1] write."),
    ("m", 1, "s", "Ordinary pipes can be used between", ["related processes such as parent and child", "any two processes", "processes on different machines", "threads only"], 0, "Descriptors are inherited via fork."),
    ("m", 1, "s", "A FIFO (named pipe) differs from an ordinary pipe in that it", ["has a name in the file system and can connect unrelated processes", "is faster", "is a signal", "needs no kernel"], 0, "It persists as a file system object."),
    ("m", 1, "s", "Which signal cannot be caught or ignored?", ["SIGKILL", "SIGINT", "SIGTERM", "SIGUSR1"], 0, "SIGKILL (and SIGSTOP) always act."),
    ("m", 1, "s", "A reader process never sees end-of-file on a pipe if", ["another process still holds the write end open", "the pipe is empty", "the writer wrote nothing", "the reader closed its read end"], 0, "EOF needs all write ends closed."),
    ("m", 1, "s", "Ctrl-C in a terminal normally sends the signal", ["SIGINT", "SIGKILL", "SIGSEGV", "SIGCHLD"], 0, "Interrupt from keyboard."),
    ("m", 1, "s", "A signal handler is invoked", ["asynchronously, interrupting the process", "only at function calls", "only at process exit", "by the shell"], 0, "Delivery can occur at any instruction."),
    ("h", 2, "s", "Two-way communication between a parent and child using ordinary pipes needs", ["two pipes", "one pipe", "no pipes", "three pipes"], 0, "One pipe per direction."),
    ("m", 1, "s", "Which communication mechanism works between processes on different machines?", ["Sockets", "Ordinary pipes", "Shared memory", "Signals"], 0, "Sockets use network addresses."),
])
