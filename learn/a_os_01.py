"""Operating Systems · Module 1: OS Fundamentals & System Calls (chapters 1-5)."""
from learn import Ex
from learn.author import Author

A = Author("OS")
A.section("Module 1 · OS Fundamentals & System Calls")

# =============================================================================================== Chapter 1
A.chapter("OS Concepts & Types")

A.lesson("os-what", "What an operating system does",
         key="An operating system is the software layer between programs and hardware. It manages the CPU, memory, storage and devices, shares them among competing programs, and hides hardware details behind simple abstractions such as processes, files and sockets.",
         analogy=("🏙️", "A city administration", "Residents (programs) want roads, power and water (CPU, memory, devices). The administration allocates them fairly, protects residents from one another and keeps the city running when something breaks."),
         defs=[("Operating system", "System software that manages hardware resources and provides common services and a safe execution environment for application programs."),
               ("Kernel", "The core part of the operating system that always stays in memory and runs with full hardware privilege."),
               ("Resource manager", "The role of the OS in allocating and reclaiming the CPU, memory, files and devices among competing processes."),
               ("Extended machine", "The role of the OS in presenting a simpler, uniform interface than the raw hardware offers.")],
         parts=[dict(h="Two roles of an OS", md="""Every textbook describes the operating system in two complementary ways.

- **Resource manager.** Many programs want the CPU, memory, disk and printers at the same time. The OS decides who gets what, for how long, and takes it back when needed. Its goals are efficiency (keep the hardware busy), fairness and protection.
- **Extended machine (virtual machine).** Programmers never write code to move a disk arm. They call `read()` on a file. The OS turns this friendly abstraction into the device-specific work."""),
                 dict(h="Objectives and functions", md="""The three classic objectives are **convenience** (easy to use), **efficiency** (good use of hardware) and **ability to evolve** (new hardware and services can be added). To meet them an OS provides:

| Function | What it does |
|---|---|
| Process management | create, schedule, synchronise and terminate processes |
| Memory management | allocate memory, keep processes apart, provide virtual memory |
| File-system management | store, name, protect and retrieve data |
| I/O and device management | drivers, buffering, scheduling of device requests |
| Protection and security | stop a process from damaging another or the OS |
| Accounting and user interface | track usage; shell or GUI |"""),
                 dict(h="Kernel, shell and system programs", md="""The **kernel** is the part that runs in privileged mode. Around it are **system programs** (compilers, utilities, the shell) that are not in the kernel but come with the OS. The **shell** (command interpreter) reads commands and asks the kernel for services; it is an ordinary program, which is why users can replace it.

One more distinction questions like to test: *policy* decides **what** should be done (give the CPU to the shortest job); *mechanism* is **how** it is done (the context-switch code). Good designs keep the two separate so that policy can change without rewriting the mechanism.""")],
         examples=[Ex("Role or function?", "A scheduler picks which ready process gets the CPU next. Is this the resource-manager role or the extended-machine role, and which OS function does it belong to?", ["Deciding who gets a shared hardware resource is allocation, which is the resource-manager role.", "The CPU is managed by process management."], "**Resource manager; process management**", verify=lambda: "Resource manager; process management"),
             Ex("Policy or mechanism?", "Give the policy and the mechanism in: 'when the quantum expires, the timer interrupt saves the registers and loads another process; the process chosen is the one that waited longest'.", ["Saving and loading registers is how the switch happens: mechanism.", "Choosing the longest waiter is a decision rule: policy."], "Policy: **longest waiting process**; mechanism: **saving/loading registers on the timer interrupt**", verify=lambda: "Policy: longest waiting process; mechanism: saving/loading registers on the timer interrupt"),
             Ex("Inside or outside the kernel?", "Which of these normally run outside the kernel in a general-purpose OS: (1) the scheduler, (2) the C compiler, (3) the shell, (4) the page-fault handler? Give the numbers.", ["The scheduler and the page-fault handler need privilege and are part of the kernel.", "The compiler and the shell are ordinary programs, started by the OS."], "**2 and 3**", verify=lambda: "2 and 3")],
         traps=[("OS equals kernel", "The kernel is the always-resident core; utilities, compilers and the shell ship with the OS but are not the kernel."),
                ("The shell is part of the kernel", "The shell is a user-mode program that calls the kernel. That is why many shells exist (bash, zsh, csh) on the same kernel."),
                ("Mixing policy and mechanism", "A time quantum value or a priority rule is policy; the interrupt and register save code is mechanism.")],
         quick=[("Allocating memory among processes is an example of the OS acting as", ["extended machine", "resource manager", "compiler", "loader"], 1, "Sharing a limited resource is the resource-manager role."),
                ("Which of the following is NOT an objective of an operating system?", ["convenience", "efficiency", "ability to evolve", "maximising code size"], 3, "Code size is not an objective."),
                ("Policy differs from mechanism in that policy", ["decides what is done and mechanism how", "is always in hardware", "is only for I/O", "is the same as the kernel"], 0, "Policy: the rule; mechanism: the implementation."),
                ("The shell is", ["a system program that runs in user mode", "the kernel itself", "part of the BIOS", "a device driver"], 0, "It is replaceable because it is an ordinary program.")],
         summary=["An OS manages hardware resources and gives programs a simpler, protected interface to them.", "Two roles: resource manager (allocate, share, protect) and extended machine (abstractions).", "Objectives: convenience, efficiency, ability to evolve.", "Functions: process, memory, file, I/O management, protection, accounting.", "Policy decides what to do; mechanism is how it is done; keep them separate."],
         subs=["Role & objectives"], weight=2)

A.lesson("os-types", "Types of operating systems",
         key="Operating systems are classified by how they schedule work. Batch systems run queued jobs without interaction; multiprogramming overlaps I/O with computation; time-sharing gives each user fast turns; real-time systems guarantee deadlines; distributed systems spread work over networked machines.",
         analogy=("🍽️", "Kinds of restaurant", "A batch OS is a catering kitchen filling a list of orders. Multiprogramming is a cook starting the next dish while one simmers. Time-sharing is a waiter circling all tables. Real-time is a pizza oven with a timer that must ring on time."),
         defs=[("Multiprogramming", "Keeping several programs in memory at once so the CPU switches to another when one waits for I/O, raising CPU utilisation."),
               ("Multitasking (time-sharing)", "Switching the CPU among processes so quickly that each user or task seems to have its own CPU, giving good response time."),
               ("Degree of multiprogramming", "The number of processes in memory at a time."),
               ("Real-time operating system", "An OS whose correctness depends on finishing tasks within deadlines, not only on producing correct results.")],
         parts=[dict(h="From batch to time-sharing", md="""**Batch.** Similar jobs are collected and run one after another with no user interaction. The CPU sits idle whenever the running job does I/O. Turnaround is long and there is no interactivity.

**Multiprogramming.** Several jobs are kept in memory. When one waits for I/O, the CPU runs another. The goal is **CPU utilisation**. It needs memory management and CPU scheduling, but does not by itself give fast response.

**Multitasking / time-sharing.** Multiprogramming plus a timer: each process receives a short **time slice**, then the CPU moves on. The goal is **response time** for interactive users. Time-sharing is multiprogramming with preemption."""),
                 dict(h="Real-time, distributed and others", md="""A **hard real-time** system must never miss a deadline (flight control, pacemakers); a **soft real-time** system tolerates occasional misses with degraded quality (video playback). Real-time systems use priority-based preemptive scheduling and avoid virtual memory delays.

A **distributed OS** makes several networked computers appear as one system, sharing load and resources. A **network OS** merely lets machines share files and printers, each still running its own OS. A **multiprocessor (parallel) OS** manages several CPUs sharing memory; **symmetric multiprocessing (SMP)** lets every CPU run kernel and user code. **Embedded** and **mobile** systems add tight memory, power and responsiveness limits."""),
                 dict(h="Comparison", md="""| Type | Main goal | Key mechanism | Interactive? |
|---|---|---|---|
| Batch | throughput | job queue | no |
| Multiprogramming | CPU utilisation | several jobs in memory | not necessarily |
| Time-sharing | response time | time slice + preemption | yes |
| Real-time | meet deadlines | priority preemptive scheduling | depends |
| Distributed | sharing and reliability | networking, transparency | yes |""")],
         examples=[Ex("Which type?", "A system keeps three jobs in memory. While job A reads a tape, the CPU runs job B. There is no timer, so a job runs until it finishes or does I/O. Name the type.", ["Several jobs share memory and the CPU moves on at I/O: multiprogramming.", "No timer means no preemption, so it is not time-sharing."], "**Multiprogramming (non-preemptive)**", verify=lambda: "Multiprogramming (non-preemptive)"),
             Ex("Utilisation gain", "Each job computes 20% of the time and waits for I/O 80% of the time. With n jobs in memory, the probability that the CPU is idle is 0.8ⁿ (jobs independent). Find the CPU utilisation for n = 3, in percent.", ["P(all three waiting) = 0.8³ = 0.512.", "Utilisation = 1 − 0.512 = 0.488."], "**48.8%**", verify=lambda: "%.1f%%" % (100 * (1 - 0.8 ** 3))),
             Ex("Hard or soft?", "An airbag controller must inflate within 30 ms after impact; a video player may drop an occasional frame. Classify each.", ["A missed deadline in the airbag is catastrophic: hard real-time.", "A dropped frame only lowers quality: soft real-time."], "Airbag **hard**; video **soft**", verify=lambda: "Airbag hard; video soft")],
         traps=[("Multiprogramming equals time-sharing", "Multiprogramming switches on I/O waits to improve utilisation. Time-sharing adds timer-driven preemption to improve response time."),
                ("Real-time means fast", "Real-time means predictable: meeting deadlines. A real-time system need not be fast on average."),
                ("Distributed versus network OS", "A distributed OS hides the network and looks like one machine; a network OS leaves users aware of separate machines.")],
         quick=[("The main aim of multiprogramming is to", ["increase CPU utilisation", "reduce code size", "provide a GUI", "guarantee deadlines"], 0, "Overlap I/O and computation."),
                ("A time-sharing system is characterised by", ["time slices and preemption", "no interaction", "only one process in memory", "hard deadlines"], 0, "Preemption gives good response time."),
                ("Which needs the strictest guarantees about deadlines?", ["hard real-time", "batch", "time-sharing", "network OS"], 0, "Missing a deadline is a failure."),
                ("Degree of multiprogramming is the", ["number of processes in memory", "number of CPUs", "number of users", "quantum length"], 0, "It limits how well I/O waits can be hidden.")],
         summary=["Batch: no interaction, throughput; multiprogramming: overlap I/O and CPU for utilisation.", "Time-sharing = multiprogramming + preemption by timer, for response time.", "Hard real-time must meet every deadline; soft real-time tolerates some misses.", "Distributed OS presents many machines as one; network OS does not.", "Degree of multiprogramming = processes in memory; too high a value causes thrashing."],
         subs=["OS types"], weight=2)

# =============================================================================================== Chapter 2
A.chapter("OS Structure & Architecture")

A.lesson("os-struct", "Kernel designs: monolithic, layered and microkernel",
         key="How the operating-system code is organised decides speed, safety and maintainability. A monolithic kernel is one big program in privileged mode (fast, fragile). A layered kernel orders the code in levels. A microkernel keeps only the bare minimum in the kernel and runs the rest as user-level servers (safe, slower).",
         analogy=("🏢", "Office layouts", "Monolithic is one open-plan floor: everyone talks directly, but one fire spreads everywhere. Microkernel is many small rooms and a receptionist who passes every message: safe but slower."),
         defs=[("Monolithic kernel", "A kernel in which all operating-system services run together in one address space in kernel mode."),
               ("Layered approach", "A design in which the OS is split into levels, each using only the services of the levels below it."),
               ("Microkernel", "A minimal kernel providing only address-space management, scheduling and inter-process communication; other services run as user-mode servers.")],
         parts=[dict(h="Monolithic kernels", md="""All kernel services (scheduler, memory manager, file systems, drivers, networking) live in one binary and call each other as ordinary functions. Calls are cheap, so performance is excellent. The price: a bug in any driver can crash the whole system, and the code is hard to maintain. Traditional UNIX and Linux are monolithic (Linux softens this with loadable modules)."""),
                 dict(h="Layered approach", md="""Layer 0 is the hardware and layer *N* the user interface. A layer calls only the layer directly beneath it, so each layer can be built and tested using only the correct layers below, which simplifies debugging. Difficulties: choosing the order of layers (the backing-store driver must lie below the memory manager, which lies below the scheduler if the scheduler uses memory), and speed, because a request crosses many layers. Real systems use few layers."""),
                 dict(h="Microkernels", md="""Only the essentials stay in the kernel: low-level memory management, CPU scheduling and **message-passing IPC**. File systems, drivers and networking run as user processes. Advantages: a crashed driver does not crash the kernel, the kernel is small and easier to verify, new services can be added without recompiling it, and it is easier to port. The disadvantage is **performance**: services talk through messages that cross the user/kernel boundary, which costs more than a function call. Examples: Mach, QNX, MINIX; Windows NT began as a microkernel design but later moved services back for speed."""),
                 dict(h="Comparison", md="""| Property | Monolithic | Layered | Microkernel |
|---|---|---|---|
| Speed | highest | lower (layer crossing) | lowest (messages) |
| Reliability | one bug can crash all | better isolation by design | best: services isolated |
| Extensibility | hard | moderate | easy |
| Code in kernel mode | everything | most | minimum |""")],
         examples=[Ex("Where does the driver run?", "In a microkernel OS a disk driver fails with a null-pointer error. What is the likely effect, and what would it be in a monolithic kernel?", ["In the microkernel the driver is a user process: only it dies and can be restarted.", "In the monolithic kernel the driver runs in kernel mode, so the fault can bring down the system."], "Microkernel: **only the driver fails**; monolithic: **possible system crash**", verify=lambda: "Microkernel: only the driver fails; monolithic: possible system crash"),
             Ex("Counting protection crossings", "A read request from an application to a file server in a microkernel needs: application → kernel (message), kernel → file server (message), file server → kernel (reply), kernel → application (reply). A monolithic system answers with one system call. How many user/kernel boundary crossings does each need if a trap in and a return out count one each?", ["Monolithic: 1 trap in + 1 return out = 2 crossings.", "Microkernel: 4 messages through the kernel, each message being one trap in and one return out: 4 × 2 = 8."], "Monolithic **2**, microkernel **8**", verify=lambda: "Monolithic %d, microkernel %d" % (2, 4 * 2)),
             Ex("Which design?", "Which design puts the least code in kernel mode, and which gives the fastest direct calls between services?", ["Least code in kernel mode: microkernel.", "Fastest calls between services: monolithic (plain function calls)."], "**Microkernel**; **monolithic**", verify=lambda: "Microkernel; monolithic")],
         traps=[("Microkernel is faster", "The message passing between servers makes a microkernel slower than a monolithic kernel; its benefits are safety and flexibility."),
                ("Layers can call any other layer", "In a strict layered design a layer uses only the layer immediately below."),
                ("Linux is a microkernel", "Linux is monolithic; loadable kernel modules add flexibility but still run in kernel mode.")],
         quick=[("Which kernel keeps only address-space management, scheduling and IPC in kernel mode?", ["monolithic", "microkernel", "layered", "exokernel only"], 1, "That is the definition of a microkernel."),
                ("The main drawback of a microkernel is", ["performance overhead of message passing", "no protection", "large kernel", "no IPC"], 0, "Messages cross the boundary more often."),
                ("A device-driver crash is least dangerous in a", ["microkernel", "monolithic kernel", "single-user DOS", "kernel with no modules"], 0, "The driver is isolated in user space."),
                ("In a layered OS, layer 3 may directly use", ["layer 2", "layer 5", "any layer", "no layer"], 0, "Only lower layers, usually the one just below.")],
         summary=["Monolithic: all services in one kernel-mode program; fastest but one bug can crash the system.", "Layered: levels built on lower levels; easy to debug, hard to order and slower.", "Microkernel: only memory, scheduling and IPC in the kernel; services in user mode.", "Microkernels trade speed for reliability, extensibility and portability.", "UNIX and Linux are monolithic; Mach, QNX and MINIX are microkernels."],
         subs=["Kernel designs"], weight=3)

A.lesson("os-struct2", "Modules, hybrid kernels and virtual machines",
         key="Real systems blend designs. Loadable modules let a monolithic kernel add code at run time; hybrid kernels mix a microkernel core with in-kernel services; virtual machines go further and let a hypervisor present virtual hardware so that several operating systems can share one machine.",
         analogy=("🧩", "A Lego baseplate", "The kernel core is the baseplate. Modules are bricks you can snap on or off while the model is displayed, and a hypervisor is the table that can hold several complete models side by side."),
         defs=[("Loadable kernel module", "A piece of kernel code that can be linked into a running kernel and removed later without rebooting."),
               ("Hybrid kernel", "A kernel that follows the microkernel structure but keeps some services in kernel mode for speed."),
               ("Hypervisor (virtual machine monitor)", "Software or firmware that creates and runs virtual machines by multiplexing the real hardware."),
               ("Virtual machine", "A software-defined computer, with its own virtual CPU, memory and devices, running a guest operating system.")],
         parts=[dict(h="Modules and hybrid kernels", md="""The **modular** approach gives each major component a clean interface and lets it be loaded when needed, like layers without the strict ordering, and like a microkernel without message passing. Linux drivers and file systems are modules.

**Hybrid kernels** (Windows NT family, macOS's XNU) combine ideas: a small core with message passing plus selected services such as file systems and drivers compiled into kernel mode to avoid IPC cost."""),
                 dict(h="Virtual machines", md="""A hypervisor gives each guest the illusion of a private machine. **Type 1** (bare-metal: Xen, VMware ESXi) runs directly on hardware. **Type 2** (hosted: VirtualBox, VMware Workstation) runs as a program on a host OS. Guest kernel code believes it is in kernel mode, but the hypervisor traps privileged instructions and emulates them, using hardware support (Intel VT-x, AMD-V) to make this efficient.

Benefits: **isolation** (a crash stays inside one VM), consolidation of servers, easy snapshots and testing. Cost: some performance overhead, especially for I/O. **Containers** (Docker) are lighter: they share one kernel and isolate processes with namespaces and control groups, so they start fast but do not isolate kernels."""),
                 dict(h="Java VM and emulation", md="""A *process* virtual machine such as the Java VM executes bytecode on any host. It virtualises a language runtime, not a whole computer. **Emulation** interprets instructions of one architecture on another (slow); **para-virtualisation** modifies the guest to call the hypervisor explicitly (hypercalls) instead of trapping privileged instructions.""")],
         examples=[Ex("Hypervisor type", "A student installs VirtualBox on a laptop running Windows and boots Linux inside it. Which hypervisor type is this and which OS is the host?", ["The hypervisor runs as an application on Windows, so it is hosted.", "Windows owns the hardware: it is the host; Linux is the guest."], "**Type 2**; host **Windows**", verify=lambda: "Type 2; host Windows"),
             Ex("Isolation", "A server runs 4 VMs. One guest kernel panics. How many VMs are affected, and what if the same four services had been 4 processes in one kernel that panicked?", ["The panic is inside one guest kernel, so the other VMs continue.", "In the shared-kernel case a kernel panic stops everything."], "VMs: **1** affected; shared kernel: **all 4**", verify=lambda: "VMs: %d affected; shared kernel: all %d" % (1, 4)),
             Ex("Container or VM?", "Which of the two share the host kernel: (a) a container, (b) a virtual machine? Which isolates kernels?", ["Containers use the host's kernel with namespace isolation.", "A VM has its own guest kernel, isolated by the hypervisor."], "(a) shares the kernel; **VMs isolate kernels**", verify=lambda: "(a) shares the kernel; VMs isolate kernels")],
         traps=[("Modules are separate processes", "Loadable modules run in kernel mode inside the kernel's address space; they are not isolated processes."),
                ("Type 1 versus type 2", "Type 1 hypervisors run on bare hardware; type 2 run on top of a host OS."),
                ("Containers are small VMs", "Containers share the host kernel, so a kernel exploit affects all of them.")],
         quick=[("Loading a device driver into a running Linux kernel uses", ["a loadable kernel module", "a microkernel server", "a hypervisor", "BIOS"], 0, "Modules can be inserted without a reboot."),
                ("Xen and VMware ESXi are", ["type 1 hypervisors", "type 2 hypervisors", "containers", "shells"], 0, "They run on bare metal."),
                ("A hybrid kernel", ["keeps some services in kernel mode for speed", "has no kernel", "runs only in user mode", "is always monolithic"], 0, "Microkernel structure with performance compromises."),
                ("Containers differ from VMs because they", ["share the host kernel", "emulate hardware", "need a hypervisor", "have their own kernel"], 0, "They isolate processes, not kernels.")],
         summary=["Loadable modules add kernel code at run time while keeping monolithic speed.", "Hybrid kernels combine a microkernel core with in-kernel services.", "Hypervisors run VMs: type 1 on bare metal, type 2 on a host OS.", "VMs isolate whole operating systems; containers share one kernel.", "Hardware virtualisation support makes trapping of privileged instructions efficient."],
         subs=["Virtualization & hybrid kernels"], weight=1)

# =============================================================================================== Chapter 3
A.chapter("Modes, Interrupts & Traps")

A.lesson("os-modes", "User mode, kernel mode and privileged instructions",
         key="A mode bit in the CPU separates trusted OS code (kernel mode) from ordinary programs (user mode). Privileged instructions, such as I/O, halting and changing memory protection, work only in kernel mode. A user program that tries one traps into the OS, which protects the system from faulty or malicious code.",
         analogy=("🔐", "Staff-only doors", "Visitors may use the lobby and lifts but not the control room. A staff badge (kernel mode) opens every door, and a visitor who tries a staff door sets off an alarm that the guards (the OS) handle."),
         defs=[("Mode bit", "A hardware bit that tells whether the CPU is executing in kernel (supervisor) mode or user mode."),
               ("Privileged instruction", "An instruction that can be executed only in kernel mode because it can affect other programs or the whole system."),
               ("Mode switch", "The change from user mode to kernel mode (by a trap or interrupt) and back (by a return instruction)."),
               ("Dual-mode operation", "The use of two CPU modes so that the OS can protect itself and other programs from user code.")],
         parts=[dict(h="Why two modes", md="""Without protection, one program could overwrite the OS, read another program's memory, disable interrupts or monopolise the CPU. The hardware therefore offers **dual-mode operation**. On boot the CPU starts in kernel mode and the OS loads. Before it hands control to a user program, it sets the mode bit to user. Any attempt by the user program to execute a privileged instruction raises a trap, and the OS usually terminates the offender. The only legal way to get kernel services is a **system call**, which switches to kernel mode at a fixed OS entry point."""),
                 dict(h="Which instructions are privileged", md="""| Privileged (kernel mode only) | Non-privileged (any mode) |
|---|---|
| I/O instructions (in/out) | arithmetic and logic |
| Halt, reset | load/store to its own memory |
| Enable/disable interrupts | read the clock (in most designs) |
| Set the timer | the trap / system-call instruction |
| Modify the mode bit | reading the mode (status) |
| Change base/limit or page-table registers | branch and compare |
| Memory-management instructions | push, pop |

The trap instruction itself is **not** privileged: user code must be able to ask for services. **Reading** the clock is allowed but **setting** it is not."""),
                 dict(h="Memory and CPU protection", md="""Protection has three parts. **Memory protection:** base and limit registers (or page tables) restrict each process to its own addresses; changing them is privileged. **CPU protection:** a timer interrupt returns control to the OS after a fixed time, so no program can hold the CPU forever; setting the timer is privileged. **I/O protection:** all I/O instructions are privileged, so programs perform I/O only through the OS. Modern CPUs offer more than two modes (x86 has four rings, of which OSes use two; virtualisation adds a hypervisor mode).""")],
         examples=[Ex("Privileged or not?", "From: (1) disable interrupts, (2) add two registers, (3) set the timer, (4) execute a system call trap, (5) read the system clock. Which are privileged?", ["Disabling interrupts and setting the timer can disturb the whole system: privileged.", "Addition, the trap instruction and reading the clock must be available to user programs."], "**1 and 3**", verify=lambda: "1 and 3"),
             Ex("What happens?", "A user program executes the instruction that disables interrupts. Describe the sequence.", ["The CPU is in user mode, so the instruction is illegal there and raises a trap (illegal-instruction exception).", "Control passes to the OS handler in kernel mode; the OS normally terminates the program."], "**Trap to the OS, which usually kills the process**", verify=lambda: "Trap to the OS, which usually kills the process"),
             Ex("Mode switches in a system call", "A program makes 3 system calls. How many mode switches occur in total if each call is one switch to kernel and one back?", ["Each call: user → kernel, then kernel → user: 2 switches.", "3 calls × 2."], "**6**", verify=lambda: str(3 * 2))],
         traps=[("Trap instruction is privileged", "User programs execute the trap to request services; it is the controlled gateway into kernel mode."),
                ("Reading and writing the clock", "Reading the time is normally allowed; setting it is privileged."),
                ("The mode bit is the same as the process state", "The mode bit is a CPU register; process states (ready, running…) are OS data.")],
         quick=[("Which of these must be privileged?", ["Set the timer", "Add two numbers", "Read a register", "Branch"], 0, "Setting the timer controls CPU protection."),
                ("The CPU is in kernel mode when it", ["runs OS code", "runs any program", "waits for input", "is idle only"], 0, "Kernel mode is for trusted OS code."),
                ("A user program executing a privileged instruction causes", ["a trap", "no effect", "a context switch to another user", "a system call return"], 0, "It is an illegal operation in user mode."),
                ("A timer interrupt protects", ["the CPU from being monopolised", "memory from reads", "files from deletion", "the disk from errors"], 0, "It forces a return to the OS.")],
         summary=["A mode bit separates kernel mode (OS) from user mode (programs).", "Privileged instructions (I/O, halt, interrupt control, memory-protection registers, timer, mode bit) run only in kernel mode.", "A privileged instruction in user mode causes a trap to the OS.", "The trap/system-call instruction is not privileged; it is the way into kernel mode.", "Memory, CPU and I/O protection together keep programs from harming each other."],
         subs=["Dual mode"], weight=2)

A.lesson("os-intr", "Interrupts, traps and exceptions",
         key="An interrupt is a signal that makes the CPU stop what it is doing, save its state and run an OS handler. Hardware interrupts come from devices and timers and arrive at any time; traps and exceptions are caused by the running instruction itself (a system call, a fault, a division by zero).",
         analogy=("📞", "A phone call at your desk", "You mark your page, answer the call (handler), then return to the same line. A device interrupt is a call from outside; a trap is you deliberately dialling the help desk."),
         defs=[("Interrupt", "An asynchronous signal from hardware that makes the CPU suspend the current program and run an interrupt service routine."),
               ("Trap (software interrupt)", "A synchronous transfer to the OS caused by the running program, such as a system call or an error condition."),
               ("Interrupt vector", "A table of addresses of interrupt service routines, indexed by the interrupt number."),
               ("Interrupt service routine (ISR)", "The OS code that handles a particular interrupt and then returns to the interrupted program.")],
         parts=[dict(h="Kinds of events", md="""| Event | Cause | Timing | Examples |
|---|---|---|---|
| Hardware interrupt | a device | **asynchronous** | disk complete, keyboard, timer, network packet |
| Trap | program asks for service | synchronous | system call (`int 0x80`, `syscall`) |
| Exception (fault) | instruction cannot complete | synchronous | divide by zero, invalid opcode, **page fault**, protection violation |
| Abort | unrecoverable error | synchronous | hardware failure |

**Synchronous** events happen at a particular instruction of the running program and are repeatable; **asynchronous** events arrive between instructions at unpredictable times. The word *trap* is used loosely: some books call all synchronous events exceptions, and call system calls "software interrupts"."""),
                 dict(h="How an interrupt is handled", md="""The steps, in order: (1) the device raises the interrupt line; (2) at the end of the current instruction the CPU notices it; (3) the hardware saves the program counter and flags and switches to kernel mode; (4) it uses the interrupt number to index the **interrupt vector** and jumps to the ISR; (5) the ISR saves other registers, services the device, restores them; (6) a return-from-interrupt instruction restores the PC and mode and resumes the program.

Interrupts are checked *after* an instruction completes, so an instruction is never half-done. A **page fault** differs: the faulting instruction is restarted after the OS loads the page."""),
                 dict(h="Priorities, masking and nesting", md="""Interrupts have **priorities**. A higher-priority interrupt may preempt a running ISR (**nesting**), while lower ones wait. **Masking** (disabling) interrupts protects short critical sections inside the kernel; the CPU has a mask bit, and some **non-maskable interrupts** (hardware failure) cannot be ignored. The timer interrupt drives time slicing and the system clock. A **polling** driver, by contrast, asks the device repeatedly whether it is ready; interrupts avoid this wasted work.""")],
         examples=[Ex("Classify the event", "Classify each: (a) the disk finishes a transfer, (b) a program executes `write()`, (c) a program divides by zero, (d) the timer expires. Give 'async' or 'sync' for each.", ["Disk completion and the timer arrive independently of the program: asynchronous.", "A system call and a divide error are caused by the executing instruction: synchronous."], "(a) **async**, (b) **sync**, (c) **sync**, (d) **async**", verify=lambda: "(a) async, (b) sync, (c) sync, (d) async"),
             Ex("Interrupt overhead", "A device interrupts 1000 times a second. Each ISR takes 40 µs. What fraction of CPU time is spent in the ISR, in percent?", ["Time per second = 1000 × 40 µs = 40 000 µs = 0.04 s.", "Fraction = 0.04 s / 1 s."], "**4%**", verify=lambda: "%g%%" % (1000 * 40e-6 * 100)),
             Ex("Where does control go?", "The CPU receives interrupt number 5. The vector table starts at address 0 and each entry is 4 bytes. At which address is the ISR address stored?", ["Entry i is at i × entry size.", "5 × 4."], "**20**", verify=lambda: str(5 * 4))],
         traps=[("Interrupts stop an instruction midway", "The CPU finishes the current instruction first; only a fault restarts the faulting instruction."),
                ("All interrupts are from hardware", "Traps and exceptions are generated by the program's own instruction, not by devices."),
                ("Polling and interrupts are the same", "Polling wastes CPU time waiting; interrupts notify the CPU only when the device needs service.")],
         quick=[("Which is asynchronous?", ["timer interrupt", "system call", "divide by zero", "page fault"], 0, "A timer fires independently of the program counter."),
                ("A page fault is best described as", ["an exception, restarted after handling", "a hardware interrupt from the disk", "an abort", "a system call"], 0, "The instruction is re-executed once the page is in memory."),
                ("The interrupt vector holds", ["addresses of ISRs", "process states", "page tables", "file names"], 0, "Indexed by interrupt number."),
                ("Disabling interrupts is", ["privileged", "allowed to all programs", "impossible", "done by the disk"], 0, "It would let a program take over the CPU.")],
         summary=["Interrupts are asynchronous (devices, timer); traps and exceptions are synchronous with the instruction.", "Steps: finish instruction, save PC and flags, switch to kernel mode, jump through the vector to the ISR, return.", "A page fault is a restartable exception; a system call is a deliberate trap.", "Interrupts have priorities and can be masked; some are non-maskable.", "Interrupt-driven I/O avoids the CPU waste of polling."],
         subs=["Interrupts & traps"], weight=3)

# =============================================================================================== Chapter 4
A.chapter("System Calls")

A.lesson("os-sc-types", "System calls and their categories",
         key="A system call is the programmatic interface to a kernel service. Programs rarely invoke it directly: they call library functions (the API, such as printf or fopen), which perform the actual system call (write, open). Calls fall into five groups: process control, file management, device management, information maintenance and communication.",
         analogy=("🛎️", "The hotel reception", "Guests (programs) cannot walk into the kitchen or the storeroom. They ring reception (system call) with a numbered request; the staff do the privileged work and bring back the result."),
         defs=[("System call", "A request by a program for a service that only the kernel can perform, made through a controlled switch into kernel mode."),
               ("API (application programming interface)", "A set of library functions, such as the C library or POSIX, that programmers call; many of them wrap system calls."),
               ("System-call number", "The integer that identifies which kernel service is requested, used to index the system-call table.")],
         parts=[dict(h="API versus system call", md="""`printf("hi")` is a library function; it formats text in user space and finally calls the `write` system call. `malloc` may or may not make a system call (it uses `brk` or `mmap` only when it needs more memory from the OS). Programmers use APIs (POSIX, Win32, Java API) because they are portable and often avoid a costly kernel entry for simple jobs; a **run-time support library** links the API to the real system call."""),
                 dict(h="The five categories", md="""| Category | UNIX examples | Windows examples |
|---|---|---|
| Process control | `fork`, `exec`, `exit`, `wait`, `kill` | CreateProcess, ExitProcess, WaitForSingleObject |
| File management | `open`, `read`, `write`, `close`, `unlink`, `chmod` | CreateFile, ReadFile, WriteFile, CloseHandle |
| Device management | `ioctl`, `read`, `write` on device files | SetConsoleMode, ReadConsole |
| Information maintenance | `getpid`, `time`, `alarm`, `sleep` | GetCurrentProcessId, SetTimer |
| Communication | `pipe`, `shmget`, `mmap`, `socket`, `send`, `recv` | CreatePipe, CreateFileMapping |

In UNIX devices appear as files, so `read` and `write` serve both categories. Protection calls (`chmod`, `chown`, `umask`) are sometimes listed as a sixth group."""),
                 dict(h="Passing parameters", md="""A call needs parameters (which file, how many bytes, where the buffer is). Three methods: in **registers** (fastest, limited number); in a **block (table) in memory**, with its address in a register (used by Linux for many parameters, no limit); on the **stack**, pushed by the program and popped by the OS. The block and stack methods allow any number of parameters. The results and an error code return the same way.""")],
         examples=[Ex("Group the calls", "Classify: `fork`, `read`, `getpid`, `pipe`, `chmod`. Use: process control, file management, information maintenance, communication.", ["fork creates a process; read works on files.", "getpid returns information; pipe makes an IPC channel; chmod changes a file's permissions."], "fork: **process control**; read: **file**; getpid: **information**; pipe: **communication**; chmod: **file (protection)**", verify=lambda: "fork: process control; read: file; getpid: information; pipe: communication; chmod: file (protection)"),
             Ex("API call or system call?", "`printf` ends up performing `write(1, buf, n)`. Name the API function, the system call, and which one switches to kernel mode.", ["printf is the library (API) function.", "write is the system call; only it traps into the kernel."], "API **printf**; system call **write**; **write** switches mode", verify=lambda: "API printf; system call write; write switches mode"),
             Ex("Parameter block", "A call takes 8 parameters but the CPU passes only 4 in registers. Which method allows all 8, and how are they found by the OS?", ["Put them in a memory block and pass its address in one register.", "The OS reads the block through that address."], "**Memory block (or stack)**, address passed in a register", verify=lambda: "Memory block (or stack), address passed in a register")],
         traps=[("printf is a system call", "printf is a library function; the system call it makes is write."),
                ("System calls and library calls cost the same", "A system call needs a mode switch, so it is far slower than an ordinary function call."),
                ("exec creates a process", "fork creates a process; exec replaces the program inside an existing process.")],
         quick=[("Which is a communication system call?", ["pipe", "fork", "chmod", "getpid"], 0, "pipe creates an IPC channel."),
                ("Parameters of a system call can be passed", ["in registers, a memory block or the stack", "only in registers", "only on disk", "only via files"], 0, "All three methods exist."),
                ("Which of these is an API, not a system call?", ["printf", "write", "read", "fork"], 0, "printf is a C-library function."),
                ("`getpid` belongs to", ["information maintenance", "file management", "device management", "communication"], 0, "It returns information about the process.")],
         summary=["Programs use APIs; libraries convert them into system calls where kernel service is needed.", "Five categories: process control, file, device, information maintenance, communication.", "UNIX treats devices as files, so read/write serve device management too.", "Parameters pass in registers, a memory block, or the stack.", "A system call costs a mode switch, so it is slower than a normal function call."],
         subs=["System call types"], weight=3)

A.lesson("os-sc-exec", "How a system call executes",
         key="A system call is a controlled trap. The library places the call number and arguments in agreed registers and executes a trap instruction. The CPU switches to kernel mode and jumps to the kernel's entry point, which uses the call number to index the system-call table, runs the service, and returns the result to user mode.",
         analogy=("🎟️", "Taking a numbered ticket", "You hand over a ticket with a service number at the counter (trap). The clerk looks the number up in a list (table), performs the service behind the glass and hands back the result."),
         defs=[("System-call table", "A kernel array that maps each system-call number to the kernel function implementing it."),
               ("Trap instruction", "A user-mode instruction (such as syscall or int 0x80) that deliberately raises a software interrupt to enter the kernel."),
               ("Kernel stack", "A per-process stack in kernel memory that the kernel uses while serving that process's system call.")],
         parts=[dict(h="Steps of a system call", md="""1. The program calls a library wrapper, e.g. `read(fd, buf, n)`.
2. The wrapper puts the **call number** in a register (say `EAX`) and the arguments in other registers or a block.
3. It executes the **trap** instruction. The hardware raises the mode to kernel, saves the user PC and flags and jumps to the fixed system-call handler (found through the interrupt vector or a special register).
4. The handler saves registers, checks the call number is valid and **copies and validates** the arguments (pointers must lie in the user's own memory).
5. It indexes the **system-call table** and runs the service routine. If the data are not ready the process may be put to sleep and another one scheduled.
6. The result or an **error code** is placed in a register; the handler restores registers and executes a **return-from-trap** that drops back to user mode.
7. The wrapper returns to the program (setting `errno` on failure)."""),
                 dict(h="Costs and design points", md="""Each call involves two mode switches, a save and restore of registers and argument validation, so it costs hundreds of cycles, much more than a function call. Calls that wait for a device may **block** the caller. Because the kernel cannot trust user pointers, it copies data between user and kernel space (`copy_from_user`, `copy_to_user`). Faster paths exist for common calls (Linux's *vDSO* answers `gettimeofday` without a trap).

A **system-call table** lookup is the idea behind questions such as "how many bits are needed to number n calls" or "what does the dispatch cost"."""),
                 dict(h="Libraries versus the kernel boundary", md="""Run-time libraries are the **system-call interface**: the programmer sees a function; the library hides the register conventions and the trap. Changing the kernel implementation does not affect programs as long as the numbers and conventions stay stable, which is why the kernel keeps system-call numbers fixed forever (an ABI promise).""")],
         examples=[Ex("Order of events", "Put in order: (a) kernel looks up the handler in the table, (b) program executes the trap instruction, (c) kernel returns to user mode, (d) library stores the call number in a register. Give the order.", ["The library prepares the call first (d), then traps (b).", "The kernel dispatches (a), then returns (c)."], "**d, b, a, c**", verify=lambda: "d, b, a, c"),
             Ex("Table size", "A kernel supports 300 system calls and each table entry is an 8-byte pointer. How big is the table, and how many bits does the call number need at least?", ["Size = 300 × 8 = 2400 bytes.", "Bits needed: ⌈log₂ 300⌉ = 9 (2⁹ = 512 ≥ 300)."], "**2400 bytes; 9 bits**", verify=lambda: "%d bytes; %d bits" % (300 * 8, (300 - 1).bit_length())),
             Ex("Mode switches in one read", "A program calls read() on a disk file; the process blocks while the disk works and later wakes. How many user/kernel mode switches does the whole read cost, ignoring the device interrupt?", ["One switch into the kernel at the trap.", "One switch back to user mode when the call finally returns."], "**2**", verify=lambda: str(2))],
         traps=[("The kernel trusts user pointers", "The kernel must validate every user address, or a program could make it read or write kernel memory."),
                ("A system call returns by a normal jump", "It returns through a privileged return-from-trap that restores user mode."),
                ("Every library call enters the kernel", "Many library functions run entirely in user space (strlen, sqrt, often malloc).")],
         quick=[("The system-call number selects", ["an entry in the system-call table", "a page table", "a device", "a user stack"], 0, "The table gives the kernel routine."),
                ("Before returning to the user the kernel", ["executes a return-from-trap that restores user mode", "reboots", "clears the disk", "disables the timer permanently"], 0, "The mode bit is reset by the return instruction."),
                ("Why copy arguments from user space?", ["to validate them safely", "to speed up the call", "to save memory", "to avoid traps"], 0, "A user pointer could point into kernel memory."),
                ("A system call costs more than a function call mainly because of", ["the mode switch and register save/restore", "longer names", "the compiler", "the hard disk"], 0, "Crossing the protection boundary is expensive.")],
         summary=["Library wrapper loads the call number and arguments, then executes a trap.", "Hardware enters kernel mode and jumps to the system-call handler.", "The handler validates arguments, indexes the system-call table, runs the service.", "Return-from-trap restores user mode; an error code is passed back.", "Each call costs two mode switches plus argument checking, so it is slower than a function call."],
         subs=["System call mechanism"], weight=3)

# =============================================================================================== Chapter 5
A.chapter("Booting & Startup")

A.lesson("os-boot", "The boot sequence",
         key="Booting loads the operating system into memory when the machine starts. Firmware (BIOS or UEFI) runs self-tests, finds a boot device and loads a small bootstrap program from it; that program loads a boot loader, which loads the kernel; the kernel initialises devices and starts the first process.",
         analogy=("🪜", "Pulling yourself up by your bootstraps", "A tiny program in ROM is just clever enough to load a slightly bigger one, which loads the real system: each stage builds the next."),
         defs=[("Bootstrap program", "The small program stored in firmware (ROM/flash) that runs at power-on and loads the operating system."),
               ("Boot loader", "A program (such as GRUB) loaded from disk that locates and loads the kernel, often letting the user choose among systems."),
               ("Master boot record (MBR)", "The first sector of a disk, holding the first-stage boot code and the partition table."),
               ("POST (power-on self-test)", "The firmware's check of CPU, memory and basic devices before booting.")],
         parts=[dict(h="Stages of booting", md="""1. **Power-on.** The CPU starts at a fixed address (the reset vector) where the firmware (BIOS or UEFI) resides in non-volatile memory.
2. **POST.** The firmware tests memory and devices and initialises hardware.
3. **Find the boot device** according to the configured order and read its first block: the **MBR** (BIOS, 512 bytes: about 446 bytes of code, a 64-byte partition table, a 2-byte signature `0x55AA`) or, with UEFI, a file in the **EFI System Partition**.
4. **Boot loader.** The small first-stage code loads a larger second-stage loader (GRUB, Windows Boot Manager) that understands file systems and can offer a menu.
5. **Kernel load.** The loader reads the kernel image (and an initial RAM disk with early drivers) into memory and jumps to it.
6. **Kernel start-up.** The kernel sets up memory management, interrupts, the scheduler and drivers, mounts the root file system and starts the first user process (`init` or `systemd`, PID 1), which brings up services and the login prompt."""),
                 dict(h="BIOS versus UEFI", md="""| Feature | BIOS (legacy) | UEFI |
|---|---|---|
| Partition scheme | MBR, up to 2 TB disks, 4 primary partitions | GPT, disks beyond 2 TB, many partitions |
| Boot code location | first sector of the disk | a file on the EFI System Partition |
| Mode of firmware | 16-bit real mode | 32/64-bit, with drivers and a pre-boot environment |
| Security | none | Secure Boot verifies signed loaders |

**Dual boot** relies on a boot loader that lets the user choose a kernel. **Booting from a network** (PXE) loads the kernel from a server. Diskless machines and embedded devices boot from flash."""),
                 dict(h="Related terms", md="""The **bootstrap** program is in ROM because RAM is empty at power-on. It must be small and cannot depend on an OS. **Cold boot** is a start from power-off; **warm boot** (reboot) restarts without cutting power. A **boot sector virus** replaces the first-stage code, which is why Secure Boot exists. **Hibernation** saves memory to disk so the system resumes without a full boot. A **recovery** or **safe mode** boot starts the kernel with a minimal set of drivers.""")],
         examples=[Ex("Order of boot", "Order: (a) kernel starts init, (b) firmware runs POST, (c) boot loader loads the kernel, (d) first sector of the disk is read. Give the order.", ["Firmware first (POST), then it reads the boot sector.", "The loader loads the kernel, which finally starts the first process."], "**b, d, c, a**", verify=lambda: "b, d, c, a"),
             Ex("MBR layout", "A 512-byte MBR contains a 64-byte partition table and a 2-byte signature. How many bytes are left for boot code, and how many 16-byte partition entries are there?", ["Boot code = 512 − 64 − 2 = 446 bytes.", "Entries = 64 / 16."], "**446 bytes; 4 entries**", verify=lambda: "%d bytes; %d entries" % (512 - 64 - 2, 64 // 16)),
             Ex("Why ROM?", "Why must the first program live in non-volatile memory rather than being loaded like any other program?", ["At power-on RAM is empty, so there is nothing yet to load a program from.", "The CPU needs executable code at its reset address immediately."], "**RAM is empty at power-on, so the bootstrap must be in ROM/flash**", verify=lambda: "RAM is empty at power-on, so the bootstrap must be in ROM/flash")],
         traps=[("The kernel is loaded by the BIOS directly", "The firmware loads a small boot loader, which loads the kernel."),
                ("The first process is the shell", "The kernel starts init (PID 1) which starts the login service and, later, shells."),
                ("MBR and GPT are the same", "MBR limits disks to 2 TB and four primary partitions; GPT removes those limits.")],
         quick=[("The program that runs first at power-on is stored in", ["firmware (ROM/flash)", "RAM", "the shell", "the swap space"], 0, "RAM is empty at power-on."),
                ("The MBR is", ["the first sector of the disk", "the last sector", "the kernel", "a page table"], 0, "It holds the first-stage boot code and partitions."),
                ("PID 1 is normally", ["init/systemd", "the shell", "the scheduler", "the BIOS"], 0, "It is the ancestor of all user processes."),
                ("Which supports Secure Boot?", ["UEFI", "legacy BIOS only", "neither", "MBR"], 0, "UEFI can verify signatures of the boot loader and kernel.")],
         summary=["Firmware starts at the reset vector, runs POST and finds a boot device.", "Stages: firmware → first sector/EFI file → boot loader → kernel → init (PID 1).", "The bootstrap lives in ROM because RAM is empty at power-on.", "MBR: 446 bytes of code, 64-byte partition table (4 entries), 2-byte signature; GPT/UEFI lift its limits.", "The boot loader loads the kernel; the kernel starts the first process."],
         subs=["Booting"], weight=1)
