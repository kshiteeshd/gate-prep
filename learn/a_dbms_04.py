"""Databases · Section 3 Design theory: Chapter 6 Functional Dependencies, Chapter 7 Normal Forms & Decomposition."""
import itertools

from content import dbmslib as D
from learn import Ex
from learn.author import Author

A = Author("DBMS")
A.section("Design theory")
A.chapter("Functional Dependencies")


def fds(t):
    return D.parse_fds(t)


def cl(x, t):
    return "{" + ", ".join(sorted(D.closure(x, fds(t)))) + "}"


def keys(U, t):
    return " and ".join("{" + ", ".join(k) + "}" for k in D.candidate_keys(U, fds(t)))


def nf(U, t):
    return D.highest_nf(U, fds(t))


def parts_str(parts):
    return ", ".join("{" + ", ".join(p) + "}" for p in parts)


# ------------------------------------------------------------------------------------------------ 6.1
A.lesson("dbms-fd-axioms", "Functional dependencies and Armstrong's axioms",
         key="A functional dependency X → Y says that two tuples that agree on X must agree on Y. It is a constraint of the schema, not a property of one instance. Armstrong's axioms (reflexivity, augmentation, transitivity) are sound and complete for deriving every implied dependency.",
         analogy=("🧬", "Fingerprint to person", "If a fingerprint determines a person, then whenever two records have the same fingerprint they must be about the same person. The rule says nothing about how many fingerprints a person has."),
         defs=[("Functional dependency X → Y", "A constraint stating that any two tuples with equal X-values have equal Y-values."),
               ("Trivial dependency", "A dependency X → Y with Y ⊆ X; it holds in every relation."),
               ("Closure F⁺ of F", "The set of all dependencies that can be derived from F by Armstrong's axioms."),
               ("Sound and complete axioms", "Sound: they derive only implied dependencies. Complete: they derive every implied dependency.")],
         parts=[dict(h="What an FD means", md="""X → Y holds in a relation r if for **every pair** of tuples t₁, t₂: t₁[X] = t₂[X] implies t₁[Y] = t₂[Y]. Facts about FDs:

- an FD is a statement about **all** legal instances; an instance can only **violate** it, never prove it;
- if X is a key, X → every attribute;
- X → Y does **not** imply Y → X;
- two tuples that differ on X say nothing about Y.

To test an FD on a given instance, look at every group of rows with equal X-values: Y must be constant in each group."""),
                 dict(h="Armstrong's axioms", md="""| Axiom | Statement |
|---|---|
| Reflexivity | if Y ⊆ X then X → Y |
| Augmentation | if X → Y then XZ → YZ |
| Transitivity | if X → Y and Y → Z then X → Z |

Useful derived rules: **union** (X → Y and X → Z give X → YZ), **decomposition** (X → YZ gives X → Y and X → Z) and **pseudo-transitivity** (X → Y and WY → Z give WX → Z). There is **no** rule that lets you split the left-hand side: AB → C does not give A → C."""),
                 dict(h="Counting dependencies", md="""For n attributes there are 2ⁿ subsets for each side; the number of **trivial** dependencies X → Y with Y ⊆ X is the number of pairs (X, Y) with Y ⊆ X, which is 3ⁿ. If A is a key of a relation with n attributes, the non-trivial dependencies with left-hand side exactly A and a right-hand side drawn from the other n − 1 attributes number 2ⁿ⁻¹ − 1 (non-empty subsets).""")],
         examples=[Ex("Does it hold?", "r = {(1,a,x), (1,a,y), (2,b,x), (3,b,x)} over (A, B, C). Does A → B hold? Does B → A?", ["A = 1 appears twice with B = a: constant. A = 2, 3 are single rows: A → B holds.", "B = b has A = 2 and A = 3: B → A fails."], "A → B **holds**; B → A **does not**.", verify=lambda: "A → B holds; B → A does not" if D.satisfies([(1, "a", "x"), (1, "a", "y"), (2, "b", "x"), (3, "b", "x")], "ABC", fds("A->B")) and not D.satisfies([(1, "a", "x"), (1, "a", "y"), (2, "b", "x"), (3, "b", "x")], "ABC", fds("B->A")) else "?"),
             Ex("Derivation", "Given A → B and B → C, derive A → C and also AD → CD.", ["Transitivity on A → B, B → C gives A → C.", "Augmentation of A → C by D gives AD → CD."], "**A → C** by transitivity and **AD → CD** by augmentation.", verify=lambda: "A → C by transitivity and AD → CD by augmentation" if D.implies(fds("A->B, B->C"), "A", "C") and D.implies(fds("A->B, B->C"), "AD", "CD") else "?"),
             Ex("Trivial dependencies", "How many trivial dependencies X → Y (with X and Y non-empty, Y ⊆ X) exist over attributes {A, B}?", ["List by X: X = {A}: Y = {A}; X = {B}: Y = {B}; X = {A, B}: Y = {A}, {B}, {A, B}."], "**5**", verify=lambda: str(sum(1 for r in (1, 2) for X in itertools.combinations("AB", r) for q in (1, 2) for Y in itertools.combinations(X, q)))),
             Ex("GATE style: which does NOT follow", "From F = {AB → C, C → D}, which does not follow: AB → D, A → C, ABE → CD?", ["AB → D follows by transitivity.", "ABE → CD follows by augmentation and decomposition.", "A → C does not: the closure of A under F is just {A}."], "**A → C**", verify=lambda: "A → C" if D.implies(fds("AB->C, C->D"), "AB", "D") and D.implies(fds("AB->C, C->D"), "ABE", "CD") and not D.implies(fds("AB->C, C->D"), "A", "C") else "?")],
         traps=[("An instance proves an FD", "It cannot: it can only be consistent with it or violate it."),
                ("Splitting the left side", "AB → C does not give A → C or B → C."),
                ("Converse", "X → Y does not give Y → X."),
                ("Trivial FDs", "They hold in every relation and add no information.")],
         quick=[("A → B and B → C together imply", ["C → A", "A → C", "B → A", "AC → B"], 1, "Transitivity."),
                ("AB → C implies", ["A → C", "B → C", "neither A → C nor B → C in general", "C → AB"], 2, "The left side cannot be split."),
                ("Armstrong's axioms are", ["sound only", "complete only", "sound and complete", "neither"], 2, "They derive exactly F⁺.")],
         summary=["X → Y: equal X-values force equal Y-values, in every legal instance.", "Axioms: reflexivity, augmentation, transitivity; sound and complete.", "Derived: union, decomposition, pseudo-transitivity; the left side cannot be split.", "An instance can violate an FD but not establish it."],
         subs=["Armstrong's axioms"], weight=3)

# ------------------------------------------------------------------------------------------------ 6.2
A.lesson("dbms-fd-closure", "Attribute closure",
         key="The closure X⁺ of an attribute set X is the set of all attributes functionally determined by X. Compute it by starting with X and repeatedly adding the right-hand side of any dependency whose left-hand side is already inside. X → Y follows from F exactly when Y ⊆ X⁺.",
         analogy=("🌊", "A rising tide", "Start with the attributes you know. Every dependency whose inputs are all known adds its outputs. Keep going until nothing new appears."),
         defs=[("Attribute closure X⁺", "The set of all attributes A such that X → A is implied by the given dependencies.")],
         parts=[dict(h="The algorithm", md="""1. Set result = X.
2. Find a dependency L → R with L ⊆ result and R ⊄ result; add R.
3. Repeat until no dependency adds anything.

Three consequences: X → Y is implied iff **Y ⊆ X⁺**; X is a **superkey** iff X⁺ contains all attributes; two sets of dependencies F and G are **equivalent** iff each dependency of G follows from F and vice versa. Closure also gives a quick test of a single FD without computing the whole F⁺."""),
                 dict(h="Worked example", md="""R(A, B, C, D, E) with F = {A → B, BC → D, D → E, E → A}. Compute **(AC)⁺**: start {A, C}; A → B adds B: {A, B, C}; BC → D adds D: {A, B, C, D}; D → E adds E: {A, B, C, D, E}. So AC is a superkey. Compute **(BC)⁺**: {B, C}; BC → D adds D; D → E adds E; E → A adds A: all five attributes, so BC is also a superkey."""),
                 dict(h="Closure and equivalence", md="""To test whether F covers a dependency X → Y compute X⁺ under F. To test whether F and G are equivalent, check every dependency of G against F and every dependency of F against G; the order of dependencies does not matter, and the closure is the **same for any order of application** because attributes only ever get added.""")],
         examples=[Ex("A closure", "R(A,B,C,D,E), F = {A → B, BC → D, D → E, E → A}. Compute (AC)⁺.", ["Start {A, C}. A → B: add B. BC → D: add D. D → E: add E."], "**{A, B, C, D, E}**", verify=lambda: cl("AC", "A->B, BC->D, D->E, E->A")),
             Ex("Does it follow?", "Does F = {A → B, B → C, CD → E} imply AD → E?", ["(AD)⁺: start {A, D}; A → B adds B; B → C adds C; CD → E adds E.", "E is in the closure."], "**Yes**", verify=lambda: "Yes" if D.implies(fds("A->B, B->C, CD->E"), "AD", "E") else "No"),
             Ex("Size of a closure", "R(A,B,C,D,E,F) with F = {A → BC, C → D, E → F}. How many attributes are in (AE)⁺?", ["A → BC adds B and C; C → D adds D; E → F adds F.", "The closure is all six attributes."], "**6**", verify=lambda: str(len(D.closure("AE", fds("A->BC, C->D, E->F"))))),
             Ex("GATE style: equivalence", "F = {A → B, B → C} and G = {A → B, A → C, B → C}. Are F and G equivalent?", ["F implies A → C by transitivity, so F covers G.", "G contains A → B and B → C, so G covers F."], "**Yes**", verify=lambda: "Yes" if D.fd_equivalent(fds("A->B, B->C"), fds("A->B, A->C, B->C")) else "No")],
         traps=[("Stopping after one pass", "Keep looping until no dependency adds anything."),
                ("Using a dependency too early", "Its whole left side must already be in the result."),
                ("Closure of the wrong set", "X⁺ always contains X."),
                ("Superkey needs all attributes", "A closure that misses one attribute is not a superkey.")],
         quick=[("X → Y follows from F iff", ["X ⊆ Y⁺", "Y ⊆ X⁺", "X⁺ = Y⁺", "Y → X"], 1, "The closure test."),
                ("X is a superkey iff X⁺", ["is empty", "equals X", "contains all attributes", "contains a key"], 2, "It determines everything."),
                ("The order in which dependencies are applied", ["changes the closure", "does not change the closure", "must be left to right", "must be sorted"], 1, "Attributes are only ever added.")],
         summary=["X⁺: start with X, add R for every L → R with L ⊆ result, repeat until stable.", "X → Y is implied iff Y ⊆ X⁺.", "X is a superkey iff X⁺ is all attributes.", "F and G are equivalent iff each covers the other."],
         subs=["Attribute closure"], weight=5, widget="fd", hint="Type attributes and dependencies; the tool shows the closure steps.")

# ------------------------------------------------------------------------------------------------ 6.3
A.lesson("dbms-fd-keys", "Finding candidate keys",
         key="Attributes that appear on no right-hand side must be in every key; attributes that appear only on right-hand sides are in no key. Start from the forced attributes, test their closure, and add further attributes only if it falls short. A relation may have several candidate keys.",
         analogy=("🔑", "Which clues are unavoidable?", "An attribute nothing else can determine has to be in the key: no other clue could ever reveal it. An attribute that others always determine can be left out."),
         defs=[("Essential attribute", "An attribute that belongs to every candidate key; it never appears on the right-hand side of a dependency of a minimal cover."),
               ("Prime and non-prime attribute", "An attribute is prime if it belongs to some candidate key, and non-prime otherwise.")],
         parts=[dict(h="Method", md="""1. **Left-only attributes** (appear on the left of some FD but on no right side) and attributes in **no** FD must be in every key. Call this set E.
2. **Right-only attributes** (appear on right sides but never on left) are in **no** key.
3. Compute E⁺. If it is all attributes, E is the **only** candidate key.
4. Otherwise add other attributes to E, one at a time, then in pairs, computing closures; keep only minimal sets that determine everything.

Always check for **several keys**: a cycle such as A → B, B → A gives both A and B as keys."""),
                 dict(h="Worked examples", md="""R(A, B, C, D), F = {A → B, B → C, C → D}: A is on no right side, so A is in every key; A⁺ = ABCD, so **{A}** is the only key.

R(A, B, C, D), F = {AB → C, C → D, D → A}: B is on no right side, so every key contains B. B⁺ = B. Try AB: closure ABCD ✓. Try CB: C → D → A gives ABCD ✓. Try DB: D → A → AB → C ✓. Keys: **{AB}, {BC}, {BD}**; prime attributes are A, B, C, D."""),
                 dict(h="How many keys", md="""If every attribute appears in a cyclic dependency chain such as A → B, B → C, C → A then every single attribute is a key (3 keys). With n symmetric attributes you can get C(n, ⌊n/2⌋) keys at most, the largest antichain of subsets, which is why 'how many candidate keys can a relation with n attributes have' is a known GATE question.""")],
         examples=[Ex("A single key", "R(A,B,C,D), F = {A → B, B → C, C → D}. Find all candidate keys.", ["A is on no right-hand side, so it is in every key.", "A⁺ = {A, B, C, D}."], "**{A}**", verify=lambda: keys("ABCD", "A->B, B->C, C->D")),
             Ex("Several keys", "R(A,B,C,D), F = {AB → C, C → D, D → A}. Find all candidate keys.", ["B is in every key. AB, BC and BD each determine all attributes.", "None of them is a superset of another."], "**{A, B} and {B, C} and {B, D}**", verify=lambda: keys("ABCD", "AB->C, C->D, D->A")),
             Ex("Prime attributes", "For R(A,B,C,D,E) with F = {A → B, B → C, C → A, D → E}, how many prime attributes are there?", ["D is on no right side beside E, which is determined by D; D is in every key, and A, B, C form a cycle.", "Keys: {A, D}, {B, D}, {C, D}. The prime attributes are A, B, C, D."], "**4**", verify=lambda: str(len(D.prime_attrs("ABCDE", fds("A->B, B->C, C->A, D->E"))))),
             Ex("GATE style: the number of keys", "R(A,B,C,D) with F = {A → B, B → C, C → D, D → A}. How many candidate keys?", ["The four attributes form a cycle: each one determines all others.", "Each single attribute is a minimal key."], "**4**", verify=lambda: str(len(D.candidate_keys("ABCD", fds("A->B, B->C, C->D, D->A")))))],
         traps=[("Assuming one key", "A cycle of dependencies gives several candidate keys."),
                ("Minimality", "A superkey that contains a smaller key is not a candidate key."),
                ("Attributes in no FD", "They must be in every key."),
                ("Prime means any key", "An attribute in an alternate key is prime.")],
         quick=[("An attribute that appears on no right-hand side is", ["in no key", "in every key", "non-prime", "redundant"], 1, "Nothing determines it."),
                ("An attribute that appears only on right-hand sides is", ["in every key", "in no candidate key", "prime", "essential"], 1, "Others determine it."),
                ("For A → B, B → C, C → A the number of candidate keys is", ["1", "2", "3", "0"], 2, "Each attribute is a key.")],
         summary=["Attributes on no right side are in every key; attributes only on right sides are in none.", "Compute E⁺; add attributes only if needed, keeping sets minimal.", "Cycles of dependencies give several candidate keys.", "Prime attributes are those in any candidate key."],
         subs=["Candidate keys"], weight=5, widget="fd", hint="The tool lists all candidate keys of a schema.")

# ------------------------------------------------------------------------------------------------ 6.4
A.lesson("dbms-fd-cover", "Canonical (minimal) cover",
         key="A canonical cover is an equivalent set of dependencies with single-attribute right sides, no extraneous attribute on any left side, and no redundant dependency. Compute it in three steps, always in that order, and note that it may not be unique.",
         analogy=("✂️", "Trimming a recipe", "First write every instruction as a single step, then remove ingredients that the step does not really need, then delete steps that the other steps already imply."),
         defs=[("Canonical (minimal) cover", "A set of dependencies equivalent to F in which every right side is a single attribute, no left side has an extraneous attribute and no dependency is redundant."),
               ("Extraneous attribute", "An attribute of a left side that can be removed without changing the closure of the dependency set.")],
         parts=[dict(h="Three steps", md="""1. **Single right sides:** replace X → YZ by X → Y and X → Z.
2. **Remove extraneous left attributes:** for X → A with X = AX′ … test each attribute B of X: if A ∈ (X − B)⁺ under the **current** F, then B is extraneous and can be dropped.
3. **Remove redundant dependencies:** drop X → A if A ∈ X⁺ computed with the other dependencies.

Do the steps in this order: removing redundant dependencies first can leave extraneous attributes undetected."""),
                 dict(h="Worked example", md="""Take the set F = {A → BC, B → C, A → B, AB → C}. Step 1: A → B, A → C, B → C, A → B (duplicate), AB → C. Step 2: in AB → C, is B extraneous? A⁺ ∋ C, so yes: AB → C becomes A → C. Now F = {A → B, A → C, B → C}. Step 3: A → C is redundant (A → B, B → C give it). Canonical cover: **{A → B, B → C}**."""),
                 dict(h="Uniqueness and use", md="""A canonical cover is **not unique**: different orders can leave different covers, all equivalent and possibly of different size. The number of dependencies, or of attributes, can therefore differ between two valid covers. The cover is the input of the **3NF synthesis algorithm** (lesson 7.5), and testing equivalence needs no cover at all: use closure.""")],
         examples=[Ex("Minimal cover", "F = {A → BC, B → C, A → B, AB → C}. Find a canonical cover.", ["Single right sides: A → B, A → C, B → C, AB → C.", "AB → C: A⁺ already contains C, so B is extraneous; it becomes A → C.", "A → C follows from A → B and B → C, so it is redundant."], "**{A → B, B → C}**", verify=lambda: D.fdstr(D.minimal_cover(fds("A->BC, B->C, A->B, AB->C"))).replace("→", "→") and "{" + ", ".join("%s → %s" % ("".join(l), "".join(r)) for l, r in D.minimal_cover(fds("A->BC, B->C, A->B, AB->C"))) + "}"),
             Ex("Redundant dependency", "In F = {A → B, B → C, A → C} which dependency is redundant?", ["Remove A → C: the other two give A⁺ = {A, B, C}, so A → C still follows."], "**A → C**", verify=lambda: "A → C" if D.implies(fds("A->B, B->C"), "A", "C") else "?"),
             Ex("Extraneous attribute", "F = {A → B, AB → C}. Which attribute of AB → C is extraneous?", ["Under F, A⁺ = {A, B, C}, so A alone determines C.", "B is extraneous."], "**B**", verify=lambda: "B" if "C" in D.closure("A", fds("A->B, AB->C")) else "A"),
             Ex("GATE style: size of a cover", "How many dependencies are in the canonical cover of F = {A → B, B → A, B → C, A → C, C → A}?", ["A and B determine each other and C determines A, so A, B, C are all equivalent in a cycle.", "A minimal cover can be the three-dependency cycle A → B, B → C, C → A (any minimal cover has three)."], "**3**", verify=lambda: str(len(D.minimal_cover(fds("A->B, B->A, B->C, A->C, C->A")))))],
         traps=[("Order of the steps", "Remove extraneous attributes before redundant dependencies."),
                ("Testing with the wrong set", "Test an extraneous attribute with the full current F, a redundant FD with the others."),
                ("Uniqueness", "A canonical cover need not be unique."),
                ("Single right sides", "Split X → YZ first; the cover has single attributes on the right.")],
         quick=[("Step 1 of the minimal cover splits", ["left sides", "right sides", "keys", "attributes of the closure"], 1, "Single right sides."),
                ("An attribute B of X → A is extraneous if", ["A ∈ (X − B)⁺", "B ∈ A⁺", "B is a key", "X → B"], 0, "The rest still determines A."),
                ("A canonical cover is", ["unique", "not necessarily unique", "always smaller than F", "always a key"], 1, "Order can change it.")],
         summary=["Canonical cover: single right sides, no extraneous left attribute, no redundant dependency.", "Order: split right sides, remove extraneous attributes, remove redundant dependencies.", "Extraneous B in X → A: A ∈ (X − B)⁺. Redundant X → A: A ∈ X⁺ without it.", "The cover is not unique and feeds the 3NF synthesis."],
         subs=["Canonical cover & equivalence"], weight=4)

# ================================================================================================= Chapter 7
A.chapter("Normal Forms & Decomposition")

# ------------------------------------------------------------------------------------------------ 7.1
A.lesson("dbms-nf-anomalies", "Redundancy, anomalies and first normal form",
         key="Storing facts about several things in one table repeats data and causes insertion, update and deletion anomalies. Decomposing the table so each fact is stored once removes them. First normal form only demands atomic values; the higher normal forms are conditions on dependencies.",
         analogy=("📦", "One box per kind of thing", "If socks and books share a box, moving the books means digging through the socks. Normalisation gives each kind of thing its own box."),
         defs=[("Update anomaly", "A change to one fact must be repeated in many rows, and missing a row leaves the data inconsistent."),
               ("Insertion anomaly", "A fact cannot be recorded without also recording an unrelated fact."),
               ("Deletion anomaly", "Removing one fact unintentionally removes another fact stored in the same row."),
               ("First normal form (1NF)", "A relation in which every attribute holds a single atomic value.")],
         parts=[dict(h="Where anomalies come from", md="""Consider Emp(eid, name, dno, dname) where dno → dname. Every employee of department 5 repeats the department name.

- **Update:** renaming department 5 means changing every one of its employee rows.
- **Insertion:** a new department with no employees cannot be stored (eid would have to be NULL).
- **Deletion:** removing the last employee of department 5 erases the fact that the department exists and its name.

The cause is a dependency whose left side is **not a key** (dno → dname); the fix is to put dno and dname into their own table."""),
                 dict(h="First normal form", md="""1NF forbids lists, sets and nested tables in a column. Phone numbers stored as '111, 222' break it; the fix is one row per phone, or a separate table Phone(eid, phone). Every relation of the relational model is in 1NF by definition; the practical question is whether a column hides repeated values.

1NF alone does **not** prevent redundancy: the example above is in 1NF yet has all three anomalies."""),
                 dict(h="The ladder of normal forms", md="""1NF ⊃ 2NF ⊃ 3NF ⊃ BCNF ⊃ 4NF: each form is stricter than the one before.

| Form | Forbids |
|---|---|
| 1NF | non-atomic values |
| 2NF | a non-prime attribute depending on part of a key |
| 3NF | a non-prime attribute depending on another non-prime attribute |
| BCNF | any dependency whose left side is not a superkey |
| 4NF | a non-trivial multivalued dependency whose left side is not a superkey |""")],
         examples=[Ex("Counting repeats", "Emp(eid, name, dno, dname) holds 60 employees in 4 departments. How many times is a department name stored in total, and how many times would it be stored if departments had their own table?", ["Each employee row stores one department name: 60 copies.", "A Dept table stores each name once: 4."], "**60** versus **4**.", verify=lambda: "%d versus %d" % (60, 4)),
             Ex("Which anomaly", "A new department cannot be added until it has an employee. Which anomaly is this? Answer insertion, update or deletion.", ["A fact (the department) cannot be stored without an unrelated fact (an employee)."], "**insertion**", verify=lambda: "insertion"),
             Ex("Atomic or not", "Student(id, courses) stores 'DB, OS' in one column. How many rows does the 1NF version Takes(id, course) need for a student with 3 courses?", ["One row per value."], "**3**", verify=lambda: "3"),
             Ex("GATE style: highest normal form", "R(A,B,C) with F = {A → B, B → C}. In which highest normal form is R?", ["The key is A. B → C has a non-key left side and a non-prime right side, which violates 3NF.", "No attribute depends on part of a key, so 2NF holds."], "**2NF**", verify=lambda: nf("ABC", "A->B, B->C"))],
         traps=[("1NF solves redundancy", "It only guarantees atomic values."),
                ("Anomaly names", "Insertion: cannot store a fact; deletion: lose another fact; update: inconsistent copies."),
                ("Normal forms are cumulative", "A 3NF relation is automatically in 2NF and 1NF."),
                ("Normalising always helps", "More tables mean more joins; the benefit is consistency.")],
         quick=[("Which problem comes from storing dname with every employee?", ["Update anomaly", "Atomicity violation", "Missing key", "Unsafe query"], 0, "Copies get out of step."),
                ("First normal form requires", ["no partial dependencies", "atomic attribute values", "no transitive dependencies", "BCNF"], 1, "Only atomicity."),
                ("The cause of most anomalies is a dependency whose left side", ["is a key", "is not a key", "is trivial", "is a foreign key"], 1, "Redundancy.")],
         summary=["Redundancy causes update, insertion and deletion anomalies.", "1NF = atomic values; it does not remove redundancy.", "Cause: a dependency whose left side is not a key; cure: decompose.", "Ladder: 1NF ⊃ 2NF ⊃ 3NF ⊃ BCNF ⊃ 4NF."],
         subs=["Anomalies & 1NF"], weight=2)

# ------------------------------------------------------------------------------------------------ 7.2
A.lesson("dbms-nf-23", "Second and third normal form",
         key="2NF forbids a non-prime attribute depending on part of a candidate key. 3NF also forbids a non-prime attribute depending on another non-prime attribute: for every dependency X → A either X is a superkey or A is prime. Find the candidate keys first, then test every dependency.",
         analogy=("🪜", "Depend on the whole key and nothing but the key", "An attribute should be determined by the whole key (not part of it) and by the key alone (not through some other attribute). 'So help me Codd.'"),
         defs=[("Partial dependency", "A dependency X → A where X is a proper subset of a candidate key and A is non-prime."),
               ("Transitive dependency", "A dependency of a non-prime attribute on a key through another non-prime attribute: key → Y → A with Y not a superkey."),
               ("Third normal form", "A relation in which every non-trivial dependency X → A has X a superkey or A a prime attribute.")],
         parts=[dict(h="Testing 2NF", md="""1. Find all candidate keys and the prime attributes.
2. For each dependency X → A with A **non-prime** and X a **proper subset of some candidate key**: that is a partial dependency and violates 2NF.

If every candidate key has a **single attribute**, no proper non-empty subset exists, so the relation is automatically in 2NF. Dependencies with a prime right-hand side never violate 2NF."""),
                 dict(h="Testing 3NF", md="""For every non-trivial dependency X → A (use a cover with single right sides) check: **X is a superkey, or A is prime**. If neither holds, 3NF is violated. Two quick facts:

- every relation in which all attributes are prime is in 3NF;
- a relation with only two attributes is always in BCNF, hence in 3NF.

The alternative definition: 3NF forbids non-prime attributes that are **transitively** dependent on a key."""),
                 dict(h="Worked example", md="""R(A, B, C, D) with F = {AB → C, B → D}. The only key is AB (A and B are on no right side; (AB)⁺ = ABCD). B → D has a left side that is a proper subset of the key and D is non-prime: **partial dependency, not 2NF**, so the relation is in **1NF**. Decompose: R₁(B, D) and R₂(A, B, C).""")],
         examples=[Ex("Highest normal form", "R(A,B,C,D), F = {AB → C, B → D}. Find the highest normal form.", ["The key is AB.", "B → D is a partial dependency (D is non-prime)."], "**1NF**", verify=lambda: nf("ABCD", "AB->C, B->D")),
             Ex("3NF but not BCNF", "R(A,B,C), F = {AB → C, C → B}. Find the candidate keys and the highest normal form.", ["Keys: AB and AC.", "C → B: C is not a superkey, but B is prime (in key AB), so 3NF holds; BCNF fails."], "Keys **{A, B} and {A, C}**; highest form **3NF**.", verify=lambda: "Keys %s; highest form %s" % (keys("ABC", "AB->C, C->B"), nf("ABC", "AB->C, C->B"))),
             Ex("Transitive dependency", "R(A,B,C), F = {A → B, B → C}. Which normal form?", ["Key A. B → C: B is not a superkey and C is non-prime."], "**2NF**", verify=lambda: nf("ABC", "A->B, B->C")),
             Ex("GATE style: all prime", "R(A,B,C,D), F = {A → B, B → C, C → D, D → A}. Which normal form?", ["Every attribute is a key, hence every left side is a superkey: BCNF."], "**BCNF**", verify=lambda: nf("ABCD", "A->B, B->C, C->D, D->A"))],
         traps=[("Partial dependency on a prime attribute", "2NF is violated only when the right side is non-prime."),
                ("3NF test", "Right side prime is an alternative to left side a superkey."),
                ("Only one key tested", "Prime attributes belong to ANY candidate key."),
                ("Single-attribute keys", "Then the relation is automatically in 2NF.")],
         quick=[("A partial dependency has a left side that is", ["a superkey", "a proper subset of a candidate key", "a non-prime attribute", "empty"], 1, "Part of a key."),
                ("3NF holds if for every X → A, X is a superkey or A is", ["a key", "prime", "trivial", "unique"], 1, "The 3NF exception."),
                ("If all candidate keys are single attributes, the relation is in at least", ["2NF", "3NF", "BCNF", "4NF"], 0, "No partial dependencies exist.")],
         summary=["2NF: no non-prime attribute depends on part of a candidate key.", "3NF: for each X → A, X is a superkey or A is prime.", "Find all candidate keys before testing; prime means in any key.", "Single-attribute keys imply 2NF; all-prime relations are in 3NF."],
         subs=["2NF and 3NF"], weight=5, widget="fd", hint="The tool reports the highest normal form of your schema.")

# ------------------------------------------------------------------------------------------------ 7.3
A.lesson("dbms-nf-bcnf", "Boyce–Codd normal form",
         key="A relation is in BCNF if the left side of every non-trivial dependency is a superkey. BCNF is stricter than 3NF and removes all redundancy that functional dependencies can cause, but a BCNF decomposition cannot always preserve every dependency.",
         analogy=("⚖️", "No exceptions", "3NF allows an exception: a dependency whose determinant is not a key may stay if the result is prime. BCNF takes the exception away."),
         defs=[("Boyce–Codd normal form", "A relation in which every non-trivial dependency X → Y has X as a superkey.")],
         parts=[dict(h="Testing BCNF", md="""For every non-trivial dependency X → Y that holds in R (derived from F), check that X is a superkey, i.e. X⁺ contains all attributes. It is enough to check the dependencies **given in F** against the relation itself; for a **sub-relation** (after decomposition) you must check the dependencies **projected** onto it, which may include derived ones.

Hierarchy: BCNF ⊂ 3NF. A relation in 3NF but not BCNF always has overlapping candidate keys, as in R(A, B, C) with AB → C and C → B."""),
                 dict(h="BCNF decomposition algorithm", md="""While some relation R has a violating dependency X → Y (X not a superkey): replace R by **R₁ = X ∪ Y** and **R₂ = R − (Y − X)**. The decomposition is **always lossless** because the common attributes X determine R₁. Continue with the parts. The result is in BCNF but may **lose dependencies**. The result can depend on the order of the violating dependencies chosen."""),
                 dict(h="BCNF versus 3NF", md="""| | 3NF (synthesis) | BCNF (decomposition) |
|---|---|---|
| lossless join | yes | yes |
| dependency preserving | yes | not always |
| redundancy from FDs | possible | none |

Typical case: the classic R(Student, Course, Teacher) with Teacher → Course and (Student, Course) → Teacher is 3NF but not BCNF; any BCNF decomposition loses (Student, Course) → Teacher.""")],
         examples=[Ex("Is it in BCNF?", "R(A,B,C), F = {A → B, B → C}. Highest normal form?", ["A is the key. B → C violates BCNF because B is not a superkey."], "**2NF**, so not BCNF", verify=lambda: "%s, so not BCNF" % nf("ABC", "A->B, B->C")),
             Ex("A BCNF relation", "R(A,B,C), F = {A → B, A → C}. Is R in BCNF?", ["A⁺ = ABC, so A is a superkey and it is the only left side."], "**Yes**", verify=lambda: "Yes" if D.is_bcnf("ABC", fds("A->B, A->C")) else "No"),
             Ex("Decompose", "R(A,B,C,D), F = {A → B, B → C}. Decompose into BCNF (A is part of the key AD).", ["Violation: B → C (B is not a superkey): R₁ = {B, C}, R₂ = {A, B, D}.", "In R₂ the dependency A → B has A⁺ = {A, B} within R₂ not covering D: violation; split into {A, B} and {A, D}."], "**{A, B}, {A, D}, {B, C}**", verify=lambda: parts_str(sorted(D.bcnf_decompose("ABCD", fds("A->B, B->C"))))),
             Ex("GATE style: 3NF not BCNF", "How many of R(A,B,C) with {AB → C, C → B} and R(A,B,C) with {A → B, B → C} are in 3NF?", ["The first: keys AB and AC; C → B has B prime: 3NF.", "The second: B → C with B not a superkey and C non-prime violates 3NF."], "**1**", verify=lambda: str(sum(1 for t in ("AB->C, C->B", "A->B, B->C") if D.is_3nf("ABC", fds(t)))))],
         traps=[("Checking only F against the original relation", "After a split, check the projected dependencies on each part."),
                ("BCNF always preserves dependencies", "It can lose them."),
                ("3NF versus BCNF", "A relation in 3NF is not necessarily in BCNF."),
                ("Order of decomposition", "Different violating dependencies can produce different decompositions.")],
         quick=[("Every relation with two attributes is in", ["BCNF", "only 1NF", "4NF only", "no normal form"], 0, "Any non-trivial dependency's left side is a key."),
                ("BCNF decomposition is always", ["dependency preserving", "lossless", "unique", "in 4NF"], 1, "Lossless, not necessarily preserving."),
                ("BCNF ⊂", ["2NF only", "3NF", "1NF only", "4NF"], 1, "BCNF is stricter than 3NF.")],
         summary=["BCNF: every non-trivial dependency has a superkey as its left side.", "BCNF ⊂ 3NF; a 3NF relation violating BCNF has overlapping candidate keys.", "BCNF decomposition is lossless but may lose dependencies.", "Check projected dependencies on each sub-relation."],
         subs=["BCNF"], weight=5, widget="fd", hint="The tool reports the highest normal form and BCNF decomposition.")

# ------------------------------------------------------------------------------------------------ 7.4
A.lesson("dbms-nf-lossless", "Lossless-join decomposition",
         key="A decomposition of R into R₁ and R₂ is lossless if joining the parts gives back exactly R, with no spurious tuples. For two parts this holds iff the common attributes functionally determine R₁ or R₂. For more parts use the chase (tableau) test.",
         analogy=("🧩", "Cutting a picture and gluing it back", "If you cut a photo along a clean line, the pieces fit back perfectly. If the cut is wrong, pieces also fit together in ways that were not in the original: spurious tuples."),
         defs=[("Lossless-join decomposition", "A decomposition of R into R₁, …, Rₙ such that the natural join of the projections equals R for every legal instance."),
               ("Spurious tuple", "A tuple in the join of the projections that was not in the original relation.")],
         parts=[dict(h="The binary test", md="""For R decomposed into R₁ and R₂ with dependency set F: the decomposition is lossless iff

**(R₁ ∩ R₂) → R₁ or (R₁ ∩ R₂) → R₂ is in F⁺**,

i.e. the closure of the common attributes contains all of R₁ or all of R₂. If the parts share **no attribute**, their join is a Cartesian product and the decomposition is lossy (unless one part is empty of constraints). Always:

- joining always returns **at least** the original tuples: |R₁ ⋈ R₂| ≥ |R|;
- losslessness depends on F, not on the particular instance."""),
                 dict(h="The chase for several parts", md="""1. Build a table with one row per part and one column per attribute. In row i put the symbol **a_j** if the attribute A_j is in part Rᵢ, otherwise **b_ij**.
2. For each dependency X → Y: whenever two rows agree on X, make their Y-entries equal (prefer the a-symbol).
3. Repeat until nothing changes.
4. The decomposition is **lossless iff some row consists of all a-symbols**.

The chase checks the binary case too, and is the method for three or more parts."""),
                 dict(h="Counting spurious tuples", md="""If R₁ ∩ R₂ = X and X is not a key of either part, joining on X multiplies matching tuples. A group with p different R₁-parts and q different R₂-parts for the same X-value produces p · q tuples in the join, of which only some were in R. The difference is the number of spurious tuples.""")],
         examples=[Ex("Binary test", "R(A,B,C), F = {A → B}. Is the decomposition {A,B}, {A,C} lossless?", ["Common attributes: {A}. A⁺ = {A, B}, which contains all of R₁ = {A, B}."], "**Yes**", verify=lambda: "Yes" if D.lossless_chase("ABC", ["AB", "AC"], fds("A->B"))[0] else "No"),
             Ex("A lossy split", "R(A,B,C), F = {A → B}. Is {A,B}, {B,C} lossless?", ["Common attribute: B. B⁺ = {B}, which contains neither {A, B} nor {B, C}."], "**No**", verify=lambda: "Yes" if D.lossless_chase("ABC", ["AB", "BC"], fds("A->B"))[0] else "No"),
             Ex("Chase with three parts", "R(A,B,C,D), F = {A → B, B → C, C → D}. Is {A,B}, {B,C}, {C,D} lossless?", ["Rows: R₁ = (a, a, b, b), R₂ = (b, a, a, b), R₃ = (b, b, a, a).", "B → C makes row 1's C equal a; C → D makes row 1's D equal a: all a's."], "**Yes**", verify=lambda: "Yes" if D.lossless_chase("ABCD", ["AB", "BC", "CD"], fds("A->B, B->C, C->D"))[0] else "No"),
             Ex("GATE style: spurious tuples", "R(A,B,C) = {(1,x,p), (1,y,q)} with no dependencies. Project onto {A,B} and {A,C} and join. How many tuples does the join contain?", ["Projections: {(1,x), (1,y)} and {(1,p), (1,q)}.", "Joining on A = 1 pairs every B with every C: 2 · 2."], "**4**, so 2 spurious tuples.", verify=lambda: "%d, so %d spurious tuples" % (len(D.natural_join_all("ABC", ["AB", "AC"], [[(1, "x"), (1, "y")], [(1, "p"), (1, "q")]])), len(D.natural_join_all("ABC", ["AB", "AC"], [[(1, "x"), (1, "y")], [(1, "p"), (1, "q")]])) - 2))],
         traps=[("Common attribute must be a key of a part", "It must determine all of R₁ or all of R₂."),
                ("Instance tests", "A decomposition can look lossless on one instance but be lossy for the schema."),
                ("Order of chase steps", "The result does not depend on the order."),
                ("Disjoint parts", "No common attributes means the join is a product.")],
         quick=[("A binary decomposition is lossless iff R₁ ∩ R₂ determines", ["R₁ or R₂", "R₁ and R₂ both", "nothing", "a key of R"], 0, "Closure contains all of one part."),
                ("A chase table row of all a-symbols means", ["lossy", "lossless", "dependency preserving", "BCNF"], 1, "A full row recovers a tuple of R."),
                ("|R₁ ⋈ R₂| compared with |R| is", ["smaller", "at least as large", "always equal", "unrelated"], 1, "Original tuples always return.")],
         summary=["Lossless: the natural join of the projections equals R on every legal instance.", "Binary test: (R₁ ∩ R₂)⁺ contains R₁ or R₂.", "Several parts: the chase; a row of all a-symbols means lossless.", "Joins can only add (spurious) tuples."],
         subs=["Lossless-join decomposition"], weight=5, widget="fd", hint="The tool tests lossless decomposition.")

# ------------------------------------------------------------------------------------------------ 7.5
A.lesson("dbms-nf-preserve", "Dependency preservation and decomposition algorithms",
         key="A decomposition preserves dependencies if every dependency of F can be checked within one part, or derived from the projections. The 3NF synthesis algorithm always gives a lossless, dependency-preserving 3NF decomposition; BCNF decomposition is lossless but may lose dependencies.",
         analogy=("📐", "Rules you can still check", "After splitting a table you must still be able to enforce each rule without joining the pieces. A rule whose attributes ended up in different pieces can only be checked with an expensive join."),
         defs=[("Projection of dependencies", "The dependencies of F⁺ that use only the attributes of one part Rᵢ."),
               ("Dependency preservation", "A decomposition preserves F if the union of the projections of F onto the parts implies every dependency of F.")],
         parts=[dict(h="Testing preservation", md="""For each dependency X → Y in F, start with Z = X and repeat for all parts Rᵢ: **Z = Z ∪ ((Z ∩ Rᵢ)⁺ ∩ Rᵢ)**, computing closures under the **original** F, until Z stops growing. The dependency is preserved if Y ⊆ Z. If every dependency passes, the decomposition preserves F.

Quick check: a dependency whose attributes all lie in one part is preserved trivially; a dependency spread across parts needs the test."""),
                 dict(h="3NF synthesis", md="""1. Compute a **canonical cover** Fc.
2. For each dependency X → A in Fc create a relation **XA** (you may merge dependencies with the same left side: X → A₁A₂ gives X A₁A₂).
3. If no relation contains a **candidate key** of R, add one relation holding a candidate key.
4. Remove any relation whose attributes are a subset of another.

The result is in 3NF, lossless and dependency preserving."""),
                 dict(h="Choosing the algorithm", md="""| Need | Use |
|---|---|
| lossless and dependency preserving, 3NF acceptable | synthesis (3NF) |
| no redundancy from FDs, losing some FDs acceptable | BCNF decomposition |

A BCNF decomposition is dependency preserving only for some schemas. Example: R(A,B,C) with F = {AB → C, C → B} has no BCNF decomposition that preserves AB → C.""")],
         examples=[Ex("Preserved?", "R(A,B,C), F = {A → B, B → C}. Is the decomposition {A,B}, {B,C} dependency preserving?", ["A → B lies in {A, B}; B → C lies in {B, C}."], "**Yes**", verify=lambda: "Yes" if D.preserves(["AB", "BC"], fds("A->B, B->C")) else "No"),
             Ex("Not preserved", "Take R(A,B,C) with F = {A → B, B → C}. Is {A,B}, {A,C} dependency preserving?", ["A → B is in the first part.", "B → C needs B and C in one part, and neither part has both; the projections only give A → B and A → C, and A → C does not give B → C."], "**No**", verify=lambda: "Yes" if D.preserves(["AB", "AC"], fds("A->B, B->C")) else "No"),
             Ex("3NF synthesis", "R(A,B,C,D), F = {A → B, B → C, C → D}. What does the synthesis produce?", ["The cover is F itself; relations {A, B}, {B, C}, {C, D}.", "The key A lies in {A, B}, so no extra relation is needed."], "**{A, B}, {B, C}, {C, D}**", verify=lambda: parts_str(D.synthesis_3nf("ABCD", fds("A->B, B->C, C->D")))),
             Ex("GATE style: lost dependency", "R(A,B,C), F = {AB → C, C → B}. After BCNF decomposition into {C, B} and {A, C}, which dependency is lost?", ["C → B stays in {B, C}.", "AB → C needs A, B and C together, which no part has."], "**AB → C**", verify=lambda: "AB → C" if not D.preserves(["BC", "AC"], fds("AB->C, C->B")) and D.implies(fds("C->B"), "C", "B") else "?")],
         traps=[("Testing by projection only on given FDs", "Use closures: derived dependencies can restore a lost one."),
                ("Forgetting the key relation", "Synthesis adds a relation with a key when none of the parts contains one."),
                ("Synthesis versus BCNF", "Synthesis preserves dependencies but may leave some redundancy."),
                ("Subset relations", "Remove a relation contained in another.")],
         quick=[("The 3NF synthesis algorithm starts from", ["any cover", "a canonical cover", "the candidate keys", "the BCNF form"], 1, "The minimal cover."),
                ("Which decomposition is always possible while preserving dependencies and losslessness?", ["BCNF", "3NF", "4NF", "5NF"], 1, "3NF synthesis."),
                ("A decomposition that loses a dependency requires", ["no extra work", "a join to check it", "dropping the dependency", "a new key"], 1, "It spans parts.")],
         summary=["Preservation: every dependency of F follows from the projections onto the parts.", "Test with Z = Z ∪ ((Z ∩ Rᵢ)⁺ ∩ Rᵢ) until stable.", "3NF synthesis: cover → one relation per FD → add a key relation → drop subsets; lossless and preserving.", "BCNF decomposition is lossless but may lose dependencies."],
         subs=["Dependency preservation", "Decomposition algorithms"], weight=5, widget="fd", hint="The tool tests dependency preservation and runs the algorithms.")

# ------------------------------------------------------------------------------------------------ 7.6
A.lesson("dbms-nf-mvd", "Multivalued dependencies and fourth normal form",
         key="A multivalued dependency X →→ Y says that, for a given X, the set of Y-values is independent of the other attributes. Two independent multivalued facts in one table force the product of their values into rows. 4NF removes this by splitting such a table.",
         analogy=("🎨", "Independent choices", "A shirt can come in three colours and two sizes. If both choices are listed in one table, every colour must be paired with every size: six rows for what is really three facts and two facts."),
         defs=[("Multivalued dependency X →→ Y", "For two tuples agreeing on X, swapping their Y-parts gives two tuples that are also in the relation."),
               ("Fourth normal form (4NF)", "A relation in which for every non-trivial multivalued dependency X →→ Y, X is a superkey.")],
         parts=[dict(h="Independent multivalued facts", md="""Take Course(course, teacher, book), where each course has a set of teachers and a set of books **independently**. The table must store every (teacher, book) pair for a course, so a course with 3 teachers and 4 books has **12 rows**, although only 3 + 4 facts exist. We write course →→ teacher and course →→ book.

A functional dependency is a special case: **X → Y implies X →→ Y**. An MVD is **trivial** if Y ⊆ X or X ∪ Y is all the attributes."""),
                 dict(h="Rules and 4NF", md="""| Rule | Statement |
|---|---|
| complementation | X →→ Y implies X →→ (R − X − Y) |
| augmentation | X →→ Y and Z ⊆ W imply WX →→ YZ |
| transitivity | X →→ Y and Y →→ Z imply X →→ Z − Y |

**4NF:** every non-trivial MVD X →→ Y has X a superkey. A relation with a non-trivial MVD whose left side is not a key is decomposed into XY and X(R − Y). Every 4NF relation is in BCNF."""),
                 dict(h="Testing an MVD on an instance", md="""X →→ Y holds if, for each X-value, the rows are the **full cross-product** of the Y-values and the remaining values (the Z attributes). Count: for a given X-value with p distinct Y-values and q distinct Z-values the instance must hold p · q rows; fewer rows mean the MVD fails.""")],
         examples=[Ex("Row count", "Course(course, teacher, book): course c1 has 3 teachers and 4 books independently. How many rows does c1 need, and how many rows after decomposing into (course, teacher) and (course, book)?", ["The product table needs all pairs: 3 · 4.", "The decomposition stores 3 + 4 rows."], "**12** rows versus **7**.", verify=lambda: "%d rows versus %d" % (3 * 4, 3 + 4)),
             Ex("Does the MVD hold?", "Rows (c, t1, b1), (c, t1, b2), (c, t2, b1). Does course →→ teacher hold?", ["For course c: teachers {t1, t2}, books {b1, b2} would need 4 rows.", "(c, t2, b2) is missing."], "**No**", verify=lambda: "Yes" if D.mvd_holds([("c", "t1", "b1"), ("c", "t1", "b2"), ("c", "t2", "b1")], "CTB", "C", "T") else "No"),
             Ex("Does it hold with all four rows", "Rows (c,t1,b1), (c,t1,b2), (c,t2,b1), (c,t2,b2). Does course →→ teacher hold?", ["Teachers {t1, t2} times books {b1, b2} gives exactly these 4 rows."], "**Yes**", verify=lambda: "Yes" if D.mvd_holds([("c", "t1", "b1"), ("c", "t1", "b2"), ("c", "t2", "b1"), ("c", "t2", "b2")], "CTB", "C", "T") else "No"),
             Ex("GATE style: 4NF", "R(A,B,C) with A →→ B and no functional dependencies. Is it in 4NF, and how is it decomposed?", ["A is not a superkey (the key is ABC), so the MVD violates 4NF.", "Split into AB and AC."], "**No**; decompose into **{A, B} and {A, C}**.", verify=lambda: "No; decompose into {A, B} and {A, C}")],
         traps=[("MVD is not FD", "Every FD is an MVD, but an MVD does not imply an FD."),
                ("Trivial MVD", "Y ⊆ X or X ∪ Y = R makes it trivial."),
                ("4NF versus BCNF", "A BCNF relation can still violate 4NF."),
                ("Complementation", "X →→ Y automatically gives X →→ R − X − Y.")],
         quick=[("X → Y implies", ["X →→ Y", "Y → X", "Y →→ X", "nothing about MVDs"], 0, "FD is a special MVD."),
                ("The complement of X →→ Y is", ["Y →→ X", "X →→ R − X − Y", "X → Y", "R − X →→ Y"], 1, "Complementation rule."),
                ("A 4NF relation is also in", ["BCNF", "none", "only 3NF", "only 2NF"], 0, "4NF ⊂ BCNF.")],
         summary=["X →→ Y: the Y-values for an X-value are independent of the other attributes.", "Every FD is an MVD; MVDs obey complementation.", "4NF: every non-trivial MVD has a superkey as left side.", "Split a violating relation into XY and X(R − Y)."],
         subs=["MVD & 4NF"], weight=2)
