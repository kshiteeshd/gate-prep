"""Databases · extra curated questions for the shorter chapters."""
from content.kit import C

S = "DBMS"

C(S, "Introduction to DBMS", "Database & DBMS", [
    ("e", 1, "s", "Which is an advantage of a database approach over file processing?", ["Program-data independence", "Cheaper for one small program", "No need for design", "No need for backups"], 0, "Programs no longer depend on the file formats."),
    ("e", 1, "s", "Keeping the same customer address in many files causes", ["inconsistency when only some copies are updated", "faster queries", "automatic validation", "stronger security"], 0, "Copies drift apart."),
    ("m", 1, "s", "The collection of the database, the DBMS software and the application programs is called", ["a database system", "a schema", "a data dictionary", "a view"], 0, "The three together form the system."),
    ("m", 1, "s", "Which feature of a DBMS protects data when two users change it simultaneously?", ["Concurrency control", "Data compression", "Normalisation", "Indexing"], 0, "Locks or timestamps coordinate transactions."),
    ("m", 1, "m", "Select the problems of file-processing systems that a DBMS solves.", ["Data redundancy and inconsistency", "Difficulty in accessing data with new queries", "Concurrent-access anomalies", "Having data on a disk"], [0, 1, 2], "Storing data on disk is common to both."),
    ("m", 1, "s", "Constraints such as 'age ≥ 18' are best declared", ["once in the schema", "in every application program", "on paper", "in the log"], 0, "Central declaration avoids repeated checks."),
    ("h", 2, "s", "A DBMS may increase the cost of a system because of", ["security, concurrency and recovery overhead", "the absence of SQL", "the lack of integrity", "data isolation"], 0, "The services are not free."),
    ("h", 2, "s", "For a very small single-user application with fixed simple needs, a DBMS", ["may not be worth its cost and overhead", "is always the best", "cannot be used", "must be distributed"], 0, "Plain files can be cheaper."),
    ("m", 1, "s", "The property that a transfer of money must be done entirely or not at all is", ["atomicity", "isolation", "redundancy", "independence"], 0, "All-or-nothing execution."),
    ("m", 1, "s", "Which statement is TRUE?", ["The database is the data and the DBMS is the software that manages it", "The DBMS is the data stored on disk", "A schema is the same as a DBMS", "A database is a program"], 0, "They are different things."),
])

C(S, "Database Users & DBA", "Users & DBA", [
    ("e", 1, "s", "Who writes embedded SQL in application programs?", ["Application programmers", "Naive users", "The CPU", "Auditors"], 0, "They develop the programs that others run."),
    ("e", 1, "s", "A railway reservation clerk is a", ["naive user", "database designer", "DBA", "application programmer"], 0, "They use a fixed form-based application."),
    ("m", 1, "s", "Which person decides which entities and relationships the database contains?", ["Database designer", "Naive user", "End customer", "Network technician"], 0, "Design precedes implementation."),
    ("m", 1, "s", "Storage structure and access-method definition is done by the", ["DBA", "naive user", "programmer of the client", "compiler"], 0, "Using the storage definition language."),
    ("m", 1, "m", "Select the typical tasks of a DBA.", ["Granting access", "Defining indexes", "Backup planning", "Entering daily transactions as a clerk"], [0, 1, 2], "Data entry belongs to end users."),
    ("m", 1, "s", "Users who run SELECT queries typed by themselves without writing programs are", ["sophisticated users", "naive users", "application programmers", "operators"], 0, "They use a query language directly."),
    ("h", 2, "s", "Which of the following is NOT a class of database user?", ["Compiler", "Naive user", "Sophisticated user", "Specialised user"], 0, "A compiler is software, not a user class."),
    ("h", 2, "s", "A DBA changes the physical organisation of a table to speed up queries. Which user types need not change anything?", ["All users of the database", "Only the DBA", "Only programmers", "Only designers"], 0, "Physical data independence hides it."),
    ("h", 2, "s", "Granting a clerk SELECT only on a view that omits the salary column is an example of", ["authorisation and views for security", "normalisation", "indexing", "recovery"], 0, "The DBA restricts what is visible."),
    ("m", 1, "s", "Which user typically interacts through forms and menus?", ["Naive user", "DBA", "Database designer", "System programmer"], 0, "They never write queries."),
])

C(S, "DBMS Architecture (Tiers)", "Tiers & components", [
    ("e", 1, "s", "How many tiers does a typical web application with a browser, a web/application server and a database server have?", ["3", "2", "1", "4 always"], 0, "Presentation, logic and data."),
    ("e", 1, "s", "In which tier does the DBMS run in a 3-tier architecture?", ["Data tier", "Presentation tier", "Business-logic tier", "Client tier"], 0, "The database server is the third tier."),
    ("m", 1, "s", "Which statement about 2-tier architecture is TRUE?", ["The client application connects directly to the DBMS", "An application server is mandatory", "The browser connects to the DBMS through two servers", "No SQL is used"], 0, "There is no middle layer."),
    ("m", 1, "s", "Which tier is most easily scaled by adding more servers in a 3-tier system?", ["Application tier", "Disk head", "Index", "Schema"], 0, "Stateless application servers can be replicated."),
    ("m", 1, "s", "Which component stores recently used disk pages in memory?", ["Buffer manager", "Parser", "Optimiser", "Lock manager"], 0, "It belongs to the storage manager."),
    ("m", 1, "s", "The component that executes the chosen plan is the", ["query evaluation engine", "parser", "buffer manager", "recovery manager"], 0, "The optimiser only chooses the plan."),
    ("h", 2, "s", "Which best explains why 3-tier is safer than 2-tier?", ["Clients never get direct database credentials or access", "It uses fewer tables", "It needs no SQL", "It has no network"], 0, "Only the application server can reach the database."),
    ("h", 2, "s", "A mobile app that calls a REST service which queries the database is", ["3-tier", "1-tier", "2-tier", "peer to peer"], 0, "App, service and database are three tiers."),
    ("h", 2, "s", "Which component checks the syntax of a query and relation names against the dictionary?", ["Parser", "Buffer manager", "Recovery manager", "Index manager"], 0, "It is the first step of query processing."),
    ("m", 1, "s", "A database embedded in a mobile app on the same device with no server is", ["1-tier", "2-tier", "3-tier", "distributed"], 0, "User interface and data are on one device."),
])

C(S, "Database Languages & Schema", "Languages & schema", [
    ("e", 1, "s", "Which statement belongs to TCL?", ["ROLLBACK", "CREATE", "SELECT", "GRANT"], 0, "Transaction control."),
    ("e", 1, "s", "The data dictionary is also called the", ["system catalogue", "buffer pool", "log", "index"], 0, "It stores metadata."),
    ("m", 1, "s", "Which of the following is NOT DML?", ["ALTER", "INSERT", "UPDATE", "DELETE"], 0, "ALTER changes the schema, so it is DDL."),
    ("m", 1, "s", "A procedural DML requires the user to specify", ["how to get the data", "only the result", "nothing", "only the table"], 0, "Declarative DMLs specify only what."),
    ("m", 1, "s", "The overall design of the database is its", ["schema", "instance", "extension", "state"], 0, "It rarely changes."),
    ("m", 1, "s", "A snapshot of the data at a moment is the", ["instance (state)", "schema", "catalogue", "constraint"], 0, "It changes with each update."),
    ("h", 2, "s", "TRUNCATE TABLE is classified as", ["DDL", "DML", "DCL", "TCL"], 0, "It is a structural operation that is not usually rolled back."),
    ("h", 2, "s", "Which language lets a C program run SQL by calling library functions with connection handles?", ["Call-level API (ODBC/JDBC style)", "Data dictionary", "Relational calculus", "Schema diagram"], 0, "Call-level interfaces."),
    ("h", 2, "m", "Select the statements that belong to DCL.", ["GRANT", "REVOKE", "COMMIT", "CREATE TABLE"], [0, 1], "COMMIT is TCL and CREATE is DDL."),
    ("m", 1, "s", "Storing a SQL statement in a host-language program with the EXEC SQL prefix is called", ["embedded SQL", "dynamic typing", "normalisation", "indexing"], 0, "A precompiler translates it."),
])

C(S, "Entities", "Entities & attributes", [
    ("e", 1, "s", "In an ER diagram, an entity set is drawn as a", ["rectangle", "ellipse", "diamond", "triangle"], 0, "Ellipses are attributes, diamonds relationships."),
    ("e", 1, "s", "A collection of similar entities is called an", ["entity set", "attribute", "relationship", "domain"], 0, "For example all students."),
    ("m", 1, "s", "An entity set with no key attribute of its own is", ["weak", "strong", "derived", "multivalued"], 0, "It depends on an owner."),
    ("m", 1, "s", "How many candidate keys can an entity set have?", ["One or more", "Exactly one", "At most two", "Zero"], 0, "There may be several."),
    ("m", 1, "s", "The primary key is", ["a chosen candidate key", "always the first attribute", "a derived attribute", "a foreign key"], 0, "One candidate is selected."),
    ("m", 1, "s", "The entity type describes", ["the attributes shared by the entities of the set", "one particular entity", "a relationship", "a database"], 0, "It is the schema of the entity set."),
    ("h", 2, "s", "Employee and Department are being modelled. 'Budget' belongs to departments only. It is best an", ["attribute of Department", "attribute of Employee", "separate relationship", "weak entity"], 0, "It describes the department."),
    ("h", 2, "s", "Address is used by both Person and Company and has its own attributes (street, city) and is shared. It should be modelled as an", ["entity set", "single attribute of Person", "key", "derived attribute"], 0, "A shared thing with its own attributes is an entity."),
    ("h", 2, "s", "Two different entities of one strong entity set", ["must differ in the value of the key", "may have the same key value", "cannot have attributes", "must have NULL keys"], 0, "Keys are unique."),
    ("m", 1, "s", "Which is a concrete (physical) entity?", ["A car", "A loan", "A course", "A bank account balance"], 0, "Cars exist physically; the others are abstract."),
    ("m", 1, "s", "Each row of a table normally corresponds to", ["one entity", "one entity set", "one attribute", "one schema"], 0, "The table is the entity set."),
    ("h", 2, "s", "A relation with attributes {roll, name, dept} where roll is unique has how many candidate keys if no other attribute is unique?", ["1", "2", "3", "0"], 0, "Only roll identifies tuples."),
])

C(S, "Advanced ER Model", "Weak entities", [
    ("e", 1, "s", "The partial key of a weak entity set is also called the", ["discriminator", "foreign key", "derived key", "super key"], 0, "It distinguishes entities of the same owner."),
    ("m", 1, "s", "A weak entity set is drawn as a", ["double rectangle", "dashed rectangle", "single rectangle", "double diamond"], 0, "Its identifying relationship is a double diamond."),
    ("m", 1, "s", "The relationship between a weak entity and its owner is", ["identifying", "recursive", "ternary", "derived"], 0, "It is drawn as a double diamond."),
    ("m", 1, "s", "Participation of a weak entity set in its identifying relationship is", ["total", "partial", "optional", "none"], 0, "Every weak entity needs an owner."),
    ("h", 2, "s", "Loan payments are numbered 1, 2, 3 within each loan. Payment is", ["a weak entity set owned by Loan", "a strong entity set", "a derived attribute", "a ternary relationship"], 0, "Numbers repeat across loans."),
    ("h", 2, "s", "Which relationship type usually links a weak entity to its owner?", ["One-to-many", "Many-to-many", "One-to-one only", "Ternary"], 0, "One owner has many weak entities."),
])

C(S, "Advanced ER Model", "Specialization & aggregation", [
    ("e", 1, "s", "Specialisation is a", ["top-down process of defining subclasses", "bottom-up process", "kind of key", "kind of attribute"], 0, "Generalisation is the bottom-up reverse."),
    ("m", 1, "s", "Subclasses inherit", ["the attributes and relationships of the superclass", "nothing", "only the key", "only the relationships"], 0, "ISA inheritance."),
    ("m", 1, "s", "In a disjoint specialisation an entity can belong to", ["at most one subclass", "several subclasses", "no superclass", "exactly two subclasses"], 0, "Overlapping allows several."),
    ("m", 1, "s", "Total specialisation means every superclass entity", ["belongs to at least one subclass", "belongs to no subclass", "has no attributes", "is weak"], 0, "Partial allows entities in none."),
    ("h", 2, "s", "Aggregation is used when we need a relationship between a relationship set and", ["an entity set", "a domain", "a key", "an attribute"], 0, "A relationship treated as an abstract entity."),
    ("h", 2, "s", "The ISA relationship is drawn as a", ["triangle", "double ellipse", "dashed rectangle", "hexagon"], 0, "The triangle points to the superclass."),
])

C(S, "Attribute Mapping", "Attributes to columns", [
    ("e", 1, "s", "A derived attribute is usually", ["not stored as a column", "stored in a separate table", "the primary key", "stored twice"], 0, "It can be computed."),
    ("e", 1, "s", "A multivalued attribute is mapped to", ["a separate table", "a column of the entity table", "a view only", "a foreign key only"], 0, "One row per value."),
    ("m", 1, "s", "Person(id, name, address(street, city, pin)) maps to a table with how many columns?", ["5", "3", "4", "2"], 0, "id, name, street, city, pin."),
    ("m", 1, "s", "The primary key of the table for a multivalued attribute 'phone' of Person(id) is", ["(id, phone)", "id", "phone", "none"], 0, "Each person-phone pair is unique."),
    ("m", 1, "s", "An entity has 3 multivalued attributes. At least how many tables are needed for it?", ["4", "3", "1", "2"], 0, "One entity table plus three."),
    ("h", 2, "s", "Which statement about mapping a composite attribute is TRUE?", ["It becomes one column per simple component", "It becomes a separate table always", "It is dropped", "It becomes a key"], 0, "Flattening."),
    ("h", 2, "s", "Storing 'phones' as a comma-separated string in one column violates", ["first normal form", "BCNF", "referential integrity", "domain constraints only"], 0, "Values must be atomic."),
    ("h", 2, "n", "Employees have 3, 0, 2 and 5 phone numbers. How many rows does the phone table have?", None, 10, "One row per value: 3 + 0 + 2 + 5 = 10."),
    ("m", 1, "n", "Student(roll, name, dob, age*) where age is derived and address has 3 simple components (street, city, pin). How many columns does the Student table have?", None, 6, "roll, name, dob plus three address columns; age is not stored."),
    ("m", 1, "s", "The foreign key of the multivalued-attribute table refers to", ["the owning entity's primary key", "another multivalued table", "no table", "the column itself"], 0, "It links values to their entity."),
])

C(S, "Advanced Mapping", "Advanced mapping", [
    ("e", 1, "s", "Mapping a recursive one-to-many relationship adds", ["a foreign key to the same table", "a new table", "a view", "nothing"], 0, "Each row refers to its parent row."),
    ("m", 1, "s", "The top manager in a table with manager_id referring to eid has manager_id", ["NULL", "its own eid always", "0", "a deleted value"], 0, "There is no manager above."),
    ("m", 1, "s", "An M:N recursive relationship with n entities needs how many tables?", ["2", "1", "3", "n"], 0, "The entity table and the pair table."),
    ("m", 1, "s", "How many tables result from a total, disjoint specialisation S with two subclasses when subclass-only tables are used?", ["2", "3", "1", "4"], 0, "One table per subclass."),
    ("m", 1, "s", "How many tables result from the 'separate tables' method for a superclass with 3 subclasses?", ["4", "3", "1", "2"], 0, "One for the superclass and one per subclass."),
    ("h", 2, "s", "R(A, B, C) is a ternary relationship with A:B:C = M:N:1. The primary key of the table for R is", ["keys of A and B", "keys of A, B and C", "key of C only", "key of A only"], 0, "C is determined by the pair (A, B)."),
    ("h", 2, "s", "For a ternary relationship with all sides many the table has a key consisting of", ["all three entity keys", "two keys", "one key", "no key"], 0, "No side is determined."),
    ("h", 2, "s", "For specialisation with one table and a type column the number of NULLs is", ["usually high because subclass attributes are empty for others", "always zero", "negative", "irrelevant"], 0, "Each row leaves other subclasses' attributes NULL."),
])

C(S, "Anomalies & Redundancy", "Anomalies & 1NF", [
    ("e", 1, "s", "Redundancy in a relation can cause", ["update, insertion and deletion anomalies", "faster queries", "smaller tables", "better security"], 0, "The same fact is stored in several rows."),
    ("e", 1, "s", "Changing a supplier's address in only some of its many rows creates an", ["update anomaly", "insertion anomaly", "deletion anomaly", "join anomaly"], 0, "The data become inconsistent."),
    ("m", 1, "s", "Being unable to record a new department until it has an employee is an", ["insertion anomaly", "update anomaly", "deletion anomaly", "no anomaly"], 0, "The key part is missing."),
    ("m", 1, "s", "Deleting the last employee of a department also deletes the department's data. This is a", ["deletion anomaly", "update anomaly", "insertion anomaly", "referential action"], 0, "Facts are lost along with the row."),
    ("m", 1, "s", "A relation is in 1NF if all attribute values are", ["atomic", "unique", "numeric", "non-NULL"], 0, "No repeating groups."),
    ("m", 1, "s", "Which relation is NOT in 1NF?", ["A table with a cell holding 'DBMS, OS'", "A table with a primary key", "A table with NULLs", "A table with a foreign key"], 0, "A list inside a cell is not atomic."),
    ("h", 2, "s", "Normalisation mainly aims to", ["reduce redundancy and anomalies", "increase the number of NULLs", "avoid keys", "merge all tables"], 0, "Each fact is stored once."),
    ("h", 2, "s", "Which statement is TRUE about redundancy?", ["It causes wasted space and possible inconsistency", "It is required for atomicity", "It exists only in BCNF", "It never causes anomalies"], 0, "Duplicated facts can disagree."),
    ("h", 2, "s", "Decomposing a table too far can", ["need many joins to answer queries", "remove keys", "violate 1NF", "create anomalies in each table"], 0, "More joins mean slower queries."),
    ("m", 1, "s", "Repeating column groups such as Phone1, Phone2, Phone3 violate", ["first normal form", "BCNF only", "referential integrity", "domain integrity"], 0, "Repeating groups are not atomic."),
])

C(S, "Transaction Fundamentals", "ACID & transaction states", [
    ("e", 1, "s", "ACID stands for", ["atomicity, consistency, isolation, durability", "accuracy, consistency, integrity, durability", "atomicity, concurrency, isolation, dependability", "access, control, integrity, data"], 0, "The four properties of transactions."),
    ("e", 1, "s", "The property that all effects of a committed transaction survive a crash is", ["durability", "atomicity", "isolation", "consistency"], 0, "Committed data are permanent."),
    ("m", 1, "s", "Which component is mainly responsible for atomicity?", ["Recovery manager", "Concurrency control manager", "Query optimiser", "Buffer replacement"], 0, "It undoes incomplete transactions."),
    ("m", 1, "s", "Which component is mainly responsible for isolation?", ["Concurrency control manager", "Recovery manager", "Parser", "File manager"], 0, "Locks or timestamps."),
    ("m", 1, "s", "A transaction that has executed its last statement but is not yet committed is in the", ["partially committed state", "active state", "failed state", "terminated state"], 0, "The updates may still be in memory."),
    ("m", 1, "s", "After a failure, an aborted transaction may be", ["restarted or killed", "committed", "merged", "ignored by the log"], 0, "Restart only if the failure was not a logic error."),
    ("h", 2, "s", "A transaction ends in", ["committed or aborted state", "only the committed state", "active state", "failed state"], 0, "Terminated states are committed and aborted."),
    ("h", 2, "s", "A transfer takes 100 from A and adds 100 to B. Which property keeps A + B constant?", ["Consistency", "Durability", "Isolation", "Availability"], 0, "The transaction takes the database from one consistent state to another."),
    ("h", 2, "s", "Which state transition is NOT possible in the transaction state diagram?", ["Committed → Active", "Active → Partially committed", "Partially committed → Committed", "Failed → Aborted"], 0, "A committed transaction cannot become active again."),
    ("m", 1, "s", "Which ACID property is violated if a crash leaves one half of a transfer done?", ["Atomicity", "Durability", "Isolation", "Consistency alone"], 0, "Only part of the transaction took effect."),
])

C(S, "Recovery Fundamentals", "Failures & storage", [
    ("e", 1, "s", "Which failure leaves the disk content intact but loses main memory?", ["System crash", "Disk failure", "Transaction failure", "Deadlock"], 0, "Volatile data are lost."),
    ("e", 1, "s", "Backups are needed mainly to recover from", ["disk failure", "transaction failure", "deadlock", "syntax error"], 0, "The disk contents are lost."),
    ("m", 1, "s", "Which of the following is volatile storage?", ["Main memory", "Magnetic disk", "Tape", "Flash drive"], 0, "It loses data on power loss."),
    ("m", 1, "s", "A logical error in a transaction such as dividing by zero is a", ["transaction failure", "system crash", "disk failure", "media failure"], 0, "Only that transaction fails."),
    ("m", 1, "s", "The assumption that a crash halts the system without corrupting the disk is called", ["fail-stop", "write-ahead", "steal", "force"], 0, "It simplifies recovery."),
    ("m", 1, "s", "The log is kept on", ["stable storage", "volatile memory only", "CPU registers", "the screen"], 0, "It must survive failures."),
    ("h", 2, "s", "Stable storage is implemented by", ["writing information to several independent non-volatile media", "using larger RAM", "disabling the cache", "compressing the disk"], 0, "Redundancy across media."),
    ("h", 2, "s", "After a system crash recovery must make sure that", ["committed transactions are reflected and uncommitted are not", "all transactions are committed", "no transaction runs", "disks are replaced"], 0, "Durability and atomicity."),
    ("h", 2, "s", "A write to a stable-storage block can end as", ["success, partial failure or total failure", "only success", "only failure", "always success"], 0, "Recovery detects the damaged copy."),
    ("m", 1, "s", "Which is NOT a type of failure considered by recovery?", ["Compiler warning", "Transaction failure", "System crash", "Disk failure"], 0, "A warning is not a failure of the system."),
])

C(S, "Log-Based Recovery", "Logging & WAL concepts", [
    ("e", 1, "s", "A log record <T, X, 10, 20> means T changed X", ["from 10 to 20", "from 20 to 10", "by 10 twenty times", "to 10 and 20"], 0, "Old value then new value."),
    ("e", 1, "s", "The write-ahead logging rule requires", ["the log record to reach stable storage before the data page", "the data page before the log record", "no log", "the log after commit only"], 0, "So an update can be undone."),
    ("m", 1, "s", "To UNDO an update the system uses the", ["old value in the log record", "new value in the log record", "checkpoint only", "index"], 0, "It restores the old value."),
    ("m", 1, "s", "To REDO an update the system uses the", ["new value in the log record", "old value in the log record", "the data dictionary", "the buffer"], 0, "It reapplies the new value."),
    ("m", 1, "s", "A transaction is considered committed when its", ["commit record is on stable storage", "first update is logged", "start record is written", "checkpoint ends"], 0, "The commit record makes it durable."),
    ("h", 2, "s", "If the log contains <T1 start> <T1, A, 5, 8> and then the system crashes, T1 must be", ["undone (A restored to 5)", "redone", "committed", "ignored"], 0, "No commit record exists."),
    ("h", 2, "s", "If the log contains <T1 start> <T1, A, 5, 8> <T1 commit> and the system crashes before A is written to disk, T1 must be", ["redone (A set to 8)", "undone", "aborted", "restarted"], 0, "The commit record guarantees durability."),
    ("h", 2, "s", "The log is read during undo in", ["backward order", "forward order", "random order", "alphabetical order"], 0, "The newest update must be undone first."),
    ("m", 1, "s", "Recovery operations are idempotent, which means", ["running them repeatedly gives the same result as once", "they run in parallel", "they need no log", "they cannot be undone"], 0, "Restart after a crash during recovery is safe."),
    ("h", 2, "s", "A transaction that aborts normally (not by crash) is rolled back by", ["using its log records to restore old values", "restoring the whole database", "ignoring it", "committing it"], 0, "Its own undo information is in the log."),
])

C(S, "Query Processing", "Query processing steps", [
    ("e", 1, "s", "The first step of query processing is", ["parsing and translation", "evaluation", "optimisation", "logging"], 0, "Syntax and names are checked."),
    ("e", 1, "s", "The query optimiser chooses", ["the cheapest evaluation plan", "the user's password", "the schema", "the log"], 0, "Using cost estimates."),
    ("m", 1, "s", "The cost of a plan is mainly counted in", ["disk block transfers and seeks", "number of SQL keywords", "lines of code", "network colours"], 0, "I/O dominates."),
    ("m", 1, "s", "The statistics used by the optimiser are stored in the", ["system catalogue", "log", "buffer", "index leaf"], 0, "Counts of tuples, blocks and distinct values."),
    ("m", 1, "s", "An evaluation plan consists of", ["an algebra expression with an algorithm for each operator", "only an SQL string", "only an index", "a list of users"], 0, "Operators plus methods."),
    ("m", 1, "s", "SQL is translated into", ["relational algebra", "machine code directly", "a log record", "a view"], 0, "The optimiser then rewrites it."),
    ("h", 2, "s", "Two plans for the same query always", ["give the same result but may differ in cost", "differ in result", "have the same cost", "use no indexes"], 0, "Equivalent plans are correct."),
    ("h", 2, "s", "The estimated cost can be wrong because", ["the statistics may be out of date or assumptions violated", "the CPU is fast", "SQL is declarative", "indexes are sorted"], 0, "Estimates rely on uniformity and fresh counts."),
    ("h", 2, "s", "A pipelined evaluation", ["passes tuples to the next operator immediately", "writes every result to disk", "needs no operators", "is impossible"], 0, "No intermediate relation is stored."),
    ("m", 1, "s", "Which stage actually runs the chosen operators?", ["Evaluation engine", "Parser", "Optimiser", "Lexer"], 0, "Execution of the plan."),
    ("m", 1, "s", "The relational-algebra expression tree has the base relations at the", ["leaves", "root", "middle only", "edges"], 0, "Operators are internal nodes."),
    ("h", 2, "s", "An operator that must see all its input before producing output is called", ["blocking", "pipelined", "indexed", "transparent"], 0, "Sorting is the example."),
])

C(S, "Distributed Databases", "Distributed databases", [
    ("e", 1, "s", "Splitting a relation into groups of tuples stored at different sites is", ["horizontal fragmentation", "vertical fragmentation", "replication", "normalisation"], 0, "Each fragment has some rows."),
    ("e", 1, "s", "Splitting a relation by columns (each with the key) is", ["vertical fragmentation", "horizontal fragmentation", "aggregation", "projection only"], 0, "Each fragment has some columns."),
    ("m", 1, "s", "Keeping copies of data at several sites is", ["replication", "fragmentation", "partitioning of keys", "normalisation"], 0, "It improves availability."),
    ("m", 1, "s", "A main disadvantage of replication is", ["updates must reach all copies", "reads are slower", "data are lost", "queries are impossible"], 0, "Consistency of copies costs messages."),
    ("m", 1, "s", "Transparency means the user", ["need not know where or how data are stored", "must know each site", "writes site-specific code", "sees only one row"], 0, "Location, fragmentation and replication are hidden."),
    ("h", 2, "s", "To rebuild a horizontally fragmented relation we take the", ["union of the fragments", "join of the fragments", "difference of the fragments", "product of the fragments"], 0, "They are disjoint subsets of tuples."),
    ("h", 2, "s", "To rebuild a vertically fragmented relation we take the", ["natural join of the fragments on the key", "union", "intersection", "difference"], 0, "The fragments share the key."),
    ("h", 2, "s", "In distributed query processing the dominant cost is usually", ["transferring data over the network", "CPU time", "parsing", "key comparison"], 0, "The network is slower than local disks."),
    ("h", 2, "s", "A semijoin reduces cost by", ["sending only the needed join values to the other site", "copying the whole relation", "adding an index", "locking all rows"], 0, "Less data are shipped."),
    ("m", 1, "s", "A distributed database appears to the user as", ["one logical database", "separate databases per site", "a set of files", "a cache"], 0, "That is the aim of transparency."),
    ("m", 1, "n", "A relation of 9000 tuples is horizontally fragmented over 3 sites into equal fragments. How many tuples does each fragment hold?", None, 3000, "9000 / 3 = 3000 tuples at each site."),
])

C(S, "Distributed Transactions", "Two-phase commit", [
    ("e", 1, "s", "In 2PC the site that coordinates the decision is the", ["coordinator", "participant", "client", "replica"], 0, "It collects votes and decides."),
    ("e", 1, "s", "In phase 1 of 2PC the participants", ["vote to commit or abort", "commit immediately", "delete the log", "start the transaction"], 0, "Prepare phase."),
    ("m", 1, "s", "The transaction is committed in 2PC only if", ["all participants vote yes", "one participant votes yes", "the coordinator crashes", "a majority votes yes"], 0, "Unanimity."),
    ("m", 1, "s", "Before voting yes a participant must", ["write a ready record to its log on stable storage", "delete its log", "commit the transaction", "release its locks"], 0, "So it can commit after a crash."),
    ("m", 1, "s", "If any participant votes no, the coordinator", ["aborts the transaction", "commits it", "waits for ever", "ignores the vote"], 0, "All or none."),
    ("h", 2, "s", "A participant that voted yes and does not hear from the coordinator is", ["in doubt (blocked)", "committed", "aborted", "free to decide"], 0, "It cannot decide alone."),
    ("h", 2, "s", "Three-phase commit adds a pre-commit phase to", ["reduce blocking", "reduce messages", "avoid logging", "remove the coordinator"], 0, "It avoids blocking without partitions."),
    ("h", 2, "n", "A coordinator runs 2PC with 5 participants, all vote yes. How many messages (prepare + votes + decisions) are exchanged, ignoring acknowledgements?", None, 15, "5 prepare + 5 votes + 5 decisions = 15."),
    ("h", 2, "s", "A participant's log has <ready T> and then it crashes. After restart it", ["asks the coordinator for the decision", "commits at once", "aborts at once", "deletes T"], 0, "It must learn the outcome."),
    ("m", 1, "s", "If a participant fails before voting, the coordinator", ["aborts the transaction", "commits it", "waits for ever", "sends commit anyway"], 0, "A missing vote counts as no."),
    ("m", 1, "s", "2PC guarantees", ["atomic commitment across sites", "no deadlocks", "no logging", "serial schedules only"], 0, "All sites commit or all abort."),
])

C(S, "Database Security", "Database security", [
    ("e", 1, "s", "Verifying a user's identity is", ["authentication", "authorisation", "encryption", "auditing"], 0, "For example a password check."),
    ("e", 1, "s", "Deciding what an authenticated user may do is", ["authorisation", "authentication", "recovery", "logging"], 0, "Privileges."),
    ("m", 1, "s", "GRANT SELECT ON Emp TO u WITH GRANT OPTION allows u to", ["pass the SELECT privilege on to others", "delete Emp", "update Emp", "drop Emp"], 0, "The grant option allows propagation."),
    ("m", 1, "s", "REVOKE … CASCADE", ["also revokes privileges granted on the basis of the revoked one", "revokes nothing else", "deletes the table", "drops the user"], 0, "Dependent grants are removed."),
    ("m", 1, "s", "Which object can restrict a user to selected rows and columns?", ["View", "Index", "Log", "Trigger only"], 0, "Grant on the view."),
    ("m", 1, "s", "A role", ["groups privileges that can be granted to users", "is a table", "is an index", "is a transaction"], 0, "Simplifies administration."),
    ("h", 2, "s", "SQL injection is prevented by", ["parameterised (prepared) statements", "longer passwords only", "more tables", "bigger blocks"], 0, "User input is never parsed as SQL."),
    ("h", 2, "s", "Mandatory access control uses", ["security levels of subjects and objects", "owner-granted privileges", "only passwords", "only views"], 0, "For example 'no read up'."),
    ("h", 2, "s", "The principle of least privilege says", ["give users only the permissions they need", "give everyone every permission", "avoid roles", "share accounts"], 0, "It limits potential damage."),
    ("m", 1, "s", "Encrypting data protects", ["confidentiality of stored or transmitted data", "isolation of transactions", "atomicity", "indexing"], 0, "It does not replace authorisation."),
    ("m", 1, "s", "An audit log records", ["who accessed or changed what and when", "the page table", "the schema", "the optimiser plan"], 0, "Used to detect misuse."),
])

C(S, "Modern Databases", "NoSQL & CAP", [
    ("e", 1, "s", "In the CAP theorem, P stands for", ["partition tolerance", "persistence", "performance", "privacy"], 0, "The system keeps working despite network splits."),
    ("e", 1, "s", "Which is a document database?", ["MongoDB", "Redis", "Neo4j", "Cassandra"], 0, "It stores JSON-like documents."),
    ("m", 1, "s", "Which is a graph database?", ["Neo4j", "MongoDB", "Redis", "HBase"], 0, "Nodes and edges."),
    ("m", 1, "s", "BASE stands for", ["basically available, soft state, eventual consistency", "basic, atomic, safe, durable", "backup, availability, security, efficiency", "binary, atomic, serial, eventual"], 0, "The NoSQL counterpart to ACID."),
    ("m", 1, "s", "A key-value store is best for", ["fast lookup by key such as sessions", "complex joins", "ad-hoc analytics", "graph traversal"], 0, "Simple access pattern."),
    ("m", 1, "s", "NoSQL systems usually scale", ["horizontally by adding machines", "only by a bigger machine", "not at all", "only on tape"], 0, "Sharding by key."),
    ("h", 2, "s", "During a network partition a CP system", ["gives up availability to keep consistency", "gives up consistency", "gives up partition tolerance", "ignores requests silently always"], 0, "Some requests are refused."),
    ("h", 2, "s", "During a network partition an AP system", ["keeps serving requests, possibly with stale data", "refuses all requests", "keeps strong consistency", "stops replicating for ever"], 0, "Availability over consistency."),
    ("h", 2, "s", "Eventual consistency means", ["replicas converge when updates stop", "replicas are always identical", "updates are never applied", "no replicas exist"], 0, "Reads can be stale for a while."),
    ("m", 1, "s", "Which family fits data with many sparse columns and heavy writes?", ["Column-family store", "Graph store", "Key-value cache only", "Relational view"], 0, "For example Cassandra."),
    ("h", 2, "s", "Which statement about ACID versus BASE is TRUE?", ["ACID favours strong consistency; BASE favours availability", "BASE favours serialisability", "ACID has no isolation", "They are the same"], 0, "That is the design trade-off."),
])

C(S, "Data Warehousing", "Data warehousing", [
    ("e", 1, "s", "OLTP stands for", ["online transaction processing", "online table processing", "optimal transaction planning", "object-level transaction protocol"], 0, "Many short transactions."),
    ("e", 1, "s", "OLAP is mainly used for", ["analysis of large historical data", "bank deposits", "ticket booking", "password checks"], 0, "Aggregate queries."),
    ("m", 1, "s", "The central table of a star schema is the", ["fact table", "dimension table", "index table", "catalogue"], 0, "It holds measures and dimension keys."),
    ("m", 1, "s", "Product, Store and Date in a sales warehouse are", ["dimensions", "facts", "measures", "triggers"], 0, "They describe the facts."),
    ("m", 1, "s", "A snowflake schema differs from a star schema in that its dimensions are", ["normalised into sub-tables", "merged into the fact table", "missing", "stored in a log"], 0, "Less redundancy, more joins."),
    ("m", 1, "s", "ETL stands for", ["extract, transform, load", "evaluate, test, log", "execute, track, lock", "edit, transmit, link"], 0, "Loading data into the warehouse."),
    ("h", 2, "s", "Aggregating monthly sales to yearly sales is", ["roll-up", "drill-down", "slice", "pivot"], 0, "To a coarser level."),
    ("h", 2, "s", "Fixing one dimension to a single value, for example year = 2024, is a", ["slice", "dice", "roll-up", "pivot"], 0, "Slice selects one value of one dimension."),
    ("h", 2, "n", "A data cube has 5 dimensions without hierarchies. How many group-by combinations (cuboids) exist?", None, 32, "Each of the 5 dimensions is either in the group-by or not, so there are 2^5 = 32 cuboids."),
    ("h", 2, "s", "Which workload is typical of OLTP rather than OLAP?", ["Many short updates by clerks", "Yearly trend reports", "Multi-year aggregations", "Data mining"], 0, "Short read-write transactions."),
    ("m", 1, "s", "Warehouse data are usually", ["integrated, historical and mostly read-only", "updated per transaction", "only current", "unstructured only"], 0, "Loaded in batches."),
])

C(S, "Query Optimization", "Equivalence rules", [
    ("e", 1, "s", "Pushing a selection below a join generally", ["reduces the size of the join's input", "increases the join's input", "changes the result", "removes the join"], 0, "Fewer tuples enter the join."),
    ("e", 1, "s", "A cascade σ_{c1 ∧ c2}(E) can be rewritten as", ["σ_{c1}(σ_{c2}(E))", "σ_{c1}(E) ∪ σ_{c2}(E)", "π_{c1}(E)", "E × E"], 0, "A conjunction is a cascade of selections."),
    ("m", 1, "s", "σ_c(E1 × E2), where c compares an attribute of E1 with an attribute of E2, equals", ["E1 ⋈_c E2", "E1 ∪ E2", "E1 − E2", "σ_c(E1) × E2"], 0, "A selection over a product is a theta join."),
    ("m", 1, "s", "Which rewrite is NOT always valid?", ["π_A(E1 − E2) = π_A(E1) − π_A(E2)", "σ_c(E1 ∪ E2) = σ_c(E1) ∪ σ_c(E2)", "E1 ⋈ E2 = E2 ⋈ E1", "σ_c1(σ_c2(E)) = σ_c2(σ_c1(E))"], 0, "Projection does not distribute over difference."),
    ("m", 1, "s", "Heuristic optimisation applies projections early to reduce", ["the width of intermediate tuples", "the number of relations", "the number of joins", "the key size"], 0, "Fewer attributes per tuple."),
    ("h", 2, "s", "In σ_{A=5}(R ⋈ S) where A is an attribute of R only, the best rewrite is", ["σ_{A=5}(R) ⋈ S", "R ⋈ σ_{A=5}(S)", "σ_{A=5}(R ⋈ S) unchanged", "R × S"], 0, "Filter R before joining."),
    ("h", 2, "s", "Which statement about join ordering is TRUE for natural joins?", ["Join order does not change the result but can change the cost a lot", "Join order changes the result", "Join order does not change the cost", "Natural joins are not commutative"], 0, "They are commutative and associative."),
])
