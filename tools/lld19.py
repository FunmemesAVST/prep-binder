from story import *  # run from the tools/ folder
import os

def d_roadmap():
    d = Drawing(DW, 58)
    items = ["The problem", "Call everyone", "Polling", "Observer", "vs Kafka", "Real code", "Exercise"]
    w = (DW-6*6)/7
    for i, t in enumerate(items):
        x = i*(w+6)
        f, c = (GREENL, GREEN) if i == 3 else ((REDL, RED) if i in (1, 2) else (PURPL, PURP))
        dbox(d, x, 14, w, 30, t, f, c, fs=6.9, tc=c)
        if i < 6: arrow(d, x+w, 29, x+w+6, 29, GREY, w=0.8, head=3)
    txt(d, DW/2, 3, "red = attempts that fail · green = the pattern", 6.8, GREY)
    return d

def d_observer():
    d = Drawing(DW, 170)
    dbox(d, 20, 96, 150, 50, "Order (subject)\nkeeps a list of observers\nnotifies them on change", PURPL, PURP, fs=7.4, tc=PURP)
    obs = ["EmailNotifier", "SmsNotifier", "Analytics", "LoyaltyPoints"]
    for i, n in enumerate(obs):
        y = 140 - i*36
        dbox(d, DW-170, y-12, 150, 26, n + ".on_status_changed()", GREENL, GREEN, fs=6.8, tc=GREEN)
        arrow(d, 170, 121, DW-170, y+1, GREY, w=0.9, head=4)
    txt(d, (170+DW-170)/2, 150, "notify: “status is now SHIPPED”", 7.2, ACC, font="DVB")
    dbox(d, 20, 22, 150, 40, "subscribe(observer)\nunsubscribe(observer)", BLUEL, NAVY, fs=7.2, tc=NAVY, bold=False)
    txt(d, DW/2, 8, "The Order only knows “a list of things that want updates”. Add LoyaltyPoints without touching Order.", 7.2, GREY)
    return d

s = [Paragraph("LLD Day 19", title),
     Paragraph("The Observer Pattern · told as a story: when an order's status changes, email, SMS, analytics and loyalty points all need to know", sub), Spacer(1, 8),
     box("<b>How to read these notes:</b> same story format as Strategy. Answer each <b>THINK FIRST</b> before reading on. Code is <b>Java and Python side by side</b>.<br/>"
         "<b>Why it matters:</b> Observer is the idea behind event listeners, Spring events and, at a bigger scale, Kafka's publish/subscribe (Kafka Day 3). Step 5 links the two.", bg=TEALL, bar=TEAL), Spacer(1, 6),
     frame(d_roadmap()), Spacer(1, 4)]

s += [step(1, "The problem", "One change, many things that care about it"), Spacer(1, 5),
      Paragraph("When an order moves to <b>PAID</b>, <b>SHIPPED</b> or <b>DELIVERED</b>, several parts of the system must react:", body), Spacer(1, 3),
      table([["Who", "What they do on a status change"],
             ["Email", "Send “Your order has shipped”"],
             ["SMS", "Send a short text for SHIPPED and DELIVERED"],
             ["Analytics", "Record the event for dashboards"],
             ["Loyalty points (new next month)", "Add points when the order is DELIVERED"]],
            [56*mm, W-56*mm]), Spacer(1, 5),
      think("How does the Order tell all of them, without the Order class having to know each one? What happens when loyalty points are added?"), Spacer(1, 8)]

s += [KeepTogether([step(2, "Attempt 1: the order calls everyone directly", "Simple, until the list grows"), Spacer(1, 5),
      code("class Order:\n    def set_status(self, status):\n        self.status = status\n        email_service.order_status(self, status)\n        sms_service.order_status(self, status)\n"
           "        analytics.track(\"order_status\", self.id, status)\n        # loyalty next month: edit Order again..."), Spacer(1, 4),
      verdict(False, "Order now depends on email, SMS and analytics. Every new listener means editing Order (breaks <b>OCP</b>). "
              "You can't test Order without all of them. And if SMS is down and throws an error, the status change itself may fail.")]), Spacer(1, 8)]

s += [KeepTogether([step(3, "Attempt 2: everyone checks the order every minute (polling)", "Order stays clean, but…"), Spacer(1, 5),
      think("What does polling cost when there are 1 million orders and only 200 changed in the last minute?"), Spacer(1, 5),
      verdict(False, "almost all the checks find nothing new, so it wastes database work. Updates arrive up to a minute late. "
              "And every listener needs its own logic for “what changed since I last looked?”.")]), Spacer(1, 8)]

s += [KeepTogether([step(4, "The Observer: listeners subscribe, the order notifies them", "“Don't call us, we'll call you”"), Spacer(1, 5),
      box("<b>The idea:</b> the Order (the <b>subject</b>) keeps a list of <b>observers</b>. Anyone who cares calls <b>subscribe()</b>. "
          "When the status changes, the Order loops over the list and calls the same method on each one. The Order doesn't know what they do; it just tells them.", bg=PURPL, bar=PURP), Spacer(1, 6),
      frame(d_observer()), Paragraph("Figure 1: The order only knows the observer interface. Observers can be added or removed at any time.", cap)]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>a) The observer interface and two observers</b>", h3),
      twocode("public interface OrderObserver {\n  void onStatusChanged(Order order,\n                       Status from, Status to);\n}\n\n"
              "public class EmailNotifier\n    implements OrderObserver {\n  public void onStatusChanged(\n      Order o, Status from, Status to) {\n    mail.send(o.customerEmail(),\n        \"Order \" + o.id() + \" is \" + to);\n  }\n}\n\n"
              "public class SmsNotifier\n    implements OrderObserver {\n  public void onStatusChanged(\n      Order o, Status from, Status to) {\n    if (to == Status.SHIPPED\n        || to == Status.DELIVERED)\n      sms.send(o.phone(), \"Order \" + to);\n  }\n}",
              "class OrderObserver(ABC):\n    @abstractmethod\n    def on_status_changed(self, order,\n                          old, new): ...\n\n\n"
              "class EmailNotifier(OrderObserver):\n    def on_status_changed(self, order,\n                          old, new):\n        mail.send(order.customer_email,\n                  f\"Order {order.id} is {new}\")\n\n\n\n\n"
              "class SmsNotifier(OrderObserver):\n    def on_status_changed(self, order,\n                          old, new):\n        if new in (\"SHIPPED\", \"DELIVERED\"):\n            sms.send(order.phone,\n                     f\"Order {new}\")")]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>b) The subject: the Order keeps the list and notifies</b>", h3),
      twocode("public class Order {\n  private final List<OrderObserver> observers\n      = new CopyOnWriteArrayList<>();\n  private Status status = Status.CREATED;\n\n"
              "  public void subscribe(OrderObserver o) {\n    observers.add(o);\n  }\n  public void unsubscribe(OrderObserver o) {\n    observers.remove(o);\n  }\n\n"
              "  public void setStatus(Status next) {\n    Status old = status;\n    status = next;\n    for (OrderObserver o : observers) {\n      try {\n        o.onStatusChanged(this, old, next);\n"
              "      } catch (Exception e) {\n        // one broken observer must not\n        // stop the others\n        log.warn(\"observer failed\", e);\n      }\n    }\n  }\n}",
              "class Order:\n    def __init__(self, id_):\n        self.id = id_\n        self.status = \"CREATED\"\n        self._observers = []\n\n"
              "    def subscribe(self, obs):\n        self._observers.append(obs)\n\n    def unsubscribe(self, obs):\n        self._observers.remove(obs)\n\n\n"
              "    def set_status(self, new):\n        old, self.status = self.status, new\n        for obs in list(self._observers):\n            try:\n                obs.on_status_changed(\n                    self, old, new)\n\n"
              "            except Exception:\n                # one broken observer must not\n                # stop the others\n                log.exception(\"observer failed\")")]), Spacer(1, 4),
      KeepTogether([Paragraph("<b>c) Wiring it up</b>", h3),
      twocode("order.subscribe(new EmailNotifier());\norder.subscribe(new SmsNotifier());\norder.subscribe(new Analytics());\n// next month: one line, Order unchanged\norder.subscribe(new LoyaltyPoints());\n\norder.setStatus(Status.SHIPPED);",
              "order.subscribe(EmailNotifier())\norder.subscribe(SmsNotifier())\norder.subscribe(Analytics())\n# next month: one line, Order unchanged\norder.subscribe(LoyaltyPoints())\n\norder.set_status(\"SHIPPED\")")]), Spacer(1, 4),
      verdict(True, "Order depends only on the observer interface. A new listener is one new class and one subscribe() call (<b>OCP</b>). "
              "Each observer does one job (<b>SRP</b>). Updates happen immediately, with no polling. One failing observer is caught and doesn't break the others."), Spacer(1, 6),
      Paragraph("<b>Push or pull?</b> Here the order <b>pushes</b> the details (old and new status). Another style passes only the order and lets each observer <b>pull</b> what it needs. "
                "Push is simpler; pull is more flexible when observers need different data.", small), Spacer(1, 8)]

s += [KeepTogether([step(5, "Observer vs publish/subscribe with Kafka", "Same idea, different size"), Spacer(1, 5),
      think("You already know Kafka's pub/sub (Day 3). How is it different from the Order keeping a list of observers?"), Spacer(1, 5),
      table([["", "Observer (in code)", "Pub/sub with Kafka"],
             ["Where", "Inside one program", "Between services, over the network"],
             ["Who knows whom", "The subject holds the list of observers", "Producer and consumers don't know each other; the broker sits between"],
             ["When it runs", "Usually right away, in the same thread", "Asynchronously; consumers read when ready"],
             ["If a listener is down", "Its update is lost (or must be handled)", "Messages wait in the topic until it comes back"],
             ["Use for", "UI events, in-app reactions, Spring events", "Order events shared by many services"]],
            [32*mm, (W-32*mm)/2, (W-32*mm)/2])]), Spacer(1, 4),
      Paragraph("In a real Order service you often use both: inside the service, an observer (or Spring event listener) reacts to the change and writes an event to the <b>outbox</b>; "
                "from there it goes to Kafka for other services (Kafka Day 19).", small), Spacer(1, 8)]

s += [step(6, "Where you meet Observer in real code", "Listeners, events, signals"), Spacer(1, 5),
      table([["Where", "Subject", "Observers"],
             ["Spring " + M("ApplicationEventPublisher"), "publishEvent(new OrderShipped(...))", "Methods marked " + M("@EventListener")],
             ["JavaScript in the browser", "A button", M("addEventListener(\"click\", fn)")],
             ["Java Swing / Android", "A button or view", "ActionListener, OnClickListener"],
             ["Django (Python)", "A model being saved", "Signal receivers (" + M("post_save") + ")"],
             ["Reactive libraries", "An Observable / Flux", "Subscribers (RxJava, Project Reactor, RxPY)"]],
            [52*mm, 52*mm, W-104*mm]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>Spring version of the same idea</b> (you'll see this in Java backend interviews):", body), Spacer(1, 3),
      code("public record OrderShipped(String orderId) {}\n\n"
           "@Service\nclass OrderService {\n    private final ApplicationEventPublisher events;\n    OrderService(ApplicationEventPublisher events) { this.events = events; }\n\n"
           "    void ship(Order o) {\n        o.setStatus(Status.SHIPPED);\n        events.publishEvent(new OrderShipped(o.id()));   // notify everyone\n    }\n}\n\n"
           "@Component\nclass ShippingEmail {\n    @EventListener\n    void on(OrderShipped e) { /* send the email */ }\n}")]), Spacer(1, 8)]

s += [KeepTogether([Paragraph("Pitfalls", h1n),
      table([["Pitfall", "What goes wrong", "Avoid it by"],
             ["A slow observer", "Sending email takes 2 s, so set_status takes 2 s", "Keep observers quick; hand slow work to a queue or another thread"],
             ["A failing observer", "An exception stops the loop, later observers never hear", "try/except around each call (as above)"],
             ["Forgetting to unsubscribe", "Old objects stay in the list forever (a memory leak)", "Unsubscribe when done; weak references for UI code"],
             ["Changing the list while looping", "An observer unsubscribes during notify → error or skipped items", "Loop over a copy (list(...)) or CopyOnWriteArrayList"],
             ["Expecting an order", "Code relies on Email running before SMS", "Don't: observers should not depend on each other"]],
            [36*mm, (W-36*mm)/2, (W-36*mm)/2])])]

Q = [("What is the Observer pattern? Give an example.",
      "A behavioural pattern where a subject keeps a list of observers and notifies all of them when something changes. The subject only knows the observer interface, so observers can be added or removed without changing it. Example: when an order's status changes, email, SMS and analytics observers are notified.",
      "Very common", "“How is it different from pub/sub?” (Observer is in-process and the subject knows its observers; pub/sub uses a broker, so publishers and subscribers don't know each other.)"),
     ("Observer vs publish/subscribe (Kafka)?",
      "Observer works inside one program, usually synchronously, and the subject holds the list. Pub/sub goes through a broker like Kafka: asynchronous, the sides don't know each other, and messages wait if a consumer is down.",
      "Very common", None),
     ("What problems can observers cause, and how do you handle them?",
      "A slow observer slows the subject, a failing one can stop the rest, forgotten observers leak memory, and changing the list during notify causes errors. Keep observers fast or async, catch errors per observer, unsubscribe, and loop over a copy.",
      "Common", None),
     ("Push vs pull in Observer?",
      "Push: the subject sends the changed data with the notification. Pull: the subject only says “I changed” and observers ask for what they need. Push is simpler; pull suits observers that need different data.",
      "Good to know", None),
     ("Where have you used Observer?",
      "Spring's @EventListener with ApplicationEventPublisher, Django signals, UI click listeners, or any callback list in your own code. A strong answer names one from your project and why it helped (adding a new reaction without changing the core class).",
      "Common", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

s += [KeepTogether([step("TRY IT", "Your turn: “back in stock” alerts", "Try it for 15 minutes before looking at the solution"), Spacer(1, 5),
      box("A product is out of stock. Customers can click <b>“Notify me”</b>. When the stock goes from <b>0 to more than 0</b>, every waiting customer gets one alert, "
          "and then they are <b>removed</b> from the list (it's a one-time alert).<br/><br/>"
          "<b>Build:</b> a Product with set_stock(n), notify_me(customer), and a StockObserver interface. Customers are the observers.<br/>"
          "<b>Then think:</b> what if stock changes 5 → 3? (No alert.) What if a customer clicks “Notify me” twice? Why is removing customers while looping dangerous?<br/>"
          "<b>Hint:</b> only notify when the old stock was 0 and the new stock is above 0. Take a copy of the list, clear the list, then notify the copy.", bg=PURPL, bar=PURP)]),
      PageBreak(),
      Paragraph("Solution", h1n),
      Paragraph("The product is the subject and waiting customers are the observers. A set stops duplicate sign-ups. Copying and clearing the list before notifying makes it a one-time alert and avoids changing the list while looping.", body), Spacer(1, 4),
      twocode("public interface StockObserver {\n  void backInStock(Product p);\n}\n\n"
              "public class Customer implements StockObserver {\n  private final String email;\n  public Customer(String email) {\n    this.email = email;\n  }\n  public void backInStock(Product p) {\n    mail.send(email, p.name()\n        + \" is back in stock\");\n  }\n}\n\n"
              "public class Product {\n  private final String name;\n  private int stock;\n  private final Set<StockObserver> waiting\n      = new LinkedHashSet<>();\n\n  public Product(String name) {\n    this.name = name;\n  }\n  public String name() { return name; }\n\n"
              "  public void notifyMe(StockObserver o) {\n    waiting.add(o);          // set: no duplicates\n  }\n\n"
              "  public void setStock(int next) {\n    int old = stock;\n    stock = next;\n    if (old == 0 && next > 0) {\n      List<StockObserver> toTell\n          = new ArrayList<>(waiting);\n      waiting.clear();         // one-time alert\n      for (StockObserver o : toTell) {\n        try { o.backInStock(this); }\n        catch (Exception e) {\n          log.warn(\"alert failed\", e);\n        }\n      }\n    }\n  }\n}",
              "class StockObserver(ABC):\n    @abstractmethod\n    def back_in_stock(self, product): ...\n\n\n"
              "class Customer(StockObserver):\n    def __init__(self, email):\n        self.email = email\n\n\n    def back_in_stock(self, product):\n        msg = f\"{product.name} is back in stock\"\n        mail.send(self.email, msg)\n\n\n\n"
              "class Product:\n    def __init__(self, name):\n        self.name = name\n        self.stock = 0\n        self._waiting = {}   # dict keeps order,\n                             # no duplicates\n\n\n\n\n\n"
              "    def notify_me(self, obs):\n        self._waiting[obs] = True\n\n\n"
              "    def set_stock(self, new):\n        old, self.stock = self.stock, new\n        if old == 0 and new > 0:\n            to_tell = list(self._waiting)\n\n            self._waiting.clear()   # one-time alert\n            for obs in to_tell:\n                try:\n                    obs.back_in_stock(self)\n\n                except Exception:\n                    log.exception(\"alert failed\")"), Spacer(1, 4),
      Paragraph("<b>Discuss together:</b> with 50,000 people waiting for a popular phone, sending all emails inside set_stock() would take minutes. "
                "What would you change? (Publish one “back in stock” event to Kafka, and let an email service send the alerts at its own speed: Observer inside, pub/sub outside.)", small), Spacer(1, 10)]

card = Table([[Paragraph("<b>CHEAT CARD · Observer</b>", ParagraphStyle("cc", parent=body, fontSize=13, textColor=colors.white))],
              [Paragraph("<b>What:</b> a subject keeps a list of observers and notifies them all when it changes.<br/>"
                         "<b>Why:</b> the subject doesn't know what observers do; add or remove listeners without changing it; no polling.<br/>"
                         "<b>When:</b> order status updates, UI events, Spring @EventListener, Django signals, “notify me” alerts.<br/>"
                         "<b>Principles:</b> OCP, SRP, loose coupling.<br/>"
                         "<b>Watch out for:</b> slow or failing observers, forgetting to unsubscribe, changing the list while looping.<br/>"
                         "<b>vs Kafka pub/sub:</b> Observer is in one program and usually synchronous; pub/sub goes through a broker, is async and survives a listener being down.<br/>"
                         "<b>Interview one-liner:</b> “When the order's status changes it notifies every subscribed observer, so adding loyalty points is one new class and one subscribe call.”", body)]],
             colWidths=[W])
card.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), TEAL), ("BACKGROUND", (0, 1), (-1, 1), TEALL), ("BOX", (0, 0), (-1, -1), 1.2, TEAL),
                          ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 12), ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 9)]))
s += [KeepTogether([card, Spacer(1, 8),
      box("<b>Next warm-up recall:</b> draw Figure 1 from memory and explain Observer vs Kafka pub/sub.<br/>"
          "<b>Next in LLD:</b> Command (undo/redo for a text editor).", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "LLD_Day19_Observer_Pattern.pdf")
build(out, "LLD Day 19 · Observer Pattern", s)
print(preview(out, "/tmp/l19"))
