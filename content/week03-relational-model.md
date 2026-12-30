<!-- .slide: class="title-slide" -->

### COP 4710 Database Systems · Week 3

# The Relational Model and SQL DDL

Dr. John Aedo<br>
University of Central Florida, Department of Computer Science

**Readings:** Adrienne Watt and Nelson Eng, *Database Design – 2nd Edition* (BCcampus, CC BY 4.0)

- Ch. 7 The Relational Data Model
- Ch. 9 Integrity Rules and Constraints
- Ch. 15 SQL Structured Query Language
- Appendix A University Registration Data Model Example

---

## Today

1. Relations, tuples, attributes, domains
2. Keys and integrity constraints
3. Creating tables in SQL
4. Foreign keys and referential actions
5. Mapping an ER diagram to tables
6. The course's university schema

---

## Vocabulary

| Formal | Informal | Example |
| --- | --- | --- |
| Relation | Table | `student` |
| Tuple | Row | (1, 'Ana Lopez', 'CS', 3, 3.60) |
| Attribute | Column | `gpa` |
| Domain | Type + allowed values | `NUMERIC(3,2)` between 0 and 4 |
| Degree | Number of columns | 5 |
| Cardinality | Number of rows | 8 |

**Relation schema:** `student(student_id, name, major, year, gpa)`

---

## Properties of a relation

- Rows are **unordered**; columns are referred to by **name**
- No two rows are identical (a relation is a **set**)
- Each cell holds one **atomic** value from the column's domain
- `NULL` marks a missing or inapplicable value

> SQL tables are **bags** (multisets): duplicates are allowed unless a key forbids them. That difference matters in week 5.

---

## Keys in the relational model

- **Superkey / candidate key / primary key:** as in the ER model
- **Primary key:** chosen candidate key; may not be `NULL`
- **Alternate keys:** other candidate keys, declared `UNIQUE`
- **Foreign key:** a set of columns whose values must match a key in another (or the same) table

```sql
CREATE TABLE enrollment (
  student_id INTEGER REFERENCES student,
  section_id INTEGER REFERENCES section,
  grade      CHAR(2),
  PRIMARY KEY (student_id, section_id)
);
```

---

## Integrity rules (Watt Ch. 9)

| Rule | Says | SQL |
| --- | --- | --- |
| Domain | Values come from the column's domain | types, `CHECK` |
| Entity integrity | Primary key values are never `NULL` | `PRIMARY KEY` |
| Referential integrity | A foreign key matches an existing key, or is `NULL` | `REFERENCES` |
| Key | No two rows share a candidate key | `PRIMARY KEY`, `UNIQUE` |
| Business rules | Anything else the organization requires | `CHECK`, triggers |

The DBMS **rejects** any change that would violate a declared constraint.

---

## CREATE TABLE

```sql
CREATE TABLE student (
  student_id INTEGER      PRIMARY KEY,
  name       VARCHAR(60)  NOT NULL,
  major      CHAR(4)      REFERENCES department,
  year       SMALLINT     CHECK (year BETWEEN 1 AND 5),
  gpa        NUMERIC(3,2) CHECK (gpa BETWEEN 0 AND 4)
);
```

- Column constraints sit on the column; table constraints (composite keys) go after the columns
- `REFERENCES department` with no column list refers to its primary key

---

## Common PostgreSQL types

| Type | Use |
| --- | --- |
| `INTEGER`, `BIGINT`, `SMALLINT` | whole numbers |
| `NUMERIC(p,s)` | exact decimals: money, GPA |
| `REAL`, `DOUBLE PRECISION` | approximate floats: measurements |
| `CHAR(n)`, `VARCHAR(n)`, `TEXT` | strings |
| `DATE`, `TIMESTAMP`, `INTERVAL` | time |
| `BOOLEAN` | true / false / unknown |
| `GENERATED ALWAYS AS IDENTITY` | auto-numbered keys |

Never store money in a float.

---

## Constraints in action

```sql
INSERT INTO enrollment VALUES (99, 1003, NULL);
```

```text
ERROR:  insert or update on table "enrollment" violates
        foreign key constraint "enrollment_student_id_fkey"
DETAIL: Key (student_id)=(99) is not present in table "student".
```

```sql
UPDATE student SET gpa = 4.7 WHERE student_id = 1;
```

```text
ERROR:  new row for relation "student" violates
        check constraint "student_gpa_check"
```

---

## Referential actions

What happens to enrollments when a student row is deleted?

```sql
student_id INTEGER REFERENCES student ON DELETE CASCADE
```

| Action | Effect on referencing rows |
| --- | --- |
| `NO ACTION` / `RESTRICT` (default) | reject the delete |
| `CASCADE` | delete them too |
| `SET NULL` | set the foreign key to `NULL` |
| `SET DEFAULT` | set it to the column default |

The same options exist for `ON UPDATE`.

Note: The sample schema uses ON DELETE CASCADE from enrollment to student only. Ask: should deleting a department cascade to its courses?

---

## Changing a schema

```sql
ALTER TABLE student ADD COLUMN email VARCHAR(80) UNIQUE;
ALTER TABLE student ALTER COLUMN name SET NOT NULL;
ALTER TABLE course  ADD CONSTRAINT credits_ok
                    CHECK (credits BETWEEN 1 AND 6);
ALTER TABLE student DROP COLUMN email;

DROP TABLE prereq;              -- fails if other tables depend on it
DROP TABLE prereq CASCADE;      -- also drops dependent constraints
```

DDL changes the **schema**; DML (`INSERT`, `UPDATE`, `DELETE`) changes the **instance**.

---

<!-- .slide: class="divider" -->

## From ER to tables

---

## Mapping rules

| ER construct | Relational mapping |
| --- | --- |
| Strong entity | Table; key becomes primary key |
| 1:N relationship | Foreign key on the **N** side |
| 1:1 relationship | Foreign key on either side (prefer the total-participation side), `UNIQUE` |
| M:N relationship | New table; key = both foreign keys |
| Relationship attributes | Columns of the table that holds the relationship |
| Weak entity | Table; key = owner's key + partial key; `ON DELETE CASCADE` |
| Multivalued attribute | Separate table (owner key, value) |

---

## Mapping M:N: Enrolls

![Student, Enrolls, and Section mapped to three tables](svg/w03-er-to-relational.svg)

---

## Mapping 1:N: Teaches

Each section has one instructor; an instructor teaches many sections.

```sql
CREATE TABLE section (
  section_id INTEGER PRIMARY KEY,
  course_id  CHAR(8) NOT NULL REFERENCES course,
  term       CHAR(6) NOT NULL,
  instr_id   INTEGER REFERENCES instructor,  -- the N side holds the FK
  ...
);
```

- `NOT NULL` on `course_id` enforces total participation of Section
- `instr_id` may be `NULL`: an instructor TBA is allowed

---

## Weak entity: a design decision

Strict ER mapping of Section (weak, owned by Course):

```sql
PRIMARY KEY (course_id, term, sec_no),
FOREIGN KEY (course_id) REFERENCES course ON DELETE CASCADE
```

Our schema instead gives `section` a **surrogate key** `section_id`:

- Shorter foreign keys in `enrollment`
- Add `UNIQUE (course_id, term, sec_no)` to keep the natural key enforced
- Trade-off: one more column, one more index

---

## Mapping ISA hierarchies

Person → Student, Instructor. Three options:

1. **Table per class:** `person(id, name)`, `student(id → person, gpa)`, `instructor(id → person, salary)`
2. **Subclasses only:** `student(id, name, gpa)`, `instructor(id, name, salary)`
3. **Single table:** `person(id, name, kind, gpa, salary)` with `NULL`s

| | Queries on all people | Overlap allowed | Wasted `NULL`s |
| --- | --- | --- | --- |
| 1 | easy (one table) | yes | none |
| 2 | needs `UNION` | duplicated data | none |
| 3 | easy | yes | many |

---

## The university schema

![University database schema with foreign keys](svg/w03-schema-diagram.svg)

---

## Self-referencing: prerequisites

`prereq` relates Course to Course in two **roles**:

```sql
CREATE TABLE prereq (
  course_id CHAR(8) REFERENCES course,   -- the course
  prereq_id CHAR(8) REFERENCES course,   -- what it requires
  PRIMARY KEY (course_id, prereq_id)
);
```

| course_id | prereq_id |
| --- | --- |
| COP3503C | COP3223C |
| COP4710 | COP3503C |

Week 6 follows these chains with a recursive query.

---

## Loading data

```sql
INSERT INTO department VALUES ('CS', 'Computer Science', 'HEC');

INSERT INTO course (course_id, title, dept_id, credits)
VALUES ('COP4710', 'Database Systems', 'CS', 3);
```

- List columns explicitly in real code
- Insert parents before children (departments → courses → sections)
- Bulk loads: `\copy course FROM 'course.csv' WITH (FORMAT csv, HEADER)`

---

## Practice: your project schema

Not graded on its own: this is the first draft of Project M2. Check it any time with `docker compose run --rm grader m2 project/team/m2/`.

Implement your project's ER diagram as tables:

1. Write `schema.sql` with every table, key, and foreign key
2. Add at least three `CHECK` constraints that encode business rules
3. Write `seed.sql` with 5–10 rows per table
4. Show one insert that each constraint rejects, with the error message

---

## Check your understanding

1. Why may a primary key never be `NULL`, while a foreign key may?
2. A 1:N relationship maps to a foreign key on which side, and why?
3. Map *Member borrows Copy (checkout, due)* from last week's library.
4. When would you choose single-table ISA mapping despite the `NULL`s?

---

## Before next class

- Read CS 186 Note 6 (Relational Algebra)
- **HW2** and **Project M1** due this week
