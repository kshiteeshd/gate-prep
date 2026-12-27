"""Operating Systems · Module 1 (fundamentals and system calls): curated conceptual questions."""
from content.kit import C

S = "OS"

C(S, "OS Concepts & Types", "Role & objectives", [
    ("e", 1, "s", "Which of the following is NOT a function of an operating system?", ["Compiling source programs into object code", "Process management", "Memory management", "File management"], 0, "Compilers are system programs that run on the OS, not OS functions."),
    ("e", 1, "s", "Dividing the CPU time among several programs is the OS acting as a", ["resource manager", "compiler", "assembler", "linker"], 0, "Allocation of a shared resource is resource management."),
    ("e", 1, "s", "The part of the OS that always stays in main memory is the", ["kernel", "shell", "compiler", "editor"], 0, "The kernel is the resident core."),
    ("m", 1, "s", "The principle that a policy should not be hard-wired into the mechanism is called", ["separation of policy and mechanism", "data independence", "spooling", "swapping"], 0, "Keeping them apart lets policies change without rewriting mechanisms."),
    ("m", 1, "s", "A shell can be replaced by a different one because it is", ["an ordinary user-mode program", "part of the BIOS", "a hardware feature", "a kernel thread"], 0, "Anything outside the kernel is replaceable."),
    ("m", 1, "m", "Which are objectives of an operating system? (select all)", ["Convenience for the user", "Efficient use of hardware", "Ability to evolve", "Maximum size of the kernel"], [0, 1, 2], "The three classic objectives are convenience, efficiency and the ability to evolve."),
    ("m", 1, "s", "Spooling is mainly used to", ["overlap the I/O of one job with the computation of another", "compile programs faster", "swap pages", "protect memory"], 0, "Spooling queues output (or input) on disk so slow devices do not stall the CPU."),
    ("m", 1, "s", "Which of these is an example of the OS as an extended (virtual) machine?", ["A file API that hides disk geometry", "Allocating the CPU to a process", "Balancing memory use", "Choosing a page to evict"], 0, "Abstractions such as files hide hardware details."),
    ("h", 2, "s", "Which statement about the kernel and system programs is correct?", ["Utilities such as ls and compilers are system programs outside the kernel", "All system programs run in kernel mode", "The kernel is a system program run by the shell", "A kernel exists only in time-sharing systems"], 0, "System programs use system calls like any user program."),
    ("m", 1, "s", "Which of the following needs the operating system to guarantee fairness and protection among users?", ["Resource management", "Syntax analysis", "Code generation", "Linking"], 0, "Fair sharing and protection are part of resource management."),
    ("e", 1, "s", "A program that translates high-level code to machine code is", ["a system program, not part of the kernel", "the kernel", "the scheduler", "an interrupt handler"], 0, "A compiler is just another program."),
    ("m", 1, "s", "Accounting information in an OS (who used how much CPU and disk) is kept mainly to", ["bill users and plan capacity", "speed up the CPU", "protect memory", "boot the system"], 0, "Usage statistics support billing and tuning."),
])

C(S, "OS Concepts & Types", "OS types", [
    ("e", 1, "s", "Which OS type processes similar jobs in groups without user interaction?", ["Batch", "Time-sharing", "Real-time", "Distributed"], 0, "That is the definition of batch processing."),
    ("e", 1, "s", "The main purpose of multiprogramming is to", ["keep the CPU busy while some jobs wait for I/O", "give each user a private computer", "meet deadlines", "reduce disk size"], 0, "CPU utilisation."),
    ("m", 1, "s", "Time-sharing differs from simple multiprogramming because it", ["uses timer-driven preemption to give quick response", "needs no memory", "has only one process", "ignores I/O"], 0, "Short time slices give interactive response."),
    ("m", 1, "s", "In a hard real-time system", ["missing a deadline is a system failure", "deadlines are only desirable", "no scheduling is needed", "virtual memory is mandatory"], 0, "Correctness includes timing."),
    ("m", 1, "s", "Which pair is correctly matched?", ["Soft real-time – video streaming", "Hard real-time – web browsing", "Batch – interactive editing", "Time-sharing – no preemption"], 0, "Streaming tolerates the occasional late frame."),
    ("m", 1, "s", "A distributed operating system", ["makes a collection of networked computers appear as one system", "runs only on one computer", "has no kernel", "is always real-time"], 0, "Transparency is its goal."),
    ("m", 1, "s", "A multiprogramming system keeps n independent jobs in memory, each waiting for I/O a fraction p of the time. The CPU is idle with probability", ["pⁿ", "np", "1 − pⁿ", "p/n"], 0, "The CPU is idle only if all n jobs wait at once."),
    ("m", 1, "n", "Each job waits for I/O 50% of its time. With 3 jobs in memory, what is the CPU utilisation in percent? (independent jobs)", None, 87.5, "Utilisation = 1 − 0.5³ = 0.875 = 87.5%.", 0.01),
    ("h", 2, "n", "Jobs spend 80% of their time waiting for I/O. What is the minimum number of jobs that must be kept in memory so that CPU utilisation is at least 90%?", None, 11, "1 − 0.8ⁿ ≥ 0.9 means 0.8ⁿ ≤ 0.1, so n ≥ ln 0.1 / ln 0.8 = 10.3. The smallest integer is 11."),
    ("m", 1, "s", "Symmetric multiprocessing (SMP) means", ["every CPU runs both OS and user code and shares memory", "one CPU runs the OS only", "CPUs have private memory and no shared bus", "only one CPU is active"], 0, "In asymmetric systems a master CPU runs the kernel."),
    ("m", 1, "s", "Which statement is true of embedded operating systems?", ["They are designed for fixed functions with limited memory and power", "They always support multiple users", "They cannot be real-time", "They must have a GUI"], 0, "Resource limits and dedicated tasks define them."),
    ("e", 1, "s", "Interactive response is the primary goal of", ["time-sharing systems", "batch systems", "offline processing", "tape systems"], 0, "Users expect an immediate reply."),
])

C(S, "OS Structure & Architecture", "Kernel designs", [
    ("e", 1, "s", "In which design does the whole OS run in one address space in kernel mode?", ["Monolithic kernel", "Microkernel", "Virtual machine", "Exokernel only"], 0, "Monolithic means all services in one kernel."),
    ("e", 1, "s", "The microkernel approach keeps in the kernel", ["only the minimal services: memory, scheduling and IPC", "all file systems", "all drivers", "the GUI"], 0, "Everything else is moved to user-mode servers."),
    ("m", 1, "s", "A disadvantage of microkernels is", ["message-passing overhead", "poor portability", "all drivers in kernel mode", "no security"], 0, "Each service request becomes messages through the kernel."),
    ("m", 1, "s", "An advantage of microkernels is that", ["a failing user-level server does not crash the kernel", "system calls are the fastest possible", "no IPC is needed", "the kernel is large"], 0, "Services are isolated in user space."),
    ("m", 1, "s", "Which of these systems is typically monolithic?", ["Linux", "MINIX", "QNX", "Mach"], 0, "Linux is monolithic with loadable modules."),
    ("m", 1, "s", "In a strictly layered OS, a layer", ["uses only the services of lower layers", "may call any layer", "calls only higher layers", "has no interface"], 0, "This ordering simplifies design and debugging."),
    ("h", 2, "s", "Which is a real difficulty of the layered approach?", ["Deciding the order of layers that depend on one another", "It cannot be debugged", "It is always fastest", "It needs hardware support"], 0, "Circular dependencies make the ordering hard."),
    ("m", 1, "m", "Which statements about microkernels are true? (select all)", ["Services such as the file system run in user mode", "Processes communicate by message passing", "They are generally slower than monolithic kernels for system-intensive work", "All drivers are compiled into the kernel"], [0, 1, 2], "The last statement describes a monolithic kernel."),
    ("h", 2, "n", "In a microkernel a file read needs 4 message transfers through the kernel (request in, request forward, reply in, reply forward), each costing 2 mode switches. A monolithic system uses 1 system call costing 2 mode switches. How many more mode switches does the microkernel need?", None, 6, "Microkernel 4 × 2 = 8; monolithic 2; difference 6."),
    ("m", 1, "s", "A kernel that can be extended by loading code at run time but keeps all code in kernel mode is", ["a monolithic kernel with modules", "a microkernel", "a layered kernel", "a hypervisor"], 0, "Modules run in the kernel address space."),
    ("m", 1, "s", "The use of the same interface for user-space servers and applications to talk to each other in a microkernel is", ["message passing", "shared page tables", "system-call tables only", "signals"], 0, "IPC by messages is the basic microkernel primitive."),
    ("e", 1, "s", "Which structure offers the best performance for system calls?", ["Monolithic", "Microkernel", "Layered with many layers", "Virtual machine"], 0, "Services call each other directly without message passing."),
])

C(S, "OS Structure & Architecture", "Virtualization & hybrid kernels", [
    ("e", 1, "s", "A hypervisor is software that", ["creates and runs virtual machines", "compiles kernels", "manages files only", "boots hardware"], 0, "It multiplexes hardware among guests."),
    ("m", 1, "s", "A type 1 hypervisor", ["runs directly on the hardware", "runs as an application on a host OS", "is a container engine", "is part of a browser"], 0, "Bare-metal hypervisors such as Xen."),
    ("m", 1, "s", "VirtualBox running on Windows is a", ["type 2 hypervisor", "type 1 hypervisor", "microkernel", "container"], 0, "It runs as an application on a host OS."),
    ("m", 1, "s", "Containers differ from virtual machines because containers", ["share the host kernel", "have their own kernel each", "emulate hardware", "need a hypervisor"], 0, "They isolate processes using namespaces and cgroups."),
    ("m", 1, "s", "The main benefit of running several guests on one host is", ["isolation and better hardware utilisation", "faster I/O than native", "no need for memory", "no need for an OS"], 0, "Consolidation with isolation."),
    ("m", 1, "s", "When a guest kernel executes a privileged instruction, a trap-and-emulate hypervisor", ["traps it and emulates its effect", "ignores it", "executes it on the real hardware unchanged", "terminates the VM"], 0, "The guest runs deprivileged; the hypervisor emulates the instruction."),
    ("h", 2, "s", "Para-virtualisation differs from full virtualisation in that the guest", ["is modified to call the hypervisor (hypercalls)", "is unmodified", "runs without a kernel", "uses no memory"], 0, "Cooperation avoids costly trapping."),
    ("m", 1, "s", "Which kernel type mixes a microkernel structure with some services in kernel mode for speed?", ["Hybrid", "Monolithic", "Layered", "Exokernel"], 0, "The Windows NT family is an example."),
    ("m", 1, "s", "The Java Virtual Machine is an example of a", ["process (application) virtual machine", "type 1 hypervisor", "container", "boot loader"], 0, "It runs bytecode as one process."),
    ("m", 1, "s", "A kernel exploit inside one container could affect other containers on the same host because", ["they share one kernel", "they share a hypervisor", "they share a CPU register file", "they share a BIOS"], 0, "No separate guest kernels exist."),
    ("m", 1, "s", "Which is a loadable kernel module's address space?", ["The kernel's own address space", "A separate user address space", "A hypervisor address space", "ROM"], 0, "Modules are linked into the running kernel."),
    ("m", 1, "s", "Snapshots and live migration are easy with virtual machines because", ["the whole machine state is a software object", "VMs have no memory", "the hypervisor has no state", "hardware stores it"], 0, "CPU, memory and device state can be saved and moved."),
])

C(S, "Modes, Interrupts & Traps", "Dual mode", [
    ("e", 1, "s", "Dual-mode operation is provided to", ["protect the OS and other programs from user programs", "speed up arithmetic", "increase memory", "compress files"], 0, "User code cannot execute privileged operations."),
    ("e", 1, "s", "Which instruction is privileged?", ["Enable or disable interrupts", "Add", "Compare", "Jump"], 0, "Interrupt control affects the whole system."),
    ("m", 1, "m", "Which of the following instructions should be privileged? (select all)", ["Set the timer value", "Switch to kernel mode by a trap", "Modify the mode bit", "Read the system clock", "Turn off interrupts"], [0, 2, 4], "Setting the timer, changing the mode bit and turning interrupts off can damage the whole system. A trap is the legal way into the kernel and reading the clock is harmless."),
    ("m", 1, "s", "Which of the following needs hardware support to implement protection?", ["Dual mode of operation", "Compiler optimisation", "File naming", "Shell scripting"], 0, "The mode bit is a hardware feature."),
    ("m", 1, "s", "A user-mode program attempts an I/O instruction. What happens?", ["A trap to the OS occurs", "The I/O executes normally", "The CPU halts permanently", "The mode becomes kernel permanently"], 0, "I/O instructions are privileged."),
    ("m", 1, "s", "The CPU protection mechanism that prevents a process from running forever uses a", ["timer", "mode register", "stack", "cache"], 0, "The timer interrupt returns control to the OS."),
    ("m", 1, "s", "A user program can obtain OS services only through", ["system calls", "direct device access", "modifying the interrupt vector", "setting the mode bit"], 0, "System calls are the controlled gateway."),
    ("h", 2, "s", "Which of these is NOT needed to ensure memory protection between processes?", ["Privileged base/limit (or page-table) register updates", "Hardware checking of each address", "Kernel control of mapping registers", "A larger disk"], 3, "Disk size is irrelevant to memory protection."),
    ("m", 1, "s", "On boot the CPU starts in", ["kernel mode", "user mode", "an undefined mode", "virtual mode"], 0, "The OS must be able to initialise the system."),
    ("m", 1, "s", "A system with only a single mode of operation (like early MS-DOS)", ["cannot stop a program from overwriting the OS", "is more secure", "has a mode bit", "needs no memory"], 0, "Without privilege separation protection is impossible."),
    ("m", 1, "n", "A process makes 25 system calls, each causing one switch to kernel mode and one switch back. How many mode switches occur?", None, 50, "Each system call causes a switch into kernel mode and a switch back, so 25 × 2 = 50 mode switches."),
    ("m", 1, "s", "Which statement about the mode bit is correct?", ["It is set to kernel by hardware on a trap or interrupt", "User programs set it directly", "It is stored in the file system", "It is cleared by the compiler"], 0, "The hardware changes it on entry to the kernel."),
])

C(S, "Modes, Interrupts & Traps", "Interrupts & traps", [
    ("e", 1, "s", "An interrupt generated by a device is", ["asynchronous", "synchronous", "a trap", "a system call"], 0, "It occurs independently of the running instruction."),
    ("e", 1, "s", "Division by zero causes", ["an exception (trap)", "a device interrupt", "a timer interrupt", "nothing"], 0, "It is a synchronous error raised by the instruction."),
    ("m", 1, "s", "When is an interrupt normally recognised by the CPU?", ["At the end of the current instruction", "In the middle of an instruction", "Only at the end of the program", "Only during I/O"], 0, "Instructions are atomic with respect to interrupts."),
    ("m", 1, "s", "The interrupt vector contains", ["addresses of interrupt service routines", "the page table", "the process list", "the free-frame list"], 0, "Indexed by the interrupt number."),
    ("m", 1, "s", "Which event is a software interrupt (trap)?", ["A system call", "Keyboard press", "Disk completion", "Timer expiry"], 0, "The program deliberately executes a trap instruction."),
    ("m", 1, "s", "Which interrupt can NOT be masked?", ["Non-maskable interrupt (e.g. hardware failure)", "Timer", "Keyboard", "Network card"], 0, "NMIs report critical errors."),
    ("m", 1, "s", "Which of the following is the correct order after an interrupt?", ["Save state, run ISR, restore state, resume", "Run ISR, save state, resume, restore", "Resume, save state, run ISR", "Restore state, run ISR, save state"], 0, "State must be saved before the ISR clobbers registers."),
    ("m", 1, "m", "Which of these are synchronous events? (select all)", ["Page fault", "System call", "Divide-by-zero", "Disk I/O completion"], [0, 1, 2], "They arise from the executing instruction; I/O completion is asynchronous."),
    ("m", 1, "s", "After a page fault is handled, the CPU", ["re-executes the faulting instruction", "skips it", "restarts the process from the beginning", "halts"], 0, "A fault is restartable."),
    ("m", 1, "s", "Interrupt-driven I/O is preferred to polling because", ["the CPU does useful work while the device is busy", "polling is impossible", "it needs no hardware", "it is always faster per byte"], 0, "Polling wastes CPU time."),
    ("h", 2, "n", "A device raises 500 interrupts per second. Each ISR runs for 60 µs. What percentage of CPU time does interrupt handling use?", None, 3, "500 × 60 µs = 30 000 µs = 0.03 s per second = 3%."),
    ("h", 2, "s", "The interrupt vector is based at address 0x1000 with 8-byte entries. Where is the entry for interrupt number 9?", ["0x1048", "0x1009", "0x1090", "0x1072"], 0, "0x1000 + 9 × 8 = 0x1000 + 72 = 0x1048."),
])

C(S, "System Calls", "System call types", [
    ("e", 1, "s", "Which is a process-control system call?", ["fork", "open", "chmod", "pipe"], 0, "fork creates a process."),
    ("e", 1, "s", "Which of the following is a file-management system call?", ["open", "fork", "wait", "kill"], 0, "open, read, write and close deal with files."),
    ("m", 1, "s", "printf in C is", ["a library function that eventually calls write", "a system call", "a kernel function", "a hardware instruction"], 0, "Libraries wrap system calls."),
    ("m", 1, "s", "Which method of passing system-call parameters allows an unlimited number of parameters?", ["A block in memory whose address is in a register", "Registers only", "A single register", "Only the program counter"], 0, "Registers are limited in number; blocks and stacks are not."),
    ("m", 1, "s", "pipe(), shmget() and socket() are", ["communication system calls", "process-control calls", "device calls", "information calls"], 0, "They set up inter-process communication."),
    ("m", 1, "s", "A system call that returns the current process id is classed as", ["information maintenance", "file management", "communication", "process control"], 0, "Getting attributes is information maintenance."),
    ("m", 1, "m", "Which are system calls (not library functions) in UNIX? (select all)", ["fork", "write", "strlen", "printf"], [0, 1], "strlen and printf are library functions."),
    ("m", 1, "s", "Which of these is NOT a reason to use an API instead of making system calls directly?", ["System calls are always faster", "Portability across systems", "Simpler interface", "Library may avoid a kernel entry"], 0, "System calls are slower than library code."),
    ("m", 1, "s", "In UNIX a device is accessed through the same calls as a file. This means that", ["read and write serve device management too", "devices have no names", "device drivers are in user space", "devices need no drivers"], 0, "Devices appear as special files."),
    ("h", 2, "s", "A process calls exit(). Which category of system call is this and what does the kernel do?", ["Process control; releases the process's resources and notifies the parent", "File management; closes one file", "Communication; sends a signal to all", "Information maintenance; returns a status only"], 0, "exit terminates the process and frees its resources."),
    ("m", 1, "s", "Which of these is typically a protection-related call?", ["chmod", "fork", "pipe", "sleep"], 0, "It changes access permissions."),
    ("e", 1, "s", "A system call differs from a normal procedure call because it", ["switches the CPU into kernel mode", "uses no registers", "never returns", "runs on another CPU"], 0, "A trap crosses the protection boundary."),
])

C(S, "System Calls", "System call mechanism", [
    ("e", 1, "s", "The instruction used by a user program to enter the kernel for a service is the", ["trap (system call) instruction", "halt instruction", "jump", "return"], 0, "It deliberately raises a software interrupt."),
    ("m", 1, "s", "The kernel selects the routine for a system call using", ["the system-call number as an index into a table", "the program name", "the file name", "the process id"], 0, "The number indexes the system-call table."),
    ("m", 1, "s", "Why does the kernel check the pointer arguments of a system call?", ["A malicious pointer could refer to kernel memory", "To speed up the call", "To save registers", "To disable interrupts"], 0, "Unchecked pointers would break protection."),
    ("m", 1, "s", "Which of these happens when a system call returns?", ["The mode is set back to user mode", "The mode stays kernel", "The process is killed", "The page table is deleted"], 0, "A return-from-trap restores user mode."),
    ("m", 1, "n", "A kernel provides 200 distinct system calls. What is the minimum number of bits required for the call number?", None, 8, "⌈log₂ 200⌉ = 8 (2⁸ = 256 ≥ 200)."),
    ("m", 1, "n", "A system-call table has 128 entries of 4 bytes each. What is its size in bytes?", None, 512, "The table has 128 entries of 4 bytes each, so its size is 128 × 4 = 512 bytes."),
    ("m", 1, "s", "A process executes read() on a terminal and has to wait for input. The OS usually", ["blocks the process and runs another", "spins the CPU", "terminates the process", "returns immediately with random data"], 0, "The call blocks and the scheduler picks another process."),
    ("m", 1, "s", "The kernel uses a separate kernel stack for each process because", ["the user stack cannot be trusted", "it saves memory", "the user stack is too small always", "the disk requires it"], 0, "User-controlled stack contents or pointers cannot be relied on."),
    ("h", 2, "s", "Which statement about system-call overhead is TRUE?", ["It includes two mode switches and argument validation", "It is zero on modern CPUs", "It is identical to a function call", "It occurs only for file calls"], 0, "That is why batching and fast paths such as vDSO exist."),
    ("m", 1, "s", "The interface between a user program and the kernel that stays fixed is called the", ["application binary interface (system-call ABI)", "linker", "scheduler", "page table"], 0, "Numbers and conventions must stay stable."),
    ("m", 1, "s", "Which of the following is a correct statement about errno?", ["The library sets it when a system call fails", "The hardware sets it", "It stores the process id", "It stores the file offset"], 0, "The wrapper converts the kernel's error return into errno."),
    ("m", 1, "s", "A system call that fails typically returns", ["−1 (with errno set)", "the process id", "a pointer to the kernel", "nothing, it crashes"], 0, "The usual UNIX convention."),
])

C(S, "Booting & Startup", "Booting", [
    ("e", 1, "s", "The program that loads the operating system when the computer is powered on is the", ["bootstrap program", "compiler", "shell", "scheduler"], 0, "It resides in firmware."),
    ("e", 1, "s", "The bootstrap program is stored in", ["ROM or flash firmware", "main memory", "the swap area", "the cache"], 0, "RAM is empty at power-on."),
    ("m", 1, "s", "In BIOS booting, the first sector of the disk is called the", ["master boot record", "inode", "superblock", "FAT"], 0, "It holds boot code and the partition table."),
    ("m", 1, "s", "How many bytes of a 512-byte MBR remain for boot code if the partition table takes 64 bytes and the signature 2 bytes?", ["446", "448", "510", "512"], 0, "512 − 64 − 2 = 446."),
    ("m", 1, "s", "The first user process created by the kernel on UNIX is", ["init (PID 1)", "the shell", "the scheduler", "the swapper only"], 0, "All other processes descend from it."),
    ("m", 1, "s", "GRUB is an example of a", ["boot loader", "file system", "hypervisor", "device driver"], 0, "It loads the kernel and lets the user pick one."),
    ("m", 1, "s", "Which statement correctly orders booting?", ["POST, boot sector, boot loader, kernel, init", "Kernel, POST, loader, init", "Init, kernel, POST", "Loader, POST, kernel"], 0, "Firmware first, then loader, then kernel."),
    ("m", 1, "s", "UEFI differs from legacy BIOS because it", ["supports GPT disks and Secure Boot", "cannot boot from disk", "runs only in 16-bit mode", "needs no firmware"], 0, "UEFI loads boot files from the EFI System Partition."),
    ("m", 1, "n", "How many 16-byte partition entries fit in the 64-byte partition table of an MBR?", None, 4, "64 / 16 = 4 primary partitions."),
    ("m", 1, "s", "A boot loader is needed in addition to the firmware because the firmware", ["is too small to understand file systems and menus", "cannot access memory", "has no CPU", "runs only after the kernel"], 0, "The first-stage code only loads the bigger loader."),
    ("h", 2, "s", "Which is true about a warm boot compared with a cold boot?", ["It restarts the system without cutting power", "It needs no kernel", "It skips the file system", "It erases the disk"], 0, "A reboot restarts the boot process without a power cycle."),
    ("m", 1, "s", "The initial RAM disk (initrd) is used to", ["supply early drivers needed to mount the root file system", "store user files", "replace the BIOS", "run the shell"], 0, "The kernel may need drivers before it can read the real disk."),
])
