<!-- .slide: class="title-slide" -->

### COP 4710 Database Systems · Week 8

# Storage: Disks, RAID, Pages, and Buffers

Dr. John Aedo<br>
University of Central Florida, Department of Computer Science

**Readings**

- UC Berkeley CS 186 Course Notes, Note 3: Disks and Files
- UC Berkeley CS 186 Course Notes, Note 5: Buffer Management
- Course handout: *RAID: Redundant Arrays of Independent Disks* (`handouts/week08-raid.md`)

---

## Today

1. The storage hierarchy and why it shapes a DBMS
2. Hard disks and SSDs
3. RAID: striping, mirroring, parity
4. Files, pages, and records
5. The buffer manager
6. Counting I/Os: the cost model for the rest of the term

---

## Why storage comes first

- Databases are usually **larger than memory**
- Data must survive power loss, so it lives on **persistent** storage
- Reading a page from disk costs about 10⁵ times more than reading it from RAM
- So the DBMS's main cost metric is **page I/Os**, not CPU instructions

> From here on, "how fast is this query?" means "how many pages does it read and write?"

---

## The storage hierarchy

![Storage hierarchy from CPU cache to archival storage with latencies](svg/w08-memory-hierarchy.svg)

---

## Hard disks

![Platter geometry and the parts of a random page read](svg/w08-disk.svg)

---

## What the disk numbers mean

- A random 8 KB read: ~9 ms, so ~110 random reads per second
- Reading 8 KB pages sequentially at ~200 MB/s: ~25,000 pages per second
- Random versus sequential: **~200×** on a hard disk

Design consequences:

- Store related data **contiguously** (same page, nearby pages)
- Prefer algorithms that **scan** over those that jump around
- Read **ahead** when a scan is likely to continue

---

## Solid-state drives

- No moving parts: no seek, no rotation; random reads in ~10–100 µs
- Reads and writes happen per **page** (~4–16 KB); erases per **block** (hundreds of pages)
- Data can't be overwritten in place: the drive writes elsewhere and garbage-collects
- **Write amplification** and limited erase cycles wear the drive
- Sequential I/O still beats random, by a smaller factor

> The DBMS ideas this term still hold on SSDs: pages, buffering, and sequential access all still win.

---

<!-- .slide: class="divider" -->

## RAID

---

## Why arrays of disks?

**Redundant Array of Independent Disks**

- **Performance:** spread data over N disks so they work in parallel (**striping**)
- **Reliability:** store redundant data so a failure loses nothing (**mirroring**, **parity**)

The reliability problem:

- One disk: mean time to failure (MTTF) 100,000 hours, about 11 years
- 100 disks: expect a failure about every 1,000 hours, about **6 weeks**
- This assumes independent failures, which is optimistic

---

## RAID 0, 1, and 10

![RAID 0 striping, RAID 1 mirroring, and RAID 10 striping over mirrored pairs](svg/w08-raid-0-1-10.svg) <!-- .element: class="short" -->

- **RAID 0:** fastest, and any one disk failure loses the whole array
- **RAID 1:** reads from either copy; every write goes to both
- **RAID 10:** stripe over mirrored pairs; popular for busy databases

---

## RAID 5 and 6

![RAID 5 with one rotating parity block and RAID 6 with two](svg/w08-raid-5-6.svg) <!-- .element: class="short" -->

- Parity rotates so no single disk becomes a write bottleneck (that was RAID 4)
- **RAID 6** adds a second, independent code (Q) and survives two failures

---

## Parity with XOR

Data blocks in a stripe: D1 = `1011`, D2 = `0110`, D3 = `1100`

- P = D1 ⊕ D2 ⊕ D3 = `0001`
- Disk 2 fails. Rebuild D2 = D1 ⊕ D3 ⊕ P = `1011 ⊕ 1100 ⊕ 0001` = `0110` ✓

Small write to D1 (new value D1′):

- P′ = P ⊕ D1 ⊕ D1′
- Read old D1, read old P, write D1′, write P′: **4 I/Os** for one logical write

---

## Comparing RAID levels

N disks of equal size:

| Level | Usable capacity | Survives | Reads | Small write cost |
| --- | --- | --- | --- | --- |
| 0 | N | 0 failures | excellent | 1 I/O |
| 1 / 10 | N / 2 | 1 per mirror pair | excellent | 2 I/Os |
| 5 | N − 1 | 1 | very good | 4 I/Os |
| 6 | N − 2 | 2 | very good | 6 I/Os |

- Write-heavy OLTP databases: **RAID 10**
- Read-mostly, capacity-sensitive data: **RAID 5 or 6**

---

## Rebuilds and the limits of RAID

- After a failure the array runs **degraded** until a spare is rebuilt
- Rebuilding a 20 TB disk reads every surviving disk and can take a day or more
- A second failure, or an unreadable sector, during rebuild can lose a RAID 5 array
- Large arrays therefore favor **RAID 6** or **RAID 10**

> RAID is **not a backup**. It does not protect against `DELETE FROM student;`, ransomware, or a fire.

---

## Exercise: RAID capacity

Six 4 TB drives. Usable capacity and failures tolerated for each level?

| Level | Usable | Survives |
| --- | --- | --- |
| RAID 0 | ? | ? |
| RAID 10 | ? | ? |
| RAID 5 | ? | ? |
| RAID 6 | ? | ? |

Note: RAID 0: 24 TB, 0. RAID 10: 12 TB, 1 guaranteed (up to 3 if each failure hits a different pair). RAID 5: 20 TB, 1. RAID 6: 16 TB, 2.

---

<!-- .slide: class="divider" -->

## Files, pages, and records

---

## The storage layers

- **Disk space manager:** allocates and frees pages on disk
- **Buffer manager:** caches pages in memory
- **Files and access methods:** organize records into pages
    - **Heap file:** records in no particular order
    - **Sorted file:** records ordered by a key
    - **Index:** a structure for finding records fast (week 9)

A **page** (PostgreSQL: 8 KB) is the unit of transfer between disk and memory.

---

## Heap files

A heap file must track which pages exist and which have free space.

- **Linked list:** a header page points to a list of full pages and a list of pages with space
- **Page directory:** a few directory pages list each data page and its free bytes

Inserting a 200-byte record means finding a page with at least 200 free bytes. A directory finds one by reading a few pages instead of walking a list.

---

## Record layout

**Fixed-length records:** field *i* is at a fixed offset; record *k* is at `k × size`.

**Variable-length records:** a header of field offsets, then the fields.

```text
| null bitmap | off1 | off2 | off3 | 1 | Ana Lopez | CS | 3.60 |
```

- A **null bitmap** marks `NULL` fields so they take no space
- Offsets make every field reachable in constant time

---

## Slotted pages

![Slotted page with records at the front and a slot directory at the back](svg/w08-slotted-page.svg)

---

## Record ids in PostgreSQL

PostgreSQL exposes each row's physical address as `ctid` = (page, slot):

```sql
SELECT ctid, student_id, name FROM student LIMIT 3;
```

| ctid | student_id | name |
| --- | --- | --- |
| (0,1) | 1 | Ana Lopez |
| (0,2) | 2 | Ben Okafor |
| (0,3) | 3 | Chen Wei |

```sql
SHOW block_size;                         -- 8192
SELECT pg_relation_size('enrollment');   -- bytes on disk
```

---

<!-- .slide: class="divider" -->

## The buffer manager

---

## Buffer pool

![Buffer pool frames, page table, pin counts, and dirty bits](svg/w08-buffer-pool.svg)

---

## Pin, unpin, dirty

- `pin(page)`: "I'm using this page; don't evict it." Increments the pin count.
- `unpin(page, dirty)`: "I'm done." Decrements the pin count and sets the dirty bit if changed.
- A frame can be evicted only when its pin count is 0
- A dirty page must be **written back** before its frame is reused
- The log manager may require some pages to be written first: write-ahead logging (week 12)

---

## Replacement policies

- **LRU:** evict the least recently used unpinned page
- **Clock:** approximates LRU with one reference bit per frame and a rotating hand
- **MRU:** evict the most recently used page

**Sequential flooding:** a buffer of B frames, repeatedly scanning a file of B + 1 pages.

- LRU: every request misses, because the page needed next was just evicted
- MRU: most requests hit

> No policy wins everywhere. The DBMS knows the access pattern; the OS does not.

---

## Why not let the OS cache pages?

The DBMS needs control the OS file cache doesn't offer:

- **Pinning** pages in memory while operators use them
- **Forcing** log pages to disk before data pages (recovery depends on it)
- **Prefetching** pages a scan will need next
- **Replacement** tuned to the query plan

PostgreSQL keeps its own buffer pool (`shared_buffers`) and still relies on the OS cache behind it. Many other systems bypass the OS cache with direct I/O.

---

## The cost model we use from now on

| Symbol | Meaning |
| --- | --- |
| B | buffer pages available |
| [R] or M | pages in relation R |
| \|R\| | records in R |
| p<sub>R</sub> | records per page of R |

- Count **page I/Os**; ignore CPU time
- Ignore whether an I/O is sequential or random, unless a question says otherwise
- Reading the final answer's pages counts; writing the answer usually does not

---

## Practice

`enrollment` has 50,000 rows of 80 bytes each, on 8 KB pages, about 100 records per page.

1. How many pages does a full scan read?
2. The file is sorted by `student_id`. How many pages hold one student's 5 enrollments?
3. The buffer pool has 400 frames. Is a repeated full scan helped by LRU?

Note: (1) 500 pages. (2) Usually 1, at most 2. (3) No: 500 > 400, so LRU floods and every page misses on each scan.

---

## Check your understanding

1. Why is random I/O so much slower than sequential I/O on a hard disk?
2. Rebuild a lost RAID 5 block from the survivors. Which operation do you use?
3. Why does a slotted page let records move without changing their record ids?
4. What must happen before the buffer manager can reuse a dirty frame?

---

## Before next class

- Read CS 186 Note 4 (B+ Trees) and the PostgreSQL docs, Indexes chapter
- **HW5** due this week; **HW6** (storage, indexing, evaluation) assigned, due week 10
- **Project M3** (application queries) due next week
