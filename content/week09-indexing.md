<!-- .slide: class="title-slide" -->

### COP 4710 Database Systems · Week 9

# Indexing: B+ Trees and Hashing

Dr. John Aedo<br>
University of Central Florida, Department of Computer Science

**Readings**

- UC Berkeley CS 186 Course Notes, Note 4: B+ Trees
- Course handout: *Hash Indexes: Static, Extendible, and Linear Hashing* (`handouts/week09-hash-indexes.md`)
- PostgreSQL documentation, Ch. 11 Indexes

---

## Today

1. What an index is, and what it stores
2. Clustered versus unclustered
3. B+ trees: search, insert, delete, bulk load
4. Hash indexes: static, extendible, linear
5. Composite and covering indexes
6. Indexes in PostgreSQL: HW7

---

## The problem

```sql
SELECT * FROM big_enroll WHERE student_id = 42;
```

`big_enroll`: 1,000,000 rows on 5,440 pages (43 MB).

- No index: read **every page** to find 23 rows
- With an index: read 3 index pages and about 23 data pages

An **index** is a data structure that finds records by the value of a **search key** without scanning the file.

> The search key is whatever columns you index. It need not be the primary key, or unique.

---

## What goes in an index?

The index stores **data entries** k\* for each search-key value k. Three choices:

1. **The record itself:** the index *is* the file (index-organized table)
2. **⟨k, rid⟩:** key plus the record id of one matching record
3. **⟨k, list of rids⟩:** key plus every matching record id

- Choice 1: at most one per table
- Choices 2 and 3: any number of indexes on any columns
- Choice 3 is more compact when keys repeat a lot

---

## Clustered versus unclustered

![Clustered index reads few data pages; unclustered index jumps across many](svg/w09-clustered.svg)

---

## Clustering in practice

- **Clustered:** data records are ordered (approximately) by the search key
    - range scan cost ≈ pages holding the matching records
- **Unclustered:** order unrelated to the key
    - range scan cost ≈ one page I/O **per matching record**, in the worst case
- At most one clustered index per table

Real systems differ:

- MySQL InnoDB stores every table clustered on its primary key
- PostgreSQL tables are unordered heaps; `CLUSTER t USING idx` reorders **once** and is not maintained afterward

---

## Tree indexes: the idea

Sorted data entries support equality **and** range search. Binary search over the leaf pages costs log₂ of the page count.

A tree does better: each node is a **page** with hundreds of children, so the depth is log<sub>F</sub>, where F is the fanout.

- **ISAM:** a static tree; inserts go to overflow pages that slow searches over time
- **B+ tree:** dynamic and always balanced

---

## B+ tree

![B+ tree with root 30, two internal nodes, and six linked leaves](svg/w09-bplus-tree.svg)

---

## B+ tree properties

- **Balanced:** every leaf is at the same depth
- **Order d:** every node except the root holds between d and 2d keys (at least half full)
- **Internal nodes** hold keys and child pointers only, to guide the search
- **Leaves** hold all data entries and are linked for range scans
- Search, insert, and delete cost O(log<sub>F</sub> N) page I/Os

---

## How tall is a B+ tree?

8 KB pages, 16-byte entries (8-byte key + 8-byte pointer):

- About 500 entries per node; typical fill about 67%: **fanout ≈ 340**
- Height 2 (root + leaves): 340 × 340 ≈ 115,000 entries
- Height 3: 340³ ≈ **39 million** entries
- Height 4: about **13 billion** entries

The top levels stay in the buffer pool, so a lookup usually costs one or two I/Os.

---

## Search

```text
search(node, k):
  if node is a leaf: return the entries in node with key k
  find the first key kᵢ in node with k < kᵢ
  if found: return search(child left of kᵢ, k)
  else:     return search(rightmost child, k)
```

**Range search** for 20 ≤ k ≤ 33: search(20) to find the first leaf, then follow the leaf links right until a key exceeds 33.

---

## Insert

1. Search for the leaf L where the key belongs
2. If L has room, insert in sorted order. Done.
3. Otherwise **split** L: keep d entries, move d + 1 to a new leaf L′
4. **Copy** the first key of L′ up into the parent
5. If the parent overflows, split it and **push** its middle key up
6. If the root splits, make a new root: the tree grows by one level

---

## A leaf split

![Inserting 25 into a full leaf splits it and copies 24 up](svg/w09-bplus-split.svg)

---

## Delete

1. Find the leaf and remove the entry
2. If the leaf is still at least half full, done
3. Otherwise **redistribute**: borrow an entry from a sibling and fix the parent key
4. If the sibling can't spare one, **merge** with it and delete a key from the parent
5. Merges can cascade up; if the root becomes empty, the tree shrinks

Many real systems skip merging on delete: deletes are rarer than inserts, and a periodic `REINDEX` rebuilds the tree compactly.

---

## Bulk loading

Building an index on an existing table by inserting keys one at a time:

- A full root-to-leaf search for every key
- Random I/O, and leaves end up about 67% full

**Bulk load** instead:

1. Sort the data entries
2. Fill leaf pages left to right, to any fill factor you want
3. Build each internal level from the level below

`CREATE INDEX` on a populated table does this.

---

<!-- .slide: class="divider" -->

## Hash indexes

---

## Static hashing

- N buckets (pages); entry with key k goes to bucket h(k) mod N
- Equality search: compute h(k), read one bucket, about **1 I/O**
- A full bucket gets an **overflow chain**; long chains slow every lookup
- Choosing N up front is the problem: too small means long chains, too big wastes space

Rehashing the whole file to grow it is expensive. Dynamic schemes grow gradually.

---

## Extendible hashing

![Extendible hashing directory with global depth 2 and three buckets](svg/w09-extendible-hashing.svg)

---

## Extendible hashing rules

- **Directory** of 2<sup>g</sup> pointers, where g is the **global depth**; small enough to keep in memory
- Each bucket has a **local depth** ℓ ≤ g; 2<sup>g−ℓ</sup> directory entries point to it
- Insert into a full bucket:
    - ℓ < g: split the bucket, rehash its entries on ℓ + 1 bits, fix the pointers
    - ℓ = g: **double the directory** first (copy the pointers), then split
- No overflow chains, unless many keys share a hash value

---

## Linear hashing

- No directory: buckets split in a fixed **round-robin** order, using a next-to-split pointer
- A split is triggered by a policy (for example, any overflow), not by which bucket overflowed
- Overflowing buckets use short overflow chains until their turn comes
- Handles growth smoothly, with no directory doubling

---

## Hash or B+ tree?

| | B+ tree | Hash |
| --- | --- | --- |
| Equality `k = 42` | ~2–4 I/Os | ~1–2 I/Os |
| Range `k BETWEEN 10 AND 20` | yes | **no** |
| `ORDER BY k`, `MIN`, `MAX` | yes | no |
| Prefix `name LIKE 'Ana%'` | yes | no |
| Skewed keys | fine | long chains |

Default to a B+ tree. In PostgreSQL, `USING hash` indexes are crash-safe since version 10 and help only for equality on large keys.

---

<!-- .slide: class="divider" -->

## Using indexes well

---

## Composite indexes

An index on `(section_id, grade)` is sorted by `section_id`, then `grade` within each section.

| Predicate | Can it use the index? |
| --- | --- |
| `section_id = 7` | yes |
| `section_id = 7 AND grade = 'A'` | yes, fully |
| `section_id BETWEEN 5 AND 9` | yes |
| `grade = 'A'` | **no**: not a leftmost prefix |

> Order columns by how queries filter: equality columns first, then the range column.

---

## Covering and index-only scans

If every column a query needs is in the index, the table is never touched:

```sql
EXPLAIN SELECT student_id FROM big_enroll
WHERE student_id BETWEEN 100 AND 400;
```

```text
Index Only Scan using big_enroll_student_idx on big_enroll
  Index Cond: ((student_id >= 100) AND (student_id <= 400))
```

PostgreSQL can skip the heap only for pages the visibility map marks all-visible, so run `VACUUM` first. `INCLUDE (col)` adds non-key columns to a B+ tree's leaves.

---

## Indexes are not free

- Every `INSERT`, `DELETE`, and key `UPDATE` must update **every** index
- Indexes take space: our `student_id` index is 7.8 MB beside a 43 MB table
- The optimizer may ignore an index when a scan is cheaper (low selectivity)

Index:

- primary keys and `UNIQUE` columns (automatic)
- foreign keys used in joins (**not** automatic in PostgreSQL)
- columns in frequent, selective `WHERE` clauses

---

## HW7: build the table

```sql
SELECT setseed(0.42);
CREATE TABLE big_enroll AS
SELECT g AS id,
       (random() * 50000)::int AS student_id,
       (random() * 2000)::int  AS section_id,
       (ARRAY['A','B','C','D','F'])[1 + floor(random() * 5)::int] AS grade
FROM generate_series(1, 1000000) g;

VACUUM ANALYZE big_enroll;
SELECT pg_size_pretty(pg_relation_size('big_enroll'));   -- 43 MB
```

---

## HW7: before the index

```sql
EXPLAIN ANALYZE SELECT * FROM big_enroll WHERE student_id = 42;
```

```text
Seq Scan on big_enroll  (cost=0.00..17940.00 rows=21 width=14)
                        (actual time=2.410..111.185 rows=23 loops=1)
  Filter: (student_id = 42)
  Rows Removed by Filter: 999977
Execution Time: 111.356 ms
```

- `cost`: the optimizer's estimate, in arbitrary units
- `rows=21` estimated versus `rows=23` actual: the statistics are good

---

## HW7: after the index

```sql
CREATE INDEX big_enroll_student_idx ON big_enroll (student_id);
EXPLAIN ANALYZE SELECT * FROM big_enroll WHERE student_id = 42;
```

```text
Bitmap Heap Scan on big_enroll  (cost=4.59..84.92 rows=21 width=14)
                        (actual time=0.058..0.300 rows=23 loops=1)
  Recheck Cond: (student_id = 42)
  Heap Blocks: exact=23
  ->  Bitmap Index Scan on big_enroll_student_idx
        Index Cond: (student_id = 42)
Execution Time: 0.327 ms
```

About **340× faster**. The bitmap scan collects record ids, sorts them by page, then reads each heap page once.

Note: Output is from PostgreSQL 18; older versions print slightly different detail lines. Times vary by machine. The ratio is what matters.

---

## HW7 Part 1: what to submit

1. `EXPLAIN ANALYZE` for an equality query, before and after an index
2. A range query on `student_id` at three widths. When does PostgreSQL stop using the index?
3. A composite index on `(section_id, grade)`. Show one query that uses it and one that can't.
4. An index-only scan, and what `VACUUM` has to do with it
5. Time 10,000 inserts with zero, one, and three indexes

---

## Check your understanding

1. Why can a table have many unclustered indexes but only one clustered one?
2. Estimate the height of a B+ tree indexing 1 billion keys with fanout 300.
3. What is copied up on a leaf split, and what is pushed up on an internal split?
4. In extendible hashing, when does the directory double?
5. Which queries can an index on `(last_name, first_name)` help?

---

## Before next class

- Read CS 186 Notes 7, 8, 9 (Hashing, Sorting, Iterators and Joins)
- **Project M3** (application queries) due this week
- **HW7** assigned: start Part 1 now; Part 2 follows week 11. Due week 12.
