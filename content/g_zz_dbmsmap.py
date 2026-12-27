"""Databases (14 modules x 5 chapters): moves every question group written for the first Databases rewrite into its new chapter.
   Groups whose (topic, sub-chapter) is not listed here were written directly for the new structure and are left alone."""
from content import kit

RM, ER, RA, SQ, ASQ, FD, NF, ST, IX, TX, CC, RC = ("Relational Model & Integrity", "ER Model", "Relational Algebra & Calculus", "SQL Fundamentals", "Advanced SQL",
                                                      "Functional Dependencies", "Normal Forms & Decomposition", "Storage & File Organization", "Indexing & B+ Trees",
                                                      "Transactions & Schedules", "Concurrency Control", "Recovery")
MAP = {
    (RM, "DBMS architecture"): "Data Abstraction & Independence", (RM, "Relational concepts"): "Relational Model", (RM, "Keys"): "Keys",
    (RM, "Integrity constraints"): "Integrity Constraints", (RM, "Referential integrity"): "Integrity Constraints",
    (ER, "Entities & attributes"): "Entities", (ER, "Cardinality & participation"): "ER Constraints", (ER, "Weak entities"): "Advanced ER Model",
    (ER, "Specialization & aggregation"): "Advanced ER Model", (ER, "Attributes to columns"): "Attribute Mapping",
    (ER, "ER to relational mapping"): "Relationship Mapping", (ER, "Merging tables"): "Mapping Problems",
    (RA, "Selection & projection"): "Basic Operations", (RA, "Set operations"): "Set Operations", (RA, "Joins"): "Joins", (RA, "Join size bounds"): "Joins",
    (RA, "Division"): "Advanced Operations", (RA, "Equivalences & optimisation"): "Advanced Operations", (RA, "Aggregation & grouping"): "Advanced Operations",
    (RA, "Tuple relational calculus"): "Relational Calculus", (RA, "Domain relational calculus"): "Relational Calculus", (RA, "Safe expressions & expressive power"): "Relational Calculus",
    (SQ, "DDL & constraints"): "SQL Fundamentals", (SQ, "SELECT & filtering"): "SQL Fundamentals", (SQ, "Aggregation & grouping"): "SQL Aggregation",
    (SQ, "Joins in SQL"): "SQL Joins & Set Operations", (SQ, "Set operations & duplicates"): "SQL Joins & Set Operations",
    (ASQ, "NULLs & three-valued logic"): "NULL Values", (ASQ, "Subqueries"): "Subqueries", (ASQ, "Classic query patterns"): "Advanced SQL",
    (ASQ, "Which query is correct"): "Advanced SQL", (ASQ, "Triggers & views"): "Advanced SQL", (ASQ, "Programmatic SQL"): "Advanced SQL",
    (FD, "Armstrong's axioms"): "Armstrong's Axioms", (FD, "Attribute closure"): "Closure", (FD, "Candidate keys"): "Candidate Keys", (FD, "Canonical cover & equivalence"): "Minimal Cover",
    (NF, "Anomalies & 1NF"): "Anomalies & Redundancy", (NF, "1NF and 2NF"): "1NF & 2NF", (NF, "3NF"): "Third Normal Form", (NF, "BCNF"): "Boyce-Codd Normal Form",
    (NF, "MVD & 4NF"): "Higher Normal Forms", (NF, "Lossless-join decomposition"): "Lossless Decomposition", (NF, "Dependency preservation"): "Dependency Preservation",
    (NF, "Decomposition algorithms"): "Decomposition Algorithms",
    (ST, "Disk access time"): "Storage Fundamentals", (ST, "Disk capacity"): "Storage Fundamentals", (ST, "Records, blocks & file size"): "Storage Fundamentals",
    (ST, "File organisations"): "File Organization", (ST, "Static hashing"): "Hashing", (ST, "Extendible & linear hashing"): "Hashing",
    (IX, "Single-level indexes"): "Indexing", (IX, "Multilevel indexes"): "Indexing", (IX, "B-trees"): "B-Trees & B+ Trees", (IX, "B+ tree structure"): "B-Trees & B+ Trees",
    (IX, "B+ tree insertion"): "B-Trees & B+ Trees", (IX, "B+ tree deletion & range search"): "B-Trees & B+ Trees",
    (TX, "ACID & transaction states"): "Transaction Fundamentals", (TX, "Conflict serializability"): "Serializability", (TX, "Counting schedules"): "Serializability",
    (TX, "View serializability"): "Serializability", (TX, "Serializability classes"): "Serializability", (TX, "Recoverability"): "Recoverability of Schedules",
    (TX, "Cascading aborts"): "Recoverability of Schedules", (TX, "Isolation levels & anomalies"): "Lock-Based Protocols",
    (CC, "Two-phase locking"): "Lock-Based Protocols", (CC, "2PL facts"): "Lock-Based Protocols", (CC, "Deadlock detection"): "Concurrency Protocols",
    (CC, "Wait-die & wound-wait"): "Concurrency Protocols", (CC, "Timestamp ordering"): "Concurrency Protocols", (CC, "Granularity, MVCC & optimistic control"): "Concurrency Protocols",
    (RC, "Logging & WAL concepts"): "Log-Based Recovery", (RC, "Log-based recovery"): "Checkpointing", (RC, "ARIES & shadow paging"): "Recovery Techniques",
}
for g in kit.REG + kit.CUR:
    if g["subject"] == "DBMS" and (g["topic"], g["sub"]) in MAP:
        g["topic"] = MAP[(g["topic"], g["sub"])]
