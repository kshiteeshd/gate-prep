"""Operating Systems · Module 3: CPU Scheduling & I/O Scheduling (chapters 11-15)."""
from fractions import Fraction

from content import oslib as O
from learn import Ex
from learn.author import Author

A = Author("OS")
A.section("Module 3 · CPU Scheduling")


def tbl(ps, prio=False):
    head = "| Process | Arrival | Burst |" + (" Priority |" if prio else "") + "\n|---|---|---|" + ("---|" if prio else "")
    return head + "\n" + "\n".join("| P%d | %d | %d |" % p[:3] + (" %d |" % p[3] if prio else "") for p in ps)


def avgs(ps, ct):
    wt, tat = O.metrics(ps, ct)
    return Fraction(sum(wt), len(ps)), Fraction(sum(tat), len(ps))


def f2(x):
    return "%.2f" % float(x)


# =============================================================================================== Chapter 11
A.chapter("Scheduling Fundamentals")

A.lesson("os-cpu-basics", "Scheduling criteria, preemption and the burst cycle",
         key="CPU scheduling chooses which ready process runs next. A scheduler is judged by CPU utilisation, throughput, turnaround time, waiting time and response time. It may be non-preemptive (a process keeps the CPU until it blocks or ends) or preemptive (the OS can take the CPU away).",
         analogy=("🛒", "Checkout lanes", "The shop owner wants busy tills (utilisation) and many customers served (throughput). Each customer cares about how long they stand in line (waiting time) and how soon they are first served (response time)."),
         defs=[("CPU burst and I/O burst", "A process alternates between executing on the CPU (CPU burst) and waiting for I/O (I/O burst)."),
               ("Preemptive scheduling", "A policy in which the OS may take the CPU from a running process, for example on a timer interrupt or when a higher-priority process becomes ready."),
               ("Non-preemptive scheduling", "A policy in which a process keeps the CPU until it terminates or blocks."),
               ("Dispatcher", "The module that switches the CPU to the process chosen by the scheduler.")],
         parts=[dict(h="When the scheduler runs", md="""CPU-scheduling decisions are made when a process (1) **switches from running to waiting** (I/O request), (2) **switches from running to ready** (interrupt, e.g. timer), (3) **switches from waiting to ready** (I/O completes), (4) **terminates**. Cases 1 and 4 force a choice; a scheduler that acts **only** in 1 and 4 is **non-preemptive**. If it also acts in 2 and 3 it is **preemptive**. Preemption needs hardware (a timer) and care when processes share data, because a process may lose the CPU in the middle of updating it."""),
                 dict(h="Criteria and their formulas", md="""| Criterion | Meaning | Goal |
|---|---|---|
| CPU utilisation | fraction of time the CPU is busy | maximise |
| Throughput | processes completed per time unit | maximise |
| **Turnaround time** | completion time − arrival time | minimise |
| **Waiting time** | total time spent in the ready queue | minimise |
| **Response time** | time from arrival to the **first** execution | minimise |
| Fairness | no process starves | — |

$$\\text{TAT} = CT - AT, \\qquad \\text{WT} = TAT - BT = CT - AT - BT, \\qquad \\text{RT} = (\\text{first start}) - AT.$$

Here *CT* is completion time, *AT* arrival time and *BT* the total CPU burst. These identities assume no I/O: with I/O the waiting time excludes the time spent in I/O (waiting in the ready queue only)."""),
                 dict(h="The CPU–I/O burst cycle", md="""Process execution is a cycle of CPU burst, I/O burst, CPU burst, … ending with a CPU burst. An **I/O-bound** process has many short CPU bursts; a **CPU-bound** process has a few long ones. The histogram of burst lengths is exponential: many short bursts and few long ones. This is why a scheduler favouring short bursts (SJF, MLFQ) tends to improve I/O utilisation and interactivity. The **dispatch latency** (time to stop one process and start another) is overhead included in no criterion unless the question says so.""")],
         examples=[Ex("Basic formulas", "A process arrives at time 3, needs 7 ms of CPU and completes at time 20 (no I/O). Find its turnaround and waiting time.", ["Turnaround = CT − AT = 20 − 3 = 17.", "Waiting = TAT − BT = 17 − 7 = 10."], "TAT **17**, WT **10**", verify=lambda: "TAT %d, WT %d" % (20 - 3, 20 - 3 - 7)),
             Ex("Response versus waiting", "A process arrives at 2, first gets the CPU at 6, runs 3 ms, is preempted at 9, runs again 14–18 and finishes. Find the response time, waiting time and turnaround time.", ["Response = 6 − 2 = 4. Completion = 18, so TAT = 18 − 2 = 16.", "Burst = 3 + 4 = 7, so WT = 16 − 7 = 9."], "RT **4**, WT **9**, TAT **16**", verify=lambda: "RT %d, WT %d, TAT %d" % (6 - 2, (18 - 2) - (3 + 4), 18 - 2)),
             Ex("Utilisation", "A CPU is busy for 90 ms in an observation window of 120 ms. Find the utilisation and the throughput if 6 processes completed.", ["Utilisation = 90/120 = 75%.", "Throughput = 6 / 120 ms = 0.05 per ms."], "**75%**; **0.05 processes/ms**", verify=lambda: "%d%%; %g processes/ms" % (90 / 120 * 100, 6 / 120))],
         traps=[("Waiting time includes time in I/O", "Waiting time is time spent in the READY queue only; I/O time is excluded."),
                ("Response time equals waiting time", "Response time stops at the first execution; waiting time counts all ready-queue time, including after preemptions."),
                ("Turnaround equals completion time", "Turnaround is completion minus arrival; the two are equal only when the arrival is 0.")],
         quick=[("Turnaround time is", ["completion time − arrival time", "burst time − arrival", "completion − burst", "first run − arrival"], 0, "Total time in the system."),
                ("Waiting time equals", ["turnaround − burst", "burst − arrival", "completion − arrival", "response time"], 0, "Without I/O: WT = TAT − BT."),
                ("A scheduler that acts only when a process blocks or ends is", ["non-preemptive", "preemptive", "time-sharing", "priority-based"], 0, "It never forcibly removes the CPU."),
                ("A CPU-bound process has", ["few long CPU bursts", "many short CPU bursts", "no CPU bursts", "only I/O bursts"], 0, "I/O-bound processes have many short ones.")],
         summary=["Scheduling decisions occur when a process blocks, is preempted, unblocks or terminates.", "Non-preemptive: only on blocking/termination; preemptive: also on interrupts and arrivals.", "TAT = CT − AT; WT = TAT − BT; response time = first start − AT.", "Maximise utilisation and throughput; minimise turnaround, waiting and response time.", "I/O-bound processes have many short bursts; CPU-bound ones few long bursts."],
         subs=["Scheduling criteria"], weight=3)

A.lesson("os-gantt", "Gantt charts and computing the metrics",
         key="Every scheduling problem reduces to one picture: the Gantt chart, a timeline showing which process runs when. From it you read the completion time of each process and compute turnaround, waiting and response times and their averages. A fixed, careful routine makes these questions mechanical.",
         analogy=("📆", "A timetable", "A school timetable shows exactly which class occupies which period. Once you have it, every question (who waited, who finished first) is a simple reading."),
         defs=[("Gantt chart", "A bar chart on a time axis showing the order and durations in which processes occupy the CPU."),
               ("Completion time", "The instant at which a process finishes its last CPU burst."),
               ("Idle time", "A period in which the CPU has no ready process to run.")],
         parts=[dict(h="Routine for any problem", md="""1. List the processes sorted by arrival time. Write the **tie-breaking rule** the question gives (usually lower process number first).
2. Draw the Gantt chart step by step. At each decision time, list which processes **have arrived** and are unfinished; apply the algorithm's rule.
3. Read **completion times** from the chart. Mark **idle gaps** if no process has arrived.
4. Compute TAT = CT − AT, WT = TAT − BT, RT = first start − AT.
5. Average: sum divided by the number of processes (not by total time).

Check: the sum of all bursts plus idle time equals the final completion time. The sum of waiting times is 0 only if no process ever waits."""),
                 dict(h="Worked pattern", md="""Take four processes with arrival and burst times (0,5), (1,3), (2,8), (3,6). Under FCFS the chart is P1 0–5, P2 5–8, P3 8–16, P4 16–22, so completion times are 5, 8, 16, 22. Turnaround times are 5, 7, 14, 19 (average 11.25) and waiting times are 0, 4, 6, 13 (average 5.75).

Two sanity checks save marks: **TAT ≥ BT** for every process, and **WT ≥ 0**. If a waiting time comes out negative, a completion time was misread."""),
                 dict(h="Idle time and averages", md="""If the first process arrives at time 4, the CPU idles from 0 to 4 and the chart starts at 4. **CPU utilisation** = busy time / total elapsed time; **throughput** = number of processes / total elapsed time. Averages divide by the number of processes. When a question asks for the *average completion time*, add the completion times themselves, not the turnaround times.""")],
         examples=[Ex("FCFS metrics", "Compute the average waiting and turnaround time for FCFS:\n\n" + tbl([(1, 0, 5), (2, 1, 3), (3, 2, 8), (4, 3, 6)]), ["Completion times 5, 8, 16, 22.", "TAT = 5, 7, 14, 19 → 45/4; WT = TAT − BT = 0, 4, 6, 13 → 23/4."], "Average WT **5.75**, average TAT **11.25**", verify=lambda: "Average WT %s, average TAT %s" % tuple(f2(x) for x in avgs([(1, 0, 5), (2, 1, 3), (3, 2, 8), (4, 3, 6)], O.fcfs([(1, 0, 5), (2, 1, 3), (3, 2, 8), (4, 3, 6)])))),
             Ex("CPU idle at the start", "Two processes: P1 arrives at 4 with burst 3; P2 arrives at 5 with burst 2. FCFS. Give the completion times and the CPU utilisation up to the end.", ["The CPU idles from 0 to 4. P1 runs 4–7, P2 7–9.", "Busy 5 units out of 9."], "CT **7, 9**; utilisation **55.6%**", verify=lambda: "CT %s; utilisation %.1f%%" % (", ".join(str(v) for _, v in sorted(O.fcfs([(1, 4, 3), (2, 5, 2)]).items())), 5 / 9 * 100)),
             Ex("Reading completion times", "A chart shows P1 0–2, P2 2–6, P1 6–9, P3 9–12. P1 arrived at 0 with burst 5; P2 arrived at 1 with burst 4; P3 arrived at 5 with burst 3. Find each waiting time.", ["Completion times: P1 = 9, P2 = 6, P3 = 12.", "WT = CT − AT − BT: P1 = 9 − 0 − 5 = 4, P2 = 6 − 1 − 4 = 1, P3 = 12 − 5 − 3 = 4."], "WT **4, 1, 4**", verify=lambda: ", ".join(str(v) for v in O.metrics([(1, 0, 5), (2, 1, 4), (3, 5, 3)], {1: 9, 2: 6, 3: 12})[0]))],
         traps=[("Averaging over time instead of processes", "Divide the sum of waiting (or turnaround) times by the number of processes."),
                ("Forgetting idle time", "If no process has arrived the CPU waits; the chart starts at the first arrival."),
                ("Ignoring the tie-break rule", "When two processes qualify equally, the question's rule (usually smaller PID or earlier arrival) decides.")],
         quick=[("The sum of all bursts plus idle time equals", ["the final completion time", "the average waiting time", "the number of processes", "the quantum"], 0, "Total elapsed time."),
                ("Waiting time of a process with CT 14, AT 3, BT 6 is", ["5", "11", "8", "3"], 0, "14 − 3 − 6 = 5."),
                ("TAT can never be less than", ["burst time", "arrival time", "waiting time + 1", "quantum"], 0, "TAT = WT + BT with WT ≥ 0."),
                ("CPU utilisation is", ["busy time / total time", "processes / total time", "WT / TAT", "bursts / quantum"], 0, "Throughput is the processes-per-time figure.")],
         summary=["Draw the Gantt chart first; read completion times from it.", "TAT = CT − AT, WT = TAT − BT, RT = first start − AT.", "Check TAT ≥ BT and WT ≥ 0; total bursts + idle = final completion time.", "Averages divide by the number of processes.", "Always apply the stated tie-breaking rule."],
         subs=["Timing formulas"], weight=3)

# =============================================================================================== Chapter 12
A.chapter("FCFS, SJF & SRTF")

A.lesson("os-fcfs", "First come, first served and the convoy effect",
         key="FCFS runs processes in the order they arrive, to completion. It is simple and fair in arrival order, but the average waiting time depends heavily on the order: one long job at the front makes every short job behind it wait, the convoy effect.",
         analogy=("🚚", "A slow truck on a one-lane road", "Every faster car behind it is stuck at the truck's speed. The same cars would all get through quickly if the truck were last."),
         defs=[("First come, first served (FCFS)", "A non-preemptive policy that gives the CPU to the process that has been in the ready queue the longest."),
               ("Convoy effect", "The slowing of short processes, and low device utilisation, caused by many processes waiting behind one long CPU-bound process.")],
         parts=[dict(h="How FCFS works", md="""The ready queue is a FIFO queue. A new process joins at the tail; the CPU always takes the head and runs it to completion (or until it blocks, after which it re-enters at the tail). It is **non-preemptive**, has no starvation, and needs only a queue. The average waiting time is often long and highly variable."""),
                 dict(h="Order matters", md="""Bursts 24, 3, 3 arriving at time 0 in this order give waiting times 0, 24, 27 (average 17). In the order 3, 3, 24 the waiting times are 0, 3, 6 (average 3). With a fixed burst multiset the average waiting time of FCFS therefore ranges between that of the shortest-first order (best) and longest-first order (worst). If all arrive at time 0, the waiting time of the job at position *k* is the sum of the bursts before it."""),
                 dict(h="Convoy effect", md="""Suppose one CPU-bound process holds the CPU while several I/O-bound processes wait. The I/O-bound processes finish their short bursts quickly once they run, but each must queue behind the long job; meanwhile the I/O devices sit idle. Utilisation of both CPU and devices is lower than if short jobs ran first. FCFS is also poor for interactive systems because the response time can be very large.""")],
         examples=[Ex("Order and average wait", "Processes P1, P2, P3 arrive at 0 in this order with bursts 24, 3, 3. Find the average waiting time under FCFS, and if the order were P2, P3, P1.", ["First order: waits 0, 24, 27 → average 51/3 = 17.", "Second order: waits 0, 3, 6 → average 3."], "**17**, and **3**", verify=lambda: "%d, and %d" % (sum(O.metrics([(1, 0, 24), (2, 0, 3), (3, 0, 3)], O.fcfs([(1, 0, 24), (2, 0, 3), (3, 0, 3)]))[0]) // 3, sum(O.metrics([(2, 0, 3), (3, 0, 3), (1, 0, 24)], O.fcfs([(2, 0, 3), (3, 0, 3), (1, 0, 24)]))[0]) // 3)),
             Ex("Arrival gaps", "FCFS: P1 arrives at 0 (burst 4), P2 at 1 (burst 3), P3 at 20 (burst 2). Find the waiting times and the completion time of P3.", ["P1 runs 0–4, P2 runs 4–7. The CPU idles until P3 arrives at 20.", "P3 runs 20–22 with no wait."], "WT **0, 3, 0**; CT(P3) = **22**", verify=lambda: "WT %s; CT(P3) = %d" % (", ".join(str(v) for v in O.metrics([(1, 0, 4), (2, 1, 3), (3, 20, 2)], O.fcfs([(1, 0, 4), (2, 1, 3), (3, 20, 2)]))[0]), O.fcfs([(1, 0, 4), (2, 1, 3), (3, 20, 2)])[3])),
             Ex("Worst order", "Three jobs with bursts 2, 5, 9 arrive together. What are the best and worst average waiting times that any FCFS order can give?", ["Best = shortest first: waits 0, 2, 7 → 3.", "Worst = longest first: waits 0, 9, 14 → 23/3."], "Best **3**, worst **7.67**", verify=lambda: "Best %d, worst %.2f" % (sum([0, 2, 7]) / 3, sum([0, 9, 14]) / 3))],
         traps=[("FCFS minimises waiting", "It does not; SJF minimises the average waiting time. FCFS only guarantees service in arrival order."),
                ("FCFS can starve processes", "Every process eventually reaches the queue head, so there is no starvation."),
                ("FCFS is preemptive when it blocks", "A blocking process leaves voluntarily; the scheduler never takes the CPU away.")],
         quick=[("FCFS is", ["non-preemptive", "preemptive", "time-sliced", "priority-driven"], 0, "A process runs until it blocks or ends."),
                ("The convoy effect occurs when", ["short processes wait behind a long one", "processes starve", "the quantum is large", "pages thrash"], 0, "Typical of FCFS."),
                ("With all arrivals at 0, the waiting time of the job at queue position k is", ["the sum of the bursts before it", "its own burst", "its arrival time", "the quantum × k"], 0, "It waits for everything ahead."),
                ("FCFS suffers from", ["long average waiting time, not starvation", "starvation", "high overhead", "need for burst estimates"], 0, "No estimate of burst length is needed.")],
         summary=["FCFS: FIFO ready queue, non-preemptive, no starvation.", "Average waiting time depends on arrival order and can be long.", "Convoy effect: short jobs queue behind one long job, lowering utilisation.", "With simultaneous arrivals, waiting time = sum of earlier bursts.", "Poor for interactive systems because of long response times."],
         subs=["FCFS"], weight=2)

A.lesson("os-sjf", "Shortest job first (non-preemptive)",
         key="SJF selects, among the processes that have arrived, the one with the shortest next CPU burst, and runs it to completion. It gives the minimum average waiting time of all non-preemptive algorithms, but it needs the burst length in advance and can starve long processes.",
         analogy=("🛍️", "The express checkout", "Serving shoppers with the fewest items first makes the whole queue wait less overall, but someone with a very full trolley may be pushed back again and again."),
         defs=[("Shortest job first (SJF)", "A scheduling policy that gives the CPU to the ready process with the smallest next CPU burst."),
               ("Starvation", "The indefinite postponement of a process because other processes are always chosen ahead of it."),
               ("Exponential averaging", "A method of predicting the next burst: τₙ₊₁ = α·tₙ + (1 − α)·τₙ, where tₙ is the last actual burst and τₙ the last prediction.")],
         parts=[dict(h="The rule and the optimality argument", md="""At each decision point only processes that **have already arrived** are candidates; pick the smallest burst (tie: earlier arrival, then lower PID) and run it to the end. With simultaneous arrivals SJF is **provably optimal** for average waiting time: if a longer job precedes a shorter one, swapping them lowers the waiting time of the short job by the long job's burst and raises the long job's wait only by the short job's burst, so the total drops. Hence the optimum is shortest-first order."""),
                 dict(h="Predicting the burst", md="""The true next burst is unknown, so it is estimated from history by exponential averaging:

$$\\tau_{n+1} = \\alpha\\, t_n + (1 - \\alpha)\\, \\tau_n, \\qquad 0 \\le \\alpha \\le 1.$$

With α = 0 history is ignored (the estimate never changes); with α = 1 only the last burst counts. A typical value is α = ½. Unrolling the formula shows that older bursts are weighted by powers of (1 − α), so their influence decays exponentially."""),
                 dict(h="Properties", md="""SJF is non-preemptive here, so a long burst already running cannot be interrupted by a newly arrived short one (that is SRTF). It can starve long jobs when short ones keep arriving. Compared with FCFS it greatly reduces the average waiting time, which is why it is the benchmark, but because the burst length cannot be known exactly it is used mainly in batch systems or as a predicted-burst policy.""")],
         examples=[Ex("SJF with arrivals", "Find the average waiting time under non-preemptive SJF:\n\n" + tbl([(1, 0, 7), (2, 2, 4), (3, 4, 1), (4, 5, 4)]), ["P1 runs first (alone at time 0) until 7. At 7 the ready jobs are P2 (4), P3 (1), P4 (4): P3 runs 7–8, then P2 8–12, then P4 12–16.", "Waiting times: P1 0, P2 8 − 2 = 6, P3 7 − 4 = 3, P4 12 − 5 = 7."], "Average WT **4**", verify=lambda: f2(avgs([(1, 0, 7), (2, 2, 4), (3, 4, 1), (4, 5, 4)], O.sjf_np([(1, 0, 7), (2, 2, 4), (3, 4, 1), (4, 5, 4)]))[0]).rstrip("0").rstrip(".")),
             Ex("Burst prediction", "With α = 0.5, the initial guess τ₀ = 10 and actual bursts 6 then 4, predict the next burst.", ["τ₁ = 0.5·6 + 0.5·10 = 8.", "τ₂ = 0.5·4 + 0.5·8 = 6."], "**6**", verify=lambda: "%g" % (0.5 * 4 + 0.5 * (0.5 * 6 + 0.5 * 10))),
             Ex("Why SJF is optimal", "Two jobs with bursts 8 and 2 arrive together. Compare the total waiting time of the order (8, 2) with (2, 8).", ["Order (8, 2): waits 0 and 8 → total 8.", "Order (2, 8): waits 0 and 2 → total 2."], "**8** versus **2**; shortest first wins", verify=lambda: "%d versus %d; shortest first wins" % (0 + 8, 0 + 2))],
         traps=[("SJF may preempt", "Non-preemptive SJF lets the running job finish; the preempting version is SRTF."),
                ("Using all processes as candidates", "Only processes that have already arrived can be chosen at a decision point."),
                ("SJF is practical as is", "The next burst is unknown, so real systems predict it by exponential averaging.")],
         quick=[("SJF minimises", ["average waiting time", "response time of every job", "starvation", "context switches"], 0, "Among non-preemptive algorithms."),
                ("The main problem with SJF is", ["possible starvation of long jobs", "convoy effect", "high overhead", "too many switches"], 0, "Short jobs keep jumping ahead."),
                ("In exponential averaging with α = 1 the prediction equals", ["the last actual burst", "the initial guess", "the average of all", "zero"], 0, "τₙ₊₁ = tₙ."),
                ("In non-preemptive SJF a newly arrived shorter job", ["waits for the current job to finish", "preempts at once", "is rejected", "runs in parallel"], 0, "There is no preemption.")],
         summary=["SJF picks the arrived process with the shortest next burst; non-preemptive.", "Optimal for average waiting time among non-preemptive schedules (exchange argument).", "May starve long processes; needs burst prediction.", "Exponential averaging: τₙ₊₁ = α·tₙ + (1−α)·τₙ.", "Only arrived processes are candidates at each decision."],
         subs=["SJF"], weight=4)

A.lesson("os-srtf", "Shortest remaining time first",
         key="SRTF is the preemptive version of SJF. Whenever a process arrives, the scheduler compares its burst with the remaining time of the running process and preempts it if the newcomer is strictly shorter. It gives the smallest possible average waiting time, at the cost of more context switches and starvation of long jobs.",
         analogy=("🏁", "Relay with a fast finisher", "If a runner who can finish in two minutes steps up while someone needs ten more, you stop the slow one and let the fast one finish first."),
         defs=[("Shortest remaining time first (SRTF)", "A preemptive policy that always runs the ready process with the smallest remaining CPU time."),
               ("Remaining time", "The part of a process's CPU burst not yet executed.")],
         parts=[dict(h="Rule and procedure", md="""At **every arrival** and every completion, compare remaining times: run the process with the smallest remaining time (tie: keep the running process, then earlier arrival, then lower PID). Compare the newcomer with the **remaining** time of the running process, not its original burst. A practical method is to keep a table of remaining times and move the clock from event to event (arrivals and completions), updating the remainders in between."""),
                 dict(h="Properties", md="""SRTF is optimal for average waiting time among **all** (preemptive or not) schedulers when burst lengths are known. Cost: each arrival may cause a context switch, so overhead is higher, and long jobs may starve. Like SJF, it needs the burst or remaining time in advance, which is unrealistic. Compare:

| | SJF | SRTF |
|---|---|---|
| Preemption | no | yes, on arrival of a shorter job |
| Average waiting time | minimum among non-preemptive | minimum overall |
| Context switches | fewer | more |
| Response for short jobs | can wait for a long job | immediate |"""),
                 dict(h="Gantt chart pattern", md="""A job preempted earlier appears in the chart in several pieces; its waiting time is the **total** of the gaps between its pieces plus the wait before its first piece, which is simply CT − AT − BT. With many processes, redraw the chart each time a shorter process arrives. The response time of a process is the time of its first piece minus arrival.""")],
         examples=[Ex("SRTF average waiting time", "Find the average waiting time under SRTF:\n\n" + tbl([(1, 0, 8), (2, 1, 4), (3, 2, 9), (4, 3, 5)]), ["Chart: P1 0–1, P2 1–5, P4 5–10, P1 10–17, P3 17–26.", "Waiting times: P1 = 17 − 0 − 8 = 9, P2 = 5 − 1 − 4 = 0, P3 = 26 − 2 − 9 = 15, P4 = 10 − 3 − 5 = 2."], "Average WT **6.5**", verify=lambda: f2(avgs([(1, 0, 8), (2, 1, 4), (3, 2, 9), (4, 3, 5)], O.srtf([(1, 0, 8), (2, 1, 4), (3, 2, 9), (4, 3, 5)]))[0]).rstrip("0").rstrip(".")),
             Ex("Does the newcomer preempt?", "P1 started at 0 with burst 10. At time 4 P2 arrives with burst 5. Is P1 preempted under SRTF?", ["P1's remaining time at 4 is 10 − 4 = 6.", "P2's burst 5 < 6, so P2 preempts."], "**Yes**", verify=lambda: "Yes" if 5 < 10 - 4 else "No"),
             Ex("Response time", "In the table above, find the response time of P4.", ["P4 arrives at 3 and first runs at 5.", "Response = 5 − 3."], "**2**", verify=lambda: "%d" % (5 - 3))],
         traps=[("Comparing with the original burst", "Compare the newcomer with the running job's REMAINING time."),
                ("Preempting on equal remaining time", "Preempt only when the newcomer is strictly shorter; ties keep the running process."),
                ("Counting waiting time only before the first run", "A preempted process also waits for the rest of the chart: use WT = CT − AT − BT.")],
         quick=[("SRTF is the preemptive form of", ["SJF", "FCFS", "priority", "round robin"], 0, "Shortest job first with preemption."),
                ("SRTF gives the", ["minimum average waiting time", "maximum throughput of all", "no starvation", "fewest switches"], 0, "It is optimal in that sense."),
                ("A new process preempts the running one when its burst is", ["strictly smaller than the remaining time", "smaller than the original burst", "equal", "greater"], 0, "The rule uses remaining time."),
                ("A drawback of SRTF is", ["more context switches and starvation of long jobs", "convoy effect", "no preemption", "no optimality"], 0, "Frequent preemption and long jobs waiting.")],
         summary=["SRTF always runs the process with the smallest remaining time; preempts on arrival.", "Optimal for average waiting time among all schedulers (known bursts).", "More context switches than SJF; long jobs may starve.", "Compare newcomer's burst with the running job's remaining time; ties do not preempt.", "WT = CT − AT − BT still holds for preempted processes."],
         subs=["SRTF"], weight=4)

# =============================================================================================== Chapter 13
A.chapter("Priority & Round Robin")

A.lesson("os-prio", "Priority scheduling, starvation and aging",
         key="Priority scheduling runs the ready process with the highest priority. It can be preemptive or not. Low-priority processes may starve, which aging cures by slowly raising the priority of processes that wait. SJF is a special case with priority equal to the burst length.",
         analogy=("🏥", "A hospital emergency room", "The most urgent patients are treated first. A patient with a minor problem could wait forever if emergencies keep arriving, so the hospital gradually moves long waiters up the list."),
         defs=[("Priority scheduling", "A policy that allocates the CPU to the ready process with the highest priority (in these problems, the smallest priority number)."),
               ("Aging", "Gradually increasing the priority of a process the longer it waits, to prevent starvation."),
               ("Priority inversion", "A high-priority process waits for a lock held by a low-priority process that is itself preempted by a medium-priority one.")],
         parts=[dict(h="Rules and variants", md="""Each process has a priority number. **Convention:** unless told otherwise, *smaller number = higher priority* (read the question!). Equal priorities are served FCFS.

- **Non-preemptive:** once chosen, a process runs until it blocks or finishes; a newly arrived high-priority process waits.
- **Preemptive:** when a higher-priority process becomes ready, it takes the CPU at once.

Priorities may be **internal** (computed from time limits, memory, I/O-to-CPU ratio) or **external** (importance, payment). They may be static or dynamic."""),
                 dict(h="Starvation, aging and inversion", md="""A steady stream of high-priority work can keep a low-priority process waiting forever (legend: when MIT shut down its IBM 7094 in 1973 they found a low-priority process submitted in 1967 that had not yet run). **Aging** adds, say, 1 to a process's priority every 15 minutes of waiting, so eventually it outranks newcomers.

**Priority inversion** (the Mars Pathfinder problem): low-priority L holds a lock, high-priority H blocks on it, medium M preempts L, so H waits for M. **Priority inheritance** temporarily raises L to H's priority until it releases the lock."""),
                 dict(h="Priority and other policies", md="""SJF is priority scheduling with priority = predicted next burst (smaller = higher). Round robin is priority scheduling with equal priorities and a quantum. Multilevel queues use priority between queues. Priority scheduling is common in real-time systems and interactive systems, where system processes get higher priority than user processes.""")],
         examples=[Ex("Non-preemptive priority", "Find the average waiting time (smaller number = higher priority, non-preemptive):\n\n" + tbl([(1, 0, 5, 2), (2, 1, 3, 1), (3, 2, 8, 3), (4, 3, 6, 2)], True), ["P1 runs 0–5. At 5 the ready processes are P2 (pr 1), P3 (3), P4 (2): P2 runs 5–8, then P4 8–14 (pr 2), then P3 14–22.", "Waits: P1 0, P2 4, P3 12, P4 5."], "Average WT **5.25**", verify=lambda: f2(avgs([(1, 0, 5), (2, 1, 3), (3, 2, 8), (4, 3, 6)], O.prio_np([(1, 0, 5, 2), (2, 1, 3, 1), (3, 2, 8, 3), (4, 3, 6, 2)]))[0]).rstrip("0").rstrip(".")),
             Ex("Preemptive priority", "Same table, preemptive. Find the average waiting time.", ["P1 runs 0–1, P2 (pr 1) preempts at 1 and runs 1–4. Then P1 (pr 2, arrived first) 4–8, P4 (pr 2) 8–14, P3 14–22.", "Waits: P1 = 8 − 0 − 5 = 3, P2 = 0, P3 = 22 − 2 − 8 = 12, P4 = 14 − 3 − 6 = 5."], "Average WT **5**", verify=lambda: f2(avgs([(1, 0, 5), (2, 1, 3), (3, 2, 8), (4, 3, 6)], O.prio_pre([(1, 0, 5, 2), (2, 1, 3, 1), (3, 2, 8, 3), (4, 3, 6, 2)]))[0]).rstrip("0").rstrip(".")),
             Ex("Aging", "A process starts with priority 127 (lowest is 127, highest is 0) and its priority improves by 1 every 10 ms waited. How long until it reaches priority 0 if it is never run?", ["It needs to improve by 127 steps.", "127 × 10 ms."], "**1270 ms**", verify=lambda: "%d ms" % (127 * 10))],
         traps=[("Larger number means higher priority", "Check the question: most GATE problems use a smaller number for higher priority, but some reverse it."),
                ("Preemptive priority ignores arrival", "A process arriving with higher priority preempts immediately; the running process does not finish first."),
                ("Aging reduces the priority of long waiters", "Aging RAISES priority with waiting time, which prevents starvation.")],
         quick=[("Starvation in priority scheduling is solved by", ["aging", "a smaller quantum", "FCFS", "swapping"], 0, "Waiting processes gain priority."),
                ("SJF is priority scheduling in which priority is", ["the predicted burst length", "the arrival time", "the memory size", "the PID"], 0, "Shorter burst, higher priority."),
                ("Priority inversion is cured by", ["priority inheritance", "aging", "more memory", "larger quantum"], 0, "The lock holder inherits the waiter's priority."),
                ("Equal-priority processes are normally served", ["FCFS", "randomly", "by size", "last first"], 0, "In arrival order.")],
         summary=["Run the highest-priority ready process; usually smaller number = higher priority.", "Preemptive version preempts on arrival of a higher-priority process.", "Starvation of low-priority jobs is fixed by aging.", "Priority inversion is fixed by priority inheritance.", "SJF is priority scheduling with priority = predicted burst."],
         subs=["Priority scheduling"], weight=3)

A.lesson("os-rr", "Round robin scheduling",
         key="Round robin gives each ready process the CPU for at most one time quantum, then moves it to the tail of the ready queue. It is FCFS with preemption, designed for time-sharing: every process gets a turn, so the response time is bounded and nothing starves.",
         analogy=("🎠", "Taking turns on a swing", "Each child swings for two minutes, then goes to the back of the line, however much they would like to continue."),
         defs=[("Time quantum (time slice)", "The maximum length of time a process may run before it is preempted in round-robin scheduling."),
               ("Round robin (RR)", "A preemptive policy that serves the ready queue in FIFO order, each process for at most one quantum.")],
         parts=[dict(h="How RR works", md="""The ready queue is a circular FIFO. The scheduler takes the head process and sets a timer for *q*. If the burst ends earlier, the process leaves voluntarily; otherwise the timer interrupt preempts it and the process goes to the **tail**. With *n* processes and quantum *q*:

$$\\text{a ready process waits at most } (n-1)\\,q \\text{ before it runs again.}$$

**Arrival tie rule:** unless the question says otherwise, if a new process arrives at exactly the instant another is preempted, the **new arrival is queued first**, then the preempted process. (Questions usually state this; follow their statement.)"""),
                 dict(h="Effect of the quantum", md="""A very large *q* makes RR behave like FCFS. A very small *q* approaches processor sharing (each of *n* processes runs at 1/*n* speed) but the context-switch overhead dominates. Rule of thumb: *q* should be larger than most CPU bursts (about 80% of bursts shorter than *q*), but not much larger. The average turnaround time does not always improve as *q* grows, while average **response** time improves for a small *q*. Compared with SJF, RR has a longer average turnaround but better response."""),
                 dict(h="Computing with RR", md="""Draw the chart slice by slice and keep the ready queue as a list. After each slice: (1) add arrivals up to the current time, (2) append the preempted process if it still has work. A process needing *b* units uses ⌈*b*/*q*⌉ slices. If all arrive at 0, the completion time of a process is easy to find by counting rounds. The response time of the *k*-th process (all arrive at 0) is (*k* − 1)·*q* if every earlier burst is at least *q*.""")],
         examples=[Ex("RR with arrivals", "Round robin with quantum 3 (a new arrival is queued before the preempted process). Find the average waiting time:\n\n" + tbl([(1, 0, 5), (2, 1, 4), (3, 2, 2), (4, 4, 1)]), ["Chart: P1 0–3, P2 3–6, P3 6–8, P1 8–10, P4 10–11, P2 11–12.", "Completion: P1 10, P2 12, P3 8, P4 11. Waits = CT − AT − BT: 5, 7, 4, 6."], "Average WT **5.5**", verify=lambda: f2(avgs([(1, 0, 5), (2, 1, 4), (3, 2, 2), (4, 4, 1)], O.rr([(1, 0, 5), (2, 1, 4), (3, 2, 2), (4, 4, 1)], 3))[0]).rstrip("0").rstrip(".")),
             Ex("Everyone at time 0", "Three processes with bursts 10, 5, 8 arrive at 0. Quantum 4. Find the completion time of each.", ["Rounds: P1 0–4, P2 4–8, P3 8–12, P1 12–16, P2 16–17, P3 17–21, P1 21–23.", "Completion: P1 23, P2 17, P3 21."], "**23, 17, 21**", verify=lambda: ", ".join(str(O.rr([(1, 0, 10), (2, 0, 5), (3, 0, 8)], 4)[i]) for i in (1, 2, 3))),
             Ex("Maximum wait", "With 6 processes and quantum 20 ms, what is the longest a ready process waits before its next turn?", ["At most the other 5 processes run first.", "5 × 20 ms."], "**100 ms**", verify=lambda: "%d ms" % ((6 - 1) * 20))],
         traps=[("Wrong queue order at ties", "When an arrival and a preemption coincide, the arrival is queued first unless the question says otherwise."),
                ("Large quantum improves everything", "A huge quantum turns RR into FCFS and the response time worsens."),
                ("Restarting the quantum for a process that finishes early", "If the burst ends before the quantum expires, the CPU switches at once; the unused part is not wasted on that process.")],
         quick=[("Round robin is", ["preemptive", "non-preemptive", "priority-based", "run-to-completion"], 0, "The timer preempts at each quantum."),
                ("With n processes and quantum q, the longest wait for a turn is", ["(n−1)·q", "n·q", "q", "n"], 0, "All others may run first."),
                ("As the quantum tends to infinity RR becomes", ["FCFS", "SJF", "SRTF", "priority"], 0, "No preemption ever occurs."),
                ("RR guarantees that", ["no process starves", "minimum waiting time", "no context switches", "highest throughput"], 0, "Every process gets regular turns.")],
         summary=["RR: FIFO queue, each process runs at most one quantum, then goes to the tail.", "Maximum wait for the next turn is (n−1)·q; no starvation.", "q → ∞ gives FCFS; very small q gives overhead-dominated sharing.", "A process needs ⌈burst/q⌉ slices.", "State and follow the tie rule for simultaneous arrival and preemption."],
         subs=["Round Robin"], weight=4)

A.lesson("os-rr-q", "Choosing the quantum: RR versus SJF and overhead",
         key="The quantum controls a trade-off: small quanta give good response but many context switches, large quanta give few switches but poor response. With a switch cost s, the useful fraction is q/(q + s), the total number of switches is slices − 1, and total elapsed time is bursts plus switches times s.",
         analogy=("⏱️", "Rotating between tasks", "Switching tasks every minute leaves little time for real work; switching once a day makes people wait too long. The best interval sits between."),
         defs=[("Processor sharing", "The ideal limit of round robin as the quantum goes to zero, where n processes each run at 1/n of the CPU speed."),
               ("Slice count", "The number of quanta a process needs: its burst divided by the quantum, rounded up.")],
         parts=[dict(h="Overhead arithmetic", md="""If a switch costs *s* and the quantum is *q*, **efficiency** is *q*/(*q* + *s*). For *N* processes with bursts *b₁ … b_N* all arriving at 0:

- number of slices = Σ ⌈*bᵢ*/*q*⌉;
- number of context switches (not counting before the first and after the last) = slices − 1;
- total time = Σ *bᵢ* + switches × *s*.

If the switch time is also incurred after the final slice, there are *slices* switches. State your convention; the question will normally tell you."""),
                 dict(h="Response time under RR", md="""If *n* CPU-bound processes arrive together, the first reply to process *k* occurs at ≈ (*k* − 1)·(*q* + *s*). For a given target response time, RR bounds the maximum response by (*n* − 1)(*q* + *s*). To keep response below *R*, choose *q* ≤ *R*/(*n* − 1) − *s*. At the same time, *q* should exceed *s* by a wide margin (e.g. *s* ≤ 10% of *q*)."""),
                 dict(h="RR compared with FCFS and SJF", md="""| | FCFS | SJF | RR |
|---|---|---|---|
| Preemptive | no | no (SRTF yes) | yes |
| Average waiting time | long, order-dependent | minimum | medium to long |
| Response time | poor | good for short jobs | good, bounded |
| Starvation | none | possible | none |
| Needs burst estimates | no | yes | no |

For jobs of equal length RR is worse than FCFS for turnaround (all finish near the end), a classic trap.""")],
         examples=[Ex("Time with switching", "Five CPU-bound processes, each needing 12 ms, arrive together. Quantum 5 ms, a 1 ms switch after every slice including the last. Find the total time.", ["Slices per process ⌈12/5⌉ = 3, so 15 slices and 15 switches.", "Total = 5 × 12 + 15 × 1."], "**75 ms**", verify=lambda: "%d ms" % (5 * 12 + 5 * 3 * 1)),
             Ex("Choosing q for a response bound", "Eight processes share the CPU round robin; switch cost 0.5 ms. Response time must stay below 80 ms. What is the largest integer quantum (ms)?", ["Worst wait (n−1)(q + s) = 7(q + 0.5) ≤ 80.", "q ≤ 80/7 − 0.5 = 10.93, so 10 ms."], "**10 ms**", verify=lambda: str(int(80 / 7 - 0.5))),
             Ex("Equal jobs", "Three jobs of 6 ms arrive at 0. Average turnaround under FCFS versus RR with q = 2?", ["FCFS finishes at 6, 12, 18: average 12.", "RR finishes at 14, 16, 18: average 16."], "FCFS **12**, RR **16**", verify=lambda: "FCFS %d, RR %d" % (sum(O.metrics([(1, 0, 6), (2, 0, 6), (3, 0, 6)], O.fcfs([(1, 0, 6), (2, 0, 6), (3, 0, 6)]))[1]) / 3, sum(O.metrics([(1, 0, 6), (2, 0, 6), (3, 0, 6)], O.rr([(1, 0, 6), (2, 0, 6), (3, 0, 6)], 2))[1]) / 3))],
         traps=[("Switch count equals slice count", "With no switch before the first dispatch and after the last, it is one less than the number of slices."),
                ("RR beats FCFS for equal jobs", "For equal jobs RR delays every completion; FCFS gives the better turnaround."),
                ("Ignoring switch time in total time", "Total elapsed time includes useful work plus all context-switch time.")],
         quick=[("Efficiency of RR with quantum q and switch cost s is", ["q/(q+s)", "s/(q+s)", "q·s", "(q+s)/q"], 0, "Useful fraction."),
                ("Which has the best average response time for interactive jobs?", ["RR with a small quantum", "FCFS", "non-preemptive SJF", "non-preemptive priority"], 0, "Bounded response."),
                ("Switches for 4 slices in total (initial and final not counted)", ["3", "4", "5", "2"], 0, "Slices − 1."),
                ("For identical jobs, which gives lower average turnaround?", ["FCFS", "RR", "both equal", "SRTF is worse"], 0, "RR delays every completion.")],
         summary=["Efficiency = q/(q + s); overhead = s/(q + s).", "Slices = Σ⌈b/q⌉; switches = slices − 1 (unless a final switch is counted).", "Total time = Σb + switches × s.", "Worst response bound is (n−1)(q+s).", "RR has bounded response but worse turnaround than SJF/FCFS for equal jobs."],
         subs=["Quantum & overhead"], weight=2)

# =============================================================================================== Chapter 14
A.chapter("Multilevel Queues & MLFQ")

A.lesson("os-mlq", "Multilevel queue scheduling",
         key="A multilevel queue scheduler splits the ready queue into several separate queues, for example system, interactive and batch processes. Each process is permanently assigned to one queue, each queue has its own algorithm, and the queues are scheduled against each other by fixed priority or by time slices.",
         analogy=("🛂", "Separate airport lanes", "First class, economy and crew each have their own queue and their own rules. A passenger stays in their lane, and the airline decides how much staff time each lane gets."),
         defs=[("Multilevel queue scheduling", "A policy that partitions the ready queue into several queues, each with its own scheduling algorithm and a fixed assignment of processes to queues."),
               ("Fixed-priority queue scheduling", "A rule that serves a lower queue only when all higher queues are empty."),
               ("Time-slice between queues", "A rule that gives each queue a fixed percentage of CPU time.")],
         parts=[dict(h="Structure", md="""A typical layout, from highest priority: **system processes** (RR or FCFS), **interactive processes** (RR with small quantum), **interactive editing**, **batch processes** (FCFS), **student processes**. A process is placed in a queue by its **type** at creation and does not move.

**Between queues** there are two methods:
- **Fixed priority:** a queue runs only if all queues above it are empty. A new process in a higher queue **preempts** a running lower-queue process. Danger: starvation of lower queues.
- **Time slicing:** each queue gets a share of CPU time, e.g. 80% for foreground (RR) and 20% for background (FCFS)."""),
                 dict(h="Working a problem", md="""For fixed-priority queues: at each decision, serve the highest non-empty queue using **that queue's own algorithm**. Within an RR queue the quantum applies; a process arriving in a higher queue preempts a lower one immediately (it returns to its own queue with its remaining time). Draw the chart in the order: the queue to be served, the process chosen by that queue's rule, the time to the next event (arrival or end of slice).

For time-sliced queues, compute the CPU share of each queue; if foreground gets 80%, then in a 100 ms cycle the foreground queue runs 80 ms and the background queue 20 ms."""),
                 dict(h="Advantages and disadvantages", md="""+ Low scheduling overhead; each class gets the algorithm that suits it.
− **Inflexible:** a process cannot move between queues even if its behaviour changes.
− **Starvation** of lower queues under fixed priority.

This inflexibility is precisely what the multilevel *feedback* queue removes.""")],
         examples=[Ex("Fixed priority between queues", "Queue 1 (higher, FCFS) holds P1 (arrives 0, burst 3). Queue 2 (lower, FCFS) holds P2 (arrives 0, burst 4). P3 arrives at 2 in queue 1 with burst 2. Find the completion times.", ["P1 runs 0–3 in queue 1. Then P3 (queue 1) runs 3–5.", "Only then queue 2 runs P2: 5–9."], "CT: P1 **3**, P2 **9**, P3 **5**", verify=lambda: "CT: P1 3, P2 9, P3 5"),
             Ex("Preemption by a higher queue", "Queue 2 process P2 (arrives 0, burst 6) is running. P1 arrives at 2 in queue 1 with burst 3. Both queues use FCFS and queue 1 has priority. Find the completion times.", ["P2 runs 0–2, then P1 preempts: P1 runs 2–5.", "P2 resumes 5–9 for its remaining 4."], "CT: P1 **5**, P2 **9**", verify=lambda: "CT: P1 %d, P2 %d" % (2 + 3, 5 + (6 - 2))),
             Ex("Time-sliced queues", "The foreground queue is given 80% of the CPU and the background queue 20%. In a 50 ms period how many ms does each get?", ["Foreground 0.8 × 50.", "Background 0.2 × 50."], "**40 ms** and **10 ms**", verify=lambda: "%d ms and %d ms" % (0.8 * 50, 0.2 * 50))],
         traps=[("Processes move between queues", "In a plain multilevel queue a process stays in its assigned queue; only the feedback version moves processes."),
                ("All queues use the same algorithm", "Each queue can have its own policy (RR, FCFS, SJF)."),
                ("Fixed priority is starvation-free", "A lower queue may never run while higher queues keep receiving work.")],
         quick=[("In a multilevel queue a process is assigned to a queue", ["permanently", "by random", "each time it runs", "by its size only"], 0, "No movement between queues."),
                ("Fixed-priority multilevel queues risk", ["starvation of low queues", "no preemption", "convoy only", "memory overflow"], 0, "Lower queues wait while higher ones have work."),
                ("Time slicing between queues means", ["each queue gets a percentage of CPU time", "all queues share one algorithm", "queues are merged", "priorities vanish"], 0, "A fixed share per queue."),
                ("Foreground queues commonly use", ["round robin", "FCFS only", "no scheduling", "SRTF only"], 0, "Interactive jobs need bounded response.")],
         summary=["The ready queue is split into queues by process type, each with its own algorithm.", "Processes are permanently assigned to a queue.", "Between queues: fixed priority (starvation risk) or time slices (CPU shares).", "A higher-queue arrival preempts a lower-queue process in fixed-priority mode.", "Low overhead but inflexible."],
         subs=["Multilevel queue"], weight=2)

A.lesson("os-mlfq", "Multilevel feedback queues",
         key="A multilevel feedback queue lets processes move between queues according to their behaviour. New processes start in the top queue with a short quantum; those that use their whole quantum drop to a lower, longer-quantum queue, so CPU-bound jobs sink while I/O-bound and interactive jobs stay high. Aging can lift starved processes back.",
         analogy=("🪜", "Descending lanes", "Everyone starts in the fast lane with a short turn. Those who need more time are moved to slower lanes with longer turns, so quick tasks are never held up by heavy ones."),
         defs=[("Multilevel feedback queue (MLFQ)", "A scheduler with several queues in which processes move between queues based on how they use the CPU."),
               ("Demotion", "Moving a process to a lower-priority queue because it used its full quantum."),
               ("Promotion (aging)", "Moving a long-waiting process to a higher-priority queue.")],
         parts=[dict(h="A typical configuration", md="""Three queues: **Q0** RR with quantum 8 ms, **Q1** RR with quantum 16 ms, **Q2** FCFS. A new process enters Q0. If it does not finish within its quantum it is **demoted** to Q1; if it does not finish within 16 ms there, it goes to Q2. A lower queue runs only when all higher queues are empty, and an arrival in a higher queue **preempts** a lower queue process. Because I/O-bound processes give up the CPU before the quantum ends, they remain in the top queue and receive quick service."""),
                 dict(h="Parameters of a design", md="""The scheduler is defined by: the **number of queues**, the **algorithm and quantum of each queue**, the rule to **demote**, the rule to **promote**, and the rule that decides the queue of a **new** process. This generality makes MLFQ the most flexible (and most complex) scheme: it approximates SJF without knowing burst lengths, because short bursts finish in the high queues first.

Exam rule when a preempted process returns to its queue: it goes to the **tail of its own queue** (no demotion, because it did not use the whole quantum)."""),
                 dict(h="Tracing MLFQ", md="""Keep one list per queue. At every instant run the first process of the highest non-empty queue for at most that queue's quantum, but stop early if it finishes or if a new process arrives in a higher queue. When a process uses its whole quantum without finishing, move it to the **tail of the next queue**. Record each slice in the chart. Completion times then follow, and waiting time = CT − AT − BT as usual.""")],
         examples=[Ex("Three-level MLFQ", "Quanta: Q0 = 2, Q1 = 4, Q2 = FCFS. Processes: P1 (arrives 0, burst 10), P2 (1, 4), P3 (2, 6). Find the completion times.", ["Q0: P1 0–2, P2 2–4, P3 4–6 (all demoted to Q1, remaining 8, 2, 4).", "Q1 in order: P1 6–10 (4 left), P2 10–12 done, P3 12–16 done; P1 then runs in Q2 16–20."], "CT: P1 **20**, P2 **12**, P3 **16**", verify=lambda: "CT: " + ", ".join("P%d %d" % (i, v) for i, v in sorted(O.mlfq([(1, 0, 10), (2, 1, 4), (3, 2, 6)], [2, 4, None])[0].items()))),
             Ex("Where does the process end up?", "A process needs 30 ms of CPU. Quanta are 8 ms (Q0), 16 ms (Q1), then FCFS (Q2). How much time does it spend in each queue (nothing else runs)?", ["Q0 uses its full 8 ms and is demoted. Q1 uses its full 16 ms and is demoted.", "The remaining 30 − 8 − 16 = 6 ms run in Q2."], "**8, 16, 6 ms**", verify=lambda: "%d, %d, %d ms" % (8, 16, 30 - 8 - 16)),
             Ex("Does an I/O-bound job sink?", "A job that always blocks after 3 ms of CPU runs in a system with Q0 quantum 8 ms. In which queue does it stay and why?", ["It blocks before its quantum expires, so it is never demoted.", "It returns to the same (top) queue."], "**Q0** (top queue)", verify=lambda: "Q0 (top queue)")],
         traps=[("A preempted process is demoted", "Only a process that uses its entire quantum is demoted; a preempted process rejoins the tail of its own queue."),
                ("MLFQ needs burst lengths", "It approximates SJF without knowing bursts; behaviour decides the queue."),
                ("The lowest queue is round robin", "It is commonly FCFS, in which a process runs to completion.")],
         quick=[("In MLFQ a process that uses its full quantum is", ["moved to a lower queue", "moved up", "terminated", "kept in place"], 0, "Demotion."),
                ("MLFQ favours", ["I/O-bound and short jobs", "CPU-bound jobs only", "the oldest jobs", "random jobs"], 0, "They stay in high queues."),
                ("Aging in MLFQ is used to", ["prevent starvation of low queues", "increase quantum", "reduce queues", "stop preemption"], 0, "Long waiters are promoted."),
                ("A new process normally enters", ["the top queue", "the bottom queue", "the middle queue", "a random queue"], 0, "It gets quick service first.")],
         summary=["MLFQ: several queues with different quanta; processes move between them by behaviour.", "New processes enter the top queue; using the whole quantum causes demotion.", "I/O-bound jobs stay high; CPU-bound jobs sink to long-quantum or FCFS queues.", "Lower queues run only when higher queues are empty; an arrival in a higher queue preempts.", "Aging promotes starved processes; a preempted process rejoins the tail of its own queue."],
         subs=["MLFQ"], weight=3)

# =============================================================================================== Chapter 15
A.chapter("Burst Cycles, I/O & Real-Time Scheduling")

A.lesson("os-io-sched", "Scheduling processes with CPU and I/O bursts",
         key="Real processes alternate between CPU bursts and I/O bursts. While one process does I/O, the CPU runs another, so the schedule overlaps computation with device time. Solve these problems by tracking the ready queue and the moment each process returns from I/O; only time in the ready queue counts as waiting time.",
         analogy=("🍝", "Cooking several dishes", "While the pasta boils (I/O), the cook chops vegetables for the next dish (CPU). The kitchen is busy; the cook never stares at the pot."),
         defs=[("CPU–I/O overlap", "Running one process's CPU burst while another process performs I/O, to keep both the CPU and devices busy."),
               ("I/O wait", "Time a process spends blocked on a device; it is not waiting time in the scheduling sense.")],
         parts=[dict(h="Rules for the bookkeeping", md="""Assume a single CPU and enough devices for all I/O to proceed in parallel (unless told that devices are shared, in which case I/O is itself FCFS per device). When a CPU burst ends, the process starts its I/O burst immediately; when the I/O burst ends the process joins the **tail** of the ready queue. If several events occur at the same instant, process arrivals and I/O completions are queued **in PID order** unless stated otherwise. **Waiting time** = time spent in the *ready queue* = turnaround − total CPU − total I/O (for a process that never queues at a device)."""),
                 dict(h="Utilisation with I/O", md="""CPU utilisation = total CPU time used / elapsed time. With *n* processes each doing a fraction *p* of I/O wait, probabilistic models give utilisation 1 − pⁿ; deterministic problems read it from the chart. The CPU idles whenever the ready queue is empty while some processes do I/O. Overlap is the reason multiprogramming is worthwhile: if the I/O of one process equals the CPU time of another, the CPU can stay almost fully busy."""),
                 dict(h="A worked pattern", md="""Process A: CPU 2, I/O 3, CPU 2. Process B (arrives 1): CPU 3, I/O 2, CPU 1. FCFS. A runs 0–2 then starts I/O until 5. B (arrived at 1) runs 2–5 and does I/O until 7. At 5, A is back in the ready queue and runs 5–7, finishing at 7. At 7, B returns and runs 7–8. Completion: A 7, B 8. The CPU is busy 0–8 with no idle time.""")],
         examples=[Ex("CPU and I/O under FCFS", "P1: arrives 0, bursts CPU 2, I/O 3, CPU 2. P2: arrives 1, bursts CPU 3, I/O 2, CPU 1. FCFS, parallel I/O. Find the completion times.", ["P1 runs 0–2, then I/O until 5. P2 runs 2–5, then I/O until 7.", "P1 (back at 5) runs 5–7; P2 (back at 7) runs 7–8."], "CT: P1 **7**, P2 **8**", verify=lambda: "CT: " + ", ".join("P%d %d" % (i, v) for i, v in sorted(O.cpuio_fcfs([(1, 0, [2, 3, 2]), (2, 1, [3, 2, 1])]).items()))),
             Ex("CPU utilisation", "In the same schedule the CPU is busy for 8 time units out of 8. A different schedule finishes at 10 with the same CPU work. What is the utilisation of the second?", ["CPU work = 2 + 2 + 3 + 1 = 8.", "8/10."], "**80%**", verify=lambda: "%d%%" % (8 / 10 * 100)),
             Ex("Idle gap", "A single process has bursts CPU 4, I/O 6, CPU 2 and is the only process. Find its completion time and the CPU idle time.", ["CPU 0–4, I/O 4–10, CPU 10–12.", "The CPU idles during the I/O: 6 units."], "CT **12**, idle **6**", verify=lambda: "CT %d, idle %d" % (O.cpuio_fcfs([(1, 0, [4, 6, 2])])[1], 6))],
         traps=[("Counting I/O time as waiting time", "Waiting time is time in the ready queue; I/O time is separate."),
                ("Sending the process back to the head of the queue", "A process finishing I/O joins the tail of the ready queue."),
                ("Forgetting overlap", "While one process is in I/O the CPU runs another; do not add burst times sequentially.")],
         quick=[("A process that finishes its I/O joins", ["the tail of the ready queue", "the head of the queue", "the running state", "the device queue"], 0, "It has to wait its turn."),
                ("CPU utilisation is", ["CPU busy time / elapsed time", "I/O time / total", "processes / time", "burst / quantum"], 0, "The fraction of time the CPU works."),
                ("Waiting time excludes", ["time spent doing I/O", "time in the ready queue", "time after preemption", "time before first run"], 0, "I/O is not ready-queue time."),
                ("Multiprogramming helps because", ["the CPU runs others during I/O", "I/O is faster", "bursts get shorter", "memory grows"], 0, "That is overlap.")],
         summary=["Processes alternate CPU and I/O bursts; the CPU runs others while one waits for I/O.", "After I/O completion a process joins the tail of the ready queue.", "Waiting time counts ready-queue time only.", "Same-instant events are queued in PID order unless stated otherwise.", "CPU utilisation = busy time / elapsed time; idle when the ready queue is empty."],
         subs=["CPU and I/O bursts"], weight=3)

A.lesson("os-rt", "Real-time scheduling: rate monotonic and EDF",
         key="Real-time tasks must finish by deadlines. For periodic tasks with execution time C and period T, the utilisation is U = Σ C/T. Earliest deadline first (EDF) schedules the task with the nearest deadline and is optimal: it works whenever U ≤ 1. Rate-monotonic (RM) gives fixed priorities by period; it is guaranteed to work when U ≤ n(2^{1/n} − 1).",
         analogy=("📬", "Mail with delivery dates", "EDF always handles the letter due soonest. RM gives a fixed rule: the letter type that arrives most often is always handled first, which is simple but cannot use the whole day perfectly."),
         defs=[("Periodic task", "A task that releases a job every T time units, each job needing C units of CPU time before its deadline."),
               ("Rate-monotonic (RM) scheduling", "A fixed-priority preemptive policy in which a task with a shorter period gets a higher priority."),
               ("Earliest deadline first (EDF)", "A dynamic-priority preemptive policy that always runs the ready job whose absolute deadline is earliest."),
               ("CPU utilisation of a task set", "The sum over all tasks of Cᵢ/Tᵢ.")],
         parts=[dict(h="Utilisation and the schedulability tests", md="""For tasks with deadline = period (unless stated otherwise):

| Policy | Priority | Schedulable if |
|---|---|---|
| EDF | dynamic (nearest deadline) | **U ≤ 1** (necessary and sufficient) |
| RM | static (shorter period higher) | **sufficient:** U ≤ n(2^{1/n} − 1); **necessary:** U ≤ 1 |

The RM bound is 1 for n = 1, 0.828 for n = 2, 0.780 for n = 3 and falls to ln 2 ≈ 0.693 as n grows. A set above the bound but at or below 1 *may or may not* be RM-schedulable: simulate to decide. Harmonic periods (each a multiple of the previous) are schedulable up to U = 1 under RM."""),
                 dict(h="Simulating", md="""Work over the **hyperperiod** = LCM of the periods. Under RM, at every instant run the ready job of the task with the shortest period; a new release of a higher-priority task preempts. Under EDF, compare absolute deadlines of ready jobs (the deadline of the job released at time *kT* is (*k* + 1)*T*). A task set **misses a deadline** if a job still has remaining work at its deadline. In a Gantt chart, check each job's completion against its deadline. Ties in EDF may be broken in favour of the running job to save switches."""),
                 dict(h="Other points", md="""**Hard** real-time: a missed deadline is a failure; **soft**: tolerated. Admission control accepts a new task only if the schedulability test still passes. Deadline-monotonic scheduling (shorter *relative deadline* gets higher priority) generalises RM when deadlines differ from periods. **Priority inversion** is addressed with priority inheritance or ceilings. **Proportional-share** scheduling allots each application T shares of the total time, and admission control refuses more than the total.""")],
         examples=[Ex("EDF test", "Tasks (C, T): (2, 5), (4, 10), (1, 4). Is the set EDF-schedulable?", ["U = 2/5 + 4/10 + 1/4 = 0.4 + 0.4 + 0.25 = 1.05.", "U > 1, so no schedule exists."], "**No** (U = 1.05)", verify=lambda: "No (U = %.2f)" % (2 / 5 + 4 / 10 + 1 / 4)),
             Ex("RM bound", "Three tasks have U = 0.75. Is RM guaranteed to schedule them (bound for n = 3)?", ["Bound = 3(2^{1/3} − 1) = 0.7798.", "0.75 ≤ 0.7798, so yes."], "**Yes** (bound 0.780)", verify=lambda: "Yes (bound %.3f)" % (3 * (2 ** (1 / 3) - 1)) if 0.75 <= 3 * (2 ** (1 / 3) - 1) else "No"),
             Ex("Above the bound", "Tasks (C, T): (1, 3), (2, 5), (1, 15). U = 0.333 + 0.4 + 0.067 = 0.8 > 0.78. Simulate: is the set RM-schedulable? And EDF?", ["U ≤ 1, so EDF succeeds.", "A simulation of the hyperperiod 15 under RM shows each job meeting its deadline."], "RM **yes**, EDF **yes**", verify=lambda: "RM %s, EDF %s" % ("yes" if O.rt_sim([(1, 3), (2, 5), (1, 15)], "rm") else "no", "yes" if O.rt_sim([(1, 3), (2, 5), (1, 15)], "edf") else "no"))],
         traps=[("RM bound is necessary", "It is only sufficient: a set above the bound can still be schedulable; simulate it."),
                ("EDF needs U < 1", "EDF handles U up to and including 1."),
                ("A shorter period means lower priority in RM", "RM gives the SHORTEST period the highest priority.")],
         quick=[("EDF is schedulable if and only if", ["U ≤ 1", "U ≤ 0.69", "U < 0.5", "U = 1 exactly"], 0, "It is optimal for uniprocessors."),
                ("RM assigns the highest priority to the task with", ["the shortest period", "the longest period", "the largest C", "the earliest arrival"], 0, "Higher rate, higher priority."),
                ("As n grows, the RM utilisation bound tends to", ["ln 2 ≈ 0.693", "1", "0.5", "0"], 0, "n(2^{1/n} − 1) → ln 2."),
                ("The hyperperiod of tasks with periods 4, 6 and 12 is", ["12", "24", "6", "72"], 0, "The LCM.")],
         summary=["Utilisation U = Σ C/T; EDF schedules iff U ≤ 1.", "RM: fixed priority by period; sufficient bound n(2^{1/n} − 1), falling to ln 2.", "Above the RM bound simulate over the hyperperiod (LCM of the periods).", "Harmonic periods allow RM up to U = 1.", "Hard real-time must meet every deadline; soft tolerates misses."],
         subs=["Real-time scheduling"], weight=3)

A.lesson("os-mp", "Multiprocessor scheduling and comparing the algorithms",
         key="With several CPUs the scheduler must also decide where a process runs. Symmetric multiprocessing lets each CPU schedule itself from a shared or per-CPU ready queue; processor affinity keeps a process on one CPU to preserve its cache; load balancing moves work to idle CPUs. This lesson also compares all the single-CPU algorithms side by side.",
         analogy=("🧑‍🍳", "Several cooks in one kitchen", "Each cook pulls the next order from a shared rail (common queue) or from their own rail (per-CPU queue). A cook prefers to finish dishes whose ingredients are already on their bench (affinity)."),
         defs=[("Symmetric multiprocessing (SMP)", "An architecture in which every processor runs the scheduler and both kernel and user code."),
               ("Processor affinity", "The tendency to keep a process on the same CPU so that its cached data stay useful."),
               ("Load balancing", "Moving processes among CPUs so that none is idle while others are overloaded.")],
         parts=[dict(h="Multiprocessor issues", md="""**Asymmetric** multiprocessing makes one master CPU run the kernel and scheduling; the others run user code. **SMP** has each CPU self-schedule. With a **common ready queue** the queue is a shared structure needing locks (a bottleneck); with **per-CPU queues** there is little locking but the load can become unbalanced, so **load balancing** uses *push migration* (a task periodically moves work from busy to idle CPUs) and *pull migration* (an idle CPU takes work). Balancing defeats **affinity**: **soft affinity** tries to keep a process on its CPU, **hard affinity** forbids migration. Hyperthreading (several hardware threads per core) lets a core run another thread while one stalls on memory."""),
                 dict(h="Comparison of the algorithms", md="""| Algorithm | Preemptive | Starvation | Strength | Weakness |
|---|---|---|---|---|
| FCFS | no | no | simple | convoy effect |
| SJF | no | yes | min avg wait (non-preemptive) | needs burst estimate |
| SRTF | yes | yes | min avg wait overall | overhead, estimate |
| Priority | both | yes (aging fixes) | importance | inversion, starvation |
| Round robin | yes | no | bounded response | poor turnaround for equal jobs |
| Multilevel queue | between queues | yes | specialised policy | inflexible |
| MLFQ | yes | possible (aging) | adaptive | complex to tune |"""),
                 dict(h="Choosing an algorithm", md="""Batch systems care about throughput and turnaround (FCFS, SJF). Interactive systems care about response time (RR, MLFQ). Real-time systems need deadline guarantees (RM, EDF). General-purpose kernels use priority-based MLFQ variants (the Linux CFS is a fair-share scheduler based on virtual runtime; Windows uses a 32-level preemptive priority scheme). Simulation, queueing models and measurement are the ways to evaluate algorithms: *deterministic modelling* (a fixed workload) is what GATE numerical questions use.""")],
         examples=[Ex("Which algorithm?", "Which of FCFS, SJF, SRTF, RR gives the minimum average waiting time overall (known bursts)?", ["Preemption lets SRTF beat SJF, which already beats FCFS.", "RR is not optimised for waiting time."], "**SRTF**", verify=lambda: "SRTF"),
             Ex("Comparing the averages", "Same workload, all at 0, bursts 6, 8, 3. Compute the average waiting time for FCFS (order P1, P2, P3) and SJF.", ["FCFS waits 0, 6, 14 → 20/3 = 6.67.", "SJF order 3, 6, 8: waits 0, 3, 9 → 4."], "FCFS **6.67**, SJF **4**", verify=lambda: "FCFS %.2f, SJF %d" % (sum(O.metrics([(1, 0, 6), (2, 0, 8), (3, 0, 3)], O.fcfs([(1, 0, 6), (2, 0, 8), (3, 0, 3)]))[0]) / 3, sum(O.metrics([(1, 0, 6), (2, 0, 8), (3, 0, 3)], O.sjf_np([(1, 0, 6), (2, 0, 8), (3, 0, 3)]))[0]) / 3)),
             Ex("Affinity", "A process migrates between CPUs on every time slice. Why does its performance drop?", ["Its cached data stay in the old CPU's cache.", "The new CPU must reload them from memory, causing cache misses."], "**Cache is cold on each new CPU**", verify=lambda: "Cache is cold on each new CPU")],
         traps=[("SMP means one CPU schedules", "In SMP every CPU runs the scheduler; asymmetric multiprocessing has the master CPU."),
                ("Load balancing is free", "Migrating a process loses its cache contents, so balancing conflicts with affinity."),
                ("RR is best for everything", "RR is good for response but poor for turnaround of equal-length jobs.")],
         quick=[("Keeping a process on the same CPU for cache reasons is", ["processor affinity", "load balancing", "pull migration", "aging"], 0, "It preserves cache contents."),
                ("Which algorithm gives the minimum average waiting time overall?", ["SRTF", "FCFS", "RR", "multilevel queue"], 0, "Preemptive shortest remaining time."),
                ("In asymmetric multiprocessing", ["one master CPU runs the kernel", "all CPUs run the kernel", "no CPU runs the kernel", "CPUs share no memory"], 0, "The others run user code."),
                ("Which has no starvation but poor turnaround for equal jobs?", ["RR", "SJF", "SRTF", "priority"], 0, "All get regular turns.")],
         summary=["SMP: every CPU schedules itself; asymmetric: a master CPU does the kernel work.", "Common queue needs locks; per-CPU queues need load balancing (push and pull migration).", "Affinity keeps cache contents warm but conflicts with load balancing.", "SRTF has the least average waiting time; RR the bounded response; EDF/RM serve deadlines.", "Pick the algorithm by the goal: throughput, response or deadlines."],
         subs=["Algorithm comparison"], weight=2)
