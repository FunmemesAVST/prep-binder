from story import *  # run from the tools/ folder
import os

def d_roadmap():
    d = Drawing(DW, 58)
    items = ["The problem", "Save copies", "if-else undo", "Command", "Undo/redo", "Real code", "Exercise"]
    w = (DW-6*6)/7
    for i, t in enumerate(items):
        x = i*(w+6)
        f, c = (GREENL, GREEN) if i in (3, 4) else ((REDL, RED) if i in (1, 2) else (PURPL, PURP))
        dbox(d, x, 14, w, 30, t, f, c, fs=6.9, tc=c)
        if i < 6: arrow(d, x+w, 29, x+w+6, 29, GREY, w=0.8, head=3)
    txt(d, DW/2, 3, "red = attempts that fail · green = the pattern", 6.8, GREY)
    return d

def d_command():
    d = Drawing(DW, 160)
    dbox(d, 6, 96, 110, 44, "Button / Ctrl+B\n(invoker)", PURPL, PURP, fs=7.6, tc=PURP)
    dbox(d, 160, 96, 126, 44, "BoldCommand\nexecute()\nundo()", GREENL, GREEN, fs=7.6, tc=GREEN)
    dbox(d, DW-116, 96, 110, 44, "Document\n(receiver)\ndoes the real work", BLUEL, NAVY, fs=7.4, tc=NAVY)
    arrow(d, 116, 118, 160, 118, GREY, w=1, head=4)
    arrow(d, 286, 118, DW-116, 118, GREY, w=1, head=4)
    txt(d, 138, 124, "execute()", 6.8, ACC, font="DVB")
    txt(d, (286+DW-116)/2, 124, "make_bold(range)", 6.8, ACC, font="DVB")
    dbox(d, 120, 18, 110, 52, "Undo stack\n[Type, Bold, Delete]", WARM, ACC, fs=7.2, tc=ACC)
    dbox(d, 260, 18, 110, 52, "Redo stack\n[ ]", WARM, ACC, fs=7.2, tc=ACC)
    arrow(d, 223, 96, 180, 70, GREY, w=0.9, head=4)
    txt(d, DW/2, 4, "Each action is an object that knows how to do itself and how to undo itself.", 7.2, GREY)
    return d

s = [Paragraph("LLD Day 20", title),
     Paragraph("The Command Pattern · told as a story: a text editor needs undo, redo, toolbar buttons and keyboard shortcuts", sub), Spacer(1, 8),
     box("<b>How to read these notes:</b> same story format as Observer. Answer each <b>THINK FIRST</b> before reading on. Code is <b>Java and Python side by side</b>.<br/>"
         "<b>Why it matters:</b> Command is how undo/redo works, how task queues store jobs, and how database migrations run up and down. It is a common interview follow-up after Strategy and Observer.", bg=TEALL, bar=TEAL), Spacer(1, 6),
     frame(d_roadmap()), Spacer(1, 4)]

s += [step(1, "The problem", "Every action must be undoable, and can be started from many places"), Spacer(1, 5),
      Paragraph("You are building a small text editor. Users can <b>type</b> text, <b>delete</b> text and make text <b>bold</b>. The product team wants:", body), Spacer(1, 3),
      table([["Need", "Example"],
             ["Undo and redo", "Ctrl+Z undoes the last action, Ctrl+Y does it again"],
             ["Same action from many places", "Bold from the toolbar button, Ctrl+B, or the right-click menu"],
             ["A history list", "Show “Typed ‘Hello’, Made bold, Deleted 3 chars”"],
             ["Later: macros", "Record a few actions and replay them with one click"]],
            [56*mm, W-56*mm]), Spacer(1, 5),
      think("How does the editor remember enough about each action to undo it later? And how do the button, the shortcut and the menu all trigger the same logic?"), Spacer(1, 8)]

s += [KeepTogether([step(2, "Attempt 1: save a full copy of the document after every action", "Undo = go back to the previous copy"), Spacer(1, 5),
      code("history = []\n\ndef on_any_action(doc):\n    history.append(doc.text)      # copy the whole text every time\n\ndef undo(doc):\n    doc.text = history.pop()"),
      Spacer(1, 4),
      verdict(False, "it works for a tiny file. A 5 MB document with 1,000 edits means 5 GB of copies. It also can't show a history list "
              "(“Made bold”), because it only stores text, not what happened.")]), Spacer(1, 8)]

s += [KeepTogether([step(3, "Attempt 2: store the action name and undo with a big if-else", "Smaller, but messy"), Spacer(1, 5),
      code("def undo(doc):\n    action = history.pop()\n    if action[\"type\"] == \"type\":\n        doc.delete(action[\"pos\"], len(action[\"text\"]))\n"
           "    elif action[\"type\"] == \"delete\":\n        doc.insert(action[\"pos\"], action[\"removed\"])\n    elif action[\"type\"] == \"bold\":\n        doc.unbold(action[\"start\"], action[\"end\"])\n    # every new action: edit undo(), redo() and history text..."),
      Spacer(1, 4),
      verdict(False, "the logic for one action is spread over three places (do, undo, redo). Every new action means editing the same big if-else (breaks <b>OCP</b>). "
              "Easy to forget one branch and get a bug only when someone presses Ctrl+Z.")]), Spacer(1, 8)]

s += [KeepTogether([step(4, "The Command: turn each action into an object", "The object knows how to do it and how to undo it"), Spacer(1, 5),
      box("<b>The idea:</b> wrap each request in an object with <b>execute()</b> and <b>undo()</b>. The object keeps the data it needs (position, text, range). "
          "Buttons and shortcuts (the <b>invoker</b>) just call execute(). The <b>document</b> (the receiver) does the real work. The editor keeps the executed commands on an <b>undo stack</b>.", bg=PURPL, bar=PURP), Spacer(1, 6),
      frame(d_command()), Paragraph("Figure 1: The invoker only knows “a command”. The command calls the receiver. Done commands go on the undo stack.", cap)]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>a) The command interface and two commands</b>", h3),
      twocode("public interface Command {\n  void execute();\n  void undo();\n  String label();\n}\n\n"
              "public class TypeCommand implements Command {\n  private final Document doc;\n  private final int pos;\n  private final String text;\n"
              "  public TypeCommand(Document d, int pos,\n                     String text) {\n    this.doc = d; this.pos = pos;\n    this.text = text;\n  }\n"
              "  public void execute() { doc.insert(pos, text); }\n  public void undo() {\n    doc.delete(pos, text.length());\n  }\n  public String label() {\n    return \"Typed '\" + text + \"'\";\n  }\n}\n\n"
              "public class DeleteCommand implements Command {\n  private final Document doc;\n  private final int pos, len;\n  private String removed;   // saved on execute\n"
              "  public DeleteCommand(Document d, int pos,\n                       int len) {\n    this.doc = d; this.pos = pos; this.len = len;\n  }\n"
              "  public void execute() {\n    removed = doc.delete(pos, len);\n  }\n  public void undo() { doc.insert(pos, removed); }\n  public String label() {\n    return \"Deleted \" + len + \" chars\";\n  }\n}",
              "class Command(ABC):\n    @abstractmethod\n    def execute(self): ...\n    @abstractmethod\n    def undo(self): ...\n\n"
              "class TypeCommand(Command):\n    def __init__(self, doc, pos, text):\n        self.doc, self.pos = doc, pos\n        self.text = text\n\n\n\n\n\n"
              "    def execute(self):\n        self.doc.insert(self.pos, self.text)\n    def undo(self):\n        self.doc.delete(self.pos, len(self.text))\n\n    def label(self):\n        return f\"Typed '{self.text}'\"\n\n\n"
              "class DeleteCommand(Command):\n    def __init__(self, doc, pos, length):\n        self.doc, self.pos = doc, pos\n        self.length = length\n        self.removed = \"\"   # saved on execute\n\n\n\n"
              "    def execute(self):\n        self.removed = self.doc.delete(\n            self.pos, self.length)\n    def undo(self):\n        self.doc.insert(self.pos, self.removed)\n    def label(self):\n        return f\"Deleted {self.length} chars\"")]), Spacer(1, 6),
      verdict(True, "everything about one action lives in one class: how to do it, how to undo it and how to describe it (<b>SRP</b>). "
              "A new action is a new class; nothing else changes (<b>OCP</b>). DeleteCommand saves the removed text, so undo is exact and cheap.")]

s += [KeepTogether([step(5, "Undo and redo with two stacks", "The editor (invoker side) keeps the history"), Spacer(1, 5),
      think("After undoing twice, the user types a new letter. Should Ctrl+Y still redo the two undone actions?"), Spacer(1, 5),
      twocode("public class Editor {\n  private final Deque<Command> undo\n      = new ArrayDeque<>();\n  private final Deque<Command> redo\n      = new ArrayDeque<>();\n\n"
              "  public void run(Command c) {\n    c.execute();\n    undo.push(c);\n    redo.clear();   // new action: old\n                    // redo history is gone\n  }\n\n"
              "  public void undo() {\n    if (undo.isEmpty()) return;\n    Command c = undo.pop();\n    c.undo();\n    redo.push(c);\n  }\n\n"
              "  public void redo() {\n    if (redo.isEmpty()) return;\n    Command c = redo.pop();\n    c.execute();\n    undo.push(c);\n  }\n}",
              "class Editor:\n    def __init__(self):\n        self._undo = []\n        self._redo = []\n\n\n"
              "    def run(self, cmd):\n        cmd.execute()\n        self._undo.append(cmd)\n        self._redo.clear()  # new action: old\n                            # redo history is gone\n\n"
              "    def undo(self):\n        if not self._undo:\n            return\n        cmd = self._undo.pop()\n        cmd.undo()\n        self._redo.append(cmd)\n\n"
              "    def redo(self):\n        if not self._redo:\n            return\n        cmd = self._redo.pop()\n        cmd.execute()\n        self._undo.append(cmd)"), Spacer(1, 4),
      Paragraph("<b>Answer to THINK FIRST:</b> no. A new action starts a new “branch” of history, so the redo stack is cleared. This is how Word, VS Code and Google Docs behave.", small), Spacer(1, 4),
      Paragraph("<b>Wiring:</b> the toolbar button, Ctrl+B and the menu all do the same thing: <font name='DVM' size='8.6'>editor.run(BoldCommand(doc, start, end))</font>. "
                "None of them knows how bold works.", body)]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>Macros come almost free:</b> a MacroCommand holds a list of commands. execute() runs them in order; undo() undoes them in <b>reverse</b> order.", body), Spacer(1, 3),
      twocode("public class MacroCommand implements Command {\n  private final List<Command> steps;\n  public MacroCommand(List<Command> s) {\n    steps = s;\n  }\n  public void execute() {\n    for (Command c : steps) c.execute();\n  }\n  public void undo() {\n    for (int i = steps.size() - 1; i >= 0; i--)\n      steps.get(i).undo();\n  }\n  public String label() { return \"Macro\"; }\n}",
              "class MacroCommand(Command):\n    def __init__(self, steps):\n        self.steps = steps\n\n\n    def execute(self):\n        for c in self.steps:\n            c.execute()\n    def undo(self):\n        for c in reversed(self.steps):\n            c.undo()\n\n    def label(self):\n        return \"Macro\"")]), Spacer(1, 4),
      Paragraph("A MacroCommand is itself a Command made of Commands: that is the <b>Composite</b> pattern (Day 16) working together with Command.", small), Spacer(1, 8)]

s += [step(6, "Where you meet Command in real code", "Anything that stores “a request to do something later”"), Spacer(1, 5),
      table([["Where", "The command", "Why it helps"],
             ["Java " + M("Runnable") + " / " + M("Callable"), "A task given to an ExecutorService", "Run it now, later, or on another thread"],
             ["Task queues (Celery, Spring @Async, RQ)", "A job saved with its arguments", "Retry it, schedule it, run it on another machine"],
             ["Database migrations (Flyway, Alembic)", "Each migration with up / down", "Apply and roll back schema changes in order"],
             ["GUI frameworks", "Actions bound to buttons and shortcuts", "One action, many triggers; enable/disable in one place"],
             ["Kafka (Day 3)", "A message like “CreateInvoice”", "A command sent to another service instead of a local call"],
             ["Transactions / sagas", "Each step with a compensating step", "Undo earlier steps when a later one fails"]],
            [46*mm, 52*mm, W-98*mm]), Spacer(1, 6),
      Paragraph("<b>Command vs Strategy:</b> both wrap behaviour in an object. A <b>Strategy</b> is a different <i>way of doing</i> the same job (how to calculate a discount). "
                "A <b>Command</b> is <i>a specific request</i> with its data, so it can be stored, queued, logged and undone.", body), Spacer(1, 8)]

s += [KeepTogether([Paragraph("Pitfalls", h1n),
      table([["Pitfall", "What goes wrong", "Avoid it by"],
             ["Undo that isn't exact", "Delete-undo puts back the wrong text", "Save what you need (the removed text) inside execute()"],
             ["Unlimited history", "Memory grows forever in a long session", "Cap the undo stack (for example, last 100 commands)"],
             ["Forgetting to clear redo", "Redo replays actions on a changed document → wrong result", "Clear the redo stack on every new command"],
             ["A class for every tiny thing", "Dozens of one-line command classes", "Use lambdas for simple actions with no undo"],
             ["Commands that can't be undone", "Sending an email can't be “unsent”", "Mark them as not undoable, or ask for confirmation first"]],
            [36*mm, (W-36*mm)/2, (W-36*mm)/2])])]

Q = [("What is the Command pattern? Give an example.",
      "A behavioural pattern that wraps a request in an object with execute() (and often undo()). The object keeps the data it needs, so the request can be passed around, queued, logged or undone. Example: each edit in a text editor is a command, and the editor keeps them on an undo stack.",
      "Very common", "“Who are the invoker, command and receiver?” (Invoker: the button or editor that calls execute. Command: the object. Receiver: the document that does the real work.)"),
     ("How would you implement undo and redo?",
      "Keep two stacks. Run a command: execute it, push it on the undo stack, clear the redo stack. Undo: pop from undo, call undo(), push on redo. Redo: pop from redo, execute(), push on undo. Each command saves what it needs to reverse itself.",
      "Very common", "“Why clear the redo stack?” (A new action changes the document, so old redo steps may no longer apply.)"),
     ("Command vs Strategy?",
      "Both put behaviour in an object. Strategy swaps how a job is done (different algorithms for the same task). Command represents one specific request with its data, so it can be stored, queued and undone.",
      "Common", None),
     ("Where is Command used outside GUIs?",
      "Task queues and thread pools (Runnable, Celery tasks), database migrations with up/down, job schedulers, sagas with compensating steps, and messages like “CreateInvoice” sent over Kafka.",
      "Common", None),
     ("How do you undo an action that can't be reversed, like sending an email?",
      "Some commands can't be undone. Mark them as not undoable, ask for confirmation before running them, or use a compensating action (send a follow-up “please ignore” email, or refund a payment instead of deleting it).",
      "Good to know", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

s += [KeepTogether([step("TRY IT", "Your turn: a smart-home remote with undo", "Try it for 15 minutes before looking at the solution"), Spacer(1, 5),
      box("A remote controls a <b>Light</b> with three actions: <b>on()</b>, <b>off()</b> and <b>set_brightness(0–100)</b>.<br/><br/>"
          "<b>Build:</b> LightOnCommand, LightOffCommand and DimCommand, plus a Remote with press(command) and undo_last().<br/>"
          "<b>Then add:</b> a “Movie mode” button that turns the light on and dims it to 20 in one press, and undoes both in one press.<br/>"
          "<b>Think:</b> what must DimCommand remember so undo is correct? What happens if you press undo when nothing was pressed?<br/>"
          "<b>Hint:</b> DimCommand saves the old brightness inside execute(). Movie mode is a MacroCommand.", bg=PURPL, bar=PURP)]),
      PageBreak(),
      Paragraph("Solution", h1n),
      Paragraph("The light is the receiver. Each command stores what it needs to reverse itself. The remote is the invoker and keeps the history. Movie mode reuses MacroCommand.", body), Spacer(1, 4),
      twocode("public class Light {\n  private boolean on;\n  private int brightness = 100;\n  public void on()  { on = true; }\n  public void off() { on = false; }\n  public int brightness() { return brightness; }\n  public void setBrightness(int b) {\n    brightness = b;\n  }\n}\n\n"
              "public class DimCommand implements Command {\n  private final Light light;\n  private final int level;\n  private int previous;\n  public DimCommand(Light l, int level) {\n    this.light = l; this.level = level;\n  }\n"
              "  public void execute() {\n    previous = light.brightness(); // save\n    light.setBrightness(level);\n  }\n  public void undo() {\n    light.setBrightness(previous);\n  }\n  public String label() { return \"Dim\"; }\n}\n\n"
              "public class Remote {\n  private final Deque<Command> history\n      = new ArrayDeque<>();\n  public void press(Command c) {\n    c.execute();\n    history.push(c);\n  }\n  public void undoLast() {\n    if (history.isEmpty()) return; // nothing\n    history.pop().undo();\n  }\n}\n\n"
              "// Movie mode: one button, two steps\nCommand movie = new MacroCommand(List.of(\n    new LightOnCommand(light),\n    new DimCommand(light, 20)));\nremote.press(movie);\nremote.undoLast();   // dims back, then off",
              "class Light:\n    def __init__(self):\n        self.is_on = False\n        self.brightness = 100\n    def on(self):  self.is_on = True\n    def off(self): self.is_on = False\n\n\n\n\n\n"
              "class DimCommand(Command):\n    def __init__(self, light, level):\n        self.light, self.level = light, level\n        self.previous = None\n\n\n\n"
              "    def execute(self):\n        self.previous = self.light.brightness\n        self.light.brightness = self.level\n\n    def undo(self):\n        self.light.brightness = self.previous\n\n\n\n"
              "class Remote:\n    def __init__(self):\n        self._history = []\n\n    def press(self, cmd):\n        cmd.execute()\n        self._history.append(cmd)\n    def undo_last(self):\n        if not self._history:\n            return          # nothing to undo\n        self._history.pop().undo()\n\n\n"
              "# Movie mode: one button, two steps\nmovie = MacroCommand([\n    LightOnCommand(light),\n    DimCommand(light, 20)])\nremote.press(movie)\nremote.undo_last()  # dims back, then off"), Spacer(1, 4),
      Paragraph("<b>Discuss together:</b> the remote should still work after the app restarts. How would you save the history? (Store each command as data, like "
                "<font name='DVM' size='8.6'>{\"type\": \"dim\", \"level\": 20, \"previous\": 80}</font>, and rebuild the objects on start-up. This is also how task queues store jobs.)", small), Spacer(1, 10)]

card = Table([[Paragraph("<b>CHEAT CARD · Command</b>", ParagraphStyle("cc", parent=body, fontSize=13, textColor=colors.white))],
              [Paragraph("<b>What:</b> wrap a request in an object with execute() and undo(), holding the data it needs.<br/>"
                         "<b>Roles:</b> invoker (button, editor, queue) → command → receiver (the object that does the work).<br/>"
                         "<b>Why:</b> undo/redo, queueing and scheduling, logging and history, one action from many triggers, macros.<br/>"
                         "<b>Undo/redo:</b> two stacks; a new command clears the redo stack.<br/>"
                         "<b>Principles:</b> SRP (one action per class), OCP (new action = new class).<br/>"
                         "<b>vs Strategy:</b> Strategy = a different way to do a job; Command = one request you can store and undo.<br/>"
                         "<b>Interview one-liner:</b> “Every edit is a command object that knows how to undo itself, so the editor just pushes and pops commands on two stacks.”", body)]],
             colWidths=[W])
card.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), TEAL), ("BACKGROUND", (0, 1), (-1, 1), TEALL), ("BOX", (0, 0), (-1, -1), 1.2, TEAL),
                          ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 12), ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 9)]))
s += [KeepTogether([card, Spacer(1, 8),
      box("<b>Next warm-up recall:</b> draw the two-stack undo/redo flow from memory and explain Command vs Strategy.<br/>"
          "<b>Next in LLD:</b> State (an order that moves Created → Paid → Shipped → Delivered).", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "LLD_Day20_Command_Pattern.pdf")
build(out, "LLD Day 20 · Command Pattern", s)
print(preview(out, "/tmp/l20"))
