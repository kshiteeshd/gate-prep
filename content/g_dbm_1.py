"""Databases · Modules 1-3 statement banks (fundamentals, ER model, mapping)."""
from content.dbmsbank import facts

S = "DBMS"

facts(S, "Introduction to DBMS", "Database & DBMS", "databases and DBMSs",
      [("A DBMS lets many users share one stored copy of the data", "central storage with concurrency control supports sharing"),
       ("A DBMS can enforce integrity constraints in one place instead of in every program", "constraints are declared in the schema"),
       ("Controlled redundancy remains in a DBMS, for example in indexes", "indexes duplicate data on purpose for speed"),
       ("A DBMS supplies a declarative query language", "SQL states what is wanted, not how to find it"),
       ("A DBMS provides recovery so that a crash does not leave half-finished updates", "logging allows undo and redo"),
       ("File processing makes it hard to answer a new kind of question", "each question needs a new program"),
       ("Data isolation is a file-system problem because files have different formats", "combining them needs conversion programs"),
       ("A DBMS adds overhead because of locking, logging and security checks", "these services cost time and memory"),
       ("A database together with the DBMS and applications is a database system", "the three together form the system"),
       ("The data stored is the database, the software that manages it is the DBMS", "data and software are different things")],
      [("A DBMS removes all redundancy from the data", "redundancy is controlled, not eliminated; indexes and replicas stay"),
       ("File-processing systems provide data independence", "programs depend on the file formats there"),
       ("A DBMS never needs a backup because it enforces integrity", "integrity does not protect against media failure; backups and recovery are still needed"),
       ("A DBMS is always faster than plain files for any task", "for a tiny single-user task files can be cheaper and faster"),
       ("The DBMS and the database are the same thing", "the database is the data; the DBMS is the software"),
       ("Atomicity problems arise only in DBMSs", "file systems have them: a crash can leave half an update"),
       ("A DBMS has no single point of failure", "a central server is a single point of failure unless replicated"),
       ("A DBMS requires no administration", "design, tuning, security and backup need a DBA"),
       ("Concurrent-access anomalies cannot occur in a file system", "two programs updating the same file can lose updates")])

facts(S, "Database Users & DBA", "Users & DBA", "database users and the DBA",
      [("Naive users interact with the database through ready-made application programs", "they never write queries"),
       ("Sophisticated users write queries without writing application programs", "they use a query language directly"),
       ("Application programmers write the programs that naive users run", "they use embedded SQL or APIs"),
       ("The DBA grants and revokes authorisation", "access control is centralised"),
       ("The DBA plans backup and recovery", "survival after failure is a DBA duty"),
       ("The DBA tunes performance, for example by creating indexes", "monitoring and tuning is part of administration"),
       ("Specialised users write non-conventional applications such as CAD", "they need extra data types"),
       ("A database designer decides the entities, relationships and constraints", "design precedes implementation"),
       ("The DBA defines the storage structure and access methods", "using the storage definition language")],
      [("A bank teller running standard transactions is a sophisticated user", "a teller uses a fixed form, so is a naive user"),
       ("Application programmers never use SQL", "they embed SQL or call APIs"),
       ("Naive users write ad-hoc SQL queries", "that describes sophisticated users"),
       ("Granting privileges is done by naive users", "it is the DBA's task"),
       ("Only the DBA may read the database", "authorised users of every kind can read what they are permitted to"),
       ("A DBA is not concerned with data security", "security and integrity are core DBA duties"),
       ("Sophisticated users must write application programs", "they give queries directly"),
       ("The DBA is responsible for typing day-to-day transactions", "that is the work of end users")])

facts(S, "DBMS Architecture (Tiers)", "Tiers & components", "DBMS application architectures",
      [("In a 2-tier architecture the client communicates directly with the database server", "there is no middle layer"),
       ("A 3-tier architecture adds an application server between client and database", "the middle tier holds the business logic"),
       ("In a 1-tier architecture the user works directly on the DBMS on one machine", "no network is involved"),
       ("3-tier systems make it easier to change business rules centrally", "the rules live in one server"),
       ("3-tier systems improve security because clients do not connect to the database", "only the application server does"),
       ("JDBC and ODBC give applications a common way to reach a DBMS", "they hide vendor differences"),
       ("The query optimiser is part of the query processor", "it chooses the execution plan"),
       ("The buffer manager belongs to the storage manager", "it caches disk pages in memory"),
       ("The transaction manager coordinates concurrency control and recovery", "these two protect consistency")],
      [("In a 2-tier system the business rules are stored only on the server", "they are usually copied into every client"),
       ("A 3-tier system has no network latency", "an extra tier adds a hop"),
       ("ODBC is a storage format for tables", "it is an access interface"),
       ("The lock manager is part of the query parser", "it belongs to concurrency control"),
       ("A web application with browser, web server and database is 2-tier", "the browser is a third tier"),
       ("1-tier architecture needs a database server on another machine", "everything runs on one machine"),
       ("The three tiers are the same as the three schema levels", "tiers describe deployment; schema levels describe abstraction"),
       ("The recovery manager chooses join orders", "that is the optimiser's job")])

facts(S, "Data Abstraction & Independence", "DBMS architecture", "the three-schema architecture",
      [("The external level contains many schemas, one per user group", "each group has its own view"),
       ("The conceptual level has exactly one schema", "it describes the whole logical design"),
       ("The internal level describes storage structures such as indexes", "it is the physical level"),
       ("Physical data independence lets the DBA add an index without changing the conceptual schema", "storage changes are hidden"),
       ("Logical data independence is harder to achieve than physical independence", "programs depend on the logical structure"),
       ("Views support security by hiding columns and rows", "users see only what the view defines"),
       ("Mappings connect the levels and are rewritten when a lower level changes", "this preserves independence"),
       ("Moving a table to a faster disk affects only the internal schema", "the other levels stay the same"),
       ("Adding a column can be hidden from existing views", "mapping rewrites keep programs working")],
      [("There is one external schema for the whole database", "there is one per user group"),
       ("The conceptual level describes the layout of bytes on disk", "that is the internal level"),
       ("Physical independence means programs need not change when the conceptual schema changes", "that is logical independence"),
       ("Adding an index changes the external schemas", "it changes only the internal level"),
       ("Logical independence is easier than physical independence", "it is the harder one"),
       ("An external schema stores its own copy of the data", "a view is a definition, not a copy"),
       ("The internal level is visible to all end users", "end users see only the external level"),
       ("Data independence does not exist in DBMSs", "it is a main goal of the architecture")])

facts(S, "Database Languages & Schema", "Languages & schema", "schemas and database languages",
      [("The schema changes rarely while the instance changes frequently", "data updates alter the instance only"),
       ("The data dictionary stores metadata about tables, columns and users", "it is the system catalogue"),
       ("CREATE, ALTER and DROP are DDL commands", "they define structure"),
       ("INSERT, UPDATE, DELETE and SELECT are DML commands", "they work on data"),
       ("GRANT and REVOKE are DCL commands", "they control privileges"),
       ("COMMIT and ROLLBACK are transaction-control commands", "they end transactions"),
       ("A declarative language states what result is wanted", "the system chooses how to compute it"),
       ("Embedded SQL is translated by a precompiler", "it becomes host-language calls"),
       ("A valid instance satisfies all constraints of the schema", "that is what validity means")],
      [("INSERT is a DDL command", "it adds data, so it is DML"),
       ("SELECT is a DCL command", "it reads data; it is DML"),
       ("Changing the data changes the schema", "only DDL changes the schema"),
       ("The data dictionary holds the user data", "it holds metadata only"),
       ("DROP TABLE is DML", "it removes a structure, so it is DDL"),
       ("A procedural language only states what is wanted", "that is declarative; procedural states how"),
       ("COMMIT is a DDL command", "it belongs to transaction control"),
       ("The instance is the description of the database", "that is the schema; the instance is the current data")])

# ----------------------------------------------------------------------------- Module 2
facts(S, "Entities", "Entities & attributes", "entities and entity sets",
      [("An entity set is a collection of entities of the same type", "all share the same attributes"),
       ("A strong entity set has a key of its own", "its attributes identify each entity"),
       ("A weak entity set depends on an owner entity set for identification", "its partial key alone is not unique"),
       ("A rectangle is the ER symbol for an entity set", "diamonds are relationships"),
       ("An entity type describes the structure shared by an entity set", "it is the schema level"),
       ("Each row of a table is one entity and the table is the entity set", "rows are instances"),
       ("An entity may be concrete, such as a person, or abstract, such as a course", "both are distinguishable objects"),
       ("The primary key is chosen from the candidate keys of the entity set", "one candidate is selected"),
       ("Something with its own attributes and relationships should be modelled as an entity set", "otherwise it is just an attribute")],
      [("A weak entity set always has its own key", "it does not; that is what makes it weak"),
       ("An entity set and an entity type are the same thing", "the type is the description, the set is the collection"),
       ("An entity set is shown as a diamond", "diamonds are relationships"),
       ("Every entity set may have at most one candidate key", "it may have several"),
       ("The underlined attribute in a diagram is derived", "underline marks the key"),
       ("Two entities of a strong set may have identical key values", "keys are unique"),
       ("A single entity is called an entity set", "an entity set is a collection of entities"),
       ("Any attribute that can be named is an entity set", "simple facts about one entity are attributes")])

facts(S, "Attributes", "Attribute types", "attributes in the ER model",
      [("A composite attribute is made of simple parts", "address = street + city + pin"),
       ("A multivalued attribute can hold several values for one entity", "for example, phone numbers"),
       ("A derived attribute can be computed from other attributes", "age comes from date of birth"),
       ("A multivalued attribute is drawn as a double ellipse", "the symbol marks many values"),
       ("A derived attribute is drawn as a dashed ellipse", "it is not stored"),
       ("A key attribute is underlined in an ER diagram", "underlining marks identification"),
       ("NULL may mean unknown, not applicable or withheld", "NULL is not a single meaning"),
       ("A key attribute cannot be NULL", "NULL cannot identify an entity"),
       ("Simple attributes cannot be divided further", "they are atomic")],
      [("A composite attribute is the same as a multivalued attribute", "composite has parts; multivalued has several values"),
       ("A derived attribute must always be stored", "it can be computed, so is normally not stored"),
       ("NULL is the same as zero", "zero is a value; NULL is absence of a value"),
       ("A multivalued attribute can be stored as one atomic column", "that would break first normal form"),
       ("Age is a good example of a stored attribute", "it is derived from date of birth"),
       ("A key attribute may be NULL", "key attributes identify entities and cannot be NULL"),
       ("A dashed ellipse marks the key", "it marks a derived attribute"),
       ("Each attribute has no domain", "every attribute has a domain of allowed values")])

facts(S, "Relationships", "Relationship sets", "relationships in the ER model",
      [("A binary relationship involves two entity sets", "degree two"),
       ("A ternary relationship involves three entity sets", "degree three"),
       ("A recursive relationship uses the same entity set in two roles", "for example manager and worker"),
       ("A relationship may have its own attributes", "such as the date of an enrolment"),
       ("A diamond represents a relationship set", "it connects the participating entity sets"),
       ("A relationship set is a subset of the Cartesian product of its entity sets", "each instance is a tuple of entities"),
       ("A ternary relationship cannot always be replaced by three binary relationships", "the triple itself carries information"),
       ("Role names are needed when an entity set appears more than once in a relationship", "they tell the sides apart")],
      [("The degree of a relationship is the number of attributes it has", "degree is the number of participating entity sets"),
       ("A recursive relationship involves two different entity sets", "it involves one entity set twice"),
       ("Relationship attributes always belong to one of the entities", "they may depend on the pair, so belong to the relationship"),
       ("A relationship is drawn as a rectangle", "rectangles are entity sets"),
       ("A binary relationship over 5 and 4 entities has at most 9 instances", "it has at most 5 × 4 = 20"),
       ("Ternary relationships do not exist in the ER model", "they do, as degree three"),
       ("Roles are never required", "recursive relationships need them"),
       ("A relationship set contains entities", "it contains associations among entities")])

facts(S, "Advanced Mapping", "Advanced mapping", "mapping recursive, ternary and specialised relationships",
      [("A recursive 1:N relationship is mapped by a foreign key to the same table", "the N-side row points to its parent"),
       ("A recursive M:N relationship needs a table with two columns referring to the entity key", "named by roles"),
       ("A ternary relationship is mapped to a table holding the keys of all participants", "it is a new table"),
       ("In an N:N:1 ternary relationship the key of the 'one' side is not part of the primary key", "the other two keys determine it"),
       ("Separate tables for superclass and subclasses work for any specialisation", "a join recovers full rows"),
       ("Subclass-only tables need a total, disjoint specialisation", "every entity must belong to exactly one subclass"),
       ("A single table with Boolean flags can represent overlapping subclasses", "several flags may be true"),
       ("A type column in a single table fits disjoint subclasses", "it names exactly one subclass")],
      [("A recursive relationship cannot be mapped to a relational schema", "foreign keys to the same table handle it"),
       ("A ternary relationship is always mapped by a foreign key", "it needs its own table"),
       ("In every ternary relationship the primary key has exactly two attributes", "it depends on cardinality"),
       ("A type column can represent overlapping subclasses", "a single type value names one subclass only"),
       ("Subclass-only tables can store entities that belong to no subclass", "they cannot; the specialisation must be total"),
       ("Separate tables for superclass and subclasses need no join", "reading full rows needs a join"),
       ("The role names of a recursive relationship are not needed in the schema", "they name the two foreign-key columns")])


# ----------------------------------------------------------------------------- numeric generators for modules 2 and 3
from content.kit import gen, nat, mcq, Skip  # noqa: E402


@gen(S, "Relationships", "Relationship sets", n=30, diff="easy")
def rel_instances(r):
    a, b = r.randint(3, 40), r.randint(3, 40)
    kind = r.choice(["max", "ternary", "recursive", "oneside"])
    if kind == "max":
        return nat(r, "Entity sets A and B have %d and %d entities. What is the maximum number of instances of a binary relationship set between them (each pair at most once)?" % (a, b), a * b, "Each instance is a pair (a, b); there are %d × %d = %d possible pairs." % (a, b, a * b))
    if kind == "ternary":
        c = r.randint(2, 9)
        a, b = r.randint(2, 9), r.randint(2, 9)
        return nat(r, "Entity sets A, B and C have %d, %d and %d entities. What is the maximum number of instances of a ternary relationship set among them?" % (a, b, c), a * b * c, "A ternary instance is a triple, so the maximum is %d × %d × %d = %d." % (a, b, c, a * b * c))
    if kind == "recursive":
        n = r.randint(3, 30)
        return nat(r, "Employee has %d entities. How many ordered (manager, worker) pairs can the relationship 'manages' hold at most, if no employee manages himself or herself?" % n, n * (n - 1), "Choose a manager and a different worker: %d × %d = %d ordered pairs." % (n, n - 1, n * (n - 1)))
    m = r.randint(3, 25)
    return nat(r, "In a one-to-many relationship from Department (1 side) to Employee (N side) with %d employees, each employee in exactly one department, how many relationship instances exist?" % m, m, "Total participation of Employee with at most one department gives one instance per employee: %d." % m)


@gen(S, "Attributes", "Attribute types", n=40, diff="medium")
def attr_columns(r):
    simple, comp, mv, der = r.randint(2, 5), r.randint(1, 3), r.randint(0, 3), r.randint(0, 2)
    parts = [r.randint(2, 4) for _ in range(comp)]
    cols = simple + sum(parts)
    kind = r.choice(["cols", "tables", "rows"])
    desc = "An entity has %d simple attributes, %d composite attribute%s (with %s simple parts), %d multivalued attribute%s and %d derived attribute%s." % (
        simple, comp, "s" if comp > 1 else "", ", ".join(map(str, parts)), mv, "s" if mv != 1 else "", der, "s" if der != 1 else "")
    if kind == "cols":
        return nat(r, desc + " In the relational mapping, how many columns does the entity's own table have?", cols, "Simple attributes %d plus %d leaf parts of the composites = %d; multivalued attributes go to other tables and derived ones are not stored." % (simple, sum(parts), cols))
    if kind == "tables":
        return nat(r, desc + " How many tables are needed in total for this entity?", 1 + mv, "One table for the entity plus one for each of the %d multivalued attributes = %d." % (mv, 1 + mv))
    k = r.randint(2, 6)
    vals = [r.randint(0, 4) for _ in range(k)]
    return nat(r, "%d employees have %s phone numbers respectively (phone is multivalued). How many rows does the phone table hold?" % (k, ", ".join(map(str, vals))), sum(vals), "One row per value: %s = %d." % (" + ".join(map(str, vals)), sum(vals)))


@gen(S, "Entity Mapping", "Entity mapping", n=40, diff="medium")
def entity_map(r):
    kind = r.choice(["wkey", "chain", "tables", "cols"])
    if kind == "wkey":
        o = r.randint(1, 3)
        p = r.randint(1, 2)
        return nat(r, "Owner entity E has a primary key of %d attribute%s. A weak entity W owned by E has a partial key of %d attribute%s. How many attributes are in the primary key of W's table?" % (o, "s" if o > 1 else "", p, "s" if p > 1 else ""), o + p, "Primary key of a weak entity = owner key + partial key = %d + %d = %d." % (o, p, o + p))
    if kind == "chain":
        ks = [r.randint(1, 2) for _ in range(r.randint(3, 4))]
        names = "→".join("L%d" % (i + 1) for i in range(len(ks)))
        return nat(r, "A chain of entity sets %s: L1 is strong with a %d-attribute key and each later set is weak with a partial key of sizes %s, owned by the previous set. How many attributes form the primary key of the last table?" % (names, ks[0], ", ".join(map(str, ks[1:]))), sum(ks), "Keys accumulate down the chain: %s = %d." % (" + ".join(map(str, ks)), sum(ks)))
    if kind == "tables":
        s, w = r.randint(2, 6), r.randint(1, 4)
        return nat(r, "An ER diagram has %d strong entity sets and %d weak entity sets, with no other relationships. How many tables are needed?" % (s, w), s + w, "Each strong and each weak entity set gives one table (the identifying relationships add none): %d + %d = %d." % (s, w, s + w))
    a, o = r.randint(1, 5), r.randint(1, 2)
    return nat(r, "A weak entity set has %d own attributes (including its partial key). Its owner has a %d-attribute primary key. How many columns does the weak entity's table have?" % (a, o), a + o, "Own attributes %d plus the borrowed owner key %d = %d." % (a, o, a + o))


@gen(S, "Mapping Problems", "Minimum tables", n=80, diff="hard", marks=2)
def min_tables(r):
    s, w = r.randint(2, 6), r.randint(0, 2)
    mv, mn, tern, merges = r.randint(0, 3), r.randint(0, 3), r.randint(0, 1), r.randint(0, 2)
    n1 = r.randint(0, 3)
    merges = min(merges, s - 1)
    parts = ["%d strong entity sets" % s]
    if w:
        parts.append("%d weak entity set%s (each with its identifying relationship)" % (w, "s" if w > 1 else ""))
    parts.append("%d multivalued attribute%s" % (mv, "" if mv == 1 else "s"))
    parts.append("%d many-to-many relationship%s" % (mn, "" if mn == 1 else "s"))
    if tern:
        parts.append("1 ternary relationship with all sides many")
    parts.append("%d one-to-many relationship%s" % (n1, "" if n1 == 1 else "s"))
    if merges:
        parts.append("%d one-to-one relationship%s with total participation on BOTH sides (each between two different strong entity sets, with no entity set in more than one such relationship)" % (merges, "" if merges == 1 else "s"))
    total = s + w + mv + mn + tern - merges
    kind = r.choice(["tables", "tables", "fks"])
    ctx = "An ER diagram has " + ", ".join(parts) + ". "
    if kind == "tables":
        return nat(r, ctx + "What is the minimum number of relational tables?", total, "Tables = entity tables (%d + %d) + multivalued (%d) + many-to-many (%d) + ternary (%d) − merges (%d) = %d; one-to-many relationships add foreign keys only." % (s, w, mv, mn, tern, merges, total))
    fks = n1 + w + mv + 2 * mn + 3 * tern
    return nat(r, ctx + "Counting one foreign key per reference, how many foreign-key references appear in the minimum schema (a weak entity references its owner once, a multivalued table references its entity once, a many-to-many table references both entities, a ternary table references all three, a one-to-many relationship adds one reference)? Ignore the merged one-to-one relationships.", fks,
               "One-to-many: %d; weak entities: %d; multivalued tables: %d; many-to-many: 2 × %d; ternary: 3 × %d. Total %d." % (n1, w, mv, mn, tern, fks))
