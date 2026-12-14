from common import *  # run from the tools/ folder
import os

def d_block():
    d = Drawing(DW, 150)
    txt(d, DW/2, 138, "Partition 0 of “orders”: the consumer is stuck on offset 42", 8, NAVY, font="DVB")
    xs = 20
    for i, off in enumerate(range(40, 49)):
        x = xs + i*48
        if off < 42: f, c = GREENL, GREEN
        elif off == 42: f, c = REDL, RED
        else: f, c = FADE, GREY
        dbox(d, x, 84, 42, 30, str(off), f, c, fs=8.4, tc=c)
    txt(d, xs+42*1+24, 70, "done", 7, GREEN, font="DVB")
    txt(d, xs+2*48+21, 70, "fails every time", 7, RED, font="DVB")
    txt(d, xs+6*48+21, 70, "waiting behind it (lag grows)", 7, GREY, font="DVB")
    d.add(Line(xs+2*48+21, 80, xs+2*48+21, 74, strokeColor=RED))
    txt(d, DW/2, 44, "Retrying in place forever = every later order in this partition waits.", 7.6, RED, font="DVB")
    txt(d, DW/2, 30, "Retrying for minutes inside poll() = max.poll.interval.ms is exceeded → kicked out → rebalance → the next consumer gets stuck too.", 7, GREY)
    txt(d, DW/2, 14, "Other partitions keep flowing, which is why only some orders look “stuck”.", 7, GREY)
    return d

def d_ladder():
    d = Drawing(DW, 170)
    boxes = [(4, "orders", "main topic", BLUEL, NAVY), (124, "1. retry in place", "3 tries, 0.5–4 s\n(transient only)", WARM, ACC),
             (244, "orders.retry", "wait ~1 min,\nthen try again", PURPL, PURP), (364, "orders.DLQ", "a person or a\nreplay tool decides", REDL, RED)]
    for x, h, t, f, c in boxes:
        dbox(d, x, 92, 110, 50, h + "\n" + t, f, c, fs=7.6, tc=c)
    for x in (114, 234, 354):
        arrow(d, x, 117, x+10, 117, GREY, w=1.1, head=4)
    txt(d, 179, 150, "still failing?", 6.8, GREY)
    txt(d, 299, 150, "still failing?", 6.8, GREY)
    dbox(d, 124, 26, 230, 34, "Bad data (bad JSON, missing field, invalid amount)\nis never retried: it goes straight to the DLQ", REDL, RED, fs=7, tc=RED, bold=False)
    arrow(d, 59, 92, 124, 50, RED, w=1, dash=[3, 2], head=4)
    arrow(d, 354, 43, 419, 92, RED, w=1, dash=[3, 2], head=4)
    txt(d, DW/2, 6, "Each step is cheaper for the partition: the main consumer always moves on within seconds.", 7, GREY)
    return d

s = [Paragraph("Kafka Day 16", title),
     Paragraph("Retries, dead-letter topics and poison messages  ·  Transient vs permanent errors  ·  Backoff  ·  Retry topics  ·  DLQ headers and replay  ·  Ordering trade-offs  ·  Spring Kafka", sub), Spacer(1, 8),
     box("<b>Today's goal:</b> yesterday's consumer sent bad JSON to a DLQ. Today makes that production-grade: which errors to retry, how long, where to retry "
         "without blocking the partition, what to put in a DLQ message, and how to replay it. Code is in <b>Python and Java</b> for every step. "
         "Builds on Day 8 (commits), Day 9 (rebalancing), Day 12 (at-least-once) and Day 15 (the consumer loop).", bg=LIGHT, bar=NAVY), Spacer(1, 6)]

s += [Paragraph("1. Two kinds of failure", h1n),
      table([["", "Transient", "Permanent (poison)"],
             ["Examples", "DB connection timeout, payment gateway 503, rate limited (429), network blip, deadlock", "Invalid JSON, missing field, schema mismatch, amount < 0, order id that doesn't exist"],
             ["Will a retry help?", "Yes, usually within seconds or minutes", "Never: the same bytes fail the same way"],
             ["What to do", "Retry with backoff, then move it aside if it still fails", "Send to the DLQ immediately"],
             ["How to tell", "Timeouts, 5xx, 429, connection errors", "Parsing / validation errors, 4xx (except 408 and 429)"]],
            [28*mm, (W-28*mm)/2, (W-28*mm)/2]), Spacer(1, 4),
      box("<b>The first rule:</b> classify before you retry. Retrying a poison message wastes time and blocks the partition; "
          "sending a transient error straight to the DLQ loses an order that would have worked 2 seconds later.", bg=WARM, bar=ACC)]

s += [KeepTogether([Paragraph("2. Why “just retry until it works” is dangerous", h1), frame(d_block()),
       Paragraph("Figure 1: Kafka delivers a partition in order. One message that never succeeds holds up everything behind it.", cap)])]

s += [KeepTogether([Paragraph("3. The retry ladder", h1), frame(d_ladder()),
       Paragraph("Figure 2: Short retries in place, then a delayed retry topic, then the DLQ. Poison messages skip straight to the DLQ.", cap)]), Spacer(1, 4),
      table([["Step", "Where", "How long", "Blocks the partition?"],
             ["Retry in place", "Inside the main consumer", "A few tries, seconds in total", "Briefly (keep it well under max.poll.interval.ms)"],
             ["Retry topic", "A separate topic + consumer", "Minutes (one topic per delay: .retry-1m, .retry-10m)", "No: the main consumer has already moved on"],
             ["DLQ", "orders.DLQ", "Until someone fixes and replays it", "No"]],
            [26*mm, 42*mm, 54*mm, W-122*mm])]

s += [Paragraph("4. Step A: classify, then retry in place with backoff", h1),
      Paragraph("Exponential backoff (0.5 s, 1 s, 2 s, 4 s) gives the failing system room to recover; <b>jitter</b> (a random part of the wait) stops 50 consumers from retrying at the same instant.", body), Spacer(1, 3),
      KeepTogether([Paragraph("<b>Python</b>", h3),
      code("import random, time\n\nclass TransientError(Exception): pass     # timeouts, 5xx, 429\nclass PermanentError(Exception): pass     # bad data, validation\n\n"
           "def with_retries(fn, event, tries=3, base=0.5, cap=4.0):\n    for attempt in range(1, tries + 1):\n        try:\n            return fn(event)\n        except TransientError:\n            if attempt == tries:\n                raise                         # give up: caller moves it aside\n"
           "            wait = min(cap, base * 2 ** (attempt - 1))\n            time.sleep(wait / 2 + random.uniform(0, wait / 2))   # backoff + jitter\n        # PermanentError is not caught here: no point retrying it")]),
      KeepTogether([Paragraph("<b>Java</b>", h3),
      code("class TransientException extends RuntimeException { /* timeouts, 5xx, 429 */ }\nclass PermanentException extends RuntimeException { /* bad data */ }\n\n"
           "static void withRetries(Consumer<JsonNode> fn, JsonNode event) throws InterruptedException {\n    int tries = 3; long baseMs = 500, capMs = 4000;\n    for (int attempt = 1; ; attempt++) {\n        try {\n            fn.accept(event);\n            return;\n"
           "        } catch (TransientException e) {\n            if (attempt == tries) throw e;            // give up: caller moves it aside\n            long wait = Math.min(capMs, baseMs << (attempt - 1));\n"
           "            Thread.sleep(wait / 2 + ThreadLocalRandom.current().nextLong(wait / 2 + 1));\n        }   // PermanentException is not caught: never retried\n    }\n}")])]

s += [Paragraph("5. Step B: move it aside with useful headers", h1),
      Paragraph("When in-place retries run out (or the error is permanent), publish the <b>original bytes</b> to the retry topic or the DLQ with headers that say what happened. "
                "<b>Then commit</b> the original offset so the main consumer moves on. Headers are the difference between a DLQ you can fix and a pile of mystery messages.", body), Spacer(1, 3),
      table([["Header", "Example", "Why"],
             [M("x-original-topic"), "orders", "Where to replay it"],
             [M("x-original-partition / offset"), "0 / 42", "Find it in logs; spot duplicates"],
             [M("x-error-class"), "TransientError", "Decide: replay or fix the data"],
             [M("x-error-message"), "gateway timeout after 3 tries", "What actually went wrong"],
             [M("x-attempt"), "1", "Stop after N trips through the retry topic"],
             [M("x-retry-at"), "epoch ms", "When the retry consumer may try again"]],
            [48*mm, 50*mm, W-98*mm]), Spacer(1, 4),
      KeepTogether([Paragraph("<b>Python</b>", h3),
      code("def move_aside(msg, err, permanent):\n    hdrs = dict(msg.headers() or [])\n    attempt = int(hdrs.get(\"x-attempt\", b\"0\")) + 1\n"
           "    to_dlq = permanent or attempt > 3                      # 3 trips max\n    topic = \"orders.DLQ\" if to_dlq else \"orders.retry\"\n"
           "    side.produce(topic, key=msg.key(), value=msg.value(), headers={\n        \"x-original-topic\": hdrs.get(\"x-original-topic\", msg.topic().encode()),\n"
           "        \"x-original-partition\": str(msg.partition()),\n        \"x-original-offset\": str(msg.offset()),\n        \"x-error-class\": type(err).__name__,\n        \"x-error-message\": str(err)[:500],\n"
           "        \"x-attempt\": str(attempt),\n        \"x-retry-at\": str(int(time.time() * 1000) + 60_000),   # 1 minute\n    })\n    side.flush(5)              # must be safely written BEFORE we commit\n\n"
           "# in the poll loop (Day 15), replacing the old DLQ code:\ntry:\n    with_retries(handle, json.loads(msg.value()))\nexcept TransientError as e:\n    move_aside(msg, e, permanent=False)\n"
           "except (PermanentError, ValueError, KeyError) as e:\n    move_aside(msg, e, permanent=True)\nconsumer.commit(message=msg, asynchronous=False)")]),
      KeepTogether([Paragraph("<b>Java</b>", h3),
      code("void moveAside(ConsumerRecord<String, String> r, Exception err,\n                boolean permanent) throws Exception {\n    Header a = r.headers().lastHeader(\"x-attempt\");\n"
           "    int attempt = (a == null ? 0 : Integer.parseInt(new String(a.value()))) + 1;\n    String topic = (permanent || attempt > 3) ? \"orders.DLQ\" : \"orders.retry\";\n\n"
           "    Header orig = r.headers().lastHeader(\"x-original-topic\");\n    ProducerRecord<String, String> out = new ProducerRecord<>(topic, r.key(), r.value());\n    out.headers()\n"
           "       .add(\"x-original-topic\", orig != null ? orig.value() : r.topic().getBytes())\n       .add(\"x-original-partition\", String.valueOf(r.partition()).getBytes())\n"
           "       .add(\"x-original-offset\", String.valueOf(r.offset()).getBytes())\n       .add(\"x-error-class\", err.getClass().getSimpleName().getBytes())\n"
           "       .add(\"x-error-message\", String.valueOf(err.getMessage()).getBytes())\n       .add(\"x-attempt\", String.valueOf(attempt).getBytes())\n"
           "       .add(\"x-retry-at\", String.valueOf(System.currentTimeMillis() + 60_000).getBytes());\n    side.send(out).get();      // wait: must be written BEFORE we commit\n}\n\n"
           "// in the poll loop (Day 15):\ntry {\n    withRetries(this::handle, json.readTree(r.value()));\n} catch (TransientException e) {\n    moveAside(r, e, false);\n"
           "} catch (PermanentException | JsonProcessingException e) {\n    moveAside(r, e, true);\n}\n// then commit as before")]),
      Paragraph("<b>Order matters:</b> write to the retry topic/DLQ first, wait for the ack, <b>then</b> commit. Commit first and crash, and the message is gone from everywhere (at-most-once).", small)]

s += [Paragraph("6. Step C: the retry-topic consumer", h1),
      Paragraph("A separate consumer group reads <b>orders.retry</b>. Every message there was delayed by the same amount and they arrive in time order, "
                "so if the first one isn't due yet, nothing behind it is either: wait until it's due, then run the same handler. On failure it calls move_aside() again (attempt + 1).", body), Spacer(1, 3),
      KeepTogether([Paragraph("<b>Python</b>", h3),
      code("retry_consumer.subscribe([\"orders.retry\"])     # group.id = \"payment-svc-retry\"\nwhile running:\n    msg = retry_consumer.poll(1.0)\n    if msg is None or msg.error():\n        continue\n"
           "    due_ms = int(dict(msg.headers())[\"x-retry-at\"])\n    wait = (due_ms - time.time() * 1000) / 1000\n    if wait > 0:\n        time.sleep(min(wait, 60))   # keep well under max.poll.interval.ms (5 min)\n"
           "    try:\n        handle(json.loads(msg.value()))\n    except TransientError as e:\n        move_aside(msg, e, permanent=False)   # attempt 2, 3... then DLQ\n"
           "    except (PermanentError, ValueError, KeyError) as e:\n        move_aside(msg, e, permanent=True)\n    retry_consumer.commit(message=msg, asynchronous=False)")]),
      KeepTogether([Paragraph("<b>Java</b>", h3),
      code("retryConsumer.subscribe(List.of(\"orders.retry\"));   // group.id = \"payment-svc-retry\"\nwhile (running) {\n    for (ConsumerRecord<String, String> r : retryConsumer.poll(Duration.ofSeconds(1))) {\n"
           "        long due = Long.parseLong(new String(r.headers().lastHeader(\"x-retry-at\").value()));\n        long wait = due - System.currentTimeMillis();\n        if (wait > 0) Thread.sleep(Math.min(wait, 60_000));   // max 1 min\n"
           "        try {\n            handle(json.readTree(r.value()));\n        } catch (TransientException e) {\n            moveAside(r, e, false);\n        } catch (PermanentException | JsonProcessingException e) {\n            moveAside(r, e, true);\n        }\n"
           "        retryConsumer.commitSync(Map.of(new TopicPartition(r.topic(), r.partition()),\n                new OffsetAndMetadata(r.offset() + 1)));\n    }\n}")]),
      Paragraph("For delays longer than a minute or two, don't sleep: <b>pause()</b> the partition, <b>seek()</b> back to the message, keep calling poll() (it returns nothing for paused partitions, "
                "so the consumer stays in the group), and <b>resume()</b> when it's due. Spring Kafka's @RetryableTopic (section 9) does exactly this for you.", small)]

s += [KeepTogether([Paragraph("7. The trade-off: retry topics break per-key ordering", h1n),
      Paragraph("ORD-1001 has two events: <b>created</b> (fails, goes to the retry topic) and <b>cancelled</b> (succeeds right away). The cancel is now processed <b>before</b> the create. Does that matter?", body), Spacer(1, 3),
      table([["Situation", "Approach"],
             ["Order doesn't matter (notifications, analytics, independent payments)", "Retry topics + DLQ as above"],
             ["Order matters, and the handler can check state", "Make the handler tolerant: “cancel for an order I haven't created yet” → store it, or treat it as a transient error so it gets retried later too"],
             ["Order matters strictly per key", "Once a key has a message in retry, send <b>every later message for that key</b> to the retry topic as well (keep a small “parked keys” table), until it clears"],
             ["Order matters for the whole partition (rare)", "Retry in place with backoff and <b>alert</b>; accept that the partition stops. Fix the dependency, don't skip the message"]],
            [62*mm, W-62*mm])])]

s += [Paragraph("8. Working with the DLQ", h1),
      table([["Do", "Why"],
             ["Alert when the DLQ gets any message (or more than N an hour)", "A DLQ nobody watches is a slow data-loss bug"],
             ["Keep the DLQ's retention long (e.g. 14–30 days)", "Time to investigate and replay"],
             ["Look at messages with their headers", "The error tells you whether to fix code, fix data, or just replay"],
             ["Replay to the original topic once the cause is fixed", "Handlers are idempotent (Day 12), so a replay is safe"]],
            [80*mm, W-80*mm]), Spacer(1, 4),
      code("# look at the DLQ with headers and keys (Day 14's container)\ndocker exec -it kafka /opt/kafka/bin/kafka-console-consumer.sh \\\n  --bootstrap-server localhost:9092 --topic orders.DLQ --from-beginning \\\n"
           "  --property print.headers=true --property print.key=true"), Spacer(1, 3),
      KeepTogether([Paragraph("<b>Replay tool, Python</b>", h3),
      code("# replay DLQ messages whose error matches, back to where they came from\nc = Consumer({\"bootstrap.servers\": BOOT, \"group.id\": \"dlq-replay\",\n              \"enable.auto.commit\": False, \"auto.offset.reset\": \"earliest\"})\n"
           "c.subscribe([\"orders.DLQ\"])\nwhile (msg := c.poll(5.0)) is not None:\n    h = dict(msg.headers() or [])\n    if h.get(\"x-error-class\") == b\"TransientError\":       # only what we fixed\n"
           "        p.produce(h[\"x-original-topic\"].decode(), key=msg.key(), value=msg.value())\n        p.flush(5)\n    c.commit(message=msg, asynchronous=False)\nc.close()")]),
      KeepTogether([Paragraph("<b>Replay tool, Java</b>", h3),
      code("consumer.subscribe(List.of(\"orders.DLQ\"));            // group.id = \"dlq-replay\"\nConsumerRecords<String, String> batch;\nwhile (!(batch = consumer.poll(Duration.ofSeconds(5))).isEmpty()) {\n    for (ConsumerRecord<String, String> r : batch) {\n"
           "        String cls = new String(r.headers().lastHeader(\"x-error-class\").value());\n        if (cls.equals(\"TransientException\")) {            // only what we fixed\n"
           "            String topic = new String(r.headers().lastHeader(\"x-original-topic\").value());\n            producer.send(new ProducerRecord<>(topic, r.key(), r.value())).get();\n        }\n    }\n    consumer.commitSync();\n}\nconsumer.close();")])]

s += [Paragraph("9. You won't always write this by hand", h1),
      Paragraph("Spring Kafka has all of it built in. Python's Kafka clients don't, so in Python you write sections 4–6 yourself and use a library like <b>tenacity</b> for the in-place retries.", body), Spacer(1, 3),
Paragraph("Spring's DefaultErrorHandler retries <b>in place</b> (it re-seeks and blocks the partition while waiting); @RetryableTopic is the <b>non-blocking</b> version with retry topics. "
                "Interviewers like to ask which one you'd pick: blocking keeps order, non-blocking keeps the partition moving.", small), Spacer(1, 4),
      KeepTogether([Paragraph("<b>Java: Spring Kafka</b>", h3),
      code("// a) blocking retries in place, then the DLQ (DeadLetterPublishingRecoverer)\n@Bean\nDefaultErrorHandler errorHandler(KafkaTemplate<Object, Object> template) {\n"
           "    var toDlq = new DeadLetterPublishingRecoverer(template,\n            (rec, ex) -> new TopicPartition(rec.topic() + \".DLQ\", rec.partition()));\n"
           "    var backOff = new ExponentialBackOffWithMaxRetries(3);\n    backOff.setInitialInterval(500);\n    backOff.setMultiplier(2.0);\n"
           "    var handler = new DefaultErrorHandler(toDlq, backOff);\n    handler.addNotRetryableExceptions(JsonProcessingException.class,   // poison:\n                                      ValidationException.class);       // straight to DLQ\n    return handler;\n}\n\n"
           "// b) non-blocking retry topics (Spring creates and consumes them)\n@RetryableTopic(attempts = \"4\", backoff = @Backoff(delay = 60_000, multiplier = 2.0),\n                dltTopicSuffix = \".DLQ\",\n                exclude = {JsonProcessingException.class})\n"
           "@KafkaListener(topics = \"orders\", groupId = \"payment-svc\")\nvoid onOrder(String value) { handle(value); }\n\n@DltHandler\nvoid onDead(String value, @Header(KafkaHeaders.EXCEPTION_MESSAGE) String error) {\n    alerts.send(\"order moved to DLQ: \" + error);\n}")]),
      KeepTogether([Paragraph("<b>Python: tenacity for the in-place part</b>", h3),
      code("from tenacity import (retry, stop_after_attempt, wait_exponential_jitter,\n                      retry_if_exception_type)\n\n"
           "@retry(stop=stop_after_attempt(3),\n       wait=wait_exponential_jitter(initial=0.5, max=4),\n       retry=retry_if_exception_type(TransientError),     # never PermanentError\n       reraise=True)\n"
           "def charge(event):\n    gateway.charge(event[\"order_id\"], event[\"amount_paise\"])\n\n"
           "# poll loop: charge() raises after 3 tries -> move_aside(...) (section 5)")])]

Q = [("What is a dead-letter queue (topic) in Kafka, and when do you send a message there?",
      "A separate topic for messages the consumer couldn't process. A message goes there immediately if the error is permanent (bad JSON, validation failure), or after retries run out for a transient error. It's written with headers (original topic, partition, offset, error, attempt), then the original offset is committed so the partition keeps moving. Someone is alerted, fixes the cause and replays it.",
      "Very common", "“What do you put in the DLQ message?” (The original bytes plus the headers above.)"),
     ("How do you retry failed messages without blocking the partition?",
      "Do only a few quick retries in place, then publish the message to a retry topic with a “retry at” time and commit. A separate consumer reads the retry topic, waits until each message is due and processes it; after N attempts it goes to the DLQ. Trade-off: per-key ordering is lost unless you also park later messages for the same key.",
      "Very common", "“And if order matters?” (Retry in place and alert, or park the key.)"),
     ("Transient vs permanent errors: why does the difference matter?",
      "Transient errors (timeouts, 5xx, 429) usually succeed on retry, so retry them with backoff. Permanent errors (bad data) fail the same way every time, so retrying only blocks the partition; send them to the DLQ at once.",
      "Common", None),
     ("Why exponential backoff with jitter?",
      "Backoff gives the failing service time to recover instead of hammering it; jitter spreads out the retries of many consumers so they don't all hit the service at the same moment (a thundering herd).",
      "Common", None),
     ("Blocking vs non-blocking retries in Spring Kafka?",
      "DefaultErrorHandler with a BackOff retries in place: order is kept but the partition waits, and long back-offs risk max.poll.interval.ms. @RetryableTopic uses retry topics and a DLT: the partition keeps moving but ordering across retries is lost.",
      "Good to know", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("10. Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

S = [("The payment gateway is down for 20 minutes. Your consumer retries each message 3 times and then sends it to the DLQ. What happens, and what would you change?",
      "For 20 minutes every order fails its 3 quick retries and lands in the DLQ: thousands of good orders treated as dead. Add a retry topic with delays that cover a real outage (1 min, 10 min, 30 min), and add a circuit breaker: once the gateway is clearly down, pause() the consumer instead of burning through messages, and resume when a health check passes. Replay the DLQ afterwards.",
      None),
     ("After a deploy, the DLQ suddenly gets 5,000 messages an hour, all with “KeyError: 'amount_paise'”.",
      "A permanent error caused by a change: either the producer started sending a new schema or the new consumer expects a field that isn't there. Roll back or fix the consumer to accept both formats (schemas, Day 5), then replay the DLQ filtered by that error class. The DLQ did its job: no partition got stuck and nothing was lost.",
      None),
     ("A message went to orders.retry, but the main consumer then processed a “cancelled” event for the same order before the retry succeeded. The order is now charged and cancelled.",
      "Retry topics broke per-key ordering. Options: make the handler check state (a cancel for a not-yet-created order is stored or retried too), or park the key: while ORD-1001 has a message in retry, route its later events to the retry topic as well.",
      None)]
for i, (q, a, f) in enumerate(S, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("11. Situation-based scenarios", h1n), Paragraph("Answer as <b>problem → solution → trade-off</b>.", small), Spacer(1, 4), qa(i, q, a, f)]))
    else:
        s.append(qa(i, q, a, f))

quiz = [("Bad JSON: retry or DLQ?", "DLQ immediately."),
        ("Gateway timeout: retry or DLQ?", "Retry with backoff, then the retry topic, then the DLQ."),
        ("Write to the DLQ, then commit, or the other way round?", "DLQ first, wait for the ack, then commit."),
        ("What does jitter prevent?", "Many consumers retrying at the same instant."),
        ("What do retry topics cost you?", "Per-key ordering."),
        ("Which Spring feature gives non-blocking retries?", "@RetryableTopic (with @DltHandler).")]
s += [KeepTogether([Paragraph("12. Self-check quiz", h1n), Paragraph("Cover the answers and test yourself.", small), Spacer(1, 3),
                    table([["Question", "Answer (cover this column first)"]]+[[a, b] for a, b in quiz], [W*0.58, W*0.42])])]

s += [KeepTogether([Paragraph("13. Recap", h1n),
    table([["Remember", "In one line"],
           ["Classify first", "Transient → retry; permanent (poison) → DLQ now"],
           ["In place", "A few tries, backoff + jitter, seconds only"],
           ["Retry topic", "Minutes of delay without blocking the main partition"],
           ["DLQ", "Original bytes + headers; alert; long retention; replay when fixed"],
           ["Commit order", "Write aside, wait for the ack, then commit"],
           ["Ordering", "Retry topics break per-key order: tolerate it, park the key, or block"],
           ["Long outages", "Circuit breaker + pause() instead of filling the DLQ"],
           ["Spring", "DefaultErrorHandler (blocking) vs @RetryableTopic (non-blocking)"]], [36*mm, W-36*mm]), Spacer(1, 8),
    box("<b>Next warm-up recall:</b> draw the retry ladder (Figure 2) from memory and say what goes in the DLQ headers.<br/>"
        "<b>Next: Kafka Day 17</b>: idempotent consumers, making every handler safe to run twice.", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "Kafka_Day16_Retries_DLQ_Poison_Messages.pdf")
build(out, "Kafka Day 16 · Retries, Dead-Letter Topics and Poison Messages", s)
print(preview(out, "/tmp/k16"))
