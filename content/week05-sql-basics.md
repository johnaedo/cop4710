<!-- .slide: class="title-slide" -->

### COP 4710 Database Systems · Week 5

# SQL I: Queries, Joins, and Aggregation

Dr. John Aedo<br>
University of Central Florida, Department of Computer Science

**Readings**

- Watt and Eng, *Database Design – 2nd Edition* (BCcampus, CC BY 4.0), Ch. 16 SQL Data Manipulation Language
- UC Berkeley CS 186 Course Notes, Note 1: SQL Part I

---

## Today

1. `SELECT … FROM … WHERE`
2. Filtering, sorting, limiting
3. Joins: inner, self, outer
4. Aggregation, `GROUP BY`, `HAVING`
5. The order SQL is really evaluated in
6. Changing data: `INSERT`, `UPDATE`, `DELETE`

All examples run on `sample-db/university.sql`.

---

## The basic query

```sql
SELECT name, gpa            -- which columns (π)
FROM student                -- which table(s)
WHERE major = 'CS'          -- which rows (σ)
  AND gpa >= 3.0;
```

| name | gpa |
| --- | --- |
| Ana Lopez | 3.60 |
| Ben Okafor | 3.10 |
| Fatima Khan | 3.80 |

Rows come back in **no guaranteed order** unless you ask for one.

---

## Expressions and aliases

```sql
SELECT name,
       ROUND(salary / 12, 2) AS monthly,
       LOWER(dept_id)        AS dept,
       salary > 95000        AS senior
FROM instructor
WHERE dept_id = 'CS';
```

| name | monthly | dept | senior |
| --- | --- | --- | --- |
| Ada Byron | 8166.67 | cs | true |
| Edgar Codd | 8750.00 | cs | true |
| Grace Hopper | 7583.33 | cs | false |

---

## Filtering predicates

```sql
WHERE title LIKE 'Intro%'            -- % any string, _ one character
WHERE credits BETWEEN 3 AND 4        -- inclusive at both ends
WHERE dept_id IN ('CS', 'MATH')
WHERE major IS NULL                  -- never  major = NULL
WHERE grade IS DISTINCT FROM 'A'     -- NULL-safe inequality
```

> `major = NULL` is never true. Comparisons with `NULL` yield **unknown**, and `WHERE` keeps only **true** rows.

---

## DISTINCT, ORDER BY, LIMIT

```sql
SELECT DISTINCT dept_id FROM course ORDER BY dept_id;

SELECT name, gpa
FROM student
WHERE gpa IS NOT NULL
ORDER BY gpa DESC, name
LIMIT 3;
```

| name | gpa |
| --- | --- |
| Chen Wei | 3.90 |
| Fatima Khan | 3.80 |
| Ana Lopez | 3.60 |

`OFFSET n` skips rows; with a stable `ORDER BY` it pages through results.

---

<!-- .slide: class="divider" -->

## Joins

---

## Inner join

Who is enrolled in COP 4710 this fall?

```sql
SELECT st.name, e.grade
FROM student st
JOIN enrollment e ON e.student_id = st.student_id
JOIN section    s ON s.section_id = e.section_id
WHERE s.course_id = 'COP4710' AND s.term = '2026FA'
ORDER BY st.name;
```

| name | grade |
| --- | --- |
| Ana Lopez | NULL |
| Ben Okafor | NULL |
| Chen Wei | NULL |

Grades are `NULL` because the term is in progress.

---

## Join syntax variants

```sql
-- explicit join (preferred)
FROM student st JOIN enrollment e ON e.student_id = st.student_id

-- USING: one shared column name, kept once
FROM student JOIN enrollment USING (student_id)

-- implicit join: condition in WHERE
FROM student st, enrollment e
WHERE e.student_id = st.student_id
```

Avoid `NATURAL JOIN`: adding a column with a common name silently changes the query.

---

## Self-join

Each course with the **title** of its prerequisite:

```sql
SELECT c.course_id, c.title, pc.title AS requires
FROM prereq p
JOIN course c  ON c.course_id  = p.course_id
JOIN course pc ON pc.course_id = p.prereq_id
ORDER BY c.course_id;
```

| course_id | title | requires |
| --- | --- | --- |
| COP3503C | Computer Science II | Intro to Programming with C |
| COP4600 | Operating Systems | Computer Science II |
| COP4710 | Database Systems | Computer Science II |
| MAS3105 | Matrix and Linear Algebra | Calculus I |
| PHY2048C | Physics I | Calculus I |

---

## Outer joins

![Inner, left, and full outer joins of instructor and section](svg/w05-outer-joins.svg)

---

## When to use an outer join

Every instructor and how many sections they teach, **including zero**:

```sql
SELECT i.name, COUNT(s.section_id) AS sections
FROM instructor i
LEFT JOIN section s ON s.instr_id = i.instr_id
GROUP BY i.instr_id, i.name
ORDER BY sections DESC, i.name;
```

- Inner join would drop Mary Beard entirely
- `COUNT(s.section_id)` counts non-`NULL` values, so Beard gets 0
- `COUNT(*)` would give her 1: the padded row

---

## A classic outer-join bug

```sql
SELECT i.name, s.section_id
FROM instructor i
LEFT JOIN section s ON s.instr_id = i.instr_id
WHERE s.term = '2026SP';
```

The `WHERE` filter throws away the `NULL`-padded rows, turning it back into an inner join.

```sql
LEFT JOIN section s ON s.instr_id = i.instr_id
                   AND s.term = '2026SP'
```

Conditions on the optional side belong in `ON`.

---

<!-- .slide: class="divider" -->

## Aggregation

---

## Aggregate functions

```sql
SELECT COUNT(*)        AS students,
       COUNT(gpa)      AS with_gpa,
       AVG(gpa)        AS avg_gpa,
       MIN(gpa), MAX(gpa)
FROM student;
```

| students | with_gpa | avg_gpa | min | max |
| --- | --- | --- | --- | --- |
| 8 | 7 | 3.33 | 2.70 | 3.90 |

- `COUNT(*)` counts rows; `COUNT(col)` counts non-`NULL` values
- `AVG`, `SUM`, `MIN`, `MAX` ignore `NULL`s
- `COUNT(DISTINCT col)` counts distinct non-`NULL` values

Note: AVG prints as 3.3285714285714286 in psql; round it with ROUND(AVG(gpa), 2).

---

## GROUP BY

![Students grouped by major, with COUNT and AVG per group](svg/w05-group-by.svg)

---

## The GROUP BY rule

```sql
SELECT major, COUNT(*) AS n, ROUND(AVG(gpa), 2) AS avg_gpa
FROM student
GROUP BY major;
```

Every column in `SELECT` must be either:

- in the `GROUP BY` list, or
- inside an aggregate function

```sql
SELECT major, name, AVG(gpa) FROM student GROUP BY major;
```

```text
ERROR:  column "student.name" must appear in the GROUP BY clause
        or be used in an aggregate function
```

Which `name` would it show for CS? There are four.

---

## HAVING filters groups

Departments whose average instructor salary exceeds $90,000:

```sql
SELECT dept_id, COUNT(*) AS faculty, ROUND(AVG(salary)) AS avg_salary
FROM instructor
GROUP BY dept_id
HAVING AVG(salary) > 90000
ORDER BY dept_id;
```

| dept_id | faculty | avg_salary |
| --- | --- | --- |
| CS | 3 | 98000 |
| MATH | 2 | 90500 |
| PHYS | 1 | 95000 |

HIST is missing: its average is 72000 (Beard's `NULL` salary is ignored).

- `WHERE` filters **rows** before grouping
- `HAVING` filters **groups** after aggregation

---

## How SQL is evaluated

![Logical evaluation order: FROM, WHERE, GROUP BY, HAVING, SELECT, DISTINCT, ORDER BY, LIMIT](svg/w05-logical-order.svg)

Note: This is the logical order. The optimizer may do things in a different physical order as long as the answer is the same.

---

## Putting it together

Courses with more than one enrolled student this fall, busiest first:

```sql
SELECT c.course_id, c.title, COUNT(*) AS enrolled
FROM course c
JOIN section s    ON s.course_id  = c.course_id
JOIN enrollment e ON e.section_id = s.section_id
WHERE s.term = '2026FA'
GROUP BY c.course_id, c.title
HAVING COUNT(*) > 1
ORDER BY enrolled DESC, c.course_id;
```

| course_id | title | enrolled |
| --- | --- | --- |
| MAC2311C | Calculus I | 4 |
| COP4710 | Database Systems | 3 |
| MAS3105 | Matrix and Linear Algebra | 2 |

---

<!-- .slide: class="divider" -->

## Changing data

---

## INSERT, UPDATE, DELETE

```sql
INSERT INTO enrollment (student_id, section_id) VALUES (8, 1001);

INSERT INTO enrollment (student_id, section_id)
SELECT student_id, 1009 FROM student WHERE major = 'HIST'
ON CONFLICT DO NOTHING;            -- skip rows already enrolled

UPDATE enrollment SET grade = 'A'
WHERE section_id = 1003 AND student_id = 1;

DELETE FROM enrollment WHERE grade IS NULL AND section_id = 1004;
```

> Run the `WHERE` as a `SELECT` first. An `UPDATE` without `WHERE` changes every row.

---

## HW3: SQL fundamentals

Assigned this week, due next week. Load `sample-db/lab-extras.sql` first: it adds the edge cases. Autograded by comparing result sets, on your data and on a hidden dataset:

1. Students with no declared major
2. Each department and its number of courses, including departments with none
3. Sections with fewer than two students enrolled, including empty ones
4. Instructors who teach in more than one term
5. The highest-GPA student in each major (try it; we finish it in week 6)

---

## Check your understanding

1. Why does `WHERE major = NULL` return no rows?
2. What changes if `COUNT(s.section_id)` becomes `COUNT(*)` in the instructor query?
3. Why can't `WHERE` refer to `AVG(salary)`?
4. A `SELECT` alias works in `ORDER BY` but not in `WHERE`. Why?

---

## Before next class

- Read CS 186 Note 2 (SQL Part II) and Watt Appendix C
- Work on **HW3** (due next week)
