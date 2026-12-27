"""Operating Systems · Module 2 generators: process states, fork(), context switch, schedulers, threads."""
import math

from content import oslib as O
from content.kit import *

S = "OS"
T_ST, T_FORK, T_CTX, T_THR, T_IPC = "Process Concept & States", "Process Creation & fork()", "Schedulers, Queues & Context Switch", "Threads & Multithreading", "Inter-Process Communication"


# ---------------------------------------------------------------------------------- process states
@gen(S, T_ST, "Process states", n=40, diff="easy")
def st_bounds(r):
    cpus, n = r.choice([1, 1, 2, 4]), r.randint(6, 20)
    kind = r.choice(["ready", "run", "wait", "ready_min"])
    if kind == "ready":
        v = n - 1 if cpus == 1 else n - cpus
        return nat(r, "A system with %d CPU%s has %d processes, none terminated and none still to be admitted. What is the maximum number of processes that can be in the ready state?" % (cpus, "s" if cpus > 1 else "", n), v,
                   "A running process is not ready. With %d CPU(s) at least one process is running when any is ready, and up to %d can run, so at most %d − %d = %d are ready." % (cpus, cpus, n, cpus, v))
    if kind == "run":
        return nat(r, "A system with %d CPUs has %d processes in memory. What is the maximum number of processes in the running state at the same time?" % (cpus, n), min(cpus, n), "Each CPU runs one process at a time, so at most min(CPUs, processes) = %d." % min(cpus, n))
    if kind == "wait":
        return nat(r, "A uniprocessor system has %d processes. What is the maximum number that can be in the waiting (blocked) state at once?" % n, n, "All of them can be blocked on I/O while the CPU is idle, so the maximum is %d." % n)
    return nat(r, "A uniprocessor system has %d processes, all CPU-bound and none waiting for I/O. At a given moment, what is the minimum number of processes that can be in the ready state while the CPU is busy running one process?" % n, 0 if n == 1 else n - 1,
               "Exactly one runs and, since none is waiting or terminated, the other %d must be ready, so the minimum equals the maximum: %d." % (n - 1, n - 1))


# ---------------------------------------------------------------------------------- fork counting
@gen(S, T_FORK, "fork() counting", n=35, diff="easy")
def fk_basic(r):
    n = r.randint(2, 7)
    style = r.choice(["seq", "loop", "children", "print"])
    code = ("fork();\n" * n) if style in ("seq", "children", "print") else "for (i = 0; i < %d; i++)\n    fork();" % n
    if style == "children":
        return nat(r, "How many CHILD processes are created by the following program fragment (the original process is not a child)?\n```c\n%s\n```" % code, 2 ** n - 1,
                   "There are 2^%d = %d processes in total, of which the original is not a child: %d children." % (n, 2 ** n, 2 ** n - 1))
    if style == "print":
        return nat(r, "How many times is \"hello\" printed?\n```c\n%sprintf(\"hello\\n\");\n```" % code, 2 ** n, "After %d unconditional forks there are 2^%d = %d processes and each prints once." % (n, n, 2 ** n))
    return nat(r, "How many processes (including the original one) exist after the following fragment finishes?\n```c\n%s\n```" % code, 2 ** n,
               "Every fork doubles the number of processes: 2^%d = %d." % (n, 2 ** n))


@gen(S, T_FORK, "fork() counting", n=90, diff="hard", marks=2)
def fk_cond(r):
    prog = []
    for _ in range(r.randint(1, 3)):
        if r.random() < 0.4:
            prog.append(("if", O.rexpr(r, 1), [("x", ("f",))]))
        else:
            prog.append(("x", O.rexpr(r, 2)))
    f = O.forks(prog)
    if f > 40 or f < 1:
        raise Skip()
    return nat(r, "How many processes exist in total (including the original) after this C fragment completes? Evaluate && and || with short-circuiting; fork() returns non-zero (true) in the parent and 0 (false) in the child.\n```c\n%s\n```" % O.src(prog), 1 + f,
               "Trace the process tree: a fork inside && or || runs only in the processes for which the earlier operand did not decide the result, and a fork in an if body runs only where the condition holds. The program executes %d fork() calls in all, so %d processes exist." % (f, 1 + f))


@gen(S, T_FORK, "fork() counting", n=30, diff="medium")
def fk_if(r):
    k = r.randint(1, 4)
    who = r.choice(["child", "parent"])
    cond = "fork() == 0" if who == "child" else "fork() != 0"
    code = "if (%s) {\n" % cond + "    fork();\n" * k + "}"
    return nat(r, "How many processes exist after the following code (including the original)?\n```c\n%s\n```" % code, 1 + 1 + (2 ** k - 1),
               "The first fork creates 2 processes. Only the %s executes the block: it forks %d times, so its 1 process becomes 2^%d = %d. Total = 1 (other) + %d = %d." % (who, k, k, 2 ** k, 2 ** k, 1 + 2 ** k))


@gen(S, T_FORK, "fork() counting", n=25, diff="medium")
def fk_wait(r):
    a, b = r.choice("ABCD"), r.choice("PQRS")
    return mcq(r, "What is printed (assume every call succeeds)?\n```c\nif (fork() == 0) {\n    printf(\"%s\");\n} else {\n    wait(NULL);\n    printf(\"%s\");\n}\n```" % (a, b), a + b, [b + a, a + a + b, a, b],
               "The parent blocks in wait() until the child exits, so the child's output %s appears first and then the parent's %s: %s%s." % (a, b, a, b))


@gen(S, T_FORK, "exec, wait & termination", n=30, diff="medium")
def fk_exec(r):
    a, b = r.sample("ABCDEFG", 2)
    return mcq(r, "A program runs `if (fork() == 0) { execl(\"/bin/true\", \"true\", NULL); printf(\"%s\"); } else { wait(NULL); printf(\"%s\"); }`. If execl succeeds, the output is" % (a, b), b, [a + b, a, b + a, "nothing"],
               "A successful exec replaces the child's program, so the statement after it never runs. Only the parent prints %s." % b)


# ---------------------------------------------------------------------------------- context switch
@gen(S, T_CTX, "Context switch", n=50, diff="easy")
def cx_eff(r):
    q, s = r.choice([2, 4, 5, 8, 10, 20]), r.choice([0.1, 0.2, 0.5, 1])
    kind = r.choice(["eff", "over", "persec", "q_for_eff"])
    if kind == "eff":
        return nat(r, "Round robin uses a time quantum of %g ms and each context switch costs %g ms. What is the CPU efficiency (useful fraction) in percent for CPU-bound processes? (up to 2 decimals)" % (q, s), round(q / (q + s) * 100, 2),
                   "Efficiency = q/(q + s) = %g/%g = %s%%." % (q, q + s, fmt(round(q / (q + s) * 100, 2))), tol=0.01)
    if kind == "over":
        return nat(r, "A time quantum is %g ms and a context switch takes %g ms. What percentage of CPU time is lost as switching overhead? (up to 2 decimals)" % (q, s), round(s / (q + s) * 100, 2),
                   "Overhead = s/(q + s) = %g/%g = %s%%." % (s, q + s, fmt(round(s / (q + s) * 100, 2))), tol=0.01)
    if kind == "persec":
        n, sw = r.randint(100, 2000), r.choice([5, 10, 20, 25, 50])
        return nat(r, "A system performs %d context switches per second and each takes %d µs. What percentage of CPU time is spent switching? (up to 2 decimals)" % (n, sw), round(n * sw / 1e6 * 100, 2),
                   "Time per second = %d × %d µs = %d µs = %s s, i.e. %s%%." % (n, sw, n * sw, fmt(n * sw / 1e6), fmt(round(n * sw / 1e6 * 100, 2))), tol=0.01)
    pct = r.choice([80, 90, 95])
    s = r.choice([0.5, 1, 2])
    return nat(r, "A context switch costs %g ms. What is the smallest time quantum (ms) that gives a CPU efficiency of at least %d%%? (up to 2 decimals)" % (s, pct), round(s * pct / (100 - pct), 2),
               "q/(q + s) ≥ %s gives q ≥ s·%d/%d = %s ms." % (fmt(pct / 100), pct, 100 - pct, fmt(round(s * pct / (100 - pct), 2))), tol=0.01)


@gen(S, T_CTX, "Context switch", n=30, diff="medium")
def cx_count(r):
    n, q = r.randint(3, 6), r.choice([3, 4, 5, 6])
    bts = [r.randint(3, 20) for _ in range(n)]
    sw = sum(math.ceil(b / q) for b in bts) - 1
    return nat(r, "%d processes arrive at time 0 with CPU bursts %s ms. Round robin with quantum %d ms is used. How many context switches occur, if the dispatch at the start and the end after the last process finishes are NOT counted?" % (n, bts, q), sw,
               "Each process needs ⌈burst/q⌉ slices: %s, total %d slices; switches = slices − 1 = %d." % ([math.ceil(b / q) for b in bts], sw + 1, sw))


@gen(S, T_CTX, "Context switch", n=25, diff="medium", marks=2)
def cx_total(r):
    n, b, q = r.randint(3, 8), r.choice([10, 20, 30, 40]), r.choice([2, 4, 5, 10])
    s = r.choice([0.5, 1, 2])
    sl = math.ceil(b / q)
    return nat(r, "%d CPU-bound processes arrive together, each needing %d ms of CPU. Round robin with quantum %d ms is used, and a context switch costing %g ms follows every slice, including the last one. What is the total elapsed time in ms when all have finished?" % (n, b, q, s), round(n * b + n * sl * s, 2),
               "Useful time = %d × %d = %d ms. Slices = %d × ⌈%d/%d⌉ = %d, each followed by a %g ms switch: %s ms. Total = %s ms." % (n, b, n * b, n * sl, b, q, n * sl, s, fmt(n * sl * s), fmt(round(n * b + n * sl * s, 2))), tol=0.01)


# ---------------------------------------------------------------------------------- schedulers and queues
@gen(S, T_CTX, "Schedulers & queues", n=25, diff="easy")
def sq_over(r):
    run, sched = r.choice([10, 20, 50, 100]), r.choice([1, 2, 4, 5])
    return nat(r, "The short-term scheduler takes %d ms to select a process, after which the process runs for %d ms. What percentage of CPU time is scheduling overhead? (up to 2 decimals)" % (sched, run), round(sched / (sched + run) * 100, 2),
               "Overhead = %d/(%d + %d) = %s%%." % (sched, sched, run, fmt(round(sched / (sched + run) * 100, 2))), tol=0.01)


# ---------------------------------------------------------------------------------- threads
@gen(S, T_THR, "Thread basics", n=40, diff="easy")
def th_mem(r):
    kind = r.choice(["stack", "pc", "compare", "shared"])
    t = r.randint(2, 12)
    if kind == "stack":
        stk, shared = r.choice([1, 2, 4, 8]), r.choice([4, 6, 10, 16])
        return nat(r, "A process has %d threads. Each thread has a private %d MB stack and the threads share %d MB of code, data and heap. How much memory (MB) does the process occupy?" % (t, stk, shared), t * stk + shared,
                   "%d stacks of %d MB = %d MB, plus the shared %d MB: %d MB." % (t, stk, t * stk, shared, t * stk + shared))
    if kind == "pc":
        return nat(r, "A multithreaded process has %d threads. How many program counters (one per execution context) does the kernel hold for it?" % t, t, "Every thread has its own program counter and registers: %d." % t)
    if kind == "compare":
        pm, base, st = r.choice([8, 10, 12]), r.choice([6, 8]), r.choice([1, 2])
        return nat(r, "A server needs %d workers. As separate processes each worker needs %d MB. As threads of one process, the shared part is %d MB and each thread adds a %d MB stack. How many MB does the thread design save?" % (t, pm, base, st), t * pm - (base + t * st),
                   "Processes: %d × %d = %d MB. Threads: %d + %d × %d = %d MB. Saving %d MB." % (t, pm, t * pm, base, t, st, base + t * st, t * pm - (base + t * st)))
    return nat(r, "A process has 1 shared heap, 1 data section and %d threads. How many separate stacks exist?" % t, t, "The heap and data are shared; each thread owns one stack: %d." % t)


@gen(S, T_THR, "Threading models", n=40, diff="medium")
def th_model(r):
    n, cores = r.randint(3, 10), r.choice([2, 4, 8])
    kind = r.choice(["m1_block", "o2o_block", "par_m1", "par_o2o", "m2m"])
    if kind == "m1_block":
        return nat(r, "A process uses the many-to-one model with %d user threads. One of them makes a blocking system call. How many of its threads can continue to run meanwhile?" % n, 0, "All user threads share one kernel thread; when it blocks, none of them can run.")
    if kind == "o2o_block":
        return nat(r, "A process uses the one-to-one model with %d user threads. One of them makes a blocking system call. How many of its other threads can still run?" % n, n - 1, "Only the blocked thread's kernel thread waits; the other %d continue." % (n - 1))
    if kind == "par_m1":
        return nat(r, "A process with %d user threads runs on a %d-core machine under the many-to-one model. What is the maximum number of its threads that can execute simultaneously?" % (n, cores), 1, "Everything is multiplexed on one kernel thread, which can occupy only one core.")
    if kind == "par_o2o":
        return nat(r, "A process with %d user threads runs on a %d-core machine under the one-to-one model. What is the maximum number of its threads that can execute simultaneously?" % (n, cores), min(n, cores), "Each thread has a kernel thread, so up to min(%d, %d) = %d run in parallel." % (n, cores, min(n, cores)))
    k = r.randint(2, n - 1)
    return nat(r, "%d user threads are multiplexed over %d kernel threads on a %d-core machine (many-to-many). What is the maximum number of the user threads running simultaneously?" % (n, k, cores), min(k, cores), "At most min(kernel threads, cores) = min(%d, %d) = %d." % (k, cores, min(k, cores)))


# ---------------------------------------------------------------------------------- IPC
@gen(S, T_IPC, "Pipes & signals", n=25, diff="medium")
def ipc_pipe(r):
    kind = r.choice(["two_way", "pipeline", "read"])
    if kind == "two_way":
        k = r.randint(2, 4)
        return nat(r, "A parent communicates in both directions with each of its %d children using ordinary pipes (one pipe is one-way). How many pipes are needed in total?" % k, 2 * k, "Each child needs two pipes, one per direction: 2 × %d = %d." % (k, 2 * k))
    if kind == "pipeline":
        k = r.randint(2, 6)
        return nat(r, "A shell runs a pipeline of %d commands (c1 | c2 | … | c%d). How many pipes does the shell create?" % (k, k), k - 1, "Each pair of neighbouring commands needs one pipe: %d − 1 = %d." % (k, k - 1))
    w, buf = r.randint(5, 30), r.choice([8, 16, 64])
    return nat(r, "A writer puts %d bytes into an empty pipe and then closes it. The reader calls read() with a %d-byte buffer once. How many bytes does this first read return (assume %d fits in the pipe)?" % (w, buf, w), min(w, buf), "read returns the bytes available, up to the buffer size: min(%d, %d) = %d." % (w, buf, min(w, buf)))
