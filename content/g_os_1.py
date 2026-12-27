"""Operating Systems · extra generators for concept-heavy sub-chapters: classification banks (each item is a different question)
and small numeric models. Every bank item is a fact that the lessons teach."""
import math

from content.kit import *

S = "OS"
T_CON, T_STR, T_MOD, T_SC, T_BOOT = "OS Concepts & Types", "OS Structure & Architecture", "Modes, Interrupts & Traps", "System Calls", "Booting & Startup"
T_PROC, T_IPC, T_FUND, T_MON, T_REC, T_RAG, T_PREV, T_SOFT = ("Process Concept & States", "Inter-Process Communication", "Scheduling Fundamentals", "Monitors & Classical Problems",
                                                              "Deadlock Detection & Recovery", "Deadlock Conditions & RAG", "Deadlock Prevention", "Software Solutions")


def mcq2(r, text, correct, wrongs, expl):
    if len(expl) < 60:
        expl = "The correct answer is %s. %s" % (correct, expl)
    return mcq(r, text, correct, wrongs, expl)


def bank(r, stem, items, labels, expl_fmt="%s"):
    """items: list of (feature, correct_label). stem contains %s for the feature."""
    f, a = r.choice(items)
    return mcq2(r, stem % f, a, [x for x in labels if x != a], expl_fmt % (a,) if "%s" in expl_fmt else expl_fmt)


def bank_x(r, stem, items, labels):
    f, a, e = r.choice(items)
    return mcq2(r, stem % f, a, [x for x in labels if x != a], e)


# ---------------------------------------------------------------- OS concepts & types
OSTYPES = ["Batch", "Multiprogrammed", "Time-sharing", "Real-time", "Distributed", "Embedded", "Network", "Multiprocessor (parallel)"]


@gen(S, T_CON, "OS types", n=40, diff="easy")
def os_types_bank(r):
    items = [("jobs with similar needs are grouped together and run one after another with no user interaction", "Batch", "Batch systems group similar jobs and run them without interaction."),
             ("several jobs are kept in memory and the CPU switches to another when one waits for I/O, to raise CPU utilisation", "Multiprogrammed", "Overlapping CPU and I/O is the aim of multiprogramming."),
             ("the CPU is switched between users so rapidly that each user gets quick, interactive response", "Time-sharing", "Time-sharing adds fast switching to give interactivity."),
             ("correct operation depends on completing tasks within strict deadlines", "Real-time", "Meeting deadlines defines real-time systems."),
             ("many independent computers communicate over a network and appear to users as one coherent system", "Distributed", "Distributed systems present a single system image."),
             ("the system runs in a dedicated device such as a washing machine controller, with limited resources and a fixed function", "Embedded", "Embedded systems are built into devices with fixed functions."),
             ("several processors share memory and the clock and are tightly coupled to increase throughput and reliability", "Multiprocessor (parallel)", "Tightly coupled multiple CPUs are multiprocessor systems."),
             ("the system provides file sharing, remote login and other services across computers, but each computer runs its own OS", "Network", "A network OS offers services over a network; machines stay independent."),
             ("a hard real-time example is an airbag controller because", "Real-time", "A missed deadline there is a failure."),
             ("the user submits a job on punched cards and collects the output hours later", "Batch", "No interaction during execution is typical of batch."),
             ("the degree of multiprogramming is the number of processes", "Multiprogrammed", "It is the number of processes in memory."),
             ("CPU scheduling with a short time quantum is used to give each user an interactive feel in a system of type", "Time-sharing", "Round-robin time slices serve interactive users.")]
    f, a, e = r.choice(items)
    if f.endswith("because") or f.startswith("the degree") or f.startswith("CPU scheduling"):
        text = "Which type of operating system is described by: %s?" % f.replace(" because", "") if f.endswith("because") else "In which type of operating system is this a key idea: %s?" % f
    else:
        text = "Which type of operating system is described by this statement: \"%s\"?" % f
    return mcq2(r, text, a, [x for x in OSTYPES if x != a], e)


@gen(S, T_CON, "OS types", n=30, diff="medium")
def cpu_util_mp(r):
    p, n = r.choice([0.5, 0.6, 0.7, 0.8, 0.9]), r.randint(2, 6)
    u = 1 - p ** n
    return nat(r, "Each process spends a fraction %s of its time waiting for I/O. With %d such independent processes in memory, what is the CPU utilisation (as a fraction, up to 3 decimals)?" % (fmt(p), n), round(u, 3), "Utilisation = 1 − p^n = 1 − %s^%d = %s." % (fmt(p), n, fmt(round(u, 3))), tol=0.001)


FUNCS = ["Process management", "Memory management", "File-system management", "I/O management", "Protection and security", "Resource allocation"]


@gen(S, T_CON, "Role & objectives", n=40, diff="easy")
def role_bank(r):
    items = [("deciding which process runs on the CPU next", "Process management", "CPU scheduling is part of process management."),
             ("deciding which parts of memory are in use and by whom, and loading and removing processes", "Memory management", "Tracking and allocating memory is memory management."),
             ("creating, deleting and organising files and directories on storage", "File-system management", "File creation, deletion and directories belong to the file system."),
             ("controlling devices through drivers and buffering transfers", "I/O management", "Drivers, buffering and caching are I/O management."),
             ("controlling the access of processes and users to resources", "Protection and security", "Access control is protection."),
             ("dividing CPU time, memory and devices among competing users and programs", "Resource allocation", "The OS acts as a resource manager."),
             ("suspending and resuming processes, and providing synchronisation and communication", "Process management", "Synchronisation and IPC are part of process management."),
             ("mapping virtual addresses and handling page faults", "Memory management", "Paging mechanisms belong to memory management."),
             ("keeping free-space information for the disk and mapping file names to blocks", "File-system management", "Allocation and free-space tracking are file-system tasks."),
             ("providing a uniform interface to different hardware devices", "I/O management", "That is the purpose of device drivers and the device-independent layer.")]
    f, a, e = r.choice(items)
    return mcq2(r, "Which operating-system function is described by: %s?" % f, a, [x for x in FUNCS if x != a], e)


# ---------------------------------------------------------------- structure
KERN = ["Monolithic kernel", "Microkernel", "Layered system", "Modular (loadable-module) kernel", "Hybrid kernel", "Exokernel"]


@gen(S, T_STR, "Kernel designs", n=40, diff="medium")
def kernel_bank(r):
    items = [("all OS services run in kernel mode in one address space, which is fast but a driver bug can crash the system", "Monolithic kernel", "Everything in one kernel space."),
             ("only the minimum (IPC, basic scheduling, address spaces) runs in the kernel, and other services run as user-level servers", "Microkernel", "Services outside the kernel communicate by message passing."),
             ("the OS is divided into levels, each built on the one below, with the hardware at level 0", "Layered system", "A layer uses only lower layers."),
             ("the kernel has core components and can load drivers and file systems dynamically, as Linux does", "Modular (loadable-module) kernel", "Object-oriented loadable modules."),
             ("a design combining a microkernel-style structure with in-kernel services for performance, as in Windows NT and macOS", "Hybrid kernel", "A compromise between monolithic and microkernel."),
             ("the kernel only multiplexes hardware securely and applications link library OSes that manage resources themselves", "Exokernel", "Minimal protection layer; policy in libraries."),
             ("the main drawback is the cost of user-to-kernel message passing between services", "Microkernel", "Each service call needs IPC."),
             ("its main drawback is that a defect in any component can bring down the whole kernel", "Monolithic kernel", "No isolation within the kernel."),
             ("the main difficulty is deciding how to order the functions into levels, and calls through many layers are slow", "Layered system", "Layer design and overhead."),
             ("adding a new service requires no kernel changes: the service runs as an ordinary user process, so it is easily extended and portable", "Microkernel", "Extensibility is its strength."),
             ("a classic example is the original UNIX with a large kernel and system-call interface", "Monolithic kernel", "The original UNIX kernel was monolithic."),
             ("Mach is an example of this design", "Microkernel", "Mach is the standard microkernel example.")]
    f, a, e = r.choice(items)
    return mcq2(r, "Which OS structure fits this description: %s?" % f, a, [x for x in KERN if x != a][:3], e)


VIRT = ["Type 1 (bare-metal) hypervisor", "Type 2 (hosted) hypervisor", "Container", "Full emulation", "Paravirtualization"]


@gen(S, T_STR, "Virtualization & hybrid kernels", n=40, diff="medium")
def virt_bank(r):
    items = [("runs directly on the hardware and hosts guest operating systems, as in VMware ESXi and Xen", "Type 1 (bare-metal) hypervisor", "It replaces the host OS."),
             ("runs as an application on a host OS and creates guest VMs, as VirtualBox does", "Type 2 (hosted) hypervisor", "It depends on the host OS."),
             ("shares the host kernel and isolates processes with namespaces and control groups, as Docker does", "Container", "No separate guest kernel."),
             ("the guest instruction set is simulated by software, allowing a different CPU architecture at much lower speed", "Full emulation", "Every instruction is interpreted."),
             ("the guest OS is modified to call the hypervisor instead of using privileged instructions", "Paravirtualization", "Guest cooperation improves speed."),
             ("starts in milliseconds and uses far less memory than a full VM because there is only one kernel", "Container", "No guest OS to boot."),
             ("each guest runs its own complete operating-system kernel on virtual hardware, which gives strong isolation", "Type 1 (bare-metal) hypervisor", "A VM contains a full OS."),
             ("a guest's privileged instruction is trapped by the hypervisor and emulated; the guest believes it is in kernel mode", "Type 1 (bare-metal) hypervisor", "Trap-and-emulate.")]
    f, a, e = r.choice(items)
    return mcq2(r, "Which technique is described: %s?" % f, a, [x for x in VIRT if x != a], e)


# ---------------------------------------------------------------- modes, interrupts
PRIV = [("Set the timer", True), ("Read the system clock", False), ("Disable interrupts", True), ("Issue an I/O instruction to a device", True), ("Switch to user mode", False),
        ("Modify the mode bit to kernel mode", True), ("Access a memory-management register", True), ("Read the program counter's value into a register", False), ("Perform an arithmetic add", False),
        ("Halt the CPU", True), ("Load the base register", True), ("Call a system call (trap instruction)", False), ("Clear memory belonging to another process", True), ("Load a value from the user's own memory", False)]


@gen(S, T_MOD, "Dual mode", n=40, diff="medium")
def priv_q(r):
    yes = [n for n, p in PRIV if p]
    no = [n for n, p in PRIV if not p]
    if r.random() < 0.5:
        a = r.choice(yes)
        return mcq2(r, "Which of the following instructions is privileged (executable only in kernel mode)?", a, r.sample(no, 3), "%s changes machine state that user programs must not control, so it is privileged." % a)
    a = r.choice(no)
    return mcq2(r, "Which of the following instructions may be executed in user mode?", a, r.sample(yes, 3), "%s is not a privileged operation, so user code may execute it." % a)


@gen(S, T_MOD, "Dual mode", n=30, diff="easy")
def mode_switch(r):
    n, k = r.randint(5, 80), r.randint(0, 10)
    return nat(r, "A user program makes %d system calls, each of which switches the CPU to kernel mode and back, and it is interrupted %d times by the timer (each interrupt also switches to kernel mode and back). How many mode switches (both directions counted) occur?" % (n, k), 2 * (n + k),
               "Each entry to the kernel needs two switches (in and out): 2 × (%d + %d) = %d." % (n, k, 2 * (n + k)))


EVENTS = [("A key is pressed on the keyboard", "Hardware interrupt (asynchronous)"), ("A program divides by zero", "Exception (trap) from the running instruction"), ("A process executes the instruction that requests a system call", "Software interrupt (trap)"),
          ("A page that is not in memory is referenced", "Exception (page fault)"), ("The timer expires", "Hardware interrupt (asynchronous)"), ("A disk completes a transfer", "Hardware interrupt (asynchronous)"),
          ("A program executes an illegal (undefined) opcode", "Exception (trap) from the running instruction"), ("A user program tries to execute a privileged instruction", "Exception (trap) from the running instruction"),
          ("A process calls read() on a file", "Software interrupt (trap)"), ("A network packet arrives", "Hardware interrupt (asynchronous)")]
EVL = ["Hardware interrupt (asynchronous)", "Exception (trap) from the running instruction", "Software interrupt (trap)", "Exception (page fault)"]


@gen(S, T_MOD, "Interrupts & traps", n=40, diff="easy")
def event_q(r):
    f, a = r.choice(EVENTS)
    return mcq2(r, "How is this event classified: \"%s\"?" % f, a, [x for x in EVL if x != a], "%s is handled as a %s." % (f, a.lower()))


@gen(S, T_MOD, "Interrupts & traps", n=40, diff="medium")
def intr_num(r):
    rate, cost, kind = r.choice([100, 250, 500, 1000, 2000]), r.choice([5, 10, 20, 50]), r.choice(["cpu", "ticks", "vec"])
    if kind == "cpu":
        return nat(r, "Interrupts arrive at %d per second and each takes %d µs of CPU time to service. What percentage of the CPU is spent on interrupts? (up to 2 decimals)" % (rate, cost), round(rate * cost / 1e4, 2), "%d × %d µs = %s ms per second = %s%%." % (rate, cost, fmt(rate * cost / 1000), fmt(round(rate * cost / 1e4, 2))), tol=0.01)
    if kind == "ticks":
        tick, run = r.choice([1, 2, 5, 10]), r.choice([100, 200, 500, 1000])
        return nat(r, "The timer interrupts every %d ms. How many timer interrupts occur while a process runs for %d ms?" % (tick, run), run // tick, "%d ms / %d ms = %d interrupts." % (run, tick, run // tick))
    n = r.choice([64, 128, 256])
    return nat(r, "An interrupt vector has %d entries of 4 bytes each. What is its size in bytes?" % n, 4 * n, "Table size = entries × entry size = %d × 4 = %d bytes." % (n, 4 * n))


# ---------------------------------------------------------------- system calls
SCT = ["Process control", "File management", "Device management", "Information maintenance", "Communication", "Protection"]
CALLS = [("fork()", "Process control"), ("exit()", "Process control"), ("wait()", "Process control"), ("exec()", "Process control"), ("open()", "File management"), ("read()", "File management"), ("write()", "File management"),
         ("close()", "File management"), ("unlink()", "File management"), ("ioctl()", "Device management"), ("request device", "Device management"), ("release device", "Device management"), ("getpid()", "Information maintenance"),
         ("time()", "Information maintenance"), ("set file attributes", "File management"), ("pipe()", "Communication"), ("shmget()", "Communication"), ("send message", "Communication"), ("chmod()", "Protection"),
         ("set permissions", "Protection"), ("allocate memory (brk/mmap)", "Process control")]


@gen(S, T_SC, "System call types", n=40, diff="easy")
def sc_type(r):
    f, a = r.choice(CALLS)
    return mcq2(r, "Which category of system call is %s?" % f, a, [x for x in SCT if x != a][:3], "%s is a %s system call." % (f, a.lower()))


@gen(S, T_SC, "System call mechanism", n=40, diff="medium")
def sc_mech(r):
    kind = r.choice(["tbl", "idx", "params", "block"])
    if kind == "tbl":
        n, e = r.choice([128, 256, 400, 512]), r.choice([4, 8])
        return nat(r, "A system-call table has %d entries of %d bytes each. What is the table size in bytes?" % (n, e), n * e, "The table holds one pointer per system call: %d × %d = %d bytes." % (n, e, n * e))
    if kind == "idx":
        base, n, e = r.choice([0x1000, 0x2000, 0x8000]), r.randint(3, 60), r.choice([4, 8])
        return nat(r, "A system-call table starts at address %d (decimal) and each entry is %d bytes. At what address is the entry for system call number %d (numbered from 0)?" % (base, e, n), base + n * e, "Address = base + number × entry size = %d + %d × %d = %d." % (base, n, e, base + n * e))
    if kind == "params":
        return mcq2(r, "Which method passes parameters to a system call when there are more parameters than registers?", "Store them in a block or table in memory and pass its address in a register", ["Always copy them to the disk", "Pass them only through the PC", "Use a separate interrupt per parameter"], "A block of parameters is passed by address, as in Linux.")
    items = [("The library routine wrapper (e.g. in C) around the system-call instruction", "hides the trap instruction from the programmer", ["is part of the kernel", "runs in kernel mode", "replaces the interrupt vector"]), ("The system-call number selects", "an entry in the system-call table", ["a disk block", "a page frame", "a process id"]),
             ("After the kernel finishes a system call it", "returns to the caller in user mode", ["stays in kernel mode for ever", "reboots", "kills the process"]), ("An API such as POSIX differs from the system-call interface in that it", "is a library-level interface that may use several system calls", ["is the kernel's internal code", "runs only in kernel mode", "has no relation to system calls"])]
    q, a, w = r.choice(items)
    return mcq2(r, q + "?" if not q.endswith("?") else q, a, w, "That is how the system-call mechanism works: the library traps into the kernel and the kernel dispatches through its table.")


# ---------------------------------------------------------------- booting
@gen(S, T_BOOT, "Booting", n=40, diff="medium")
def boot_q(r):
    kind = r.choice(["mbr", "order", "part", "which"])
    if kind == "mbr":
        part = r.randint(1, 4)
        return nat(r, "A 512-byte master boot record has a 2-byte signature and a partition table of %d entries of 16 bytes (the rest is boot code). How many bytes are left for the boot code?" % part, 512 - 2 - 16 * part, "512 − 2 − %d × 16 = %d bytes." % (part, 512 - 2 - 16 * part))
    if kind == "part":
        return nat(r, "How many primary partitions can a classic MBR disk describe in its partition table?", 4, "The MBR has room for four 16-byte partition entries.")
    if kind == "order":
        steps = ["Firmware (BIOS/UEFI) runs power-on self test", "Bootstrap loader is read from the boot sector", "Kernel is loaded into memory", "Kernel initialises and starts the first process", "User login prompt appears"]
        i = r.randint(0, 3)
        return mcq2(r, "Which step comes immediately after: \"%s\"?" % steps[i], steps[i + 1], [x for j, x in enumerate(steps) if j != i + 1][:3], "The usual boot order is: %s." % "; ".join(steps))
    items = [("The small program stored in firmware that starts the boot process when power is applied", "bootstrap program in ROM/firmware"), ("The first process created by the kernel on Unix, with PID 1", "init (systemd)"), ("The program that loads the OS kernel from disk into memory, for example GRUB", "boot loader"),
             ("Where the first sector of the boot disk with the loader is held in a classic PC", "master boot record")]
    q, a = r.choice(items)
    opts = ["bootstrap program in ROM/firmware", "init (systemd)", "boot loader", "master boot record", "device driver"]
    return mcq2(r, q + " is the", a, [x for x in opts if x != a][:3], "That is the role of the %s in booting." % a)


# ---------------------------------------------------------------- process basics & IPC
PCBL = ["Process state", "Program counter", "CPU registers", "Memory-management information", "Accounting information", "I/O status information", "CPU-scheduling information"]
NOTPCB = ["The complete source code of the program", "The contents of the disk", "The user's password file", "The compiler's symbol table"]


@gen(S, T_PROC, "Process basics", n=40, diff="easy")
def pcb_q(r):
    if r.random() < 0.5:
        a = r.choice(NOTPCB)
        return mcq2(r, "Which of the following is NOT stored in a process control block?", a, r.sample(PCBL, 3), "A PCB holds process state, program counter, registers, scheduling, memory, accounting and I/O information; %s is not part of it." % a.lower())
    a = r.choice(PCBL)
    return mcq2(r, "Which of the following is stored in a process control block?", a, r.sample(NOTPCB, 3), "%s is one of the fields kept in the PCB." % a)


SECT = [("Local variables and function call frames", "Stack"), ("Dynamically allocated memory (malloc)", "Heap"), ("Global and static variables", "Data section"), ("The program's executable instructions", "Text section")]


@gen(S, T_PROC, "Process basics", n=30, diff="easy")
def layout_q(r):
    f, a = r.choice(SECT)
    return mcq2(r, "In which section of a process's address space are %s kept?" % f, a, [x for _, x in SECT if x != a], "%s are stored in the %s." % (f, a.lower()))


@gen(S, T_IPC, "IPC mechanisms", n=40, diff="medium")
def ipc_bank(r):
    items = [("is faster because after setting up it needs no kernel intervention for each transfer", "Shared memory", "Only the set-up uses system calls."),
             ("is easier to use between machines and avoids conflicts because the kernel does the transfer", "Message passing", "Works across a network and needs no synchronisation by the user."),
             ("needs the processes to synchronise their own access to avoid race conditions", "Shared memory", "The OS does not control accesses."),
             ("uses send() and receive() primitives", "Message passing", "Those are the primitives."),
             ("requires a system call for every message", "Message passing", "The kernel mediates each transfer."),
             ("is useful for exchanging small amounts of data and handles synchronisation automatically in blocking mode", "Message passing", "Blocking send/receive synchronises.")]
    f, a, e = r.choice(items)
    return mcq2(r, "Which IPC model %s?" % f, a, [x for x in ["Shared memory", "Message passing", "Neither", "Both identically"] if x != a][:3], e)


@gen(S, T_IPC, "IPC mechanisms", n=30, diff="medium")
def ipc_num(r):
    n = r.randint(4, 40)
    k = r.choice(["circ", "msg", "link"])
    if k == "circ":
        return nat(r, "Producer and consumer share a circular buffer of %d slots using only the variables `in` and `out` (full when (in+1) mod N == out). What is the maximum number of items the buffer can hold?" % n, n - 1, "One slot is sacrificed to distinguish full from empty: N − 1 = %d." % (n - 1))
    if k == "msg":
        return nat(r, "A zero-capacity (rendezvous) message channel is used. How many messages can be buffered in the channel?", 0, "With zero capacity the sender must wait for the receiver; no message is stored.")
    p = r.randint(2, 12)
    return nat(r, "With direct communication, a separate link is established between each pair of communicating processes. How many links are needed for %d processes if every pair communicates?" % p, p * (p - 1) // 2, "Each pair needs one link: C(%d, 2) = %d." % (p, p * (p - 1) // 2))


# ---------------------------------------------------------------- scheduling criteria
CRIT = ["CPU utilisation", "Throughput", "Turnaround time", "Waiting time", "Response time"]


@gen(S, T_FUND, "Scheduling criteria", n=40, diff="easy")
def crit_bank(r):
    items = [("the time from submission of a request until the first response is produced", "Response time"), ("the total time from submission to completion, including waiting, executing and I/O", "Turnaround time"),
             ("the sum of the periods spent waiting in the ready queue", "Waiting time"), ("the number of processes completed per unit time", "Throughput"), ("the fraction of time the CPU is busy", "CPU utilisation"),
             ("the criterion that matters most for interactive users", "Response time"), ("the criterion that batch systems care most about, along with throughput", "Turnaround time")]
    f, a = r.choice(items)
    return mcq2(r, "Which scheduling criterion is %s?" % f, a, [x for x in CRIT if x != a][:3], "%s is %s." % (a, f))


# ---------------------------------------------------------------- monitors
@gen(S, T_MON, "Monitors", n=60, diff="hard", marks=2)
def cond_sim(r):
    w = 0
    steps, ops = [], []
    for _ in range(r.randint(5, 8)):
        o = r.choice(["wait", "wait", "signal"])
        ops.append(o)
    lost = 0
    for o in ops:
        if o == "wait":
            w += 1
        elif w:
            w -= 1
        else:
            lost += 1
    kind = r.choice(["waiting", "lost"])
    text = "On a monitor condition variable the following operations are performed in order by different processes: %s. Each wait blocks its caller, and a signal wakes one waiting process if any (otherwise it is lost)." % ", ".join(ops)
    if kind == "waiting":
        return nat(r, text + " How many processes are still waiting at the end?", w, "Count blocked processes: waits add one, a signal removes one only if someone is waiting. Final waiting = %d." % w)
    return nat(r, text + " How many signals are lost (no process was waiting)?", lost, "A signal with an empty queue has no effect; counting them over the sequence gives %d." % lost)


@gen(S, T_MON, "Monitors", n=30, diff="medium")
def mon_bank(r):
    items = [("Under Hoare semantics, after P signals a waiting process Q,", "Q runs immediately and P waits", "The signaller yields."), ("Under Mesa semantics, after P signals a waiting process Q,", "P continues and Q becomes ready", "Q must recheck its condition."),
             ("A waiting process in a monitor must use a while loop in", "Mesa semantics", "The condition may have changed before it runs."), ("The wait operation on a condition variable", "releases the monitor lock while blocking", "Otherwise nobody could signal."),
             ("A semaphore differs from a condition variable because the semaphore", "remembers signals in its counter", "Condition variables have no memory."), ("Java's synchronized methods with wait/notify implement", "a monitor with Mesa semantics", "Notified threads recheck conditions.")]
    f, a, e = r.choice(items)
    wrong = [x[1] for x in items if x[1] != a]
    return mcq2(r, f + "?" if not f.endswith("?") else f, a, r.sample(wrong, 3), e)


LIVE = ["Deadlock", "Livelock", "Starvation", "Priority inversion"]


@gen(S, T_MON, "Liveness failures", n=40, diff="medium")
def live_bank(r):
    items = [("two threads each hold a lock and wait for the lock held by the other", "Deadlock", "A circular wait with all threads blocked."),
             ("two threads repeatedly back off and retry at the same moment, so neither ever acquires both locks, but both keep running", "Livelock", "Active but no progress."),
             ("a thread with the lowest priority is never scheduled because higher-priority threads keep arriving", "Starvation", "Indefinite postponement."),
             ("a high-priority thread waits for a lock held by a low-priority thread that is preempted by a medium-priority thread", "Priority inversion", "The high thread effectively waits for the medium one."),
             ("a reader-preference lock keeps writers waiting forever while readers keep arriving", "Starvation", "Writers are bypassed indefinitely."),
             ("all five philosophers pick up their left chopstick and wait for the right one", "Deadlock", "Circular wait."),
             ("a fix for this problem is priority inheritance", "Priority inversion", "The holder inherits the waiter's priority."),
             ("a fix for this problem is aging, which raises the priority of waiting processes", "Starvation", "Waiting priority rises."),
             ("a fix for this problem is random back-off before retrying", "Livelock", "Randomness breaks symmetry."),
             ("two cars meet on a narrow bridge and each reverses to let the other pass, then both advance again, repeatedly", "Livelock", "Each reacts to the other without progress.")]
    f, a, e = r.choice(items)
    return mcq2(r, "Which problem is this: %s?" % f, a, [x for x in LIVE if x != a], e)


# ---------------------------------------------------------------- deadlock extras
CONDS = ["Mutual exclusion", "Hold and wait", "No preemption", "Circular wait"]


@gen(S, T_RAG, "Deadlock conditions", n=40, diff="easy")
def cond_bank(r):
    items = [("A printer can be used by only one process at a time", "Mutual exclusion"), ("A process holds a tape drive and requests a printer that another process holds", "Hold and wait"),
             ("The OS cannot forcibly take a resource from the process that holds it", "No preemption"), ("P1 waits for P2, P2 waits for P3 and P3 waits for P1", "Circular wait"),
             ("A lock can be released only by the thread that acquired it, never by the system", "No preemption"), ("A thread holds lock A and then requests lock B", "Hold and wait"),
             ("The resource is non-shareable by nature, like a write lock", "Mutual exclusion"), ("Threads wait in a closed chain, each for a resource of the next", "Circular wait")]
    f, a = r.choice(items)
    return mcq2(r, "Which necessary condition for deadlock is illustrated by: \"%s\"?" % f, a, [x for x in CONDS if x != a], "The statement illustrates the condition %s." % a.lower())


POLS = [("Each process must request all its resources before it begins execution", "Hold and wait", "Utilisation is low and a process may starve"),
        ("A process requesting a resource that is unavailable must first release all it holds", "Hold and wait", "Low utilisation and possible starvation"),
        ("If a process requests a resource that is held by a waiting process, the resource is taken from the waiter", "No preemption", "Works only when state can be saved and restored"),
        ("Resource types are numbered and requests must be made in increasing order", "Circular wait", "The numbering may not suit the natural order of use"),
        ("Spool the printer so that jobs queue for the physical device", "Mutual exclusion", "Not all resources can be spooled")]


@gen(S, T_PREV, "Prevention", n=40, diff="medium")
def prev_bank(r):
    f, a, d = r.choice(POLS)
    if r.random() < 0.5:
        return mcq2(r, "Deadlock prevention policy: \"%s.\" Which necessary condition does it remove?" % f, a, [x for x in CONDS if x != a], "The policy makes %s impossible." % a.lower())
    return mcq2(r, "Deadlock prevention policy: \"%s.\" What is a drawback of this policy?" % f, d, [x[2] for x in POLS if x[2] != d][:3], "%s is the drawback of this approach." % d)


@gen(S, T_PREV, "Prevention", n=30, diff="medium")
def order_num(r):
    k = r.randint(3, 6)
    nums = sorted(r.sample(range(1, 20), k))
    names = ["Tape", "Disk", "Printer", "Scanner", "Plotter", "Modem"][:k]
    held = r.randint(0, k - 1)
    cur = nums[held]
    allowed = [names[i] for i in range(k) if nums[i] > cur]
    q = "Resources are numbered %s and must be requested in increasing order of number. A process holds the %s (number %d). Which resources may it request next? How many of them?" % (", ".join("%s = %d" % (n, v) for n, v in zip(names, nums)), names[held], cur)
    return nat(r, q.replace("Which resources may it request next? How many of them?", "How many resources may it request next?"), len(allowed), "Only resources numbered above %d are allowed: %s, i.e. %d." % (cur, ", ".join(allowed) or "none", len(allowed)))


@gen(S, T_REC, "Deadlock recovery", n=40, diff="medium")
def rec_num(r):
    k = r.choice(["victim", "runs", "cost"])
    if k == "victim":
        n = r.randint(3, 5)
        costs = r.sample(range(5, 60), n)
        i = costs.index(min(costs))
        return mcq2(r, "Deadlocked processes P1 … P%d have recovery costs (work lost, in minutes) %s. Choosing the cheapest single victim, which process is aborted first?" % (n, costs), "P%d" % (i + 1), ["P%d" % (j + 1) for j in range(n) if j != i][:3], "The minimum cost is %d, for P%d." % (min(costs), i + 1))
    if k == "runs":
        n = r.randint(2, 6)
        return nat(r, "A deadlock involves %d processes and the system terminates them one at a time until the deadlock disappears, and the deadlock is gone only after the last one is terminated. How many times is the detection algorithm run after each termination (once per termination)?" % n, n, "The detection algorithm is rerun after each of the %d terminations." % n)
    a, b = r.randint(2, 9), r.randint(10, 60)
    return nat(r, "A process has been rolled back %d times as a deadlock victim. The cost of choosing it is its work done (%d min) plus 10 × (number of rollbacks). What is its cost?" % (a, b), b + 10 * a, "Cost = %d + 10 × %d = %d; counting rollbacks makes frequently chosen processes expensive." % (b, a, b + 10 * a))


# ---------------------------------------------------------------- software solutions
@gen(S, T_SOFT, "Naive solutions", n=40, diff="medium")
def naive_bank(r):
    items = [("Two processes use a single `lock` variable: test it in a loop, then set it to 1 and enter", "Mutual exclusion can be violated", "Both may see lock = 0 before either sets it."),
             ("Two processes strictly alternate using `turn`", "Progress is violated", "A process outside the CS can block the other."),
             ("Each process sets its own flag first, then waits while the other's flag is set", "Both processes can wait forever", "They can deadlock."),
             ("Each process waits while the other's flag is set, then sets its own flag and enters", "Mutual exclusion can be violated", "Both may pass the test before either sets its flag."),
             ("Peterson's algorithm for two processes", "Satisfies mutual exclusion, progress and bounded waiting", "It satisfies all three."),
             ("Lamport's bakery algorithm", "Works for any number of processes", "It orders processes by ticket numbers.")]
    f, a, e = r.choice(items)
    wrong = [x[1] for x in items if x[1] != a]
    return mcq2(r, "What can be said about this scheme? %s." % f, a, r.sample(wrong, 3), e)


@gen(S, T_SOFT, "Peterson & Dekker", n=30, diff="medium")
def peterson_bank(r):
    items = [("A shared variable that breaks the tie when both processes want to enter is", "turn", ["flag[0]", "lock", "counter"]), ("Peterson's algorithm uses", "a flag array and a turn variable", ["a semaphore and a mutex", "test-and-set", "interrupt disabling"]),
             ("The first correct software solution for two processes was by", "Dekker", ["Peterson", "Lamport", "Dijkstra's banker"]), ("Peterson's algorithm may fail on modern CPUs because of", "memory reordering", ["small caches", "large pages", "slow disks"]),
             ("Peterson's solution handles", "two processes", ["any number of processes", "one process", "only interrupts"]), ("In Peterson's algorithm a process waits while", "the other's flag is true and turn is the other's", ["its own flag is false", "turn is its own", "both flags are false"])]
    q, a, w = r.choice(items)
    return mcq2(r, q + "?" if not q.endswith("?") else q, a, w, "That is how Peterson's algorithm is defined.")


# ---------------------------------------------------------------- extra variety: booting, structure
@gen(S, T_BOOT, "Booting", n=60, diff="medium")
def chs_lba(r):
    H, Sp = r.choice([(4, 63), (16, 63), (255, 63), (8, 32), (2, 18)])
    c, h, s = r.randint(0, 50), r.randint(0, H - 1), r.randint(1, Sp)
    lba = (c * H + h) * Sp + (s - 1)
    kind = r.choice(["lba", "c"])
    if kind == "lba":
        return nat(r, "A disk has %d heads and %d sectors per track (sectors are numbered from 1; cylinders and heads from 0). The boot code is at cylinder %d, head %d, sector %d. What is its logical block address, LBA = (C × H + h) × S + (s − 1)?" % (H, Sp, c, h, s), lba,
                   "LBA = (%d × %d + %d) × %d + (%d − 1) = %d." % (c, H, h, Sp, s, lba))
    return nat(r, "A disk has %d heads and %d sectors per track. Which cylinder contains logical block %d (cylinders numbered from 0)?" % (H, Sp, lba), c, "Cylinder = ⌊LBA / (H × S)⌋ = ⌊%d / %d⌋ = %d." % (lba, H * Sp, c))


@gen(S, T_BOOT, "Booting", n=40, diff="easy")
def boot_bank2(r):
    items = [("UEFI differs from the legacy BIOS in that it", "supports GPT disks larger than 2 TB and a pre-OS environment", ["is limited to four 16-bit registers", "cannot load an operating system", "needs a floppy disk"]),
             ("The legacy BIOS looks for the boot loader in", "the first sector (MBR) of the boot device", ["the last sector of the disk", "the swap area", "the TLB"]),
             ("A secondary (multi-stage) boot loader is needed because", "the first sector is only 512 bytes, too small to load a kernel", ["the kernel is stored in RAM", "the CPU has no memory", "BIOS cannot read disks"]),
             ("After loading, the kernel starts", "the first user process (init/systemd, PID 1)", ["the BIOS", "the file system check only", "the page replacement daemon"]),
             ("A live CD or network boot (PXE) differs from a normal boot in that", "the kernel is loaded from another medium or from the network", ["no kernel is used", "the CPU is not started", "the BIOS is replaced by the TLB"]),
             ("Firmware code lives in", "non-volatile memory (ROM/flash)", ["the swap file", "the disk cache only", "the page table"]),
             ("The power-on self-test (POST) checks", "that the basic hardware such as memory and CPU works", ["that all files are consistent", "that the user is authorised", "that the swap is empty"]),
             ("A system that can start one of several operating systems by letting the user pick has", "a multi-boot (dual-boot) loader", ["no boot loader", "a hypervisor only", "two kernels in the same process"])]
    q, a, w = r.choice(items)
    return mcq2(r, q + "?", a, w, "That is how the boot process works.")


@gen(S, T_STR, "Kernel designs", n=40, diff="medium")
def kernel_num(r):
    k = r.choice(["ipc", "layers", "calls"])
    if k == "ipc":
        n, mono, msg = r.randint(2, 20), r.choice([1, 2, 3]), r.choice([5, 8, 10, 15])
        return nat(r, "A service request costs %d µs in a monolithic kernel (a plain function call). In a microkernel the same request needs %d message exchanges (each costing %d µs) between servers. How many µs does the request take in the microkernel? (Answer for one request; there are %d such requests but give the cost of one.)" % (mono, n, msg, n) if False else
                   "A service request costs %d µs in a monolithic kernel. In a microkernel the same request needs %d message exchanges costing %d µs each. How many µs does one request cost in the microkernel?" % (mono, n, msg), n * msg, "%d messages × %d µs = %d µs." % (n, msg, n * msg))
    if k == "layers":
        n, c = r.randint(3, 8), r.choice([1, 2, 5])
        return nat(r, "In a layered OS each call from the top layer passes through every layer down to the bottom, adding %d µs per layer boundary. With %d layers, how many boundaries does a request cross and what is the added cost in µs? Give the added cost." % (c, n), (n - 1) * c, "A request crosses %d − 1 = %d boundaries at %d µs each: %d µs." % (n, n - 1, c, (n - 1) * c))
    f, m = r.randint(1000, 9000), r.choice([2, 3, 4])
    return nat(r, "A monolithic kernel serves %d requests per second. A redesign as a microkernel slows each request by a factor of %d. How many requests per second does it serve?" % (f, m), f // m if f % m == 0 else round(f / m, 1), "Throughput falls in proportion: %d / %d = %s." % (f, m, fmt(round(f / m, 1))), tol=0.1)
