"""Databases · Section 4 Storage & indexing: Chapter 8 Storage & File Organization, Chapter 9 Indexing & B+ Trees."""
import math

from content import dbmslib as D
from learn import Ex
from learn.author import Author

A = Author("DBMS")
A.section("Storage & indexing")
A.chapter("Storage & File Organization")
ce = lambda a, b: -(-a // b)


def tree(m, keys):
    t = D.BPlus(m)
    for k in keys:
        t.insert(k)
    return t


def levels_str(t):
    return " / ".join("  ".join("[%s]" % ",".join(map(str, n)) for n in lvl) for lvl in t.levels())


# ------------------------------------------------------------------------------------------------ 8.1
A.lesson("dbms-st-disk", "Disks and access time",
         key="A disk read costs seek time (moving the arm) plus rotational latency (waiting for the sector) plus transfer time (reading the block). The average rotational latency is half a revolution, and the transfer time is the block's share of one revolution. Reading consecutive blocks needs only one seek.",
         analogy=("💿", "A record player", "Move the needle to the right track (seek), wait until the right part of the record comes round (rotation), then play the piece (transfer). Playing the next piece of the same track costs only the playing."),
         defs=[("Seek time", "The time to move the read/write head to the required track."),
               ("Rotational latency", "The time for the required sector to rotate under the head; on average half a revolution."),
               ("Transfer time", "The time to read or write the block once it is under the head."),
               ("Block", "The unit of transfer between disk and main memory; consecutive sectors read together.")],
         parts=[dict(h="Access time of one block", md="""For a disk rotating at r revolutions per minute, one revolution takes 60 000 / r milliseconds.

- **average rotational latency** = ½ · 60 000 / r ms;
- **transfer time of a block** = (block size / track size) · time for one revolution;
- **access time** = seek + rotational latency + transfer.

Example: 7200 rpm gives 8.33 ms per revolution, 4.17 ms average latency. With 10 ms seek and a block that is 1/64 of a track, transfer ≈ 0.13 ms, total ≈ 14.3 ms. Seek and rotation dominate; the transfer is tiny."""),
                 dict(h="Sequential versus random access", md="""Reading k blocks that sit **consecutively on one track** costs one seek, one rotational latency and k transfer times. Reading k blocks **at random places** costs k full block accesses. That is why database designers aim for sequential access and why a block is read as a whole: the cost of one more block on the same track is small compared with a new seek."""),
                 dict(h="Capacity", md="""Disk capacity = surfaces × tracks per surface × sectors per track × bytes per sector. The size of a track is sectors per track × sector size. A block is a whole number of sectors; the number of blocks per track is ⌊track size / block size⌋. Main-memory access takes nanoseconds while disk access takes milliseconds, about a million times slower; database algorithms count **block accesses** and ignore CPU time.""")],
         examples=[Ex("Access time", "A disk turns at 7200 rpm, with 10 ms average seek, a track of 65 536 bytes and 4096-byte blocks. Find the average access time of a random block, in ms (2 decimals).", ["One revolution = 60 000 / 7200 = 8.33 ms; average latency 4.17 ms.", "Transfer = 4096 / 65 536 · 8.33 = 0.52 ms.", "Total = 10 + 4.17 + 0.52."], "**14.69 ms**", verify=lambda: "%.2f ms" % (10 + 30000 / 7200 + 4096 / 65536 * 60000 / 7200)),
             Ex("Consecutive blocks", "Using the same disk, how long does it take to read 8 consecutive blocks on one track (one seek, one latency)?", ["10 + 4.17 + 8 · 0.52."], "**18.33 ms**", verify=lambda: "%.2f ms" % (10 + 30000 / 7200 + 8 * 4096 / 65536 * 60000 / 7200)),
             Ex("Capacity", "A disk has 4 surfaces, 1000 tracks per surface, 200 sectors per track and 512 bytes per sector. What is its capacity in MB (1 MB = 2²⁰ bytes, 2 decimals)?", ["4 · 1000 · 200 · 512 bytes.", "Divide by 2²⁰."], "**390.63 MB**", verify=lambda: "%.2f MB" % (4 * 1000 * 200 * 512 / 2 ** 20)),
             Ex("GATE style: random versus sequential", "Reading 5 blocks at random costs 5 · 14.69 ms on that disk. How many ms does reading the same 5 blocks consecutively take, and how many times faster is that (1 decimal)?", ["Consecutive: 10 + 4.17 + 5 · 0.52 = 16.77 ms.", "Random: 73.45 ms; ratio 73.45 / 16.77."], "**16.77 ms**, about **4.4 times** faster.", verify=lambda: "%.2f ms, about %.1f times faster" % (10 + 30000 / 7200 + 5 * 4096 / 65536 * 60000 / 7200, 5 * (10 + 30000 / 7200 + 4096 / 65536 * 60000 / 7200) / (10 + 30000 / 7200 + 5 * 4096 / 65536 * 60000 / 7200)))],
         traps=[("Using a full revolution", "Average rotational latency is half a revolution."),
                ("Counting seek for each consecutive block", "Consecutive blocks on a track need one seek only."),
                ("Transfer time", "It is the block's fraction of one revolution, not of the track length in time per byte of another unit."),
                ("Units", "rpm to ms: 60 000 / rpm.")],
         quick=[("The average rotational latency is", ["one revolution", "half a revolution", "a quarter revolution", "the seek time"], 1, "On average the sector is half a turn away."),
                ("Block access time is", ["seek only", "seek + latency + transfer", "latency only", "transfer only"], 1, "Three parts."),
                ("Reading k consecutive blocks costs", ["k seeks", "one seek + latency + k transfers", "k latencies", "one transfer"], 1, "Seek and latency once.")],
         summary=["Access time = seek + rotational latency + transfer.", "Average latency = ½ · 60 000 / rpm ms; transfer = block / track × one revolution.", "Consecutive blocks share one seek and one latency.", "Capacity = surfaces × tracks × sectors × sector size."],
         subs=["Disk access time", "Disk capacity"], weight=3)

# ------------------------------------------------------------------------------------------------ 8.2
A.lesson("dbms-st-records", "Records, blocks and file size",
         key="Records are stored in blocks. With unspanned records the blocking factor is ⌊B/R⌋, the unused space in each block is wasted, and a file of N records occupies ⌈N / bf⌉ blocks. Spanned records fill blocks completely at the price of splitting a record across two blocks.",
         analogy=("🧳", "Packing suitcases", "Each suitcase takes a whole number of identical boxes. If the boxes do not divide the space exactly, the leftover room stays empty, unless you allow a box to be cut in two."),
         defs=[("Blocking factor bf", "The number of records that fit in one block."),
               ("Unspanned organisation", "A record is stored entirely inside one block; the space left at the end of a block is wasted."),
               ("Spanned organisation", "A record may continue into the next block, so no space is wasted.")],
         parts=[dict(h="Blocking factor and file size", md="""With block size B bytes and fixed-length records of R bytes:

- unspanned: **bf = ⌊B / R⌋**; **wasted space per block = B − bf · R**;
- number of blocks **b = ⌈N / bf⌉** for N records;
- spanned: **b = ⌈N · R / B⌉**, since no space is lost.

If the block has a header of h bytes, replace B by B − h. The records per block must be at least 1, so R ≤ B for unspanned storage."""),
                 dict(h="Variable-length records and pointers", md="""A record that is longer than a block must be spanned. For variable-length records use the **average** length for the estimate. A block pointer needs enough bytes to address every block of the file; a record pointer is a block address plus an offset inside the block (or a record number), so it is longer than a block pointer."""),
                 dict(h="Why size matters", md="""The cost of most operations is counted in **blocks**: a linear scan of the file reads b blocks. Halving the record size roughly halves the number of blocks. This is why indexes (with short entries) are much smaller than the files they index, and why they are cheap to search.""")],
         examples=[Ex("Blocking factor", "Records of 150 bytes are stored unspanned in 1024-byte blocks. Find bf and the wasted bytes per block.", ["bf = ⌊1024 / 150⌋ = 6.", "Used = 900; wasted = 124."], "bf = **6**, wasted **124** bytes.", verify=lambda: "bf = %d, wasted %d bytes" % (1024 // 150, 1024 - (1024 // 150) * 150)),
             Ex("File size", "A file has 25 000 such records. How many blocks does it need (unspanned)?", ["bf = 6.", "⌈25 000 / 6⌉."], "**4167**", verify=lambda: str(ce(25000, 6))),
             Ex("Spanned", "How many blocks would the same file need if records could span blocks?", ["Total bytes = 25 000 · 150 = 3 750 000.", "⌈3 750 000 / 1024⌉."], "**3663**", verify=lambda: str(ce(25000 * 150, 1024))),
             Ex("GATE style: header", "Blocks of 1024 bytes carry a 24-byte header; records are 100 bytes, unspanned. How many records fit in a block and how many blocks do 1000 records need?", ["Usable = 1000 bytes; ⌊1000 / 100⌋ = 10 records.", "⌈1000 / 10⌉ = 100 blocks."], "**10** records per block; **100** blocks.", verify=lambda: "%d records per block; %d blocks" % ((1024 - 24) // 100, ce(1000, (1024 - 24) // 100)))],
         traps=[("Using ⌈ ⌉ for bf", "bf uses the floor: a partial record does not fit."),
                ("Forgetting the header", "Subtract it from the block size first."),
                ("Mixing spanned and unspanned", "Spanned storage uses total bytes divided by the block size."),
                ("Blocks versus records", "Divide the number of records by the blocking factor, not the other way round.")],
         quick=[("Unspanned blocking factor is", ["⌈B/R⌉", "⌊B/R⌋", "B·R", "B−R"], 1, "Whole records only."),
                ("Number of blocks for N records is", ["⌊N / bf⌋", "⌈N / bf⌉", "N · bf", "N + bf"], 1, "A partly filled last block still counts."),
                ("Spanned records", ["waste space", "waste no space", "need larger blocks", "cannot be indexed"], 1, "Blocks are filled completely.")],
         summary=["bf = ⌊B/R⌋ unspanned; wasted space = B − bf·R.", "Blocks = ⌈N / bf⌉; spanned: ⌈N·R / B⌉.", "Subtract any block header from B first.", "Costs are counted in blocks, so smaller records mean fewer block accesses."],
         subs=["Records, blocks & file size"], weight=3)

# ------------------------------------------------------------------------------------------------ 8.3
A.lesson("dbms-st-files", "File organisations and their costs",
         key="Heap files insert fast but search by scanning; sorted files allow binary search on the sort key but make insertion expensive; hash files find a record by key in about one block access but support no range queries. Cost is counted in block accesses.",
         analogy=("📚", "Three ways to keep papers", "A pile (heap) is easy to add to and slow to search. A sorted binder is quick to search but each new page needs the binder reshuffled. A set of labelled drawers (hash) finds a page at once but you cannot ask for 'all pages from M to P'."),
         defs=[("Heap file", "A file in which records are placed in the order of insertion, with no ordering by any attribute."),
               ("Sorted (sequential) file", "A file whose records are kept ordered on a key attribute."),
               ("Hash file", "A file in which a hash function of the key chooses the bucket that holds the record.")],
         parts=[dict(h="Costs in block accesses", md="""Let b be the number of blocks.

| Operation | Heap | Sorted on key | Hash on key |
|---|---|---|---|
| search by the key | b/2 on average, b worst | ⌈log₂ b⌉ | about 1 |
| search by another attribute | b | b | b |
| range query on the key | b | ⌈log₂ b⌉ + blocks in range | b |
| insert | 2 (read and write the last block) | search + shifting, up to 2b | about 2 |
| delete | search + 1 write | search + shifting or marker | about 2 |"""),
                 dict(h="Reading the table", md="""A sorted file helps **only** for queries on the attribute it is sorted on; a search on any other attribute scans the whole file. Heaps are good for bulk loading and for queries that need most of the file. Sorted files are good for range queries and ordered output. Hash files are best for equality searches on one key.

Many systems keep a sorted file with a small **overflow** area, and merge the two periodically, to avoid shifting records on every insert."""),
                 dict(h="Choosing an organisation", md="""Ask what the workload does most. Mostly **inserts and full scans**: heap. Mostly **lookups by key**: hash or an index. **Range queries and ordered reads**: sorted file or B+ tree. If several access paths are needed, keep the file in one organisation and add **indexes** for the others (chapter 9).""")],
         examples=[Ex("Binary search", "A file sorted on its key occupies 1024 blocks. What is the worst-case number of block accesses for a key search?", ["⌈log₂ 1024⌉ = 10."], "**10**", verify=lambda: str(math.ceil(math.log2(1024)))),
             Ex("Unsorted attribute", "The same file is sorted on A. How many block accesses might a search on a non-key attribute B need in the worst case?", ["Sorting on A does not help: every block may have to be read."], "**1024**", verify=lambda: "1024"),
             Ex("Range query", "The file is sorted on K (1024 blocks). A range query covers exactly 6 consecutive blocks. How many block accesses (binary search for the first, then sequential)?", ["10 accesses to find the first block.", "5 more blocks follow."], "**15**", verify=lambda: str(math.ceil(math.log2(1024)) + 5)),
             Ex("GATE style: insertion", "An insertion into a heap file of 1024 blocks versus the worst-case insertion into a full sorted file of 1024 blocks (read and write every block). How many accesses each?", ["Heap: read and write the last block = 2.", "Sorted: 2 · 1024."], "**2** versus **2048**.", verify=lambda: "%d versus %d" % (2, 2 * 1024))],
         traps=[("Sorted helps all attributes", "Only the sort key benefits."),
                ("Heap average", "Average successful search is about b/2, worst case b."),
                ("Hash range queries", "A hash file cannot answer ranges efficiently."),
                ("Insertion in sorted files", "It may shift many records; heap insertion is cheap.")],
         quick=[("Worst-case binary search in a sorted file of b blocks takes", ["b", "b/2", "⌈log₂ b⌉", "1"], 2, "Halving each step."),
                ("Which organisation cannot support range queries efficiently?", ["Heap", "Sorted", "Hash", "B+ tree"], 2, "Hash scatters neighbouring keys."),
                ("Insertion into a heap file costs about", ["2 accesses", "b accesses", "log b accesses", "0 accesses"], 0, "Append to the last block.")],
         summary=["Heap: fast insert, scan to search (b/2 average, b worst).", "Sorted: binary search ⌈log₂ b⌉ on the key only; costly inserts.", "Hash: about one access for equality on the key; no ranges.", "Search on a non-key, non-indexed attribute always costs b."],
         subs=["File organisations"], weight=3)

# ------------------------------------------------------------------------------------------------ 8.4
A.lesson("dbms-st-hash", "Hashing: static, extendible and linear",
         key="Static hashing sends a key to bucket h(k) = k mod M; collisions beyond a bucket's capacity go to overflow pages. Extendible hashing grows by doubling a directory and splitting only the overflowing bucket, using more bits of the hash value. Linear hashing grows one bucket at a time in a fixed order without a directory.",
         analogy=("🗄️", "Filing cabinets that grow", "Static hashing has a fixed number of drawers, so a busy drawer overflows into spill-over folders. Extendible hashing adds an index sheet and splits only the drawer that is full."),
         defs=[("Bucket", "A page (or chain of pages) that stores the records whose keys hash to the same value."),
               ("Global depth and local depth", "The global depth d is the number of hash bits used by the directory; a bucket's local depth is the number of bits that all its keys share."),
               ("Linear hashing", "A dynamic hash scheme that splits buckets in a fixed round-robin order using a split pointer, whether or not they have overflowed.")],
         parts=[dict(h="Static hashing", md="""A hash function maps a key to one of M buckets, for example h(k) = k mod M. Equal keys always meet; different keys collide when they map to the same bucket. A bucket page holds up to c records; further records are chained into **overflow pages**. Search cost is 1 + the length of the overflow chain. A poorly distributed hash function or a heavily loaded file lengthens the chains, and the number of buckets cannot change without reorganising the whole file."""),
                 dict(h="Extendible hashing", md="""Use the **last d bits** of the hash value as an index into a directory of 2ᵈ entries; each entry points to a bucket. A bucket has a local depth ≤ d.

- When a bucket overflows and its **local depth < d**: split it into two buckets with local depth + 1 and redistribute using the next bit; the directory is unchanged apart from the pointers.
- When a bucket overflows and its **local depth = d**: first **double the directory** (d becomes d + 1), then split.

Search costs one directory lookup plus one bucket access (two disk accesses if the directory is on disk)."""),
                 dict(h="Linear hashing", md="""Linear hashing has no directory. The file starts with N buckets (level 0), hashed by h₀(k) = k mod N, and a **split pointer** p at bucket 0. When a split is triggered (for example by an overflow), bucket **p** (not necessarily the full one) is split using h₁(k) = k mod 2N, a new bucket is added at the end and p moves on. When p reaches N the level rises and p returns to 0.

To find a key: compute h₀(k); if h₀(k) < p, that bucket has already been split, so use h₁(k) instead.""")],
         examples=[Ex("Static hash loads", "Keys 12, 25, 38, 47, 51, 60, 73 go into 5 buckets with h(k) = k mod 5. How many keys land in the fullest bucket?", ["12→2, 25→0, 38→3, 47→2, 51→1, 60→0, 73→3.", "Buckets 0, 2, 3 hold two keys each."], "**2**", verify=lambda: str(max(D.hash_bucket_load([12, 25, 38, 47, 51, 60, 73], 5)))),
             Ex("Extendible hashing", "Bucket capacity is 2 keys; global depth starts at 1. Insert 1, 3, 5, 7 using the last bits. What is the global depth and how many buckets exist at the end?", ["All four keys are odd: they end in 1, so they share the bucket for bit 1.", "Overflow with local depth = global depth 1: double the directory to depth 2 and split on the second bit: 1 = 01, 5 = 01, 3 = 11, 7 = 11.", "Buckets: the 0-bucket (empty), 01, 11."], "Global depth **2**, **3** buckets.", verify=lambda: _ext_answer()),
             Ex("Linear hashing address", "A linear hash file has N = 4 buckets at level 0 with split pointer p = 2 (buckets 0 and 1 are split). Where does key 13 go? Use h₀(k) = k mod 4 and h₁(k) = k mod 8.", ["h₀(13) = 1, which is < p = 2, so bucket 1 has been split.", "Use h₁(13) = 13 mod 8."], "Bucket **5**", verify=lambda: "Bucket %d" % (13 % 8 if 13 % 4 < 2 else 13 % 4)),
             Ex("GATE style: directory size", "An extendible hash directory has global depth 4. How many directory entries does it have, and what is the largest number of buckets it can point to?", ["2⁴ entries.", "Each entry may point to its own bucket: at most 16 buckets."], "**16** entries and at most **16** buckets.", verify=lambda: "%d entries and at most %d buckets" % (2 ** 4, 2 ** 4))],
         traps=[("Splitting the wrong bucket in linear hashing", "The bucket at the split pointer is split, not the overflowing one."),
                ("Directory doubling", "It happens only when the overflowing bucket's local depth equals the global depth."),
                ("Bits used", "Extendible hashing uses the last (least significant) d bits in these notes; the convention is stated in every question."),
                ("Overflow chains", "Static hashing needs reorganisation when the file outgrows its buckets.")],
         quick=[("Extendible hashing doubles the directory when the overflowing bucket's local depth", ["is less than the global depth", "equals the global depth", "is zero", "is larger than the global depth"], 1, "No spare bit remains."),
                ("A directory of global depth d has", ["d entries", "2d entries", "2ᵈ entries", "d² entries"], 2, "One per d-bit pattern."),
                ("In linear hashing the bucket that is split is the one", ["that overflowed", "at the split pointer", "with the most records", "chosen at random"], 1, "Round-robin order.")],
         summary=["Static hashing: fixed M buckets, overflow chains, search ≈ 1 + chain length.", "Extendible hashing: directory of 2ᵈ entries, split the overflowing bucket, double the directory when local depth = global depth.", "Linear hashing: no directory; split the bucket at the pointer; use h₁ for already split buckets.", "Hashing supports equality search but not range queries."],
         subs=["Static hashing", "Extendible & linear hashing"], weight=3)


def _ext_answer():
    h = D.ExtendibleHash(2)
    for k in (1, 3, 5, 7):
        h.insert(k)
    return "Global depth %d, %d buckets" % (h.gd, len(h.buckets()))


# ================================================================================================= Chapter 9
A.chapter("Indexing & B+ Trees")

# ------------------------------------------------------------------------------------------------ 9.1
A.lesson("dbms-ix-single", "Single-level indexes",
         key="An index is a small sorted file of (key, pointer) entries that lets a search avoid scanning the data file. A primary index on a sorted file is sparse (one entry per block); a secondary index on an unsorted file must be dense (one entry per record). Index blocks = entries / entries-per-block, and a search costs a binary search of the index plus one data block.",
         analogy=("📖", "A book's index", "The index at the back lists words with page numbers, so you jump straight to the page instead of reading the book. A sparse index lists only the first word on each page; a dense one lists every word."),
         defs=[("Primary index", "An index on the ordering key attribute of a sorted file; it normally has one entry for each data block (sparse)."),
               ("Clustering index", "An index on a non-key attribute by which the file is ordered; one entry per distinct value."),
               ("Secondary index", "An index on a non-ordering attribute; it must have an entry for every record (dense) or for every value with a pointer list."),
               ("Dense and sparse index", "A dense index has an entry for every record or search-key value; a sparse index has entries for only some of them, usually one per block.")],
         parts=[dict(h="Sizes of an index", md="""Let the key take K bytes and a block pointer P bytes, so an index entry takes K + P bytes. With block size B, an index block holds **⌊B / (K + P)⌋ entries**.

| Index | Number of entries |
|---|---|
| primary (sparse, sorted file) | b, the number of data blocks |
| clustering | the number of distinct values of the clustering attribute |
| secondary on a key (dense) | N, the number of records |

Index blocks = ⌈entries / entries per block⌉. The index is far smaller than the file, which is the whole point."""),
                 dict(h="Search cost", md="""Binary search over the **i** blocks of the index takes ⌈log₂ i⌉ block accesses; one more access reads the data block, so a search costs **⌈log₂ i⌉ + 1**. Compare the file alone: ⌈log₂ b⌉ for a sorted file and b/2 on average for a heap. A secondary index makes a heap file searchable by that attribute: cost ⌈log₂ i⌉ + 1 instead of b."""),
                 dict(h="Choosing which index", md="""A file can be **sorted on only one attribute**, so it can have only one primary or clustering index, but any number of secondary indexes. Each index speeds searches but slows inserts, deletes and updates, because the index must be maintained as well.""")],
         examples=[Ex("Primary index size", "A sorted file has 30 000 records of 100 bytes in 1024-byte blocks (unspanned). The key is 10 bytes and a block pointer is 6 bytes. How many blocks does a sparse primary index need?", ["bf = ⌊1024 / 100⌋ = 10; data blocks b = 3000.", "Entries per index block = ⌊1024 / 16⌋ = 64.", "⌈3000 / 64⌉."], "**47**", verify=lambda: str(ce(ce(30000, 1024 // 100), 1024 // 16))),
             Ex("Search cost", "With the index above, how many block accesses does a key search need (binary search on the index plus one data block)?", ["Index blocks 47: ⌈log₂ 47⌉ = 6.", "Plus the data block."], "**7**", verify=lambda: str(math.ceil(math.log2(47)) + 1)),
             Ex("Dense secondary index", "For the same file, how many blocks does a dense secondary index on the key need?", ["30 000 entries; 64 per block.", "⌈30 000 / 64⌉."], "**469**", verify=lambda: str(ce(30000, 1024 // 16))),
             Ex("GATE style: how much does an index save", "Searching the same unsorted file for a key: without an index the worst case is 3000 block accesses. With the dense secondary index above the worst case is ⌈log₂ 469⌉ + 1. How many times fewer accesses (rounded down)?", ["⌈log₂ 469⌉ = 9, plus 1 = 10.", "3000 / 10."], "**300** times fewer.", verify=lambda: "%d times fewer" % (3000 // (math.ceil(math.log2(469)) + 1)))],
         traps=[("Dense versus sparse", "A secondary index on a heap file must be dense."),
                ("Entries per block", "Use the entry size K + P, not the record size."),
                ("One data block extra", "A search ends with one access to the data block."),
                ("Primary index on a non-sorted file", "A primary index requires the file to be sorted on that key.")],
         quick=[("A sparse primary index has one entry per", ["record", "data block", "distinct value", "index block"], 1, "One per block."),
                ("A secondary index on a key attribute of a heap file is", ["sparse", "dense", "not possible", "clustering"], 1, "No ordering to exploit."),
                ("How many primary indexes can a file have?", ["1", "2", "any number", "none"], 0, "Only one sort order.")],
         summary=["Entries per index block = ⌊B / (K + P)⌋.", "Primary sparse: b entries. Clustering: one per distinct value. Secondary key: N entries.", "Search cost = ⌈log₂ index blocks⌉ + 1.", "One primary/clustering index per file, any number of secondary indexes; each slows updates."],
         subs=["Single-level indexes"], weight=5)

# ------------------------------------------------------------------------------------------------ 9.2
A.lesson("dbms-ix-multi", "Multilevel indexes",
         key="A multilevel index is an index on the index: each level is a sparse index of the level below, until a level fits in one block. The number of levels is the smallest L with f^L ≥ the number of first-level entries, where f is entries per block. A search then reads one block per level plus the data block.",
         analogy=("🗂️", "Directories of directories", "A phone book's index lists letter ranges; each range points to a page that lists names. For a huge book you add another level: sections, then letters, then names."),
         defs=[("Multilevel index", "An index with several levels in which each level is a sparse index on the level beneath it, ending with a top level that occupies one block."),
               ("Fan-out", "The number of entries (and so pointers) in one index block.")],
         parts=[dict(h="Building the levels", md="""Let the first-level index have E₁ entries and let f = ⌊B / (K + P)⌋ be the entries per block (the fan-out). Then

- level 1 occupies **b₁ = ⌈E₁ / f⌉** blocks;
- level 2 has b₁ entries and occupies **b₂ = ⌈b₁ / f⌉** blocks;
- continue until some level has **one block**; that is the top level.

The number of levels L is the least integer with **f^L ≥ E₁**, equal to ⌈log_f E₁⌉."""),
                 dict(h="Cost and total size", md="""A search reads **one block per level**, then the data block: **L + 1 accesses**. Because f is large (often hundreds), L is small even for huge files: with f = 100, a million entries need only 3 levels. The total number of index blocks is b₁ + b₂ + … + 1; it is slightly more than b₁, since each higher level is f times smaller."""),
                 dict(h="The drawback", md="""A multilevel index built on a **sorted, static** file is hard to maintain: an insert in the data file may change every level. Real systems therefore use **B-trees and B+ trees**, which keep the same idea but leave free space in every node so that updates stay local (next lessons).""")],
         examples=[Ex("Number of levels", "A first-level index has 40 000 entries and 50 entries fit in a block. How many levels does the multilevel index have?", ["Level 1: ⌈40 000 / 50⌉ = 800 blocks.", "Level 2: ⌈800 / 50⌉ = 16 blocks.", "Level 3: ⌈16 / 50⌉ = 1 block."], "**3**", verify=lambda: str(D.index_levels(40000, 50))),
             Ex("Total blocks", "How many index blocks are there in total for the index above?", ["800 + 16 + 1."], "**817**", verify=lambda: str(800 + 16 + 1)),
             Ex("Search cost", "How many block accesses does a search need (levels plus the data block)?", ["Three index levels and one data block."], "**4**", verify=lambda: str(D.index_levels(40000, 50) + 1)),
             Ex("GATE style: fan-out", "Block size 1024, key 8 bytes, block pointer 8 bytes. How many levels does a multilevel index over 1 000 000 first-level entries need?", ["f = ⌊1024 / 16⌋ = 64.", "64² = 4096 < 10⁶ ≤ 64³ = 262 144? No: 64³ = 262 144 < 10⁶, 64⁴ = 16 777 216 ≥ 10⁶."], "**4**", verify=lambda: str(D.index_levels(1000000, 1024 // 16)))],
         traps=[("Counting levels from entries per block", "Each higher level has b entries (one per block of the level below), not E entries."),
                ("Forgetting the data block", "Add one access for the data block."),
                ("Floor and ceiling", "Fan-out uses a floor; the blocks per level use a ceiling."),
                ("Maintenance", "A static multilevel index is costly to update.")],
         quick=[("The top level of a multilevel index occupies", ["one block", "half the file", "as many blocks as the data file", "no blocks"], 0, "That is where the construction stops."),
                ("With fan-out f and E entries, the number of levels is", ["⌈E / f⌉", "⌈log_f E⌉", "E · f", "f / E"], 1, "Each level divides by f."),
                ("A search through a multilevel index reads", ["L blocks", "L + 1 blocks", "L − 1 blocks", "2L blocks"], 1, "Levels plus data.")],
         summary=["Each level is a sparse index of the level below; stop at one block.", "Levels L = ⌈log_f E₁⌉; blocks per level b₁ = ⌈E₁/f⌉, b₂ = ⌈b₁/f⌉, …", "Search cost = L + 1 block accesses.", "Static multilevel indexes are hard to update: B/B+ trees fix this."],
         subs=["Multilevel indexes"], weight=4)

# ------------------------------------------------------------------------------------------------ 9.3
A.lesson("dbms-ix-btree", "B-trees",
         key="A B-tree of order p keeps every leaf at the same depth. A node holds at most p children and p − 1 keys, and every non-root node is at least half full. Keys and record pointers appear in internal nodes as well as leaves, so a search can stop early. Order, minimum and maximum keys and height are computed from the block size.",
         analogy=("🌲", "A tree that stays level", "When a branch grows too heavy it splits and pushes the middle value up. Only when the very top splits does the tree get taller, so every leaf stays at the same depth."),
         defs=[("B-tree of order p", "A balanced search tree in which each node has at most p children, each non-root internal node has at least ⌈p/2⌉ children, and all leaves are on the same level."),
               ("Height of a tree", "The number of levels from the root to the leaves, counting the root level as 1.")],
         parts=[dict(h="Node capacity from the block size", md="""An internal B-tree node stores p tree pointers (P bytes each), p − 1 keys (K bytes) and p − 1 record pointers (Pr bytes). It must fit in a block of B bytes:

**p·P + (p − 1)(K + Pr) ≤ B**

so p = ⌊(B + K + Pr) / (P + K + Pr)⌋. Example: B = 512, P = 6, K = 10, Pr = 6 gives p·6 + (p − 1)·16 ≤ 512, so p ≤ 528 / 22 = 24, order **24**."""),
                 dict(h="Minimum and maximum keys", md="""Order p (at most p children):

- every node has at most **p − 1** keys; a non-root node has at least **⌈p/2⌉ − 1** keys, the root at least 1;
- a tree of height h holds at most **p^h − 1** keys (all nodes full);
- the **minimum** number of keys in a tree of height h is **1 + 2(t^(h−1) − 1) = 2t^(h−1) − 1**, where t = ⌈p/2⌉.

Hence the height of a B-tree with n keys lies between ⌈log_p(n + 1)⌉ and 1 + ⌊log_t((n + 1)/2)⌋."""),
                 dict(h="B-tree versus B+ tree", md="""In a B-tree each key appears **once**, and its record pointer is in the node where it sits, which can be an internal node. This makes internal nodes larger, so the **fan-out is smaller** and the tree is taller than a B+ tree of the same block size. A search may end at an internal node, so the best case is faster, but range scans are awkward because the leaves are not linked. Insertion and deletion keep the tree balanced by splitting, borrowing and merging.""")],
         examples=[Ex("Order", "Block size 512 bytes, key 10, tree pointer 6, record pointer 6. Find the largest order p of a B-tree node.", ["p·6 + (p − 1)·16 ≤ 512.", "22p ≤ 528."], "**24**", verify=lambda: str(max(p for p in range(2, 200) if p * 6 + (p - 1) * 16 <= 512))),
             Ex("Maximum keys", "A B-tree of order 5 has height 3. What is the maximum number of keys?", ["5³ − 1 = 124."], "**124**", verify=lambda: str(5 ** 3 - 1)),
             Ex("Minimum keys", "Take a B-tree of order 5 and height 3. What is the minimum number of keys? (non-root nodes keep ⌈5/2⌉ = 3 children; the root keeps 2.)", ["Level 1: the root has 1 key and 2 children.", "Level 2: 2 nodes, each with 3 children and 2 keys: 4 keys.", "Level 3: 6 nodes, each with 2 keys: 12 keys.", "Total 1 + 4 + 12."], "**17**", verify=lambda: str(1 + 2 * 2 + 6 * 2)),
             Ex("GATE style: minimum height", "What is the minimum height of a B-tree of order 5 that stores 1000 keys?", ["Height h holds at most 5^h − 1 keys.", "5⁴ − 1 = 624 < 1000 ≤ 5⁵ − 1 = 3124."], "**5**", verify=lambda: str(next(h for h in range(1, 20) if 5 ** h - 1 >= 1000)))],
         traps=[("Order and keys", "At most p children and p − 1 keys per node."),
                ("Minimum for the root", "The root may have as few as 2 children (1 key)."),
                ("Height counting", "State whether the root is level 0 or 1; these notes count it as 1."),
                ("Using the B+ formula", "B-tree nodes also hold record pointers, which lowers the order.")],
         quick=[("In a B-tree of order p a node has at most", ["p keys", "p − 1 keys", "p + 1 keys", "2p keys"], 1, "One fewer than children."),
                ("All leaves of a B-tree are", ["at the same level", "linked in a list", "at different depths", "full"], 0, "Balanced."),
                ("Compared with a B+ tree of the same block size, a B-tree has", ["higher fan-out", "lower fan-out", "equal fan-out", "no keys in leaves"], 1, "Internal nodes carry record pointers.")],
         summary=["Order p: at most p children, p − 1 keys; non-root nodes at least ⌈p/2⌉ children.", "p·P + (p − 1)(K + Pr) ≤ B gives the order from the block size.", "Max keys with height h: p^h − 1; min keys: 2·⌈p/2⌉^(h−1) − 1.", "B-trees keep record pointers in internal nodes, so the fan-out is lower than in a B+ tree."],
         subs=["B-trees"], weight=4)

# ------------------------------------------------------------------------------------------------ 9.4
A.lesson("dbms-ix-bplus", "B+ trees: structure, search, insertion and deletion",
         key="A B+ tree stores every key with its record pointer in a leaf; internal nodes only guide the search, so they hold more keys and the tree is shallow. The leaves are linked for range scans. Splits keep it balanced: a leaf split copies the first key of the right leaf up, an internal split moves the middle key up.",
         analogy=("🧭", "Signposts and a street of houses", "The internal nodes are signposts saying 'numbers 1–99 left, 100 and up right'. The houses (records) are all on the bottom street, joined by a path so you can walk from one to the next."),
         defs=[("B+ tree of order p", "A balanced tree in which internal nodes have at most p children and hold only search keys, and all keys with record pointers are in the linked leaves."),
               ("Leaf node", "A node at the bottom level that holds (key, record pointer) pairs and a pointer to the next leaf."),
               ("Split", "Dividing an overflowing node into two nodes and pushing a separating key into the parent.")],
         parts=[dict(h="Node sizes from the block size", md="""Block B, key K, tree pointer P, record pointer Pr.

- **internal node**: p·P + (p − 1)·K ≤ B, so p = ⌊(B + K) / (P + K)⌋;
- **leaf node**: n·(K + Pr) + P ≤ B (the P is the next-leaf pointer), so n = ⌊(B − P) / (K + Pr)⌋.

A non-root node must be at least half full. A tree with L levels holds **at most p^(L−1) · n keys**; the fewest levels for N keys is the least L with p^(L−1)·n ≥ N. A search reads **one node per level**, then the data block."""),
                 dict(h="Search and range query", md="""To search for k, start at the root, follow the child whose key range contains k, and read the leaf: L node accesses whether or not the key exists. To answer a **range query** from lo to hi, search for lo, then follow the next-leaf pointers collecting keys until a key exceeds hi. The cost is the descent plus the number of leaves covered."""),
                 dict(h="Insertion", md="""Insert the key into its leaf. If the leaf has more than m keys (m = maximum keys per node), **split**:

- **leaf:** the left leaf keeps the first ⌈(m+1)/2⌉ keys, the right leaf gets the rest, and the **first key of the right leaf is copied up** into the parent (it also stays in the leaf);
- **internal node:** the **middle key moves up** (it leaves the node); the left node keeps the keys before it and the right node the keys after it.

If the root splits, a new root is created and the tree grows by one level. Splits can cascade upward."""),
                 dict(h="Deletion", md="""Delete the key from its leaf. If the leaf still has at least ⌈m/2⌉ keys nothing more happens (the copy in an internal node may stay as a separator). If it underflows: **borrow** a key from an adjacent sibling that has more than the minimum and fix the separator in the parent; otherwise **merge** with a sibling and delete a key from the parent, which may cascade.""")],
         examples=[Ex("Node capacities", "Block 1024 bytes, key 8, tree pointer 6, record pointer 6. Find the internal order p and the leaf capacity n.", ["p·6 + (p − 1)·8 ≤ 1024 gives p ≤ 1032/14 = 73.7: p = 73.", "n·14 + 6 ≤ 1024 gives n ≤ 72.7: n = 72."], "p = **73**, n = **72**", verify=lambda: "p = %d, n = %d" % (max(p for p in range(2, 500) if p * 6 + (p - 1) * 8 <= 1024), max(n for n in range(1, 500) if n * 14 + 6 <= 1024))),
             Ex("Capacity of a 3-level tree", "With p = 73 and n = 72, what is the maximum number of keys in a B+ tree with 3 levels?", ["73² leaves, each with 72 keys: 5329 · 72."], "**383688**", verify=lambda: str(73 ** 2 * 72)),
             Ex("Build a tree", "Insert 1, 2, 3, 4, 5, 6, 7 into an empty B+ tree where every node holds at most m = 3 keys. Give the number of levels and leaves.", ["After 1, 2, 3 the root leaf is full; inserting 4 splits it into [1,2] and [3,4] with 3 copied up.", "5 gives [3,4,5] full; 6 splits it into [3,4] and [5,6], copying 5 up: root [3,5].", "7 joins [5,6,7]. The tree is root [3,5] over leaves [1,2], [3,4], [5,6,7]."], "**2** levels, **3** leaves.", verify=lambda: "%d levels, %d leaves" % (tree(3, range(1, 8)).height(), tree(3, range(1, 8)).leaf_count())),
             Ex("GATE style: after the split", "Insert 5, 3, 9, 1, 7 into an empty B+ tree with m = 3 (at most 3 keys per node). Write the tree level by level.", ["After 5, 3, 9 the leaf is [3,5,9].", "Inserting 1 overflows to [1,3,5,9]: split into [1,3] and [5,9]; copy 5 up.", "Inserting 7 goes to [5,9] giving [5,7,9]."], "**[5] / [1,3]  [5,7,9]**", verify=lambda: levels_str(tree(3, [5, 3, 9, 1, 7])).replace("[5]", "[5]") if levels_str(tree(3, [5, 3, 9, 1, 7])) == "[5] / [1,3]  [5,7,9]" else levels_str(tree(3, [5, 3, 9, 1, 7])))],
         traps=[("Copy up versus move up", "Leaf split copies the key up; internal split moves it up."),
                ("Counting nodes read", "A search reads one node per level, found or not."),
                ("Leaf capacity formula", "A leaf stores key and record pointer pairs plus one next-leaf pointer."),
                ("Half-full rule", "Non-root nodes must keep at least half their maximum, the root only 1 key.")],
         quick=[("In a B+ tree the record pointers are stored in", ["internal nodes", "leaves only", "both", "the root"], 1, "Internal nodes only guide."),
                ("When a leaf splits, the separator key sent up is", ["moved out of the leaf", "copied from the right leaf", "the largest key", "deleted"], 1, "It stays in the leaf."),
                ("A range query on a B+ tree uses", ["the root only", "the linked leaves", "a hash table", "binary search on the file"], 1, "Follow next-leaf pointers.")],
         summary=["All keys live in the linked leaves; internal nodes hold separators, so fan-out is high.", "Internal order p = ⌊(B + K)/(P + K)⌋; leaf capacity n = ⌊(B − P)/(K + Pr)⌋; max keys with L levels = p^(L−1)·n.", "Search costs L node reads; a range query adds the leaves covered.", "Leaf split copies up, internal split moves up; the root splitting adds a level.", "Underflow: borrow from a rich sibling, else merge."],
         subs=["B+ tree structure", "B+ tree insertion", "B+ tree deletion & range search"], weight=5)
