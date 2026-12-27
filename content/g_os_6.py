"""Operating Systems · Module 6 generators: memory management and virtual memory."""
import math

from content import oslib as O
from content.kit import *

S = "OS"
T_BIND, T_PAG, T_TLB, T_VM, T_PR = ("Address Binding & Contiguous Allocation", "Paging", "TLB, EAT & Segmentation", "Virtual Memory & Demand Paging", "Page Replacement & Thrashing")


def size(n):
    for u, v in (("GB", 2 ** 30), ("MB", 2 ** 20), ("KB", 2 ** 10)):
        if n >= v and n % v == 0:
            return "%d %s" % (n // v, u)
    return "%d B" % n


def fit(holes, procs, how):
    h = list(holes)
    out = []
    for p in procs:
        c = [i for i in range(len(h)) if h[i] >= p]
        if not c:
            out.append(None); continue
        i = c[0] if how == "first" else (min(c, key=lambda k: h[k]) if how == "best" else max(c, key=lambda k: h[k]))
        out.append(i); h[i] -= p
    return out, h


# ================================================================================================ binding
@gen(S, T_BIND, "Address binding", n=60, diff="easy")
def bind_q(r):
    base, limit = r.choice([1000, 1400, 2000, 5000, 14000, 20000]), r.choice([500, 1000, 3000, 4000])
    a = r.randint(0, limit + limit // 2)
    kind = r.choice(["phys", "swap", "trap", "valid"])
    if kind == "phys":
        a = r.randint(0, limit - 1)
        return nat(r, "A relocation register holds %d and the limit register holds %d. What is the physical address for logical address %d?" % (base, limit, a), base + a, "The address %d is below the limit, so physical = base + logical = %d + %d = %d." % (a, base, a, base + a))
    if kind == "valid":
        lim_ok = a < limit
        return mcq(r, "A relocation register holds %d and the limit register holds %d. What happens for logical address %d?" % (base, limit, a), ("Physical address %d" % (base + a)) if lim_ok else "Trap (addressing error)",
                   [("Trap (addressing error)" if lim_ok else "Physical address %d" % (base + a)), "Physical address %d" % a, "Physical address %d" % (base + limit)],
                   "The logical address is %s the limit %d, so it is %s." % ("below" if lim_ok else "not below", limit, "translated as base + address = %d" % (base + a) if lim_ok else "rejected with a trap"))
    if kind == "trap":
        k = r.randint(2, 6)
        return nat(r, "The limit register is %d. How many of the logical addresses %s cause an addressing trap?" % (limit, sorted([r.randint(0, 2 * limit) for _ in range(k)]) if False else [limit - 1, limit, limit + 1, 0][:k]), len([x for x in [limit - 1, limit, limit + 1, 0][:k] if x >= limit]),
                   "A logical address traps when it is at least the limit %d." % limit)
    mb, rate = r.choice([20, 50, 100, 200, 400]), r.choice([20, 50, 100, 200])
    lat = r.choice([4, 8, 10])
    t = 2 * (mb / rate * 1000 + lat)
    return nat(r, "A %d MB process is swapped out and another %d MB process is swapped in. The transfer rate is %d MB/s and each transfer has a latency of %d ms. What is the total swap time in ms?" % (mb, mb, rate, lat), t,
               "One transfer: %d/%d s = %s ms plus %d ms latency = %s ms. Two transfers: %s ms." % (mb, rate, fmt(mb / rate * 1000), lat, fmt(mb / rate * 1000 + lat), fmt(t)), tol=0.01)


# ================================================================================================ fits
@gen(S, T_BIND, "Contiguous allocation", n=90, diff="medium")
def fit_q(r):
    holes = [r.choice([50, 100, 150, 200, 250, 300, 350, 400, 500, 600]) for _ in range(r.randint(4, 6))]
    procs = [r.choice([40, 60, 90, 110, 130, 180, 210, 240, 280, 330, 410]) for _ in range(r.randint(3, 4))]
    how = r.choice(["first", "best", "worst"])
    idx, rem = fit(holes, procs, how)
    kind = r.choice(["unplaced", "hole", "left"])
    names = {"first": "first fit", "best": "best fit", "worst": "worst fit"}
    base = "Memory holes in address order (KB): %s. Processes arrive in this order (KB): %s. Use %s; leftover space remains a hole." % (holes, procs, names[how])
    unplaced = [p for p, i in zip(procs, idx) if i is None]
    if kind == "unplaced":
        return nat(r, base + " How many processes cannot be placed?", len(unplaced), "%s places them in holes %s (blank = cannot be placed): %d are not placed." % (names[how].capitalize(), ["hole %d" % (i + 1) if i is not None else "none" for i in idx], len(unplaced)))
    if kind == "left":
        return nat(r, base + " What is the total memory (KB) left in the holes at the end?", sum(rem), "Total free = %d − the sum of placed processes = %d KB." % (sum(holes), sum(rem)))
    k = r.randrange(len(procs))
    if idx[k] is None:
        raise Skip()
    return nat(r, base + " In which hole (numbered 1, 2, … in address order) is process number %d (%d KB) placed?" % (k + 1, procs[k]), idx[k] + 1, "%s gives hole %d for the %d KB request." % (names[how].capitalize(), idx[k] + 1, procs[k]))


# ================================================================================================ fragmentation
@gen(S, T_BIND, "Fragmentation", n=60, diff="medium")
def frag_q(r):
    kind = r.choice(["pages", "buddy", "ext", "avg"])
    if kind == "pages":
        p = r.choice([512, 1024, 2048, 4096])
        s = r.randint(5000, 80000)
        pg = math.ceil(s / p)
        return nat(r, "A process of %d bytes is loaded into a paged system with %d-byte pages. How many bytes are wasted by internal fragmentation in its last page?" % (s, p), pg * p - s, "⌈%d/%d⌉ = %d pages = %d bytes; waste = %d − %d = %d." % (s, p, pg, pg * p, pg * p, s, pg * p - s))
    if kind == "buddy":
        req = r.randint(20, 900)
        blk = 2 ** math.ceil(math.log2(req))
        return nat(r, "A buddy allocator serves a request of %d KB. How many KB are wasted by internal fragmentation?" % req, blk - req, "The block is rounded up to the next power of two, %d KB; waste = %d − %d = %d KB." % (blk, blk, req, blk - req))
    if kind == "ext":
        holes = [r.randint(5, 40) for _ in range(r.randint(3, 5))]
        need = r.randint(max(holes) + 1, sum(holes))
        return mcq(r, "Free holes are %s KB. A request of %d KB arrives. Which is true?" % (holes, need), "It fails now but succeeds after compaction", ["It succeeds immediately", "It fails even after compaction", "It succeeds only with first fit"],
                   "No single hole reaches %d KB (largest %d), but the total free memory is %d KB ≥ %d, so compaction would create a large enough hole." % (need, max(holes), sum(holes), need))
    n = r.choice([10, 20, 30, 40, 60, 100])
    p = r.choice([1024, 2048, 4096, 8192])
    return nat(r, "A system runs %d processes with random sizes under paging with %d-byte pages. About how many bytes are lost in total to internal fragmentation on average (half a page per process)?" % (n, p), n * p // 2, "Average waste per process is p/2 = %d bytes; × %d = %d bytes." % (p // 2, n, n * p // 2))


# ================================================================================================ paging
@gen(S, T_PAG, "Paging arithmetic", n=90, diff="medium")
def page_q(r):
    pbits = r.choice([10, 11, 12, 13, 14])
    ps = 2 ** pbits
    vbits = r.choice([20, 24, 28, 32])
    phys = r.choice([22, 24, 26, 28, 30])
    ent = r.choice([2, 4, 8])
    kind = r.choice(["pagebits", "pt", "frames", "translate", "pages"])
    if kind == "pagebits":
        return nat(r, "A system has %d-bit logical addresses and %s pages. How many bits form the page number?" % (vbits, size(ps)), vbits - pbits, "Offset = log₂(%d) = %d bits; page number = %d − %d = %d bits." % (ps, pbits, vbits, pbits, vbits - pbits))
    if kind == "pages":
        return nat(r, "A logical address space of %s uses %s pages. How many pages does the address space have?" % (size(2 ** vbits), size(ps)), 2 ** (vbits - pbits), "Number of pages = address-space size / page size = %s / %s = 2^%d = %d." % (size(2 ** vbits), size(ps), vbits - pbits, 2 ** (vbits - pbits)))
    if kind == "frames":
        return nat(r, "Physical memory is %s and the page size is %s. How many bits does a frame number need?" % (size(2 ** phys), size(ps)), phys - pbits, "Frames = 2^%d / 2^%d = 2^%d, so %d bits." % (phys, pbits, phys - pbits, phys - pbits))
    if kind == "pt":
        t = 2 ** (vbits - pbits) * ent
        return nat(r, "A process has a %d-bit logical address space, the page size is %s and each page-table entry takes %d bytes. What is the size of a single-level page table in KB?" % (vbits, size(ps), ent), t / 1024, "Entries = 2^%d; size = 2^%d × %d = %d bytes = %s KB." % (vbits - pbits, vbits - pbits, ent, t, fmt(t / 1024)), tol=0.01)
    f = r.randrange(2 ** min(8, phys - pbits))
    pg = r.randrange(2 ** min(6, vbits - pbits))
    d = r.randrange(ps)
    la = pg * ps + d
    return nat(r, "The page size is %d bytes. Logical page %d is mapped to frame %d. What is the physical address of logical address %d?" % (ps, pg, f, la), f * ps + d, "Page = ⌊%d/%d⌋ = %d, offset = %d; physical = %d × %d + %d = %d." % (la, ps, pg, d, f, ps, d, f * ps + d))


@gen(S, T_PAG, "Multilevel paging", n=70, diff="hard", marks=2)
def multi_q(r):
    pbits = r.choice([12, 13, 14, 16])
    ps = 2 ** pbits
    e = r.choice([4, 8])
    vb = r.choice([32, 36, 40, 44, 46, 48, 52, 57, 64])
    idx = int(math.log2(ps // e))
    pn = vb - pbits
    levels = math.ceil(pn / idx)
    kind = r.choice(["levels", "access", "idx", "flat"])
    base = "A system has %d-bit virtual addresses, %s pages and %d-byte page-table entries. Every page table occupies exactly one page." % (vb, size(ps), e)
    if kind == "levels":
        return nat(r, base + " What is the minimum number of page-table levels required?", levels, "Offset %d bits; page number %d bits; each level indexes log₂(%d/%d) = %d bits; ⌈%d/%d⌉ = %d levels." % (pbits, pn, ps, e, idx, pn, idx, levels))
    if kind == "idx":
        return nat(r, base + " How many index bits does each full level of the page table use?", idx, "A table page holds %d/%d = %d entries = 2^%d, so %d index bits." % (ps, e, ps // e, idx, idx))
    if kind == "access":
        return nat(r, base + " With no TLB, how many memory accesses does one data reference need using the minimum number of levels?", levels + 1, "%d table lookups plus the data access: %d." % (levels, levels + 1))
    if vb > 48:
        raise Skip()
    t = 2 ** pn * e
    return nat(r, base + " What is the size in GB of a single-level (flat) page table for this address space?" if t >= 2 ** 30 else base + " What is the size in MB of a single-level (flat) page table?", t / 2 ** 30 if t >= 2 ** 30 else t / 2 ** 20, "Entries 2^%d × %d bytes = %d bytes." % (pn, e, t), tol=0.01)


@gen(S, T_PAG, "Page table structures", n=40, diff="medium")
def inv_q(r):
    ph = r.choice([2 ** 28, 2 ** 30, 2 ** 32, 2 ** 34])
    ps = r.choice([2 ** 12, 2 ** 13, 2 ** 14])
    e = r.choice([4, 8])
    frames = ph // ps
    kind = r.choice(["entries", "size"])
    if kind == "entries":
        return nat(r, "A system with %s of physical memory and %s pages uses an inverted page table. How many entries does the table have?" % (size(ph), size(ps)), frames, "One entry per frame: %s / %s = %d." % (size(ph), size(ps), frames))
    t = frames * e
    return nat(r, "A system with %s of physical memory and %s pages uses an inverted page table with %d-byte entries. What is its size in KB?" % (size(ph), size(ps), e), t / 1024, "%d frames × %d bytes = %d bytes = %s KB." % (frames, e, t, fmt(t / 1024)), tol=0.01)


# ================================================================================================ TLB
@gen(S, T_TLB, "TLB & EAT", n=90, diff="medium")
def tlb_q(r):
    t = r.choice([0, 5, 10, 20])
    m = r.choice([50, 80, 100, 120, 200])
    h = r.choice([0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 0.98])
    lv = r.choice([1, 1, 2, 3])
    kind = r.choice(["eat", "hit", "reach", "levels"])
    if kind == "reach":
        n, p = r.choice([32, 64, 128, 256, 512]), r.choice([4, 8, 16])
        return nat(r, "A TLB has %d entries and the page size is %d KB. What is the TLB reach in KB?" % (n, p), n * p, "Reach = entries × page size = %d × %d = %d KB." % (n, p, n * p))
    if kind == "hit":
        target = round(h * (t + m) + (1 - h) * (t + (lv + 1) * m), 4)
        return nat(r, "TLB lookup time is %d ns, memory access time is %d ns, and the page table has %d level(s). The effective access time is %s ns. What is the TLB hit ratio (as a fraction, up to 2 decimals)?" % (t, m, lv, fmt(target)), h,
                   "EAT = h(t + m) + (1 − h)(t + %d·m + m). Solving %s = h × %d + (1 − h) × %d gives h = %s." % (lv, fmt(target), t + m, t + (lv + 1) * m, fmt(h)), tol=0.01)
    if kind == "levels":
        return nat(r, "With no TLB, a system uses a %d-level page table and memory access time %d ns. What is the effective time (ns) for one reference?" % (lv, m), (lv + 1) * m, "%d table accesses plus one data access = %d × %d = %d ns." % (lv, lv + 1, m, (lv + 1) * m))
    eat = h * (t + m) + (1 - h) * (t + (lv + 1) * m)
    return nat(r, "TLB lookup takes %d ns, memory access %d ns, the TLB hit ratio is %s and the page table has %d level(s). What is the effective access time in ns? (up to 2 decimals)" % (t, m, fmt(h), lv), round(eat, 2),
               "Hit: %d + %d = %d ns. Miss: %d + %d × %d + %d = %d ns. EAT = %s × %d + %s × %d = %s ns." % (t, m, t + m, t, lv, m, m, t + (lv + 1) * m, fmt(h), t + m, fmt(round(1 - h, 4)), t + (lv + 1) * m, fmt(round(eat, 2))), tol=0.01)


# ================================================================================================ segmentation
@gen(S, T_TLB, "Segmentation", n=70, diff="medium")
def seg_q(r):
    n = 5
    bases = r.sample(range(1000, 9000, 100), n)
    limits = [r.choice([200, 300, 400, 600, 800, 1000]) for _ in range(n)]
    s = r.randrange(n)
    d = r.randint(0, limits[s] + 200)
    tab = "\n".join("seg%d  base %d  limit %d" % (i, bases[i], limits[i]) for i in range(n))
    ok = d < limits[s]
    text = "A segment table is:\n```\n%s\n```\nWhat is the physical address for the logical address (segment %d, offset %d)? Answer 0 if the reference causes a trap." % (tab, s, d)
    return nat(r, text, bases[s] + d if ok else 0, "Offset %d is %s the limit %d, so %s." % (d, "below" if ok else "not below", limits[s], "physical = %d + %d = %d" % (bases[s], d, bases[s] + d) if ok else "the hardware traps (answer 0)"))


@gen(S, T_TLB, "Segmentation", n=25, diff="easy")
def seg_concepts(r):
    items = [("Which memory-management scheme suffers from external fragmentation but not internal fragmentation?", "Segmentation", ["Paging", "Fixed partitions", "Segmentation with paging"], "Variable-sized segments leave holes; paging has internal waste."),
             ("In segmentation with paging (no TLB), how many memory accesses does one data reference need?", "3", ["1", "2", "4"], "Segment table, page table, then the data."),
             ("A segmented address (s, d) is valid if", "d < limit[s]", ["d > limit[s]", "s < d", "base[s] < d"], "The offset must be within the segment."),
             ("Which scheme makes sharing and protection of logical units easiest?", "Segmentation", ["Paging", "Fixed partitions", "Swapping"], "A segment is a logical unit with its own protection.")]
    q, a, w, e = r.choice(items)
    return mcq(r, q, a, w, e)


# ================================================================================================ virtual memory
@gen(S, T_VM, "Virtual memory concepts", n=60, diff="medium")
def vm_q(r):
    kind = r.choice(["array", "matrix", "vbits", "pure"])
    if kind == "array":
        ps = r.choice([512, 1024, 2048, 4096])
        n = r.randint(3, 50) * 1000
        return nat(r, "An array of %d bytes, aligned to a page boundary, is read sequentially under pure demand paging with %d-byte pages. How many page faults occur for the array?" % (n, ps), math.ceil(n / ps), "⌈%d/%d⌉ = %d pages are touched, one fault each." % (n, ps, math.ceil(n / ps)))
    if kind == "matrix":
        n = r.choice([64, 128, 256])
        rowwise = r.random() < 0.5
        return nat(r, "A %d × %d matrix is stored row by row and each row occupies exactly one page. The program has only one frame available for the matrix. How many page faults occur when it is traversed %s?" % (n, n, "row by row" if rowwise else "column by column"), n if rowwise else n * n,
                   "Row by row each row's page faults once: %d. Column by column every access lands in a different page than the previous one: %d × %d = %d." % (n, n, n, n * n) if not rowwise else "Row by row each row is one page, so %d faults." % n)
    if kind == "vbits":
        b = r.choice([16, 24, 32, 36, 48])
        return nat(r, "A processor generates %d-bit virtual addresses. What is the size of the virtual address space in KB (independent of RAM)?" % b, 2 ** b / 1024, "The virtual address space has 2^%d bytes = %s KB, set by the address width and not by the amount of RAM." % (b, fmt(2 ** b // 1024)), tol=0.01)
    return mcq(r, "In pure demand paging a process starts execution with", "no pages in memory", ["all pages in memory", "only its code in memory", "half its pages in memory"], "Pure demand paging brings pages only when they are referenced, so the first instruction faults.")


@gen(S, T_VM, "Page-fault EAT", n=80, diff="medium")
def pf_q(r):
    ma = r.choice([100, 150, 200, 250])
    S_ms = r.choice([5, 8, 10, 12, 20])
    p = r.choice([1e-3, 1e-4, 2e-4, 5e-5, 1e-5])
    kind = r.choice(["eat", "dirty", "maxp", "slow"])
    if kind == "eat":
        e = (1 - p) * ma + p * S_ms * 1e6
        return nat(r, "Memory access time is %d ns, the page-fault service time is %d ms and the page-fault rate is %g. What is the effective access time in ns? (up to 2 decimals)" % (ma, S_ms, p), round(e, 2), "EAT = (1 − p)·ma + p·S = %s × %d + %g × %d,000,000 = %s ns." % (fmt(1 - p), ma, p, S_ms, fmt(round(e, 2))), tol=0.5)
    if kind == "dirty":
        rd, wr, d = r.choice([6, 8, 10]), r.choice([6, 8, 10]), r.choice([0.2, 0.3, 0.4, 0.5])
        return nat(r, "A page-fault read takes %d ms. A fraction %s of replaced pages are dirty and need a write of %d ms before the read. What is the average fault service time in ms? (up to 2 decimals)" % (rd, fmt(d), wr), round(rd + d * wr, 2), "Average service time = read + dirty fraction × write: S = %d + %s × %d = %s ms." % (rd, fmt(d), wr, fmt(round(rd + d * wr, 2))), tol=0.01)
    if kind == "slow":
        e = (1 - p) * ma + p * S_ms * 1e6
        return nat(r, "Memory access time is %d ns and the page-fault service time is %d ms with fault rate %g. By what factor (EAT / ma, up to 1 decimal) is memory slowed down?" % (ma, S_ms, p), round(e / ma, 1), "EAT = %s ns; slowdown = %s / %d = %s." % (fmt(round(e, 2)), fmt(round(e, 2)), ma, fmt(round(e / ma, 1))), tol=0.1)
    pct = r.choice([5, 10, 20, 25])
    pmax = (ma * pct / 100) / (S_ms * 1e6 - ma)
    return nat(r, "Memory access time is %d ns and a page fault takes %d ms. What is the maximum fault rate (in units of 10⁻⁶, up to 2 decimals) for which the slowdown is at most %d%%?" % (ma, S_ms, pct), round(pmax * 1e6, 2),
               "ma + p(S − ma) ≤ %s·ma → p ≤ %s/(%d,000,000 − %d) ≈ %s × 10⁻⁶." % (fmt(1 + pct / 100), fmt(ma * pct / 100), S_ms, ma, fmt(round(pmax * 1e6, 2))), tol=0.02)


@gen(S, T_VM, "COW & frames", n=50, diff="medium")
def cow_q(r):
    kind = r.choice(["prop", "equal", "cow", "exec"])
    if kind == "prop":
        a, b = r.sample(range(8, 200), 2)
        m = r.choice([40, 62, 100, 128])
        return nat(r, "%d frames are shared between two processes of %d and %d pages by proportional allocation (rounded down). How many frames does the process of %d pages get?" % (m, a, b, a), a * m // (a + b), "Share = %d/(%d + %d) × %d = %s, rounded down = %d." % (a, a, b, m, fmt(round(a * m / (a + b), 2)), a * m // (a + b)))
    if kind == "equal":
        n, m = r.randint(3, 9), r.randint(40, 200)
        return nat(r, "%d frames are shared equally among %d processes. How many frames does each get (rounded down)?" % (m, n), m // n, "%d / %d = %d (rounded down)." % (m, n, m // n))
    if kind == "cow":
        c, p = r.randint(1, 12), r.randint(0, 8)
        return nat(r, "A process forks using copy-on-write. Afterwards the child writes to %d distinct shared pages and the parent writes to %d other distinct shared pages. How many new frames are allocated?" % (c, p), c + p, "Each first write to a shared page needs one new frame: %d + %d = %d." % (c, p, c + p))
    n = r.randint(20, 400)
    return nat(r, "A process with %d pages forks and the child immediately calls exec. With copy-on-write, how many pages are copied?" % n, 0, "The child never writes to the shared pages before exec replaces its image, so nothing is copied.")


# ================================================================================================ page replacement
@gen(S, T_PR, "Page replacement", n=120, diff="hard", marks=2)
def pr_q(r):
    pages = r.randint(4, 7)
    n = r.randint(12, 18)
    ref = O.refstring(r, n, pages)
    k = r.choice([3, 3, 4])
    alg = r.choice(["FIFO", "LRU", "OPT"])
    f = {"FIFO": O.fifo, "LRU": O.lru, "OPT": O.opt}[alg](ref, k)
    what = r.choice(["faults", "hits", "rate"])
    text = "A process references pages in this order: %s. It has %d frames, initially empty, and uses %s replacement." % (" ".join(map(str, ref)), k, alg)
    if what == "faults":
        return nat(r, text + " How many page faults occur?", f, "Simulating %s with %d frames over the %d references gives %d faults (the first %d distinct pages are compulsory faults)." % (alg, k, n, f, min(k, len(set(ref)))))
    if what == "hits":
        return nat(r, text + " How many references are hits?", n - f, "Faults = %d out of %d references, so hits = %d." % (f, n, n - f))
    return nat(r, text + " What is the page-fault rate? (up to 2 decimals)", round(f / n, 2), "%d faults / %d references = %s." % (f, n, fmt(round(f / n, 2))), tol=0.01)


@gen(S, T_PR, "Page replacement", n=50, diff="medium")
def pr_compare(r):
    ref = O.refstring(r, r.randint(14, 20), r.randint(5, 7))
    k = r.choice([3, 4])
    a = r.choice([("FIFO", "LRU", O.fifo, O.lru), ("FIFO", "OPT", O.fifo, O.opt), ("LRU", "OPT", O.lru, O.opt)])
    d = abs(a[2](ref, k) - a[3](ref, k))
    return nat(r, "For the reference string %s with %d frames, by how many does the number of faults under %s differ from that under %s (absolute difference)?" % (" ".join(map(str, ref)), k, a[0], a[1]), d, "%s: %d faults, %s: %d faults; difference %d." % (a[0], a[2](ref, k), a[1], a[3](ref, k), d))


@gen(S, T_PR, "Belady & stack algorithms", n=60, diff="hard", marks=2)
def belady_q(r):
    kind = r.choice(["cmp", "min", "cyc", "anom"])
    if kind == "anom":
        return mcq(r, "Which page-replacement algorithm can show Belady's anomaly?", "FIFO", ["LRU", "OPT", "None of them"], "LRU and OPT are stack algorithms, so more frames never mean more faults; FIFO is not.")
    if kind == "min":
        ref = O.refstring(r, r.randint(10, 18), r.randint(4, 7))
        return nat(r, "A reference string is %s. With enough frames that no page is ever evicted, how many page faults occur?" % " ".join(map(str, ref)), len(set(ref)), "Only first references fault: the number of distinct pages = %d." % len(set(ref)))
    if kind == "cyc":
        d, rep = r.randint(4, 6), r.randint(2, 4)
        k = d - 1
        ref = list(range(1, d + 1)) * rep
        alg = r.choice(["LRU", "FIFO"])
        f = O.lru(ref, k) if alg == "LRU" else O.fifo(ref, k)
        return nat(r, "The reference string is the cycle %s repeated %d times (%d references) with %d frames under %s. How many page faults occur?" % (" ".join(map(str, range(1, d + 1))), rep, len(ref), k, alg), f, "With one frame fewer than the cycle length, %s always evicts the page needed next, so every reference faults: %d." % (alg, f))
    ref = O.refstring(r, r.randint(14, 20), 6)
    k = r.choice([3, 4])
    alg = r.choice(["MRU", "LFU", "Clock"])
    f = {"MRU": O.mru, "LFU": O.lfu, "Clock": O.clock}[alg](ref, k)
    note = {"MRU": "evicts the most recently used page", "LFU": "evicts the page with the smallest use count (ties: oldest loaded)", "Clock": "uses reference bits with a hand (bit set on load and on hit)"}[alg]
    return nat(r, "Reference string: %s. With %d frames, how many faults does %s replacement incur? (%s %s.)" % (" ".join(map(str, ref)), k, alg, alg, note), f, "Simulating %s over the string gives %d faults." % (alg, f))


@gen(S, T_PR, "Clock algorithm", n=40, diff="hard", marks=2)
def clock_q(r):
    ref = O.refstring(r, r.randint(12, 18), r.randint(5, 6))
    k = 3
    return nat(r, "Reference string: %s. A clock (second-chance) algorithm with %d frames sets the reference bit on load and on every hit; on a fault the hand clears bits until it finds a 0, replaces that page, and moves on. How many faults occur?" % (" ".join(map(str, ref)), k), O.clock(ref, k),
               "Simulating the clock hand over the %d references gives %d faults." % (len(ref), O.clock(ref, k)))


@gen(S, T_PR, "Clock algorithm", n=25, diff="easy")
def nru_q(r):
    classes = {"(0,0)": 0, "(0,1)": 1, "(1,0)": 2, "(1,1)": 3}
    cand = r.sample(list(classes), r.randint(2, 4))
    best = min(cand, key=lambda c: classes[c])
    return mcq(r, "Under enhanced second chance, resident pages have (reference, modify) bits %s. Which is replaced first?" % ", ".join(cand), best, [c for c in classes if c != best],
               "Classes in order of preference: (0,0), (0,1), (1,0), (1,1). Among the pages present, %s is the best victim." % best)


@gen(S, T_PR, "Thrashing & working set", n=60, diff="medium")
def ws_q(r):
    pages = r.randint(4, 7)
    ref = O.refstring(r, r.randint(10, 16), pages)
    d = r.randint(3, 6)
    t = r.randint(d, len(ref))
    kind = r.choice(["wss", "demand", "pff"])
    if kind == "wss":
        return nat(r, "A process references pages: %s. Using a working-set window Δ = %d references, what is the working-set size at time t = %d (counting the %dth reference)?" % (" ".join(map(str, ref)), d, t, t), O.ws_size(ref, t, d),
                   "The last %d references up to t = %d are %s; distinct pages = %d." % (d, t, " ".join(map(str, ref[t - d:t])), O.ws_size(ref, t, d)))
    if kind == "demand":
        ws = [r.randint(6, 30) for _ in range(r.randint(3, 4))]
        m = r.randint(sum(ws) - 10, sum(ws) + 10)
        thr = sum(ws) > m
        return mcq(r, "Processes have working-set sizes %s and %d frames are available. What should the OS do under the working-set model?" % (ws, m), "Suspend a process" if thr else "It may admit another process", ["It may admit another process" if thr else "Suspend a process", "Increase the quantum", "Nothing: thrashing is certain"],
                   "D = ΣWSS = %d %s m = %d, so %s." % (sum(ws), ">" if thr else "≤", m, "demand exceeds memory: suspend a process" if thr else "demand fits: there is room for more"))
    return mcq(r, "In the page-fault-frequency scheme a process's fault rate is below the lower bound. What does the OS do?", "Takes a frame away from the process", ["Gives the process another frame", "Suspends the process", "Doubles the quantum"], "A very low fault rate means the process has more frames than it needs.")
