"""Operating Systems · Module 5 generators: deadlocks (answers computed by content.oslib engines)."""
from content import oslib as O
from content.kit import *

S = "OS"
T_RAG, T_PREV, T_AVOID, T_BANK, T_DET = "Deadlock Conditions & RAG", "Deadlock Prevention", "Deadlock Avoidance & Safe States", "Banker's Algorithm Problems", "Deadlock Detection & Recovery"
LET = "ABCD"


def mtab(names, rows, cols):
    head = "Process  " + "  ".join("%-3s" % c for c in cols)
    body = ["%-8s " % n + "  ".join("%-3s" % x for x in r) for n, r in zip(names, rows)]
    return head, body


def show(title_cols):
    """title_cols: list of (label, matrix)"""
    n = len(title_cols[0][1])
    m = len(title_cols[0][1][0])
    out = ["Process  " + "   ".join("%s: %s" % (lab, " ".join(LET[:m])) for lab, _ in title_cols)]
    for i in range(n):
        out.append("P%-7d " % i + "   ".join("%s %s" % (" " * len(lab), " ".join(str(x) for x in mat[i])) for lab, mat in title_cols))
    return "```\n" + "\n".join(out) + "\n```"


def make_state(r, n=None, m=None, safe=None):
    n = n or r.randint(4, 5)
    m = m or r.randint(2, 3)
    for _ in range(200):
        alloc = [[r.randint(0, 3) for _ in range(m)] for _ in range(n)]
        mx = [[alloc[i][j] + r.randint(0, 4) for j in range(m)] for i in range(n)]
        avail = [r.randint(0, 3) for _ in range(m)]
        need = [[mx[i][j] - alloc[i][j] for j in range(m)] for i in range(n)]
        ok = O.safe_seq(avail, alloc, need)[0]
        if safe is None or ok == safe:
            return avail, alloc, mx, need
    raise Skip()


def all_safe_sequences(avail, alloc, need):
    n = len(alloc)
    out = []

    def go(work, done, order):
        if len(order) == n:
            out.append(list(order)); return
        for i in range(n):
            if i not in done and all(need[i][j] <= work[j] for j in range(len(work))):
                go([work[j] + alloc[i][j] for j in range(len(work))], done | {i}, order + [i])
    go(list(avail), set(), [])
    return out


def desc(avail, alloc, mx, m):
    return "Resource types %s. Available = (%s).\n%s" % (", ".join(LET[:m]), ", ".join(map(str, avail)), show([("Allocation", alloc), ("Max", mx)]))


# ================================================================================================ conditions
@gen(S, T_RAG, "Deadlock conditions", n=25, diff="easy")
def dl_conditions(r):
    cases = [("A process may request a resource only when it holds no other resource", "Hold and wait"),
             ("A process requests all the resources it needs before it starts executing", "Hold and wait"),
             ("The system may take a resource away from a waiting process and give it to another", "No preemption"),
             ("Resources are numbered and every process must request them in increasing order of number", "Circular wait"),
             ("A resource such as a read-only file is made sharable", "Mutual exclusion"),
             ("Each process is limited to holding at most one resource at a time and requesting only one at a time... ", None)]
    t, a = r.choice(cases[:5])
    opts = ["Mutual exclusion", "Hold and wait", "No preemption", "Circular wait"]
    return mcq(r, "Which of the four necessary conditions for deadlock is eliminated by the following policy? \"%s.\"" % t, a, [o for o in opts if o != a], "That policy makes the condition '%s' impossible." % a)


@gen(S, T_RAG, "Deadlock conditions", n=30, diff="medium")
def dl_cycle_single(r):
    n = r.randint(3, 5)
    deadlock = r.random() < 0.5
    procs = list(range(1, n + 1))
    r.shuffle(procs)
    # wait-for edges: each process waits for the next one in a chain
    edges = [(procs[i], procs[i + 1]) for i in range(n - 1)]
    if deadlock:
        edges.append((procs[-1], procs[r.randrange(n - 1)]))
    text = ", ".join("P%d waits for a resource held by P%d" % e for e in edges)
    return mcq(r, "All resources have a single instance. %s. Is the system deadlocked?" % text, "Yes" if deadlock else "No", ["No" if deadlock else "Yes", "Only if there are more than %d resources" % n, "It is impossible to say"],
               "Build the wait-for graph from these edges: it %s a cycle, and with single-instance resources a cycle means deadlock." % ("contains" if deadlock else "has no"))


@gen(S, T_RAG, "Resource allocation graph", n=40, diff="medium")
def rag_q(r):
    kind = r.choice(["multi", "single", "count"])
    if kind == "count":
        n = r.randint(3, 8)
        return nat(r, "A wait-for graph has %d processes. Detecting a cycle in it with the standard algorithm needs on the order of n² operations. For n = %d, how many operations is that (n²)?" % (n, n), n * n, "The cycle search visits about n² vertex pairs: n² = %d × %d = %d." % (n, n, n * n))
    if kind == "single":
        return mcq(r, "A resource allocation graph with only single-instance resources contains a cycle. What can be said?", "The system is deadlocked", ["The system is safe", "Deadlock is only possible, not certain", "Nothing can be said"], "With single instances, each resource can serve one process, so a cycle means a permanent circular wait.")
    return mcq(r, "A resource allocation graph contains a cycle in which one resource type has two instances. What can be said?", "Deadlock is possible but not certain", ["The system is certainly deadlocked", "The system is certainly deadlock-free", "A safe sequence always exists"], "A cycle is necessary but not sufficient with multiple instances: a process outside the cycle may release an instance.")


# ================================================================================================ prevention
@gen(S, T_PREV, "Prevention", n=40, diff="medium")
def prev_q(r):
    kind = r.choice(["order", "which", "cost"])
    if kind == "order":
        nums = {"Tape": r.randint(1, 4), "Disk": r.randint(5, 8), "Printer": r.randint(9, 14), "Scanner": r.randint(15, 20)}
        held = r.choice(list(nums))
        allowed = sorted([k for k in nums if nums[k] > nums[held]], key=lambda k: nums[k])
        names = sorted(nums, key=lambda k: nums[k])
        if not allowed:
            raise Skip()
        return nat(r, "Resources are numbered %s and processes must request resources in increasing order of number. A process holds the %s. How many of the other resources may it request next?" % (", ".join("%s = %d" % (k, nums[k]) for k in names), held), len(allowed),
                   "Only resources with a number greater than %d (%s) are allowed: %s, i.e. %d of them." % (nums[held], held, ", ".join(allowed), len(allowed)))
    if kind == "which":
        opts = [("making a process request all of its resources before it begins", "Hold and wait"), ("allowing the OS to take resources from a waiting process", "No preemption"), ("imposing a total order on resource types", "Circular wait")]
        t, a = r.choice(opts)
        return mcq(r, "Deadlock prevention by %s removes which necessary condition?" % t, a, [x for x in ["Mutual exclusion", "Hold and wait", "No preemption", "Circular wait"] if x != a], "%s removes the condition '%s'." % (t.capitalize(), a))
    return mcq(r, "Which prevention technique has the drawback of possible starvation and low resource utilisation?", "Requesting all resources before starting", ["Resource ordering", "Making all resources shareable", "Using larger memory"], "A process needing several popular resources may wait indefinitely, and held resources sit idle until used.")


# ================================================================================================ safe state (single resource)
@gen(S, T_AVOID, "Safe state", n=60, diff="medium")
def safe_single(r):
    tot = r.randint(8, 16)
    n = 3
    for _ in range(200):
        alloc = [r.randint(1, 5) for _ in range(n)]
        mx = [a + r.randint(1, 6) for a in alloc]
        if sum(alloc) < tot:
            break
    else:
        raise Skip()
    avail = tot - sum(alloc)
    need = [[mx[i] - alloc[i]] for i in range(n)]
    ok, order = O.safe_seq([avail], [[a] for a in alloc], need)
    t = "A system has %d units of one resource type. Current allocation / maximum need: %s." % (tot, ", ".join("P%d %d/%d" % (i, alloc[i], mx[i]) for i in range(n)))
    k = r.choice(["safe", "avail", "who"])
    if k == "avail":
        return nat(r, t + " How many units are currently available?", avail, "Available = %d − (%s) = %d." % (tot, " + ".join(map(str, alloc)), avail))
    if k == "who":
        if not ok:
            raise Skip()
        return mcq(r, t + " Which process can complete first?", "P%d" % order[0], ["P%d" % i for i in range(n) if i != order[0]] if False else None) if False else mcq(r, t + " Using the safety algorithm (lowest index first), which process finishes first?", "P%d" % order[0], ["P%d" % i for i in range(n) if i != order[0]],
                                                                                                             "Available = %d; needs are %s. The first process (lowest index) whose need ≤ %d is P%d." % (avail, [x[0] for x in need], avail, order[0]))
    return mcq(r, t + " Is the state safe?", "Safe" if ok else "Unsafe", ["Unsafe" if ok else "Safe", "Deadlocked", "Cannot be determined"],
               "Available = %d; needs = %s. %s" % (avail, [x[0] for x in need], ("A safe order is %s." % ", ".join("P%d" % i for i in order)) if ok else "No process can proceed to completion in any order, so the state is unsafe."))


@gen(S, T_AVOID, "Safe state", n=40, diff="medium")
def safe_concepts(r):
    items = [("Which statement is correct?", "Every deadlocked state is unsafe", ["Every unsafe state is deadlocked", "Every safe state may deadlock", "Safe and deadlocked states overlap"], "Deadlock ⊂ unsafe; a safe state can never deadlock."),
             ("A state is unsafe. What can be said?", "Deadlock may occur", ["Deadlock is certain", "Deadlock cannot occur", "All processes can finish"], "Unsafe only means no guaranteed completion order exists."),
             ("What does a deadlock-avoidance algorithm do on a request that would lead to an unsafe state?", "Makes the process wait", ["Grants it anyway", "Terminates the process", "Ignores the request permanently"], "The state is kept safe by delaying the request."),
             ("What advance information does the Banker's algorithm need?", "The maximum resources each process may request", ["The burst time of each process", "The arrival time of each process", "The page-reference string"], "Maximum claims define Need = Max − Allocation.")]
    q, a, w, e = r.choice(items)
    return mcq(r, q, a, w, e)


# ================================================================================================ Banker safety
@gen(S, T_AVOID, "Safety algorithm", n=80, diff="hard", marks=2)
def bank_safe(r):
    safe = r.random() < 0.7
    avail, alloc, mx, need = make_state(r, safe=safe)
    m = len(avail)
    ok, order = O.safe_seq(avail, alloc, need)
    k = r.choice(["safe", "first", "need", "total", "count", "seq"])
    base = desc(avail, alloc, mx, m)
    if k == "need":
        i, j = r.randrange(len(alloc)), r.randrange(m)
        return nat(r, base + "\nWhat is Need[P%d][%s]?" % (i, LET[j]), need[i][j], "Need = Max − Allocation = %d − %d = %d." % (mx[i][j], alloc[i][j], need[i][j]))
    if k == "total":
        j = r.randrange(m)
        t = avail[j] + sum(a[j] for a in alloc)
        return nat(r, base + "\nHow many instances of resource %s exist in total?" % LET[j], t, "Total = Available + sum of Allocation = %d + %d = %d." % (avail[j], sum(a[j] for a in alloc), t))
    if k == "safe":
        return mcq(r, base + "\nIs the system in a safe state?", "Safe" if ok else "Unsafe", ["Unsafe" if ok else "Safe", "Deadlocked now", "Cannot be determined"],
                   "Need = %s. %s" % (need, "The safety algorithm finishes every process in the order %s, so it is safe." % ", ".join("P%d" % i for i in order) if ok else "Starting from Work = %s the algorithm stops with process(es) %s unable to finish: unsafe." % (avail, [i for i in range(len(alloc)) if i not in order])))
    if not ok:
        raise Skip()
    if k == "first":
        return mcq(r, base + "\nUsing the safety algorithm and always choosing the lowest-numbered eligible process, which process finishes first?", "P%d" % order[0], ["P%d" % i for i in range(len(alloc)) if i != order[0]],
                   "Need = %s with Work = %s. The first process with Need ≤ Work is P%d." % (need, avail, order[0]))
    if k == "count":
        seqs = all_safe_sequences(avail, alloc, need)
        return nat(r, base + "\nHow many different safe sequences exist (orderings of all processes)?", len(seqs), "Branching at every step over the processes whose Need fits in Work gives %d safe sequences." % len(seqs))
    pos = r.randrange(len(order))
    return mcq(r, base + "\nUsing the safety algorithm with the lowest-numbered eligible process each time, which process is %s in the safe sequence?" % ["first", "second", "third", "fourth", "fifth"][pos], "P%d" % order[pos], ["P%d" % i for i in range(len(alloc)) if i != order[pos]],
               "The safe sequence is %s." % " → ".join("P%d" % i for i in order))


@gen(S, T_AVOID, "Safety algorithm", n=40, diff="hard", marks=2)
def bank_min_avail(r):
    for _ in range(100):
        avail, alloc, mx, need = make_state(r, 4, 1, safe=False)
        j = 0
        for x in range(0, 14):
            if O.safe_seq([x], alloc, need)[0]:
                break
        else:
            continue
        if x > avail[0]:
            m = 1
            return nat(r, "A system has one resource type A. %s\nWhat is the minimum number of available instances of A (instead of the current %d) that makes the state safe?" % (show([("Allocation", alloc), ("Max", mx)]).replace(" A\n", " A\n"), avail[0]), x,
                       "Need = %s. Trying Available = 0, 1, 2, … the first value for which the safety algorithm completes is %d." % ([n[0] for n in need], x))
    raise Skip()


# ================================================================================================ Banker request
@gen(S, T_BANK, "Resource request", n=80, diff="hard", marks=2)
def bank_req(r):
    avail, alloc, mx, need = make_state(r, safe=True)
    m = len(avail)
    i = r.randrange(len(alloc))
    for _ in range(40):
        req = [r.randint(0, 3) for _ in range(m)]
        if any(req):
            break
    res = O.bank_request(avail, alloc, need, i, req)
    names = {"exceeds need": "Error (request exceeds the declared maximum)", "not available": "The process must wait (resources not available)", "unsafe": "The process must wait (the resulting state would be unsafe)", "granted": "Granted"}
    ans = names[res]
    expl = {"exceeds need": "The request %s is larger than Need[P%d] = %s." % (req, i, need[i]),
            "not available": "The request %s is within Need but exceeds Available %s." % (req, avail),
            "unsafe": "The request fits Need and Available, but after the pretend allocation the safety algorithm cannot finish all processes.",
            "granted": "The request fits Need and Available and the state after the pretend allocation remains safe."}[res]
    return mcq(r, desc(avail, alloc, mx, m) + "\nProcess P%d requests (%s). What does the Banker's algorithm do?" % (i, ", ".join(map(str, req))), ans, [v for k, v in names.items() if k != res], expl)


@gen(S, T_BANK, "Resource request", n=30, diff="medium")
def bank_req_avail(r):
    avail, alloc, mx, need = make_state(r, safe=True)
    m = len(avail)
    i = r.randrange(len(alloc))
    req = [min(need[i][j], avail[j], r.randint(0, 2)) for j in range(m)]
    if not any(req):
        raise Skip()
    new = [avail[j] - req[j] for j in range(m)]
    j = r.randrange(m)
    return nat(r, desc(avail, alloc, mx, m) + "\nP%d requests (%s) and the request is tentatively granted. What is the new Available count of resource %s?" % (i, ", ".join(map(str, req)), LET[j]), new[j], "Available − Request = %d − %d = %d." % (avail[j], req[j], new[j]))


# ================================================================================================ counting
@gen(S, T_BANK, "Resource counting", n=70, diff="medium")
def dl_count(r):
    n, k = r.randint(2, 8), r.randint(2, 6)
    kind = r.choice(["min", "maxn", "unequal", "maxk"])
    if kind == "min":
        return nat(r, "%d processes each need at most %d units of a resource, requesting one unit at a time. What is the minimum total number of units that guarantees deadlock cannot occur?" % (n, k), O.min_for_deadlock_free(n, k), "Worst case each holds %d units: %d × %d = %d. One more unit guarantees a completion: %d." % (k - 1, n, k - 1, n * (k - 1), O.min_for_deadlock_free(n, k)))
    if kind == "maxn":
        R = r.randint(6, 25)
        return nat(r, "A system has %d identical units of a resource. Each process needs at most %d units, requested one at a time. What is the maximum number of processes for which deadlock can never occur?" % (R, k), O.max_procs_deadlock_free(R, k), "Need n(k − 1) < R: n(%d) < %d gives n ≤ %d." % (k - 1, R, O.max_procs_deadlock_free(R, k)))
    if kind == "maxk":
        R = r.randint(8, 30)
        ans = (R - 1) // n + 1
        return nat(r, "%d processes share %d identical resource units, each requesting one unit at a time. What is the maximum per-process need k for which deadlock cannot occur?" % (n, R), ans, "Deadlock-free if n(k − 1) < R, i.e. k − 1 ≤ ⌊(R − 1)/n⌋ = %d, so k = %d." % ((R - 1) // n, ans))
    ks = [r.randint(2, 6) for _ in range(r.randint(3, 4))]
    return nat(r, "Processes need at most %s units of one resource respectively (one unit requested at a time). What is the minimum number of units that guarantees freedom from deadlock?" % ks, sum(k - 1 for k in ks) + 1, "Σ(kᵢ − 1) + 1 = %d + 1 = %d." % (sum(k - 1 for k in ks), sum(k - 1 for k in ks) + 1))


# ================================================================================================ detection
@gen(S, T_DET, "Deadlock detection", n=60, diff="hard", marks=2)
def det_q(r):
    n, m = r.randint(4, 5), r.randint(2, 3)
    for _ in range(200):
        alloc = [[r.randint(0, 2) for _ in range(m)] for _ in range(n)]
        req = [[r.randint(0, 2) if r.random() < 0.6 else 0 for _ in range(m)] for _ in range(n)]
        avail = [r.randint(0, 1) for _ in range(m)]
        d = O.deadlocked(avail, alloc, req)
        if (len(d) == 0) == (r.random() < 0.5):
            break
    base = "Resource types %s. Available = (%s).\n%s" % (", ".join(LET[:m]), ", ".join(map(str, avail)), show([("Allocation", alloc), ("Request", req)]))
    k = r.choice(["any", "count", "which"])
    if k == "any":
        return mcq(r, base + "\nIs the system deadlocked?", "Yes" if d else "No", ["No" if d else "Yes", "It is in an unsafe but not deadlocked state", "Cannot be determined"],
                   "Run the detection algorithm: Work = Available; repeatedly finish a process whose Request ≤ Work. %s" % ("Processes %s can never finish: deadlock." % ", ".join("P%d" % i for i in d) if d else "All processes finish: no deadlock."))
    if k == "count":
        return nat(r, base + "\nHow many processes are deadlocked?", len(d), "Run the detection algorithm: the processes that can never finish are %s, so the answer is %d." % (", ".join("P%d" % i for i in d) or "none", len(d)))
    if not d:
        raise Skip()
    p = r.choice(d)
    return mcq(r, base + "\nWhich of these processes is deadlocked?", "P%d" % p, ["P%d" % i for i in range(n) if i not in d][:3] or None, "Unfinished after the algorithm: %s." % ", ".join("P%d" % i for i in d)) if len([i for i in range(n) if i not in d]) >= 2 else mcq(r, base + "\nHow many processes can finish?", "%d" % (n - len(d)), ["%d" % (n - len(d) + 1), "%d" % (n - len(d) + 2), "%d" % max(0, n - len(d) - 1)], "After running the detection algorithm the deadlocked processes are %s, so the others can finish." % ", ".join("P%d" % i for i in d))


@gen(S, T_DET, "Deadlock recovery", n=30, diff="easy")
def rec_q(r):
    items = [("Which recovery approach requires re-running the detection algorithm after each step?", "Aborting one process at a time", ["Aborting all deadlocked processes", "Prevention by ordering", "Ignoring deadlock"], "After each abort the system must check whether the deadlock is gone."),
             ("How is starvation avoided when the same process keeps being chosen as the victim during preemption?", "Include the number of rollbacks in the cost", ["Choose the oldest process", "Choose a random process every time", "Never roll back"], "A process rolled back often becomes an expensive victim."),
             ("Which method certainly breaks a deadlock but loses the most work?", "Abort all deadlocked processes", ["Abort one at a time", "Resource preemption of a single resource", "Wait for a timeout"], "Every deadlocked process's work is discarded."),
             ("What must be done to a process from which a resource was preempted?", "Roll it back to a safe state", ["Terminate its parent", "Let it continue unchanged", "Raise its priority only"], "It cannot continue as if nothing happened."),
             ("Which of these is NOT a victim-selection cost factor?", "The colour of the process", ["Process priority", "Resources held", "Computation done so far"], "Priority, resources held and work done are the usual factors.")]
    q, a, w, e = r.choice(items)
    return mcq(r, q, a, w, e)
