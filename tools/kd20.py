from story import *  # run from the tools/ folder (story imports common)
import os

def d_flow():
    d = Drawing(DW, 210)
    dbox(d, 6, 150, 96, 40, "Order service\n(+ outbox)", GREENL, GREEN, fs=7.4, tc=GREEN)
    dbox(d, 140, 150, 120, 40, "topic: order.events\nkey = orderId", BLUEL, NAVY, fs=7.2, tc=NAVY)
    arrow(d, 102, 170, 140, 170, GREY, w=1.1, head=4)
    svcs = [("Payment service", 158), ("Inventory service", 104), ("Notification service", 50)]
    for n, y in svcs:
        dbox(d, DW-130, y, 124, 34, n + "\n(own consumer group)", PURPL, PURP, fs=7, tc=PURP)
        arrow(d, 260, 170, DW-130, y+17, GREY, w=0.9, head=4)
    dbox(d, 140, 70, 120, 40, "topic: payment.events\nkey = orderId", BLUEL, NAVY, fs=7.2, tc=NAVY)
    arrow(d, DW-130, 175, 260, 95, ACC, w=0.9, head=4, dash=[3, 2])
    arrow(d, 140, 90, 70, 150, ACC, w=0.9, head=4, dash=[3, 2])
    txt(d, 46, 120, "PaymentSucceeded /", 6.6, ACC)
    txt(d, 46, 111, "PaymentFailed", 6.6, ACC)
    dbox(d, 140, 14, 120, 32, "order.events.dlq\n(poison messages)", REDL, RED, fs=7, tc=RED)
    txt(d, DW/2, 2, "Solid arrows: OrderCreated fans out to three services. Dashed: Payment replies with its own event.", 7, GREY)
    return d

s = [Paragraph("Kafka Day 20", title),
     Paragraph("Kafka in system design + mock interview  ·  A 5-step way to answer  ·  An order system end to end  ·  Walking through failures  ·  Sagas  ·  When not to use Kafka  ·  10-question mock", sub), Spacer(1, 8),
     box("<b>Today's goal:</b> put Days 1–19 together. You will design one real system with Kafka, explain every choice, walk through what happens when things fail, "
         "and then answer a 10-question mock interview. This is the <b>last Kafka day</b>: from tomorrow the 30-minute slot becomes language internals. "
         "Code is in <b>Python and Java</b>.", bg=LIGHT, bar=NAVY), Spacer(1, 6)]

s += [KeepTogether([Paragraph("1. A 5-step way to bring Kafka into a design answer", h1n),
      Paragraph("In a system design round, don't start with “I'll use Kafka”. Start with the problem, then show <b>why</b> Kafka fits. These five steps keep your answer in order:", body), Spacer(1, 3),
      table([["Step", "What you say", "Days it uses"],
             ["1. What must be async?", "“Placing an order must be fast. Payment, stock and email can happen a few seconds later.”", "1–3"],
             ["2. Events and topics", "“Order service publishes OrderCreated to order.events. Each service reacts.”", "3–5"],
             ["3. Keys and partitions", "“Key = orderId so one order's events stay in order. 12 partitions for growth.”", "6–7, 18"],
             ["4. Failures", "“Outbox for the write, at-least-once delivery, idempotent consumers, retries + DLQ.”", "11–12, 16–17, 19"],
             ["5. Scale and monitoring", "“More consumers up to the partition count; alert on consumer lag.”", "9, 18"]],
            [36*mm, W-36*mm-24*mm, 24*mm])]), Spacer(1, 8)]

s += [KeepTogether([Paragraph("2. The design: an order system with Kafka", h1),
      Paragraph("<b>Requirements:</b> a customer places an order. The order must be saved quickly. Then payment is charged, stock is reserved and a confirmation email is sent. "
                "If payment fails, the order is cancelled and the stock is released. About 500 orders per second at peak.", body), Spacer(1, 4),
      frame(d_flow()), Paragraph("Figure 1: One event, many independent services. Each service has its own consumer group, so each gets every event.", cap)]), Spacer(1, 4),
      table([["Decision", "Choice", "Why"],
             ["Topics", "order.events, payment.events (one topic per kind of event)", "Each service reads only what it needs"],
             ["Key", "orderId", "All events for one order go to one partition, so they stay in order (Day 7)"],
             ["Partitions", "12 per topic", "500 msg/s is small; 12 allows up to 12 consumers per group later (Day 18)"],
             ["Durability", "replication factor 3, min.insync.replicas = 2, acks = all", "One broker can die without losing data (Days 10–11)"],
             ["Producer", "Idempotent producer on (default in new clients)", "No duplicates from producer retries (Day 11)"],
             ["Writing the event", "Outbox table + relay", "Order and event saved together (Day 19)"],
             ["Consumers", "At-least-once, commit after processing, idempotent", "No lost messages; duplicates are ignored (Days 8, 12, 17)"],
             ["Bad messages", "Retry with backoff, then order.events.dlq", "One poison message can't block the partition (Day 16)"],
             ["Retention", "7 days", "Time to replay after a bug fix (Day 13)"]],
            [28*mm, 62*mm, W-90*mm]), Spacer(1, 8)]

s += [KeepTogether([Paragraph("3. Walking through failures", h1n),
      Paragraph("Interviewers will ask “what if X fails?” many times. Have a clear answer for each:", body), Spacer(1, 3),
      table([["What fails", "What happens", "Why it's safe"],
             ["Payment service is down for 10 minutes", "Messages wait in order.events. When it comes back it reads from its last committed offset", "Kafka keeps messages; offsets remember progress (Day 8)"],
             ["The Order service crashes after saving", "The outbox row is already saved; the relay sends it later", "Outbox (Day 19)"],
             ["Payment gets the same OrderCreated twice", "It checks the dedupe table by event_id and skips the second", "Idempotent consumer (Day 17)"],
             ["One message has bad data", "Retried a few times, then sent to the DLQ; the next messages carry on", "DLQ (Day 16)"],
             ["A broker dies", "A follower replica becomes leader; producers and consumers reconnect", "Replication + ISR (Day 10)"],
             ["Traffic doubles in a sale", "Consumer lag grows; add consumers (up to 12) or scale the slow service", "Partitions = max parallelism (Days 9, 18)"],
             ["A consumer is added or removed", "The group rebalances; partitions are reassigned", "Consumer groups (Day 9)"]],
            [40*mm, (W-40*mm)*0.55, (W-40*mm)*0.45])]), Spacer(1, 8)]

s += [KeepTogether([Paragraph("4. Sagas: what if payment fails?", h1),
      Paragraph("There is no single transaction across Order, Payment and Inventory. Instead we use a <b>saga</b>: a chain of local steps, where each failure triggers <b>compensating</b> steps that undo earlier ones "
                "(like the Command pattern's undo, but across services).", body), Spacer(1, 3),
      table([["", "Choreography", "Orchestration"],
             ["How", "Services react to each other's events. No one is in charge", "One orchestrator service tells each service what to do next"],
             ["Example", "PaymentFailed → Order cancels itself, Inventory releases stock", "OrderSaga sends ChargePayment, then ReserveStock, then on failure CancelOrder"],
             ["Good for", "A few services, simple flows", "Many steps, complex rules, one place to see the flow"],
             ["Risk", "Hard to see the whole flow; events can form loops", "The orchestrator is one more service to run and scale"]],
            [24*mm, (W-24*mm)/2, (W-24*mm)/2])]), Spacer(1, 5),
      KeepTogether([Paragraph("<b>The payment consumer in a choreography saga</b> (reads OrderCreated, replies with PaymentSucceeded or PaymentFailed):", body), Spacer(1, 3),
      twocode("@KafkaListener(topics = \"order.events\",\n               groupId = \"payment\")\npublic void on(OrderCreated e) {\n  if (processed.exists(e.eventId())) return;\n\n"
              "  PaymentEvent reply;\n  try {\n    gateway.charge(e.orderId(), e.amount());\n    reply = new PaymentSucceeded(e.orderId());\n  } catch (CardDeclined ex) {\n"
              "    reply = new PaymentFailed(e.orderId(),\n                              ex.getMessage());\n  }\n  // same DB transaction as processed.save:\n  outbox.save(\"payment.events\",\n              e.orderId(), reply);\n"
              "  processed.save(e.eventId());\n}",
              "for msg in consumer:   # group_id=\"payment\"\n    e = OrderCreated.parse(msg.value)\n    if processed.exists(e.event_id):\n        consumer.commit(); continue\n\n"
              "    try:\n        gateway.charge(e.order_id, e.amount)\n        reply = PaymentSucceeded(e.order_id)\n    except CardDeclined as ex:\n"
              "        reply = PaymentFailed(e.order_id,\n                              str(ex))\n    with db.transaction():\n        outbox.save(\"payment.events\",\n                    e.order_id, reply)\n"
              "        processed.save(e.event_id)\n    consumer.commit()")]), Spacer(1, 4),
      Paragraph("Notice how Days 16–19 meet in one small handler: the dedupe check (Day 17), the outbox (Day 19), and committing only after the work is done (Day 8).", small), Spacer(1, 8)]

s += [KeepTogether([Paragraph("5. When <i>not</i> to use Kafka", h1n),
      Paragraph("Saying when Kafka is the wrong choice shows real experience:", body), Spacer(1, 3),
      table([["Situation", "Better choice"],
             ["The caller needs the answer right now (check a balance, log in)", "A REST or gRPC call"],
             ["A small app, a few hundred messages a day, one team", "A simple job queue (RabbitMQ, Redis, Celery, SQS)"],
             ["Each message must go to exactly one worker, with per-message priority or delays", "RabbitMQ or SQS"],
             ["You need to query data (“orders of user 42”)", "A database; Kafka is a log, not a query engine"]],
            [W*0.6, W*0.4])]), Spacer(1, 8)]

Q = [("Why would you use Kafka instead of calling the services directly with REST?",
      "To decouple services: the Order service doesn't wait for payment, stock and email, and doesn't fail if one of them is down. Events wait in Kafka until each service is ready, and new services can subscribe later without changing the producer.",
      "Very common", "“What do you lose?” (Simplicity and an immediate answer; you get eventual consistency.)"),
     ("What is a partition, and how do you choose the key?",
      "A topic is split into partitions; each is an ordered log on one broker. The key decides the partition: the same key always goes to the same partition. Pick the key whose events must stay in order, like orderId.",
      "Very common", None),
     ("How do consumer groups work?",
      "Consumers with the same group id share a topic: each partition is read by one consumer in the group. Different groups each get every message. So Payment and Email each get all orders, and three Payment instances split the partitions.",
      "Very common", "“What if there are more consumers than partitions?” (The extra ones sit idle.)"),
     ("What delivery guarantee do you use and why?",
      "At-least-once: commit offsets after processing, so nothing is lost, and make consumers idempotent so duplicates are harmless. Exactly-once is possible inside Kafka with transactions, but at-least-once + idempotency also covers the database side.",
      "Very common", None),
     ("How does Kafka avoid losing data when a broker fails?",
      "Each partition is copied to several brokers (replication factor 3). With acks=all and min.insync.replicas=2, a write is confirmed only when at least two copies have it. If the leader dies, an in-sync follower becomes leader.",
      "Common", None),
     ("A consumer keeps failing on one message. What do you do?",
      "Retry with backoff for temporary errors. If it still fails or the data is bad, send it to a dead-letter topic with the error details and move on, then alert and replay it after fixing the cause.",
      "Very common", None),
     ("How do you save to the database and publish an event reliably?",
      "The outbox pattern: write the event to an outbox table in the same transaction, then a relay (polling or Debezium CDC) publishes it. Consumers must handle duplicates.",
      "Very common", None),
     ("Consumer lag is growing. How do you find the cause?",
      "Check lag per partition. Lag on all partitions: consumers are too slow or too few; add consumers or speed up processing. Lag on one partition: a hot key or a stuck message. Also check for frequent rebalances.",
      "Common", None),
     ("What is log compaction, and when would you use it?",
      "Kafka keeps only the latest message per key instead of deleting by time. Useful for “current state” topics, like the latest status of each order or user settings.",
      "Good to know", None),
     ("How do you handle a failure in the middle of a multi-service flow?",
      "With a saga: each service does its local transaction and publishes an event; on failure, compensating events undo earlier steps (refund, release stock, cancel order). Use choreography for simple flows and an orchestrator for complex ones.",
      "Common", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("6. Mock interview: 10 questions from Days 1–19", h1n),
                               Paragraph("Do this with your study partner: one asks, the other answers out loud in under a minute, <b>then</b> read the model answer.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

S = [("The interviewer says: “Your notification service sends some confirmation emails twice.”",
      "Problem: at-least-once delivery means the email consumer can see OrderCreated twice (after a rebalance or a crash before commit). Solution: keep a processed table keyed by event_id and check it before sending. Trade-off: one extra DB write per message.", None),
     ("“Payment events for an order sometimes arrive before the OrderCreated event in another service.”",
      "Problem: ordering is only guaranteed within one partition of one topic, not across topics. Solution: the consumer stores early events and applies them once the order exists, or keeps one topic per aggregate with orderId as the key. Trade-off: extra state in the consumer.", None),
     ("“During a sale, emails are delayed by 30 minutes but payments are fine.”",
      "Problem: the notification consumer group is too slow (lag growing). Solution: add consumers up to the partition count, batch email sending, or move slow work off the consumer thread. Trade-off: more instances cost more; emails are less urgent than payments, so a small delay may be acceptable.", None)]
for i, (q, a, f) in enumerate(S, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("7. Situation-based scenarios", h1n), Paragraph("Answer as <b>problem → solution → trade-off</b>.", small), Spacer(1, 4), qa(i, q, a, f)]))
    else:
        s.append(qa(i, q, a, f))

quiz = [("What key would you use for order events?", "orderId."),
        ("Two services must both get every order. How?", "Different consumer groups."),
        ("acks=all with min.insync.replicas=2 means…", "A write is confirmed once 2 replicas have it."),
        ("Where does a poison message go?", "A dead-letter topic, after retries."),
        ("Saga: who undoes a failed payment?", "Compensating events (cancel order, release stock)."),
        ("Name one case where Kafka is the wrong tool.", "The caller needs an answer right away (use REST).")]
s += [KeepTogether([Paragraph("8. Self-check quiz", h1n), Paragraph("Cover the answers and test yourself.", small), Spacer(1, 3),
                    table([["Question", "Answer (cover this column first)"]]+[[a, b] for a, b in quiz], [W*0.58, W*0.42])])]

s += [KeepTogether([Paragraph("9. Recap: Kafka in 20 days", h1n),
    table([["Days", "What you can now explain"],
           ["1–5", "Why async messaging, events, what Kafka is, message structure"],
           ["6–9", "Brokers, topics, partitions, offsets, consumer groups and rebalancing"],
           ["10–13", "Replication, acks and idempotent producers, delivery guarantees, retention and KRaft"],
           ["14–15", "Running Kafka and writing producers and consumers in Python and Java"],
           ["16–19", "Retries and DLQ, idempotent consumers, performance, outbox and CDC"],
           ["20", "Putting it all together in a system design, with sagas and trade-offs"]], [24*mm, W-24*mm]), Spacer(1, 8),
    box("<b>Well done: Kafka is complete.</b> Kafka now comes back only in the 10-minute recall look-back, and you will use it in your projects.<br/>"
        "<b>From tomorrow:</b> the 30-minute slot becomes language internals (Python for Shreyash, Java for Akanksha).", bg=GREENL, bar=GREEN)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "Kafka_Day20_System_Design_and_Mock.pdf")
build(out, "Kafka Day 20 · Kafka in System Design + Mock Interview", s)
print(preview(out, "/tmp/k20"))
