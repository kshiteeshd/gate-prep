"""Databases · Module 14 Advanced and Miscellaneous Concepts (brief)."""
from learn import Ex
from learn.author import Author

A = Author("DBMS")

A.lesson("dbms-ad-dist", "Distributed databases: fragmentation, replication and transparency",
         key="A distributed database stores data on several sites connected by a network and presents it as one database. Fragmentation splits a relation into pieces placed at different sites (horizontal by rows, vertical by columns, or mixed), replication keeps copies at several sites, and transparency hides these facts from the user.",
         analogy=("🏬", "A chain of shops", "Each branch keeps the stock of its own area (fragments); popular items are stocked in several branches (replicas); a customer asks the chain and does not care which branch answers (transparency)."),
         defs=[("Horizontal fragmentation", "Splitting a relation into subsets of its tuples by a condition; the relation is the union of the fragments."),
               ("Vertical fragmentation", "Splitting a relation into subsets of its attributes, each including the key; the relation is the join of the fragments."),
               ("Replication", "Storing copies of a fragment at more than one site.")],
         parts=[dict(h="Fragmentation", md="""| Kind | How | Rebuild | Rule |
|---|---|---|---|
| Horizontal | σ_condition(R) per site | union | fragments disjoint and together complete |
| Vertical | π_attributes(R) per site, each with the key | natural join on the key | every attribute appears in some fragment |
| Mixed (hybrid) | both | union and join | |

A good fragmentation is **complete** (no data lost), **reconstructible** (the original can be rebuilt) and **disjoint** (no unwanted overlap; the key is repeated in vertical fragments on purpose)."""),
                 dict(h="Replication and transparency", md="""**Replication** improves **availability** (a site can fail) and **read speed** (read the nearest copy) but makes **updates** costlier: all copies must change and stay consistent. **Transparency** hides: **fragmentation** (the user sees one relation), **replication** (the user does not know copies exist), **location** (the user does not know where data lives) and **network** details."""),
                 dict(h="Query processing", md="""The main cost of a distributed query is **data transferred over the network**, not disk time. A **semijoin** sends only the join-attribute values of one relation to the other site to filter tuples before shipping, which can save transfers: r ⋉ s = π_{R}(r ⋈ s).""")],
         examples=[Ex("Horizontal fragments", "Student (6000 tuples) is split horizontally by branch into 3 fragments of 2000, 1500 and 2500 tuples. How many tuples does the union have?", ["Horizontal fragments are disjoint, so sizes add."], "**6000**", verify=lambda: str(2000 + 1500 + 2500)),
                   Ex("Vertical fragments", "R(K, A, B, C) is split vertically into R1(K, A) and R2(K, B, C). Which operation rebuilds R? Answer join or union.", ["Vertical fragments share only the key.", "They are glued by joining on the key."], "**join**", verify=lambda: "join"),
                   Ex("Replication factor", "A fragment of 50 MB is stored at 3 sites. How much storage does it use in total?", ["Three copies."], "**150 MB**", verify=lambda: "%d MB" % (3 * 50)),
                   Ex("GATE style: transparency", "Which transparency lets users write queries without knowing which site stores a fragment? Answer location or replication.", ["The user need not know where."], "**location transparency**", verify=lambda: "location transparency")],
         traps=[("Vertical fragments must repeat the key", "Otherwise the join cannot rebuild the relation."),
                ("Replication costs updates", "More copies means more writes to keep consistent."),
                ("Network cost dominates", "Count transferred data, not disk blocks.")],
         quick=[("Horizontal fragments are recombined by", ["union", "join", "difference", "division"], 0, "Disjoint sets of tuples."),
                ("Vertical fragments are recombined by", ["join on the key", "union", "intersection", "selection"], 0, "They share the key."),
                ("Replication improves", ["availability and read speed", "update speed", "storage use", "consistency"], 0, "Copies can answer reads."),
                ("The main cost of distributed query processing is", ["network transfer", "CPU", "compilation", "parsing"], 0, "Data shipping.")],
         summary=["Fragmentation: horizontal (rows, union), vertical (columns with key, join), mixed.", "Replication gives availability and fast reads but costly updates.", "Transparency hides fragmentation, replication, location and network.", "Distributed query cost is dominated by network transfer; semijoins reduce it."],
         subs=["Distributed databases"], weight=2)

A.lesson("dbms-ad-2pc", "Distributed transactions: two-phase commit",
         key="A distributed transaction must commit at all sites or at none. The two-phase commit (2PC) protocol does this: in phase 1 the coordinator asks all participants to prepare and they vote yes or no; in phase 2 the coordinator decides commit if all voted yes, else abort, and tells everyone.",
         analogy=("🗳️", "Unanimous decision", "A chairperson asks everyone 'are you ready?'. Only if every member says yes is the decision announced as final; one 'no' cancels it for all."),
         defs=[("Coordinator", "The site that runs the commit protocol for a distributed transaction."),
               ("Two-phase commit", "A protocol with a voting (prepare) phase and a decision (commit or abort) phase that gives atomic commitment across sites.")],
         parts=[dict(h="The protocol", md="""**Phase 1 (voting)**: the coordinator writes ⟨prepare T⟩ to its log and sends *prepare* to every participant. Each participant that can commit writes ⟨ready T⟩ to its log (so it can still commit after a crash) and replies **yes**; otherwise it writes ⟨no T⟩ and replies **no**.

**Phase 2 (decision)**: if **all** replied yes, the coordinator writes ⟨commit T⟩ and sends *commit*; if any replied no or timed out, it writes ⟨abort T⟩ and sends *abort*. Participants log the decision, act and acknowledge."""),
                 dict(h="Failures", md="""A participant that voted yes is **in doubt** until it hears the decision: it cannot commit or abort alone and must wait or ask the coordinator or the other sites. If the coordinator crashes after collecting votes, participants may be **blocked**: this is the main weakness of 2PC. If a participant fails before voting, the coordinator aborts. After recovery a site reads its log: ⟨commit⟩ → redo, ⟨abort⟩ → undo, ⟨ready⟩ with no decision → ask the coordinator, no ⟨ready⟩ → abort."""),
                 dict(h="Cost and alternatives", md="""For n participants 2PC uses about **3n messages** in the failure-free case (n prepare, n votes, n decisions) plus n acknowledgements. **Three-phase commit** adds a pre-commit phase to avoid blocking in the absence of network partitions. Distributed **concurrency control** uses locking (single lock manager, primary copy or majority protocol) or timestamps; distributed **deadlocks** need a global wait-for graph.""")],
         examples=[Ex("Decision rule", "A coordinator receives votes yes, yes, no from three participants. What does it decide?", ["Any no vote forces abort."], "**abort**", verify=lambda: "abort" if "no" in ["yes", "yes", "no"] else "commit"),
                   Ex("Message count", "A coordinator runs 2PC with 4 participants, all voting yes. Count prepare, vote and decision messages (ignore acknowledgements).", ["4 prepare, 4 votes and 4 decisions."], "**12**", verify=lambda: str(3 * 4)),
                   Ex("In doubt", "A participant has logged ⟨ready T⟩ and the coordinator crashes before sending the decision. Can the participant commit on its own? Answer yes or no.", ["It voted yes but does not know whether every other site did.", "It must wait."], "**no**", verify=lambda: "no"),
                   Ex("GATE style: recovery", "After a crash a participant's log has ⟨ready T⟩ but no commit or abort. What must it do? Answer in a few words.", ["It cannot decide alone.", "It asks the coordinator."], "**ask the coordinator**", verify=lambda: "ask the coordinator")],
         traps=[("Unanimity", "One no vote (or a timeout) aborts the transaction."),
                ("The ready record", "A participant must log ready before replying yes, so it can commit after a crash."),
                ("Blocking", "2PC blocks if the coordinator fails after the votes.")],
         quick=[("2PC commits only if", ["all participants vote yes", "a majority votes yes", "the coordinator agrees", "any participant votes yes"], 0, "Unanimity."),
                ("The first phase of 2PC is the", ["voting (prepare) phase", "commit phase", "abort phase", "recovery phase"], 0, "The coordinator collects votes."),
                ("A participant that voted yes and has no decision is", ["in doubt", "aborted", "committed", "idle"], 0, "It waits for the coordinator."),
                ("The main weakness of 2PC is", ["blocking", "too few messages", "no logging", "no atomicity"], 0, "Waiting for a failed coordinator.")],
         summary=["Phase 1: prepare and vote; phase 2: commit if all yes, else abort.", "Participants log ⟨ready⟩ before voting yes.", "An in-doubt participant must wait for the coordinator's decision.", "About 3n messages for n participants; blocking is the weakness."],
         subs=["Two-phase commit"], weight=2)

A.lesson("dbms-ad-sec", "Database security: authentication, authorisation, privileges and roles",
         key="Security means only the right users do only the right things. Authentication proves who the user is; authorisation decides what the user may do, using privileges granted with GRANT and removed with REVOKE; roles bundle privileges; views restrict what is visible; encryption and auditing protect and record access.",
         analogy=("🛂", "Airport security", "The passport check is authentication. The boarding pass decides which gate and which flight you may use (authorisation). Staff passes with set permissions are roles."),
         defs=[("Authentication", "Establishing that a user is who they claim to be, for example with a password or a certificate."),
               ("Authorisation", "Deciding which operations an authenticated user may perform on which objects."),
               ("Role", "A named set of privileges that can be granted to users and to other roles.")],
         parts=[dict(h="Privileges with GRANT and REVOKE", md="""GRANT privileges ON object TO user [WITH GRANT OPTION]; REVOKE privileges ON object FROM user [CASCADE | RESTRICT].

Privileges include SELECT, INSERT, UPDATE (optionally on specific columns), DELETE, REFERENCES and EXECUTE. The **owner** has all privileges. WITH GRANT OPTION lets the grantee pass the privilege on, which creates a **grant graph**: if the original grant is revoked with CASCADE, the privileges that depended on it are revoked too, unless the grantee holds them from another source."""),
                 dict(h="Roles, views and the access matrix", md="""A **role** such as *clerk* collects privileges; users get the role. A **view** exposes selected rows and columns, so a user can be given SELECT on the view and nothing on the base table. The **access matrix** has subjects as rows and objects as columns; its cells hold the allowed operations. **Discretionary** control (GRANT) leaves permissions to owners; **mandatory** control uses security levels (top secret, secret, …) with rules such as *no read up, no write down*."""),
                 dict(h="Threats and defences", md="""**SQL injection** inserts SQL text through user input; defend with **parameterised queries**. **Encryption** protects data at rest and in transit. **Auditing** logs who did what. **Inference attacks** deduce confidential values from statistics; limit queries on small groups. The **principle of least privilege** gives each user only what the work needs.""")],
         examples=[Ex("Grant", "Which statement lets user ravi read table Emp and also pass that right to others?", ["SELECT is the privilege and WITH GRANT OPTION allows passing it on."], "**GRANT SELECT ON Emp TO ravi WITH GRANT OPTION**", verify=lambda: "GRANT SELECT ON Emp TO ravi WITH GRANT OPTION"),
                   Ex("Cascade", "A grants a privilege to B with grant option, and B grants it to C. A revokes it from B with CASCADE. Does C still hold it? Answer yes or no (C has no other source).", ["C's privilege depended on B's, which A revoked with CASCADE."], "**no**", verify=lambda: "no"),
                   Ex("Which concept", "A user logs in with a password. Is this authentication or authorisation?", ["Proving identity is authentication."], "**authentication**", verify=lambda: "authentication"),
                   Ex("GATE style: view", "To let a clerk see only the names and departments of employees, grant SELECT on a view or on the base table? Answer view or base table.", ["A view limits columns; the base table would expose salary."], "**view**", verify=lambda: "view")],
         traps=[("Authentication is not authorisation", "Identity versus permission."),
                ("Revoking without cascade", "Dependent privileges may stay or the revoke may be refused (RESTRICT)."),
                ("Views are not copies", "They give controlled access to base data.")],
         quick=[("GRANT and REVOKE belong to", ["DCL", "DDL", "DML", "TCL"], 0, "Data control language."),
                ("A role is", ["a named set of privileges", "a table", "a transaction", "an index"], 0, "It simplifies administration."),
                ("SQL injection is best prevented by", ["parameterised queries", "bigger passwords", "more indexes", "views only"], 0, "Input is never treated as SQL text."),
                ("The principle of least privilege means", ["give only the rights needed", "give all rights", "share passwords", "avoid roles"], 0, "Minimise the damage.")],
         summary=["Authentication = identity; authorisation = permitted operations.", "GRANT … WITH GRANT OPTION lets privileges propagate; REVOKE CASCADE removes dependents.", "Roles and views simplify and restrict access.", "Defend with parameterised queries, encryption, auditing and least privilege."],
         subs=["Database security"], weight=2)

A.lesson("dbms-ad-nosql", "NoSQL, the CAP theorem and ACID versus BASE",
         key="NoSQL systems trade some relational features for scale, flexibility and availability. The CAP theorem says a distributed store cannot guarantee consistency, availability and partition tolerance all at once; during a network partition it must choose consistency or availability. Many NoSQL systems follow BASE instead of ACID.",
         analogy=("🌐", "Two branches and a cut phone line", "If the line between two bank branches is cut, each branch can either refuse requests until reconnected (consistent but unavailable) or keep serving using its local copy (available but possibly inconsistent)."),
         defs=[("CAP theorem", "A distributed data store cannot at the same time provide consistency, availability and partition tolerance; in a partition it must give up consistency or availability."),
               ("BASE", "Basically Available, Soft state, Eventually consistent: a weaker alternative to ACID that favours availability."),
               ("Eventual consistency", "If no new updates are made, all replicas eventually converge to the same value.")],
         parts=[dict(h="Families of NoSQL stores", md="""| Family | Data model | Examples | Good for |
|---|---|---|---|
| Key-value | key → opaque value | Redis, DynamoDB | caches, sessions |
| Document | key → JSON document | MongoDB, CouchDB | flexible records |
| Column-family | rows with wide, sparse column groups | Cassandra, HBase | large write-heavy data |
| Graph | nodes and edges | Neo4j | relationships, paths |

They typically scale **horizontally** (add machines, shard by key), have flexible or no fixed schema and offer simple query interfaces."""),
                 dict(h="CAP and ACID versus BASE", md="""**C**onsistency (every read sees the latest write), **A**vailability (every request gets a non-error answer), **P**artition tolerance (the system works despite lost messages). Partitions happen in real networks, so the real choice is **CP** (stay consistent, refuse some requests) or **AP** (stay available, allow stale reads).

| | ACID (relational) | BASE (many NoSQL) |
|---|---|---|
| consistency | strong, after every transaction | eventual |
| availability | may block under failure | high |
| focus | correctness of transactions | scale and uptime |
| scaling | mostly vertical | horizontal |"""),
                 dict(h="Choosing", md="""Use a relational DBMS when the data is structured, relationships matter and transactions must be correct. Consider NoSQL for massive scale, flexible schema or simple access by key. Modern systems mix both ('NewSQL' tries to give SQL and ACID at scale).""")],
         examples=[Ex("CAP choice", "During a network partition a store keeps answering reads and writes at both sides. Which two CAP properties does it keep: CP or AP? Answer one.", ["It stays available and tolerates the partition.", "Consistency is relaxed."], "**AP**", verify=lambda: "AP"),
                   Ex("Data model", "A social network stores 'who follows whom'. Which NoSQL family fits best: key-value or graph? Answer one.", ["The data is mostly relationships."], "**graph**", verify=lambda: "graph"),
                   Ex("Count", "How many of the three CAP properties can a distributed system guarantee together during a partition? Answer a number.", ["During a partition it must choose between consistency and availability, so it keeps partition tolerance plus one more."], "**2**", verify=lambda: "2"),
                   Ex("GATE style: BASE", "Which letter of BASE refers to replicas converging after updates stop? Answer the word.", ["That is the E."], "**eventually consistent**", verify=lambda: "eventually consistent")],
         traps=[("CAP is about partitions", "Without a partition you can have both C and A."),
                ("Eventual consistency is not no consistency", "Replicas converge once updates stop."),
                ("NoSQL is not 'no SQL ever'", "Many support SQL-like languages; the term means 'not only SQL'.")],
         quick=[("CAP stands for", ["consistency, availability, partition tolerance", "cache, atomicity, persistence", "commit, abort, prepare", "concurrency, atomicity, performance"], 0, "The three properties."),
                ("BASE favours", ["availability", "strong consistency", "serialisability", "locking"], 0, "Eventual consistency."),
                ("A document store keeps", ["JSON-like documents", "only integers", "graphs", "files only"], 0, "Flexible schema."),
                ("During a partition a CP system", ["refuses some requests", "serves stale data always", "ignores consistency", "has no replicas"], 0, "It keeps consistency.")],
         summary=["NoSQL families: key-value, document, column-family, graph.", "CAP: during a partition choose consistency (CP) or availability (AP).", "BASE: basically available, soft state, eventual consistency; ACID: strong consistency.", "Pick by data shape, scale and consistency needs."],
         subs=["NoSQL & CAP"], weight=2)

A.lesson("dbms-ad-dw", "Data warehousing: OLTP, OLAP and schemas",
         key="OLTP systems run many short transactions on current data; OLAP systems answer complex analytical queries on large amounts of historical data held in a data warehouse. A warehouse is organised as a star or snowflake schema: a central fact table of measures linked to dimension tables.",
         analogy=("📊", "A till and a yearly report", "The shop's till records each sale quickly (OLTP). The head office pours all years of sales into one place to study trends by month, region and product (OLAP)."),
         defs=[("OLTP", "Online transaction processing: many short, simple read-write transactions on current operational data."),
               ("OLAP", "Online analytical processing: complex read-mostly queries that aggregate large volumes of historical data."),
               ("Fact table", "The central table of a warehouse schema holding numeric measures and foreign keys to the dimension tables.")],
         parts=[dict(h="OLTP versus OLAP", md="""| | OLTP | OLAP |
|---|---|---|
| purpose | run the business | analyse the business |
| data | current, detailed | historical, summarised |
| queries | short, simple, by key | long, aggregate, scans |
| updates | frequent | batch loads |
| users | clerks, many | analysts, few |
| design | normalised | denormalised (star schema) |
| metric | transactions per second | query response time |"""),
                 dict(h="Star and snowflake schemas", md="""A **star schema** has one **fact table** (for example Sales with measures *amount* and *quantity* and foreign keys *date_id*, *product_id*, *store_id*) surrounded by **dimension tables** (Date, Product, Store), each denormalised (a Product row holds its category and brand). A **snowflake schema** normalises the dimensions into sub-tables (Product → Category → Department): less redundancy, more joins. The fact table is the largest; its key is the combination of the dimension keys."""),
                 dict(h="OLAP operations", md="""**Roll-up** aggregates to a coarser level (day → month); **drill-down** goes to finer detail; **slice** fixes one dimension value; **dice** selects a sub-cube on several dimensions; **pivot** rotates the axes. A **data cube** stores aggregates for all combinations of dimensions: n dimensions give **2ⁿ** group-by combinations (or Π(Lᵢ + 1) when dimension i has Lᵢ hierarchy levels). Data is loaded by **ETL** (extract, transform, load).""")],
         examples=[Ex("Classify", "A query summing sales by region and year over ten years of data is OLTP or OLAP?", ["It aggregates historical data."], "**OLAP**", verify=lambda: "OLAP"),
                   Ex("Cube", "A data cube has 4 dimensions and no hierarchies. How many group-by combinations (cuboids) does it have?", ["Each dimension is either in the group-by or not: 2⁴."], "**16**", verify=lambda: str(2 ** 4)),
                   Ex("Key of fact table", "A Sales fact table has foreign keys to 3 dimensions. How many attributes are in its primary key (assume it is the combination of dimension keys)?", ["One per dimension."], "**3**", verify=lambda: "3"),
                   Ex("GATE style: roll-up", "Moving from monthly sales to yearly sales is which OLAP operation: roll-up or drill-down? Answer one.", ["Aggregating to a coarser level."], "**roll-up**", verify=lambda: "roll-up")],
         traps=[("Star is denormalised", "The dimensions are not normalised; snowflake normalises them."),
                ("OLAP data are not updated by transactions", "They are loaded in batches by ETL."),
                ("Fact versus dimension", "Facts hold measures; dimensions hold descriptive attributes.")],
         quick=[("A star schema has", ["one fact table and several dimension tables", "only dimension tables", "no keys", "one dimension only"], 0, "Fact in the centre."),
                ("Which is normalised more?", ["snowflake schema", "star schema", "equal", "neither"], 0, "Dimensions are split into sub-tables."),
                ("Roll-up", ["aggregates to a coarser level", "adds detail", "deletes data", "fixes a dimension"], 0, "Day to month."),
                ("OLTP workloads are mainly", ["short update transactions", "large aggregate scans", "batch loads", "backups"], 0, "Many small transactions.")],
         summary=["OLTP: many short transactions on current data; OLAP: aggregate queries on history.", "A warehouse is loaded by ETL and is mostly read.", "Star schema: fact table + denormalised dimensions; snowflake normalises dimensions.", "OLAP operations: roll-up, drill-down, slice, dice, pivot; n dimensions give 2ⁿ cuboids."],
         subs=["Data warehousing"], weight=2)
