"""Operating Systems · Module 7: File Systems, Disk Management & I/O (chapters 31-35)."""
import math

from content import oslib as O
from learn import Ex
from learn.author import Author

A = Author("OS")
A.section("Module 7 · File Systems, Disk & I/O")

# =============================================================================================== Chapter 31
A.chapter("File Concepts & Directories")

A.lesson("os-file", "File concepts, attributes, operations and access methods",
         key="A file is a named collection of related data on secondary storage. The file system stores its attributes (name, size, type, protection, times), supports operations such as create, open, read, write and seek, and offers access methods: sequential, direct (random) and indexed. Open-file tables track every open file per process and system-wide.",
         analogy=("🗄️", "A filing cabinet", "Each folder has a label and a record card (attributes). You can read it from page one onwards (sequential), jump to any page number (direct), or use an index to find a topic."),
         defs=[("File", "A named collection of related information recorded on secondary storage, which the operating system presents as a logical storage unit."),
               ("File control block (FCB)", "A kernel structure holding a file's attributes and the location of its data blocks; in Unix called an inode."),
               ("Sequential access", "Access in which records are read or written in order, one after another, with a current position pointer."),
               ("Direct access", "Access in which any block of a file can be read or written by its number, without reading earlier blocks.")],
         parts=[dict(h="Attributes and operations", md="""**Attributes:** name, identifier (inode number), type, location, size, protection (permissions), time stamps (created, modified, accessed), owner. The attributes are kept in the **directory entry** or in a separate FCB.

**Operations:** create, delete, open, close, read, write, reposition (**seek**), truncate. Opening copies the FCB into memory: the OS keeps a **system-wide open-file table** (one entry per open file with an open count) and a **per-process open-file table** (current position, access mode, pointer to the system entry). The index into the per-process table is the **file descriptor**. A file is removed from the system table when its open count reaches 0. Typical file locks: **shared** (readers) or **exclusive** (writer); **mandatory** or **advisory**."""),
                 dict(h="Access methods", md="""- **Sequential:** read next / write next / rewind. Based on a tape model; the most common.
- **Direct (relative):** read *n* / write *n*; the file is a sequence of fixed-length records numbered from 0; used for databases. Block of record *r* of length *L* in blocks of *B* bytes: ⌊*r*·*L*/*B*⌋ with offset (*r*·*L*) mod *B*.
- **Indexed:** an index (kept in memory) holds a pointer to each block (or key range); a lookup finds the block, then reads it (ISAM). Large files use a multilevel index.

File types are identified by an **extension** (.txt) or a **magic number** at the start of the file (Unix). The file system may impose an internal structure (a stream of bytes in Unix; records in older systems)."""),
                 dict(h="Mounting and sharing", md="""A file system must be **mounted** at a **mount point** in the directory tree before use; the OS verifies the file system on the device. File sharing on multi-user systems needs an **owner** and a **group** with different rights, and on networks a protocol (NFS, SMB). **Consistency semantics** define when a write by one user is visible to others: UNIX semantics (immediate), session semantics (visible after close, as in AFS), immutable shared files. Memory-mapped files map a file into the address space so that reads and writes become memory accesses.""")],
         examples=[Ex("Record location", "A file has fixed 100-byte records and 512-byte blocks. In which block and at what offset is record 1000 (counting from 0)?", ["Byte position = 1000 × 100 = 100,000.", "100000 / 512 = 195 remainder 160."], "block **195**, offset **160**", verify=lambda: "block %d, offset %d" % (100000 // 512, 100000 % 512)),
             Ex("Open-file tables", "Two processes each open the same file once, and one of them opens it a second time. How many entries does the system-wide table need for this file, and what is its open count?", ["The system-wide table has one entry per file (not per open).", "Three opens increment the count to 3."], "**1** entry, count **3**", verify=lambda: "%d entry, count %d" % (1, 3)),
             Ex("Access method", "A database needs to read record 5000, then record 12, then record 9000, in this order. Which access method fits?", ["The records are not read in order.", "That requires direct (random) access."], "**Direct access**", verify=lambda: "Direct access")],
         traps=[("The file descriptor is the inode number", "It is an index into the per-process open-file table."),
                ("Closing a file removes it from the system table at once", "The system entry goes only when its open count reaches zero."),
                ("Sequential access cannot skip", "Seek can reposition; but the model is read-next.")],
         quick=[("The kernel structure holding a file's attributes is the", ["file control block (inode)", "page table", "TLB", "socket"], 0, "FCB."),
                ("A file descriptor is", ["an index into the per-process open-file table", "a disk address", "a file name", "a process id"], 0, "Small non-negative integer."),
                ("Which access method reads any block by number?", ["Direct", "Sequential", "Tape", "Stream"], 0, "Relative access."),
                ("Magic numbers identify", ["file types by content", "owners", "disks", "devices"], 0, "Used by Unix.")],
         summary=["A file is a named collection of data; attributes are held in a directory entry or FCB (inode).", "Operations: create, open, read, write, seek, delete, truncate.", "Open-file tables: per-process (position) and system-wide (open count).", "Access: sequential, direct, indexed; record location = ⌊r·L/B⌋.", "Mount points, locks and consistency semantics govern sharing."],
         subs=["File concepts"], weight=3)

A.lesson("os-dir", "Directory structures, paths and links",
         key="A directory maps file names to files. Structures grow from single-level (one flat list) to two-level (one directory per user) to tree-structured (arbitrary nesting, with absolute and relative paths) to acyclic-graph (shared files through links) and general graph (cycles allowed, needing garbage collection or cycle detection).",
         analogy=("🌳", "Folders on a computer", "A tree of folders lets you keep related files together. A shortcut puts the same file in two places without copying it, but a shortcut loop would make searching forever."),
         defs=[("Directory", "A structure that maps file names to the corresponding file control blocks or inode numbers."),
               ("Hard link", "A directory entry that refers directly to an existing file's inode; the file persists until every hard link is removed."),
               ("Symbolic (soft) link", "A special file containing the path name of another file or directory; it breaks if the target is removed."),
               ("Absolute path", "A path name that starts at the root directory.")],
         parts=[dict(h="Structures", md="""| Structure | Idea | Problem |
|---|---|---|
| Single-level | one directory for all files | name clashes, no grouping |
| Two-level | a master directory with one directory per user | no sharing, no grouping within a user |
| **Tree** | arbitrary depth; current (working) directory; absolute and relative paths | sharing is hard |
| **Acyclic graph** | links make files appear in several directories | deletion: dangling pointers; counting |
| General graph | cycles possible | infinite search; garbage collection |

In a tree, deleting a non-empty directory either refuses (rmdir) or removes recursively (rm -r). **Relative paths** (e.g. `../bin/ls`) depend on the current directory; **absolute paths** (`/usr/bin/ls`) do not."""),
                 dict(h="Links and deletion", md="""A **hard link** adds another name for the same inode: the inode keeps a **link count**; `unlink` removes a name, and the data are freed when the count reaches 0 **and** no process has the file open. Hard links to directories are forbidden (they could create cycles) and cannot cross file systems. A **symbolic link** stores a path; it can cross file systems and point to directories, but becomes **dangling** if the target is deleted. In a general graph a **cycle-detection** algorithm or **garbage collection** (mark and sweep over reference counts) is needed because reference counts of a cycle never reach zero."""),
                 dict(h="Path resolution cost", md="""To open `/usr/ast/mbox` the system reads the **root inode** (at a known place), then the **root directory block** to find *usr*'s inode; then *usr*'s inode and directory block to find *ast*; then *ast*'s inode and directory block to find *mbox*; then *mbox*'s inode: with each directory in one block this is **7 disk reads**. A **name cache** (dentry cache) avoids repeating this. Directory implementations are a linear list (simple, slow search) or a hash table (fast, fixed size problems) or a B-tree (NTFS, ext4 htree).""")],
         examples=[Ex("Reads to open a file", "How many disk reads does it take to open /usr/ast/mbox if each directory fits in one block (root inode read counted)?", ["Root inode, root dir; usr inode, usr dir; ast inode, ast dir; mbox inode.", "That is 3 directories × 2 + 1."], "**7**", verify=lambda: "%d" % (3 * 2 + 1)),
             Ex("Link count", "A file has 1 link. Two more hard links are created and then one is removed. What is the link count, and is the data deleted?", ["1 + 2 = 3, minus 1 = 2.", "Count > 0: data remain."], "**2**, not deleted", verify=lambda: "%d, not deleted" % (1 + 2 - 1)),
             Ex("Dangling link", "A symbolic link points to /home/a/data. The file /home/a/data is deleted. What happens when the link is opened?", ["The link stores only a path name.", "The path no longer resolves."], "**Error (dangling link)**", verify=lambda: "Error (dangling link)")],
         traps=[("A hard link stores the path of the target", "A hard link is a second name for the same inode; a symbolic link stores the path."),
                ("Deleting one hard link deletes the data", "Data are freed only when the link count is zero and the file is closed."),
                ("Hard links to directories are common", "They are forbidden because they can create cycles.")],
         quick=[("Which directory structure allows sharing through links?", ["Acyclic graph", "Single-level", "Two-level", "Tree only"], 0, "Files appear in several places."),
                ("A symbolic link", ["stores a path name", "shares an inode", "increments the link count", "cannot cross file systems"], 0, "It may dangle."),
                ("A cycle in the directory graph needs", ["cycle detection or garbage collection", "no handling", "a faster disk", "two-level directories"], 0, "Reference counts cannot reach 0."),
                ("A path starting at the root is", ["absolute", "relative", "symbolic", "hashed"], 0, "Independent of the working directory.")],
         summary=["Single-level → two-level → tree → acyclic graph → general graph.", "Tree: absolute and relative paths, working directory.", "Hard link: same inode, link count; symbolic link: stores a path, may dangle.", "General graphs need cycle detection or garbage collection.", "Opening a path of d directories costs 2d + 1 reads (one block per directory)."],
         subs=["Directories"], weight=4)

# =============================================================================================== Chapter 32
A.chapter("File Allocation & Free Space")

A.lesson("os-alloc", "Allocation methods: contiguous, linked and indexed",
         key="The file system must decide which disk blocks hold a file. Contiguous allocation gives the best speed but suffers external fragmentation. Linked allocation has no fragmentation but is slow for direct access and loses data to a broken pointer. Indexed allocation supports direct access and wastes only the index block.",
         analogy=("📑", "Where the chapters are stored", "Contiguous: all chapters on one shelf in order. Linked: each chapter ends with a note saying where the next one is. Indexed: one contents page lists the shelf for every chapter."),
         defs=[("Contiguous allocation", "An allocation method in which each file occupies a set of consecutive blocks on the disk."),
               ("Linked allocation", "An allocation method in which each file is a linked list of disk blocks, each block holding a pointer to the next."),
               ("Indexed allocation", "An allocation method in which one index block holds pointers to all the blocks of the file.")],
         parts=[dict(h="Comparison", md="""| | Contiguous | Linked | Indexed |
|---|---|---|---|
| Directory stores | start block, length | first (and last) block | index block |
| Sequential access | fast (little seek) | fine | fine |
| Direct access to block *i* | 1 access (start + i) | **i + 1** accesses (follow pointers) | 1 access + index (cached) |
| External fragmentation | **yes** | none | none |
| File growth | hard (must find space, or copy) | easy | easy up to index capacity |
| Space overhead | none | one pointer per block | one index block per file |
| Reliability | good | a lost pointer loses the rest | index block is critical |"""),
                 dict(h="Capacity arithmetic", md="""**Linked:** with block size *B* and pointer size *p*, each block holds *B − p* data bytes; a file of *s* bytes needs ⌈*s*/(*B* − *p*)⌉ blocks. **Single-level index:** the index block holds *B*/*p* pointers, so the maximum file size is (*B*/*p*)·*B*; for *B* = 4 KB and *p* = 4 B: 1024 × 4 KB = **4 MB**. Larger files use a **linked scheme of index blocks**, a **multilevel index** or a **combined scheme** (the Unix inode). A file of *n* blocks needs ⌈*n*/(*B*/*p*)⌉ index blocks in a linked index scheme."""),
                 dict(h="Access cost and performance", md="""Reading block *i* (counting from 0): contiguous **1** access; linked **i + 1** (all earlier blocks must be read); indexed **2** (index block, if not cached, then the data block). Contiguous allocation can be improved with **extents** (a few contiguous runs per file). Linked allocation clusters blocks (a cluster of several sectors) to cut pointer overhead at the price of internal fragmentation. Performance trade-off: contiguous suits read-only and sequential files; indexed suits random access.""")],
         examples=[Ex("Linked access", "A file is stored with linked allocation. How many disk reads are needed to read its block number 9 (first block is number 0)?", ["Blocks 0 to 8 must be read to follow the pointers.", "Then block 9: 10 reads."], "**10**", verify=lambda: "%d" % (9 + 1)),
             Ex("Maximum file size", "Block size 4 KB, pointer size 4 bytes, single-level indexed allocation (one index block). What is the maximum file size?", ["Pointers per block = 4096/4 = 1024.", "1024 × 4 KB."], "**4 MB**", verify=lambda: "%d MB" % (4096 // 4 * 4096 // 2 ** 20)),
             Ex("Linked blocks needed", "Block size 512 bytes, 4-byte pointer. How many blocks does a file of 10,000 bytes need under linked allocation?", ["Data per block = 512 − 4 = 508.", "10000 / 508 = 19.7, so 20."], "**20**", verify=lambda: "%d" % math.ceil(10000 / (512 - 4)))],
         traps=[("Linked allocation supports fast random access", "Reaching block i needs i + 1 reads."),
                ("Contiguous allocation has no fragmentation", "It suffers external fragmentation."),
                ("The pointer in linked allocation uses no data space", "Each block loses p bytes to the pointer.")],
         quick=[("Which allocation method suffers external fragmentation?", ["Contiguous", "Linked", "Indexed", "None"], 0, "Needs a run of free blocks."),
                ("Reading block i with linked allocation takes", ["i + 1 accesses", "1 access", "2 accesses", "log i accesses"], 0, "Follow the chain."),
                ("A single index block of 4 KB with 4-byte pointers maps", ["1024 blocks", "512 blocks", "4096 blocks", "256 blocks"], 0, "4096/4."),
                ("Which method supports direct access without external fragmentation?", ["Indexed", "Contiguous", "Linked", "None"], 0, "One index lookup.")],
         summary=["Contiguous: fast, external fragmentation, hard to grow.", "Linked: no fragmentation, i + 1 accesses for block i, pointer overhead.", "Indexed: direct access, one index block per file; max size (B/p)·B.", "Extents and clusters reduce overhead.", "Larger files need multilevel or combined indexes."],
         subs=["Allocation methods"], weight=5)

A.lesson("os-free", "Free-space management",
         key="The file system must remember which disk blocks are free. A bit vector uses one bit per block and finds runs of free blocks quickly. A linked free list threads the free blocks together and needs no extra space. Grouping and counting reduce the cost of finding many free blocks. The bit map's size is the number of blocks divided by 8.",
         analogy=("🅿️", "A parking lot chart", "A bitmap is a chart with one square per space: filled or empty. A linked list is each empty space holding a note about the next empty one."),
         defs=[("Bit vector (bitmap)", "A free-space structure with one bit per disk block: 1 (or 0) if the block is free."),
               ("Free-space list", "A list of free blocks, usually linked through the blocks themselves."),
               ("Counting", "A free-space scheme that stores the address of the first free block and the number of contiguous free blocks following it.")],
         parts=[dict(h="The four methods", md="""| Method | Idea | Cost / note |
|---|---|---|
| **Bit vector** | bit *i* = 1 if block *i* is free | size = N/8 bytes; easy to find the first free block or a run; the vector must be in memory (or cached) |
| **Linked list** | each free block points to the next | no waste, but traversing the list reads each block |
| **Grouping** | the first free block holds the addresses of *n* free blocks; the last of these points to the next such block | many free blocks found quickly |
| **Counting** | store (first block, count) pairs | compact when free blocks come in runs |

Unix and NTFS keep free-space maps on disk and a cache in memory; **ZFS** uses space maps and a log of changes."""),
                 dict(h="Arithmetic", md="""Bit-vector size for a disk of *D* bytes and block size *B*: number of blocks N = *D*/*B*, so the vector needs N bits = N/8 bytes. Example: a 1 TB disk with 4 KB blocks has 2²⁸ blocks and a **32 MB** bitmap. To find the first free block the system scans words (the CPU can test a whole 32/64-bit word at once): the number of words scanned is ≈ blocks used before the first free one divided by the word size. **Linked list:** allocating *k* blocks from the head costs *k* reads."""),
                 dict(h="Choosing", md="""A bitmap is excellent for finding contiguous runs (contiguous allocation) but costs memory on large disks (a 1 PB disk would need 32 GB). A linked list is wasteful for large allocations. **Counting** suits systems with contiguous allocation (extents). On SSDs, a **TRIM** command tells the device which blocks are free so that it can erase them in the background. File systems also keep **reserved free space** (e.g. 5%) to reduce fragmentation and to allow root to recover.""")],
         examples=[Ex("Bitmap size", "A 1 TB disk has 4 KB blocks. How large is the free-space bit vector?", ["Blocks = 2⁴⁰ / 2¹² = 2²⁸.", "2²⁸ bits / 8 = 2²⁵ bytes = 32 MB."], "**32 MB**", verify=lambda: "%d MB" % (2 ** 28 // 8 // 2 ** 20)),
             Ex("Free-list reads", "Free blocks are in a linked list stored in the blocks themselves. How many disk reads does it take to allocate 5 blocks (starting at the list head, head address in memory)?", ["Reading each free block to find the next pointer: the head is known; to get the next 4 addresses we read 4 blocks.", "The fifth block's pointer need not be read yet."], "**4** reads (to learn 5 addresses)", verify=lambda: "%d reads (to learn 5 addresses)" % (5 - 1)),
             Ex("Counting", "Free blocks 100–107 and 200–203 are stored by counting. How many pairs are needed?", ["Two runs."], "**2**", verify=lambda: "%d" % 2)],
         traps=[("A bitmap bit is needed per file", "It is needed per block."),
                ("A linked free list needs extra space", "The pointers live in the free blocks themselves."),
                ("Bitmap size depends on the number of files", "It depends on disk size and block size only.")],
         quick=[("A bit vector uses", ["one bit per block", "one byte per file", "one word per inode", "one bit per file"], 0, "N bits for N blocks."),
                ("Counting is most efficient when free blocks are", ["in contiguous runs", "scattered", "few", "dirty"], 0, "(start, count)."),
                ("Which free-space method makes finding contiguous space easy?", ["Bit vector", "Linked list", "Hash", "None"], 0, "Scan for runs of 1s."),
                ("TRIM on an SSD", ["tells the device which blocks are free", "formats the disk", "compresses files", "moves the head"], 0, "Helps garbage collection.")],
         summary=["Bit vector: N bits for N blocks (N/8 bytes).", "Linked list: pointers inside free blocks; no extra space but slow to scan.", "Grouping: one block lists n free block addresses.", "Counting: (first block, run length) pairs.", "Disk size / block size gives the number of bits."],
         subs=["Free space"], weight=4)

# =============================================================================================== Chapter 33
A.chapter("File System Implementation & Protection")

A.lesson("os-inode", "Unix inodes: direct and indirect blocks",
         key="A Unix inode stores a file's attributes and 15 block pointers: 12 direct, one single indirect, one double indirect and one triple indirect. Small files are reached by direct pointers with a single disk read; larger ones follow one, two or three levels of index blocks. The maximum file size follows from the block size and pointer size.",
         analogy=("🌲", "A filing tree with branches", "The first few drawers hold files directly; for bigger collections, a drawer holds a list of drawers, and for even bigger ones, a list of lists of drawers."),
         defs=[("Inode", "A Unix structure holding a file's attributes and pointers to its data blocks, identified by an inode number."),
               ("Indirect block", "A disk block containing pointers to data blocks (single indirect) or to other indirect blocks (double or triple indirect).")],
         parts=[dict(h="Layout and capacity", md="""Inode contents: mode, owner/group, size, timestamps, **link count**, and **12 direct pointers**, **1 single-indirect**, **1 double-indirect**, **1 triple-indirect** pointer. With block size *B* and pointer size *p*, *n* = *B*/*p* pointers fit per index block. Maximum size in blocks:

$$12 + n + n^2 + n^3.$$

For *B* = 4 KB and *p* = 4 B: *n* = 1024, so direct = 48 KB, single adds 4 MB, double adds 4 GB, triple adds 4 TB; total ≈ **4 TB + 4 GB + 4 MB + 48 KB**. The file *name* is **not** in the inode (it is in the directory entry); the number of inodes is fixed when the file system is created."""),
                 dict(h="Disk accesses for a byte", md="""To read block number *k* (from 0) of a file, assuming the inode is already in memory:
- *k* < 12: **1** access (direct);
- 12 ≤ *k* < 12 + *n*: **2** accesses (the single-indirect block, then the data);
- then **3** accesses through the double-indirect block, and **4** through the triple-indirect.
The byte offset gives the block: ⌊offset / *B*⌋. Fast access to small files and the ability to hold huge files with a fixed-size inode explains why most files use only direct blocks (most files are small)."""),
                 dict(h="On-disk and in-memory structures", md="""On disk: a **boot block**, a **superblock** (volume size, free-block count, free inode list), the **inode table** and the data blocks. In memory: the mount table, the directory cache, the system-wide and per-process open-file tables. Because a crash between updates can corrupt the file system, **journaling** writes a log of intended changes first (ext3/ext4, NTFS), and `fsck` checks consistency (a block should be in exactly one file or the free list). **Log-structured** and **copy-on-write** file systems (ZFS, Btrfs) never overwrite in place.""")],
         examples=[Ex("Maximum file size", "An inode has 12 direct, 1 single, 1 double and 1 triple indirect pointer. Block size 1 KB, pointer 4 bytes. What is the maximum file size in blocks?", ["Pointers per block n = 1024/4 = 256.", "12 + 256 + 256² + 256³."], "**16,843,020** blocks", verify=lambda: "{:,} blocks".format(12 + 256 + 256 ** 2 + 256 ** 3)),
             Ex("Accesses", "Block size 4 KB, 4-byte pointers, inode in memory. How many disk reads are needed to read byte offset 100,000 of a file?", ["Block number = 100000 // 4096 = 24.", "24 ≥ 12, within the single-indirect range: index block + data block = 2."], "**2**", verify=lambda: "%d" % (1 if 100000 // 4096 < 12 else 2)),
             Ex("Direct-only limit", "How big can a file be if only the 12 direct pointers are used and the block size is 4 KB?", ["12 × 4 KB."], "**48 KB**", verify=lambda: "%d KB" % (12 * 4))],
         traps=[("The file name is stored in the inode", "It is stored in the directory entry."),
                ("The triple-indirect block is used for small files", "Only very large files need it."),
                ("Reading a byte in the single-indirect range takes one access", "It takes two (index block and data block).")],
         quick=[("The Unix inode has", ["12 direct and 3 indirect pointers", "15 direct pointers", "3 direct pointers", "no pointers"], 0, "Single, double and triple."),
                ("With n pointers per block the maximum size in blocks is", ["12 + n + n² + n³", "n³", "12n", "n + 12"], 0, "Sum of all levels."),
                ("The file name is held in", ["the directory entry", "the inode", "the superblock", "the boot block"], 0, "Inode has only a number."),
                ("Journaling protects against", ["inconsistency after a crash", "disk wear", "slow seeks", "memory leaks"], 0, "Log first, then apply.")],
         summary=["Inode: attributes + 12 direct + single, double, triple indirect pointers.", "n = B/p; max blocks = 12 + n + n² + n³.", "Reading block k: 1 access (direct), 2 (single), 3 (double), 4 (triple).", "File names live in directories; the superblock describes the volume.", "Journaling and copy-on-write protect consistency."],
         subs=["Inodes"], weight=5)

A.lesson("os-fat", "The FAT file system",
         key="FAT keeps all the pointers of every file in one table in memory instead of inside the data blocks. Entry i of the file-allocation table gives the block that follows block i in its file, or an end-of-file mark. The size of the table is the number of blocks times the entry size, which limits the volume size by the entry width.",
         analogy=("🧵", "A single map of threads", "Instead of writing the next chapter's location at the end of each chapter, one table at the front lists, for every chapter, where its successor is."),
         defs=[("File-allocation table (FAT)", "A table with one entry per disk block, where each entry gives the next block of the file or a special value for end-of-file or free."),
               ("Cluster", "A group of consecutive sectors treated as the unit of allocation in FAT.")],
         parts=[dict(h="How FAT works", md="""A directory entry stores the file's **first block**. The FAT entry of that block holds the **next block number**, and so on until an **EOF** marker; a free block has entry 0. Because the table is **cached in memory**, following the chain needs no extra disk reads: reaching block *k* costs *k* in-memory lookups and **1** disk read for the data, much better than pure linked allocation. Disadvantage: the whole table must be in memory (or cached) for speed, and there is **no direct access** shortcut (still a chain walk); the table is also critical (two copies are kept)."""),
                 dict(h="Sizes", md="""FAT entries have 12 (FAT12), 16 (FAT16) or 28–32 bits (FAT32). Table size = **number of blocks × entry size**. Example: a 1 GB disk with 1 KB blocks has 2²⁰ blocks; with 4-byte entries the FAT is 2²⁰ × 4 B = **4 MB**. Largest volume addressable with *w*-bit entries: 2^*w* clusters × cluster size; for FAT16 with 32 KB clusters: 65536 × 32 KB = 2 GB. Larger clusters reduce the table but raise internal fragmentation."""),
                 dict(h="FAT versus Unix inodes", md="""| | FAT | Unix inode |
|---|---|---|
| Where pointers live | one global table | per-file inode + index blocks |
| Memory needed | whole table (large for big disks) | only inodes of open files |
| Random access | follow chain (in memory) | direct/indirect lookup |
| Metadata | in the directory entry | in the inode |
| Permissions | none (FAT) | rwx per owner/group/other |

Later systems (exFAT, NTFS with its master file table and extents) moved away from FAT for large disks.""")],
         examples=[Ex("FAT size", "A 1 GB disk with 1 KB blocks uses a FAT with 4-byte entries. How big is the FAT?", ["Blocks = 2³⁰ / 2¹⁰ = 2²⁰.", "2²⁰ × 4 B."], "**4 MB**", verify=lambda: "%d MB" % (2 ** 20 * 4 // 2 ** 20)),
             Ex("FAT16 limit", "FAT16 uses 16-bit entries and 32 KB clusters. What is the largest volume?", ["Entries = 2¹⁶ = 65536 clusters.", "65536 × 32 KB."], "**2 GB**", verify=lambda: "%d GB" % (65536 * 32 // 2 ** 20)),
             Ex("Disk reads", "The FAT is cached in memory. How many disk reads are needed to read block number 20 of a file (first block is 0)?", ["The chain is followed in memory.", "Only the data block is read."], "**1**", verify=lambda: "%d" % 1)],
         traps=[("FAT stores pointers inside the data blocks", "All pointers are in the table, which is why the chain walk can be done in memory."),
                ("FAT entries record file names", "Names are in directory entries."),
                ("A larger cluster reduces internal fragmentation", "It increases it, while shrinking the table.")],
         quick=[("A FAT entry holds", ["the next block of the file", "the file name", "permissions", "the owner"], 0, "Or EOF/free."),
                ("FAT size equals", ["number of blocks × entry size", "number of files × 8", "disk size", "cluster size"], 0, "One entry per block."),
                ("A weakness of FAT is", ["the whole table must be kept in memory for speed", "no pointers", "no directories", "no files"], 0, "Large for big disks."),
                ("Larger clusters in FAT", ["shrink the table but waste more space per file", "enlarge the table", "remove fragmentation", "speed the CPU"], 0, "Trade-off.")],
         summary=["FAT: one table of next-block pointers, cached in memory.", "Directory entry gives the first block; EOF and free are special values.", "FAT size = blocks × entry size.", "Entry width limits volume size (FAT16 with 32 KB clusters: 2 GB).", "Larger clusters: smaller table, more internal waste."],
         subs=["FAT"], weight=4)

A.lesson("os-prot", "File protection: permissions and access control",
         key="Protection controls who may read, write or execute a file. Unix attaches nine permission bits to each file: read, write and execute for owner, group and others, written as an octal number such as 754. An access-control list names users and rights individually. The umask removes bits from the default mode of new files.",
         analogy=("🔐", "Three keys to a house", "The owner, the family (group) and visitors (others) each hold a different set of keys: look in, change things, or enter."),
         defs=[("Access-control list (ACL)", "A list attached to a file naming the users or groups and the operations each may perform."),
               ("Permission bits", "In Unix, nine bits giving read, write and execute rights for the owner, the group and all others."),
               ("umask", "A mask of permission bits that are removed from the default mode when a new file is created.")],
         parts=[dict(h="Unix permissions", md="""Each class has three bits: **r = 4, w = 2, x = 1**; a class's digit is their sum. **754** means owner 7 (rwx), group 5 (r-x), others 4 (r--), displayed `rwxr-xr--`. For directories, *r* lists the names, *w* creates or deletes entries, *x* allows traversing. **Default modes:** files 666, directories 777 **minus the umask**: with umask 022, new files are 644 and directories 755. Special bits: **setuid** (run with the owner's rights), **setgid**, **sticky bit** (only the owner can delete files in a directory, like /tmp)."""),
                 dict(h="ACLs, capabilities and the access matrix", md="""Protection can be viewed as an **access matrix**: rows are domains (users), columns are objects (files), cells are rights. Stored by **column** it is an **ACL** (per file: who may do what); stored by **row** it is a **capability list** (per user: what they hold). ACLs make it easy to revoke rights on one file and to see who can access it; capabilities are efficient to check but harder to revoke. Systems such as Windows NTFS and Linux (setfacl) combine Unix-style bits with ACLs."""),
                 dict(h="Principle and practice", md="""**Principle of least privilege:** give each program only the rights needed. **Authentication** (passwords, keys) establishes identity; **authorisation** (permissions) decides rights. Other layers are **encryption**, **file locks** and **mandatory access control** (SELinux). A common error is to confuse a file's mode with the directory's: to delete a file you need *w* and *x* on its **directory**, not on the file. Permissions are checked at **open** time, not at each read.""")],
         examples=[Ex("Decode the mode", "A file has mode 754. Write its permissions in rwx form.", ["7 = 4 + 2 + 1 = rwx.", "5 = 4 + 1 = r-x; 4 = r--."], "**rwxr-xr--**", verify=lambda: "rwxr-xr--"),
             Ex("Compute with umask", "The umask is 027. What is the mode of a newly created file (default 666)?", ["666 − 027 = 640 (bits removed).", "Owner rw-, group r--, others ---."], "**640**", verify=lambda: "%03o" % (0o666 & ~0o027)),
             Ex("ACL or capability", "Which representation of the access matrix makes it easy to answer 'who can read this file?'", ["A per-file list stores that directly.", "That is the ACL (by column)."], "**ACL**", verify=lambda: "ACL")],
         traps=[("Execute on a directory means run it", "It means the directory can be traversed (searched)."),
                ("Deleting a file needs write permission on the file", "It needs write and execute on its directory."),
                ("umask adds permissions", "It removes bits from the default mode.")],
         quick=[("In Unix, mode 644 means", ["owner rw, group r, others r", "owner rwx only", "all can write", "no access"], 0, "6 = rw, 4 = r."),
                ("An ACL is attached to", ["each object (file)", "each user", "each process", "the CPU"], 0, "Column of the access matrix."),
                ("The sticky bit on /tmp means", ["only the owner can delete a file", "everyone can delete", "files are hidden", "files run as root"], 0, "Prevents others' deletion."),
                ("Which principle limits the rights of programs?", ["Least privilege", "Maximum sharing", "Open design", "Caching"], 0, "Only needed rights.")],
         summary=["Unix: r = 4, w = 2, x = 1 for owner, group and others; 754 = rwxr-xr--.", "Directory permissions: r lists, w modifies entries, x traverses.", "umask removes bits: files 666 − umask, directories 777 − umask.", "ACL = column of the access matrix; capability = row.", "Setuid, setgid and sticky bits give special behaviour."],
         subs=["File protection"], weight=3)

# =============================================================================================== Chapter 34
A.chapter("Disk Structure & Scheduling")

A.lesson("os-disk", "Disk structure and access time",
         key="A hard disk has platters with tracks divided into sectors; the arm moves the heads to the right cylinder (seek time), the platter rotates the sector under the head (rotational latency), and the data transfer takes time proportional to the size. Access time is seek plus rotational latency plus transfer time; average latency is half a revolution.",
         analogy=("💿", "A record player", "Move the needle to the right groove (seek), wait for the song start to come round (rotation), then play the song (transfer)."),
         defs=[("Seek time", "The time to move the disk arm to the desired cylinder."),
               ("Rotational latency", "The time for the desired sector to rotate under the read–write head."),
               ("Transfer time", "The time to read or write the data once the head is positioned."),
               ("Cylinder", "The set of tracks at the same arm position on all platter surfaces.")],
         parts=[dict(h="Geometry and capacity", md="""Capacity = surfaces × cylinders (tracks per surface) × sectors per track × bytes per sector. A sector (typically 512 B or 4 KB) is the smallest unit of transfer; modern disks use **zoned recording** (more sectors on outer tracks) and **logical block addressing (LBA)**, which presents the disk as a linear array of blocks (sector 0 on the outermost cylinder). The OS usually reads blocks in clusters. Parts of a disk: partitions, a boot sector, a **low-level format** (sectors with error-correcting codes), a **high-level format** (file system), and **bad-block** handling by sector sparing or slipping."""),
                 dict(h="Access time", md="""$$T_{access} = T_{seek} + T_{rot} + T_{transfer}.$$

- *T*_seek: given (average) or from the distance moved and a rate.
- Average *T*_rot = ½ × (60/RPM) s. At **7200 RPM** one revolution takes 8.33 ms, so the average latency is **4.17 ms**; at 5400 RPM, 5.56 ms; at 15000 RPM, 2 ms.
- *T*_transfer = (bytes to transfer)/(transfer rate), or (sectors read / sectors per track) × revolution time.

For a random 4 KB read on a 7200 RPM disk with 5 ms average seek: ≈ 5 + 4.17 + (tiny) ≈ **9.2 ms**. **Sequential** access avoids most of the seek and rotation, so it is far faster than random access: a 100× difference."""),
                 dict(h="SSDs and bandwidth", md="""SSDs have no moving parts: access time is ≈ 0.1 ms, random and sequential reads are similar, but **writes** must erase blocks first, so SSDs use a flash translation layer, wear levelling and garbage collection. For hard disks the **effective bandwidth** of reading *x* bytes is *x*/(*T*_seek + *T*_rot + *x*/rate): large transfers amortise the positioning delay. A file system therefore tries to allocate files **contiguously** and to batch I/O.""")],
         examples=[Ex("Capacity", "A disk has 4 surfaces, 1000 tracks per surface, 100 sectors per track and 512 bytes per sector. What is its capacity?", ["4 × 1000 × 100 × 512 bytes.", "= 204,800,000 bytes ≈ 195.3 MB."], "**204,800,000 bytes**", verify=lambda: "{:,} bytes".format(4 * 1000 * 100 * 512)),
             Ex("Average rotational latency", "A disk spins at 7200 RPM. What is the average rotational latency?", ["One revolution = 60/7200 s = 8.33 ms.", "Half of it."], "**4.17 ms**", verify=lambda: "%.2f ms" % (60 / 7200 * 1000 / 2)),
             Ex("Access time", "Average seek 5 ms, 7200 RPM, 100 sectors per track. What is the average time to read one sector?", ["Rotation 4.17 ms.", "Transfer of one sector = 8.33/100 = 0.083 ms. Total 5 + 4.17 + 0.083."], "**9.25 ms**", verify=lambda: "%.2f ms" % (5 + 60 / 7200 * 1000 / 2 + 60 / 7200 * 1000 / 100))],
         traps=[("Average rotational latency is a full revolution", "It is half a revolution on average."),
                ("Transfer time is dominated by seek", "For small reads, seek and rotation dominate; transfer is tiny."),
                ("Sequential and random reads cost the same on a hard disk", "Random reads pay a seek and a rotation each time.")],
         quick=[("Average rotational latency equals", ["half a revolution", "one revolution", "two revolutions", "seek time"], 0, "On average the target is half a turn away."),
                ("Access time =", ["seek + rotational latency + transfer", "seek × transfer", "latency only", "rotation + transfer"], 0, "Three components."),
                ("Disk capacity is", ["surfaces × tracks × sectors × bytes per sector", "platters + sectors", "tracks only", "cylinders only"], 0, "Product of geometry."),
                ("A cylinder is", ["the same track on all surfaces", "a single sector", "a platter", "a disk block"], 0, "Reached without moving the arm.")],
         summary=["Capacity = surfaces × tracks × sectors × sector size.", "Access time = seek + rotational latency + transfer.", "Average latency = ½ × 60/RPM (7200 RPM: 4.17 ms).", "Transfer time = size/rate or sector fraction × revolution time.", "Sequential access amortises seek and rotation; SSDs have no mechanical delay."],
         subs=["Disk access time"], weight=5)

A.lesson("os-disk-sched", "Disk scheduling: FCFS, SSTF, SCAN, LOOK, C-SCAN, C-LOOK",
         key="Disk scheduling orders pending requests to reduce arm movement. FCFS is fair but wasteful. SSTF picks the nearest request and can starve distant ones. SCAN sweeps the arm back and forth; C-SCAN sweeps one way and returns without servicing. LOOK and C-LOOK turn around at the last request instead of the disk edge.",
         analogy=("🛗", "An elevator", "FCFS is a lift that follows the order of button presses. SSTF always goes to the nearest floor. SCAN goes up to the top, serving calls on the way, then down."),
         defs=[("SCAN (elevator algorithm)", "A disk-scheduling policy in which the arm moves from one end of the disk to the other, servicing requests on the way, and then reverses."),
               ("C-SCAN", "A variant of SCAN that services requests in one direction only and, on reaching the end, returns to the start without servicing."),
               ("LOOK and C-LOOK", "Variants of SCAN and C-SCAN in which the arm goes only as far as the last request in each direction.")],
         parts=[dict(h="The algorithms", md="""| Policy | Rule | Starvation? | Note |
|---|---|---|---|
| FCFS | arrival order | no | fair, long seeks |
| **SSTF** | nearest request | **yes** | greedy, good throughput |
| **SCAN** | sweep to the disk end, reverse | no | serves middle tracks more often |
| **C-SCAN** | sweep one way to the end, jump back to 0, sweep again | no | more uniform waiting time |
| LOOK | SCAN, but reverse at the last request | no | saves the trip to the end |
| C-LOOK | C-SCAN, but jump back from the last request to the lowest request | no | |

Which one the OS uses depends on the **load**: SSTF or LOOK for light load; **SCAN/C-SCAN** (or LOOK) for heavy load (no starvation)."""),
                 dict(h="Worked example", md="""Head at **53**, cylinders 0–199, queue 98, 183, 37, 122, 14, 124, 65, 67:

| Policy | Order | Total head movement |
|---|---|---|
| FCFS | 98, 183, 37, 122, 14, 124, 65, 67 | **640** |
| SSTF | 65, 67, 37, 14, 98, 122, 124, 183 | **236** |
| SCAN (towards 0 first) | 37, 14, 0, 65, 67, 98, 122, 124, 183 | **236** |
| LOOK (towards 0 first) | 37, 14, 65, 67, … 183 | **208** |
| C-SCAN (upwards) | 65 … 183, 199, 0, 14, 37 | **382** (counting the return) |
| C-LOOK (upwards) | 65 … 183, 14, 37 | **322** |

Always note **the direction** of the head and whether the return trip of C-SCAN / C-LOOK is counted (the question says)."""),
                 dict(h="Choosing and other factors", md="""SSTF's gain over FCFS is about 50% in this example (640 → 236). With many requests, SCAN and C-SCAN perform better since they do not starve. File allocation matters too: contiguous files cause fewer arm movements; directory and index blocks placed in the middle of the disk reduce seeks. Modern disk controllers and **native command queuing** reorder requests themselves, and the OS may leave scheduling to them. For SSDs, scheduling by position is pointless (a simple FIFO or **deadline** scheduler is used); Linux offers **noop**, **deadline**, **CFQ/BFQ** and **mq-deadline**.""")],
         examples=[Ex("FCFS", "Head at 53; queue 98, 183, 37, 122, 14, 124, 65, 67. Find the total head movement under FCFS.", ["|98−53| + |183−98| + |37−183| + |122−37| + |14−122| + |124−14| + |65−124| + |67−65|.", "= 45 + 85 + 146 + 85 + 108 + 110 + 59 + 2."], "**640**", verify=lambda: "%d" % O.disk_order("fcfs", 53, [98, 183, 37, 122, 14, 124, 65, 67], 0, 199)[1]),
             Ex("SSTF", "Same queue under SSTF.", ["From 53 the nearest is 65, then 67, then 37, 14, 98, 122, 124, 183."], "**236**", verify=lambda: "%d" % O.disk_order("sstf", 53, [98, 183, 37, 122, 14, 124, 65, 67], 0, 199)[1]),
             Ex("C-LOOK", "Same queue under C-LOOK moving upwards, counting the return to the lowest request.", ["53 up to 183 = 130, back to 14 = 169, then to 37 = 23.", "130 + 169 + 23."], "**322**", verify=lambda: "%d" % O.disk_order("clook", 53, [98, 183, 37, 122, 14, 124, 65, 67], 0, 199)[1])],
         traps=[("SSTF is starvation-free", "Far requests can wait while nearer ones keep arriving."),
                ("SCAN turns round at the last request", "That is LOOK; SCAN goes all the way to the disk edge."),
                ("C-SCAN services requests on the return trip", "It returns without servicing.")],
         quick=[("Which policy can starve requests?", ["SSTF", "SCAN", "C-SCAN", "FCFS"], 0, "Greedy choice."),
                ("The elevator algorithm is", ["SCAN", "SSTF", "FCFS", "C-LOOK"], 0, "Sweeps both directions."),
                ("LOOK differs from SCAN in that it", ["reverses at the last request", "never reverses", "ignores requests", "services only one side"], 0, "It does not travel to the disk edge."),
                ("C-SCAN gives", ["more uniform wait times", "starvation", "random order", "the same as FCFS"], 0, "Treats the cylinders as circular.")],
         summary=["FCFS fair but slow; SSTF greedy with starvation risk.", "SCAN sweeps both ways to the edges; LOOK reverses at the last request.", "C-SCAN/C-LOOK sweep one way and return without servicing.", "Example (head 53): FCFS 640, SSTF 236, SCAN 236 (down first), LOOK 208, C-SCAN 382, C-LOOK 322.", "SSDs do not need seek-based scheduling."],
         subs=["Disk scheduling"], weight=5)

# =============================================================================================== Chapter 35
A.chapter("RAID, I/O Hardware & DMA")

A.lesson("os-raid", "RAID levels, capacity and fault tolerance",
         key="RAID combines several disks for performance and reliability. RAID 0 stripes data for speed with no redundancy. RAID 1 mirrors. RAID 5 stripes with distributed parity and survives one disk failure; RAID 6 uses double parity and survives two. Usable capacity and the cost of small writes differ by level.",
         analogy=("📚", "Copies and checksums of a library", "Striping spreads books over several shelves to fetch them faster; mirroring keeps a duplicate shelf; parity keeps one summary shelf from which any single lost shelf can be rebuilt."),
         defs=[("RAID", "A redundant array of independent disks that uses several disks together to improve performance, reliability or both."),
               ("Striping", "Splitting data into blocks that are written across several disks in turn so they can be accessed in parallel."),
               ("Parity", "A redundant block computed by XOR of the data blocks, from which one lost block can be reconstructed."),
               ("Mirroring", "Writing identical copies of data to two (or more) disks.")],
         parts=[dict(h="The levels", md="""| Level | Idea | Capacity (N disks of size S) | Survives |
|---|---|---|---|
| **RAID 0** | striping only | **N·S** | none |
| **RAID 1** | mirroring | **N·S/2** | 1 disk per pair (up to N/2 if different pairs) |
| **RAID 4** | striping + dedicated parity disk | (N − 1)·S | 1 disk |
| **RAID 5** | striping + **distributed** parity | **(N − 1)·S** | 1 disk |
| **RAID 6** | striping + **double** parity | **(N − 2)·S** | 2 disks |
| **RAID 10** | stripe of mirrors | **N·S/2** | 1 per mirror pair |

RAID 5 needs ≥ 3 disks, RAID 6 ≥ 4, RAID 10 ≥ 4."""),
                 dict(h="Parity and the write penalty", md="""Parity = **XOR** of the data blocks in a stripe. If disk *k* fails, its block is the XOR of the surviving data blocks and the parity. Example: blocks 1011, 0110, 1100 → parity 0001; if the second is lost: 1011 ⊕ 1100 ⊕ 0001 = 0110. A **small write** in RAID 5 needs **4 I/Os**: read old data, read old parity, write new data, write new parity (new parity = old parity ⊕ old data ⊕ new data). RAID 1 needs 2 writes; RAID 0 one. RAID 4 has a parity-disk bottleneck, which RAID 5 removes by rotating parity."""),
                 dict(h="Reliability and rebuild", md="""The mean time to data loss for a mirrored pair is roughly MTTF²/(2·MTTR): with MTTF = 100,000 hours and MTTR = 10 hours, about 5 × 10⁸ hours (57,000 years) for one pair. **Rebuild time** (copying data to a hot spare) exposes the array to a second failure; RAID 6 and RAID 10 reduce that risk. RAID does **not** replace backups: it does not protect against deletion, corruption or fire. **Hot-swappable** disks and **hot spares** allow repair without stopping.""")],
         examples=[Ex("RAID 5 capacity", "Six 2 TB disks in RAID 5. What is the usable capacity?", ["One disk's worth of space holds parity.", "(6 − 1) × 2 TB."], "**10 TB**", verify=lambda: "%d TB" % ((6 - 1) * 2)),
             Ex("Parity recovery", "A three-disk stripe has data block d1 = 1011 on disk 1, the parity block 0100 on disk 3, and disk 2 has failed. What did disk 2 hold?", ["Parity = d1 ⊕ d2, so d2 = d1 ⊕ parity.", "1011 ⊕ 0100 = 1111."], "**1111**", verify=lambda: "{:04b}".format(0b1011 ^ 0b0100)),
             Ex("Write cost", "How many disk I/Os does a small write cost in RAID 5?", ["Read old data, read old parity, write data, write parity."], "**4**", verify=lambda: "%d" % 4)],
         traps=[("RAID 0 is redundant", "It has no redundancy; any failure loses everything."),
                ("RAID 5 can lose two disks", "Only one; RAID 6 survives two."),
                ("RAID replaces backups", "RAID does not protect against accidental deletion or corruption.")],
         quick=[("Usable capacity of RAID 5 with N disks", ["(N − 1) × disk size", "N × disk size", "N/2 × disk size", "(N − 2) × disk size"], 0, "One disk's worth of parity."),
                ("Parity is computed using", ["XOR", "AND", "ADD", "OR"], 0, "XOR of the data blocks."),
                ("RAID 1 means", ["mirroring", "striping", "parity", "no redundancy"], 0, "Duplicate disks."),
                ("A small write in RAID 5 takes", ["4 I/Os", "1 I/O", "2 I/Os", "3 I/Os"], 0, "Read-modify-write of data and parity.")],
         summary=["RAID 0 stripes (no redundancy); RAID 1 mirrors; RAID 5 has distributed parity; RAID 6 double parity.", "Capacities: N·S, N·S/2, (N−1)·S, (N−2)·S.", "Parity = XOR; a lost block is the XOR of the survivors.", "RAID 5 small write: 4 I/Os.", "RAID is not a backup."],
         subs=["RAID"], weight=4)

A.lesson("os-io", "I/O hardware: polling, interrupts and DMA",
         key="A device controller exposes status, control and data registers. With programmed I/O the CPU polls the status register (busy waiting). With interrupt-driven I/O the device interrupts when ready, freeing the CPU in between. With DMA a controller transfers a whole block between device and memory by itself, interrupting only once at the end.",
         analogy=("🍕", "Waiting for a pizza", "Polling is going to the door every minute. An interrupt is waiting for the doorbell. DMA is the delivery driver carrying the whole order to the kitchen and ringing once."),
         defs=[("Polling (programmed I/O)", "A method in which the CPU repeatedly reads a device status register until the device is ready."),
               ("Interrupt-driven I/O", "A method in which the device signals the CPU with an interrupt when it needs attention, so the CPU can do other work meanwhile."),
               ("Direct memory access (DMA)", "A method in which a DMA controller transfers a block of data between a device and memory without CPU involvement for each byte."),
               ("Cycle stealing", "The DMA controller's practice of taking memory bus cycles from the CPU for the duration of a transfer.")],
         parts=[dict(h="Three ways to do I/O", md="""| Method | CPU involvement | Interrupts per transfer | Best for |
|---|---|---|---|
| **Polling** | busy-waits, moves each byte | 0 | very fast or dedicated devices |
| **Interrupt-driven** | takes an interrupt for **each byte/word** and moves it | one per unit | slow devices (keyboard) |
| **DMA** | sets up the controller (address, count, direction), then free | **one per block** | disks, network cards |

DMA sequence: the CPU programs the DMA controller; the controller requests the bus, transfers the data (**burst mode** or **cycle stealing**); when the count reaches zero it raises **one interrupt**. A 4 KB read by interrupt-driven I/O with a 4-byte word per interrupt takes 1024 interrupts; with DMA, 1."""),
                 dict(h="Device access and registers", md="""A controller has **status**, **control**, **data-in** and **data-out** registers. The CPU reaches them by **port-mapped I/O** (special IN/OUT instructions and a separate address space) or **memory-mapped I/O** (registers appear at memory addresses and ordinary loads/stores are used; used for graphics frame buffers). The kernel's **I/O subsystem** supplies scheduling, **buffering** (single, double; to match speed differences and sizes), **caching** (a fast copy of data), **spooling** (queueing output for a device that cannot be shared, like a printer) and error handling. **Blocking**, **non-blocking** and **asynchronous** system calls differ in whether the caller waits."""),
                 dict(h="Interrupt-driven CPU overhead", md="""If a device delivers a byte every *T* time units and servicing an interrupt costs *c*, the CPU fraction used is *c/T*. For a device at 1000 bytes/s and an interrupt cost of 20 µs: 1000 × 20 µs = 2% of the CPU. For DMA, the CPU cost per block is the set-up plus one interrupt. **Cycle stealing** slows the CPU only slightly (it uses the bus when the CPU is not). Device drivers hide differences behind a uniform interface; the **interrupt vector** maps each interrupt number to its handler.""")],
         examples=[Ex("Interrupts without DMA", "A disk transfers 4 KB to memory. With interrupt-driven I/O the controller interrupts for every 4-byte word. How many interrupts occur, and how many with DMA?", ["4096/4 = 1024 words.", "DMA interrupts once, at the end."], "**1024** versus **1**", verify=lambda: "%d versus %d" % (4096 // 4, 1)),
             Ex("CPU fraction", "A device delivers 2000 bytes per second and each interrupt costs the CPU 50 µs. What fraction of the CPU does it consume (one interrupt per byte)?", ["2000 interrupts per second × 50 µs = 100 ms per second.", "10% of the CPU."], "**10%**", verify=lambda: "%d%%" % (2000 * 50e-6 * 100)),
             Ex("Which method?", "Which I/O method suits a disk moving large blocks to memory?", ["The CPU should not handle each byte.", "That calls for DMA."], "**DMA**", verify=lambda: "DMA")],
         traps=[("DMA removes all CPU involvement", "The CPU still sets up the transfer and handles the completion interrupt."),
                ("Polling is always worse than interrupts", "For very fast devices polling can be cheaper than interrupt overhead."),
                ("Spooling and buffering are the same", "Spooling queues whole jobs for a non-shareable device; buffering holds data in transit.")],
         quick=[("DMA generates", ["one interrupt per block", "one interrupt per byte", "no interrupts", "two per byte"], 0, "At completion."),
                ("Busy waiting on a status register is", ["polling", "DMA", "spooling", "caching"], 0, "Programmed I/O."),
                ("Memory-mapped I/O uses", ["ordinary loads and stores to device registers", "special IN/OUT instructions", "the DMA controller", "the swap disk"], 0, "Registers have memory addresses."),
                ("A print queue is an example of", ["spooling", "caching", "DMA", "polling"], 0, "A device that cannot be shared.")],
         summary=["Polling: CPU busy-waits; interrupts: device signals readiness; DMA: block transfer without CPU per byte.", "DMA sets up address/count, steals bus cycles and interrupts once at the end.", "Port-mapped versus memory-mapped I/O.", "Kernel I/O subsystem: buffering, caching, spooling, scheduling.", "CPU fraction for interrupt-driven I/O = rate × cost per interrupt."],
         subs=["I/O & DMA"], weight=4)
