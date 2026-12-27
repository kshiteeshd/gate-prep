"""Operating Systems · Module 3 (CPU scheduling): curated conceptual questions."""
from content.kit import C

S = "OS"

C(S, "Scheduling Fundamentals", "Scheduling criteria", [
    ("e", 1, "s", "Turnaround time of a process is", ["completion time − arrival time", "burst time − arrival time", "time spent in the ready queue", "time to first response"], 0, "It is the total time in the system."),
    ("e", 1, "s", "Waiting time is the time a process spends in the", ["ready queue", "running state", "terminated state", "I/O device"], 0, "Only ready-queue time counts."),
    ("m", 1, "s", "Response time is measured from submission until", ["the first response (first CPU allocation)", "completion", "the last I/O", "the end of the quantum"], 0, "Important for interactive systems."),
    ("m", 1, "s", "Which of these should be maximised by a CPU scheduler?", ["Throughput", "Waiting time", "Turnaround time", "Response time"], 0, "The others are to be minimised."),
    ("m", 1, "s", "In a preemptive scheduler the transition running → ready can be caused by", ["a timer interrupt or a higher-priority arrival", "an I/O request", "process termination", "a page fault only"], 0, "Preemption removes the CPU from a running process."),
    ("m", 1, "s", "Which event always requires a scheduling decision even in a non-preemptive system?", ["A running process terminates", "A process arrives", "A timer interrupt", "An I/O completes"], 0, "The CPU becomes free."),
    ("m", 1, "s", "The module that gives control of the CPU to the process chosen by the short-term scheduler is the", ["dispatcher", "loader", "linker", "pager"], 0, "It performs the context switch."),
    ("m", 1, "s", "An I/O-bound process typically has", ["many short CPU bursts", "a few very long CPU bursts", "no CPU burst", "only one burst"], 0, "It uses the CPU briefly between I/O requests."),
    ("m", 1, "s", "The CPU–I/O burst cycle shows that process execution consists of", ["alternating CPU bursts and I/O waits", "only CPU bursts", "only I/O waits", "random page faults"], 0, "Every process alternates between the two."),
    ("h", 2, "s", "A process arrives at 2, first runs at 7 and completes at 20 with burst 9. Its response time and waiting time are", ["5 and 9", "5 and 13", "7 and 9", "18 and 9"], 0, "Response = 7 − 2 = 5; waiting = 20 − 2 − 9 = 9."),
    ("m", 1, "m", "Which criteria should be minimised? (select all)", ["Turnaround time", "Waiting time", "Response time", "CPU utilisation"], [0, 1, 2], "Utilisation is to be maximised."),
    ("m", 1, "s", "Throughput is defined as", ["the number of processes completed per unit time", "the CPU idle time", "the average burst length", "the quantum length"], 0, "A measure of work done."),
])

C(S, "FCFS, SJF & SRTF", "FCFS", [
    ("e", 1, "s", "FCFS scheduling is", ["non-preemptive", "preemptive", "priority-based", "time-sliced"], 0, "The running process keeps the CPU until it blocks or ends."),
    ("e", 1, "s", "The convoy effect is associated with", ["FCFS", "round robin", "SRTF", "multilevel feedback"], 0, "Short jobs wait behind a long one."),
    ("m", 1, "s", "Which statement about FCFS is correct?", ["No process can starve", "It minimises average waiting time", "It is best for interactive systems", "It needs burst estimates"], 0, "Every process eventually reaches the head of the queue."),
    ("m", 1, "s", "FCFS is implemented with", ["a FIFO queue", "a stack", "a priority heap", "a hash table"], 0, "First in, first out."),
    ("m", 1, "s", "Compared with other algorithms, the average waiting time under FCFS is", ["often long and order-dependent", "always the minimum", "always zero", "independent of arrival order"], 0, "A long job at the front delays all."),
    ("h", 2, "s", "Three jobs with bursts 3, 6 and 9 arrive at time 0. If they are served FCFS in the order 9, 6, 3, the average waiting time is", ["9", "5", "6", "12"], 0, "Waits 0, 9 and 15 sum to 24; 24/3 = 8, wait: 0 + 9 + 15 = 24 → 8."),
])

C(S, "FCFS, SJF & SRTF", "SJF", [
    ("e", 1, "s", "Non-preemptive SJF selects the process with the", ["shortest next CPU burst", "earliest arrival", "highest priority", "longest burst"], 0, "Among the arrived processes."),
    ("m", 1, "s", "SJF is optimal in the sense that it gives the minimum", ["average waiting time (among non-preemptive algorithms)", "average response time of all", "number of context switches", "turnaround of the longest job"], 0, "By the exchange argument."),
    ("m", 1, "s", "The main difficulty in implementing SJF is", ["knowing the length of the next CPU burst", "implementing a queue", "preempting", "context switching"], 0, "It must be predicted."),
    ("m", 1, "s", "The next burst is predicted using", ["exponential averaging of previous bursts", "the arrival time", "the process id", "the memory size"], 0, "τₙ₊₁ = α·tₙ + (1 − α)·τₙ."),
    ("m", 1, "s", "In exponential averaging with α = 0, the prediction", ["ignores the recent bursts and stays at the initial value", "equals the last burst", "is always zero", "is the average of all"], 0, "τₙ₊₁ = τₙ."),
    ("m", 1, "s", "SJF can lead to", ["starvation of long processes", "starvation of short processes", "deadlock", "thrashing"], 0, "Short jobs keep being chosen first."),
])

C(S, "FCFS, SJF & SRTF", "SRTF", [
    ("e", 1, "s", "SRTF is the", ["preemptive version of SJF", "non-preemptive version of SJF", "preemptive FCFS", "version of round robin"], 0, "It preempts when a shorter job arrives."),
    ("m", 1, "s", "SRTF compares a newly arrived process's burst with the running process's", ["remaining time", "original burst", "arrival time", "priority"], 0, "Remaining time is the key."),
    ("m", 1, "s", "Which scheduling algorithm gives the minimum average waiting time for a given set of processes with known bursts?", ["SRTF", "FCFS", "RR", "Priority"], 0, "It is optimal among all schedulers."),
    ("m", 1, "s", "A disadvantage of SRTF compared with SJF is", ["more context switches", "longer average waiting time", "no starvation", "no need for burst estimates"], 0, "Each shorter arrival can preempt."),
    ("h", 2, "s", "Under SRTF, P1 (arrives 0, burst 6) is running at time 2 and P2 arrives with burst 4. What happens?", ["P2 preempts P1, since 4 equals P1's remaining time of 4 only if strictly less is required it does not", "P2 preempts P1 because 4 < 6", "P1 continues because P2 arrived later", "Both run in parallel"], 0, "At time 2, P1's remaining time is 6 − 2 = 4. P2's burst 4 is not strictly smaller, so no preemption occurs."),
])

C(S, "Priority & Round Robin", "Priority scheduling", [
    ("e", 1, "s", "A problem with priority scheduling is", ["starvation of low-priority processes", "no preemption", "high memory use", "no scheduling decision"], 0, "High-priority work can keep them waiting."),
    ("e", 1, "s", "Aging is the technique of", ["gradually increasing the priority of waiting processes", "decreasing priority with CPU use", "increasing the quantum", "terminating old processes"], 0, "It prevents starvation."),
    ("m", 1, "s", "SJF is a special case of priority scheduling where the priority is", ["the predicted next burst length (shorter = higher)", "the arrival time", "the memory size", "the process id"], 0, "Smaller burst, higher priority."),
    ("m", 1, "s", "Priority inversion occurs when", ["a high-priority process waits for a resource held by a low-priority process that is preempted by a medium-priority one", "two processes have the same priority", "the CPU is idle", "priorities are reversed by the user"], 0, "The solution is priority inheritance."),
    ("m", 1, "s", "Priority inheritance solves", ["priority inversion", "starvation", "thrashing", "deadlock"], 0, "The lock holder inherits the waiter's priority."),
    ("m", 1, "s", "In preemptive priority scheduling, a newly arrived process with higher priority than the running one", ["takes the CPU immediately", "waits for the running one to finish", "is rejected", "shares the CPU"], 0, "That is what preemption means."),
    ("m", 1, "s", "Processes with equal priority are usually scheduled", ["FCFS", "randomly", "by largest burst", "in reverse order"], 0, "Arrival order within a priority."),
    ("h", 2, "s", "Which of the following can cause indefinite blocking of a process in priority scheduling?", ["A steady flow of higher-priority processes", "A long quantum", "A short burst", "Equal priorities"], 0, "That is starvation."),
])

C(S, "Priority & Round Robin", "Round Robin", [
    ("e", 1, "s", "Round robin scheduling is designed for", ["time-sharing systems", "batch systems", "real-time systems only", "embedded systems only"], 0, "It gives each user a turn."),
    ("m", 1, "s", "If the quantum of RR is very large, it behaves like", ["FCFS", "SJF", "priority", "SRTF"], 0, "No process is preempted."),
    ("m", 1, "s", "If the quantum is very small the main problem is", ["context-switch overhead", "starvation", "convoy effect", "deadlock"], 0, "Too much time is spent switching."),
    ("m", 1, "s", "With n processes and quantum q, the maximum waiting time before a process gets its next turn is", ["(n − 1)·q", "n·q", "q", "(n + 1)·q"], 0, "Everyone else may run first."),
    ("m", 1, "s", "Round robin never causes", ["starvation", "context switches", "preemption", "response-time bounds"], 0, "Every process gets regular turns."),
    ("m", 1, "s", "For processes of equal length arriving together, RR compared with FCFS gives", ["a worse average turnaround time", "a better average turnaround time", "the same turnaround", "no completions"], 0, "All jobs finish late."),
    ("h", 2, "s", "A process is preempted at the end of its quantum and moves to the", ["tail of the ready queue", "head of the ready queue", "waiting state", "terminated state"], 0, "It queues behind the other ready processes."),
])

C(S, "Multilevel Queues & MLFQ", "Multilevel queue", [
    ("e", 1, "s", "In multilevel queue scheduling a process is assigned to a queue", ["permanently, by its type", "by the quantum", "randomly at each run", "by its PID parity"], 0, "It never moves."),
    ("m", 1, "s", "A fixed-priority multilevel queue scheduler can cause", ["starvation of lower queues", "starvation of the top queue", "deadlock", "thrashing"], 0, "A lower queue runs only if all higher ones are empty."),
    ("m", 1, "s", "Between queues, a multilevel queue scheduler can use", ["fixed priority or time slicing", "FCFS only", "SJF only", "no policy"], 0, "Both exist."),
    ("m", 1, "s", "Different queues in a multilevel queue scheduler", ["may use different scheduling algorithms", "must all use RR", "must all use FCFS", "have no algorithm"], 0, "For example RR for foreground and FCFS for background."),
    ("m", 1, "s", "A foreground queue gets 80% of the CPU and a background queue 20%. In 10 seconds of CPU time the background queue gets", ["2 s", "8 s", "1 s", "5 s"], 0, "20% of 10 s."),
    ("m", 1, "s", "Which is a drawback of the multilevel queue algorithm?", ["It is inflexible because processes cannot change queues", "It has high scheduling overhead", "It cannot prioritise", "It needs burst estimates"], 0, "That inflexibility motivates feedback queues."),
    ("h", 2, "s", "In a two-queue system with fixed priority, a process of the lower queue is running when a higher-queue process arrives. The lower process is", ["preempted", "allowed to finish", "terminated", "moved to the higher queue"], 0, "The higher queue always takes precedence."),
    ("m", 1, "s", "System processes are usually placed in the", ["highest-priority queue", "lowest-priority queue", "batch queue", "no queue"], 0, "They are most important."),
])

C(S, "Multilevel Queues & MLFQ", "MLFQ", [
    ("e", 1, "s", "In a multilevel feedback queue, a process that uses its entire quantum is typically", ["moved to a lower-priority queue", "moved to a higher queue", "terminated", "kept in the same queue forever"], 0, "It looks CPU-bound."),
    ("m", 1, "s", "MLFQ tends to give good service to", ["I/O-bound and interactive processes", "CPU-bound processes only", "the longest jobs", "no one"], 0, "They never use a full quantum and stay at the top."),
    ("m", 1, "s", "Aging in MLFQ moves a process", ["from a lower queue to a higher queue after long waiting", "to a lower queue", "to memory", "to disk"], 0, "It prevents starvation."),
    ("m", 1, "s", "Which is NOT a parameter that defines an MLFQ scheduler?", ["The size of the main memory", "Number of queues", "Algorithm of each queue", "Rule to demote a process"], 0, "Memory size is not part of the scheduler definition."),
    ("m", 1, "s", "MLFQ approximates which algorithm without knowing burst lengths?", ["SJF", "FCFS", "RR only", "FIFO"], 0, "Short bursts finish in high queues."),
    ("m", 1, "s", "The bottom queue of an MLFQ is commonly", ["FCFS", "a priority queue by size", "SRTF", "empty always"], 0, "CPU-bound jobs run to completion."),
    ("h", 2, "s", "A newly arrived process enters", ["the highest-priority queue", "the lowest-priority queue", "a random queue", "the queue matching its burst"], 0, "It gets a chance for quick service."),
    ("m", 1, "s", "MLFQ is considered the most general scheduling algorithm because", ["it can be configured to emulate many other algorithms", "it needs no parameters", "it has no overhead", "it never preempts"], 0, "But it is also the most complex to tune."),
])

C(S, "Burst Cycles, I/O & Real-Time Scheduling", "CPU and I/O bursts", [
    ("e", 1, "s", "While one process performs I/O, the CPU can run another. This is the benefit of", ["multiprogramming", "paging", "spooling only", "swapping"], 0, "Overlap of CPU and I/O."),
    ("m", 1, "s", "When a process completes its I/O it", ["joins the ready queue", "runs immediately", "terminates", "goes to the device queue"], 0, "It must wait for the CPU again."),
    ("m", 1, "s", "Waiting time in CPU scheduling excludes", ["time spent doing I/O", "time in the ready queue", "time after preemption", "time before the first run"], 0, "I/O time is not ready-queue time."),
    ("m", 1, "s", "If the ready queue is empty while processes do I/O, the CPU is", ["idle", "busy with the OS only", "running at full speed", "switching to a new process"], 0, "No runnable work exists."),
    ("h", 2, "s", "A process has bursts CPU 3, I/O 5, CPU 2 and runs alone. Its completion time (arrival 0) is", ["10", "5", "8", "13"], 0, "3 + 5 + 2 = 10; the CPU idles during the I/O."),
    ("m", 1, "s", "A scheduler favouring short CPU bursts improves", ["I/O device utilisation", "memory utilisation only", "disk space", "network speed"], 0, "Short-burst processes quickly go back to I/O and keep devices busy."),
])

C(S, "Burst Cycles, I/O & Real-Time Scheduling", "Real-time scheduling", [
    ("e", 1, "s", "Earliest deadline first (EDF) assigns the CPU to the task with the", ["earliest absolute deadline", "shortest period", "longest burst", "highest PID"], 0, "A dynamic-priority policy."),
    ("e", 1, "s", "In rate-monotonic scheduling the task with the shortest period gets", ["the highest priority", "the lowest priority", "a random priority", "no priority"], 0, "Rate = 1/period."),
    ("m", 1, "s", "EDF can schedule a set of periodic tasks (deadline = period) on one CPU if and only if", ["total utilisation ≤ 1", "total utilisation ≤ 0.69", "every task period is equal", "there is only one task"], 0, "EDF is optimal."),
    ("m", 1, "s", "For n tasks the sufficient RM utilisation bound is", ["n(2^(1/n) − 1)", "1", "n/2", "ln n"], 0, "The Liu–Layland bound."),
    ("m", 1, "s", "The RM bound for large n approaches", ["about 0.693", "1", "0.5", "0"], 0, "ln 2."),
    ("m", 1, "s", "If utilisation of a task set exceeds the RM bound but not 1, then", ["RM may or may not be able to schedule it; simulate", "RM definitely fails", "RM definitely succeeds", "EDF fails"], 0, "The bound is only sufficient."),
    ("m", 1, "s", "Which statement about hard real-time systems is TRUE?", ["Missing a deadline is a system failure", "Deadlines are optional", "They need no scheduler", "They use virtual memory heavily"], 0, "Timing is part of correctness."),
    ("h", 2, "n", "Tasks (C, T) = (1, 4), (2, 6), (3, 12). What is the total utilisation as a percentage?", None, 83.33, "1/4 + 2/6 + 3/12 = 0.25 + 0.3333 + 0.25 = 0.8333.", 0.01),
    ("h", 2, "s", "Tasks (C, T) = (3, 5) and (3, 10) have U = 0.9. Which statement is right?", ["EDF schedules them; RM does not guarantee it by the bound", "Neither can schedule them", "RM is guaranteed by the bound", "EDF fails because U > 0.83"], 0, "U ≤ 1 so EDF works; 0.9 exceeds the two-task RM bound 0.828."),
])

C(S, "Burst Cycles, I/O & Real-Time Scheduling", "Algorithm comparison", [
    ("e", 1, "s", "Which algorithm is most suitable for an interactive time-sharing system?", ["Round robin", "FCFS", "Non-preemptive SJF", "Non-preemptive priority"], 0, "Bounded response time."),
    ("m", 1, "s", "Which algorithm can result in starvation?", ["SJF", "FCFS", "Round robin", "None of them"], 0, "Long jobs may wait forever."),
    ("m", 1, "s", "Which is TRUE about starvation?", ["Priority scheduling can cause it and aging prevents it", "FCFS causes it", "RR causes it", "It cannot happen"], 0, "Aging raises priority with waiting."),
    ("m", 1, "s", "Which of the following scheduling algorithms is non-preemptive?", ["FCFS", "SRTF", "Round robin", "Preemptive priority"], 0, "FCFS runs to completion."),
    ("m", 1, "m", "Which algorithms may cause starvation? (select all)", ["SJF", "SRTF", "Priority scheduling", "Round robin"], [0, 1, 2], "RR gives every process regular turns."),
    ("m", 1, "s", "In a multiprocessor, keeping a process on the same CPU improves performance because of", ["cache contents (processor affinity)", "memory size", "disk speed", "process priority"], 0, "Migration makes the cache cold."),
    ("m", 1, "s", "Push and pull migration are techniques for", ["load balancing", "deadlock avoidance", "paging", "interrupt handling"], 0, "They move processes among CPUs."),
    ("m", 1, "s", "In asymmetric multiprocessing", ["one processor handles all kernel work", "all processors share the scheduler", "no memory is shared", "processors have different instruction sets"], 0, "The master processor does the kernel work."),
    ("h", 2, "s", "A scheduler must minimise the average waiting time and burst lengths are known exactly. Which algorithm is best?", ["SRTF", "FCFS", "RR", "Priority with random priorities"], 0, "It is provably optimal."),
    ("m", 1, "s", "Which has the highest scheduling overhead per decision?", ["MLFQ", "FCFS", "Non-preemptive priority with fixed queue", "Batch FIFO"], 0, "It tracks queues, quanta and promotions."),
])
