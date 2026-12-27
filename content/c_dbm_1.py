"""Databases · Module 1 DBMS Fundamentals: curated conceptual questions."""
from content.kit import C

S = "DBMS"

C(S, "Introduction to DBMS", "Database & DBMS", [
    ("e", 1, "s", "Which problem of file-processing systems is caused by the same fact being stored in several files?", ["Data redundancy and inconsistency", "Atomicity", "Durability", "Deadlock"], 0, "Separate copies can be updated differently, so they disagree."),
    ("e", 1, "s", "A DBMS is best described as", ["software that manages a database", "a collection of related data", "a network protocol", "a programming language"], 0, "The database is the data; the DBMS is the software that manages it."),
    ("e", 1, "s", "Which of the following is an advantage of a DBMS over a file system?", ["Controlled redundancy", "Lower software cost", "No need for backup", "Simpler administration"], 0, "A DBMS reduces uncontrolled redundancy; cost and administration are the disadvantages."),
    ("e", 1, "s", "A transfer program debits one account, then crashes before crediting the other. Which property is violated?", ["Atomicity", "Isolation only", "Redundancy", "Data independence"], 0, "Either both steps or none must be applied."),
    ("m", 1, "s", "Which statement about a DBMS is FALSE?", ["It always makes plain files faster for a small single-user task", "It enforces integrity constraints", "It allows concurrent access by many users", "It supports recovery after a crash"], 0, "For tiny single-user work files can be cheaper and faster, so the claim is false."),
    ("m", 1, "m", "Select all disadvantages of using a DBMS.", ["Higher initial cost", "Overhead from security, locking and logging", "Greater complexity", "Controlled redundancy"], [0, 1, 2], "Cost, overhead and complexity are drawbacks; controlled redundancy is a benefit."),
    ("m", 1, "s", "Which feature lets a user ask a new question without writing a new program?", ["A declarative query language", "A bigger file", "A longer record", "A faster disk"], 0, "Query languages such as SQL separate what is wanted from how to get it."),
    ("m", 1, "s", "Constraints such as 'balance ≥ 0' are repeated in every program in a file system. A DBMS instead", ["declares them once in the schema and enforces them centrally", "ignores them", "moves them to the user", "stores them in the log"], 0, "Central integrity constraints remove duplicated checks in programs."),
    ("m", 1, "s", "Two clerks update the same record at the same time and one update is lost. This is a", ["concurrent-access anomaly", "security problem", "redundancy", "naming problem"], 0, "Without coordination, simultaneous updates overwrite each other."),
    ("h", 2, "s", "Which pair correctly maps a file-system weakness to the DBMS feature that removes it?", ["Isolated data → a common data model and query language", "Crash inconsistency → bigger buffers", "No security → more redundancy", "Concurrent anomalies → data independence"], 0, "A common model and language make data from different sources accessible together."),
    ("h", 2, "s", "Data independence is difficult in file systems because", ["programs depend on the record layout in the files", "files are too small", "disks are slow", "SQL is missing from the OS"], 0, "Changing a file format forces every program to change."),
    ("m", 1, "s", "Redundancy in a database is sometimes kept deliberately, for example in", ["indexes and replicas", "primary keys", "domains", "views"], 0, "Indexes and replicas duplicate data on purpose to speed up access or improve availability."),
])

C(S, "Database Users & DBA", "Users & DBA", [
    ("e", 1, "s", "A bank clerk who runs standard deposit and withdrawal transactions through a form is a", ["naive user", "sophisticated user", "database designer", "system analyst only"], 0, "Naive users work through ready-made applications."),
    ("e", 1, "s", "Which person has central control of the database system?", ["Database administrator", "Naive user", "Application programmer", "End customer"], 0, "The DBA controls schema, access, backup and tuning."),
    ("e", 1, "s", "Users who write queries directly in a query language without writing programs are", ["sophisticated users", "naive users", "application programmers", "specialised users"], 0, "Analysts and similar users give direct queries."),
    ("m", 1, "s", "Which task is NOT normally done by the DBA?", ["Typing a daily deposit entry into a form", "Granting access rights", "Planning backups", "Tuning indexes"], 0, "Entering transactions is the work of naive users."),
    ("m", 1, "m", "Select all duties of the DBA.", ["Schema definition", "Authorisation of users", "Backup and recovery planning", "Writing the application's user interface code"], [0, 1, 2], "UI code is written by application programmers."),
    ("m", 1, "s", "Application programmers differ from naive users because they", ["write the programs that naive users run", "never use SQL", "only read data", "own the database"], 0, "They create the applications, often with embedded SQL."),
    ("m", 1, "s", "A user building a CAD or geographic application with special data types is a", ["specialised user", "naive user", "sophisticated user", "DBA only"], 0, "Specialised users write non-standard applications."),
    ("m", 1, "s", "The commands GRANT and REVOKE are typically used by the", ["DBA", "naive user", "compiler", "web browser"], 0, "Authorisation is a central DBA function."),
    ("h", 2, "s", "A data analyst writes ad-hoc SELECT queries and also writes a Java program that runs them nightly. The second activity makes the person act as a", ["application programmer", "naive user", "DBA", "tester only"], 0, "Writing the program is a programmer's role."),
    ("h", 2, "s", "Monitoring performance and adding an index when queries slow down is the responsibility of the", ["DBA", "naive user", "database designer only", "network administrator only"], 0, "Performance tuning belongs to the DBA."),
])

C(S, "DBMS Architecture (Tiers)", "Tiers & components", [
    ("e", 1, "s", "In which architecture does the client application talk directly to the database server?", ["2-tier", "1-tier", "3-tier", "n-tier only"], 0, "Client and server with no middle layer is 2-tier."),
    ("e", 1, "s", "A web browser, an application server and a database server form a", ["3-tier architecture", "1-tier architecture", "2-tier architecture", "single schema"], 0, "Presentation, logic and data are three tiers."),
    ("e", 1, "s", "A single-user local database file used by one program is an example of", ["1-tier architecture", "2-tier architecture", "3-tier architecture", "distributed system"], 0, "User interface, logic and data are on one machine."),
    ("m", 1, "s", "A key advantage of 3-tier over 2-tier is that", ["business logic is centralised on the application server", "no network is needed", "SQL is not used", "the database is stored on clients"], 0, "Rules are kept in one place and clients stay thin."),
    ("m", 1, "s", "ODBC and JDBC are", ["APIs that let applications connect to different DBMSs", "storage formats", "query optimisers", "normal forms"], 0, "They give applications a standard way to talk to databases."),
    ("m", 1, "s", "In a 2-tier system, changing a business rule means", ["updating every client application", "updating one server only", "changing nothing", "dropping the table"], 0, "The rule lives in the clients."),
    ("m", 1, "s", "Which statement about 3-tier systems is TRUE?", ["The database can accept connections only from the application server", "Clients connect directly to the database", "There is no application logic", "They need no network"], 0, "The middle tier shields the data tier."),
    ("m", 1, "s", "Which component of a DBMS chooses the cheapest way to execute a query?", ["Query optimiser", "Buffer manager", "Recovery manager", "Lock manager"], 0, "The optimiser compares plans by estimated cost."),
    ("h", 2, "s", "The 'three tiers' of an application differ from the 'three levels' of the schema architecture because tiers describe", ["where parts of the application run", "how data is abstracted", "how indexes are built", "how locks are granted"], 0, "Tiers are deployment layers; schema levels are levels of abstraction."),
    ("h", 2, "s", "Which of these is the main drawback of the 3-tier design?", ["More components and added latency", "No security", "No scalability", "Business rules cannot be shared"], 0, "An extra layer adds complexity and a network hop."),
])

C(S, "Data Abstraction & Independence", "DBMS architecture", [
    ("e", 1, "s", "How many levels does the three-schema architecture have?", ["3", "2", "4", "5"], 0, "External, conceptual and internal."),
    ("e", 1, "s", "Which level of abstraction describes how records are stored on disk?", ["Internal (physical) level", "External level", "Conceptual level", "View level"], 0, "It covers files, record formats and indexes."),
    ("e", 1, "s", "Views belong to the", ["external level", "internal level", "conceptual level", "physical level"], 0, "An external schema is what a user group sees."),
    ("m", 1, "s", "Adding an index to improve speed without changing any program shows", ["physical data independence", "logical data independence", "referential integrity", "atomicity"], 0, "A storage change is hidden from the upper levels."),
    ("m", 1, "s", "Which independence is harder to achieve?", ["Logical data independence", "Physical data independence", "They are equally hard", "Neither exists"], 0, "Programs depend on the logical structure."),
    ("m", 1, "s", "How many conceptual schemas does a database have?", ["One", "One per user", "One per table", "One per index"], 0, "There is one conceptual schema, one internal schema and many external schemas."),
    ("m", 1, "s", "A change in the conceptual schema that leaves views untouched needs the mappings between", ["external and conceptual levels to be rewritten", "internal and disk to be rewritten", "nothing at all", "users and the DBA"], 0, "Mappings absorb the change."),
    ("m", 1, "s", "Views provide security because they", ["expose only part of the data to a user group", "encrypt the disk", "remove the log", "disable constraints"], 0, "Columns and rows outside the view stay hidden."),
    ("h", 2, "s", "Moving a table to another disk and changing its file organisation affects", ["only the conceptual/internal mapping", "all external schemas", "the SQL of every query", "the ER diagram"], 0, "That is the point of physical independence."),
    ("h", 2, "s", "Which change is MOST likely to break an existing application despite logical independence?", ["Dropping a column the application uses", "Adding an index", "Adding a new unrelated column", "Moving a table to another disk"], 0, "A removed column cannot be hidden by a mapping."),
    ("h", 2, "m", "Select the changes handled by physical data independence.", ["Creating an index", "Changing the file organisation", "Moving files to a new disk", "Adding a column to a view's base table"], [0, 1, 2], "The last one is a conceptual change, covered by logical independence."),
    ("m", 1, "s", "Data abstraction means", ["hiding storage details from the user", "removing all constraints", "copying data to tape", "avoiding SQL"], 0, "Users see a simplified view of the data."),
])

C(S, "Database Languages & Schema", "Languages & schema", [
    ("e", 1, "s", "Which statement is DDL?", ["CREATE TABLE", "INSERT", "GRANT", "COMMIT"], 0, "CREATE defines structure."),
    ("e", 1, "s", "COMMIT and ROLLBACK belong to", ["TCL", "DDL", "DML", "DCL"], 0, "They control transactions."),
    ("e", 1, "s", "The description of the database structure is the", ["schema", "instance", "tuple", "index"], 0, "The schema changes rarely; the instance changes often."),
    ("e", 1, "s", "The collection of data in the database at one moment is the", ["instance", "schema", "view", "catalog"], 0, "It is also called the database state."),
    ("m", 1, "s", "Where does the DBMS store metadata about tables and columns?", ["Data dictionary", "Buffer pool", "Log only", "Index leaf"], 0, "The system catalogue holds metadata."),
    ("m", 1, "s", "SELECT is classified as", ["DML", "DDL", "DCL", "TCL"], 0, "It reads data and does not change the schema."),
    ("m", 1, "s", "GRANT and REVOKE are", ["DCL", "DDL", "DML", "TCL"], 0, "They control access rights."),
    ("m", 1, "m", "Select all DDL statements.", ["ALTER TABLE", "DROP TABLE", "CREATE INDEX", "DELETE"], [0, 1, 2], "DELETE removes rows, which is DML."),
    ("m", 1, "s", "SQL is called declarative because the user", ["states what is wanted, not how to get it", "writes the loops", "chooses the index", "manages memory"], 0, "The optimiser decides how."),
    ("h", 2, "s", "Which change alters the SCHEMA?", ["ALTER TABLE ADD COLUMN", "INSERT of 100 rows", "UPDATE of one value", "DELETE of all rows"], 0, "Only DDL changes structure."),
    ("h", 2, "s", "Embedded SQL is processed by", ["a precompiler that replaces SQL with host-language calls", "the CPU directly", "the file system", "the disk controller"], 0, "The precompiler translates SQL into API calls."),
    ("h", 2, "s", "A valid database instance is one that", ["satisfies all constraints of the schema", "has at least one row per table", "has no NULLs", "has exactly two indexes"], 0, "Validity means every constraint holds."),
])
