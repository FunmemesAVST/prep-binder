from common import *  # run from the tools/ folder
import os

def d_steps():
    d = Drawing(DW, 70)
    items = [("1NF", "one value per cell,\nno repeating groups"), ("2NF", "no column depends on\nonly part of the key"),
             ("3NF", "no column depends on\nanother non-key column"), ("BCNF", "every “decider” column\nis a key")]
    w = (DW-3*14)/4
    for i, (a, b) in enumerate(items):
        x = i*(w+14)
        dbox(d, x, 14, w, 46, a + "\n" + b, BLUEL if i % 2 == 0 else PURPL, NAVY if i % 2 == 0 else PURP, fs=7.2, tc=NAVY if i % 2 == 0 else PURP)
        if i < 3: arrow(d, x+w, 37, x+w+14, 37, GREY, w=0.9, head=4)
    txt(d, DW/2, 3, "Each step removes one kind of repeated data. Most real tables stop at 3NF.", 7, GREY)
    return d

s = [Paragraph("SQL Day 21", title),
     Paragraph("Normalization: 1NF to BCNF  ·  The three anomalies  ·  Functional dependency in plain words  ·  One messy table fixed step by step  ·  When to denormalize on purpose", sub), Spacer(1, 8),
     box("<b>Today's goal:</b> understand why we split data into several tables, be able to take one messy table to 3NF, and explain when breaking the rules (denormalizing) is the right call. "
         "This is a design topic: it comes up in LLD, system design and database rounds.", bg=LIGHT, bar=NAVY), Spacer(1, 6)]

s += [KeepTogether([Paragraph("1. The problem: one big table", h1n),
      Paragraph("Imagine a small shop keeps all its orders in one table, like a spreadsheet:", body), Spacer(1, 3),
      table([["order_id", "customer", "city", "products", "product_price", "order_date"],
             ["101", "Ravi", "Pune", "Pen, Notebook", "10, 50", "2026-12-01"],
             ["102", "Ravi", "Pune", "Pen", "10", "2026-12-03"],
             ["103", "Meera", "Noida", "Bag", "700", "2026-12-04"]], [22*mm, 26*mm, 18*mm, 32*mm, 32*mm, W-130*mm]), Spacer(1, 5),
      Paragraph("It looks fine, but it causes three kinds of problems, called <b>anomalies</b>:", body), Spacer(1, 3),
      table([["Anomaly", "What goes wrong here"],
             ["Update anomaly", "Ravi moves to Mumbai. You must change “Pune” in every one of his rows. Miss one, and the data disagrees with itself."],
             ["Insert anomaly", "You want to add a new product (Stapler, 30) that nobody has ordered yet. There is no order row to put it in."],
             ["Delete anomaly", "Meera's only order is cancelled and deleted. Now you have also lost that Meera exists and lives in Noida."]],
            [34*mm, W-34*mm]), Spacer(1, 4),
      Paragraph("<b>Normalization</b> fixes this by splitting the data so that <b>each fact is stored in one place only</b>.", body)]), Spacer(1, 8)]

s += [KeepTogether([Paragraph("2. One idea you need first: functional dependency", h1n),
      Paragraph("“A <b>decides</b> B” (written A → B) means: if you know A, there is only one possible B.", body), Spacer(1, 3),
      table([["Dependency", "In words"],
             ["customer_id → customer_name, city", "One customer has one name and one city"],
             ["product_id → product_name, price", "One product has one name and one price"],
             ["(order_id, product_id) → quantity", "How many of a product are in one order"],
             ["order_id → customer_id, order_date", "One order belongs to one customer, on one date"]], [70*mm, W-70*mm]), Spacer(1, 4),
      Paragraph("Every normal form is a rule about these arrows: <b>non-key columns should depend on the key, the whole key, and nothing but the key</b>. "
                "That one sentence is 1NF + 2NF + 3NF.", body), Spacer(1, 4),
      frame(d_steps())]), Spacer(1, 8)]

s += [KeepTogether([Paragraph("3. Step by step on the shop data", h1n),
      Paragraph("<b>1NF: one value per cell.</b> “Pen, Notebook” is two values in one cell. Give each product in an order its own row.", body), Spacer(1, 3),
      table([["order_id", "customer", "city", "product", "price", "qty", "order_date"],
             ["101", "Ravi", "Pune", "Pen", "10", "1", "2026-12-01"],
             ["101", "Ravi", "Pune", "Notebook", "50", "1", "2026-12-01"],
             ["102", "Ravi", "Pune", "Pen", "10", "2", "2026-12-03"]], [22*mm, 26*mm, 18*mm, 26*mm, 16*mm, 14*mm, W-122*mm]), Spacer(1, 3),
      Paragraph("Now the key is <b>(order_id, product)</b>. But the repeating is worse: Ravi, Pune and the date repeat on every line of the order.", small)]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>2NF: no column depends on only part of the key.</b> customer, city and order_date depend on order_id alone, not on (order_id, product). "
                "price depends on product alone. Move them out:", body), Spacer(1, 3),
      table([["Table", "Columns", "Key"],
             ["orders", "order_id, customer, city, order_date", "order_id"],
             ["products", "product, price", "product"],
             ["order_items", "order_id, product, qty", "(order_id, product)"]], [28*mm, W-28*mm-34*mm, 34*mm])]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>3NF: no column depends on another non-key column.</b> In orders, city depends on customer, not on order_id (order_id → customer → city). "
                "That chain is a <b>transitive dependency</b>. Move customers out:", body), Spacer(1, 3),
      code("CREATE TABLE customers (\n  customer_id INT PRIMARY KEY,\n  name        VARCHAR(100) NOT NULL,\n  city        VARCHAR(50)\n);\n"
           "CREATE TABLE products (\n  product_id INT PRIMARY KEY,\n  name       VARCHAR(100) NOT NULL,\n  price      DECIMAL(10,2) NOT NULL\n);\n"
           "CREATE TABLE orders (\n  order_id    INT PRIMARY KEY,\n  customer_id INT NOT NULL REFERENCES customers(customer_id),\n  order_date  DATE NOT NULL\n);\n"
           "CREATE TABLE order_items (\n  order_id   INT REFERENCES orders(order_id),\n  product_id INT REFERENCES products(product_id),\n  qty        INT NOT NULL,\n  unit_price DECIMAL(10,2) NOT NULL,  -- price at the time of the order\n  PRIMARY KEY (order_id, product_id)\n);"), Spacer(1, 4),
      Paragraph("Now Ravi's city lives in one row. New products can exist without orders. Deleting an order doesn't delete the customer. All three anomalies are gone.", body), Spacer(1, 3),
      Paragraph("<b>Why unit_price is in order_items:</b> it looks like a repeat of products.price, but it isn't the same fact. It is “the price <i>this order paid</i>”. "
                "If the price changes next month, old orders must not change. Interviewers like this point.", small)]), Spacer(1, 8)]

s += [KeepTogether([Paragraph("4. BCNF: the stricter version of 3NF", h1n),
      Paragraph("<b>BCNF rule:</b> for every A → B in the table, A must be a key. 3NF allows a small exception; BCNF doesn't. It only matters when a table has <b>two overlapping candidate keys</b>, which is rare.", body), Spacer(1, 3),
      Paragraph("<b>Classic example:</b> a table (student, subject, teacher). Each teacher teaches only one subject (teacher → subject), and a student has one teacher per subject. "
                "The key is (student, subject), but teacher decides subject and teacher is not a key. That breaks BCNF. Fix: split into (teacher, subject) and (student, teacher).", body), Spacer(1, 3),
      Paragraph("In interviews, it is enough to say: “3NF is the usual target; BCNF fixes the rare case where a non-key column decides part of the key.”", small)]), Spacer(1, 8)]

s += [KeepTogether([Paragraph("5. Denormalization: breaking the rules on purpose", h1n),
      Paragraph("Normalized data is correct and easy to update, but reading it needs joins. When reads are far more common than writes, or joins get too slow at scale, teams copy some data on purpose.", body), Spacer(1, 3),
      table([["Example", "Why it's done", "The cost"],
             ["Store order_total on orders", "No need to sum order_items on every page load", "Must be kept in sync when items change"],
             ["Copy customer_name into orders for reports", "Reports run without joining customers", "Name changes need a backfill (or accept old names)"],
             ["A reporting / analytics table (star schema)", "Fast dashboards over millions of rows", "Updated by a batch job, so a little behind"],
             ["Read models in microservices (CQRS)", "Each service keeps its own copy, built from events (Kafka)", "Eventually consistent"],
             ["NoSQL documents (MongoDB)", "Read a whole order in one lookup", "Duplicate data across documents"]],
            [46*mm, (W-46*mm)/2, (W-46*mm)/2]), Spacer(1, 4),
      Paragraph("<b>Rule of thumb:</b> normalize first (3NF) for the main transactional database. Denormalize a specific thing only when you have a measured read problem, and decide how the copy stays correct.", body)]), Spacer(1, 8)]

s += [KeepTogether([Paragraph("6. Practice: normalize this table", h1n),
      box("A college stores enrolments in one table:<br/>"
          "<font name='DVM' size='8.6'>enrolments(student_id, student_name, student_email, course_code, course_title, instructor, instructor_email, grade)</font><br/><br/>"
          "Facts: a student has one name and email; a course has one title and one instructor; an instructor has one email; a student gets one grade per course.<br/>"
          "<b>Task:</b> write the functional dependencies, then split the table into 3NF. Try for 10 minutes before reading the answer on the next page.", bg=PURPL, bar=PURP)]),
      PageBreak(),
      Paragraph("Answer", h1n),
      table([["Dependency", "Problem it causes in the big table"],
             ["student_id → student_name, student_email", "Partial dependency (on part of the key): name repeats per course"],
             ["course_code → course_title, instructor", "Partial dependency: title repeats per student"],
             ["instructor → instructor_email", "Transitive: course_code → instructor → email"],
             ["(student_id, course_code) → grade", "This is the only fact that needs the whole key"]], [72*mm, W-72*mm]), Spacer(1, 4),
      code("students(student_id PK, student_name, student_email)\ninstructors(instructor_id PK, name, email)\n"
           "courses(course_code PK, course_title, instructor_id FK)\nenrolments(student_id FK, course_code FK, grade,\n           PRIMARY KEY (student_id, course_code))"), Spacer(1, 4),
      Paragraph("Four tables, each fact stored once. A new course can exist before anyone enrols, and an instructor's email changes in one row.", small), Spacer(1, 8)]

Q = [("What is normalization, and why do we do it?",
      "Organising tables so each fact is stored in one place. It removes update, insert and delete anomalies, keeps data consistent and saves space. Usually we normalize to 3NF.",
      "Very common", "“Explain 1NF, 2NF and 3NF in one line each.” (1NF: one value per cell. 2NF: no column depends on part of a composite key. 3NF: no column depends on another non-key column.)"),
     ("When would you denormalize?",
      "When reads are much more frequent than writes and joins are measurably slow: for example, storing an order total, building a reporting table, or a read model fed by events. You trade extra storage and the work of keeping copies in sync for faster reads.",
      "Very common", None),
     ("What is the difference between 3NF and BCNF?",
      "3NF allows a non-key column to decide part of a key in some cases; BCNF requires every determinant to be a candidate key. They differ only when a table has overlapping candidate keys, which is rare.",
      "Common", None),
     ("Why store the price again in order_items if products already has it?",
      "Because it's a different fact: the price paid for that order. Product prices change over time, and old orders must keep the price they were charged.",
      "Good to know", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

s += [KeepTogether([Paragraph("Recap", h1n),
    table([["Form", "Rule in plain words", "Fixes"],
           ["1NF", "One value per cell, no repeating groups", "Lists inside a cell"],
           ["2NF", "Nothing depends on only part of a composite key", "Partial repeats (product price per order line)"],
           ["3NF", "Nothing depends on another non-key column", "Chains like order → customer → city"],
           ["BCNF", "Every column that decides another is a key", "Rare overlapping-key cases"],
           ["Denormalize", "Copy data on purpose for fast reads", "Slow joins at scale (with a sync cost)"]],
          [30*mm, (W-30*mm)*0.55, (W-30*mm)*0.45]), Spacer(1, 8),
    box("<b>Next: SQL Day 22</b>: optimistic vs pessimistic locking (version columns vs SELECT … FOR UPDATE).", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "SQL_Day21_Normalization.pdf")
build(out, "SQL Day 21 · Normalization (1NF to BCNF)", s)
print(preview(out, "/tmp/s21"))
