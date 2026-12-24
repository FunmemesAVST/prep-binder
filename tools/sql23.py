from story import *  # run from the tools/ folder (story imports common)
import os

def d_ranks():
    d = Drawing(DW, 128)
    hdr = ["salary", "ROW_NUMBER", "RANK", "DENSE_RANK"]
    rows = [["900", "1", "1", "1"], ["800", "2", "2", "2"], ["800", "3", "2", "2"], ["700", "4", "4", "3"], ["600", "5", "5", "4"]]
    cw = DW/4 - 6
    for j, h in enumerate(hdr):
        dbox(d, j*(cw+8), 104, cw, 20, h, BLUEL, NAVY, fs=7.4, tc=NAVY)
    for i, r in enumerate(rows):
        y = 82 - i*18
        for j, v in enumerate(r):
            hot = (i == 3 and j in (2, 3))
            f, c = (WARM, ACC) if hot else ("#ffffff", LINE)
            dbox(d, j*(cw+8), y, cw, 15, v, f, c, fs=7.2, tc=(ACC if hot else NAVY), bold=hot)
    return d

s = [Paragraph("SQL Day 23", title),
     Paragraph("Hard query patterns I  ·  Nth highest value  ·  Top-N per group  ·  ROW_NUMBER vs RANK vs DENSE_RANK  ·  LeetCode 177 and 185", sub), Spacer(1, 8),
     box("<b>Today's goal:</b> two patterns that show up again and again in SQL rounds: “find the Nth highest value” and “find the top N in each group”. "
         "Learn one window-function template for each and you can solve most variations. Day 12 introduced window functions; today we use them on hard problems.", bg=LIGHT, bar=NAVY), Spacer(1, 6)]

s += [KeepTogether([Paragraph("1. The tool: three ranking functions", h1n),
      Paragraph("All three number rows in order. They differ only in how they treat <b>ties</b> (two people with the same salary):", body), Spacer(1, 4),
      frame(d_ranks()), Paragraph("Figure 1: salaries sorted high to low. Look at 700: RANK says 4 (it skips 3 because of the tie), DENSE_RANK says 3 (no gaps).", cap), Spacer(1, 4),
      table([["Function", "Ties", "Use it when"],
             [M("ROW_NUMBER()"), "Always unique: ties get different numbers", "You need exactly N rows, or to remove duplicates"],
             [M("RANK()"), "Ties share a number, then it <b>skips</b>", "Competition-style ranking (1, 2, 2, 4)"],
             [M("DENSE_RANK()"), "Ties share a number, <b>no gaps</b>", "“Nth highest <b>distinct</b> value”, “top 3 salaries”"]],
            [32*mm, (W-32*mm)*0.5, (W-32*mm)*0.5])]), Spacer(1, 8)]

s += [KeepTogether([Paragraph("2. Pattern 1: the Nth highest value", h1n),
      Paragraph("<b>LeetCode 177 Nth Highest Salary:</b> return the Nth highest <b>distinct</b> salary from <font name='DVM' size='8.6'>Employee(id, salary)</font>, or NULL if there isn't one.", body), Spacer(1, 4),
      Paragraph("<b>Way A: DENSE_RANK</b> (the template to remember)", h3),
      code("SELECT MAX(salary) AS nth_salary          -- MAX turns \"no row\" into NULL\nFROM (\n    SELECT salary,\n           DENSE_RANK() OVER (ORDER BY salary DESC) AS rnk\n    FROM Employee\n) t\nWHERE rnk = N;"),
      Spacer(1, 4),
      Paragraph("<b>Way B: DISTINCT + LIMIT/OFFSET</b> (short, MySQL/PostgreSQL)", h3),
      code("SELECT (\n    SELECT DISTINCT salary\n    FROM Employee\n    ORDER BY salary DESC\n    LIMIT 1 OFFSET N - 1          -- skip N-1 rows, take 1\n) AS nth_salary;                  -- outer SELECT gives NULL if empty"),
      Spacer(1, 3),
      Paragraph("In a MySQL function, OFFSET can't be an expression, so LeetCode solutions write <font name='DVM' size='8.6'>SET N = N - 1;</font> first, then <font name='DVM' size='8.6'>OFFSET N</font>.", small)]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>Way C: no window functions</b> (old-school, good to explain)", h3),
      code("SELECT DISTINCT e1.salary\nFROM Employee e1\nWHERE N - 1 = (\n    SELECT COUNT(DISTINCT e2.salary)\n    FROM Employee e2\n    WHERE e2.salary > e1.salary     -- how many distinct salaries are higher?\n);"),
      Spacer(1, 3),
      Paragraph("“The Nth highest salary has exactly N−1 distinct salaries above it.” Correct, but it is a correlated subquery, so it is slow on big tables (O(n²)). Mention it, then prefer Way A.", small), Spacer(1, 4),
      table([["Trap", "Why it matters"],
             ["Using ROW_NUMBER", "Salaries 900, 800, 800: ROW_NUMBER gives the 3rd row = 800, but the 3rd <b>distinct</b> salary doesn't exist. Use DENSE_RANK."],
             ["Forgetting NULL", "If N is bigger than the number of salaries, return NULL, not an empty result. Wrap in MAX() or an outer SELECT."],
             ["Forgetting DISTINCT", "With LIMIT/OFFSET, duplicates shift the offset and give the wrong answer."]],
            [36*mm, W-36*mm])]), Spacer(1, 8)]

s += [KeepTogether([Paragraph("3. Pattern 2: top N per group", h1n),
      Paragraph("<b>LeetCode 185 Department Top Three Salaries:</b> <font name='DVM' size='8.6'>Employee(id, name, salary, departmentId)</font>, "
                "<font name='DVM' size='8.6'>Department(id, name)</font>. Return every employee whose salary is in the <b>top three distinct salaries</b> of their department.", body), Spacer(1, 4),
      Paragraph("<b>The template:</b> rank inside each group with <b>PARTITION BY</b>, then filter on the rank in an outer query.", h3),
      code("SELECT d.name AS Department,\n       t.name AS Employee,\n       t.salary AS Salary\nFROM (\n    SELECT e.*,\n           DENSE_RANK() OVER (\n               PARTITION BY departmentId      -- restart numbering per department\n               ORDER BY salary DESC\n           ) AS rnk\n    FROM Employee e\n) t\nJOIN Department d ON d.id = t.departmentId\nWHERE t.rnk <= 3;"),
      Spacer(1, 4),
      table([["Part", "What it does"],
             [M("PARTITION BY departmentId"), "Splits rows into one group per department; ranking restarts at 1 in each"],
             [M("ORDER BY salary DESC"), "Highest salary gets rank 1"],
             [M("DENSE_RANK"), "“Top three distinct salaries”: two people tied at 2nd both count, and 3rd is still included"],
             [M("WHERE rnk <= 3"), "Must be in an outer query: you can't use a window function in WHERE directly"]],
            [46*mm, W-46*mm])]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>Without window functions</b> (the classic LeetCode solution)", h3),
      code("SELECT d.name AS Department, e1.name AS Employee, e1.salary AS Salary\nFROM Employee e1\nJOIN Department d ON d.id = e1.departmentId\nWHERE 3 > (\n    SELECT COUNT(DISTINCT e2.salary)\n    FROM Employee e2\n    WHERE e2.departmentId = e1.departmentId\n      AND e2.salary > e1.salary          -- fewer than 3 higher salaries in my dept\n);"),
      Spacer(1, 3),
      Paragraph("Same idea as Way C above, applied per department. Good to know, but the window version is easier to read and faster.", small)]), Spacer(1, 8)]

s += [KeepTogether([Paragraph("4. One template, many questions", h1n),
      Paragraph("Change the partition, the order, the ranking function or the filter, and the same shape answers many interview questions:", body), Spacer(1, 3),
      table([["Question", "PARTITION BY", "ORDER BY", "Function, filter"],
             ["2nd highest salary overall", "-", "salary DESC", "DENSE_RANK, = 2"],
             ["Top 3 products by revenue per category", "category_id", "revenue DESC", "DENSE_RANK or ROW_NUMBER, <= 3"],
             ["Latest order per customer", "customer_id", "order_date DESC", "ROW_NUMBER, = 1"],
             ["First login of each user", "user_id", "login_time ASC", "ROW_NUMBER, = 1"],
             ["Remove duplicate rows, keep newest", "email", "created_at DESC", "ROW_NUMBER, > 1 → delete"],
             ["Highest-paid employee per dept (ties allowed)", "dept_id", "salary DESC", "RANK, = 1"]],
            [W*0.38, W*0.18, W*0.2, W*0.24]), Spacer(1, 4),
      box("<b>How to choose the function:</b> “exactly one row per group” → ROW_NUMBER. “Ties should all appear” → RANK or DENSE_RANK. "
          "“Nth distinct value” or “top N distinct values” → DENSE_RANK. <b>Say this choice out loud in the interview</b>: it shows you thought about ties.", bg=TEALL, bar=TEAL)]), Spacer(1, 8)]

s += [KeepTogether([Paragraph("5. Practice", h1n),
      box("<b>a)</b> Redo LeetCode 177 and 185 on LeetCode without looking at these notes.<br/>"
          "<b>b)</b> <font name='DVM' size='8.6'>Orders(order_id, customer_id, amount, order_date)</font>: for each customer, return their <b>two biggest orders</b>. If two orders tie, keep both.<br/>"
          "<b>c)</b> Same table: return each customer's <b>most recent</b> order only (exactly one row per customer).<br/>Try for 10 minutes before reading the answer on the next page.", bg=PURPL, bar=PURP)]),
      PageBreak(),
      Paragraph("Answer", h1n),
      code("-- b) two biggest orders per customer, keep ties  →  DENSE_RANK (or RANK)\nSELECT order_id, customer_id, amount\nFROM (\n    SELECT o.*,\n           DENSE_RANK() OVER (PARTITION BY customer_id ORDER BY amount DESC) AS rnk\n    FROM Orders o\n) t\nWHERE rnk <= 2;\n\n"
           "-- c) exactly one latest order per customer  →  ROW_NUMBER\nSELECT order_id, customer_id, amount, order_date\nFROM (\n    SELECT o.*,\n           ROW_NUMBER() OVER (PARTITION BY customer_id\n                              ORDER BY order_date DESC, order_id DESC) AS rn\n    FROM Orders o\n) t\nWHERE rn = 1;"), Spacer(1, 4),
      Paragraph("In (c), the extra <font name='DVM' size='8.6'>order_id DESC</font> breaks ties when two orders have the same date, so the result is always the same. "
                "In (b), RANK vs DENSE_RANK matters only with ties: amounts 500, 500, 300 → DENSE_RANK keeps all three (ranks 1, 1, 2); RANK keeps the two 500s (1, 1, 3).", small), Spacer(1, 8)]

Q = [("How do you find the 2nd (or Nth) highest salary?",
      "Use DENSE_RANK() OVER (ORDER BY salary DESC) in a subquery and filter rnk = N, wrapping in MAX() so it returns NULL if there's no such salary. Alternatives: SELECT DISTINCT … ORDER BY salary DESC LIMIT 1 OFFSET N-1, or a correlated subquery counting distinct higher salaries.",
      "Very common", "“What if two employees have the same salary?” (That's why DENSE_RANK or DISTINCT: we want the Nth distinct value.)"),
     ("ROW_NUMBER vs RANK vs DENSE_RANK?",
      "ROW_NUMBER gives every row a unique number even on ties. RANK gives ties the same number and skips the next ones (1, 2, 2, 4). DENSE_RANK gives ties the same number without gaps (1, 2, 2, 3).",
      "Very common", None),
     ("How do you get the top N rows per group?",
      "Rank inside each group with a window function using PARTITION BY the group column and ORDER BY the value, then filter rank <= N in an outer query or CTE.",
      "Very common", None),
     ("Why can't you put the window function in WHERE?",
      "WHERE is evaluated before window functions are calculated (window functions run in the SELECT step). So compute the rank in a subquery or CTE, then filter on it outside.",
      "Common", None),
     ("How would you delete duplicate rows but keep one?",
      "Number the rows in each duplicate group with ROW_NUMBER() OVER (PARTITION BY the duplicate columns ORDER BY id), then delete rows where the number is greater than 1.",
      "Common", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

s += [KeepTogether([Paragraph("Recap", h1n),
    table([["Pattern", "Template"],
           ["Nth highest", "DENSE_RANK() OVER (ORDER BY x DESC) → WHERE rnk = N → wrap in MAX() for NULL"],
           ["Top N per group", "DENSE_RANK() OVER (PARTITION BY g ORDER BY x DESC) → WHERE rnk <= N"],
           ["One row per group", "ROW_NUMBER() OVER (PARTITION BY g ORDER BY x DESC, id) → WHERE rn = 1"],
           ["Ties", "ROW_NUMBER = unique · RANK = gaps · DENSE_RANK = no gaps"],
           ["No window functions", "Correlated subquery: count distinct values higher than mine"]],
          [36*mm, W-36*mm]), Spacer(1, 8),
    box("<b>Next: SQL Day 24</b>: SQL vs NoSQL and sharding basics (when to pick which, and how data is split across servers).", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "SQL_Day23_Hard_Patterns_Nth_Highest_Top_N.pdf")
build(out, "SQL Day 23 · Hard Patterns I: Nth Highest and Top-N per Group", s)
print(preview(out, "/tmp/s23"))
