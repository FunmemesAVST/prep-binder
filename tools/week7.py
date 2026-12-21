from common import *  # run from the tools/ folder
import os
def q(t): return f"<i>Interview Q: “{t}”</i>"
def qq(t): return f"<i>“{t}”</i>"

Q=q
def rc(lld,k,s): return f"<b>Look-back (10 min):</b> {lld} · Kafka {k} · SQL {s}"
days = [
("Day 1", "Mon, Dec 21", "Last Kafka day", [
 ("Recall", rc("OOP basics: classes, objects and constructors + encapsulation (access modifiers, getters/setters)","Day 12: delivery semantics","Day 12: LAG, LEAD, running totals")),
 ("DSA", "<b>A2Z Arrays, Easy:</b> Find the Number that Appears Once"),
 ("LLD", "<b>Command.</b> Wrapping a request as an object so you can queue it, log it or undo it.<br/>Practice: an undo/redo stack for a text editor.<br/>"+q("How would you build undo using the Command pattern?")),
 ("Kafka", "<b>Day 20: Kafka in system design + mock interview.</b> Where Kafka fits in an order system end to end, then 10 interview questions covering Days 1–19.<br/>"+q("Design order processing with Kafka. Walk me through what happens when things fail.")),
 ("SQL", "<b>Day 20: Mixed interview practice.</b> 3 problems mixing joins, window functions and CTEs.<br/>Practice: 184 Department Highest Salary · 197 Rising Temperature · 1907 Count Salary Categories.")]),
("Day 2", "Tue, Dec 22", "Internals start", [
 ("Recall", rc("OOP: inheritance","Day 13: retention, compaction, KRaft","Day 13: CTEs")),
 ("DSA", "<b>A2Z Arrays, Easy:</b> Longest Subarray with Sum K (positives, then positives and negatives). One video covers both versions."),
 ("LLD", "<b>State.</b> An object changes its behaviour when its state changes, without big if-else blocks.<br/>Practice: an order that moves Created → Paid → Shipped → Delivered.<br/>"+q("State vs Strategy: they look the same in code. What is the difference?")),
 ("Internals", "<b>Shreyash (Python):</b> CPython memory: reference counting and the garbage collector.<br/><b>Akanksha (Java):</b> JVM memory: heap, stack and metaspace.<br/>"+q("Where do objects and local variables live in memory, and when are they freed?")),
 ("SQL", "<b>Day 21: Normalization (1NF to BCNF).</b> Splitting tables to remove repeated data, and when to denormalize on purpose.<br/>"+q("When would you denormalize a table?"))]),
("Day 3", "Wed, Dec 23", "", [
 ("Recall", rc("OOP: polymorphism (overloading vs overriding)","Day 14: Kafka in Docker + CLI","Day 14: recursive CTEs")),
 ("DSA", "<b>A2Z Arrays, Medium:</b> Two Sum"),
 ("LLD", "<b>Template Method.</b> A base class fixes the steps of a process; subclasses fill in some steps.<br/>Practice: a report generator (load data → format → export) for PDF and CSV.<br/>"+q("Template Method vs Strategy: inheritance vs composition. Which do you prefer?")),
 ("Internals", "<b>Shreyash (Python):</b> mutable vs immutable objects, shallow vs deep copy.<br/><b>Akanksha (Java):</b> garbage collection: young and old generation, G1, stop-the-world pauses.<br/>"+q("Why did changing a copy also change the original?")),
 ("SQL", "<b>Day 22: Optimistic vs pessimistic locking.</b> Version columns vs SELECT ... FOR UPDATE, and which to use when.<br/>"+q("Two users edit the same record at the same time. How do you stop one from overwriting the other?"))]),
("Day 4", "Thu, Dec 24", "", [
 ("Recall", rc("OOP: abstraction, abstract classes vs interfaces","Day 15: producer and consumer code","Day 15: date and string functions")),
 ("DSA", "<b>A2Z Arrays, Medium:</b> Sort an Array of 0s, 1s and 2s"),
 ("LLD", "<b>Chain of Responsibility.</b> A request passes along a chain of handlers until one handles it.<br/>Practice: a support ticket going L1 → L2 → manager, or request checks (auth → rate limit → validation).<br/>"+q("Where have you seen a chain of handlers in a web framework?")),
 ("Internals", "<b>Shreyash (Python):</b> the GIL: what it is and why it exists.<br/><b>Akanksha (Java):</b> String pool and why String is immutable.<br/>"+q("Why do threads not speed up CPU-heavy Python code?") + " / " + qq("Why is String immutable in Java?")),
 ("SQL", "<b>Day 23: Hard patterns I.</b> Nth highest value and top-N per group.<br/>Practice: 177 Nth Highest Salary · 185 Department Top Three Salaries (redo without looking).")]),
("Day 5", "Fri, Dec 25", "Holiday · buffer day", [
 ("Recall", rc("OOP: composition vs inheritance (has-a vs is-a) + class relationships and UML (association, aggregation, composition)","Day 16: retries, DLQ, poison messages","Day 16: indexes")),
 ("DSA", "<b>A2Z Arrays, Medium:</b> Majority Element (more than n/2 times)"),
 ("LLD", "<b>Iterator.</b> Walking through a collection without knowing how it is stored inside.<br/>Practice: an iterator over a playlist, or Python generators / Java Iterable.<br/>"+q("How does a for-each loop work under the hood?")),
 ("Internals", "<b>Shreyash (Python):</b> threads vs multiprocessing vs asyncio: which to use when.<br/><b>Akanksha (Java):</b> the equals() and hashCode() contract.<br/>"+q("What breaks if you override equals() but not hashCode()?") + " / " + qq("You have 1,000 API calls to make. Threads, processes or asyncio?")),
 ("SQL", "<b>Day 24: SQL vs NoSQL, partitioning and sharding.</b> When each fits, and how big tables are split.<br/>"+q("When would you pick MongoDB or Cassandra over PostgreSQL?")),
 ("Revision", "<b>Only if time allows (20 min):</b> redo any array problem from this week you couldn't write without help.")]),
]

def card(d):
    name, date, tag, rows = d
    extra = f"   <font size='9' color='#F6C89F'>{tag}</font>" if tag else ""
    hdr = Table([[Paragraph(f"{name}  <font color='#F6C89F'>|</font>  {date}{extra}", ParagraphStyle("dh", fontName="DVB", fontSize=12, leading=15, textColor=colors.white))]], colWidths=[W])
    hdr.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), NAVY), ("LEFTPADDING", (0, 0), (-1, -1), 10), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    t = Table([[Paragraph(k, lab), Paragraph(v, body)] for k, v in rows], colWidths=[25*mm, W-25*mm])
    st = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -2), 0.5, LINE), ("BOX", (0, 0), (-1, -1), 0.6, LINE), ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5), ("BACKGROUND", (0, 0), (0, -1), LIGHT)]
    for i, (k, _) in enumerate(rows):
        if k == "Revision": st.append(("BACKGROUND", (1, i), (1, i), WARM))
    t.setStyle(TableStyle(st)); return KeepTogether([hdr, t, Spacer(1, 9)])

s = [Paragraph("Interview Prep · Week 7", title),
     Paragraph("Dec 21 – Dec 25  ·  DSA: A2Z arrays · LLD behavioural patterns · Kafka Day 20, then language internals · SQL Days 20–24", sub), Spacer(1, 8),
     box("<b>What changed this week:</b> Week 6 ran one day late, so <b>Week 7 Day 1 takes last Friday's topics</b> (Command, Kafka Day 20, SQL Day 20, Number that Appears Once). Kafka ends on Monday. <b>From Tuesday the Kafka slot becomes language internals</b>: Shreyash studies Python, Akanksha studies Java, one topic a day each. DSA continues the A2Z array section in sheet order, one problem a day now that the Medium problems start. <b>Monday to Friday only.</b>", bg=WARM, bar=ACC), Spacer(1, 6),
     box("<b>Backlog from last week:</b> <b>Akanksha</b> still has Day 19 (Observer · Kafka 19 Outbox and CDC · SQL 19 Locks and deadlocks · DSA Missing Number + Max Consecutive Ones). Fit it into Friday's buffer, or spread one block over the week's evenings. <b>Shreyash</b>: SQL Day 19, if it is still open.", bg=LIGHT, bar=NAVY), Spacer(1, 6),
     table([["Block", "Time"],
            ["Recall: quick look back at one older LLD, Kafka and SQL topic, in order. <b>LLD look-back restarts from the basics: OOP this week, then SOLID, DRY/KISS and the patterns</b>", "10 min"],
            ["DSA: A2Z array problems in sheet order. <b>2 problems if both videos are short</b> (together about 30 min or less), <b>otherwise 1</b>", "45 min"],
            ["LLD topic", "25 min"],
            ["Kafka Day 20 (Mon), then <b>language internals</b> (Tue–Fri): one topic in depth, each in your own language", "30 min"],
            ["SQL: 1 concept + 1 problem", "10 min"]], [W-35*mm, 35*mm]), Spacer(1, 4),
     Paragraph("<i>About 2 hrs a day. Friday is Christmas: if you are off, use the extra time for the backlog.</i>", small), Spacer(1, 6),
     box("<b>This week's focus:</b> finish Kafka with a mock interview; behavioural patterns (Command, State, Template Method, Chain of Responsibility, Iterator); first internals topics on memory and concurrency; SQL moves to design questions (normalization, locking styles, hard query patterns, SQL vs NoSQL).", bg=LIGHT, bar=NAVY), Spacer(1, 10)]
for d in days: s.append(card(d))

def wkcard(head, rows):
    hdr = Table([[Paragraph(head, ParagraphStyle("dh2", fontName="DVB", fontSize=12, leading=15, textColor=colors.white))]], colWidths=[W])
    hdr.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), ACC), ("LEFTPADDING", (0, 0), (-1, -1), 10), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    wt = Table([[Paragraph(k, lab), Paragraph(v, body)] for k, v in rows], colWidths=[36*mm, W-36*mm])
    wt.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -2), 0.5, LINE), ("BOX", (0, 0), (-1, -1), 0.6, LINE), ("LEFTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5), ("BACKGROUND", (0, 0), (0, -1), LIGHT)]))
    return [hdr, wt, Spacer(1, 9)]

s.append(KeepTogether([box("<b>A2Z Arrays, coming up next (Week 8, sheet order):</b> Kadane's + printing the subarray · Best Time to Buy and Sell Stock · Rearrange by Sign · Next Permutation · Leaders · Longest Consecutive Sequence · Set Matrix Zeroes · Rotate Matrix + Spiral Traversal · Count Subarray Sum Equals K, then the Hard problems.<br/><b>Internals next (Week 8):</b> Shreyash: event loop and async/await · generators and iterators · decorators and closures · context managers · dict and list internals. Akanksha: HashMap internals · ArrayList vs LinkedList, ConcurrentHashMap · threads and ExecutorService · synchronized, volatile, locks · streams and functional interfaces.", bg=LIGHT, bar=NAVY)]))
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "Interview_Prep_Week7_Dec21-25.pdf")
build(out, "Interview Prep · Week 7 (Dec 21 – Dec 25)", s)
print(preview(out, "/tmp/w7"))
