"""Databases · chapters 4-5: SQL. Ground truth = SQLite; most families are also recomputed by an independent Python semantic model."""
import itertools
import math
import sqlite3
from collections import Counter, defaultdict

from content import dbmslib as D
from content.kit import *

S = "DBMS"
SQ, ASQ = "SQL Fundamentals", "Advanced SQL"
NAMES = ["Asha", "Ben", "Chitra", "Dev", "Esha", "Farid", "Gita", "Hari"]


def emp_db(r, nulls=False, ne=None, nd=None):
    nd = nd or r.randint(3, 4)
    ne = ne or r.randint(5, 7)
    Dept = [(d, "D%d" % d) for d in range(1, nd + 1)]
    Emp = []
    for i in range(ne):
        did = r.choice(list(range(1, nd)) + ([None] if nulls and r.random() < .25 else []))          # last department stays empty on purpose
        sal = r.choice([20, 30, 30, 40, 50, 60]) if not nulls or r.random() > .22 else None
        Emp.append((i + 1, NAMES[i], did, sal))
    c = D.new_conn(fk=False)
    D.load(c, "Dept", ["did", "dname"], Dept, ["INT", "TEXT"])
    D.load(c, "Emp", ["eid", "name", "did", "sal"], Emp, ["INT", "TEXT", "INT", "INT"])
    return c, Dept, Emp


def tshow(c, name):
    cur = c.execute("SELECT * FROM %s" % name)
    cols = [d[0] for d in cur.description]
    return D.fmt_rel(name, D.Rel(cols, cur.fetchall()))


def db_block(c, *names):
    return D.fenced(*[tshow(c, n) for n in names])


def result_block(rows, cols):
    return D.fmt_rel("Result", D.Rel(cols, rows)) if rows else "Result: (no rows)"


def q1(c, sql):
    return c.execute(sql).fetchall()


# ===== three-valued logic model (second method) =====
def and3(a, b):
    if a is False or b is False:
        return False
    return None if (a is None or b is None) else True


def or3(a, b):
    if a is True or b is True:
        return True
    return None if (a is None or b is None) else False


def not3(a):
    return None if a is None else (not a)


def cmp3(op, a, b):
    if a is None or b is None:
        return None
    return {"=": a == b, "<>": a != b, "<": a < b, ">": a > b, "<=": a <= b, ">=": a >= b}[op]


# ================================================================================================== 4.1 DDL & constraints
@gen(S, SQ, "DDL & constraints", n=60, diff="medium", marks=2)
def sql_ddl(r):
    """A table with PK / UNIQUE / NOT NULL / CHECK; a sequence of statements; count the rows that survive."""
    uniq = r.random() < .6
    chk = r.random() < .7
    pk_stmt = "id INT NOT NULL PRIMARY KEY"
    ddl = "CREATE TABLE T (\n  %s,\n  name TEXT NOT NULL,\n  code INT%s,\n  age INT%s\n);" % (pk_stmt, " UNIQUE" if uniq else "", " CHECK (age >= 0)" if chk else "")
    stmts = []
    for _ in range(r.randint(5, 7)):
        i = r.randint(1, 4)
        nm = r.choice(["'x'", "'y'", "NULL"]) if r.random() < .25 else "'z'"
        code = r.choice(["NULL", str(r.randint(1, 3))])
        age = r.choice(["NULL", "-1", str(r.randint(0, 40))])
        stmts.append("INSERT INTO T VALUES (%d, %s, %s, %s);" % (i, nm, code, age))
    c = sqlite3.connect(":memory:")
    c.execute(ddl.replace("\n", " "))
    ok_sql = []
    for st in stmts:
        try:
            c.execute(st)
            ok_sql.append(True)
        except sqlite3.IntegrityError:
            ok_sql.append(False)
    n_sql = c.execute("SELECT COUNT(*) FROM T").fetchone()[0]
    # Python model
    rows, ok_py, reasons = [], [], []
    for st in stmts:
        vals = st[st.index("(") + 1:st.rindex(")")].split(", ")
        i = int(vals[0])
        nm = None if vals[1] == "NULL" else vals[1]
        code = None if vals[2] == "NULL" else int(vals[2])
        age = None if vals[3] == "NULL" else int(vals[3])
        why1 = None
        if nm is None:
            why1 = "name is NULL (NOT NULL)"
        elif any(x[0] == i for x in rows):
            why1 = "duplicate primary key %d" % i
        elif uniq and code is not None and any(x[2] == code for x in rows):
            why1 = "duplicate UNIQUE code %d" % code
        elif chk and age is not None and not age >= 0:
            why1 = "CHECK (age >= 0) is FALSE for age %d" % age
        good = why1 is None
        ok_py.append(good)
        reasons.append(why1)
        if good:
            rows.append((i, nm, code, age))
    assert ok_py == ok_sql and len(rows) == n_sql
    why = []
    for st, good, row in zip(stmts, ok_py, range(len(stmts))):
        why.append("%d. %s → %s" % (row + 1, st[len("INSERT INTO T VALUES "):].rstrip(";"), "accepted" if good else "rejected: " + reasons[row]))
    rules = "PRIMARY KEY: unique and NOT NULL; NOT NULL on name"
    if uniq:
        rules += "; UNIQUE on code (several NULLs are allowed because NULL is not equal to NULL)"
    if chk:
        rules += "; CHECK (age >= 0) rejects only rows where the condition is FALSE - a NULL age gives UNKNOWN and passes"
    return nat(r, "Consider\n```\n%s\n```\nThe following statements are executed in order; a statement that violates a constraint is rejected and the rest continue.\n```\n%s\n```\nHow many rows does T contain at the end?" % (ddl, "\n".join(stmts)), n_sql,
               "Check each statement against the rules (%s).\n%s\nRows in T: %d." % (rules, "\n".join(why), n_sql))


# ================================================================================================== 4.2 select & filtering
@gen(S, SQ, "SELECT & filtering", n=80, diff="easy")
def sql_select(r):
    c, Dept, Emp = emp_db(r, ne=r.randint(6, 8))
    cond_pool = [("sal > 30", lambda e: e[3] > 30), ("sal BETWEEN 30 AND 50", lambda e: 30 <= e[3] <= 50), ("sal IN (20, 60)", lambda e: e[3] in (20, 60)),
                 ("did = 1 AND sal >= 40", lambda e: e[2] == 1 and e[3] >= 40), ("did = 2 OR sal = 20", lambda e: e[2] == 2 or e[3] == 20),
                 ("NOT (sal < 40)", lambda e: not e[3] < 40), ("name LIKE 'A%'", lambda e: e[1].startswith("A")), ("name LIKE '_e%'", lambda e: len(e[1]) > 1 and e[1][1] == "e"),
                 ("sal <> 30 AND did <> 1", lambda e: e[3] != 30 and e[2] != 1)]
    kind = r.choice(["count", "distinct", "orderlimit", "arith", "maxsal"])
    cond, f = r.choice(cond_pool)
    ctx = db_block(c, "Emp") + "\n(There are no NULLs in these tables.)\n"
    emp_ok = [e for e in Emp if f(e)]
    if kind == "count":
        n = q1(c, "SELECT COUNT(*) FROM Emp WHERE %s" % cond)[0][0]
        assert n == len(emp_ok)
        return nat(r, ctx + "SELECT COUNT(*) FROM Emp WHERE %s;\nWhat is the output?" % cond, n,
                   "Test the condition on every row. Rows satisfying it: %s. COUNT(*) = %d." % (", ".join(e[1] for e in emp_ok) or "none", n))
    if kind == "distinct":
        sql = "SELECT COUNT(*) FROM (SELECT DISTINCT did FROM Emp WHERE %s)" % cond
        n = q1(c, sql)[0][0]
        assert n == len({e[2] for e in emp_ok})
        return nat(r, ctx + "SELECT COUNT(*) FROM (SELECT DISTINCT did FROM Emp WHERE %s) AS t;\nWhat is the output?" % cond, n,
                   "The qualifying rows are %s with did values %s. DISTINCT keeps each did once: %s → %d." % (", ".join(e[1] for e in emp_ok) or "none", [e[2] for e in emp_ok], sorted({e[2] for e in emp_ok}), n))
    if kind == "orderlimit":
        k = r.randint(1, 3)
        rows = q1(c, "SELECT name FROM Emp ORDER BY sal DESC, name ASC LIMIT 1 OFFSET %d" % (k - 1))
        py = sorted(Emp, key=lambda e: (-e[3], e[1]))[k - 1][1]
        assert rows[0][0] == py
        return mcq(r, ctx + "SELECT name FROM Emp ORDER BY sal DESC, name ASC LIMIT 1 OFFSET %d;\nWhat is the output?" % (k - 1), py, [e[1] for e in Emp if e[1] != py][:6],
                   "Sort by salary descending (ties by name): %s. LIMIT 1 OFFSET %d skips the first %d row(s) and returns the next one: %s." % (", ".join("%s(%s)" % (e[1], e[3]) for e in sorted(Emp, key=lambda e: (-e[3], e[1]))), k - 1, k - 1, py))
    if kind == "arith":
        v = q1(c, "SELECT SUM(sal + 10) FROM Emp WHERE %s" % cond)[0][0]
        py = sum(e[3] + 10 for e in emp_ok) if emp_ok else None
        assert v == py
        if v is None:
            raise Skip()
        return nat(r, ctx + "SELECT SUM(sal + 10) FROM Emp WHERE %s;\nWhat is the output?" % cond, v,
                   "Qualifying rows: %s. Each contributes sal + 10: %s, which add up to %d." % (", ".join(e[1] for e in emp_ok), [e[3] + 10 for e in emp_ok], v))
    v = q1(c, "SELECT MAX(sal) FROM Emp WHERE %s" % cond)[0][0]
    py = max((e[3] for e in emp_ok), default=None)
    assert v == py
    if v is None:
        raise Skip()
    return nat(r, ctx + "SELECT MAX(sal) FROM Emp WHERE %s;\nWhat is the output?" % cond, v,
               "Filter first: %s. The largest salary among them is %d." % (", ".join("%s(%s)" % (e[1], e[3]) for e in emp_ok), v))


# ================================================================================================== 4.3 joins
JOINS = {
    "INNER JOIN": ("SELECT COUNT(*) FROM Emp e INNER JOIN Dept d ON e.did = d.did", "inner"),
    "LEFT JOIN": ("SELECT COUNT(*) FROM Emp e LEFT JOIN Dept d ON e.did = d.did", "left"),
    "RIGHT JOIN": ("SELECT COUNT(*) FROM Emp e RIGHT JOIN Dept d ON e.did = d.did", "right"),
    "FULL JOIN": ("SELECT COUNT(*) FROM Emp e FULL JOIN Dept d ON e.did = d.did", "full"),
    "CROSS JOIN": ("SELECT COUNT(*) FROM Emp e CROSS JOIN Dept d", "cross"),
}


def join_py(kind, Emp, Dept):
    if kind == "cross":
        return len(Emp) * len(Dept)
    inner = sum(1 for e in Emp for d in Dept if e[2] is not None and e[2] == d[0])
    lonely_e = sum(1 for e in Emp if not any(e[2] is not None and e[2] == d[0] for d in Dept))
    lonely_d = sum(1 for d in Dept if not any(e[2] == d[0] for e in Emp))
    return {"inner": inner, "left": inner + lonely_e, "right": inner + lonely_d, "full": inner + lonely_e + lonely_d}[kind]


@gen(S, SQ, "Joins in SQL", n=90, diff="medium")
def sql_joins(r):
    c, Dept, Emp = emp_db(r, nulls=True)
    kind = r.choice(["type", "type", "on_vs_where", "self", "natural", "filter_outer"])
    ctx = db_block(c, "Emp", "Dept") + "\n"
    if kind == "type":
        jn = r.choice(list(JOINS))
        sql, key = JOINS[jn]
        got = q1(c, sql)[0][0]
        assert got == join_py(key, Emp, Dept)
        inner = join_py("inner", Emp, Dept)
        ue = sum(1 for e in Emp if not any(e[2] is not None and e[2] == d[0] for d in Dept))
        ud = sum(1 for d in Dept if not any(e[2] == d[0] for e in Emp))
        extra = {"inner": "", "cross": "", "left": " Employees with no matching department (did NULL or unmatched): %d, each added once with NULLs." % ue, "right": " Departments with no employee: %d, each added once with NULLs." % ud, "full": " Unmatched employees: %d and unmatched departments: %d are both added once with NULLs." % (ue, ud)}[key]
        return nat(r, ctx + sql.replace("COUNT(*)", "COUNT(*)") + ";\nWhat is the output?", got,
                   ("Matching pairs on did (NULL never equals anything): %d." % inner if key != "cross" else "Every employee pairs with every department: %d × %d." % (len(Emp), len(Dept))) + extra + " Total = %d." % got)
    if kind == "on_vs_where":
        x = r.choice([30, 40])
        a = q1(c, "SELECT COUNT(*) FROM Dept d LEFT JOIN Emp e ON e.did = d.did AND e.sal > %d" % x)[0][0]
        b = q1(c, "SELECT COUNT(*) FROM Dept d LEFT JOIN Emp e ON e.did = d.did WHERE e.sal > %d" % x)[0][0]
        pa = sum(max(1, sum(1 for e in Emp if e[2] == d[0] and e[3] is not None and e[3] > x)) for d in Dept)
        pb = sum(1 for d in Dept for e in Emp if e[2] == d[0] and e[3] is not None and e[3] > x)
        assert (a, b) == (pa, pb)
        which = r.choice(["on", "where"])
        sql = "SELECT COUNT(*) FROM Dept d LEFT JOIN Emp e ON e.did = d.did %s e.sal > %d" % ("AND" if which == "on" else "WHERE", x)
        return nat(r, ctx + sql + ";\nWhat is the output?", a if which == "on" else b,
                   ("A condition in ON is part of the join: a department with no employee earning more than %d is still kept once with NULLs. Departments: %d, rows = Σ max(1, matches) = %d." % (x, len(Dept), a)
                    if which == "on" else
                    "The LEFT JOIN first keeps every department (with NULLs when nothing matches); then WHERE e.sal > %d is applied to the joined rows, and the NULL-padded rows fail it (NULL > %d is unknown). Only real matches survive: %d." % (x, x, b)))
    if kind == "self":
        n = q1(c, "SELECT COUNT(*) FROM Emp a, Emp b WHERE a.did = b.did AND a.eid < b.eid")[0][0]
        grp = Counter(e[2] for e in Emp if e[2] is not None)
        assert n == sum(k * (k - 1) // 2 for k in grp.values())
        return nat(r, ctx + "SELECT COUNT(*) FROM Emp a, Emp b WHERE a.did = b.did AND a.eid < b.eid;\nWhat is the output?", n,
                   "The self-join pairs employees in the same department with the smaller eid first, i.e. each unordered pair once. Group sizes by did: %s, so Σ C(k, 2) = %d." % (dict(sorted(grp.items())), n))
    if kind == "natural":
        n = q1(c, "SELECT COUNT(*) FROM Emp NATURAL JOIN Dept")[0][0]
        assert n == join_py("inner", Emp, Dept)
        return nat(r, ctx + "SELECT COUNT(*) FROM Emp NATURAL JOIN Dept;\nWhat is the output?", n,
                   "NATURAL JOIN joins on the attributes with the same name in both tables: here did (Emp has no dname, so only did is common). It is the inner join on did: %d rows." % n)
    n = q1(c, "SELECT COUNT(*) FROM Dept d LEFT JOIN Emp e ON e.did = d.did WHERE e.eid IS NULL")[0][0]
    assert n == sum(1 for d in Dept if not any(e[2] == d[0] for e in Emp))
    return nat(r, ctx + "SELECT COUNT(*) FROM Dept d LEFT JOIN Emp e ON e.did = d.did WHERE e.eid IS NULL;\nWhat is the output?", n,
               "A left join keeps every department; the rows where the employee side is all NULL are the departments with no employee (the 'anti-join' pattern). Departments with no employee: %d." % n)


# ================================================================================================== 4.4 aggregation
@gen(S, SQ, "Aggregation & grouping", n=90, diff="medium")
def sql_agg(r):
    nulls = r.random() < .5
    c, Dept, Emp = emp_db(r, nulls=nulls, ne=r.randint(6, 8))
    kind = r.choice(["count_star_col", "avg", "group_count", "having", "where_vs_having", "distinct_agg", "max_group"])
    ctx = db_block(c, "Emp") + "\n"
    sals = [e[3] for e in Emp if e[3] is not None]
    if kind == "count_star_col":
        col = r.choice(["*", "sal", "did", "DISTINCT sal"])
        got = q1(c, "SELECT COUNT(%s) FROM Emp" % col)[0][0]
        py = {"*": len(Emp), "sal": len(sals), "did": sum(1 for e in Emp if e[2] is not None), "DISTINCT sal": len(set(sals))}[col]
        assert got == py
        return nat(r, ctx + "SELECT COUNT(%s) FROM Emp;\nWhat is the output?" % col, got,
                   {"*": "COUNT(*) counts rows, NULLs or not: %d." % len(Emp), "sal": "COUNT(sal) counts the non-NULL salaries: %d of %d rows." % (len(sals), len(Emp)),
                    "did": "COUNT(did) counts the rows where did is not NULL: %d." % got, "DISTINCT sal": "Distinct non-NULL salaries: %s → %d." % (sorted(set(sals)), got)}[col])
    if kind == "avg":
        v = q1(c, "SELECT AVG(sal) FROM Emp")[0][0]
        py = sum(sals) / len(sals) if sals else None
        if v is None:
            raise Skip()
        assert abs(v - py) < 1e-9
        v2 = sum(e[3] or 0 for e in Emp) / len(Emp)
        return nat(r, ctx + "SELECT AVG(sal) FROM Emp;\nWhat is the output (up to 2 decimals)?", round(v, 2),
                   "AVG ignores NULLs: it divides by the number of NON-NULL values. Non-NULL salaries: %s (sum %d, count %d), so AVG = %s. (Treating NULL as 0 would wrongly give %s.)" % (sals, sum(sals), len(sals), round(v, 2), round(v2, 2)), tol=0.01)
    if kind == "group_count":
        n = q1(c, "SELECT COUNT(*) FROM (SELECT did FROM Emp GROUP BY did)")[0][0]
        py = len({e[2] for e in Emp})
        assert n == py
        return nat(r, ctx + "SELECT COUNT(*) FROM (SELECT did FROM Emp GROUP BY did) t;\nWhat is the output?", n,
                   "GROUP BY forms one group per distinct did value, and all NULLs form ONE group of their own. Distinct values of did: %s → %d groups." % (sorted({e[2] for e in Emp}, key=lambda v: (v is None, v)), n))
    if kind == "having":
        k = r.choice([2, 3])
        rows = q1(c, "SELECT did, COUNT(*) FROM Emp GROUP BY did HAVING COUNT(*) >= %d" % k)
        cnt = Counter(e[2] for e in Emp)
        assert {(d, n) for d, n in rows} == {(d, n) for d, n in cnt.items() if n >= k}
        return nat(r, ctx + "SELECT did, COUNT(*) FROM Emp GROUP BY did HAVING COUNT(*) >= %d;\nHow many rows are returned?" % k, len(rows),
                   "Group sizes: %s. HAVING keeps the groups with at least %d rows: %d group(s)." % (", ".join("did=%s → %d" % (d, n) for d, n in sorted(cnt.items(), key=lambda t: (t[0] is None, t[0]))), k, len(rows)))
    if kind == "where_vs_having":
        x = r.choice([30, 40])
        a = q1(c, "SELECT COUNT(*) FROM (SELECT did FROM Emp WHERE sal > %d GROUP BY did)" % x)[0][0]
        b = q1(c, "SELECT COUNT(*) FROM (SELECT did FROM Emp GROUP BY did HAVING MAX(sal) > %d)" % x)[0][0]
        py = len({e[2] for e in Emp if e[3] is not None and e[3] > x})
        assert a == b == py
        return nat(r, ctx + "SELECT COUNT(*) FROM (SELECT did FROM Emp WHERE sal > %d GROUP BY did) t;\nWhat is the output?" % x, a,
                   "WHERE filters ROWS before grouping: rows with sal > %d are %s; their did values form the groups: %s → %d. (HAVING MAX(sal) > %d gives the same groups here.)" % (x, [e[1] for e in Emp if e[3] is not None and e[3] > x], sorted({e[2] for e in Emp if e[3] is not None and e[3] > x}, key=lambda v: (v is None, v)), a, x))
    if kind == "distinct_agg":
        got = q1(c, "SELECT SUM(DISTINCT sal) FROM Emp")[0][0]
        py = sum(set(sals)) if sals else None
        if got is None:
            raise Skip()
        assert got == py
        return nat(r, ctx + "SELECT SUM(DISTINCT sal) FROM Emp;\nWhat is the output?", got,
                   "DISTINCT removes duplicate salary VALUES before summing: %s (NULL ignored) → %d, whereas SUM(sal) would give %d." % (sorted(set(sals)), got, sum(sals)))
    rows = q1(c, "SELECT did, MAX(sal) FROM Emp GROUP BY did ORDER BY MAX(sal) DESC, did LIMIT 1")
    py = max(((d, max([e[3] for e in Emp if e[2] == d and e[3] is not None] or [-1])) for d in {e[2] for e in Emp}), key=lambda t: (t[1], -(t[0] if t[0] is not None else 99)))
    if rows[0][1] is None:
        raise Skip()
    return nat(r, ctx + "SELECT MAX(sal) FROM (SELECT did, MAX(sal) AS sal FROM Emp GROUP BY did) t;\nWhat is the output?", rows[0][1],
               "Per-group maxima: %s. The outer MAX picks the largest of them: %d (it is simply the overall maximum salary)." % (", ".join("did=%s → %s" % ("NULL" if d is None else d, m) for d, m in q1(c, "SELECT did, MAX(sal) FROM Emp GROUP BY did")), rows[0][1]))


# ================================================================================================== 4.5 set operations
@gen(S, SQ, "Set operations & duplicates", n=60, diff="easy")
def sql_setops(r):
    c = D.new_conn(fk=False)
    A = [(r.randint(1, 4),) for _ in range(r.randint(4, 6))]
    B = [(r.randint(1, 4),) for _ in range(r.randint(3, 5))]
    D.load(c, "A", ["x"], A)
    D.load(c, "B", ["x"], B)
    op = r.choice(["UNION", "UNION ALL", "INTERSECT", "EXCEPT"])
    got = q1(c, "SELECT COUNT(*) FROM (SELECT x FROM A %s SELECT x FROM B)" % op)[0][0]
    ca, cb = Counter(a[0] for a in A), Counter(b[0] for b in B)
    py = {"UNION": len(set(ca) | set(cb)), "UNION ALL": len(A) + len(B), "INTERSECT": len(set(ca) & set(cb)), "EXCEPT": len(set(ca) - set(cb))}[op]
    assert got == py
    ctx = D.fenced("A.x  : " + ", ".join(str(a[0]) for a in A), "B.x  : " + ", ".join(str(b[0]) for b in B)) + "\n"
    return nat(r, ctx + "SELECT COUNT(*) FROM (SELECT x FROM A %s SELECT x FROM B) t;\nWhat is the output?" % op, got,
               {"UNION": "UNION returns each distinct value once: values in A ∪ B = %s → %d." % (sorted(set(ca) | set(cb)), got),
                "UNION ALL": "UNION ALL keeps every row of both inputs, duplicates included: %d + %d = %d." % (len(A), len(B), got),
                "INTERSECT": "INTERSECT returns the distinct values found in both: %s → %d." % (sorted(set(ca) & set(cb)), got),
                "EXCEPT": "EXCEPT returns the distinct values of A that do not occur in B: %s → %d." % (sorted(set(ca) - set(cb)), got)}[op])


# ================================================================================================== 5.1 NULLs and three-valued logic
@gen(S, ASQ, "NULLs & three-valued logic", n=90, diff="hard", marks=2)
def sql_null(r):
    kind = r.choice(["expr", "expr", "count_cmp", "null_arith", "not_in_null", "coalesce"])
    c = sqlite3.connect(":memory:")
    if kind == "expr":
        vals = [None, True, False]
        a, b = r.choice(vals), r.choice(vals)
        op = r.choice(["AND", "OR"])
        neg = r.random() < .3
        sa = {None: "NULL", True: "TRUE", False: "FALSE"}
        expr = "%s %s %s" % (sa[a], op, sa[b])
        py = and3(a, b) if op == "AND" else or3(a, b)
        if neg:
            expr = "NOT (%s)" % expr
            py = not3(py)
        got = c.execute("SELECT %s" % expr).fetchone()[0]
        got = None if got is None else bool(got)
        assert got == py
        ans = {None: "UNKNOWN (NULL)", True: "TRUE", False: "FALSE"}[py]
        return mcq(r, "In SQL, the condition  %s  evaluates to" % expr, ans, [x for x in ["TRUE", "FALSE", "UNKNOWN (NULL)"] if x != ans] + ["an error"],
                   "Three-valued logic: AND is FALSE if either side is FALSE, otherwise UNKNOWN if either side is UNKNOWN; OR is TRUE if either side is TRUE, otherwise UNKNOWN if either is UNKNOWN; NOT UNKNOWN is UNKNOWN. Here %s%s gives %s." % (
                   "%s %s %s" % (sa[a], op, sa[b]), " and then NOT" if neg else "", ans))
    D.load(c, "T", ["a", "b"], [(r.choice([1, 2, 3, None]), r.choice([1, 2, 3, None])) for _ in range(r.randint(5, 7))])
    rows = c.execute("SELECT * FROM T").fetchall()
    ctx = D.fenced(D.fmt_rel("T", D.Rel(["a", "b"], rows))) + "\n"
    if kind == "count_cmp":
        cond, f = r.choice([("a = b", lambda a, b: cmp3("=", a, b)), ("a <> b", lambda a, b: cmp3("<>", a, b)), ("a < b OR a >= b", lambda a, b: or3(cmp3("<", a, b), cmp3(">=", a, b))),
                            ("NOT (a = b)", lambda a, b: not3(cmp3("=", a, b))), ("a = a", lambda a, b: cmp3("=", a, a)), ("a IS NULL OR b IS NULL", lambda a, b: a is None or b is None)])
        got = c.execute("SELECT COUNT(*) FROM T WHERE %s" % cond).fetchone()[0]
        py = sum(1 for a, b in set(map(tuple, [])) or [(x[0], x[1]) for x in rows] if f(a, b) is True)
        assert got == py
        hit = [(a, b) for a, b in rows if f(a, b) is True]
        return nat(r, ctx + "SELECT COUNT(*) FROM T WHERE %s;\nWhat is the output?" % cond, got,
                   "A row is returned only when the condition is TRUE; FALSE and UNKNOWN rows are dropped. Rows making it TRUE: %s → %d. (Any comparison with NULL is UNKNOWN, including NULL = NULL; test for NULL with IS NULL.)" % (("{" + ", ".join("(%s, %s)" % tuple("NULL" if v is None else v for v in h) for h in hit) + "}") if hit else "none", got))
    if kind == "null_arith":
        got = c.execute("SELECT SUM(a + b) FROM T").fetchone()[0]
        py = sum(a + b for a, b in [(x[0], x[1]) for x in rows] if a is not None and b is not None) if any(x[0] is not None and x[1] is not None for x in rows) else None
        if got is None:
            raise Skip()
        assert got == py
        return nat(r, ctx + "SELECT SUM(a + b) FROM T;\nWhat is the output?", got,
                   "a + b is NULL whenever either operand is NULL, and SUM then ignores those NULL results. Rows with both values present: %s, giving sums %s → %d." % ([(a, b) for a, b in rows if a is not None and b is not None], [a + b for a, b in rows if a is not None and b is not None], got))
    if kind == "not_in_null":
        D.load(c, "U", ["x"], [(r.choice([1, 2, 3, 4, None]),) for _ in range(r.randint(3, 4))])
        urows = [x[0] for x in c.execute("SELECT x FROM U").fetchall()]
        got = c.execute("SELECT COUNT(*) FROM T WHERE a NOT IN (SELECT x FROM U)").fetchone()[0]
        has_null = None in urows
        py = 0 if has_null else sum(1 for a, b in [(x[0], x[1]) for x in rows] if a is not None and a not in urows)
        assert got == py
        ctx2 = ctx + D.fenced(D.fmt_rel("U", D.Rel(["x"], [(v,) for v in urows]))) + "\n"
        return nat(r, ctx2 + "SELECT COUNT(*) FROM T WHERE a NOT IN (SELECT x FROM U);\nWhat is the output?", got,
                   ("U contains a NULL, so for every row a NOT IN (…, NULL) is either FALSE or UNKNOWN, never TRUE: the result is 0." if has_null else
                    "U has no NULL. A row qualifies when a is not NULL and a does not occur in %s: %d row(s). (Rows with a = NULL give UNKNOWN and are dropped.)" % (sorted(set(urows)), got)))
    got = c.execute("SELECT COUNT(*) FROM T WHERE COALESCE(a, 0) = COALESCE(b, 0)").fetchone()[0]
    py = sum(1 for a, b in [(x[0], x[1]) for x in rows] if (a or 0) == (b or 0))
    assert got == py
    return nat(r, ctx + "SELECT COUNT(*) FROM T WHERE COALESCE(a, 0) = COALESCE(b, 0);\nWhat is the output?", got,
               "COALESCE(x, 0) replaces NULL by 0, so two NULLs (or NULL and 0) now compare equal. Rows with equal coalesced values: %s → %d." % ([(a, b) for a, b in rows if (a or 0) == (b or 0)], got))


# ================================================================================================== 5.2 subqueries
@gen(S, ASQ, "Subqueries", n=100, diff="hard", marks=2)
def sql_sub(r):
    c, Dept, Emp = emp_db(r, nulls=False, ne=r.randint(6, 8))
    ctx = db_block(c, "Emp", "Dept") + "\n(No NULLs.)\n"
    kind = r.choice(["in", "not_in", "exists", "not_exists", "scalar_max", "corr_avg", "all", "any", "nested_count", "corr_rank"])
    sal = lambda d: [e[3] for e in Emp if e[2] == d]
    if kind == "in":
        sql = "SELECT COUNT(*) FROM Emp WHERE did IN (SELECT did FROM Dept WHERE dname = 'D2' OR dname = 'D3')"
        py = sum(1 for e in Emp if e[2] in (2, 3))
        why = "The subquery returns the did values of departments D2 and D3 = (2, 3). Employees with did in that list: %s." % [e[1] for e in Emp if e[2] in (2, 3)]
    elif kind == "not_in":
        sql = "SELECT COUNT(*) FROM Dept WHERE did NOT IN (SELECT did FROM Emp)"
        py = sum(1 for d in Dept if d[0] not in {e[2] for e in Emp})
        why = "Department ids that appear in Emp: %s. Departments NOT in that list: %s." % (sorted({e[2] for e in Emp}), [d[1] for d in Dept if d[0] not in {e[2] for e in Emp}])
    elif kind == "exists":
        sql = "SELECT COUNT(*) FROM Dept d WHERE EXISTS (SELECT * FROM Emp e WHERE e.did = d.did AND e.sal >= 50)"
        py = sum(1 for d in Dept if any(e[2] == d[0] and e[3] >= 50 for e in Emp))
        why = "For each department test whether at least one of its employees earns ≥ 50: %s." % ", ".join("%s → %s" % (d[1], any(e[2] == d[0] and e[3] >= 50 for e in Emp)) for d in Dept)
    elif kind == "not_exists":
        sql = "SELECT COUNT(*) FROM Dept d WHERE NOT EXISTS (SELECT * FROM Emp e WHERE e.did = d.did AND e.sal < 30)"
        py = sum(1 for d in Dept if not any(e[2] == d[0] and e[3] < 30 for e in Emp))
        why = "A department qualifies when it has NO employee earning below 30 (departments with no employees qualify trivially): %s." % ", ".join("%s → %s" % (d[1], not any(e[2] == d[0] and e[3] < 30 for e in Emp)) for d in Dept)
    elif kind == "scalar_max":
        sql = "SELECT COUNT(*) FROM Emp WHERE sal = (SELECT MAX(sal) FROM Emp)"
        m = max(e[3] for e in Emp)
        py = sum(1 for e in Emp if e[3] == m)
        why = "The scalar subquery returns MAX(sal) = %d. Employees earning exactly that: %s." % (m, [e[1] for e in Emp if e[3] == m])
    elif kind == "corr_avg":
        sql = "SELECT COUNT(*) FROM Emp e WHERE sal > (SELECT AVG(sal) FROM Emp x WHERE x.did = e.did)"
        py = sum(1 for e in Emp if e[3] > sum(sal(e[2])) / len(sal(e[2])))
        why = "The correlated subquery recomputes the average of the employee's own department. Department averages: %s. Employees above their own average: %s." % (
            {d: round(sum(sal(d)) / len(sal(d)), 2) for d in sorted({e[2] for e in Emp})}, [e[1] for e in Emp if e[3] > sum(sal(e[2])) / len(sal(e[2]))])
    elif kind == "all":
        sql = "SELECT COUNT(*) FROM Emp WHERE sal > ALL (SELECT sal FROM Emp WHERE did = 1)"
        base = sal(1)
        py = sum(1 for e in Emp if all(e[3] > v for v in base))
        # SQLite has no ALL; equivalent for a non-empty subquery without NULLs is  > (SELECT MAX(...))
        eq = c.execute("SELECT COUNT(*) FROM Emp WHERE sal > (SELECT MAX(sal) FROM Emp WHERE did = 1)").fetchone()[0] if base else len(Emp)
        assert eq == py
        sql_print = sql
        why = "sal > ALL(…) means greater than every value returned. The subquery gives %s (department 1), so the employee must exceed its maximum %s: %s." % (base, max(base) if base else "(empty: ALL is then true for everyone)", [e[1] for e in Emp if all(e[3] > v for v in base)])
        return nat(r, ctx + sql + ";\nWhat is the output?", py, why + " Count = %d." % py)
    elif kind == "any":
        sql = "SELECT COUNT(*) FROM Emp WHERE sal < ANY (SELECT sal FROM Emp WHERE did = 2)"
        base = sal(2)
        py = sum(1 for e in Emp if any(e[3] < v for v in base))
        eq = c.execute("SELECT COUNT(*) FROM Emp WHERE sal < (SELECT MAX(sal) FROM Emp WHERE did = 2)").fetchone()[0] if base else 0
        assert eq == py
        why = "sal < ANY(…) means smaller than at least one returned value, i.e. smaller than the maximum. Department 2 salaries: %s (max %s). Qualifying employees: %s." % (base, max(base) if base else "none", [e[1] for e in Emp if any(e[3] < v for v in base)])
        return nat(r, ctx + sql + ";\nWhat is the output?", py, why + " Count = %d." % py)
    elif kind == "nested_count":
        sql = "SELECT COUNT(*) FROM Dept WHERE did IN (SELECT did FROM Emp GROUP BY did HAVING COUNT(*) >= 2)"
        cnt = Counter(e[2] for e in Emp)
        py = sum(1 for d in Dept if cnt.get(d[0], 0) >= 2)
        why = "The inner query returns the departments having at least two employees: %s. Departments in that list: %d." % ([d for d, n in sorted(cnt.items()) if n >= 2], py)
    else:
        sql = "SELECT COUNT(*) FROM Emp e WHERE (SELECT COUNT(*) FROM Emp x WHERE x.sal > e.sal) < 2"
        py = sum(1 for e in Emp if sum(1 for x in Emp if x[3] > e[3]) < 2)
        why = "For each employee the subquery counts how many employees earn MORE; employees with fewer than two such colleagues are in the top-2 salaries (ties included). Counts: %s." % {e[1]: sum(1 for x in Emp if x[3] > e[3]) for e in Emp}
    got = c.execute(sql).fetchone()[0]
    assert got == py, (kind, got, py)
    return nat(r, ctx + sql + ";\nWhat is the output?", got, why + " Count = %d." % got)


# ================================================================================================== 5.3 classic patterns
PATTERNS = [
    ("the second highest distinct salary", "SELECT MAX(sal) FROM Emp WHERE sal < (SELECT MAX(sal) FROM Emp)", lambda Emp, Dept: sorted({e[3] for e in Emp})[-2] if len({e[3] for e in Emp}) > 1 else None),
    ("the number of departments that have NO employee", "SELECT COUNT(*) FROM Dept d WHERE NOT EXISTS (SELECT 1 FROM Emp e WHERE e.did = d.did)", lambda Emp, Dept: sum(1 for d in Dept if not any(e[2] == d[0] for e in Emp))),
    ("the number of employees earning more than the average salary of ALL employees", "SELECT COUNT(*) FROM Emp WHERE sal > (SELECT AVG(sal) FROM Emp)", lambda Emp, Dept: sum(1 for e in Emp if e[3] > sum(x[3] for x in Emp) / len(Emp))),
    ("the number of salary values shared by two or more employees", "SELECT COUNT(*) FROM (SELECT sal FROM Emp GROUP BY sal HAVING COUNT(*) > 1)", lambda Emp, Dept: sum(1 for v, n in Counter(e[3] for e in Emp).items() if n > 1)),
    ("the number of departments in which EVERY employee earns at least 30 (departments with no employees excluded)", "SELECT COUNT(*) FROM Dept d WHERE EXISTS (SELECT 1 FROM Emp e WHERE e.did = d.did) AND NOT EXISTS (SELECT 1 FROM Emp e WHERE e.did = d.did AND e.sal < 30)",
     lambda Emp, Dept: sum(1 for d in Dept if any(e[2] == d[0] for e in Emp) and not any(e[2] == d[0] and e[3] < 30 for e in Emp))),
    ("the number of employees who earn the highest salary in their own department", "SELECT COUNT(*) FROM Emp e WHERE sal = (SELECT MAX(sal) FROM Emp x WHERE x.did = e.did)", lambda Emp, Dept: sum(1 for e in Emp if e[3] == max(x[3] for x in Emp if x[2] == e[2]))),
    ("the number of departments whose total salary exceeds 100", "SELECT COUNT(*) FROM (SELECT did FROM Emp GROUP BY did HAVING SUM(sal) > 100)", lambda Emp, Dept: sum(1 for d in {e[2] for e in Emp} if sum(e[3] for e in Emp if e[2] == d) > 100)),
]


@gen(S, ASQ, "Classic query patterns", n=70, diff="hard", marks=2)
def sql_patterns(r):
    for _ in range(20):
        c, Dept, Emp = emp_db(r, ne=r.randint(6, 8))
        i = r.randrange(len(PATTERNS))
        desc, sql, py = PATTERNS[i]
        want = py(Emp, Dept)
        if want is None:
            continue
        got = c.execute(sql).fetchone()[0]
        assert abs(got - want) < 1e-9, (desc, got, want)
        ctx = db_block(c, "Emp", "Dept") + "\n(No NULLs.)\n"
        pat = {0: "Remove the maximum first, then take the maximum of what is left.", 1: "NOT EXISTS (anti-join) finds the rows with no match - unlike NOT IN it is not affected by NULLs.",
               2: "A scalar subquery in WHERE is evaluated once and compared with each row.", 3: "GROUP BY the column and keep groups with COUNT(*) > 1 to find duplicates.",
               4: "'For all' is written as NOT EXISTS a counter-example; add EXISTS if empty groups must be excluded.", 5: "A correlated subquery recomputes the maximum for each employee's own department.",
               6: "HAVING filters whole groups using an aggregate."}[i]
        return nat(r, ctx + "The following query returns %s:\n```\n%s;\n```\nWhat is the output?" % (desc, sql), got,
                   "%s Evaluating on the data above gives %s." % (pat, got))
    raise Skip()


@gen(S, ASQ, "Which query is correct", n=40, diff="hard", marks=2)
def sql_which(r):
    """Four SQL candidates for one English request; the correct one is checked against a Python reference on 300 random databases
    and every wrong one is shown to fail on at least one of them."""
    tasks = [
        ("the departments that have at least one employee earning more than 40",
         lambda Emp, Dept: {d[0] for d in Dept if any(e[2] == d[0] and e[3] > 40 for e in Emp)},
         "SELECT did FROM Dept d WHERE EXISTS (SELECT 1 FROM Emp e WHERE e.did = d.did AND e.sal > 40)",
         ["SELECT did FROM Dept d WHERE NOT EXISTS (SELECT 1 FROM Emp e WHERE e.did = d.did AND e.sal <= 40)", "SELECT did FROM Dept WHERE did IN (SELECT did FROM Emp WHERE sal < 40)", "SELECT did FROM Emp GROUP BY did HAVING MIN(sal) > 40"],
         "EXISTS with the condition inside the subquery tests 'at least one'. NOT EXISTS ... sal <= 40 means 'all earn more than 40' (and is true for empty departments); the IN version uses the wrong comparison; MIN(sal) > 40 also means 'all'."),
        ("the departments in which every employee earns more than 40 (departments with no employees do not count)",
         lambda Emp, Dept: {d[0] for d in Dept if any(e[2] == d[0] for e in Emp) and all(e[3] > 40 for e in Emp if e[2] == d[0])},
         "SELECT did FROM Emp GROUP BY did HAVING MIN(sal) > 40",
         ["SELECT did FROM Emp WHERE sal > 40 GROUP BY did", "SELECT did FROM Emp GROUP BY did HAVING MAX(sal) > 40", "SELECT did FROM Dept WHERE did NOT IN (SELECT did FROM Emp WHERE sal > 40)"],
         "'Every employee earns more than 40' ⇔ the MINIMUM salary of the group exceeds 40. WHERE sal > 40 only finds departments with at least one such employee; MAX(sal) > 40 means 'someone'; the last query returns departments with nobody above 40."),
        ("the employees who earn strictly more than the average salary of their own department",
         lambda Emp, Dept: {e[0] for e in Emp if e[3] > sum(x[3] for x in Emp if x[2] == e[2]) / len([1 for x in Emp if x[2] == e[2]])},
         "SELECT eid FROM Emp e WHERE sal > (SELECT AVG(sal) FROM Emp x WHERE x.did = e.did)",
         ["SELECT eid FROM Emp WHERE sal > (SELECT AVG(sal) FROM Emp)", "SELECT eid FROM Emp WHERE sal > (SELECT AVG(sal) FROM Emp GROUP BY did)", "SELECT eid FROM Emp e WHERE sal > ANY (SELECT AVG(sal) FROM Emp GROUP BY did)"],
         "The comparison must be against the average of the SAME department as the outer row, which needs a correlated subquery (x.did = e.did). The other versions compare with the overall average, or use a subquery returning several rows."),
    ]
    desc, ref, good, bad, why = r.choice(tasks)
    rr = __import__("random").Random(11)
    dbs = []
    for _ in range(250):
        c, Dept, Emp = emp_db(rr, ne=rr.randint(3, 8))
        dbs.append((c, Dept, Emp))
    good_ok = True
    for c, Dept, Emp in dbs:
        try:
            got = {t[0] for t in c.execute(good).fetchall()}
        except sqlite3.OperationalError:
            good_ok = False
            break
        if got != ref(Emp, Dept):
            good_ok = False
            break
    assert good_ok, desc
    for b in bad:
        diff = False
        for c, Dept, Emp in dbs:
            try:
                got = {t[0] for t in c.execute(b).fetchall()}
            except sqlite3.OperationalError:
                got = "error"
            if got != ref(Emp, Dept):
                diff = True
                break
        assert diff, b
    return mcq(r, "Which of the following SQL queries returns " + desc + "?\n(Emp(eid, name, did, sal), Dept(did, dname).)", good, bad, why)


# ================================================================================================== 5.4 triggers & views
@gen(S, ASQ, "Triggers & views", n=40, diff="hard", marks=2)
def sql_trigger(r):
    kind = r.choice(["audit", "view_agg", "cascade_trigger", "before_abort"])
    c = sqlite3.connect(":memory:")
    if kind == "audit":
        k = r.randint(3, 6)
        c.executescript("CREATE TABLE Acct(id INT, bal INT); CREATE TABLE Log(id INT);\nCREATE TRIGGER t AFTER UPDATE ON Acct WHEN NEW.bal < OLD.bal BEGIN INSERT INTO Log VALUES (NEW.id); END;")
        bals = [(i, r.choice([100, 200, 300])) for i in range(1, k + 1)]
        c.executemany("INSERT INTO Acct VALUES(?,?)", bals)
        delta = r.choice([-50, 50, -150])
        c.execute("UPDATE Acct SET bal = bal + (%d) WHERE bal >= 200" % delta)
        n = c.execute("SELECT COUNT(*) FROM Log").fetchone()[0]
        hit = [b for b in bals if b[1] >= 200]
        py = len(hit) if delta < 0 else 0
        assert n == py
        return nat(r, "```\nCREATE TABLE Acct(id INT, bal INT);\nCREATE TABLE Log(id INT);\nCREATE TRIGGER t AFTER UPDATE ON Acct\n  WHEN NEW.bal < OLD.bal\n  BEGIN INSERT INTO Log VALUES (NEW.id); END;\n```\nAcct contains the rows %s.\nThe statement  UPDATE Acct SET bal = bal + (%d) WHERE bal >= 200;  is executed. How many rows does Log contain afterwards?" % (D.rows_str(bals), delta), n,
                   "The UPDATE changes the %d row(s) with bal >= 200. The trigger fires once per modified row and logs it only when the NEW balance is smaller than the OLD one. %s Log rows: %d." % (len(hit), "The change %+d decreases the balance, so every changed row is logged." % delta if delta < 0 else "The change +%d increases the balance, so the WHEN condition is false and nothing is logged." % delta, n))
    if kind == "view_agg":
        c.executescript("CREATE TABLE Emp(did INT, sal INT); CREATE VIEW V AS SELECT did, SUM(sal) AS tot FROM Emp GROUP BY did;")
        rows = [(r.randint(1, 3), r.choice([10, 20, 30])) for _ in range(r.randint(5, 7))]
        c.executemany("INSERT INTO Emp VALUES(?,?)", rows)
        x = r.choice([20, 30, 40])
        n = c.execute("SELECT COUNT(*) FROM V WHERE tot > %d" % x).fetchone()[0]
        py = sum(1 for d in {a for a, b in rows} if sum(b for a, b in rows if a == d) > x)
        assert n == py
        return nat(r, "```\nCREATE VIEW V AS SELECT did, SUM(sal) AS tot FROM Emp GROUP BY did;\n```\nEmp(did, sal) contains %s.\nSELECT COUNT(*) FROM V WHERE tot > %d;  What is the output?" % (D.rows_str(rows), x), n,
                   "A view is a stored query: it is evaluated against the current contents of Emp each time. Per-department totals: %s. Totals above %d: %d. (Such a view is not updatable, because it contains an aggregate.)" % (
                       {d: sum(b for a, b in rows if a == d) for d in sorted({a for a, b in rows})}, x, n))
    if kind == "cascade_trigger":
        c.executescript("CREATE TABLE P(id INT); CREATE TABLE Q(id INT); CREATE TRIGGER t1 AFTER INSERT ON P BEGIN INSERT INTO Q VALUES (NEW.id); END;")
        ins = [r.randint(1, 5) for _ in range(r.randint(3, 6))]
        for v in ins:
            c.execute("INSERT INTO P VALUES (?)", (v,))
        n = c.execute("SELECT COUNT(*) FROM Q").fetchone()[0]
        assert n == len(ins)
        return nat(r, "```\nCREATE TRIGGER t1 AFTER INSERT ON P\n  BEGIN INSERT INTO Q VALUES (NEW.id); END;\n```\nP and Q are empty. The values %s are inserted into P one statement at a time. How many rows does Q contain?" % ins, n,
                   "A row-level AFTER INSERT trigger fires once for every inserted row, copying NEW.id into Q. %d inserts → %d rows (duplicates are kept: Q has no key)." % (len(ins), n))
    c.executescript("CREATE TABLE S(id INT); CREATE TRIGGER chk BEFORE INSERT ON S WHEN NEW.id < 0 BEGIN SELECT RAISE(ABORT, 'neg'); END;")
    vals = [r.choice([-1, 0, 1, 2, 3]) for _ in range(r.randint(5, 7))]
    for v in vals:
        try:
            c.execute("INSERT INTO S VALUES (?)", (v,))
        except sqlite3.IntegrityError:
            pass
    n = c.execute("SELECT COUNT(*) FROM S").fetchone()[0]
    assert n == sum(1 for v in vals if v >= 0)
    return nat(r, "```\nCREATE TRIGGER chk BEFORE INSERT ON S\n  WHEN NEW.id < 0\n  BEGIN SELECT RAISE(ABORT, 'neg'); END;\n```\nS is empty. The values %s are inserted one by one, each as its own statement (an aborted statement does not stop the others). How many rows does S contain at the end?" % vals, n,
               "The BEFORE trigger aborts exactly the inserts with a negative id; these statements are rolled back individually. Negative values: %d, accepted values: %s → %d rows." % (sum(1 for v in vals if v < 0), [v for v in vals if v >= 0], n))


from content import dbmsfix as _fix  # noqa: E402
_fix.install(__name__)
