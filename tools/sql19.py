from common import *  # run from the tools/ folder
import os

def timeline(rows, head=("Time", "Transaction A", "Transaction B")):
    return table([list(head)] + rows, [16*mm, (W-16*mm)/2, (W-16*mm)/2])

def d_deadlock():
    d = Drawing(DW, 150)
    dbox(d, 40, 96, 120, 36, "Transaction A", BLUEL, NAVY, fs=8, tc=NAVY)
    dbox(d, DW-160, 96, 120, 36, "Transaction B", PURPL, PURP, fs=8, tc=PURP)
    dbox(d, 40, 20, 120, 34, "row: wallet A", GREENL, GREEN, fs=7.6, tc=GREEN)
    dbox(d, DW-160, 20, 120, 34, "row: wallet B", GREENL, GREEN, fs=7.6, tc=GREEN)
    arrow(d, 100, 96, 100, 54, NAVY, w=1.4, head=5)
    txt(d, 70, 74, "holds", 7, NAVY, anchor="end", font="DVB")
    arrow(d, DW-100, 96, DW-100, 54, PURP, w=1.4, head=5)
    txt(d, DW-70, 74, "holds", 7, PURP, anchor="start", font="DVB")
    arrow(d, 160, 106, DW-160, 44, RED, w=1.2, dash=[4, 2], head=5)
    arrow(d, DW-160, 122, 160, 50, RED, w=1.2, dash=[4, 2], head=5)
    txt(d, DW/2, 140, "each waits for the other's row (red arrows)", 7.4, RED, font="DVB")
    txt(d, DW/2, 6, "Neither can go on. The database notices the circle and cancels one of them (a deadlock error); the other continues.", 7.2, GREY)
    return d

s = [Paragraph("SQL Day 19", title),
     Paragraph("Locks and deadlocks  ·  Row locks  ·  SELECT … FOR UPDATE, NOWAIT and SKIP LOCKED  ·  How deadlocks happen  ·  How to avoid them  ·  Finding who is blocking whom  ·  Locks during migrations", sub), Spacer(1, 8),
     box("<b>Today's goal:</b> yesterday you saw what goes wrong when transactions overlap. Today you see the tool databases use to stop it, <b>locks</b>, and the problem locks can cause, <b>deadlocks</b>. "
         "Examples are PostgreSQL first, with MySQL (InnoDB) notes.", bg=LIGHT, bar=NAVY), Spacer(1, 6)]

s += [Paragraph("1. Row locks: what happens on UPDATE", h1n),
      Paragraph("When a transaction updates or deletes a row, the database puts a <b>lock</b> on that row until the transaction ends (COMMIT or ROLLBACK). "
                "Another transaction that wants to change the <b>same row</b> has to wait.", body), Spacer(1, 3),
      timeline([["1", "BEGIN; UPDATE wallets SET balance = balance - 500 WHERE user_id = 'A';", ""],
                ["2", "", "UPDATE wallets SET balance = balance + 100 WHERE user_id = 'A';<br/><b>… waits</b>"],
                ["3", "COMMIT;", "<b>Now it runs</b>, using the new balance"]]), Spacer(1, 4),
      table([["Good to know", ""],
             ["Normal SELECTs don't wait", "PostgreSQL and InnoDB keep old versions of rows (MVCC), so a plain SELECT reads without waiting for locks"],
             ["Only the rows touched are locked", "Other wallets can be updated at the same time"],
             ["Locks last until the end", "A long transaction holds its locks for its whole life, so keep transactions short"]],
            [52*mm, W-52*mm])]

s += [Paragraph("2. SELECT … FOR UPDATE: lock first, then decide", h1),
      Paragraph("Sometimes you must <b>read a value, decide in your code, then write</b>, like checking a balance before a withdrawal. A plain SELECT doesn't lock, so another transaction can change the row in between "
                "(the lost update from Day 18). <b>FOR UPDATE</b> locks the rows you read, so nobody else can change them until you finish.", body), Spacer(1, 3),
      code("BEGIN;\nSELECT balance FROM wallets WHERE user_id = 'A' FOR UPDATE;   -- row is now locked\n-- app: is balance >= 500? if yes:\n"
           "UPDATE wallets SET balance = balance - 500 WHERE user_id = 'A';\nCOMMIT;                                                      -- lock released"), Spacer(1, 4),
      table([["Option", "What it does", "Use for"],
             [M("FOR UPDATE"), "Lock the rows; others wait", "Read, decide, then update the same rows"],
             [M("FOR UPDATE NOWAIT"), "If a row is already locked, fail immediately instead of waiting", "User-facing actions where waiting is worse than “try again”"],
             [M("FOR UPDATE SKIP LOCKED"), "Skip rows that are locked and take the next free ones", "Job queues and the outbox relay (Kafka Day 19): several workers, no double work"],
             [M("FOR SHARE"), "Others can read-lock too, but can't update", "Making sure a row doesn't change while you use it (rarely needed)"]],
            [46*mm, 70*mm, W-116*mm]), Spacer(1, 4),
      KeepTogether([Paragraph("<b>Job queue with SKIP LOCKED</b>: each worker takes a different job, with no waiting:", body), Spacer(1, 3),
      code("BEGIN;\nSELECT id, payload FROM jobs\nWHERE status = 'pending'\nORDER BY created_at\nLIMIT 10\nFOR UPDATE SKIP LOCKED;    -- rows another worker has locked are skipped\n"
           "-- ... do the work ...\nUPDATE jobs SET status = 'done' WHERE id = ANY(:ids);\nCOMMIT;")]),
      Paragraph("<b>MySQL:</b> FOR UPDATE, NOWAIT and SKIP LOCKED all work in MySQL 8.0+. FOR SHARE replaced the older LOCK IN SHARE MODE.", small)]

s += [KeepTogether([Paragraph("3. Deadlocks: two transactions waiting for each other", h1), frame(d_deadlock()),
       Paragraph("Figure 1: A holds row A and wants row B; B holds row B and wants row A. A circle of waiting is a deadlock.", cap)]), Spacer(1, 4),
      KeepTogether([Paragraph("<b>How it happens with two transfers at the same moment</b>", h3),
      timeline([["1", "Transfer A → B: UPDATE wallet A (locks A)", "Transfer B → A: UPDATE wallet B (locks B)"],
                ["2", "UPDATE wallet B → <b>waits for B</b>", ""],
                ["3", "", "UPDATE wallet A → <b>waits for A</b> → deadlock"],
                ["4", "Continues and commits", "<b>Cancelled</b> by the database: ERROR deadlock detected"]])]), Spacer(1, 4),
      table([["", "PostgreSQL", "MySQL (InnoDB)"],
             ["How it's found", "Checks for a circle after waiting deadlock_timeout (1 s by default)", "Checks at once (innodb_deadlock_detect is on by default)"],
             ["Error", "SQLSTATE <b>40P01</b>: deadlock detected", "Error <b>1213</b> (SQLSTATE 40001): Deadlock found"],
             ["What to do", "Retry the whole transaction (Day 18 code)", "Retry the whole transaction"]],
            [30*mm, (W-30*mm)/2, (W-30*mm)/2])]

s += [Paragraph("4. How to avoid deadlocks", h1),
      table([["Rule", "Why it helps", "Example"],
             ["<b>Always lock rows in the same order</b>", "If everyone locks A before B, nobody can hold B while waiting for A", "In a transfer, update the smaller user_id first, whichever way the money goes"],
             ["Keep transactions short", "Fewer locks, held for less time", "No HTTP calls, emails or user input inside a transaction"],
             ["Lock everything you need at the start", "No surprise second lock later", M("SELECT ... WHERE user_id IN ('A','B') ORDER BY user_id FOR UPDATE")],
             ["Have the right indexes (MySQL especially)", "Without an index, InnoDB locks every row it scans, not just the matches", "Index the columns in UPDATE ... WHERE"],
             ["Expect them anyway and retry", "Deadlocks can still happen rarely; a retry fixes them", "Retry 40P01 / 1213 a few times (Day 18)"]],
            [46*mm, 62*mm, W-108*mm]), Spacer(1, 4),
      KeepTogether([Paragraph("<b>The transfer, fixed: lock both wallets in user_id order</b>", h3),
      code("BEGIN;\n-- lock both rows, always in the same order, before changing anything\nSELECT user_id, balance FROM wallets\nWHERE user_id IN (:from, :to)\nORDER BY user_id\nFOR UPDATE;\n\n"
           "UPDATE wallets SET balance = balance - :amt WHERE user_id = :from AND balance >= :amt;\n-- if 0 rows updated: not enough money → ROLLBACK\nUPDATE wallets SET balance = balance + :amt WHERE user_id = :to;\nCOMMIT;")])]

s += [Paragraph("5. Finding who is blocking whom", h1),
      Paragraph("When something is “stuck”, it's often waiting for a lock. These queries show who is waiting and who is holding the lock.", body), Spacer(1, 3),
      KeepTogether([Paragraph("<b>PostgreSQL</b>", h3),
      code("SELECT pid, pg_blocking_pids(pid) AS blocked_by, state,\n       now() - xact_start AS running_for, left(query, 80) AS query\nFROM pg_stat_activity\nWHERE cardinality(pg_blocking_pids(pid)) > 0;\n\n"
           "-- then look at the blocker (pid from blocked_by). If it must go:\nSELECT pg_cancel_backend(12345);      -- cancel its current query\nSELECT pg_terminate_backend(12345);   -- end its whole session (last resort)")]),
      KeepTogether([Paragraph("<b>MySQL</b>", h3),
      code("SHOW ENGINE INNODB STATUS;            -- see the section LATEST DETECTED DEADLOCK\n\n"
           "SELECT * FROM sys.innodb_lock_waits;  -- who waits for whom, with both queries\n"
           "SELECT * FROM performance_schema.data_locks;   -- all current locks")]),
      Paragraph("<b>Idle in transaction</b> sessions are a common cause: an app opened a transaction, took locks, then stopped (a bug, or waiting on something). "
                "PostgreSQL's <b>idle_in_transaction_session_timeout</b> ends them automatically.", small)]

s += [KeepTogether([Paragraph("6. Table locks and migrations", h1n),
      Paragraph("Some commands lock a <b>whole table</b>. The one that surprises people is <b>ALTER TABLE</b>: it needs a strong lock, so it waits for every running query on that table, "
                "and while it waits, <b>every new query on the table queues behind it</b>. A migration stuck behind one slow query can freeze the whole app.", body), Spacer(1, 3),
      code("-- PostgreSQL: give up quickly instead of freezing everything, then retry later\nSET lock_timeout = '5s';\nALTER TABLE orders ADD COLUMN coupon_code TEXT;\n\n"
           "-- build an index without blocking writes (SQL Day 16)\nCREATE INDEX CONCURRENTLY idx_orders_coupon ON orders (coupon_code);"), Spacer(1, 3),
      Paragraph("<b>MySQL:</b> use ALGORITHM=INPLACE, LOCK=NONE where supported (or tools like gh-ost / pt-online-schema-change for big tables), and set lock_wait_timeout.", small)])]

s += [KeepTogether([Paragraph("7. Practice: the stuck refund job", h1n),
      Paragraph("A nightly job refunds cancelled orders. For each order it runs, in one big transaction: <b>UPDATE orders SET status = 'refunded'</b>, then calls the payment gateway's refund API (about 1 second), then <b>UPDATE wallets</b>. "
                "During the job, customers see “request timed out” when they try to place orders, and the logs show some deadlocks.", body), Spacer(1, 3),
      Paragraph("What's wrong, and what would you change? Give at least three changes.", body)])]
s += [KeepTogether([Paragraph("<b>Answer</b>", h3),
      box("<b>The problems:</b> one huge transaction holds locks on many orders and wallets for the whole run, and the 1-second API call happens <b>while locks are held</b>. "
          "Customers' updates to those rows wait and time out, and the job's lock order clashes with normal traffic, causing deadlocks.<br/>"
          "<b>Changes:</b> (1) one short transaction <b>per order</b> instead of one for everything; (2) call the refund API <b>outside</b> the transaction "
          "(save “refund requested” first, call the API, then save “refunded”, with an idempotency key, Kafka Day 17); "
          "(3) lock rows in a fixed order (order id, then wallet by user_id); (4) use SKIP LOCKED to pick orders, so the job skips rows customers are using; (5) retry on deadlock errors.", bg=GREENL, bar=GREEN)])]

Q = [("What does SELECT … FOR UPDATE do, and when do you use it?",
      "It reads rows and locks them, so no other transaction can update or lock them until yours ends. Use it when you must read a value, decide in code, then update the same rows, like checking a balance before a withdrawal or reserving the last seat.",
      "Very common", "“What are NOWAIT and SKIP LOCKED?” (NOWAIT fails at once if a row is locked; SKIP LOCKED skips locked rows, great for job queues.)"),
     ("What is a deadlock and how do you prevent it?",
      "Two (or more) transactions each hold a lock the other needs, so they wait forever. The database detects it and cancels one. Prevent it by always locking rows in the same order, keeping transactions short, locking what you need up front, having indexes on the columns you update by, and retrying the cancelled transaction.",
      "Very common", None),
     ("Do readers block writers in PostgreSQL or MySQL?",
      "Normally no. Both use MVCC: a plain SELECT reads a consistent version of the data without taking row locks, so it doesn't block updates and isn't blocked by them. Locking reads (FOR UPDATE / FOR SHARE) are different.",
      "Common", None),
     ("Optimistic vs pessimistic locking?",
      "Pessimistic: lock the row first (SELECT … FOR UPDATE) so nobody else can change it. Optimistic: don't lock; keep a version column and update WHERE version = the one you read; if 0 rows change, someone else won, so reload and retry. Optimistic suits low-conflict cases; pessimistic suits high-conflict, short operations.",
      "Very common", None),
     ("A migration froze the app for a minute. What likely happened?",
      "ALTER TABLE needed a strong table lock, waited behind a long-running query, and every new query on that table queued behind the ALTER. Set a lock_timeout for migrations and retry, avoid long transactions, and use online methods (CREATE INDEX CONCURRENTLY).",
      "Good to know", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("8. Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

quiz = [("Does a plain SELECT wait for row locks?", "No (MVCC)."),
        ("How long is a row lock held?", "Until COMMIT or ROLLBACK."),
        ("Many workers taking jobs from one table?", "FOR UPDATE SKIP LOCKED."),
        ("Best rule against deadlocks?", "Lock rows in the same order everywhere."),
        ("PostgreSQL deadlock error code?", "40P01. Retry the transaction."),
        ("HTTP call inside a transaction: good or bad?", "Bad: it holds locks while waiting.")]
s += [KeepTogether([Paragraph("9. Self-check quiz", h1n), Paragraph("Cover the answers and test yourself.", small), Spacer(1, 3),
                    table([["Question", "Answer (cover this column first)"]]+[[a, b] for a, b in quiz], [W*0.58, W*0.42])])]

s += [KeepTogether([Paragraph("10. Recap", h1n),
    table([["Remember", "In one line"],
           ["Row locks", "UPDATE/DELETE lock rows until the transaction ends; plain SELECTs don't wait"],
           ["FOR UPDATE", "Lock, then decide, then write; NOWAIT fails fast; SKIP LOCKED for queues"],
           ["Deadlock", "A circle of waiting; the DB cancels one (40P01 / 1213); retry it"],
           ["Avoid", "Same lock order, short transactions, lock up front, indexes, no API calls inside"],
           ["Find blockers", "PG: pg_stat_activity + pg_blocking_pids; MySQL: sys.innodb_lock_waits"],
           ["Migrations", "lock_timeout; CREATE INDEX CONCURRENTLY; online DDL in MySQL"]], [32*mm, W-32*mm]), Spacer(1, 8),
    box("<b>Next warm-up recall:</b> draw Figure 1 and explain the “same lock order” rule with the transfer example.<br/>"
        "<b>Next in SQL (Day 20):</b> mixed interview practice: joins, window functions and CTEs together.", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "SQL_Day19_Locks_and_Deadlocks.pdf")
build(out, "SQL Day 19 · Locks and Deadlocks", s)
print(preview(out, "/tmp/s19"))
