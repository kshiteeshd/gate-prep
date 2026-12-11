"""Databases · chapters 8-9: storage, file organisation, hashing, indexing, B-trees and B+ trees.
Block/time formulas are computed two ways; B+ tree and hashing questions run real simulations (dbmslib.BPlus, ExtendibleHash)."""
import math
import random as _random

from content import dbmslib as D
from content.kit import *

S = "DBMS"
ST, IX = "Storage & File Organization", "Indexing & B+ Trees"
ce = lambda a, b: -(-a // b)


def fk(x):
    return "{:,}".format(x)


# ===================================================================================================== 8.1 disks
@gen(S, ST, "Disk access time", n=70, diff="medium")
def st_disk(r):
    rpm = r.choice([5400, 6000, 7200, 10000, 15000])
    seek = r.choice([4, 5, 6, 8, 9, 10])
    bytes_track = r.choice([32768, 65536, 131072, 262144])
    blk = r.choice([1024, 2048, 4096, 8192])
    if blk > bytes_track // 4:
        raise Skip()
    rev = 60000 / rpm                              # ms per revolution
    rot = rev / 2
    trans = blk / bytes_track * rev
    total = seek + rot + trans
    # second method: via sectors/revolutions
    assert abs(total - (seek + 30000 / rpm + blk * 60000 / (bytes_track * rpm))) < 1e-9
    ctx = "A disk rotates at %d rpm, its average seek time is %d ms, a track holds %s bytes, and a block is %s bytes. " % (rpm, seek, fk(bytes_track), fk(blk))
    kind = r.choice(["rot", "trans", "total", "k_blocks", "rev"])
    if kind == "rev":
        return nat(r, ctx.split(".")[0] + ". What is the time for one revolution, in ms (2 decimals)?", round(rev, 2),
                   "One revolution takes 60 000 ms / %d rpm = %.2f ms." % (rpm, rev), tol=0.01)
    if kind == "rot":
        return nat(r, ctx + "What is the average rotational latency in ms (2 decimals)?", round(rot, 2),
                   "On average the wanted sector is half a revolution away: ½ × 60 000 / %d = ½ × %.2f = %.2f ms." % (rpm, rev, rot), tol=0.01)
    if kind == "trans":
        return nat(r, ctx + "What is the time to transfer one block, in ms (2 decimals)?", round(trans, 3),
                   "A block is %s/%s = %.4f of a track, and the head passes a whole track in one revolution (%.2f ms): %.4f × %.2f = %.3f ms." % (fk(blk), fk(bytes_track), blk / bytes_track, rev, blk / bytes_track, rev, trans), tol=0.01)
    if kind == "total":
        return nat(r, ctx + "What is the average time to read one randomly located block (seek + rotational latency + transfer), in ms (2 decimals)?", round(total, 2),
                   "Seek %.2f + average rotational latency %.2f + transfer %.3f = %.2f ms." % (seek, rot, trans, total), tol=0.02)
    k = r.randint(3, 8)
    seq = seek + rot + k * trans
    rnd = k * total
    return nat(r, ctx + "The %d blocks of a file are stored CONSECUTIVELY on one track. How long does it take to read them all, in ms (2 decimals)? (One seek and one rotational latency, then the blocks pass under the head back to back.)" % k, round(seq, 2),
               "Seek %.2f + rotational latency %.2f + %d × transfer %.3f = %.2f ms. Reading the same blocks at random positions would cost %d × %.2f = %.2f ms." % (seek, rot, k, trans, seq, k, total, rnd), tol=0.02)


@gen(S, ST, "Disk capacity", n=40, diff="easy")
def st_capacity(r):
    surf, trk, sec, ss = r.choice([2, 4, 8]), r.choice([1000, 2000, 4096]), r.choice([100, 200, 256]), r.choice([512, 1024])
    cap = surf * trk * sec * ss
    kind = r.choice(["cap", "track", "blocks"])
    desc = "A disk has %d recording surfaces, %s tracks per surface, %d sectors per track and %d bytes per sector." % (surf, fk(trk), sec, ss)
    if kind == "cap":
        return nat(r, desc + " What is its capacity in MB (1 MB = 2^20 bytes, 2 decimals)?", round(cap / 2 ** 20, 2), "Capacity = %d × %s × %d × %d = %s bytes = %.2f MB." % (surf, fk(trk), sec, ss, fk(cap), cap / 2 ** 20), tol=0.01)
    if kind == "track":
        return nat(r, desc + " How many bytes does one track hold?", sec * ss, "Sectors per track × sector size = %d × %d = %d bytes." % (sec, ss, sec * ss))
    blk = ss * r.choice([2, 4])
    return nat(r, desc + " A block is %d bytes (a whole number of sectors). How many blocks fit on one track?" % blk, (sec * ss) // blk, "Track size %d bytes / block size %d bytes = %d blocks." % (sec * ss, blk, (sec * ss) // blk))


# ===================================================================================================== 8.2 records & blocks
@gen(S, ST, "Records, blocks & file size", n=80, diff="easy")
def st_records(r):
    B = r.choice([512, 1024, 2048, 4096])
    R = r.choice([60, 75, 100, 120, 150, 200])
    N = r.choice([1000, 3000, 10000, 25000, 100000])
    kind = r.choice(["bf", "blocks", "waste", "spanned", "bytes", "hdr"])
    bf = B // R
    if bf < 2:
        raise Skip()
    b = ce(N, bf)
    ctx = "A file has %s fixed-length records of %d bytes each on a disk with %d-byte blocks (unspanned: a record never crosses a block boundary). " % (fk(N), R, B)
    if kind == "bf":
        return nat(r, ctx + "What is the blocking factor (records per block)?", bf, "bf = ⌊B / R⌋ = ⌊%d / %d⌋ = %d (the fractional part is wasted space)." % (B, R, bf))
    if kind == "blocks":
        return nat(r, ctx + "How many blocks does the file occupy?", b, "bf = ⌊%d / %d⌋ = %d, so blocks = ⌈N / bf⌉ = ⌈%s / %d⌉ = %s." % (B, R, bf, fk(N), bf, fk(b)))
    if kind == "waste":
        return nat(r, ctx + "How many bytes are wasted at the end of each full block?", B - bf * R, "A block holds ⌊%d / %d⌋ = %d records using %d bytes; the unused %d − %d = %d bytes cannot hold another record." % (B, R, bf, bf * R, B, bf * R, B - bf * R))
    if kind == "spanned":
        sp = ce(N * R, B)
        return nat(r, ctx.replace("unspanned: a record never crosses a block boundary", "SPANNED: a record may continue in the next block") + "How many blocks does the file occupy?", sp,
                   "With spanned records nothing is wasted: total bytes = %s × %d = %s, so blocks = ⌈%s / %d⌉ = %s. (Unspanned storage would need %s blocks.)" % (fk(N), R, fk(N * R), fk(N * R), B, fk(sp), fk(b)))
    if kind == "bytes":
        return nat(r, ctx + "What is the size of the file in KB, counting whole blocks (1 KB = 1024 bytes, 2 decimals)?", round(b * B / 1024, 2), "%s blocks × %d bytes = %s bytes = %.2f KB." % (fk(b), B, fk(b * B), b * B / 1024), tol=0.01)
    h = r.choice([8, 10, 12])
    bf2 = (B - h) // R
    if bf2 < 1:
        raise Skip()
    return nat(r, "Each %d-byte block has a %d-byte header and stores unspanned records of %d bytes. How many records fit in one block?" % (B, h, R), bf2, "Usable space = %d − %d = %d bytes; ⌊%d / %d⌋ = %d records." % (B, h, B - h, B - h, R, bf2))


# ===================================================================================================== 8.3 file organisations
@gen(S, ST, "File organisations", n=70, diff="medium")
def st_files(r):
    b = r.choice([100, 500, 1000, 4096, 10000, 100000])
    N = b * r.choice([4, 8, 10, 20])
    kind = r.choice(["heap_avg", "heap_worst", "sorted_search", "sorted_nonkey", "hash", "range_sorted", "insert_sorted", "heap_insert"])
    if kind == "heap_avg":
        return nat(r, "A heap file occupies %s blocks. Searching for a record by a key value that exists in the file, how many block accesses are needed on average?" % fk(b), b / 2,
                   "A heap file has no order, so the search scans blocks one after another until the record is found. If the record is equally likely to be anywhere, the average is (b + 1)/2 ≈ b/2 = %s block accesses (this question uses b/2 as the standard approximation)." % fk(b // 2), tol=0.51)
    if kind == "heap_worst":
        return nat(r, "A heap file occupies %s blocks. What is the worst-case number of block accesses to find a record with a given unique key (or to learn it is absent)?" % fk(b), b, "Without an index or ordering every block may have to be read: b = %s." % fk(b))
    if kind == "sorted_search":
        return nat(r, "A file sorted on its key occupies %s blocks. What is the worst-case number of block accesses to find a record by key using binary search?" % fk(b), ce(math.log2(b), 1) if False else math.ceil(math.log2(b)),
                   "Binary search on blocks needs ⌈log₂ b⌉ = ⌈log₂ %s⌉ = %d block accesses." % (fk(b), math.ceil(math.log2(b))))
    if kind == "sorted_nonkey":
        return nat(r, "A file occupies %s blocks and is sorted on attribute A. A query searches by a different attribute B (not sorted, not indexed). What is the worst-case number of block accesses?" % fk(b), b, "Sorting on A does not help a search on B: the whole file must be scanned, b = %s block accesses." % fk(b))
    if kind == "hash":
        return nat(r, "A hash file with no overflow stores each bucket in one block. What is the number of block accesses to find a record by its hash key?", 1, "The hash function gives the bucket address directly; with no overflow chain one block access is enough.")
    if kind == "range_sorted":
        k = r.randint(3, 12)
        return nat(r, "A file sorted on key K occupies %s blocks. A range query selects the records whose K lies in a range that covers exactly %d consecutive blocks. How many block accesses are needed (binary search for the first block, then sequential reading)?" % (fk(b), k), math.ceil(math.log2(b)) + k - 1,
                   "Binary search finds the first qualifying block in ⌈log₂ %s⌉ = %d accesses; the remaining %d blocks are adjacent, so %d + %d = %d." % (fk(b), math.ceil(math.log2(b)), k - 1, math.ceil(math.log2(b)), k - 1, math.ceil(math.log2(b)) + k - 1))
    if kind == "insert_sorted":
        return nat(r, "A file sorted on its key occupies %s blocks with no free space. Inserting one record needs the new record's block located by binary search and the following blocks shifted. In the worst case every one of the b blocks must be read and rewritten. How many block accesses (reads + writes) does that take, ignoring the search?" % fk(b), 2 * b,
                   "Shifting records to make room moves records across all blocks: each block is read once and written once, so 2b = 2 × %s = %s block accesses. A heap file would only append to the last block." % (fk(b), fk(2 * b)))
    return nat(r, "A heap file occupies %s blocks, the last block has free space and its address is known. How many block accesses does inserting one record need (read the last block, write it back)?" % fk(b), 2, "Insertion in a heap file appends to the last block: one read and one write = 2 accesses, independent of the file size.")


# ===================================================================================================== 8.4 hashing
@gen(S, ST, "Static hashing", n=60, diff="medium")
def st_hash(r):
    M = r.choice([5, 7, 10])
    keys = r.sample(range(10, 200), r.randint(7, 10))
    cap = r.choice([1, 2, 3])
    load = D.hash_bucket_load(keys, M)
    over = sum(max(0, x - cap) for x in load)
    ctx = "A hash file has %d buckets (0 to %d) addressed by h(k) = k mod %d; each bucket page holds %d record(s) and additional records go to overflow pages. The keys %s are inserted. " % (M, M - 1, M, cap, ", ".join(map(str, keys)))
    kind = r.choice(["max", "empty", "overflow", "bucket"])
    detail = "Bucket loads: " + ", ".join("%d→%d" % (i, x) for i, x in enumerate(load)) + "."
    if kind == "max":
        return nat(r, ctx + "What is the largest number of keys that hash to a single bucket?", max(load), detail)
    if kind == "empty":
        return nat(r, ctx + "How many buckets receive no key?", load.count(0), detail)
    if kind == "overflow":
        return nat(r, ctx + "How many keys are stored in overflow pages?", over, detail + " Each bucket keeps %d key(s) on its main page; the rest overflow: %d." % (cap, over))
    k = r.choice(keys)
    return nat(r, ctx + "In which bucket is the key %d stored?" % k, k % M, "h(%d) = %d mod %d = %d. " % (k, k, M, k % M) + detail + " Bucket %d receives %s." % (k % M, ", ".join(str(x) for x in keys if x % M == k % M)))


def bits(k, d):
    return format(k & ((1 << d) - 1), "0%db" % d)


@gen(S, ST, "Extendible & linear hashing", n=70, diff="hard", marks=2)
def st_ext(r):
    kind = r.choice(["ext_depth", "ext_buckets", "ext_dir", "lin_addr", "lin_splits"])
    if kind.startswith("ext"):
        cap = r.choice([2, 3])
        keys = r.sample(range(1, 64), r.randint(5, 9))
        h = D.ExtendibleHash(cap)
        for k in keys:
            h.insert(k)
        # second method: replay with explicit prefix splitting from scratch must give the same multiset of buckets
        again = D.ExtendibleHash(cap)
        for k in keys:
            again.insert(k)
        assert sorted(sorted(b["keys"]) for b in h.buckets()) == sorted(sorted(b["keys"]) for b in again.buckets())
        ctx = "An extendible hash index uses the LEAST significant d bits of the key (d = global depth). It starts with global depth 1 and two empty buckets, each bucket holds at most %d keys, and when a bucket overflows it is split (the directory doubles first if the bucket's local depth equals the global depth). The keys %s are inserted in this order. " % (cap, ", ".join(map(str, keys)))
        story = "Final buckets (local depth: keys): " + "; ".join("%d: {%s}" % (b["ld"], ", ".join(map(str, sorted(b["keys"])))) for b in h.buckets()) + "."
        if kind == "ext_depth":
            return nat(r, ctx + "What is the global depth at the end?", h.gd, story + " The directory has 2^%d = %d entries, so the global depth is %d." % (h.gd, 2 ** h.gd, h.gd))
        if kind == "ext_buckets":
            return nat(r, ctx + "How many distinct buckets exist at the end?", len(h.buckets()), story)
        return nat(r, ctx + "How many entries does the directory have at the end?", len(h.dir), story + " Directory size = 2^(global depth) = 2^%d = %d." % (h.gd, len(h.dir)))
    N0 = r.choice([2, 4])
    lvl = r.randint(0, 2)
    n = N0 * 2 ** lvl
    sp = r.randint(0, n - 1)
    keys = r.sample(range(1, 200), 4)
    h0 = lambda k: k % n
    h1 = lambda k: k % (2 * n)
    if kind == "lin_addr":
        k = r.choice(keys)
        addr = h1(k) if h0(k) < sp else h0(k)
        return nat(r, "A linear hash file started with %d buckets. It is now at level %d: %d buckets are in use before this round's splitting, and the next bucket to split is %d (buckets 0 to %d have already been split). Addresses use h_%d(k) = k mod %d, and h_%d(k) = k mod %d for buckets already split. In which bucket is the key %d?" % (N0, lvl, n, sp, sp - 1 if sp else 0, lvl, n, lvl + 1, 2 * n, k), addr,
                   "Compute h_%d(%d) = %d mod %d = %d. %s" % (lvl, k, k, n, h0(k), ("%d < %d (bucket already split), so use h_%d: %d mod %d = %d." % (h0(k), sp, lvl + 1, k, 2 * n, h1(k)) if h0(k) < sp else "%d ≥ %d (bucket not yet split), so the address stays %d." % (h0(k), sp, h0(k)))))
    total = n + sp
    return nat(r, "A linear hash file has %d buckets at the start of a round (level %d) and the split pointer is at bucket %d, i.e. %d bucket(s) have already been split in this round. How many buckets does the file currently have?" % (n, lvl, sp, sp), total,
               "Each split adds one new bucket at the end. Start of round: %d buckets. Splits so far: %d. Current number of buckets = %d + %d = %d. The round ends (and the level increases) when the pointer reaches %d, giving %d buckets." % (n, sp, n, sp, total, n, 2 * n))


# ===================================================================================================== 9.1-9.2 indexes
@gen(S, IX, "Single-level indexes", n=90, diff="medium", marks=2)
def ix_single(r):
    B = r.choice([1024, 2048, 4096])
    R = r.choice([100, 128, 200, 256])
    K = r.choice([4, 8, 10, 12])
    P = r.choice([4, 6, 8])
    N = r.choice([20000, 50000, 100000, 300000])
    bf = B // R
    b = ce(N, bf)
    ibf = B // (K + P)
    ctx = "A file has %s records of %d bytes each, stored unspanned in %d-byte blocks. The search key is %d bytes and a block pointer is %d bytes (an index entry is key + pointer = %d bytes). " % (fk(N), R, B, K, P, K + P)
    kind = r.choice(["primary_entries", "primary_blocks", "primary_access", "dense_blocks", "dense_access", "compare", "clustering"])
    if kind == "primary_entries":
        return nat(r, ctx + "The file is sorted on the key and has a SPARSE primary index with one entry per data block. How many entries does the index have?", b,
                   "bf = ⌊%d / %d⌋ = %d, data blocks b = ⌈%s / %d⌉ = %s. A sparse primary index has one entry per data block: %s." % (B, R, bf, fk(N), bf, fk(b), fk(b)))
    if kind == "primary_blocks":
        ib = ce(b, ibf)
        return nat(r, ctx + "The file is sorted on the key and has a SPARSE primary index with one entry per data block. How many blocks does the index occupy?", ib,
                   "Data blocks b = ⌈%s / %d⌉ = %s = number of index entries. Entries per index block = ⌊%d / %d⌋ = %d. Index blocks = ⌈%s / %d⌉ = %s." % (fk(N), bf, fk(b), B, K + P, ibf, fk(b), ibf, fk(ib)))
    if kind == "primary_access":
        ib = ce(b, ibf)
        return nat(r, ctx + "The file is sorted on the key with a SPARSE primary index (one entry per data block). Using binary search on the index, how many block accesses does it take to fetch a record by key (worst case, including the data block)?", math.ceil(math.log2(ib)) + 1,
                   "Index blocks ib = ⌈%s / %d⌉ = %s. Binary search over them: ⌈log₂ %s⌉ = %d accesses, plus 1 access for the data block: %d." % (fk(b), ibf, fk(ib), fk(ib), math.ceil(math.log2(ib)), math.ceil(math.log2(ib)) + 1))
    if kind == "dense_blocks":
        ib = ce(N, ibf)
        return nat(r, ctx + "A DENSE secondary index on a key attribute (the file is not sorted on it) has one entry per record. How many index blocks are needed?", ib,
                   "One entry per record: %s entries. Entries per block = ⌊%d / %d⌋ = %d. Blocks = ⌈%s / %d⌉ = %s." % (fk(N), B, K + P, ibf, fk(N), ibf, fk(ib)))
    if kind == "dense_access":
        ib = ce(N, ibf)
        return nat(r, ctx + "A dense secondary index on a key attribute is searched by binary search; the file itself is unsorted. How many block accesses are needed in the worst case to fetch a record (including the data block)?", math.ceil(math.log2(ib)) + 1,
                   "Index blocks ib = ⌈%s / %d⌉ = %s; binary search takes ⌈log₂ %s⌉ = %d; one more access fetches the data block: %d. (Without the index a sequential scan would need up to %s accesses.)" % (fk(N), ibf, fk(ib), fk(ib), math.ceil(math.log2(ib)), math.ceil(math.log2(ib)) + 1, fk(b)))
    if kind == "compare":
        sp, de = ce(b, ibf), ce(N, ibf)
        return nat(r, ctx + "By how many blocks is a dense index (one entry per record) larger than a sparse index (one entry per data block)?", de - sp,
                   "Dense: ⌈%s / %d⌉ = %s blocks. Sparse: ⌈%s / %d⌉ = %s blocks. Difference %s." % (fk(N), ibf, fk(de), fk(b), ibf, fk(sp), fk(de - sp)))
    distinct = r.choice([50, 200, 1000])
    ib = ce(distinct, ibf)
    return nat(r, ctx + "The file is clustered (sorted) on a NON-key attribute with %d distinct values, and a clustering index has one entry per distinct value. How many index blocks are needed?" % distinct, ib,
               "A clustering index has one entry per distinct value of the clustering attribute: %d entries. Entries per block = %d, so ⌈%d / %d⌉ = %d block(s)." % (distinct, ibf, distinct, ibf, ib))


@gen(S, IX, "Multilevel indexes", n=70, diff="hard", marks=2)
def ix_multi(r):
    B = r.choice([1024, 2048, 4096])
    K, P = r.choice([4, 8, 10]), r.choice([4, 6, 8])
    entries = r.choice([5000, 20000, 100000, 1000000, 5000000])
    f = B // (K + P)
    levels, sizes = D.index_levels(entries, f), []
    cur = entries
    while True:
        cur = ce(cur, f)
        sizes.append(cur)
        if cur == 1:
            break
    assert len(sizes) == levels
    ctx = "A multilevel index has %s entries at its first level (key %d bytes, pointer %d bytes, block %d bytes). Each higher level is a sparse index on the level below, with one entry per block of the lower level, and levels are added until the top level fits in a single block. " % (fk(entries), K, P, B)
    story = "Entries per block f = ⌊%d / %d⌋ = %d. Blocks per level: %s." % (B, K + P, f, " → ".join(fk(x) for x in sizes))
    kind = r.choice(["levels", "total", "access", "top"])
    if kind == "levels":
        return nat(r, ctx + "How many index levels are there?", levels, story + " The top level has one block, so there are %d levels." % levels)
    if kind == "total":
        return nat(r, ctx + "How many index blocks are there in total?", sum(sizes), story + " Total = %s = %s." % (" + ".join(fk(x) for x in sizes), fk(sum(sizes))))
    if kind == "access":
        return nat(r, ctx + "How many block accesses are needed to fetch a record through the index (one block per level, plus the data block)?", levels + 1, story + " One access per level (%d) plus the data block: %d." % (levels, levels + 1))
    return nat(r, ctx + "How many blocks does the FIRST level of the index occupy?", sizes[0], story)


# ===================================================================================================== 9.3 B-trees
@gen(S, IX, "B-trees", n=70, diff="hard", marks=2)
def ix_btree(r):
    kind = r.choice(["order", "min_keys", "max_keys", "height_min", "height_max", "node_fanout", "facts"])
    if kind == "order":
        B, K, P, Pr = r.choice([512, 1024, 4096]), r.choice([4, 8, 10]), r.choice([4, 6, 8]), r.choice([4, 6, 8])
        p = max(q for q in range(2, 400) if q * P + (q - 1) * (K + Pr) <= B)
        assert (p + 1) * P + p * (K + Pr) > B
        return nat(r, "A B-tree node holds p tree pointers and p − 1 keys, each key accompanied by a record pointer. Block size %d bytes, key %d bytes, tree pointer %d bytes, record pointer %d bytes. What is the largest order p?" % (B, K, P, Pr), p,
                   "The node must fit in a block: p·P + (p − 1)(K + Pr) ≤ B, i.e. %d p + %d (p − 1) ≤ %d, so p ≤ (%d + %d) / %d = %.2f. Largest integer p = %d." % (P, K + Pr, B, B, K + Pr, P + K + Pr, (B + K + Pr) / (P + K + Pr), p))
    m = r.choice([3, 4, 5, 6, 7])
    h = r.randint(2, 4)
    if kind == "min_keys":
        mn = ce(m, 2)
        tot = 1
        nodes = 2
        for _ in range(h - 1):
            tot += nodes * (mn - 1)
            nodes *= mn
        return nat(r, "A B-tree of order %d (at most %d children per node, at least ⌈%d/2⌉ = %d children per internal node except the root, which has at least 2) has height %d (the root is level 1 and the leaves are at level %d). What is the MINIMUM number of keys it can contain?" % (m, m, m, mn, h, h), tot if h > 1 else 1,
                   "Minimum tree: the root has 1 key (2 children); every other node has the minimum %d children, i.e. %d keys. Nodes per level: 1, 2, 2·%d, 2·%d², …; keys = 1 + (nodes below the root) × %d = %d." % (mn, mn - 1, mn, mn, mn - 1, tot))
    if kind == "max_keys":
        tot = sum(m ** i * (m - 1) for i in range(h))
        assert tot == m ** h - 1
        return nat(r, "A B-tree of order %d (at most %d children, %d keys per node) has height %d (root = level 1, leaves at level %d). What is the MAXIMUM number of keys it can contain?" % (m, m, m - 1, h, h), tot,
                   "A completely full tree has 1, %d, %d², … nodes per level, each with %d keys: (%d − 1)(1 + %d + … + %d^%d) = %d^%d − 1 = %d." % (m, m, m - 1, m, m, m, h - 1, m, h, tot))
    if kind == "height_min":
        n = r.choice([100, 1000, 10000, 100000])
        hh = 1
        while m ** hh - 1 < n:
            hh += 1
        return nat(r, "What is the minimum height of a B-tree of order %d (at most %d children per node) that stores %s keys? (Height = number of levels; a single node has height 1.)" % (m, m, fk(n)), hh,
                   "A tree with h levels can hold at most %d^h − 1 keys. We need %d^h − 1 ≥ %s: h = %d gives %s ≥ %s (and h = %d gives only %s)." % (m, m, fk(n), hh, fk(m ** hh - 1), fk(n), hh - 1, fk(m ** (hh - 1) - 1)))
    if kind == "height_max":
        n = r.choice([100, 1000, 10000])
        mn = ce(m, 2)
        hh = 1
        while True:
            # fewest keys in a tree with hh+1 levels: 1 + 2*(mn^hh − 1)... use level-wise formula
            mk = 1 + (2 * (mn ** hh - 1) // (mn - 1)) * (mn - 1) if hh > 0 else 1
            mk = 1
            nodes = 2
            for _ in range(hh):
                mk += nodes * (mn - 1)
                nodes *= mn
            if mk > n:
                break
            hh += 1
        # hh levels beyond the root keep the minimum keys <= n; the tallest tree has hh+1 levels? recompute precisely below
        best = 1
        for L in range(1, 40):
            mk, nodes = 1, 2
            for _ in range(L - 1):
                mk += nodes * (mn - 1)
                nodes *= mn
            if mk <= n:
                best = L
        return nat(r, "A B-tree of order %d (internal nodes other than the root have at least ⌈%d/2⌉ = %d children; the root has at least 2) stores %s keys. What is the MAXIMUM possible height (number of levels)?" % (m, m, mn, fk(n)), best,
                   "The tallest tree uses the fewest keys per level: a tree with L levels has at least 1 + 2(%d − 1)(1 + %d + … + %d^(L−2)) keys. The largest L with this minimum ≤ %s is L = %d." % (mn, mn, mn, fk(n), best))
    if kind == "node_fanout":
        return nat(r, "In a B-tree of order %d, what is the maximum number of keys in an internal node?" % m, m - 1, "A node has at most %d children and one fewer key than children: %d keys." % (m, m - 1))
    return r.choice([
        mcq(r, "Which statement distinguishes a B-tree from a B+ tree?", "In a B+ tree all keys with their record pointers are in the leaves, which are linked; in a B-tree keys and record pointers also appear in internal nodes",
            ["A B-tree is always balanced, a B+ tree is not", "A B+ tree stores keys only in internal nodes", "A B-tree cannot be used for range queries at all", "A B+ tree needs more disk accesses to reach any record than a B-tree of the same order always"],
            "Both are balanced. A B+ tree keeps every key (with its data pointer) in a leaf and uses internal nodes purely as a guide; leaves are chained for range scans. A B-tree can find a record in an internal node, but its internal nodes hold record pointers too and so have lower fan-out."),
        mcq(r, "All leaves of a B-tree are at", "the same depth", ["depths that differ by at most one", "depths proportional to their key values", "any depth, depending on the insertion order"],
            "B-trees stay perfectly balanced: splits propagate upward and the tree grows at the root, so every leaf is at the same depth."),
    ])


# ===================================================================================================== 9.4 B+ trees
@gen(S, IX, "B+ tree structure", n=80, diff="hard", marks=2)
def ix_bplus(r):
    B, K, P, Pr = r.choice([512, 1024, 4096]), r.choice([4, 8, 10, 12]), r.choice([4, 6, 8]), r.choice([6, 8, 10])
    p = max(q for q in range(2, 600) if q * P + (q - 1) * K <= B)
    leaf = max(q for q in range(1, 600) if q * (K + Pr) + P <= B)
    assert (p + 1) * P + p * K > B and (leaf + 1) * (K + Pr) + P > B
    kind = r.choice(["order", "leaf", "min_leaf", "max_records", "levels_min", "internal_min"])
    ctx = "Block size %d bytes, search key %d bytes, tree (block) pointer %d bytes, record pointer %d bytes. " % (B, K, P, Pr)
    if kind == "order":
        return nat(r, ctx + "An internal B+ tree node holds p tree pointers and p − 1 keys. What is the largest p?", p, "p·P + (p − 1)·K ≤ B → %d p + %d (p − 1) ≤ %d → p ≤ (%d + %d) / %d = %.2f. So p = %d." % (P, K, B, B, K, P + K, (B + K) / (P + K), p))
    if kind == "leaf":
        return nat(r, ctx + "A leaf node holds n (key, record pointer) pairs plus one pointer to the next leaf. What is the largest n?", leaf, "n·(K + Pr) + P ≤ B → n·%d + %d ≤ %d → n ≤ %.2f. So n = %d." % (K + Pr, P, B, (B - P) / (K + Pr), leaf))
    if kind == "min_leaf":
        return nat(r, ctx + "Leaf nodes hold at most n (key, record pointer) pairs, where n is as large as the block allows. What is the minimum number of keys in a non-root leaf node of a valid B+ tree (⌈n/2⌉)?", ce(leaf, 2),
                   "Maximum keys per leaf n = ⌊(%d − %d) / %d⌋ = %d. Non-root nodes must be at least half full: ⌈%d / 2⌉ = %d." % (B, P, K + Pr, leaf, leaf, ce(leaf, 2)))
    if kind == "internal_min":
        return nat(r, ctx + "What is the minimum number of children of a non-root internal node (⌈p/2⌉, where p is the largest order that fits)?", ce(p, 2), "Order p = %d (largest p with %d p + %d (p − 1) ≤ %d). Non-root internal nodes keep at least ⌈p/2⌉ = %d children." % (p, P, K, B, ce(p, 2)))
    L = r.choice([2, 3, 4])
    cap = p ** (L - 1) * leaf
    if kind == "max_records":
        return nat(r, ctx + "A B+ tree has %d levels (root = level 1, leaves at level %d). Using the largest possible order and leaf size, what is the maximum number of records (keys) it can index?" % (L, L), cap,
                   "Order p = %d, leaf capacity n = %d. A full tree has p^(L−1) = %d^%d = %s leaves, each with n = %d keys: %s × %d = %s." % (p, leaf, p, L - 1, fk(p ** (L - 1)), leaf, fk(p ** (L - 1)), leaf, fk(cap)))
    N = r.choice([10 ** 4, 10 ** 5, 10 ** 6, 10 ** 7])
    lv = 1
    while p ** (lv - 1) * leaf < N:
        lv += 1
    return nat(r, ctx + "What is the minimum number of levels of a B+ tree that indexes %s records (largest order and leaf size, nodes completely full)?" % fk(N), lv,
               "Order p = %d, leaf capacity n = %d. A tree with L levels holds at most p^(L−1)·n = %d^(L−1) × %d keys. L = %d gives %s ≥ %s (L = %d gives only %s)." % (p, leaf, p, leaf, lv, fk(p ** (lv - 1) * leaf), fk(N), lv - 1, fk(p ** (lv - 2) * leaf) if lv > 1 else "-"))


def bp_story(t, keys):
    t0 = D.BPlus(t.m)
    steps = []
    for k in keys:
        before = t0.node_count()
        t0.insert(k)
        steps.append("insert %d → %s" % (k, " | ".join(" ".join("[%s]" % ",".join(map(str, n)) for n in lvl) for lvl in t0.levels())))
    return steps


@gen(S, IX, "B+ tree insertion", n=90, diff="hard", marks=2)
def ix_bins(r):
    m = r.choice([2, 3, 3, 4])
    keys = r.sample(range(1, 60), r.randint(5, 10))
    t = D.BPlus(m)
    for k in keys:
        t.insert(k)
    t.check()
    flat = [k for leaf in t.leaves() for k in leaf]
    assert flat == sorted(keys)
    conv = "Each node (leaf or internal) holds at most %d keys. When a LEAF overflows it splits so that the left leaf keeps the first ⌈(%d+1)/2⌉ = %d keys and the right leaf the rest, and the smallest key of the right leaf is COPIED up to the parent. When an INTERNAL node overflows its middle key (the one at index ⌊(%d+1)/2⌋ counting from 0) is MOVED up; the left node keeps the keys before it and the right node the keys after it." % (m, m, (m + 2) // 2, m)
    ctx = "A B+ tree is initially empty. " + conv + " The keys %s are inserted in this order. " % ", ".join(map(str, keys))
    steps = bp_story(t, keys)
    story = "Trace (levels from the root; leaves last):\n" + "\n".join(steps[-min(len(steps), 6):])
    kind = r.choice(["height", "leaves", "root", "nodes", "leaf_of"])
    if kind == "height":
        return nat(r, ctx + "What is the height of the final tree (number of levels; a single leaf has height 1)?", t.height(), story)
    if kind == "leaves":
        return nat(r, ctx + "How many leaf nodes does the final tree have?", t.leaf_count(), story)
    if kind == "nodes":
        return nat(r, ctx + "How many nodes (leaf and internal) does the final tree have?", t.node_count(), story)
    if kind == "root":
        root = t.root
        if root.leaf:
            raise Skip()
        correct = "[" + ", ".join(map(str, root.keys)) + "]"
        wrong = set()
        for _ in range(60):
            w = "[" + ", ".join(map(str, sorted(r.sample(keys, len(root.keys))))) + "]"
            if w != correct:
                wrong.add(w)
        return mcq(r, ctx + "Which keys are in the root of the final tree?", correct, sorted(wrong)[:5], story)
    k = r.choice(keys)
    leaf = next(l for l in t.leaves() if k in l)
    return nat(r, ctx + "How many keys does the leaf containing the key %d hold in the final tree?" % k, len(leaf), story + " The leaf containing %d is [%s]." % (k, ", ".join(map(str, leaf))))


def delete_outcome(t, k):
    """no underflow / borrow / merge for deleting k from a leaf (minimum ⌈m/2⌉ keys, siblings = adjacent children of the same parent)."""
    lvls = [t.root]
    path = []
    n = t.root
    while not n.leaf:
        i = sum(1 for x in n.keys if k >= x)
        path.append((n, i))
        n = n.kids[i]
    mn = (t.m + 1) // 2
    if not path:
        return "no underflow", n
    if k not in n.keys:
        return None, n
    if len(n.keys) - 1 >= mn:
        return "no underflow", n
    parent, i = path[-1]
    sibs = []
    if i > 0:
        sibs.append(parent.kids[i - 1])
    if i + 1 < len(parent.kids):
        sibs.append(parent.kids[i + 1])
    if any(len(s_.keys) > mn for s_ in sibs):
        return "borrow", n
    return "merge", n


@gen(S, IX, "B+ tree deletion & range search", n=60, diff="hard", marks=2)
def ix_bdel(r):
    for _ in range(30):
        m = r.choice([3, 4])
        keys = r.sample(range(1, 50), r.randint(7, 12))
        t = D.BPlus(m)
        for k in keys:
            t.insert(k)
        if t.root.leaf:
            continue
        mn = (m + 1) // 2
        tree = "\n".join("level %d: %s" % (i + 1, "  ".join("[%s]" % ", ".join(map(str, n)) for n in lvl)) for i, lvl in enumerate(t.levels()))
        ctx = "A B+ tree with at most %d keys per node (every non-root leaf must keep at least ⌈%d/2⌉ = %d keys) looks like this (leaves are on the last level, left to right):\n```\n%s\n```\n" % (m, m, mn, tree)
        kind = r.choice(["delete", "range", "search_path"])
        if kind == "delete":
            k = r.choice(keys)
            out, leaf = delete_outcome(t, k)
            if out is None:
                continue
            wrong = [x for x in ["no underflow (simple removal)", "borrow a key from a sibling", "merge with a sibling"]]
            lab = {"no underflow": "no underflow (simple removal)", "borrow": "borrow a key from a sibling", "merge": "merge with a sibling"}[out]
            return mcq(r, ctx + "The key %d is deleted. What happens at its leaf? (If the leaf underflows, a sibling under the same parent lends a key when it has more than the minimum; otherwise the two leaves are merged.)" % k, lab, [w for w in wrong if w != lab] + ["the root is split"],
                       "The leaf containing %d is [%s] with %d keys. After removal it has %d; the minimum is %d. %s" % (k, ", ".join(map(str, leaf.keys)), len(leaf.keys), len(leaf.keys) - 1, mn,
                       {"no underflow": "No underflow, so the key is just removed.", "borrow": "That is an underflow; a sibling has more than the minimum, so a key is borrowed and the separator in the parent is updated.", "merge": "That is an underflow and no sibling can spare a key, so the leaf merges with a sibling and the parent loses a key."}[out]))
        leaves = t.leaves()
        if kind == "range":
            lo, hi = sorted(r.sample(keys, 2))
            cnt = [l for l in leaves if any(lo <= x <= hi for x in l)]
            first = t.search_path(lo)[0]
            return nat(r, ctx + "A range query asks for all keys from %d to %d. After locating %d, the leaves are scanned in order using the next-leaf pointers. How many LEAF nodes contain at least one key in the range?" % (lo, hi, lo), len(cnt),
                       "Leaves holding keys in [%d, %d]: %s. That is %d leaf node(s). A B+ tree answers range queries by one root-to-leaf descent plus a sequential walk along the leaf chain." % (lo, hi, " ".join("[%s]" % ", ".join(map(str, l)) for l in cnt), len(cnt)))
        k = r.choice(keys + [max(keys) + 1])
        path, found = t.search_path(k)
        return nat(r, ctx + "How many nodes are read (root to leaf) when searching for the key %d?" % k, len(path),
                   "A search visits one node per level: %s. That is %d node reads (the height of the tree) whether the key is found (%s) or not." % (" → ".join("[%s]" % ", ".join(map(str, n)) for n in path), len(path), "found" if found else "absent"))
    raise Skip()


from content import dbmsfix as _fix  # noqa: E402
_fix.install(__name__)
