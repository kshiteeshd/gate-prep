"""Operating Systems · Module 4 generators: synchronisation."""
import itertools
import math

from content.kit import *

S = "OS"
T_RACE, T_SOFT, T_HW, T_SEM, T_MON = "Race Conditions & Critical Section", "Software Solutions", "Hardware Support & Locks", "Semaphores", "Monitors & Classical Problems"


def reachable(ops_a, ops_b, init=0):
    """All final values of x when two straight-line programs of ('L',reg)/('A',reg)/('S',reg) steps interleave."""
    res = set()

    def go(i, j, x, ra, rb):
        if i == len(ops_a) and j == len(ops_b):
            res.add(x); return
        if i < len(ops_a):
            o = ops_a[i]
            if o == "L": go(i + 1, j, x, x, rb)
            elif o == "+": go(i + 1, j, x, ra + 1, rb)
            elif o == "-": go(i + 1, j, x, ra - 1, rb)
            else: go(i + 1, j, ra, ra, rb)
        if j < len(ops_b):
            o = ops_b[j]
            if o == "L": go(i, j + 1, x, ra, x)
            elif o == "+": go(i, j + 1, x, ra, rb + 1)
            elif o == "-": go(i, j + 1, x, ra, rb - 1)
            else: go(i, j + 1, rb, ra, rb)
    go(0, 0, init, 0, 0)
    return res


# ================================================================================================ race conditions
@gen(S, T_RACE, "Race conditions", n=40, diff="medium")
def race_values(r):
    ka, kb = r.randint(1, 2), r.randint(1, 2)
    a = list("L+S") * ka
    sign = r.choice(["+", "-"])
    b = list("L" + sign + "S") * kb
    init = r.randint(0, 9)
    vals = sorted(reachable(a, b, init))
    k = r.choice(["count", "min", "max"])
    prog = "P1 executes x++ %d time(s) and P2 executes x%s %d time(s); each is load, modify, store (non-atomic), x starts at %d." % (ka, "++" if sign == "+" else "--", kb, init)
    if k == "count":
        return nat(r, prog + " How many distinct final values of x are possible?", len(vals), "Enumerating every interleaving of the load/modify/store steps gives the final values %s: %d of them." % (vals, len(vals)))
    if k == "min":
        return nat(r, prog + " What is the smallest possible final value of x?", min(vals), "Final values over all interleavings: %s. The smallest is %d." % (vals, min(vals)))
    return nat(r, prog + " What is the largest possible final value of x?", max(vals), "Final values over all interleavings: %s. The largest is %d." % (vals, max(vals)))


@gen(S, T_RACE, "Race conditions", n=30, diff="medium")
def race_nk(r):
    n, k = r.randint(2, 5), r.randint(2, 20)
    which = r.choice(["max", "min"])
    if which == "max":
        return nat(r, "%d processes each execute `x = x + 1` %d times on a shared variable x = 0. The statement is not atomic. What is the maximum possible final value?" % (n, k), n * k, "With no lost update every increment counts: %d × %d = %d." % (n, k, n * k))
    return nat(r, "%d processes each execute `x = x + 1` %d times (non-atomic load, add, store) on a shared variable x = 0. Assuming the worst possible interleaving, what is the minimum possible final value? (n ≥ 2 and k ≥ 2)" % (n, k), 2, "A classic adversarial schedule reduces the counter to 2 whenever there are at least two processes with at least two increments each.")


# ================================================================================================ critical-section reasoning
@gen(S, T_RACE, "Critical section requirements", n=25, diff="easy")
def cs_check(r):
    cases = [
        ("Both processes may be inside the critical section together", "mutual exclusion"),
        ("A process in its remainder section stops another process from entering", "progress"),
        ("Both processes wait forever while the critical section is empty", "progress"),
        ("One process can be overtaken by the other an unlimited number of times", "bounded waiting"),
        ("A slow process outside the critical section forces a fast process to wait", "progress"),
        ("A waiting process never gets in because others keep re-entering", "bounded waiting"),
    ]
    t, a = r.choice(cases)
    opts = ["mutual exclusion", "progress", "bounded waiting", "atomicity"]
    return mcq(r, "A proposed solution has this fault: \"%s\". Which requirement of the critical-section problem is violated?" % t, a, [o for o in opts if o != a],
               "That fault is the definition of a %s violation." % a)


# ================================================================================================ naive solutions
@gen(S, T_SOFT, "Naive solutions", n=30, diff="medium")
def naive_sol(r):
    cases = [
        ("a single lock variable: `while (lock); lock = 1; CS; lock = 0;`", "mutual exclusion", "the test and the set are separate steps, so both can pass"),
        ("strict alternation with a shared `turn` variable", "progress", "a process outside the CS can block the other"),
        ("two flags: `flag[i] = true; while (flag[j]); CS; flag[i] = false;`", "progress", "both flags can be set together and each waits for the other forever"),
        ("two flags tested first: `while (flag[j]); flag[i] = true; CS; flag[i] = false;`", "mutual exclusion", "both may test before either sets its flag"),
    ]
    t, a, why = r.choice(cases)
    opts = ["mutual exclusion", "progress", "bounded waiting", "all three"]
    return mcq(r, "Which requirement does this two-process scheme violate? %s" % t, a, [o for o in opts if o != a], "The scheme fails %s: %s." % (a, why))


@gen(S, T_SOFT, "Naive solutions", n=25, diff="medium")
def alt_count(r):
    a, b = r.randint(3, 8), r.randint(1, 3)
    # strict alternation: P0 wants a entries, P1 wants b then stops; how many entries can P0 make
    return nat(r, "Two processes use strict alternation (turn starts at 0). P0 wants to enter its critical section %d times in total; P1 wants only %d entries and then stays in its remainder section for ever. How many of P0's entries succeed?" % (a, b), min(a, b + 1),
               "P0 enters, passes the turn to P1, and each of P1's %d entries gives the turn back; after P1 stops, P0 cannot enter again. P0 therefore makes at most %d entries (here min(%d, %d + 1) = %d)." % (b, b + 1, a, b, min(a, b + 1)))


# ================================================================================================ Peterson
@gen(S, T_SOFT, "Peterson & Dekker", n=40, diff="medium")
def peterson_q(r):
    kind = r.choice(["who", "vars", "swap", "n"])
    if kind == "who":
        first = r.choice([0, 1])
        last = 1 - first
        return mcq(r, "In Peterson's algorithm both processes set their flags to true. P%d then executes `turn = %d` and afterwards P%d executes `turn = %d`. Which process enters the critical section first?" % (first, last, last, first), "P%d" % first, ["P%d" % last, "Both together", "Neither (deadlock)"],
                   "turn finally holds %d (the later write). The process whose number equals turn must wait, so P%d waits and P%d enters." % (first, last, first))
    if kind == "vars":
        return nat(r, "How many shared variables (counting each array element separately) does Peterson's algorithm for two processes use?", 3, "flag[0], flag[1] and turn: three shared variables.")
    if kind == "swap":
        return mcq(r, "In Peterson's algorithm the order of the first two statements of the entry section is swapped to `turn = j; flag[i] = true;`. What is the consequence?", "Mutual exclusion can be violated", ["Nothing, it still works", "Deadlock always occurs", "Only bounded waiting is lost"],
                   "A process can set turn, let the other pass its test while the flag is still false, and then also enter.")
    return mcq(r, "Which algorithm solves the critical-section problem for %d processes in software?" % r.randint(3, 8), "Lamport's bakery algorithm", ["Peterson's algorithm", "Strict alternation", "A single lock variable"],
               "Peterson's algorithm is for two processes; the bakery algorithm generalises with numbered tickets.")


# ================================================================================================ atomic instructions
@gen(S, T_HW, "Atomic instructions", n=40, diff="medium")
def hw_q(r):
    kind = r.choice(["bw", "tas", "cas", "tasn"])
    if kind == "bw":
        n = r.randint(3, 12)
        return nat(r, "A lock with the bounded-waiting test-and-set algorithm is shared by %d processes. After process P_i requests entry, what is the maximum number of times other processes can enter the critical section before P_i enters?" % n, n - 1, "The exit code scans the other processes cyclically, so each of the other %d processes can enter at most once." % (n - 1))
    if kind == "tas":
        calls = r.randint(2, 6)
        return nat(r, "A lock variable is initially false. %d processes each call test_and_set(&lock) once, one after another, and none releases the lock. How many of them receive the value false (and so enter)?" % calls, 1, "Only the first call sees false; it sets the lock to true, so every later call returns true.")
    if kind == "cas":
        old, other = r.randint(1, 9), r.randint(10, 19)
        return mcq(r, "x = %d. Thread A read x = %d earlier. Meanwhile thread B set x = %d. A now executes compare_and_swap(&x, %d, %d). What happens?" % (other, old, other, old, old + 1), "The CAS fails and A must retry", ["The CAS succeeds and x becomes %d" % (old + 1), "x becomes %d" % old, "A is blocked by the kernel"],
                   "CAS succeeds only if x still equals the expected value %d; it is %d, so it fails and the loop retries." % (old, other))
    n = r.randint(2, 8)
    return mcq(r, "A simple spinlock built on test_and_set is shared by %d processes. Which property is NOT guaranteed?" % n, "Bounded waiting", ["Mutual exclusion", "Progress", "Atomicity of the lock acquisition"], "A fast process can re-acquire repeatedly, so a waiter may be bypassed without bound.")


@gen(S, T_HW, "Mutex & spinlocks", n=40, diff="medium")
def spin_q(r):
    s = r.choice([2, 4, 5, 8, 10])
    h = r.choice([2, 5, 8, 12, 16, 20, 30])
    kind = r.choice(["choice", "cost"])
    if kind == "choice":
        if h == 2 * s:
            raise Skip()
        spin = h < 2 * s
        return mcq(r, "A context switch costs %d µs. A lock is held for about %d µs. A waiter can spin or sleep (sleeping costs two context switches). Which is cheaper?" % (s, h), "Spin" if spin else "Sleep", ["Sleep" if spin else "Spin", "They cost the same", "Neither is possible on a multiprocessor"],
                   "Spinning wastes %d µs; sleeping wastes 2 × %d = %d µs, so %s is cheaper." % (h, s, 2 * s, "spinning" if spin else "sleeping"))
    w = r.randint(2, 6)
    return nat(r, "%d CPUs each spin on the same lock that the holder keeps for %d µs. How many CPU-microseconds are wasted by the spinners in total while they wait (each spinner waits the full hold time)?" % (w + 1, h), w * h,
               "One CPU holds the lock; the other %d spin for %d µs each: %d × %d = %d." % (w, h, w, h, w * h))


# ================================================================================================ semaphores
def sem_run(init, ops):
    v = init
    for o in ops:
        v += 1 if o == "S" else -1
    return v


@gen(S, T_SEM, "Semaphore basics", n=80, diff="medium")
def sem_value(r):
    init = r.randint(0, 6)
    w, g = r.randint(1, 12), r.randint(0, 8)
    v = init - w + g
    kind = r.choice(["val", "blocked", "inside"])
    text = "A counting semaphore (blocking implementation: wait decrements and blocks if the result is negative; signal increments) is initialised to %d. Then %d wait operations and %d signal operations are performed. " % (init, w, g)
    if kind == "val":
        return nat(r, text + "What is the final value of the semaphore?", v, "By the counting rule, final value = initial − waits + signals = %d − %d + %d = %d." % (init, w, g, v))
    if kind == "blocked":
        return nat(r, text + "How many processes are blocked at the end?", max(0, -v), "Final value = %d − %d + %d = %d; a negative value counts blocked processes, so %d are blocked." % (init, w, g, v, max(0, -v)))
    return nat(r, "A counting semaphore is initialised to %d and protects a resource section: each of %d processes executes wait(S) once and none executes signal. How many processes are inside the section at the end?" % (init, w), min(init, w), "At most %d wait operations can succeed; min(%d, %d) = %d processes pass." % (init, init, w, min(init, w)))


@gen(S, T_SEM, "Semaphore basics", n=30, diff="easy")
def sem_init(r):
    k = r.choice(["mutex", "order", "units"])
    if k == "mutex":
        return mcq(r, "To use a semaphore S as a mutual-exclusion lock, what must its initial value be?", "1", ["0", "2", "−1"], "With S = 1 exactly one process passes wait; the rest block.")
    if k == "order":
        return mcq(r, "Process P2 must execute its statement B only after P1 has executed statement A. A semaphore S is used (P1: A; signal(S). P2: wait(S); B). What initial value is required?", "0", ["1", "2", "−1"], "P2 must block at wait until P1 signals, so S starts at 0.")
    n = r.randint(3, 9)
    return nat(r, "A pool has %d identical printers. A counting semaphore guards the pool. What initial value should it have?" % n, n, "The semaphore counts available units, so it starts at %d." % n)


@gen(S, T_SEM, "Semaphore problems", n=60, diff="hard", marks=2)
def sem_cycle(r):
    n = r.randint(3, 4)
    letters = "ABCD"[:n]
    k = r.randint(2, 5)
    kind = r.choice(["count", "which", "dead"])
    if kind == "count":
        c = r.choice(letters)
        return nat(r, "%d processes use semaphores in a ring: process %s does `wait(S_%s); print %s; signal(S_%s)`, where each process signals the next one's semaphore (and the last signals the first's). S_%s = 1 and all others are 0. Each process loops %d times. How many times does %s print in total?" % (n, letters[0], letters[0], letters[0], letters[1], letters[0], k, c), k, "Control passes round the ring one letter at a time, so each process prints exactly once per round: %d times." % k)
    if kind == "which":
        pos = r.randint(1, n * 2)
        return mcq(r, "A ring of %d processes %s prints in order using semaphores (first S = 1, the rest 0, each signalling the next). What is the letter at position %d of the output?" % (n, ", ".join(letters), pos), letters[(pos - 1) % n], [x for x in letters if x != letters[(pos - 1) % n]],
                   "The output repeats %s; position %d gives %s." % ("".join(letters), pos, letters[(pos - 1) % n]))
    init = r.choice([0, 1])
    dead = init == 0
    return mcq(r, "Two processes: P1 `wait(A); print 1; signal(B)` and P2 `wait(B); print 2; signal(A)`, with A = %d and B = 0, each in a loop. Which is true?" % init, "Deadlock immediately" if dead else "Prints 1 2 1 2 … alternately", ["Prints 1 2 1 2 … alternately" if dead else "Deadlock immediately", "Prints 2 1 2 1 …", "Both print together"],
               "With A = 0 both processes wait at the start (P1 needs A, P2 needs B): deadlock." if dead else "P1 runs first (A = 1), signals B, P2 runs and signals A, so the processes alternate.")


@gen(S, T_SEM, "Semaphore problems", n=40, diff="medium")
def sem_dead(r):
    kinds = [
        ("P: wait(S1); wait(S2); … signal(S2); signal(S1). Q: wait(S2); wait(S1); … signal(S1); signal(S2). Both semaphores = 1.", "Yes, deadlock is possible", "Opposite acquisition orders allow each process to hold one semaphore and wait for the other."),
        ("P: wait(S1); wait(S2); … signal(S2); signal(S1). Q: wait(S1); wait(S2); … signal(S2); signal(S1). Both semaphores = 1.", "No deadlock", "Both acquire in the same order, so no circular wait can form."),
        ("A single process executes wait(S); wait(S) with S = 1 and no other process exists.", "Yes, it blocks itself", "The second wait sees S = 0 and nobody can signal."),
    ]
    t, a, why = r.choice(kinds)
    return mcq(r, "Can this code deadlock? %s" % t, a, [x for x in ["Yes, deadlock is possible", "No deadlock", "Yes, it blocks itself", "Only on a single CPU"] if x != a], why)


# ================================================================================================ classical problems
@gen(S, T_MON, "Classical problems", n=60, diff="medium")
def classic_q(r):
    n = r.randint(3, 12)
    kind = r.choice(["empty", "after", "phil", "rw", "full"])
    if kind == "empty":
        return nat(r, "In the bounded-buffer problem with a buffer of %d slots, what is the initial value of the semaphore `empty` (counting free slots)?" % n, n, "All %d slots are free at the start." % n)
    if kind == "after":
        pro, con = r.randint(1, n), r.randint(0, n)
        pro = max(pro, con)
        return nat(r, "A bounded buffer has %d slots. Starting empty, producers complete %d full put operations and consumers complete %d get operations. What is the value of the semaphore `empty` now?" % (n, pro, con), n - pro + con, "empty = N − puts + gets = %d − %d + %d = %d." % (n, pro, con, n - pro + con))
    if kind == "full":
        pro = r.randint(1, n)
        return nat(r, "A bounded buffer has %d slots. After %d completed puts and no gets, what is the value of the semaphore `full`?" % (n, pro), pro, "full counts filled slots, which equals the number of puts: %d." % pro)
    if kind == "phil":
        return nat(r, "%d philosophers share %d chopsticks, each needs two adjacent ones. What is the largest number of philosophers that may be allowed to sit at the table at once to avoid deadlock under the 'limit the seats' rule?" % (n, n), n - 1, "Allowing N − 1 = %d guarantees that at least one philosopher can obtain both chopsticks." % (n - 1))
    return mcq(r, "In the standard first readers–writers solution (reader preference), which process type may starve?", "Writers", ["Readers", "Both equally", "Neither"], "Readers keep arriving and the last-reader rule never releases the lock, so writers may wait indefinitely.")


@gen(S, T_MON, "Monitors", n=30, diff="medium")
def mon_q(r):
    kind = r.choice(["lost", "while", "active", "mesa"])
    if kind == "lost":
        return mcq(r, "A process calls x.signal() on a monitor condition variable when no process is waiting on x. What is the effect?", "No effect; the signal is lost", ["The signal is remembered for the next waiter", "The caller blocks", "The monitor is released for good"], "Condition variables have no counter, unlike semaphores.")
    if kind == "while":
        return mcq(r, "With Mesa-style monitors, a consumer should check its condition using", "a while loop around wait()", ["an if statement before wait()", "no check at all", "a busy loop without wait()"], "The condition may be false again when the waiter eventually runs, so it must be rechecked.")
    if kind == "active":
        return nat(r, "At most how many processes can be active inside a monitor at the same time (not counting those waiting on condition variables)?", 1, "A monitor enforces mutual exclusion on its procedures.")
    return mcq(r, "In Hoare monitor semantics, when P signals a waiting process Q, which runs next?", "Q, immediately", ["P continues", "Whichever has higher priority", "Neither"], "Hoare semantics gives control to the signalled process at once; Mesa lets the signaller continue.")
