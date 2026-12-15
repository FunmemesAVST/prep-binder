from story import *  # run from the tools/ folder
import os

def d_roadmap():
    d = Drawing(DW, 58)
    items = ["The problem", "Per combo", "if / else", "Bridge", "vs Adapter", "Real code", "Exercise"]
    w = (DW-6*6)/7
    for i, t in enumerate(items):
        x = i*(w+6)
        f, c = (GREENL, GREEN) if i == 3 else ((REDL, RED) if i in (1, 2) else (PURPL, PURP))
        dbox(d, x, 14, w, 30, t, f, c, fs=6.9, tc=c)
        if i < 6: arrow(d, x+w, 29, x+w+6, 29, GREY, w=0.8, head=3)
    txt(d, DW/2, 3, "red = attempts that fail · green = the pattern", 6.8, GREY)
    return d

def d_explosion():
    d = Drawing(DW, 130)
    types = ["OrderShipped", "PaymentFailed", "Otp"]
    chans = ["Email", "Sms", "WhatsApp", "Push"]
    txt(d, DW/2, 120, "One class per (type × channel): 3 × 4 = 12 classes, and every new channel adds 3 more", 7.8, RED, font="DVB")
    cw = (DW-20)/4
    for j, c in enumerate(chans):
        for i, t in enumerate(types):
            x = 10 + j*cw; y = 80 - i*30
            dbox(d, x+3, y, cw-6, 24, t + c, REDL, RED, fs=6.6, tc=RED, bold=False)
    return d

def d_bridge():
    d = Drawing(DW, 190)
    # abstraction side
    txt(d, 110, 178, "WHAT to say (abstraction)", 8, PURP, font="DVB")
    dbox(d, 40, 130, 140, 34, "Notification\nhas a Channel", PURPL, PURP, fs=7.8, tc=PURP)
    for i, t in enumerate(["OrderShipped", "PaymentFailed", "Otp"]):
        x = 6 + i*72
        dbox(d, x, 60, 66, 26, t, PURPL, PURP, fs=6.6, tc=PURP, bold=False)
        arrow(d, x+33, 86, 110, 130, GREY, w=0.8, head=3)
    # implementor side
    txt(d, DW-120, 178, "HOW to send it (implementation)", 8, NAVY, font="DVB")
    dbox(d, DW-190, 130, 140, 34, "Channel\n(interface)", BLUEL, NAVY, fs=7.8, tc=NAVY)
    for i, t in enumerate(["Email", "Sms", "WhatsApp", "Push"]):
        x = DW-254 + i*64
        dbox(d, x, 60, 58, 26, t, BLUEL, NAVY, fs=6.8, tc=NAVY, bold=False)
        arrow(d, x+29, 86, DW-120, 130, GREY, w=0.8, head=3)
    # bridge
    d.add(Line(180, 147, DW-190, 147, strokeColor=ACC, strokeWidth=3))
    txt(d, DW/2, 120, "the bridge:", 7.4, ACC, font="DVB")
    txt(d, DW/2, 110, "a field, not inheritance", 7.2, ACC)
    txt(d, DW/2, 34, "3 notification classes + 4 channel classes = 7 classes, combined at runtime", 7.8, GREEN, font="DVB")
    txt(d, DW/2, 20, "A new channel (Telegram) = 1 class. A new notification (RefundIssued) = 1 class. Nothing else changes.", 7, GREY)
    return d

s = [Paragraph("LLD Day 17", title),
     Paragraph("The Bridge Pattern · told as a story: order notifications that must go out over email, SMS, WhatsApp and push, without a class for every combination", sub), Spacer(1, 8),
     box("<b>How to read these notes:</b> same story format as Composite. Answer each <b>THINK FIRST</b> before reading on. "
         "Code is <b>Java and Python side by side</b>. People often confuse Bridge with Adapter and Strategy, so read step 5 carefully.", bg=TEALL, bar=TEAL), Spacer(1, 6),
     frame(d_roadmap()), Spacer(1, 4)]

s += [step(1, "The problem", "Several kinds of message × several ways to send them"), Spacer(1, 5),
      Paragraph("The Order service sends notifications: <b>order shipped</b>, <b>payment failed</b> and <b>OTP</b>. Each one is worded differently. "
                "Today they go by email; product wants SMS next sprint, then WhatsApp and push. Some users choose their channel in settings.", body), Spacer(1, 3),
      table([["Two things that change", "Examples", "Changes when"],
             ["What the message says", "OrderShipped, PaymentFailed, Otp, (later) RefundIssued", "Product adds a new kind of event"],
             ["How it's delivered", "Email, SMS, WhatsApp, Push, (later) Telegram", "We add or switch a provider"]],
            [40*mm, 74*mm, W-114*mm]), Spacer(1, 5),
      think("If you model this with inheritance, how many classes do you need for 3 message types and 4 channels? What happens when Telegram arrives?"), Spacer(1, 8)]

s += [KeepTogether([step(2, "Attempt 1: a subclass for every combination", "OrderShippedEmail, OrderShippedSms, PaymentFailedEmail …"), Spacer(1, 5),
      frame(d_explosion()), Spacer(1, 4),
      verdict(False, "the number of classes is <b>types × channels</b>: 12 now, 15 with Telegram, 20 if we add RefundIssued too. "
              "The SMS code is copied into every *Sms class, so changing the SMS provider means editing many classes.")]), Spacer(1, 8)]

s += [KeepTogether([step(3, "Attempt 2: one class per message, if/else on the channel", "Fewer classes, but…"), Spacer(1, 5),
      code("class OrderShipped:\n    def send(self, user, order):\n        text = f\"Your order {order.id} has shipped\"\n        if user.channel == \"email\":\n            smtp.send(user.email, \"Order shipped\", text)\n"
           "        elif user.channel == \"sms\":\n            sms_api.post(user.phone, text[:160])\n        elif user.channel == \"whatsapp\":\n            ...\n        # the same if/else again in PaymentFailed and Otp"), Spacer(1, 4),
      verdict(False, "every message class knows about every channel, so adding Telegram means editing all of them (breaks <b>OCP</b>). "
              "Each class also has two jobs: the wording and the sending (breaks <b>SRP</b>).")]), Spacer(1, 8)]

s += [KeepTogether([step(4, "The Bridge: split the two hierarchies and connect them with a field", "Composition over inheritance"), Spacer(1, 5),
      box("<b>The idea:</b> our class changes in <b>two separate ways</b> (what to say, and how to send it). So we make two separate groups of classes. "
          "<b>Notification</b> decides <i>what</i> to say. <b>Channel</b> decides <i>how</i> to send it. Each Notification <b>has a</b> Channel and asks it to do the sending. "
          "That “has a” link is the bridge.", bg=PURPL, bar=PURP), Spacer(1, 6),
      frame(d_bridge()), Paragraph("Figure 1: Two small hierarchies instead of one big one. Any notification can use any channel.", cap)]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>a) The implementation side: Channel</b>", h3),
      twocode("public interface Channel {\n  void deliver(User to, String subject,\n               String body);\n}\n\n"
              "public class EmailChannel implements Channel {\n  public void deliver(User to, String subject,\n                      String body) {\n    smtp.send(to.email(), subject, body);\n  }\n}\n\n"
              "public class SmsChannel implements Channel {\n  public void deliver(User to, String subject,\n                      String body) {\n    // SMS has no subject; keep it short\n    smsApi.post(to.phone(),\n        body.length() > 160\n            ? body.substring(0, 160) : body);\n  }\n}",
              "class Channel(ABC):\n    @abstractmethod\n    def deliver(self, to: User, subject: str,\n                body: str) -> None: ...\n\n\n"
              "class EmailChannel(Channel):\n    def deliver(self, to, subject, body):\n        smtp.send(to.email, subject, body)\n\n\n\n\n"
              "class SmsChannel(Channel):\n    def deliver(self, to, subject, body):\n        # SMS has no subject; keep it short\n        sms_api.post(to.phone, body[:160])")]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>b) The abstraction side: Notification holds a Channel</b>", h3),
      twocode("public abstract class Notification {\n  protected final Channel channel;   // the bridge\n\n  protected Notification(Channel channel) {\n    this.channel = channel;\n  }\n\n"
              "  public abstract void send(User to);\n}\n\n"
              "public class OrderShipped extends Notification {\n  private final Order order;\n\n  public OrderShipped(Channel ch, Order order) {\n    super(ch);\n    this.order = order;\n  }\n\n"
              "  public void send(User to) {\n    channel.deliver(to, \"Order shipped\",\n        \"Order \" + order.id() + \" shipped\");\n  }\n}\n\n"
              "public class Otp extends Notification {\n  private final String code;\n  // constructor omitted\n  public void send(User to) {\n    channel.deliver(to, \"Your OTP\",\n        code + \" is your OTP\");\n  }\n}",
              "class Notification(ABC):\n    def __init__(self, channel: Channel):\n        self.channel = channel        # the bridge\n\n\n\n\n"
              "    @abstractmethod\n    def send(self, to: User) -> None: ...\n\n\n"
              "class OrderShipped(Notification):\n    def __init__(self, channel, order):\n        super().__init__(channel)\n        self.order = order\n\n\n\n\n"
              "    def send(self, to):\n        self.channel.deliver(to, \"Order shipped\",\n            f\"Order {self.order.id} shipped\")\n\n\n\n"
              "class Otp(Notification):\n    def __init__(self, channel, code):\n        super().__init__(channel)\n        self.code = code\n\n    def send(self, to):\n        self.channel.deliver(to, \"Your OTP\",\n            f\"{self.code} is your OTP\")")]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>c) Combining them at runtime</b>", h3),
      twocode("Map<String, Channel> channels = Map.of(\n    \"email\", new EmailChannel(),\n    \"sms\", new SmsChannel());\n\n"
              "Channel ch = channels.get(user.preferredChannel());\nnew OrderShipped(ch, order).send(user);\nnew Otp(channels.get(\"sms\"), \"482913\")\n    .send(user);   // OTP always by SMS",
              "channels = {\"email\": EmailChannel(),\n            \"sms\": SmsChannel()}\n\n\n"
              "ch = channels[user.preferred_channel]\nOrderShipped(ch, order).send(user)\nOtp(channels[\"sms\"], \"482913\").send(user)\n# OTP always by SMS")]), Spacer(1, 4),
      verdict(True, "the number of classes is now <b>types + channels</b>, not types × channels. Telegram is one new class, and every notification can use it straight away (<b>OCP</b>). "
              "Wording and sending change separately (<b>SRP</b>). And each user can get a different channel at runtime, which inheritance can't do."), Spacer(1, 8)]

s += [KeepTogether([step(5, "Bridge vs Adapter vs Strategy", "They look alike in code: an object holding an interface"), Spacer(1, 5),
      think("All three put an interface behind a field. What is each one trying to achieve?"), Spacer(1, 5),
      table([["", "Bridge", "Adapter", "Strategy"],
             ["Problem", "A class changes in <b>two separate ways</b>", "An existing class doesn't fit the interface you need", "Several ways to do <b>one job</b>; pick one"],
             ["When designed", "Up front, on purpose", "Later, to fit code you can't change", "Up front"],
             ["Both sides grow?", "Yes, both sides have subclasses", "No, one wrapper per class", "Only the strategies grow"],
             ["Order project example", "Notification × Channel", "Wrap a vendor SMS SDK as an SmsChannel", "Discount rules: Flat, Percent, BuyOneGetOne"]],
            [28*mm, (W-28*mm)/3, (W-28*mm)/3, (W-28*mm)/3])]), Spacer(1, 4),
      Paragraph("They can work together. The WhatsApp vendor's SDK has its own methods, so <b>WhatsAppChannel</b> is an <b>Adapter</b> that makes it fit our Channel interface in the <b>Bridge</b>. "
                "In an interview, start with the problem you were solving. That's what tells the three apart.", small), Spacer(1, 8)]

s += [step(6, "Where you meet Bridge in real code", "One abstraction, many interchangeable back ends"), Spacer(1, 5),
      table([["Where", "Abstraction (what)", "Implementation (how)"],
             ["JDBC", "Your code using Connection, Statement", "Each database's driver (PostgreSQL, MySQL, Oracle)"],
             ["Python logging", "Logger (what to log, levels)", "Handlers: StreamHandler, FileHandler, SMTPHandler"],
             ["SLF4J (Java logging)", "The SLF4J API you call", "Logback or Log4j 2 underneath"],
             ["Payments", "PaymentService (charge, refund)", "Razorpay, Stripe, PayU gateway clients"],
             ["Cloud storage", "FileStore (save, read)", "S3, Google Cloud Storage, local disk"],
             ["UI toolkits", "Window, Button", "Windows / macOS / Linux drawing code"]],
            [36*mm, 60*mm, W-96*mm]), Spacer(1, 6),
      box("<b>From your projects:</b> if you made an interface so a feature could use different providers (email through SMTP or SES, a cache in Redis or in memory), "
          "and the feature classes also had their own subclasses, that was a Bridge.", bg=WARM, bar=ACC), Spacer(1, 8)]

s += [KeepTogether([Paragraph("Pitfalls", h1n),
      table([["Pitfall", "What goes wrong", "Avoid it by"],
             ["Using it with only one dimension", "Extra interface and classes for nothing", "Only bridge when both sides really vary"],
             ["A leaky implementation interface", "Channel grows email-only methods (setCc) that SMS can't support", "Keep Channel to what every channel can do; put extras in the message"],
             ["Hard-coding the channel inside the notification", "new SmsChannel() in the constructor: the bridge is gone", "Pass the Channel in (constructor or factory)"],
             ["Confusing it with Strategy in an interview", "Sounds like you memorised names", "Lead with the problem: two independent dimensions"]],
            [40*mm, (W-40*mm)/2, (W-40*mm)/2])])]

Q = [("What is the Bridge pattern? When would you use it?",
      "A structural pattern that splits a class into two parts that can change separately: the abstraction (what) and the implementation (how). The abstraction has a reference to the implementation and asks it to do the work. Use it when a class changes in two ways and you'd otherwise need a class for every combination: notifications × channels, shapes × renderers, payments × gateways.",
      "Very common", "“Why not inheritance?” (Types × channels classes, duplicated code, and you can't switch the channel at runtime.)"),
     ("Bridge vs Adapter?",
      "Bridge is planned from the start so two groups of classes can grow separately. Adapter is added later to make an existing class fit the interface you need. An adapter can even be one of the bridge's implementations.",
      "Very common", None),
     ("Bridge vs Strategy?",
      "The code looks similar (an object holds an interface). Strategy swaps the way one job is done, and the class using it usually has no subclasses. Bridge is about two separate dimensions, and both sides have their own subclasses.",
      "Common", None),
     ("Give a real-world example of Bridge.",
      "JDBC: application code uses Connection and Statement, and each database vendor supplies a driver that implements them. Or Python logging: a Logger delegates output to Handlers (console, file, email).",
      "Common", None),
     ("What does “composition over inheritance” have to do with Bridge?",
      "Bridge uses “has a” instead of “is a”: a notification has a channel instead of being an email notification. That keeps the number of classes small and lets you change the channel at runtime.",
      "Good to know", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

s += [KeepTogether([step("TRY IT", "Your turn: remotes and devices", "Try it for 15 minutes before looking at the solution"), Spacer(1, 5),
      box("A home-automation app has <b>devices</b> (TV, Radio) and <b>remotes</b>. A basic remote can toggle power and change volume; "
          "an <b>advanced remote</b> also has <b>mute</b>.<br/><br/>"
          "<b>Build:</b> a Device interface (is_on, enable, disable, get_volume, set_volume) with TV and Radio, and a Remote that holds a Device, plus AdvancedRemote with mute().<br/>"
          "<b>Then think:</b> how many classes would you need with inheritance only (TvBasicRemote, TvAdvancedRemote, RadioBasicRemote…)? What do you add for a SmartSpeaker?<br/>"
          "<b>Hint:</b> the remote never checks which device it has; it only calls the Device interface.", bg=PURPL, bar=PURP)]),
      PageBreak(),
      Paragraph("Solution", h1n),
      Paragraph("Device is the implementation side; Remote is the abstraction and AdvancedRemote refines it. Any remote works with any device: 2 + 2 classes instead of 4, and a SmartSpeaker is one new class.", body), Spacer(1, 4),
      twocode("public interface Device {\n  boolean isOn();\n  void enable();\n  void disable();\n  int getVolume();\n  void setVolume(int v);\n}\n\n"
              "public class Tv implements Device {\n  private boolean on; private int volume = 30;\n  public boolean isOn() { return on; }\n  public void enable() { on = true; }\n  public void disable() { on = false; }\n  public int getVolume() { return volume; }\n"
              "  public void setVolume(int v) {\n    volume = Math.max(0, Math.min(100, v));\n  }\n}\n// Radio: the same shape\n\n"
              "public class Remote {\n  protected final Device device;   // bridge\n  public Remote(Device d) { device = d; }\n\n  public void togglePower() {\n    if (device.isOn()) device.disable();\n    else device.enable();\n  }\n"
              "  public void volumeUp() {\n    device.setVolume(device.getVolume() + 10);\n  }\n  public void volumeDown() {\n    device.setVolume(device.getVolume() - 10);\n  }\n}\n\n"
              "public class AdvancedRemote extends Remote {\n  public AdvancedRemote(Device d) { super(d); }\n  public void mute() { device.setVolume(0); }\n}\n\n"
              "new AdvancedRemote(new Tv()).mute();",
              "class Device(ABC):\n    @abstractmethod\n    def is_on(self) -> bool: ...\n    @abstractmethod\n    def enable(self): ...\n    @abstractmethod\n    def disable(self): ...\n    @abstractmethod\n    def get_volume(self) -> int: ...\n    @abstractmethod\n    def set_volume(self, v: int): ...\n\n"
              "class Tv(Device):\n    def __init__(self):\n        self._on, self._volume = False, 30\n    def is_on(self): return self._on\n    def enable(self): self._on = True\n    def disable(self): self._on = False\n    def get_volume(self): return self._volume\n"
              "    def set_volume(self, v):\n        self._volume = max(0, min(100, v))\n# Radio: the same shape\n\n"
              "class Remote:\n    def __init__(self, device: Device):\n        self.device = device        # bridge\n\n    def toggle_power(self):\n        if self.device.is_on():\n            self.device.disable()\n        else:\n            self.device.enable()\n"
              "    def volume_up(self):\n        d = self.device\n        d.set_volume(d.get_volume() + 10)\n    def volume_down(self):\n        d = self.device\n        d.set_volume(d.get_volume() - 10)\n\n"
              "class AdvancedRemote(Remote):\n    def mute(self):\n        self.device.set_volume(0)\n\n\n\nAdvancedRemote(Tv()).mute()"), Spacer(1, 4),
      Paragraph("<b>Discuss together:</b> where would an <b>unmute</b> that restores the old volume keep that value, in the remote or the device? "
                "And if a vendor's speaker SDK has methods like powerOn() and vol(n), which pattern lets it become a Device? (Adapter.)", small), Spacer(1, 10)]

card = Table([[Paragraph("<b>CHEAT CARD · Bridge</b>", ParagraphStyle("cc", parent=body, fontSize=13, textColor=colors.white))],
              [Paragraph("<b>What:</b> split a class that varies in two directions into two hierarchies, <b>abstraction</b> (what) and <b>implementation</b> (how), linked by a field.<br/>"
                         "<b>Why:</b> classes grow as A + B instead of A × B; either side changes without touching the other; the implementation can be chosen at runtime.<br/>"
                         "<b>When:</b> notifications × channels, shapes × renderers, services × providers (JDBC drivers, logging handlers, payment gateways).<br/>"
                         "<b>Principles:</b> composition over inheritance, OCP, SRP.<br/>"
                         "<b>vs Adapter:</b> Bridge is designed up front; Adapter fixes a mismatch afterwards (and can be one of the implementations).<br/>"
                         "<b>vs Strategy:</b> Strategy swaps an algorithm for one task; Bridge has two hierarchies that both grow.<br/>"
                         "<b>Interview one-liner:</b> “A notification has a channel instead of being an email notification, so 3 types and 4 channels are 7 classes, not 12.”", body)]],
             colWidths=[W])
card.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), TEAL), ("BACKGROUND", (0, 1), (-1, 1), TEALL), ("BOX", (0, 0), (-1, -1), 1.2, TEAL),
                          ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 12), ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 9)]))
s += [KeepTogether([card, Spacer(1, 8),
      box("<b>Next warm-up recall:</b> draw Figure 1 from memory and explain Bridge vs Adapter in two sentences.<br/>"
          "<b>Next in LLD:</b> the behavioural patterns start: Strategy (tomorrow), then Observer and Command.", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "LLD_Day17_Bridge_Pattern.pdf")
build(out, "LLD Day 17 · Bridge Pattern", s)
print(preview(out, "/tmp/l17"))
