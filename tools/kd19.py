from common import *  # run from the tools/ folder
import os

def d_dual():
    d = Drawing(DW, 150)
    half = DW/2-8
    for k, (title_, steps, bad) in enumerate([
            ("Save to DB, then send to Kafka", [("1. INSERT order", GREENL, GREEN), ("2. CRASH", REDL, RED), ("3. send event (never happens)", FADE, GREY)],
             "Order saved, but no event. Payment and email never hear about it."),
            ("Send to Kafka, then save to DB", [("1. send OrderCreated", GREENL, GREEN), ("2. INSERT fails (DB error)", REDL, RED), ("3. ROLLBACK", FADE, GREY)],
             "Event sent for an order that doesn't exist. Payment charges a ghost order.")]):
        x0 = k*(half+16)
        d.add(Rect(x0, 4, half, 140, rx=6, ry=6, fillColor=colors.white, strokeColor=LINE))
        txt(d, x0+half/2, 128, title_, 8, NAVY, font="DVB")
        for i, (t, f, c) in enumerate(steps):
            dbox(d, x0+20, 92-i*30, half-40, 24, t, f, c, fs=7.2, tc=c)
        a_, b_ = bad.split(". ", 1)
        txt(d, x0+half/2, 22, a_ + ".", 6.8, RED)
        txt(d, x0+half/2, 11, b_, 6.8, RED)
    return d

def d_outbox():
    d = Drawing(DW, 170)
    d.add(Rect(8, 54, 200, 104, rx=8, ry=8, fillColor=GREENL, strokeColor=GREEN, strokeWidth=1.2))
    txt(d, 108, 146, "ONE database transaction", 8, GREEN, font="DVB")
    dbox(d, 20, 104, 176, 30, "INSERT INTO orders ...", colors.white, GREEN, fs=7.4, tc=GREEN)
    dbox(d, 20, 64, 176, 30, "INSERT INTO outbox (event)", colors.white, GREEN, fs=7.4, tc=GREEN)
    dbox(d, 246, 86, 110, 44, "Relay\n(polling job or\nDebezium CDC)", PURPL, PURP, fs=7.2, tc=PURP)
    arrow(d, 196, 79, 246, 100, GREY, w=1.1, head=4)
    txt(d, 226, 62, "reads new", 6.6, GREY)
    txt(d, 226, 53, "outbox rows", 6.6, GREY)
    dbox(d, 390, 92, 90, 32, "Kafka topic\norder.events", BLUEL, NAVY, fs=7.2, tc=NAVY)
    arrow(d, 356, 108, 390, 108, GREY, w=1.1, head=4)
    txt(d, DW/2, 34, "The order and its event are saved together, or not at all. The relay then sends each event to Kafka,", 7.2, GREY)
    txt(d, DW/2, 22, "and keeps retrying until it succeeds. So every saved order gets its event: at least once.", 7.2, GREY)
    txt(d, DW/2, 6, "At least once means consumers must be idempotent (Day 17).", 7.4, GREEN, font="DVB")
    return d

s = [Paragraph("Kafka Day 19", title),
     Paragraph("The outbox pattern and change data capture (CDC)  ·  The dual-write problem  ·  Writing events in the same transaction  ·  A polling relay  ·  Debezium  ·  Ordering and clean-up", sub), Spacer(1, 8),
     box("<b>Today's goal:</b> solve one of the most common real problems with Kafka: how to save something to the database <b>and</b> publish an event about it, without ever getting one without the other. "
         "Code is in <b>Python and Java</b>. This builds on Day 17 (idempotent consumers) and SQL Day 18 (transactions).", bg=LIGHT, bar=NAVY), Spacer(1, 6)]

s += [KeepTogether([Paragraph("1. The dual-write problem", h1n),
      Paragraph("When a customer places an order, the Order service must do two things: <b>save the order</b> in its database, and <b>publish OrderCreated</b> to Kafka. "
                "These are two different systems, and they can't be put in one transaction. Whichever you do first, a crash in between leaves them out of step:", body), Spacer(1, 3),
      frame(d_dual()), Paragraph("Figure 1: Writing to two systems one after the other. A failure between the two writes leaves them disagreeing.", cap)]), Spacer(1, 4),
      table([["Tempting fix", "Why it doesn't work"],
             ["Send to Kafka inside the DB transaction, before COMMIT", "The send succeeds, then the COMMIT fails: the event is out, but the order isn't saved"],
             ["Retry the Kafka send if it fails", "Doesn't help if the service crashes; the retry is lost with it"],
             ["Kafka transactions (Day 17)", "They only cover Kafka. The database isn't part of them"]],
            [70*mm, W-70*mm])]

s += [KeepTogether([Paragraph("2. The outbox pattern", h1), frame(d_outbox()),
       Paragraph("Figure 2: Write the event into an outbox table in the same transaction as the order. A separate relay moves it to Kafka.", cap)]), Spacer(1, 4),
      box("<b>The idea:</b> don't write to Kafka from the request at all. Instead, save the event as a row in an <b>outbox</b> table, in the <b>same database transaction</b> as the order. "
          "Now the database guarantees both are saved or neither is. A separate <b>relay</b> reads new outbox rows and publishes them to Kafka.", bg=GREENL, bar=GREEN)]

s += [Paragraph("3. The outbox table and the write side", h1),
      code("CREATE TABLE outbox (\n  id            UUID PRIMARY KEY,      -- also the event_id (Day 17)\n"
           "  aggregatetype TEXT NOT NULL,         -- 'order'\n"
           "  aggregateid   TEXT NOT NULL,         -- 'ORD-1001': the Kafka key\n  type          TEXT NOT NULL,         -- 'OrderCreated'\n"
           "  payload       JSONB NOT NULL,\n  created_at    TIMESTAMPTZ NOT NULL DEFAULT now(),\n  sent_at       TIMESTAMPTZ            -- set by the polling relay\n);\n"
           "-- column names match Debezium's defaults (section 5)\n"
           "-- partial index (SQL Day 16): only unsent rows\nCREATE INDEX outbox_unsent ON outbox (created_at) WHERE sent_at IS NULL;"), Spacer(1, 4),
      KeepTogether([Paragraph("<b>Python (psycopg 3): save the order and its event together</b>", h3),
      code("def place_order(conn, order):\n    event_id = str(uuid.uuid4())\n    with conn.transaction():          # one transaction\n"
           "        conn.execute(\"INSERT INTO orders (id, customer_id, amount_paise, status) \"\n                     \"VALUES (%s, %s, %s, 'CREATED')\",\n"
           "                     (order[\"id\"], order[\"customer_id\"], order[\"amount_paise\"]))\n"
           "        conn.execute(\"INSERT INTO outbox (id, aggregatetype, aggregateid, type, payload) \"\n                     \"VALUES (%s, 'order', %s, 'OrderCreated', %s)\",\n"
           "                     (event_id, order[\"id\"], Jsonb({**order, \"event_id\": event_id})))\n    # no Kafka call here at all")]),
      KeepTogether([Paragraph("<b>Java (Spring + JdbcTemplate)</b>", h3),
      code("@Transactional                                   // one transaction for both inserts\npublic void placeOrder(Order o) throws JsonProcessingException {\n    String eventId = UUID.randomUUID().toString();\n"
           "    jdbc.update(\"INSERT INTO orders (id, customer_id, amount_paise, status) \"\n                + \"VALUES (?, ?, ?, 'CREATED')\", o.id(), o.customerId(), o.amountPaise());\n"
           "    String payload = json.writeValueAsString(Map.of(\n        \"event_id\", eventId, \"order_id\", o.id(), \"amount_paise\", o.amountPaise()));\n"
           "    jdbc.update(\"INSERT INTO outbox (id, aggregatetype, aggregateid, type, payload) \"\n                + \"VALUES (?::uuid, 'order', ?, 'OrderCreated', ?::jsonb)\",\n                eventId, o.id(), payload);\n"
           "    // no KafkaTemplate.send() here\n}")])]

s += [Paragraph("4. Relay option A: a polling publisher", h1),
      Paragraph("A small loop (in the same service or its own process) reads unsent rows, publishes them, waits for Kafka to confirm, then marks them sent. "
                "<b>FOR UPDATE SKIP LOCKED</b> lets several relay copies run without picking the same rows (SQL Day 19).", body), Spacer(1, 3),
      KeepTogether([Paragraph("<b>Python</b>", h3),
      code("FETCH = \"\"\"SELECT id, aggregateid, type, payload FROM outbox\n           WHERE sent_at IS NULL ORDER BY created_at\n           LIMIT 100 FOR UPDATE SKIP LOCKED\"\"\"\n\n"
           "producer = Producer({\"bootstrap.servers\": BOOT, \"enable.idempotence\": True, \"acks\": \"all\"})\n\n"
           "while running:\n    with conn.transaction():\n        rows = conn.execute(FETCH).fetchall()\n        for oid, key, etype, payload in rows:\n"
           "            producer.produce(\"order.events\", key=key, value=json.dumps(payload),\n                headers={\"event_type\": etype, \"event_id\": str(oid)})\n"
           "        if producer.flush(10) > 0:              # something wasn't confirmed\n            raise RuntimeError(\"Kafka didn't confirm; roll back and try again\")\n"
           "        sent_ids = [r[0] for r in rows]\n        conn.execute(\"UPDATE outbox SET sent_at = now() WHERE id = ANY(%s)\", (sent_ids,))\n    if not rows:\n        time.sleep(0.5)                         # nothing to send: wait a bit")]),
      KeepTogether([Paragraph("<b>Java</b>", h3),
      code("@Scheduled(fixedDelay = 500)\n@Transactional\npublic void relay() throws Exception {\n    List<Map<String, Object>> rows = jdbc.queryForList(\n"
           "        \"SELECT id, aggregateid, type, payload::text AS payload FROM outbox \" +\n        \"WHERE sent_at IS NULL ORDER BY created_at LIMIT 100 FOR UPDATE SKIP LOCKED\");\n\n"
           "    List<Future<RecordMetadata>> sends = new ArrayList<>();\n    for (Map<String, Object> r : rows) {\n"
           "        ProducerRecord<String, String> rec = new ProducerRecord<>(\"order.events\",\n                (String) r.get(\"aggregateid\"), (String) r.get(\"payload\"));\n"
           "        rec.headers().add(\"event_type\", ((String) r.get(\"type\")).getBytes());\n        sends.add(producer.send(rec));\n    }\n"
           "    // wait until Kafka confirms every send\n    for (Future<RecordMetadata> f : sends) f.get(10, TimeUnit.SECONDS);\n\n"
           "    for (Map<String, Object> r : rows)\n        jdbc.update(\"UPDATE outbox SET sent_at = now() WHERE id = ?\", r.get(\"id\"));\n}")]),
      Paragraph("<b>What if it crashes after publishing but before marking rows sent?</b> The rows are sent again next time. That's why it's <b>at least once</b>, "
                "and why consumers dedupe on event_id (Day 17).", small)]

s += [Paragraph("5. Relay option B: change data capture (CDC) with Debezium", h1),
      Paragraph("Every database keeps a log of all changes for crash recovery and replication: PostgreSQL's <b>WAL</b>, MySQL's <b>binlog</b>. "
                "<b>CDC</b> tools read that log and turn each change into a Kafka message. <b>Debezium</b> is the most used one; it runs inside <b>Kafka Connect</b>. "
                "It sees each new outbox row as soon as the transaction commits, with no polling queries on your tables.", body), Spacer(1, 3),
      code("{\n  \"name\": \"orders-outbox\",\n  \"config\": {\n    \"connector.class\": \"io.debezium.connector.postgresql.PostgresConnector\",\n"
           "    \"database.hostname\": \"postgres\",\n    \"database.port\": \"5432\",\n    \"database.user\": \"debezium\",\n    \"database.password\": \"${file:/secrets/db.properties:password}\",\n"
           "    \"database.dbname\": \"shop\",\n    \"plugin.name\": \"pgoutput\",\n    \"topic.prefix\": \"shop\",\n    \"table.include.list\": \"public.outbox\",\n\n"
           "    \"transforms\": \"outbox\",\n    \"transforms.outbox.type\": \"io.debezium.transforms.outbox.EventRouter\",\n"
           "    \"transforms.outbox.route.topic.replacement\": \"${routedByValue}.events\"\n  }\n}"), Spacer(1, 2),
      Paragraph("<i>A Kafka Connect config, posted to Connect's REST API. The <b>EventRouter</b> uses the outbox columns: aggregatetype picks the topic (order → order.events), "
                "aggregateid becomes the key, payload becomes the value.</i>", small), Spacer(1, 4),
      table([["", "Polling relay", "CDC (Debezium)"],
             ["Setup", "A small loop in your code", "Kafka Connect + Debezium + DB settings (logical replication on)"],
             ["Delay", "Up to the poll interval (e.g. 0.5 s)", "Usually well under a second"],
             ["Load on the DB", "Repeated queries on the outbox table", "Reads the log; no queries on your tables"],
             ["Outbox clean-up", "Keep rows until sent, then delete old ones", "Rows can be deleted right after insert (the log already has them)"],
             ["Good for", "Small teams, simple setups, getting started", "Many services, high volume, a platform team"]],
            [26*mm, (W-26*mm)/2, (W-26*mm)/2])]

s += [KeepTogether([Paragraph("6. Getting the details right", h1n),
      table([["Topic", "What to do"],
             ["Order of events", "Use the order id (aggregateid) as the Kafka key so all events for one order go to one partition. The relay reads in created_at order"],
             ["Event id", "Use the outbox row's id as event_id. It never changes, even if the relay sends the row twice"],
             ["Outbox growing forever", "Polling: a daily job deletes rows sent more than 7 days ago. CDC: delete right after insert, or the same daily job"],
             ["What goes in the payload", "Everything consumers need (order id, amounts, status), so they don't have to call back to the Order service"],
             ["Schema changes", "Add fields, don't rename or remove them (the Day 5 schema rules)"]],
            [36*mm, W-36*mm])])]

Q = [("What is the dual-write problem and how does the outbox pattern solve it?",
      "A service must update its database and publish an event, but the two can't share one transaction, so a crash between them leaves one done and the other not. The outbox pattern writes the event into an outbox table in the same database transaction as the business change, then a separate relay (a polling job or CDC) publishes outbox rows to Kafka. Every committed change gets its event, at least once.",
      "Very common", "“Can events be duplicated?” (Yes, the relay can send a row twice after a crash, so consumers must be idempotent.)"),
     ("What is CDC and what is Debezium?",
      "Change data capture: reading the database's own change log (PostgreSQL WAL, MySQL binlog) and turning each change into an event. Debezium is an open-source CDC tool that runs on Kafka Connect and publishes those changes to Kafka; its outbox EventRouter turns outbox rows into clean events.",
      "Common", None),
     ("Polling relay vs CDC: which would you pick?",
      "Polling is simple and needs no extra infrastructure, at the cost of small delays and repeated queries. CDC has lower delay and no load from polling, but needs Kafka Connect, Debezium and database log settings. Start with polling; move to CDC when volume or the number of services grows.",
      "Common", None),
     ("Why not just publish to Kafka inside the database transaction?",
      "The Kafka send can succeed and then the commit fail (or the other way round). Kafka and the database don't share a transaction, so there's always a gap.",
      "Common", None),
     ("How do you keep events for one order in order?",
      "Use the order id as the Kafka key so they land in one partition, and have the relay send rows in the order they were created. Consumers can also use a version number to ignore older events (Day 17).",
      "Good to know", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("7. Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

S = [("Some orders are in the database with status CREATED, but the payment service never charged them. The code saves the order, then calls kafkaTemplate.send().",
      "The dual-write problem: the service crashed or the send failed after the commit. Move to the outbox pattern so the event is saved with the order. To repair the past: find CREATED orders with no matching event and write outbox rows for them.", None),
     ("After adding the outbox, the payment service sometimes gets the same OrderCreated twice.",
      "Expected: the relay can resend a row after a crash. Make the payment consumer idempotent with a dedupe table keyed by event_id, which is the outbox row's id (Day 17). Don't try to make the relay exactly-once.", None),
     ("The outbox table has 80 million rows and the polling query is getting slow.",
      "Sent rows are never deleted. Add a daily job to delete rows sent more than a few days ago (in small batches), make sure the partial index on unsent rows exists, or switch to CDC and delete rows right after insert.", None)]
for i, (q, a, f) in enumerate(S, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("8. Situation-based scenarios", h1n), Paragraph("Answer as <b>problem → solution → trade-off</b>.", small), Spacer(1, 4), qa(i, q, a, f)]))
    else:
        s.append(qa(i, q, a, f))

quiz = [("Can a DB transaction include a Kafka send?", "No. That's the dual-write problem."),
        ("Where does the outbox row get written?", "In the same DB transaction as the order."),
        ("Is the outbox relay exactly-once?", "No, at least once: consumers dedupe."),
        ("What does Debezium read?", "The DB's change log (WAL / binlog)."),
        ("What should the Kafka key be?", "The order id (aggregateid)."),
        ("Why FOR UPDATE SKIP LOCKED in the relay?", "So relay copies don't take the same rows.")]
s += [KeepTogether([Paragraph("9. Self-check quiz", h1n), Paragraph("Cover the answers and test yourself.", small), Spacer(1, 3),
                    table([["Question", "Answer (cover this column first)"]]+[[a, b] for a, b in quiz], [W*0.58, W*0.42])])]

s += [KeepTogether([Paragraph("10. Recap", h1n),
    table([["Remember", "In one line"],
           ["Dual write", "DB + Kafka can't share a transaction; a crash between them breaks things"],
           ["Outbox", "Save the event as a row in the same DB transaction as the change"],
           ["Relay", "Polling job (simple) or Debezium CDC (log-based, faster)"],
           ["Delivery", "At least once → consumers dedupe on event_id (Day 17)"],
           ["Order", "Key by order id; relay sends in created order"],
           ["Clean-up", "Delete old sent rows; with CDC, delete right away"]], [32*mm, W-32*mm]), Spacer(1, 8),
    box("<b>Next warm-up recall:</b> draw Figure 2 and explain why the event is not sent from the request itself.<br/>"
        "<b>Next: Kafka Day 20 (last Kafka day)</b>: Kafka in a system design, end to end, plus a 10-question mock interview.", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "Kafka_Day19_Outbox_and_CDC.pdf")
build(out, "Kafka Day 19 · Outbox Pattern and CDC", s)
print(preview(out, "/tmp/k19"))
