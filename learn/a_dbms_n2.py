"""Databases · Module 2 ER Model (three new chapters) and Module 3 ER-to-Relational Mapping."""
from learn import Ex
from learn.author import Author

A = Author("DBMS")

# ================================================================================ Module 2
A.lesson("dbms-er-ent", "Entities, entity sets and entity types",
         key="An entity is a distinguishable thing in the real world. All entities of one kind form an entity set, described by an entity type (its name and attributes). In an ER diagram an entity set is a rectangle and each entity is identified by a key.",
         analogy=("🧍", "People in a register", "Each person is an entity. The register of all students is the entity set. The column headings name and roll number are the entity type."),
         defs=[("Entity", "A thing or object that exists and can be told apart from every other object, such as one student or one account."),
               ("Entity set", "The collection of all entities of the same type at a point in time, such as all students."),
               ("Entity type", "The schema of an entity set: its name and the attributes shared by all its entities.")],
         parts=[dict(h="Entities, types and sets", md="""An **entity type** is the description; an **entity set** is the current collection that conforms to it, just as a class and the set of its objects. The ER diagram draws the type: *Student(roll, name, dept)*. A particular row in the table, *(21, Asha, CSE)*, is one entity.

Entities can be **concrete** (a person, a car) or **abstract** (a course, a loan). Two different entities may have the same attribute values only if some attribute tells them apart, so each entity set needs a **key**."""),
                 dict(h="Keys of an entity set", md="""A **key** is a minimal set of attributes whose values identify an entity uniquely. Several keys may exist (candidate keys); one is chosen as the **primary key** and is underlined in the diagram. An entity set with no key of its own is a **weak** entity set and depends on an owner (see Advanced ER Model).

A **strong** entity set has a key; weak ones do not. Counting questions at GATE often give the number of entity sets and ask for tables, so be sure which sets are strong."""),
                 dict(h="Entity versus attribute", md="""Choosing between an entity and an attribute is a design decision. Make something an **entity set** when it has attributes of its own or takes part in relationships (an *Address* used by several people). Keep it an **attribute** when it is a simple fact about one entity (a person's *age*). The wrong choice leads to redundancy or lost information.""")],
         examples=[Ex("Entities versus set", "A table Student holds 120 students. How many entities and how many entity sets does it represent?", ["Each row is an entity; the collection is one entity set."], "**120 entities and 1 entity set**", verify=lambda: "%d entities and %d entity set" % (120, 1)),
                   Ex("Strong or weak", "Room(room_no, capacity) has no key of its own because room numbers repeat in every building. Is it strong or weak?", ["Room numbers repeat, so they do not identify a room alone.", "It needs the building as owner."], "**weak**", verify=lambda: "weak"),
                   Ex("Entity or attribute", "Should 'Department' be an entity set or an attribute of Employee when each department has a budget and a head? Answer entity or attribute.", ["It has its own attributes (budget, head).", "That makes it a thing in its own right."], "**entity**", verify=lambda: "entity"),
                   Ex("GATE style: counting keys", "An entity set has attributes {A, B, C} where A alone and B alone are each keys. How many candidate keys does it have?", ["A is a key; B is a key.", "No other minimal set exists, since any set with A or B is not minimal unless it is just A or B."], "**2**", verify=lambda: str(len(["A", "B"])))],
         traps=[("Type versus set", "The type is the description; the set is the entities currently stored."),
                ("A table is not an entity", "A row is an entity, the table is the entity set."),
                ("Key means minimal", "An identifying set with a removable attribute is a superkey, not a key.")],
         quick=[("All students of a college form a", ["entity set", "relationship", "attribute", "weak entity only"], 0, "A collection of entities of one type is an entity set."),
                ("In an ER diagram an entity set is shown as a", ["rectangle", "diamond", "ellipse", "triangle"], 0, "Diamonds are relationships and ellipses attributes."),
                ("An entity set without its own key is", ["weak", "strong", "derived", "composite"], 0, "It depends on an owner entity."),
                ("The primary key is chosen from the", ["candidate keys", "foreign keys", "derived attributes", "relationships"], 0, "It is one of the candidate keys.")],
         summary=["An entity is one distinguishable object; an entity set is the collection; the entity type is the description.", "Every strong entity set has a key underlined in the diagram.", "Weak entity sets lack their own key.", "Choose an entity set when the thing has its own attributes or relationships; otherwise an attribute."],
         subs=["Entities & attributes"], weight=2)

A.lesson("dbms-er-attr", "Attributes and their kinds",
         key="Attributes describe entities. They are simple or composite, single-valued or multivalued, stored or derived, and may be NULL. Each kind has its own symbol in the diagram and its own effect on the table design.",
         analogy=("🪪", "An identity card", "Name, photo and card number are stored. Age is worked out from the date of birth. The address splits into street and city. A person with two phone numbers needs more room than the card has."),
         defs=[("Composite attribute", "An attribute built from smaller parts, each meaningful on its own, such as address = street + city + pin."),
               ("Multivalued attribute", "An attribute that can hold more than one value for a single entity, such as phone numbers."),
               ("Derived attribute", "An attribute whose value can be computed from other attributes, such as age from date of birth.")],
         parts=[dict(h="Four pairs of kinds", md="""| Kind | Meaning | Diagram |
|---|---|---|
| Simple (atomic) | cannot be split further | ellipse |
| Composite | made of simple parts | ellipse with child ellipses |
| Single-valued | one value per entity | ellipse |
| Multivalued | many values per entity | double ellipse |
| Stored | kept in the database | ellipse |
| Derived | computed from stored attributes | dashed ellipse |
| Key | identifies the entity | underlined name |

Composite versus multivalued are different things: a composite attribute has several *parts* of one value; a multivalued attribute has several *values*."""),
                 dict(h="NULL and domains", md="""Every attribute has a **domain**, the set of allowed values. Where a value is unknown, missing or not applicable the attribute takes **NULL**. NULL is not zero and not an empty string. A key attribute must not be NULL. A NULL can mean three things: *unknown* (it exists but is not known), *not applicable* (for example, maiden name for a man) or *withheld*."""),
                 dict(h="Effect on design", md="""A **derived** attribute is not stored (the age is recomputed). A **composite** attribute is flattened into one column per part, or kept as one column if its parts are never queried separately. A **multivalued** attribute cannot be one column in first normal form; it becomes a separate table. The cardinality of the attribute, such as a phone set limited to 1..3 values, is written beside it.""")],
         examples=[Ex("Column count", "Employee(eid, name, address(street, city, pin), skills*, age) where skills* is multivalued and age is derived. How many columns does the Employee table have?", ["eid and name give 2.", "The address splits into 3 columns.", "skills go to another table and age is not stored."], "**5**", verify=lambda: str(2 + 3)),
                   Ex("Which kind", "Date_of_birth is stored and Age is computed from it. What kind is Age: stored, derived or composite?", ["Age can be computed.", "So it need not be stored."], "**derived**", verify=lambda: "derived"),
                   Ex("Composite or multivalued", "A person has one name made of first and last name, and three phone numbers. Which attribute is composite and which is multivalued? Answer name and phone.", ["Name has parts of one value.", "Phone has several values."], "**composite: name; multivalued: phone**", verify=lambda: "composite: name; multivalued: phone"),
                   Ex("GATE style: rows for a multivalued attribute", "Three employees have 2, 0 and 4 phone numbers. How many rows does the Phone table hold?", ["One row per value; an employee with none adds no row.", "2 + 0 + 4."], "**6**", verify=lambda: str(2 + 0 + 4))],
         traps=[("Composite ≠ multivalued", "Parts of one value versus many values."),
                ("NULL is not zero", "Comparisons with NULL are unknown; it also breaks equality checks."),
                ("Derived attributes are not stored", "Storing them risks inconsistency when the source changes.")],
         quick=[("A double ellipse is used for a", ["multivalued attribute", "derived attribute", "key", "weak entity"], 0, "Double ellipse = multivalued."),
                ("Which is derived?", ["Age from date of birth", "Roll number", "Name", "Phone"], 0, "It can be computed."),
                ("Address = street + city + pin is", ["composite", "multivalued", "derived", "key"], 0, "It has simple parts."),
                ("A key attribute", ["cannot be NULL", "must be derived", "must be composite", "is always multivalued"], 0, "Identification needs a value.")],
         summary=["Attributes are simple or composite, single or multivalued, stored or derived.", "Composite means parts; multivalued means many values.", "Derived attributes are not stored; multivalued attributes become separate tables.", "NULL means unknown, missing or not applicable; key attributes cannot be NULL."],
         subs=["Attribute types"], weight=3)

A.lesson("dbms-er-rel", "Relationships: sets, degree and roles",
         key="A relationship is an association among entities. A relationship set groups relationships of one kind; its degree is the number of participating entity sets (unary, binary, ternary), and it may carry attributes of its own.",
         analogy=("🤝", "Enrolment forms", "A student and a course are separate things. The enrolment form linking them, with the date written on it, is the relationship."),
         defs=[("Relationship set", "A set of associations among entities from two or more entity sets, drawn as a diamond."),
               ("Degree of a relationship", "The number of entity sets that take part in it: one for unary (recursive), two for binary, three for ternary."),
               ("Role", "The function an entity set plays in a relationship; needed when the same set appears more than once.")],
         parts=[dict(h="Degree", md="""- **Unary (recursive)**: one entity set takes part twice, such as *Employee manages Employee*. Roles *manager* and *worker* distinguish the sides.
- **Binary**: two entity sets, by far the most common (*Student enrols in Course*).
- **Ternary**: three entity sets at once (*Supplier supplies Part to Project*). It cannot always be replaced by binary relationships, because the *triple* carries the meaning.

A relationship set is a subset of the Cartesian product of the entity sets it connects, so a binary relationship over *m* and *n* entities has at most *m × n* instances."""),
                 dict(h="Relationship attributes", md="""Some facts belong to the **association**, not to either entity. The *date* of an enrolment depends on the student and the course together. Such attributes are written on the diamond. In a one-to-many relationship a relationship attribute can be moved to the many side; in many-to-many it cannot."""),
                 dict(h="Relationships versus entities", md="""A relationship is identified by the **keys of its participants**. Two entities may be related more than once only if the relationship has an attribute (such as a date) that tells the instances apart; otherwise the relationship set contains each pair at most once. A relationship can also take part in another relationship; that idea is called **aggregation** and is covered under Advanced ER Model.""")],
         examples=[Ex("Maximum instances", "Entity sets Student (30 entities) and Course (8 entities) are connected by a binary relationship. What is the maximum number of relationship instances?", ["Each pair at most once: 30 × 8."], "**240**", verify=lambda: str(30 * 8)),
                   Ex("Degree", "The relationship 'Supplier supplies Part to Project' relates three entity sets. What is its degree?", ["Count the participating entity sets."], "**3 (ternary)**", verify=lambda: "%d (ternary)" % 3),
                   Ex("Recursive", "Employee supervises Employee. How many entity sets take part, and what is the degree?", ["Only Employee takes part, but twice.", "The degree counts entity-set participations: 2."], "**1 entity set, degree 2**", verify=lambda: "1 entity set, degree 2"),
                   Ex("GATE style: relationship attribute", "In Enrolls(Student, Course) the attribute 'grade' depends on both. Where is it stored in the many-to-many relationship? Answer 'relationship' or 'student'.", ["It depends on the pair, not on the student alone.", "So it belongs to the relationship."], "**relationship**", verify=lambda: "relationship")],
         traps=[("Degree is not cardinality", "Degree counts the participating entity sets; cardinality ratio is about how many entities relate."),
                ("Ternary is not three binaries", "Splitting it can lose which triple actually occurred."),
                ("Recursive needs roles", "Without role names the two sides are indistinguishable.")],
         quick=[("A relationship among three entity sets is", ["ternary", "binary", "unary", "weak"], 0, "Degree 3."),
                ("A diamond in an ER diagram is a", ["relationship set", "entity set", "attribute", "key"], 0, "Diamonds are relationships."),
                ("Employee manages Employee is", ["recursive", "ternary", "weak", "derived"], 0, "The same entity set takes part twice."),
                ("Relationship attributes describe", ["the association", "only one entity", "the schema", "the key"], 0, "They depend on the participating entities together.")],
         summary=["A relationship set is a set of associations; the diamond.", "Degree: unary (recursive), binary, ternary.", "Roles are needed when an entity set appears twice.", "Relationship attributes belong to the association; a binary relationship has at most m × n instances."],
         subs=["Relationship sets"], weight=3)

# ================================================================================ Module 3
A.lesson("dbms-map-ent", "Mapping strong and weak entities",
         key="Every strong entity set becomes a table whose columns are its simple attributes and whose primary key is its key. A weak entity set becomes a table that also carries the owner's primary key as a foreign key; its own primary key is the owner key plus its partial key.",
         analogy=("🏘️", "House numbers", "House 12 exists on many streets, so its full address needs the street name too. The weak entity's key borrows from its owner."),
         defs=[("Strong entity mapping", "A table with one column per simple attribute and the entity's key as primary key."),
               ("Weak entity mapping", "A table with its own attributes plus the owner's key as a foreign key; the primary key is owner key + partial key.")],
         parts=[dict(h="Strong entities", md="""Rule 1. Take the entity's **simple attributes** as columns (composite attributes are flattened, see the next chapter). Take the **key attributes** as the primary key. Every entity set of the diagram that is not weak gives exactly one table. If the entity has several candidate keys, one becomes the primary key and the others stay as UNIQUE columns."""),
                 dict(h="Weak entities", md="""Rule 2. A weak entity set W with owner E and **identifying relationship** R becomes a table with:

- W's own attributes;
- the **primary key of E** as a foreign key (with ON DELETE CASCADE, because a weak entity cannot exist without its owner);
- a primary key made of **E's key plus W's partial key** (discriminator).

The identifying relationship adds **no table** of its own: its information is already in the foreign key. For a weak entity that depends on another weak entity, the key grows along the chain."""),
                 dict(h="Why the borrowed key", md="""A partial key identifies a weak entity only among the entities of one owner. Dependents named *Ravi* may exist under many employees. The pair (employee id, dependent name) is unique. The foreign key is also the primary-key prefix, which is why deleting the owner must delete its weak entities.""")],
         examples=[Ex("Table count", "ER diagram: strong entities Employee and Department, weak entity Dependent (owned by Employee), no other relationships. How many tables?", ["Two strong tables.", "The weak entity gets one table; the identifying relationship adds none."], "**3**", verify=lambda: str(2 + 1)),
                   Ex("Key size", "Dependent(name, age) is weak, owned by Employee(eid). How many attributes are in the primary key of the Dependent table?", ["Owner key eid plus partial key name."], "**2**", verify=lambda: str(len(["eid", "name"]))),
                   Ex("Chain of weak entities", "Building(bid) owns Floor(fno), which owns Room(rno). Both Floor and Room are weak. How many attributes form the primary key of Room?", ["Floor's key is (bid, fno).", "Room adds rno: (bid, fno, rno)."], "**3**", verify=lambda: str(len(["bid", "fno", "rno"]))),
                   Ex("GATE style: columns", "Employee(eid, name, salary) owns weak entity Dependent(dname, age). How many columns does the Dependent table have?", ["dname, age, plus the borrowed eid.", "3 columns."], "**3**", verify=lambda: str(len(["dname", "age", "eid"])))],
         traps=[("A table for the identifying relationship", "None is needed; the foreign key carries it."),
                ("Partial key alone as primary key", "It is unique only within one owner."),
                ("Forgetting the cascade", "A weak entity cannot exist without its owner, so deletion cascades.")],
         quick=[("A strong entity set maps to", ["one table", "no table", "two tables", "a foreign key only"], 0, "Rule 1."),
                ("The primary key of a weak entity's table is", ["owner key + partial key", "partial key", "owner key", "any attribute"], 0, "Owner key plus discriminator."),
                ("The identifying relationship of a weak entity", ["adds no table", "needs its own table", "is dropped from the diagram", "is always M:N"], 0, "It is expressed by the foreign key.")],
         summary=["Strong entity → one table with its simple attributes and key.", "Weak entity → table with owner's key as foreign key; primary key = owner key + partial key.", "The identifying relationship adds no table.", "Deletion of an owner cascades to its weak entities."],
         subs=["Entity mapping"], weight=3)

A.lesson("dbms-map-attr", "Mapping composite, multivalued and derived attributes",
         key="A composite attribute is flattened into one column per simple part, a multivalued attribute becomes its own table (entity key plus value), and a derived attribute is not stored. The number of columns and tables follows from these three rules.",
         analogy=("📦", "Packing a suitcase", "A set of clothes (composite) is unpacked into separate items. A pile of souvenirs (multivalued) needs its own bag. The weather forecast (derived) is not packed; you look it up when needed."),
         defs=[("Flattening", "Replacing a composite attribute by its simple components, each becoming a column."),
               ("Multivalued attribute table", "A table with the owning entity's key and one column for the value; the primary key is both columns together.")],
         parts=[dict(h="The three rules", md="""1. **Composite → components.** address(street, city, pin) becomes three columns. A nested composite is flattened to its leaves.
2. **Multivalued → new table.** For attribute *M* of entity *E(k, …)*, create **E_M(k, m)** with primary key (k, m) and a foreign key k → E. Each value is one row, so an entity with 3 phone numbers gives 3 rows.
3. **Derived → not stored** (or an optional view or generated column). Age is computed from date of birth."""),
                 dict(h="Counting columns and rows", md="""Columns of the entity table = simple attributes + leaf parts of composites. Number of tables = 1 + number of multivalued attributes. A multivalued **composite** attribute (such as several addresses, each with street and city) becomes one table with the entity key plus the components, and its primary key is the entity key plus the combination of components that is unique."""),
                 dict(h="Why not a list in one column", md="""Storing '98x, 97y' in one column breaks **first normal form**: values are not atomic, searches cannot use an index, and the number of values is unbounded. The separate table keeps the data atomic and lets each value be queried, updated and constrained on its own.""")],
         examples=[Ex("Columns", "Person(pid, name, addr(street, city, pin), phones*, dob, age). phones is multivalued, age is derived. How many columns does the Person table have?", ["pid, name, dob: 3; the address gives 3 more.", "phones are in another table; age is not stored."], "**6**", verify=lambda: str(3 + 3)),
                   Ex("Tables", "An entity has 2 multivalued attributes and 1 multivalued composite attribute. How many tables does it need in total?", ["One for the entity.", "One each for the three multivalued attributes."], "**4**", verify=lambda: str(1 + 2 + 1)),
                   Ex("Rows", "Person A has 3 phones, B has 1 and C has 2. How many rows are in the phone table?", ["One row per value."], "**6**", verify=lambda: str(3 + 1 + 2)),
                   Ex("GATE style: key", "E(k, name, hobby*) with hobby multivalued. What is the primary key of the hobby table? Give the attributes.", ["Each row is one (entity, value) pair.", "The key is the pair."], "**{k, hobby}**", verify=lambda: "{k, hobby}")],
         traps=[("Composite ≠ multivalued", "Composite flattens in place; multivalued needs a new table."),
                ("Storing a derived attribute", "It can go out of date when the base attribute changes."),
                ("Key of the multivalued table", "The entity key alone is not enough; the pair is.")],
         quick=[("A multivalued attribute is mapped to", ["a separate table", "one extra column", "nothing", "a view"], 0, "One table with the entity key and the value."),
                ("Address(street, city) in Person becomes", ["2 columns", "1 column", "a table", "a derived column"], 0, "Parts become columns."),
                ("Derived attributes are usually", ["not stored", "stored twice", "used as keys", "multivalued"], 0, "They are computed."),
                ("The key of Person_phone(pid, phone) is", ["(pid, phone)", "pid", "phone", "none"], 0, "The pair is unique.")],
         summary=["Composite → one column per part.", "Multivalued → table (entity key, value) with a composite primary key.", "Derived → not stored.", "Tables = 1 + number of multivalued attributes."],
         subs=["Attributes to columns"], weight=3)

A.lesson("dbms-map-rel", "Mapping 1:1, 1:N, N:1 and M:N relationships",
         key="A 1:N relationship adds the key of the one side as a foreign key on the many side. A 1:1 relationship puts a foreign key on either side, preferably the one with total participation. An M:N relationship needs its own table holding both keys and its attributes.",
         analogy=("🔗", "Name tags", "In a class, each child (N side) wears the teacher's name tag (1 side). A project team where people join many projects needs a separate sign-up sheet."),
         defs=[("Foreign-key approach", "Representing a relationship by placing the key of one entity set in the table of another."),
               ("Relationship table approach", "Representing a relationship by a new table whose columns are the keys of the participants plus the relationship attributes.")],
         parts=[dict(h="The rules by cardinality", md="""| Cardinality | Representation | New table? |
|---|---|---|
| 1 : N (N at B) | key of A as foreign key in B | no |
| 1 : 1 | key of one side as foreign key in the other (choose the total-participation side) | no |
| M : N | new table (key A, key B, attributes) with primary key (key A, key B) | yes |

Relationship attributes of a 1:N or 1:1 relationship move to the table that holds the foreign key. In M:N they stay in the relationship table."""),
                 dict(h="Participation and NULLs", md="""If the foreign key sits on a side with **partial** participation, entities that do not take part have NULL there. With **total** participation on that side, the column is NOT NULL, so the choice is natural. For a 1:1 relationship with total participation on both sides the two tables can be **merged** into one. For a 1:N relationship the foreign key must always be placed on the N side; putting it on the 1 side would need a multivalued column."""),
                 dict(h="Choosing for M:N or when the many side is optional", md="""Even for 1:N a separate relationship table is allowed. It is useful when only a few entities participate (to avoid many NULLs) or when the relationship may later become M:N. For *minimum table* questions, assume the foreign-key method, which needs fewer tables.""")],
         examples=[Ex("1:N", "Department(did) – Employee(eid), 1:N with N at Employee. Which table gets the foreign key and how many tables result? Answer table and count.", ["The key of the 1 side goes into the N side.", "Two entity tables, no relationship table."], "**Employee gets did; 2 tables**", verify=lambda: "Employee gets did; %d tables" % 2),
                   Ex("M:N", "Student(sid) – Course(cid) is M:N with attribute grade. How many columns does the relationship table have?", ["sid, cid and grade."], "**3**", verify=lambda: str(len(["sid", "cid", "grade"]))),
                   Ex("1:1 total", "Person – Passport is 1:1 with total participation of Passport only. Which side gets the foreign key?", ["The side with total participation can have a NOT NULL foreign key."], "**Passport (holds person id)**", verify=lambda: "Passport (holds person id)"),
                   Ex("GATE style: count", "A diagram has 4 entities, one M:N, two 1:N and one 1:1 relationship (no merges). Minimum number of tables?", ["4 entity tables.", "Only the M:N relationship adds a table."], "**5**", verify=lambda: str(4 + 1))],
         traps=[("Foreign key on the wrong side", "In 1:N it belongs on the N side."),
                ("A table for every relationship", "Only M:N (and ternary) need one in the minimal design."),
                ("Relationship attributes of a 1:N relationship", "They move to the N-side table.")],
         quick=[("An M:N relationship is mapped to", ["a separate table", "a foreign key", "a view", "nothing"], 0, "Both keys are needed."),
                ("In 1:N the foreign key goes in the", ["N side", "1 side", "both", "neither"], 0, "Each N-side row refers to one row on the 1 side."),
                ("The primary key of the M:N relationship table is", ["both entity keys together", "one entity key", "the attribute", "none"], 0, "The pair identifies the relationship."),
                ("1:1 with total participation on both sides allows", ["merging into one table", "two relationship tables", "no keys", "a weak entity"], 0, "One table is enough.")],
         summary=["1:N → foreign key on the N side; no new table.", "1:1 → foreign key on either side, prefer total participation; or merge.", "M:N → new table with both keys (primary key) and attributes.", "Relationship attributes follow the foreign key in 1:N and 1:1."],
         subs=["ER to relational mapping"], weight=4)

A.lesson("dbms-map-adv", "Mapping recursive, ternary and specialisation relationships",
         key="A recursive relationship uses the same key twice under different role names. A ternary relationship gets a table with all three keys, and a side with 'at most one' drops out of the primary key. A specialisation is mapped by one of four methods, chosen by whether it is disjoint and total.",
         analogy=("🌳", "A family tree and a staff list", "A parent column that points back into the same table models a recursive relationship. A staff list where doctors have extra columns is a specialisation."),
         defs=[("Recursive relationship mapping", "A foreign key to the same table, or for M:N a table with two columns that both refer to the entity key, named by role."),
               ("Specialisation mapping", "Representing subclasses of a superclass as tables, using one of four standard methods.")],
         parts=[dict(h="Recursive relationships", md="""- **1:N** (employee has one manager): add a column *manager_id* to Employee that refers to *eid*. The column is NULL for the top manager.
- **M:N** (prerequisite courses): create *Prereq(course, prereq)* where both columns refer to Course(cid); the primary key is the pair.
Role names become column names because the same key appears twice."""),
                 dict(h="Ternary relationships", md="""Create a table with the keys of **all participants** and the relationship attributes. The primary key depends on cardinalities:

| Cardinalities | Primary key |
|---|---|
| M : N : P (all many) | all three keys |
| M : N : 1 | keys of the two *many* sides (the 1-side key is determined) |
| M : 1 : 1 | key of the many side plus one of the others |

The rule: a side that is 'at most one' for each combination of the others is functionally determined and is left out of the key."""),
                 dict(h="Specialisation and generalisation", md="""For superclass *S(k, a)* with subclasses *C1(b)* and *C2(c)*:

1. **Separate tables**: S(k, a), C1(k, b), C2(k, c). Works for any specialisation; a join is needed to see full rows.
2. **Subclass tables only**: C1(k, a, b), C2(k, a, c). Needs a *total, disjoint* specialisation.
3. **One table with a type column**: S(k, a, b, c, type). Fits *disjoint* subclasses; many NULLs.
4. **One table with Boolean flags**: S(k, a, b, c, is_c1, is_c2). Allows *overlapping* subclasses.""")],
         examples=[Ex("Recursive M:N", "Course(cid) with M:N 'prerequisite of' on Course. How many tables and what is the key size of the relationship table?", ["One entity table plus one relationship table.", "Key is the pair of course ids."], "**2 tables; key of 2 attributes**", verify=lambda: "%d tables; key of %d attributes" % (2, 2)),
                   Ex("Ternary key", "R(A, B, C) is ternary; for every pair (A, B) there is at most one C. How many entity keys form the primary key of the R table?", ["C is determined by the pair, so it is left out.", "A and B remain."], "**2**", verify=lambda: str(len(["A", "B"]))),
                   Ex("Specialisation method 1", "S(k, a) with disjoint subclasses C1(b) and C2(c), using separate tables. How many tables?", ["One per class."], "**3**", verify=lambda: str(1 + 2)),
                   Ex("GATE style: method choice", "A specialisation is total and disjoint. Which method needs the fewest tables: method 2 (subclass tables only) or method 3 (one table)? Give the number of tables for each, in order.", ["Method 2 uses one table per subclass: 2 here.", "Method 3 uses one table."], "**2 and 1**", verify=lambda: "%d and %d" % (2, 1))],
         traps=[("Recursive roles", "The two columns need different role names."),
                ("Overlapping subclasses", "The type-column method cannot represent overlap; use flags or separate tables."),
                ("Subclass-only tables", "They lose superclass entities that belong to no subclass, so require total participation.")],
         quick=[("A recursive 1:N relationship is mapped by", ["a foreign key to the same table", "a new table", "a view", "nothing"], 0, "The N-side row points to its parent."),
                ("The key of a ternary M:N:P relationship table", ["all three keys", "two keys", "one key", "none"], 0, "All sides are many."),
                ("Which method allows overlapping subclasses?", ["one table with flags", "one table with a type column", "subclass tables only", "none"], 0, "Boolean flags can both be true."),
                ("Subclass-only tables require", ["total specialisation", "overlap", "no keys", "weak entities"], 0, "Otherwise some superclass entities would be lost.")],
         summary=["Recursive: foreign key to the same table, or a two-column table named by roles.", "Ternary: a table with all keys; an 'at most one' side leaves the primary key.", "Specialisation has four methods; pick by total/partial and disjoint/overlapping.", "Overlap needs flags or separate tables."],
         subs=["Advanced mapping"], weight=3)

A.lesson("dbms-map-prob", "Counting tables and keys in mapping problems",
         key="Mapping questions ask for the minimum number of tables or for the keys of the result. Count entity tables, add one table per M:N or higher-degree relationship and per multivalued attribute, then subtract one for every pair of entity sets that can be merged.",
         analogy=("🧮", "Packing for a trip", "Count what you must carry, then see what fits in one bag. Merging is putting two things in the same bag."),
         defs=[("Minimum number of tables", "The fewest relations that capture all entities, relationships and attributes of an ER diagram without losing information.")],
         parts=[dict(h="The counting recipe", md="""1. One table per **entity set** (strong or weak).
2. Add one table per **multivalued attribute**.
3. Add one table per **M:N relationship** and per **ternary or higher** relationship.
4. 1:N and 1:1 relationships add **nothing** (a foreign key suffices).
5. **Subtract 1** for each 1:1 relationship with total participation on *both* sides (the two entity tables merge).
6. Chains of merges collapse further: if A–B and B–C are both mergeable, A, B and C become one table."""),
                 dict(h="Merging details", md="""Merging A and B (1:1, total both sides) gives one table with the union of their attributes and one key. If **one** side is total and the other partial, put the foreign key on the total side and keep both tables, so no table is saved. A **weak entity** merges with nothing: its identifying relationship is already folded in. For an aggregation the relationship it aggregates becomes an entity-like table."""),
                 dict(h="Reading keys and foreign keys", md="""Foreign keys appear for every 1:N relationship (one per relationship on the N side), for every 1:1 relationship that is not merged, in each multivalued table, in each M:N table (two or more) and in weak-entity tables. A table's **primary key** is: the entity key; owner key + partial key for weak entities; the pair for M:N; the composite key you derived for ternary relationships.""")],
         examples=[Ex("Basic count", "Entities A, B, C, D; A–B M:N; B–C 1:N; C–D 1:1 with total participation on both sides; D has one multivalued attribute. Minimum tables?", ["4 entities + 1 (M:N) + 1 (multivalued) = 6.", "C and D merge: 6 − 1."], "**5**", verify=lambda: str(4 + 1 + 1 - 1)),
                   Ex("Weak entity", "Strong entity E, weak entity W (owned by E), and a strong entity F with E–F M:N. Minimum tables?", ["Three entity tables.", "M:N adds one; the identifying relationship adds none."], "**4**", verify=lambda: str(3 + 1)),
                   Ex("Chain of merges", "Entities P, Q, R with P–Q 1:1 total both sides and Q–R 1:1 total both sides. Minimum tables?", ["Each merge saves one table.", "3 − 2."], "**1**", verify=lambda: str(3 - 2)),
                   Ex("GATE style: foreign keys", "Entities X, Y, Z; X–Y 1:N (N at Y), Y–Z 1:N (N at Z), no merges. How many foreign keys are in the schema?", ["Each 1:N adds one foreign key on the N side."], "**2**", verify=lambda: str(2))],
         traps=[("Merging with one-sided participation", "Needs total participation on both sides to save a table."),
                ("Counting the identifying relationship", "It never adds a table."),
                ("Forgetting multivalued tables", "Each adds one.")],
         quick=[("A ternary relationship adds", ["one table", "no table", "three tables", "a view"], 0, "Its table has all keys."),
                ("A 1:1 relationship with total participation on both sides", ["allows a merge", "needs 2 tables", "needs 3 tables", "adds a table"], 0, "The entity tables merge."),
                ("Each multivalued attribute adds", ["one table", "one column", "one key", "nothing"], 0, "It needs its own table."),
                ("A 1:N relationship adds", ["a foreign key", "a table", "a view", "a trigger"], 0, "It adds a column, not a table.")],
         summary=["Tables = entities + multivalued + (M:N or ternary) − merges.", "1:N and 1:1 add foreign keys only.", "A merge needs total participation on both sides of a 1:1 relationship.", "Weak entities add one table each and the identifying relationship adds none."],
         subs=["Merging tables", "Minimum tables"], weight=4)
