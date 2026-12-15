from common import *  # run from the tools/ folder
import os

def d_crash():
    d = Drawing(DW, 150)
    txt(d, DW/2, 140, "How the same message is processed twice (at-least-once, Day 12)", 8, NAVY, font="DVB")
    steps = [("poll()", "gets offset 42", BLUEL, NAVY), ("handle()", "charges ₹1,200", GREENL, GREEN), ("CRASH", "before commit", REDL, RED),
             ("restart", "last commit = 42", WARM, ACC), ("handle()", "charges ₹1,200 AGAIN", REDL, RED)]
    w = (DW-4*14)/5
    for i, (h, t, f, c) in enumerate(steps):
        x = i*(w+14)
        dbox(d, x, 76, w, 44, h + "\n" + t, f, c, fs=7.8, tc=c)
        if i < 4: arrow(d, x+w, 98, x+w+14, 98, GREY, w=1.1, head=4)
    txt(d, DW/2, 50, "Kafka can't know the charge happened: the offset was never committed, so it delivers offset 42 again.", 7.4, GREY)
    txt(d, DW/2, 34, "Other ways to get repeats: a rebalance mid-batch, a producer retry without idempotence, a replay from the DLQ (Day 16).", 7.2, GREY)
    txt(d, DW/2, 14, "You can't stop duplicates arriving. You can make processing them harmless: that's an idempotent consumer.", 7.8, GREEN, font="DVB")
    return d

def d_txn():
    d = Drawing(DW, 150)
    d.add(Rect(110, 40, 250, 96, rx=8, ry=8, fillColor=GREENL, strokeColor=GREEN, strokeWidth=1.2))
    txt(d, 235, 124, "ONE database transaction", 8, GREEN, font="DVB")
    dbox(d, 124, 82, 222, 30, "1. INSERT event_id INTO processed_events\n(unique key: a repeat fails here)", colors.white, GREEN, fs=7.2, tc=GREEN)
    dbox(d, 124, 46, 222, 30, "2. UPDATE orders SET status = 'paid'\n(the real work)", colors.white, GREEN, fs=7.2, tc=GREEN)
    dbox(d, 4, 74, 90, 34, "Kafka message\nevent_id E-77", BLUEL, NAVY, fs=7.4, tc=NAVY)
    arrow(d, 94, 91, 110, 91, GREY, w=1.1, head=4)
    dbox(d, 378, 74, 106, 34, "3. commit offset\n(after the DB commit)", WARM, ACC, fs=7.2, tc=ACC)
    arrow(d, 360, 91, 378, 91, GREY, w=1.1, head=4)
    txt(d, DW/2, 22, "Both writes succeed together or not at all. A crash before step 3 means a redelivery, and step 1 says “already done”.", 7.2, GREY)
    txt(d, DW/2, 8, "Committing the offset late is fine; committing it before the DB commit is not.", 7.2, GREY)
    return d

s = [Paragraph("Kafka Day 17", title),
     Paragraph("Idempotent consumers  ·  Why duplicates happen  ·  Dedupe table in the same transaction  ·  Upserts and version checks  ·  Idempotency keys for external calls  ·  Kafka transactions (exactly-once)", sub), Spacer(1, 8),
     box("<b>Today's goal:</b> make every consumer safe to run twice on the same message. Kafka sometimes delivers a message more than once (Day 12), "
         "and retries and DLQ replays (Day 16) add more repeats. Today: four ways to handle this, when to use each, and code in <b>Python and Java</b>. "
         "Interviewers ask about this a lot.", bg=LIGHT, bar=NAVY), Spacer(1, 6)]

s += [KeepTogether([Paragraph("1. Duplicates will happen", h1n), frame(d_crash()),
       Paragraph("Figure 1: Processing succeeded, committing didn't. Kafka redelivers, and a naive consumer charges the customer twice.", cap)]), Spacer(1, 4),
      box("<b>Idempotent</b> = doing it twice gives the same result as doing it once.<br/>“Set status to paid” is idempotent: twice, it's still paid.<br/>“Add ₹1,200 to the balance” is not: twice, it adds ₹2,400.", bg=WARM, bar=ACC)]

s += [Paragraph("2. Four ways to make a handler idempotent", h1),
      table([["Technique", "How", "Use when"],
             ["Already safe", "SET status = 'paid', DELETE ... WHERE id = ?", "The write sets a value instead of adding to it"],
             ["Dedupe table", "Save each event_id in a table with a unique key, in the <b>same DB transaction</b> as the work. If it's already there, skip", "Most cases: payments, stock, balances"],
             ["Upsert with a version", "Write the new state only if its version is newer than the saved one", "Keeping the latest status of something"],
             ["Idempotency key", "Send the same key to the payment gateway on every retry", "Calling another system (payment gateway, API)"]],
            [38*mm, 72*mm, W-110*mm]), Spacer(1, 4),
      Paragraph("<b>Which ID to use:</b> an event_id that the producer creates (a UUID), not the Kafka offset. When a message is replayed from the DLQ or sent again, it gets a new offset, but the event_id stays the same.", small)]

s += [KeepTogether([Paragraph("3. The dedupe table, in the same transaction", h1n), frame(d_txn()), Paragraph("Figure 2: The dedupe record and the real change are committed together; only then is the Kafka offset committed.", cap)]), Spacer(1, 4),
      code("CREATE TABLE processed_events (\n  consumer     TEXT        NOT NULL,       -- 'payment-svc': each service tracks its own\n  event_id     TEXT        NOT NULL,\n"
           "  processed_at TIMESTAMPTZ NOT NULL DEFAULT now(),\n  PRIMARY KEY (consumer, event_id)\n);"), Spacer(1, 4),
      KeepTogether([Paragraph("<b>Python (psycopg 3)</b>", h3),
      code("def handle(conn, event):\n    with conn.transaction():                     # BEGIN ... COMMIT (or ROLLBACK on error)\n        cur = conn.execute(\n            \"INSERT INTO processed_events (consumer, event_id) VALUES (%s, %s) \"\n"
           "            \"ON CONFLICT DO NOTHING\", (\"payment-svc\", event[\"event_id\"]))\n        if cur.rowcount == 0:\n            return                               # seen before: do nothing\n"
           "        conn.execute(\"UPDATE orders SET status = 'paid', paid_at = now() \"\n                     \"WHERE id = %s\", (event[\"order_id\"],))\n\n"
           "# poll loop (Day 15/16): the DB transaction commits inside handle(), then:\nhandle(conn, json.loads(msg.value()))\nconsumer.commit(message=msg, asynchronous=False)")]),
      KeepTogether([Paragraph("<b>Java (JDBC)</b>", h3),
      code("void handle(Connection db, JsonNode event) throws SQLException {\n    db.setAutoCommit(false);\n    try (PreparedStatement mark = db.prepareStatement(\n             \"INSERT INTO processed_events (consumer, event_id) VALUES (?, ?) \"\n"
           "             + \"ON CONFLICT DO NOTHING\");\n         PreparedStatement pay = db.prepareStatement(\n             \"UPDATE orders SET status = 'paid', paid_at = now() WHERE id = ?\")) {\n"
           "        mark.setString(1, \"payment-svc\");\n        mark.setString(2, event.get(\"event_id\").asText());\n        if (mark.executeUpdate() == 0) {          // seen before\n            db.rollback();\n            return;\n        }\n"
           "        pay.setString(1, event.get(\"order_id\").asText());\n        pay.executeUpdate();\n        db.commit();                              // both rows, or neither\n    } catch (SQLException e) {\n        db.rollback();\n        throw e;\n    }\n}\n\n"
           "// poll loop: handle(db, json.readTree(r.value())); then consumer.commitSync();")]),
      Paragraph("<b>MySQL:</b> use INSERT IGNORE (or INSERT ... ON DUPLICATE KEY UPDATE event_id = event_id) instead of ON CONFLICT DO NOTHING. "
                "<b>Spring:</b> put both statements in one @Transactional method.", small), Spacer(1, 3),
      box("<b>Why not “check first, then insert”?</b> If you SELECT first, process, and INSERT at the end, two consumers (for example during a rebalance) can both see “not found” and both charge. "
          "Inserting <b>first</b>, with a <b>unique key</b>, in the same transaction fixes this: the database only lets one of them in.", bg=REDL, bar=RED)]

s += [Paragraph("4. Upsert with a version: keeping the latest state", h1),
      Paragraph("If you only keep the <b>latest state</b> (for example, an order-status table), you don't need a dedupe table. Just save the new state only if it's <b>newer</b> than the saved one. "
                "This also fixes events that arrive in the wrong order after retries (Day 16).", body), Spacer(1, 3),
      code("INSERT INTO order_status (order_id, status, version)\nVALUES ($1, $2, $3)\nON CONFLICT (order_id) DO UPDATE\n  SET status = EXCLUDED.status, version = EXCLUDED.version\n"
           "  WHERE order_status.version < EXCLUDED.version;   -- old or repeated event: no change"), Spacer(1, 3),
      KeepTogether([Paragraph("<b>Python</b>", h3),
      code("UPSERT = \"\"\"INSERT INTO order_status (order_id, status, version) VALUES (%s, %s, %s)\n            ON CONFLICT (order_id) DO UPDATE\n            SET status = EXCLUDED.status, version = EXCLUDED.version\n"
           "            WHERE order_status.version < EXCLUDED.version\"\"\"\n\ndef on_status(conn, e):\n    with conn.transaction():\n        conn.execute(UPSERT, (e[\"order_id\"], e[\"status\"], e[\"version\"]))\n"
           "    # rowcount 0 = we already had this version or a newer one: fine")]),
      KeepTogether([Paragraph("<b>Java</b>", h3),
      code("static final String UPSERT = \"\"\"\n    INSERT INTO order_status (order_id, status, version) VALUES (?, ?, ?)\n    ON CONFLICT (order_id) DO UPDATE\n    SET status = EXCLUDED.status, version = EXCLUDED.version\n"
           "    WHERE order_status.version < EXCLUDED.version\"\"\";\n\nvoid onStatus(Connection db, JsonNode e) throws SQLException {\n    // one statement, so auto-commit is fine\n    try (PreparedStatement ps = db.prepareStatement(UPSERT)) {\n"
           "        ps.setString(1, e.get(\"order_id\").asText());\n        ps.setString(2, e.get(\"status\").asText());\n        ps.setLong(3, e.get(\"version\").asLong());\n        ps.executeUpdate();          // 0 rows = old or repeated event\n    }\n}")]),
      Paragraph("The producer must send a version number that only goes up (a counter, or updated_at). Without it, you can't tell which event is newer.", small)]

s += [Paragraph("5. Side effects outside your database: idempotency keys", h1),
      Paragraph("Your database transaction can't include a call to the payment gateway. If you call the gateway and then crash, the retry calls it again. "
                "Most payment APIs accept an <b>Idempotency-Key</b> header. They remember the key, and for a repeat they return the first result instead of charging again.", body), Spacer(1, 3),
      KeepTogether([Paragraph("<b>Python (requests)</b>", h3),
      code("def charge(event):\n    resp = requests.post(\n        f\"{GATEWAY}/v1/charges\",\n        json={\"order_id\": event[\"order_id\"], \"amount\": event[\"amount_paise\"]},\n"
           "        # same key on every retry:\n        headers={\"Idempotency-Key\": f\"charge-{event['event_id']}\"},\n        timeout=10)\n"
           "    if resp.status_code >= 500 or resp.status_code == 429:\n        raise TransientError(resp.text)   # retried later, same key\n    resp.raise_for_status()\n    return resp.json()")]),
      KeepTogether([Paragraph("<b>Java (java.net.http)</b>", h3),
      code("HttpRequest req = HttpRequest.newBuilder(URI.create(GATEWAY + \"/v1/charges\"))\n    .header(\"Content-Type\", \"application/json\")\n"
           "    // same key on every retry:\n    .header(\"Idempotency-Key\", \"charge-\" + event.get(\"event_id\").asText())\n    .timeout(Duration.ofSeconds(10))\n"
           "    .POST(HttpRequest.BodyPublishers.ofString(json.writeValueAsString(body)))\n    .build();\nHttpResponse<String> resp = http.send(req, HttpResponse.BodyHandlers.ofString());\n"
           "if (resp.statusCode() >= 500 || resp.statusCode() == 429)\n    throw new TransientException(resp.body());   // retry with the same key")]),
      Paragraph("If an API has no idempotency key: save “charge started for E-77” in your DB <b>before</b> calling it. On a repeat, first ask the API whether that charge already exists.", small)]

s += [Paragraph("6. Kafka transactions: exactly-once, but only Kafka to Kafka", h1),
      Paragraph("If a service reads from one topic and writes to another (orders → invoices), Kafka can save the new messages <b>and</b> the consumer offsets together, all or nothing. "
                "Readers set <b>isolation.level=read_committed</b> so they never see half-done work. "
                "<b>But</b> this only covers Kafka. Your database and HTTP calls are not included, so they still need sections 3–5.", body), Spacer(1, 3),
      KeepTogether([Paragraph("<b>Python (confluent-kafka)</b>", h3),
      code("# a transactional.id also turns on the idempotent producer\np = Producer({\"bootstrap.servers\": BOOT, \"transactional.id\": \"invoice-svc-1\"})\nc = Consumer({\"bootstrap.servers\": BOOT, \"group.id\": \"invoice-svc\",\n"
           "              \"enable.auto.commit\": False, \"isolation.level\": \"read_committed\"})\np.init_transactions()\nc.subscribe([\"orders\"])\n\nwhile running:\n    msg = c.poll(1.0)\n    if msg is None or msg.error():\n        continue\n"
           "    p.begin_transaction()\n    p.produce(\"invoices\", key=msg.key(), value=make_invoice(msg.value()))\n"
           "    p.send_offsets_to_transaction(c.position(c.assignment()), c.consumer_group_metadata())\n    p.commit_transaction()        # output + input offset, together\n"
           "    # on error: p.abort_transaction() and the message is read again")]),
      KeepTogether([Paragraph("<b>Java</b>", h3),
      code("producerProps.put(ProducerConfig.TRANSACTIONAL_ID_CONFIG, \"invoice-svc-1\");\nconsumerProps.put(ConsumerConfig.ISOLATION_LEVEL_CONFIG, \"read_committed\");\nconsumerProps.put(ConsumerConfig.ENABLE_AUTO_COMMIT_CONFIG, false);\n\n"
           "producer.initTransactions();\nwhile (running) {\n    ConsumerRecords<String, String> recs = consumer.poll(Duration.ofSeconds(1));\n    if (recs.isEmpty()) continue;\n    producer.beginTransaction();\n    try {\n"
           "        Map<TopicPartition, OffsetAndMetadata> offsets = new HashMap<>();\n        for (ConsumerRecord<String, String> r : recs) {\n            producer.send(new ProducerRecord<>(\"invoices\", r.key(), makeInvoice(r.value())));\n"
           "            offsets.put(new TopicPartition(r.topic(), r.partition()),\n                        new OffsetAndMetadata(r.offset() + 1));\n        }\n"
           "        producer.sendOffsetsToTransaction(offsets, consumer.groupMetadata());\n        producer.commitTransaction();    // all or nothing\n"
           "    } catch (KafkaException e) {\n        producer.abortTransaction();     // batch is re-read; outputs never become visible\n    }\n}")]),
      Paragraph("Kafka Streams turns all of this on with one setting: <b>processing.guarantee=exactly_once_v2</b>.", small)]

s += [KeepTogether([Paragraph("7. Practical details", h1n),
      table([["Question", "Answer"],
             ["How long do I keep processed_events?", "Longer than a message could ever come back: the topic's retention plus your DLQ replay time (say 30 days). Delete older rows with a daily job"],
             ["Where does event_id come from?", "The producer creates it once (a UUID) when the event happens. It never changes on retries or replays"],
             ["One dedupe table per service?", "Yes, keyed by (consumer, event_id): the payment service and the email service each need to process the same event once"],
             ["What about sending emails?", "Save “email sent for E-77” in the dedupe table, or use the provider's idempotency key. Many teams accept a rare duplicate email"],
             ["Can I dedupe in Redis instead?", "Only if the work is also in Redis. Redis and Postgres can't be saved in one transaction, so a crash between them breaks it"]],
            [46*mm, W-46*mm])])]

Q = [("What is an idempotent consumer and why do you need one with Kafka?",
      "A consumer that gives the same result whether a message arrives once or many times. Kafka can deliver a message more than once: after a crash before the commit, a rebalance, a producer retry or a DLQ replay. Without this, you get double charges or wrong stock counts.",
      "Very common", "“How exactly do you make it idempotent?” (Dedupe table in the same transaction, keyed by a producer-generated event id.)"),
     ("How does the dedupe-table approach work, and why must it be in the same transaction?",
      "Insert the event id into a table with a unique key, in the same transaction as the real change. If the insert fails because the id exists, it's a repeat: skip it. The same transaction matters because then both are saved together or not at all; if they were separate, a crash in between would lose the work or repeat it. Commit the Kafka offset after the DB commit.",
      "Very common", None),
     ("Does Kafka's exactly-once solve this?",
      "Only when you read from Kafka and write back to Kafka. Then the new messages and the offsets are saved together, and read_committed readers ignore anything that failed. Database writes and API calls are not covered, so they still need the techniques above.",
      "Common", None),
     ("Why not use the Kafka offset as the dedupe key?",
      "The same event can come back with a different offset (sent again, replayed from the DLQ, or copied to another topic). The event id from the producer stays the same.",
      "Common", None),
     ("How do you avoid double charges when calling a payment gateway?",
      "Send an idempotency key based on the event id with every attempt. The gateway sees the same key and returns the first result instead of charging again. If the API has no such key, save the attempt in your DB first and check with the provider before retrying.",
      "Common", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("8. Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

S = [("After a rebalance, some customers were charged twice. The consumer checks “SELECT … FROM processed_events” before processing and inserts the event id afterwards.",
      "Check-then-insert has a race: during the rebalance two consumers held the same messages for a moment, both saw “not processed” and both charged. Fix: insert the event id first, under a unique key, in the same transaction as the work, so the database lets only one through. Add the gateway's idempotency key so even the external call can't double-charge.", None),
     ("A stock-reservation consumer does UPDATE stock SET qty = qty - 1. A DLQ replay ran yesterday and stock counts are now wrong.",
      "qty - 1 isn't idempotent, and the replayed events were applied a second time. Add a processed_events check in the same transaction (keyed by event id, which the replay keeps), or store reservations as rows keyed by (order_id, sku) so applying one twice is a no-op. Then recount stock from the reservations.", None),
     ("The order-status read model sometimes shows “shipped” going back to “paid”.",
      "Events arrived out of order (retries, Day 16) and the consumer overwrote newer state with older. Upsert with a version: only update when the stored version is lower than the event's.", None)]
for i, (q, a, f) in enumerate(S, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("9. Situation-based scenarios", h1n), Paragraph("Answer as <b>problem → solution → trade-off</b>.", small), Spacer(1, 4), qa(i, q, a, f)]))
    else:
        s.append(qa(i, q, a, f))

quiz = [("Is “SET status = 'paid'” idempotent?", "Yes. “qty = qty - 1” isn't."),
        ("Dedupe key: Kafka offset or event_id?", "event_id, created by the producer."),
        ("Dedupe insert and work: same transaction?", "Yes, always."),
        ("Commit the offset before or after the DB commit?", "After."),
        ("Does Kafka exactly-once cover DB writes?", "No, only Kafka-to-Kafka."),
        ("How to stop a double charge at the gateway?", "An idempotency key on every attempt.")]
s += [KeepTogether([Paragraph("10. Self-check quiz", h1n), Paragraph("Cover the answers and test yourself.", small), Spacer(1, 3),
                    table([["Question", "Answer (cover this column first)"]]+[[a, b] for a, b in quiz], [W*0.58, W*0.42])])]

s += [KeepTogether([Paragraph("11. Recap", h1n),
    table([["Remember", "In one line"],
           ["Duplicates", "Always possible: crash before commit, rebalance, retries, DLQ replay"],
           ["Dedupe table", "Unique (consumer, event_id), inserted first, same DB transaction as the work"],
           ["Then", "Commit the Kafka offset after the DB commit"],
           ["Latest state", "Upsert WHERE stored version &lt; new version"],
           ["External calls", "Idempotency key from the event id on every attempt"],
           ["Exactly-once", "Kafka transactions + read_committed, Kafka-to-Kafka only"],
           ["Clean-up", "Keep dedupe rows longer than retention + replay window"]], [36*mm, W-36*mm]), Spacer(1, 8),
    box("<b>Next warm-up recall:</b> draw Figure 2 from memory and say why the insert comes first.<br/>"
        "<b>Next: Kafka Day 18</b>: performance: batching, compression, partition count, consumer throughput and lag.", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "Kafka_Day17_Idempotent_Consumers.pdf")
build(out, "Kafka Day 17 · Idempotent Consumers", s)
print(preview(out, "/tmp/k17"))
