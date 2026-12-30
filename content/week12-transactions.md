<!-- .slide: class="title-slide" -->

### COP 4710 Database Systems · Week 12

# Transactions, Concurrency Control, and Recovery

Dr. John Aedo<br>
University of Central Florida, Department of Computer Science

**Readings:** UC Berkeley CS 186 Course Notes

- Note 11: Transactions and Concurrency, Part I
- Note 12: Transactions and Concurrency, Part II
- Note 14: Recovery (overview)

---

## Today

1. Transactions and ACID
2. What goes wrong without isolation
3. Serializability and the precedence graph
4. Two-phase locking and deadlocks
5. Isolation levels in SQL and PostgreSQL
6. Logging and crash recovery

---

## Transactions

A transaction is a sequence of reads and writes treated as **one logical unit**:

```sql
BEGIN;
UPDATE section SET capacity = capacity - 1 WHERE section_id = 1003;
INSERT INTO enrollment (student_id, section_id) VALUES (4, 1003);
COMMIT;            -- or ROLLBACK;
```

Either both changes happen, or neither does, even if the server crashes between them or another registrar is enrolling students at the same moment.

---

## ACID

| Property | Promise | Who provides it |
| --- | --- | --- |
| **Atomicity** | all or nothing | log manager (undo) |
| **Consistency** | constraints hold before and after | constraints + application |
| **Isolation** | each transaction acts as if alone | concurrency control |
| **Durability** | committed changes survive crashes | log manager (redo) |

The DBMS interleaves many transactions for throughput, and must make that invisible.

---

## Anomaly: lost update

Two registrars read the seat count, then both write it back:

| Time | T1 | T2 |
| --- | --- | --- |
| 1 | read capacity = 80 | |
| 2 | | read capacity = 80 |
| 3 | write capacity = 79 | |
| 4 | | write capacity = 79 |

Two students enrolled, but one seat was taken. T1's update is **lost**.

---

## More anomalies

- **Dirty read:** T2 reads a value T1 wrote but has not committed; T1 aborts
- **Unrepeatable read:** T1 reads a row twice and gets different values, because T2 updated it in between
- **Phantom:** T1 runs the same query twice and gets **new rows** that T2 inserted
    - "Is section 1003 full?" counts 79, then 80 after another insert

---

<!-- .slide: class="divider" -->

## Serializability

---

## Schedules

- **Schedule:** an interleaving of the actions of several transactions
- **Serial schedule:** one transaction at a time, with no interleaving
- **Serializable schedule:** same effect as **some** serial schedule

Two actions **conflict** if they:

1. belong to different transactions,
2. touch the same item, and
3. at least one is a write.

Swapping adjacent non-conflicting actions never changes the result.

---

## Conflict serializability

A schedule is **conflict serializable** if swapping non-conflicting actions turns it into a serial schedule.

**Test:** build the **precedence graph**

- one node per transaction
- an edge Ti → Tj when an action of Ti conflicts with a **later** action of Tj

Conflict serializable **if and only if** the graph has no cycle. A topological order of the graph gives the equivalent serial order.

---

## A schedule with a cycle

![Schedule with conflicts on A and B and a precedence graph cycle between T1 and T2](svg/w12-precedence-graph.svg)

---

<!-- .slide: class="divider" -->

## Locking

---

## Shared and exclusive locks

- **S (shared):** needed to read
- **X (exclusive):** needed to write

| Held \ requested | S | X |
| --- | --- | --- |
| **S** | ✓ grant | ✗ wait |
| **X** | ✗ wait | ✗ wait |

Locks alone are not enough: T1 could release a lock, let T2 change the item, then lock it again and see the change.

---

## Two-phase locking (2PL)

![Locks held over time under 2PL and strict 2PL](svg/w12-2pl.svg) <!-- .element: class="short" -->

- **2PL:** once a transaction releases any lock, it acquires no new ones. Guarantees conflict serializability.
- **Strict 2PL:** hold every lock until commit or abort. Also prevents **cascading aborts**. This is what real systems use.

---

## Why strict?

Under plain 2PL:

1. T1 writes A and releases its X lock (shrinking phase)
2. T2 reads the new A and commits
3. T1 aborts: T2 read a value that never officially existed

T2 must abort too: a **cascading abort**, or worse, T2 already committed and the schedule is unrecoverable.

Strict 2PL makes this impossible: nobody sees T1's writes until T1 commits.

---

## Deadlock

| Time | T1 | T2 |
| --- | --- | --- |
| 1 | X-lock(A) | |
| 2 | | X-lock(B) |
| 3 | request X-lock(B): **wait** | |
| 4 | | request X-lock(A): **wait** |

**Detection:** build a **waits-for graph**; a cycle is a deadlock. Abort one victim.

**Prevention**, using transaction age:

- **Wait-die:** an older transaction waits for a younger one; a younger one requesting from an older one aborts
- **Wound-wait:** an older transaction aborts ("wounds") a younger lock holder; a younger one waits

PostgreSQL detects deadlocks after `deadlock_timeout` (1 s by default) and aborts one transaction.

---

## Lock granularity and phantoms

- Lock **rows** for concurrency, or **tables** for low overhead?
- **Multiple-granularity locking:** take intention locks (IS, IX, SIX) on the table before S or X locks on rows
- Row locks can't stop **phantoms**: a new row matching your `WHERE` wasn't there to lock
    - Fix: lock the **predicate** or the index range: next-key or gap locks

---

<!-- .slide: class="divider" -->

## Isolation levels

---

## SQL standard isolation levels

| Level | Dirty read | Unrepeatable read | Phantom |
| --- | --- | --- | --- |
| Read uncommitted | possible | possible | possible |
| Read committed | — | possible | possible |
| Repeatable read | — | — | possible |
| Serializable | — | — | — |

```sql
BEGIN ISOLATION LEVEL SERIALIZABLE;
...
COMMIT;
```

Lower levels trade correctness for concurrency, and the **application** must cope with the anomalies.

---

## PostgreSQL: MVCC

PostgreSQL uses **multiversion concurrency control**:

- An update writes a **new version** of the row; old versions stay until `VACUUM`
- Each transaction or statement reads a consistent **snapshot**
- Readers never block writers, and writers never block readers

| Level | PostgreSQL behavior |
| --- | --- |
| Read uncommitted | treated as read committed |
| **Read committed (default)** | new snapshot for every statement |
| Repeatable read | one snapshot for the whole transaction (snapshot isolation) |
| Serializable | snapshot isolation + conflict detection (SSI); may abort with a serialization failure |

---

## Demo: the lost update, live

Two `psql` sessions, both at the default read committed:

```sql
-- Session 1                         -- Session 2
BEGIN;                               BEGIN;
SELECT capacity FROM section
WHERE section_id = 1003;   -- 80
                                     SELECT capacity FROM section
                                     WHERE section_id = 1003;   -- 80
UPDATE section SET capacity = 79
WHERE section_id = 1003;
COMMIT;
                                     UPDATE section SET capacity = 79
                                     WHERE section_id = 1003;
                                     COMMIT;    -- seat lost
```

The application read, computed, and wrote. The database saw two unrelated writes of 79.

---

## Three fixes

```sql
-- 1. Let the database do the arithmetic (atomic update)
UPDATE section SET capacity = capacity - 1 WHERE section_id = 1003;

-- 2. Lock the row when you read it
SELECT capacity FROM section WHERE section_id = 1003 FOR UPDATE;

-- 3. Run at SERIALIZABLE and retry on failure
BEGIN ISOLATION LEVEL SERIALIZABLE;
...
-- ERROR: could not serialize access due to concurrent update
```

Fix 3 needs a retry loop in the application.

---

## Week 6's trigger, revisited

The capacity trigger counts enrollments, then allows the insert:

- T1 counts 79 of 80 → allowed
- T2 counts 79 (it can't see T1's uncommitted row) → allowed
- Both commit: **81 students**

Fix: lock the section row at the start of the trigger, **before** counting, so concurrent enrollments in one section take turns:

```sql
PERFORM 1 FROM section WHERE section_id = NEW.section_id FOR UPDATE;
```

Or run enrollment transactions at `SERIALIZABLE`.

---

<!-- .slide: class="divider" -->

## Recovery

---

## What can fail?

- **Transaction failure:** constraint violation, deadlock victim, `ROLLBACK` → **undo** it
- **System crash:** power loss; memory contents gone, disk intact → undo uncommitted work, **redo** committed work
- **Media failure:** disk destroyed → restore from backup plus archived log (and RAID, week 8)

Buffer manager policies decide which of these are needed:

- **Steal:** dirty pages of uncommitted transactions may be written to disk → undo needed
- **No-force:** committed pages need not be written at commit → redo needed

Real systems choose **steal + no-force** for performance, so they need both.

---

## Write-ahead logging (WAL)

The log is an append-only file of records: ⟨LSN, transaction, page, before-image, after-image⟩.

Two rules:

1. **Before a data page is written to disk**, the log records describing its changes must be on disk (enables undo)
2. **Before a commit is acknowledged**, all of that transaction's log records must be on disk (enables redo)

The log is written **sequentially**, so forcing it at commit is cheap compared with forcing scattered data pages.

---

## ARIES recovery

![ARIES analysis, redo, and undo passes over the log after a crash](svg/w12-aries.svg)

---

## ARIES in three passes

1. **Analysis:** scan forward from the last checkpoint; rebuild the transaction table (who was active) and the dirty page table (which pages may be stale)
2. **Redo:** repeat history from the oldest change that might not be on disk, **including losers' changes**, so the database is exactly as it was at the crash
3. **Undo:** roll back loser transactions in reverse log order, writing **compensation log records** (CLRs) so a crash during recovery doesn't undo twice

**Checkpoints** bound how far back recovery must read.

---

## WAL in PostgreSQL

- The log lives in `pg_wal/`; every change is logged before its page is written
- `COMMIT` waits for the WAL flush unless `synchronous_commit = off` (which risks losing the last moments of commits, never corruption)
- Checkpoints write dirty pages and let old WAL be recycled
- The same WAL feeds **replication** and point-in-time recovery

> `fsync = off` makes benchmarks fast and crashes catastrophic. Never in production.

---

## HW8: transactions

- Decide conflict serializability with precedence graphs
- Apply 2PL and strict 2PL to schedules; find the deadlocks
- Name the anomaly each isolation level allows in a given scenario
- Trace ARIES analysis, redo, and undo over a short log

---

## Check your understanding

1. Which ACID property does the log's undo information provide? The redo information?
2. Why does 2PL guarantee serializability, and what does "strict" add?
3. Two transactions each lock one row and then request the other's. What does PostgreSQL do?
4. Why does `UPDATE … SET capacity = capacity - 1` avoid the lost update?
5. Why must ARIES redo the changes of transactions that will be undone anyway?

---

## Before next class

- Read the NoSQL handout (`handouts/week13-nosql-models.md`)
- Check that the MongoDB container from HW1 is running
- **HW7** due this week; **HW8** assigned, due next week
