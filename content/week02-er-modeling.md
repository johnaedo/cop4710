<!-- .slide: class="title-slide" -->

### COP 4710 Database Systems · Week 2

# Conceptual Design with the ER Model

Dr. John Aedo<br>
University of Central Florida, Department of Computer Science

**Readings:** Adrienne Watt and Nelson Eng, *Database Design – 2nd Edition* (BCcampus, CC BY 4.0)

- Ch. 5 Data Modelling
- Ch. 8 The Entity Relationship Data Model
- Ch. 10 ER Modelling
- Appendix B Sample ERD Exercises

---

## Today

1. Where ER modeling fits in database design
2. Entities, attributes, and keys
3. Relationships: degree, roles, cardinality, participation
4. Weak entities
5. ISA hierarchies
6. Design choices and common mistakes
7. Workshop: model a requirements spec

---

## The design process

1. **Requirements analysis:** what data, which users, which questions?
2. **Conceptual design:** ER diagram ← *this week*
3. **Logical design:** ER → relational schema (week 3)
4. **Schema refinement:** normalization (week 7)
5. **Physical design:** indexes, storage (weeks 8–11)

> A bad conceptual design cannot be rescued by clever SQL later.

---

## Requirements, in English

> UCF offers **courses**, each identified by a course id such as COP4710, with a title and credit hours. Each term a course runs one or more **sections**, numbered within the course. Each section is taught by one **instructor**, who belongs to one **department**. **Students** enroll in sections and receive a grade.

Nouns tend to become entities and attributes. Verbs tend to become relationships.

---

## Entities and entity sets

- **Entity:** a distinguishable real-world object: *Ana Lopez*, *COP4710*
- **Entity set:** all entities of one type: *Student*, *Course*
- Every entity in a set has the same **attributes**
- Drawn as a **rectangle**

Ask: will we store several facts about it, and do several of them exist? Then it is probably an entity.

---

## Attributes

| Kind | Example | ER notation |
| --- | --- | --- |
| Simple | `gpa` | oval |
| Composite | `name` = first + last | oval with child ovals |
| Multivalued | `phone_numbers` | double oval |
| Derived | `age` from `birth_date` | dashed oval |
| Key | `student_id` | underlined |

Each attribute has a **domain**: the set of allowed values.

---

## Keys

- **Superkey:** any set of attributes that uniquely identifies an entity
- **Candidate key:** a minimal superkey (no attribute can be removed)
- **Primary key:** the candidate key the designer chooses

For *Student*: `{student_id}`, `{email}`, and `{student_id, name}` are all superkeys.

- Which are candidate keys?
- Why is `{name}` not a key?

Note: {student_id} and {email} are candidate keys; {student_id, name} is a superkey but not minimal.

---

## Relationships

- **Relationship:** an association among entities: *Ana enrolls in section 1003*
- **Relationship set:** all associations of one type, drawn as a **diamond**
- Can have its own attributes: `grade` belongs to *Enrolls*, not to Student or Section
- **Degree:** the number of entity sets involved
    - binary (most common), ternary, and so on
    - **recursive** when one entity set plays two **roles**: Course *requires* Course

---

## Cardinality and participation

![Cardinality shown in Chen and crow's-foot notation](svg/w02-cardinality.svg)

---

## Reading cardinality

- **1:1** one department, one chair
- **1:N** one department, many instructors; each instructor in one department
- **M:N** many students per section, many sections per student

**Participation**

- **Total:** every entity must participate (every Section has a Course)
- **Partial:** participation is optional (an Instructor may teach nothing this term)

> Cardinality is a **business rule**. Ask the client; don't guess.

---

## Weak entities

A **weak entity** cannot be identified by its own attributes alone.

- *Section 1* means nothing until you know **which course**
- Identified by the owner's key plus a **partial key**: (`course_id`, `sec_no`, `term`)
- Must have **total participation** in its **identifying relationship**
- Drawn as a double rectangle and double diamond; partial key underlined with dashes

Deleting the owner deletes its weak entities.

---

## The university ER diagram

![University ER diagram in Chen notation](svg/w02-er-university.svg)

Note: Walk through each relationship and read its cardinality aloud: "each section is taught by one instructor; an instructor teaches many sections."

---

## Ternary relationships

Should *Supplies* relate Supplier, Part, and Project in one ternary relationship, or as three binary ones?

- A ternary records **which supplier supplied which part to which project**
- Three binaries (Supplier–Part, Part–Project, Supplier–Project) **lose** that fact
- Use a ternary when the fact really involves all three at once

Test: can you state the fact without mentioning all three entities?

---

## ISA hierarchies

![Person specialized into Student and Instructor](svg/w02-isa.svg)

---

## Specialization and generalization

- **Specialization:** top-down, from Person find subclasses with extra attributes
- **Generalization:** bottom-up, Student and Instructor share attributes, so factor out Person
- Subclasses **inherit** attributes and relationships of the superclass
- Two constraints to record:
    - **Overlap:** disjoint, or may an entity be in both?
    - **Covering:** total, or may a Person be neither?

Mapping options for ISA come next week.

---

## Design choice: entity or attribute?

Should `address` be an attribute of Student or an entity?

- **Attribute** if a student has one address and we never query addresses on their own
- **Entity** if a student has several (home, campus) or addresses are shared

Same question for `department` on Instructor: once we store a department's building and chair, it becomes an entity.

---

## Design choice: entity or relationship?

Where does `grade` go?

- Not on Student: a student has many grades
- Not on Section: a section has many grades
- On *Enrolls*: one grade per (student, section) pair ✓

> An attribute that depends on **both** participants belongs to the relationship.

---

## Common ER mistakes

- Modeling a **process** ("Registration") as an entity when it is a relationship
- Using a **foreign key as an attribute** (`dept_id` on Instructor): show the relationship instead
- Missing **M:N** detection, then cramming lists into an attribute
- Forgetting **participation** constraints
- One giant entity with 30 attributes instead of several focused ones

---

## Crow's-foot notation (ERD tools)

Most tools (draw.io, Lucidchart, MySQL Workbench) use crow's foot:

- Entity = box with attributes listed inside, key marked **PK**
- Relationship = a line; ends show **minimum** and **maximum**
    - `||` exactly one · `o|` zero or one · `|<` one or many · `o<` zero or many
- No diamonds, so M:N relationships with attributes become an associative entity

You may use either notation on the project; be consistent.

---

## Workshop

Model this in teams (20 minutes):

> A library lends **copies** of **books**. A book has an ISBN, title, and one or more authors. The library may own several copies of a book, numbered 1, 2, 3, ... per book. **Members** borrow copies; each loan has a checkout date and a due date. A member may have at most 5 active loans.

1. Find the entity sets and keys
2. Which entity is weak?
3. What are the cardinalities and participations?
4. Which rule can't the ER diagram express?

Note: Copy is weak (ISBN + copy_no). Authors are multivalued or a separate entity with M:N. The "at most 5 loans" rule needs a constraint or trigger (week 6).

---

## Check your understanding

1. Why is `{student_id, name}` a superkey but not a candidate key?
2. Give one example each of 1:1, 1:N, and M:N relationships in a domain you know.
3. What makes Section a weak entity? What is its partial key?
4. Where does an attribute go if it depends on both participants in a relationship?

---

## Before next class

- Read Watt Ch. 7, 9, 15 and Appendix A
- **HW1** (setup) due this week
- **HW2** (ER design) assigned, due next week
- **Project M1:** requirements and ER diagram, due week 3
