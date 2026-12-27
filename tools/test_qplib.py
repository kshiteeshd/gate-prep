"""Cross-checks of content/qplib.py against step-by-step simulations. usage: python tools/test_qplib.py"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from content import qplib as Q  # noqa: E402

fails = []


def sim_sort(b, M):
    """Count transfers by simulating runs and merge passes."""
    runs = -(-b // M)
    moved = 2 * b                     # pass 0 reads and writes everything
    while runs > 1:
        runs = -(-runs // (M - 1))
        moved += 2 * b
    return moved


def sim_bnlj(br, bs, M):
    reads, outer = 0, 0
    while outer < br:
        take = min(M - 2, br - outer)
        reads += take
        outer += take
        reads += bs                   # one scan of the inner relation per group of outer blocks
    return reads


rnd = random.Random(3)
for _ in range(2000):
    b, M = rnd.randint(1, 3000), rnd.randint(3, 60)
    if Q.external_sort(b, M) != sim_sort(b, M):
        fails.append(("sort", b, M))
    br, bs = rnd.randint(1, 500), rnd.randint(1, 500)
    if Q.bnlj(br, bs, M) != sim_bnlj(br, bs, M):
        fails.append(("bnlj", br, bs, M))
    if Q.binary_search(b) != len(bin(b - 1)) - 2 if b > 1 else Q.binary_search(b) != 0:
        fails.append(("binary", b))
assert Q.hash_join(100, 50) == 450 and Q.join_size(5000, 2000, 100, 400) == 25000 and Q.nlj_tuple(1000, 100, 400) == 400100
print("qplib checks:", "OK" if not fails else "%d FAILED %s" % (len(fails), fails[:5]))
sys.exit(1 if fails else 0)
