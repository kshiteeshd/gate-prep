"""Databases · Modules 2 and 3 curated questions (new sub-chapters)."""
from content.kit import C

S = "DBMS"

C(S, "Attributes", "Attribute types", [
    ("e", 1, "s", "In an ER diagram a multivalued attribute is drawn as a", ["double ellipse", "dashed ellipse", "underlined ellipse", "diamond"], 0, "Double ellipse marks many values; dashed marks derived."),
    ("e", 1, "s", "Which attribute is derived?", ["Age computed from date of birth", "Roll number", "Name", "Phone number"], 0, "Age can be computed, so it need not be stored."),
    ("m", 1, "s", "Address = (street, city, pin) is an example of a", ["composite attribute", "multivalued attribute", "derived attribute", "key attribute"], 0, "It is built of simple parts."),
    ("m", 1, "s", "A person has two phone numbers. The attribute phone is", ["multivalued", "composite", "derived", "weak"], 0, "More than one value for one entity."),
    ("m", 1, "s", "NULL in a column means", ["the value is unknown, missing or not applicable", "the value is zero", "the value is an empty string", "the column is a key"], 0, "NULL is the absence of a value."),
    ("h", 2, "s", "Which statement is TRUE for the key attribute of an entity set?", ["It must not be NULL", "It must be multivalued", "It must be derived", "It may repeat in different entities"], 0, "NULL cannot identify an entity."),
    ("h", 2, "s", "Why is a multivalued attribute stored in a separate table?", ["Storing a list in one column breaks first normal form", "Tables are faster than columns", "Multivalued attributes are keys", "SQL cannot store text"], 0, "Atomic values are required in the relational model."),
    ("m", 1, "s", "How many columns does Person(id, name, address(street, city)) have, flattening the composite?", ["4", "3", "2", "5"], 0, "id, name, street and city."),
    ("m", 1, "s", "Which is NOT a valid pairing of attribute kinds?", ["Single-valued and multivalued at the same time for the same attribute", "Simple and single-valued", "Composite and stored", "Simple and derived"], 0, "An attribute is either single-valued or multivalued."),
    ("h", 2, "s", "An attribute value is stored for 'maiden name' only for married women. For others it is NULL meaning", ["not applicable", "unknown", "zero", "invalid"], 0, "The attribute does not apply to the entity."),
])

C(S, "Relationships", "Relationship sets", [
    ("e", 1, "s", "A relationship among Supplier, Part and Project is", ["ternary", "binary", "unary", "weak"], 0, "Three participating entity sets give degree three."),
    ("e", 1, "s", "Employee supervises Employee is a", ["recursive (unary) relationship", "ternary relationship", "weak relationship", "derived relationship"], 0, "One entity set takes part twice."),
    ("m", 1, "s", "Why are role names needed in a recursive relationship?", ["The same entity set appears on both sides", "Entity sets have no names", "Relationships have no keys", "Roles replace keys"], 0, "Roles tell which side is manager and which is worker."),
    ("m", 1, "s", "The 'date of enrolment' of a student in a course is best an attribute of the", ["relationship Enrolls", "Student entity", "Course entity", "schema"], 0, "It depends on the pair (student, course)."),
    ("m", 1, "s", "A relationship set is formally a subset of the", ["Cartesian product of the participating entity sets", "union of the entity sets", "attributes of one entity", "primary keys only"], 0, "Each instance is a tuple of entities."),
    ("m", 1, "s", "The degree of a relationship is", ["the number of participating entity sets", "the number of its attributes", "the number of its instances", "the length of its key"], 0, "Unary 1, binary 2, ternary 3."),
    ("h", 2, "s", "Which statement about a ternary relationship is TRUE?", ["It may carry information that three binary relationships cannot", "It is always equivalent to three binary relationships", "It is not allowed in ER diagrams", "It has two attributes by definition"], 0, "The triple that occurred together is lost if split."),
    ("h", 2, "s", "A relationship between A (4 entities) and B (5 entities) can have at most how many instances?", ["20", "9", "1", "25"], 0, "Pairs: 4 × 5 = 20."),
])

C(S, "Entity Mapping", "Entity mapping", [
    ("e", 1, "s", "A strong entity set is mapped to", ["one table", "no table", "a foreign key only", "a view"], 0, "Each strong entity set gives one table."),
    ("e", 1, "s", "The primary key of a weak entity's table is", ["owner's key plus the partial key", "the partial key alone", "the owner's key alone", "any attribute"], 0, "The partial key is unique only within one owner."),
    ("m", 1, "s", "The identifying relationship of a weak entity", ["needs no table of its own", "needs its own table", "is always M:N", "is stored in the log"], 0, "The owner key in the weak table already expresses it."),
    ("m", 1, "s", "Deleting an owner entity should", ["delete its weak entities (ON DELETE CASCADE)", "keep the weak entities", "set their key to NULL", "do nothing"], 0, "A weak entity cannot exist without its owner."),
    ("m", 1, "s", "A strong entity has two candidate keys. In the table one is the primary key and the other becomes", ["a UNIQUE column set", "a foreign key", "a derived column", "a separate table"], 0, "Alternate keys stay unique."),
    ("h", 2, "s", "Floor(fno) is weak and owned by Building(bid); Room(rno) is weak and owned by Floor. The primary key of Room is", ["(bid, fno, rno)", "(rno)", "(fno, rno)", "(bid, rno)"], 0, "Keys accumulate down the chain of owners."),
    ("h", 2, "s", "Which column set MUST appear in the table of weak entity W owned by E?", ["W's attributes and E's primary key", "Only W's attributes", "Only E's attributes", "Only keys of other weak entities"], 0, "The foreign key to the owner is part of W's table."),
])

C(S, "Advanced Mapping", "Advanced mapping", [
    ("e", 1, "s", "A recursive 1:N relationship such as 'employee reports to manager' is mapped by", ["a foreign key in the same table", "a new table", "a view", "a trigger"], 0, "manager_id refers to eid."),
    ("m", 1, "s", "A recursive M:N relationship such as 'course prerequisite' needs", ["a table with two columns that both refer to the entity key", "one extra column", "no extra structure", "a weak entity"], 0, "Pair table with roles as column names."),
    ("m", 1, "s", "The table of a ternary relationship contains", ["the keys of all three participating entity sets", "only two keys", "no keys", "only attributes"], 0, "Each participant's key is a foreign key."),
    ("m", 1, "s", "For R(A, B, C) where each (A, B) pair relates to at most one C, the primary key of R is", ["key(A) and key(B)", "key(A), key(B) and key(C)", "key(C) only", "key(A) only"], 0, "C is determined by the pair."),
    ("m", 1, "s", "Which specialisation mapping can store overlapping subclasses in one table?", ["Boolean flag per subclass", "A single type column", "Subclass tables only", "None"], 0, "Several flags can be true."),
    ("h", 2, "s", "Subclass-only tables lose information when the specialisation is", ["partial (some superclass entities belong to no subclass)", "total", "disjoint", "overlapping and total"], 0, "Entities of no subclass have no table to live in."),
    ("h", 2, "s", "Using separate tables for S(k, a) and subclasses C1(k, b), C2(k, c), the full row of an entity of C1 is obtained by", ["joining S and C1 on k", "reading S only", "reading C1 only", "taking the union of C1 and C2"], 0, "Superclass attributes are in S and subclass attributes in C1."),
    ("h", 2, "s", "For the type-column method, which condition is required?", ["Subclasses are disjoint", "Subclasses overlap", "No superclass attributes", "Every entity has several types"], 0, "A single type value names one subclass."),
])
