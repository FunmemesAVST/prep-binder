from story import *  # run from the tools/ folder (story imports common)
import os

def d_lost_update():
    d = Drawing(DW, 150)
    dbox(d, 6, 112, 120, 26, "Ravi (request A)", BLUEL, NAVY, fs=7.6, tc=NAVY)
    dbox(d, DW-126, 112, 120, 26, "Meera (request B)", PURPL, PURP, fs=7.6, tc=PURP)
    dbox(d, DW/2-70, 112, 140, 26, "wallet row: balance 500", GREENL, GREEN, fs=7.4, tc=GREEN)
    rows = [(92, "1. read balance = 500", ""), (72, "", "2. read balance = 500"),
            (52, "3. write 500 − 100 = 400", ""), (32, "", "4. write 500 − 200 = 300")]
    for y, a, b in rows:
        if a: dbox(d, 6, y-8, 170, 18, a, WARM, ACC, fs=7, tc=ACC, bold=False)
        if b: dbox(d, DW-176, y-8, 170, 18, b, WARM, ACC, fs=7, tc=ACC, bold=False)
    dbox(d, DW/2-110, 2, 220, 20, "final balance 300, but it should be 200", REDL, RED, fs=7.4, tc=RED)
    d.add(Line(DW/2, 112, DW/2, 26, strokeColor=LINE, strokeWidth=0.8, strokeDashArray=[3, 3]))
    txt(d, DW/2, 60, "time ↓", 7, GREY)
    return d

s = [Paragraph("SQL Day 22", title),
     Paragraph("Optimistic vs pessimistic locking  ·  The lost update problem  ·  SELECT … FOR UPDATE  ·  Version columns  ·  Which one to pick", sub), Spacer(1, 8),
     box("<b>Today's goal:</b> explain the <b>lost update</b> problem, fix it two ways (lock first, or check a version when saving), and say which fits which situation. "
         "This builds on Day 18 (transactions and isolation) and Day 19 (locks and deadlocks). It is asked a lot in backend and system design rounds: wallets, ticket booking, stock counts.", bg=LIGHT, bar=NAVY), Spacer(1, 6)]

s += [KeepTogether([Paragraph("1. The problem: two people update the same row", h1n),
      Paragraph("A shared wallet has ₹500. Ravi spends ₹100 and Meera spends ₹200 at almost the same moment. Each request <b>reads</b> the balance, does the maths in the app, then <b>writes</b> the new value:", body), Spacer(1, 4),
      frame(d_lost_update()), Paragraph("Figure 1: Meera’s write overwrites Ravi’s. Ravi’s ₹100 spend is lost. This is the lost update problem.", cap), Spacer(1, 4),
      Paragraph("Each request runs in its own transaction, and under the default <b>READ COMMITTED</b> level (Day 18) nothing stops this. "
                "The fix is to stop two requests from working on the same row at the same time, or to notice that the row changed before saving.", body)]), Spacer(1, 8)]

s += [KeepTogether([Paragraph("2. First check: can you avoid the read-then-write?", h1n),
      Paragraph("If the change is simple maths, let the database do it in <b>one statement</b>. A single UPDATE locks the row while it runs, so nothing is lost:", body), Spacer(1, 3),
      code("UPDATE wallets\nSET    balance = balance - 100\nWHERE  id = 7\n  AND  balance >= 100;      -- also stops the balance going below zero\n\n-- rows affected = 0  →  not enough money (or wrong id)"),
      Spacer(1, 3),
      Paragraph("This is the best answer when it fits. Locking strategies are needed when the app must <b>read, decide, then write</b>: for example, checking several rules, calling another service, or showing a form to a user and saving later.", small)]), Spacer(1, 8)]

s += [KeepTogether([Paragraph("3. Pessimistic locking: lock the row before you change it", h1n),
      Paragraph("<b>Idea:</b> “Someone else will probably change this, so I lock it first.” You read the row with <font name='DVM' size='8.6'>SELECT … FOR UPDATE</font>. "
                "Other transactions that want to change (or lock) the same row <b>wait</b> until you commit.", body), Spacer(1, 3),
      code("BEGIN;\nSELECT balance FROM wallets WHERE id = 7 FOR UPDATE;   -- row locked\n-- app checks: balance >= 100? daily limit ok? fraud ok?\nUPDATE wallets SET balance = 400 WHERE id = 7;\nCOMMIT;                                                -- lock released\n"
           "-- Meera's SELECT ... FOR UPDATE waited here, then reads 400 (not 500)"),
      Spacer(1, 4),
      table([["Option", "What it does", "When to use"],
             [M("FOR UPDATE"), "Wait until the row is free", "Default: short transactions"],
             [M("FOR UPDATE NOWAIT"), "Fail at once if the row is locked", "Show “try again” instead of making the user wait"],
             [M("FOR UPDATE SKIP LOCKED"), "Skip locked rows, take the next free one", "Job queues: many workers pick different jobs"],
             [M("FOR SHARE"), "Others can read-lock too, but nobody can change it", "Check a parent row stays the same while you insert children"]],
            [44*mm, (W-44*mm)*0.5, (W-44*mm)*0.5]), Spacer(1, 4),
      Paragraph("<b>Watch out:</b> keep the transaction short (no HTTP calls or user input while holding the lock), and lock rows in the <b>same order</b> everywhere to avoid deadlocks (Day 19).", small)]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>In application code</b>", h3),
      twocode("// Spring Data JPA\npublic interface WalletRepo\n    extends JpaRepository<Wallet, Long> {\n\n  @Lock(LockModeType.PESSIMISTIC_WRITE)\n  @Query(\"select w from Wallet w where w.id = :id\")\n  Wallet findForUpdate(@Param(\"id\") Long id);\n}\n\n"
              "@Transactional\npublic void spend(long id, BigDecimal amt) {\n  Wallet w = repo.findForUpdate(id); // locked\n  if (w.getBalance().compareTo(amt) < 0)\n    throw new InsufficientFunds();\n  w.setBalance(w.getBalance().subtract(amt));\n}   // commit releases the lock",
              "# SQLAlchemy\n\n\n\n\n\n\n\n\n\n"
              "def spend(session, wallet_id, amt):\n    with session.begin():\n        w = (session.query(Wallet)\n               .filter_by(id=wallet_id)\n               .with_for_update()      # locked\n               .one())\n        if w.balance < amt:\n            raise InsufficientFunds()\n        w.balance -= amt\n    # commit releases the lock")]), Spacer(1, 8)]

s += [KeepTogether([Paragraph("4. Optimistic locking: don't lock, check when you save", h1n),
      Paragraph("<b>Idea:</b> “Conflicts are rare, so I won't lock. But when I save, I'll check nobody changed the row since I read it.” "
                "Add a <b>version</b> column. Every update must match the version you read, and adds 1 to it.", body), Spacer(1, 3),
      code("ALTER TABLE wallets ADD COLUMN version INT NOT NULL DEFAULT 0;\n\n"
           "-- read (no lock)\nSELECT balance, version FROM wallets WHERE id = 7;      -- 500, version 3\n\n"
           "-- save only if nobody changed it\nUPDATE wallets\nSET    balance = 400, version = version + 1\nWHERE  id = 7 AND version = 3;\n\n"
           "-- rows affected = 1  →  saved, version is now 4\n-- rows affected = 0  →  someone else saved first: read again and retry, or tell the user"),
      Spacer(1, 4),
      Paragraph("In the wallet story: Ravi saves first (version 3 → 4). Meera's UPDATE says <font name='DVM' size='8.6'>WHERE version = 3</font>, finds no row, and gets 0 rows. "
                "Her app re-reads ₹400, does 400 − 200 = 200, and saves again. Nothing is lost.", body)]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>In application code</b>: frameworks add the version check for you", h3),
      twocode("@Entity\npublic class Wallet {\n  @Id Long id;\n  BigDecimal balance;\n  @Version Integer version;   // JPA checks it\n}\n\n"
              "// On save, Hibernate runs:\n// UPDATE ... SET balance=?, version=version+1\n//   WHERE id=? AND version=?\n// 0 rows → OptimisticLockException\n\n"
              "@Retryable(OptimisticLockException.class)\n@Transactional\npublic void spend(long id, BigDecimal amt) {\n  Wallet w = repo.findById(id).orElseThrow();\n  w.setBalance(w.getBalance().subtract(amt));\n}",
              "class Wallet(Base):\n    __tablename__ = \"wallets\"\n    id = Column(Integer, primary_key=True)\n    balance = Column(Numeric)\n    version = Column(Integer, nullable=False)\n    __mapper_args__ = {\"version_id_col\": version}\n\n"
              "# 0 rows → StaleDataError\n\n\n"
              "def spend(session, wallet_id, amt, tries=3):\n    for _ in range(tries):\n        try:\n            with session.begin():\n                w = session.get(Wallet, wallet_id)\n                w.balance -= amt\n            return\n        except StaleDataError:\n            session.rollback()   # read again\n    raise ConflictError()")]), Spacer(1, 8)]

s += [KeepTogether([Paragraph("5. Which one to pick?", h1n),
      table([["", "Pessimistic", "Optimistic"],
             ["How", "Lock the row on read (FOR UPDATE)", "Version column checked on write"],
             ["Conflicts are…", "<b>Frequent</b> (same row, many writers)", "<b>Rare</b> (mostly different rows)"],
             ["Waiting", "Others wait for the lock", "Nobody waits; the loser retries"],
             ["Cost when busy", "Waiting, possible deadlocks", "Many retries, wasted work"],
             ["Long user edits", "Bad: can't hold a lock while a user fills a form", "Good: “someone else changed this, please reload”"],
             ["Good examples", "Wallet balance, seat booking at peak, stock count of a hot item", "Profile edits, admin forms, product descriptions, most CRUD"]],
            [30*mm, (W-30*mm)/2, (W-30*mm)/2]), Spacer(1, 4),
      Paragraph("<b>A simple way to decide:</b> first try a single atomic UPDATE. If you must read-decide-write, use <b>optimistic</b> by default. "
                "Switch to <b>pessimistic</b> when the same rows are hit so often that retries keep failing, or when a retry would be expensive or unsafe (money moving, calling a payment gateway).", body)]), Spacer(1, 8)]

s += [KeepTogether([Paragraph("6. Practice: book the last seat", h1n),
      box("Table: <font name='DVM' size='8.6'>shows(show_id, seats_left, version)</font>. Two users press “Book” for the last seat at the same moment.<br/><br/>"
          "<b>a)</b> Write the booking with pessimistic locking.<br/>"
          "<b>b)</b> Write it with optimistic locking. What does the second user see?<br/>"
          "<b>c)</b> Can you do it with one statement and no extra locking?<br/>Try for 10 minutes before reading the answer on the next page.", bg=PURPL, bar=PURP)]),
      PageBreak(),
      Paragraph("Answer", h1n),
      code("-- a) pessimistic\nBEGIN;\nSELECT seats_left FROM shows WHERE show_id = 9 FOR UPDATE;\n-- app: if seats_left = 0 → \"sold out\"\nUPDATE shows SET seats_left = seats_left - 1 WHERE show_id = 9;\nINSERT INTO bookings (show_id, user_id) VALUES (9, 42);\nCOMMIT;\n\n"
           "-- b) optimistic (read seats_left = 1, version = 12)\nUPDATE shows SET seats_left = 0, version = 13\nWHERE  show_id = 9 AND version = 12;\n-- second user: 0 rows → re-read → seats_left = 0 → \"Sorry, sold out\"\n\n"
           "-- c) one atomic statement\nUPDATE shows SET seats_left = seats_left - 1\nWHERE  show_id = 9 AND seats_left > 0;\n-- 1 row → booked (insert the booking in the same transaction)\n-- 0 rows → sold out"), Spacer(1, 4),
      Paragraph("For a big sale (thousands of people, one show), real systems often hold seats in Redis or a queue first, then write to the database. That is a system design follow-up.", small), Spacer(1, 8)]

Q = [("What is the lost update problem?",
      "Two transactions read the same row, both change it based on what they read, and the second write overwrites the first. One change is silently lost. Example: two spends on the same wallet both read ₹500.",
      "Very common", None),
     ("Optimistic vs pessimistic locking: what is the difference?",
      "Pessimistic locks the row when reading (SELECT … FOR UPDATE), so others wait. Optimistic doesn't lock; it adds a version column and the UPDATE only succeeds if the version hasn't changed, otherwise the app retries. Pessimistic suits frequent conflicts; optimistic suits rare ones.",
      "Very common", "“Which would you use for a wallet?” (Atomic UPDATE if possible; otherwise pessimistic, because conflicts on one wallet are likely and retries that move money must be careful.)"),
     ("Two users edit the same record. How do you stop one from overwriting the other?",
      "Optimistic locking with a version column. The second save affects 0 rows, so the app shows “this was changed by someone else, please reload” instead of overwriting.",
      "Very common", None),
     ("How does JPA / Hibernate do optimistic locking?",
      "Add a field with @Version. Hibernate adds “AND version = ?” to every UPDATE and increments it. If no row matches, it throws OptimisticLockException, which you can retry.",
      "Common", None),
     ("What is SKIP LOCKED used for?",
      "Job queues in a table. Many workers run SELECT … FOR UPDATE SKIP LOCKED LIMIT 1; each gets a different free row, and nobody waits on rows another worker is processing.",
      "Good to know", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

s += [KeepTogether([Paragraph("Recap", h1n),
    table([["Tool", "One line"],
           ["Atomic UPDATE", "Let the database do the maths in one statement. Best when it fits."],
           ["Pessimistic", "SELECT … FOR UPDATE: lock first, others wait. For hot rows and money."],
           ["NOWAIT / SKIP LOCKED", "Fail fast instead of waiting / let workers take different rows."],
           ["Optimistic", "Version column: UPDATE … WHERE version = ?; 0 rows → retry or tell the user."],
           ["JPA / SQLAlchemy", "@Version / version_id_col do the version check for you."]],
          [40*mm, W-40*mm]), Spacer(1, 8),
    box("<b>Next: SQL Day 23</b>: hard query patterns I: Nth highest value and top-N per group (LeetCode 177, 185).", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "SQL_Day22_Optimistic_vs_Pessimistic_Locking.pdf")
build(out, "SQL Day 22 · Optimistic vs Pessimistic Locking", s)
print(preview(out, "/tmp/s22"))
