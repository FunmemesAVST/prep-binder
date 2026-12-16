from common import *  # run from the tools/ folder
import os

def d_batch():
    d = Drawing(DW, 160)
    txt(d, DW/2, 150, "Batching: the producer waits a few ms to fill a box, then sends the whole box", 8, NAVY, font="DVB")
    # left: no batching
    txt(d, 115, 128, "linger.ms = 0 (send at once)", 7.6, RED, font="DVB")
    for i in range(6):
        y = 104 - i*14
        dbox(d, 20, y, 40, 11, "msg", BLUEL, NAVY, fs=6.4, tc=NAVY, bold=False)
        arrow(d, 60, y+5.5, 170, y+5.5, RED, w=0.7, head=3)
    dbox(d, 170, 32, 44, 84, "broker", FADE, GREY, fs=7.2, tc=GREY)
    txt(d, 115, 18, "6 requests, 6 round trips", 7, RED)
    # right: batching
    x0 = DW/2+20
    txt(d, x0+105, 128, "linger.ms = 10 (fill a batch first)", 7.6, GREEN, font="DVB")
    d.add(Rect(x0, 36, 70, 84, rx=4, ry=4, fillColor=GREENL, strokeColor=GREEN))
    for i in range(6):
        dbox(d, x0+8, 104-i*13, 54, 10, "msg", BLUEL, NAVY, fs=6.2, tc=NAVY, bold=False)
    txt(d, x0+35, 26, "one batch, compressed", 6.8, GREEN)
    arrow(d, x0+70, 78, x0+160, 78, GREEN, w=1.6, head=5)
    dbox(d, x0+160, 32, 44, 84, "broker", FADE, GREY, fs=7.2, tc=GREY)
    txt(d, x0+105, 18, "1 request; a few ms later, much more per second", 7, GREEN)
    return d

def d_parts():
    d = Drawing(DW, 130)
    txt(d, DW/2, 120, "Partitions decide how many consumers can work at the same time", 8, NAVY, font="DVB")
    for i in range(6):
        dbox(d, 20+i*36, 70, 30, 30, f"P{i}", BLUEL, NAVY, fs=7.4, tc=NAVY)
    txt(d, 128, 58, "topic “orders”: 6 partitions", 7.2, NAVY)
    cons = [(DW/2+10, "C1: P0, P1", GREENL, GREEN), (DW/2+10, "C2: P2, P3", GREENL, GREEN), (DW/2+10, "C3: P4, P5", GREENL, GREEN)]
    for i, (x, t, f, c) in enumerate(cons):
        dbox(d, x, 92-i*24, 100, 20, t, f, c, fs=7, tc=c)
    dbox(d, DW/2+130, 68, 100, 20, "C7: idle", FADE, GREY, fs=7, tc=GREY)
    txt(d, DW/2+180, 56, "more consumers than", 6.8, GREY)
    txt(d, DW/2+180, 46, "partitions = some sit idle", 6.8, GREY)
    txt(d, DW/2, 14, "Up to 6 consumers in one group can share the work. The 7th has nothing to read.", 7.2, GREY)
    return d

s = [Paragraph("Kafka Day 18", title),
     Paragraph("Performance  ·  Throughput vs latency  ·  Producer batching and compression  ·  Partitions and parallelism  ·  Faster consumers  ·  Consumer lag  ·  Measuring with the perf-test tools", sub), Spacer(1, 8),
     box("<b>Today's goal:</b> know which settings make Kafka faster, what each one costs you, and how to find out where a slow pipeline is stuck. "
         "Code is in <b>Python and Java</b>. The commands run in the Docker setup from Day 14.", bg=LIGHT, bar=NAVY), Spacer(1, 6)]

s += [Paragraph("1. Two kinds of “fast”", h1n),
      table([["", "Throughput", "Latency"],
             ["Means", "How <b>many</b> messages per second", "How <b>quickly</b> one message gets through"],
             ["Example need", "Click tracking, logs, analytics: millions a minute", "Payment status, OTP: each one should arrive in milliseconds"],
             ["Usually improved by", "Bigger batches, compression, more partitions", "Small batches, sending right away"]],
            [32*mm, (W-32*mm)/2, (W-32*mm)/2]), Spacer(1, 4),
      box("<b>The main trade-off:</b> most throughput settings make each message wait a little (for a batch to fill). "
          "So first ask: <b>do we need more messages per second, or faster single messages?</b> Then tune for that.", bg=WARM, bar=ACC)]

s += [KeepTogether([Paragraph("2. Producer: batching", h1), frame(d_batch()),
       Paragraph("Figure 1: Sending one message per request wastes time on round trips. A batch carries many messages in one request.", cap)]), Spacer(1, 4),
      table([["Setting", "What it does", "Default", "For more throughput"],
             [M("linger.ms"), "How long to wait for more messages before sending a batch", "5 ms (Kafka 4.0+; 0 before). librdkafka (Python): 5 ms", "10–50 ms"],
             [M("batch.size"), "Max size of one batch per partition, in bytes", "16 KB (Java)", "64–256 KB"],
             [M("compression.type"), "Compress each batch", "none", "lz4 or zstd"],
             [M("acks"), "How many replicas must confirm (Day 11)", "all (Kafka 3.0+)", "Keep <b>all</b> for important data"],
             [M("buffer.memory"), "Memory for messages waiting to be sent (Java)", "32 MB", "More if send() starts blocking"]],
            [38*mm, 58*mm, 46*mm, W-142*mm]), Spacer(1, 4),
      Paragraph("A batch is sent when it's <b>full</b> or when <b>linger.ms</b> has passed, whichever comes first. Under heavy load, batches fill fast, so linger.ms adds almost no delay.", small)]

s += [Paragraph("3. Producer: compression", h1),
      table([["Type", "Speed", "How small", "Good for"],
             [M("none"), "Fastest", "No saving", "Tiny messages, or data already compressed (images)"],
             [M("lz4"), "Very fast", "Good", "A safe default for most JSON events"],
             [M("zstd"), "Fast", "Best", "Big JSON or text, when network or disk costs matter"],
             [M("snappy"), "Very fast", "OK", "Older setups"],
             [M("gzip"), "Slow", "Very good", "Rarely: uses a lot of CPU"]],
            [22*mm, 26*mm, 26*mm, W-74*mm]), Spacer(1, 4),
      Paragraph("Compression works on the whole batch, so <b>bigger batches compress better</b>. JSON with repeated field names often shrinks to a fraction of its size. "
                "The broker stores it compressed and consumers decompress it, so it saves network and disk on every hop.", body), Spacer(1, 4),
      KeepTogether([Paragraph("<b>Python (confluent-kafka): a throughput-friendly producer</b>", h3),
      code("p = Producer({\n    \"bootstrap.servers\": \"localhost:9092\",\n    \"acks\": \"all\",                    # still safe (Day 11)\n    \"enable.idempotence\": True,       # no duplicates from retries (Day 11)\n"
           "    \"linger.ms\": 20,                  # wait up to 20 ms to fill a batch\n    \"batch.size\": 131072,             # up to 128 KB per batch\n    \"compression.type\": \"lz4\",\n})\n\n"
           "for event in events:\n    p.produce(\"clicks\", key=event[\"user_id\"], value=json.dumps(event))\n    p.poll(0)          # handle delivery reports without blocking\np.flush()")]),
      KeepTogether([Paragraph("<b>Java</b>", h3),
      code("Properties props = new Properties();\nprops.put(ProducerConfig.BOOTSTRAP_SERVERS_CONFIG, \"localhost:9092\");\nprops.put(ProducerConfig.ACKS_CONFIG, \"all\");\n"
           "props.put(ProducerConfig.ENABLE_IDEMPOTENCE_CONFIG, true);\nprops.put(ProducerConfig.LINGER_MS_CONFIG, 20);\nprops.put(ProducerConfig.BATCH_SIZE_CONFIG, 128 * 1024);\n"
           "props.put(ProducerConfig.COMPRESSION_TYPE_CONFIG, \"lz4\");\nprops.put(ProducerConfig.KEY_SERIALIZER_CLASS_CONFIG, StringSerializer.class);\nprops.put(ProducerConfig.VALUE_SERIALIZER_CLASS_CONFIG, StringSerializer.class);\n\n"
           "try (KafkaProducer<String, String> producer = new KafkaProducer<>(props)) {\n    for (Event e : events) {\n        // send() is async: it adds to a batch and returns at once\n"
           "        producer.send(new ProducerRecord<>(\"clicks\", e.userId(), json.writeValueAsString(e)));\n    }\n}   // close() sends what's left")]),
      Paragraph("<b>Don't</b> call send().get() (Java) or flush() (Python) after every message in a hot loop: that waits for each one and turns batching off.", small)]

s += [KeepTogether([Paragraph("4. Partitions: the limit on parallel work", h1n), frame(d_parts()),
       Paragraph("Figure 2: In one consumer group, each partition is read by only one consumer (Day 9).", cap)]), Spacer(1, 4),
      Paragraph("<b>How many partitions?</b> A simple way: <b>target throughput ÷ what one consumer can handle</b>. "
                "If you need 6,000 orders a second and one consumer handles 1,000 a second, you need at least 6 partitions. Add some room for growth: say 12.", body), Spacer(1, 3),
      table([["More partitions give you", "But also cost"],
             ["More consumers working in parallel", "More files and memory on brokers; slower recovery when a broker fails"],
             ["More producer parallelism", "Smaller batches per partition (less compression)"],
             ["Room to grow", "You can add partitions later, but <b>never remove</b> them"]],
            [W/2, W/2]), Spacer(1, 4),
      box("<b>Careful when adding partitions later:</b> a key's partition is hash(key) % number of partitions. Change the number and many keys move to a different partition, "
          "so for a while, events for the same order can be in two partitions and lose their order. Choose enough partitions at the start.", bg=REDL, bar=RED)]

s += [Paragraph("5. Faster consumers", h1),
      table([["Problem", "Fix"],
             ["One consumer can't keep up", "Add consumers to the group, up to the number of partitions"],
             ["Each message does its own DB write", "Process in <b>batches</b>: one bulk insert for 500 messages"],
             ["Slow external calls (HTTP, gateway)", "Call them in parallel inside the consumer, then commit when the whole batch is done"],
             ["Many tiny fetches", M("fetch.min.bytes") + " / " + M("fetch.max.wait.ms") + ": wait for more data per fetch"],
             ["Big batches take too long", "Lower " + M("max.poll.records") + " (default 500) so each poll finishes well inside max.poll.interval.ms (5 min)"]],
            [56*mm, W-56*mm]), Spacer(1, 4),
      KeepTogether([Paragraph("<b>Python: batch consume + one bulk insert</b>", h3),
      code("c = Consumer({\"bootstrap.servers\": BOOT, \"group.id\": \"click-loader\",\n              \"enable.auto.commit\": False, \"fetch.min.bytes\": 65536})\nc.subscribe([\"clicks\"])\n\n"
           "while running:\n    msgs = c.consume(num_messages=500, timeout=1.0)   # up to 500\n    good = [m for m in msgs if not m.error()]\n    if not good:\n        continue\n"
           "    events = [json.loads(m.value()) for m in good]\n    rows = [(e[\"event_id\"], e[\"user_id\"], e[\"page\"]) for e in events]\n"
           "    with conn.transaction():\n        with conn.cursor() as cur:\n            # DO NOTHING on repeats keeps it idempotent (Day 17)\n            cur.executemany(\n                \"INSERT INTO clicks (event_id, user_id, page) \"\n"
           "                \"VALUES (%s, %s, %s) ON CONFLICT (event_id) DO NOTHING\", rows)\n    c.commit(asynchronous=False)     # one commit for the whole batch")]),
      KeepTogether([Paragraph("<b>Java: the same with JDBC batching</b>", h3),
      code("props.put(ConsumerConfig.MAX_POLL_RECORDS_CONFIG, 500);\nprops.put(ConsumerConfig.FETCH_MIN_BYTES_CONFIG, 64 * 1024);\nprops.put(ConsumerConfig.ENABLE_AUTO_COMMIT_CONFIG, false);\n\n"
           "String sql = \"INSERT INTO clicks (event_id, user_id, page) VALUES (?, ?, ?) \"\n           + \"ON CONFLICT (event_id) DO NOTHING\";\nwhile (running) {\n"
           "    ConsumerRecords<String, String> recs = consumer.poll(Duration.ofSeconds(1));\n    if (recs.isEmpty()) continue;\n    db.setAutoCommit(false);\n"
           "    try (PreparedStatement ps = db.prepareStatement(sql)) {\n        for (ConsumerRecord<String, String> r : recs) {\n            JsonNode e = json.readTree(r.value());\n"
           "            ps.setString(1, e.get(\"event_id\").asText());\n            ps.setString(2, e.get(\"user_id\").asText());\n            ps.setString(3, e.get(\"page\").asText());\n"
           "            ps.addBatch();\n        }\n        ps.executeBatch();      // one round trip for the whole batch\n        db.commit();\n    }\n    consumer.commitSync();      // after the DB commit\n}")]),
      Paragraph("For PostgreSQL with JDBC, add <b>reWriteBatchedInserts=true</b> to the connection URL so the batch becomes a single multi-row INSERT.", small)]

s += [Paragraph("6. Consumer lag: the number to watch", h1),
      Paragraph("<b>Lag</b> = how many messages are waiting: the latest offset in a partition minus the group's committed offset. "
                "Lag that stays flat is fine. <b>Lag that keeps growing</b> means consumers are slower than producers.", body), Spacer(1, 3),
      code("docker exec -it kafka /opt/kafka/bin/kafka-consumer-groups.sh \\\n  --bootstrap-server localhost:9092 --describe --group click-loader\n\n"
           "GROUP         TOPIC   PARTITION  CURRENT-OFFSET  LOG-END-OFFSET  LAG    CONSUMER-ID\nclick-loader  clicks  0          10450           10460           10     consumer-1-...\n"
           "click-loader  clicks  1          9800            58200           48400  consumer-2-...\nclick-loader  clicks  2          11020           11025           5      consumer-3-..."), Spacer(1, 2),
      Paragraph("<i>Example output.</i> Partition 1 is far behind while the others are fine: look at that one consumer or at the keys in that partition.", small), Spacer(1, 4),
      table([["What the lag looks like", "Likely cause", "What to do"],
             ["Growing on <b>all</b> partitions", "Not enough consumers, or each message is slow", "Add consumers (up to the partition count), batch the DB writes"],
             ["Growing on <b>one</b> partition", "A hot key (one big customer), or a stuck message (Day 16)", "Better keys, or fix / move aside the stuck message"],
             ["Jumps up, then slowly falls", "Rebalances: consumers stop while partitions are reassigned", "Check for restarts, timeouts, max.poll.interval.ms"],
             ["Grows only at peak hours", "Not enough headroom", "More partitions and consumers, or autoscale on lag"]],
            [44*mm, 62*mm, W-106*mm])]

s += [KeepTogether([Paragraph("7. Measure before you tune", h1n),
      Paragraph("Kafka includes test tools. Try them in the Day 14 Docker setup and change one setting at a time:", body), Spacer(1, 3),
      code("# producer: 1 million 1 KB messages, as fast as possible\ndocker exec -it kafka /opt/kafka/bin/kafka-producer-perf-test.sh \\\n  --topic perf-test --num-records 1000000 --record-size 1000 --throughput -1 \\\n"
           "  --producer-props bootstrap.servers=localhost:9092 linger.ms=20 compression.type=lz4\n\n# consumer: read them back\ndocker exec -it kafka /opt/kafka/bin/kafka-consumer-perf-test.sh \\\n"
           "  --bootstrap-server localhost:9092 --topic perf-test --messages 1000000"), Spacer(1, 3),
      Paragraph("Run it with linger.ms=0 and no compression, then with linger.ms=20 and lz4, and compare the records/sec and the latency numbers it prints.", small)])]

Q = [("How would you increase producer throughput in Kafka?",
      "Let the producer build bigger batches (linger.ms 10–50 ms, batch.size 64–256 KB), turn on compression (lz4 or zstd), send asynchronously instead of waiting for each send, and spread the load over enough partitions. Keep acks=all and idempotence on for important data; the batching settings give most of the gain.",
      "Very common", "“What's the cost?” (A few milliseconds of extra delay per message while batches fill.)"),
     ("How do you choose the number of partitions?",
      "Divide the throughput you need by what one consumer (or producer) can handle per partition, then add room for growth. More partitions allow more parallel consumers, but cost broker resources, and you can't reduce them later. Adding them later moves keys to new partitions, which can break per-key order for a while.",
      "Very common", None),
     ("What is consumer lag and how do you fix growing lag?",
      "Lag is how many messages a consumer group still has to read (log-end offset minus committed offset). If it keeps growing: add consumers up to the partition count, process in batches, make slow calls parallel, and check for a hot partition or a stuck message. Alert on lag.",
      "Very common", None),
     ("Why doesn't adding more consumers always help?",
      "In one group, each partition goes to only one consumer, so consumers beyond the partition count sit idle. And if the slow part is the database or an API, more consumers just push more load onto it.",
      "Common", None),
     ("Which compression type would you choose?",
      "lz4 as a fast general default; zstd for the best size when network or storage costs matter. Compression works per batch, so it works best with bigger batches.",
      "Good to know", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("8. Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

S = [("During a sale, order events go from 500 to 8,000 a second. The topic has 4 partitions and lag keeps growing. You add 6 more consumers, but nothing improves.",
      "Only 4 consumers can work: one per partition, so the new ones are idle. Short term: make each consumer faster (batch the DB writes, lower per-message work). Longer term: more partitions (say 24) before the next sale, knowing that per-key order is briefly affected when keys move.", None),
     ("A team sets linger.ms=100 and batch.size=1 MB to “make it faster”, and now payment confirmations feel slow.",
      "Payments need low latency, not maximum throughput. At low traffic, each message waits up to 100 ms for a batch that never fills. Use small linger.ms (0–5 ms) for this producer; keep big batches for high-volume topics like clicks.", None),
     ("Lag is near zero on 11 partitions, but partition 7 has 2 million messages waiting.",
      "One partition is hot or stuck. Check the keys: one huge customer or a null key can send most traffic to one partition. Or one message keeps failing and blocks it (Day 16). Fix the key choice, or move the stuck message aside.", None)]
for i, (q, a, f) in enumerate(S, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("9. Situation-based scenarios", h1n), Paragraph("Answer as <b>problem → solution → trade-off</b>.", small), Spacer(1, 4), qa(i, q, a, f)]))
    else:
        s.append(qa(i, q, a, f))

quiz = [("What does linger.ms do?", "Waits a few ms so a batch can fill."),
        ("Which compression for general JSON?", "lz4 (or zstd for the smallest size)."),
        ("12 partitions, 20 consumers in one group: how many work?", "12. The other 8 sit idle."),
        ("Can you reduce the number of partitions?", "No, only increase."),
        ("What is consumer lag?", "Messages still waiting to be read."),
        ("Lag on one partition only. First guess?", "A hot key or a stuck message.")]
s += [KeepTogether([Paragraph("10. Self-check quiz", h1n), Paragraph("Cover the answers and test yourself.", small), Spacer(1, 3),
                    table([["Question", "Answer (cover this column first)"]]+[[a, b] for a, b in quiz], [W*0.58, W*0.42])])]

s += [KeepTogether([Paragraph("11. Recap", h1n),
    table([["Remember", "In one line"],
           ["First ask", "More messages per second, or faster single messages?"],
           ["Producer", "linger.ms + batch.size + lz4/zstd; async sends; keep acks=all"],
           ["Partitions", "= max parallel consumers; can only grow; adding moves keys"],
           ["Consumers", "Batch DB writes, parallel slow calls, commit after the batch"],
           ["Lag", "Watch the trend; all partitions vs one partition tells you the cause"],
           ["Measure", "kafka-producer-perf-test / kafka-consumer-perf-test, one change at a time"]], [32*mm, W-32*mm]), Spacer(1, 8),
    box("<b>Next warm-up recall:</b> draw Figure 1 and explain the throughput vs latency trade-off.<br/>"
        "<b>Next: Kafka Day 19</b>: the outbox pattern and change data capture (CDC).", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "Kafka_Day18_Performance.pdf")
build(out, "Kafka Day 18 · Performance", s)
print(preview(out, "/tmp/k18"))
