"""Computer Organization & Architecture · Module 6: Main Memory, Virtual Memory and Storage (chapters 26-30)."""
import math

from learn import Ex
from learn.author import Author

A = Author("COA")
A.section("6. Main Memory, Virtual Memory and Storage")


def lg(x):
    return int(math.log2(x))


# =============================================================================================== 6.1
A.chapter("Main Memory Organisation", "6.1 Main Memory Organisation")

A.lesson("coa-main-memory", "SRAM, DRAM, memory chips, address decoding and refresh",
         key="SRAM stores a bit in a flip-flop (fast, no refresh, costly) and is used for caches; DRAM stores a bit as charge on a capacitor (dense, cheap) and must be refreshed, so it is used for main memory. A memory of W words by B bits built from M x N chips needs (W/M) x (B/N) chips; the high address bits drive a decoder that selects a row of chips.",
         defs=[("DRAM", "Dynamic RAM: each bit is a capacitor and a transistor that must be refreshed periodically."),
               ("SRAM", "Static RAM: each bit is held by a flip-flop of about six transistors and needs no refresh."),
               ("Refresh", "Reading and rewriting every row of a DRAM within a fixed interval so that the stored charge is not lost.")],
         parts=[dict(h="SRAM and DRAM", md="""| Property | SRAM | DRAM |
|---|---|---|
| cell | 6 transistors | 1 transistor and 1 capacitor |
| speed | faster | slower |
| density and cost | low density, costly | high density, cheap |
| refresh | none | needed |
| address | full address at once | row then column (multiplexed) |
| use | cache | main memory |

DRAM address lines are multiplexed: the row address is sent with RAS and the column address with CAS, halving the pins. A 1G x 1 DRAM has 30 address bits but needs only 15 pins. Refresh cost: if R rows each need t_r and all must be refreshed every T, the fraction of time spent refreshing is `R x t_r / T`."""),
               dict(h="Building a memory from chips", md="""To make a memory of `W x B` bits from chips of `M x N` bits: chips in a column to extend the word count `W/M`, chips in a row to widen the word `B/N`; total `(W/M)(B/N)`. Address lines: `log2 W` in all; the low `log2 M` go to every chip and the top `log2(W/M)` go to a decoder that produces the chip selects. Example: 64K x 16 from 16K x 8 chips needs (4)(2) = 8 chips, a 2-to-4 decoder on the top two address bits, and two chips (high and low byte) enabled together."""),
               dict(h="Typical numbers", md="""Chip count = total bits / bits per chip when the shapes fit. A chip with `a` address lines and `d` data lines holds `2^a x d` bits. A memory map assigns each chip a range: for chips of 16K words in a 64K space the ranges are 0000-3FFF, 4000-7FFF, 8000-BFFF and C000-FFFF, selected by address bits A15 and A14.""")],
         examples=[Ex("Chip count", "How many 16K x 8 chips build a 64K x 16 memory?", ["Rows: 64K / 16K = 4.", "Columns: 16 / 8 = 2.", "4 x 2 = 8."], "**8**", verify=lambda: (64 // 16) * (16 // 8)),
                   Ex("Decoder", "In that memory, how many address lines feed the decoder that selects a row of chips?", ["64K words use 16 address lines; each 16K chip takes 14.", "The other 2 go to the decoder."], "**2**", verify=lambda: lg(64 * 1024) - lg(16 * 1024)),
                   Ex("Refresh overhead", "A DRAM has 8192 rows. Refreshing one row takes 60 ns and every row must be refreshed every 64 ms. What percentage of time is spent refreshing? (three decimals)", ["8192 x 60 ns = 491.52 microseconds.", "Divide by 64 ms: 0.768 percent."], "**0.768**", verify=lambda: round(8192 * 60e-9 / 64e-3 * 100, 3)),
                   Ex("Chip capacity", "A RAM chip has 14 address lines and 4 data lines. What is its capacity in KB? (1 KB = 1024 bytes)", ["2^14 x 4 bits = 65536 bits = 8192 bytes = 8 KB."], "**8**", verify=lambda: 2 ** 14 * 4 // 8 // 1024),
                   Ex("Multiplexed pins", "A 4M x 1 DRAM uses multiplexed row and column addresses. How many address pins does it need?", ["22 address bits are needed in total.", "Row and column each take 11 pins."], "**11**", verify=lambda: lg(4 * 2 ** 20) // 2)],
         traps=[("Dividing capacities in bytes by capacities in bits", "Convert to the same unit before computing chip counts."),
                ("Counting refresh as zero cost", "Refresh takes a fraction of the bandwidth."),
                ("Using all address lines for each chip", "Each chip receives only log2(M) of them.")],
         quick=[("Main memory is usually", ["SRAM", "DRAM", "ROM", "a register file"], 1, "It is cheap and dense."),
                ("DRAM needs refresh because", ["it uses flip-flops", "charge leaks from capacitors", "it is volatile ROM", "of the address multiplexing"], 1, "The capacitor discharges."),
                ("RAS and CAS select", ["row and column", "read and write", "refresh and clear", "read and cache"], 0, "Multiplexed address halves."),
                ("A 2^a x d chip stores", ["a + d bits", "a x d bits", "2^a x d bits", "2^(a + d) bits"], 2, "2^a words of d bits.")],
         summary=["SRAM: fast, flip-flop, for caches; DRAM: dense, needs refresh.", "DRAM addresses are multiplexed into row and column.", "Chips needed = (W/M)(B/N).", "High address bits feed a chip-select decoder.", "Refresh fraction = rows x time per row / refresh interval."],
         widget="none", hint="", subs=["Main memory"], weight=4)

# =============================================================================================== 6.2
A.chapter("Memory Interleaving and Bandwidth", "6.2 Memory Interleaving and Bandwidth")

A.lesson("coa-interleaving", "Interleaved memory modules, access time and bandwidth",
         key="In low-order interleaving consecutive words lie in consecutive modules, so m modules can be accessed in an overlapped fashion. If a module needs t_a to access a word and the bus transfer takes t_b, sequential words arrive about every max(t_b, t_a/m). The bandwidth of an m-way interleaved memory reaches up to m words per module access time.",
         defs=[("Memory interleaving", "Spreading consecutive addresses over several modules so that their accesses overlap."),
               ("Low-order interleaving", "Using the low-order address bits to choose the module, so consecutive words are in different modules."),
               ("Memory bandwidth", "The amount of data transferred per unit time, such as bytes per second.")],
         parts=[dict(h="High-order and low-order", md="""| Scheme | Module chosen by | Consecutive words | Use |
|---|---|---|---|
| high-order (block) | top address bits | same module | simple extension of capacity |
| low-order interleaving | bottom address bits | different modules | overlapped sequential access |

With m modules and low-order interleaving, word `a` is in module `a mod m` at offset `a div m`. A request pattern that jumps by a multiple of m hits the same module each time and loses the benefit (**stride conflict**)."""),
               dict(h="Timing", md="""If a module needs `T` per access and there are `m` modules accessed in sequence, a burst of `n` consecutive words takes roughly `T + (n - 1) x T/m` when the bus can deliver one word every `T/m`. When m words can be started simultaneously, a batch of m words costs `T`, so `n` words cost `ceil(n/m) x T`. The effective cycle per word is `T/m` for large n. The limit is the bus: a bus that moves one word per `t_b` makes the rate `1/max(t_b, T/m)`."""),
               dict(h="Bandwidth examples", md="""A bus of w bits at f MHz transfers `w/8 x f` MB/s. A DRAM burst is delivered over a bus with 64 bits at 100 MHz: 800 MB/s. If a memory module of access time 80 ns with a 32-bit word is 4-way interleaved, up to `4 x 4 B / 80 ns = 200 MB/s` is possible. Wider words and more modules both raise bandwidth. In practice caches fetch a block as a burst from an interleaved memory to reduce the miss penalty.""")],
         examples=[Ex("Module of a word", "Memory is 4-way low-order interleaved. In which module is word address 27?", ["27 mod 4 = 3."], "**3**", verify=lambda: 27 % 4),
                   Ex("Batch time", "An 8-way interleaved memory with an 80 ns access time per module reads 64 consecutive words in batches of 8. How long does it take (ns)?", ["64 / 8 = 8 batches.", "8 x 80 = 640."], "**640**", verify=lambda: 64 // 8 * 80),
                   Ex("Without interleaving", "The same 64 words from a single module (no overlap) take how many ns?", ["64 x 80 = 5120."], "**5120**", verify=lambda: 64 * 80),
                   Ex("Bus bandwidth", "A bus is 64 bits wide and runs at 200 MHz with one transfer per cycle. What is the peak bandwidth in MB/s?", ["8 bytes x 200 = 1600."], "**1600**", verify=lambda: 64 // 8 * 200),
                   Ex("Interleaved bandwidth", "A module has an 80 ns access time and a 4-byte word, with 4-way interleaving. What is the peak bandwidth in MB/s?", ["4 words of 4 bytes per 80 ns = 16 B / 80 ns = 200 MB/s."], "**200**", verify=lambda: 4 * 4 / 80e-9 / 1e6)],
         traps=[("Mixing high-order and low-order selection", "Low-order interleaving puts consecutive words in different modules."),
                ("Ignoring stride conflicts", "A stride equal to the number of modules always hits the same module."),
                ("Using ns as seconds", "Convert nanoseconds consistently.")],
         quick=[("In low-order interleaving word a is in module", ["a div m", "a mod m", "a + m", "m - a"], 1, "The remainder selects the module."),
                ("Interleaving helps most with", ["sequential accesses", "random accesses to one module", "stride equal to m", "single words"], 0, "Consecutive words overlap."),
                ("Bandwidth of a 32-bit bus at 100 MHz is", ["100 MB/s", "200 MB/s", "400 MB/s", "3200 MB/s"], 2, "4 B x 100."),
                ("The bandwidth limit is the", ["slowest of memory and bus rates", "fastest", "average", "cache size"], 0, "A pipeline runs at its slowest stage.")],
         summary=["Low-order interleaving: module = address mod m.", "Overlapped access gives about one word per T/m.", "Batches of m words take one access time.", "Bandwidth = bus width in bytes x frequency.", "Strides that are multiples of m defeat interleaving."],
         widget="none", hint="", subs=["Interleaving and bandwidth"], weight=4)

# =============================================================================================== 6.3
A.chapter("Virtual Memory and Paging", "6.3 Virtual Memory and Paging")

A.lesson("coa-virtual-memory", "Virtual memory, paging, page tables and address translation",
         key="Virtual memory gives each program a large address space by mapping virtual pages to physical frames through a page table kept in memory. A virtual address splits into page number and offset; the page table maps the page number to a frame number. Page table size = number of virtual pages x entry size. A page fault loads the page from disk.",
         defs=[("Page and frame", "A page is a fixed-size block of the virtual address space; a frame is a block of physical memory of the same size."),
               ("Page table", "A table with one entry per virtual page giving its frame number and status bits such as valid and dirty."),
               ("Page fault", "An access to a page that is not in main memory, which makes the operating system load it from disk.")],
         parts=[dict(h="Address translation", md="""With virtual address of V bits, physical address of P bits and page size of `2^k` bytes: offset = k bits; virtual page number (VPN) = V - k bits; physical frame number (PFN) = P - k bits. Number of virtual pages = `2^(V-k)`. The page table entry holds the PFN plus control bits (valid, dirty, reference, protection). **Page table size** = `2^(V-k) x entry size`.

Example: V = 32, page 4 KB (k = 12): VPN 20 bits so 1M pages; with 4-byte entries the table is 4 MB per process."""),
               dict(h="Multilevel and inverted tables", md="""A single large table wastes memory for sparse address spaces, so tables are split into **levels**: the VPN is divided into fields, each indexing one level; only the levels in use are allocated. A two-level scheme with a 10/10/12-bit split uses a 1K-entry top table and 1K-entry second-level tables of 4 KB each. An **inverted page table** has one entry per physical frame and is searched by hash. The number of memory accesses for a lookup without a TLB equals the number of levels plus one for the data."""),
               dict(h="Page faults", md="""On a fault the OS finds a free frame (or replaces a page with a policy such as LRU), reads the page from disk (milliseconds) and updates the table. The effective access time with fault rate p is `(1 - p) x t_m + p x t_fault`. Because disk access is about 10^5 times slower than memory, p must be very small. Page size trade-off: larger pages shrink the page table and the TLB miss rate but increase internal fragmentation and transfer time.""")],
         examples=[Ex("Number of pages", "A system has 32-bit virtual addresses and 4 KB pages. How many virtual pages are there?", ["Offset 12 bits, VPN 20 bits.", "2^20 = 1048576."], "**1048576**", verify=lambda: 2 ** (32 - 12)),
                   Ex("Page table size", "With 4-byte entries, what is the single-level page table size in MB?", ["1M entries x 4 bytes = 4 MB."], "**4**", verify=lambda: 2 ** 20 * 4 // 2 ** 20),
                   Ex("Frame number bits", "Physical addresses have 36 bits and the page size is 4 KB. How many bits does the frame number have?", ["36 - 12 = 24."], "**24**", verify=lambda: 36 - 12),
                   Ex("Two-level tables", "A 32-bit virtual address with 4 KB pages uses two levels with 10 bits each. How many entries does the top-level table have?", ["2^10 = 1024."], "**1024**", verify=lambda: 2 ** 10),
                   Ex("Effective access time", "Memory access takes 100 ns, a page fault takes 8 ms and the fault rate is 1 in 10^5 accesses. What is the effective access time in ns?", ["(1 - 10^-5) x 100 + 10^-5 x 8,000,000 = 100 + 80 = 180 (about)."], "**180**", verify=lambda: round((1 - 1e-5) * 100 + 1e-5 * 8_000_000))],
         traps=[("Using the physical address width for the page table", "The number of entries depends on the virtual address width."),
                ("Forgetting the offset bits", "VPN = V - log2(page size)."),
                ("Counting the data access as part of the translation", "Translation costs one access per level, plus one for the data.")],
         quick=[("The number of page table entries is", ["2^(physical bits)", "2^(VPN bits)", "2^(offset bits)", "the frame count"], 1, "One per virtual page."),
                ("The offset bits of a 8 KB page", ["10", "12", "13", "16"], 2, "log2 8192."),
                ("A page fault is handled by", ["the TLB", "the operating system", "the cache", "the ALU"], 1, "It loads the page from disk."),
                ("Multilevel tables save space because", ["unused subtrees are not allocated", "they remove the offset", "pages are larger", "the TLB is bigger"], 0, "Sparse address spaces.")],
         summary=["VA = VPN + offset; PA = PFN + offset.", "Page table entries = 2^(VPN bits).", "Page table size = entries x entry size.", "Multilevel tables allocate only used parts.", "A page fault costs milliseconds, so it must be rare."],
         widget="none", hint="", subs=["Virtual memory"], weight=5)

# =============================================================================================== 6.4
A.chapter("TLB and Effective Access Time", "6.4 TLB and Effective Access Time")

A.lesson("coa-tlb", "The TLB, translation caching and effective memory access time",
         key="A translation lookaside buffer (TLB) caches recent page-to-frame mappings. On a TLB hit the translation costs only the TLB time; on a miss the page table must be walked, costing extra memory accesses. EAT = h (t_tlb + t_m) + (1 - h)(t_tlb + k t_m + t_m), where k is the number of page table levels.",
         defs=[("TLB", "A small, fast cache of recently used page table entries."),
               ("TLB hit ratio", "The fraction of translations found in the TLB."),
               ("Effective access time (EAT)", "The average time of one memory reference including translation.")],
         parts=[dict(h="Effective access time", md="""For a single-level table:

`EAT = h (t_tlb + t_m) + (1 - h)(t_tlb + t_m + t_m)`

The miss pays one extra memory access to read the page table entry; the second `t_m` reads the data. With t_tlb = 10 ns, t_m = 100 ns and h = 0.9, EAT = 0.9 x 110 + 0.1 x 210 = 120 ns. For k levels the miss costs `k` table accesses: `(1 - h)(t_tlb + k t_m + t_m)`. If the TLB is searched in parallel with a cache that is addressed by virtual bits, the TLB time may overlap."""),
               dict(h="Including caches and faults", md="""When the data cache is physically tagged, each reference needs translation before the tag compare. Combine as follows: translation time (TLB hit or walk) plus the cache access (AMAT). With page faults at rate p: `EAT = (1 - p) x EAT_translation_and_memory + p x t_fault`. TLB reach = entries x page size, the amount of memory the TLB can map: 64 entries of 4 KB cover 256 KB. A larger page size increases the reach."""),
               dict(h="TLB organisation", md="""TLBs are usually fully or highly associative with 16 to 512 entries. On a context switch the TLB is flushed or its entries are tagged with an **address-space identifier (ASID)**. A TLB miss can be handled by hardware (page walk) or by software (the OS refills it, as in MIPS). A TLB entry holds VPN, PFN and status bits, and the lookup compares the VPN with all tags at once.""")],
         examples=[Ex("EAT", "TLB access 10 ns, memory access 100 ns, TLB hit ratio 0.9, single-level page table. What is the EAT in ns?", ["Hit: 10 + 100 = 110.", "Miss: 10 + 100 + 100 = 210.", "0.9 x 110 + 0.1 x 210 = 120."], "**120**", verify=lambda: round(0.9 * (10 + 100) + 0.1 * (10 + 100 + 100))),
                   Ex("Two-level table", "The same machine has a two-level page table (a miss reads two table entries). What is the EAT in ns?", ["Miss: 10 + 2 x 100 + 100 = 310.", "0.9 x 110 + 0.1 x 310 = 130."], "**130**", verify=lambda: round(0.9 * (10 + 100) + 0.1 * (10 + 2 * 100 + 100))),
                   Ex("TLB reach", "A TLB has 128 entries and the page size is 8 KB. What is the TLB reach in KB?", ["128 x 8 = 1024."], "**1024**", verify=lambda: 128 * 8),
                   Ex("Needed hit ratio", "With t_tlb = 0 and t_m = 100 ns, what hit ratio gives an EAT of 110 ns with a single-level page table?", ["EAT = 100 + (1 - h) x 100 = 110.", "1 - h = 0.1, so h = 0.9."], "**0.9**", verify=lambda: 1 - (110 - 100) / 100),
                   Ex("With page faults", "The EAT without faults is 120 ns. A page fault costs 5 ms and occurs once in 10^6 accesses. What is the EAT in ns? (round to the nearest integer)", ["(1 - 10^-6) x 120 + 10^-6 x 5,000,000 = 125."], "**125**", verify=lambda: round((1 - 1e-6) * 120 + 1e-6 * 5_000_000))],
         traps=[("Charging the TLB time only on hits", "The TLB is looked up on every reference."),
                ("Forgetting the data access after the walk", "A miss costs the table accesses plus the data access."),
                ("Using the page size in KB as the TLB reach", "Multiply by the number of entries.")],
         quick=[("A TLB stores", ["data blocks", "page table entries", "instructions", "disk blocks"], 1, "Recent translations."),
                ("A TLB miss with a 2-level table needs", ["1 table access", "2 table accesses", "no accesses", "a disk read"], 1, "One per level."),
                ("TLB reach =", ["entries x page size", "entries + page size", "page size / entries", "entries only"], 0, "Memory covered by the TLB."),
                ("ASIDs let a TLB", ["avoid flushing at context switches", "grow larger", "skip page faults", "become write-back"], 0, "Entries are tagged by process.")],
         summary=["EAT = h (t_tlb + t_m) + (1 - h)(t_tlb + k t_m + t_m).", "A TLB miss costs a page-table walk.", "TLB reach = entries x page size.", "Faults add p x fault time.", "ASIDs avoid flushing the TLB on switches."],
         widget="none", hint="", subs=["TLB and EAT"], weight=5)

# =============================================================================================== 6.5
A.chapter("Secondary Storage and RAID", "6.5 Secondary Storage and RAID")

A.lesson("coa-disk-raid", "Disk organisation, access time and RAID levels",
         key="A disk access takes seek time (moving the head) plus rotational latency (on average half a revolution) plus transfer time (block size over the transfer rate) plus controller overhead. Disk capacity = surfaces x tracks per surface x sectors per track x sector size. RAID combines disks for speed (striping) and reliability (mirroring or parity).",
         defs=[("Seek time", "The time to move the read-write head to the required track."),
               ("Rotational latency", "The time for the required sector to rotate under the head; on average half a revolution."),
               ("RAID", "A redundant array of independent disks that combines several disks to improve performance, reliability or both.")],
         parts=[dict(h="Access time", md="""`T = seek + rotational latency + transfer + overhead`. For a disk at `R` rpm one revolution takes `60/R` s, so the average rotational latency is `30/R` s. At 7200 rpm a revolution is 8.33 ms and the average latency 4.17 ms. The transfer time for one sector = revolution time / sectors per track. Sequential reads avoid repeated seeks and rotation waits, so their rate approaches `bytes per track / revolution time`.

Capacity = `heads x cylinders x sectors per track x bytes per sector`."""),
               dict(h="RAID levels", md="""| Level | Idea | Usable capacity (N disks) | Fault tolerance |
|---|---|---|---|
| RAID 0 | striping | N | none |
| RAID 1 | mirroring | N/2 | one disk per pair |
| RAID 4 | striping with a dedicated parity disk | N - 1 | one disk |
| RAID 5 | striping with distributed parity | N - 1 | one disk |
| RAID 6 | two parity blocks | N - 2 | two disks |

RAID 5 spreads the parity over all disks, which avoids the parity-disk bottleneck of RAID 4. A small write in RAID 5 needs 4 disk accesses (read old data and parity, write new data and parity)."""),
               dict(h="Bits and bytes of storage", md="""SSDs have no seek or rotation; access time is around 0.1 ms but erase blocks limit writing. For tape and optical media the same model applies with a different seek. Cylinder-based layout keeps related data on the same cylinder to avoid head movement. Mean time to failure for N disks without redundancy is `MTTF / N`, so arrays need redundancy.""")],
         examples=[Ex("Rotational latency", "A disk spins at 7200 rpm. What is the average rotational latency in ms? (two decimals)", ["One revolution is 60/7200 s = 8.33 ms.", "Half a revolution = 4.17 ms."], "**4.17**", verify=lambda: round(30 / 7200 * 1000, 2)),
                   Ex("Access time", "Seek 8 ms, average rotational latency 4 ms, transfer rate 100 MB/s, a 4 KB block and 0.2 ms of controller overhead. What is the average access time in ms? (two decimals)", ["Transfer = 4096 / 100e6 = 0.04 ms.", "8 + 4 + 0.04 + 0.2 = 12.24."], "**12.24**", verify=lambda: round(8 + 4 + 4096 / 100e6 * 1000 + 0.2, 2)),
                   Ex("Capacity", "A disk has 8 surfaces, 1000 tracks per surface, 500 sectors per track and 512 bytes per sector. What is its capacity in MB (1 MB = 10^6 bytes)? (up to 3 decimals)", ["8 x 1000 x 500 x 512 = 2,048,000,000 bytes.", "= 2048 MB."], "**2048**", verify=lambda: 8 * 1000 * 500 * 512 / 1e6),
                   Ex("RAID 5 capacity", "A RAID 5 array has 6 disks of 2 TB each. What is the usable capacity in TB?", ["(6 - 1) x 2 = 10."], "**10**", verify=lambda: (6 - 1) * 2),
                   Ex("RAID 1", "A RAID 1 array uses 8 disks of 1 TB each. How many TB of data can it store?", ["Half the disks hold copies: 4 TB."], "**4**", verify=lambda: 8 // 2 * 1)],
         traps=[("Using a full revolution as the average latency", "On average the sector is half a revolution away."),
                ("Counting parity disks as data capacity", "Usable capacity is N - 1 for RAID 4 and 5."),
                ("Ignoring the unit of the transfer rate", "Convert MB/s and bytes consistently.")],
         quick=[("Average rotational latency is", ["one revolution", "half a revolution", "a quarter revolution", "two revolutions"], 1, "On average."),
                ("RAID 0 provides", ["redundancy", "striping without redundancy", "mirroring", "double parity"], 1, "Performance only."),
                ("RAID 5 stores parity", ["on one disk", "spread over all disks", "nowhere", "in memory"], 1, "Distributed parity."),
                ("Disk access time sums", ["seek, rotational latency and transfer", "seek only", "rotation only", "transfer only"], 0, "Plus overhead.")],
         summary=["Access time = seek + rotational latency + transfer + overhead.", "Average latency = half a revolution = 30/rpm seconds.", "Capacity = surfaces x tracks x sectors x bytes.", "RAID 5: N - 1 disks of data, one failure tolerated.", "RAID 1 halves the capacity."],
         widget="disk", hint="", subs=["Disk and RAID"], weight=4)
