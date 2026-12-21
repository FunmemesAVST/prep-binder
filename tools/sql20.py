from common import *  # run from the tools/ folder
import os

def d_steps():
    d = Drawing(DW, 64)
    items = [("1. Read", "inputs and output"), ("2. Shape", "draw the result rows"), ("3. Pick tools", "join? group? window?"), ("4. Build", "one step at a time"), ("5. Check", "ties, NULLs, empty")]
    w = (DW-4*10)/5
    for i, (a, b) in enumerate(items):
        x = i*(w+10)
        dbox(d, x, 14, w, 40, a + "\n" + b, BLUEL if i % 2 == 0 else PURPL, NAVY if i % 2 == 0 else PURP, fs=7.2, tc=NAVY if i % 2 == 0 else PURP)
        if i < 4: arrow(d, x+w, 34, x+w+10, 34, GREY, w=0.9, head=4)
    txt(d, DW/2, 3, "Say each step out loud in an interview. The interviewer cares about how you think, not only the final query.", 6.9, GREY)
    return d

def problem(num, name, level, story, tables, output, uses, hints, traps):
    out = [KeepTogether([Paragraph(f"Problem {num}: LeetCode {name}", h1), Paragraph(f"<b>Level:</b> {level} · <b>Uses:</b> {uses}", small), Spacer(1, 3),
           box(story, bg=LIGHT, bar=NAVY), Spacer(1, 4)] + tables + [Spacer(1, 3), Paragraph("<b>Expected output (shape):</b> " + output, body)]), Spacer(1, 4)]
    out.append(KeepTogether([Paragraph("<b>Hints</b> (read one at a time, only when stuck)", h3),
                            table([["#", "Hint"]] + [[str(i), h] for i, h in enumerate(hints, 1)], [10*mm, W-10*mm])]))
    out.append(Spacer(1, 4))
    out.append(KeepTogether([Paragraph("<b>Traps to check before you submit</b>", h3),
                            table([["Trap", "Why it matters"]] + traps, [58*mm, W-58*mm])]))
    out.append(Spacer(1, 8))
    return out

s = [Paragraph("SQL Day 20", title),
     Paragraph("Mixed interview practice  ·  A 5-step way to solve any SQL question  ·  3 LeetCode problems with hints  ·  Joins, window functions, CTEs, dates and conditional counts", sub), Spacer(1, 8),
     box("<b>Today's goal:</b> no new concept. You solve three interview-style problems that mix what you learned in Days 1–19, the way you would in a live round. "
         "Each problem has <b>hints, not the solution</b>. Try for 10–12 minutes before opening a hint. Write in PostgreSQL; MySQL differences are noted.", bg=LIGHT, bar=NAVY), Spacer(1, 6),
     Paragraph("A 5-step way to solve any SQL question", h1n), frame(d_steps()), Spacer(1, 4),
     table([["Question to ask yourself", "It points to"],
            ["Do I need data from two tables?", "A JOIN (Days 4–6)"],
            ["“For each X, the top / highest / latest…”?", "A window function with PARTITION BY, or a subquery (Days 7–8, 11)"],
            ["Compare a row with the previous one?", "LAG / LEAD or a self join (Days 5, 12)"],
            ["Count things that match different conditions?", "SUM(CASE WHEN …) or COUNT with FILTER (Day 10)"],
            ["Must every category appear, even with 0?", "Build the list of categories first, then LEFT JOIN or UNION (Days 4, 13)"],
            ["The query is getting long?", "Break it into CTEs, one step each (Day 13)"]],
            [W*0.55, W*0.45]), Spacer(1, 8)]

s += problem("1", "184 · Department Highest Salary", "Medium", "Two tables: employees (with a salary and a department id) and departments (id and name). "
     "For each department, show <b>every employee who earns the highest salary in that department</b>. If two people share the top salary, show both.",
     [Paragraph("<b>Employee</b>", small), table([["id", "name", "salary", "departmentId"], ["1", "Joe", "70000", "1"], ["2", "Jim", "90000", "1"], ["3", "Henry", "80000", "2"], ["4", "Sam", "60000", "2"], ["5", "Max", "90000", "1"]],
            [W/4]*4, header=True), Spacer(1, 3),
      Paragraph("<b>Department</b>", small), table([["id", "name"], ["1", "IT"], ["2", "Sales"]], [W/2, W/2])],
     "three columns: Department, Employee, Salary. Here: IT · Jim · 90000, IT · Max · 90000, Sales · Henry · 80000 (any order).",
     "JOIN + “top per group” (window function or subquery)",
     ["First join Employee to Department so each row has the department name.",
      "You need the top salary <b>per department</b>. Two ways: a subquery that finds MAX(salary) for each departmentId, or a window function.",
      "With a window function, which one keeps ties? ROW_NUMBER gives Jim and Max different numbers; RANK or DENSE_RANK gives them both 1.",
      "Put the ranked rows in a CTE, then keep only rank 1 in the outer query (you can't use a window function directly in WHERE)."],
     [["Using ROW_NUMBER", "Drops one of the tied top earners (Max or Jim)"],
      ["Filtering a window function in WHERE", "Not allowed; filter in an outer query or CTE"],
      ["Grouping by name and salary", "GROUP BY with MAX alone can't tell you which employee has it"],
      ["A department with no employees", "Should not appear; an INNER JOIN handles this"]])

s += problem("2", "197 · Rising Temperature", "Easy", "A Weather table has one row per day: id, recordDate and temperature. "
     "Find the <b>id of every day whose temperature is higher than the day before</b>. “The day before” means the calendar day before, not just the previous row.",
     [Paragraph("<b>Weather</b>", small), table([["id", "recordDate", "temperature"], ["1", "2015-01-01", "10"], ["2", "2015-01-02", "25"], ["3", "2015-01-03", "20"], ["4", "2015-01-04", "30"]],
            [W/3]*3)],
     "one column: id. Here: 2 and 4.",
     "Self join or LAG + date arithmetic",
     ["Option A: join the table to itself: today (w1) and yesterday (w2), where w2's date is w1's date minus one day.",
      "PostgreSQL: <font name='DVM' size='8.6'>w2.recordDate = w1.recordDate - 1</font> works for DATE columns (or <font name='DVM' size='8.6'>- INTERVAL '1 day'</font>). MySQL: DATEDIFF(w1.recordDate, w2.recordDate) = 1 or SUBDATE.",
      "Option B: LAG(temperature) and LAG(recordDate) ordered by recordDate. Then also check that the previous row's date really is one day earlier.",
      "Keep the rows where today's temperature is greater than yesterday's."],
     [["Comparing with the previous <i>id</i>", "ids may not be in date order, and days can be missing"],
      ["Using LAG without checking the date gap", "If 2015-01-03 is missing, 01-04 would wrongly compare with 01-02"],
      ["Adding 1 to a date as a number in MySQL", "Gives wrong results at month ends; use date functions"],
      ["The first day", "Has no day before, so it must not appear"]])

s += problem("3", "1907 · Count Salary Categories", "Medium", "An Accounts table has account_id and income. Count how many accounts are in each category: "
     "<b>Low Salary</b> (income &lt; 20000), <b>Average Salary</b> (20000 to 50000, both included) and <b>High Salary</b> (&gt; 50000). "
     "<b>All three categories must appear</b>, even if the count is 0.",
     [Paragraph("<b>Accounts</b>", small), table([["account_id", "income"], ["3", "108939"], ["2", "12747"], ["8", "87709"], ["6", "91796"]], [W/2, W/2])],
     "two columns: category, accounts_count. Here: Low Salary 1, Average Salary 0, High Salary 3.",
     "Conditional counting + making sure empty groups appear",
     ["A plain GROUP BY on a CASE expression gives the right counts, but a category with no rows (Average here) disappears. Why?",
      "Fix 1: write three small SELECTs, one per category, each with COUNT(*) and a WHERE for that range, and join them with UNION ALL.",
      "Fix 2: build the three category names first (a CTE with VALUES), then LEFT JOIN the categorised accounts to it and COUNT a column from the right side.",
      "Check the boundaries: is 20000 Low or Average? Is 50000 Average or High? Read the ranges again."],
     [["GROUP BY CASE … only", "Categories with zero accounts vanish"],
      ["COUNT(*) after a LEFT JOIN", "Counts the empty row as 1; use COUNT(a.account_id) instead"],
      ["Wrong boundaries", "&lt; vs &lt;= at 20000 and 50000 changes the answer"],
      ["Spelling of category names", "The output must match exactly: “Low Salary”, “Average Salary”, “High Salary”"]])

Q = [("Find the highest-paid employee(s) in each department.",
      "Join employees to departments, rank salaries with DENSE_RANK() OVER (PARTITION BY department ORDER BY salary DESC) in a CTE, then keep rank 1. RANK/DENSE_RANK keep ties; ROW_NUMBER would drop them.",
      "Very common", "“And the top 3 per department?” (Keep rank &lt;= 3 with DENSE_RANK.)"),
     ("How do you compare each row with the previous one?",
      "LAG(column) OVER (ORDER BY date) brings the previous row's value onto the current row. A self join on date - 1 also works and is clearer when days can be missing.",
      "Very common", None),
     ("How do you make sure a group with zero rows still shows up?",
      "GROUP BY only returns groups that have rows. Build the full list of groups first (a table, VALUES or generate_series) and LEFT JOIN the data to it, counting a column from the joined side.",
      "Common", None),
     ("Why can't you use a window function in WHERE?",
      "WHERE runs before window functions are calculated. Compute the window function in a subquery or CTE, then filter in the outer query.",
      "Common", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

s += [KeepTogether([Paragraph("Recap", h1n),
    table([["Pattern", "Tool"],
           ["Top N per group, with ties", "DENSE_RANK in a CTE, filter outside"],
           ["Compare with the day before", "Self join on date - 1, or LAG + check the date gap"],
           ["Counts per category, including 0", "Categories first, LEFT JOIN, COUNT(right column); or UNION ALL"],
           ["Long query", "One CTE per step"]], [W*0.45, W*0.55]), Spacer(1, 8),
    box("<b>Check your answers</b> on LeetCode (SQL 50 list). If one fails, compare your output with the expected output and look for the traps above before reading any solution.<br/>"
        "<b>Next: SQL Day 21</b>: normalization (1NF to BCNF), and when to denormalize on purpose.", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "SQL_Day20_Mixed_Interview_Practice.pdf")
build(out, "SQL Day 20 · Mixed Interview Practice", s)
print(preview(out, "/tmp/s20"))
