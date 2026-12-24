from story import *  # run from the tools/ folder
import os

def d_roadmap():
    d = Drawing(DW, 58)
    items = ["The problem", "One big method", "Chain", "Stop or pass", "Real code", "vs others", "Exercise"]
    w = (DW-6*6)/7
    for i, t in enumerate(items):
        x = i*(w+6)
        f, c = (GREENL, GREEN) if i in (2, 3) else ((REDL, RED) if i == 1 else (PURPL, PURP))
        dbox(d, x, 14, w, 30, t, f, c, fs=6.9, tc=c)
        if i < 6: arrow(d, x+w, 29, x+w+6, 29, GREY, w=0.8, head=3)
    txt(d, DW/2, 3, "red = attempt that fails · green = the pattern", 6.8, GREY)
    return d

def d_chain():
    d = Drawing(DW, 130)
    names = [("Request", BLUEL, NAVY), ("AuthHandler", GREENL, GREEN), ("RateLimitHandler", GREENL, GREEN), ("ValidationHandler", GREENL, GREEN), ("Controller", PURPL, PURP)]
    w = (DW-4*16)/5
    for i, (t, f, c) in enumerate(names):
        x = i*(w+16)
        dbox(d, x, 78, w, 32, t, f, c, fs=7.2, tc=c)
        if i < 4: arrow(d, x+w, 94, x+w+16, 94, GREY, w=1, head=4)
    rej = ["401 Unauthorized", "429 Too Many Requests", "400 Bad Request"]
    for i, t in enumerate(rej, 1):
        x = i*(w+16)
        dbox(d, x, 14, w, 28, t, REDL, RED, fs=6.3, tc=RED, bold=False)
        arrow(d, x+w/2, 78, x+w/2, 42, RED, w=0.9, head=4)
    txt(d, DW/2, 120, "each handler: handle it and stop, or pass it to the next", 7, GREY)
    return d

s = [Paragraph("LLD Day 23", title),
     Paragraph("The Chain of Responsibility Pattern · told as a story: the checks every API request must pass before it reaches your code", sub), Spacer(1, 8),
     box("<b>How to read these notes:</b> same story format as before. Answer each <b>THINK FIRST</b> before reading on. Code is <b>Java and Python side by side</b>.<br/>"
         "<b>Why it matters:</b> you already use this pattern every day: Spring Security's filter chain, servlet filters, FastAPI/Django middleware, logging handlers. "
         "Interviewers like it because it connects design patterns to real web frameworks.", bg=TEALL, bar=TEAL), Spacer(1, 6),
     frame(d_roadmap()), Spacer(1, 4)]

s += [step(1, "The problem", "Every request needs several checks, in order"), Spacer(1, 5),
      Paragraph("Your wallet API has an endpoint <font name='DVM' size='8.6'>POST /transfer</font>. Before the transfer code runs, every request must pass these checks <b>in order</b>:", body), Spacer(1, 3),
      table([["Check", "If it fails"],
             ["1. Authentication: is the token valid?", "Stop: 401 Unauthorized"],
             ["2. Rate limit: under 10 requests a minute for this user?", "Stop: 429 Too Many Requests"],
             ["3. Validation: amount > 0, account ids present?", "Stop: 400 Bad Request"],
             ["4. Run the transfer", "-"]],
            [W*0.62, W*0.38]), Spacer(1, 5),
      Paragraph("Next month the team wants to add <b>logging</b> first and a <b>fraud check</b> after validation. Other endpoints need only some of these checks.", body), Spacer(1, 4),
      think("How do you write the checks so you can add, remove or reorder them, and reuse them on other endpoints, without editing one giant method?"), Spacer(1, 8)]

s += [KeepTogether([step(2, "Attempt: one big method with every check", "Works today, hurts tomorrow"), Spacer(1, 5),
      code("def transfer(request):\n    if not valid_token(request.token):\n        return 401\n    if too_many_requests(request.user):\n        return 429\n    if request.amount <= 0 or not request.to_account:\n        return 400\n    # fraud check? logging? add more ifs here...\n    return do_transfer(request)"),
      Spacer(1, 4),
      verdict(False, "every new check means editing this method (breaks <b>OCP</b>). The order is hard-coded. Other endpoints must copy the checks they need, "
              "and one class now knows about tokens, rate limits, validation and transfers (breaks <b>SRP</b>).")]), Spacer(1, 8)]

s += [KeepTogether([step(3, "Chain of Responsibility: one handler per check, linked in a line", "Each handler handles the request or passes it on"), Spacer(1, 5),
      box("<b>The idea:</b> make each check its own small <b>handler</b> object. Each handler knows only the <b>next</b> handler. "
          "When a request arrives, a handler either <b>handles it</b> (and stops the chain, for example by returning 401) or <b>passes it to the next</b>. "
          "The sender just gives the request to the first handler and doesn't know which one will deal with it.", bg=PURPL, bar=PURP), Spacer(1, 6),
      frame(d_chain()), Paragraph("Figure 1: the request moves left to right. Any handler can stop it with an error; only a clean request reaches the controller.", cap)]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>a) The base handler</b>", h3),
      twocode("public abstract class Handler {\n  private Handler next;\n\n  // returns the next one so we can chain calls\n  public Handler setNext(Handler next) {\n    this.next = next;\n    return next;\n  }\n\n  public Response handle(Request req) {\n    if (next == null) return Response.ok();\n    return next.handle(req);   // pass it on\n  }\n}",
              "class Handler:\n    def __init__(self):\n        self._next = None\n\n    # returns the next one so we can chain calls\n    def set_next(self, nxt):\n        self._next = nxt\n        return nxt\n\n\n    def handle(self, req):\n        if self._next is None:\n            return Response.ok()\n        return self._next.handle(req)  # pass it on")]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>b) One small class per check</b>", h3),
      twocode("public class AuthHandler extends Handler {\n  public Response handle(Request req) {\n    if (!tokens.isValid(req.token()))\n      return Response.of(401);   // stop\n    return super.handle(req);    // next\n  }\n}\n\n"
              "public class RateLimitHandler extends Handler {\n  public Response handle(Request req) {\n    if (limiter.count(req.user()) > 10)\n      return Response.of(429);\n    return super.handle(req);\n  }\n}\n\n"
              "public class ValidationHandler extends Handler {\n  public Response handle(Request req) {\n    if (req.amount() <= 0)\n      return Response.of(400);\n    return super.handle(req);\n  }\n}",
              "class AuthHandler(Handler):\n    def handle(self, req):\n        if not tokens.is_valid(req.token):\n            return Response(401)   # stop\n        return super().handle(req)  # next\n\n\n\n"
              "class RateLimitHandler(Handler):\n    def handle(self, req):\n        if limiter.count(req.user) > 10:\n            return Response(429)\n        return super().handle(req)\n\n\n\n"
              "class ValidationHandler(Handler):\n    def handle(self, req):\n        if req.amount <= 0:\n            return Response(400)\n        return super().handle(req)")]), Spacer(1, 6),
      KeepTogether([Paragraph("<b>c) Build the chain once, then use it</b>", h3),
      twocode("Handler chain = new AuthHandler();\nchain.setNext(new RateLimitHandler())\n     .setNext(new ValidationHandler());\n\nResponse r = chain.handle(request);\nif (r.isOk()) transferService.run(request);",
              "chain = AuthHandler()\nchain.set_next(RateLimitHandler()) \\\n     .set_next(ValidationHandler())\n\nr = chain.handle(request)\nif r.ok:\n    transfer_service.run(request)"), Spacer(1, 4),
      verdict(True, "each check is a tiny class with one job (<b>SRP</b>). Adding logging or a fraud check = a new handler plus one line where the chain is built (<b>OCP</b>). "
              "Another endpoint can build a shorter chain from the same handlers.")])]

s += [Spacer(1, 8), KeepTogether([step(4, "Stop or pass: two styles of chain", "Who gets to act on the request?"), Spacer(1, 5),
      table([["Style", "How it works", "Example"],
             ["<b>Stop at the first match</b> (classic)", "Exactly one handler deals with it; the rest never see it", "Support ticket: L1 solves it or passes to L2"],
             ["<b>Every handler runs</b> (pipeline)", "Each handler does its part and always passes on, unless something fails", "Middleware: log → auth → rate limit → controller"]],
            [40*mm, (W-40*mm)*0.55, (W-40*mm)*0.45]), Spacer(1, 4),
      think("What happens if no handler in a classic chain can deal with the request?"), Spacer(1, 4),
      Paragraph("<b>Answer:</b> it falls off the end. Always decide what the end does: return a default (“not handled”), throw an error, or put a catch-all handler last.", small)]), Spacer(1, 8)]

s += [KeepTogether([step(5, "Where you meet it in real code", "Answer to the plan question: chains in web frameworks"), Spacer(1, 5),
      table([["Where", "The chain"],
             ["Spring Security", "A <b>filter chain</b>: CORS → CSRF → authentication → authorization → your controller"],
             ["Java servlet " + M("Filter"), M("doFilter(req, res, chain)") + ": do your part, then " + M("chain.doFilter()") + " to pass on, or return to stop"],
             ["FastAPI / Starlette / Django", "<b>Middleware</b>: each wraps the next and calls " + M("call_next(request)")],
             ["Express.js", M("app.use((req, res, next) => ...)") + ": call " + M("next()") + " to pass on"],
             ["Python " + M("logging"), "A logger passes records to its handlers, then up to its parent logger"],
             ["Exception handling", "An exception moves up the call stack until a matching " + M("catch") + " handles it"]],
            [40*mm, W-40*mm]), Spacer(1, 4),
      twocode("// A servlet filter is a chain handler\npublic class AuthFilter implements Filter {\n  public void doFilter(ServletRequest req,\n      ServletResponse res, FilterChain chain) {\n    if (!valid(req)) {\n      ((HttpServletResponse) res).setStatus(401);\n      return;                 // stop\n    }\n    chain.doFilter(req, res);   // pass on\n  }\n}",
              "# FastAPI middleware is a chain handler\n@app.middleware(\"http\")\nasync def auth(request, call_next):\n    if not valid(request):\n        return JSONResponse(status_code=401,\n            content={\"error\": \"unauthorized\"})\n                                # stop\n    return await call_next(request)  # pass on")]), Spacer(1, 8)]

s += [KeepTogether([Paragraph("Chain of Responsibility vs patterns you know", h1n),
      table([["Pattern", "How it differs"],
             ["Decorator (Day 11)", "Also wraps objects in a line, but every decorator <b>adds behaviour</b> and always calls the next. A chain handler may <b>stop</b> the request."],
             ["Command (Day 20)", "Command turns a request into an object. Chain decides <b>who handles</b> a request. They combine well: commands passed along a chain."],
             ["Strategy (Day 18)", "Strategy picks <b>one</b> algorithm up front. A chain tries handlers <b>one after another</b> until one acts."],
             ["Template Method (Day 22)", "Fixed steps inside one class hierarchy. A chain is a <b>flexible list of objects</b> you can reorder at runtime."]],
            [40*mm, W-40*mm])]), Spacer(1, 8),
      KeepTogether([Paragraph("Pitfalls", h1n),
      table([["Pitfall", "What goes wrong", "Avoid it by"],
             ["Nobody handles it", "Request silently ignored", "Catch-all handler at the end, or a clear default"],
             ["Order mistakes", "Rate limit runs before auth, so attackers burn other users' quota", "Build the chain in one place; cheap and security checks first"],
             ["Very long chains", "Hard to debug which handler stopped it", "Log in each handler when it stops the request"],
             ["Forgetting to call next", "Later checks and the controller never run", "Base class does the passing; subclasses call super()"]],
            [32*mm, (W-32*mm)/2, (W-32*mm)/2])]), Spacer(1, 6)]

Q = [("What is the Chain of Responsibility pattern?",
      "A behavioural pattern where a request is passed along a chain of handler objects. Each handler either handles it (and can stop the chain) or passes it to the next. The sender doesn't know which handler will deal with it.",
      "Very common", "“Give a real example.” (Spring Security filter chain, servlet filters, FastAPI middleware.)"),
     ("Where have you seen a chain of handlers in a web framework?",
      "Middleware and filters. In Spring Security, every request goes through a filter chain (CORS, authentication, authorization) before the controller. In FastAPI each middleware calls call_next to pass the request on, or returns early to stop it.",
      "Very common", None),
     ("Chain of Responsibility vs Decorator?",
      "Both link objects in a line. A decorator always calls the wrapped object and adds behaviour. A chain handler decides whether to handle the request and stop, or pass it on.",
      "Common", None),
     ("What are the benefits and drawbacks?",
      "Benefits: each check is small and focused, the sender is decoupled from the handlers, and you can add, remove or reorder handlers easily. Drawbacks: a request might not be handled at all, and long chains are harder to debug.",
      "Common", None),
     ("How would you design an approval workflow (e.g. expense approval by amount)?",
      "A chain of approvers: team lead approves up to ₹10,000, manager up to ₹1,00,000, director above that. Each approver checks the amount, approves or passes it up. Adding a new level is one new handler.",
      "Good to know", None)]
for i, (q, a, l, f) in enumerate(Q, 1):
    if i == 1:
        s.append(KeepTogether([Paragraph("Interview questions", h1n), Paragraph("Labels show how often each is asked.", small), Spacer(1, 4), qa_l(i, q, a, l, f)]))
    else:
        s.append(qa_l(i, q, a, l, f))

s += [KeepTogether([step("TRY IT", "Your turn: support ticket escalation", "Try it for 15 minutes before looking at the solution"), Spacer(1, 5),
      box("A support ticket has a <b>level</b>: BASIC, TECHNICAL or BILLING_DISPUTE.<br/>"
          "<b>L1 support</b> solves BASIC tickets. <b>L2 engineer</b> solves TECHNICAL ones. The <b>Manager</b> solves BILLING_DISPUTE. Anything else: log “unhandled”.<br/><br/>"
          "<b>Think:</b> is this a “stop at the first match” chain or a pipeline? What happens at the end of the chain?<br/>"
          "<b>Then:</b> how would you add a “Legal team” level for LEGAL tickets after the manager?", bg=PURPL, bar=PURP)]),
      PageBreak(),
      Paragraph("Solution", h1n),
      Paragraph("A classic “stop at the first match” chain. Each support level checks the ticket; if it can't solve it, it escalates to the next. The base class handles the end of the chain.", body), Spacer(1, 4),
      twocode("public abstract class Support {\n  private Support next;\n  public Support setNext(Support n) {\n    this.next = n; return n;\n  }\n  public void handle(Ticket t) {\n    if (canSolve(t)) solve(t);\n    else if (next != null) next.handle(t);\n    else log.warn(\"unhandled: {}\", t.id());\n  }\n  protected abstract boolean canSolve(Ticket t);\n  protected abstract void solve(Ticket t);\n}\n\n"
              "public class L1Support extends Support {\n  protected boolean canSolve(Ticket t) {\n    return t.level() == Level.BASIC;\n  }\n  protected void solve(Ticket t) {\n    log.info(\"L1 solved {}\", t.id());\n  }\n}\n// L2Engineer: TECHNICAL, Manager: BILLING_DISPUTE\n\n"
              "Support chain = new L1Support();\nchain.setNext(new L2Engineer())\n     .setNext(new Manager());\nchain.handle(ticket);",
              "class Support(ABC):\n    def __init__(self):\n        self._next = None\n    def set_next(self, n):\n        self._next = n\n        return n\n    def handle(self, t):\n        if self.can_solve(t):\n            self.solve(t)\n        elif self._next:\n            self._next.handle(t)\n        else:\n            log.warning(\"unhandled: %s\", t.id)\n\n\n"
              "class L1Support(Support):\n    def can_solve(self, t):\n        return t.level == Level.BASIC\n    def solve(self, t):\n        log.info(\"L1 solved %s\", t.id)\n\n\n\n# L2Engineer: TECHNICAL, Manager: BILLING_DISPUTE\n\n"
              "chain = L1Support()\nchain.set_next(L2Engineer()) \\\n     .set_next(Manager())\nchain.handle(ticket)"), Spacer(1, 4),
      Paragraph("<b>Legal team:</b> add <font name='DVM' size='8.6'>LegalTeam</font> with can_solve = LEGAL and one more <font name='DVM' size='8.6'>.setNext(new LegalTeam())</font>. Nothing else changes (OCP).<br/>"
                "<b>Notice:</b> handle() here is a small Template Method (yesterday's pattern): the base class fixes “try, else pass on, else log”, subclasses fill in can_solve() and solve().", small), Spacer(1, 10)]

card = Table([[Paragraph("<b>CHEAT CARD · Chain of Responsibility</b>", ParagraphStyle("cc", parent=body, fontSize=13, textColor=colors.white))],
              [Paragraph("<b>What:</b> pass a request along a line of handlers; each handles it (and may stop) or passes it on.<br/>"
                         "<b>Parts:</b> Handler (base, holds next) · concrete handlers (one check each) · client (builds the chain, sends to the first).<br/>"
                         "<b>Two styles:</b> stop at first match (ticket escalation) · pipeline where all run (middleware).<br/>"
                         "<b>Why:</b> small focused checks (SRP), add/remove/reorder easily (OCP), sender decoupled from handlers.<br/>"
                         "<b>Real code:</b> Spring Security filter chain, servlet filters, FastAPI/Django/Express middleware, logging handlers.<br/>"
                         "<b>vs Decorator:</b> decorator always passes on and adds behaviour; a chain handler may stop.<br/>"
                         "<b>Interview one-liner:</b> “Each handler either deals with the request or hands it to the next one.”", body)]],
             colWidths=[W])
card.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), TEAL), ("BACKGROUND", (0, 1), (-1, 1), TEALL), ("BOX", (0, 0), (-1, -1), 1.2, TEAL),
                          ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 12), ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 9)]))
s += [KeepTogether([card, Spacer(1, 8),
      box("<b>Next warm-up recall:</b> draw the auth → rate limit → validation chain from memory and say what each returns when it stops.<br/>"
          "<b>Next in LLD:</b> Iterator (walk through a collection without knowing how it is stored).", bg=LIGHT, bar=NAVY)])]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pdfs", "LLD_Day23_Chain_of_Responsibility.pdf")
build(out, "LLD Day 23 · Chain of Responsibility Pattern", s)
print(preview(out, "/tmp/l23"))
