"""Operating Systems · Module 7 generators: file systems, disks and I/O."""
import math

from content import oslib as O
from content.kit import *

S = "OS"
T_FILE, T_ALLOC, T_IMPL, T_DISK, T_RAID = ("File Concepts & Directories", "File Allocation & Free Space", "File System Implementation & Protection", "Disk Structure & Scheduling", "RAID, I/O Hardware & DMA")


def size(n):
    for u, v in (("TB", 2 ** 40), ("GB", 2 ** 30), ("MB", 2 ** 20), ("KB", 2 ** 10)):
        if n >= v and n % v == 0:
            return "%d %s" % (n // v, u)
    return "%d B" % n


def hsize(n):
    for u, v in (("TB", 2 ** 40), ("GB", 2 ** 30), ("MB", 2 ** 20), ("KB", 2 ** 10)):
        if n >= v:
            return "%s %s" % (fmt(round(n / v, 2)), u)
    return "%d B" % n


# ================================================================================================ files
@gen(S, T_FILE, "File concepts", n=60, diff="easy")
def file_q(r):
    kind = r.choice(["rec", "open", "const"])
    if kind == "rec":
        L, B = r.choice([50, 64, 100, 128, 200]), r.choice([512, 1024, 2048, 4096])
        rec = r.randint(10, 5000)
        pos = rec * L
        ask_off = r.random() < 0.5
        return nat(r, "A file consists of fixed-length records of %d bytes stored sequentially in %d-byte blocks (record and block numbers start at 0). %s record %d?" % (L, B, "At what byte offset within its block does" if ask_off else "In which block is", rec) + (" start" if ask_off else " stored"), pos % B if ask_off else pos // B,
                   "Byte position = %d × %d = %d; block = ⌊%d/%d⌋ = %d, offset = %d mod %d = %d." % (rec, L, pos, pos, B, pos // B, pos, B, pos % B))
    if kind == "open":
        a, b = r.randint(1, 4), r.randint(1, 4)
        return nat(r, "%d processes each open the same file %d time(s) (each open is a separate call). What is the open count of the file's entry in the system-wide open-file table?" % (a, b), a * b, "Each open increments the single system-wide entry: %d × %d = %d." % (a, b, a * b))
    items = [("Which structure stores a process's current position in an open file?", "Per-process open-file table", ["Inode", "Superblock", "Directory entry"], "Each open has its own file position kept in the per-process table."),
             ("Which access method reads any block directly by its number?", "Direct access", ["Sequential access", "Tape access", "Stream access"], "Direct (relative) access."),
             ("What is a file descriptor in Unix?", "An index into the per-process open-file table", ["An inode number", "A disk block number", "A file name"], "A small integer returned by open()."),
             ("Where does Unix store the name of a file?", "In the directory entry", ["In the inode", "In the superblock", "In the boot block"], "The inode only holds the inode number mapping; names live in directories.")]
    q, a, w, e = r.choice(items)
    return mcq(r, q, a, w, e)


@gen(S, T_FILE, "Directories", n=50, diff="medium")
def dir_q(r):
    kind = r.choice(["reads", "links", "hard"])
    if kind == "reads":
        d = r.randint(1, 6)
        return nat(r, "An absolute path name leads through %d directories below the root (for /usr/ast/mbox, d = 2: usr and ast) to a file. Each directory fits in one disk block. How many disk reads are needed to open the file, counting the root inode, the root directory block, the inode and block of each of the %d directories, and the file's inode?" % (d, d), 2 * d + 3,
                   "Root inode and root block = 2; each of the %d directories needs its inode and its block = %d; the file's inode = 1. Total 2 + %d + 1 = %d." % (d, 2 * d, 2 * d, 2 * d + 3))
    if kind == "links":
        a, b, c = r.randint(1, 3), r.randint(1, 4), r.randint(0, 3)
        c = min(c, a + b - 1)
        return nat(r, "A file starts with a link count of %d. %d additional hard links are created, then %d links are removed. What is the link count now?" % (a, b, c), a + b - c, "Each new hard link adds one and each removal subtracts one: %d + %d − %d = %d." % (a, b, c, a + b - c))
    items = [("A symbolic link points to a file that is later deleted. What happens when the link is used?", "The open fails (dangling link)", ["The file is restored", "The link count rises", "The data are read from another disk"], "A symbolic link stores only the path name."),
             ("Why are hard links to directories normally forbidden?", "They could create cycles", ["They are too large", "They are slow", "They need a bigger inode"], "Cycles break tree traversal and reference counting."),
             ("When are the data blocks of a file with hard links freed?", "When the link count is zero and the file is closed", ["When any link is removed", "When the owner logs out", "At the next reboot"], "Unlink only removes a name."),
             ("Which directory structure lets two users share the same file without copying it?", "Acyclic-graph directory", ["Single-level directory", "Two-level directory", "No such structure"], "Links give a file several names.")]
    q, a, w, e = r.choice(items)
    return mcq(r, q, a, w, e)


# ================================================================================================ allocation
@gen(S, T_ALLOC, "Allocation methods", n=80, diff="medium")
def alloc_q(r):
    kind = r.choice(["linked", "maxsize", "blocks", "cmp", "index"])
    B = r.choice([512, 1024, 2048, 4096])
    p = r.choice([2, 4, 8])
    if kind == "linked":
        i = r.randint(1, 60)
        return nat(r, "A file uses linked allocation (each block stores a pointer to the next one). How many disk reads are needed to read the block with number %d (the first block is number 0), assuming only the first-block address is in memory?" % i, i + 1, "Blocks 0 … %d must be read in turn: %d reads." % (i - 1, i + 1) if i > 0 else "")
    if kind == "maxsize":
        t = (B // p) * B
        return nat(r, "A file system uses single-level indexed allocation with one index block per file. Block size %d bytes, pointer size %d bytes. What is the maximum file size in KB?" % (B, p), t / 1024, "Pointers per index block = %d/%d = %d; maximum = %d × %d bytes = %s KB." % (B, p, B // p, B // p, B, fmt(t / 1024)), tol=0.01)
    if kind == "blocks":
        s = r.randint(2000, 90000)
        return nat(r, "Linked allocation with %d-byte blocks, each reserving %d bytes for the pointer. How many blocks are needed for a file of %d bytes?" % (B, p, s), math.ceil(s / (B - p)), "Data per block = %d − %d = %d; ⌈%d/%d⌉ = %d." % (B, p, B - p, s, B - p, math.ceil(s / (B - p))))
    if kind == "index":
        n = r.randint(100, 5000)
        per = B // p
        return nat(r, "Indexed allocation with a linked chain of index blocks: each index block holds %d-byte pointers in a %d-byte block (all entries are data pointers). How many index blocks does a file of %d data blocks need?" % (p, B, n), math.ceil(n / per), "%d pointers per index block; ⌈%d/%d⌉ = %d." % (per, n, per, math.ceil(n / per)))
    items = [("Which allocation method suffers from external fragmentation?", "Contiguous", ["Linked", "Indexed", "FAT"], "A run of free blocks is needed."),
             ("Which allocation method gives efficient direct access without external fragmentation?", "Indexed", ["Linked", "Contiguous", "Chained"], "The index block gives any block's address."),
             ("Which method is least reliable if one pointer is damaged?", "Linked", ["Contiguous", "Indexed", "Extent-based"], "Everything after the damaged pointer is lost."),
             ("Reading block i of a contiguous file needs how many disk accesses (start block known)?", "1", ["i", "i + 1", "2"], "start + i is computed directly.")]
    q, a, w, e = r.choice(items)
    return mcq(r, q, a, w, e)


@gen(S, T_ALLOC, "Free space", n=50, diff="medium")
def free_q(r):
    d = r.choice([2 ** 30, 2 ** 32, 2 ** 36, 2 ** 40])
    B = r.choice([512, 1024, 4096, 8192])
    kind = r.choice(["bitmap", "run", "count", "blocks"])
    n = d // B
    if kind == "bitmap":
        return nat(r, "A disk of %s uses %s blocks and a bit-vector free-space map. What is the size of the bit vector in KB?" % (size(d), size(B)), n / 8 / 1024, "Blocks = %d; bits = %d; bytes = %d; KB = %s." % (n, n, n // 8, fmt(n / 8 / 1024)), tol=0.01)
    if kind == "blocks":
        return nat(r, "A disk of %s has %s blocks. How many blocks does it have?" % (size(d), size(B)), n, "The number of blocks is the disk size divided by the block size: %s / %s = %d blocks." % (size(d), size(B), n))
    if kind == "run":
        b = r.randint(2, 8)
        runs = sorted(r.sample(range(0, 60), b))
        return nat(r, "The bit vector of a small disk is %s (1 = free). How many free blocks are there?" % "".join(str(int(i in runs)) for i in range(60)), b, "Count the 1s: %d free blocks." % b)
    k = r.randint(2, 6)
    return nat(r, "Free blocks are managed by counting: (first block, run length) pairs. The free blocks are in %d separate contiguous runs. How many pairs are stored?" % k, k, "Counting stores one (first block, length) pair for every contiguous run: %d pairs." % k)


# ================================================================================================ inode & FAT
@gen(S, T_IMPL, "Inodes", n=80, diff="hard", marks=2)
def inode_q(r):
    B = r.choice([1024, 2048, 4096])
    p = r.choice([4, 8])
    n = B // p
    kind = r.choice(["max", "access", "direct", "blocks"])
    d = r.choice([10, 12])
    if kind == "max":
        ind = r.choice(["single", "double", "triple"])
        k = {"single": 1, "double": 2, "triple": 3}[ind]
        tot = d + sum(n ** i for i in range(1, k + 1))
        return nat(r, "An inode has %d direct pointers and single, double and triple indirect pointers; the block size is %s and a pointer is %d bytes. Considering the direct pointers and indirect levels up to the %s-indirect block only, what is the maximum file size in blocks?" % (d, size(B), p, ind), tot,
                   "Pointers per block n = %d/%d = %d. Blocks = %d + %s = %d." % (B, p, n, d, " + ".join("n^%d" % i if i > 1 else "n" for i in range(1, k + 1)), tot))
    if kind == "direct":
        return nat(r, "An inode has %d direct pointers and the block size is %s. What is the largest file (in KB) that can be stored using only direct pointers?" % (d, size(B)), d * B / 1024, "Direct pointers cover %d blocks of %s each: %d × %s = %s KB." % (d, size(B), d, size(B), fmt(d * B / 1024)), tol=0.01)
    if kind == "blocks":
        k = r.randint(1, 3)
        return nat(r, "An inode has %d direct pointers, block size %s and %d-byte pointers. What is the number of data blocks addressable through the single-indirect block alone?" % (d, size(B), p), n, "One index block of %d bytes holds %d/%d = %d pointers." % (B, B, p, n))
    blk = r.choice([r.randint(0, d - 1), r.randint(d, d + n - 1), r.randint(d + n, d + n + 5000)])
    if blk < d:
        cost = 1
    elif blk < d + n:
        cost = 2
    elif blk < d + n + n * n:
        cost = 3
    else:
        cost = 4
    return nat(r, "An inode (already in memory) has %d direct pointers plus single, double and triple indirect pointers. The block size is %s and pointers are %d bytes. How many disk reads are needed to read data block number %d of the file (numbered from 0)?" % (d, size(B), p, blk), cost,
               "Pointers per block = %d. Block %d lies %s, so %d read(s) (index blocks + the data block)." % (n, blk, "in the direct range (< %d)" % d if cost == 1 else ("in the single-indirect range (< %d)" % (d + n) if cost == 2 else ("in the double-indirect range (< %d)" % (d + n + n * n) if cost == 3 else "in the triple-indirect range")), cost))


@gen(S, T_IMPL, "FAT", n=50, diff="medium")
def fat_q(r):
    d = r.choice([2 ** 28, 2 ** 30, 2 ** 32, 2 ** 34])
    B = r.choice([512, 1024, 2048, 4096])
    e = r.choice([2, 4])
    kind = r.choice(["size", "limit", "reads"])
    if kind == "size":
        n = d // B
        return nat(r, "A volume of %s has %s blocks and its FAT uses %d-byte entries. What is the FAT size in KB?" % (size(d), size(B), e), n * e / 1024, "Blocks = %d; FAT = %d × %d bytes = %s KB." % (n, n, e, fmt(n * e / 1024)), tol=0.01)
    if kind == "limit":
        bits = r.choice([12, 16, 28, 32])
        cl = r.choice([1, 2, 4, 8, 16, 32])
        v = 2 ** bits * cl * 1024
        return nat(r, "A FAT variant uses %d-bit entries and %d KB clusters. What is the largest volume size it can address, in MB?" % (bits, cl), v / 2 ** 20, "2^%d clusters × %d KB = %s MB." % (bits, cl, fmt(v / 2 ** 20)), tol=0.01)
    k = r.randint(5, 500)
    return nat(r, "The FAT is cached in memory. How many disk reads are needed to read the block at position %d of a file (positions start at 0), apart from the FAT itself?" % k, 1, "Following the chain happens in memory; only the data block itself is read from disk.")


@gen(S, T_IMPL, "File protection", n=60, diff="easy")
def prot_q(r):
    kind = r.choice(["octal", "umask", "rwx"])
    if kind == "octal":
        m = r.choice(["754", "644", "755", "640", "700", "666", "750", "711"])
        k = r.choice([0, 1, 2])
        d = int(m[k])
        who = ["owner", "group", "others"][k]
        return nat(r, "A file has mode %s. How many of the three permissions (r, w, x) does the %s have?" % (m, who), bin(d).count("1"), "The %s digit is %d = %s, giving %d permission(s)." % (who, d, bin(d)[2:].zfill(3), bin(d).count("1")))
    if kind == "umask":
        u = r.choice([0o022, 0o027, 0o077, 0o002, 0o007, 0o037])
        file = r.random() < 0.5
        base = 0o666 if file else 0o777
        return mcq(r, "A process has umask %03o. What is the mode of a newly created %s (default %s)?" % (u, "file" if file else "directory", "666" if file else "777"), "%03o" % (base & ~u), ["%03o" % ((base ^ u) ^ 0o111 & 0), "%03o" % (base & u), "%03o" % ((base + u) & 0o777)] if False else list({"%03o" % (base & u), "%03o" % ((base - u) & 0o777 | 0o001), "%03o" % (u)} - {"%03o" % (base & ~u)}),
                   "New mode = default AND NOT umask = %03o AND NOT %03o = %03o." % (base, u, base & ~u))
    s = r.choice(["rwxr-xr--", "rw-r--r--", "rwxr-x---", "rwx------", "rw-rw-r--"])
    num = "".join(str(sum({"r": 4, "w": 2, "x": 1}.get(c, 0) for c in s[i:i + 3])) for i in (0, 3, 6))
    return mcq(r, "What is the octal mode for the permissions %s?" % s, num, [x for x in ["754", "644", "750", "700", "664", "755", "640"] if x != num][:3], "Add r = 4, w = 2, x = 1 for each of the three groups: %s." % num)


# ================================================================================================ disks
@gen(S, T_DISK, "Disk access time", n=90, diff="medium")
def disk_q(r):
    rpm = r.choice([5400, 7200, 10000, 15000])
    seek = r.choice([3, 4, 5, 8, 9])
    spt = r.choice([100, 200, 400, 500, 1000])
    rev = 60000 / rpm
    kind = r.choice(["lat", "access", "cap", "bw", "sectors"])
    if kind == "lat":
        return nat(r, "A disk rotates at %d RPM. What is the average rotational latency in ms? (up to 2 decimals)" % rpm, round(rev / 2, 2), "One revolution takes 60000/%d = %s ms; the average latency is half: %s ms." % (rpm, fmt(round(rev, 3)), fmt(round(rev / 2, 2))), tol=0.01)
    if kind == "access":
        k = r.randint(1, 8)
        t = seek + rev / 2 + k / spt * rev
        return nat(r, "A disk has an average seek time of %d ms, rotates at %d RPM and has %d sectors per track. What is the average time (ms, up to 2 decimals) to read %d consecutive sector(s) on one track?" % (seek, rpm, spt, k), round(t, 2),
                   "Seek %d + rotation %s + transfer %d/%d × %s = %s ms." % (seek, fmt(round(rev / 2, 3)), k, spt, fmt(round(rev, 3)), fmt(round(t, 2))), tol=0.02)
    if kind == "cap":
        sf, cy, sp, by = r.choice([2, 4, 6, 8]), r.choice([500, 1000, 2000]), r.choice([100, 200, 400]), r.choice([512, 1024, 4096])
        c = sf * cy * sp * by
        return nat(r, "A disk has %d recording surfaces, %d cylinders, %d sectors per track and %d bytes per sector. What is its capacity in MB? (1 MB = 2^20 bytes, up to 2 decimals)" % (sf, cy, sp, by), round(c / 2 ** 20, 2), "%d × %d × %d × %d = %d bytes = %s MB." % (sf, cy, sp, by, c, fmt(round(c / 2 ** 20, 2))), tol=0.01)
    if kind == "bw":
        by = r.choice([512, 4096])
        rate = spt * by / (rev / 1000) / 1e6
        return nat(r, "A track holds %d sectors of %d bytes and the disk rotates at %d RPM. What is the maximum sustained transfer rate in MB/s (1 MB = 10^6 bytes, up to 2 decimals)?" % (spt, by, rpm), round(rate, 2), "One track (%d bytes) passes under the head per revolution of %s ms: rate = %s MB/s." % (spt * by, fmt(round(rev, 3)), fmt(round(rate, 2))), tol=0.02)
    return nat(r, "A disk rotates at %d RPM. How many revolutions does it make per second? (up to 2 decimals)" % rpm, round(rpm / 60, 2), "Revolutions per second = RPM / 60 = %d / 60 = %s." % (rpm, fmt(round(rpm / 60, 2))), tol=0.01)


@gen(S, T_DISK, "Disk scheduling", n=140, diff="hard", marks=2)
def sched_q(r):
    hi = r.choice([99, 199, 249])
    n = r.randint(5, 8)
    reqs = r.sample(range(0, hi + 1), n)
    h = r.randint(1, hi - 1)
    while h in reqs:
        h = r.randint(1, hi - 1)
    kind = r.choice(["fcfs", "sstf", "scan", "look", "cscan", "clook"])
    up = r.choice([True, False])
    names = {"fcfs": "FCFS", "sstf": "SSTF", "scan": "SCAN", "look": "LOOK", "cscan": "C-SCAN", "clook": "C-LOOK"}
    if kind in ("cscan", "clook"):
        up = True
    pts, tot = O.disk_order(kind, h, reqs, 0, hi, up)
    dirtxt = (" The head is moving towards %s." % ("higher cylinder numbers" if up else "cylinder 0")) if kind in ("scan", "look") else (" The head sweeps towards higher cylinder numbers, and the return seek is counted." if kind in ("cscan", "clook") else "")
    text = "A disk has cylinders 0 to %d. The head is at cylinder %d and the pending requests (in arrival order) are %s. Disk scheduling uses %s.%s" % (hi, h, reqs, names[kind], dirtxt)
    what = r.choice(["total", "total", "last", "k"])
    if what == "total":
        return nat(r, text + " What is the total head movement (in cylinders)?", tot, "Service order: %s. Total movement = %d." % (" → ".join(map(str, pts)), tot))
    if what == "last":
        return nat(r, text + " Which cylinder is serviced last? (Give the cylinder number of the last request served.)", [x for x in pts[1:] if x in reqs][-1], "Service order: %s; the last request served is %d." % (" → ".join(map(str, pts)), [x for x in pts[1:] if x in reqs][-1]))
    served = [x for x in pts[1:] if x in reqs]
    k = r.randint(0, len(served) - 1)
    return nat(r, text + " Which cylinder is the %s request served?" % ["first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth"][k], served[k], "Service order of the requests: %s." % ", ".join(map(str, served)))


@gen(S, T_DISK, "Disk scheduling", n=30, diff="easy")
def sched_concepts(r):
    items = [("Which disk-scheduling algorithm can cause starvation?", "SSTF", ["SCAN", "C-SCAN", "FCFS"], "A stream of nearby requests can keep postponing a distant one."),
             ("In which algorithm does the head return to the other end without servicing requests?", "C-SCAN", ["SCAN", "SSTF", "LOOK"], "C-SCAN serves requests in one direction only."),
             ("How does LOOK differ from SCAN?", "It reverses at the last request instead of the disk edge", ["It never reverses", "It serves the nearest request", "It serves in arrival order"], "That saves the useless travel to the edge."),
             ("Which algorithm gives the most uniform waiting time?", "C-SCAN", ["SSTF", "FCFS", "SCAN"], "The cylinders are treated as a circular list."),
             ("Which is the fairest in arrival order?", "FCFS", ["SSTF", "SCAN", "C-LOOK"], "Requests are served in the order received.")]
    q, a, w, e = r.choice(items)
    return mcq(r, q, a, w, e)


# ================================================================================================ RAID & I/O
@gen(S, T_RAID, "RAID", n=80, diff="medium")
def raid_q(r):
    lvl = r.choice(["0", "1", "5", "6", "10"])
    n = {"0": r.randint(2, 8), "1": r.choice([2, 4, 6]), "5": r.randint(3, 8), "6": r.randint(4, 8), "10": r.choice([4, 6, 8])}[lvl]
    s = r.choice([1, 2, 4, 8])
    cap = {"0": n * s, "1": n * s / 2, "5": (n - 1) * s, "6": (n - 2) * s, "10": n * s / 2}[lvl]
    kind = r.choice(["cap", "cap", "xor", "write", "survive"])
    if kind == "cap":
        return nat(r, "%d disks of %d TB each are configured as RAID %s. What is the usable capacity in TB?" % (n, s, lvl), cap, "RAID %s usable capacity: %s TB." % (lvl, fmt(cap)))
    if kind == "xor":
        k = r.randint(2, 4)
        blocks = [r.randint(1, 15) for _ in range(k)]
        par = 0
        for b in blocks:
            par ^= b
        lost = r.randrange(k)
        rest = [b for i, b in enumerate(blocks) if i != lost]
        return nat(r, "A RAID stripe has data blocks %s (4-bit values, shown in decimal) and a parity block that is their bitwise XOR. The block at position %d fails (blocks are numbered from 1) and the surviving data blocks are %s. Reconstruct the lost block (decimal)." % ("d1…d%d" % k, lost + 1, rest) if False else
                   "In a RAID stripe the parity block is the bitwise XOR of the %d data blocks. The parity block is %d (decimal, 4 bits) and the surviving data blocks are %s after one data disk fails. What was the lost data block (decimal)?" % (k, par, rest), blocks[lost],
                   "Lost block = parity XOR survivors = %d ⊕ %s = %d." % (par, " ⊕ ".join(map(str, rest)), blocks[lost]))
    if kind == "write":
        ans = {"0": 1, "1": 2, "5": 4, "6": 6, "10": 2}[lvl]
        return nat(r, "How many disk I/Os does a small (single-block) write cost in RAID %s (RAID 6: 3 reads and 3 writes)?" % lvl, ans, {"0": "No redundancy: one write.", "1": "A write goes to both disks of the mirror.", "5": "Read old data, read old parity, write new data, write new parity.", "6": "Read data and both parities, then write all three.", "10": "A write goes to both disks of the mirror."}[lvl])
    ans = {"0": 0, "1": 1, "5": 1, "6": 2, "10": 1}[lvl]
    return nat(r, "What is the number of arbitrary disk failures that RAID %s is guaranteed to survive?" % lvl, ans, {"0": "RAID 0 has no redundancy.", "1": "A mirror survives one failure of the pair.", "5": "Single parity allows one failure.", "6": "Double parity allows two failures.", "10": "Guaranteed: one (a second failure in the same mirror pair loses data)."}[lvl])


@gen(S, T_RAID, "I/O & DMA", n=70, diff="medium")
def io_q(r):
    kind = r.choice(["dma", "cpu", "busy", "concept"])
    if kind == "dma":
        blk, w = r.choice([1024, 2048, 4096, 8192, 65536]), r.choice([1, 2, 4, 8])
        return nat(r, "A device transfers a %d-byte block. With interrupt-driven I/O the device interrupts for every %d-byte unit; with DMA it interrupts once per block. How many more interrupts does the interrupt-driven method take for this block?" % (blk, w), blk // w - 1, "Interrupt-driven: %d/%d = %d interrupts; DMA: 1. Difference %d." % (blk, w, blk // w, blk // w - 1))
    if kind == "cpu":
        rate, cost = r.choice([100, 500, 1000, 2000, 5000]), r.choice([10, 20, 50, 100])
        return nat(r, "A device produces %d interrupts per second and each interrupt takes %d µs of CPU time. What percentage of the CPU does interrupt handling use? (up to 2 decimals)" % (rate, cost), round(rate * cost * 1e-6 * 100, 2), "%d × %d µs = %s ms per second = %s%%." % (rate, cost, fmt(rate * cost / 1000), fmt(round(rate * cost * 1e-6 * 100, 2))), tol=0.01)
    if kind == "busy":
        poll, per = r.choice([50, 100, 200, 500]), r.choice([10, 20, 40])
        return nat(r, "A CPU polls a device %d times per second and each poll takes %d µs. What percentage of CPU time is spent polling? (up to 2 decimals)" % (poll * 100, per), round(poll * 100 * per * 1e-6 * 100, 2), "%d polls × %d µs = %s ms per second = %s%%." % (poll * 100, per, fmt(poll * 100 * per / 1000), fmt(round(poll * 100 * per * 1e-6 * 100, 2))), tol=0.01)
    items = [("Which I/O method is best for transferring large blocks between a disk and memory?", "DMA", ["Polling", "Interrupt per byte", "Spooling"], "The CPU handles only set-up and completion."),
             ("A printer queue that holds jobs for a non-shareable device is an example of", "Spooling", ["Buffering", "Caching", "DMA"], "Jobs are queued for later output."),
             ("In memory-mapped I/O, device registers are accessed using", "ordinary load and store instructions", ["special IN/OUT instructions", "the DMA controller", "interrupts only"], "They occupy part of the address space."),
             ("The DMA controller raises an interrupt", "when the whole transfer is complete", ["for every byte", "never", "when the CPU is idle"], "DMA signals the CPU once per block, at the end of the transfer."),
             ("Busy waiting on a device status register is called", "polling", ["spooling", "caching", "DMA"], "That is programmed I/O (polling)."),
             ("Cycle stealing means that the DMA controller", "takes bus cycles from the CPU during the transfer", ["steals CPU registers", "halts the OS", "reads the disk twice"], "The CPU and DMA share the memory bus.")]
    q, a, w, e = r.choice(items)
    return mcq(r, q, a, w, e)
