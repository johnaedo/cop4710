<!-- .slide: class="title-slide" -->

### COP 4710 Database Systems · Week 13

# Beyond Relational: NoSQL Systems

Dr. John Aedo<br>
University of Central Florida, Department of Computer Science

**Readings**

- Course handout: *NoSQL Data Models and Distributed Data* (`handouts/week13-nosql-models.md`)
- MongoDB documentation: Data Modeling; Aggregation Pipeline
- Review: Watt and Eng, *Database Design – 2nd Edition* (BCcampus, CC BY 4.0), Ch. 4 Types of Data Models

---

## Today

1. Why NoSQL appeared
2. Four data models
3. Distribution: sharding, replication, CAP, quorums
4. MongoDB: documents, queries, aggregation
5. Designing documents: embed or reference?
6. Choosing a database

---

## Why NoSQL?

Mid-2000s web companies hit limits of a single relational server:

- **Scale-out:** spread data over hundreds of cheap machines
- **Availability:** keep serving through machine and network failures
- **Flexible schemas:** records whose shape changes often
- **Simple access patterns:** "get user profile by id", millions of times per second

Landmark designs: Google's **Bigtable** (2006) and Amazon's **Dynamo** (2007).

> "NoSQL" now usually means "not only SQL": many of these systems have added query languages, joins, and transactions.

---

## Four data models

![Key-value, document, wide-column, and graph data models](svg/w13-data-models.svg)

---

## What each model is good at

| Model | Strength | Weakness |
| --- | --- | --- |
| Key-value | fastest get/put; caches, sessions | no queries by value |
| Document | nested data read as a unit; flexible shape | cross-document joins are costly |
| Wide-column | huge write volume; time series | queries must follow the key design |
| Graph | multi-hop relationships | aggregate scans over everything |

Each trades general-purpose querying for speed on one access pattern.

---

<!-- .slide: class="divider" -->

## Distribution

---

## Sharding and replication

![A router sends requests to three shards, each a primary with two secondaries](svg/w13-sharding.svg)

---

## Choosing a shard key

- **Range sharding** on `student_id`: range scans stay on one shard, but new ids all land on the last shard (a hot spot)
- **Hash sharding** on `student_id`: even load, but every range query hits all shards
- A query that doesn't include the shard key is sent to **every** shard (scatter-gather)

> Pick the shard key from the most important queries. Changing it later means moving all the data.

---

## The CAP theorem

During a **network partition**, a distributed system must choose:

- **Consistency:** every read sees the latest write, so some requests fail, or
- **Availability:** every request gets an answer, possibly stale

Without a partition you can have both. The real everyday trade-off is **latency versus consistency** (PACELC).

- Most relational systems and MongoDB's defaults lean toward **consistency**
- Dynamo-style stores (Cassandra, DynamoDB's eventual reads) lean toward **availability**

---

## Quorums and eventual consistency

Each item is stored on N replicas. A write waits for W acknowledgments; a read asks R replicas.

- **R + W > N:** every read set overlaps every write set, so a read sees the latest write
- N = 3, W = 2, R = 2 is a common balanced choice
- W = 1, R = 1: fastest, and **eventually consistent**: replicas converge if writes stop

**BASE** (basically available, soft state, eventual consistency) is the informal opposite of ACID.

---

<!-- .slide: class="divider" -->

## MongoDB

---

## Documents and collections

| Relational | MongoDB |
| --- | --- |
| database | database |
| table | collection |
| row | document (BSON: binary JSON) |
| column | field, possibly nested or an array |
| primary key | `_id` (every document has one) |
| join | embedding, or `$lookup` |

Collections don't require a schema; documents in one collection can differ.

---

## Create and read

```js
db.students.insertOne({
  _id: 1, name: "Ana Lopez", major: "CS", gpa: 3.6,
  schedule: [
    { section: 1003, course: "COP4710", term: "2026FA" },
    { section: 1004, course: "COP4600", term: "2026FA" }
  ]
});

db.students.find({ major: "CS", gpa: { $gte: 3.5 } },
                 { name: 1, gpa: 1, _id: 0 });

db.students.find({ "schedule.course": "COP4710" });   // matches inside arrays
```

`find(filter, projection)` corresponds to `SELECT projection … WHERE filter`.

---

## Update, delete, index

```js
db.students.updateOne({ _id: 4 }, { $set: { gpa: 2.8 } });

db.students.updateOne(
  { _id: 1 },
  { $push: { schedule: { section: 1008, course: "COP4710",
                         term: "2026SP" } } });

db.students.deleteOne({ _id: 8 });

db.students.createIndex({ "schedule.course": 1 });   // multikey index
```

- Indexes are B-trees, as in week 9
- An index on an array field indexes **every element** (multikey)
- `explain("executionStats")` shows `COLLSCAN` versus `IXSCAN`

---

## The aggregation pipeline

Fall enrollment per course:

```js
db.students.aggregate([
  { $unwind: "$schedule" },                        // one doc per element
  { $match: { "schedule.term": "2026FA" } },       // WHERE
  { $group: { _id: "$schedule.course",             // GROUP BY
              enrolled: { $sum: 1 } } },           // COUNT(*)
  { $sort: { enrolled: -1 } }                      // ORDER BY
]);
```

| SQL | Pipeline stage |
| --- | --- |
| `WHERE`, `HAVING` | `$match` |
| `GROUP BY` + aggregates | `$group` |
| `SELECT` columns | `$project` |
| `ORDER BY`, `LIMIT` | `$sort`, `$limit` |
| `JOIN` | `$lookup` |

---

## Schema validation and transactions

Flexible doesn't have to mean unchecked:

```js
db.createCollection("students", {
  validator: { $jsonSchema: {
    bsonType: "object",
    required: ["name"],
    properties: {
      gpa: { bsonType: "number", minimum: 0, maximum: 4 }
    } } } });
```

- Writes to a **single document** are atomic, which is one reason to embed
- Multi-document ACID transactions: since 4.0 on replica sets, 4.2 on sharded clusters

---

<!-- .slide: class="divider" -->

## Document design

---

## Same data, two designs

![Normalized tables versus one embedded student document](svg/w13-relational-vs-document.svg)

---

## Embed or reference?

**Embed** when the child data is:

- read together with the parent, almost always
- owned by one parent (one-to-few)
- bounded in size (a document's limit is 16 MB)

**Reference** (store ids) when the data is:

- shared by many parents (a course's title, the instructor)
- large or unbounded (every enrollment a course ever had)
- updated independently and often

> Relational design starts from the **data** (normalize). Document design starts from the **queries**.

---

## Denormalization has a price

Our embedded `schedule` copies `course` ids into every student. Suppose it also copied course **titles**.

- Renaming COP4710 means updating every student who ever took it
- That is week 7's **update anomaly**, now chosen on purpose
- Mitigations: store only ids and `$lookup` titles; or accept stale copies; or update in bulk

**Schema-on-read:** the application, not the database, must handle documents in older shapes.

---

## Other NoSQL systems, in one line each

```text
# Redis (key-value): cache a session for one hour
SET session:8f2a "{...}" EX 3600
GET session:8f2a
```

```cypher
// Neo4j (graph): every prerequisite of COP4710, at any depth
MATCH (c:Course {id: 'COP4710'})-[:REQUIRES*]->(p:Course)
RETURN p.id;
```

Compare the Cypher query with week 6's recursive CTE: the same question, in each model's native language.

---

## Choosing a database

| Need | Reasonable first choice |
| --- | --- |
| General business data, constraints, ad-hoc queries | PostgreSQL / relational |
| Nested records read as a unit, evolving shape | Document store |
| Cache, sessions, counters, rate limits | Key-value store |
| Massive write throughput keyed by time or id | Wide-column store |
| Paths and neighborhoods in a network | Graph database |

Many real systems use several, plus PostgreSQL's own `jsonb` columns for document-style data inside a relational database.

---

## HW9: MongoDB

The `university` database (students with embedded schedules, courses with embedded sections) is already loaded in the `mongo` container.

1. Three `find` queries: a missing field, filters with a sort, `$elemMatch`
2. Aggregation: enrollment per course per term; average GPA per major
3. A `$lookup` from courses to students
4. A `$jsonSchema` validator that rejects bad students
5. An index that turns `COLLSCAN` into `IXSCAN`

Assigned this week, due next week. Answers go in `hw9.json` and are autograded: `homework/hw9/README.md`.

---

## Project M5: the NoSQL component

- Model one part of your project in MongoDB
- Justify each embed-or-reference decision from your queries
- Implement three of your M3 queries in MongoDB
- Write one page comparing the two designs: what got easier, and what got harder?

---

## Check your understanding

1. Why does hash sharding make range queries expensive?
2. With N = 5 replicas, which (R, W) pairs guarantee reading the latest write?
3. Map `SELECT major, AVG(gpa) FROM student GROUP BY major` to a pipeline.
4. Should a course's roster be embedded in the course document? Why or why not?
5. Which normal-form violation does embedding course titles in student documents create?

---

## Before next class

- **HW8** due this week; **HW9** due next week
- Prepare your 10-minute project demo
- **Project M5** and the final report are due next week
- Bring questions for the final exam review
