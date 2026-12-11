"""Databases · Section 1 Foundations: Chapter 1 Relational Model & Integrity, Chapter 2 ER Model."""
import itertools
import math

from content import dbmslib as D
from learn import Ex
from learn.author import Author

A = Author("DBMS")
A.section("Foundations")
A.chapter("Relational Model & Integrity")

# ------------------------------------------------------------------------------------------------ 1.1
A.lesson("dbms-arch", "What a DBMS is and how it is built",
         key="A DBMS stores data once and lets many programs and users share it safely. Its three-schema architecture separates what users see (external), what the data means (conceptual) and how it is stored (internal), so each level can change without breaking the one above.",
         analogy=("🏛️", "A library", "Readers ask the librarian for a book (query). They never see the shelves, the catalogue cards or the storage rooms. The library can reorganise its shelves without any reader noticing: that is data independence."),
         defs=[("Database management system (DBMS)", "Software that defines, stores, queries and protects a shared collection of data, and enforces its integrity, concurrency and recovery rules."),
               ("Schema and instance", "The schema is the structure of the data (tables, columns, constraints); the instance is the set of values stored at one moment."),
               ("Data independence", "The ability to change one level of the architecture without changing the levels above it.")],
         parts=[dict(h="Why not plain files", md="""Storing data in separate files per application leads to repeated data, inconsistent copies, formats tied to program code, no safe sharing and no recovery after a crash. A DBMS adds, in one place:

- **a data model and a query language**, so programs say *what* they want, not *how* to find it;
- **integrity constraints**, so wrong data is rejected;
- **concurrency control**, so simultaneous users do not corrupt each other's work;
- **recovery**, so a crash never leaves half-finished updates;
- **security**, so users see only what they are allowed to see."""),
                 dict(h="Three-schema architecture", md="""| Level | Describes | Changes when |
|---|---|---|
| External (view) level | what one user group sees | a user needs a different view |
| Conceptual (logical) level | all entities, attributes, relationships, constraints | the meaning of the data changes |
| Internal (physical) level | files, indexes, record layout | the storage is tuned |

**Physical data independence** means the conceptual schema survives a change of storage (adding an index, changing the file organisation). **Logical data independence** means external views and programs survive a change of the conceptual schema (adding a column); it is harder to achieve because programs depend on the logical structure."""),
                 dict(h="Components and languages", md="""A query travels through the **query processor** (parser, optimiser, evaluator), which uses the **storage manager** (buffer manager, file and index manager). The **transaction manager** schedules concurrent work and the **recovery manager** restores a consistent state after failure.

Languages by purpose: **DDL** defines schemas (CREATE, ALTER, DROP); **DML** reads and changes data (SELECT, INSERT, UPDATE, DELETE); **DCL** controls access (GRANT, REVOKE); **TCL** controls transactions (COMMIT, ROLLBACK). Applications are built as two-tier (client talks to the DBMS) or three-tier (client, application server, DBMS).""")],
         examples=[Ex("Which independence?", "A DBA adds an index on Student.name and moves the table to a faster disk. No query text or application changes. Which kind of independence is this? Answer with 'physical' or 'logical'.", ["Indexes and disk placement belong to the internal level.", "The conceptual schema and the views are unchanged, so programs are untouched."], "**physical**", verify=lambda: "physical"),
             Ex("Which level?", "Match: (a) a view showing only ids and names of students, (b) the CREATE TABLE statements, (c) the choice of B+ tree on the id column. Give the levels in order (a, b, c).", ["(a) is what one user group sees: external.", "(b) defines all tables and constraints: conceptual.", "(c) is a storage choice: internal."], "**external, conceptual, internal**", verify=lambda: "external, conceptual, internal"),
             Ex("Schema or instance?", "A table Student(id, name) holds 3 rows today and 4 rows tomorrow. How many times did the schema change and how many times the instance change?", ["Only the number of rows changed; the columns and constraints stayed the same.", "Adding a row changes the instance, never the schema."], "Schema changed **0** times; the instance changed **1** time.", verify=lambda: "Schema changed 0 times; the instance changed 1 time"),
             Ex("GATE style: logical independence", "Adding a column Phone to Student breaks no existing program because every program names its columns. Which property is this and which level changed?", ["A column was added to the conceptual schema.", "The programs use external views that did not change, so they still work."], "**Logical data independence**; the conceptual level changed.", verify=lambda: "Logical data independence; the conceptual level changed")],
         traps=[("Mixing up the two independences", "Physical independence protects the conceptual schema from storage changes. Logical independence protects programs from conceptual changes."),
                ("Schema versus instance", "Inserting, updating or deleting rows changes the instance only; the schema is rewritten by DDL."),
                ("DDL, DML and DCL", "SELECT is DML even though it only reads; GRANT is DCL; COMMIT belongs to transaction control.")],
         quick=[("Which level of the architecture contains the file organisation and indexes?", ["External", "Conceptual", "Internal", "Application"], 2, "Storage structures belong to the internal level."),
                ("Which independence is harder to achieve?", ["Physical", "Logical", "Both are equal", "Neither is achievable"], 1, "Programs depend on the logical structure, so changing it tends to affect them."),
                ("The component that picks an efficient plan for a query is the", ["query optimiser", "recovery manager", "buffer manager", "lock manager"], 0, "The optimiser estimates costs and chooses a plan."),
                ("CREATE TABLE belongs to", ["DML", "DDL", "DCL", "TCL"], 1, "It defines schema.")],
         summary=["A DBMS adds a data model, query language, integrity, concurrency control, recovery and security to shared data.", "Three levels: external (views), conceptual (logical schema), internal (storage).", "Physical independence: storage changes leave the conceptual schema unchanged.", "Logical independence: conceptual changes leave external views and programs unchanged.", "Schema = structure; instance = current data. DDL changes the schema, DML the instance."],
         subs=["DBMS architecture"], weight=2)

# ------------------------------------------------------------------------------------------------ 1.2
A.lesson("dbms-rel-concepts", "The relational model",
         key="A relation is a table: a set of tuples over named attributes drawn from domains. Because a relation is a set, rows have no order and no duplicates; the degree is the number of columns and the cardinality the number of rows.",
         analogy=("📋", "A spreadsheet with rules", "Each column has a type, each row is one fact, and no two rows may be identical. The order of rows and columns does not change what the table says."),
         defs=[("Relation schema and relation", "The schema R(A₁, …, Aₙ) names the attributes and their domains; a relation is a finite set of tuples that conform to it."),
               ("Degree and cardinality", "Degree is the number of attributes of a relation; cardinality is the number of its tuples."),
               ("Domain", "The set of atomic values an attribute may take.")],
         parts=[dict(h="Tuples, attributes, domains", md="""A **tuple** is one row: a list of values, one per attribute, each from that attribute's domain (or NULL). A relation is a **set** of tuples, which gives three facts that questions use:

- tuples have **no order**, so two tables with the same rows in different order are the same relation;
- there are **no duplicate tuples**;
- attributes are **atomic** (single values), which is the first normal form.

The attributes have no order either, when referred to by name."""),
                 dict(h="Counting possibilities", md="""If attribute Aᵢ has domain size dᵢ, the number of **possible tuples** is d₁ · d₂ · … · dₙ. A relation is any subset of those tuples, so the number of **possible relations** is 2 raised to that number. Example: two attributes with domains of 3 and 2 values give 6 possible tuples and 2⁶ = 64 possible relations (including the empty one).

The Cartesian product of the domains is the universe from which a relation picks its tuples; relational algebra works on these sets."""),
                 dict(h="NULL and the closed-world view", md="""**NULL** means unknown, missing or not applicable. It is not zero and not an empty string, and two NULLs are not equal to each other when compared with =. A relation states only what is true: a tuple that is absent is assumed false (closed-world assumption). Section 5.1 shows how NULL changes the results of comparisons.""")],
         examples=[Ex("Degree and cardinality", "Student(id, name, dept) holds 40 tuples. What are its degree and cardinality?", ["Degree counts columns: 3.", "Cardinality counts rows: 40."], "Degree **3**, cardinality **40**.", verify=lambda: "Degree 3, cardinality 40"),
             Ex("Possible tuples", "R(A, B, C) where A has 4 values, B has 3 and C has 5. How many different tuples can exist?", ["Multiply the domain sizes: 4 · 3 · 5."], "**60**", verify=lambda: str(4 * 3 * 5)),
             Ex("Possible relations", "How many different relations (including the empty one) can be formed over R(A, B) with |A| = 3 and |B| = 2?", ["There are 3 · 2 = 6 possible tuples.", "A relation is any subset of them: 2⁶."], "**64**", verify=lambda: str(2 ** (3 * 2))),
             Ex("GATE style: same relation?", "T₁ has rows (1,a),(2,b),(3,c) and T₂ lists (3,c),(1,a),(2,b),(1,a). Are they the same relation?", ["Order is irrelevant for a set.", "The duplicate (1,a) in T₂ collapses in a set: both have the three tuples (1,a),(2,b),(3,c)."], "**Yes**, as relations they are equal (SQL tables with duplicates would differ).", verify=lambda: "Yes" if {(1, 'a'), (2, 'b'), (3, 'c')} == {(3, 'c'), (1, 'a'), (2, 'b'), (1, 'a')} else "No")],
         traps=[("Duplicates in a relation", "A relation is a set, so it never holds duplicates. SQL tables are bags unless a key or DISTINCT removes them."),
                ("Order matters?", "Neither the order of rows nor, by name, the order of columns carries meaning."),
                ("NULL is a value", "NULL is a marker for unknown; comparing NULL = NULL is not true.")],
         quick=[("The number of attributes of a relation is its", ["cardinality", "degree", "arity of rows", "domain"], 1, "Degree = columns."),
                ("If two domains have sizes 2 and 3, how many possible tuples are there?", ["5", "6", "8", "9"], 1, "2 · 3 = 6."),
                ("Which is NOT a property of a relation?", ["No duplicate tuples", "Tuples are unordered", "Rows are stored in insertion order", "Attributes are atomic"], 2, "Row order has no meaning in the model.")],
         summary=["A relation is a finite set of tuples over named, atomic attributes.", "No duplicates and no order: the same rows in any order are the same relation.", "Degree = number of attributes; cardinality = number of tuples.", "Possible tuples = product of domain sizes; possible relations = 2 to that power.", "NULL means unknown and does not equal another NULL."],
         subs=["Relational concepts"], weight=2)

# ------------------------------------------------------------------------------------------------ 1.3
A.lesson("dbms-keys", "Keys",
         key="A superkey is any set of attributes that identifies every tuple uniquely. A candidate key is a minimal superkey; one candidate key is chosen as the primary key, and the attributes in some candidate key are prime. A foreign key points at a key of another relation.",
         analogy=("🪪", "Identity documents", "A passport number alone identifies you. Passport plus your shoe size also identifies you but carries something unnecessary: it is a superkey that is not minimal."),
         defs=[("Superkey", "A set of attributes whose values are different for every pair of distinct tuples in every valid relation."),
               ("Candidate key", "A superkey from which no attribute can be removed without losing the uniqueness property."),
               ("Primary key", "The candidate key chosen to identify tuples; its attributes may not be NULL."),
               ("Prime attribute", "An attribute that belongs to at least one candidate key."),
               ("Foreign key", "A set of attributes of one relation that must match the primary (or a candidate) key of another relation, or be NULL.")],
         parts=[dict(h="Superkeys, candidate keys and primary key", md="""Keys come from the **meaning** of the data (a schema's constraints), not from the rows currently stored. Given the candidate keys, a set of attributes is a superkey exactly when it **contains** some candidate key. The primary key is just the candidate key the designer selects; the others are **alternate keys**.

A relation always has at least one candidate key, because the set of all its attributes is a superkey."""),
                 dict(h="Counting superkeys", md="""Let R have n attributes.

- If the only candidate key has k attributes, the superkeys are that key plus any subset of the other n − k attributes: **2ⁿ⁻ᵏ** superkeys.
- If a relation has several candidate keys, count the sets that contain at least one, using inclusion–exclusion: the sets containing key K₁ number 2ⁿ⁻|K₁|, those containing both K₁ and K₂ number 2ⁿ⁻|K₁ ∪ K₂|, and so on.
- If every attribute alone is a candidate key, every non-empty subset is a superkey: **2ⁿ − 1**."""),
                 dict(h="Foreign keys and prime attributes", md="""A **foreign key** F in relation R refers to the primary key of S: every non-NULL value of F must occur as a key value in S. It may be part of R's own key, may be NULL (unless declared NOT NULL) and may refer to the same relation (an employee's manager is an employee).

Prime attributes matter for normal forms (chapter 7): an attribute is prime if it lies in **any** candidate key, not only the primary one.""")],
         examples=[Ex("Count superkeys, single key", "R(A, B, C, D, E) has the single candidate key {A, B}. How many superkeys does it have?", ["A superkey must contain A and B; each of the other 3 attributes is in or out.", "2³."], "**8**", verify=lambda: str(2 ** (5 - 2))),
             Ex("Count superkeys, two keys", "R(A, B, C, D) has the candidate keys {A} and {B, C}. How many superkeys?", ["Containing A: 2³ = 8 sets.", "Containing {B, C}: 2² = 4 sets.", "Containing both: sets containing A, B, C: 2¹ = 2.", "Inclusion–exclusion: 8 + 4 − 2."], "**10**", verify=lambda: str(sum(1 for r in range(5) for s in itertools.combinations("ABCD", r) if "A" in s or {"B", "C"} <= set(s)))),
             Ex("Every attribute a key", "R(A, B, C) where each attribute alone is a candidate key. How many superkeys?", ["Any non-empty subset contains some single attribute, so it is a superkey.", "2³ − 1."], "**7**", verify=lambda: str(2 ** 3 - 1)),
             Ex("GATE style: how many candidate keys", "R(A, B, C) with FDs A → B, B → C, C → A. How many candidate keys does it have?", ["Every attribute determines all the others in a cycle: A⁺ = B⁺ = C⁺ = ABC.", "Each single attribute is a minimal superkey."], "**3**", verify=lambda: str(len(D.candidate_keys("ABC", D.parse_fds("A->B, B->C, C->A")))))],
         traps=[("Reading keys off the data", "A key is a constraint of the schema. A column that happens to be unique in today's rows is not necessarily a key."),
                ("Superkey versus candidate key", "Every candidate key is a superkey, but a superkey may contain extra attributes."),
                ("Prime means in any candidate key", "An attribute in an alternate key is prime even though it is not in the primary key."),
                ("Counting 2ⁿ⁻ᵏ", "This works for one candidate key only; with several keys use inclusion–exclusion.")],
         quick=[("A relation with n attributes and one candidate key of size k has how many superkeys?", ["2ⁿ", "2ⁿ⁻ᵏ", "2ᵏ", "n − k"], 1, "Choose freely among the other n − k attributes."),
                ("A candidate key is", ["any superkey", "a minimal superkey", "a foreign key", "the largest superkey"], 1, "No attribute can be dropped."),
                ("An attribute is prime if it", ["is the primary key only", "belongs to some candidate key", "is never NULL", "is a foreign key"], 1, "Any candidate key counts."),
                ("A foreign key value must", ["be unique", "be non-NULL always", "match a key value in the referenced relation or be NULL", "equal the primary key of its own relation"], 2, "That is referential integrity.")],
         summary=["Superkey: attributes that identify tuples. Candidate key: a minimal superkey. Primary key: the chosen candidate key.", "A set is a superkey iff it contains some candidate key.", "One candidate key of size k among n attributes gives 2ⁿ⁻ᵏ superkeys; several keys need inclusion–exclusion.", "Prime attributes are those in any candidate key.", "A foreign key refers to a key of another relation (or the same one) and may be NULL."],
         subs=["Keys"], weight=4)

# ------------------------------------------------------------------------------------------------ 1.4
A.lesson("dbms-integrity", "Integrity constraints and referential actions",
         key="Integrity constraints keep data valid: domain, NOT NULL, key (uniqueness), entity integrity (no NULL in a primary key) and referential integrity (foreign keys). When a delete or update would break a foreign key, the declared referential action decides what happens: reject, cascade, set NULL or set default.",
         analogy=("🔗", "Library cards and borrowers", "A loan record points to a borrower. If the borrower leaves, the library can refuse (restrict), delete the loans (cascade) or keep them as 'unknown borrower' (set null)."),
         defs=[("Integrity constraint", "A rule that every valid database state must satisfy; the DBMS rejects operations that would violate it."),
               ("Entity integrity", "No attribute of a primary key may be NULL."),
               ("Referential integrity", "Every non-NULL foreign-key value must match the key of an existing tuple in the referenced relation."),
               ("Referential action", "The behaviour declared for a foreign key when the referenced tuple is deleted or its key updated: NO ACTION/RESTRICT, CASCADE, SET NULL or SET DEFAULT.")],
         parts=[dict(h="The constraint kinds", md="""| Constraint | Meaning | SQL |
|---|---|---|
| Domain | a value must lie in the allowed set | data type, CHECK |
| NOT NULL | a value must be present | NOT NULL |
| Key | no two tuples agree on the key | PRIMARY KEY, UNIQUE |
| Entity integrity | primary key attributes are never NULL | implied by PRIMARY KEY |
| Referential integrity | foreign keys point at existing tuples | FOREIGN KEY … REFERENCES |

Constraints are checked **whenever an operation could violate them**."""),
                 dict(h="Which operations can violate what", md="""For a foreign key from R (referencing) to S (referenced):

- **insert into R** may violate it (the new tuple points nowhere);
- **update R's foreign key** may violate it for the same reason;
- **delete from S** may violate it (tuples of R now point at nothing);
- **update S's key** may violate it likewise;
- **insert into S** can never violate it.

Key constraints are violated by inserts and key updates; NOT NULL and CHECK by inserts and updates."""),
                 dict(h="Referential actions", md="""For `ON DELETE` (and `ON UPDATE`) the choices are:

- **NO ACTION / RESTRICT:** reject the operation (the default);
- **CASCADE:** delete (or update) the referencing tuples too, which may cascade further down a chain of foreign keys;
- **SET NULL:** set the foreign key of the referencing tuples to NULL (the column must allow NULL);
- **SET DEFAULT:** set it to its default value, which must itself be a valid reference.

To predict the outcome, follow the chain one table at a time and stop with a rejection as soon as one RESTRICT is hit: the whole statement is then undone.""")],
         examples=[Ex("Which operation can violate", "R.fk references S.id. List which of the four operations — insert into R, delete from R, insert into S, delete from S — can violate referential integrity. Give the count.", ["Insert into R (dangling reference) and delete from S (orphaned references) can.", "Delete from R and insert into S cannot."], "**2** operations: insert into R and delete from S.", verify=lambda: "2 operations: insert into R and delete from S"),
             Ex("Cascade count", "Dept(d) ← Emp(e, d) ← Proj(p, e) with ON DELETE CASCADE on both foreign keys. Dept d1 has 2 employees, who have 3 and 1 projects respectively. How many tuples in total disappear when d1 is deleted?", ["The department itself: 1.", "Its employees: 2.", "Their projects: 3 + 1 = 4."], "**7**", verify=lambda: str(1 + 2 + (3 + 1))),
             Ex("Set null versus restrict", "Emp.dno references Dept with ON DELETE SET NULL. Dept d2 has 5 employees. After deleting d2, how many employees remain and how many have dno = NULL?", ["SET NULL keeps the employee tuples and nulls their foreign key."], "**5** remain, **5** with dno NULL.", verify=lambda: "5 remain, 5 with dno NULL"),
             Ex("GATE style: reject or allow", "A foreign key has ON DELETE RESTRICT. Deleting the parent that has two children is attempted. How many tuples are deleted?", ["RESTRICT rejects the statement, so the parent stays.", "No child is touched."], "**0**", verify=lambda: "0")],
         traps=[("Insert into the parent", "Inserting into the referenced relation can never break referential integrity."),
                ("NULL foreign keys", "A NULL foreign key is allowed unless NOT NULL is declared; it refers to nothing."),
                ("Cascade stops at RESTRICT", "If any step of a cascading chain is restricted, the whole delete is rejected and nothing changes."),
                ("Primary key NULL", "Entity integrity forbids NULL in any attribute of the primary key, not only in single-column keys.")],
         quick=[("Which operation can never violate referential integrity?", ["Insert into the referencing table", "Delete from the referenced table", "Insert into the referenced table", "Update a foreign key"], 2, "A new parent is never referenced by anything."),
                ("ON DELETE SET NULL requires the foreign-key column to", ["be the primary key", "allow NULL", "be unique", "have a default"], 1, "Otherwise the action itself would violate NOT NULL."),
                ("The default referential action is", ["CASCADE", "SET NULL", "NO ACTION (reject)", "SET DEFAULT"], 2, "Reject unless told otherwise.")],
         summary=["Constraints: domain, NOT NULL, key, entity integrity, referential integrity.", "Referential integrity can be broken by insert/update on the referencing side and delete/update on the referenced side.", "Actions on delete or update: NO ACTION/RESTRICT, CASCADE, SET NULL, SET DEFAULT.", "Cascades follow foreign-key chains; one RESTRICT rejects the whole statement."],
         subs=["Referential integrity", "Integrity constraints"], weight=3)

# ================================================================================================= Chapter 2
A.chapter("ER Model")

# ------------------------------------------------------------------------------------------------ 2.1
A.lesson("dbms-er-basics", "Entities, attributes and relationships",
         key="The ER model describes data as entities (things), attributes (their properties) and relationships (associations). Attributes can be simple or composite, single or multivalued, stored or derived. One attribute or a set of attributes is the key of an entity set.",
         analogy=("🗺️", "A map before the building", "An ER diagram is the architect's sketch: it names the kinds of things and how they connect before a single table is created."),
         defs=[("Entity and entity set", "An entity is a distinguishable object; an entity set is the collection of all entities of one type, described by the same attributes."),
               ("Relationship set", "A set of associations among entities from two or more entity sets; its degree is the number of participating entity sets."),
               ("Multivalued attribute", "An attribute that can hold several values for one entity, such as the phone numbers of a person."),
               ("Derived attribute", "An attribute whose value is computed from other attributes, such as age from date of birth.")],
         parts=[dict(h="Symbols and attribute kinds", md="""| Drawing | Meaning |
|---|---|
| rectangle | entity set |
| double rectangle | weak entity set |
| diamond | relationship set |
| ellipse | attribute |
| underlined ellipse | key attribute |
| double ellipse | multivalued attribute |
| dashed ellipse | derived attribute |
| ellipse with child ellipses | composite attribute |

A **composite** attribute (address = street, city, zip) is broken into components; a **derived** attribute is not stored."""),
                 dict(h="Degree and role", md="""Most relationships are **binary** (two entity sets); some are **ternary** (three) or higher. A relationship may also be **recursive**: the same entity set takes part twice in different **roles**, such as Employee supervises Employee with roles *supervisor* and *subordinate*. A relationship can carry its own attributes, such as the *date* of an enrolment, and these belong to the relationship, not to either entity."""),
                 dict(h="From attributes to columns", md="""When an entity set becomes a table:

- each **simple** attribute becomes a column;
- a **composite** attribute becomes one column per simple component;
- a **derived** attribute is normally not stored;
- a **multivalued** attribute becomes a **separate table** with the entity's key and one column for the value, so n values of an attribute give n rows;
- the **key** of the entity set becomes the primary key.""")],
         examples=[Ex("Columns of an entity", "Person(id, name, address(street, city, zip), phones*, age) where phones* is multivalued and age is derived. How many columns does the Person table have?", ["id and name: 2. Address splits into 3 columns.", "phones go to a separate table; age is derived and not stored.", "2 + 3."], "**5**", verify=lambda: str(2 + 3)),
             Ex("Tables from multivalued attributes", "An entity has 4 simple attributes and 2 multivalued attributes. How many tables are needed in total?", ["One table for the entity and one for each multivalued attribute."], "**3**", verify=lambda: str(1 + 2)),
             Ex("Degree", "The relationship Supplies connects Supplier, Part and Project. What is its degree?", ["Count the participating entity sets."], "**3**", verify=lambda: "3"),
             Ex("GATE style: key of a relationship", "Works_on connects Employee(eid) and Project(pid) many-to-many. What is the primary key of the relationship's table?", ["For many-to-many the key is the union of the participants' keys."], "**{eid, pid}**", verify=lambda: "{eid, pid}")],
         traps=[("Multivalued is not a column", "It needs its own table; putting a list into one column breaks first normal form."),
                ("Attributes of relationships", "An attribute that depends on the pair (such as enrolment date) belongs to the relationship."),
                ("Derived attributes", "They can be computed, so they are usually not stored."),
                ("Role names", "A recursive relationship needs roles to say which side is which.")],
         quick=[("A double ellipse denotes a", ["derived attribute", "multivalued attribute", "weak entity", "key"], 1, "Double ellipse is multivalued."),
                ("A ternary relationship has degree", ["1", "2", "3", "4"], 2, "Three participating entity sets."),
                ("A composite attribute address(street, city, zip) gives how many columns?", ["1", "2", "3", "0"], 2, "One per simple component.")],
         summary=["Entity = object; entity set = same-type collection; relationship set = associations between entity sets.", "Attribute kinds: simple/composite, single/multivalued, stored/derived.", "Composite attributes are flattened; multivalued attributes get their own table.", "A relationship can have attributes and can be recursive with roles."],
         subs=["Entities & attributes", "Attributes to columns"], weight=3)

# ------------------------------------------------------------------------------------------------ 2.2
A.lesson("dbms-er-card", "Cardinality and participation",
         key="Cardinality (1:1, 1:N, M:N) says how many entities of one set can be related to one entity of another; participation (total or partial) says whether every entity must take part. Together they decide how a relationship is mapped to tables.",
         analogy=("👨‍👩‍👧", "Parents and children", "Each child has exactly one mother (many-to-one), a mother may have many children, and every child must have a mother (total participation) while not every woman has to be a mother (partial)."),
         defs=[("Cardinality ratio", "For a binary relationship, the maximum number of entities of one set that one entity of the other set can be related to: one or many."),
               ("Total participation", "Every entity of the set takes part in at least one relationship instance, drawn with a double line."),
               ("Partial participation", "Some entities of the set may take part in no relationship instance."),
               ("Structural constraint (min, max)", "A pair giving the minimum and maximum number of relationship instances in which an entity may take part.")],
         parts=[dict(h="Reading the ratios", md="""For a relationship R between A and B:

| Ratio | Reading |
|---|---|
| 1 : 1 | each A relates to at most one B and each B to at most one A |
| 1 : N | each B relates to at most one A; each A to any number of B |
| M : N | any number on both sides |

The label on the line is read from the **other** side: on an A—R—B diagram, writing N at A and 1 at B means *one B is related to many A*. A (min, max) pair on a line states the limits for the entity at that end."""),
                 dict(h="Counting relationship instances", md="""Given |A| = a and |B| = b entities, the maximum number of relationship instances is:

- **1 : 1**: min(a, b);
- **1 : N** (one A, many B): at most b, because each B takes part in at most one instance (and at least one A must exist for any instance);
- **M : N**: a · b.

With **total participation** of B in a 1 : N relationship, every B appears exactly once, so the number of instances is exactly b."""),
                 dict(h="Choosing the mapping", md="""| Situation | Mapping |
|---|---|
| 1 : N | put the key of the 1 side into the table of the N side as a foreign key; no extra table |
| M : N | a new table with both keys; its primary key is the union of the two keys |
| 1 : 1 | put a foreign key in either table; prefer the side with total participation, or merge the tables |

Merge two tables only for a 1 : 1 relationship with **total participation on both sides**; otherwise NULLs appear. Relationship attributes go with the foreign key (1 : N, 1 : 1) or into the new table (M : N).""")],
         examples=[Ex("Maximum instances, M:N", "Students (60) and courses (8) are related M:N. What is the maximum number of enrolment instances?", ["Every student can take every course: 60 · 8."], "**480**", verify=lambda: str(60 * 8)),
             Ex("Maximum instances, 1:1", "Managers (6) and departments (9) are related 1:1. What is the maximum number of instances?", ["Each side takes part in at most one instance, so the smaller set limits it: min(6, 9)."], "**6**", verify=lambda: str(min(6, 9))),
             Ex("Exact count, total participation", "Each of 25 employees belongs to exactly one of 5 departments (total participation of Employee in a 1:N relationship). How many relationship instances exist?", ["Every employee takes part exactly once."], "**25**", verify=lambda: "25"),
             Ex("GATE style: tables needed", "Entity sets A, B, C. A–B is M:N, B–C is 1:N with the N on C. How many tables are needed in a minimal relational schema?", ["A, B and C each get a table: 3.", "A–B needs its own table: 1 more.", "B–C adds a foreign key to C's table: no extra table."], "**4**", verify=lambda: str(3 + 1))],
         traps=[("Reading the label from the wrong side", "The N or 1 near an entity says how many of THAT entity are related to one entity at the other end."),
                ("Merging tables carelessly", "Merging for a 1:1 relationship without total participation on both sides produces NULLs."),
                ("Foreign key on the wrong side", "In 1:N the foreign key always goes into the N side."),
                ("M:N needs a table", "A many-to-many relationship cannot be stored by a single foreign key.")],
         quick=[("An M:N relationship is mapped to", ["a foreign key in either table", "a new table with both keys", "a merged table", "nothing"], 1, "The pair is the key."),
                ("In a 1:N relationship the foreign key is placed in the table of the", ["1 side", "N side", "both", "neither"], 1, "Each N entity has at most one 1-side partner."),
                ("Total participation is drawn with a", ["single line", "double line", "dashed line", "diamond"], 1, "Double line = every entity participates.")],
         summary=["Cardinality ratio: 1:1, 1:N, M:N; participation: total or partial.", "Maximum instances: M:N = a·b; 1:1 = min(a, b); total participation fixes the count exactly.", "1:N: foreign key on the N side. M:N: new table with both keys. 1:1: foreign key on the total side or merge.", "Merge tables only for 1:1 with total participation on both sides."],
         subs=["Cardinality & participation", "ER to relational mapping"], weight=4)

# ------------------------------------------------------------------------------------------------ 2.3
A.lesson("dbms-er-weak", "Weak entity sets",
         key="A weak entity set has no key of its own; its entities are identified by the key of an owner entity plus its own partial key. It always has total participation in an identifying relationship and its table's primary key combines the owner's key with the partial key.",
         analogy=("🏠", "Flats in a building", "Flat 3B means nothing alone. Together with the building's address it identifies one flat. The flat cannot exist without its building."),
         defs=[("Weak entity set", "An entity set whose entities cannot be identified by their own attributes and depend on an owner entity for identification."),
               ("Partial key (discriminator)", "The attribute set that distinguishes the weak entities belonging to the same owner."),
               ("Identifying relationship", "The relationship that connects a weak entity set to its owner; the weak set participates totally.")],
         parts=[dict(h="Identification and dependency", md="""A weak entity set is drawn with a **double rectangle**, its identifying relationship with a **double diamond** and its partial key with a **dashed underline**. Two facts follow from the dependence:

- the weak entity is **existence-dependent**: if the owner is deleted, its weak entities go too (ON DELETE CASCADE);
- the identifying relationship is **one-to-many** from owner to weak entities, with total participation of the weak set."""),
                 dict(h="Mapping to a table", md="""The table of a weak entity set contains its own attributes **and** the key of the owner as a foreign key. The primary key is

**owner key + partial key.**

For a Dependent(name, age) of Employee(eid): Dependent(**eid**, **name**, age) with eid referencing Employee ON DELETE CASCADE. The identifying relationship adds no table of its own, because the foreign key already records it."""),
                 dict(h="Chains of weak entities", md="""A weak entity set can itself own another weak set. Its key then keeps growing: Building(bno) → Floor(fno) → Room(rno) gives Room the key (bno, fno, rno). The number of attributes in the primary key equals the number of **partial keys along the chain plus the strong entity's key**.""")],
         examples=[Ex("Key of a weak entity", "Order(oid) owns LineItem(lineno, qty). How many attributes does the primary key of the LineItem table have?", ["The owner's key oid and the partial key lineno."], "**2**", verify=lambda: "2"),
             Ex("A chain", "Building(bno) → Floor(fno) → Room(rno), each weak on the previous one. How many attributes are in the primary key of Room?", ["bno from the building, fno from the floor, rno of its own: 1 + 1 + 1."], "**3**", verify=lambda: str(3)),
             Ex("Cascade", "An order has 6 line items. When the order is deleted with ON DELETE CASCADE on the identifying relationship, how many tuples disappear in all?", ["The order: 1 tuple. Its line items: 6."], "**7**", verify=lambda: str(1 + 6)),
             Ex("GATE style: tables", "ER diagram: Employee(eid, name), Dependent(dname, age) weak on Employee, and Project(pid) with an M:N relationship Works_on to Employee. How many tables in the minimal schema?", ["Employee, Dependent and Project: 3.", "Works_on (M:N) needs its own table: 1 more; the identifying relationship needs none."], "**4**", verify=lambda: str(3 + 1))],
         traps=[("Partial key alone", "The partial key is unique only among entities of one owner; it is not the primary key by itself."),
                ("A separate table for the identifying relationship", "It is unnecessary: the owner's key inside the weak table records it."),
                ("Optional participation", "A weak entity set always participates totally in its identifying relationship."),
                ("Forgetting cascade", "Without ON DELETE CASCADE, orphaned weak entities could remain.")],
         quick=[("The primary key of a weak entity set's table is", ["its partial key", "owner key + partial key", "owner key only", "any attribute"], 1, "Both are needed to identify one entity."),
                ("A weak entity set is drawn as a", ["double rectangle", "double diamond", "double ellipse", "dashed rectangle"], 0, "Double rectangle."),
                ("Deleting the owner should delete", ["nothing", "all its weak entities", "the partial keys only", "the relationship name"], 1, "Existence dependency.")],
         summary=["A weak entity set is identified by owner key + partial key.", "Its identifying relationship is 1:N with total participation of the weak set.", "Weak table = own attributes + owner key (foreign key, ON DELETE CASCADE); no table for the identifying relationship.", "Chains of weak sets accumulate keys."],
         subs=["Weak entities"], weight=3)

# ------------------------------------------------------------------------------------------------ 2.4
A.lesson("dbms-er-isa", "Specialization, generalization and aggregation",
         key="Specialization splits an entity set into subclasses with extra attributes; generalization merges similar sets into a superclass. A specialization can be disjoint or overlapping and total or partial. Aggregation treats a relationship as an entity so it can be related to another entity.",
         analogy=("🌳", "A family tree of types", "Every student is a person and inherits the person's name and id. A graduate student adds a thesis topic. The type hierarchy tells which attributes a subclass inherits and which it adds."),
         defs=[("Specialization", "A top-down process of defining subclasses of an entity set that have extra attributes or relationships."),
               ("Generalization", "A bottom-up process of combining entity sets that share attributes into a superclass."),
               ("Disjoint and overlapping", "In a disjoint specialization an entity belongs to at most one subclass; in an overlapping one it may belong to several."),
               ("Aggregation", "Treating a relationship set, with its participating entities, as a higher-level entity that can take part in other relationships.")],
         parts=[dict(h="Subclasses and constraints", md="""A subclass **inherits** all attributes and relationships of its superclass and has the same key. Two constraints classify a specialization:

| Constraint | Choices | Meaning |
|---|---|---|
| membership of several subclasses | disjoint / overlapping | can an entity be in two subclasses? |
| coverage | total / partial | must every superclass entity be in some subclass? |

So there are four combinations. Example: every Employee is either Engineer or Manager (total) and cannot be both (disjoint)."""),
                 dict(h="Mapping a hierarchy to tables", md="""| Method | Tables | Good when |
|---|---|---|
| superclass table plus a subclass table each | subclass tables hold the key and the extra attributes | any hierarchy; queries on the superclass are simple |
| subclass tables only (each repeats the superclass attributes) | no superclass table | specialization is total and disjoint |
| one table with a type column | single table, many NULLs | few subclass attributes |

With the first method, each subclass table's primary key is the superclass key and also a foreign key to it."""),
                 dict(h="Aggregation", md="""Suppose Employee **works on** Project and a Manager **monitors** each such assignment. A relationship cannot be linked to a relationship in the basic model, so the pair (Employee, Project) with its Works_on relationship is **aggregated** into one abstract entity and Monitors connects Manager to it. In tables, Monitors holds the key of Works_on (eid, pid) and the manager's key.""")],
         examples=[Ex("Tables for a hierarchy", "Person(pid, name) with subclasses Student(gpa) and Staff(salary). Using one superclass table plus one table per subclass, how many tables are needed?", ["One for Person plus one for each subclass."], "**3**", verify=lambda: str(1 + 2)),
             Ex("Key of a subclass table", "In the mapping above, how many attributes does the primary key of Student have?", ["It is the superclass key pid alone, also a foreign key to Person."], "**1**", verify=lambda: "1"),
             Ex("Disjoint or overlapping", "Every Person may also hold a Student role and a Staff role at the same time (a teaching assistant). Which constraint do you declare on the specialization? Answer 'disjoint' or 'overlapping'.", ["One entity belongs to two subclasses.", "That is overlapping."], "**overlapping**", verify=lambda: "overlapping"),
             Ex("GATE style: aggregation", "Employee works_on Project, and Manager monitors each works_on pair. Using aggregation, how many columns does the Monitors table have if it holds the keys of the aggregate and of the manager (eid, pid, mid)?", ["The aggregate's key is the key of Works_on, (eid, pid): 2 attributes.", "Add the manager key mid: 1."], "**3**", verify=lambda: str(2 + 1))],
         traps=[("Inheritance of keys", "Subclasses have no key of their own; they use the superclass key."),
                ("Disjoint is not total", "Disjoint and total answer different questions; all four combinations exist."),
                ("Aggregation versus ternary", "A ternary relationship is not the same as an aggregation of a binary one plus another relationship: aggregation allows the pair to be absent from monitoring.")],
         quick=[("Specialization is", ["bottom-up", "top-down", "the same as aggregation", "only for weak entities"], 1, "It starts from the superclass."),
                ("In a total specialization every superclass entity", ["is in no subclass", "is in at least one subclass", "is in all subclasses", "is weak"], 1, "Coverage is complete."),
                ("The primary key of a subclass table is", ["its own new key", "the superclass key", "none", "the partial key"], 1, "Inherited from the superclass.")],
         summary=["Subclasses inherit attributes and key from the superclass.", "Disjoint/overlapping and total/partial are independent constraints.", "Map a hierarchy as superclass table plus subclass tables keyed by the superclass key (or other methods with trade-offs).", "Aggregation lets a relationship take part in another relationship."],
         subs=["Specialization & aggregation"], weight=2)

# ------------------------------------------------------------------------------------------------ 2.5
A.lesson("dbms-er-map", "From an ER diagram to tables",
         key="Mapping an ER diagram to the minimum number of tables follows fixed rules: each strong entity becomes a table, each weak entity a table with the owner's key, each M:N relationship a table, and 1:N or 1:1 relationships become foreign keys, so the final table count follows from the relationship types.",
         analogy=("🧱", "Blueprint to bricks", "Each rule turns one shape on the diagram into one kind of brick. Count the bricks and you have the number of tables."),
         defs=[("Minimal relational schema", "The schema with the fewest tables that represents an ER diagram without losing information.")],
         parts=[dict(h="The seven rules", md="""1. **Strong entity** → a table with its simple attributes (composite attributes flattened); the key becomes the primary key.
2. **Weak entity** → a table with its attributes plus the owner's key; the primary key is owner key + partial key.
3. **Multivalued attribute** → a new table (entity key, value).
4. **1 : 1 relationship** → add the key of one side to the other as a foreign key (prefer the side with total participation); or merge the two tables when both sides participate totally.
5. **1 : N relationship** → add the key of the 1 side to the N side.
6. **M : N relationship** → a new table with both keys and the relationship's attributes.
7. **Ternary and higher** → a new table with all participants' keys; its key depends on the cardinalities."""),
                 dict(h="Counting tables", md="""Minimum number of tables = entity tables + one per multivalued attribute + one per M:N or higher-degree relationship **− merges**. A 1 : 1 relationship with total participation on **both** sides lets the two entity tables merge into one, saving one table. 1:N and 1:1 relationships (without merging) never add a table.

For the key of a relationship table: M:N uses the union of both keys; a ternary relationship with all sides many uses all three keys; if one side is at most one (N:N:1), that side's key is dropped from the primary key."""),
                 dict(h="Worked pattern", md="""Strong entities A, B, C, D; A–B is M:N; B–C is 1:N (N at C); C–D is 1:1 with total participation on both sides; A has one multivalued attribute. Tables: 4 entities + 1 multivalued + 1 for A–B = 6, then merge C and D: **5**.""")],
         examples=[Ex("Counting tables", "Entities A, B, C; A–B is M:N and B–C is 1:N. What is the minimum number of tables?", ["3 entity tables.", "A–B adds 1 table; B–C adds none."], "**4**", verify=lambda: str(3 + 1)),
             Ex("A merge", "Entities P and Q are related 1:1 with total participation on both sides, and Q is related M:N with R. Minimum number of tables?", ["Entities: 3; M:N: +1 gives 4.", "Merging P and Q saves one table."], "**3**", verify=lambda: str(3 + 1 - 1)),
             Ex("Relationship key", "Teaches(Prof, Course, Term) is ternary and all three sides are many. How many attributes make up the primary key of its table?", ["With every side many, the key is the union of all three keys."], "**3**", verify=lambda: "3"),
             Ex("GATE style: N:N:1", "Ternary R(A, B, C) where each (A, B) pair is related to at most one C. Which attributes form the key of the R table? Give the count.", ["Since (A, B) determines C, C's key is not needed.", "The key is the union of A's and B's keys: 2 attributes (with single-attribute keys)."], "**2**", verify=lambda: "2")],
         traps=[("Adding tables for 1:N", "A 1:N relationship adds a foreign key, not a table."),
                ("Merging without total participation", "Merging needs total participation on both sides of the 1:1 relationship."),
                ("Forgetting multivalued attributes", "Each one needs its own table."),
                ("Key of a ternary relationship", "The key depends on the cardinalities: an 'at most one' side drops out.")],
         quick=[("The minimum number of tables for entities A, B with an M:N relationship is", ["2", "3", "4", "1"], 1, "Two entity tables and one relationship table."),
                ("Which relationship type adds a table?", ["1:N", "1:1", "M:N", "none"], 2, "Many-to-many needs one."),
                ("A multivalued attribute is stored", ["inside the entity table", "in its own table", "nowhere", "as a derived column"], 1, "One row per value.")],
         summary=["Strong entity → table; weak entity → table with owner key; multivalued attribute → table.", "1:N → foreign key on the N side; M:N → table with both keys; 1:1 → foreign key or merge.", "Minimum tables = entity tables + multivalued + M:N/ternary relationship tables − merges.", "Ternary key: union of the sides' keys, dropping an 'at most one' side."],
         subs=["ER to relational mapping", "Merging tables", "Attributes to columns"], weight=4)
