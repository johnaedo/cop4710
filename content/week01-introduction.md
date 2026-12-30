<!-- .slide: class="title-slide" -->

### COP 4710 Database Systems · Week 1

# Why Database Systems?

Dr. John Aedo<br>
University of Central Florida, Department of Computer Science

**Readings:** Adrienne Watt and Nelson Eng, *Database Design – 2nd Edition* (BCcampus, CC BY 4.0)

- Ch. 1 Before the Advent of Database Systems
- Ch. 2 Fundamental Concepts
- Ch. 3 Characteristics and Benefits of a Database
- Ch. 4 Types of Data Models
- Ch. 6 Classification of Database Management Systems

---

## Today

1. How the course works
2. Life before databases: file-based systems
3. What a DBMS adds
4. Data models, schemas, and instances
5. Levels of abstraction and data independence
6. Inside a DBMS
7. First contact with PostgreSQL

---

## How the course works

| Component | Weight |
| --- | --- |
| Homework (9) | 30% |
| Term project (5 milestones + demo) | 30% |
| Midterm (week 7) | 20% |
| Final (cumulative) | 20% |

- Readings are free: Watt & Eng (open textbook) and the UC Berkeley CS 186 notes
- One running example all term: a **university database**

---

## The course at a glance

![Course map: design and SQL in weeks 1 to 7, internals in weeks 8 to 12, NoSQL and review in weeks 13 and 14](svg/w14-course-map.svg)

Note: The three lanes match the three arcs of the course. Point out where each project milestone lands.

---

<!-- .slide: class="divider" -->

## Life before databases

---

## A file-based registrar

Each office wrote its own program and kept its own files:

```text
registrar/students.csv    1,Ana Lopez,CS,3,3.60,407-555-0101
housing/residents.csv     1,Ana Lopez,Lake Claire 214,407-555-0101
financial/accounts.csv    1,Lopez Ana,...,407-555-0101
```

- Ana changes her phone number. Which files get updated?
- Housing spells her name differently. Which one is right?
- Registrar adds a `minor` column. Every program that parses the file breaks.

---

## Problems with file-based systems

- **Redundancy:** the same fact stored in many places
- **Inconsistency:** copies drift apart after updates
- **Program–data dependence:** file layout is baked into code
- **Hard ad-hoc questions:** each new question needs a new program
- **Concurrency:** two clerks update the same file at once
- **Security:** all-or-nothing access to a file
- **Recovery:** a crash halfway through a batch leaves a mess

Note: Watt Ch. 1 lists these. Ask students which of these they have hit in their own projects.

---

## Definitions

- **Database:** a shared collection of logically related data, designed to meet an organization's information needs
- **Database management system (DBMS):** software that defines, creates, maintains, and controls access to databases
- **Database system:** the DBMS, the database, and the applications that use them

> A DBMS lets many users store and query large, shared, persistent data **efficiently, safely, and concurrently**.

---

## What a DBMS gives you

| File-system problem | DBMS answer |
| --- | --- |
| Redundancy, inconsistency | One integrated schema, constraints |
| Program–data dependence | Data independence through a schema |
| New question, new program | Declarative queries (SQL) |
| Concurrent updates | Transactions and locking |
| Crashes mid-update | Logging and recovery |
| Coarse security | Users, roles, views, privileges |

---

## Characteristics of the database approach

- **Self-describing:** the catalog stores the schema as data
- **Insulation:** programs see the schema, not the files
- **Multiple views:** each user sees what they need
- **Shared, concurrent access** with transactions

The catalog is queryable like any other data:

```sql
SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'public';
```

---

<!-- .slide: class="divider" -->

## Data models

---

## What is a data model?

A data model is a collection of concepts for describing data:

1. **Structures:** how data is organized (tables, trees, graphs, documents)
2. **Operations:** how data is queried and changed
3. **Constraints:** rules every valid database must obey

The **relational model** is the one this course builds on.

---

## A brief history of data models

| Model | Era | Idea | Example systems |
| --- | --- | --- | --- |
| Hierarchical | 1960s | Records in a tree | IBM IMS |
| Network | late 1960s–70s | Records linked by pointers | CODASYL, IDMS |
| Relational | 1970 → today | Tables and declarative queries | PostgreSQL, Oracle, SQL Server |
| Entity–relationship | 1976 | Conceptual design diagrams | Design tool, not a DBMS |
| Object / document | 1990s → today | Nested objects, JSON | MongoDB (week 13) |

Note: Codd published the relational model in 1970; Chen published the ER model in 1976.

---

## The relational model in one slide

Data lives in **relations** (tables). Each row is a fact; each column has a type.

| student_id | name | major | year | gpa |
| --- | --- | --- | --- | --- |
| 1 | Ana Lopez | CS | 3 | 3.60 |
| 3 | Chen Wei | MATH | 2 | 3.90 |
| 5 | Eli Novak | PHYS | 3 | 3.30 |

- Rows are found by **value**, not by following pointers
- Queries say **what** to retrieve; the DBMS decides **how**

---

## Schema versus instance

- **Schema:** the structure, which changes rarely

```sql
student(student_id INTEGER, name VARCHAR(60), major CHAR(4),
        year SMALLINT, gpa NUMERIC(3,2))
```

- **Instance (state):** the rows stored right now, which change constantly
- A **valid** instance satisfies every constraint in the schema

Analogy: the schema is a variable's type; the instance is its current value.

---

## Levels of abstraction

![Three-schema architecture: external views over a conceptual schema over a physical schema](svg/w01-three-schema.svg)

---

## Data independence

**Logical data independence:** change the conceptual schema without breaking external views

- Split `student` into two tables; recreate the old shape as a view

**Physical data independence:** change storage without changing queries

- Add an index on `student(major)`; every query still works, some get faster

> Data independence is the main reason the relational model won.

---

<!-- .slide: class="divider" -->

## Inside a DBMS

---

## DBMS architecture

![DBMS architecture: query processor, storage manager, and transaction manager over disk](svg/w01-architecture.svg)

---

## The life of a query

```sql
SELECT name FROM student WHERE major = 'CS';
```

1. **Parser:** checks syntax and that `student` and `major` exist (catalog)
2. **Optimizer:** chooses a plan: full scan, or an index on `major` if one exists
3. **Executor:** runs the plan, requesting pages from the storage manager
4. **Buffer manager:** serves pages from memory, or reads them from disk
5. Results stream back to the client

We open each of these boxes in weeks 8–12.

---

## The transaction manager

A **transaction** is a unit of work that is all-or-nothing:

```sql
BEGIN;
UPDATE section SET capacity = capacity - 1 WHERE section_id = 1003;
INSERT INTO enrollment VALUES (4, 1003, NULL);
COMMIT;
```

- **Lock manager:** keeps concurrent transactions from interfering
- **Log manager:** records changes so a crash can be undone or redone

Full treatment in week 12.

---

## Classifying DBMSs (Watt Ch. 6)

- **By data model:** relational, document, key-value, graph, ...
- **By number of users:** single-user (SQLite in an app) or multi-user
- **By distribution:** centralized, or distributed (homogeneous or heterogeneous)
- **By workload:**
    - OLTP: many short reads and writes (registration)
    - OLAP: few long analytical scans (enrollment trends)

---

## People around a database

- **End users:** use applications, rarely write SQL
- **Application programmers:** embed queries in code
- **Database designers:** turn requirements into schemas (weeks 2–7)
- **Database administrators:** security, backups, tuning (weeks 8–12)
- **DBMS implementers:** build the engine itself

This course gives you the designer's and programmer's skills, plus enough of the implementer's view to tune a real system.

---

## Why PostgreSQL in this course

- Open source and free, with a long history (Berkeley POSTGRES, 1986)
- Close to the SQL standard, with strong constraint support
- `EXPLAIN ANALYZE` exposes real query plans (weeks 9–11)
- Real transactions and isolation levels (week 12)

Same SQL, different engine: most of what you learn transfers to MySQL, SQL Server, Oracle, and SQLite.

---

## First contact

```sql
SELECT name, gpa
FROM student
WHERE major = 'CS'
ORDER BY gpa DESC;
```

| name | gpa |
| --- | --- |
| Fatima Khan | 3.80 |
| Ana Lopez | 3.60 |
| Ben Okafor | 3.10 |
| Dana Smith | 2.70 |

---

## HW1: set up PostgreSQL

```bash
# from the course folder: start PostgreSQL and MongoDB
# (the first start loads the sample database)
docker compose up -d

# open a SQL prompt
docker compose exec postgres psql -U student -d cop4710

# check your homework before submitting
docker compose run --rm grader hw1 homework/hw1/hw1.sql
```

Inside `psql`:

| Command | What it does |
| --- | --- |
| `\dt` | list tables |
| `\d student` | describe a table |
| `SELECT * FROM course;` | run a query (end with `;`) |
| `\q` | quit |

Due next week: `hw1.sql` (three queries of your own) and a screenshot. Full instructions: `homework/hw1/README.md`.

---

## Check your understanding

1. Give two problems a file-based system has that a DBMS solves, and name the DBMS component that solves each.
2. Adding an index is an example of which kind of data independence?
3. Is "every student has a unique id" part of the schema or the instance?
4. Registration and an end-of-term enrollment report: which is OLTP and which is OLAP?

---

## Before next class

- Read Watt Ch. 5, 8, 10 (data modeling and ER)
- Finish **HW1** (due next week)
- Form project teams of 3–4 by the end of week 2
- Think of a domain your team knows well: you will model it next week
