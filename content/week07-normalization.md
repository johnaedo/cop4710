<!-- .slide: class="title-slide" -->

### COP 4710 Database Systems · Week 7

# Schema Refinement and Normalization

Dr. John Aedo<br>
University of Central Florida, Department of Computer Science

**Readings**

- Watt and Eng, *Database Design – 2nd Edition* (BCcampus, CC BY 4.0), Ch. 11 Functional Dependencies; Ch. 12 Normalization
- UC Berkeley CS 186 Course Notes, DB Design note, section 3: FDs and Normalization
- Course handout: *Minimal Covers and 3NF Synthesis* (`handouts/week07-3nf-synthesis.md`)

---

## Today

1. What goes wrong in a bad schema: anomalies
2. Functional dependencies
3. Armstrong's axioms and attribute closure
4. Normal forms: 1NF, 2NF, 3NF, BCNF
5. Decomposition: lossless and dependency-preserving
6. BCNF decomposition and 3NF synthesis
7. Midterm review

---

## One wide table

`grade_report(sid, cid, sname, major, bldg, title, grade)`

| sid | cid | sname | major | bldg | title | grade |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | COP4710 | Ana Lopez | CS | HEC | Database Systems | A |
| 1 | COP4600 | Ana Lopez | CS | HEC | Operating Systems | B |
| 2 | COP4710 | Ben Okafor | CS | HEC | Database Systems | B |
| 3 | MAS3105 | Chen Wei | MATH | MSB | Matrix and Linear Algebra | A |

`sid` = student id, `cid` = course id, `bldg` = the major department's building

---

## Anomalies

- **Redundancy:** "CS is in HEC" is stored 3 times; "COP4710 is Database Systems" twice
- **Update anomaly:** CS moves to a new building. Miss one row and the data contradicts itself.
- **Insertion anomaly:** a new course with no students can't be stored: `sid` is part of the key
- **Deletion anomaly:** Chen drops MAS3105, and we lose the fact that MATH is in MSB

> Every anomaly comes from storing a fact about one thing (a student, a course, a major) in a table keyed by something else.

---

## Functional dependencies

**X → Y** ("X determines Y"): any two rows that agree on X also agree on Y.

In `grade_report`:

- sid → sname, major
- major → bldg
- cid → title
- sid, cid → grade

FDs come from the **meaning** of the data (business rules), not from one instance. An instance can disprove an FD but can never prove one.

---

## Dependency diagram

![Full, partial, and transitive dependencies in grade_report](svg/w07-fd-diagram.svg)

---

## Armstrong's axioms

Sound and complete rules for deriving FDs:

| Rule | If | Then |
| --- | --- | --- |
| Reflexivity | Y ⊆ X | X → Y |
| Augmentation | X → Y | XZ → YZ |
| Transitivity | X → Y and Y → Z | X → Z |

Useful derived rules:

- **Union:** X → Y and X → Z give X → YZ
- **Decomposition:** X → YZ gives X → Y and X → Z
- **Pseudotransitivity:** X → Y and WY → Z give WX → Z

F⁺ (the **closure** of F) is every FD derivable from F.

---

## Attribute closure X⁺

The set of attributes X determines. Algorithm:

1. result ← X
2. Repeat until nothing changes: for each FD A → B, if A ⊆ result, add B
3. Return result

{sid}⁺:

- start: {sid}
- sid → sname, major: {sid, sname, major}
- major → bldg: {sid, sname, major, bldg}
- no other FD applies: **{sid, sname, major, bldg}**

X is a **superkey** exactly when X⁺ contains every attribute.

---

## Finding keys

- {sid}⁺ = {sid, sname, major, bldg}: not a key
- {cid}⁺ = {cid, title}: not a key
- {sid, cid}⁺ = all seven attributes: **superkey**
- Neither {sid} nor {cid} alone works, so {sid, cid} is a **candidate key**

Shortcut: an attribute that appears on **no right-hand side** (here `sid`, `cid`) must be in every key.

---

<!-- .slide: class="divider" -->

## Normal forms

---

## Normal forms nest

![Nested normal forms from 1NF to 4NF](svg/w07-normal-forms.svg)

---

## 1NF and 2NF

**1NF:** every cell holds one atomic value.

| sid | courses |
| --- | --- |
| 1 | COP4710, COP4600 |

Not 1NF. Fix: one row per (sid, course).

**2NF:** 1NF, and no non-prime attribute depends on **part** of a candidate key.

- **Prime attribute:** belongs to some candidate key
- `grade_report` violates 2NF: sid → sname, and sid is only part of the key {sid, cid}

---

## 3NF

For every nontrivial FD X → A, either:

- X is a superkey, or
- A is prime (part of some candidate key)

Remove the partial dependencies, leaving `student_info(sid, sname, major, bldg)`.

- major → bldg: `major` is not a superkey; `bldg` is not prime
- A **transitive** dependency sid → major → bldg. Not 3NF.

---

## BCNF

For every nontrivial FD X → A, **X is a superkey**.

- Stricter than 3NF: drops the "A is prime" escape clause
- Every attribute depends on "the key, the whole key, and nothing but the key"
- Most 3NF schemas met in practice are already in BCNF

The test for a relation R:

1. For each FD X → Y that applies to R, compute X⁺
2. If X⁺ doesn't contain all of R, then X → Y violates BCNF

---

<!-- .slide: class="divider" -->

## Decomposition

---

## A decomposition must not lose data

Split on `major` (other columns omitted): R1(sid, major) and R2(major, cid, grade).

| R1.sid | major |
| --- | --- |
| 1 | CS |
| 2 | CS |

| major | cid | grade |
| --- | --- | --- |
| CS | COP4710 | A |
| CS | COP4710 | B |

R1 ⋈ R2 now says Ana got **both** an A and a B. Spurious rows mean information is lost.

---

## Lossless-join test

Decomposing R into R1 and R2 is **lossless** if and only if

**(R1 ∩ R2) → R1** or **(R1 ∩ R2) → R2** is in F⁺

In words: the shared attributes are a key of one of the pieces.

- R1(sid, major), R2(major, cid, grade): shared {major}; {major}⁺ = {major, bldg}. **Lossy.**
- R1(sid, sname, major, bldg), R2(sid, cid, title, grade): shared {sid}; {sid}⁺ ⊇ R1. **Lossless.**

---

## Dependency preservation

A decomposition **preserves** F if every FD can be checked inside one piece, with no join.

Why it matters: checking an FD that spans pieces requires a join on every insert.

The ideal decomposition is lossless **and** dependency-preserving. BCNF guarantees the first but not always the second.

---

## BCNF decomposition algorithm

While some relation R is not in BCNF:

1. Pick a violating FD X → Y in R
2. Replace R with **R1 = X⁺ ∩ R** and **R2 = R − (X⁺ − X)**

Each split is lossless, because X is a key of R1.

---

## BCNF decomposition of grade_report

![Decomposition tree from grade_report to four BCNF relations](svg/w07-bcnf-tree.svg)

---

## When BCNF loses a dependency

`tutoring(student, course, tutor)`. Each tutor covers one course; each student has one tutor per course.

- tutor → course
- student, course → tutor

Candidate keys: {student, course} and {student, tutor}.

- tutor → course violates BCNF (`tutor` is not a superkey)
- Decompose: (tutor, course) and (student, tutor), which is lossless
- But "student, course → tutor" now spans both tables: **not preserved**

The original **is** in 3NF, because `course` is prime. Here 3NF keeps the dependency at the price of some redundancy.

---

## Minimal cover

Before 3NF synthesis, simplify F to a **minimal cover** F<sub>c</sub>:

1. Right sides become single attributes
2. Remove extraneous left-side attributes
3. Remove redundant FDs (derivable from the rest)

Example: F = { A → BC, B → C, A → B, AB → C }

- Split: A → B, A → C, B → C, AB → C
- AB → C: B alone determines C, so it becomes B → C (a duplicate)
- A → C follows from A → B and B → C, so remove it
- F<sub>c</sub> = { A → B, B → C }

---

## 3NF synthesis

1. Compute a minimal cover F<sub>c</sub>
2. For each left side X in F<sub>c</sub>, make a relation of X plus everything X determines
3. If no relation contains a candidate key, add one that does
4. Drop any relation contained in another

For `grade_report`:

| From | Relation |
| --- | --- |
| sid → sname, major | (sid, sname, major) |
| major → bldg | (major, bldg) |
| cid → title | (cid, title) |
| sid, cid → grade | (sid, cid, grade), which contains the key |

Always lossless **and** dependency-preserving.

---

## Beyond BCNF, briefly

`offering(course, instructor, textbook)`: every instructor of a course uses every textbook of that course.

- No nontrivial FDs, so it is in BCNF, yet it is full of redundancy
- **Multivalued dependency** course ↠ instructor: instructors and textbooks are independent lists
- **4NF** splits it into (course, instructor) and (course, textbook)

Rare in practice; ER designs that model the two lists separately avoid it.

---

## Should you ever denormalize?

- Normalization optimizes for **correct updates**
- Read-heavy reporting may prefer fewer joins
- Prefer **materialized views** or summary tables over a denormalized base schema
- If you do denormalize, write down which FDs you are now enforcing in code

> Normalize first. Denormalize later, on purpose, with measurements.

---

## Project M2: normalized schema

- List every FD for your schema (from your requirements, not your data)
- Show each table is in BCNF, or justify 3NF
- Show one decomposition you performed and why it is lossless
- Load realistic seed data that respects every constraint

---

## Midterm: weeks 1–7

- DBMS architecture and data independence
- ER modeling and ER → relational mapping
- Relational algebra: write and read expressions
- SQL: joins, aggregation, subqueries, `NULL`s, views
- FDs, closure, keys, normal forms, decomposition

Format: short answers, an ER design, algebra and SQL to write, one normalization problem. One page of handwritten notes allowed.

---

## Check your understanding

1. Compute {major}⁺ for `grade_report`. Is `major` a key?
2. Is (sid, sname, major, bldg) in 3NF? In BCNF? Why?
3. Why is the R1(sid, major) / R2(major, cid, grade) split lossy?
4. Give a case where you would choose 3NF over BCNF.

---

## Before next class

- Read CS 186 Notes 3 (Disks and Files) and 5 (Buffer Management)
- Read the RAID handout (`handouts/week08-raid.md`)
- **HW4** and **Project M2** due this week; **midterm** this week
- **HW5** (normalization) assigned, due next week
