from common import *  # run from the tools/ folder
import os

def d_tree():
    d = Drawing(DW, 150)
    txt(d, DW/2, 140, "A plan is a tree. Read it from the inside out (bottom up).", 8, NAVY, font="DVB")
    dbox(d, DW/2-80, 92, 160, 32, "3. Limit\nkeep the first 20", PURPL, PURP, fs=7.6, tc=PURP)
    dbox(d, DW/2-80, 50, 160, 32, "2. Sort\nby created_at DESC", WARM, ACC, fs=7.6, tc=ACC)
    dbox(d, DW/2-80, 8, 160, 32, "1. Seq Scan on orders\nread every row, keep C-42's", REDL, RED, fs=7.6, tc=RED)
    arrow(d, DW/2, 40, DW/2, 50, GREY, w=1.1, head=4)
    arrow(d, DW/2, 82, DW/2, 92, GREY, w=1.1, head=4)
    txt(d, DW/2+100, 24, "runs first", 7.2, RED, anchor="start", font="DVB")
    txt(d, DW/2+100, 106, "runs last, gives the result", 7.2, PURP, anchor="start", font="DVB")
    txt(d, DW/2-100, 66, "each step passes its rows up", 7, GREY, anchor="end")
    return d

s = [Paragraph("SQL Day 17", title),
     Paragraph("EXPLAIN and query tuning  ·  How to read a query plan  ·  Scan types  ·  Join types  ·  Fixing a slow query step by step  ·  MySQL EXPLAIN", sub), Spacer(1, 8),
     box("<b>Today's goal:</b> yesterday you learned how to choose indexes. Today you learn how to <b>check</b> them. "
         "EXPLAIN shows the database's plan for a query: which index it uses, and where the time goes. "
         "Examples are in PostgreSQL, with a short MySQL section at the end.", bg=LIGHT, bar=NAVY), Spacer(1, 6)]

s += [Paragraph("1. EXPLAIN vs EXPLAIN ANALYZE", h1n),
      table([["Command", "What it does", "Runs the query?"],
             [M("EXPLAIN SELECT ..."), "Shows the plan and the database's <b>guesses</b> (estimated rows and cost)", "No"],
             [M("EXPLAIN ANALYZE SELECT ..."), "Runs the query and shows the plan with the <b>real</b> time and row counts", "<b>Yes</b>"],
             [M("EXPLAIN (ANALYZE, BUFFERS) ..."), "Same, plus how many pages came from memory vs disk", "<b>Yes</b>"]],
            [56*mm, W-86*mm, 30*mm]), Spacer(1, 4),
      box("<b>Careful:</b> EXPLAIN ANALYZE really runs the query. For UPDATE or DELETE, wrap it so nothing changes:<br/>"
          + M("BEGIN; EXPLAIN ANALYZE DELETE FROM orders WHERE ...; ROLLBACK;"), bg=REDL, bar=RED)]

s += [Paragraph("2. Reading a plan", h1),
      Paragraph("The query: the last 20 orders of one customer. There is <b>no index</b> on customer_id yet.", body), Spacer(1, 3),
      code("EXPLAIN ANALYZE\nSELECT id, status, amount_paise, created_at\nFROM orders\nWHERE customer_id = 'C-42'\nORDER BY created_at DESC\nLIMIT 20;"), Spacer(1, 3),
      code("Limit  (cost=209510..209513 rows=20) (actual time=842.1..845.6 rows=20 loops=1)\n"
           "  ->  Sort  (cost=209510..209511 rows=95) (actual time=842.0..842.1 rows=20 loops=1)\n"
           "      Sort Key: created_at DESC\n      Sort Method: top-N heapsort  Memory: 27kB\n"
           "      ->  Seq Scan on orders  (cost=0..209507 rows=95)\n                              (actual time=0.4..841.7 rows=103 loops=1)\n"
           "          Filter: (customer_id = 'C-42')\n          Rows Removed by Filter: 9999897\n"
           "Planning Time: 0.2 ms\nExecution Time: 845.7 ms"), Spacer(1, 2),
      Paragraph("<i>Example output. Your numbers will be different.</i>", small), Spacer(1, 4),
      KeepTogether([frame(d_tree()), Paragraph("Figure 1: The same plan drawn as a tree. The most indented line runs first.", cap)]), Spacer(1, 4),
      table([["Part", "Meaning"],
             [M("Seq Scan on orders"), "Read the whole table, row by row (“seq” = sequential)"],
             [M("cost=0..209507"), "The planner's own effort score: before the first row .. for all rows. Not milliseconds. Only useful to compare plans"],
             [M("rows=95"), "How many rows the planner <b>guessed</b>"],
             [M("actual time=0.4..841.7"), "Real milliseconds: first row .. last row"],
             [M("rows=103 (actual)"), "How many rows really came out. Close to the guess of 95: good"],
             [M("loops=1"), "How many times this step ran. Multiply time × loops for the real total"],
             [M("Rows Removed by Filter: 9999897"), "<b>The problem:</b> it read 10 million rows to keep 103"],
             [M("Execution Time: 845.7 ms"), "Total time for the query"]],
            [58*mm, W-58*mm])]

s += [Paragraph("3. Fixing it", h1),
      Paragraph("Add the index from Day 16 (customer first, then date), then run the same EXPLAIN ANALYZE again:", body), Spacer(1, 3),
      code("CREATE INDEX idx_orders_cust_created ON orders (customer_id, created_at DESC);\nANALYZE orders;      -- refresh the planner's statistics"), Spacer(1, 3),
      code("Limit  (cost=0.43..79.6 rows=20) (actual time=0.03..0.09 rows=20 loops=1)\n"
           "  ->  Index Scan using idx_orders_cust_created on orders  (cost=0.43..376.2 rows=95)\n"
           "                                      (actual time=0.03..0.08 rows=20 loops=1)\n"
           "      Index Cond: (customer_id = 'C-42')\nPlanning Time: 0.3 ms\nExecution Time: 0.1 ms"), Spacer(1, 3),
      table([["", "Before", "After"],
             ["How it finds rows", "Seq Scan: reads every row", "Index Scan: jumps straight to C-42"],
             ["Sort step", "Yes, sorts 103 rows", "Gone: the index is already in date order"],
             ["Rows read", "10 million", "20 (it stops at the LIMIT)"],
             ["Time", "845.7 ms", "0.1 ms"]],
            [36*mm, (W-36*mm)/2, (W-36*mm)/2]), Spacer(1, 4),
      box("<b>The habit to build:</b> run EXPLAIN ANALYZE, find the slowest step, change one thing, run it again. "
          "Always compare before and after. Don't guess.", bg=GREENL, bar=GREEN)]

s += [Paragraph("4. Scan types: how a table is read", h1),
      table([["Scan", "What it does", "Good or bad?"],
             [M("Seq Scan"), "Reads every row of the table", "Fine for small tables or when most rows match. Bad on a big table when few rows match"],
             [M("Index Scan"), "Walks the index, then fetches each matching row from the table", "Good when few rows match"],
             [M("Index Only Scan"), "Gets everything from the index; never touches the table", "Best. This is the covering index from Day 16"],
             [M("Bitmap Index Scan +<br/>Bitmap Heap Scan"), "Collects matching row locations from the index first, then reads those table pages in order", "Good for a medium number of matches, or for combining two indexes (OR)"]],
            [40*mm, 66*mm, W-106*mm])]

s += [KeepTogether([Paragraph("5. Join types: how two tables are combined", h1n),
      table([["Join", "How it works (simply)", "Fast when"],
             [M("Nested Loop"), "For each row on the left, look up matches on the right", "The left side is small and the right side has an index on the join column"],
             [M("Hash Join"), "Build a lookup table (hash) from the smaller side, then scan the bigger side once", "Both sides are big and there's no useful index. Very common"],
             [M("Merge Join"), "Sort both sides by the join key, then walk them together", "Both sides are already sorted (for example, by an index)"]],
            [30*mm, 76*mm, W-106*mm])]), Spacer(1, 4),
      Paragraph("A <b>Nested Loop</b> with a big <b>loops=</b> number and no index on the inner table is a classic slow plan: it scans the inner table once for every outer row. "
                "Fix: add an index on the join column.", small)]

s += [Paragraph("6. Red flags to look for", h1),
      table([["You see", "It usually means", "Try"],
             ["Seq Scan on a big table + large “Rows Removed by Filter”", "No usable index for the WHERE", "Add an index; check for a function on the column (Day 15/16)"],
             ["Estimated rows far from actual rows (100 vs 1,000,000)", "The planner's statistics are old, so it picks a bad plan", "Run ANALYZE on the table"],
             ["Sort Method: external merge  Disk: …", "The sort didn't fit in memory and used disk", "An index in the right order, or more work_mem for this query"],
             ["Nested Loop with a big loops= count", "Inner side scanned many times", "Index on the join column"],
             ["Index Scan, but still slow, with many rows", "Too many rows fetched one by one from the table", "A covering index (Index Only Scan), or fewer columns"]],
            [58*mm, 56*mm, W-114*mm])]

s += [Paragraph("7. Common query fixes (no index needed)", h1),
      table([["Slow pattern", "Better"],
             [M("SELECT *"), "Select only the columns you need (smaller rows, and index-only scans become possible)"],
             [M("WHERE DATE(created_at) = '2026-12-15'"), "A range on the raw column: " + M("created_at >= '2026-12-15' AND created_at &lt; '2026-12-16'")],
             [M("OFFSET 100000 LIMIT 20") + " for page 5,001", "Keyset pagination: " + M("WHERE created_at &lt; :last_seen ORDER BY created_at DESC LIMIT 20") + ". OFFSET still reads and throws away 100,000 rows"],
             ["The N+1 problem: 1 query for orders, then 1 query per order for its items", "One query with a JOIN, or WHERE order_id IN (...). In ORMs: fetch join / select_related"],
             [M("WHERE status != 'paid'")+" on a big table", "Rarely uses an index. Ask for the values you want: " + M("status IN ('pending','failed')")]],
            [62*mm, W-62*mm])]

s += [KeepTogether([Paragraph("8. MySQL: the same idea, different output", h1n),
      Paragraph("MySQL's EXPLAIN gives one row per table. The columns to look at:", body), Spacer(1, 3),
      table([["Column", "Good", "Bad"],
             [M("type"), "const, eq_ref, ref, range", "<b>ALL</b> (full table scan), index (reads the whole index)"],
             [M("key"), "The name of the index it chose", "NULL (no index used)"],
             [M("rows"), "Small: a guess of rows to read", "Millions"],
             [M("Extra"), "Using index (covering)", "Using filesort (extra sort), Using temporary (temp table)"]],
            [24*mm, (W-24*mm)/2, (W-24*mm)/2]), Spacer(1, 3),
      Paragraph("MySQL 8.0.18+ also has <b>EXPLAIN ANALYZE</b> (it runs the query and shows real times, as a tree), and <b>EXPLAIN FORMAT=TREE</b> for a PostgreSQL-like view.", small)])]

s += [KeepTogether([Paragraph("9. Practice: what's wrong with this plan?", h1n),
      code("EXPLAIN ANALYZE\nSELECT * FROM orders WHERE LOWER(email) = 'akanksha@example.com';\n\n"
           "Seq Scan on orders  (cost=0..234507 rows=50000) (actual time=3.1..1204.5 rows=1 loops=1)\n"
           "  Filter: (lower(email) = 'akanksha@example.com')\n  Rows Removed by Filter: 9999999\nExecution Time: 1204.6 ms"), Spacer(1, 3),
      Paragraph("There <b>is</b> an index on (email). Why isn't it used, and what are two ways to fix it? Also: the planner guessed 50,000 rows but got 1. Does that matter here?", body)])]
s += [KeepTogether([Paragraph("<b>Answer</b>", h3),
      box("The index is on <b>email</b>, but the query filters on <b>LOWER(email)</b>, a different value, so the index can't be used (the Day 15/16 trap). "
          "<b>Fix 1:</b> an expression index: " + M("CREATE INDEX ON orders (LOWER(email));") + " "
          "<b>Fix 2:</b> always save emails in lower case and query " + M("WHERE email = ?") + " with a lower-case value. "
          "<b>The bad guess:</b> 50,000 vs 1 is a big miss, but here it doesn't change much: with no usable index, a Seq Scan is the only choice. After the fix, run ANALYZE so the guess improves. "
          "Also, select only the columns you need instead of SELECT *.", bg=GREENL, bar=GREEN)])]

Q = [("How do you find out why a query is slow?",
      "Run EXPLAIN ANALYZE on it. Find the step with the most time, and check whether it's a Seq Scan on a big table, a sort that spills to disk, a nested loop that runs many times, or a big gap between estimated and actual rows. Fix one thing (an index, a rewrite, ANALYZE), then run it again and compare.",
      "Very common", "“And in production?” (Turn on slow query logging, e.g. log_min_duration_statement in PostgreSQL or the slow query log in MySQL, or use pg_stat_statements, to find the worst queries first.)"),
     ("EXPLAIN vs EXPLAIN ANALYZE?",
      "EXPLAIN only shows the plan with estimates; it doesn't run the query. EXPLAIN ANALYZE runs the query and adds real times and row counts. Be careful with UPDATE or DELETE: wrap them in BEGIN ... ROLLBACK.",
      "Common", None),
     ("Seq Scan vs Index Scan: is a Seq Scan always bad?",
      "No. For a small table, or when a large part of the table matches, reading it straight through is faster than jumping around through an index. It's a problem when the table is big and only a few rows match.",
      "Common", None),
     ("What's the difference between Nested Loop, Hash Join and Merge Join?",
      "Nested Loop looks up matches for each outer row (great with a small outer side and an index). Hash Join builds a hash table from the smaller side and scans the other once (good for big, unindexed joins). Merge Join walks two sorted inputs together.",
      "Good to know", None),
     ("Why is OFFSET pagination slow on deep pages?",
      "OFFSET 100000 still reads and throws away 100,000 rows before returning 20. Keyset pagination (WHERE created_at < last value seen, with an index) jumps straight to the right place, so every page is equally fast.",
      "Common", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("10. Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

quiz = [("Does EXPLAIN (without ANALYZE) run the query?", "No. EXPLAIN ANALYZE does."),
        ("Is cost= in milliseconds?", "No. It's a relative score."),
        ("Which plan line runs first?", "The most indented one."),
        ("Estimated rows 10, actual 1,000,000. First step?", "Run ANALYZE on the table."),
        ("What does Index Only Scan mean?", "Answered from the index alone (covering)."),
        ("MySQL EXPLAIN type = ALL means?", "A full table scan.")]
s += [KeepTogether([Paragraph("11. Self-check quiz", h1n), Paragraph("Cover the answers and test yourself.", small), Spacer(1, 3),
                    table([["Question", "Answer (cover this column first)"]]+[[a, b] for a, b in quiz], [W*0.58, W*0.42])])]

s += [KeepTogether([Paragraph("12. Recap", h1n),
    table([["Remember", "In one line"],
           ["EXPLAIN", "Shows the plan (guesses). ANALYZE runs it (real numbers)"],
           ["Read it", "Inside out; look for the step with the most time"],
           ["Red flags", "Big Seq Scan, rows removed by filter, sort on disk, many loops, bad estimates"],
           ["Scans", "Seq → Index → Index Only (best); Bitmap in between"],
           ["Joins", "Nested Loop (small + index), Hash (big), Merge (sorted)"],
           ["Fixes", "Index, no function on the column, fewer columns, keyset paging, no N+1, ANALYZE"],
           ["MySQL", "type, key, rows, Extra (Using filesort / Using index)"]], [32*mm, W-32*mm]), Spacer(1, 8),
    box("<b>Next warm-up recall:</b> explain the before and after plans in section 3 in your own words.<br/>"
        "<b>Next in SQL (Day 18):</b> transactions and isolation levels.", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "SQL_Day17_EXPLAIN_and_Query_Tuning.pdf")
build(out, "SQL Day 17 · EXPLAIN and Query Tuning", s)
print(preview(out, "/tmp/s17"))
