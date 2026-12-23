# SQL Deep Dive (Basic → Advanced) — OA & Interview Guide

> **Why this file matters:** SQL is **3 out of 20 MCQs (6 marks)** — "Reading a query and saying what it returns." SQL traps are **very predictable** once you know 3-valued logic, execution order, JOIN row multiplication, and window functions.
>
> **OA question style (from your sample):**
> ```sql
> -- Table t has one row, and x is NULL
> SELECT * FROM t WHERE x = 5 OR x <> 5;
> -- Returns 0 rows! Because NULL = 5 is UNKNOWN, NULL <> 5 is UNKNOWN, UNKNOWN OR UNKNOWN = UNKNOWN.
> ```

---

## Table of Contents
1. [Logical Query Execution Order (The #1 Mental Model)](#1-logical-query-execution-order)
2. [`NULL` & Three-Valued Logic (3VL) — #1 OA Trap](#2-null--three-valued-logic-3vl)
3. [Filtering: `WHERE`, `LIKE`, `BETWEEN`, `IN`, `CASE`, `COALESCE`](#3-filtering--expressions)
4. [JOINs & Row Multiplication Traps](#4-joins--row-multiplication-traps)
5. [`GROUP BY`, `HAVING` & Aggregates](#5-group-by-having--aggregates)
6. [Subqueries, Correlated Subqueries, `EXISTS`, `IN`, `NOT IN` Trap](#6-subqueries-exists--the-not-in-null-trap)
7. [Set Operations: `UNION`, `UNION ALL`, `INTERSECT`, `EXCEPT`](#7-set-operations)
8. [Window Functions (Huge Modern OA Favorite!)](#8-window-functions)
9. [CTEs & Recursive CTEs](#9-ctes--recursive-ctes)
10. [Indexes, Query Optimization & ACID Transactions](#10-indexes-query-optimization--acid-transactions)
11. [Normalization & Schema Design](#11-normalization--schema-design)
12. [Tricky OA "What Does This Query Return?" Set (15 Questions)](#12-tricky-oa-practice-set)
13. [Interview Questions (Basic → Advanced)](#13-interview-questions-basic--advanced)

---

## 1. Logical Query Execution Order

SQL is **NOT** executed in the order you write it! Memorize this exact sequence:

| Step | Clause | What happens |
|---|---|---|
| 1 | `FROM` / `JOIN` | Build base row set (Cartesian product filtered by `ON`) |
| 2 | `WHERE` | Filter individual rows (**NO aggregate functions, NO SELECT aliases!**) |
| 3 | `GROUP BY` | Collapse rows into groups |
| 4 | `HAVING` | Filter groups (can use aggregates!) |
| 5 | `SELECT` | Compute expressions, **window functions**, & aliases |
| 6 | `DISTINCT` | Remove duplicate output rows |
| 7 | `UNION` / `INTERSECT` / `EXCEPT` | Combine query results |
| 8 | `ORDER BY` | Sort final result (can use `SELECT` aliases!) |
| 9 | `LIMIT` / `OFFSET` | Slice final rows |

### Classic Bugs Caused by Forgetting Execution Order
```sql
-- ❌ Fails in SQL (WHERE runs before SELECT, so alias doesn't exist yet):
SELECT price * qty AS total FROM orders WHERE total > 100;

-- ❌ Fails (aggregates not allowed in WHERE):
SELECT dept FROM emp WHERE COUNT(*) > 5 GROUP BY dept;

-- ✅ Correct:
SELECT dept FROM emp GROUP BY dept HAVING COUNT(*) > 5;

-- ❌ Common misconception: DISTINCT + ORDER BY on unselected column can fail in strict SQL.
```

---

## 2. `NULL` & Three-Valued Logic (3VL)

`NULL` means **"unknown / missing value"**, NOT `0`, NOT `""`, NOT `false`!

### Truth Tables (Memorize!)
- Any comparison with `NULL` (`=`, `<>`, `!=`, `<`, `>`, `<=`, `>=`) evaluates to **`UNKNOWN`**, NOT `TRUE` and NOT `FALSE`!
- `NULL = NULL` → **`UNKNOWN`**
- `NULL <> NULL` → **`UNKNOWN`**
- `NULL IS NULL` → **`TRUE`**
- `NULL IS NOT NULL` → **`FALSE`**
- `WHERE` and `HAVING` and `JOIN ... ON` only keep rows evaluating to **`TRUE`**. Both `FALSE` and `UNKNOWN` are **dropped**!

| Expression | Result |
|---|---|
| `TRUE AND UNKNOWN` | `UNKNOWN` |
| `FALSE AND UNKNOWN` | **`FALSE`** |
| `TRUE OR UNKNOWN` | **`TRUE`** |
| `FALSE OR UNKNOWN` | `UNKNOWN` |
| `NOT UNKNOWN` | `UNKNOWN` |

```sql
-- Table t: (x = NULL)
SELECT * FROM t WHERE x = 5 OR x <> 5;   -- 0 rows! (UNKNOWN OR UNKNOWN = UNKNOWN)
SELECT * FROM t WHERE x = 5 OR TRUE;     -- 1 row!  (UNKNOWN OR TRUE = TRUE)
SELECT * FROM t WHERE NOT (x = 5);       -- 0 rows! (NOT UNKNOWN = UNKNOWN)
SELECT * FROM t WHERE x IS NULL;         -- 1 row!
SELECT * FROM t WHERE x IS DISTINCT FROM 5; -- 1 row! (NULL-safe inequality, PostgreSQL/std SQL)
```

### Special `NULL` Behaviors You MUST Know!
1. **Arithmetic with `NULL` propagates `NULL`:** `10 + NULL` → `NULL`.
2. **String concat with `NULL`:** `'a' || NULL` → `NULL` in PostgreSQL/standard SQL (MySQL `CONCAT('a', NULL)` → `NULL`, `CONCAT_WS` skips `NULL`).
3. **`GROUP BY` treats all `NULL`s as ONE group!** (Unlike `=`!)
4. **`DISTINCT` and `UNION` treat all `NULL`s as equal!** (Only one `NULL` survives!)
5. **`UNIQUE` constraint** in PostgreSQL/MySQL/SQLite allows **multiple `NULL`s** by default (SQL Server historically allowed only one).
6. **Aggregates ignore `NULL`s** — EXCEPT **`COUNT(*)`**!
   - `COUNT(*)` counts **ALL rows** (including rows with `NULL`s).
   - `COUNT(col)` counts **non-NULL** values of `col`.
   - `COUNT(DISTINCT col)` counts distinct **non-NULL** values of `col`.
   - `AVG(col)` = `SUM(col) / COUNT(col)` (NOT `/ COUNT(*)`!).
   - On an empty set (or all-`NULL` column): `COUNT(*)` → `0`, `COUNT(col)` → `0`, **`SUM`/`AVG`/`MIN`/`MAX` → `NULL`**!
7. **Empty-table `GROUP BY` trap:**
   - `SELECT COUNT(*) FROM empty_table;` → **1 row:** `(0)`.
   - `SELECT dept, COUNT(*) FROM empty_table GROUP BY dept;` → **0 rows!**
8. **`ORDER BY` NULL placement:** PostgreSQL puts `NULL`s **LAST** on `ASC` (first on `DESC`); MySQL/SQLite put `NULL`s **FIRST** on `ASC`. Use `NULLS FIRST` / `NULLS LAST` explicitly when supported.
9. **`COALESCE(a, b, c)`:** Returns the first non-NULL value. Great for avoiding `NULL` math bugs: `COALESCE(discount, 0)`.

---

## 3. Filtering & Expressions

- `BETWEEN a AND b` is **inclusive on both ends**: `x >= a AND x <= b`.
- `LIKE`: `%` = 0 or more chars, `_` = exactly 1 char. Case-sensitivity depends on DB/collation (Postgres `ILIKE` is case-insensitive). `NULL LIKE '%'` → `UNKNOWN`!
- `CASE WHEN ... THEN ... ELSE ... END`:
  - Returns **`NULL`** if no `WHEN` matches and there is NO `ELSE`!
  - Classic pivot / conditional aggregation pattern:
    ```sql
    SELECT
      COUNT(*) AS total,
      SUM(CASE WHEN status = 'paid' THEN 1 ELSE 0 END) AS paid_count,
      COUNT(CASE WHEN status = 'paid' THEN 1 END) AS paid_count_alt
    FROM orders;
    ```

---

## 4. JOINs & Row Multiplication Traps

Suppose Table `A` has values `[1, 1, 2, NULL]` and Table `B` has values `[1, 1, 1, 3, NULL]`.

| Join Type | How many rows? | Explanation |
|---|---|---|
| `INNER JOIN` on `A.id = B.id` | **6** | `1` matches `1`: **2 × 3 = 6**. `2`, `3`, and `NULL`s don't match (`NULL = NULL` is `UNKNOWN`!). |
| `LEFT JOIN` on `A.id = B.id` | **8** | 6 matches + `A(2)` with NULLs + `A(NULL)` with NULLs. |
| `RIGHT JOIN` on `A.id = B.id` | **8** | 6 matches + `B(3)` with NULLs + `B(NULL)` with NULLs. |
| `FULL OUTER JOIN` on `A.id = B.id` | **10** | 6 matches + `A(2)` + `A(NULL)` + `B(3)` + `B(NULL)`. |
| `CROSS JOIN` (no ON) | **20** | 4 × 5 Cartesian product! |

### The #1 `LEFT JOIN` Trap: `ON` vs `WHERE`!
```sql
-- Table users: (1,'A'), (2,'B')
-- Table orders: (100, user_id=1, status='open')

-- ❌ Putting right-table filter in WHERE turns LEFT JOIN into INNER JOIN!
SELECT u.name, o.id
FROM users u
LEFT JOIN orders o ON u.id = o.user_id
WHERE o.status = 'open';
-- Returns ONLY ('A', 100)! User B's NULL row fails WHERE o.status = 'open'!

-- ✅ Putting right-table filter in ON keeps unmatched left rows!
SELECT u.name, o.id
FROM users u
LEFT JOIN orders o ON u.id = o.user_id AND o.status = 'open';
-- Returns ('A', 100) AND ('B', NULL)!
```

### Anti-Join Pattern (Find rows in A with NO match in B)
```sql
SELECT u.*
FROM users u
LEFT JOIN orders o ON u.id = o.user_id
WHERE o.id IS NULL; -- Must check a NOT NULL column (like PK) from right table!
```

### Self-Join (Employees & Managers / Comparing Rows)
```sql
SELECT e.name AS employee, m.name AS manager
FROM emp e
LEFT JOIN emp m ON e.manager_id = m.id;
-- LEFT JOIN keeps the CEO (whose manager_id is NULL)!
```

### Join + `SUM` Fan-Out Trap
If one `user` has 2 `orders` and 3 `payments`, joining all three tables produces `2 × 3 = 6` rows for that user — `SUM(order.amount)` will be **3x too large**! Fix: aggregate in CTEs/subqueries *before* joining.

---

## 5. `GROUP BY`, `HAVING` & Aggregates

```sql
-- Find duplicate emails
SELECT email, COUNT(*) AS cnt
FROM users
GROUP BY email
HAVING COUNT(*) > 1;
```

- Every column in `SELECT` must either be in `GROUP BY`, wrapped in an aggregate function, or functionally dependent on the `GROUP BY` primary key (standard SQL).
- `AVG` trap with `NULL`s:
  - Column `score`: `[10, 20, NULL]`
  - `AVG(score)` = `(10 + 20) / 2` = **`15`** (NOT `10`!)
  - `AVG(COALESCE(score, 0))` = `(10 + 20 + 0) / 3` = **`10`**
  - `COUNT(*)` = `3`, `COUNT(score)` = `2`, `SUM(score)` = `30`.
- `HAVING` vs `WHERE`:
  - `WHERE` filters *before* grouping (faster, reduces grouped data).
  - `HAVING` filters *after* grouping (for aggregate conditions).

---

## 6. Subqueries, `EXISTS` & The `NOT IN` `NULL` Trap!

> **MASSIVE OA FAVORITE — almost guaranteed if SQL has a subquery question!**

### The `NOT IN` + `NULL` Trap
```sql
-- Suppose B has rows: (1), (2), (NULL)
SELECT * FROM A WHERE id NOT IN (SELECT id FROM B);
-- Expands to: id <> 1 AND id <> 2 AND id <> NULL
-- For ANY id: (TRUE AND TRUE AND UNKNOWN) = UNKNOWN!
-- RETURNS 0 ROWS! ALWAYS!
```
**Why:** `x NOT IN (1, 2, NULL)` is equivalent to `x <> 1 AND x <> 2 AND x <> NULL`. Because `x <> NULL` is `UNKNOWN`, the whole `AND` can NEVER be `TRUE`!

**Safe alternatives (ALWAYS prefer these!):**
```sql
-- ✅ Option 1: NOT EXISTS (handles NULLs safely!)
SELECT * FROM A
WHERE NOT EXISTS (
  SELECT 1 FROM B WHERE B.id = A.id
);

-- ✅ Option 2: Filter NULLs inside NOT IN
SELECT * FROM A
WHERE id NOT IN (SELECT id FROM B WHERE id IS NOT NULL);

-- ✅ Option 3: LEFT JOIN ... WHERE B.id IS NULL
```
*(Bonus: `x IN (1, NULL)` returns `TRUE` when `x = 1` because `TRUE OR UNKNOWN = TRUE`, and `UNKNOWN` when `x = 2`!)*

### `EXISTS` vs `IN`
- `EXISTS` stops scanning as soon as it finds **one** matching row (short-circuits).
- `EXISTS` checks *existence*, NOT values — `SELECT 1`, `SELECT *`, `SELECT NULL` inside `EXISTS` all behave **identically**!

### Correlated Subquery
A subquery that references a column from the outer query (conceptually runs once per outer row):
```sql
-- Employees earning more than their department's average
SELECT e.name, e.dept, e.salary
FROM emp e
WHERE e.salary > (
  SELECT AVG(e2.salary) FROM emp e2 WHERE e2.dept = e.dept
);
```

---

## 7. Set Operations

- **`UNION`**: Combines rows AND **removes duplicates** (requires sort/hash → slower).
- **`UNION ALL`**: Combines rows and **keeps ALL duplicates** (faster — default choice if no dedup needed!).
- **`INTERSECT`**: Rows in BOTH queries (deduplicated; `INTERSECT ALL` keeps multiset count).
- **`EXCEPT`** (Oracle: `MINUS`): Rows in first query NOT in second (deduplicated).
- Rules:
  - Same number of columns & compatible types.
  - Column names come from the **first** query.
  - `ORDER BY` applies only to the **combined result** at the very end!
  - `NULL`s are treated as equal in `UNION`, `INTERSECT`, `EXCEPT`.

---

## 8. Window Functions

Unlike `GROUP BY`, window functions **DO NOT collapse rows** — every row stays, with an extra computed column.

```sql
func() OVER (
  PARTITION BY col1     -- resets per group
  ORDER BY col2 DESC    -- defines order inside partition
  ROWS BETWEEN ...      -- optional frame!
)
```

### Ranking Functions — MUST Know the Difference!
Suppose salaries are `[100, 90, 90, 80]`:

| salary | `ROW_NUMBER()` | `RANK()` | `DENSE_RANK()` |
|---|---|---|---|
| 100 | 1 | 1 | 1 |
| 90 | 2 | 2 | 2 |
| 90 | 3 | 2 | 2 |
| 80 | 4 | **4** | **3** |

- **Nth highest salary (handling ties properly):**
  ```sql
  WITH ranked AS (
    SELECT salary, DENSE_RANK() OVER (ORDER BY salary DESC) AS rnk
    FROM emp
  )
  SELECT DISTINCT salary FROM ranked WHERE rnk = 2;
  ```
- **Top 2 per department:** Use `ROW_NUMBER()` (for exact 2 rows) or `DENSE_RANK()` (to include ties) inside a CTE, then filter in outer query! (**You CANNOT put window functions in `WHERE`!**)

### Value Functions
- `LAG(col, 1, default)` — previous row's value
- `LEAD(col, 1, default)` — next row's value
- `FIRST_VALUE(col)` / `LAST_VALUE(col)` — ⚠️ **`LAST_VALUE` GOTCHA:**
  - The **default frame** when `ORDER BY` is present is `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`!
  - So `LAST_VALUE(x) OVER (ORDER BY y)` just returns **the current row's `x`** (not the partition's last row!) unless you specify `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING`!

### `RANGE` vs `ROWS` Trap (Subtle Running Total Bug!)
With `ORDER BY amount`:
- `SUM(amount) OVER (ORDER BY amount)` defaults to **`RANGE`** — ties get summed **together**!
- `SUM(amount) OVER (ORDER BY amount ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)` sums **strictly row by row**.

```sql
-- Values: [10, 10, 20]
-- RANGE (default): 20, 20, 40   <-- both 10s include each other!
-- ROWS:            10, 20, 40   <-- true cumulative running sum
```

---

## 9. CTEs & Recursive CTEs

```sql
WITH active_users AS (
  SELECT id, name FROM users WHERE active = true
)
SELECT * FROM active_users;
```
- Readable, reusable within one statement, great for avoiding nested subqueries & fan-out join bugs.
- **Recursive CTE** (org trees, graphs, generating 1..N):
  ```sql
  WITH RECURSIVE nums AS (
    SELECT 1 AS n            -- base case (anchor)
    UNION ALL
    SELECT n + 1 FROM nums WHERE n < 5 -- recursive step + termination!
  )
  SELECT * FROM nums; -- 1, 2, 3, 4, 5
  ```

---

## 10. Indexes, Query Optimization & ACID Transactions

### Indexes (B-Tree)
- Speed up `WHERE`, `JOIN`, `ORDER BY`, `GROUP BY` from `O(n)` table scan to `O(log n)` lookup.
- **Cost:** Extra disk space + slower `INSERT`/`UPDATE`/`DELETE`.
- **Composite index `(a, b, c)` — Leftmost Prefix Rule:**
  - Helps: `WHERE a = 1`, `WHERE a = 1 AND b = 2`, `WHERE a = 1 AND b = 2 AND c = 3`
  - Does NOT efficiently help: `WHERE b = 2` or `WHERE c = 3` alone!
  - Range condition stops index usage for subsequent columns: `WHERE a = 1 AND b > 5 AND c = 3` uses `a, b` (not `c` for seeking).
- **Index-killing query mistakes:**
  - Wrapping indexed column in a function: `WHERE LOWER(email) = 'a@b.com'` (fix: functional index).
  - Leading wildcard: `WHERE name LIKE '%abc'`.
  - Implicit type mismatch: `WHERE varchar_id = 123`.
- **Covering index:** Contains all columns needed by query → Index-Only Scan (never hits the main table heap!).

### ACID Properties
- **Atomicity:** All-or-nothing (rollback on error).
- **Consistency:** Preserves DB constraints/invariants (FK, UNIQUE, CHECK).
- **Isolation:** Concurrent transactions don't corrupt each other.
- **Durability:** Committed data survives crashes (WAL / redo log).

### Isolation Levels & Read Phenomena
| Level | Dirty Read | Non-Repeatable Read | Phantom Read |
|---|---|---|---|
| `READ UNCOMMITTED` | Possible | Possible | Possible |
| `READ COMMITTED` *(PG default)* | Prevented | Possible | Possible |
| `REPEATABLE READ` *(MySQL InnoDB default)* | Prevented | Prevented | Prevented in InnoDB (MVCC + gap locks) / possible in SQL standard |
| `SERIALIZABLE` | Prevented | Prevented | Prevented |

- **Dirty Read:** Reading uncommitted changes from another transaction (which may roll back).
- **Non-Repeatable Read:** Same `SELECT` reads different values for the *same row* within one transaction (another tx `UPDATE`d & committed).
- **Phantom Read:** Same range `SELECT` returns *new/missing rows* within one transaction (another tx `INSERT`ed/`DELETE`d & committed).
- **Lost Update:** Two transactions read `balance = 100`, both write `balance - 20 = 80` (fix: `UPDATE ... SET balance = balance - 20`, `SELECT ... FOR UPDATE`, or optimistic version check!).

---

## 11. Normalization & Schema Design

- **1NF:** Atomic values (no comma-separated lists in a cell), unique rows.
- **2NF:** 1NF + no partial dependency on *part* of a composite primary key.
- **3NF:** 2NF + no transitive dependency (non-key col depends on another non-key col).
- **Denormalization:** Deliberately duplicating data for faster reads (e.g. storing `order_total` or `comment_count`) at the cost of write complexity / potential staleness.

---

## 12. Tricky OA Practice Set

**Q1:** Table `t` has rows `(1), (2), (NULL)`. What does `SELECT COUNT(*), COUNT(x), COUNT(DISTINCT x) FROM t;` return?
<details><summary>Answer</summary><b><code>3, 2, 2</code></b>. <code>COUNT(*)</code> counts NULL rows; <code>COUNT(x)</code> and <code>COUNT(DISTINCT x)</code> skip NULLs.</details>

**Q2:** Table `t` has rows `x = [10, NULL, 20]`. What does `SELECT AVG(x) FROM t;` return?
<details><summary>Answer</summary><b><code>15</code></b>. <code>(10 + 20) / 2</code> — NULL is ignored in both numerator and denominator.</details>

**Q3:** Table `A` has `(1), (2), (3)`. Table `B` has `(1), (NULL)`. What does `SELECT * FROM A WHERE id NOT IN (SELECT id FROM B);` return?
<details><summary>Answer</summary><b>0 rows!</b> Because <code>id <> NULL</code> is <code>UNKNOWN</code>, so the entire <code>AND</code> is never <code>TRUE</code>.</details>

**Q4:** Table `t` has **0 rows**. What does `SELECT COUNT(*), SUM(x) FROM t;` return?
<details><summary>Answer</summary><b>1 row: <code>(0, NULL)</code></b>. Without <code>GROUP BY</code>, an aggregate over an empty set still emits one row!</details>

**Q5:** Same empty table `t` (0 rows). What does `SELECT grp, COUNT(*) FROM t GROUP BY grp;` return?
<details><summary>Answer</summary><b>0 rows!</b> With <code>GROUP BY</code>, zero input rows produce zero groups.</details>

**Q6:** Table `t` has `grp = [NULL, NULL, 'a']`. How many rows does `SELECT grp, COUNT(*) FROM t GROUP BY grp;` return?
<details><summary>Answer</summary><b>2 rows:</b> <code>(NULL, 2)</code> and <code>('a', 1)</code>. <code>GROUP BY</code> groups all NULLs together.</details>

**Q7:** `A` has `[1, 1, 2]`, `B` has `[1, 1, 1]`. How many rows does `SELECT * FROM A JOIN B ON A.id = B.id;` return?
<details><summary>Answer</summary><b>6 rows</b> (2 × 3 for key <code>1</code>; <code>2</code> has no match).</details>

**Q8:** `users` has `(1, 'A'), (2, 'B')`; `orders` has `(user_id=1, status='paid')`. What does:
```sql
SELECT u.name FROM users u
LEFT JOIN orders o ON u.id = o.user_id
WHERE o.status = 'paid';
```
return?
<details><summary>Answer</summary><b>Only <code>'A'</code></b>. Filtering <code>o.status = 'paid'</code> in <code>WHERE</code> discards user <code>'B'</code>'s NULL row.</details>

**Q9:** What does `SELECT 1 UNION SELECT 1 UNION ALL SELECT 1;` return?
<details><summary>Answer</summary><b>2 rows (<code>1, 1</code>)</b>. Evaluated left-to-right: <code>(1 UNION 1)</code> → <code>[1]</code>, then <code>UNION ALL 1</code> → <code>[1, 1]</code>.</details>

**Q10:** Table `s` has salaries `[100, 100, 90]`. What do `ROW_NUMBER()`, `RANK()`, and `DENSE_RANK()` assign to `90` (ordered DESC)?
<details><summary>Answer</summary><b><code>3</code>, <code>3</code>, <code>2</code></b> respectively.</details>

**Q11:** Table `t` has rows `(id=1, v=10), (id=2, v=10), (id=3, v=20)`. What does:
```sql
SELECT id, SUM(v) OVER (ORDER BY v) AS s FROM t;
```
return for `id = 1`?
<details><summary>Answer</summary><b><code>20</code></b> (not 10!). Default frame with <code>ORDER BY</code> is <code>RANGE</code>, which groups peer values (<code>10 + 10</code>) together.</details>

**Q12:** What does `SELECT CASE WHEN x = NULL THEN 'yes' ELSE 'no' END` return when `x` is `NULL`?
<details><summary>Answer</summary><b><code>'no'</code></b>! Must use <code>WHEN x IS NULL</code>.</details>

**Q13:** What does `SELECT NULL = NULL, NULL IS NULL, NULL <> 1;` return?
<details><summary>Answer</summary><b><code>NULL (UNKNOWN), TRUE, NULL (UNKNOWN)</code></b>.</details>

**Q14:** Does `SELECT id FROM users WHERE NOT EXISTS (SELECT 1/0 FROM orders WHERE orders.user_id = users.id);` fail on division by zero if a user has an order?
<details><summary>Answer</summary>Standard SQL/Postgres: <b>NO error!</b> <code>EXISTS</code> only checks row existence and does not evaluate select-list expressions like <code>1/0</code> (though never rely on that in production!).</details>

**Q15:** What happens if you run `SELECT COUNT(*) FROM t WHERE x = 1 OR x = 2` vs `SELECT COUNT(*) FROM t WHERE x IN (1, 2)` when `t` contains `1`, `2`, and `NULL`?
<details><summary>Answer</summary>Both return <b><code>2</code></b>. <code>IN (1, 2)</code> is identical to <code>x = 1 OR x = 2</code>; NULL yields <code>UNKNOWN</code> and is excluded.</details>

---

## 13. Interview Questions (Basic → Advanced)

1. **Difference between `DELETE`, `TRUNCATE`, and `DROP`?** (`DELETE`: DML, row-by-row, `WHERE`, logged, triggers fire, rollbackable. `TRUNCATE`: DDL, deallocates pages, resets identity, much faster, usually no row triggers. `DROP`: removes table definition + data.)
2. **`WHERE` vs `HAVING`?** Why can't you use a `SELECT` alias inside `WHERE`?
3. **`INNER JOIN` vs `LEFT JOIN` vs `FULL OUTER JOIN` vs `CROSS JOIN`?**
4. **How to find the 2nd (or Nth) highest salary** — with and without ties, using `DENSE_RANK()` vs `LIMIT/OFFSET` (why `LIMIT 1 OFFSET 1` fails on ties!).
5. **Difference between `UNION` and `UNION ALL`?** Which is faster and why?
6. **What is the N+1 query problem and how do you solve it?** (Fetch 1 parent list + N child queries → fix with `JOIN`, `IN (...)` batch query, or DataLoader.)
7. **How does a composite B-Tree index work? Explain the leftmost prefix rule.**
8. **Difference between Clustered and Non-Clustered Index?** (Clustered = table rows physically ordered by the index key, e.g. MySQL InnoDB PK; Non-clustered = separate tree pointing to row/PK.)
9. **Explain `NOT IN` vs `NOT EXISTS` when `NULL`s exist.**
10. **What are ACID properties and isolation levels?** How would you prevent double-spending on a bank transfer? (`UPDATE accounts SET balance = balance - $amt WHERE id = $id AND balance >= $amt` inside a transaction — atomic check-and-update, or `SELECT ... FOR UPDATE`.)
11. **What does `EXPLAIN ANALYZE` show?** (Seq Scan vs Index Scan, actual vs estimated rows, join algorithm: Nested Loop / Hash Join / Merge Join, execution time.)
12. **Offset pagination vs Cursor (keyset) pagination:** Why is `OFFSET 1000000 LIMIT 20` slow? (DB still scans & discards 1,000,000 rows; cursor `WHERE id > last_id ORDER BY id LIMIT 20` uses index directly in O(log n)!)
