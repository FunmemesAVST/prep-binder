from story import *  # run from the tools/ folder
import os

def d_roadmap():
    d = Drawing(DW, 58)
    items = ["The problem", "Copy-paste", "One big class", "Template", "Hooks", "Real code", "Exercise"]
    w = (DW-6*6)/7
    for i, t in enumerate(items):
        x = i*(w+6)
        f, c = (GREENL, GREEN) if i in (3, 4) else ((REDL, RED) if i in (1, 2) else (PURPL, PURP))
        dbox(d, x, 14, w, 30, t, f, c, fs=6.9, tc=c)
        if i < 6: arrow(d, x+w, 29, x+w+6, 29, GREY, w=0.8, head=3)
    txt(d, DW/2, 3, "red = attempts that fail · green = the pattern", 6.8, GREY)
    return d

def d_template():
    d = Drawing(DW, 190)
    # base class
    dbox(d, DW/2-130, 110, 260, 64, "FileImporter (base class)\nrun_import():  open → parse → validate → save → report\n(fixed order, written once)", BLUEL, NAVY, fs=7.4, tc=NAVY)
    steps = [("open()", "same for all", GREENL, GREEN), ("parse()", "each subclass", WARM, ACC), ("validate()", "same for all", GREENL, GREEN),
             ("save()", "same for all", GREENL, GREEN), ("report()", "hook: optional", PURPL, PURP)]
    w = (DW-4*8)/5
    for i, (a, b, f, c) in enumerate(steps):
        x = i*(w+8)
        dbox(d, x, 62, w, 34, a + "\n" + b, f, c, fs=7, tc=c)
    d.add(Line(DW/2, 110, DW/2, 103, strokeColor=GREY, strokeWidth=0.7))
    d.add(Line(w/2, 103, 4*(w+8)+w/2, 103, strokeColor=GREY, strokeWidth=0.7))
    for i in range(5):
        cx = i*(w+8) + w/2
        d.add(Line(cx, 103, cx, 96, strokeColor=GREY, strokeWidth=0.7))
    px = (w+8) + w/2   # centre of parse()
    dbox(d, 30, 6, 150, 34, "CsvImporter\nparse(): split by commas", WARM, ACC, fs=7.2, tc=ACC)
    dbox(d, DW-180, 6, 150, 34, "JsonImporter\nparse(): json.loads", WARM, ACC, fs=7.2, tc=ACC)
    arrow(d, 150, 40, px-10, 62, ACC, w=0.9, head=4)
    arrow(d, DW-170, 40, px+12, 62, ACC, w=0.9, head=4)
    return d

s = [Paragraph("LLD Day 22", title),
     Paragraph("The Template Method Pattern · told as a story: importing customer files that come as CSV, JSON and Excel", sub), Spacer(1, 8),
     box("<b>How to read these notes:</b> same story format as Command. Answer each <b>THINK FIRST</b> before reading on. Code is <b>Java and Python side by side</b>.<br/>"
         "<b>Why it matters:</b> Template Method is everywhere in frameworks: Spring's JdbcTemplate, Java's AbstractList, Python's unittest setUp/tearDown, Django class-based views. "
         "Interviewers often ask it right after Strategy, to see if you know the difference.", bg=TEALL, bar=TEAL), Spacer(1, 6),
     frame(d_roadmap()), Spacer(1, 4)]

s += [step(1, "The problem", "Three file types, almost the same steps"), Spacer(1, 5),
      Paragraph("Your team imports customer lists from partners. Files arrive as <b>CSV</b>, <b>JSON</b> or <b>Excel</b>. Every import must do the same things <b>in the same order</b>:", body), Spacer(1, 3),
      table([["Step", "Same for every file type?"],
             ["1. Open the file", "Yes: check it exists and is not empty"],
             ["2. Parse rows into customer objects", "<b>No</b>: CSV, JSON and Excel are read differently"],
             ["3. Validate (email format, no missing names)", "Yes: same business rules"],
             ["4. Save valid rows to the database", "Yes: same table, same batch insert"],
             ["5. Report (log counts, maybe email the partner)", "Mostly: some partners want an email, some don't"]],
            [70*mm, W-70*mm]), Spacer(1, 5),
      think("Only one step really differs. How do you write the other four steps once, and still make sure every importer runs all five in the right order?"), Spacer(1, 8)]

s += [KeepTogether([step(2, "Attempt 1: copy-paste one class per file type", "Each class has its own full import()"), Spacer(1, 5),
      code("class CsvImporter:\n    def run(self, path):\n        f = open(path)               # same\n        rows = parse_csv(f)          # different\n        rows = [r for r in rows if valid(r)]   # same\n        db.insert_many(rows)         # same\n        log(len(rows))               # same\n\n"
           "class JsonImporter:\n    def run(self, path):\n        f = open(path)               # copied\n        rows = json.load(f)          # different\n        db.insert_many(rows)         # oops: forgot validation!\n        log(len(rows))"),
      Spacer(1, 4),
      verdict(False, "80% of the code is copied three times. A new rule (say, skip duplicate emails) must be added in three places, and someone will miss one. "
              "Above, the JSON importer silently skips validation: bad data reaches the database.")]), Spacer(1, 8)]

s += [KeepTogether([step(3, "Attempt 2: one class with if-else on the file type", "No copying, but now one class knows every format"), Spacer(1, 5),
      code("def run(path, kind):\n    f = open(path)\n    if kind == \"csv\":\n        rows = parse_csv(f)\n    elif kind == \"json\":\n        rows = json.load(f)\n    elif kind == \"excel\":\n        rows = read_excel(f)\n    # ... validate, save, report\n    if kind == \"excel\":\n        send_email()                 # special cases creep in"),
      Spacer(1, 4),
      verdict(False, "every new format means editing this function (breaks <b>OCP</b>). Format details and special cases pile up in one place, and the function gets harder to test.")]), Spacer(1, 8)]

s += [KeepTogether([step(4, "Template Method: the base class fixes the steps", "Subclasses fill in only the step that differs"), Spacer(1, 5),
      box("<b>The idea:</b> put the <b>order of steps</b> in one method in the base class: the <b>template method</b>. It calls smaller step methods. "
          "Steps that are the same are written once in the base class. The step that differs is <b>abstract</b>, so every subclass must write it. "
          "Subclasses <b>cannot change the order</b>; they only fill in the blanks.", bg=PURPL, bar=PURP), Spacer(1, 6),
      frame(d_template()), Paragraph("Figure 1: run_import() is the template. Green steps are shared, purple is an optional hook. The arrows show each subclass filling in only parse().", cap)]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>a) The base class with the template method</b>", h3),
      twocode("public abstract class FileImporter {\n\n  // the template: final, so no subclass\n  // can change the order\n  public final void runImport(String path) {\n    String raw = open(path);\n    List<Customer> rows = parse(raw);\n    List<Customer> ok = validate(rows);\n    save(ok);\n    report(rows.size(), ok.size());\n  }\n\n"
              "  // shared steps\n  protected String open(String path) {\n    String raw = Files.readString(Path.of(path));\n    if (raw.isBlank())\n      throw new IllegalArgumentException(\"empty\");\n    return raw;\n  }\n  protected List<Customer> validate(\n      List<Customer> rows) {\n    return rows.stream()\n      .filter(c -> c.email().contains(\"@\"))\n      .toList();\n  }\n  protected void save(List<Customer> ok) {\n    repo.saveAll(ok);\n  }\n\n"
              "  // the step that differs: must be written\n  protected abstract List<Customer> parse(\n      String raw);\n\n  // hook: does nothing unless overridden\n  protected void report(int total, int ok) {\n    log.info(\"{} of {} imported\", ok, total);\n  }\n}",
              "class FileImporter(ABC):\n\n    # the template: subclasses should not\n    # override this one\n    def run_import(self, path):\n        raw = self.open(path)\n        rows = self.parse(raw)\n        ok = self.validate(rows)\n        self.save(ok)\n        self.report(len(rows), len(ok))\n\n\n"
              "    # shared steps\n    def open(self, path):\n        raw = Path(path).read_text()\n        if not raw.strip():\n            raise ValueError(\"empty\")\n        return raw\n\n    def validate(self, rows):\n        return [c for c in rows\n                if \"@\" in c.email]\n\n\n\n    def save(self, ok):\n        repo.save_all(ok)\n\n\n"
              "    # the step that differs: must be written\n    @abstractmethod\n    def parse(self, raw): ...\n\n\n    # hook: does nothing unless overridden\n    def report(self, total, ok):\n        log.info(\"%d of %d imported\", ok, total)")]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>b) Each subclass fills in only parse()</b>", h3),
      twocode("public class CsvImporter extends FileImporter {\n  protected List<Customer> parse(String raw) {\n    return raw.lines().skip(1)  // header\n      .map(l -> l.split(\",\"))\n      .map(p -> new Customer(p[0], p[1]))\n      .toList();\n  }\n}\n\n"
              "public class JsonImporter extends FileImporter {\n  protected List<Customer> parse(String raw) {\n    return mapper.readValue(raw,\n      new TypeReference<List<Customer>>(){});\n  }\n}\n\n"
              "new CsvImporter().runImport(\"jan.csv\");",
              "class CsvImporter(FileImporter):\n    def parse(self, raw):\n        lines = raw.splitlines()[1:]  # header\n        return [Customer(*l.split(\",\"))\n                for l in lines]\n\n\n\n\n"
              "class JsonImporter(FileImporter):\n    def parse(self, raw):\n        return [Customer(**d)\n                for d in json.loads(raw)]\n\n\n\n"
              "CsvImporter().run_import(\"jan.csv\")")]), Spacer(1, 4),
      verdict(True, "the steps and their order live in one place, so no importer can skip validation. A new format (XML) is one small class with one method (<b>OCP</b>). "
              "A new rule like “skip duplicate emails” goes into validate() once, and every importer gets it.")]

s += [KeepTogether([step(5, "Hooks: optional steps with a default", "Subclasses may override them, but don't have to"), Spacer(1, 5),
      Paragraph("report() above is a <b>hook</b>: the base class gives it a default (just log). A subclass overrides it only when it needs more. "
                "You can also add a hook that lets a subclass <b>turn a step on or off</b>.", body), Spacer(1, 4),
      think("The Excel partner wants an email after every import, but the CSV and JSON partners don't. Where does the email code go?"), Spacer(1, 5),
      twocode("public class ExcelImporter extends FileImporter {\n  protected List<Customer> parse(String raw) {\n    return excelReader.read(raw);\n  }\n  @Override\n  protected void report(int total, int ok) {\n    super.report(total, ok);   // keep the log\n    mailer.send(\"partner@x.com\",\n      ok + \" customers imported\");\n  }\n}",
              "class ExcelImporter(FileImporter):\n    def parse(self, raw):\n        return excel_reader.read(raw)\n\n\n    def report(self, total, ok):\n        super().report(total, ok)  # keep the log\n        mailer.send(\"partner@x.com\",\n                    f\"{ok} customers imported\")"), Spacer(1, 4),
      Paragraph("<b>Answer to THINK FIRST:</b> only in ExcelImporter, by overriding the hook. The base class and the other importers don't change.", small), Spacer(1, 4),
      table([["Kind of step", "In the base class", "Subclass must override?"],
             ["Template method", "The full order of steps (final in Java)", "No, and it shouldn't"],
             ["Shared step", "Real code", "No (can, if really needed)"],
             ["Abstract step", "No code, just the signature", "<b>Yes</b>"],
             ["Hook", "Default code, often empty", "Only if it wants to"]],
            [34*mm, (W-34*mm)*0.55, (W-34*mm)*0.45])]), Spacer(1, 8)]

s += [step(6, "Where you meet Template Method in real code", "Frameworks run the steps; you fill in the blanks"), Spacer(1, 5),
      table([["Where", "The fixed steps", "What you write"],
             ["Spring " + M("JdbcTemplate"), "Get connection → run SQL → map rows → close → handle errors", "Only the SQL and the RowMapper"],
             ["Java " + M("AbstractList"), "iterator(), contains(), indexOf() are all built on get()", "Only get() and size()"],
             ["JUnit / Python unittest", "setUp → test → tearDown for every test", "The setUp, the tests, the tearDown"],
             ["Java " + M("HttpServlet"), "service() reads the method and calls the right handler", "doGet(), doPost()"],
             ["Django class-based views", "dispatch → get_queryset → get_context_data → render", "Override just the step you need"],
             ["Kafka consumer loops (Day 4)", "poll → process → commit, in a loop", "Only the process step"]],
            [44*mm, 74*mm, W-118*mm]), Spacer(1, 6),
      Paragraph("This is the <b>Hollywood principle</b>: “Don't call us, we'll call you.” The base class (or framework) is in charge and calls your code at the right moment.", body), Spacer(1, 8)]

s += [KeepTogether([Paragraph("Template Method vs Strategy", h1n),
      Paragraph("Both let one part of an algorithm change. The difference is <b>how</b>:", body), Spacer(1, 3),
      table([["", "Template Method", "Strategy (Day 18)"],
             ["How it varies", "<b>Inheritance</b>: a subclass overrides a step", "<b>Composition</b>: you pass in an object"],
             ["What varies", "One or a few steps of a fixed process", "The whole algorithm"],
             ["When chosen", "When the class is written (compile time)", "Can be swapped while running"],
             ["Example", "CsvImporter overrides parse()", "importer = Importer(parser=CsvParser())"]],
            [30*mm, (W-30*mm)/2, (W-30*mm)/2]), Spacer(1, 4),
      Paragraph("<b>Which do you prefer?</b> A good answer: “Strategy, when I can, because composition is more flexible and easier to test. "
                "Template Method when the steps are fixed and I want the base class to guarantee the order, like a framework does.”", body)]), Spacer(1, 8)]

s += [KeepTogether([Paragraph("Pitfalls", h1n),
      table([["Pitfall", "What goes wrong", "Avoid it by"],
             ["Subclass overrides the template", "Order of steps changes; validation skipped", "Make it final in Java; in Python, name it clearly and document it"],
             ["Too many abstract steps", "Every subclass must write 6 methods, most the same", "Give defaults; keep only truly different steps abstract"],
             ["Deep inheritance", "Importer → CsvImporter → SpecialCsvImporter → …", "Keep it one level; switch to Strategy if it grows"],
             ["Forgetting super() in a hook", "The default behaviour (the log) is lost", "Call super().report() when you add to a hook"]],
            [38*mm, (W-38*mm)/2, (W-38*mm)/2])])]

Q = [("What is the Template Method pattern?",
      "A behavioural pattern where a base class has one method that runs the steps of a process in a fixed order. Some steps are written in the base class, others are abstract and filled in by subclasses. Subclasses change steps, never the order.",
      "Very common", "“Why make the template method final?” (So no subclass can change the order or skip a step.)"),
     ("Template Method vs Strategy?",
      "Template Method uses inheritance to change one step of a fixed process. Strategy uses composition: you pass in an object that does the whole job, and you can swap it at runtime. Strategy is usually more flexible; Template Method is good when the base class must control the order.",
      "Very common", None),
     ("What is a hook method?",
      "A step in the base class with a default (often empty) body. Subclasses may override it to add behaviour, like sending an email after an import, but they don't have to.",
      "Common", None),
     ("Give an example from a framework you've used.",
      "Spring's JdbcTemplate opens the connection, runs the query, maps rows and closes everything; I only give the SQL and a RowMapper. Or unittest: the framework calls setUp, the test, then tearDown for every test.",
      "Common", None),
     ("What is the Hollywood principle?",
      "“Don't call us, we'll call you.” High-level code (the base class or framework) controls the flow and calls the low-level code (your overrides) when needed, instead of your code calling the framework step by step.",
      "Good to know", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

s += [KeepTogether([step("TRY IT", "Your turn: a report generator", "Try it for 15 minutes before looking at the solution"), Spacer(1, 5),
      box("Build a <b>ReportGenerator</b> that makes a monthly sales report as <b>PDF</b> or <b>CSV</b>.<br/>"
          "Steps, always in this order: <b>load data</b> (same for both) → <b>format</b> (different) → <b>export</b> (different: write .pdf or .csv) → <b>add footer</b> (hook: only PDF adds a page footer).<br/><br/>"
          "<b>Think:</b> which steps are abstract, which are shared, which is a hook? Where does the template method live?<br/>"
          "<b>Then:</b> how would you add an Excel report without touching the existing classes?", bg=PURPL, bar=PURP)]),
      PageBreak(),
      Paragraph("Solution", h1n),
      Paragraph("load_data() is shared. format() and export() are abstract. add_footer() is a hook with an empty default. generate() is the template.", body), Spacer(1, 4),
      twocode("public abstract class ReportGenerator {\n  public final void generate(String month) {\n    List<Sale> data = loadData(month);\n    String body = format(data);\n    body = addFooter(body);\n    export(body, month);\n  }\n\n"
              "  protected List<Sale> loadData(String m) {\n    return salesRepo.findByMonth(m); // shared\n  }\n  protected abstract String format(\n      List<Sale> data);\n  protected abstract void export(\n      String body, String month);\n  protected String addFooter(String b) {\n    return b;                       // hook\n  }\n}\n\n"
              "public class CsvReport extends ReportGenerator {\n  protected String format(List<Sale> d) {\n    return d.stream()\n      .map(s -> s.item() + \",\" + s.amount())\n      .collect(joining(\"\\n\"));\n  }\n  protected void export(String b, String m) {\n    Files.writeString(Path.of(m + \".csv\"), b);\n  }\n}\n\n"
              "public class PdfReport extends ReportGenerator {\n  protected String format(List<Sale> d) {\n    return pdfTable(d);\n  }\n  protected void export(String b, String m) {\n    pdfWriter.write(m + \".pdf\", b);\n  }\n  @Override\n  protected String addFooter(String b) {\n    return b + \"\\nPage 1 · Confidential\";\n  }\n}",
              "class ReportGenerator(ABC):\n    def generate(self, month):     # template\n        data = self.load_data(month)\n        body = self.format(data)\n        body = self.add_footer(body)\n        self.export(body, month)\n\n\n"
              "    def load_data(self, month):\n        return sales_repo.by_month(month)\n\n    @abstractmethod\n    def format(self, data): ...\n\n    @abstractmethod\n    def export(self, body, month): ...\n\n    def add_footer(self, body):\n        return body                # hook\n\n\n\n"
              "class CsvReport(ReportGenerator):\n    def format(self, data):\n        return \"\\n\".join(\n            f\"{s.item},{s.amount}\" for s in data)\n\n    def export(self, body, month):\n        Path(f\"{month}.csv\").write_text(body)\n\n\n\n\n"
              "class PdfReport(ReportGenerator):\n    def format(self, data):\n        return pdf_table(data)\n\n    def export(self, body, month):\n        pdf_writer.write(f\"{month}.pdf\", body)\n\n    def add_footer(self, body):\n        return body + \"\\nPage 1 · Confidential\""), Spacer(1, 4),
      Paragraph("<b>Excel report:</b> add <font name='DVM' size='8.6'>ExcelReport</font> with its own format() and export(). Nothing else changes (OCP).<br/>"
                "<b>Discuss together:</b> what if format and export become many combinations (PDF to email, CSV to S3)? "
                "Then two Strategies (a Formatter and an Exporter) passed into one ReportGenerator scale better than a subclass for every pair.", small), Spacer(1, 10)]

card = Table([[Paragraph("<b>CHEAT CARD · Template Method</b>", ParagraphStyle("cc", parent=body, fontSize=13, textColor=colors.white))],
              [Paragraph("<b>What:</b> a base-class method runs the steps of a process in a fixed order; subclasses fill in the steps that differ.<br/>"
                         "<b>Parts:</b> template method (final) · shared steps · abstract steps (must override) · hooks (may override).<br/>"
                         "<b>Why:</b> no copy-paste, no step can be skipped, new variant = new small subclass (OCP).<br/>"
                         "<b>Real code:</b> JdbcTemplate, AbstractList, HttpServlet, unittest setUp/tearDown, Django views.<br/>"
                         "<b>vs Strategy:</b> inheritance + fixed order vs composition + swap at runtime.<br/>"
                         "<b>Hollywood principle:</b> “Don't call us, we'll call you.”<br/>"
                         "<b>Interview one-liner:</b> “The base class owns the order of steps; subclasses only fill in the blanks.”", body)]],
             colWidths=[W])
card.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), TEAL), ("BACKGROUND", (0, 1), (-1, 1), TEALL), ("BOX", (0, 0), (-1, -1), 1.2, TEAL),
                          ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 12), ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 9)]))
s += [KeepTogether([card, Spacer(1, 8),
      box("<b>Next warm-up recall:</b> name the four kinds of steps (template, shared, abstract, hook) and explain Template Method vs Strategy in two lines.<br/>"
          "<b>Next in LLD:</b> Chain of Responsibility (a request passes along handlers: auth → rate limit → validation).", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "LLD_Day22_Template_Method.pdf")
build(out, "LLD Day 22 · Template Method Pattern", s)
print(preview(out, "/tmp/l22"))
