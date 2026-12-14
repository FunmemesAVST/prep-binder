from story import *  # run from the tools/ folder
import os

def d_roadmap():
    d = Drawing(DW, 58)
    items = ["The problem", "Type checks", "Two lists", "Composite", "Where add() goes", "Real examples", "Exercise"]
    w = (DW-6*6)/7
    for i, t in enumerate(items):
        x = i*(w+6)
        f, c = (GREENL, GREEN) if i == 3 else ((REDL, RED) if i in (1, 2) else (PURPL, PURP))
        dbox(d, x, 14, w, 30, t, f, c, fs=7.0, tc=c)
        if i < 6: arrow(d, x+w, 29, x+w+6, 29, GREY, w=0.8, head=3)
    txt(d, DW/2, 3, "red = attempts that fail · green = the pattern", 6.8, GREY)
    return d

def d_tree():
    d = Drawing(DW, 200)
    # root
    dbox(d, DW/2-70, 160, 140, 32, "Cart\n(composite)", PURPL, PURP, fs=7.8, tc=PURP)
    kids = [(30, "Headphones\n₹2,000 (leaf)", False), (DW/2-60, "Work-from-home combo\n10% off (composite)", True), (DW-150, "Charger\n₹1,000 (leaf)", False)]
    for x, t, comp in kids:
        dbox(d, x, 100, 120, 36, t, PURPL if comp else BLUEL, PURP if comp else NAVY, fs=7.2, tc=PURP if comp else NAVY)
        arrow(d, DW/2, 160, x+60, 136, GREY, w=0.9, head=4)
    gk = [(DW/2-170, "Keyboard\n₹3,000 (leaf)", False), (DW/2-50, "Mouse\n₹1,000 (leaf)", False), (DW/2+70, "Desk-lamp kit\n(composite)", True)]
    for x, t, comp in gk:
        dbox(d, x, 42, 110, 34, t, PURPL if comp else BLUEL, PURP if comp else NAVY, fs=7, tc=PURP if comp else NAVY)
        arrow(d, DW/2, 100, x+55, 76, GREY, w=0.9, head=4)
    for j, (x, t) in enumerate([(DW/2+40, "Lamp ₹2,500"), (DW/2+140, "Bulb ₹300")]):
        dbox(d, x, 2, 90, 22, t, BLUEL, NAVY, fs=6.8, tc=NAVY, bold=False)
        arrow(d, DW/2+125, 42, x+45, 24, GREY, w=0.8, head=3)
    txt(d, 70, 30, "Every box answers price().", 7.2, GREEN, font="DVB")
    txt(d, 70, 18, "A composite asks its children", 7, GREEN)
    txt(d, 70, 6, "and adds them up.", 7, GREEN)
    return d

def d_safe():
    d = Drawing(DW, 150)
    half = DW/2-6
    panels = [("Transparent composite", "add()/remove() on the shared interface", ["+ callers treat everything the same", "− a leaf must reject add()", "  (throws at runtime)", "Used by: Java AWT, many UI trees"], PURP, PURPL),
              ("Safe composite", "add()/remove() only on the composite class", ["+ a leaf can't be given children", "  (caught at compile time)", "− code that builds the tree must", "  know which class it holds"], GREEN, GREENL)]
    for k, (head, subt, lines, c, f) in enumerate(panels):
        x0 = k*(half+12)
        d.add(Rect(x0, 4, half, 140, rx=6, ry=6, fillColor=f, strokeColor=c))
        txt(d, x0+half/2, 126, head, 8.4, c, font="DVB")
        txt(d, x0+half/2, 110, subt, 7, GREY)
        for i, ln in enumerate(lines):
            txt(d, x0+14, 86-i*15, ln, 7.2, colors.black if not ln.startswith("Used") else GREY, anchor="start")
    return d

s = [Paragraph("LLD Day 16", title),
     Paragraph("The Composite Pattern · told as a story: a cart with products, combo bundles and bundles inside bundles, and one price() that works for all of them", sub), Spacer(1, 8),
     box("<b>How to read these notes:</b> same story format as Decorator, Facade and Proxy. Answer each <b>THINK FIRST</b> before reading on. "
         "Code is <b>Java and Python side by side</b>. Composite is the last structural pattern; it's all about <b>trees</b>, so it connects to recursion and to SQL Day 14 (recursive CTEs).", bg=TEALL, bar=TEAL), Spacer(1, 6),
     frame(d_roadmap()), Spacer(1, 4)]

s += [step(1, "The problem", "Combos, and combos inside combos"), Spacer(1, 5),
      Paragraph("Your Order service sells single products, and marketing now wants <b>combo bundles</b>: a “Work-from-home combo” with a keyboard, a mouse and a <b>desk-lamp kit</b>, which is itself a small bundle. "
                "Each bundle can have its own discount. The cart can hold products and bundles side by side.", body), Spacer(1, 3),
      table([["Requirement", "Detail"],
             ["Total price", "Cart total = products + bundles, each bundle applying its own discount to whatever is inside it"],
             ["Any depth", "Bundles can contain products and other bundles, nested to any level"],
             ["Other questions later", "Total weight for shipping, “is everything in stock?”, list of all SKUs for the warehouse"]],
            [36*mm, W-36*mm]), Spacer(1, 5),
      think("How would you write cart.total() so it works for a product, a bundle, and a bundle inside a bundle?"), Spacer(1, 8)]

s += [KeepTogether([step(2, "Attempt 1: check the type everywhere", "if it's a product do this, if it's a bundle do that"), Spacer(1, 5),
      code("def total(items):\n    sum_ = 0\n    for it in items:\n        if isinstance(it, Product):\n            sum_ += it.price\n        elif isinstance(it, Bundle):\n            sum_ += total(it.items) * (1 - it.discount)\n        # a new kind of item? edit this function... and weight(), and in_stock()..."), Spacer(1, 4),
      verdict(False, "every operation (price, weight, stock, SKUs) repeats the same if/else on types, so a new item type (a gift card, a subscription) means editing all of them "
              "(breaks <b>OCP</b>); the logic for a bundle lives outside the bundle, so the class knows nothing about its own price.")]), Spacer(1, 8)]

s += [KeepTogether([step(3, "Attempt 2: keep two separate lists", "cart.products and cart.bundles"), Spacer(1, 5),
      think("Why not give Cart a list of products and a separate list of bundles?"), Spacer(1, 5),
      verdict(False, "it works for one level only. A bundle that contains a bundle needs its own two lists, and every loop now walks two lists at every level; "
              "the order the customer added things is lost, and the caller still has to know which kind of thing it's holding.")]), Spacer(1, 8)]

s += [KeepTogether([step(4, "The Composite: one interface for a part and a whole", "Leaves do the work; composites ask their children"), Spacer(1, 5),
      box("<b>The idea in one line:</b> make a single item and a group of items share <b>one interface</b> (CartItem with price()). A <b>leaf</b> (Product) answers directly; "
          "a <b>composite</b> (Bundle) holds a list of CartItems and answers by asking each child and combining the results. The caller never checks which one it has.", bg=PURPL, bar=PURP), Spacer(1, 6),
      frame(d_tree()), Paragraph("Figure 1: The cart as a tree. Leaves are products; composites are the cart and bundles. One call to price() at the top walks the whole tree.", cap)]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>a) The component interface and the leaf</b>", h3),
      twocode("public interface CartItem {\n  long pricePaise();\n  int weightGrams();\n}\n\n"
              "public final class Product implements CartItem {\n  private final String sku;\n  private final long pricePaise;\n  private final int weightGrams;\n  // constructor omitted\n\n"
              "  public long pricePaise() { return pricePaise; }\n  public int weightGrams() { return weightGrams; }\n}",
              "class CartItem(ABC):\n    @abstractmethod\n    def price_paise(self) -> int: ...\n\n    @abstractmethod\n    def weight_grams(self) -> int: ...\n\n\n"
              "@dataclass(frozen=True)\nclass Product(CartItem):\n    sku: str\n    price: int        # paise\n    weight: int       # grams\n\n"
              "    def price_paise(self): return self.price\n    def weight_grams(self): return self.weight")]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>b) The composite: a bundle of CartItems</b>", h3),
      twocode("public class Bundle implements CartItem {\n  private final String name;\n  private final int discountPct;   // e.g. 10\n  private final List<CartItem> children\n      = new ArrayList<>();\n\n"
              "  public Bundle(String name, int pct) {\n    this.name = name; this.discountPct = pct;\n  }\n\n  public Bundle add(CartItem item) {\n    children.add(item);\n    return this;\n  }\n\n"
              "  public long pricePaise() {\n    long sum = 0;\n    for (CartItem c : children)\n      sum += c.pricePaise();   // leaf or bundle\n    return sum * (100 - discountPct) / 100;\n  }\n\n"
              "  public int weightGrams() {\n    return children.stream()\n        .mapToInt(CartItem::weightGrams).sum();\n  }\n}",
              "class Bundle(CartItem):\n    def __init__(self, name, discount_pct=0):\n        self.name = name\n        self.discount_pct = discount_pct\n        self._children: list[CartItem] = []\n\n\n\n\n\n"
              "    def add(self, item: CartItem):\n        self._children.append(item)\n        return self\n\n\n"
              "    def price_paise(self):\n        # each child: leaf or bundle\n        total = sum(c.price_paise()\n                    for c in self._children)\n        pct = 100 - self.discount_pct\n        return total * pct // 100\n\n"
              "    def weight_grams(self):\n        return sum(c.weight_grams()\n                   for c in self._children)")]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>c) Building and using the tree (the caller doesn't care what's inside)</b>", h3),
      twocode("CartItem lamp = new Bundle(\"Desk-lamp kit\", 0)\n    .add(new Product(\"LAMP\", 2_500_00, 900))\n    .add(new Product(\"BULB\", 300_00, 50));\n\n"
              "CartItem wfh = new Bundle(\"WFH combo\", 10)\n    .add(new Product(\"KB\", 3_000_00, 700))\n    .add(new Product(\"MOUSE\", 1_000_00, 100))\n    .add(lamp);\n\n"
              "Bundle cart = new Bundle(\"Cart\", 0)\n    .add(new Product(\"HP\", 2_000_00, 250))\n    .add(wfh)\n    .add(new Product(\"CHG\", 1_000_00, 150));\n\n"
              "cart.pricePaise();   // one call, whole tree",
              "lamp = (Bundle(\"Desk-lamp kit\")\n        .add(Product(\"LAMP\", 2_500_00, 900))\n        .add(Product(\"BULB\", 300_00, 50)))\n\n"
              "wfh = (Bundle(\"WFH combo\", discount_pct=10)\n       .add(Product(\"KB\", 3_000_00, 700))\n       .add(Product(\"MOUSE\", 1_000_00, 100))\n       .add(lamp))\n\n"
              "cart = (Bundle(\"Cart\")\n        .add(Product(\"HP\", 2_000_00, 250))\n        .add(wfh)\n        .add(Product(\"CHG\", 1_000_00, 150)))\n\n"
              "cart.price_paise()   # one call, whole tree")]), Spacer(1, 4),
      Paragraph("Here the lamp kit has no discount of its own; the WFH combo takes 10% off everything inside it, including the lamp kit. "
                "Prices are kept in <b>paise as whole numbers</b>, never floats, so totals don't drift.", small), Spacer(1, 4),
      verdict(True, "the caller calls price() once and the tree handles any depth (<b>recursion</b> does the walking); adding a new item type (GiftCard) means one new class, no edits to existing code (<b>OCP</b>); "
              "each class knows how to price itself (<b>SRP</b>, “tell, don't ask”)."), Spacer(1, 8)]

s += [KeepTogether([step(5, "Transparent vs safe composite", "Where do add() and remove() go?"), Spacer(1, 5),
      think("Should add() be on the CartItem interface, so the caller never needs to know if it has a bundle? What happens when someone calls add() on a Product?"), Spacer(1, 5),
      frame(d_safe()), Paragraph("Figure 2: Two ways to place the child-management methods. Both are valid; say which you chose and why.", cap)]), Spacer(1, 4),
      Paragraph("Our code above is the <b>safe</b> version: only Bundle has add(). In interviews, the safe version is usually the better answer in a typed language "
                "because mistakes are caught by the compiler.", small), Spacer(1, 8)]

s += [step(6, "Where you meet Composite every day", "Anything that's a tree of “things that contain things”"), Spacer(1, 5),
      table([["Where", "Leaf", "Composite"],
             ["File system", "File (size = its bytes)", "Folder (size = sum of its contents)"],
             ["UI: HTML DOM, React, Android views, Java Swing/AWT", "Button, text", "div / ViewGroup / JPanel / Container"],
             ["Org chart (SQL Day 14 recursive CTE)", "Employee with no reports", "Manager whose cost = own salary + team's"],
             ["Permissions", "A single permission", "A role or group made of permissions and other groups"],
             ["Menus", "Menu item", "Sub-menu"],
             ["Expressions and parsers", "Number, variable", "a + b, f(x) (Python's ast module)"],
             ["JSON / XML", "String, number, boolean", "Object, array"]],
            [62*mm, 44*mm, W-106*mm]), Spacer(1, 6),
      box("<b>Link to your SQL:</b> on SQL Day 14 you walked an org chart with a recursive CTE. In code, the same tree is a Composite: "
          "employee.totalCost() = own salary + sum of totalCost() of each report. The database walks it with recursion, the code walks it with recursion; same tree.", bg=WARM, bar=ACC), Spacer(1, 8)]

s += [KeepTogether([Paragraph("Composite vs its look-alikes", h1n),
      table([["", "Composite", "Decorator", "Proxy"],
             ["Wraps", "<b>Many</b> children", "<b>One</b> object", "<b>One</b> object"],
             ["Goal", "Treat a group like a single item", "Add behaviour", "Control access"],
             ["Shape", "Tree", "Chain of layers", "One stand-in"],
             ["Example", "Bundle.price() sums children", "LoggingGateway(RetryGateway(real))", "CachingFraudProxy"]],
            [24*mm, (W-24*mm)/3, (W-24*mm)/3, (W-24*mm)/3])]), Spacer(1, 4),
      Paragraph("Decorator and Composite look similar in a class diagram (both hold a CartItem and are a CartItem). The difference is <b>one</b> wrapped object vs <b>a list</b> of children.", small), Spacer(1, 6),
      KeepTogether([Paragraph("Pitfalls", h1n),
      table([["Pitfall", "What goes wrong", "Avoid it by"],
             ["Cycles", "A bundle ends up containing itself, and price() recurses until StackOverflowError / RecursionError", "Reject add() if the item is the bundle or one of its ancestors"],
             ["Very deep trees", "Recursion depth limits (Python's default is about 1,000 frames)", "Real carts are shallow; for huge trees, walk with an explicit stack"],
             ["Recomputing everything", "A big tree is walked on every price() call", "Cache the total in the composite and clear it when children change"],
             ["A bloated interface", "Methods that only make sense for one kind (setDiscount on a Product)", "Keep the shared interface to what both really do"],
             ["Shared children", "The same Product object in two bundles; a change to one changes both", "Make leaves immutable (frozen dataclass, final fields)"]],
            [30*mm, (W-30*mm)/2, (W-30*mm)/2])])]

Q = [("What is the Composite pattern? When would you use it?",
      "A structural pattern that lets you treat a single object and a group of objects the same way, through one interface. Leaves do the work; composites hold children and combine their results. Use it for anything that's naturally a tree: bundles in a cart, files and folders, UI components, org charts, permission groups.",
      "Very common", "“Give a real example.” (Folder size = sum of its files and sub-folders; HTML DOM; product bundles.)"),
     ("Transparent vs safe composite: where should add() go?",
      "Transparent: add()/remove() on the shared interface, so callers treat all nodes the same, but a leaf has to throw at runtime. Safe: only the composite has add()/remove(), so the compiler stops you adding children to a leaf, but tree-building code must know it has a composite. In a typed language the safe version is usually preferred.",
      "Common", None),
     ("Composite vs Decorator?",
      "Both implement the same interface as what they hold. A decorator wraps exactly one object to add behaviour; a composite holds many children to represent a part-whole tree and combines their results.",
      "Common", None),
     ("How do you prevent a cycle in a composite?",
      "In add(), refuse the item if it's the composite itself or one of its ancestors (keep a parent link, or check by walking the new child's subtree). Without the check, operations recurse forever.",
      "Good to know", None),
     ("Which SOLID principles does Composite support?",
      "OCP (new node types without editing existing ones), SRP (each node knows how to compute its own result), and LSP (any CartItem can be used wherever a CartItem is expected, leaf or composite).",
      "Good to know", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

s += [KeepTogether([step("TRY IT", "Your turn: the file system", "Try it for 15 minutes before looking at the solution"), Spacer(1, 5),
      box("Model a file system with <b>files</b> and <b>folders</b>. A folder can contain files and other folders.<br/><br/>"
          "<b>Build:</b> size() for both (a folder's size is the total of everything inside it), and print() that shows the tree with indentation, like the <b>tree</b> command.<br/>"
          "<b>Then think:</b> how would you add count_files() without editing every caller? Where does add() go?<br/>"
          "<b>Hint:</b> print() takes the current indent level and passes indent + 1 to the children.", bg=PURPL, bar=PURP)]),
      PageBreak(),
      Paragraph("Solution", h1n),
      Paragraph("Node is the shared interface; File is the leaf; Folder is the composite (safe version: only Folder has add()). "
                "Both size() and print() are recursive, and the caller only ever talks to Node.", body), Spacer(1, 4),
      twocode("public interface Node {\n  long size();\n  void print(int indent);\n  int countFiles();\n}\n\n"
              "public record FileNode(String name, long bytes)\n    implements Node {\n  public long size() { return bytes; }\n  public int countFiles() { return 1; }\n  public void print(int indent) {\n    System.out.println(\"  \".repeat(indent)\n        + name + \" (\" + bytes + \" B)\");\n  }\n}\n\n"
              "public class Folder implements Node {\n  private final String name;\n  private final List<Node> children\n      = new ArrayList<>();\n\n  public Folder(String name) { this.name = name; }\n\n"
              "  public Folder add(Node n) {\n    if (n == this)\n      throw new IllegalArgumentException(\n          \"folder can't contain itself\");\n    children.add(n);\n    return this;\n  }\n\n"
              "  public long size() {\n    return children.stream()\n        .mapToLong(Node::size).sum();\n  }\n\n  public int countFiles() {\n    return children.stream()\n        .mapToInt(Node::countFiles).sum();\n  }\n\n"
              "  public void print(int indent) {\n    System.out.println(\"  \".repeat(indent)\n        + name + \"/ (\" + size() + \" B)\");\n    for (Node c : children) c.print(indent + 1);\n  }\n}",
              "class Node(ABC):\n    @abstractmethod\n    def size(self) -> int: ...\n    @abstractmethod\n    def print(self, indent=0): ...\n    @abstractmethod\n    def count_files(self) -> int: ...\n\n\n"
              "@dataclass(frozen=True)\nclass File(Node):\n    name: str\n    bytes_: int\n\n    def size(self): return self.bytes_\n    def count_files(self): return 1\n    def print(self, indent=0):\n        print(\"  \" * indent\n              + f\"{self.name} ({self.bytes_} B)\")\n\n\n"
              "class Folder(Node):\n    def __init__(self, name):\n        self.name = name\n        self._children: list[Node] = []\n\n\n\n\n"
              "    def add(self, node: Node):\n        if node is self:\n            raise ValueError(\n                \"folder can't contain itself\")\n        self._children.append(node)\n        return self\n\n\n"
              "    def size(self):\n        return sum(c.size()\n                   for c in self._children)\n\n    def count_files(self):\n        return sum(c.count_files()\n                   for c in self._children)\n\n\n"
              "    def print(self, indent=0):\n        print(\"  \" * indent\n              + f\"{self.name}/ ({self.size()} B)\")\n        for c in self._children:\n            c.print(indent + 1)"), Spacer(1, 4),
      Paragraph("<b>Discuss together:</b> folder.print() calls size() at every level, so a deep tree is summed many times. How would you avoid that? "
                "(Compute sizes once bottom-up and pass them down, or cache each folder's size until something inside changes.) "
                "Also: the self-check only catches a folder added to itself directly. How would you catch a/b/a?", small), Spacer(1, 10)]

card = Table([[Paragraph("<b>CHEAT CARD · Composite</b>", ParagraphStyle("cc", parent=body, fontSize=13, textColor=colors.white))],
              [Paragraph("<b>What:</b> one interface for a single item (<b>leaf</b>) and a group (<b>composite</b>), so callers treat both the same.<br/>"
                         "<b>How:</b> a leaf answers directly; a composite holds a list of children and combines their answers (recursion walks the tree).<br/>"
                         "<b>When:</b> part-whole trees: bundles, files/folders, UI trees, org charts, permission groups, menus, expression trees, JSON.<br/>"
                         "<b>Principles:</b> OCP (new node types), SRP (each node computes itself), LSP (any node works anywhere).<br/>"
                         "<b>Safe vs transparent:</b> add() only on the composite (compile-time safety) vs on the interface (uniform, but leaves throw).<br/>"
                         "<b>vs Decorator:</b> decorator wraps one object to add behaviour; composite holds many children.<br/>"
                         "<b>Gotchas:</b> cycles, very deep recursion, recomputing big trees, money in floats (use paise).<br/>"
                         "<b>Interview one-liner:</b> “Composite lets a bundle and a product both answer price(): the bundle just asks its children and adds up.”", body)]],
             colWidths=[W])
card.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), TEAL), ("BACKGROUND", (0, 1), (-1, 1), TEALL), ("BOX", (0, 0), (-1, -1), 1.2, TEAL),
                          ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 12), ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 9)]))
s += [KeepTogether([card, Spacer(1, 8),
      box("<b>Next warm-up recall:</b> draw Figure 1 from memory and say which boxes are leaves and which are composites.<br/>"
          "<b>Next in LLD:</b> Bridge (Notification type × channel), then the behavioural patterns: Strategy, Observer, Command.", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "LLD_Day16_Composite_Pattern.pdf")
build(out, "LLD Day 16 · Composite Pattern", s)
print(preview(out, "/tmp/l16"))
