"""Query-processing cost formulas (block transfers), shared by the lessons and the generators. Conventions follow the usual GATE/textbook model:
   every block read or write is one transfer; the buffer holds M blocks; output writing is not counted unless said so."""
import math


def cdiv(a, b):
    return -(-a // b)


def log_ceil(x, base):
    """Smallest k with base**k >= x, using integers only."""
    k, v = 0, 1
    while v < x:
        v *= base
        k += 1
    return k


def linear_eq_key(br):
    """Equality on a key, unsorted file: average and worst case."""
    return (br + 1) / 2, br


def binary_search(br, extra_blocks=0):
    return log_ceil(br, 2) + extra_blocks


def index_eq(h, matching_blocks=1, kind="primary_key"):
    """Cost with an index of height h (number of index levels traversed)."""
    return h + matching_blocks


def sort_runs(b, M):
    return cdiv(b, M)


def merge_passes(b, M):
    return log_ceil(sort_runs(b, M), M - 1)


def external_sort(b, M, with_final_write=True):
    """Total block transfers: pass 0 reads and writes b blocks, each merge pass reads and writes b blocks."""
    passes = 1 + merge_passes(b, M)
    total = 2 * b * passes
    return total if with_final_write else total - b


def nlj_tuple(nr, br, bs):
    return nr * bs + br


def bnlj(br, bs, M):
    return cdiv(br, M - 2) * bs + br


def inlj(br, nr, c):
    return br + nr * c


def sort_merge_join(br, bs, sorted_inputs=True, M=None):
    base = br + bs
    if sorted_inputs:
        return base
    return external_sort(br, M) + external_sort(bs, M) + base   # both sorted files are written out, then merged in one read of each


def hash_join(br, bs):
    return 3 * (br + bs)


def join_size(nr, ns, vr, vs):
    return nr * ns // max(vr, vs)


def eq_selection_size(nr, v):
    return nr // v
