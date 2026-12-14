from common import *  # run from the tools/ folder
import os
def q(t): return f"<i>Interview Q: “{t}”</i>"
def qq(t): return f"<i>“{t}”</i>"

Q=q
def rc(lld,k,s): return f"<b>Look-back (10 min):</b> {lld} · Kafka {k} · SQL {s}"
days = [
("Day 1", "Mon, Dec 14", "", [
 ("Recall", rc("Factory Method pattern","Day 8: offsets and commits","Day 8: correlated subqueries, EXISTS vs IN")),
 ("DSA", "<b>A2Z Arrays, Easy (2 short ones):</b> Remove Duplicates from Sorted Array · Left Rotate an Array by One Place"),
 ("LLD", "<b>Composite.</b> Treating a single object and a group of objects the same way (tree structures).<br/>Practice: a file system where folders and files both have size().<br/>"+q("Where have you seen the Composite pattern in real code?")),
 ("Kafka", "<b>Day 16: Retries, dead-letter topics and poison messages.</b> Retry with backoff, when to give up, sending bad messages to a DLQ, keeping the consumer moving.<br/>"+q("A message keeps failing and blocks the partition. What do you do?")),
 ("SQL", "<b>Day 16: Indexes in depth.</b> B-tree, composite indexes and column order, covering indexes, when an index is not used.<br/>Practice: pick indexes for an orders table (your own data).<br/>"+q("Why does the order of columns in a composite index matter?"))]),
("Day 2", "Tue, Dec 15", "", [
 ("Recall", rc("Abstract Factory pattern","Day 9: consumer groups and rebalancing","Day 9: UNION vs UNION ALL")),
 ("DSA", "<b>A2Z Arrays, Easy (2 short ones):</b> Left Rotate an Array by D Places · Move Zeros to the End"),
 ("LLD", "<b>Bridge.</b> Splitting an abstraction from its implementation so both can change independently.<br/>Practice: Notification (Alert, Reminder) × Channel (Email, SMS).<br/>"+q("Bridge vs Adapter: when do you use which?")),
 ("Kafka", "<b>Day 17: Idempotent consumers.</b> Why duplicates still reach consumers, dedupe keys, processed-message tables, upserts.<br/>"+q("How do you make a consumer safe to run twice on the same message?")),
 ("SQL", "<b>Day 17: EXPLAIN and query tuning.</b> Reading a query plan, seq scan vs index scan, fixing a slow query.<br/>Practice: EXPLAIN the same query before and after adding an index.<br/>"+q("How would you find out why a query is slow?"))]),
("Day 3", "Wed, Dec 16", "", [
 ("Recall", rc("Builder pattern","Day 10: replication, leader, ISR","Day 10: CASE WHEN and conditional aggregation")),
 ("DSA", "<b>A2Z Arrays, Easy (2 short ones):</b> Linear Search · Union of Two Sorted Arrays"),
 ("LLD", "<b>Strategy (first behavioural pattern).</b> Swapping algorithms at runtime behind one interface.<br/>Practice: payment strategies or discount rules in the Order project.<br/>"+q("How does Strategy remove if-else chains?")),
 ("Kafka", "<b>Day 18: Performance.</b> Batching (linger.ms, batch.size), compression, partition count, consumer throughput, monitoring lag.<br/>"+q("Throughput is low. Which producer and consumer settings do you look at first?")),
 ("SQL", "<b>Day 18: Transactions and isolation levels.</b> ACID, read committed vs repeatable read vs serializable, dirty/non-repeatable/phantom reads.<br/>"+q("What problem does REPEATABLE READ solve that READ COMMITTED doesn't?"))]),
("Day 4", "Thu, Dec 17", "", [
 ("Recall", rc("Prototype pattern","Day 11: producer acks and idempotent producer","Day 11: ROW_NUMBER, RANK, DENSE_RANK")),
 ("DSA", "<b>A2Z Arrays, Easy (2 short ones):</b> Find the Missing Number · Maximum Consecutive Ones"),
 ("LLD", "<b>Observer.</b> One object notifies many subscribers when it changes.<br/>Practice: order status updates sent to email, SMS and analytics.<br/>"+q("Observer vs pub/sub with Kafka: what's the difference?")),
 ("Kafka", "<b>Day 19: Outbox pattern and CDC.</b> The dual-write problem, writing events in the same DB transaction, Debezium-style change data capture.<br/>"+q("How do you update the database and publish an event without losing either?")),
 ("SQL", "<b>Day 19: Locks and deadlocks.</b> Row vs table locks, SELECT ... FOR UPDATE, how deadlocks happen and how to avoid them.<br/>"+q("Two transactions deadlock. How do you prevent it?"))]),
("Day 5", "Fri, Dec 18", "Last Kafka day", [
 ("Recall", rc("Adapter pattern","Day 12: delivery semantics","Day 12: LAG, LEAD, running totals")),
 ("DSA", "<b>A2Z Arrays, Easy:</b> Find the Number that Appears Once"),
 ("LLD", "<b>Command.</b> Wrapping a request as an object so you can queue, log or undo it.<br/>Practice: an undo/redo stack for a text editor.<br/>"+q("How would you implement undo using Command?")),
 ("Kafka", "<b>Day 20: Kafka in system design + mock interview.</b> Where Kafka fits in an order system end to end, then 10 interview questions covering Days 1–19.<br/>"+q("Design order processing with Kafka. Walk me through failures.")),
 ("SQL", "<b>Day 20: Mixed interview practice.</b> 3 problems mixing joins, window functions and CTEs.<br/>Practice: 184 Department Highest Salary · 197 Rising Temperature · 1907 Count Salary Categories."),
 ("Revision", "<b>Only if time allows (20 min):</b> redo any array problem from this week you couldn't write without help.")]),
]

def card(d):
    name, date, tag, rows = d
    extra = f"   <font size='9' color='#F6C89F'>{tag}</font>" if tag else ""
    hdr = Table([[Paragraph(f"{name}  <font color='#F6C89F'>|</font>  {date}{extra}", ParagraphStyle("dh", fontName="DVB", fontSize=12, leading=15, textColor=colors.white))]], colWidths=[W])
    hdr.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), NAVY), ("LEFTPADDING", (0, 0), (-1, -1), 10), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    t = Table([[Paragraph(k, lab), Paragraph(v, body)] for k, v in rows], colWidths=[22*mm, W-22*mm])
    st = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -2), 0.5, LINE), ("BOX", (0, 0), (-1, -1), 0.6, LINE), ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5), ("BACKGROUND", (0, 0), (0, -1), LIGHT)]
    for i, (k, _) in enumerate(rows):
        if k == "Revision": st.append(("BACKGROUND", (1, i), (1, i), WARM))
    t.setStyle(TableStyle(st)); return KeepTogether([hdr, t, Spacer(1, 9)])

s = [Paragraph("Interview Prep · Week 6", title),
     Paragraph("Dec 14 – Dec 18  ·  DSA: redo the array section · LLD (Composite, Bridge, behavioural patterns) · Kafka Days 16–20 · SQL Days 16–20", sub), Spacer(1, 8),
     box("<b>What changed this week:</b> a lot of the array problems were left unfinished, so DSA goes back to the <b>A2Z sheet, Arrays: Easy</b>, starting at <b>Remove Duplicates from Sorted Array</b>, and follows the sheet in order. The recall slot drops the DSA-from-scratch part and keeps only the 10-minute look-back. <b>Monday to Friday only, nothing on Saturday or Sunday.</b>", bg=WARM, bar=ACC), Spacer(1, 6),
     table([["Block", "Time"],
            ["Recall: quick look back at one older LLD, Kafka and SQL topic, in order", "10 min"],
            ["DSA: A2Z array problems in sheet order. <b>2 problems if both videos are short</b> (together about 30 min or less), <b>otherwise 1</b>", "45 min"],
            ["LLD topic", "25 min"],
            ["Kafka: one topic in depth", "30 min"],
            ["SQL: 1 concept + 1 problem", "10 min"]], [W-35*mm, 35*mm]), Spacer(1, 4),
     Paragraph("<i>About 2 hrs a day. If a day's two videos turn out longer than expected, do the first one and move the second to the next day.</i>", small), Spacer(1, 6),
     box("<b>This week's focus:</b> A2Z Arrays Easy, from Remove Duplicates to Number that Appears Once; finish structural patterns (Composite, Bridge) and start behavioural ones (Strategy, Observer, Command); <b>Kafka finishes on Friday</b> with reliability (retries, DLQ, idempotent consumers, outbox) and a mock interview; SQL moves to performance and correctness (indexes, EXPLAIN, transactions, locks). Language internals start Monday Dec 21 in the Kafka slot.", bg=LIGHT, bar=NAVY), Spacer(1, 10)]
for d in days: s.append(card(d))

def wkcard(head, rows):
    hdr = Table([[Paragraph(head, ParagraphStyle("dh2", fontName="DVB", fontSize=12, leading=15, textColor=colors.white))]], colWidths=[W])
    hdr.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), ACC), ("LEFTPADDING", (0, 0), (-1, -1), 10), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    wt = Table([[Paragraph(k, lab), Paragraph(v, body)] for k, v in rows], colWidths=[36*mm, W-36*mm])
    wt.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -2), 0.5, LINE), ("BOX", (0, 0), (-1, -1), 0.6, LINE), ("LEFTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5), ("BACKGROUND", (0, 0), (0, -1), LIGHT)]))
    return [hdr, wt, Spacer(1, 9)]

s.append(KeepTogether([box("<b>A2Z Arrays, coming up next (Week 7 onward, sheet order):</b> Longest Subarray with Sum K (positives) · Longest Subarray with Sum K (positives and negatives) · <i>Medium:</i> Two Sum · Sort 0s, 1s and 2s · Majority Element · Kadane's + printing the subarray · Best Time to Buy and Sell Stock · Rearrange by Sign · Next Permutation · Leaders · Longest Consecutive Sequence · Set Matrix Zeroes · Rotate Matrix + Spiral Traversal · Count Subarray Sum Equals K · <i>Hard:</i> Pascal's Triangle · Majority Element II · 3 Sum · 4 Sum · Largest Subarray with 0 Sum · Count Subarrays with XOR K · Merge Overlapping Intervals · Merge Two Sorted Arrays · Repeating and Missing Number. After that, the new ones left in arrays: Count Inversions, Reverse Pairs, Maximum Product Subarray.", bg=LIGHT, bar=NAVY)]))
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "Interview_Prep_Week6_Dec14-18.pdf")
build(out, "Interview Prep · Week 6 (Dec 14 – Dec 18)", s)
print(preview(out, "/tmp/w6"))
