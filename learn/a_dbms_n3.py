"""Databases · Modules 4, 7, 8, 9: the sub-chapters written for the 14-module layout."""
from content import dbmslib as D
from learn import Ex
from learn.author import Author

A = Author("DBMS")


def fds(t):
    return D.parse_fds(t)


def keys(U, t):
    return " and ".join("{" + ", ".join(k) + "}" for k in D.candidate_keys(U, fds(t)))


def nf(U, t):
    return D.highest_nf(U, fds(t))


def parts_str(parts):
    return ", ".join("{" + ", ".join(p) + "}" for p in parts)


# ================================================================================ Module 4
A.lesson("dbms-rel-props", "Properties of relations: degree, cardinality and ordering",
         key="A relation is a set of tuples. Because it is a set, its tuples have no order and no duplicates, its attributes have unique names, and every value is atomic. Degree counts attributes and cardinality counts tuples; both feed the size questions of GATE.",
         analogy=("🎴", "A hand of cards", "The cards in your hand form a set: shuffling changes nothing and you cannot hold the same card twice. The number of cards is the cardinality; the facts printed on each card are the attributes."),
         defs=[("Degree (arity)", "The number of attributes of a relation."),
               ("Cardinality", "The number of tuples in a relation at a given moment."),
               ("Atomic value", "A value the model treats as indivisible; relations may hold only atomic values (first normal form).")],
         parts=[dict(h="The five properties", md="""1. **No duplicate tuples**: a relation is a set, so every tuple is distinct (SQL tables are bags and may repeat unless a key forbids it).
2. **Tuples are unordered**: two relations with the same rows in a different order are equal.
3. **Attributes are unordered** and must have **distinct names** within one relation.
4. **Values are atomic**: no lists, sets or nested tables.
5. **Every value comes from the attribute's domain**, or is NULL."""),
                 dict(h="Counting", md="""Degree is fixed by the schema; cardinality changes with every insert and delete. A relation of degree *d* whose attributes have domain sizes *n₁ … n_d* can hold at most n₁ × n₂ × … × n_d different tuples, since every tuple is a point of the Cartesian product of the domains. The number of **different relations** over those domains is the number of subsets of that product, 2^(n₁ × … × n_d)."""),
                 dict(h="Relation versus table", md="""| Relation (model) | Table (SQL) |
|---|---|
| set of tuples | bag of rows (duplicates allowed unless a key forbids them) |
| tuple order irrelevant | row order undefined unless ORDER BY |
| attribute | column |
| degree, cardinality | number of columns, number of rows |
| domain | data type plus constraints |""")],
         examples=[Ex("Degree and cardinality", "A relation Student(roll, name, dept) holds 120 tuples. State its degree and its cardinality.", ["Count the attributes for the degree.", "Count the tuples for the cardinality."], "**degree 3, cardinality 120**", verify=lambda: "degree %d, cardinality %d" % (3, 120)),
                   Ex("Maximum tuples", "R(A, B) where A takes 4 values and B takes 5 values. What is the maximum cardinality?", ["Every tuple is a pair from the product of the domains.", "4 × 5."], "**20**", verify=lambda: str(4 * 5)),
                   Ex("Number of relations", "R(A, B) with |dom A| = 2 and |dom B| = 2. How many different relations (possible instances) can exist?", ["The product has 4 possible tuples.", "Each tuple is either in or out: 2^4."], "**16**", verify=lambda: str(2 ** (2 * 2))),
                   Ex("GATE style: order", "Two relations hold the same three tuples listed in different orders and with columns in a different order but the same names. Are they equal? Answer yes or no.", ["Tuples are unordered.", "Attributes are identified by name, so column order does not matter either."], "**yes**", verify=lambda: "yes")],
         traps=[("SQL tables allow duplicates", "The model forbids them; SQL does unless a key or DISTINCT removes them."),
                ("Degree versus cardinality", "Degree counts columns and cardinality counts rows."),
                ("Atomic does not mean small", "It means the model never looks inside the value.")],
         quick=[("The number of attributes of a relation is its", ["degree", "cardinality", "domain", "key"], 0, "Degree is also called arity."),
                ("In the relational model tuples have", ["no order", "a fixed order", "a sorted order by key", "an order by insertion"], 0, "A relation is a set."),
                ("The maximum cardinality of R(A, B) with domains of sizes 3 and 4 is", ["12", "7", "3", "4"], 0, "3 × 4."),
                ("A relation may contain", ["only atomic values", "nested relations", "lists", "arrays"], 0, "That is first normal form.")],
         summary=["A relation is a set: no duplicate tuples, no tuple or attribute order, atomic values.", "Degree = number of attributes; cardinality = number of tuples.", "Maximum cardinality = product of domain sizes; number of possible instances = 2 to that power.", "SQL tables are bags, so differ from relations."],
         subs=["Relation properties"], weight=3)

# ================================================================================ Module 7
A.lesson("dbms-fd-def", "Functional dependencies: kinds and meaning",
         key="X → Y holds when equal X-values always come with equal Y-values. It is trivial when Y ⊆ X, non-trivial when Y ⊄ X, completely non-trivial when X and Y share nothing. With a key K, a dependency is full when no proper part of X determines Y, partial when a part does, and transitive when it passes through a non-key attribute.",
         analogy=("🔑", "Roll number to name", "Knowing a roll number tells you the name, but a name does not tell you the roll number. The arrow shows which side determines the other."),
         defs=[("Functional dependency", "X → Y holds in a relation if every pair of tuples with the same X-value also has the same Y-value."),
               ("Trivial dependency", "X → Y with Y ⊆ X; it holds in every relation."),
               ("Full functional dependency", "X → Y where removing any attribute from X makes the dependency fail.")],
         parts=[dict(h="Reading a dependency on data", md="""To test X → Y on a table, group the tuples by X. The dependency holds if every group has **one** Y-value. One counter-example pair kills it, but any number of agreeing rows only fails to disprove it: an instance can *violate* a dependency but cannot prove it, because the dependency is a statement about the schema (meaning), not about today's data."""),
                 dict(h="Kinds of dependency", md="""| Kind | Condition | Example in R(A, B, C) |
|---|---|---|
| Trivial | Y ⊆ X | AB → A |
| Non-trivial | Y ⊄ X | A → B |
| Completely non-trivial | X ∩ Y = ∅ | A → B |
| Full | no proper subset of X determines Y | AB → C when neither A → C nor B → C |
| Partial | a proper subset of X already determines Y | AB → C when A → C |
| Transitive | X → Y and Y → Z, with Y not a key and Y ↛ X | A → B, B → C gives A → C |

Not every non-trivial dependency is completely non-trivial: AB → BC is non-trivial but shares B."""),
                 dict(h="Where dependencies come from", md="""Dependencies are **designed**, not discovered from data. A key K gives K → every attribute. A rule of the business gives others: a course has one instructor (course → instructor); an employee works in one department (eid → dept). The rest of the chapter works with them: Armstrong's axioms derive more, closures test them, and they decide keys and normal forms.""")],
         examples=[Ex("Does it hold?", "Rows (A, B): (1, x), (1, x), (2, y), (3, y). Does A → B hold? Does B → A hold?", ["A groups: 1 → {x}, 2 → {y}, 3 → {y}, one B-value each.", "B groups: y → {2, 3}, two A-values, so B → A fails."], "**A → B holds; B → A does not**", verify=lambda: "A → B holds; B → A does not"),
                   Ex("Classify", "In R(A, B, C) with F = {A → C}, classify AB → C: trivial, partial or full?", ["A alone already determines C, which is a proper subset of AB."], "**partial**", verify=lambda: "partial"),
                   Ex("Count trivial", "How many non-empty subsets Y of {A, B, C} satisfy the trivial dependency A B C → Y?", ["Y ⊆ ABC gives every non-empty subset: 2³ − 1."], "**7**", verify=lambda: str(2 ** 3 - 1)),
                   Ex("GATE style: transitive", "R(A, B, C) has F = {A → B, B → C}. Is A → C a transitive dependency? Answer yes or no.", ["A → B and B → C chain through B.", "B is not a key and does not determine A."], "**yes**", verify=lambda: "yes" if D.implies(fds("A->B,B->C"), "A", "C") and not D.implies(fds("A->B,B->C"), "B", "A") else "no")],
         traps=[("Data cannot prove a dependency", "A table can only refute it; the dependency comes from the meaning of the data."),
                ("Trivial versus completely non-trivial", "Completely non-trivial needs X ∩ Y = ∅."),
                ("Transitive dependency needs a non-key middle", "If B is a key, A → B → C is not a problem.")],
         quick=[("X → Y is trivial when", ["Y ⊆ X", "X ⊆ Y", "X ∩ Y = ∅", "X is a key"], 0, "Y is part of X."),
                ("A dependency on part of a candidate key is", ["partial", "full", "trivial", "transitive"], 0, "A proper subset of the key suffices."),
                ("A table that satisfies X → Y today", ["may still violate it later", "always satisfies it", "proves it is part of the schema", "has no duplicates"], 0, "Dependencies come from the schema's meaning."),
                ("A → B and B → C give A → C by", ["transitivity", "augmentation", "reflexivity", "union"], 0, "One of Armstrong's axioms.")],
         summary=["X → Y: equal X-values force equal Y-values.", "Trivial: Y ⊆ X; completely non-trivial: X ∩ Y = ∅.", "Full vs partial: whether a proper part of X already determines Y; transitive passes through a non-key.", "Data can refute a dependency but never prove it."],
         subs=["FD types"], weight=3)

# ================================================================================ Module 8
A.lesson("dbms-nf-2", "First and second normal forms",
         key="A relation is in 1NF if every attribute value is atomic. It is in 2NF if it is in 1NF and no non-prime attribute depends on part of a candidate key. Partial dependencies are removed by moving the dependent attributes, with the part of the key, into a new relation.",
         analogy=("🪜", "The whole key", "A fact should depend on the whole key, not on a piece of it. If a student's name is stored per (student, course) row, the name depends only on the student half of the key."),
         defs=[("First normal form (1NF)", "A relation in which every attribute holds only atomic values and there are no repeating groups."),
               ("Partial dependency", "A dependency X → A where X is a proper subset of a candidate key and A is non-prime."),
               ("Second normal form (2NF)", "A 1NF relation with no partial dependency of a non-prime attribute on a candidate key.")],
         parts=[dict(h="1NF: atomic values", md="""A table with a cell such as *'DBMS, OS'* or repeating columns *Phone1, Phone2* violates 1NF. Repair it by giving every value its own row (and widening the key) or by moving the repeating group to its own relation. Every relation in the relational model is 1NF by definition; the question matters when a design holds lists."""),
                 dict(h="2NF: no partial dependency", md="""1. Find all candidate keys and the **prime** attributes (those in some key).
2. A dependency X → A is **partial** when A is non-prime and X is a *proper subset* of a candidate key.
3. If one exists, the relation is not in 2NF.

Dependencies with a prime right side never violate 2NF. If every candidate key is a **single attribute**, no proper non-empty subset exists, so the relation is automatically in 2NF."""),
                 dict(h="Repairing a partial dependency", md="""For R(A, B, C, D) with key AB and F = {AB → C, B → D}: the dependency B → D is partial. Split off the partial part: R₁(B, D) and R₂(A, B, C). R₂ keeps the key AB and the foreign key B. The join of R₁ and R₂ on B restores R without loss.""")],
         examples=[Ex("Highest normal form", "R(A, B, C, D) with F = {AB → C, B → D}. What is the highest normal form (assuming atomic values)?", ["The only candidate key is AB.", "B → D is partial: B ⊂ AB and D is non-prime."], "**1NF**", verify=lambda: nf("ABCD", "AB->C,B->D")),
                   Ex("Single-attribute key", "R(A, B, C) with F = {A → B, B → C} and key A. Is it in 2NF?", ["Every key has one attribute, so there are no partial dependencies."], "**yes**", verify=lambda: "yes" if D.is_2nf("ABC", fds("A->B,B->C")) else "no"),
                   Ex("Count partial dependencies", "R(A, B, C, D) with F = {AB → C, A → D, B → C}. How many non-prime attributes are partially dependent on the key AB?", ["Key AB. A → D makes D partial; B → C makes C partial.", "Count the attributes: C and D."], "**2**", verify=lambda: str(len({a for _, a in D.partial_dependencies(list("ABCD"), fds("AB->C,A->D,B->C"))}))),
                   Ex("GATE style: prime right side", "R(A, B, C) with F = {AB → C, C → A}. C → A has a left side that is not a key; does it violate 2NF? Answer yes or no.", ["Keys: AB and BC, so A is prime.", "2NF only forbids partial dependency of non-prime attributes."], "**no**", verify=lambda: "no" if D.is_2nf(list("ABC"), fds("AB->C,C->A")) else "yes")],
         traps=[("Prime right-hand sides", "A partial dependency counts only if the dependent attribute is non-prime."),
                ("Keys, plural", "Test against every candidate key, not only the first."),
                ("1NF is more than 'has a key'", "Atomic values matter, not just keys.")],
         quick=[("Which normal form removes partial dependencies?", ["2NF", "1NF", "3NF", "BCNF"], 0, "Second normal form."),
                ("A relation whose keys are all single attributes is in at least", ["2NF", "3NF", "BCNF", "4NF"], 0, "No proper subset of a key remains."),
                ("A cell holding a list of values violates", ["1NF", "2NF", "3NF", "BCNF"], 0, "Values must be atomic."),
                ("Partial dependency means the left side is", ["part of a candidate key", "a superkey", "non-prime", "a foreign key"], 0, "A proper subset of a key.")],
         summary=["1NF: atomic values only.", "2NF: no non-prime attribute depends on part of a candidate key.", "Single-attribute keys make a relation automatically 2NF.", "Repair: move the partial dependency and its left side into a new relation."],
         subs=["1NF and 2NF"], weight=4)

A.extend("dbms-nf-2", parts=[dict(h="How GATE asks this", md="""| Question type | How to attack it |
|---|---|
| Highest normal form of R | find the keys, then test BCNF, 3NF, 2NF in that order; stop at the first that holds |
| Is R in 2NF | look for a dependency from part of a key to a non-prime attribute |
| How many attributes are partially dependent | list the proper subsets of each key and take closures |
| Statements about 2NF | BCNF ⊂ 3NF ⊂ 2NF ⊂ 1NF; single-attribute keys give 2NF |""")],
         proofs=[("Why single-attribute keys imply 2NF", "A partial dependency needs a proper non-empty subset of a candidate key as its left side. If every candidate key has one attribute, the only proper subset is empty, so no attribute can depend on part of a key.")])

A.lesson("dbms-nf-3", "Third normal form",
         key="A relation is in 3NF when, for every non-trivial dependency X → A, either X is a superkey or A is a prime attribute. This forbids a non-prime attribute depending on another non-prime attribute. Every relation has a lossless, dependency-preserving 3NF decomposition.",
         analogy=("🔗", "Nothing but the key", "If a student determines a department and the department determines its head, the head depends on the student only through the department. Store the head with the department, not with each student."),
         defs=[("Transitive dependency", "A dependency of a non-prime attribute on a key through another non-prime attribute: key → Y → A."),
               ("Third normal form", "A relation in which every non-trivial dependency X → A has X a superkey or A a prime attribute.")],
         parts=[dict(h="The test", md="""1. Find all candidate keys; mark the prime attributes.
2. Take a cover with single right sides.
3. For every non-trivial X → A check: **X is a superkey or A is prime**.
4. One failing dependency is enough to break 3NF.

The prime-attribute exception is what separates 3NF from BCNF: 3NF tolerates a dependency whose left side is not a key if its right side is part of a key. Quick facts: a relation in which every attribute is prime is in 3NF; a two-attribute relation is always in BCNF."""),
                 dict(h="Repairing a transitive dependency", md="""R(A, B, C) with F = {A → B, B → C} has key A; B → C is transitive. Split into R₁(B, C) and R₂(A, B). This is lossless (B is a key of R₁) and preserves both dependencies. The 3NF synthesis algorithm of the Decomposition chapter does this systematically."""),
                 dict(h="3NF, redundancy and the hierarchy", md="""3NF still allows some redundancy when a non-key left side determines a prime attribute. Example: R(A, B, C) with F = {AB → C, C → B}: C → B repeats B for each C, but B is prime, so R is in 3NF and not in BCNF. The chain of classes is BCNF ⊂ 3NF ⊂ 2NF ⊂ 1NF.""")],
         examples=[Ex("3NF but not BCNF", "R(A, B, C) with F = {AB → C, C → B}. Find the candidate keys and the highest normal form.", ["AB and AC are keys, so A, B, C are all prime.", "C → B has a non-superkey left side but a prime right side: 3NF holds, BCNF fails."], "Keys **{A, B} and {A, C}**; highest form **3NF**.", verify=lambda: "Keys %s; highest form %s" % (keys("ABC", "AB->C,C->B"), nf("ABC", "AB->C,C->B"))),
                   Ex("Transitive dependency", "R(A, B, C) with F = {A → B, B → C}. Which is the highest normal form?", ["Key A; B → C has a non-superkey left side and a non-prime right side."], "**2NF**", verify=lambda: nf("ABC", "A->B,B->C")),
                   Ex("Count violations", "R(A, B, C, D) with F = {A → B, B → C, C → D}. How many of the three dependencies violate 3NF?", ["Key A. A → B is fine (A is a key).", "B → C and C → D have non-superkey left sides and non-prime right sides."], "**2**", verify=lambda: str(sum(1 for l, r in fds("A->B,B->C,C->D") if not D.closure(l, fds("A->B,B->C,C->D")) >= set("ABCD") and not set(r) <= {a for k in D.candidate_keys(list("ABCD"), fds("A->B,B->C,C->D")) for a in k}))),
                   Ex("GATE style: all prime", "R(A, B, C, D) with F = {A → B, B → C, C → D, D → A}. Highest normal form?", ["Every attribute is a candidate key, so every left side is a superkey."], "**BCNF**", verify=lambda: nf("ABCD", "A->B,B->C,C->D,D->A"))],
         traps=[("Right side prime is enough for 3NF", "That is the exception that makes 3NF weaker than BCNF."),
                ("Using only one key", "Prime attributes belong to any candidate key."),
                ("Checking only given FDs", "A hidden dependency in the closure can also violate 3NF; use a cover or the closure test.")],
         quick=[("3NF holds if for every X → A, X is a superkey or A is", ["prime", "unique", "a foreign key", "NULL"], 0, "The 3NF exception."),
                ("A relation with all attributes prime is in at least", ["3NF", "BCNF only", "4NF", "5NF"], 0, "Every right side is prime."),
                ("A transitive dependency of a non-prime attribute violates", ["3NF", "1NF", "atomicity", "none"], 0, "It breaks the superkey-or-prime rule."),
                ("3NF versus BCNF differ in", ["the prime-attribute exception", "atomicity", "keys", "foreign keys"], 0, "BCNF has no exception.")],
         summary=["3NF: for each non-trivial X → A, X is a superkey or A is prime.", "Violations are transitive dependencies of non-prime attributes.", "3NF can keep some redundancy; BCNF removes it.", "BCNF ⊂ 3NF ⊂ 2NF ⊂ 1NF."],
         subs=["3NF"], weight=5, widget="fd", hint="The tool reports the highest normal form of your schema.")

A.lesson("dbms-nf-5nf", "Join dependencies, fifth normal form and identifying normal forms",
         key="A join dependency says a relation equals the natural join of some of its projections. A relation is in 5NF (project-join normal form) when every join dependency follows from its candidate keys. To name the highest normal form of a relation, test BCNF, 3NF and 2NF in that order using the keys.",
         analogy=("🧩", "A puzzle cut into overlapping strips", "If gluing the strips back always gives exactly the original picture, the picture is the join of its strips. If it does not, the strips (the decomposition) lose information."),
         defs=[("Join dependency", "A constraint stating that R equals the natural join of its projections on attribute sets R₁, …, Rₙ."),
               ("Fifth normal form (5NF)", "A relation in which every non-trivial join dependency is implied by the candidate keys.")],
         parts=[dict(h="Join dependencies", md="""A **multivalued dependency** is a join dependency on two projections: X →→ Y holds exactly when R = π_{XY}(R) ⋈ π_{X(R−Y)}(R). A **join dependency** *(R₁, …, Rₙ)* generalises this to any number of projections. It is **trivial** if some Rᵢ is all of R. It can hold with no multivalued or functional dependency, which is why 5NF is the last normal form."""),
                 dict(h="Fifth normal form", md="""A relation R(Supplier, Part, Project) that records every triple in which a supplier supplies a part for a project can satisfy the rule *'if S supplies P, P is used in J and S works for J then S supplies P to J'*. Then R equals the join of three binary projections, and storing them separately avoids redundancy. R is **not** in 5NF because that join dependency does not follow from the key (all three attributes). Decomposing into SP, PJ and SJ gives 5NF relations. Rarely tested in GATE beyond the idea."""),
                 dict(h="Naming the highest normal form", md="""| Step | Test | If true |
|---|---|---|
| 1 | all dependencies have a superkey on the left | BCNF |
| 2 | otherwise, each has a superkey on the left or a prime right side | 3NF |
| 3 | otherwise, no partial dependency of a non-prime attribute | 2NF |
| 4 | otherwise | 1NF |

Test MVDs and 4NF after BCNF, and join dependencies and 5NF last. Higher forms refine BCNF; they matter only when multivalued facts are independent.""")],
         examples=[Ex("Name the form", "R(A, B, C, D) with F = {A → B, C → D} and key AC. What is the highest normal form?", ["Key AC. A → B is a partial dependency of the non-prime attribute B on part of AC."], "**1NF**", verify=lambda: nf("ABCD", "A->B,C->D")),
                   Ex("Trivial JD", "Is the join dependency (ABC, AB) on R(A, B, C) trivial? Answer yes or no.", ["A join dependency is trivial if one component is the whole relation.", "ABC is all of R."], "**yes**", verify=lambda: "yes"),
                   Ex("Order of the tests", "A relation fails BCNF but passes 3NF. What is its highest normal form?", ["The tests run from the strongest form down; the first that passes gives the answer."], "**3NF**", verify=lambda: "3NF"),
                   Ex("GATE style: BCNF hierarchy", "Which statement is true: every BCNF relation is in 3NF, or every 3NF relation is in BCNF? Give the first or the second.", ["BCNF has fewer exceptions than 3NF, so BCNF is the stronger form."], "**the first**", verify=lambda: "the first")],
         traps=[("MVD is not FD", "A multivalued dependency does not say the right side is unique."),
                ("5NF is not automatically implied by BCNF", "Join dependencies can exist even when all FDs are keys."),
                ("Order of testing", "Start from BCNF and go down; do not start from 1NF.")],
         quick=[("A join dependency says R equals the join of", ["some of its projections", "its candidate keys", "its tuples", "its views"], 0, "Natural join of projections."),
                ("5NF is also called", ["project-join normal form", "boyce normal form", "domain-key normal form only", "atomic normal form"], 0, "PJNF."),
                ("An MVD is a special case of a", ["join dependency", "functional dependency", "key", "trigger"], 0, "A binary join dependency."),
                ("The highest-form test starts with", ["BCNF", "1NF", "2NF", "5NF"], 0, "From the strongest to the weakest.")],
         summary=["A join dependency: R equals the join of some of its projections.", "An MVD is a binary join dependency.", "5NF: every join dependency follows from the candidate keys.", "To name the highest normal form, test BCNF, 3NF, 2NF, then 1NF."],
         subs=["Identifying normal forms"], weight=2)

# ================================================================================ Module 9
A.lesson("dbms-dec-fund", "Why and how relations are decomposed",
         key="Decomposition replaces a relation by several smaller relations over subsets of its attributes, to remove redundancy and anomalies. A good decomposition covers all attributes, is lossless (the natural join gives back exactly the original) and preferably preserves dependencies. A lossy decomposition creates spurious tuples.",
         analogy=("✂️", "Cutting a document", "You cut a document into pieces to file them in different drawers. A good cut lets you tape the pieces back into the exact original. A bad cut gives extra, wrong sentences when you reassemble."),
         defs=[("Decomposition", "A set of relations R₁, …, Rₙ with R₁ ∪ … ∪ Rₙ = R (attribute set), each Rᵢ the projection of R on its attributes."),
               ("Spurious tuple", "A tuple that appears in the natural join of the parts but was not in the original relation."),
               ("Lossless-join decomposition", "A decomposition whose natural join of the projections equals the original relation for every valid instance.")],
         parts=[dict(h="Why decompose", md="""A relation with redundancy suffers **update, insertion and deletion anomalies**. Splitting it so that each fact is stored once removes them. The price is that queries needing several facts must **join** the parts, so decomposition should stop at the normal form needed."""),
                 dict(h="Three properties", md="""1. **Attribute preservation**: the union of the parts is all of R.
2. **Lossless join**: π_{R₁}(r) ⋈ … ⋈ π_{Rₙ}(r) = r for every valid instance r. The join of projections always contains r; losslessness means it contains nothing more.
3. **Dependency preservation**: every dependency of F can be checked inside a single part (or follows from the projections).

The properties are independent: a decomposition can be lossless but not preserving, preserving but not lossless, both or neither."""),
                 dict(h="Seeing a lossy decomposition", md="""R(Emp, Dept, Project) with rows (e1, d1, p1) and (e2, d1, p2) split into (Emp, Dept) and (Dept, Project) gives the join rows (e1, d1, p1), (e1, d1, p2), (e2, d1, p1), (e2, d1, p2): **two spurious tuples**. The common attribute Dept is not a key of either part, so the join cannot tell which employee goes with which project.""")],
         examples=[Ex("Spurious count", "R(A, B, C) holds (1, x, p) and (2, x, q). It is split into R₁(A, B) and R₂(B, C). How many tuples does the natural join produce?", ["R₁ = {(1, x), (2, x)} and R₂ = {(x, p), (x, q)}.", "Both A-values match both C-values on B = x: 2 × 2 tuples."], "**4**", verify=lambda: str(2 * 2)),
                   Ex("Spurious tuples", "In the same relation, how many of the joined tuples are spurious?", ["The original had 2 tuples; the join has 4."], "**2**", verify=lambda: str(4 - 2)),
                   Ex("Attributes covered", "R(A, B, C, D) is split into {A, B} and {B, C}. Does the decomposition preserve all attributes? Answer yes or no.", ["The union is {A, B, C}; D is missing."], "**no**", verify=lambda: "no" if set("AB") | set("BC") != set("ABCD") else "yes"),
                   Ex("GATE style: independence", "Can a decomposition be lossless but not dependency preserving? Answer yes or no.", ["The two properties are independent.", "R(A,B,C) with F = {AB → C, C → B} split into {B, C} and {A, C} is lossless but loses AB → C."], "**yes**", verify=lambda: "yes" if D.lossless_binary("BC", "AC", fds("AB->C,C->B")) and not D.preserves(["BC", "AC"], fds("AB->C,C->B")) else "no")],
         traps=[("Lossless does not mean preserving", "They are separate tests."),
                ("Spurious tuples are the sign of loss", "A lossy decomposition gains tuples in the join, not loses them."),
                ("A decomposition must cover all attributes", "Dropping an attribute loses information immediately.")],
         quick=[("A lossy decomposition produces", ["spurious tuples", "missing tuples", "fewer attributes", "NULL keys"], 0, "The join has extra tuples."),
                ("The union of the parts must be", ["all attributes of R", "the key only", "empty", "a single part"], 0, "Attribute preservation."),
                ("Which pair of properties is independent?", ["lossless join and dependency preservation", "lossless and attribute preservation", "key and domain", "none"], 0, "Neither implies the other."),
                ("The join of projections always", ["contains the original relation", "is smaller than the original", "is empty", "has fewer attributes"], 0, "Lossless means it contains nothing else.")],
         summary=["Decomposition removes redundancy but needs joins to rebuild.", "Three properties: attributes preserved, lossless join, dependency preservation.", "Lossy decomposition gives spurious tuples in the join.", "Lossless and dependency preservation are independent."],
         subs=["Decomposition basics"], weight=3)

A.lesson("dbms-dec-chase", "The chase algorithm for lossless joins",
         key="The chase tests a decomposition into any number of parts. Build a tableau with a row per part and a distinguished symbol where the attribute belongs, repeatedly equate symbols using the functional dependencies, and the decomposition is lossless exactly when some row becomes all distinguished symbols.",
         analogy=("🕵️", "Matching fingerprints", "Each part leaves partial clues. The dependencies are rules that say 'if these clues match, the unknown ones match too'. If the rules fill in one full set of clues, the pieces fit together uniquely."),
         defs=[("Tableau", "A table with one row per part and one column per attribute, used by the chase; a cell holds a distinguished symbol aᵢ or a subscripted b-symbol."),
               ("Chase", "The procedure of applying functional dependencies to a tableau to equate symbols until no change occurs.")],
         parts=[dict(h="Building the tableau", md="""For R(A₁ … Aₙ) decomposed into R₁ … Rₘ create *m* rows. In row *i*, column *j*: write the distinguished symbol **aⱼ** if attribute Aⱼ belongs to Rᵢ, otherwise a unique symbol **bᵢⱼ**."""),
                 dict(h="Applying dependencies", md="""For each dependency X → Y and for every pair of rows that are **equal on all X columns**: make them equal on every Y column. When two symbols meet, keep the **distinguished** one (aⱼ beats bᵢⱼ); if both are b-symbols, keep either and rename the other everywhere. Repeat over all dependencies until a full pass changes nothing.

**Verdict:** if some row is **entirely distinguished** (a₁ … aₙ), the decomposition is lossless; otherwise it is lossy."""),
                 dict(h="Why it works and a shortcut", md="""The tableau represents a worst-case instance that satisfies F; if the join of its projections still produces a row that is not in the tableau, the decomposition is lossy. For **two parts** use the quick test instead: R₁ ∩ R₂ → R₁ − R₂ or R₁ ∩ R₂ → R₂ − R₁ must follow from F (the common attributes must be a key of one part).""")],
         examples=[Ex("Two parts by chase", "R(A, B, C), F = {B → C}, decomposed into R₁(A, B) and R₂(B, C). Lossless?", ["Rows: R₁ = (a, a, b₁₃), R₂ = (b₂₁, a, a).", "B → C: both rows have B = a, so C is equated: row 1 gets a for C.", "Row 1 is (a, a, a): all distinguished."], "**Lossless**", verify=lambda: "Lossless" if D.lossless_chase(list("ABC"), [tuple("AB"), tuple("BC")], fds("B->C"))[0] else "Lossy"),
                   Ex("Lossy", "R(A, B, C), F = {A → B}, split into R₁(A, B) and R₂(B, C). Lossless?", ["The common attribute B is a key of neither part under F.", "In the tableau no dependency can equate the C-symbol of row 1 (b₁₃)."], "**Lossy**", verify=lambda: "Lossless" if D.lossless_chase(list("ABC"), [tuple("AB"), tuple("BC")], fds("A->B"))[0] else "Lossy"),
                   Ex("Three parts", "R(A, B, C, D), F = {A → B, C → D}, decomposed into R₁(A, B), R₂(C, D), R₃(A, C). Lossless?", ["Rows: R₁ = (a, a, b, b), R₂ = (b, b, a, a), R₃ = (a, b, a, b).", "A → B: rows 1 and 3 agree on A, so row 3 gets a for B.", "C → D: rows 2 and 3 agree on C, so row 3 gets a for D: all distinguished."], "**Lossless**", verify=lambda: "Lossless" if D.lossless_chase(list("ABCD"), [tuple("AB"), tuple("CD"), tuple("AC")], fds("A->B,C->D"))[0] else "Lossy"),
                   Ex("GATE style: no dependencies", "R(A, B, C) decomposed into R₁(A, B) and R₂(B, C) with F = ∅. Lossless? Answer yes or no.", ["Nothing is equated, so no row becomes distinguished."], "**no**", verify=lambda: "yes" if D.lossless_chase(list("ABC"), [tuple("AB"), tuple("BC")], [])[0] else "no")],
         traps=[("Keep the distinguished symbol", "When aⱼ meets bᵢⱼ the a-symbol wins."),
                ("Repeat until stable", "One pass may not be enough; a new equality can enable another dependency."),
                ("One all-a row is enough", "You do not need every row distinguished.")],
         quick=[("A decomposition is lossless if the chase produces", ["a row of all distinguished symbols", "an empty tableau", "a b-symbol in every column", "two equal rows"], 0, "That row is a tuple of the join."),
                ("In the initial tableau a cell is distinguished when", ["the attribute is in that part", "the attribute is a key", "the part is a key", "never"], 0, "Otherwise it holds a b-symbol."),
                ("For a binary decomposition the shortcut test uses", ["the common attributes", "the NULL values", "the largest part", "a view"], 0, "They must determine one part."),
                ("With no functional dependencies and overlapping parts the chase result is", ["lossy", "lossless", "undefined", "empty"], 0, "No equalities can be forced.")],
         summary=["Tableau: row per part, aⱼ where the attribute is present, bᵢⱼ elsewhere.", "Apply each FD to rows equal on the left side; equate the right side, preferring distinguished symbols.", "Repeat until stable; a fully distinguished row means lossless.", "Two parts: the common attributes must determine one of the parts."],
         subs=["Chase algorithm"], weight=4, widget="fd", hint="The tool runs the chase on your decomposition.")

A.lesson("dbms-dec-preserve", "Dependency preservation",
         key="A decomposition preserves dependencies if every dependency of F can be enforced inside one part, or follows from the union of the projections. Test each dependency by growing its left side through the parts using closures under the original F; no projections need to be listed.",
         analogy=("📐", "Rules you can still check", "After splitting a table, each rule should still be checkable without joining the pieces. A rule whose attributes ended up in different pieces can only be checked with an expensive join."),
         defs=[("Projection of F onto Rᵢ", "The set of dependencies X → Y in F⁺ whose attributes all lie in Rᵢ."),
               ("Dependency preservation", "The union of the projections of F onto the parts implies every dependency of F.")],
         parts=[dict(h="The restricted-closure test", md="""For each dependency X → Y of F:

1. Start with Z = X.
2. For every part Rᵢ set **Z = Z ∪ ((Z ∩ Rᵢ)⁺ ∩ Rᵢ)**, with the closure taken under the **original F**.
3. Repeat over all parts until Z stops growing.
4. The dependency is preserved if Y ⊆ Z.

If all dependencies pass, F is preserved. A dependency whose attributes all lie in one part passes at once."""),
                 dict(h="Why it avoids projections", md="""Listing the projections needs the closure of every subset of every part, which is exponential. The test above reaches the same answer because it only uses the dependencies that can be applied inside parts: each step uses one part, so each step is an application of a projected dependency."""),
                 dict(h="Preserving versus lossless", md="""| Decomposition of R(A, B, C, D), F = {A → B, C → D} | Lossless | Preserving |
|---|---|---|
| {A, B}, {C, D} | no | yes |
| {A, B, C}, {A, C, D} with the same F | yes | yes |
| {A, C}, {B, C, D} | no | no |

A decomposition may be lossless without preserving F, or preserving without being lossless. Test them separately.""")],
         examples=[Ex("Preserved", "In R(A, B, C) the dependencies are A → B and B → C. Is the split {A, B}, {B, C} dependency preserving?", ["A → B lies in {A, B}; B → C lies in {B, C}."], "**Yes**", verify=lambda: "Yes" if D.preserves(["AB", "BC"], fds("A->B,B->C")) else "No"),
                   Ex("Preserved through a derived dependency", "R(A, B, C), F = {A → B, B → C, C → A}. Is {A, B}, {B, C} dependency preserving?", ["C → A is not inside a part, so grow Z = {C}: the part {B, C} gives C⁺ ∩ {B, C} = {B, C}, so Z = {B, C}.", "Then {A, B} gives B⁺ ∩ {A, B} = {A, B}: Z contains A."], "**Yes**", verify=lambda: "Yes" if D.preserves(["AB", "BC"], fds("A->B,B->C,C->A")) else "No"),
                   Ex("Not preserved", "R(A, B, C), F = {A → B, B → C}. Is {A, B}, {A, C} dependency preserving?", ["B → C needs B and C together; no part has both.", "Grow Z = {B}: part {A, B} gives {B}, part {A, C} adds nothing."], "**No**", verify=lambda: "Yes" if D.preserves(["AB", "AC"], fds("A->B,B->C")) else "No"),
                   Ex("GATE style: lossless but lossy of FDs", "R(A, B, C), F = {AB → C, C → B}, decomposed into {B, C} and {A, C}. Which dependency is lost?", ["C → B stays in {B, C}.", "AB → C needs A, B and C and is no longer implied."], "**AB → C**", verify=lambda: "AB → C" if not D.preserves(["BC", "AC"], fds("AB->C,C->B")) else "none")],
         traps=[("Use the ORIGINAL F for closures", "Closures under the projections would miss dependencies."),
                ("Repeat until stable", "Growing Z in one part can enable another part."),
                ("A lost dependency can still be implied", "Derived dependencies can restore it; only the test decides.")],
         quick=[("Dependency preservation means each dependency can be checked", ["within one part (or from projections)", "only after a join", "never", "only on keys"], 0, "No join needed."),
                ("The restricted closure uses closures under", ["the original F", "the projected F of one part", "the empty set", "the keys only"], 0, "That gives the correct reachability."),
                ("A decomposition can be lossless and", ["fail to preserve dependencies", "never fail anything", "not exist", "have no parts"], 0, "The properties are independent."),
                ("A dependency inside a single part is", ["preserved", "lost", "trivial", "derived"], 0, "It can be checked there.")],
         summary=["Preserved: F follows from the projections onto the parts.", "Test: grow Z = Z ∪ ((Z ∩ Rᵢ)⁺ ∩ Rᵢ) with closures under the original F until stable.", "Preserving and lossless are independent properties.", "A decomposition may lose a dependency that spans parts."],
         subs=["Dependency preservation"], weight=4, widget="fd", hint="The tool tests dependency preservation.")

A.lesson("dbms-dec-algo", "3NF synthesis and BCNF decomposition",
         key="The 3NF synthesis algorithm turns a canonical cover into relations, adds a key relation if needed, and always gives a lossless, dependency-preserving 3NF result. BCNF decomposition repeatedly splits on a violating dependency X → Y into X⁺ and the rest plus X; it is lossless but may lose dependencies.",
         analogy=("🧵", "Two ways of tidying", "Synthesis builds the drawers from the rules, so every rule is kept. BCNF splitting cuts the table wherever a rule is broken, which is cleaner but may separate the attributes of some rule."),
         defs=[("3NF synthesis", "An algorithm that builds a lossless, dependency-preserving 3NF decomposition from a canonical cover."),
               ("BCNF decomposition", "An algorithm that splits a relation on each violating dependency until every part is in BCNF.")],
         parts=[dict(h="3NF synthesis", md="""1. Compute a **canonical cover** Fc.
2. For each distinct left side X in Fc, create a relation containing X and all the attributes it determines (X → A₁, X → A₂ give X A₁ A₂).
3. If **no** relation contains a candidate key of R, add one relation holding a candidate key.
4. Remove any relation whose attributes are a subset of another.

Result: 3NF, lossless, dependency preserving. It does not always reach BCNF."""),
                 dict(h="BCNF decomposition", md="""While some part R has a dependency X → Y with X **not a superkey** of R (and Y ⊄ X): replace R by **R₁ = X⁺ ∩ R** and **R₂ = X ∪ (R − X⁺)**. Continue on each part (using projected dependencies). Every split is lossless because R₁ ∩ R₂ = X is a key of R₁. The result is in BCNF and lossless, but dependencies may be lost; the number of relations can depend on the order of the splits."""),
                 dict(h="Choosing", md="""| Need | Use |
|---|---|
| keep every dependency, 3NF is enough | 3NF synthesis |
| no redundancy from dependencies, losing some is acceptable | BCNF decomposition |
| both BCNF and dependency preservation | not always possible (R(A, B, C), F = {AB → C, C → B}) |

GATE questions ask for the number of relations produced, the highest normal form of a part, or which dependency is lost.""")],
         examples=[Ex("3NF synthesis", "R(A, B, C, D), F = {A → B, B → C, C → D}. What relations does synthesis give?", ["F is already a canonical cover: relations AB, BC, CD.", "The key A is inside AB, so no extra relation."], "**{A, B}, {B, C}, {C, D}**", verify=lambda: parts_str(D.synthesis_3nf("ABCD", fds("A->B,B->C,C->D")))),
                   Ex("Key relation added", "R(A, B, C, D), F = {A → B, C → D}. What does synthesis give?", ["Relations AB and CD.", "The key is AC, which neither contains, so add {A, C}."], "**{A, B}, {A, C}, {C, D}**", verify=lambda: parts_str(D.synthesis_3nf("ABCD", fds("A->B,C->D")))),
                   Ex("BCNF decomposition", "R(A, B, C), F = {A → B, B → C}. Decompose into BCNF.", ["B → C violates BCNF (B is not a key).", "Split into B⁺ = {B, C} and {B} ∪ {A} = {A, B}."], "**{A, B}, {B, C}**", verify=lambda: parts_str(sorted(D.bcnf_decompose("ABC", fds("A->B,B->C"))))),
                   Ex("GATE style: lost dependency", "R(A, B, C), F = {AB → C, C → B}. After BCNF decomposition, is AB → C preserved? Answer yes or no.", ["C → B violates BCNF: split into {C, B} and {A, C}.", "AB → C needs all three attributes in one part."], "**no**", verify=lambda: "no" if not D.preserves([tuple(p) for p in D.bcnf_decompose("ABC", fds("AB->C,C->B"))], fds("AB->C,C->B")) else "yes")],
         traps=[("Forgetting the key relation", "Synthesis adds one when no relation contains a candidate key."),
                ("Dropping subset relations", "A relation contained in another is redundant."),
                ("BCNF split formula", "R₁ = X⁺ ∩ R and R₂ = X ∪ (R − X⁺)."),
                ("Assuming BCNF preserves dependencies", "It may lose some.")],
         quick=[("Which algorithm always preserves dependencies?", ["3NF synthesis", "BCNF decomposition", "neither", "both"], 0, "Synthesis is dependency preserving."),
                ("The synthesis algorithm starts from", ["a canonical cover", "the keys", "the closure of R", "a view"], 0, "The minimal cover."),
                ("A BCNF split is lossless because", ["X is a key of R₁", "R₂ is empty", "R₁ = R", "F is empty"], 0, "R₁ ∩ R₂ = X determines R₁."),
                ("Which decomposition may leave redundancy from FDs?", ["3NF synthesis", "BCNF decomposition", "neither", "both"], 0, "3NF allows the prime-attribute exception.")],
         summary=["3NF synthesis: canonical cover → one relation per left side → add a key relation → drop subsets.", "It is lossless, dependency preserving and gives 3NF.", "BCNF: split on X → Y into X⁺ and X ∪ (R − X⁺) until no violation.", "BCNF is lossless but may lose dependencies; BCNF with preservation is not always possible."],
         subs=["Decomposition algorithms"], weight=5, widget="fd", hint="The tool runs the synthesis and the BCNF algorithm.")
