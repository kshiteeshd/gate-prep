"""Databases · Modules 11, 13, 14: generators for the new sub-chapters."""
import math

from content import qplib as Q
from content.dbmsbank import facts
from content.g_db6 import log_str, make_log
from content.kit import *
from content import dbmslib as D

S = "DBMS"

# ================================================================================ Module 11
facts(S, "Recovery Fundamentals", "Failures & storage", "failures and storage in recovery",
      [("A system crash loses the contents of volatile memory but not the disk", "fail-stop assumption"),
       ("A disk failure destroys disk contents and is handled by restoring a backup", "logs alone cannot rebuild lost data"),
       ("A transaction failure is repaired by rolling back that transaction", "its updates are undone"),
       ("Stable storage is simulated with several independent non-volatile copies", "one copy is always intact"),
       ("Main memory is volatile storage", "it is lost on a crash"),
       ("Recovery must give atomicity and durability", "committed effects survive; uncommitted ones vanish"),
       ("The log is kept on stable storage", "it must survive every failure"),
       ("A deadlock victim is an example of a transaction failure", "the system aborts it")],
      [("A system crash destroys the data on disk", "disk contents survive a crash; a disk failure destroys them"),
       ("Stable storage is a special kind of hard disk", "it is a protocol using several copies"),
       ("A transaction failure requires restoring a backup", "rollback of that transaction suffices"),
       ("Non-volatile storage never fails", "disks can fail; hence stable storage"),
       ("Recovery from a power cut needs the tape archive", "the log and the disk suffice"),
       ("Volatile storage survives a crash", "it loses its contents"),
       ("A divide-by-zero in a program is a system crash", "it is a transaction failure")])


@gen(S, "Database Modification", "Deferred & immediate modification", n=70, diff="medium", marks=2)
def rc_modes(r):
    for _ in range(40):
        log, vals = make_log(r, nt=r.choice([3, 4]), with_cp=False)
        started = [x[1] for x in log if x[0] == "start"]
        committed = [x[1] for x in log if x[0] == "commit"]
        uncommitted = [t for t in started if t not in committed]
        if not committed or not uncommitted:
            continue
        mode = r.choice(["deferred", "immediate"])
        updated_by = {t: sum(1 for x in log if x[0] == "update" and x[1] == t) for t in started}
        ctx = "The log of a database system at the time of a crash is:\n%s\n" % "\n".join(log_str(log))
        if mode == "deferred":
            kind = r.choice(["redo", "undo", "writes"])
            ctx = "Deferred modification is used (the database is written only after commit). " + ctx
            if kind == "redo":
                return nat(r, ctx + "How many transactions must be redone?", len(committed), "Deferred modification redoes every transaction that has a commit record: %s. That is %d." % (", ".join(committed), len(committed)))
            if kind == "undo":
                return nat(r, ctx + "How many transactions must be undone?", 0, "Under deferred modification an uncommitted transaction never wrote to the database, so nothing is undone; they are simply ignored.")
            n = sum(updated_by[t] for t in committed)
            return nat(r, ctx + "How many update operations are replayed (redone) in total?", n, "Only committed transactions are redone: %s. Their updates number %d." % (", ".join("%s has %d" % (t, updated_by[t]) for t in committed), n))
        kind = r.choice(["redo", "undo", "both"])
        ctx = "Immediate modification is used (updates may reach the database before commit). " + ctx
        if kind == "redo":
            return nat(r, ctx + "How many transactions must be redone?", len(committed), "Committed transactions are redone: %s." % ", ".join(committed))
        if kind == "undo":
            return nat(r, ctx + "How many transactions must be undone?", len(uncommitted), "Transactions with a start but no commit are undone: %s." % ", ".join(uncommitted))
        return mcq(r, ctx + "Which transactions are redone and which are undone?", "Redo: %s; undo: %s" % (", ".join(committed), ", ".join(uncommitted)),
                   ["Redo: %s; undo: %s" % (", ".join(uncommitted), ", ".join(committed)), "Redo: all; undo: none", "Redo: none; undo: all"],
                   "Committed transactions (%s) are redone and uncommitted ones (%s) are undone." % (", ".join(committed), ", ".join(uncommitted)))
    raise Skip()


facts(S, "Database Modification", "Deferred & immediate modification", "deferred and immediate modification",
      [("Deferred modification needs only redo", "uncommitted transactions never changed the database"),
       ("Immediate modification needs both undo and redo", "uncommitted updates may be on disk"),
       ("In deferred modification the log holds only the new values", "no undo is needed"),
       ("In immediate modification the log holds old and new values", "old values are needed to undo"),
       ("Recovery operations must be idempotent", "recovery may be restarted after another crash"),
       ("In both schemes the log record is written before the data", "write-ahead logging"),
       ("In immediate modification the undo pass processes the log backwards", "the newest update is undone first")],
      [("Deferred modification needs undo", "it does not; nothing uncommitted is on disk"),
       ("In immediate modification the database is written only after commit", "that is deferred modification"),
       ("Immediate modification needs no log", "the log is essential to undo"),
       ("Redo is applied to uncommitted transactions", "redo applies to committed ones"),
       ("Undo is performed in forward log order", "undo goes backwards"),
       ("An aborted transaction under deferred modification must be undone on disk", "it never wrote to the database")])


@gen(S, "Recovery Techniques", "Buffer management", n=50, diff="medium")
def buffer_q(r):
    steal, force = r.choice([True, False]), r.choice([True, False])
    name = ("steal" if steal else "no-steal") + ", " + ("force" if force else "no-force")
    kind = r.choice(["undo", "redo", "name"])
    if kind == "undo":
        return mcq(r, "A buffer manager uses the policy %s. Is UNDO needed during restart recovery?" % name, "Yes" if steal else "No", ["No" if steal else "Yes", "Only for committed transactions", "Only after a disk failure"],
                   "Undo is needed exactly when uncommitted pages may reach disk, which is the steal policy. Here the policy is %s, so undo is %s." % (name, "needed" if steal else "not needed"))
    if kind == "redo":
        return mcq(r, "A buffer manager uses the policy %s. Is REDO needed during restart recovery?" % name, "Yes" if not force else "No", ["No" if not force else "Yes", "Only for uncommitted transactions", "Only after a disk failure"],
                   "Redo is needed exactly when committed pages may still be only in memory, which is the no-force policy. Here the policy is %s, so redo is %s." % (name, "needed" if not force else "not needed"))
    u, d = "undo" if steal else "no undo", "redo" if not force else "no redo"
    return mcq(r, "Restart recovery needs %s and %s. Which buffer policy is this?" % (u, d), name, [x for x in ["steal, force", "steal, no-force", "no-steal, force", "no-steal, no-force"] if x != name],
               "Undo is needed iff pages can be stolen and redo iff the pages are not forced at commit, so the policy is %s." % name)


facts(S, "Recovery Techniques", "Buffer management", "buffer management and recovery",
      [("Steal means an uncommitted page may be written to disk", "so undo is needed"),
       ("No-force means committed pages need not be written at commit", "so redo is needed"),
       ("Steal/no-force gives the best performance", "it needs both undo and redo"),
       ("The WAL rule puts the log record on stable storage before the data page", "so an update can be undone"),
       ("A pinned page cannot be written out of the buffer", "it is in use"),
       ("A dirty page has been modified since it was read from disk", "it must be written back eventually"),
       ("No-steal, force needs neither undo nor redo", "the disk always holds exactly the committed state")],
      [("Force means pages are never written at commit", "force writes them at commit"),
       ("No-steal implies redo is needed", "no-steal removes undo; no-force needs redo"),
       ("WAL writes the data page before its log record", "the log must come first"),
       ("A dirty page equals a pinned page", "dirty = modified; pinned = in use"),
       ("Steal/no-force needs no log", "it relies on the log for both undo and redo")])

# ================================================================================ Module 13
facts(S, "Query Processing", "Query processing steps", "query processing",
      [("The parser checks syntax and relation names against the data dictionary", "it builds a parse tree"),
       ("The optimiser chooses among equivalent evaluation plans using cost estimates", "it uses catalogue statistics"),
       ("A query evaluation plan is an algebra expression annotated with algorithms", "each operator has a method"),
       ("Disk block transfers usually dominate the cost of a plan", "disks are much slower than the CPU"),
       ("Pipelining passes result tuples to the next operator without writing them to disk", "no intermediate files"),
       ("The same SQL query can have many different evaluation plans", "operations and algorithms vary"),
       ("The catalogue stores statistics such as the number of tuples and distinct values", "the optimiser needs them")],
      [("The optimiser executes the query", "the evaluation engine executes it"),
       ("Optimisation always finds the truly cheapest plan", "it uses estimates that may be wrong"),
       ("Parsing chooses the join algorithm", "the optimiser does"),
       ("CPU time always dominates query cost", "disk transfers usually dominate"),
       ("Pipelining requires writing every intermediate result to disk", "that is materialisation"),
       ("A query has exactly one possible plan", "many equivalent plans exist")])


@gen(S, "Query Cost Estimation", "Cost estimation", n=60, diff="medium", marks=2)
def cost_est(r):
    kind = r.choice(["blocks", "sel", "join", "bf", "conj"])
    if kind == "bf":
        B, s = r.choice([(1024, 64), (4096, 100), (4000, 120), (2048, 96), (8192, 200)])
        return nat(r, "The block size is %d bytes and a tuple is %d bytes. What is the blocking factor?" % (B, s), B // s, "The blocking factor is the number of whole tuples per block: bf = ⌊%d / %d⌋ = %d." % (B, s, B // s))
    if kind == "blocks":
        B, s = r.choice([(4000, 100), (2000, 50), (4096, 128), (1000, 40)])
        n = r.choice([5000, 12000, 30000, 100000, 64000])
        bf = B // s
        return nat(r, "A relation has %d tuples of %d bytes each and blocks are %d bytes (tuples do not span blocks). How many blocks does it occupy?" % (n, s, B), Q.cdiv(n, bf), "bf = ⌊%d / %d⌋ = %d, so b = ⌈%d / %d⌉ = %d." % (B, s, bf, n, bf, Q.cdiv(n, bf)))
    if kind == "sel":
        n, v = r.choice([(6000, 40), (10000, 50), (20000, 400), (9000, 30), (50000, 250)])
        return nat(r, "r has %d tuples and the attribute A has %d distinct values (uniform). What is the estimated size of σ_{A = c}(r)?" % (n, v), n // v, "Estimated size = n_r / V(A, r) = %d / %d = %d." % (n, v, n // v))
    if kind == "conj":
        n = r.choice([10000, 20000, 50000])
        v1, v2 = r.choice([(10, 20), (5, 50), (20, 25), (10, 10)])
        return nat(r, "r has %d tuples. A has %d distinct values and B has %d (independent and uniform). Estimate the size of σ_{A=a ∧ B=b}(r)." % (n, v1, v2), n // (v1 * v2), "Selectivities multiply: %d / (%d × %d) = %d." % (n, v1, v2, n // (v1 * v2)))
    nr, ns, vr, vs = r.choice([(5000, 2000, 100, 400), (1000, 4000, 50, 200), (10000, 500, 200, 100), (3000, 6000, 300, 150)])
    return nat(r, "r has %d tuples with V(A, r) = %d; s has %d tuples with V(A, s) = %d. Estimate the size of r ⋈ s on A." % (nr, vr, ns, vs), Q.join_size(nr, ns, vr, vs), "Estimate = n_r × n_s / max(V(A, r), V(A, s)) = %d × %d / %d = %d." % (nr, ns, max(vr, vs), Q.join_size(nr, ns, vr, vs)))


@gen(S, "Selection & Sorting", "Selection algorithms", n=60, diff="medium", marks=2)
def sel_alg(r):
    b = r.choice([128, 256, 500, 1000, 1024, 2000, 4096])
    kind = r.choice(["lin_avg", "lin_worst", "binary", "idx_key", "idx_sec", "idx_clust"])
    if kind == "lin_avg":
        return nat(r, "A relation of %d blocks has no index. On average how many block transfers does a linear search for one key value need? (up to 1 decimal)" % b, (b + 1) / 2, "Linear search on a key stops after finding the value: average (b + 1)/2 = (%d + 1)/2 = %s." % (b, fmt((b + 1) / 2)), tol=0.1)
    if kind == "lin_worst":
        return nat(r, "A relation of %d blocks has no index and the search attribute is NOT a key. How many block transfers does a linear search need?" % b, b, "Without a key the scan cannot stop at the first match, so all %d blocks are read." % b)
    if kind == "binary":
        return nat(r, "A relation of %d blocks is sorted on the key. How many block transfers does binary search need to find one key value?" % b, Q.binary_search(b), "Binary search halves the sorted file each step, so it needs ⌈log₂ %d⌉ = %d block transfers." % (b, Q.binary_search(b)))
    h = r.randint(2, 4)
    if kind == "idx_key":
        return nat(r, "A B+ tree index of height %d (levels) is used for an equality selection on the key. How many block transfers are needed (index levels plus one data block)?" % h, h + 1, "With the index tree of height %d the cost is h + 1 = %d + 1 = %d transfers." % (h, h, h + 1))
    n = r.randint(5, 40)
    if kind == "idx_sec":
        return nat(r, "A secondary B+ tree index of height %d is used for an equality selection on a non-key attribute that matches %d tuples, each in a different block. Block transfers?" % (h, n), h + n, "Cost = index height + one block per matching tuple: h + n = %d + %d = %d." % (h, n, h + n))
    m = r.randint(2, 12)
    return nat(r, "A primary (clustering) index of height %d is used for an equality selection on a non-key attribute whose %d matching tuples are stored contiguously in %d blocks. Block transfers?" % (h, n, m), h + m, "Cost = index height + the blocks holding the matches: %d + %d = %d." % (h, m, h + m))


facts(S, "Selection & Sorting", "Selection algorithms", "selection algorithms",
      [("Binary search needs the file to be sorted on the search attribute", "otherwise halving is invalid"),
       ("A linear scan for a key value costs about half the blocks on average", "(b + 1)/2"),
       ("A secondary index on a non-key attribute may need one block per matching tuple", "matches are scattered"),
       ("A primary index on a sorted file reads the matching tuples from contiguous blocks", "it is clustered"),
       ("When many tuples qualify a linear scan can beat a secondary index", "random reads cost more than a sequential scan"),
       ("A conjunctive selection can use the index of the most selective condition", "the rest are tested in memory"),
       ("A disjunctive selection needs indexes on every condition to avoid a scan", "otherwise one condition needs a scan anyway")],
      [("Binary search works on an unsorted file", "it needs sorted data"),
       ("A secondary index equality on a non-key costs h + 1", "it costs h + the number of matches"),
       ("A linear scan on a non-key can stop at the first match", "duplicates may follow; it must read all"),
       ("A primary index must be on a non-sorted file", "it is built on the sorted file"),
       ("Index selection is always cheaper than a scan", "not when most tuples qualify")])


@gen(S, "Selection & Sorting", "External sorting", n=70, diff="hard", marks=2)
def ext_sort(r):
    M = r.choice([3, 4, 5, 6, 8, 10, 11, 16, 21, 32, 101])
    b = r.choice([20, 50, 100, 200, 500, 1000, 5000, 10000])
    runs, mp = Q.sort_runs(b, M), Q.merge_passes(b, M)
    kind = r.choice(["runs", "passes", "cost", "cost_nofinal", "fanin"])
    ctx = "A file of %d blocks is sorted with an external merge sort using %d buffer blocks. " % (b, M)
    story = "Pass 0 creates ⌈%d / %d⌉ = %d runs. Each merge pass merges %d runs, so ⌈log_%d %d⌉ = %d merge passes follow; total passes = %d." % (b, M, runs, M - 1, M - 1, runs, mp, 1 + mp)
    if kind == "runs":
        return nat(r, ctx + "How many initial sorted runs are created?", runs, story)
    if kind == "passes":
        return nat(r, ctx + "How many passes (including run creation) are needed in all?", 1 + mp, story)
    if kind == "cost":
        return nat(r, ctx + "How many block transfers are needed in total (every pass reads and writes every block, including the final write)?", 2 * b * (1 + mp), story + " Cost = 2 × %d × %d = %d." % (b, 1 + mp, 2 * b * (1 + mp)))
    if kind == "cost_nofinal":
        return nat(r, ctx + "How many block transfers are needed if the final write of the sorted file is NOT counted?", 2 * b * (1 + mp) - b, story + " Cost = 2 × %d × %d − %d = %d." % (b, 1 + mp, b, 2 * b * (1 + mp) - b))
    return nat(r, "An external merge sort has %d buffer blocks. How many runs can be merged in one merge pass?" % M, M - 1, "One buffer block is kept for the output, so M − 1 = %d runs are merged." % (M - 1))


facts(S, "Selection & Sorting", "External sorting", "external merge sort",
      [("Pass 0 creates sorted runs of M blocks each", "memory holds M blocks at a time"),
       ("A merge pass merges M − 1 runs", "one block is the output buffer"),
       ("Every pass reads and writes every block", "so each pass costs 2b transfers"),
       ("More buffer memory means fewer runs and fewer passes", "runs are larger and the fan-in is bigger"),
       ("If the whole file fits in memory only one pass is needed", "the sort is internal"),
       ("The number of merge passes is ⌈log_{M−1}⌈b/M⌉⌉", "the run count shrinks by M − 1 each pass")],
      [("A merge pass merges M runs", "the fan-in is M − 1"),
       ("The number of initial runs is b × M", "it is ⌈b / M⌉"),
       ("External sorting needs the whole file in memory", "it exists for files that do not fit"),
       ("Doubling memory never reduces the number of passes", "it can remove a pass"),
       ("Pass 0 is not counted as a pass", "total passes = 1 + merge passes")])


@gen(S, "Join Algorithms", "Nested-loop joins", n=80, diff="hard", marks=2)
def nlj_q(r):
    br, bs = r.choice([(100, 400), (50, 500), (200, 300), (120, 1000), (30, 90), (400, 100)])
    nr, ns = br * r.choice([10, 20, 40]), bs * r.choice([10, 20, 40])
    M = r.choice([5, 12, 22, 52, 102])
    kind = r.choice(["tuple", "block", "block_other", "better", "inlj", "fits"])
    if kind == "tuple":
        return nat(r, "r has %d tuples in %d blocks and s has %d tuples in %d blocks. With r as the outer relation, how many block transfers does a tuple nested-loop join need?" % (nr, br, ns, bs), Q.nlj_tuple(nr, br, bs), "n_r × b_s + b_r = %d × %d + %d = %d." % (nr, bs, br, Q.nlj_tuple(nr, br, bs)))
    if kind == "block":
        return nat(r, "r has %d blocks and s has %d blocks. With %d buffer blocks and r as the outer relation, how many block transfers does a block nested-loop join need?" % (br, bs, M), Q.bnlj(br, bs, M), "⌈b_r / (M − 2)⌉ × b_s + b_r = ⌈%d / %d⌉ × %d + %d = %d." % (br, M - 2, bs, br, Q.bnlj(br, bs, M)))
    if kind == "block_other":
        return nat(r, "r has %d blocks and s has %d blocks. With %d buffer blocks and s as the OUTER relation, how many block transfers does a block nested-loop join need?" % (br, bs, M), Q.bnlj(bs, br, M), "⌈b_s / (M − 2)⌉ × b_r + b_s = ⌈%d / %d⌉ × %d + %d = %d." % (bs, M - 2, br, bs, Q.bnlj(bs, br, M)))
    if kind == "better":
        a, b2 = Q.bnlj(br, bs, M), Q.bnlj(bs, br, M)
        if a == b2:
            raise Skip()
        best = "r" if a < b2 else "s"
        return mcq(r, "r has %d blocks and s has %d blocks and %d buffer blocks are available. Which relation should be the outer relation of a block nested-loop join?" % (br, bs, M), "%s (cost %d)" % (best, min(a, b2)), ["%s (cost %d)" % ("s" if best == "r" else "r", max(a, b2)), "Either, the cost is the same", "Neither; use a tuple nested-loop"],
                   "With r outside the cost is %d and with s outside it is %d; the smaller cost wins." % (a, b2))
    if kind == "inlj":
        c = r.randint(2, 6)
        return nat(r, "r has %d tuples in %d blocks. s has an index on the join attribute and one lookup costs %d block transfers. How many block transfers does an indexed nested-loop join (r outer) need?" % (nr, br, c), Q.inlj(br, nr, c), "b_r + n_r × c = %d + %d × %d = %d." % (br, nr, c, Q.inlj(br, nr, c)))
    small = M - 2
    return nat(r, "s has %d blocks and fits in memory together with one input block and one output block (M = %d buffers). r has %d blocks. How many block transfers does a join that reads s once into memory need?" % (small, M, br), br + small, "Read s once (%d) and r once (%d): %d transfers." % (small, br, br + small))


@gen(S, "Join Algorithms", "Sort-merge & hash join", n=70, diff="hard", marks=2)
def smj_hash(r):
    br, bs = r.choice([(500, 300), (100, 100), (1000, 250), (80, 400), (600, 600)])
    kind = r.choice(["merge", "hash", "sortfirst", "compare"])
    if kind == "merge":
        return nat(r, "r has %d blocks and s has %d blocks, both already sorted on the join attribute. How many block transfers does a sort-merge join need?" % (br, bs), br + bs, "Each relation is read once: %d + %d = %d." % (br, bs, br + bs))
    if kind == "hash":
        return nat(r, "r has %d blocks and s has %d blocks. Assuming no partition overflow, how many block transfers does a hash join need?" % (br, bs), Q.hash_join(br, bs), "Partitioning reads and writes both relations (2(b_r + b_s)) and the probe phase reads them again: 3 × (%d + %d) = %d." % (br, bs, Q.hash_join(br, bs)))
    if kind == "sortfirst":
        M = r.choice([11, 21, 101])
        v = Q.sort_merge_join(br, bs, False, M)
        return nat(r, "r has %d blocks and s has %d blocks, both unsorted, and M = %d buffer blocks. How many block transfers does a sort-merge join need, counting the external sorts (each including its final write) and the merge read?" % (br, bs, M), v,
                   "Sort r: %d, sort s: %d, then merge: %d + %d. Total %d." % (Q.external_sort(br, M), Q.external_sort(bs, M), br, bs, v))
    return mcq(r, "Which join algorithm can NOT evaluate the condition r.A < s.B?", "Hash join", ["Block nested-loop join", "Tuple nested-loop join", "Indexed nested-loop join with a B+ tree on s.B"],
               "A hash function sends only EQUAL values to the same partition, so it cannot evaluate inequality conditions; nested-loop joins can test any condition.")


facts(S, "Join Algorithms", "Sort-merge & hash join", "join algorithms",
      [("Hash join works only for equality conditions", "equal values land in the same partition"),
       ("Sort-merge join produces output sorted on the join attribute", "a useful interesting order"),
       ("A block nested-loop join should have the smaller relation as the outer relation", "it needs fewer passes over the inner one"),
       ("Hash join builds its in-memory table on the smaller relation", "the build input must fit in memory"),
       ("Indexed nested-loop join suits a small outer relation and an indexed inner relation", "few cheap lookups"),
       ("Nested-loop joins can evaluate any join condition", "they test every pair")],
      [("Sort-merge join needs no sorting if the inputs are unsorted", "unsorted inputs must be sorted first"),
       ("Hash join costs 2(b_r + b_s) without overflow", "it costs 3(b_r + b_s)"),
       ("Block nested-loop join uses M outer blocks per pass", "it uses M − 2"),
       ("Hash join can evaluate r.A < s.B", "it supports equality only"),
       ("The inner relation of a block nested-loop join is scanned once", "it is scanned once per group of outer blocks")])

facts(S, "Query Optimization", "Equivalence rules", "relational-algebra equivalence and optimisation",
      [("Selection operations are commutative", "σ_c1(σ_c2(E)) = σ_c2(σ_c1(E))"),
       ("A conjunctive selection can be split into a cascade of selections", "σ_{c1∧c2} = σ_c1(σ_c2)"),
       ("Pushing selections towards the leaves reduces intermediate result sizes", "fewer tuples flow upward"),
       ("σ_c(E1 × E2) with a join condition c equals a join E1 ⋈_c E2", "this removes the Cartesian product"),
       ("Natural joins are commutative and associative", "join order can change"),
       ("Only the last projection of a cascade of projections is needed", "the earlier ones are subsumed"),
       ("Selection distributes over union", "σ_c(E1 ∪ E2) = σ_c(E1) ∪ σ_c(E2)")],
      [("Projection distributes over set difference", "π(E1 − E2) is not π(E1) − π(E2) in general"),
       ("Selections should be done after joins to save work", "they should be pushed down before joins"),
       ("Joins are never associative", "natural joins are"),
       ("A projection can always be pushed below a join without keeping the join attribute", "the join attribute must be kept"),
       ("Equivalent expressions always have the same cost", "they have the same result but different costs")])


@gen(S, "Query Optimization", "Join ordering & pipelining", n=50, diff="medium")
def join_order(r):
    n = r.randint(3, 7)
    kind = r.choice(["trees", "leftdeep", "mat", "dp"])
    if kind == "trees":
        n = r.randint(2, 6)
        v = math.factorial(2 * (n - 1)) // math.factorial(n - 1)
        return nat(r, "How many different join trees (all shapes, left and right children distinguished) exist for joining %d relations?" % n, v, "(2(n − 1))! / (n − 1)! = %d! / %d! = %d." % (2 * (n - 1), n - 1, v))
    if kind == "leftdeep":
        return nat(r, "How many different left-deep join orders exist for %d relations?" % n, math.factorial(n), "Any permutation of the relations gives one left-deep tree: %d! = %d." % (n, math.factorial(n)))
    if kind == "mat":
        k = r.choice([50, 120, 300, 800, 1500])
        return nat(r, "An intermediate result of %d blocks is materialised (written to disk and read back by the next operator) instead of pipelined. How many extra block transfers does this cost?" % k, 2 * k, "One write and one read of %d blocks: 2 × %d = %d." % (k, k, 2 * k))
    return nat(r, "With dynamic programming over subsets, for how many non-empty subsets of %d relations does the optimiser store a best plan?" % n, 2 ** n - 1, "Every non-empty subset of the %d relations gets a best plan: 2^%d − 1 = %d." % (n, n, 2 ** n - 1))


facts(S, "Query Optimization", "Join ordering & pipelining", "join ordering and pipelining",
      [("A left-deep tree has a base relation as the right input of every join", "it allows pipelining and indexed joins"),
       ("Pipelining avoids writing intermediate results to disk", "tuples go straight to the parent"),
       ("Sort is a blocking operator and breaks a pipeline", "it needs all its input first"),
       ("Dynamic programming keeps the cheapest plan for each subset of relations", "sub-plans are shared"),
       ("Materialisation writes an intermediate result and reads it back", "it costs extra I/O")],
      [("Pipelining needs unlimited memory", "each operator needs only a few buffers"),
       ("A blocking operator can start output before reading its input", "it must see all input first"),
       ("The number of left-deep orders of n relations is 2ⁿ", "it is n!"),
       ("Join ordering never changes the cost", "it can change the cost by orders of magnitude")])

# ================================================================================ Module 14
facts(S, "Distributed Databases", "Distributed databases", "distributed databases",
      [("Horizontal fragments are recombined with union", "they hold disjoint sets of tuples"),
       ("Vertical fragments must all contain the key", "otherwise they cannot be joined back"),
       ("Replication improves availability and read performance", "copies can serve reads"),
       ("Replication makes updates more expensive", "every copy must change"),
       ("Location transparency hides where data is stored", "users name relations, not sites"),
       ("The main cost of a distributed query is data transfer over the network", "it exceeds disk costs"),
       ("A semijoin reduces the data shipped before a join", "only matching tuples are sent")],
      [("Vertical fragments are recombined with union", "they are recombined with a join on the key"),
       ("Replication always speeds up updates", "it slows them"),
       ("Vertical fragments should not contain the key", "the key must repeat in each"),
       ("A distributed database must store all data at one site", "data are spread over sites"),
       ("Fragmentation transparency means users must know the fragments", "it hides them")])

facts(S, "Distributed Transactions", "Two-phase commit", "two-phase commit",
      [("2PC commits only if every participant votes yes", "unanimity is required"),
       ("A participant logs ready before replying yes", "so it can commit after a crash"),
       ("A participant that voted yes must wait for the coordinator's decision", "it is in doubt"),
       ("2PC can block if the coordinator fails after collecting votes", "participants cannot decide alone"),
       ("The first phase collects votes and the second distributes the decision", "prepare then commit or abort"),
       ("If any participant votes no the coordinator aborts the transaction", "atomic commitment needs all or none")],
      [("2PC commits when a majority votes yes", "all participants must vote yes"),
       ("A participant can commit on its own after voting yes", "it must wait for the decision"),
       ("2PC never blocks", "coordinator failure can block participants"),
       ("The coordinator decides before collecting votes", "it decides after the votes"),
       ("2PC needs no logging", "logging of ready, commit and abort is essential")])

facts(S, "Database Security", "Database security", "database security",
      [("Authentication verifies who the user is", "for example by a password"),
       ("Authorisation decides what an authenticated user may do", "privileges control operations"),
       ("A view can restrict a user to some rows and columns", "grant on the view, not the table"),
       ("A role is a named set of privileges", "it simplifies administration"),
       ("Parameterised queries prevent SQL injection", "input is never parsed as SQL"),
       ("REVOKE … CASCADE removes privileges that depended on the revoked one", "the grant chain is cut"),
       ("The principle of least privilege gives users only the rights they need", "it limits damage")],
      [("Authentication decides which tables a user can read", "that is authorisation"),
       ("GRANT is a DML statement", "it is DCL"),
       ("Only the DBA can ever grant privileges", "owners and users with the grant option can too"),
       ("Encryption removes the need for authorisation", "they solve different problems"),
       ("A role is a type of table", "it is a set of privileges")])

facts(S, "Modern Databases", "NoSQL & CAP", "NoSQL databases and the CAP theorem",
      [("During a partition a distributed system must choose between consistency and availability", "CAP"),
       ("BASE stands for basically available, soft state, eventually consistent", "it contrasts with ACID"),
       ("Document stores keep JSON-like documents with flexible schemas", "e.g. MongoDB"),
       ("Graph databases suit data dominated by relationships", "e.g. Neo4j"),
       ("Key-value stores are very fast for lookups by key", "e.g. Redis"),
       ("Many NoSQL systems scale horizontally by sharding", "add more machines"),
       ("Eventual consistency means replicas converge when updates stop", "they may differ meanwhile")],
      [("A distributed system can provide all of C, A and P during a partition", "the CAP theorem forbids it"),
       ("BASE gives stronger consistency than ACID", "it is weaker"),
       ("NoSQL systems never use SQL-like languages", "many do"),
       ("Eventual consistency means replicas never agree", "they converge"),
       ("A CP system always stays available during a partition", "it sacrifices availability")])

facts(S, "Data Warehousing", "Data warehousing", "data warehouses",
      [("OLAP queries aggregate large volumes of historical data", "unlike OLTP's short transactions"),
       ("A star schema has a central fact table surrounded by dimension tables", "the dimensions are denormalised"),
       ("A snowflake schema normalises the dimension tables", "less redundancy, more joins"),
       ("Roll-up aggregates data to a coarser level", "e.g. day to month"),
       ("A warehouse is loaded in batches by ETL", "extract, transform, load"),
       ("The fact table stores numeric measures and keys of the dimensions", "it is the largest table"),
       ("An n-dimensional data cube has 2ⁿ group-by combinations without hierarchies", "each dimension is in or out")],
      [("OLTP workloads are mostly long analytical scans", "OLTP means short transactions"),
       ("A star schema normalises its dimension tables", "snowflake does"),
       ("Drill-down aggregates data to a coarser level", "roll-up does; drill-down adds detail"),
       ("Data warehouses are updated by many short transactions", "they are loaded in batches"),
       ("The fact table holds only descriptive text", "it holds measures and keys")])

from content import dbmsfix as _fix  # noqa: E402
_fix.install(__name__)
