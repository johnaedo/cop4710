<!-- .slide: class="title-slide" -->

### COP 4710 Database Systems · Week 11

# Query Optimization and Tuning

Dr. John Aedo<br>
University of Central Florida, Department of Computer Science

**Readings**

- UC Berkeley CS 186 Course Notes, Note 10: Query Optimization
- PostgreSQL documentation, Ch. 14 Performance Tips: "Using EXPLAIN" and "Statistics Used by the Planner"

---

## Today

1. What an optimizer does
2. The plan space: rewrites, join orders, physical operators
3. Cost estimation: statistics and selectivity
4. System R dynamic programming
5. Reading PostgreSQL plans
6. Physical design and tuning: HW7 Part 2

---

## The optimizer's job

![SQL passes through the parser, rewriter, and plan enumerator, guided by a cost model and catalog statistics](svg/w11-optimizer.svg)

---

## Three decisions per plan

1. **Logical shape:** where selections and projections go; which subqueries become joins
2. **Join order:** which tables join first
3. **Physical operators:** scan or index for each table; nested loops, merge, or hash for each join

Last week's example: the best and worst join methods differed **10,000×**. Join order can matter even more.

---

## Rewrites that are almost always good

- **Push selections down** to the tables they filter
- **Push projections down**: drop columns early
- **Flatten subqueries** into joins (decorrelation)
- **Merge views** into the query that uses them
- **Avoid cross products** unless a predicate forces one

PostgreSQL turned a correlated `EXISTS` into a join:

```text
Hash Join  (cost=19498.51..21044.82 rows=47736 width=13)
  Hash Cond: (s.student_id = e.student_id)
  ->  Seq Scan on big_student s
  ->  Hash
        ->  HashAggregate              -- distinct student_ids with an F
              Group Key: e.student_id
              ->  Seq Scan on big_enroll e
                    Filter: (grade = 'F'::text)
```

---

## How many join orders?

For n tables:

| n | Left-deep orders (n!) | All bushy trees |
| --- | --- | --- |
| 3 | 6 | 12 |
| 5 | 120 | 1,680 |
| 10 | 3,628,800 | ~17.6 billion |

Multiply by the access-path and join-method choices at every node. Exhaustive search is impossible beyond a handful of tables.

Note: Bushy count = (2(n−1))!/(n−1)!.

---

## Plan shapes

![Left-deep join tree versus bushy join tree](svg/w11-plan-shapes.svg) <!-- .element: class="short" -->

- **Left-deep:** the right input of every join is a base table
    - enables pipelining and index nested loops on the inner side
- System R, and many systems since, search **only** left-deep trees

---

<!-- .slide: class="divider" -->

## Cost estimation

---

## What the catalog knows

Per table: number of rows, number of pages.

Per column, from `ANALYZE` sampling:

- number of distinct values, fraction of `NULL`s
- most common values and their frequencies
- a histogram of the remaining values
- correlation between column order and physical order

```sql
SELECT attname, n_distinct, most_common_vals, most_common_freqs
FROM pg_stats WHERE tablename = 'big_student';
```

---

## Selectivity rules of thumb

| Predicate | Estimated fraction of rows |
| --- | --- |
| col = value | 1 / n_distinct (or the most-common-value frequency) |
| col > value | (high − value) / (high − low), or from the histogram |
| p1 AND p2 | sel(p1) × sel(p2), assuming **independence** |
| p1 OR p2 | sel(p1) + sel(p2) − sel(p1) × sel(p2) |
| R.a = S.b (join) | 1 / max(n_distinct(a), n_distinct(b)) |
| a function of col | a fixed default guess |

Estimated rows = rows × selectivity. Every operator's estimate feeds the next.

---

## An estimate that works

`big_student`: 50,000 rows. From `pg_stats`: CS = 19.6%, year 4 = 25.1%.

```sql
EXPLAIN ANALYZE SELECT * FROM big_student
WHERE major = 'CS' AND year = 4;
```

```text
Seq Scan on big_student  (cost=0.00..1134.00 rows=2459 width=25)
                         (actual time=0.051..9.668 rows=2366 loops=1)
```

50,000 × 0.196 × 0.251 ≈ 2,459 estimated; 2,366 actual. Major and year really are independent here.

---

## An estimate that fails

Now add `college`, which is fully determined by `major` (CS → ECS):

```text
EXPLAIN ANALYZE SELECT * FROM big_student
WHERE major = 'CS' AND college = 'ECS';

Seq Scan on big_student  (cost=0.00..1275.00 rows=1963 width=12)
                         (actual time=0.208..8.222 rows=9981 loops=1)
```

Independence predicts 1,963 rows; the real answer is **5× larger**. A plan built on 1,963 rows might pick a nested loop that is wrong for 9,981.

```sql
CREATE STATISTICS student_major_college (dependencies)
  ON major, college FROM big_student;
ANALYZE big_student;            -- estimate becomes 9,953
```

---

<!-- .slide: class="divider" -->

## Searching the plan space

---

## System R dynamic programming

Bottom-up over subsets of tables:

1. **Pass 1:** for each table, the cheapest access path. Also keep the cheapest plan for each **interesting order**.
2. **Pass 2:** for each pair of tables, the cheapest way to join them, using pass 1's winners
3. **Pass k:** for each set of k tables, the cheapest way to add one more table to a set of k − 1
4. Skip pairs with no join predicate (no cross products) while a connected alternative exists

Cost: about 2<sup>n</sup> subsets instead of n! orders. PostgreSQL switches to a genetic search (GEQO) at 12 or more tables by default.

---

## Interesting orders

A plan that isn't the cheapest can still be worth keeping if its output is **sorted** in a way that helps later:

- a later merge join on that key
- `ORDER BY` or `GROUP BY` on that key

```sql
SELECT * FROM big_enroll e JOIN big_student s USING (student_id)
ORDER BY e.student_id LIMIT 10;
```

```text
Limit  (cost=0.71..1.49 rows=10 width=39)
  ->  Nested Loop  (cost=0.71..77478.29 rows=1000000 width=39)
        ->  Index Scan using big_student_pkey on big_student s
        ->  Index Scan using big_enroll_student_idx on big_enroll e
              Index Cond: (student_id = s.student_id)
```

A full join would cost ~19,500. Index order plus `LIMIT` gets the first 10 rows for about 1.5.

---

## A three-table example

`student ⋈ enrollment ⋈ section`, filtered to `section.term = '2026FA'`

| Pass | Keeps |
| --- | --- |
| 1 | best scan of student, enrollment, section (σ on term) |
| 2 | best plan for {student, enrollment} and {enrollment, section}; **not** {student, section}, which has no join predicate |
| 3 | best of: {student, enrollment} ⋈ section, and {enrollment, section} ⋈ student |

The filtered `section` is small, so starting from {enrollment, section} usually wins.

---

<!-- .slide: class="divider" -->

## Reading plans

---

## How to read EXPLAIN

```text
Nested Loop  (cost=4.88..93.45 rows=21 width=2)
  ->  Index Only Scan using big_student_pkey on big_student s
        Index Cond: (student_id = 42)
  ->  Bitmap Heap Scan on big_enroll e  (cost=4.59..84.94 rows=21 width=6)
        Recheck Cond: (student_id = 42)
        ->  Bitmap Index Scan on big_enroll_student_idx
              Index Cond: (student_id = 42)
```

- Read **inside out**: the most-indented nodes run first
- `cost=startup..total` in planner units (roughly sequential page reads)
- `rows`: estimated output rows. `width`: average bytes per row.
- With `ANALYZE`: actual time, actual rows, loops. **Compare estimates with actuals.**

---

## Bad plan #1: no index on a foreign key

Before indexing `big_enroll.student_id`:

```text
Nested Loop  (cost=0.29..17948.52 rows=21 width=2)
  ->  Index Only Scan using big_student_pkey on big_student s
        Index Cond: (student_id = 42)
  ->  Seq Scan on big_enroll e  (cost=0.00..17940.00 rows=21 width=6)
        Filter: (student_id = 42)
```

After `CREATE INDEX ON big_enroll (student_id)`: total cost 93, about **190×** cheaper.

> PostgreSQL indexes primary keys automatically but **not** foreign keys.

---

## Bad plan #2: a predicate the index can't use

```sql
EXPLAIN SELECT * FROM big_enroll WHERE student_id + 0 = 42;
```

```text
Seq Scan on big_enroll  (cost=0.00..20440.00 rows=5000 width=14)
  Filter: ((student_id + 0) = 42)
```

- The index is on `student_id`, not on `student_id + 0`
- The estimate falls back to a default (5,000 rows = 0.5%)

Same trap: `WHERE lower(name) = 'ana'`, `WHERE date_trunc('day', ts) = …`, `WHERE id::text = '42'`. Rewrite the predicate, or build an **expression index**:

```sql
CREATE INDEX ON student (lower(name));
```

---

## Bad plan #3: stale statistics

- Load 1,000,000 rows into a table the planner believes is empty
- Estimates of `rows=1` lead to nested loops over millions of rows

Fixes:

- Run `ANALYZE` after bulk loads (autovacuum does it eventually)
- Raise the statistics target for skewed columns: `ALTER TABLE … ALTER COLUMN … SET STATISTICS 1000`
- `CREATE STATISTICS` for correlated columns

---

## Physical design checklist

- Index foreign keys used in joins, and selective `WHERE` columns
- Composite index order: equality columns first, then range
- Covering indexes (`INCLUDE`) for hot read-only queries
- Cluster large tables on their dominant range-scan key (`CLUSTER`, then maintain)
- Partition very large tables by date or key range
- Denormalize or use materialized views only after measuring
- Drop indexes nobody uses: `pg_stat_user_indexes.idx_scan = 0`

---

## HW7 Part 2: read and fix bad plans

For each of four slow queries on the large tables:

1. Run `EXPLAIN ANALYZE` and find the most expensive node
2. Compare estimated and actual rows. Where do they diverge?
3. Fix it: an index, a rewritten predicate, `ANALYZE`, or extended statistics
4. Show the new plan and the speedup

---

## Project M4: indexing and plan analysis

- Scale your project data to at least 1,000,000 rows (`generate_series` helps)
- Pick your five most important queries
- Propose indexes with a justification for each
- Before and after `EXPLAIN ANALYZE` for every query
- One index you tried that did **not** help, and why

---

## Check your understanding

1. Why do left-deep plans enable pipelining?
2. Estimate the rows for `major = 'CS' OR year = 4` on `big_student`.
3. Why does `student_id + 0 = 42` defeat the index?
4. What is an interesting order? Give an example where it changes the chosen plan.
5. Name two ways an estimate goes wrong, and the fix for each.

---

## Before next class

- Read CS 186 Notes 11 and 12 (Transactions and Concurrency) and Note 14 (Recovery)
- **Project M4** due this week; **HW7** due next week
