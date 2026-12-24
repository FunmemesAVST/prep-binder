# Prep Binder: handoff for a new Claude chat

Paste this whole file into a new chat (or say "read HANDOFF.md from my repo") so Claude can continue exactly where we stopped.

## 1. Who we are and the goal
- Two friends preparing for backend interviews, about **3 years of experience** each.
- **Shreyash**: Python (learning FastAPI). **Friend**: Java (learning Spring Boot). Both in India; Hinglish is fine for WhatsApp messages.
- Both are **first-time learners of Kafka** and use these notes as their **only** Kafka source, so Kafka notes must be complete and in depth.
- We study on weekdays, post updates in a WhatsApp group, and keep weekends light.

## 2. Daily structure (weekdays, ~2 hrs 20 min) — updated Dec 2, 2026
| Block | Time |
|---|---|
| Recall: **one older DSA problem solved from scratch** (20-min timer, no peeking; picks go through Week 2 problems) + a 10-min **look-back at one Week 1 topic each for LLD, Kafka and SQL, in order** (not yesterday's topics) | 30 min |
| DSA: Striver A2Z sheet, **1 new problem a day, 2 only if they're easy** (watch Striver video, then solve) | 45 min |
| LLD topic (sudoCODE videos + extra topics) | 25 min |
| Kafka: **one topic per day, in depth** | 30 min |
| SQL: one concept + one LeetCode SQL 50 problem | 10 min |

- **Rule for every weekly plan (set Dec 2, 2026):** recall never repeats yesterday. It rolls forward through older material in order, so earlier weeks keep getting revised: DSA from-scratch picks go through Week 2 problems, then Week 3's, and so on; the LLD/Kafka/SQL look-back goes through Week 1 topics, then Week 2's, then Week 3's. Continue from where the last plan stopped.
- **Mystery Pattern problems were dropped on Dec 2** (too many problems meant DSA was getting skipped).
- Last study day of the week: 1 new DSA problem + **30 min weekly revision** (redo problems we couldn't recall, skim one-line insights, quiz on the week's LLD/Kafka/SQL).
- After every DSA problem we write a one-line insight.
- Weekends: backlog only if needed; **API concepts ~45 min**.

## 3. Where we are (as of Wed, Dec 2, 2026)
- Week 3 stopped after Day 3 (Wed Nov 25): fever and office work, then travel. Wed Dec 2 didn't happen either, so **Week 4 runs Thu Dec 3 – Sat Dec 5** (3 study days), with both Weekend 2 API sessions on Sun Dec 6. Plan PDF: `pdfs/Interview_Prep_Week4_Dec3-6.pdf` (`tools/week4.py`).
- Week 4: Thu DSA 9 3 Sum / LLD Abstract Factory / Kafka 9 / SQL 9 · Fri 4 Sum / Builder / Kafka 10 / SQL 10 · Sat Largest Subarray 0 Sum + weekly revision / Prototype / Kafka 11 / SQL 11.
- **Week 4 (Dec 3–6): only Days 1–2 were done.** Week 5 (`tools/week5.py`, `pdfs/Interview_Prep_Week5_Dec7-13.pdf`) runs **Mon Dec 7 – Fri Dec 11** with Day 11–15 topics, then API on Sat + Sun.
- **Week 5 recall (DSA from scratch / look-back):** Mon Rearrange by Sign / LSP·K3·S3 · Tue Longest Consecutive Sequence / ISP·K4·S4 · Wed Majority Element / DIP·K5·S5 · Thu Print Max-Sum Subarray / DRY-KISS·K6·S6 · Fri Best Time to Buy and Sell Stock / Singleton·K7·S7. **Next plan continues with:** Leaders in an Array, then Week 3 DSA problems (Set Matrix Zeroes, Rotate Matrix, Spiral, Subarray Sum K, Pascal's, Majority II); look-back Factory Method·K8·S8, then Week 4 topics (Abstract Factory·K9·S9 ...).
- **Kafka**: Days 1–15 PDFs on site (`tools/kd15.py`). Every code section must have both a Python and a Java example. Week 5 = Days 11–15 (12 delivery semantics, 13 retention/compaction/KRaft, 14 Docker + CLI, 15 producer/consumer in Python and Java). Days 16–20 fall Mon Dec 14 – Fri Dec 18; site counter `KAFKA_END` = Dec 18.
- **SQL**: Days 1–15 PDFs on site (`tools/sql15.py`). Week 5 = 12 window functions II (LC 180), 13 CTEs (LC 185), 14 recursive CTEs (org chart), 15 date/string functions (LC 1193).
- **DSA (A2Z arrays)** after Week 5: Count Inversions, Reverse Pairs, Max Product Subarray, then Binary Search step.
- **LLD** after Proxy: Composite, Bridge, then behavioural patterns (Strategy, Observer, ...).
- **API weekends**: Weekend 2 topics are on Sat Dec 12 (API design) and Sun Dec 13 (request handling). Then next weekends: DB + ORM, then security, then the project.
- **Site**: the week strip shows Sat/Sun only when that week has tasks on them.
- **Pending, not urgent**: upgrade Kafka Days 1–5 (add self-check quizzes to Days 1–3; add retention configs + `kafka-consumer-groups --reset-offsets` command + mistakes + quiz to Day 4; add `compression.type`, `max.request.size`, `message.max.bytes` + mistakes + quiz to Day 5).

## 4. Roadmaps still ahead
**Kafka (finish by Dec 17, 30 min/day):** 9 Consumer groups & rebalancing · 10 Replication (leader/follower, ISR, controller picks new leader) · 11 Producer acks, retries, idempotent producer · 12 Delivery semantics · 13 Retention, log compaction, ZooKeeper vs KRaft (in detail: what ZooKeeper did, why removed, Raft controller quorum, metadata log, migration) · 14 Hands-on: Kafka in Docker + CLI · 15 Hands-on: producer/consumer in Python and Java · 16 Retries, dead letter queues, poison messages · 17 Idempotent consumers and duplicates · 18 Performance and scaling (why Kafka is fast, partition count, consumer lag) · 19 Outbox pattern and CDC · 20 Kafka in system design + mock interview. (Dropped: Kafka Streams, Connect, Schema Registry in depth.)

**Language internals (agreed Dec 8): starts in the Kafka 30-min slot once Kafka ends (Kafka Day 20 = Fri Dec 18, so internals from Mon Dec 21).** Each person studies their own stack, one topic a day, with a notes PDF per person:
- *Akanksha (Java / Spring Boot):* JVM memory (heap, stack, metaspace) · garbage collection · String pool and immutability · equals/hashCode contract · HashMap internals · ArrayList vs LinkedList, ConcurrentHashMap · threads, ExecutorService, CompletableFuture · synchronized, volatile, locks, deadlocks · Java 8+ streams and functional interfaces · exceptions · Spring IoC/DI and bean scopes · Spring Boot auto-configuration · @Transactional (propagation, self-invocation pitfall) · JPA/Hibernate: lazy loading, N+1, persistence context · Spring Security basics (JWT filter chain).
- *Shreyash (Python / FastAPI):* CPython memory, reference counting and GC · mutable vs immutable, shallow vs deep copy · the GIL · threads vs multiprocessing vs asyncio · event loop and async/await · generators and iterators · decorators and closures · context managers · dict/list internals and complexity · dataclasses, typing, Pydantic · FastAPI request lifecycle, Depends, middleware · SQLAlchemy sessions, lazy loading, N+1 · pytest and mocking · packaging, virtualenvs, uvicorn/gunicorn workers.

**SQL (10 min/day, ~6 weeks total):** 11 Window functions I (ROW_NUMBER/RANK/DENSE_RANK, LC 178) · 12 Window functions II (LAG/LEAD, running totals, LC 180) · then CTEs, recursive CTEs, date/string functions, views, indexes (clustered vs non-clustered, composite, when they hurt), EXPLAIN, normalization 1NF–BCNF, transactions/ACID, isolation levels and anomalies, locking and deadlocks, optimistic vs pessimistic locking, SQL vs NoSQL, partitioning/sharding, hard patterns (Nth highest per group, consecutive records, top-N per group). Focus on **PostgreSQL**, note MySQL differences.

**LLD:** structural patterns (Decorator, Facade, Proxy, Composite, Bridge, Flyweight) → behavioral (Strategy, Observer, Command, State, Template Method, Chain of Responsibility, Iterator, Mediator, Memento, Visitor) → concurrency and thread safety → clean code and testing → machine coding (Parking Lot, LRU Cache, Elevator, Vending Machine, Splitwise, BookMyShow, Rate Limiter, Notification Service, Logger, Cache with TTL, Pub-Sub, Job Scheduler, LLM API Gateway).

**API concepts (weekends):** Weekend 2 (Nov 28–29) Sat API design (naming, versioning, pagination, filtering), Sun validation, error handling, DTOs, request flow in FastAPI/Spring Boot · Weekend 3 DB + ORM (entities, migrations, transactions, N+1, connection pooling) · Weekend 4 security (auth vs authz, sessions vs JWT, hashing, CORS, rate limiting, idempotency keys). After that: project.

**Project (after ~1 month of Kafka + API):** event-driven Order & Payment system: Order Service (Spring Boot, friend) + Payment Service (FastAPI, Shreyash) + Notification Service, PostgreSQL, Kafka, idempotent consumers, retries + DLQ, Outbox pattern, tests, Docker Compose, README with architecture diagram.

## 5. Notes format we like
- PDFs made with Python **ReportLab**, A4, navy/orange style, DejaVu fonts (see `tools/common.py`; examples `tools/kd8.py`, `tools/sql8.py`, `tools/week3.py`). No emoji inside PDFs.
- **Kafka notes (fuller format):** goal box → concept step by step with diagrams → under-the-hood details → **config settings table** → commands and **Python + Java code** → common mistakes table → interview questions labeled **Very common / Common / Good to know** with likely follow-ups → situation-based scenarios (problem → solution → trade-off) → **self-check quiz** → recap → next-day recall.
- **SQL notes:** visual diagrams of tables/results, PostgreSQL focus, edge cases, one LeetCode practice with a **hint, not the solution**, labeled interview questions, 1–2 scenarios, recap.
- Never repeat earlier content; build on previous days. Check diagrams for overlapping text before sharing.

## 6. How the website works
- Site: Vercel (static), repo **shreyashtiwari06/prep-binder**. Vercel redeploys automatically on every commit to `main`.
- `index.html` (plain HTML/CSS/JS, views: Home with daily motivation, Day by day with week strip, All notes) reads `data.json`. PDFs live in `pdfs/`.
- `data.json` item format:
```json
{ "track": "Kafka", "day": 9, "title": "Consumer groups and rebalancing", "date": "2026-11-26",
  "pdf": "pdfs/Kafka_Day9_Consumer_Groups.pdf", "points": ["optional bullet lines"],
  "links": [{ "label": "Striver: 3 Sum", "url": "https://youtu.be/..." }] }
```
  `track` is one of DSA, LLD, Kafka, SQL, Schedule. DSA/LLD items also have `"when": "Week 3, Mon Nov 23"`. Weekly plan PDFs use track `Schedule` with `day` = week number.
- Video links: we send direct YouTube links; until then use YouTube search links (`https://www.youtube.com/results?search_query=take+U+forward+striver+<problem>`). Claude can't open YouTube or takeuforward.org itself.
- To update the site, Claude uses `tools/push.py` with a GitHub token that **we paste at the start of the chat** (fine-grained token, only this repo, Contents: Read and write, 90 days). **Never store the token in the repo.**
- **New account (from 30 Nov 2026):** `tools/push.py` doesn't work there, because the GitHub API is blocked in that environment unless GitHub is connected in claude.ai. Instead, clone the repo, commit, and `git push` over HTTPS with the token passed as an `http.extraHeader` Basic auth header (never written to a file).

## 7. How we like Claude to behave
- Warm, honest, concise. Say plainly when something isn't possible or isn't sure (e.g. can't verify a video link) instead of guessing.
- Ask **one** clear question when something is ambiguous (e.g. which day's notes we mean), and confirm before big changes to the plan.
- Keep plans realistic for people with full-time jobs; prefer adjusting over overloading.
- When we share updates, summarise what went well, the backlog, and one pattern to improve, without lecturing.
- Give WhatsApp-ready messages in code blocks when asked (English or Hinglish).
- For each new day: make the Kafka/SQL PDFs, upload them, and attach them to the right **date** in `data.json`.

- **Dec 11:** Thursday's Day 14 topics (Facade, Kafka 14, SQL 14, DSA Merge Two Sorted Arrays) were done on Fri Dec 11; Friday's Day 15 topics moved to Mon Dec 14 (start Week 6 with them).
- **LLD notes use the story format** (`tools/story.py` helpers; see `lld13.py`, `lld14.py`): problem → failing attempts → pattern, THINK FIRST prompts, Java and Python side by side, exercise with solution, cheat card.
- **Dec 12:** Day 15 topics (Proxy, Kafka 15, SQL 15, DSA Repeating and Missing) were done on Sat Dec 12, so Week 6 starts Mon Dec 14 with Day 16 topics.

## Week 6 (Dec 14–18) changes, set by Shreyash on Dec 14
- **DSA: restart arrays from the A2Z sheet, in sheet order, starting at Remove Duplicates from Sorted Array** (many array problems were left unfinished). Per day: **2 problems if both are short (videos together about 30 min or less), otherwise 1.**
  - Week 6: Mon Remove Duplicates + Left Rotate by One · Tue Left Rotate by D + Move Zeros · Wed Linear Search + Union · Thu Missing Number + Max Consecutive Ones · Fri Number Appearing Once.
  - **Next (Week 7 onward, sheet order):** Longest Subarray Sum K (positives) · Longest Subarray Sum K (pos+neg) · Medium: Two Sum · Sort 0/1/2 · Majority · Kadane + print · Stock · Rearrange by Sign · Next Permutation · Leaders · Longest Consecutive · Set Matrix Zeroes · Rotate Matrix · Spiral · Count Subarray Sum K · Hard: Pascal · Majority II · 3 Sum · 4 Sum · Largest 0-Sum · XOR K · Merge Intervals · Merge Sorted Arrays · Repeating/Missing · Count Inversions · Reverse Pairs · Max Product. DSA scope still ends at Linked List.
- **Recall: no DSA for now.** Only the 10-min look-back (LLD · Kafka · SQL, in order). Week 6 covered Factory Method·K8·S8 through Adapter·K12·S12; next: Decorator·K13·S13, Facade·K14·S14, Proxy·K15·S15, then Composite·K16·S16 …
- **No Saturday/Sunday sessions** (no API weekend topics, no networking). Plans are Mon–Fri only.
- Week 6 topics: LLD Composite, Bridge, Strategy, Observer, Command · Kafka 16 retries/DLQ, 17 idempotent consumers, 18 performance, 19 outbox/CDC, 20 system design + mock · SQL 16 indexes, 17 EXPLAIN, 18 transactions/isolation, 19 locks/deadlocks, 20 mixed practice. Plan PDF: `tools/week6.py`.
- **Dec 14:** Day 16 notes done: LLD Composite (`tools/lld16.py`, story format), Kafka 16 retries/DLQ (`tools/kd16.py`, Python + Java in every code section), SQL 16 indexes (`tools/sql16.py`).
- **Dec 15:** Day 17 notes done: LLD Bridge (`tools/lld17.py`), Kafka 17 idempotent consumers (`tools/kd17.py`), SQL 17 EXPLAIN (`tools/sql17.py`).
- **Writing rule (Shreyash, Dec 15): keep the language simple** in all notes: short sentences, everyday words, explain each term the first time it appears. Day 17 notes follow this.
- **Dec 16:** Day 18 notes done: LLD Strategy (`tools/lld18.py`), Kafka 18 performance (`tools/kd18.py`), SQL 18 transactions and isolation (`tools/sql18.py`). Simple language.
- **Dec 18:** Thursday's (Dec 17) tasks were done on Fri Dec 18, so everything shifts one day. Day 19 notes done today: LLD Observer (`tools/lld19.py`), Kafka 19 outbox/CDC (`tools/kd19.py`), SQL 19 locks/deadlocks (`tools/sql19.py`). Day 20 (Command, Kafka 20 system design + mock, SQL 20 mixed practice, DSA Number Appearing Once) moves to **Mon Dec 21**; KAFKA_END set to 2026-12-21. Language internals then start Tue Dec 22.

## Week 7 (Dec 21–25), set Dec 21
- Week 7 starts with **Day 20** on Mon Dec 21 (Command · Kafka 20 · SQL 20 · DSA Number Appearing Once). Kafka ends Monday.
- **From Tue Dec 22 the Kafka 30-min slot = language internals**, one topic a day per person. Week 7: Shreyash (Python) CPython memory/refcount/GC · mutable vs immutable, shallow vs deep copy · GIL · threads vs multiprocessing vs asyncio. Akanksha (Java) JVM memory · GC · String pool and immutability · equals/hashCode. Week 8 continues the lists in section 4.
- LLD Week 7: Command, State, Template Method, Chain of Responsibility, Iterator. SQL 21 Normalization · 22 Optimistic vs pessimistic locking · 23 Hard patterns I (LC 177, 185) · 24 SQL vs NoSQL, partitioning/sharding.
- DSA Week 7 (one a day now that Medium starts): Tue Longest Subarray Sum K (both versions) · Wed Two Sum · Thu Sort 0/1/2 · Fri Majority Element. Next: Kadane + print, Stock, Rearrange by Sign ...
- **LLD look-back restarted from the basics on Dec 21 (Shreyash's ask):** OOP was covered in the first week (before SOLID, which started Nov 16). Week 7 look-back: Mon classes/objects/constructors + encapsulation ·K12·S12, Tue inheritance ·K13·S13, Wed polymorphism ·K14·S14, Thu abstraction (abstract class vs interface) ·K15·S15, Fri composition vs inheritance + UML relationships ·K16·S16. Next: SRP·K17·S17, OCP·K18·S18, LSP·K19·S19, ISP, DIP, DRY/KISS, then the patterns in order.
- Backlog: Akanksha has Day 19 left (Observer, Kafka 19, SQL 19, DSA Missing Number + Max Consecutive Ones); Shreyash did Day 19 LLD, DSA and Kafka. Fri Dec 25 is a holiday/buffer day.
- Plan PDF: `tools/week7.py` → `pdfs/Interview_Prep_Week7_Dec21-25.pdf`.

- **Dec 21:** Week 7 Day 1 notes done: LLD Command (`tools/lld20.py`, story format), Kafka 20 system design + mock (`tools/kd20.py`, last Kafka day), SQL 20 mixed practice with hints for LC 184/197/1907 (`tools/sql20.py`). Next: Day 2 (Tue Dec 22) State · internals day 1 (Python: CPython memory/refcount/GC; Java: JVM memory) · SQL 21 normalization.
- **Dec 22 change (Shreyash + Akanksha agreed):** language internals are **on hold**. From Week 7 Day 2 the former Kafka 30-min slot is **Digital Wallet project time** (Wallet service first: design doc, then code; Shreyash in Python, Akanksha in Java). LLD, DSA, SQL and the 10-min recall continue as usual. Don't make internals notes until they ask again.
- **Dec 22, later:** wallet project removed from the plan (they do it on their own). No Kafka/internals slot Tue–Fri. Recall look-back restarts: LLD from OOP basics, **Kafka from Day 5, SQL from Day 4** (Week 7: Tue K5·S4, Wed K6·S5, Thu K7·S6, Fri K8·S7; next week K9·S8 onward).
- **Dec 22:** SQL Day 21 notes (Normalization) done: `tools/sql21.py`. No Kafka notes any more (Kafka finished). Recall uses the existing Kafka Day 5 / SQL Day 4 PDFs.
- **Dec 23:** Week 7 Day 3 notes done: LLD Template Method (`tools/lld22.py`, story format; State/LLD 21 notes were never made, so make them only if asked), SQL 22 optimistic vs pessimistic locking (`tools/sql22.py`). DSA Two Sum; recall K6·S5·polymorphism.
- **Dec 24:** Week 7 Day 4 notes done: LLD Chain of Responsibility (`tools/lld23.py`), SQL 23 hard patterns I: Nth highest, top-N per group, LC 177/185 (`tools/sql23.py`). DSA Sort 0/1/2; recall K7·S6·abstraction.
