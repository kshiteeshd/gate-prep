"""Computer Organization & Architecture · Module 7: Input/Output Organisation (chapters 31-35)."""
import math

from learn import Ex
from learn.author import Author

A = Author("COA")
A.section("7. Input and Output Organisation")


# =============================================================================================== 7.1
A.chapter("I/O Interfaces and Programmed I/O", "7.1 I/O Interfaces and Programmed I/O")

A.lesson("coa-programmed-io", "I/O modules, memory-mapped I/O and programmed (polled) I/O",
         key="An I/O module connects a device to the system bus, with status, control and data registers called ports. With memory-mapped I/O ports share the memory address space and ordinary load/store instructions reach them; with isolated I/O a separate address space and special IN/OUT instructions are used. In programmed I/O the CPU polls the status register until the device is ready, wasting time.",
         defs=[("I/O port", "A register in an I/O module, such as status, control or data, that the CPU reads or writes."),
               ("Memory-mapped I/O", "A scheme in which I/O ports occupy addresses in the same address space as memory."),
               ("Polling", "Repeatedly reading a device's status register to see whether it is ready.")],
         parts=[dict(h="Memory-mapped and isolated I/O", md="""| Property | Memory-mapped | Isolated (port-mapped) |
|---|---|---|
| address space | shared with memory | separate I/O space |
| instructions | ordinary load/store | special IN and OUT |
| memory address space | reduced by the I/O ports | not reduced |
| decoding | part of the memory decode | separate decoder and control line (IO/M) |
| flexibility | all addressing modes and ALU instructions work on ports | limited instruction set |

With isolated I/O a 16-bit port address gives up to 65536 ports; a control signal such as IO/M tells memory from I/O. RISC machines use memory-mapped I/O."""),
               dict(h="Programmed I/O", md="""The CPU executes a loop: read status; if not ready, repeat; else transfer one word. Every word passes through the CPU. The cost is the CPU time spent polling. If a device must be checked `f_p` times a second and each check takes `c` cycles on a clock of `F` Hz, the polling overhead is `f_p x c / F`. A slow device keeps the CPU busy for nothing, so programmed I/O is used only for simple, fast or rare transfers."""),
               dict(h="Handshaking", md="""**Synchronous** transfer relies on a common clock. **Asynchronous** transfer uses handshaking signals: the sender asserts `data valid`, the receiver replies `data accepted`, then both drop in order (a four-phase handshake). The time per transfer is set by the slower party and the delays of the signals. Status bits typically include READY, BUSY and ERROR.""")],
         examples=[Ex("Port address bits", "An isolated I/O system uses 8-bit port addresses. How many ports can it address?", ["2^8 = 256."], "**256**", verify=lambda: 2 ** 8),
                   Ex("Memory lost", "A system has a 16-bit address bus and memory-mapped I/O uses 4 KB for ports. How many bytes of address space remain for memory?", ["64 KB - 4 KB = 60 KB = 61440 bytes."], "**61440**", verify=lambda: 2 ** 16 - 4 * 1024),
                   Ex("Polling overhead", "A keyboard is polled 100 times per second; each poll takes 200 cycles on a 1 GHz processor. What fraction of CPU time is used for polling? (in percent)", ["100 x 200 = 20000 cycles per second.", "20000 / 10^9 = 2 x 10^-5, which is 0.002 percent."], "**0.002**", verify=lambda: round(100 * 200 / 1e9 * 100, 3)),
                   Ex("Busy waiting", "A sector of 512 bytes arrives from a device at one byte every 2 microseconds, and the CPU waits for each byte in a polling loop. For how many microseconds is the CPU busy with this transfer?", ["The CPU polls for the whole transfer.", "512 x 2 = 1024."], "**1024**", verify=lambda: 512 * 2),
                   Ex("Time to transfer", "A block of 1000 bytes is transferred by programmed I/O at 4 bytes per word, and each word needs 12 cycles of CPU time on a 600 MHz clock. How long does the CPU spend in microseconds?", ["250 words x 12 cycles = 3000 cycles.", "3000 / 600 MHz = 5 microseconds."], "**5**", verify=lambda: 250 * 12 / 600)],
         traps=[("Thinking isolated I/O reduces the memory space", "It is memory-mapped I/O that uses up memory addresses."),
                ("Assuming polling is free", "The CPU does no other work while waiting in the loop."),
                ("Using an interrupt in programmed I/O", "The defining feature is that the CPU checks the status itself.")],
         quick=[("In memory-mapped I/O, ports are accessed with", ["IN and OUT only", "load and store", "interrupts only", "DMA only"], 1, "They have memory addresses."),
                ("Polling means", ["the device interrupts", "the CPU reads the status repeatedly", "DMA takes the bus", "the device clock stops"], 1, "The CPU asks."),
                ("Isolated I/O needs", ["a separate control line for I/O", "no address bus", "larger memory", "interrupt vectors"], 0, "IO/M distinguishes the spaces."),
                ("A four-phase handshake is used for", ["asynchronous transfers", "synchronous transfers only", "DMA only", "cache coherence"], 0, "Request and acknowledge.")],
         summary=["Memory-mapped I/O: ports share the memory address space.", "Isolated I/O: separate space, IN and OUT, an IO/M signal.", "Programmed I/O: the CPU polls the status register.", "Polling overhead = polls per second x cycles per poll / clock rate.", "Asynchronous transfers use handshaking."],
         widget="none", hint="", subs=["Programmed I/O", "I/O transfer methods"], weight=3)

# =============================================================================================== 7.2
A.chapter("Interrupt-Driven I/O", "7.2 Interrupt-Driven I/O")

A.lesson("coa-interrupts", "Interrupts: handling, vectoring, priority and overhead",
         key="With interrupt-driven I/O the device signals when it is ready and the CPU runs an interrupt service routine (ISR), so no time is wasted polling. The CPU finishes the current instruction, saves the PC and status, finds the ISR address (vectored or by a common routine) and returns with the saved state. Priority among several devices is set by daisy chaining, a priority encoder or a masking register.",
         defs=[("Interrupt", "A signal from a device or the CPU that makes the processor suspend the current program and run a service routine."),
               ("Vectored interrupt", "An interrupt in which the device supplies a vector (address or index) that selects its service routine directly."),
               ("Interrupt latency", "The time from the interrupt request until the first instruction of the ISR starts.")],
         parts=[dict(h="Handling an interrupt", md="""1. The device raises the request line. 2. The CPU finishes the current instruction and checks the lines (if interrupts are enabled). 3. It acknowledges the request and gets the vector. 4. It pushes the PC and flags and disables lower-priority interrupts. 5. It jumps to the ISR. 6. The ISR saves registers, services the device, restores registers. 7. A return-from-interrupt instruction restores the PC and flags.

**Maskable** interrupts can be disabled by a mask bit; **non-maskable** ones (power failure) cannot. **Software** interrupts (traps) are caused by instructions; **exceptions** by errors such as divide by zero or a page fault."""),
               dict(h="Priority schemes", md="""| Scheme | How priority is decided |
|---|---|
| polling the devices | the order in which the ISR checks the status |
| daisy chain | the acknowledge signal passes from device to device; the one nearest the CPU wins |
| parallel priority (encoder) | each device has its own line, an encoder picks the highest |
| mask register | a bit per line masks that interrupt |

A higher priority interrupt can interrupt a lower-priority ISR (nested interrupts). In a daisy chain with n devices, the device nearest the CPU has the highest priority and a high-priority device can starve the others."""),
               dict(h="Overhead calculations", md="""If each interrupt costs `t_isr` seconds (latency plus ISR plus return) and devices raise `r` interrupts per second, the CPU fraction used is `r x t_isr`. A device sending one byte per interrupt at 1000 bytes per second with `t_isr` = 50 microseconds uses `1000 x 50 x 10^-6 = 5%` of the CPU. The maximum data rate = bytes per interrupt / t_isr. Interrupt-driven I/O is efficient for slow devices; fast devices use DMA.""")],
         examples=[Ex("CPU fraction", "A device interrupts 2000 times per second and each interrupt takes 40 microseconds. What percentage of the CPU does it use?", ["2000 x 40 x 10^-6 = 0.08.", "8 percent."], "**8**", verify=lambda: 2000 * 40e-6 * 100),
                   Ex("Maximum rate", "Each interrupt takes 5 microseconds and moves 4 bytes. What is the maximum sustainable data rate in MB/s (10^6 bytes)?", ["4 bytes / 5 microseconds = 0.8 x 10^6 bytes per second."], "**0.8**", verify=lambda: 4 / 5e-6 / 1e6),
                   Ex("Daisy chain", "Devices D1 to D5 are on a daisy chain with D1 nearest the CPU. D2, D4 and D5 request together. Which device is served first (give its number)?", ["The acknowledgement reaches D2 first."], "**2**", verify=lambda: min([2, 4, 5])),
                   Ex("Vector table", "The vector table starts at 0x0000 and each entry holds a 4-byte ISR address. A device supplies vector number 12. At which address is its entry?", ["12 x 4 = 48."], "**48**", verify=lambda: 12 * 4),
                   Ex("Latency", "The CPU finishes instructions that take 3 cycles on average, saves state in 20 cycles and loads the vector in 5 cycles. What is the worst-case latency in cycles if the interrupt arrives just after an instruction starts and the longest instruction takes 12 cycles?", ["12 + 20 + 5 = 37."], "**37**", verify=lambda: 12 + 20 + 5)],
         traps=[("Checking for interrupts in the middle of an instruction", "The CPU serves the interrupt after the current instruction completes."),
                ("Assuming interrupts are free", "Each interrupt costs latency, ISR and return time."),
                ("Mixing the priority direction in a daisy chain", "The device nearest the CPU has the highest priority.")],
         quick=[("A non-maskable interrupt", ["can be disabled by software", "cannot be disabled", "is a trap", "is a polling method"], 1, "Used for critical events."),
                ("Vectored interrupts give", ["the ISR address or index directly", "no ISR", "a slower response", "DMA access"], 0, "The device supplies it."),
                ("The CPU state saved on interrupt includes", ["PC and flags", "the cache", "the disk", "the page table"], 0, "Needed for return."),
                ("In a daisy chain the highest priority is", ["farthest from the CPU", "nearest the CPU", "random", "the last device"], 1, "The acknowledge passes through it first.")],
         summary=["Interrupts remove the need for polling.", "Save PC and flags, run the ISR, return.", "Vectored interrupts supply the ISR address.", "Daisy chain: nearest the CPU has the highest priority.", "CPU fraction = interrupt rate x time per interrupt."],
         widget="none", hint="", subs=["Interrupts", "Concepts"], weight=4)

# =============================================================================================== 7.3
A.chapter("Direct Memory Access", "7.3 Direct Memory Access")

A.lesson("coa-dma", "DMA controllers, transfer modes and the time they cost the CPU",
         key="A DMA controller moves blocks between a device and memory without the CPU touching each word: the CPU gives the memory address, count and direction, then the controller takes the bus. In burst mode it holds the bus for the whole block; in cycle stealing it takes the bus for one word at a time; in transparent mode it uses only the cycles the CPU does not need.",
         defs=[("DMA", "Direct memory access: transfer of data between an I/O device and memory by a controller that acts as bus master, without CPU involvement per word."),
               ("Cycle stealing", "A DMA mode in which the controller takes the bus for one memory cycle per word and gives it back."),
               ("Burst mode", "A DMA mode in which the controller holds the bus for the transfer of a whole block.")],
         parts=[dict(h="How a DMA transfer works", md="""1. The CPU programs the controller: memory start address, word count, direction. 2. The device asks for the bus (DMA request). 3. The CPU releases the bus after the current cycle (bus request/grant). 4. The controller transfers data directly, incrementing the address and decrementing the count. 5. At count zero it interrupts the CPU. The CPU is involved only at the start and the end.

| Mode | Bus use | CPU effect |
|---|---|---|
| burst (block) | holds the bus for the whole block | CPU is blocked for the burst |
| cycle stealing | one word at a time | CPU slowed slightly |
| transparent | only when the CPU does not use the bus | no slowdown, may be slow |"""),
               dict(h="Timing", md="""Time to transfer a block of `N` bytes at bus bandwidth `B` is `N / B`, plus setup. If the CPU sets up the transfer with `s` cycles and handles the completion interrupt in `i` cycles, the CPU overhead is `s + i`, independent of the block size. Compare with interrupt-driven I/O, where the overhead is `N/w x t_isr`. With cycle stealing, the CPU loses one bus cycle per word: for a device of rate `R` bytes/s on a bus of bandwidth `B`, the fraction of bus capacity used is `R / B`."""),
               dict(h="Bus use and connections", md="""A DMA controller may be an independent module or built into the device. **Single controller with channels** is shared among devices, with one channel each. The data can go through the controller (two bus cycles per word) or directly from device to memory (**fly-by**, one cycle). DMA and the cache interact: a DMA write to memory may need cache invalidation or the controller must be cache-coherent.""")],
         examples=[Ex("Transfer time", "A DMA controller moves 64 KB over a bus of 400 MB/s (1 MB = 10^6 bytes, 1 KB = 1024 bytes). What is the transfer time in microseconds? (round to one decimal)", ["65536 bytes / 400 x 10^6 = 163.84 microseconds."], "**163.8**", verify=lambda: round(65536 / 400e6 * 1e6, 1)),
                   Ex("Bus fraction", "A device streams data at 20 MB/s through cycle-stealing DMA on a 200 MB/s bus. What fraction of the bus does it use?", ["20 / 200 = 0.1."], "**0.1**", verify=lambda: 20 / 200),
                   Ex("CPU overhead", "Setting up a DMA transfer takes 500 cycles and the completion interrupt 1500 cycles. Moving a 4096-byte block by interrupts at 4 bytes per interrupt costing 300 cycles each would take how many cycles? And the DMA overhead? Answer DMA first.", ["DMA overhead 500 + 1500 = 2000.", "Interrupts: 1024 x 300 = 307200."], "**2000 and 307200**", verify=lambda: "%d and %d" % (500 + 1500, 4096 // 4 * 300)),
                   Ex("Cycles stolen", "In cycle stealing each word takes 2 bus cycles. How many bus cycles does the CPU lose when 512 words are transferred?", ["512 x 2 = 1024."], "**1024**", verify=lambda: 512 * 2),
                   Ex("Burst lock-out", "A burst moves 256 words, each needing 4 bus cycles of 10 ns. For how long (microseconds) is the CPU kept off the bus?", ["256 x 4 x 10 ns = 10240 ns = 10.24 microseconds."], "**10.24**", verify=lambda: 256 * 4 * 10 / 1000)],
         traps=[("Saying the CPU is idle during DMA", "It can run from cache or registers, but it cannot use the bus in burst mode."),
                ("Counting DMA overhead per word", "The CPU overhead is per transfer, not per word."),
                ("Forgetting the final interrupt", "The CPU is told when the transfer finishes.")],
         quick=[("DMA is best for", ["slow keyboards", "large block transfers", "single bytes", "mouse"], 1, "Setup cost is amortised."),
                ("In cycle stealing the controller takes", ["the bus for the whole block", "one bus cycle per word", "the CPU registers", "the cache"], 1, "It steals single cycles."),
                ("The CPU programs a DMA with", ["address, count and direction", "only the device name", "the cache size", "nothing"], 0, "These define the transfer."),
                ("DMA ends with", ["a reset", "an interrupt to the CPU", "a power failure", "a page fault"], 1, "Completion is signalled.")],
         summary=["The CPU sets address, count and direction; DMA moves the data.", "Modes: burst, cycle stealing, transparent.", "CPU overhead is a fixed setup plus completion interrupt.", "Transfer time = bytes / bandwidth.", "DMA uses the bus as a master."],
         widget="none", hint="", subs=["DMA & interrupts", "DMA transfers"], weight=5)

# =============================================================================================== 7.4
A.chapter("Buses and Arbitration", "7.4 Buses and Arbitration")

A.lesson("coa-buses", "System buses, bus timing and arbitration schemes",
         key="A bus is a shared set of lines for address, data and control. A synchronous bus uses a clock, an asynchronous bus uses handshaking. Peak bandwidth = (bus width in bytes) x (transfers per second). When several masters want the bus an arbiter chooses by daisy chain, centralised polling or independent request lines.",
         defs=[("Bus master", "A device that can start a transfer on the bus, such as the CPU or a DMA controller."),
               ("Arbitration", "The process of deciding which requesting master receives the bus."),
               ("Bus bandwidth", "The maximum rate of data transfer on the bus, equal to the width times the transfer rate.")],
         parts=[dict(h="Synchronous and asynchronous buses", md="""| Feature | Synchronous | Asynchronous |
|---|---|---|
| timing | common clock | handshake (request and acknowledge) |
| speed | fast, but limited by the slowest device | adapts to device speed |
| skew | clock skew limits the length | tolerates different speeds |
| complexity | simple | more control lines |

Multiplexing address and data on the same lines saves pins but halves the rate for a given pair. **Split-transaction** buses release the bus while waiting for a slow response. Bandwidth = `width / 8 x f` bytes per second per transfer per clock; burst modes or double data rate raise it."""),
               dict(h="Arbitration schemes", md="""| Scheme | How it works | Notes |
|---|---|---|
| daisy chain | a grant line passes through the devices in order | simple, fixed priority, can starve far devices |
| centralised parallel | each master has its own request and grant line | fast, many lines |
| polling | the arbiter polls devices with a counter | flexible priority, slower |
| distributed | masters compare priority codes on the bus | no central arbiter |

With a daisy chain, `n` devices need 3 shared lines (request, grant, busy) plus the chain connections. Independent requests need `2n` lines."""),
               dict(h="Typical questions", md="""You will be asked the number of cycles for a read with given address, access and data phases; the bandwidth with overhead; or which device wins the arbitration. For a transaction made of `a` address cycles, `w` wait cycles and `d` data cycles, the time is `(a + w + d)` bus clocks. A burst of `n` words costs `a + w + n` cycles, so the average cost per word is `(a + w + n)/n`.""")],
         examples=[Ex("Peak bandwidth", "A bus has 64 data lines and runs at 100 MHz with one transfer per cycle. What is the peak bandwidth in MB/s?", ["8 bytes x 100 = 800."], "**800**", verify=lambda: 64 // 8 * 100),
                   Ex("Burst cycles", "A read burst takes 1 address cycle, 3 wait cycles and then one data word per cycle. How many bus cycles for 8 words?", ["1 + 3 + 8 = 12."], "**12**", verify=lambda: 1 + 3 + 8),
                   Ex("Average bandwidth", "That bus runs at 100 MHz with 64-bit data. What is the effective bandwidth in MB/s for the 8-word burst?", ["64 bytes in 12 cycles = 64 / 12 bytes per cycle.", "x 100 MHz = 533.3 MB/s."], "**533.3**", verify=lambda: round(64 / 12 * 100, 1)),
                   Ex("Request lines", "A system uses centralised parallel arbitration with 6 masters. How many request and grant lines are needed in total?", ["One request and one grant line per master: 12."], "**12**", verify=lambda: 2 * 6),
                   Ex("Winner", "On a daisy-chained bus the grant passes through masters M1, M2, M3, M4 in order. M3 and M4 request. Which wins? (give its number)", ["The grant reaches M3 first."], "**3**", verify=lambda: min(3, 4))],
         traps=[("Using bits as bytes in the bandwidth", "Divide the width by 8."),
                ("Counting the wait cycles once per word in a burst", "They occur once before the burst."),
                ("Thinking daisy chain is fair", "The nearest device always wins.")],
         quick=[("An asynchronous bus uses", ["a common clock", "handshaking signals", "no control lines", "only one master"], 1, "Request and acknowledge."),
                ("A daisy chain gives priority to", ["the farthest device", "the nearest device to the arbiter", "the newest device", "the slowest device"], 1, "The grant passes in order."),
                ("Multiplexing address and data on the same lines", ["saves pins", "doubles the speed", "removes the clock", "needs no arbiter"], 0, "At the cost of cycles."),
                ("Bus bandwidth is", ["width x frequency", "width + frequency", "frequency / width", "width only"], 0, "Bytes times transfers per second.")],
         summary=["Bandwidth = width in bytes x transfers per second.", "Synchronous buses use a clock; asynchronous use handshakes.", "Arbitration: daisy chain, parallel, polling, distributed.", "A burst costs address + wait + n cycles.", "Daisy chains give fixed priority by position."],
         widget="none", hint="", subs=["Buses"], weight=3)

# =============================================================================================== 7.5
A.chapter("I/O Performance", "7.5 I/O Performance")

A.lesson("coa-io-performance", "Comparing polling, interrupts and DMA by CPU time and throughput",
         key="Compare the three methods by the CPU time per byte and the maximum rate they support. Polling uses all the time while waiting; interrupts cost t_isr per transfer; DMA costs a fixed setup plus completion per block, so its CPU cost per byte falls as the block grows. Throughput of a chain of components is limited by its slowest component.",
         defs=[("Throughput", "The number of bytes (or operations) completed per unit time."),
               ("Bottleneck", "The slowest component of a chain, which limits the throughput of the whole chain."),
               ("CPU utilisation by I/O", "The fraction of CPU time spent handling input or output.")],
         parts=[dict(h="Method comparison", md="""| Method | CPU cost | Best for |
|---|---|---|
| polling | 100% while waiting | fast, predictable devices |
| interrupt | rate x t_isr | slow or sporadic devices |
| DMA | (setup + completion) per block | disks, networks, large blocks |

For a device producing `R` bytes per second and `w` bytes per transfer: polling needs the CPU to check at least `R/w` times a second; interrupts add `R/w x t_isr` CPU time per second; DMA with block size `N` adds `R/N x (setup + completion)`. Choose the method whose CPU fraction is below the available time."""),
               dict(h="Throughput of a chain", md="""Data passing a device, bus and memory is limited by the slowest: `throughput = min(device rate, bus rate, memory rate)`. Disk read of a 4 KB block takes access time plus transfer; the effective rate is `block / access time`, usually far below the media transfer rate for small blocks. **I/O operations per second** = 1 / average access time. With two independent paths the rates add."""),
               dict(h="Typical figures", md="""A keyboard produces about 10 bytes per second; a mouse about 100; a 100 Mbps network 12.5 MB/s; a disk 100 MB/s; an SSD 500 MB/s or more; main memory tens of GB/s. Amdahl's law applies: speeding up the CPU does not help a program limited by I/O. If I/O takes 20% of the time, even an infinitely fast CPU gives at most a 1.25 times speedup.""")],
         examples=[Ex("Interrupt CPU load", "A network card receives 10^5 packets per second and each interrupt costs 4 microseconds. What fraction of the CPU does the interrupt handling use?", ["10^5 x 4 x 10^-6 = 0.4."], "**0.4**", verify=lambda: 1e5 * 4e-6),
                   Ex("DMA CPU load", "The same card uses DMA with 64 KB blocks; the setup plus completion cost 20 microseconds per block. The packets carry 1 KB each, so 10^5 packets per second is 100 MB/s (using 1 KB = 1000 bytes). What fraction of the CPU does DMA use?", ["Blocks per second = 100 x 10^6 / 65536 = 1526.", "CPU time = 1526 x 20 x 10^-6 = 0.0305 (about 3 percent)."], "**0.03**", verify=lambda: round(100e6 / 65536 * 20e-6, 2)),
                   Ex("Slowest component", "A device delivers 80 MB/s, the bus 400 MB/s and the memory 200 MB/s. What is the throughput in MB/s?", ["The minimum of 80, 400 and 200."], "**80**", verify=lambda: min(80, 400, 200)),
                   Ex("Disk operations", "A disk has an average access time of 12.5 ms for 4 KB blocks. How many I/O operations per second can it do?", ["1 / 12.5 ms = 80."], "**80**", verify=lambda: 1000 / 12.5),
                   Ex("Amdahl with I/O", "I/O takes 20% of the run time of a program. What is the maximum speedup from an infinitely fast CPU?", ["1/(0.2) = 5."], "**5**", verify=lambda: 1 / 0.2)],
         traps=[("Ignoring the bottleneck", "The slowest part decides the throughput."),
                ("Using the media rate for small blocks", "Access time dominates small transfers."),
                ("Assuming DMA cost grows with the block size", "The CPU cost is per block, not per byte.")],
         quick=[("The throughput of a chain is the", ["maximum rate", "minimum rate", "sum of rates", "average rate"], 1, "The bottleneck."),
                ("For a slow, rare device the best method is", ["DMA", "interrupts", "burst DMA", "polling with a fast loop"], 1, "Low overhead when idle."),
                ("DMA cost per byte falls with", ["larger blocks", "smaller blocks", "slower buses", "smaller memory"], 0, "A fixed overhead is shared."),
                ("I/O ops per second =", ["access time", "1 / access time", "access time squared", "block size"], 1, "Reciprocal of the access time.")],
         summary=["Polling uses the CPU while waiting; interrupts cost per transfer; DMA per block.", "Throughput = min of component rates.", "Small disk blocks are dominated by access time.", "DMA overhead per byte shrinks with block size.", "Amdahl's law limits speedup when I/O is a large fraction."],
         widget="none", hint="", subs=["I/O performance"], weight=4)
