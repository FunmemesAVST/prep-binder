from common import *  # run from the tools/ folder
import os

def timeline(rows, head=("Time", "Transaction A", "Transaction B")):
    return table([list(head)] + rows, [16*mm, (W-16*mm)/2, (W-16*mm)/2])

s = [Paragraph("SQL Day 18", title),
     Paragraph("Transactions and isolation levels  ·  ACID in plain words  ·  Dirty, non-repeatable and phantom reads  ·  Lost updates  ·  The four isolation levels  ·  PostgreSQL vs MySQL defaults  ·  Retrying", sub), Spacer(1, 8),
     box("<b>Today's goal:</b> understand what can go wrong when two transactions run at the same time, and which isolation level stops which problem. "
         "This connects to Kafka Day 17: the dedupe table only works because of transactions. Tomorrow (Day 19) covers locks and deadlocks.", bg=LIGHT, bar=NAVY), Spacer(1, 6)]

s += [Paragraph("1. What a transaction is", h1n),
      Paragraph("A <b>transaction</b> is a group of SQL statements that succeed or fail <b>together</b>. The classic example is moving money between two wallets:", body), Spacer(1, 3),
      code("BEGIN;\nUPDATE wallets SET balance = balance - 500 WHERE user_id = 'A';\nUPDATE wallets SET balance = balance + 500 WHERE user_id = 'B';\nCOMMIT;      -- both changes are saved\n"
           "-- if anything fails before COMMIT: ROLLBACK; and neither change happens"), Spacer(1, 4),
      table([["ACID", "In plain words", "In the wallet example"],
             ["<b>A</b>tomicity", "All or nothing", "Never “A lost ₹500 but B didn't get it”"],
             ["<b>C</b>onsistency", "Rules (constraints) are always true after commit", "A CHECK (balance >= 0) can't be broken"],
             ["<b>I</b>solation", "Transactions running at the same time don't mess each other up", "Two transfers from A at once don't both use the same ₹500 (today's topic)"],
             ["<b>D</b>urability", "Once committed, it stays saved, even after a crash", "After COMMIT returns, the transfer survives a power cut"]],
            [26*mm, 62*mm, W-88*mm])]

s += [Paragraph("2. What can go wrong when transactions overlap", h1),
      Paragraph("Isolation is the tricky letter. Full isolation is slow, so databases let you choose how much. With less isolation, these problems can happen:", body), Spacer(1, 4),
      KeepTogether([Paragraph("<b>a) Dirty read</b>: reading data that another transaction hasn't committed yet", h3),
      timeline([["1", "UPDATE balance = 0 for A (not committed)", ""], ["2", "", "SELECT balance for A → <b>0</b>"], ["3", "ROLLBACK (balance is back to 1,000)", "B made a decision using 0, a value that never existed"]])]), Spacer(1, 5),
      KeepTogether([Paragraph("<b>b) Non-repeatable read</b>: the same row gives a different value when read again", h3),
      timeline([["1", "", "SELECT balance for A → 1,000"], ["2", "UPDATE balance = 500 for A; COMMIT", ""], ["3", "", "SELECT balance for A → <b>500</b> (same query, different answer)"]])]), Spacer(1, 5),
      KeepTogether([Paragraph("<b>c) Phantom read</b>: new rows appear when the same query runs again", h3),
      timeline([["1", "", "SELECT COUNT(*) FROM orders WHERE status = 'pending' → 10"], ["2", "INSERT a new pending order; COMMIT", ""], ["3", "", "Same COUNT → <b>11</b> (a “phantom” row appeared)"]])]), Spacer(1, 5),
      KeepTogether([Paragraph("<b>d) Lost update</b>: two transactions read, then both write, and one change is lost", h3),
      timeline([["1", "SELECT stock → 1 (last phone)", ""], ["2", "", "SELECT stock → 1"], ["3", "app: 1 - 1 = 0 → UPDATE stock = 0; COMMIT", ""], ["4", "", "app: 1 - 1 = 0 → UPDATE stock = 0; COMMIT"], ["Result", "Two customers bought the last phone. Stock says 0, but one sale was never counted.", ""]])]), Spacer(1, 3),
      Paragraph("The lost update is the one you'll see most in real apps (stock, seats, wallet balances). Section 5 shows how to stop it.", small)]

s += [Paragraph("3. The four isolation levels", h1),
      table([["Level", "Dirty read", "Non-repeatable read", "Phantom read", "In short"],
             ["READ UNCOMMITTED", "Possible", "Possible", "Possible", "Almost never used"],
             ["READ COMMITTED", "<b>No</b>", "Possible", "Possible", "Each statement sees what was committed when it started"],
             ["REPEATABLE READ", "<b>No</b>", "<b>No</b>", "Possible (by the SQL standard)", "The whole transaction sees one snapshot"],
             ["SERIALIZABLE", "<b>No</b>", "<b>No</b>", "<b>No</b>", "As if transactions ran one after another"]],
            [36*mm, 22*mm, 28*mm, 30*mm, W-116*mm]), Spacer(1, 4),
      Paragraph("Higher levels are safer but can be slower, and at the top levels the database may <b>cancel</b> one of two clashing transactions, which you then retry (section 6).", body), Spacer(1, 4),
      KeepTogether([Paragraph("<b>PostgreSQL vs MySQL: the real behaviour</b>", h3),
      table([["", "PostgreSQL", "MySQL (InnoDB)"],
             ["Default level", "<b>READ COMMITTED</b>", "<b>REPEATABLE READ</b>"],
             ["READ UNCOMMITTED", "Treated as READ COMMITTED: dirty reads never happen", "Really allows dirty reads"],
             ["REPEATABLE READ", "A snapshot: also stops phantoms. If you update a row another transaction changed, you get an error and must retry", "A snapshot for normal SELECTs. Locking reads and updates see the latest data and use gap locks"],
             ["Lost update at REPEATABLE READ", "Detected: the second transaction fails with “could not serialize access due to concurrent update”", "<b>Not</b> detected: the second write simply overwrites"],
             ["SERIALIZABLE", "Real serializable checking; may cancel transactions (retry them)", "Turns plain SELECTs into locking reads; more locking and waiting"]],
            [36*mm, (W-36*mm)/2, (W-36*mm)/2])]), Spacer(1, 3),
      box("<b>Interview tip:</b> “PostgreSQL defaults to READ COMMITTED, MySQL InnoDB to REPEATABLE READ” is a common question. Knowing that the same level name behaves differently in the two databases shows real understanding.", bg=WARM, bar=ACC)]

s += [Paragraph("4. Setting the isolation level", h1),
      code("-- PostgreSQL: for one transaction\nBEGIN ISOLATION LEVEL REPEATABLE READ;\n...\nCOMMIT;\n\n"
           "-- MySQL: for the next transaction\nSET TRANSACTION ISOLATION LEVEL REPEATABLE READ;\nSTART TRANSACTION;\n...\nCOMMIT;"), Spacer(1, 4),
      table([["In code", "How"],
             ["Spring (Java)", M("@Transactional(isolation = Isolation.REPEATABLE_READ)")],
             ["JDBC (Java)", M("conn.setTransactionIsolation(Connection.TRANSACTION_REPEATABLE_READ);")],
             ["psycopg 3 (Python)", M("conn.isolation_level = IsolationLevel.REPEATABLE_READ")],
             ["SQLAlchemy (Python)", M("create_engine(url, isolation_level=\"REPEATABLE READ\")")]],
            [32*mm, W-32*mm]), Spacer(1, 3),
      Paragraph("Most apps keep the default and fix specific problems (like the lost update) in the query itself, instead of raising the level everywhere.", small)]

s += [Paragraph("5. Stopping the lost update: four ways", h1),
      table([["Way", "How", "Good for"],
             ["1. Do the maths in the UPDATE", M("UPDATE products SET stock = stock - 1<br/>WHERE id = 7 AND stock > 0;") + "<br/>Then check: 1 row updated = sold; 0 rows = sold out", "Counters, stock, balances. <b>Simplest and best</b> when it fits"],
             ["2. Lock the row first", M("SELECT stock FROM products WHERE id = 7 FOR UPDATE;") + "<br/>Others wait until you commit (Day 19)", "When you need to read, think, then write"],
             ["3. Optimistic locking (version column)", M("UPDATE products SET stock = 0, version = 6<br/>WHERE id = 7 AND version = 5;") + "<br/>0 rows = someone else changed it → reload and retry", "Low conflict; long user edits (forms). JPA: @Version"],
             ["4. Higher isolation + retry", "REPEATABLE READ (PostgreSQL) or SERIALIZABLE, and retry when the database cancels one", "Complex logic over many rows"]],
            [34*mm, 78*mm, W-112*mm]), Spacer(1, 4),
      box("<b>Link to Kafka Day 17:</b> the dedupe insert (INSERT ... ON CONFLICT DO NOTHING) inside the same transaction as the business update is the same idea as way 1: "
          "let one atomic statement decide, instead of “read, then decide in the app, then write”.", bg=LIGHT, bar=NAVY)]

s += [Paragraph("6. When the database cancels your transaction: retry", h1),
      Paragraph("At REPEATABLE READ (PostgreSQL) and SERIALIZABLE, the database may stop one of two clashing transactions with a <b>serialization failure</b> (SQLSTATE <b>40001</b>), "
                "and deadlocks give <b>40P01</b>. That's normal. The fix is to <b>run the whole transaction again</b>, from the start:", body), Spacer(1, 3),
      KeepTogether([Paragraph("<b>Python (psycopg 3)</b>", h3),
      code("from psycopg import errors, IsolationLevel\n\ndef transfer(conn, src, dst, paise, tries=3):\n    conn.isolation_level = IsolationLevel.SERIALIZABLE\n    for attempt in range(tries):\n        try:\n            with conn.transaction():\n"
           "                conn.execute(\"UPDATE wallets SET balance = balance - %s \"\n                             \"WHERE user_id = %s AND balance >= %s\", (paise, src, paise))\n"
           "                conn.execute(\"UPDATE wallets SET balance = balance + %s WHERE user_id = %s\",\n                             (paise, dst))\n            return                      # committed\n"
           "        except (errors.SerializationFailure, errors.DeadlockDetected):\n            if attempt == tries - 1:\n                raise\n            time.sleep(0.05 * (attempt + 1))    # short wait, then try again")]),
      KeepTogether([Paragraph("<b>Java (JDBC)</b>", h3),
      code("void transfer(Connection db, String src, String dst, long paise) throws SQLException {\n    db.setTransactionIsolation(Connection.TRANSACTION_SERIALIZABLE);\n    for (int attempt = 1; ; attempt++) {\n        db.setAutoCommit(false);\n"
           "        try {\n            // ... the two UPDATE statements, as above ...\n            db.commit();\n            return;\n        } catch (SQLException e) {\n            db.rollback();\n"
           "            String state = e.getSQLState();\n            boolean retryable = \"40001\".equals(state)    // serialization failure\n                             || \"40P01\".equals(state);  // deadlock\n            if (!retryable || attempt == 3) throw e;\n        }\n    }\n}")]),
      Paragraph("Spring users: Spring Retry's @Retryable on the service method (outside the @Transactional method) does the same.", small)]

s += [KeepTogether([Paragraph("7. Practice: the double booking", h1n),
      Paragraph("A cinema app runs this code for each booking request, at the default isolation level:", body), Spacer(1, 3),
      code("seat = SELECT status FROM seats WHERE show_id = 9 AND seat_no = 'F7';\nif seat.status == 'free':\n    UPDATE seats SET status = 'booked', user_id = :me WHERE show_id = 9 AND seat_no = 'F7';\n    COMMIT;"), Spacer(1, 3),
      Paragraph("Two people click “Book F7” at the same moment. What can happen, which problem from section 2 is it, and how would you fix it with <b>one</b> change to the SQL?", body)])]
s += [KeepTogether([Paragraph("<b>Answer</b>", h3),
      box("Both transactions read “free”, both update, and both users think they have seat F7: a <b>lost update</b>, because the check happens in the app between the read and the write. "
          "<b>One-statement fix:</b> " + M("UPDATE seats SET status = 'booked', user_id = :me WHERE show_id = 9 AND seat_no = 'F7' AND status = 'free';") + " "
          "If it updates 1 row, the booking worked; if 0 rows, someone else got it first, so show “seat taken”. "
          "Other fixes: SELECT ... FOR UPDATE before the check, or a version column.", bg=GREENL, bar=GREEN)])]

Q = [("What are the isolation levels, and what does each one prevent?",
      "READ UNCOMMITTED allows dirty reads. READ COMMITTED stops dirty reads. REPEATABLE READ also stops non-repeatable reads (the same row reads the same within the transaction). SERIALIZABLE also stops phantoms and behaves as if transactions ran one at a time. Higher levels are safer but can mean more waiting or cancelled transactions to retry.",
      "Very common", "“What's the default?” (PostgreSQL: READ COMMITTED. MySQL InnoDB: REPEATABLE READ.)"),
     ("Explain ACID with an example.",
      "A money transfer. Atomicity: both updates happen or neither. Consistency: constraints like balance >= 0 hold after commit. Isolation: two transfers at the same time don't interfere. Durability: once committed, it survives a crash.",
      "Very common", None),
     ("What is a lost update and how do you prevent it?",
      "Two transactions read the same value, both compute a new value in the app, and both write, so one change is lost. Prevent it with an atomic UPDATE that does the maths and the check in SQL, a row lock (SELECT ... FOR UPDATE), optimistic locking with a version column, or a higher isolation level with retries.",
      "Very common", None),
     ("Dirty read vs non-repeatable read vs phantom read?",
      "Dirty: you see another transaction's uncommitted change. Non-repeatable: you read the same row twice and get different values because someone committed in between. Phantom: you run the same query twice and get extra (or fewer) rows.",
      "Common", None),
     ("What should the app do when the database reports a serialization failure?",
      "Roll back and run the whole transaction again from the start, a few times with a short wait. It's expected at REPEATABLE READ (PostgreSQL) and SERIALIZABLE, not a bug.",
      "Good to know", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("8. Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

quiz = [("PostgreSQL's default isolation level?", "READ COMMITTED."),
        ("MySQL InnoDB's default?", "REPEATABLE READ."),
        ("Which level stops dirty reads but not non-repeatable reads?", "READ COMMITTED."),
        ("Two buyers both get the last phone. Which problem?", "Lost update."),
        ("Simplest fix for stock - 1?", "UPDATE ... SET stock = stock - 1 WHERE stock > 0, check rows."),
        ("SQLSTATE 40001 means?", "Serialization failure: retry the transaction.")]
s += [KeepTogether([Paragraph("9. Self-check quiz", h1n), Paragraph("Cover the answers and test yourself.", small), Spacer(1, 3),
                    table([["Question", "Answer (cover this column first)"]]+[[a, b] for a, b in quiz], [W*0.58, W*0.42])])]

s += [KeepTogether([Paragraph("10. Recap", h1n),
    table([["Remember", "In one line"],
           ["Transaction", "All the statements succeed together or none do (ACID)"],
           ["Problems", "Dirty read, non-repeatable read, phantom read, lost update"],
           ["Levels", "READ UNCOMMITTED → READ COMMITTED → REPEATABLE READ → SERIALIZABLE"],
           ["Defaults", "PostgreSQL READ COMMITTED; MySQL REPEATABLE READ (and they behave differently)"],
           ["Lost update fixes", "Maths in the UPDATE + WHERE check; FOR UPDATE; version column; isolation + retry"],
           ["Retry", "40001 / 40P01: roll back and run the whole transaction again"]], [32*mm, W-32*mm]), Spacer(1, 8),
    box("<b>Next warm-up recall:</b> draw the lost-update timeline from memory and give two fixes.<br/>"
        "<b>Next in SQL (Day 19):</b> locks and deadlocks: row and table locks, SELECT ... FOR UPDATE, and how deadlocks happen.", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "SQL_Day18_Transactions_and_Isolation_Levels.pdf")
build(out, "SQL Day 18 · Transactions and Isolation Levels", s)
print(preview(out, "/tmp/s18"))
