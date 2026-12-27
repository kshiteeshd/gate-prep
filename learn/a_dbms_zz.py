"""Databases: the 14-module layout. Every lesson is authored in one of the a_dbms_* files; this file only decides where each one sits
(module = section, five chapters per module) and which question sub-chapters it draws on. Loaded last, so it can reorder everything."""
from learn.author import AUTHORED

LAYOUT = [
    ("1. DBMS Fundamentals", [
        ("Introduction to DBMS", "1.1 Introduction", ["dbms-intro"]),
        ("Database Users & DBA", "1.2 Database Users", ["dbms-users"]),
        ("DBMS Architecture (Tiers)", "1.3 DBMS Architecture", ["dbms-tiers"]),
        ("Data Abstraction & Independence", "1.4 Data Abstraction", ["dbms-abstraction"]),
        ("Database Languages & Schema", "1.5 Database Languages", ["dbms-lang"])]),
    ("2. ER Model", [
        ("Entities", "2.1 Entities", ["dbms-er-ent"]),
        ("Attributes", "2.2 Attributes", ["dbms-er-attr"]),
        ("Relationships", "2.3 Relationships", ["dbms-er-rel"]),
        ("ER Constraints", "2.4 Constraints", ["dbms-er-card"]),
        ("Advanced ER Model", "2.5 Advanced ER Model", ["dbms-er-weak", "dbms-er-isa"])]),
    ("3. ER-to-Relational Mapping", [
        ("Entity Mapping", "3.1 Entity Mapping", ["dbms-map-ent"]),
        ("Attribute Mapping", "3.2 Attribute Mapping", ["dbms-map-attr"]),
        ("Relationship Mapping", "3.3 Relationship Mapping", ["dbms-map-rel"]),
        ("Advanced Mapping", "3.4 Advanced Mapping", ["dbms-map-adv"]),
        ("Mapping Problems", "3.5 Mapping Problems", ["dbms-map-prob"])]),
    ("4. Relational Model & Integrity Constraints", [
        ("Relational Model", "4.1 Relational Model", ["dbms-rel-concepts"]),
        ("Relation Properties", "4.2 Relation Properties", ["dbms-rel-props"]),
        ("Keys", "4.3 Keys", ["dbms-keys"]),
        ("Integrity Constraints", "4.4 Integrity Constraints", ["dbms-integrity"]),
        ("NULL Values", "4.5 NULL Values", ["dbms-sql-null"])]),
    ("5. Relational Algebra & Calculus", [
        ("Basic Operations", "5.1 Basic Operations", ["dbms-ra-selproj"]),
        ("Set Operations", "5.2 Set Operations", ["dbms-ra-sets"]),
        ("Joins", "5.3 Joins", ["dbms-ra-joins"]),
        ("Advanced Operations", "5.4 Advanced Operations", ["dbms-ra-division", "dbms-ra-ext"]),
        ("Relational Calculus", "5.5 Relational Calculus", ["dbms-trc", "dbms-drc"])]),
    ("6. SQL", [
        ("SQL Fundamentals", "6.1 SQL Fundamentals", ["dbms-sql-ddl", "dbms-sql-select"]),
        ("SQL Aggregation", "6.2 Aggregation", ["dbms-sql-agg"]),
        ("SQL Joins & Set Operations", "6.3 Joins and Set Operations", ["dbms-sql-joins", "dbms-sql-sets"]),
        ("Subqueries", "6.4 Subqueries", ["dbms-sql-sub"]),
        ("Advanced SQL", "6.5 Advanced SQL", ["dbms-sql-views", "dbms-sql-patterns", "dbms-sql-prog"])]),
    ("7. Functional Dependencies & Keys", [
        ("Functional Dependencies", "7.1 Functional Dependencies", ["dbms-fd-def"]),
        ("Armstrong's Axioms", "7.2 Armstrong's Axioms", ["dbms-fd-axioms"]),
        ("Closure", "7.3 Closure", ["dbms-fd-closure"]),
        ("Candidate Keys", "7.4 Candidate Keys", ["dbms-fd-keys"]),
        ("Minimal Cover", "7.5 Minimal Cover", ["dbms-fd-cover"])]),
    ("8. Normalization", [
        ("Anomalies & Redundancy", "8.1 Introduction", ["dbms-nf-anomalies"]),
        ("1NF & 2NF", "8.2 First and Second Normal Forms", ["dbms-nf-2"]),
        ("Third Normal Form", "8.3 Third Normal Form", ["dbms-nf-3"]),
        ("Boyce-Codd Normal Form", "8.4 Boyce-Codd Normal Form", ["dbms-nf-bcnf"]),
        ("Higher Normal Forms", "8.5 Higher Normal Forms", ["dbms-nf-mvd", "dbms-nf-5nf"])]),
    ("9. Decomposition Properties", [
        ("Decomposition Fundamentals", "9.1 Decomposition Fundamentals", ["dbms-dec-fund"]),
        ("Lossless Decomposition", "9.2 Lossless and Lossy Decomposition", ["dbms-nf-lossless"]),
        ("Chase Algorithm", "9.3 Chase Algorithm", ["dbms-dec-chase"]),
        ("Dependency Preservation", "9.4 Dependency Preservation", ["dbms-dec-preserve"]),
        ("Decomposition Algorithms", "9.5 Decomposition Algorithms", ["dbms-dec-algo"])]),
    ("10. Transactions & Concurrency Control", [
        ("Transaction Fundamentals", "10.1 Transaction Fundamentals", ["dbms-tx-acid"]),
        ("Serializability", "10.2 Serializability", ["dbms-tx-cs", "dbms-tx-view"]),
        ("Recoverability of Schedules", "10.3 Recoverability of Schedules", ["dbms-tx-recover"]),
        ("Lock-Based Protocols", "10.4 Lock-Based Protocols", ["dbms-tx-iso", "dbms-cc-2pl"]),
        ("Concurrency Protocols", "10.5 Concurrency Protocols", ["dbms-cc-ts", "dbms-cc-deadlock", "dbms-cc-other"])]),
    ("11. Database Recovery", [
        ("Recovery Fundamentals", "11.1 Recovery Fundamentals", ["dbms-rc-fund"]),
        ("Log-Based Recovery", "11.2 Log-Based Recovery", ["dbms-rc-log"]),
        ("Database Modification", "11.3 Database Modification", ["dbms-rc-mod"]),
        ("Checkpointing", "11.4 Checkpointing", ["dbms-rc-checkpoint"]),
        ("Recovery Techniques", "11.5 Recovery Techniques", ["dbms-rc-aries", "dbms-rc-buffer"])]),
    ("12. File Organization & Indexing", [
        ("Storage Fundamentals", "12.1 Storage Fundamentals", ["dbms-st-disk", "dbms-st-records"]),
        ("File Organization", "12.2 File Organization", ["dbms-st-files"]),
        ("Indexing", "12.3 Indexing", ["dbms-ix-single", "dbms-ix-multi"]),
        ("B-Trees & B+ Trees", "12.4 B-Trees and B+ Trees", ["dbms-ix-btree", "dbms-ix-bplus"]),
        ("Hashing", "12.5 Hashing", ["dbms-st-hash"])]),
    ("13. Query Processing & Optimization", [
        ("Query Processing", "13.1 Query Processing", ["dbms-qp-steps"]),
        ("Query Cost Estimation", "13.2 Query Cost Estimation", ["dbms-qp-cost"]),
        ("Selection & Sorting", "13.3 Selection and Sorting", ["dbms-qp-select", "dbms-qp-sort"]),
        ("Join Algorithms", "13.4 Join Algorithms", ["dbms-qp-join", "dbms-qp-join2"]),
        ("Query Optimization", "13.5 Query Optimization", ["dbms-qp-opt", "dbms-qp-plans"])]),
    ("14. Advanced & Miscellaneous Concepts", [
        ("Distributed Databases", "14.1 Distributed Databases", ["dbms-ad-dist"]),
        ("Distributed Transactions", "14.2 Distributed Transactions", ["dbms-ad-2pc"]),
        ("Database Security", "14.3 Database Security", ["dbms-ad-sec"]),
        ("Modern Databases", "14.4 Modern Databases", ["dbms-ad-nosql"]),
        ("Data Warehousing", "14.5 Data Warehousing", ["dbms-ad-dw"])]),
]

SUBS = {"dbms-er-card": ["Cardinality & participation"]}   # slug -> question sub-chapters, where they differ from what the lesson was written with (filled by the n-files)

_by = {it[1]["slug"]: it[1] for it in AUTHORED["DBMS"] if it[0] == "lesson"}
_items = []
for _sec, _chs in LAYOUT:
    _items.append(("sec", _sec))
    for _topic, _name, _slugs in _chs:
        _items.append(("ch", _topic, _name))
        for _s in _slugs:
            if _s in _by:
                if _s in SUBS:
                    _by[_s]["subs"] = SUBS[_s]
                _items.append(("lesson", _by[_s]))
AUTHORED["DBMS"][:] = _items
