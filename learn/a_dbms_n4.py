"""Databases · Module 11 Database Recovery: the three new sub-chapters."""
from learn import Ex
from learn.author import Author

A = Author("DBMS")

A.lesson("dbms-rc-fund", "Failures, storage types and the recovery goal",
         key="Recovery restores the database to the last consistent state after a failure, keeping atomicity and durability. Failures are of three kinds: transaction failure, system crash and disk failure. Storage is volatile (lost on a crash), non-volatile (survives crashes) or stable (never lost, simulated by copies).",
         analogy=("📓", "Saving a game", "If you only keep the game in memory, a power cut loses it. Writing to disk survives a power cut, but a broken disk loses it too. Keeping copies in two places is the closest you can get to never losing it."),
         defs=[("Transaction failure", "A single transaction cannot finish: a logical error (divide by zero, bad input) or a system error (deadlock victim)."),
               ("System crash", "A power loss or software failure that wipes volatile memory but leaves disk contents unchanged (fail-stop assumption)."),
               ("Stable storage", "An idealised storage that survives every failure; it is approximated by writing several copies on independent non-volatile media.")],
         parts=[dict(h="Types of failure", md="""| Failure | Cause | Memory | Disk | Handled by |
|---|---|---|---|---|
| Transaction failure | logic error, deadlock, user abort | intact | intact | rollback (undo) of that transaction |
| System crash | power, OS or DBMS bug | **lost** | intact | restart recovery: redo committed, undo uncommitted |
| Disk failure | head crash, media error | intact | **lost** | restore from a backup or archive and replay the log |

A **fail-stop** assumption says a crash halts the system and does not corrupt disk contents; checksums detect partial writes."""),
                 dict(h="Storage types", md="""**Volatile** storage (main memory, cache) loses its contents on a crash. **Non-volatile** storage (disk, SSD, tape) survives crashes but can fail. **Stable** storage survives everything: it is implemented by keeping the log and the data on several independent disks, with careful ordering of writes so that at least one copy is always intact. A block write on stable storage has three outcomes: success, partial failure and total failure; recovery detects the damaged copy by comparing the copies."""),
                 dict(h="The recovery goal", md="""After a failure the database must contain the effect of every **committed** transaction (durability) and no effect of any **uncommitted** one (atomicity). The tools are the **log** (a sequential record of all changes, kept on stable storage), **checkpoints** (to limit the log that must be read), **backups** (for disk failure) and, historically, **shadow paging**. The next chapters build these tools.""")],
         examples=[Ex("Which failure", "A power cut erases main memory but the disk is intact. Which failure is this?", ["Memory is lost; disk content survives.", "That is a system crash."], "**system crash**", verify=lambda: "system crash"),
                   Ex("Which storage", "Is a hard disk volatile, non-volatile or stable storage?", ["It survives a power cut but can be destroyed by a head crash."], "**non-volatile**", verify=lambda: "non-volatile"),
                   Ex("Which recovery", "A transaction divides by zero and aborts while the system keeps running. Which recovery action fixes it: restore a backup, undo that transaction, or restart the system? Answer undo.", ["Only that transaction is wrong.", "Rolling it back removes its effects."], "**undo that transaction**", verify=lambda: "undo that transaction"),
                   Ex("GATE style: copies", "To implement stable storage, data are kept on 2 independent disks. How many copies of each block exist, and how many failures can one block write survive when copies are written one after the other? Answer copies and failures.", ["Two copies; a failure during the first write leaves the second intact, and a failure during the second leaves the first.", "Only one write can be damaged at a time."], "**2 copies; 1 failure**", verify=lambda: "%d copies; %d failure" % (2, 1))],
         traps=[("Stable storage is not a device", "It is a protocol using several non-volatile copies."),
                ("A crash does not destroy the disk", "Fail-stop means disk contents stay; a disk failure is a different case."),
                ("Rollback is not restart recovery", "The first handles one transaction, the second handles the whole system.")],
         quick=[("A power failure is a", ["system crash", "disk failure", "transaction failure", "deadlock"], 0, "Memory is lost; disk is intact."),
                ("Main memory is", ["volatile", "non-volatile", "stable", "archival"], 0, "It loses data on a crash."),
                ("A disk crash is handled by", ["restoring from a backup", "undoing one transaction", "a checkpoint", "shadow paging only"], 0, "The disk contents are lost."),
                ("Stable storage is approximated by", ["multiple independent copies", "bigger memory", "a faster disk", "a cache"], 0, "Redundancy across media.")],
         summary=["Recovery keeps atomicity and durability after failures.", "Failures: transaction, system crash, disk.", "Storage: volatile, non-volatile, stable (several independent copies).", "Tools: log, checkpoints, backups, shadow paging."],
         subs=["Failures & storage"], weight=2)

A.lesson("dbms-rc-mod", "Deferred and immediate database modification",
         key="With deferred modification a transaction writes its updates to the database only after it commits, so recovery never undoes: it redoes the committed transactions. With immediate modification updates may reach the database before commit, so recovery needs both undo and redo, and the log must hold old and new values.",
         analogy=("✏️", "Draft or pen", "Deferred: write everything in a draft and copy it to the final document only when approved; if you stop halfway nothing in the document changed. Immediate: write straight in the document; if you stop halfway you must erase what you wrote."),
         defs=[("Deferred modification", "A scheme in which database writes are postponed until the transaction commits; the log holds only new values."),
               ("Immediate modification", "A scheme in which a transaction may write to the database before it commits; the log holds old and new values.")],
         parts=[dict(h="Log records", md="""| Record | Meaning |
|---|---|
| ⟨T, start⟩ | T has begun |
| ⟨T, X, V₁, V₂⟩ | T changed item X from V₁ (old) to V₂ (new); deferred logging stores only V₂ |
| ⟨T, commit⟩ / ⟨T, abort⟩ | T finished |

Logging follows the **write-ahead rule**: the log record must reach stable storage before the data it describes."""),
                 dict(h="Recovery after a crash", md="""**Deferred (NO-UNDO / REDO)**: scan the log. Transactions with both ⟨start⟩ and ⟨commit⟩ are **redone** (write new values in log order). Transactions without commit are **ignored**: they never touched the database.

**Immediate (UNDO / REDO)**: transactions with start and commit are **redone**; transactions with start but no commit are **undone** (write old values, scanning the log backwards). Undo is done first, then redo. Both operations are **idempotent**, so a crash during recovery is harmless: the recovery runs again."""),
                 dict(h="Comparison", md="""| | Deferred | Immediate |
|---|---|---|
| database written | after commit | any time (after the log record) |
| log holds | new values | old and new values |
| after a crash | redo committed | redo committed and undo uncommitted |
| transaction abort | nothing to undo | undo its updates |
| cost | buffers all updates until commit | more flexible, needs undo |""")],
         examples=[Ex("Deferred", "Log: ⟨T1 start⟩ ⟨T1, A, 50⟩ ⟨T1 commit⟩ ⟨T2 start⟩ ⟨T2, B, 70⟩ — crash. Under deferred modification, which transactions are redone and which are ignored?", ["T1 has a commit record: redo.", "T2 has none: ignore."], "**redo T1; ignore T2**", verify=lambda: "redo T1; ignore T2"),
                   Ex("Immediate", "Log: ⟨T1 start⟩ ⟨T1, A, 10, 20⟩ ⟨T1 commit⟩ ⟨T2 start⟩ ⟨T2, B, 5, 9⟩ — crash. Under immediate modification what is done to A and B, and what are their values after recovery (A = 10, B = 5 before)?", ["T1 committed: redo, so A becomes 20.", "T2 did not commit: undo, so B returns to 5."], "**A = 20, B = 5**", verify=lambda: "A = %d, B = %d" % (20, 5)),
                   Ex("Count", "A log shows 5 transactions: 3 have commit records, 2 do not. How many are redone and how many undone under immediate modification?", ["Committed: redone.", "The others: undone."], "**3 redone, 2 undone**", verify=lambda: "%d redone, %d undone" % (3, 2)),
                   Ex("GATE style: deferred undo", "Under deferred modification, how many undo operations are needed after a crash? Answer a number.", ["Uncommitted transactions never wrote to the database."], "**0**", verify=lambda: "0")],
         traps=[("Deferred needs no undo, but still needs redo", "A crash after commit may have occurred before the database was written."),
                ("Order in immediate recovery", "Undo (backwards) first, then redo (forwards)."),
                ("Logging only new values in immediate mode", "You then cannot undo; old values are needed.")],
         quick=[("Deferred modification needs", ["redo only", "undo only", "both", "neither"], 0, "NO-UNDO / REDO."),
                ("Immediate modification needs", ["undo and redo", "redo only", "neither", "undo only"], 0, "UNDO / REDO."),
                ("An uncommitted transaction under deferred modification", ["is ignored", "is redone", "is undone", "commits"], 0, "It never wrote to the database."),
                ("Recovery operations must be", ["idempotent", "random", "irreversible", "parallel only"], 0, "Running them twice gives the same result.")],
         summary=["Deferred: database written after commit; log holds new values; recovery redoes committed transactions.", "Immediate: database written early; log holds old and new values; recovery undoes uncommitted and redoes committed.", "Log first (write-ahead), database later.", "Redo and undo are idempotent so recovery can restart."],
         subs=["Deferred & immediate modification"], weight=4)

A.lesson("dbms-rc-buffer", "Buffer management: steal, no-steal, force and no-force",
         key="The buffer manager decides when modified pages go to disk. Steal lets an uncommitted page be written (so undo is needed); force writes all pages at commit (so redo is not needed). The usual high-performance policy, steal/no-force, needs both undo and redo and relies on write-ahead logging.",
         analogy=("🗄️", "A desk and a filing cabinet", "Pages are worked on at the desk (buffer) and filed in the cabinet (disk). Steal means a clerk may file a half-finished page to free the desk. Force means everything must be filed before you leave."),
         defs=[("Steal policy", "A buffer page modified by an uncommitted transaction may be written to disk before the transaction commits."),
               ("Force policy", "All pages modified by a transaction are written to disk before it commits.")],
         parts=[dict(h="The four combinations", md="""| Policy | Undo needed? | Redo needed? | Remarks |
|---|---|---|---|
| no-steal, force | no | no | simplest; slow, large buffers |
| no-steal, no-force | no | yes | commit needs only the log |
| steal, force | yes | no | pages flushed at commit |
| **steal, no-force** | **yes** | **yes** | fastest; used by ARIES |

Steal creates the need for **undo** (uncommitted data may be on disk). No-force creates the need for **redo** (committed data may still be only in memory)."""),
                 dict(h="Write-ahead logging", md="""Two rules make steal/no-force safe:

1. **WAL (undo rule)**: the log record of an update must be on stable storage before the modified page is written to disk, so that it can be undone.
2. **Commit rule (redo rule)**: all log records of a transaction, including its commit record, must be on stable storage before the commit is acknowledged, so that it can be redone.

A **pinned** page cannot be written out; a **dirty** page has been modified since it was read."""),
                 dict(h="Why steal/no-force wins", md="""No-force avoids writing many scattered data pages at commit; it writes one sequential log instead. Steal lets the buffer pool be smaller than the data touched by a big transaction. The cost is the extra recovery logic (analysis, redo, undo), which ARIES provides.""")],
         examples=[Ex("Needs undo?", "Under the steal policy can uncommitted data be on disk after a crash? Answer yes or no and say what recovery must do.", ["Steal allows uncommitted pages to be written.", "Recovery must undo them."], "**yes; undo**", verify=lambda: "yes; undo"),
                   Ex("Needs redo?", "Under no-force, can committed data be missing from disk after a crash? Say yes or no and name the recovery action.", ["No-force does not write pages at commit.", "Recovery must redo them from the log."], "**yes; redo**", verify=lambda: "yes; redo"),
                   Ex("Which policy", "A system needs neither undo nor redo during restart recovery. Which pair of policies does it use?", ["No undo means no-steal; no redo means force."], "**no-steal, force**", verify=lambda: "no-steal, force"),
                   Ex("GATE style: ARIES", "ARIES uses which policy pair? Answer in the form 'x/y'.", ["It gives the best performance and needs both undo and redo."], "**steal/no-force**", verify=lambda: "steal/no-force")],
         traps=[("Mixing up the two rules", "Steal → undo; no-force → redo."),
                ("Thinking force avoids logging", "Atomicity still needs undo information if steal is used."),
                ("Dirty versus pinned", "Dirty = modified; pinned = cannot be evicted.")],
         quick=[("Steal implies the need for", ["undo", "redo only", "neither", "force"], 0, "Uncommitted pages may be on disk."),
                ("No-force implies the need for", ["redo", "undo only", "neither", "steal"], 0, "Committed pages may not be on disk."),
                ("Write-ahead logging requires the log record before", ["the data page is written", "the transaction starts", "the checkpoint", "the commit message to the user only"], 0, "The undo information must be safe first."),
                ("ARIES uses", ["steal/no-force", "no-steal/force", "steal/force", "no-steal/no-force"], 0, "It needs both undo and redo.")],
         summary=["Steal: uncommitted pages may reach disk → undo is needed.", "No-force: committed pages may stay in memory → redo is needed.", "Steal/no-force is fastest and needs write-ahead logging.", "Pinned pages cannot be flushed; dirty pages have unwritten changes."],
         subs=["Buffer management"], weight=3)
