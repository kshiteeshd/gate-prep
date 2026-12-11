"""Databases · Section 2 Query languages: Chapter 4 SQL Fundamentals, Chapter 5 Advanced SQL (every example is run on SQLite)."""
from content import dbmslib as D
from learn import Ex
from learn.author import Author

A = Author("DBMS")
A.chapter("SQL Fundamentals")

EMP = [(1, "Asha", "CS", 50), (2, "Bala", "EE", 40), (3, "Chitra", "CS", 60), (4, "Dev", "ME", 40), (5, "Esha", "EE", None)]
ENR = [(1, 10), (1, 20), (2, 10), (3, 10), (3, 20), (3, 30), (5, 20)]


def db(fk=False):
    c = D.new_conn(fk)
    D.load(c, "Emp", ["eid", "name", "dept", "sal"], EMP, ["INT", "TEXT", "TEXT", "INT"])
    D.load(c, "Enrol", ["eid", "cid"], ENR)
    return c


def q(sql, fk=False):
    return D.query(db(fk), sql)


def fmt(rows):
    return "{" + ", ".join("(" + ", ".join("NULL" if v is None else str(v) for v in r) + ")" for r in rows) + "}"


# ------------------------------------------------------------------------------------------------ 4.1
A.lesson("dbms-sql-ddl", "Defining tables and constraints",
         key="CREATE TABLE defines columns, types and constraints: PRIMARY KEY, UNIQUE, NOT NULL, CHECK and FOREIGN KEY with ON DELETE/UPDATE actions. The DBMS rejects any statement that would violate a constraint, and the rejection reason is what GATE questions ask for.",
         analogy=("🚧", "Guard rails on the table", "Constraints are guard rails: they do not stop you driving, only driving off the road. An insert that would break one is refused as a whole."),
         defs=[("DDL", "The part of SQL that defines and changes schema objects: CREATE, ALTER, DROP."),
               ("CHECK constraint", "A condition on the values of a row that must not evaluate to false for the row to be accepted."),
               ("UNIQUE constraint", "A constraint that no two rows have equal non-NULL values in the listed columns; NULLs are not compared as equal.")],
         parts=[dict(h="CREATE TABLE and the constraints", md="""```
CREATE TABLE Emp (
  eid  INT PRIMARY KEY,
  name VARCHAR(30) NOT NULL,
  dept INT REFERENCES Dept(dno) ON DELETE SET NULL,
  sal  INT CHECK (sal > 0),
  UNIQUE (name, dept)
);
```

- **PRIMARY KEY** = UNIQUE + NOT NULL on its columns; one per table.
- **UNIQUE** allows several NULLs, because NULL is never equal to NULL.
- **CHECK** rejects a row only when the condition is **false**; a NULL result (unknown) is accepted.
- **FOREIGN KEY** may be NULL unless NOT NULL is declared."""),
                 dict(h="Altering and dropping", md="""`ALTER TABLE` adds or drops columns and constraints; `DROP TABLE` removes a table and its data; `DROP TABLE … CASCADE` also removes dependent objects such as views and foreign keys. A table that other tables reference by foreign key cannot be dropped without CASCADE (or without dropping those first).

`TRUNCATE` removes all rows quickly; `DELETE` without WHERE removes all rows but is logged row by row and can fire triggers."""),
                 dict(h="Predicting an insert", md="""To decide whether an insert, update or delete is accepted, check in this order: **type and NOT NULL**, **CHECK**, **primary key and UNIQUE**, then **foreign key** (for an insert, that the referenced parent exists; for a delete or update of a parent, the declared action). If any step rejects, the **whole statement** has no effect, even when only one of several rows violates a rule.""")],
         examples=[Ex("Count accepted inserts", "Table T(a INT PRIMARY KEY, b INT NOT NULL CHECK (b > 0)). Rows are inserted one by one as separate statements: (1, 5), (2, NULL), (1, 7), (3, −1), (4, 9). How many are accepted?", ["(1, 5) is fine.", "(2, NULL) violates NOT NULL.", "(1, 7) repeats the key 1.", "(3, −1) fails the CHECK.", "(4, 9) is fine."], "**2**", verify=lambda: str(sum(1 for r in [(1, 5), (2, None), (1, 7), (3, -1), (4, 9)] if _try_insert(r)))),
             Ex("CHECK with NULL", "With CHECK (sal > 0) on Emp, is the row (9, 'X', 'CS', NULL) accepted? Answer yes or no.", ["The condition NULL > 0 is unknown, not false.", "A CHECK rejects a row only when the condition is false."], "**yes**", verify=lambda: "yes" if _try_check() else "no"),
             Ex("UNIQUE and NULL", "T(x INT UNIQUE) receives four separate inserts: 1, NULL, NULL, 1. How many rows does T hold at the end?", ["1 is accepted, the first NULL is accepted, the second NULL is accepted (NULLs are not equal).", "The second 1 repeats a value and is rejected."], "**3**", verify=lambda: str(_unique_rows())),
             Ex("GATE style: cascade", "Dept(d) ← Emp(e, d) ON DELETE CASCADE ← Phone(e, p) ON DELETE RESTRICT. Deleting a department that has an employee with a phone is attempted. What happens?", ["The cascade must delete the employee.", "The employee is referenced by Phone with RESTRICT, which rejects the deletion.", "The statement as a whole is undone."], "**The delete is rejected** and nothing changes.", verify=lambda: "The delete is rejected and nothing changes")],
         traps=[("CHECK and NULL", "A CHECK passes when its condition is unknown, so NULL values slip through unless NOT NULL is also declared."),
                ("UNIQUE with NULLs", "Several NULLs are allowed in a UNIQUE column."),
                ("Partial effects", "A rejected statement is undone completely, including rows that were fine."),
                ("Foreign key to a non-key", "A foreign key must reference a PRIMARY KEY or UNIQUE column set.")],
         quick=[("PRIMARY KEY is equivalent to", ["UNIQUE only", "UNIQUE and NOT NULL", "NOT NULL only", "CHECK"], 1, "Both."),
                ("A CHECK constraint rejects a row when its condition is", ["false", "unknown", "true", "NULL or false"], 0, "Unknown is accepted."),
                ("A table referenced by a foreign key can be dropped only", ["never", "with CASCADE or after dropping the referencing constraint", "when empty", "by DELETE"], 1, "Dependencies block the drop.")],
         summary=["PRIMARY KEY = UNIQUE + NOT NULL; UNIQUE permits several NULLs.", "CHECK rejects only a false condition; unknown passes.", "FOREIGN KEY may be NULL; actions: RESTRICT, CASCADE, SET NULL, SET DEFAULT.", "Check order: type/NOT NULL, CHECK, key/UNIQUE, foreign key; a rejected statement changes nothing."],
         subs=["DDL & constraints"], weight=3)


def _try_insert(r):
    c = D.new_conn(True)
    c.execute("CREATE TABLE T(a INT PRIMARY KEY, b INT NOT NULL CHECK (b > 0))")
    # earlier accepted rows are replayed so that key clashes are detected
    for prev in [(1, 5), (2, None), (1, 7), (3, -1), (4, 9)]:
        if prev == r:
            break
        try:
            c.execute("INSERT INTO T VALUES (?,?)", prev)
        except Exception:
            pass
    try:
        c.execute("INSERT INTO T VALUES (?,?)", r)
        return True
    except Exception:
        return False


def _try_check():
    c = D.new_conn(True)
    c.execute("CREATE TABLE E(eid INT PRIMARY KEY, name TEXT, dept TEXT, sal INT CHECK (sal > 0))")
    try:
        c.execute("INSERT INTO E VALUES (9,'X','CS',NULL)")
        return True
    except Exception:
        return False


def _unique_rows():
    c = D.new_conn(True)
    c.execute("CREATE TABLE T(x INT UNIQUE)")
    for v in (1, None, None, 1):
        try:
            c.execute("INSERT INTO T VALUES (?)", (v,))
        except Exception:
            pass
    return c.execute("SELECT COUNT(*) FROM T").fetchone()[0]


# ------------------------------------------------------------------------------------------------ 4.2
A.lesson("dbms-sql-select", "SELECT, WHERE and ordering",
         key="A SELECT query is evaluated in a fixed logical order: FROM, WHERE, GROUP BY, HAVING, SELECT, DISTINCT, ORDER BY. SQL tables are bags: duplicates stay unless DISTINCT removes them. WHERE keeps a row only when the condition is true; comparisons with NULL are unknown, so such rows are dropped.",
         analogy=("🍽️", "An assembly line", "Raw rows enter at FROM, WHERE throws out the unwanted ones, SELECT picks the columns, and ORDER BY sorts what is left. Each stage only sees the output of the previous one."),
         defs=[("Bag (multiset)", "A collection in which the same row may appear more than once; query results in SQL are bags unless DISTINCT is used."),
               ("Predicate", "A condition built from comparisons, BETWEEN, IN, LIKE and IS NULL combined with AND, OR and NOT.")],
         parts=[dict(h="Logical order of evaluation", md="""1. **FROM** builds the row source (tables, joins);
2. **WHERE** keeps rows whose condition is **true**;
3. **GROUP BY** forms groups; 4. **HAVING** keeps groups;
5. **SELECT** computes the output columns; 6. **DISTINCT** removes duplicates;
7. **ORDER BY** sorts; 8. **LIMIT** cuts.

This explains why a column alias defined in SELECT is not visible in WHERE, but is visible in ORDER BY."""),
                 dict(h="Predicates", md="""| Predicate | Meaning |
|---|---|
| a BETWEEN x AND y | x ≤ a ≤ y (both ends included) |
| a IN (v₁, v₂, …) | a = v₁ OR a = v₂ OR … |
| a LIKE 'ab%' | starts with ab; `%` = any string, `_` = exactly one character |
| a IS NULL | a is missing (the only way to test for NULL) |

`NOT IN` and `<> ALL` against a list that contains NULL never return true; section 5.1 shows why."""),
                 dict(h="Counting results", md="""Without DISTINCT the result has one row per qualifying row of the source; with DISTINCT it has one row per distinct output combination. `ORDER BY` has no effect on the **number** of rows. A `SELECT` of columns from a join of tables of sizes m and n with no join condition returns **m · n** rows.""")],
         examples=[Ex("Rows with a NULL", "On Emp(eid, name, dept, sal) = {(1,Asha,CS,50), (2,Bala,EE,40), (3,Chitra,CS,60), (4,Dev,ME,40), (5,Esha,EE,NULL)}, how many rows does SELECT * FROM Emp WHERE sal <= 50 return?", ["50 and 40 and 40 pass.", "NULL <= 50 is unknown, so Esha is dropped."], "**3**", verify=lambda: str(len(q("SELECT * FROM Emp WHERE sal <= 50")))),
             Ex("DISTINCT", "How many rows does SELECT DISTINCT dept FROM Emp return, and how many without DISTINCT?", ["Without DISTINCT: one row per employee, 5.", "With DISTINCT: CS, EE, ME."], "**3** with DISTINCT, **5** without.", verify=lambda: "%d with DISTINCT, %d without" % (len(q("SELECT DISTINCT dept FROM Emp")), len(q("SELECT dept FROM Emp")))),
             Ex("BETWEEN and LIKE", "How many names does SELECT name FROM Emp WHERE sal BETWEEN 40 AND 50 AND name LIKE '%a' return?", ["BETWEEN keeps sal 50, 40, 40: Asha, Bala, Dev.", "LIKE '%a' needs a final a: Asha and Bala."], "**2**", verify=lambda: str(len(q("SELECT name FROM Emp WHERE sal BETWEEN 40 AND 50 AND name LIKE '%a'")))),
             Ex("GATE style: cross product size", "SELECT * FROM Emp, Enrol with no WHERE returns how many rows?", ["Emp has 5 rows and Enrol has 7.", "Without a condition every pair appears."], "**35**", verify=lambda: str(len(q("SELECT * FROM Emp, Enrol"))))],
         traps=[("Using = NULL", "x = NULL is never true; write x IS NULL."),
                ("Alias in WHERE", "An alias created in SELECT cannot be used in WHERE."),
                ("BETWEEN is inclusive", "Both end values are included."),
                ("DISTINCT applies to the whole row", "It removes duplicate output rows, not duplicate values of one column.")],
         quick=[("WHERE keeps a row when its condition is", ["true", "true or unknown", "false", "not false"], 0, "Unknown rows are dropped."),
                ("In LIKE, % matches", ["exactly one character", "any string including empty", "a digit", "a space"], 1, "_ is the single-character wildcard."),
                ("The last clause logically evaluated is", ["SELECT", "WHERE", "ORDER BY / LIMIT", "FROM"], 2, "Sorting and cutting come last.")],
         summary=["Evaluation order: FROM, WHERE, GROUP BY, HAVING, SELECT, DISTINCT, ORDER BY.", "WHERE keeps only rows whose condition is true; comparisons with NULL are unknown.", "SQL results are bags; DISTINCT gives a set.", "BETWEEN includes both ends; LIKE: % any string, _ one character."],
         subs=["SELECT & filtering"], weight=3)

# ------------------------------------------------------------------------------------------------ 4.3
A.lesson("dbms-sql-joins", "Joins in SQL",
         key="An inner join keeps matching pairs; LEFT, RIGHT and FULL joins also keep unmatched rows with NULLs. With an outer join the place of the condition matters: a condition in ON limits matching, while the same condition in WHERE removes rows after the join, which can turn an outer join back into an inner one.",
         analogy=("🧲", "Matching and leftovers", "A left join keeps every row of the left table and attaches a partner when there is one. WHERE then tests the glued result, and rejects the leftovers whose partner columns are NULL."),
         defs=[("Inner join", "A join returning only the pairs of rows that satisfy the join condition."),
               ("Outer join", "A join that also returns the rows of one or both inputs that have no match, with NULL in the other side's columns."),
               ("Self-join", "A join of a table with itself, using two aliases to tell the roles apart.")],
         parts=[dict(h="Join syntax and meaning", md="""`R JOIN S ON c` (inner), `R LEFT JOIN S ON c`, `R RIGHT JOIN S ON c`, `R FULL JOIN S ON c`, `R NATURAL JOIN S` (equates all shared column names) and `R CROSS JOIN S`. The comma form `FROM R, S WHERE c` is an inner join in older notation.

Joins are **row-by-row**: for each pair satisfying the condition one output row is produced, so an employee with three phones appears three times."""),
                 dict(h="ON versus WHERE with outer joins", md="""For a LEFT JOIN, the ON condition decides which rows **match**; unmatched left rows are always kept. A WHERE condition is applied **afterwards** and discards rows, including the NULL-padded ones if it tests a right-side column.

| Query | Effect |
|---|---|
| `… LEFT JOIN S ON R.k = S.k AND S.x = 1` | every R row kept; S attached only if x = 1 |
| `… LEFT JOIN S ON R.k = S.k WHERE S.x = 1` | NULL-padded rows are dropped: an inner join in disguise |
| `… WHERE S.k IS NULL` | keeps exactly the R rows that have no match (anti-join) |"""),
                 dict(h="Self-joins and counting", md="""A self-join needs aliases: `FROM Emp e1, Emp e2 WHERE e1.sal > e2.sal` lists pairs where the first earns more. The number of pairs in `e1.x = e2.x` equals the sum over each value of x of (its multiplicity)², so duplicates multiply.

The number of rows of an outer join is: inner-join rows + unmatched rows of the preserved side(s).""")],
         examples=[Ex("Inner join size", "SELECT * FROM Emp JOIN Enrol ON Emp.eid = Enrol.eid has how many rows?", ["Employees 1, 2, 3, 5 have 2, 1, 3, 1 enrolments; employee 4 has none."], "**7**", verify=lambda: str(len(q("SELECT * FROM Emp JOIN Enrol ON Emp.eid = Enrol.eid")))),
             Ex("Left join size", "How many rows does SELECT * FROM Emp LEFT JOIN Enrol ON Emp.eid = Enrol.eid return?", ["The 7 matching rows plus employee 4 once with NULLs."], "**8**", verify=lambda: str(len(q("SELECT * FROM Emp LEFT JOIN Enrol ON Emp.eid = Enrol.eid")))),
             Ex("ON versus WHERE", "How many rows result from Emp LEFT JOIN Enrol ON Emp.eid = Enrol.eid AND Enrol.cid = 10, and how many if cid = 10 is moved to WHERE?", ["With the condition in ON: employees 1, 2, 3 match cid 10; employees 4 and 5 keep one NULL-padded row each: 5 rows.", "In WHERE only rows with cid = 10 survive: 3 rows."], "**5** and **3**.", verify=lambda: "%d and %d" % (len(q("SELECT * FROM Emp LEFT JOIN Enrol ON Emp.eid = Enrol.eid AND Enrol.cid = 10")), len(q("SELECT * FROM Emp LEFT JOIN Enrol ON Emp.eid = Enrol.eid WHERE Enrol.cid = 10")))),
             Ex("GATE style: employees with no enrolment", "How many employees does SELECT name FROM Emp LEFT JOIN Enrol ON Emp.eid = Enrol.eid WHERE Enrol.eid IS NULL return?", ["Only employees with no matching Enrol row survive the WHERE: Dev."], "**1**", verify=lambda: str(len(q("SELECT name FROM Emp LEFT JOIN Enrol ON Emp.eid = Enrol.eid WHERE Enrol.eid IS NULL"))))],
         traps=[("WHERE on the optional side", "A WHERE test on a right-table column removes the NULL-padded rows and makes a left join behave as an inner join."),
                ("Duplicates from joins", "A join returns one row per matching pair, so rows multiply."),
                ("NATURAL JOIN surprises", "It equates every column with the same name, including ones you did not intend."),
                ("Comma joins without a condition", "They give the Cartesian product.")],
         quick=[("A LEFT JOIN always keeps every row of the", ["left table", "right table", "matching rows only", "neither"], 0, "Unmatched left rows are padded with NULL."),
                ("To list rows of R with no partner in S use", ["R JOIN S", "R LEFT JOIN S … WHERE S.key IS NULL", "R UNION S", "R CROSS JOIN S"], 1, "Anti-join."),
                ("In e1.x = e2.x on a column where value v occurs 3 times, v contributes", ["3 pairs", "6 pairs", "9 pairs", "1 pair"], 2, "3 × 3 ordered pairs including self.")],
         summary=["Inner join = matching pairs; LEFT/RIGHT/FULL keep unmatched rows with NULLs.", "ON limits matching; WHERE filters after the join and can undo an outer join.", "LEFT JOIN … WHERE right.key IS NULL finds rows with no partner.", "Self-joins need aliases; duplicates multiply."],
         subs=["Joins in SQL"], weight=4)

# ------------------------------------------------------------------------------------------------ 4.4
A.lesson("dbms-sql-agg", "Aggregation, GROUP BY and HAVING",
         key="Aggregate functions summarise rows: COUNT, SUM, AVG, MIN, MAX. They ignore NULL values, except COUNT(*). GROUP BY forms one group per distinct combination of the grouping columns, HAVING filters groups, and every selected column must be grouped or aggregated.",
         analogy=("🗃️", "Sorting into piles", "GROUP BY puts the rows into piles by department. HAVING throws away piles, and the aggregate describes each pile with one number."),
         defs=[("Aggregate function", "A function that reduces a set of values to one value: COUNT, SUM, AVG, MIN, MAX."),
               ("HAVING", "A condition applied to groups after grouping; unlike WHERE it may use aggregates.")],
         parts=[dict(h="Aggregates and NULL", md="""| Expression | Counts or computes |
|---|---|
| COUNT(*) | all rows, including those with NULLs |
| COUNT(a) | rows where a is not NULL |
| COUNT(DISTINCT a) | distinct non-NULL values of a |
| SUM, AVG, MIN, MAX | over non-NULL values only |

On an **empty** input COUNT returns 0 while SUM, AVG, MIN and MAX return NULL. AVG(a) = SUM(a) / COUNT(a), so a NULL is not counted as a zero."""),
                 dict(h="GROUP BY and HAVING", md="""`GROUP BY dept` makes one group per distinct dept; rows with a NULL dept form their own group. In a grouped query every column in SELECT must be a grouping column or inside an aggregate. **WHERE** filters rows **before** grouping and cannot use aggregates; **HAVING** filters groups **after** and can.

`SELECT dept, COUNT(*) FROM Emp WHERE sal > 40 GROUP BY dept HAVING COUNT(*) > 1` first drops low earners, then groups, then keeps departments with more than one remaining row."""),
                 dict(h="Counting rows of a grouped query", md="""The number of result rows equals the number of **groups that survive HAVING**. Without GROUP BY, a query with aggregates returns **exactly one row**, even from an empty table. With grouping, an empty table returns zero rows.""")],
         examples=[Ex("Aggregates and NULL", "On Emp, give COUNT(*), COUNT(sal), SUM(sal) and AVG(sal).", ["There are 5 rows and 4 non-NULL salaries: 50, 40, 60, 40.", "SUM = 190, AVG = 190 / 4."], "**5**, **4**, **190**, **47.5**", verify=lambda: ", ".join(str(x) for x in q("SELECT COUNT(*), COUNT(sal), SUM(sal), AVG(sal) FROM Emp")[0])),
             Ex("GROUP BY", "How many rows does SELECT dept, COUNT(*) FROM Emp GROUP BY dept return and what are they?", ["CS has 2, EE has 2, ME has 1."], "**3**: (CS, 2), (EE, 2), (ME, 1)", verify=lambda: "%d: %s" % (len(q("SELECT dept, COUNT(*) FROM Emp GROUP BY dept")), ", ".join("(%s, %d)" % r for r in q("SELECT dept, COUNT(*) FROM Emp GROUP BY dept ORDER BY dept")))),
             Ex("HAVING versus WHERE", "SELECT dept FROM Emp WHERE sal >= 40 GROUP BY dept HAVING COUNT(*) >= 2. Which departments are returned?", ["WHERE keeps Asha, Bala, Chitra, Dev (Esha's NULL is dropped).", "CS has 2, EE has 1, ME has 1."], "**CS**", verify=lambda: q("SELECT dept FROM Emp WHERE sal >= 40 GROUP BY dept HAVING COUNT(*) >= 2")[0][0]),
             Ex("GATE style: empty table", "SELECT COUNT(*), SUM(sal) FROM Emp WHERE sal > 100 returns how many rows and what values?", ["No row qualifies, but an aggregate query without GROUP BY always returns one row.", "COUNT is 0 and SUM of nothing is NULL."], "**1** row: (0, NULL)", verify=lambda: "%d row: (%s, %s)" % (len(q("SELECT COUNT(*), SUM(sal) FROM Emp WHERE sal > 100")), q("SELECT COUNT(*), SUM(sal) FROM Emp WHERE sal > 100")[0][0], "NULL"))],
         traps=[("Aggregates in WHERE", "Use HAVING for conditions on aggregates."),
                ("COUNT(*) versus COUNT(a)", "COUNT(a) skips NULLs."),
                ("Selecting an ungrouped column", "A column that is neither grouped nor aggregated is an error in standard SQL."),
                ("SUM of an empty set", "It is NULL, not 0.")],
         quick=[("AVG ignores", ["zero values", "NULL values", "duplicates", "negative values"], 1, "Only non-NULL values enter AVG."),
                ("A query with COUNT(*) and no GROUP BY on an empty table returns", ["no rows", "one row with 0", "an error", "NULL"], 1, "Exactly one row."),
                ("HAVING is evaluated", ["before WHERE", "before grouping", "after grouping", "after ORDER BY"], 2, "On the groups.")],
         summary=["COUNT(*) counts rows; the other aggregates skip NULLs; COUNT(a) counts non-NULL values.", "WHERE filters rows before grouping; HAVING filters groups after it.", "Every selected column must be grouped or aggregated.", "Aggregates without GROUP BY return exactly one row; SUM, AVG, MIN, MAX of nothing are NULL."],
         subs=["Aggregation & grouping"], weight=4)

# ------------------------------------------------------------------------------------------------ 4.5
A.lesson("dbms-sql-sets", "Set operations and duplicates",
         key="UNION, INTERSECT and EXCEPT combine two union-compatible queries and, by default, remove duplicates; the ALL versions keep them with multiplicities that add (UNION ALL), take the minimum (INTERSECT ALL) or subtract (EXCEPT ALL). Counting the result needs the multiplicity of each row.",
         analogy=("🎒", "Two bags of marbles", "UNION ALL pours both bags together. UNION then keeps one marble of each colour. INTERSECT ALL keeps as many of a colour as both bags share, and EXCEPT ALL removes one for each in the second bag."),
         defs=[("Multiset (bag) semantics", "Query results may repeat rows; each row has a multiplicity, the number of times it appears."),
               ("UNION ALL", "The bag union: multiplicities of a row add up.")],
         parts=[dict(h="The six operators", md="""For a row appearing m times in R and n times in S:

| Operator | Multiplicity in the result |
|---|---|
| UNION | 1 if m + n > 0 |
| INTERSECT | 1 if both m > 0 and n > 0 |
| EXCEPT | 1 if m > 0 and n = 0 |
| UNION ALL | m + n |
| INTERSECT ALL | min(m, n) |
| EXCEPT ALL | max(m − n, 0) |

Both queries must return the same number of columns with compatible types; column names come from the first query."""),
                 dict(h="Counting the result", md="""To count rows, list the distinct rows with their multiplicities in each input, then apply the table. Total rows of UNION ALL = |R| + |S|. The result of UNION or INTERSECT or EXCEPT is a **set**, so its size is at most that of the distinct rows involved."""),
                 dict(h="Choosing set operations", md="""`INTERSECT` and `EXCEPT` express 'both' and 'but not'. Many systems lack them; the same queries are written with IN / NOT IN, EXISTS / NOT EXISTS, or a join. An ORDER BY applies to the **combined** result and appears once, at the end.""")],
         examples=[Ex("The six operators", "R returns the single column {1, 1, 2, 3} (a bag) and S returns {1, 2, 2, 4}. Give the number of rows of UNION, UNION ALL, INTERSECT, INTERSECT ALL, EXCEPT and EXCEPT ALL (R op S).", ["Multiplicities: 1 occurs 2 and 1 times, 2 occurs 1 and 2, 3 occurs 1 and 0, 4 occurs 0 and 1.", "UNION = 4 distinct values; UNION ALL = 8; INTERSECT = {1, 2} = 2; INTERSECT ALL = min(2,1) + min(1,2) = 2.", "EXCEPT = {3} = 1; EXCEPT ALL = max(2−1,0) + max(1−2,0) + 1 = 2."], "**4, 8, 2, 2, 1, 2**", verify=lambda: ", ".join(str(len(_setq(op))) for op in ["UNION", "UNION ALL", "INTERSECT", "INTERSECT ALL", "EXCEPT", "EXCEPT ALL"])),
             Ex("UNION versus UNION ALL", "A table has 10 rows and 6 distinct ids. How many rows does SELECT id FROM T UNION ALL SELECT id FROM T return, and how many with UNION?", ["UNION ALL doubles the row count: 20.", "UNION leaves the 6 distinct ids."], "**20** and **6**.", verify=lambda: "%d and %d" % (10 * 2, 6)),
             Ex("Set difference by hand", "From Emp and Enrol, how many rows does SELECT eid FROM Emp EXCEPT SELECT eid FROM Enrol return?", ["Employee ids 1 to 5 minus enrolled ids 1, 2, 3, 5.", "Only 4 remains."], "**1**", verify=lambda: str(len(q("SELECT eid FROM Emp EXCEPT SELECT eid FROM Enrol")))),
             Ex("GATE style: columns", "SELECT eid, name FROM Emp UNION SELECT cid FROM Course. Is this valid?", ["The two queries return different numbers of columns."], "**No**: the queries must have the same number of columns.", verify=lambda: "No: the queries must have the same number of columns")],
         traps=[("UNION removes duplicates", "UNION ALL does not; the row count differs."),
                ("EXCEPT order", "R EXCEPT S and S EXCEPT R are different."),
                ("Duplicates inside one operand", "Plain UNION, INTERSECT and EXCEPT first reduce to sets."),
                ("ORDER BY placement", "It sorts the combined result and goes after the last query.")],
         quick=[("UNION ALL on tables of 5 and 7 rows returns", ["12 rows", "at most 7 rows", "5 rows", "35 rows"], 0, "Rows add."),
                ("INTERSECT ALL returns each row with multiplicity", ["m + n", "min(m, n)", "max(m, n)", "m − n"], 1, "Minimum."),
                ("Both operands of UNION must have the same", ["table names", "number of columns and compatible types", "ORDER BY", "WHERE clause"], 1, "Union compatibility.")],
         summary=["UNION, INTERSECT, EXCEPT give sets; the ALL versions keep multiplicities.", "UNION ALL adds multiplicities, INTERSECT ALL takes the minimum, EXCEPT ALL subtracts (not below 0).", "Operands need the same number of columns and compatible types.", "ORDER BY applies once, to the combined result."],
         subs=["Set operations & duplicates"], weight=2)


def _setq(op):
    c = D.new_conn(False)
    D.load(c, "R", ["x"], [(1,), (1,), (2,), (3,)])
    D.load(c, "S", ["x"], [(1,), (2,), (2,), (4,)])
    if "ALL" in op and op != "UNION ALL":
        # SQLite lacks INTERSECT ALL / EXCEPT ALL: compute multiplicities explicitly
        from collections import Counter
        a, b = Counter([1, 1, 2, 3]), Counter([1, 2, 2, 4])
        if op == "INTERSECT ALL":
            return list((a & b).elements())
        return list((a - b).elements())
    return c.execute("SELECT x FROM R %s SELECT x FROM S" % op).fetchall()


# ================================================================================================= Chapter 5
A.chapter("Advanced SQL")

# ------------------------------------------------------------------------------------------------ 5.1
A.lesson("dbms-sql-null", "NULLs and three-valued logic",
         key="SQL uses three truth values: true, false and unknown. Any comparison with NULL is unknown, and AND, OR and NOT follow Kleene's tables. WHERE keeps only true rows, which makes NOT IN with a NULL in the list return nothing and makes COUNT, SUM and joins behave in surprising ways.",
         analogy=("❓", "A sealed envelope", "NULL is a sealed envelope: you do not know what is inside, so you cannot say it equals 5, differs from 5, or equals another sealed envelope."),
         defs=[("NULL", "A marker for a missing or unknown value; it is not a value of any domain."),
               ("Three-valued logic", "A logic with the truth values true, false and unknown, used by SQL conditions.")],
         parts=[dict(h="Truth tables", md="""| a | b | a AND b | a OR b | NOT a |
|---|---|---|---|---|
| T | U | U | T | F |
| F | U | F | U | T |
| U | U | U | U | U |

Rules of thumb: **false AND anything = false**, **true OR anything = true**, otherwise an unknown operand makes the result unknown. A comparison (=, <, >, <>) with NULL on either side is **unknown**, including NULL = NULL and NULL <> 1."""),
                 dict(h="Where unknown matters", md="""WHERE, ON and HAVING keep a row **only when the condition is true**; false **and** unknown rows are dropped. CHECK constraints accept unknown. Testing for missing values needs `IS NULL` / `IS NOT NULL`, which always return true or false. `x IN (1, 2, NULL)` is true if x equals 1 or 2, otherwise **unknown** (never false); `x NOT IN (1, 2, NULL)` is therefore never true.

GROUP BY, DISTINCT and UNION treat NULLs as **equal** to each other, unlike the = operator."""),
                 dict(h="Evaluating step by step", md="""For a row compute each comparison first, then combine. Example: `sal > 45 OR dept = 'EE'` for Esha (sal NULL, dept EE) is unknown OR true = **true**, so the row passes; for a row with sal NULL and dept CS it is unknown OR false = unknown, so it is dropped.""")],
         examples=[Ex("Counting with NULL", "On Emp (sal values 50, 40, 60, 40, NULL), how many rows return for WHERE sal > 45 OR sal <= 45, and how many does WHERE sal = sal return?", ["The first condition is true for the four non-NULL salaries and unknown for NULL.", "sal = sal is unknown for NULL as well."], "**4** and **4**.", verify=lambda: "%d and %d" % (len(q("SELECT * FROM Emp WHERE sal > 45 OR sal <= 45")), len(q("SELECT * FROM Emp WHERE sal = sal")))),
             Ex("NOT IN with NULL", "SELECT name FROM Emp WHERE sal NOT IN (SELECT sal FROM Emp WHERE dept = 'EE'). The subquery returns {40, NULL}. How many rows result?", ["For x NOT IN (40, NULL): if x = 40 it is false; otherwise x <> 40 is true but x <> NULL is unknown, so the AND is unknown.", "No row is ever true."], "**0**", verify=lambda: str(len(q("SELECT name FROM Emp WHERE sal NOT IN (SELECT sal FROM Emp WHERE dept = 'EE')")))),
             Ex("Grouping treats NULLs as equal", "How many groups does SELECT sal, COUNT(*) FROM Emp GROUP BY sal return?", ["The salaries are 50, 40, 60, 40 and NULL.", "Distinct groups: 50, 40, 60 and one group for NULL."], "**4**", verify=lambda: str(len(q("SELECT sal, COUNT(*) FROM Emp GROUP BY sal")))),
             Ex("GATE style: three-valued evaluation", "Evaluate (NULL = 5) OR (3 < 4) AND NOT (NULL > 1). Answer true, false or unknown.", ["NULL = 5 is unknown; 3 < 4 is true; NULL > 1 is unknown so NOT of it is unknown.", "AND first: true AND unknown = unknown.", "Then unknown OR unknown = unknown."], "**unknown**", verify=lambda: "unknown")],
         traps=[("x = NULL", "It is unknown for every x; use IS NULL."),
                ("NOT IN with NULL", "A single NULL in the list makes NOT IN return no rows."),
                ("false versus unknown", "Both are dropped by WHERE, but NOT unknown is still unknown, not true."),
                ("COUNT(a)", "It does not count NULLs.")],
         quick=[("NULL = NULL evaluates to", ["true", "false", "unknown", "an error"], 2, "Comparisons with NULL are unknown."),
                ("false AND unknown equals", ["false", "true", "unknown", "NULL row"], 0, "False dominates AND."),
                ("GROUP BY puts all NULLs", ["in separate groups", "in one group", "nowhere", "in the last group only"], 1, "NULLs group together.")],
         summary=["Comparisons with NULL are unknown; use IS NULL to test.", "AND: false dominates; OR: true dominates; NOT unknown is unknown.", "WHERE, ON and HAVING keep only true; CHECK accepts unknown.", "x NOT IN (list with NULL) never returns true.", "GROUP BY, DISTINCT and set operations treat NULLs as equal."],
         subs=["NULLs & three-valued logic"], weight=4)

# ------------------------------------------------------------------------------------------------ 5.2
A.lesson("dbms-sql-sub", "Subqueries",
         key="A subquery is a query inside another query. A scalar subquery returns one value, IN and comparison-with-ANY/ALL use a set, and EXISTS tests whether any row is returned. A correlated subquery refers to the outer row and is evaluated once per outer row.",
         analogy=("🪆", "Nested dolls", "The inner query answers a small question first, and the outer query uses its answer. A correlated subquery is re-asked for every outer row, because the question mentions that row."),
         defs=[("Correlated subquery", "A subquery that refers to an attribute of the enclosing query and therefore may return a different result for each outer row."),
               ("EXISTS", "A predicate that is true when its subquery returns at least one row, and false otherwise (never unknown).")],
         parts=[dict(h="Kinds of subqueries", md="""| Form | Meaning |
|---|---|
| `a = (scalar subquery)` | compare with the single value returned |
| `a IN (subquery)` | a equals some returned value |
| `a > ALL (subquery)` | greater than every returned value (true if the set is empty) |
| `a > ANY (subquery)` | greater than at least one returned value (false if empty) |
| `EXISTS (subquery)` | the subquery returns at least one row |
| `NOT EXISTS (subquery)` | it returns no row |

`IN` is the same as `= ANY`; `NOT IN` the same as `<> ALL`."""),
                 dict(h="Correlation and evaluation", md="""In `SELECT … FROM Emp e WHERE sal > (SELECT AVG(sal) FROM Emp WHERE dept = e.dept)` the inner query mentions `e.dept`, so it is recomputed for **each outer row**: the outer row supplies a value, the inner query returns the department average, and the row is kept if its salary is higher. An uncorrelated subquery is computed once.

Subqueries can also appear in FROM (a derived table, which needs an alias) and in HAVING."""),
                 dict(h="Choosing between forms", md="""`EXISTS` is safe with NULLs; `NOT IN` is not (section 5.1). Use `NOT EXISTS` for 'no related row', and prefer it to `NOT IN` when the inner column can be NULL. A scalar subquery that returns **more than one row** is an error; one that returns no row yields NULL.""")],
         examples=[Ex("Above the average", "Emp salaries are 50, 40, 60, 40, NULL (departments CS, EE, CS, ME, EE). How many employees earn more than the average salary of the whole company?", ["AVG ignores NULL: (50+40+60+40)/4 = 47.5.", "Salaries 50 and 60 exceed it."], "**2**", verify=lambda: str(len(q("SELECT * FROM Emp WHERE sal > (SELECT AVG(sal) FROM Emp)")))),
             Ex("Correlated", "How many employees earn more than the average of their own department (departments with only NULL salaries give NULL)?", ["CS average 55: Chitra (60) qualifies.", "EE average is 40 (Esha's NULL ignored): Bala (40) is not above it.", "ME has only Dev, whose salary equals the average."], "**1**", verify=lambda: str(len(q("SELECT * FROM Emp e WHERE sal > (SELECT AVG(sal) FROM Emp WHERE dept = e.dept)")))),
             Ex("ALL over an empty set", "How many rows does SELECT * FROM Emp WHERE sal > ALL (SELECT sal FROM Emp WHERE dept = 'XX') return?", ["The subquery is empty.", "x > ALL(empty) is true for every row, even when sal is NULL."], "**5**", verify=lambda: str(len([r for r in EMP if all(r[3] > x for x in [])]))),
             Ex("GATE style: NOT EXISTS", "How many employees does SELECT name FROM Emp e WHERE NOT EXISTS (SELECT * FROM Enrol WHERE Enrol.eid = e.eid) return?", ["An employee qualifies if no Enrol row has his id: only employee 4."], "**1**", verify=lambda: str(len(q("SELECT name FROM Emp e WHERE NOT EXISTS (SELECT * FROM Enrol WHERE Enrol.eid = e.eid)"))))],
         traps=[("ALL on an empty set", "x > ALL (empty) is true; x > ANY (empty) is false."),
                ("NOT IN versus NOT EXISTS", "They differ when the inner column contains NULL."),
                ("Scalar subquery with several rows", "It is a run-time error."),
                ("Forgetting the alias", "A subquery in FROM needs an alias in standard SQL.")],
         quick=[("IN is the same as", ["= ALL", "= ANY", "<> ANY", "<> ALL"], 1, "Equal to some value."),
                ("A correlated subquery is evaluated", ["once", "once per outer row", "never", "once per table"], 1, "It depends on the outer row."),
                ("EXISTS returns", ["true, false or unknown", "true or false", "the rows", "a count"], 1, "Never unknown.")],
         summary=["Forms: scalar, IN, ANY/ALL, EXISTS, derived tables.", "Correlated subqueries are re-evaluated for each outer row.", "x > ALL(empty) is true; x > ANY(empty) is false; EXISTS is never unknown.", "Prefer NOT EXISTS over NOT IN when NULLs are possible."],
         subs=["Subqueries"], weight=4)

# ------------------------------------------------------------------------------------------------ 5.3
A.lesson("dbms-sql-patterns", "Classic query patterns",
         key="A handful of query shapes cover most exam questions: the maximum or second maximum, top-N, 'for all' with a double NOT EXISTS or a count, 'at least k', duplicates, and per-group extremes. Each shape has a standard correct form and a standard wrong one.",
         analogy=("🧰", "A toolbox", "You do not invent a screwdriver each time. Learn the few patterns, then recognise which one the question wants."),
         defs=[("Anti-join", "A query that returns the rows of one table that have no matching row in another."),
               ("Relational division in SQL", "A query returning the values related to every row of another set, written with a double NOT EXISTS or with GROUP BY and a count.")],
         parts=[dict(h="Extremes and ranking", md="""| Goal | Pattern |
|---|---|
| maximum | `WHERE sal = (SELECT MAX(sal) FROM Emp)` or `NOT EXISTS (higher)` |
| second maximum | `SELECT MAX(sal) FROM Emp WHERE sal < (SELECT MAX(sal) FROM Emp)` |
| nth highest | rows with exactly n − 1 **distinct** higher salaries |
| employee with the highest salary per department | correlate on the department |

`ORDER BY sal DESC LIMIT 1` returns one row even when several tie for the maximum; the first two forms return all tied rows."""),
                 dict(h="For all, at least k, duplicates", md="""- **Took all courses:** `NOT EXISTS (course c WHERE NOT EXISTS (enrolment of e in c))`, or `GROUP BY eid HAVING COUNT(DISTINCT cid) = (SELECT COUNT(*) FROM Course)`.
- **At least 2 enrolments:** `GROUP BY eid HAVING COUNT(*) >= 2`.
- **Duplicate values:** `GROUP BY x HAVING COUNT(*) > 1`.
- **No enrolment:** `NOT EXISTS`, `NOT IN` (without NULLs) or a left join with IS NULL."""),
                 dict(h="Checking a query's correctness", md="""To decide which query answers the question: (1) test it on a **small instance with ties, duplicates and NULLs**; (2) ask whether it handles an **empty group**; (3) check for the typical wrong forms: `MAX` used with a non-aggregated column, `HAVING` replaced by `WHERE`, a join that multiplies rows before counting, `COUNT` instead of `COUNT(DISTINCT)`.""")],
         examples=[Ex("Second highest", "SELECT MAX(sal) FROM Emp WHERE sal < (SELECT MAX(sal) FROM Emp) on salaries 50, 40, 60, 40, NULL returns", ["The maximum is 60.", "The largest salary below 60 is 50."], "**50**", verify=lambda: str(q("SELECT MAX(sal) FROM Emp WHERE sal < (SELECT MAX(sal) FROM Emp)")[0][0])),
             Ex("Took all courses", "Using Enrol(eid, cid) with courses {10, 20, 30}, how many employees does SELECT eid FROM Enrol GROUP BY eid HAVING COUNT(DISTINCT cid) = 3 return?", ["Employee 3 has all three; the others have fewer."], "**1**", verify=lambda: str(len(q("SELECT eid FROM Enrol GROUP BY eid HAVING COUNT(DISTINCT cid) = 3")))),
             Ex("Ties", "How many rows does SELECT * FROM Emp WHERE sal = (SELECT MIN(sal) FROM Emp) return, compared with ORDER BY sal LIMIT 1?", ["The minimum is 40, held by Bala and Dev.", "LIMIT 1 returns one row."], "**2** rows versus **1** row.", verify=lambda: "%d rows versus %d row" % (len(q("SELECT * FROM Emp WHERE sal = (SELECT MIN(sal) FROM Emp)")), len(q("SELECT * FROM Emp ORDER BY sal LIMIT 1")))),
             Ex("GATE style: duplicates", "How many values of dept are returned by SELECT dept FROM Emp GROUP BY dept HAVING COUNT(*) > 1?", ["CS and EE each have two employees."], "**2**", verify=lambda: str(len(q("SELECT dept FROM Emp GROUP BY dept HAVING COUNT(*) > 1"))))],
         traps=[("LIMIT 1 and ties", "It returns one of the tied rows, not all."),
                ("COUNT versus COUNT DISTINCT", "A repeated pair inflates COUNT(*)."),
                ("MAX with a plain column", "SELECT name, MAX(sal) is not the name of the top earner."),
                ("Counting after a join", "The join multiplies rows; count distinct keys.")],
         quick=[("Which finds the second highest salary?", ["MAX(sal) over sal < MAX(sal)", "MIN(sal)", "AVG(sal)", "COUNT(sal)"], 0, "Maximum below the maximum."),
                ("'Took every course' is a", ["join", "division", "union", "projection"], 1, "Universal quantification."),
                ("To find duplicated values use", ["GROUP BY … HAVING COUNT(*) > 1", "ORDER BY", "UNION", "LIMIT"], 0, "Groups bigger than one.")],
         summary=["Maximum: compare with MAX, or NOT EXISTS (higher). Second maximum: MAX over values below the MAX.", "For all: double NOT EXISTS, or GROUP BY with COUNT(DISTINCT) = total.", "Duplicates: GROUP BY with HAVING COUNT(*) > 1.", "Test queries on ties, NULLs and empty groups."],
         subs=["Classic query patterns", "Which query is correct"], weight=4)

# ------------------------------------------------------------------------------------------------ 5.4
A.lesson("dbms-sql-views", "Views, triggers and authorisation",
         key="A view is a stored query that behaves like a table; most systems let you update a view only when it maps to rows of a single base table without aggregation. A trigger runs automatically on an event (INSERT, UPDATE, DELETE) when its condition holds, and GRANT and REVOKE control who may do what.",
         analogy=("🪟", "A window and an alarm", "A view is a window onto the data. A trigger is an alarm wired to the data: when something happens, the action fires without anyone asking."),
         defs=[("View", "A named query whose result is presented as a virtual table; its rows are computed from the base tables when it is used."),
               ("Materialised view", "A view whose result is stored and refreshed, trading space for speed."),
               ("Trigger", "A stored rule of the form event–condition–action that the DBMS runs automatically when the event occurs.")],
         parts=[dict(h="Views", md="""`CREATE VIEW CS_Emp AS SELECT eid, name FROM Emp WHERE dept = 'CS'`. Views give logical data independence, hide columns for security and simplify queries. A view is **updatable** (insert, update and delete pass through to the base table) when it is defined on one table, has no aggregates, DISTINCT, GROUP BY or set operations, and contains the key and all NOT NULL columns of the base. `WITH CHECK OPTION` rejects an update through the view that would make the row disappear from it."""),
                 dict(h="Triggers", md="""A trigger is defined with a **timing** (BEFORE or AFTER), an **event** (INSERT, UPDATE, DELETE), a **granularity** (FOR EACH ROW or once per statement), an optional **WHEN condition** and an **action**. Inside a row trigger the values are available as NEW (inserted or updated row) and OLD (deleted or previous row).

Typical uses: keeping a derived total up to date, auditing changes, enforcing rules a CHECK cannot (a rule spanning tables). Beware of triggers that fire each other: a cascade of triggers can loop."""),
                 dict(h="Authorisation", md="""`GRANT SELECT, UPDATE(sal) ON Emp TO alice WITH GRANT OPTION` gives alice the privileges and the right to pass them on; `REVOKE` takes them back, and `REVOKE … CASCADE` also removes privileges that depended on them. Views combine with GRANT to expose only part of a table.""")],
         examples=[Ex("Row triggers", "AFTER INSERT ON Emp FOR EACH ROW inserts one audit row for each new employee. A single INSERT adds 4 employees. How many audit rows are added?", ["A row-level trigger fires once for every inserted row."], "**4**", verify=lambda: str(4)),
             Ex("Statement trigger", "The same trigger declared FOR EACH STATEMENT is fired by one INSERT that adds 4 rows. How many times does it fire?", ["A statement-level trigger fires once per statement, however many rows it changes."], "**1**", verify=lambda: "1"),
             Ex("Updatable view?", "Which view is updatable: V1 = SELECT eid, name FROM Emp WHERE dept = 'CS' or V2 = SELECT dept, AVG(sal) FROM Emp GROUP BY dept?", ["V1 maps each row to one base row.", "V2's rows are aggregates of several base rows."], "**V1**", verify=lambda: "V1"),
             Ex("GATE style: WITH CHECK OPTION", "V = SELECT * FROM Emp WHERE sal > 45 WITH CHECK OPTION. Through V, how many of these updates are accepted: SET sal = 70 for Asha, SET sal = 30 for Chitra?", ["Raising Asha's salary keeps her in the view.", "Lowering Chitra's below 45 would make her row leave the view, so it is rejected."], "**1**", verify=lambda: str(1))],
         traps=[("Views store data", "A normal view stores only its definition; it is evaluated when queried."),
                ("Statement versus row triggers", "A row trigger fires per row; a statement trigger once."),
                ("Updating aggregated views", "Rows of an aggregating view do not correspond to single base rows."),
                ("REVOKE and dependent grants", "Without CASCADE, a revoke that would leave dependent grants is rejected.")],
         quick=[("A row-level AFTER INSERT trigger on a 5-row insert fires", ["once", "5 times", "never", "twice"], 1, "Once per row."),
                ("Which view is typically not updatable?", ["A simple selection", "A view with GROUP BY", "A projection with the key", "A view with WHERE"], 1, "Aggregates have no single base row."),
                ("WITH CHECK OPTION prevents updates", ["that make a row leave the view", "of any column", "by the owner", "of the base table"], 0, "The row must stay visible.")],
         summary=["A view is a stored query; updatable only when each row maps to one base row.", "WITH CHECK OPTION keeps updated rows inside the view.", "Trigger = event + condition + action; BEFORE/AFTER, row or statement level; OLD and NEW rows.", "GRANT/REVOKE control privileges; WITH GRANT OPTION allows passing them on."],
         subs=["Triggers & views"], weight=2)

# ------------------------------------------------------------------------------------------------ 5.5
A.lesson("dbms-sql-prog", "Programmatic SQL: cursors, procedures and injection",
         key="Host programs use SQL through embedded SQL with cursors, call-level interfaces such as JDBC and ODBC, and stored procedures. A cursor hands out a multi-row result one row at a time; a prepared statement with parameters keeps user input out of the SQL text and prevents injection.",
         analogy=("📞", "Phoning the database", "The program is a caller and the DBMS a clerk. A cursor is asking for the next page of the answer; a prepared statement is a form with blanks that the caller fills with values, never with instructions."),
         defs=[("Cursor", "A handle to the result of a query that lets a program fetch its rows one at a time."),
               ("Stored procedure", "A named program kept and executed inside the database, called with parameters."),
               ("SQL injection", "An attack in which user input is built into the SQL text so that it changes the meaning of the statement.")],
         parts=[dict(h="Embedded SQL and cursors", md="""Embedded SQL puts statements inside a host language. A query that returns **one row** can be read `INTO` host variables; a query that returns **many rows** needs a cursor:

1. `DECLARE c CURSOR FOR SELECT …`
2. `OPEN c` (the query is executed)
3. `FETCH c INTO :x, :y` in a loop, until the status shows no more rows
4. `CLOSE c`

The mismatch between the set-at-a-time database and the row-at-a-time program is called the impedance mismatch. Status is returned in SQLSTATE/SQLCODE."""),
                 dict(h="Call-level interfaces and procedures", md="""JDBC and ODBC send SQL strings through a driver at run time (dynamic SQL), return a result set object and let the program step through it. **Stored procedures and functions** run next to the data, reduce network round trips and centralise business rules; a procedure may contain loops, conditions and cursors. A function returns a value and can be used in queries."""),
                 dict(h="Injection and prepared statements", md="""Building a query by string concatenation, `"SELECT * FROM U WHERE name='" + n + "'"`, lets input such as `' OR '1'='1` change the condition. A **prepared statement** with a placeholder `?` is parsed once and the value is bound later as **data**, so it cannot change the structure. Prepared statements are also faster when executed repeatedly.""")],
         examples=[Ex("Cursor steps", "In which order do the four cursor statements run: FETCH, OPEN, CLOSE, DECLARE? Give the order.", ["The cursor is declared first, then opened to run the query.", "Rows are fetched in a loop, and finally the cursor is closed."], "**DECLARE, OPEN, FETCH, CLOSE**", verify=lambda: "DECLARE, OPEN, FETCH, CLOSE"),
             Ex("Number of fetches", "A cursor over a query with 6 rows is processed with a loop that fetches until the status says no more rows. How many FETCH calls are made?", ["Six FETCH calls return rows.", "One more call reports that no row remains."], "**7**", verify=lambda: str(6 + 1)),
             Ex("Injection", "A login query is built as \"SELECT * FROM U WHERE name='\" + n + \"' AND pw='\" + p + \"'\". With n = admin'-- (and `--` starting a comment), which part of the condition is ignored? Answer the part.", ["The quote after admin closes the string and the comment marker hides the rest.", "The password test never executes."], "**the password condition**", verify=lambda: "the password condition"),
             Ex("GATE style: round trips", "A client must run a 3-statement sequence 100 times. With a stored procedure doing the 3 statements in one call, how many calls cross the network, against sending the statements individually?", ["Individually: 3 · 100 = 300 calls.", "With a stored procedure: 100 calls."], "**100** versus **300**.", verify=lambda: "%d versus %d" % (100, 3 * 100))],
         traps=[("Cursor and set-at-a-time", "A cursor processes one row at a time, which is slower than a set-oriented statement."),
                ("Concatenating user input", "It allows injection; use bound parameters."),
                ("Stored procedure versus function", "A function returns a value and can be used inside queries."),
                ("Forgetting CLOSE", "An open cursor holds resources.")],
         quick=[("A cursor is needed when a query returns", ["one row", "possibly many rows", "no rows", "only aggregates"], 1, "Rows are fetched one by one."),
                ("The best defence against SQL injection is", ["escaping quotes by hand", "prepared statements with bound parameters", "longer passwords", "triggers"], 1, "Data never becomes SQL."),
                ("The usual order of cursor use is", ["OPEN, DECLARE, FETCH", "DECLARE, OPEN, FETCH, CLOSE", "FETCH, OPEN", "CLOSE, OPEN"], 1, "Declare, open, fetch, close.")],
         summary=["Cursors fetch the rows of a multi-row result one at a time: DECLARE, OPEN, FETCH, CLOSE.", "Embedded SQL needs host variables and a status check; JDBC and ODBC use dynamic SQL.", "Stored procedures run in the database and cut network round trips.", "Prepared statements with bound parameters prevent SQL injection."],
         subs=["Programmatic SQL"], weight=2)
