<!-- .slide: class="title-slide" -->

### COP 4710 Database Systems · Week 6

# SQL II: Subqueries, NULLs, Views, Triggers, and Window Functions

Dr. John Aedo<br>
University of Central Florida, Department of Computer Science

**Readings**

- UC Berkeley CS 186 Course Notes, Note 2: SQL Part II
- Watt and Eng, *Database Design – 2nd Edition* (BCcampus, CC BY 4.0), Appendix C SQL Lab with Solution
- Course handout: *Triggers and Window Functions* (`handouts/week06-triggers-window-functions.md`)

---

## Today

1. Subqueries: scalar, `IN`, `EXISTS`, `ANY` / `ALL`
2. Correlated subqueries
3. `NULL` and three-valued logic
4. Set operations and division
5. Views, assertions, and triggers
6. CTEs and recursive queries
7. Window functions

---

## Scalar subqueries

A subquery that returns one value can be used wherever a value can:

```sql
SELECT name, gpa
FROM student
WHERE gpa > (SELECT AVG(gpa) FROM student);
```

| name | gpa |
| --- | --- |
| Ana Lopez | 3.60 |
| Chen Wei | 3.90 |
| Fatima Khan | 3.80 |

If the subquery returns more than one row, the query fails at run time.

---

## IN and EXISTS

Students taught by Edgar Codd (id 102):

```sql
SELECT name FROM student
WHERE student_id IN (
  SELECT e.student_id
  FROM enrollment e JOIN section s ON s.section_id = e.section_id
  WHERE s.instr_id = 102);
```

Students with no enrollments at all:

```sql
SELECT name FROM student st
WHERE NOT EXISTS (
  SELECT 1 FROM enrollment e WHERE e.student_id = st.student_id);
```

Result: `Hana Sato`

---

## ANY and ALL

Instructors paid more than **every** MATH instructor:

```sql
SELECT name, salary FROM instructor
WHERE salary > ALL (SELECT salary FROM instructor
                    WHERE dept_id = 'MATH');
```

| name | salary |
| --- | --- |
| Ada Byron | 98000.00 |
| Edgar Codd | 105000.00 |
| Marie Curie | 95000.00 |

- `> ANY (…)`: greater than at least one
- `= ANY (…)` is the same as `IN (…)`
- `> ALL` over an empty set is **true**

---

## Correlated subqueries

![For each outer row the inner query recomputes the major's average GPA](svg/w06-correlated.svg)

---

## Correlated or not?

- **Uncorrelated:** the inner query stands alone; evaluate it once
- **Correlated:** the inner query mentions an outer column (`s.major`); conceptually it runs once per outer row

The same question as a join with a grouped subquery:

```sql
SELECT s.name
FROM student s
JOIN (SELECT major, AVG(gpa) AS avg_gpa
      FROM student GROUP BY major) m ON m.major = s.major
WHERE s.gpa > m.avg_gpa;
```

Optimizers often **decorrelate** for you. Check with `EXPLAIN` (week 11).

---

<!-- .slide: class="divider" -->

## NULL and three-valued logic

---

## Three truth values

Comparisons with `NULL` yield **unknown** (U).

| AND | T | U | F |
| --- | --- | --- | --- |
| **T** | T | U | F |
| **U** | U | U | F |
| **F** | F | F | F |

| OR | T | U | F |
| --- | --- | --- | --- |
| **T** | T | T | T |
| **U** | T | U | U |
| **F** | T | U | F |

`NOT U = U`. `WHERE` and `HAVING` keep only rows that are **T**. `CHECK` constraints reject only **F**.

---

## The NOT IN trap

Instructors who teach nothing in spring 2026:

```sql
SELECT name FROM instructor
WHERE instr_id NOT IN (SELECT instr_id FROM section
                       WHERE term = '2026SP');
```

Returns **zero rows**. Spring sections have instructors {102, `NULL`}.

- `101 NOT IN (102, NULL)` = `101 <> 102 AND 101 <> NULL` = T AND U = **U**

```sql
WHERE NOT EXISTS (SELECT 1 FROM section s
                  WHERE s.term = '2026SP'
                    AND s.instr_id = instructor.instr_id)
```

Returns the 7 expected instructors.

> Prefer `NOT EXISTS`. Use `NOT IN` only when the subquery column is `NOT NULL`.

---

## NULL helpers

```sql
SELECT name, COALESCE(major, 'UNDECLARED') AS major
FROM student;

SELECT name, salary
FROM instructor
ORDER BY salary DESC NULLS LAST;

SELECT NULLIF(grade, '') FROM enrollment;   -- '' becomes NULL
```

- `COALESCE(a, b, …)`: first non-`NULL` argument
- `IS NULL`, `IS NOT NULL`, `IS DISTINCT FROM`: never unknown

---

## Set operations

Instructors who teach in **both** terms:

```sql
SELECT instr_id FROM section WHERE term = '2026FA'
INTERSECT
SELECT instr_id FROM section WHERE term = '2026SP';
```

Result: `102`

- `UNION`, `INTERSECT`, `EXCEPT` remove duplicates
- `UNION ALL`, `INTERSECT ALL`, `EXCEPT ALL` keep them, and are cheaper
- Both sides need the same number of columns with compatible types

---

## Division in SQL

Students who took **every** MATH course offered in fall 2026:

```sql
SELECT st.name FROM student st
WHERE NOT EXISTS (                        -- no MATH course...
  SELECT 1 FROM section s JOIN course c ON c.course_id = s.course_id
  WHERE c.dept_id = 'MATH' AND s.term = '2026FA'
    AND NOT EXISTS (                      -- ...that this student missed
      SELECT 1 FROM enrollment e
      JOIN section s2 ON s2.section_id = e.section_id
      WHERE e.student_id = st.student_id
        AND s2.course_id = s.course_id));
```

Result: `Chen Wei`. Read it as: "there is no MATH course this student has not taken."

---

<!-- .slide: class="divider" -->

## Views and constraints

---

## Views

A view is a stored query that behaves like a table:

```sql
CREATE VIEW fall_roster AS
SELECT s.course_id, st.name, e.grade
FROM enrollment e
JOIN section s  ON s.section_id = e.section_id
JOIN student st ON st.student_id = e.student_id
WHERE s.term = '2026FA';

SELECT * FROM fall_roster WHERE course_id = 'COP4710';
```

- **Logical data independence:** keep old queries working after a schema change
- **Security:** grant access to the view, not the base tables
- Simple single-table views are updatable; joins usually are not

---

## Constraints beyond keys

| Mechanism | Scope | In PostgreSQL? |
| --- | --- | --- |
| `NOT NULL`, `CHECK` | one row | yes |
| `UNIQUE`, `PRIMARY KEY` | one table | yes |
| `FOREIGN KEY` | two tables | yes |
| `CREATE ASSERTION` | anything (SQL standard) | **no**: no major DBMS implements it |
| Trigger | anything you can code | yes |

"No section may exceed its capacity" spans two tables, so it needs a trigger.

---

## A trigger

```sql
CREATE FUNCTION check_capacity() RETURNS trigger AS $$
BEGIN
  IF (SELECT COUNT(*) FROM enrollment
      WHERE section_id = NEW.section_id)
     >= (SELECT capacity FROM section
         WHERE section_id = NEW.section_id) THEN
    RAISE EXCEPTION 'section % is full', NEW.section_id;
  END IF;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER enrollment_capacity
BEFORE INSERT ON enrollment
FOR EACH ROW EXECUTE FUNCTION check_capacity();
```

---

## Triggers: event, condition, action

- **Event:** `INSERT`, `UPDATE [OF col]`, `DELETE` on a table
- **Timing:** `BEFORE` (can change or reject `NEW`) or `AFTER` (sees the final row)
- **Granularity:** `FOR EACH ROW` or `FOR EACH STATEMENT`
- **Action:** a function; `NEW` and `OLD` hold the row versions

Use them sparingly:

- Hidden logic surprises other developers
- Chains of triggers are hard to debug
- The capacity check has a race under concurrency (week 12 explains why)

---

<!-- .slide: class="divider" -->

## CTEs and recursion

---

## Common table expressions

`WITH` names a subquery so the main query reads top to bottom:

```sql
WITH load AS (
  SELECT instr_id, COUNT(*) AS sections
  FROM section
  WHERE term = '2026FA'
  GROUP BY instr_id
)
SELECT i.name, l.sections
FROM instructor i JOIN load l ON l.instr_id = i.instr_id
WHERE l.sections > 1;
```

Result: `Ada Byron, 2`

---

## Recursive queries

Every prerequisite of COP 4710, however deep:

```sql
WITH RECURSIVE chain(prereq_id, depth) AS (
  SELECT prereq_id, 1 FROM prereq WHERE course_id = 'COP4710'
  UNION ALL
  SELECT p.prereq_id, c.depth + 1
  FROM chain c JOIN prereq p ON p.course_id = c.prereq_id
)
SELECT prereq_id, depth FROM chain ORDER BY depth;
```

| prereq_id | depth |
| --- | --- |
| COP3503C | 1 |
| COP3223C | 2 |

The anchor runs once; the recursive part runs until it adds no rows.

---

<!-- .slide: class="divider" -->

## Window functions

---

## GROUP BY versus OVER

![GROUP BY collapses rows; a window function keeps every row and adds a column](svg/w06-window.svg)

---

## Window function examples

```sql
SELECT name, major, gpa,
       ROUND(AVG(gpa) OVER (PARTITION BY major), 2) AS major_avg,
       RANK()  OVER (PARTITION BY major ORDER BY gpa DESC) AS rnk
FROM student
WHERE major = 'CS';
```

| name | major | gpa | major_avg | rnk |
| --- | --- | --- | --- | --- |
| Fatima Khan | CS | 3.80 | 3.30 | 1 |
| Ana Lopez | CS | 3.60 | 3.30 | 2 |
| Ben Okafor | CS | 3.10 | 3.30 | 3 |
| Dana Smith | CS | 2.70 | 3.30 | 4 |

Others: `ROW_NUMBER`, `DENSE_RANK`, `LAG`, `LEAD`, `SUM(…) OVER (ORDER BY …)` for running totals.

---

## Top-N per group

HW3, question 5: the top student in each major.

```sql
WITH ranked AS (
  SELECT name, major, gpa,
         RANK() OVER (PARTITION BY major ORDER BY gpa DESC) AS rnk
  FROM student
  WHERE major IS NOT NULL
)
SELECT major, name, gpa FROM ranked WHERE rnk = 1 ORDER BY major;
```

| major | name | gpa |
| --- | --- | --- |
| CS | Fatima Khan | 3.80 |
| HIST | Gus Moreau | 2.90 |
| MATH | Chen Wei | 3.90 |
| PHYS | Eli Novak | 3.30 |

Window results can't be filtered in `WHERE`, hence the CTE.

---

## HW4: advanced SQL

Assigned this week, due next week. Autograded by comparing result sets.

**Part 1:** correlated and `EXISTS` subqueries, a division query, a view, a capacity trigger, and a grade-audit trigger

**Part 2:** ten complex queries, including

- a correlated subquery and its join rewrite
- a query that is wrong with `NOT IN` and right with `NOT EXISTS`
- a recursive CTE
- a top-N-per-group query with a window function

---

## Check your understanding

1. Why does `x NOT IN (1, NULL)` never return true?
2. Rewrite the `> ALL` salary query using `MAX`. When do the two differ?
3. Why can't "a section never exceeds capacity" be a `CHECK` constraint?
4. Why does a window function need a CTE before you can filter on its result?

---

## Before next class

- Read Watt Ch. 11–12 and the CS 186 DB Design note, section 3
- **HW3** due this week; **HW4** due next week
- **Project M2** (normalized schema) and the **midterm** are next week
