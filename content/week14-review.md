<!-- .slide: class="title-slide" -->

### COP 4710 Database Systems · Week 14

# Project Demos and Course Review

Dr. John Aedo<br>
University of Central Florida, Department of Computer Science

**Readings:** review of the term's material

- Watt and Eng, *Database Design – 2nd Edition* (BCcampus, CC BY 4.0): Ch. 1–12, 15–16
- UC Berkeley CS 186 Course Notes: Notes 1–12 and 14
- Course handouts: triggers and window functions, 3NF synthesis, RAID, hash indexes, NoSQL

---

## Today

1. Project demos: format and grading
2. The course in one picture
3. Review: design and SQL
4. Review: internals
5. Review: transactions and NoSQL
6. Practice problems
7. Final exam logistics

---

## Project demos

10 minutes per team, then 3 minutes of questions:

| Minutes | Show |
| --- | --- |
| 1 | the domain and the ER diagram |
| 2 | the schema, FDs, and one normalization decision |
| 2 | three queries running live, including your most complex |
| 2 | indexing: before and after plans, and the speedup |
| 2 | the MongoDB design and what changed |
| 1 | what you would do differently |

Graded on correctness, design justification, and clarity. Every member speaks.

---

## The course in one picture

![Course map: design and SQL, internals, and beyond relational](svg/w14-course-map.svg)

---

## Outcomes, revisited

| You can now… | Weeks |
| --- | --- |
| choose how to store and access large data | 8, 9, 10 |
| explain how DBMS components interact | 1, 10, 11, 12 |
| normalize a schema to BCNF or 3NF | 7 |
| write correct SQL | 5, 6 |
| build complex queries | 4, 5, 6 |
| index data and read query plans | 9, 11 |
| reason about disks, SSDs, and RAID | 8 |
| design for a NoSQL system | 13 |

---

<!-- .slide: class="divider" -->

## Review: design and SQL

---

## Design, in six sentences

1. A DBMS gives shared, persistent data with **independence**, **integrity**, **concurrency**, and **recovery**.
2. The ER model captures entities, relationships, keys, cardinality, and participation.
3. Mapping: 1:N becomes a foreign key on the N side; M:N becomes a table; a weak entity borrows its owner's key.
4. FDs are business rules; closure X⁺ finds keys.
5. BCNF: every determinant is a superkey. 3NF also allows a prime right side, and preserves dependencies.
6. Decompositions must be **lossless**: the shared attributes must be a key of one piece.

---

## SQL, in six sentences

1. Logical order: FROM, WHERE, GROUP BY, HAVING, SELECT, DISTINCT, ORDER BY, LIMIT.
2. `NULL` makes comparisons **unknown**; `WHERE` keeps only true rows.
3. Outer joins keep unmatched rows; filters on the optional side belong in `ON`.
4. Every non-aggregated `SELECT` column must appear in `GROUP BY`.
5. Prefer `NOT EXISTS` over `NOT IN` when `NULL`s are possible.
6. Window functions keep rows; `GROUP BY` collapses them.

---

<!-- .slide: class="divider" -->

## Review: internals

---

## Formula sheet

| Quantity | Formula |
| --- | --- |
| RAID 5 / 6 usable capacity | N − 1 / N − 2 disks |
| B+ tree height | ⌈log<sub>F</sub>(entries)⌉, F ≈ 2/3 of max fanout |
| External sort passes | 1 + ⌈log<sub>B−1</sub> ⌈N / B⌉⌉; cost 2N × passes |
| Block nested loops | M + ⌈M / (B − 2)⌉ × N |
| Index nested loops | M + \|R\| × (cost per probe) |
| Sort-merge (optimized) | 3(M + N), when B > √(larger) |
| Grace hash join | 3(M + N), when B > √(smaller) |
| Selectivity of p1 AND p2 | sel(p1) × sel(p2), assuming independence |

---

## Internals, in six sentences

1. Cost means **page I/Os**; sequential I/O beats random I/O.
2. Slotted pages give stable record ids; the buffer manager pins, unpins, and evicts.
3. Clustered indexes make range scans cheap; unclustered ones only help selective queries.
4. B+ trees stay balanced by splitting leaves (copy up) and internal nodes (push up).
5. Hash join and sort-merge are about 3(M + N); nested loops can be thousands of times worse.
6. The optimizer searches left-deep plans with dynamic programming, and is only as good as its **estimates**.

---

<!-- .slide: class="divider" -->

## Review: transactions and NoSQL

---

## Six more sentences

1. ACID: the log gives atomicity and durability; concurrency control gives isolation.
2. A schedule is conflict serializable if and only if its precedence graph is acyclic.
3. Strict 2PL guarantees serializability and avoids cascading aborts; deadlocks are detected and broken.
4. PostgreSQL uses MVCC: read committed by default; serializable via SSI, which may abort.
5. WAL: log before data, and log before commit. ARIES recovers with analysis, redo, undo.
6. NoSQL trades general querying for scale or flexibility; design documents from the queries.

---

<!-- .slide: class="divider" -->

## Practice problems

---

## Practice 1: SQL

Write a query that lists each department with the number of **distinct students** enrolled in its fall 2026 sections, including departments with none, sorted by that count.

Note: SELECT d.dept_id, COUNT(DISTINCT e.student_id) FROM department d LEFT JOIN course c ON c.dept_id = d.dept_id LEFT JOIN section s ON s.course_id = c.course_id AND s.term = '2026FA' LEFT JOIN enrollment e ON e.section_id = s.section_id GROUP BY d.dept_id ORDER BY 2 DESC. Result: CS 5, MATH 5, HIST 1, PHYS 1 (ties in any order).

---

## Practice 2: normalization

R(A, B, C, D, E) with F = { A → B, BC → D, D → A }

1. Find all candidate keys.
2. Is R in 3NF? In BCNF?
3. Decompose R into BCNF. Is your decomposition dependency-preserving?

Note: Keys: E must be in every key. {A,C,E}⁺ = all; {B,C,E}⁺ = all; {C,D,E}⁺ = all. Keys ACE, BCE, CDE. Every right side (B, D, A) is prime, so R is in 3NF. Not BCNF: A → B has a non-superkey left side. BCNF: split on A → B: (A,B) and (A,C,D,E); then D → A violates in ACDE: (D,A) and (C,D,E). Result (A,B), (D,A), (C,D,E): lossless, but BC → D is not preserved.

---

## Practice 3: costs

R has 2,000 pages, S has 400 pages, B = 42.

1. Block nested loops cost with S as the outer relation?
2. Grace hash join cost? Is B large enough?
3. How many passes to sort R?

Note: (1) 400 + ⌈400/40⌉ × 2000 = 400 + 10 × 2000 = 20,400. (2) 3 × 2400 = 7,200; √400 = 20 < 42, so yes. (3) Pass 0: ⌈2000/42⌉ = 48 runs; 41-way merge needs 2 passes (41 < 48 ≤ 1681); total 3 passes.

---

## Practice 4: transactions

Schedule: R1(A), R2(B), W2(A), R3(A), W1(B), W3(C), C1, C2, C3

1. Draw the precedence graph. Is the schedule conflict serializable?
2. Could this schedule happen under strict 2PL?

Note: Conflicts: R1(A) before W2(A) gives T1 → T2. R2(B) before W1(B) gives T2 → T1. Cycle, so not conflict serializable. W2(A) before R3(A) gives T2 → T3. Under strict 2PL, W2(A) needs an X lock on A while T1 still holds its S lock on A (until C1), so T2 must wait: the schedule cannot occur.

---

## The final exam

- Cumulative, with emphasis on weeks 8–13
- Format: short answers, cost calculations, one SQL problem, one normalization problem, one transaction schedule
- Allowed: one page of handwritten notes, both sides; a basic calculator
- The formula sheet slide in this deck is a good start for your notes

---

## Where to go next

- **Distributed databases:** consensus (Raft), distributed transactions, geo-replication
- **Analytics:** column stores, data warehouses, DuckDB
- **Streams:** Kafka, event sourcing
- **Search and vectors:** inverted indexes, nearest-neighbor indexes
- **Internals:** read the PostgreSQL source; CMU and Berkeley publish advanced database course materials online

---

## Thank you

- Complete the course evaluation
- Final project reports are due at the end of this week
- Office hours continue through finals week
