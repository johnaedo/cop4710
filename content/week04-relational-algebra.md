<!-- .slide: class="title-slide" -->

### COP 4710 Database Systems · Week 4

# Relational Algebra

Dr. John Aedo<br>
University of Central Florida, Department of Computer Science

**Readings:** UC Berkeley CS 186 Course Notes

- Note 6: Relational Algebra

**Reference:** Watt and Eng, *Database Design – 2nd Edition*, Ch. 7 (review)

---

## Today

1. Why an algebra?
2. The five basic operators: σ, π, ×, ∪, −
3. Renaming, joins, intersection, division
4. Composing queries as trees
5. Algebra ↔ SQL
6. A glimpse of relational calculus

---

## Why learn an algebra?

- SQL says **what**; the DBMS must decide **how**
- Every SQL query is translated into a **relational algebra expression**
- The optimizer rewrites that expression into a cheaper one (week 11)
- Algebra is **closed**: every operator takes relations and returns a relation, so operators compose

> Algebra is the language the DBMS thinks in.

---

## Three operators, three pictures

![Selection keeps rows, projection keeps columns, join pairs matching rows](svg/w04-operators.svg)

---

## Selection σ

**σ<sub>condition</sub>(R)** returns the rows of R that satisfy the condition.

σ<sub>major='CS' ∧ gpa > 3.5</sub>(student)

| student_id | name | major | year | gpa |
| --- | --- | --- | --- | --- |
| 1 | Ana Lopez | CS | 3 | 3.60 |
| 6 | Fatima Khan | CS | 2 | 3.80 |

- Conditions use =, ≠, <, ≤, >, ≥ combined with ∧, ∨, ¬
- Output schema = input schema
- σ is commutative: σ<sub>c1</sub>(σ<sub>c2</sub>(R)) = σ<sub>c2</sub>(σ<sub>c1</sub>(R)) = σ<sub>c1 ∧ c2</sub>(R)

---

## Projection π

**π<sub>attributes</sub>(R)** keeps only the listed columns.

π<sub>major</sub>(student)

| major |
| --- |
| CS |
| MATH |
| PHYS |
| HIST |
| NULL |

- In algebra, duplicates disappear (sets). Eight students, five rows.
- SQL keeps duplicates unless you write `DISTINCT`

---

## Cross product ×

**R × S** pairs every row of R with every row of S.

- Result has |R| × |S| rows and all columns of both
- `student × enrollment`: 8 × 16 = 128 rows, most of them meaningless
- Useful only when followed by a selection that matches rows up

σ<sub>student.student_id = enrollment.student_id</sub>(student × enrollment)

That pattern is so common it gets its own operator: **join**.

---

## Set operators: ∪, −, ∩

Inputs must be **union-compatible**: same number of columns with matching types.

- **R ∪ S:** rows in either
- **R − S:** rows in R but not in S
- **R ∩ S** = R − (R − S): rows in both

Students enrolled in fall 2026 but not in spring 2026:

π<sub>student_id</sub>(enrollment ⋈ σ<sub>term='2026FA'</sub>(section)) − π<sub>student_id</sub>(enrollment ⋈ σ<sub>term='2026SP'</sub>(section))

---

## Renaming ρ

**ρ<sub>S(B1, …, Bn)</sub>(R)** renames a relation and, optionally, its columns.

Needed for **self-joins**. Courses and the prerequisites of their prerequisites:

ρ<sub>P1</sub>(prereq) ⋈<sub>P1.prereq_id = P2.course_id</sub> ρ<sub>P2</sub>(prereq)

| P1.course_id | P1.prereq_id | P2.prereq_id |
| --- | --- | --- |
| COP4710 | COP3503C | COP3223C |
| COP4600 | COP3503C | COP3223C |

---

## Joins

| Join | Definition |
| --- | --- |
| Theta join R ⋈<sub>θ</sub> S | σ<sub>θ</sub>(R × S) |
| Equijoin | theta join where θ uses only = |
| Natural join R ⋈ S | equijoin on **all** same-named columns, keeping one copy of each |

Natural join of `student` and `enrollment` matches on `student_id`.

> Danger: natural join of `instructor` and `department` matches on `dept_id` **and** `name`. Same column name, different meaning.

---

## Division ÷

**R ÷ S:** the values in R that are paired with **every** row of S.

"Which students have taken **every** MATH course offered in fall 2026?"

- R = π<sub>student_id, course_id</sub>(enrollment ⋈ section)
- S = π<sub>course_id</sub>(σ<sub>dept_id='MATH'</sub>(course) ⋈ σ<sub>term='2026FA'</sub>(section))
- R ÷ S = { 3 } (Chen took MAC2311C and MAS3105)

Expressed with basic operators:

π<sub>x</sub>(R) − π<sub>x</sub>((π<sub>x</sub>(R) × S) − R)

---

## Building queries as trees

Names of CS students who earned an A:

π<sub>name</sub>(σ<sub>major='CS' ∧ grade='A'</sub>(student ⋈ enrollment))

- Read the expression inside out, or draw it as a tree
- Leaves are tables; internal nodes are operators; the root produces the answer
- The same query has many equivalent trees, with very different costs

---

## Equivalent trees

![The same query with selections applied after the join and pushed down below it](svg/w04-query-tree.svg)

---

## Useful equivalences

- **Cascade:** σ<sub>c1 ∧ c2</sub>(R) = σ<sub>c1</sub>(σ<sub>c2</sub>(R))
- **Push selection through join:** σ<sub>c</sub>(R ⋈ S) = σ<sub>c</sub>(R) ⋈ S when c uses only R's columns
- **Join is commutative and associative:** R ⋈ S = S ⋈ R, (R ⋈ S) ⋈ T = R ⋈ (S ⋈ T)
- **Push projection down:** keep only the columns needed above

Each rule preserves the answer and may change the cost by orders of magnitude.

---

## Algebra to SQL

| Algebra | SQL |
| --- | --- |
| σ<sub>c</sub>(R) | `SELECT * FROM R WHERE c` |
| π<sub>a,b</sub>(R) | `SELECT DISTINCT a, b FROM R` |
| R × S | `SELECT * FROM R CROSS JOIN S` |
| R ⋈<sub>θ</sub> S | `SELECT * FROM R JOIN S ON θ` |
| R ∪ S, R − S, R ∩ S | `UNION`, `EXCEPT`, `INTERSECT` |
| ρ<sub>T</sub>(R) | `FROM R AS T` |
| R ÷ S | double `NOT EXISTS` (week 6) |

---

## Translate this

π<sub>title</sub>(course ⋈ σ<sub>term='2026FA' ∧ instr_id=101</sub>(section))

```sql
SELECT DISTINCT c.title
FROM course c
JOIN section s ON s.course_id = c.course_id
WHERE s.term = '2026FA' AND s.instr_id = 101;
```

| title |
| --- |
| Computer Science II |
| Operating Systems |

---

## Bags versus sets

| | Algebra (sets) | SQL (bags) |
| --- | --- | --- |
| π | removes duplicates | keeps them; add `DISTINCT` |
| ∪ | removes duplicates | `UNION` removes; `UNION ALL` keeps |
| − | set difference | `EXCEPT` removes; `EXCEPT ALL` subtracts counts |

Why does SQL keep duplicates? Removing them requires a sort or hash, which is expensive, and counts often matter (`AVG` over duplicates).

---

## Relational calculus, briefly

Tuple relational calculus says **what** the answer is, with no operator order:

{ t.name | t ∈ student ∧ t.major = 'CS' ∧ ∃ e ∈ enrollment (e.student_id = t.student_id ∧ e.grade = 'A') }

- **Codd's theorem:** safe relational calculus and relational algebra have the same expressive power
- A language with that power is **relationally complete**
- SQL's `SELECT … WHERE EXISTS` comes straight from calculus

---

## Practice

Write algebra for:

1. Titles of courses with no prerequisites
2. Names of instructors who teach in both fall and spring 2026
3. Pairs of students who share at least one section
4. Students enrolled in **every** section Codd teaches

Note: (1) π_title(course) − π_title(course ⋈_{course_id} prereq). (2) intersection of two projections. (3) self-join of enrollment with s1 < s2. (4) division.

---

## Check your understanding

1. Why does π<sub>major</sub>(student) return 5 rows when there are 8 students?
2. Rewrite R ∩ S using only − .
3. When is σ<sub>c</sub>(R ⋈ S) = σ<sub>c</sub>(R) ⋈ S **not** valid?
4. What goes wrong with a natural join of `instructor` and `department`?

---

## Before next class

- Read Watt Ch. 16 and CS 186 Note 1 (SQL Part I)
- Have the sample database loaded: Lab 5 runs on it
