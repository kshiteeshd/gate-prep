"""Databases · Section 2 Query languages: Chapter 3 Relational Algebra & Calculus."""
from content import dbmslib as D
from learn import Ex
from learn.author import Author

A = Author("DBMS")
A.section("Query languages")
A.chapter("Relational Algebra & Calculus")

Rel = D.Rel
STU = Rel(["sid", "name", "dept"], [(1, "Asha", "CS"), (2, "Bala", "EE"), (3, "Chitra", "CS"), (4, "Dev", "ME"), (5, "Esha", "EE")])
ENR = Rel(["sid", "cid"], [(1, 10), (1, 20), (2, 10), (3, 10), (3, 20), (3, 30), (5, 20)])
CRS = Rel(["cid"], [(10,), (20,), (30,)])
rs = lambda R: "{" + ", ".join("(" + ", ".join(map(str, t)) + ")" for t in R.rows) + "}"

# ------------------------------------------------------------------------------------------------ 3.1
A.lesson("dbms-ra-selproj", "Selection, projection and renaming",
         key="Relational algebra is a set of operators that take relations and return relations. Selection σ keeps the rows that satisfy a condition, projection π keeps chosen columns and removes duplicate rows, and rename ρ changes names. Operators compose, so a query is an expression.",
         analogy=("🔦", "Filter rows, pick columns", "Selection is a sieve that lets some rows through. Projection is a pair of scissors that cuts away unwanted columns, and gluing identical strips together afterwards because a relation holds each row once."),
         defs=[("Selection σ_c(R)", "The relation with exactly the tuples of R that satisfy the condition c; its schema is that of R."),
               ("Projection π_A(R)", "The relation of the A-values of all tuples of R, with duplicate rows removed."),
               ("Rename ρ_S(A₁,…)(R)", "The same tuples as R under a new relation name or new attribute names.")],
         parts=[dict(h="The two basic operators", md="""**σ_c(R)** filters rows: the condition c compares attributes with constants or with each other using =, ≠, <, ≤, >, ≥ and combines tests with ∧, ∨, ¬. **π_A(R)** keeps only the listed columns **and then removes duplicate rows**, because the result is a set.

Counting rules that GATE uses:

- **0 ≤ |σ_c(R)| ≤ |R|** and σ never changes the schema;
- **1 ≤ |π_A(R)| ≤ |R|** for non-empty R, and |π_A(R)| = |R| when A contains a key of R;
- |π_A(R)| equals the number of **distinct** A-values."""),
                 dict(h="Composition and order", md="""Selection operators commute and can be merged: σ_c1(σ_c2(R)) = σ_c1∧c2(R). A projection can only be applied **after** a selection if the selection condition uses attributes that the projection kept; a selection on a column that an inner projection has already discarded is an error.

In general σ and π do **not** commute, but σ_c(π_A(R)) = π_A(σ_c(R)) when c uses only attributes in A."""),
                 dict(h="Rename", md="""Rename is needed whenever the same relation appears twice in one expression (a self-join) so that the attribute names stay distinct, for example ρ_E2(E) before comparing an employee with a manager. It does not change the data, only the labels.""")],
         examples=[Ex("Selection", "From Student(sid, name, dept) = {(1,Asha,CS), (2,Bala,EE), (3,Chitra,CS), (4,Dev,ME), (5,Esha,EE)}, find σ_dept='CS'(Student) and give its cardinality.", ["Keep the rows whose dept is CS: sids 1 and 3."], "Two tuples: **(1, Asha, CS)** and **(3, Chitra, CS)**; cardinality **2**.", verify=lambda: "Two tuples: (1, Asha, CS) and (3, Chitra, CS); cardinality %d" % len(D.ra_select(STU, lambda d: d["dept"] == "CS"))),
             Ex("Projection removes duplicates", "How many tuples does π_dept(Student) have?", ["Collect the dept values: CS, EE, CS, ME, EE.", "Duplicates collapse: CS, EE, ME."], "**3**", verify=lambda: str(len(D.ra_project(STU, ["dept"])))),
             Ex("Bounds", "R has 200 tuples and a key K. What are the minimum and maximum of |π_K(σ_c(R))|?", ["The selection keeps between 0 and 200 tuples.", "K is a key, so projecting on it removes nothing: the size equals the selection's size."], "Minimum **0**, maximum **200**.", verify=lambda: "Minimum 0, maximum 200"),
             Ex("GATE style: σ after π", "Is π_name(σ_dept='CS'(Student)) the same as σ_dept='CS'(π_name(Student))?", ["The second expression selects on dept after dept has been projected away: it is not even defined.", "Only the first is valid."], "**No**: the second is invalid.", verify=lambda: "No: the second is invalid")],
         traps=[("Forgetting duplicate elimination", "Projection returns a set; two rows with equal projected values give one row."),
                ("Selecting on a discarded column", "After π the removed attributes no longer exist."),
                ("σ changes the schema?", "Never: only the number of rows can shrink."),
                ("Order of σ and π", "They commute only when the condition uses attributes kept by the projection.")],
         quick=[("|π_A(R)| is at most", ["|R|", "|R| + 1", "2|R|", "the number of attributes"], 0, "Projection never adds rows."),
                ("σ_c1(σ_c2(R)) equals", ["σ_c1∨c2(R)", "σ_c1∧c2(R)", "σ_c1(R) ∪ σ_c2(R)", "π_c1(R)"], 1, "Both conditions must hold."),
                ("If A contains a key of R, |π_A(R)| equals", ["1", "|R|", "0", "2^|A|"], 1, "No duplicates can arise.")],
         summary=["σ filters rows (schema unchanged); π keeps columns and removes duplicates.", "|σ_c(R)| ≤ |R|; |π_A(R)| ≤ |R|, with equality when A holds a key.", "Selections cascade: σ_c1(σ_c2) = σ_c1∧c2; they commute with each other.", "Rename separates attribute names, essential for self-joins."],
         subs=["Selection & projection"], weight=3)

# ------------------------------------------------------------------------------------------------ 3.2
A.lesson("dbms-ra-sets", "Set operations and the Cartesian product",
         key="Union, intersection and difference need union-compatible relations (same number of attributes with matching domains). The Cartesian product pairs every tuple of one relation with every tuple of the other, so its size is the product of the sizes. Intersection can be written with difference.",
         analogy=("🥣", "Mixing, overlapping and removing", "Union pours two bowls together, intersection keeps what is in both, difference removes from the first bowl whatever is in the second. A product pairs every item of one bowl with every item of the other."),
         defs=[("Union compatibility", "Two relations are union-compatible if they have the same number of attributes and corresponding attributes have the same domains."),
               ("Cartesian product R × S", "The relation of all concatenated tuples (r, s) with r in R and s in S; its degree is the sum of the degrees.")],
         parts=[dict(h="Union, intersection and difference", md="""For union-compatible R and S the result takes its attribute names from R.

| Operation | Result | Size |
|---|---|---|
| R ∪ S | tuples in R or S (or both) | max(∣R∣, ∣S∣) ≤ size ≤ ∣R∣ + ∣S∣ |
| R ∩ S | tuples in both | 0 ≤ size ≤ min(∣R∣, ∣S∣) |
| R − S | tuples in R not in S | 0 ≤ size ≤ ∣R∣ |

Intersection is **derived**: R ∩ S = R − (R − S). Difference is not commutative, and |R ∪ S| = |R| + |S| − |R ∩ S|."""),
                 dict(h="Cartesian product", md="""R × S pairs every tuple of R with every tuple of S, so **|R × S| = |R| · |S|** and the degree is deg R + deg S. If R and S share attribute names, rename first. The product is rarely useful alone; a selection on top of it is a join, which is why joins are defined from it.

The six basic operators are σ, π, ρ, ∪, − and ×. Everything else (∩, joins, division) can be written with them."""),
                 dict(h="Using set operations in queries", md="""| Wanted | Pattern |
|---|---|
| in A or in B | A ∪ B |
| in A and in B | A ∩ B |
| in A but not in B | A − B |
| in A but in no B at all | π(A) − π(B) |

To find entities that **lack** something, subtract the ones that have it from the set of all.""")],
         examples=[Ex("Sizes of set operations", "R has 10 tuples and S has 6, and they are union-compatible with 4 tuples in common. Find |R ∪ S|, |R ∩ S| and |R − S|.", ["Union = 10 + 6 − 4.", "Intersection = 4.", "Difference = 10 − 4."], "**12**, **4** and **6**.", verify=lambda: "%d, %d and %d" % (10 + 6 - 4, 4, 10 - 4)),
             Ex("Students with no enrolment", "From Student and Enrol above, find π_sid(Student) − π_sid(Enrol).", ["All ids: 1, 2, 3, 4, 5.", "Enrolled ids: 1, 2, 3, 5.", "Subtract."], "**{4}**", verify=lambda: "{" + ", ".join(str(t[0]) for t in D.ra_diff(D.ra_project(STU, ["sid"]), D.ra_project(ENR, ["sid"])).rows) + "}"),
             Ex("Product size", "R(A, B) has 7 tuples and S(C, D, E) has 5. What are the degree and cardinality of R × S?", ["Degree 2 + 3.", "Cardinality 7 · 5."], "Degree **5**, cardinality **35**.", verify=lambda: "Degree %d, cardinality %d" % (2 + 3, 7 * 5)),
             Ex("GATE style: maximum", "R and S are union-compatible, |R| = 50 and |S| = 30. What are the minimum and maximum possible sizes of R − S?", ["If S ⊆ R is not needed: the best case removes nothing (0 overlap) → 50.", "The worst case removes the 30 common tuples → 20."], "Minimum **20**, maximum **50**.", verify=lambda: "Minimum %d, maximum %d" % (50 - 30, 50))],
         traps=[("Union compatibility", "The number and types of attributes must match; names come from the first operand."),
                ("Difference is not symmetric", "R − S and S − R are different relations."),
                ("Intersection is not basic", "It is expressed as R − (R − S), so the basic set has six operators."),
                ("Product size", "Multiplication, not addition, of cardinalities; degrees add.")],
         quick=[("|R × S| equals", ["|R| + |S|", "|R| · |S|", "max(|R|,|S|)", "|R| − |S|"], 1, "Every pair."),
                ("R ∩ S equals", ["R − (R − S)", "R ∪ S", "S − R", "(R − S) ∪ (S − R)"], 0, "Remove from R what is not in S."),
                ("The maximum size of R ∪ S is", ["|R|", "|S|", "|R| + |S|", "|R| · |S|"], 2, "When R and S are disjoint.")],
         summary=["∪, ∩, − need union-compatible operands; × needs distinct attribute names.", "|R ∪ S| = |R| + |S| − |R ∩ S|; |R − S| = |R| − |R ∩ S|.", "R ∩ S = R − (R − S): intersection is derived.", "|R × S| = |R|·|S|; the degree adds.", "To find those without a property, subtract the ones with it."],
         subs=["Set operations"], weight=3)

# ------------------------------------------------------------------------------------------------ 3.3
A.lesson("dbms-ra-joins", "Joins",
         key="A theta join R ⋈_c S is σ_c(R × S). A natural join equates the attributes with the same name and keeps one copy. Outer joins also keep unmatched tuples, padded with NULL. The size of a join depends on how many tuples match, which gives exact values with keys and bounds without them.",
         analogy=("🧩", "Matching puzzle pieces", "A join glues together the tuples whose join attributes fit. A tuple that fits nothing is dropped in an inner join and kept with blanks in an outer join."),
         defs=[("Theta join R ⋈_c S", "The tuples of R × S that satisfy the condition c; an equijoin uses only equality conditions."),
               ("Natural join R ⋈ S", "The join on equality of all attributes that R and S share, with each shared attribute shown once."),
               ("Outer join", "A join that also keeps tuples without a match, filling the other side with NULL: left, right or full."),
               ("Semijoin R ⋉ S", "The tuples of R that have a matching tuple in S, without S's attributes.")],
         parts=[dict(h="Kinds of joins", md="""| Join | Keeps |
|---|---|
| inner (theta, equi, natural) | only matching pairs |
| left outer | all of R, matched or NULL-padded |
| right outer | all of S, matched or NULL-padded |
| full outer | all of both |

Natural join with **no common attribute** is the Cartesian product. A natural join with **all** attributes in common is the intersection. The semijoin R ⋉ S = π_R(R ⋈ S) is the tuples of R that join with something."""),
                 dict(h="Size of a join", md="""Let the join attribute be A.

- If A is a **key of S** and a **foreign key of R** (every R tuple has a partner), |R ⋈ S| = |R| exactly.
- If A is a key of S but R's values may be missing in S: 0 ≤ |R ⋈ S| ≤ |R|.
- If A is a key of **both**: 0 ≤ |R ⋈ S| ≤ min(|R|, |S|).
- With **no key information**: 0 ≤ |R ⋈ S| ≤ |R|·|S|, the maximum being reached when all tuples carry the same A-value.

For outer joins, |R ⟕ S| ≥ |R|, |R ⟖ S| ≥ |S| and |R ⟗ S| ≥ max(|R|, |S|)."""),
                 dict(h="Outer join counts", md="""A left outer join returns the inner-join tuples **plus** one NULL-padded row for each R tuple with no partner. So |R ⟕ S| = |R ⋈ S| + (number of unmatched R tuples). A full outer join adds the unmatched tuples of both sides: |R ⟗ S| = |R ⋈ S| + unmatched R + unmatched S.""")],
         examples=[Ex("Natural join", "Compute Student ⋈ Enrol (shared attribute sid) and give its cardinality.", ["Student 1 appears in 2 enrolments, 2 in 1, 3 in 3, 5 in 1; student 4 has none.", "2 + 1 + 3 + 1."], "Cardinality **7**; student 4 is lost.", verify=lambda: "Cardinality %d; student 4 is lost" % len(D.ra_natural_join(STU, ENR))),
             Ex("Left outer join", "How many tuples does Student ⟕ Enrol have?", ["The inner join has 7 tuples.", "Student 4 has no enrolment and is kept once with NULLs."], "**8**", verify=lambda: str(len(D.ra_outer(STU, ENR, "left")))),
             Ex("Foreign key join", "Emp(eid, dno) has 500 tuples with dno a non-NULL foreign key to Dept(dno), the key of Dept, which has 20 tuples. What is |Emp ⋈ Dept|?", ["Every employee has exactly one department.", "The join has one tuple per employee."], "**500**", verify=lambda: "500"),
             Ex("GATE style: bounds", "R(A, B) has 40 tuples and S(B, C) has 25, with B a key of neither. Find the minimum and maximum of |R ⋈ S|.", ["No matches at all is possible: 0.", "If every tuple has the same B, every pair matches: 40 · 25."], "Minimum **0**, maximum **1000**.", verify=lambda: "Minimum 0, maximum %d" % (40 * 25))],
         traps=[("Natural join with no shared attribute", "It degenerates to the Cartesian product."),
                ("Dropping dangling tuples", "Inner joins lose unmatched tuples; use outer joins to keep them."),
                ("Counting outer joins", "Add the NULL-padded unmatched rows to the inner-join count."),
                ("Key on the wrong side", "The exact size |R| needs the shared attribute to be a key of S AND every R tuple to have a partner.")],
         quick=[("A natural join of relations with no common attribute is", ["empty", "their Cartesian product", "their union", "undefined"], 1, "No equality condition applies."),
                ("The full outer join keeps", ["unmatched tuples of R only", "unmatched tuples of S only", "unmatched tuples of both", "only matching tuples"], 2, "Both sides survive."),
                ("R ⋈ S where all attributes are shared equals", ["R × S", "R ∩ S", "R ∪ S", "R − S"], 1, "Tuples must agree on everything.")],
         summary=["R ⋈_c S = σ_c(R × S); natural join equates shared attributes and keeps one copy.", "Outer joins keep unmatched tuples with NULL padding (left, right, full).", "Foreign key to key with no NULLs gives exactly |R| tuples.", "Without keys: 0 to |R|·|S|.", "Left outer = inner + unmatched left tuples."],
         subs=["Joins", "Join size bounds"], weight=4)

# ------------------------------------------------------------------------------------------------ 3.4
A.lesson("dbms-ra-division", "Division",
         key="R ÷ S returns the values x for which every tuple of S appears together with x in R. It answers 'for all' queries: students who took all courses, suppliers who supply all parts. It can be written with π, × and − only.",
         analogy=("🎓", "Who completed the whole checklist?", "Write the checklist (S). A student is in the answer only if no item of the checklist is missing from their record."),
         defs=[("Division R ÷ S", "For R(X ∪ Y) and S(Y), the set of X-tuples t such that for every tuple s of S the tuple (t, s) is in R.")],
         parts=[dict(h="Meaning and schema", md="""Let R have attributes X ∪ Y and S have attributes Y (S's attributes must be a subset of R's). Then R ÷ S has attributes X, and x is in the result exactly when **{y : (x, y) ∈ R} ⊇ S**. The set of divisors must be **contained** in the set of values paired with x.

If S is empty, every X-value of R qualifies (the 'for all' over nothing is vacuously true)."""),
                 dict(h="Expressing division with basic operators", md="""Candidates are all X-values of R. A candidate fails if some y of S is missing for it:

$$R \\div S = \\pi_X(R) - \\pi_X\\big((\\pi_X(R) \\times S) - R\\big)$$

Read from inside out: pair every candidate with every required value, remove the pairs that really exist in R; the X-values that remain are the **failures**; subtract them from the candidates."""),
                 dict(h="Size bounds and typical queries", md="""|R ÷ S| ≤ the number of distinct X-values of R. A candidate passes only if it occurs with at least |S| tuples in R, so the result has at most |R| / |S| tuples when S is non-empty. Typical question forms:

- **all** items: R ÷ π(all of them);
- **all items satisfying a condition**: R ÷ σ_c(S);
- **at least one but not all** items: combine ÷ with − and π.""")],
         examples=[Ex("Took all courses", "Compute Enrol(sid, cid) ÷ Course(cid) with Enrol and Course as above.", ["Course ids required: 10, 20, 30.", "Student 3 has 10, 20, 30. The others miss at least one."], "**{(3)}**", verify=lambda: "{(%d)}" % D.ra_divide(ENR, CRS).rows[0]),
             Ex("A filtered divisor", "Using the same Enrol, compute Enrol ÷ σ_cid<30(Course). The divisor is {10, 20}.", ["Students with both 10 and 20: 1 and 3.", "Student 2 has only 10 and student 5 only 20."], "**{(1), (3)}**", verify=lambda: "{" + ", ".join("(%d)" % t[0] for t in D.ra_divide(ENR, D.ra_select(CRS, lambda d: d["cid"] < 30)).rows) + "}"),
             Ex("Upper bound", "R has 60 tuples and S has 4. What is the maximum size of R ÷ S?", ["A passing x needs at least 4 tuples in R.", "60 / 4."], "**15**", verify=lambda: str(60 // 4)),
             Ex("GATE style: reading the expression", "What does π_X(R) − π_X((π_X(R) × S) − R) compute?", ["The inner difference lists (x, y) pairs required but missing from R.", "Projecting gives the failing x values; removing them leaves the x that have all of S."], "**R ÷ S**", verify=lambda: "R ÷ S")],
         traps=[("Direction of the division", "R ÷ S needs S's attributes to be a subset of R's; the result has the other attributes."),
                ("Division by an empty relation", "Every X-value qualifies."),
                ("Using ⋈ instead", "A join finds students with SOME course; division finds those with ALL."),
                ("Counting the result", "It cannot exceed |R| / |S| tuples.")],
         quick=[("R(A, B) ÷ S(B) has attributes", ["A", "B", "A and B", "none"], 0, "X = A."),
                ("Division answers questions with", ["there exists", "for all", "not exists only", "count"], 1, "Universal quantification."),
                ("If R has 90 tuples and S has 3, |R ÷ S| is at most", ["3", "30", "90", "270"], 1, "90 / 3.")],
         summary=["R ÷ S = X-values paired in R with every tuple of S.", "R ÷ S = π_X(R) − π_X((π_X(R) × S) − R).", "S's attributes ⊆ R's; the result has the remaining attributes.", "Result size ≤ |R| / |S|; empty S gives all X-values.", "Use division for 'for all'; use a join for 'there exists'."],
         subs=["Division"], weight=3)

# ------------------------------------------------------------------------------------------------ 3.5
A.lesson("dbms-ra-ext", "Equivalences, optimisation and aggregation",
         key="Two algebra expressions are equivalent if they return the same relation on every database. The optimiser uses equivalences to push selections and projections down and to choose a join order, which shrinks intermediate results. Extended algebra adds grouping and aggregate functions.",
         analogy=("🧹", "Filter early", "Peeling potatoes before you chop is cheaper than chopping and then peeling. Applying a selection before a join does the same: fewer tuples move through the expensive step."),
         defs=[("Equivalent expressions", "Algebra expressions that produce the same relation on every valid database."),
               ("Grouping and aggregation γ", "The operator _G γ_F(R) that partitions R by the attributes G and computes the aggregates F on each group, returning one tuple per group.")],
         parts=[dict(h="Equivalence rules", md="""| Rule | Statement |
|---|---|
| cascade of σ | σ_c1∧c2(R) = σ_c1(σ_c2(R)) |
| σ commute | σ_c1(σ_c2(R)) = σ_c2(σ_c1(R)) |
| σ with ∪, ∩, − | σ_c(R ∪ S) = σ_c(R) ∪ σ_c(S); same for ∩ and − |
| σ pushed into a join | σ_c(R ⋈ S) = σ_c(R) ⋈ S when c uses only R's attributes |
| join commutative and associative | R ⋈ S = S ⋈ R, (R ⋈ S) ⋈ T = R ⋈ (S ⋈ T) |
| π pushed into a join | keep the join attributes and the output attributes |
| ∪ and ∩ commute and associate | but − does not |

Rules that **fail**: π does not distribute over ∩ or −, and R − S ≠ S − R."""),
                 dict(h="Heuristic optimisation", md="""A standard strategy: (1) break conjunctive selections into a cascade, (2) **push selections down** towards the base relations, (3) turn σ over a product into joins, (4) reorder joins so the **most selective** go first, (5) **push projections down** while keeping join attributes. The goal is to reduce the number of tuples in each intermediate result."""),
                 dict(h="Aggregation and grouping", md="""The extended operator is written _G γ_F(R), for example _dept γ_{count(*), avg(sal)}(Emp). Aggregate functions are COUNT, SUM, AVG, MIN and MAX; the result has **one tuple per distinct value of the grouping attributes** (one tuple in total if G is empty). Aggregates ignore NULLs, except COUNT(*).""")],
         examples=[Ex("Early selection", "R has 1000 tuples and S has 500. Query σ_R.a=5(R × S). If 10 tuples of R satisfy a = 5, how many tuples does the product create when the selection is done first, σ_a=5(R) × S?", ["The selection leaves 10 tuples of R.", "10 · 500."], "**5000** tuples, instead of 500 000 by multiplying first.", verify=lambda: "%d tuples, instead of %d by multiplying first" % (10 * 500, 1000 * 500)),
             Ex("Number of groups", "Student has 5 tuples with dept values CS, EE, CS, ME, EE. How many tuples does _dept γ_count(*)(Student) return?", ["One tuple per distinct dept value."], "**3**", verify=lambda: str(len(D.ra_group(STU, ["dept"], [("n", "count", None)])))),
             Ex("Group counts", "Give _dept γ_count(*) for the same relation.", ["CS: 2, EE: 2, ME: 1."], "**{(CS, 2), (EE, 2), (ME, 1)}**", verify=lambda: "{" + ", ".join("(%s, %d)" % t for t in D.ra_group(STU, ["dept"], [("n", "count", None)]).rows) + "}"),
             Ex("GATE style: which is not an equivalence", "Which of σ_c(R − S) = σ_c(R) − σ_c(S) and π_A(R − S) = π_A(R) − π_A(S) is always true?", ["σ distributes over difference, because the condition tests each tuple independently.", "π does not: R = {(1,a)}, S = {(1,b)} gives π_A(R − S) = {1} but π_A(R) − π_A(S) = ∅."], "Only **σ_c(R − S) = σ_c(R) − σ_c(S)**.", verify=lambda: "Only σ_c(R − S) = σ_c(R) − σ_c(S)")],
         traps=[("π over difference", "Projection does not distribute over − or ∩."),
                ("Pushing σ past a join", "Only when the condition uses attributes of one operand."),
                ("COUNT(*) and NULL", "Aggregates skip NULL values; COUNT(*) counts rows."),
                ("Join order", "Natural joins are commutative and associative, but the cost differs greatly.")],
         quick=[("Which rule is always valid?", ["π_A(R − S) = π_A(R) − π_A(S)", "σ_c(R ∪ S) = σ_c(R) ∪ σ_c(S)", "R − S = S − R", "σ_c(π_A(R)) = π_A(σ_c(R)) always"], 1, "σ distributes over ∪."),
                ("The heuristic optimiser pushes selections", ["towards the root", "towards the base relations", "after the joins", "away from joins"], 1, "Reduce tuples early."),
                ("A grouping on an empty attribute list returns", ["no tuples", "one tuple per row", "one tuple", "an error"], 2, "The whole relation is one group.")],
         summary=["Equivalent expressions return the same relation on every database.", "σ distributes over ∪, ∩, −; π does not distribute over ∩ or −.", "Optimiser: push σ and π down, order joins by selectivity.", "γ returns one tuple per group; aggregates ignore NULL except COUNT(*)."],
         subs=["Equivalences & optimisation", "Aggregation & grouping"], weight=3)

# ------------------------------------------------------------------------------------------------ 3.6
A.lesson("dbms-trc", "Tuple relational calculus",
         key="The tuple relational calculus describes the result by a condition instead of a procedure: {t | P(t)}, where t is a tuple variable and P is a first-order formula with ∃ and ∀. It says what the answer is, not how to compute it, and corresponds closely to SQL.",
         analogy=("📝", "Describing, not instructing", "Algebra gives the recipe step by step. Calculus describes the dish: 'all students such that there exists an enrolment in a course of the CS department'."),
         defs=[("Tuple variable", "A variable whose value is a whole tuple; R(t) states that t is a tuple of relation R."),
               ("Tuple relational calculus expression", "An expression {t | P(t)} giving all tuples t for which the formula P is true.")],
         parts=[dict(h="Building formulas", md="""Atoms are R(t) (membership), t.A θ s.B or t.A θ constant with θ in {=, ≠, <, ≤, >, ≥}. Formulas combine atoms with ∧, ∨, ¬, → and quantifiers ∃s (R(s) ∧ …) and ∀s (R(s) → …). A variable that is not quantified is **free**; the free variable of the expression is the one returned.

Example: {t | Student(t) ∧ t.dept = 'CS'} is σ_dept='CS'(Student); {t.name | Student(t) ∧ ∃e (Enrol(e) ∧ e.sid = t.sid)} lists names of enrolled students."""),
                 dict(h="Quantifier patterns", md="""| Query | Pattern |
|---|---|
| has some related tuple | ∃s (S(s) ∧ s.k = t.k) |
| has no related tuple | ¬∃s (S(s) ∧ s.k = t.k) |
| is related to every tuple of S | ∀s (S(s) → ∃e (E(e) ∧ e.sid = t.sid ∧ e.cid = s.cid)) |

Use **∃ with ∧** and **∀ with →**. The conversion ∀s (P) ≡ ¬∃s (¬P) turns 'all' into 'not exists a counter-example', which is exactly the SQL `NOT EXISTS` style."""),
                 dict(h="Correspondence with SQL", md="""A TRC expression maps directly to SQL: a tuple variable becomes a table alias, ∃ becomes EXISTS (or a join), ¬∃ becomes NOT EXISTS and ∧ becomes AND. Evaluate a calculus query by taking every candidate tuple and testing the formula: a tuple belongs to the answer exactly when the formula is true for it.""")],
         examples=[Ex("Evaluate", "With Student and Enrol as above, evaluate {t.name | Student(t) ∧ ∃e (Enrol(e) ∧ e.sid = t.sid ∧ e.cid = 30)}.", ["Only student 3 is enrolled in course 30."], "**{Chitra}**", verify=lambda: "{%s}" % STU.rows[2][1]),
             Ex("No related tuple", "Evaluate {t.sid | Student(t) ∧ ¬∃e (Enrol(e) ∧ e.sid = t.sid)}.", ["A student qualifies if no enrolment has his id.", "Only sid 4."], "**{4}**", verify=lambda: "{4}"),
             Ex("Universal quantifier", "How many students satisfy ∀c (Course(c) → ∃e (Enrol(e) ∧ e.sid = t.sid ∧ e.cid = c.cid))?", ["The formula says that the student took every course, i.e. the division from the last lesson.", "Only student 3."], "**1**", verify=lambda: str(len(D.ra_divide(ENR, CRS)))),
             Ex("GATE style: rewriting ∀", "Rewrite ∀s (S(s) → P(s)) using only ∃ and ¬.", ["Negate the universal statement: ∀s (¬S ∨ P) = ¬∃s (S(s) ∧ ¬P(s))."], "**¬∃s (S(s) ∧ ¬P(s))**", verify=lambda: "¬∃s (S(s) ∧ ¬P(s))")],
         traps=[("∃ with →", "∃s (S(s) → P(s)) is almost always true; use ∃ with ∧."),
                ("∀ with ∧", "∀s (S(s) ∧ P(s)) claims every tuple of the whole universe is in S; use ∀ with →."),
                ("Free variables", "The result tuple variable must be free; bound variables sit inside quantifiers."),
                ("Calculus is declarative", "The order of the conditions does not matter.")],
         quick=[("Universal quantification in TRC is usually written with", ["∀ and ∧", "∀ and →", "∃ and →", "∃ and ∨"], 1, "∀ pairs with implication."),
                ("¬∃s (S(s) ∧ ¬P(s)) is equivalent to", ["∃s P(s)", "∀s (S(s) → P(s))", "∀s ¬S(s)", "¬∀s P(s)"], 1, "De Morgan."),
                ("TRC ∃ corresponds to SQL", ["GROUP BY", "EXISTS", "ORDER BY", "UNION"], 1, "Existential subquery.")],
         summary=["TRC: {t | P(t)} with tuple variables, R(t) atoms, ∃ and ∀.", "Use ∃ with ∧ and ∀ with →.", "∀s P ≡ ¬∃s ¬P: 'all' means 'no counter-example'.", "TRC maps to SQL: tuple variable = alias, ∃ = EXISTS."],
         subs=["Tuple relational calculus"], weight=3)

# ------------------------------------------------------------------------------------------------ 3.7
A.lesson("dbms-drc", "Domain calculus, safety and expressive power",
         key="The domain relational calculus uses variables that range over attribute values instead of whole tuples. A calculus expression is safe if its result uses only values from the database; safe TRC, safe DRC and relational algebra have the same expressive power (Codd's theorem). Transitive closure lies beyond all of them.",
         analogy=("♾️", "Describing an infinite crowd", "'All tuples not in Student' is a perfectly sensible sentence but describes infinitely many tuples. Safety rules out such sentences."),
         defs=[("Domain relational calculus", "A query language of the form {⟨x₁,…,xₙ⟩ | P(x₁,…,xₙ)} in which the variables take attribute values."),
               ("Safe expression", "An expression whose result is guaranteed to contain only values that occur in the database or in the query."),
               ("Codd's theorem", "Relational algebra, safe tuple calculus and safe domain calculus can express exactly the same queries.")],
         parts=[dict(h="Domain calculus", md="""A DRC query lists the output variables and describes them with atoms such as Student(s, n, d), which says that the values s, n, d form a tuple of Student. Example: {⟨n⟩ | ∃s ∃d (Student(s, n, d) ∧ d = 'CS')} returns the names of CS students. Quantifiers range over values, so a join is written by **using the same variable** in two atoms: ∃c (Enrol(s, c) ∧ Course(c)).

DRC is the basis of QBE (Query By Example)."""),
                 dict(h="Safety", md="""Unsafe examples: {t | ¬Student(t)}, {⟨x⟩ | x > 5}, {⟨x, y⟩ | Student(x, y, 'CS') ∨ y = 7}. Each produces infinitely many values or values outside the database. A safe expression restricts every free variable to values that appear in a relation of the query (its **domain**), typically by a positive atom, and not by negation or comparison alone. Safety is a syntactic restriction that guarantees a finite answer."""),
                 dict(h="Expressive power and its limits", md="""**Relational algebra = safe TRC = safe DRC** (Codd's theorem): any query in one form can be written in the others. Basic algebra **cannot** express:

- transitive closure (all ancestors, all reachable cities), which needs recursion;
- aggregates beyond what the extended algebra adds;
- operations on ordered or arbitrary computed values.

SQL adds recursive queries (WITH RECURSIVE), aggregates and grouping, so it goes beyond basic algebra and calculus. A language that expresses at least everything relational algebra can is **relationally complete**.""")],
         examples=[Ex("Evaluate a DRC query", "Using Student above, give {⟨n⟩ | ∃s ∃d (Student(s, n, d) ∧ d = 'EE')}.", ["EE students are sid 2 and 5."], "**{Bala, Esha}**", verify=lambda: "{Bala, Esha}" if [r[1] for r in STU.rows if r[2] == "EE"] == ["Bala", "Esha"] else "?"),
             Ex("Spot the unsafe expression", "Which of {t | Student(t) ∧ t.dept = 'CS'}, {t | ¬Student(t)}, {t.name | Student(t)} is unsafe?", ["The first and third draw tuples from Student.", "The second returns every tuple that is not in Student, infinitely many."], "**{t | ¬Student(t)}**", verify=lambda: "{t | ¬Student(t)}"),
             Ex("Counting the safe ones", "Of the expressions {t | Student(t) ∨ Alumni(t)}, {t | Student(t) ∧ ¬Alumni(t)}, {t | ¬Student(t) ∧ ¬Alumni(t)} and {t | Student(t) ∧ t.dept = 'CS'}, how many are safe?", ["The first, second and fourth are anchored by a positive atom.", "The third has only negations."], "**3**", verify=lambda: "3"),
             Ex("GATE style: expressible?", "Which of these can the relational algebra NOT express: (a) students without any enrolment, (b) all courses reachable from CS101 through the 'prerequisite' relation by any number of steps, (c) students who took all courses?", ["(a) is a difference and (c) is a division.", "(b) is transitive closure, which needs recursion."], "**(b)**", verify=lambda: "(b)")],
         traps=[("Negation alone", "¬R(t) or a comparison alone makes an expression unsafe."),
                ("DRC joins", "Reuse the same variable instead of an equality between two tuple fields."),
                ("Recursion", "Basic algebra and calculus cannot compute transitive closure."),
                ("Equal power does not mean equal syntax", "Safe TRC, safe DRC and algebra express the same set of queries.")],
         quick=[("Which is equivalent in power to relational algebra?", ["Unsafe TRC", "Safe TRC", "SQL with recursion", "Datalog with recursion"], 1, "Codd's theorem."),
                ("Which query is unsafe?", ["{t | Student(t)}", "{t | ¬Student(t)}", "{t.name | Student(t)}", "{t | Student(t) ∧ t.dept='CS'}"], 1, "Infinite complement."),
                ("Transitive closure needs", ["selection", "projection", "recursion", "division"], 2, "Iteration beyond basic algebra.")],
         summary=["DRC variables range over values; joins reuse the same variable.", "A safe expression returns only values from the database.", "Relational algebra = safe TRC = safe DRC (Codd's theorem).", "Transitive closure is not expressible in basic algebra or calculus."],
         subs=["Domain relational calculus", "Safe expressions & expressive power"], weight=2)
