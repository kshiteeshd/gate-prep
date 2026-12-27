"""Operating Systems · Module 7 (files, disks, I/O): curated conceptual questions."""
from content.kit import C

S = "OS"

C(S, "File Concepts & Directories", "File concepts", [
    ("e", 1, "s", "The kernel structure that holds a file's attributes and block pointers is called the", ["inode / file control block", "page table", "TLB", "superblock"], 0, "One per file."),
    ("e", 1, "s", "Which operation moves the current position within an open file?", ["seek (reposition)", "open", "truncate", "link"], 0, "lseek."),
    ("m", 1, "s", "A file descriptor is", ["an index into the per-process open-file table", "a disk address", "the file's name", "a process id"], 0, "Returned by open()."),
    ("m", 1, "s", "The system-wide open-file table keeps for each open file", ["an open count and a copy of the FCB", "the current position of each process", "the file name only", "the free list"], 0, "Positions are per process."),
    ("m", 1, "s", "Which access method is best for a database that reads arbitrary records?", ["Direct access", "Sequential access", "Tape access", "Append only"], 0, "Relative addressing."),
    ("m", 1, "s", "Unix identifies the type of an executable file mainly by", ["a magic number at its start", "its extension only", "its colour", "its owner"], 0, "Also by extension for users."),
    ("m", 1, "s", "A shared (read) lock allows", ["several processes to read simultaneously", "one writer only", "no readers", "only the owner"], 0, "An exclusive lock is for writers."),
    ("h", 2, "s", "Session semantics (as in AFS) means that a write", ["becomes visible to others only after the file is closed", "is visible at once", "is never visible", "is visible after reboot"], 0, "Contrast with Unix semantics."),
    ("h", 2, "s", "Memory-mapped files let a process", ["read and write file data using ordinary memory accesses", "avoid the file system", "disable paging", "avoid permissions"], 0, "The file is mapped into the address space."),
    ("m", 1, "s", "When a file is closed, its entry is removed from the system-wide table when", ["its open count reaches zero", "any process closes it", "the OS reboots", "the disk is full"], 0, "Count of opens."),
])

C(S, "File Concepts & Directories", "Directories", [
    ("e", 1, "s", "Which directory structure suffers from name collisions between users?", ["Single-level directory", "Tree-structured directory", "Two-level directory", "Acyclic-graph directory"], 0, "All files share one namespace."),
    ("e", 1, "s", "A path starting at the root is", ["absolute", "relative", "symbolic", "hashed"], 0, "Independent of the current directory."),
    ("m", 1, "s", "A symbolic link", ["stores the path name of the target", "shares the target's inode", "increments the link count", "cannot be dangling"], 0, "It may dangle."),
    ("m", 1, "s", "A hard link", ["is another name for the same inode", "stores a path", "can cross file systems", "works for directories freely"], 0, "Link count tracks them."),
    ("m", 1, "s", "Why are hard links to directories disallowed?", ["They could create cycles", "They are too small", "They need a larger inode", "They are slow to read"], 0, "Cycles break traversal."),
    ("m", 1, "s", "A general-graph directory needs", ["cycle detection or garbage collection", "no special handling", "a larger disk", "two-level naming"], 0, "Reference counts of a cycle never reach zero."),
    ("m", 1, "s", "The data blocks of a file with several hard links are freed when", ["the link count is zero and the file is no longer open", "any link is deleted", "the owner logs out", "the disk is unmounted"], 0, "Counting references."),
    ("h", 2, "s", "A directory implemented as a hash table", ["gives fast lookup but has a fixed size problem", "is always slower than a list", "cannot store names", "needs no space"], 0, "Collisions and resizing."),
    ("h", 2, "s", "The directory cache (dentry cache) speeds up", ["path name resolution", "disk seeks", "page replacement", "context switches"], 0, "Avoids repeated directory reads."),
    ("m", 1, "s", "Mounting a file system", ["attaches it at a mount point in the directory tree", "formats the disk", "deletes files", "copies it to memory"], 0, "Makes it accessible."),
])

C(S, "File Allocation & Free Space", "Allocation methods", [
    ("e", 1, "s", "Contiguous allocation suffers from", ["external fragmentation", "slow sequential access", "no direct access", "pointer overhead"], 0, "Needs runs of free blocks."),
    ("e", 1, "s", "Linked allocation does not support", ["efficient direct access", "sequential access", "dynamic growth", "files without holes"], 0, "Block i needs i + 1 reads."),
    ("m", 1, "s", "Which allocation method needs an index block per file?", ["Indexed", "Contiguous", "Linked", "Extent-based"], 0, "Pointers to all blocks."),
    ("m", 1, "s", "Which allocation method is least reliable if one block is damaged?", ["Linked", "Contiguous", "Indexed", "All equal"], 0, "A lost pointer loses the rest."),
    ("m", 1, "s", "With contiguous allocation the directory entry stores", ["the start block and length", "all block numbers", "only the first block", "the index block"], 0, "Enough to compute any block."),
    ("m", 1, "s", "Clusters in linked allocation", ["reduce the pointer overhead but raise internal fragmentation", "remove all pointers", "remove the need for the directory", "speed up the CPU"], 0, "Several sectors per unit."),
    ("h", 2, "s", "An extent-based file system stores", ["a few (start, length) runs per file", "one pointer per block", "only names", "only the first block"], 0, "A compromise between contiguous and indexed."),
    ("h", 2, "s", "Which allocation is best for a read-only file system with sequential reads?", ["Contiguous", "Linked", "Indexed with many levels", "Hashed"], 0, "Minimal seeking."),
    ("m", 1, "s", "A disadvantage of indexed allocation is", ["the index block's overhead for small files", "external fragmentation", "no direct access", "need for compaction"], 0, "One block of pointers per file."),
    ("h", 2, "s", "Growing a contiguous file may require", ["moving it to a larger free run", "nothing", "a new inode", "a linked list"], 0, "Or pre-allocating extra space."),
])

C(S, "File Allocation & Free Space", "Free space", [
    ("e", 1, "s", "A bit vector for free space uses", ["one bit per disk block", "one byte per file", "one word per inode", "one bit per sector track"], 0, "N bits for N blocks."),
    ("m", 1, "s", "Which free-space method makes it easy to find contiguous free blocks?", ["Bit vector", "Linked list", "Grouping", "Hash table"], 0, "Scan for runs of 1s."),
    ("m", 1, "s", "A linked list of free blocks", ["uses no extra space beyond the free blocks themselves", "needs a bitmap", "supports fast contiguous search", "is smaller than a bitmap always"], 0, "Pointers live in the free blocks."),
    ("m", 1, "s", "Grouping stores", ["addresses of n free blocks in the first free block", "a bit per block", "(start, count) pairs", "file names"], 0, "The last address leads to the next group."),
    ("m", 1, "s", "Counting stores", ["the address of the first free block and a run length", "a bit per block", "a hash of the block", "pointers per file"], 0, "Compact for extents."),
    ("h", 2, "s", "The bit-vector approach is inefficient for very large disks because", ["the vector itself becomes very large", "bits are slow", "it cannot find free blocks", "it needs a journal"], 0, "A 1 TB disk with 4 KB blocks needs 32 MB."),
    ("h", 2, "s", "The TRIM command is used with", ["SSDs to tell which blocks are free", "tapes", "floppy disks", "RAID 0 only"], 0, "Lets the SSD erase them in advance."),
    ("m", 1, "s", "Free-space information is normally kept", ["on disk with a cached copy in memory", "only in memory", "only in the inode", "only in the boot block"], 0, "Must survive crashes."),
])

C(S, "File System Implementation & Protection", "Inodes", [
    ("e", 1, "s", "The Unix inode does NOT store", ["the file name", "the owner", "the file size", "the block pointers"], 0, "The name lives in the directory entry."),
    ("m", 1, "s", "A classic Unix inode has", ["12 direct and 3 indirect pointers", "15 direct pointers", "1 direct pointer", "no pointers"], 0, "Single, double, triple."),
    ("m", 1, "s", "Most files in a Unix file system are small because", ["they fit in the direct blocks and need one access", "inodes are small", "disks are small", "names are short"], 0, "Direct pointers serve them."),
    ("m", 1, "s", "The superblock contains", ["volume information such as size and free counts", "file data", "page tables", "the TLB"], 0, "File system metadata."),
    ("m", 1, "s", "Journaling a file system", ["logs intended changes first to survive crashes", "compresses data", "speeds up seeks", "encrypts files"], 0, "Used by ext3/ext4 and NTFS."),
    ("h", 2, "s", "fsck checks that", ["each block belongs to exactly one file or the free list", "the CPU is fast", "the TLB is full", "the quantum is large"], 0, "Consistency of blocks and links."),
    ("h", 2, "s", "A file needing the double-indirect pointer must read, to fetch one data block,", ["two index blocks and the data block", "one block", "only the inode", "three data blocks"], 0, "Inode already in memory: 3 reads."),
    ("h", 2, "s", "The number of inodes of a Unix file system is", ["fixed when the file system is created", "unlimited", "set by the user at each file creation", "equal to the number of users"], 0, "Running out of inodes is possible."),
    ("m", 1, "s", "Copy-on-write file systems (ZFS, Btrfs)", ["never overwrite blocks in place", "always overwrite in place", "avoid snapshots", "need no metadata"], 0, "Consistency without a journal."),
])

C(S, "File System Implementation & Protection", "FAT", [
    ("e", 1, "s", "A FAT entry for a block holds", ["the number of the next block of the file", "the file name", "the owner", "the permissions"], 0, "Or EOF / free."),
    ("m", 1, "s", "FAT improves on pure linked allocation because", ["the pointers are in one table that can be cached in memory", "files are contiguous", "no pointers exist", "files are smaller"], 0, "No disk reads to follow the chain."),
    ("m", 1, "s", "Which is a drawback of FAT?", ["The whole table must be kept in memory for speed", "No pointers", "No directories", "It cannot store files"], 0, "Large disks need large tables."),
    ("m", 1, "s", "The size of the FAT is", ["number of blocks × entry size", "number of files × entry size", "disk size", "cluster size"], 0, "One entry per block."),
    ("m", 1, "s", "A larger cluster size in FAT", ["shrinks the table but increases internal fragmentation", "increases the table size", "removes fragmentation", "speeds the CPU"], 0, "Trade-off."),
    ("h", 2, "s", "A free block in a FAT is marked by", ["a special value (often 0)", "its own block number", "EOF", "-1 always"], 0, "Allocation searches for free entries."),
    ("h", 2, "s", "Which statement about FAT and Unix inodes is TRUE?", ["FAT keeps all file pointers in one global table; the inode keeps them per file", "FAT is per file", "Inodes are global", "Both store names"], 0, "Different structures."),
    ("m", 1, "s", "Two copies of the FAT are usually kept because", ["a damaged table would lose all files", "it is faster", "files are duplicated", "the disk is big"], 0, "It is critical metadata."),
])

C(S, "File System Implementation & Protection", "File protection", [
    ("e", 1, "s", "In Unix the permission bits r, w, x have values", ["4, 2, 1", "1, 2, 3", "1, 2, 4 for r, x, w", "2, 4, 8"], 0, "r = 4, w = 2, x = 1."),
    ("e", 1, "s", "Mode 755 means", ["owner rwx, group r-x, others r-x", "owner rw, others none", "all rwx", "all r--"], 0, "7 = rwx, 5 = r-x."),
    ("m", 1, "s", "The execute permission on a directory allows", ["traversing (searching) the directory", "running it as a program", "deleting it", "listing names only"], 0, "Needed to access files inside."),
    ("m", 1, "s", "To delete a file you need", ["write and execute permission on its directory", "write permission on the file", "read permission on the file", "ownership of the disk"], 0, "Deletion modifies the directory."),
    ("m", 1, "s", "An access-control list is stored with", ["each object", "each user", "each CPU", "each process"], 0, "A column of the access matrix."),
    ("m", 1, "s", "A capability list is stored with", ["each subject (user/process)", "each file", "the superblock", "the disk"], 0, "A row of the access matrix."),
    ("h", 2, "s", "The setuid bit makes a program run with", ["the privileges of its owner", "no privileges", "the caller's privileges only", "kernel privileges forever"], 0, "Used by passwd."),
    ("h", 2, "s", "The sticky bit on a directory such as /tmp means", ["only the file's owner may delete or rename its files", "files are hidden", "files cannot be created", "everyone may delete any file"], 0, "Prevents deleting others' files."),
    ("m", 1, "s", "The principle of least privilege says", ["give programs only the rights they need", "give everyone all rights", "never use passwords", "disable ACLs"], 0, "Limits damage."),
    ("h", 2, "s", "A umask of 022 gives a new file (default 666) mode", ["644", "755", "622", "600"], 0, "666 with write bits removed for group and others."),
])

C(S, "Disk Structure & Scheduling", "Disk access time", [
    ("e", 1, "s", "Disk access time is the sum of", ["seek time, rotational latency and transfer time", "seek and CPU time", "latency and CPU time", "transfer and interrupt time"], 0, "Three components."),
    ("e", 1, "s", "Seek time is the time to", ["move the arm to the right cylinder", "rotate the platter", "transfer the data", "interrupt the CPU"], 0, "Mechanical movement."),
    ("m", 1, "s", "The average rotational latency is", ["half a revolution", "a full revolution", "two revolutions", "the seek time"], 0, "On average."),
    ("m", 1, "s", "At 7200 RPM the average rotational latency is about", ["4.17 ms", "8.33 ms", "2 ms", "16.7 ms"], 0, "Half of 8.33 ms."),
    ("m", 1, "s", "A cylinder is", ["the set of tracks at the same arm position on all surfaces", "a single sector", "a platter", "a file"], 0, "Reachable without moving the arm."),
    ("m", 1, "s", "Sequential reads on a hard disk are much faster than random ones because", ["they avoid most seeks and rotational delays", "the CPU is faster", "data are compressed", "SSDs are used"], 0, "Positioning dominates small reads."),
    ("h", 2, "s", "Increasing RPM from 7200 to 15000 mainly reduces", ["rotational latency and transfer time", "seek distance", "capacity", "cylinder count"], 0, "Faster rotation."),
    ("h", 2, "s", "Compared with a hard disk, an SSD", ["has no seek time and similar random and sequential read speeds", "has a larger seek time", "needs scheduling by cylinder", "cannot be erased"], 0, "No moving parts."),
    ("m", 1, "s", "Logical block addressing (LBA) presents the disk as", ["a linear array of blocks", "a set of cylinders to address", "a tape", "a file"], 0, "The controller maps blocks to geometry."),
    ("m", 1, "s", "Bad blocks are handled by", ["sector sparing or sector slipping", "swapping", "paging", "caching"], 0, "Remapping to spare sectors."),
])

C(S, "Disk Structure & Scheduling", "Disk scheduling", [
    ("e", 1, "s", "Which scheduling algorithm can starve requests?", ["SSTF", "SCAN", "C-SCAN", "FCFS"], 0, "Nearest-first can ignore far requests."),
    ("e", 1, "s", "The elevator algorithm is", ["SCAN", "SSTF", "FCFS", "C-LOOK"], 0, "Sweeps back and forth."),
    ("m", 1, "s", "C-SCAN gives", ["a more uniform wait time than SCAN", "starvation", "the nearest-first order", "arrival order"], 0, "Cylinders as a circular list."),
    ("m", 1, "s", "LOOK differs from SCAN because it", ["reverses at the last request, not the disk edge", "never reverses", "serves the nearest request", "ignores direction"], 0, "Saves useless travel."),
    ("m", 1, "s", "Which policy is the fairest in arrival order?", ["FCFS", "SSTF", "SCAN", "LOOK"], 0, "But usually slow."),
    ("m", 1, "s", "Under heavy load which policies are preferred?", ["SCAN and C-SCAN", "FCFS", "SSTF only", "Random"], 0, "No starvation."),
    ("h", 2, "s", "Head at 53, queue 98, 183, 37, 122, 14, 124, 65, 67. Total head movement under FCFS is", ["640", "236", "331", "208"], 0, "Textbook example."),
    ("h", 2, "s", "For the same queue SSTF gives total movement", ["236", "640", "382", "322"], 0, "65, 67, 37, 14, 98, 122, 124, 183."),
    ("h", 2, "s", "On an SSD seek-based disk scheduling is", ["unnecessary because there is no arm", "essential", "the only option", "harmful always"], 0, "Use a simple deadline or no-op scheduler."),
    ("m", 1, "s", "Placing directory and index blocks in the middle of the disk", ["reduces average seek distance", "increases seek distance", "removes the need for scheduling", "wastes space"], 0, "They are accessed often."),
])

C(S, "RAID, I/O Hardware & DMA", "RAID", [
    ("e", 1, "s", "RAID 0 provides", ["striping with no redundancy", "mirroring", "parity", "double parity"], 0, "Performance only."),
    ("e", 1, "s", "RAID 1 provides", ["mirroring", "striping only", "parity", "no redundancy"], 0, "Duplicate disks."),
    ("m", 1, "s", "RAID 5 distributes", ["parity across all disks", "data on one disk", "parity on one disk", "mirrors"], 0, "Avoids a parity bottleneck."),
    ("m", 1, "s", "RAID 5 can tolerate", ["one disk failure", "two disk failures", "no failures", "any number"], 0, "Single parity."),
    ("m", 1, "s", "RAID 6 can tolerate", ["two disk failures", "one disk failure", "no failure", "three failures"], 0, "Double parity."),
    ("m", 1, "s", "Parity in RAID is computed using", ["XOR", "AND", "ADD", "OR"], 0, "XOR of data blocks."),
    ("h", 2, "s", "The small-write problem of RAID 5 arises because a write needs", ["reading old data and parity, then writing new data and parity", "one write only", "a full-stripe write always", "a mirror write"], 0, "Four I/Os."),
    ("h", 2, "s", "Which statement is true?", ["RAID is not a substitute for backups", "RAID replaces backups", "RAID 0 survives a failure", "RAID prevents file deletion"], 0, "Deletions are mirrored too."),
    ("m", 1, "s", "A hot spare is", ["an idle disk that automatically replaces a failed one", "a mirror", "a parity disk", "a tape"], 0, "Starts rebuild at once."),
    ("m", 1, "s", "RAID 10 is", ["a stripe of mirrors", "a mirror of stripes only", "double parity", "single disk"], 0, "Combines RAID 1 and 0."),
])

C(S, "RAID, I/O Hardware & DMA", "I/O & DMA", [
    ("e", 1, "s", "In DMA the CPU is interrupted", ["once, when the block transfer completes", "for every byte", "never", "twice per word"], 0, "Set-up and completion only."),
    ("e", 1, "s", "Repeatedly testing a device status register is called", ["polling", "DMA", "spooling", "caching"], 0, "Programmed I/O."),
    ("m", 1, "s", "Memory-mapped I/O means", ["device registers have memory addresses", "devices are in RAM", "a separate I/O address space", "the disk is memory"], 0, "Loads and stores reach devices."),
    ("m", 1, "s", "Spooling is used for devices that", ["cannot be shared, such as printers", "are very fast", "are in memory", "have no controller"], 0, "Jobs are queued."),
    ("m", 1, "s", "Double buffering helps by", ["overlapping I/O with computation", "removing interrupts", "saving memory", "making I/O synchronous"], 0, "One buffer fills while the other is used."),
    ("m", 1, "s", "A device controller has", ["status, control and data registers", "page tables", "a TLB", "a scheduler"], 0, "The driver reads and writes them."),
    ("h", 2, "s", "Cycle stealing means that the DMA controller", ["takes bus cycles from the CPU during a transfer", "steals data", "halts the CPU permanently", "reads twice"], 0, "Shared memory bus."),
    ("h", 2, "s", "For a very fast device that is almost always ready, polling can be better than interrupts because", ["interrupt overhead exceeds the waiting time", "interrupts do not exist", "polling uses no CPU", "DMA is not available"], 0, "Short waits."),
    ("h", 2, "s", "A non-blocking I/O call", ["returns immediately with what is available", "waits for completion", "terminates the process", "uses DMA only"], 0, "Contrast with blocking."),
    ("m", 1, "s", "Caching differs from buffering in that a cache", ["holds a copy of data that lives elsewhere to speed access", "holds the only copy", "is on disk", "is a printer queue"], 0, "A buffer holds data in transit."),
])
