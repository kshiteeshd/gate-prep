"""Databases · Module 1 DBMS Fundamentals (five chapters)."""
from learn import Ex
from learn.author import Author

A = Author("DBMS")

A.lesson("dbms-intro", "Databases, DBMS and why files are not enough",
         key="A database is an organised, shared collection of related data; a DBMS is the software that stores, retrieves and protects it. Compared with separate files, a DBMS removes uncontrolled redundancy and adds integrity, concurrent access, recovery and security.",
         analogy=("🏦", "A bank vault versus loose papers", "Keeping every customer's details in separate folders per department leads to mismatched copies. One vault with one guarded procedure keeps a single trusted version."),
         defs=[("Database", "A logically related collection of data that models part of the real world and is shared by many users and programs."),
               ("DBMS", "Software that lets users define, create, query, update and administer a database while enforcing integrity, concurrency control, recovery and security."),
               ("Data redundancy", "The same fact stored in more than one place, which risks inconsistent copies and wastes space.")],
         parts=[dict(h="The file-processing problem", md="""Before DBMSs, every application kept its own files in its own format. This causes:

- **redundancy and inconsistency**: a student's address is stored in the fee file and in the library file; one is updated, the other is not;
- **difficulty in access**: a new question needs a new program because files offer no query language;
- **data isolation**: formats differ, so combining files is hard;
- **integrity problems**: constraints such as "balance ≥ 0" are buried in program code and repeated in every program;
- **atomicity problems**: a crash in the middle of a transfer leaves one account debited and the other not;
- **concurrent-access anomalies** and **security problems**: nothing coordinates two users, and access can only be all-or-nothing per file."""),
                 dict(h="What a DBMS provides", md="""| Need | DBMS feature |
|---|---|
| Ask questions without writing a program | declarative query language (SQL) |
| One copy of each fact | central storage, controlled redundancy |
| Valid data only | integrity constraints checked by the system |
| Many users at once | concurrency control with transactions |
| Survive crashes | logging and recovery |
| Different views for different users | views and authorisation |
| Program independent of storage | data independence |"""),
                 dict(h="Costs and when not to use one", md="""A DBMS is not free. Disadvantages are the **cost** of the software and hardware, the **complexity** of designing and administering it, **overhead** from security, locking and logging, and a **single point of failure** unless replicated.

For a tiny single-user application with simple fixed access, plain files can be faster and cheaper. A DBMS pays off when data is shared, large, long-lived and must stay correct.""")],
         examples=[Ex("Name the problem", "A bank program debits account A and the system crashes before it credits account B. Which file-system problem is this? Answer in one word.", ["The two updates must happen together or not at all.", "That all-or-nothing property is atomicity."], "**atomicity**", verify=lambda: "atomicity"),
                   Ex("Redundancy cost", "A student's 40-byte address is stored in 5 separate files. There are 20,000 students. How many extra bytes does the redundancy waste compared with storing it once?", ["Total with five copies: 5 × 40 × 20,000 = 4,000,000 bytes.", "Stored once: 40 × 20,000 = 800,000 bytes; the waste is the difference."], "**3200000** bytes", verify=lambda: str(5 * 40 * 20000 - 40 * 20000) + " bytes" if False else "3200000 bytes"),
                   Ex("Which feature?", "Two clerks try to book the last seat at the same moment, and only one booking must succeed. Which DBMS feature guarantees this?", ["Simultaneous updates need coordination.", "Transactions with concurrency control provide it."], "**Concurrency control**", verify=lambda: "Concurrency control"),
                   Ex("GATE style: advantages", "Which one is NOT a typical advantage of a DBMS over file processing: (a) reduced redundancy, (b) data independence, (c) lower cost for tiny single-user programs, (d) integrity enforcement? Give the letter.", ["Options (a), (b) and (d) are standard advantages.", "A DBMS adds overhead, so for a tiny single-user program it is not cheaper."], "**c**", verify=lambda: "c")],
         traps=[("Redundancy is not fully removed", "A DBMS controls redundancy; some is kept on purpose, for example indexes and replicas for speed."),
                ("A DBMS is not the database", "The database is the data; the DBMS is the software that manages it. Together with the applications they form the database system."),
                ("Data independence is a goal of the architecture", "Do not credit it to the file system; programs there depend on file formats.")],
         quick=[("Data stored in many places that can disagree is called", ["redundancy and inconsistency", "isolation", "atomicity", "durability"], 0, "Copies drift apart when only some are updated."),
                ("Which feature lets many users share data safely?", ["Concurrency control", "Data compression", "File naming", "Spooling"], 0, "Locking or timestamps coordinate transactions."),
                ("The software that manages a database is the", ["DBMS", "schema", "instance", "data dictionary"], 0, "It defines, stores and protects the data."),
                ("A disadvantage of a DBMS is", ["extra cost and complexity", "no query language", "no recovery", "no security"], 0, "Cost, complexity and overhead are the usual drawbacks.")],
         summary=["A database is shared, organised data; a DBMS is the software that manages it.", "File processing causes redundancy, inconsistency, isolation, integrity, atomicity, concurrency and security problems.", "A DBMS gives a query language, integrity, concurrency control, recovery, views and data independence.", "Costs: money, complexity, overhead and a single point of failure.", "Plain files can win for tiny single-user tasks."],
         subs=["Database & DBMS"], weight=2)

A.lesson("dbms-users", "Database users and the DBA",
         key="People meet a database in different roles: end users who run ready-made programs, application programmers who write them, sophisticated users who write queries directly, and specialised users who build non-standard applications. The database administrator controls the whole system.",
         analogy=("🏨", "A hotel", "Guests (naive users) use the front desk. Staff who build the booking tools (programmers) and managers who ask custom questions (sophisticated users) work behind it. The hotel manager (DBA) decides who may enter which room."),
         defs=[("Naive (parametric) user", "An end user who works through a ready-made application form or menu and never writes queries, such as a bank teller or ticket clerk."),
               ("Database administrator (DBA)", "The person or team with central control over the data and the DBMS: schema, storage, access, backup and performance."),
               ("Sophisticated user", "A user, such as an analyst, who writes queries directly in a query language or uses analysis tools.")],
         parts=[dict(h="The kinds of user", md="""| Role | What they do | Typical tool |
|---|---|---|
| Naive user | runs standard transactions repeatedly | forms and menus of an application |
| Application programmer | writes the programs that naive users run | host language with embedded SQL or an API |
| Sophisticated user | asks ad-hoc questions | SQL or analytical tools; no programs written |
| Specialised user | builds unusual applications: CAD, GIS, knowledge bases | the DBMS's extensible data types |
| Database designer | decides entities, relationships and constraints | ER diagrams, design tools |"""),
                 dict(h="Responsibilities of the DBA", md="""The DBA:

1. **defines the schema** and the storage structure (using DDL), including indexes;
2. **grants access** and manages authorisation, with GRANT and REVOKE;
3. **monitors performance** and tunes it, for example by adding indexes;
4. **plans backup and recovery** so that data survives a failure;
5. **maintains integrity** by defining constraints and checking them;
6. **modifies the schema** and the physical organisation as needs change;
7. **provides liaison** between users and designers and manages data security."""),
                 dict(h="Where the roles meet the system", md="""A naive user reaches the database only through an application, and the application reaches it through the DBMS. A sophisticated user reaches the DBMS directly through a query interface. The DBA works at the schema level and uses privileged commands that other users cannot run. Questions in GATE usually ask who performs a given task, so link each task to its role.""")],
         examples=[Ex("Match the role", "A bank clerk uses a fixed screen to deposit money. Is this user naive, sophisticated or an application programmer? Answer with one of these.", ["The clerk runs a ready-made transaction.", "No query is written by the clerk."], "**naive**", verify=lambda: "naive"),
                   Ex("Who grants access?", "Who normally decides which users may read the Salary table: the DBA, the naive user or the application programmer?", ["Granting authorisation is a central control task.", "The DBA owns that control."], "**the DBA**", verify=lambda: "the DBA"),
                   Ex("Count the duties", "From this list how many are DBA duties? (1) define schema, (2) type a form entry, (3) tune indexes, (4) plan backups, (5) write the booking program.", ["Schema definition, tuning and backup planning are DBA duties.", "Typing a form entry is a naive user's act and writing a program is a programmer's act."], "**3**", verify=lambda: str(len([1, 3, 4]))),
                   Ex("GATE style", "An analyst types SELECT queries directly against the data warehouse without writing a program. Which kind of user is the analyst?", ["Direct queries mean a query language, not a program.", "That defines a sophisticated user."], "**sophisticated user**", verify=lambda: "sophisticated user")],
         traps=[("The DBA is not the designer only", "The DBA also runs the system: security, backup, tuning and recovery."),
                ("Application programmers are not end users", "They write the programs that naive users run."),
                ("Sophisticated users do not write programs", "They give queries directly; if they build an application they become programmers.")],
         quick=[("A user who only fills in a form is", ["naive", "sophisticated", "the DBA", "a designer"], 0, "Naive users run ready-made transactions."),
                ("Who creates indexes to improve performance?", ["DBA", "naive user", "end customer", "browser"], 0, "Tuning is a DBA duty."),
                ("Which role writes embedded SQL programs?", ["Application programmer", "Naive user", "Sophisticated user", "Auditor"], 0, "They write the application code."),
                ("GRANT and REVOKE are mainly used by the", ["DBA", "naive user", "operating system", "compiler"], 0, "Authorisation is controlled centrally.")],
         summary=["Users: naive, application programmers, sophisticated, specialised; designers shape the schema.", "Naive users run fixed transactions through forms.", "Sophisticated users query directly without writing programs.", "The DBA owns schema, access, backup, tuning, integrity and recovery planning."],
         subs=["Users & DBA"], weight=2)

A.lesson("dbms-tiers", "One-, two- and three-tier architectures",
         key="In a 1-tier system the user works directly on the DBMS. In 2-tier the client application talks straight to the DBMS server. In 3-tier an application server sits between the client and the database, so the client never touches the data directly.",
         analogy=("🍽️", "A restaurant", "In a 1-tier kitchen you cook for yourself. In 2-tier you give your order to the cook. In 3-tier a waiter takes the order, applies the house rules and passes it on, which is safer and scales to many guests."),
         defs=[("Tier", "A logical layer of an application with its own responsibility: presentation, business logic or data."),
               ("Three-tier architecture", "Client (presentation), application server (business logic) and database server (data), each replaceable independently.")],
         parts=[dict(h="Three ways to build", md="""| Architecture | Layers | Example | Strength | Weakness |
|---|---|---|---|---|
| 1-tier | user, application and DBMS on one machine | a local Access or SQLite file | simple, no network | no sharing, no central control |
| 2-tier | client application ↔ DBMS server | a desktop program using ODBC or JDBC | simple and fast to build | business logic in every client; hard to update and to secure |
| 3-tier | client ↔ application server ↔ DBMS | a web application | central business rules, better security and scaling | more components and latency |"""),
                 dict(h="Why the middle tier helps", md="""In 2-tier systems the client holds the business rules and often the database credentials, so every change must be shipped to all clients and the database is exposed. In 3-tier systems the client sends requests to the application server, which validates them, applies rules and issues the SQL. The database can then accept connections only from the server. Many servers can share the load, and clients stay thin.

Connection standards matter here: **ODBC** and **JDBC** let an application talk to different DBMSs through one interface."""),
                 dict(h="Inside the DBMS", md="""Whatever the tier layout, a DBMS has the same internal parts: the **query processor** (parser, optimiser, evaluator), the **storage manager** (buffer, file and index managers) and the **transaction manager** (concurrency control and recovery). The tiers describe where the application runs, not how the DBMS is built.""")],
         examples=[Ex("Identify the tier", "A web browser sends a request to a web application, which queries a separate database server. How many tiers does this system have?", ["Browser is the client tier.", "The web application is the middle tier and the database server is the third."], "**3**", verify=lambda: str(len(["client", "application", "database"]))),
                   Ex("Security", "In which of 2-tier or 3-tier design can the database accept connections only from a trusted server? Answer 2-tier or 3-tier.", ["In a 2-tier design every client connects directly.", "Only the 3-tier layout has a server in between."], "**3-tier**", verify=lambda: "3-tier"),
                   Ex("Update cost", "A business rule changes. In a 2-tier system it lives in 500 client copies; in a 3-tier system it lives in the application server. How many copies must be updated in each?", ["2-tier: every client has the rule, so 500 copies.", "3-tier: one central copy."], "**500 and 1**", verify=lambda: "500 and 1"),
                   Ex("GATE style", "Which architecture has the client application communicating directly with the database server through ODBC or JDBC? Answer 1-tier, 2-tier or 3-tier.", ["ODBC and JDBC connect an application to a DBMS.", "A direct client-to-server link with no middle layer is 2-tier."], "**2-tier**", verify=lambda: "2-tier")],
         traps=[("Two machines is not always two tiers", "Tiers are logical layers. A web server plus database server is 3-tier because the browser is the first tier."),
                ("Thin client does not mean no logic", "In 3-tier systems the logic exists, but on the application server."),
                ("Tiers are not the three schema levels", "Tiers describe the deployment; the three-schema levels (external, conceptual, internal) describe data abstraction.")],
         quick=[("Which design places business logic on a middle server?", ["3-tier", "2-tier", "1-tier", "none"], 0, "The application server holds the rules."),
                ("A local SQLite file used by one program is", ["1-tier", "2-tier", "3-tier", "distributed"], 0, "User, application and data are on one machine."),
                ("ODBC and JDBC are", ["standard database access interfaces", "storage formats", "query optimisers", "recovery logs"], 0, "They give applications a common API."),
                ("A weakness of 2-tier systems is", ["business logic duplicated in clients", "no network", "no SQL", "no queries"], 0, "Every client must be updated.")],
         summary=["1-tier: everything on one machine; 2-tier: client talks to the DBMS server; 3-tier adds an application server.", "3-tier gives central business rules, better security and easier scaling.", "ODBC/JDBC provide common access to different DBMSs.", "Tiers are about deployment; the internal parts of a DBMS stay the same."],
         subs=["Tiers & components"], weight=2)

A.lesson("dbms-abstraction", "Data abstraction and the three-schema architecture",
         key="The three-schema architecture separates what a user sees (external level), what the database means (conceptual level) and how it is stored (internal level). Mappings between the levels give data independence: physical independence protects the conceptual schema from storage changes, logical independence protects views from conceptual changes.",
         analogy=("🗺️", "A map with layers", "A tourist sees only a street map, the city planner sees all roads and rules, and the surveyor sees the ground data. Re-surveying the ground should not change the tourist's map."),
         defs=[("Data abstraction", "Hiding storage details from users and showing only what they need."),
               ("Physical data independence", "The ability to change the internal schema, such as indexes or file organisation, without changing the conceptual schema."),
               ("Logical data independence", "The ability to change the conceptual schema without changing external schemas or application programs.")],
         parts=[dict(h="The three levels", md="""| Level | Also called | Describes | Who works at it |
|---|---|---|---|
| External | view level | the part of the database one user group sees | end users, programmers |
| Conceptual | logical level | all entities, attributes, relationships and constraints | DBA, designers |
| Internal | physical level | files, record layout, indexes, access paths | DBA, storage engineers |

There is one conceptual schema and one internal schema but many external schemas."""),
                 dict(h="Mappings and independence", md="""Two **mappings** connect the levels: external/conceptual and conceptual/internal. When the lower level changes, only the mapping is rewritten.

- Add an index or move the file to a faster disk: only the conceptual/internal mapping changes → **physical independence**.
- Add a column or split a table: the external/conceptual mappings are rewritten so existing views and programs keep working → **logical independence**.

Logical independence is harder to achieve because programs depend on the logical structure; physical independence is common in modern systems."""),
                 dict(h="Data abstraction in three words", md="""The same idea can be said as three levels of abstraction. **Physical**: how a record is stored (bytes, blocks, B+ tree). **Logical**: what data is stored and how it relates. **View**: only the slice a user needs, which also gives security because other columns stay hidden.""")],
         examples=[Ex("Which independence", "A DBA creates a B+ tree index on Student.roll. No program or view changes. Which independence is shown? Answer 'physical' or 'logical'.", ["An index is a storage structure.", "The conceptual schema is unchanged."], "**physical**", verify=lambda: "physical"),
                   Ex("Which level", "A view shows only Name and Dept of employees and hides Salary. At which schema level is it defined?", ["It describes the portion one user group sees.", "That is the external level."], "**external**", verify=lambda: "external"),
                   Ex("Count the schemas", "A database has 1 conceptual schema, 1 internal schema and 6 user views. How many schemas does it have in all?", ["Each user view is an external schema.", "Add them: 6 + 1 + 1."], "**8**", verify=lambda: str(6 + 1 + 1)),
                   Ex("GATE style", "Adding a new attribute to a table without rewriting existing application programs demonstrates which property? Answer in two words.", ["The conceptual schema changed.", "Programs still run, so this is the independence of the upper levels from it."], "**logical independence**", verify=lambda: "logical independence")],
         traps=[("Swapping the two independences", "Physical = storage changes hidden from the conceptual schema. Logical = conceptual changes hidden from views and programs."),
                ("One schema per level is wrong", "Only the external level has many schemas."),
                ("Views are not stored files", "An external schema is a definition; it is not a copy of the data.")],
         quick=[("Indexes belong to the", ["internal level", "external level", "conceptual level", "application"], 0, "They are access paths."),
                ("Which independence is harder to achieve?", ["Logical", "Physical", "Neither", "Both equally"], 0, "Applications are tied to the logical structure."),
                ("The level with many schemas is the", ["external level", "conceptual level", "internal level", "none"], 0, "Each user group may have its own view."),
                ("A mapping between levels is rewritten when", ["a lower level changes", "a user logs in", "a query is run", "a disk is full"], 0, "Rewriting the mapping preserves independence.")],
         summary=["External = views, conceptual = whole logical design, internal = storage.", "Two mappings connect the three levels.", "Physical independence: change storage without touching the conceptual schema.", "Logical independence: change the conceptual schema without touching views and programs; it is harder.", "Views also give security by hiding data."],
         subs=["DBMS architecture"], weight=3)

A.lesson("dbms-lang", "Schema, instance, data dictionary and database languages",
         key="The schema is the stable description of the database, the instance is its current content, and the data dictionary stores the schema as data. DDL defines structure, DML manipulates data, DCL controls access and TCL controls transactions.",
         analogy=("📐", "A blueprint and a furnished house", "The blueprint is the schema and rarely changes. The furniture inside today is the instance and changes daily. The index of all blueprints kept by the architect is the data dictionary."),
         defs=[("Schema", "The overall description of the database: tables, columns, types, relationships and constraints. It changes rarely."),
               ("Instance", "The collection of data stored in the database at a particular moment; it changes with every update."),
               ("Data dictionary", "The catalogue where the DBMS stores metadata, such as table names, column types, indexes, constraints and users.")],
         parts=[dict(h="Schema, instance and the dictionary", md="""A **schema** is to a database what a type declaration is to a program; an **instance** is a value of that type. A *valid* instance satisfies every constraint of the schema. Schemas exist at the three levels: the physical, logical and external (sub-schemas).

The **data dictionary** (system catalogue) is itself a set of tables the DBMS maintains. Its contents are **metadata** (data about data). The DBMS consults it to parse, check and optimise every query."""),
                 dict(h="The four sub-languages of SQL", md="""| Language | Purpose | Commands |
|---|---|---|
| DDL (data definition) | define and change schema | CREATE, ALTER, DROP, TRUNCATE, RENAME |
| DML (data manipulation) | read and change data | SELECT, INSERT, UPDATE, DELETE |
| DCL (data control) | permissions | GRANT, REVOKE |
| TCL (transaction control) | transactions | COMMIT, ROLLBACK, SAVEPOINT |

SELECT is classed as DML (some books call it DQL). **Procedural** DML tells the system how to get the data; **declarative** (non-procedural) DML, like SQL, only says what is wanted."""),
                 dict(h="Ways to reach the database", md="""Users interact through **menu or form interfaces**, a **command-line** or **query language** interface, **embedded SQL** inside a host language (translated by a precompiler), **call-level APIs** such as JDBC and ODBC, and **graphical** or natural-language tools. Whichever is used, the request ends as DDL or DML handled by the same DBMS engine.""")],
         examples=[Ex("Classify", "Classify these as DDL, DML, DCL or TCL, in order: CREATE TABLE, UPDATE, GRANT, COMMIT.", ["CREATE defines structure: DDL.", "UPDATE changes data: DML. GRANT gives permissions: DCL. COMMIT ends a transaction: TCL."], "**DDL, DML, DCL, TCL**", verify=lambda: "DDL, DML, DCL, TCL"),
                   Ex("Schema or instance", "A table Student(roll, name) holds 100 rows. 10 rows are inserted. Which changed: the schema or the instance?", ["Only data changed.", "The columns and constraints are the same."], "**the instance**", verify=lambda: "the instance"),
                   Ex("Count the changes", "In a day: 3 ALTER TABLE statements, 40 INSERTs, 5 DELETEs and 2 CREATE INDEX statements run. How many of them can change the schema?", ["ALTER and CREATE INDEX are DDL, so they change structure.", "INSERT and DELETE change only the instance. Add 3 + 2."], "**5**", verify=lambda: str(3 + 2)),
                   Ex("GATE style", "Which of these is NOT a DML statement: SELECT, INSERT, DROP, DELETE? Give the one.", ["SELECT, INSERT and DELETE work on data.", "DROP removes a table object, a structural change."], "**DROP**", verify=lambda: "DROP")],
         traps=[("TRUNCATE is DDL", "It empties a table but is classed as DDL because it cannot be rolled back in most systems."),
                ("SELECT is not DDL", "It reads data; it never changes the schema."),
                ("Schema is not the data", "Updating data never changes the schema, and the dictionary holds the schema, not the user data.")],
         quick=[("Metadata is stored in the", ["data dictionary", "log", "index", "buffer"], 0, "It is the system catalogue."),
                ("ALTER TABLE belongs to", ["DDL", "DML", "DCL", "TCL"], 0, "It changes schema."),
                ("GRANT belongs to", ["DCL", "DDL", "DML", "TCL"], 0, "It controls access."),
                ("A language where the user states only what is wanted is", ["declarative", "procedural", "machine", "assembly"], 0, "SQL is declarative.")],
         summary=["Schema = structure (rarely changes); instance = current data (changes often).", "The data dictionary stores metadata.", "DDL defines, DML manipulates, DCL controls access, TCL controls transactions.", "SQL is declarative; embedded SQL and APIs let programs use it."],
         subs=["Languages & schema"], weight=2)
