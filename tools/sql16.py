from common import *  # run from the tools/ folder
import os

def d_btree():
    d = Drawing(DW, 175)
    txt(d, DW/2, 164, "A B-tree index on orders(customer_id): sorted keys, a few levels deep", 8, NAVY, font="DVB")
    dbox(d, DW/2-70, 124, 140, 28, "root:  C-30 | C-70", PURPL, PURP, fs=7.6, tc=PURP)
    mids = [(40, "C-10 | C-20"), (DW/2-60, "C-40 | C-55"), (DW-160, "C-80 | C-90")]
    for x, t in mids:
        dbox(d, x, 80, 120, 26, t, BLUEL, NAVY, fs=7.4, tc=NAVY)
        arrow(d, DW/2, 124, x+60, 106, GREY, w=0.8, head=3)
    leaves = ["C-40 → rows 17, 902", "C-42 → row 311", "C-47 → rows 5, 88, 640"]
    for i, t in enumerate(leaves):
        x = DW/2-170 + i*118
        dbox(d, x, 34, 110, 26, t, GREENL, GREEN, fs=6.9, tc=GREEN, bold=False)
        arrow(d, DW/2, 80, x+55, 60, GREY, w=0.8, head=3)
    arrow(d, DW/2-170+110, 47, DW/2-170+118, 47, GREEN, w=0.8, head=3)
    arrow(d, DW/2-170+228, 47, DW/2-170+236, 47, GREEN, w=0.8, head=3)
    txt(d, DW/2, 20, "WHERE customer_id = 'C-42': root → middle → leaf → row 311. About 3–4 page reads instead of scanning millions of rows.", 7, GREY)
    txt(d, DW/2, 8, "Leaves are linked in order, so ranges (BETWEEN, >, ORDER BY) just walk along the leaves.", 7, GREY)
    return d

def d_phone():
    d = Drawing(DW, 120)
    txt(d, DW/2, 110, "A composite index is a phone book sorted by (last name, first name)", 8, NAVY, font="DVB")
    rows = [("Iyer", "Anil"), ("Iyer", "Priya"), ("Sharma", "Akanksha"), ("Sharma", "Rohit"), ("Tiwari", "Neha"), ("Tiwari", "Shreyash")]
    for i, (l, f) in enumerate(rows):
        y = 84 - i*13
        txt(d, 60, y, l, 7.4, colors.black, anchor="start", font="DVB")
        txt(d, 120, y, f, 7.4, colors.black, anchor="start")
    d.add(Rect(52, 6, 136, 92, fillColor=None, strokeColor=LINE))
    notes = [("last = 'Sharma'", "fast: jump to the S section", GREEN),
             ("last = 'Sharma' AND first = 'Rohit'", "fast: jump, then jump again", GREEN),
             ("last = 'Sharma' ORDER BY first", "fast: already in that order", GREEN),
             ("first = 'Rohit' (no last name)", "slow: Rohits are scattered everywhere", RED)]
    for i, (q, a, c) in enumerate(notes):
        y = 84 - i*20
        txt(d, 214, y, q, 7.2, colors.black, anchor="start", font="DVM")
        txt(d, 214, y-9, a, 7, c, anchor="start", font="DVB")
    return d

s = [Paragraph("SQL Day 16", title),
     Paragraph("Indexes in depth  ·  How a B-tree works  ·  Composite indexes and column order  ·  Covering indexes  ·  When an index is ignored  ·  Unique, partial and expression indexes  ·  The cost on writes", sub), Spacer(1, 8),
     box("<b>Today's goal:</b> understand indexes well enough to choose them yourself and explain the choice. The Day 15 trap (a function on a column skips the index) "
         "makes full sense once you see how an index is stored. Examples use an <b>orders</b> table; PostgreSQL first, with MySQL (InnoDB) notes. "
         "Tomorrow (Day 17) you'll prove these choices with EXPLAIN.", bg=LIGHT, bar=NAVY), Spacer(1, 6)]

s += [Paragraph("1. The table we'll index", h1n),
      code("CREATE TABLE orders (\n  id           BIGSERIAL PRIMARY KEY,         -- MySQL: BIGINT AUTO_INCREMENT\n  customer_id  TEXT        NOT NULL,\n  status       TEXT        NOT NULL,         -- 'pending', 'paid', 'shipped', 'cancelled'\n"
           "  amount_paise BIGINT      NOT NULL,\n  created_at   TIMESTAMPTZ NOT NULL,\n  email        TEXT\n);\n-- 10 million rows; most queries are “this customer's recent orders”"),
      Spacer(1, 4),
      box("<b>Without an index</b>, WHERE customer_id = 'C-42' reads all 10 million rows (a <b>sequential / full table scan</b>). "
          "<b>With an index</b> on customer_id, the database finds the matching rows in a handful of page reads.", bg=WARM, bar=ACC)]

s += [KeepTogether([Paragraph("2. How an index is stored: the B-tree", h1), frame(d_btree()),
       Paragraph("Figure 1: The index is a separate, sorted structure that points to rows. Both PostgreSQL and MySQL use B-trees by default.", cap)]), Spacer(1, 4),
      table([["An index helps with", "Example"],
             ["Equality", M("WHERE customer_id = 'C-42'")],
             ["Ranges", M("WHERE created_at >= '2026-12-01'")],
             ["Sorting and top-N", M("ORDER BY created_at DESC LIMIT 10")],
             ["Joins", M("JOIN customers c ON c.id = o.customer_id") + " (index the join column)"],
             ["Uniqueness", "A UNIQUE index rejects duplicates (emails, idempotency keys)"]],
            [44*mm, W-44*mm]), Spacer(1, 4),
      box("<b>The cost:</b> every INSERT, UPDATE of an indexed column and DELETE must also update every index, and each index takes disk and memory. "
          "A table with 10 indexes writes much more slowly. Index for the queries you actually run, not every column.", bg=REDL, bar=RED)]

s += [Paragraph("3. Composite indexes: column order is everything", h1),
      Paragraph("An index on <b>(customer_id, created_at)</b> is sorted by customer first, then by date within each customer, like a phone book sorted by last name, then first name.", body), Spacer(1, 3),
      frame(d_phone()), Paragraph("Figure 2: You can use a composite index from the left. Skipping the first column is like looking up a first name in a phone book.", cap), Spacer(1, 4),
      KeepTogether([table([["Query on orders", "Uses (customer_id, created_at)?"],
             [M("WHERE customer_id = 'C-42'"), "Yes (leftmost column)"],
             [M("WHERE customer_id = 'C-42' AND created_at >= '2026-12-01'"), "Yes, fully: jump to C-42, then to the date"],
             [M("WHERE customer_id = 'C-42' ORDER BY created_at DESC LIMIT 10"), "Yes, and no sort step: rows are already in order"],
             [M("WHERE created_at >= '2026-12-01'"), "<b>No</b> (or only by scanning the whole index): first column missing"],
             [M("WHERE customer_id IN ('C-1','C-2') AND created_at > ..."), "Yes: one jump per customer"]],
            [W*0.62, W*0.38])]), Spacer(1, 4),
      box("<b>How to order the columns:</b> (1) columns compared with <b>=</b> first, (2) then the one used for a <b>range or ORDER BY</b>. "
          "With (created_at, customer_id) instead, a range on created_at comes first, so the customer filter can't narrow the search: it checks every row in the date range. "
          "This is called the <b>leftmost prefix rule</b>.", bg=WARM, bar=ACC)]

s += [Paragraph("4. Covering indexes: never touch the table", h1),
      Paragraph("Normally the database finds the row in the index, then fetches the row from the table for the other columns. "
                "If the index already holds <b>every column the query needs</b>, it can answer from the index alone (an <b>index-only scan</b>), which is much faster.", body), Spacer(1, 3),
      code("-- the order-history page:\n--   SELECT created_at, status, amount_paise FROM orders\n--   WHERE customer_id = ? ORDER BY created_at DESC LIMIT 20\n\n"
           "-- PostgreSQL 11+: key columns + extra stored columns\nCREATE INDEX idx_orders_cust_created\n  ON orders (customer_id, created_at DESC) INCLUDE (status, amount_paise);\n\n"
           "-- MySQL: no INCLUDE; add them as trailing key columns\nCREATE INDEX idx_orders_cust_created\n  ON orders (customer_id, created_at, status, amount_paise);"), Spacer(1, 3),
      Paragraph("<b>MySQL (InnoDB) detail:</b> the table itself is stored as a B-tree ordered by the primary key (a <b>clustered index</b>), and every secondary index stores the primary key, "
                "so a lookup by a secondary index ends with a second lookup by id. That's also why a short primary key (BIGINT) keeps every index small.", small)]

s += [Paragraph("5. When the index is there but not used", h1),
      table([["Cause", "Example", "Fix"],
             ["A function on the column (Day 15)", M("WHERE DATE(created_at) = '2026-12-12'"), "Half-open range on the raw column, or an expression index"],
             ["Changing the case", M("WHERE LOWER(email) = 'a@b.com'"), "Expression index on LOWER(email), or store it lower-case"],
             ["Leading wildcard", M("WHERE email LIKE '%@gmail.com'"), "A B-tree can't help; use a trigram (pg_trgm) or full-text index, or store the domain separately"],
             ["Type mismatch", M("WHERE customer_id = 42") + " on a TEXT column", "Compare with the column's own type ('42')"],
             ["Skipping the first column", M("WHERE created_at > ...") + " with (customer_id, created_at)", "Different index, or put the range column in its own index"],
             ["OR across columns", M("WHERE customer_id = 'C-1' OR email = 'x'"), "Separate indexes (the planner may combine them) or UNION"],
             ["Too many matching rows", M("WHERE status = 'paid'") + " (90% of rows)", "Nothing to fix: a full scan really is faster; a partial index may help for rare values"],
             ["Stale statistics", "Planner thinks the table is tiny", "ANALYZE orders; (MySQL: ANALYZE TABLE orders;)"]],
            [36*mm, 66*mm, W-102*mm])]

s += [Paragraph("6. Other kinds of index worth knowing", h1),
      table([["Kind", "Example", "Use for"],
             ["Unique", M("CREATE UNIQUE INDEX ON users (email);"), "Enforcing “no duplicates”; idempotency keys (Kafka Day 12)"],
             ["Partial (PostgreSQL)", M("CREATE INDEX ON orders (created_at)<br/>WHERE status = 'pending';"), "Indexing only the rare rows you query (pending orders); tiny and fast"],
             ["Expression", M("CREATE INDEX ON users (LOWER(email));"), "Queries that always use the same function (PG; MySQL 8.0.13+ functional indexes)"],
             ["GIN (PostgreSQL)", M("CREATE INDEX ON events USING GIN (payload);"), "JSONB keys, arrays, full-text search"],
             ["Hash", M("USING HASH (token)"), "Only = lookups; B-tree is usually just as good, so rarely needed"]],
            [32*mm, 72*mm, W-104*mm]), Spacer(1, 4),
      Paragraph("<b>Real-world note:</b> on a big, busy PostgreSQL table use <b>CREATE INDEX CONCURRENTLY</b> so the table isn't locked against writes while the index builds.", small)]

s += [KeepTogether([Paragraph("7. Practice: pick the indexes", h1n),
      Paragraph("These are the queries the Order service runs. Decide which indexes you'd create before looking at the answer.", body), Spacer(1, 3),
      table([["#", "Query", "How often"],
             ["1", M("WHERE customer_id = ? ORDER BY created_at DESC LIMIT 20"), "Every page view"],
             ["2", M("WHERE status = 'pending' AND created_at < NOW() - INTERVAL '30 minutes'"), "A job every minute"],
             ["3", M("WHERE LOWER(email) = ?"), "Login / support search"],
             ["4", M("WHERE id = ?"), "Constantly"],
             ["5", M("GROUP BY DATE_TRUNC('day', created_at)") + " for the last 7 days", "Daily report"]],
            [8*mm, W-48*mm, 40*mm])])]
s += [KeepTogether([Paragraph("<b>Answer</b>", h3),
      table([["#", "Index", "Why"],
             ["1", M("(customer_id, created_at DESC)") + ", optionally INCLUDE (status, amount_paise)", "Equality then order; no sort step; covering avoids table reads"],
             ["2", M("(created_at) WHERE status = 'pending'") + " (partial)", "Pending orders are rare; the index only holds them"],
             ["3", M("(LOWER(email))") + " (expression index)", "Matches the function used in the query"],
             ["4", "None: the primary key is already indexed", "Don't add duplicate indexes"],
             ["5", M("(created_at)") + ", queried with a range: created_at >= NOW() - INTERVAL '7 days'", "The range uses the index; DATE_TRUNC is only in SELECT/GROUP BY, which is fine"]],
            [8*mm, 78*mm, W-86*mm]), Spacer(1, 3),
      Paragraph("Notice #5: a function in GROUP BY is fine; it's a function on the column in <b>WHERE</b> that stops the index from being used.", small)])]

Q = [("What is an index and how does it speed up a query?",
      "A separate data structure, usually a B-tree, that keeps a column's values sorted with pointers to the rows. The database walks a few levels of the tree to find matching rows instead of scanning the whole table. It helps equality, ranges, ORDER BY and joins, at the cost of slower writes and extra storage.",
      "Very common", "“Why not index every column?” (Every write must update every index; more memory and disk; the planner still picks only one or two.)"),
     ("Explain the leftmost prefix rule for composite indexes.",
      "A composite index on (a, b, c) is sorted by a, then b, then c, so it can be used for filters on a, on a and b, or on a, b and c, but not on b or c alone. Put equality columns first and the range or ORDER BY column after them.",
      "Very common", "“Which order for WHERE customer_id = ? AND created_at > ?” ((customer_id, created_at).)"),
     ("What is a covering index?",
      "An index that contains every column a query needs, so the database answers from the index alone (an index-only scan) without reading the table. In PostgreSQL use INCLUDE for the extra columns; in MySQL add them to the key.",
      "Common", None),
     ("Why might the database not use an index you created?",
      "A function or cast on the column, a leading-wildcard LIKE, a type mismatch, the first column of a composite index missing, OR across different columns, too many matching rows (a scan is cheaper), or stale statistics. Check with EXPLAIN.",
      "Very common", None),
     ("Clustered vs non-clustered index?",
      "A clustered index decides how the table's rows are physically stored; there's only one (in MySQL InnoDB it's the primary key). A non-clustered (secondary) index is a separate structure pointing to rows; in InnoDB it points via the primary key. PostgreSQL tables are heaps: all indexes are secondary.",
      "Common", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("8. Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

quiz = [("Index on (a, b). Does WHERE b = 5 use it?", "Not as a normal lookup: a is missing."),
        ("WHERE customer_id = ? AND created_at > ?: which order?", "(customer_id, created_at)."),
        ("What makes an index “covering”?", "It holds every column the query needs."),
        ("Why is WHERE DATE(created_at) = ... slow?", "The function hides the column from the index."),
        ("What do indexes cost?", "Slower writes, more disk and memory."),
        ("Only 1% of orders are pending. Best index?", "A partial index WHERE status = 'pending'.")]
s += [KeepTogether([Paragraph("9. Self-check quiz", h1n), Paragraph("Cover the answers and test yourself.", small), Spacer(1, 3),
                    table([["Question", "Answer (cover this column first)"]]+[[a, b] for a, b in quiz], [W*0.58, W*0.42])])]

s += [KeepTogether([Paragraph("10. Recap", h1n),
    table([["Remember", "In one line"],
           ["B-tree", "Sorted keys, few levels: equality, ranges, ORDER BY, joins"],
           ["Composite", "Leftmost prefix; = columns first, then range / ORDER BY"],
           ["Covering", "All needed columns in the index → index-only scan (PG: INCLUDE)"],
           ["Ignored when", "Function on column, leading %, type mismatch, missing first column, low selectivity"],
           ["Special kinds", "Unique, partial, expression, GIN (JSONB / text)"],
           ["InnoDB", "Table clustered by the PK; secondary indexes carry the PK"],
           ["Cost", "Every index slows writes; index for real queries only"]], [36*mm, W-36*mm]), Spacer(1, 8),
    box("<b>Next warm-up recall:</b> explain the phone-book picture (Figure 2) and the leftmost prefix rule, from memory.<br/>"
        "<b>Next in SQL (Day 17):</b> EXPLAIN and query tuning: reading a plan, seq scan vs index scan, fixing a slow query.", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "SQL_Day16_Indexes_in_Depth.pdf")
build(out, "SQL Day 16 · Indexes in Depth", s)
print(preview(out, "/tmp/s16"))
