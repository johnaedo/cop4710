<!-- .slide: class="title-slide" -->

### COP 4710 Database Systems · Week 10

# Query Evaluation: Sorting, Selection, and Joins

Dr. John Aedo<br>
University of Central Florida, Department of Computer Science

**Readings:** UC Berkeley CS 186 Course Notes

- Note 8: Sorting
- Note 7: Hashing
- Note 9: Iterators and Joins

---

## Today

1. How a plan executes: the iterator model
2. Selection and projection
3. External sorting
4. Hashing for duplicates and grouping
5. Join algorithms and their costs
6. Choosing an algorithm

---

## From plan to execution

The optimizer outputs a tree of **physical operators**: specific algorithms such as "hash join" or "index scan", not just "join" or "select".

Every operator implements the same interface, so any operator can feed any other.

![Iterator model: Project over HashJoin over SeqScan and IndexScan](svg/w10-iterator.svg) <!-- .element: class="short" -->

---

## Cost notation

| Symbol | Meaning |
| --- | --- |
| [R] = M | pages of R |
| p<sub>R</sub> | records per page of R |
| \|R\| = M · p<sub>R</sub> | records in R |
| B | buffer pages available to the operator |
| RF | reduction factor (selectivity) of a predicate |

Running example: `enrollment` ⋈ `student` on `student_id`

- R = enrollment: M = 1,000 pages, p<sub>R</sub> = 100, so 100,000 records
- S = student: N = 500 pages, p<sub>S</sub> = 80, so 40,000 records
- B = 102 buffer pages

---

## Selection σ<sub>A op v</sub>(R)

| Access path | Cost (page I/Os) |
| --- | --- |
| Heap scan | M |
| Sorted file, binary search | log₂ M + matching pages |
| Clustered B+ tree | ~2–3 to the leaf + RF · M |
| Unclustered B+ tree | ~2–3 + RF · \|R\| (one I/O per match) |
| Unclustered, record ids sorted first | ~2–3 + distinct pages touched (bitmap scan) |
| Hash index, equality | ~1–2 + matching records |

RF = 1% on R: clustered ≈ 3 + 10 = 13; unclustered ≈ 3 + 1,000. A heap scan costs 1,000.

> Unclustered indexes win only for **very selective** predicates.

---

## Conjunctions and disjunctions

`WHERE major = 'CS' AND year = 4`

- Use the **most selective** matching index, then test the rest on the fly
- Or intersect record-id lists from two indexes (PostgreSQL's `BitmapAnd`)

`WHERE major = 'CS' OR year = 4`

- One index is useless: the other branch needs a full scan anyway
- Use indexes on **both** columns and union the record ids (`BitmapOr`), or scan

---

## Projection with DISTINCT

`SELECT DISTINCT major FROM student`: duplicates must be removed.

- **Sort-based:** sort on the projected columns; duplicates become adjacent
- **Hash-based:** partition by hash, then remove duplicates within each partition
- **Index-only:** scan the leaves of an index on those columns

Without `DISTINCT`, projection is just dropping columns as rows stream past: free.

---

<!-- .slide: class="divider" -->

## External sorting

---

## Why sort?

- `ORDER BY`
- Duplicate elimination and `GROUP BY`
- Sort-merge join
- Bulk loading a B+ tree

The data is far larger than memory: sorting 100 GB with 1 GB of buffer space. In-memory quicksort is not enough; we need **external** sorting.

---

## Two-phase external merge sort

**Pass 0 (sort runs):** read B pages, sort them in memory, write a sorted **run**. This gives ⌈N / B⌉ runs.

**Passes 1, 2, … (merge):** merge B − 1 runs at a time, using one input buffer per run and one output buffer.

- Number of passes = 1 + ⌈log<sub>B−1</sub> ⌈N / B⌉⌉
- Each pass reads and writes every page: **cost = 2N × passes**

---

## Sorting, pass by pass

![External merge sort of 9 pages with 3 buffers: three passes after pass 0](svg/w10-external-sort.svg)

---

## How far does memory go?

Sort 1 GB (131,072 pages of 8 KB) with B = 100:

- Pass 0: ⌈131,072 / 100⌉ = 1,311 runs
- Merge passes: ⌈log<sub>99</sub> 1,311⌉ = 2
- Total: 3 passes, cost 2 × 131,072 × 3 ≈ **786,000 I/Os**

Rule of thumb: two passes sort about B × (B − 1) pages.

| B (8 KB pages) | Buffer memory | Two-pass limit |
| --- | --- | --- |
| 100 | 0.8 MB | ~78 MB |
| 10,000 | 80 MB | ~800 GB |

---

## Sorting with a B+ tree

If a B+ tree exists on the sort key:

- **Clustered:** walk the leaves left to right, and the records come out sorted. Cost ≈ M plus a few index pages. **Best.**
- **Unclustered:** one random I/O per record, which can be 100× worse than an external sort

The optimizer considers both, and it also considers whether a later operator needs the sorted order (week 11).

---

## Hashing instead of sorting

Duplicate elimination and `GROUP BY` don't need sorted output, only that **equal keys meet**.

**External hashing:**

1. **Partition:** hash each record with h₁ into B − 1 partitions on disk
2. **Rehash:** load one partition at a time, build an in-memory hash table with h₂, emit results

Cost ≈ 2N to partition + N to rehash, and it works when each partition fits in memory: roughly N ≤ B².

PostgreSQL's `HashAggregate` is the in-memory version; it spills to disk when memory runs out.

---

<!-- .slide: class="divider" -->

## Join algorithms

---

## Simple nested loops

```text
for each record r in R:
    for each record s in S:
        if r.student_id == s.student_id: output (r, s)
```

Cost = M + |R| × N = 1,000 + 100,000 × 500 = **50,001,000 I/Os**

At 10 ms per I/O: about **6 days**.

**Page-oriented:** for each *page* of R, scan S.

Cost = M + M × N = 1,000 + 1,000 × 500 = **501,000 I/Os**, about 1.4 hours

---

## Block nested loops

![Block nested loops: B−2 pages of the outer, one input page of the inner, one output page](svg/w10-bnlj.svg)

---

## Block nested loops: cost

Load B − 2 = 100 pages of the outer at a time, then scan the inner once per block:

- R outer: 1,000 + ⌈1,000 / 100⌉ × 500 = **6,000 I/Os**
- S outer: 500 + ⌈500 / 100⌉ × 1,000 = **5,500 I/Os**

If the smaller relation fits in memory: M + N = 1,500, the best possible.

Works for **any** join condition, including `<` and `LIKE`.

---

## Index nested loops

```text
for each record r in R:
    use an index on S.student_id to find matching s; output (r, s)
```

Cost = M + |R| × (cost to find the matches in S)

- B+ tree on `student.student_id` (unique): ~2 index pages + 1 data page = 3
- 1,000 + 100,000 × 3 = **301,000 I/Os**

Bad here: 100,000 probes. Excellent when the outer is **small** after filtering:

```sql
... WHERE e.section_id = 1003      -- ~50 enrollments, so ~150 I/Os
```

---

## Sort-merge join

1. Sort R and S on the join key
2. Merge: advance whichever side has the smaller key; output matches

Cost with B = 102:

- Sort R (1,000 pages): 10 runs, 1 merge pass, 2 passes: 4,000
- Sort S (500 pages): 5 runs, 1 merge pass, 2 passes: 2,000
- Merge: 1,000 + 500 = 1,500
- **Total 7,500**, or **4,500** if the final merge pass of each sort feeds the join directly: 3(M + N)

Shines when an input is **already sorted**, or when the output must be sorted by the key.

---

## Grace hash join

![Grace hash join: partition both inputs with h1, then build and probe each partition pair with h2](svg/w10-hash-join.svg)

---

## Hash join: cost

- Partition: read and write both relations: 2(M + N)
- Build and probe: read both again: M + N
- **Total 3(M + N) = 4,500 I/Os**

Requirements:

- Each partition of the **smaller** relation must fit in memory: B > √(smaller relation)
- Equality joins only
- Skew (one huge partition) breaks the assumption: partition again recursively

If the smaller relation fits in memory outright: M + N = 1,500.

---

## Summary for our example

| Algorithm | I/Os | At 10 ms per I/O |
| --- | --- | --- |
| Simple nested loops | 50,001,000 | ~6 days |
| Page nested loops | 501,000 | ~1.4 hours |
| Index nested loops (B+ tree) | 301,000 | ~50 minutes |
| Block nested loops (S outer) | 5,500 | 55 s |
| Sort-merge (optimized) | 4,500 | 45 s |
| Grace hash join | 4,500 | 45 s |

The best and worst plans differ by a factor of **10,000**. Choosing well is the optimizer's job, next week.

---

## Which join when?

| Situation | Usually best |
| --- | --- |
| Small outer, index on inner join key | Index nested loops |
| One input fits in memory | Hash join (or BNL) |
| Large equijoin, nothing sorted | Hash join |
| Inputs already sorted, or output must be sorted | Sort-merge |
| Non-equality condition | Block nested loops |

---

## Joins in PostgreSQL

1,000,000 enrollments ⋈ 50,000 students, grouped by major:

```text
HashAggregate  (cost=24574.22..24574.27 rows=5 width=12)
  Group Key: s.major
  ->  Hash Join  (cost=1509.00..19574.22 rows=1000000 width=4)
        Hash Cond: (e.student_id = s.student_id)
        ->  Seq Scan on big_enroll e  (rows=1000000)
        ->  Hash  (cost=884.00..884.00 rows=50000 width=8)
              ->  Seq Scan on big_student s  (rows=50000)
```

- The **smaller** input (student) is hashed in memory: the build side
- The larger one streams past it: the probe side
- `HashAggregate` does the `GROUP BY` with hashing, not sorting

---

## Pipelining and blocking

- **Pipelined** operators pass each tuple up as soon as it is produced: selection, projection, the probe side of a hash join, nested loops
- **Blocking** operators must consume all of an input first: sort, hash build, `HashAggregate`
- Pipelining avoids writing intermediate results to disk
- A plan's **startup cost** (first row) is lower when nothing blocks: this matters with `LIMIT`

In EXPLAIN, `cost=startup..total`.

---

## HW4

Storage, indexing, and evaluation problems:

- RAID capacity and small-write costs
- B+ tree inserts with splits; extendible hashing inserts with a doubling
- External sort passes and I/O cost for given N and B
- The cost of each join algorithm for given M, N, B, and index types

---

## Check your understanding

1. With B = 20, how many passes does sorting 10,000 pages take?
2. Why does block nested loops put the smaller relation on the outside?
3. When does index nested loops beat hash join?
4. What does a hash join require of memory, and what happens when partitions are skewed?
5. Why does `LIMIT 10` favor pipelined plans?

---

## Before next class

- Read CS 186 Note 10 (Query Optimization) and the PostgreSQL docs, "Using EXPLAIN"
- **HW4** due this week
