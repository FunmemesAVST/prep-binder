from story import *  # run from the tools/ folder
import os

def d_roadmap():
    d = Drawing(DW, 58)
    items = ["The problem", "if / elif", "Subclasses", "Strategy", "vs State", "Real code", "Exercise"]
    w = (DW-6*6)/7
    for i, t in enumerate(items):
        x = i*(w+6)
        f, c = (GREENL, GREEN) if i == 3 else ((REDL, RED) if i in (1, 2) else (PURPL, PURP))
        dbox(d, x, 14, w, 30, t, f, c, fs=6.9, tc=c)
        if i < 6: arrow(d, x+w, 29, x+w+6, 29, GREY, w=0.8, head=3)
    txt(d, DW/2, 3, "red = attempts that fail · green = the pattern", 6.8, GREY)
    return d

def d_strategy():
    d = Drawing(DW, 170)
    dbox(d, 10, 100, 130, 44, "Checkout\nhas a DiscountStrategy", PURPL, PURP, fs=7.6, tc=PURP)
    dbox(d, DW/2-60, 100, 140, 44, "DiscountStrategy\n(interface)\ndiscount(cart) → paise", BLUEL, NAVY, fs=7.2, tc=NAVY)
    d.add(Line(140, 122, DW/2-60, 122, strokeColor=ACC, strokeWidth=2.5))
    txt(d, (140+DW/2-60)/2, 128, "uses", 7, ACC, font="DVB")
    names = ["NoDiscount", "PercentOff\n(festival 10%)", "FlatOff\n(₹200 over ₹1,000)", "BuyOneGetOne"]
    w = 104
    for i, n in enumerate(names):
        x = 40 + i*(w+12)
        dbox(d, x, 30, w, 38, n, GREENL, GREEN, fs=6.9, tc=GREEN)
        arrow(d, x+w/2, 68, DW/2+10, 100, GREY, w=0.8, head=3)
    txt(d, DW/2, 12, "Checkout never asks “which discount is this?”. It just calls discount(cart). A new offer = one new class.", 7.2, GREY)
    return d

s = [Paragraph("LLD Day 18", title),
     Paragraph("The Strategy Pattern · the first behavioural pattern · told as a story: discounts at checkout that marketing keeps changing", sub), Spacer(1, 8),
     box("<b>How to read these notes:</b> same story format as Bridge. Answer each <b>THINK FIRST</b> before reading on. Code is <b>Java and Python side by side</b>.<br/>"
         "<b>New group of patterns:</b> creational patterns were about <i>making</i> objects, structural ones about <i>connecting</i> them. "
         "<b>Behavioural</b> patterns are about <i>how objects share the work</i>. Strategy is the simplest and most used one.", bg=TEALL, bar=TEAL), Spacer(1, 6),
     frame(d_roadmap()), Spacer(1, 4)]

s += [step(1, "The problem", "One job, many ways to do it"), Spacer(1, 5),
      Paragraph("At checkout, the Order service works out the discount. Marketing runs different offers, and they change every few weeks:", body), Spacer(1, 3),
      table([["Offer", "Rule"],
             ["No offer", "No discount"],
             ["Festival sale", "10% off the cart"],
             ["Flat offer", "₹200 off if the cart is ₹1,000 or more"],
             ["Buy one get one", "The cheapest item in each pair is free"],
             ["Coming next month", "First-order discount, card offers…"]],
            [44*mm, W-44*mm]), Spacer(1, 5),
      think("Where would you put this logic so that adding next month's offer doesn't mean editing the checkout code?"), Spacer(1, 8)]

s += [KeepTogether([step(2, "Attempt 1: an if / elif chain in checkout", "The first thing everyone writes"), Spacer(1, 5),
      code("def discount(cart, offer):\n    if offer == \"none\":\n        return 0\n    elif offer == \"festival\":\n        return cart.total * 10 // 100\n"
           "    elif offer == \"flat200\":\n        return 200_00 if cart.total >= 1_000_00 else 0\n    elif offer == \"bogo\":\n        ...  # 15 lines\n    # first-order? card offers? keep adding elif..."), Spacer(1, 4),
      verdict(False, "every new offer means editing this function and retesting all the old offers (breaks <b>OCP</b>). "
              "It keeps growing, and you can't test one offer on its own.")]), Spacer(1, 8)]

s += [KeepTogether([step(3, "Attempt 2: a subclass of Checkout for each offer", "FestivalCheckout, FlatOffCheckout …"), Spacer(1, 5),
      think("What happens when the customer applies a coupon after the checkout object was already created? And when checkout also varies by payment method?"), Spacer(1, 5),
      verdict(False, "an object can't change its class, so you can't switch the offer at runtime. "
              "And if checkout also varies by payment method, you get offers × payment methods classes (the same explosion as Bridge's step 2).")]), Spacer(1, 8)]

s += [KeepTogether([step(4, "The Strategy: put each way of doing the job in its own class", "Checkout has a strategy and calls it"), Spacer(1, 5),
      box("<b>The idea:</b> take the part that changes (how to calculate the discount) out of Checkout. Put each version in its own small class with the <b>same method</b>. "
          "Checkout <b>has a</b> strategy and calls it, without knowing which one it is. You can swap the strategy at any time.", bg=PURPL, bar=PURP), Spacer(1, 6),
      frame(d_strategy()), Paragraph("Figure 1: Checkout depends only on the interface. Each offer is one small class.", cap)]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>a) The strategies</b>", h3),
      twocode("public interface DiscountStrategy {\n  long discountPaise(Cart cart);\n}\n\n"
              "public class NoDiscount\n    implements DiscountStrategy {\n  public long discountPaise(Cart c) { return 0; }\n}\n\n"
              "public class PercentOff\n    implements DiscountStrategy {\n  private final int pct;\n  public PercentOff(int pct) { this.pct = pct; }\n  public long discountPaise(Cart c) {\n    return c.totalPaise() * pct / 100;\n  }\n}\n\n"
              "public class FlatOff\n    implements DiscountStrategy {\n  private final long off, minCart;\n  public FlatOff(long off, long minCart) {\n    this.off = off; this.minCart = minCart;\n  }\n  public long discountPaise(Cart c) {\n    return c.totalPaise() >= minCart ? off : 0;\n  }\n}",
              "class DiscountStrategy(ABC):\n    @abstractmethod\n    def discount_paise(self, cart) -> int: ...\n\n"
              "class NoDiscount(DiscountStrategy):\n    def discount_paise(self, cart):\n        return 0\n\n"
              "class PercentOff(DiscountStrategy):\n    def __init__(self, pct):\n        self.pct = pct\n\n    def discount_paise(self, cart):\n        return cart.total * self.pct // 100\n\n\n"
              "class FlatOff(DiscountStrategy):\n    def __init__(self, off, min_cart):\n        self.off, self.min_cart = off, min_cart\n\n\n    def discount_paise(self, cart):\n        if cart.total >= self.min_cart:\n            return self.off\n        return 0")]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>b) Checkout uses whichever strategy it is given</b>", h3),
      twocode("public class Checkout {\n  private DiscountStrategy discount\n      = new NoDiscount();\n\n"
              "  public void setDiscount(DiscountStrategy d) {\n    this.discount = d;      // swap at runtime\n  }\n\n"
              "  public long payablePaise(Cart cart) {\n    long off = discount.discountPaise(cart);\n    return cart.totalPaise() - off;\n  }\n}\n\n"
              "// choose by coupon code\nMap<String, DiscountStrategy> offers = Map.of(\n  \"FESTIVE10\", new PercentOff(10),\n  \"FLAT200\", new FlatOff(200_00, 1_000_00));\n\n"
              "checkout.setDiscount(\n    offers.getOrDefault(code, new NoDiscount()));",
              "class Checkout:\n    def __init__(self):\n        self.discount = NoDiscount()\n\n\n"
              "    def set_discount(self, d):\n        self.discount = d          # swap at runtime\n\n\n"
              "    def payable_paise(self, cart):\n        off = self.discount.discount_paise(cart)\n        return cart.total - off\n\n\n\n"
              "# choose by coupon code\noffers = {\n    \"FESTIVE10\": PercentOff(10),\n    \"FLAT200\": FlatOff(200_00, 1_000_00),\n}\n"
              "checkout.set_discount(\n    offers.get(code, NoDiscount()))")]), Spacer(1, 4),
      KeepTogether([Paragraph("<b>c) Short version: a strategy can just be a function</b>", h3),
      Paragraph("When a strategy is one small method, you don't need a class. Java's lambdas and Python's functions are strategies too:", body), Spacer(1, 3),
      twocode("// DiscountStrategy has one method,\n// so a lambda fits it\nDiscountStrategy festival =\n    c -> c.totalPaise() * 10 / 100;\ncheckout.setDiscount(festival);",
              "# in Python, functions are objects:\n# pass the function itself\ndef festival(cart):\n    return cart.total * 10 // 100\n\ncheckout.set_discount_fn(festival)")]), Spacer(1, 4),
      verdict(True, "a new offer is one new class (or function) and checkout doesn't change (<b>OCP</b>). Each offer can be tested alone (<b>SRP</b>). "
              "The offer can be swapped at runtime, for example when a coupon is applied. Checkout depends on the interface, not on the offers (<b>DIP</b>)."), Spacer(1, 8)]

s += [KeepTogether([step(5, "Strategy vs Bridge vs State", "Three patterns that all hold an interface in a field"), Spacer(1, 5),
      table([["", "Strategy", "Bridge (Day 17)", "State (later)"],
             ["Problem", "Many ways to do <b>one job</b>", "A class changes in <b>two separate ways</b>", "Behaviour depends on the object's <b>current state</b>"],
             ["Who chooses", "The caller picks the strategy", "Set up when the object is built", "The object switches state by itself"],
             ["Example", "Discount rules, sort order", "Notification × Channel", "Order: Created → Paid → Shipped"]],
            [24*mm, (W-24*mm)/3, (W-24*mm)/3, (W-24*mm)/3])]), Spacer(1, 4),
      Paragraph("<b>Easy way to remember:</b> Strategy = “<i>how</i> should I do this job?”, chosen from outside. State = “<i>what</i> am I right now?”, changed from inside.", small), Spacer(1, 8)]

s += [step(6, "Where you meet Strategy in real code", "You've already used it many times"), Spacer(1, 5),
      table([["Where", "The strategy"],
             ["Java " + M("Collections.sort(list, comparator)"), "The Comparator decides the order"],
             ["Python " + M("sorted(items, key=...)"), "The key function decides the order"],
             ["Spring: several beans for one interface", "Inject " + M("Map&lt;String, PaymentGateway&gt;") + " and pick one by name"],
             ["Kafka producer " + M("compression.type") + " (Kafka Day 18)", "gzip, snappy, lz4 or zstd: one job (compress), many ways"],
             ["Retry with backoff (Kafka Day 16)", "Fixed, exponential, exponential with jitter"],
             ["Payment gateways", "Razorpay, Stripe, PayU behind one interface"]],
            [70*mm, W-70*mm]), Spacer(1, 6),
      box("<b>From your projects:</b> any time you passed a function or an object to choose <i>how</i> something is done (a sort key, a retry policy, a validator, a pricing rule), that was Strategy. "
          "It's a good example to give in interviews.", bg=WARM, bar=ACC), Spacer(1, 8)]

s += [KeepTogether([Paragraph("Pitfalls", h1n),
      table([["Pitfall", "What goes wrong", "Avoid it by"],
             ["A class for every one-liner", "Lots of tiny files for 2-line rules", "Use lambdas / functions for simple strategies"],
             ["The if/else just moves", "if code == 'FESTIVE10' ... now picks the strategy", "Use a map (code → strategy) or a factory, filled from config"],
             ["Strategies need lots of data", "discount(cart, user, date, region, ...) keeps growing", "Pass one context object (the Cart or an OrderContext)"],
             ["Strategies that keep state", "Two checkouts share one strategy object and mix data", "Keep strategies stateless, or create one per use"]],
            [40*mm, (W-40*mm)/2, (W-40*mm)/2])])]

Q = [("What is the Strategy pattern? When would you use it?",
      "A behavioural pattern where each way of doing a job is in its own class behind one interface, and the main class holds one of them and calls it. Use it when there are several ways to do the same thing (discounts, sorting, payment gateways, retry policies) and you want to add or swap them without editing the main class.",
      "Very common", "“How does it remove if/else?” (Each branch becomes a class; the caller picks one through a map or factory.)"),
     ("Strategy vs State?",
      "Both hold an interface in a field. In Strategy, the caller chooses the algorithm and it usually doesn't change by itself. In State, the object moves between states on its own (an order going Created → Paid → Shipped), and each state decides what happens next.",
      "Very common", None),
     ("Strategy vs Bridge?",
      "Strategy swaps one algorithm for a single job. Bridge splits a class that changes in two separate ways into two hierarchies. The code looks similar; the problem is different.",
      "Common", None),
     ("Do you need a class for every strategy?",
      "No. If the strategy is a single method, a Java lambda or a Python function is enough, for example Comparator lambdas or sorted(key=...). Use classes when a strategy has settings or several methods.",
      "Common", None),
     ("Which SOLID principles does Strategy support?",
      "OCP (add new strategies without editing the context), SRP (each strategy does one thing), and DIP (the context depends on the interface, not on concrete strategies).",
      "Good to know", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

s += [KeepTogether([step("TRY IT", "Your turn: shipping cost", "Try it for 15 minutes before looking at the solution"), Spacer(1, 5),
      box("The customer picks a delivery option at checkout:<br/>"
          "• <b>Standard:</b> ₹40, free if the cart is ₹500 or more<br/>"
          "• <b>Express:</b> ₹100 + ₹10 per kg<br/>"
          "• <b>Same day:</b> ₹150, only for pincodes starting with 110 (Delhi); otherwise not available<br/><br/>"
          "<b>Build:</b> a ShippingStrategy interface and the three strategies, and pick one from the customer's choice using a map.<br/>"
          "<b>Then think:</b> how do you add “Free for Prime members” without editing the others? How should “not available” be reported?<br/>"
          "<b>Hint:</b> the strategy needs the cart total, the weight and the pincode. Pass one object that has all three.", bg=PURPL, bar=PURP)]),
      PageBreak(),
      Paragraph("Solution", h1n),
      Paragraph("Each option is a strategy. The order (cart total, weight, pincode) is passed as one object. “Not available” is an exception the checkout can show as a message.", body), Spacer(1, 4),
      twocode("public record Parcel(long totalPaise, double kg,\n                     String pincode) {}\n\n"
              "public interface ShippingStrategy {\n  long costPaise(Parcel p);\n}\n\n"
              "public class Standard\n    implements ShippingStrategy {\n  public long costPaise(Parcel p) {\n    return p.totalPaise() >= 500_00 ? 0 : 40_00;\n  }\n}\n\n"
              "public class Express\n    implements ShippingStrategy {\n  public long costPaise(Parcel p) {\n    return 100_00 + Math.round(p.kg() * 10_00);\n  }\n}\n\n"
              "public class SameDay\n    implements ShippingStrategy {\n  public long costPaise(Parcel p) {\n    if (!p.pincode().startsWith(\"110\"))\n      throw new IllegalStateException(\n          \"Not available for this pincode\");\n    return 150_00;\n  }\n}\n\n"
              "Map<String, ShippingStrategy> options = Map.of(\n    \"standard\", new Standard(),\n    \"express\", new Express(),\n    \"same_day\", new SameDay());\n\n"
              "long cost = options.get(choice).costPaise(parcel);",
              "@dataclass(frozen=True)\nclass Parcel:\n    total: int      # paise\n    kg: float\n    pincode: str\n\n"
              "class ShippingStrategy(ABC):\n    @abstractmethod\n    def cost_paise(self, p: Parcel) -> int: ...\n\n"
              "class Standard(ShippingStrategy):\n    def cost_paise(self, p):\n        return 0 if p.total >= 500_00 else 40_00\n\n\n"
              "class Express(ShippingStrategy):\n    def cost_paise(self, p):\n        return 100_00 + round(p.kg * 10_00)\n\n\n"
              "class SameDay(ShippingStrategy):\n    def cost_paise(self, p):\n        if not p.pincode.startswith(\"110\"):\n            raise ValueError(\n                \"Not available for this pincode\")\n        return 150_00\n\n\n"
              "options = {\n    \"standard\": Standard(),\n    \"express\": Express(),\n    \"same_day\": SameDay(),\n}\n\n\n"
              "cost = options[choice].cost_paise(parcel)"), Spacer(1, 4),
      Paragraph("<b>Discuss together:</b> “Free for Prime members” could be a new strategy, or a <b>Decorator</b> (Day 13) that wraps any strategy and returns 0 for Prime users. Which is better, and why? "
                "(The decorator works with all three options without copying them.)", small), Spacer(1, 10)]

card = Table([[Paragraph("<b>CHEAT CARD · Strategy</b>", ParagraphStyle("cc", parent=body, fontSize=13, textColor=colors.white))],
              [Paragraph("<b>What:</b> each way of doing a job in its own class behind one interface; the main class has one and calls it.<br/>"
                         "<b>Why:</b> no if/else chains; add a new way without editing old code; swap at runtime; test each one alone.<br/>"
                         "<b>When:</b> discounts, pricing, shipping, sorting, payment gateways, retry and backoff policies, compression.<br/>"
                         "<b>Principles:</b> OCP, SRP, DIP.<br/>"
                         "<b>Short form:</b> a lambda (Java) or a function (Python) when the strategy is one method.<br/>"
                         "<b>vs State:</b> the caller picks a strategy; a state changes itself. <b>vs Bridge:</b> one job vs two dimensions.<br/>"
                         "<b>Interview one-liner:</b> “Checkout has a DiscountStrategy. A new offer is a new class in a map, and checkout never changes.”", body)]],
             colWidths=[W])
card.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), TEAL), ("BACKGROUND", (0, 1), (-1, 1), TEALL), ("BOX", (0, 0), (-1, -1), 1.2, TEAL),
                          ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 12), ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 9)]))
s += [KeepTogether([card, Spacer(1, 8),
      box("<b>Next warm-up recall:</b> draw Figure 1 from memory and explain Strategy vs State in one line each.<br/>"
          "<b>Next in LLD:</b> Observer (order updates to email, SMS and analytics), then Command.", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "LLD_Day18_Strategy_Pattern.pdf")
build(out, "LLD Day 18 · Strategy Pattern", s)
print(preview(out, "/tmp/l18"))
