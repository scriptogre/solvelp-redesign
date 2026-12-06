"""One function per page. build.py supplies the data and writes each page with to_xml."""

from fasthtml.common import *

from components import CopyButton, InstanceRow, Subscription
from shell import Shell

site = AttrDict(name="Solveit", description="Take back your agency. Achieve mastery and love your craft.",
                og_image="https://solvelp.christiantanul.com/static/og.png")


def Instances(data, page="dashboard"):
    user = data["user"]
    new = Dialog(Form(H2("New instance"), Input(placeholder="Enter instance name", aria_label="Instance name", required=True),
        Footer(Button("Create", cls="primary"), Button("Cancel", cls="ghost", formnovalidate=True)), method="dialog", enctype=None),
        id="new-instance", cls="card", closedby="any")
    return Shell(site, "Instances", Main(H1("Instances"), Button(icon="plus", commandfor="new-instance", command="show-modal"),
        Section(H2("Yours"), Ul(*[InstanceRow(i, user) for i in data["instances"] if not i["owner"]])),
        Section(H2("Shared with you"), Ul(*[InstanceRow(i, user) for i in data["instances"] if i["owner"]])),
        new, id="dashboard"), page=page, user=user)


def Billing(data, page="billing"):
    wallet = Section(H2("Balance"), Strong("$", Output("24.60", name="balance")),
        Figure(Figcaption("Auto top-up"), aria_label="Balance gauge, with the auto top-up trigger"),
        Ol(*[Li(v) for v in ("$0", "$50", "$100", "$150")], aria_hidden="true"), id="wallet", cls="card")
    add = Section(H2("Add credits"),
        Label(Input(name="custom", type="number", min="1", max="100", value="20", aria_label="Credit amount in US dollars", required=True)),
        Input(name="amount", type="range", min="1", max="100", value="20", aria_label="Credit amount"),
        Ol(Li("$1"), Li("$100"), aria_hidden="true"),
        Button("Add $", name="addMoney", cls="primary", type="button", onclick="""
      balance.value = (+balance.value + +amount.value).toFixed(2);
      form.oninput();
      document.querySelector('#account b').textContent = '$' + balance.value;
    """),
        Small("Charged to •••• 4242"),
        P("Each top-up is final (EU/EEA: you waive the 14-day right of withdrawal)."), id="add-credits", cls="card")
    auto = Section(H2(Label(Input(type="checkbox", role="switch", onchange="settings.disabled = !checked"), "Auto top-up")),
        Fieldset(P("When my balance drops below ",
        Label(Input(name="threshold", type="number", min="1", max="100", value="5", aria_label="Trigger")), ", add ",
        Label(Input(name="refill", type="number", min="5", max="500", value="20", aria_label="Amount")), "."),
        P("Add at most ",
        Label(Input(type="number", min="5", max="1000", placeholder="no limit", aria_label="Monthly limit")), " a month."),
        name="settings", disabled=True),
        P("Turning on lets us charge your card when your balance is low."),
        P("Each top-up is final (EU/EEA: you waive the 14-day right of withdrawal)."), id="auto-top-up", cls="card")
    card = Section(H2("Payment card"), Figure(Div("•••• 4242", aria_hidden="true"),
        Figcaption(B("Visa ending 4242"), Small("Expires 08/28"))),
        P("Charged only when you add credits or auto top-up runs."), id="payment-card", cls="card")
    rows = [Tr(Td(Time(r["date"])), Td(r["description"]), Td(r["amount"])) for r in data["credit_history"]]
    history = Section(H2("Credit history"), Table(*rows, Tr(Th("Total", colspan="2"), Td(data["credit_total"]))),
        id="credit-history", cls="card")
    form = Form(wallet, add, auto, card, history, style="--balance: 24.6; --amount: 20; --threshold: 5; --refill: 20",
        oninput="""
      if (event?.target == custom) amount.value = custom.value;
      else custom.value = amount.value;
      for (const field of elements) if (field.checkValidity()) style.setProperty('--' + field.name, field.value);
      addMoney.disabled = !custom.checkValidity();
    """, enctype=None)
    subs = Section(H2("Subscriptions"), *[Subscription(s) for s in data["subscriptions"]], id="subscriptions", cls="card")
    return Shell(site, "Billing", Main(A("Instances", cls="back-link", icon="arrow-left", href="index.html"), H1("Billing"), form, subs,
        id="billing"), page=page, user=data["user"])


def SignIn(page="signin"):
    card = Section(Header(Img(src="static/logo.svg", width=64, height=64, alt="")), H1("Sign in to Solveit"),
        P("New here? Signing in creates your account."),
        A(Img(src="static/google.svg", width=18, height=18, alt=""), "Continue with Google", cls="button google",
        href="index.html"), cls="card")
    return Shell(site, "Sign in", Main(card, id="signin"), page=page)


def Tutorials(data, page="tutorials"):
    lessons = data["lessons"]
    head = Header(H1("Tutorials"), P("Short dialogs to learn Solveit, plus the ", Em("How to Solve It With Code"), " recordings."),
        P("If you get stuck, ask questions on our Discord."),
        A("Join Discord", icon="discord", href=data["discord"], target="_blank", rel="noopener", cls="button"))
    dialogs = Section(Header(H2("Using Solveit"),
        P("Short interactive dialogs covering modes, shortcuts, Anki cards, and screen sharing.")),
        Ol(*[Li(A(t, href=h, target="_blank", rel="noopener")) for t, h in data["dialogs"]]), id="dialogs")
    video = A(Img(src=data["lesson_thumb"], alt="", width=1280, height=720, loading="lazy"), cls="video-preview card",
        href=lessons[0][1], target="_blank", rel="noopener", aria_label=f"Watch {lessons[0][0]} on YouTube")
    courses = Section(Header(H2("Course lessons"),
        P("Video sessions with Jeremy Howard and Eric Ries on coding, agents, and startups."), video),
        Ol(*[Li(A(t, href=h, target="_blank", rel="noopener")) for t, h in lessons]), id="lessons")
    return Shell(site, "Tutorials", Main(head, dialogs, courses, id="tutorials"), page=page)


def Landing(data, page="landing"):
    d = data["landing"]
    hero = Figure(P("Can you walk me through self attention slowly?", cls="prompt"),
        P("Compare each query to every key, softmax the scores, then use them to mix the values. Want to try?", icon="sparkle"),
        Pre(Code(d["attn_code"]), icon="braces"), Samp("torch.Size([2, 4, 8])", icon="corner-down-right"),
        cls="dialog", aria_label="Example dialog")
    paper = Figure(Figcaption("Close read and replicate a paper"),
        P("Can you explain the three tasks in Figure 1?", cls="prompt"),
        P("S-NIAH finds one phrase, OOLONG classifies every line, and OOLONG-Pairs reasons over every pair.", icon="sparkle"),
        Pre(Code(d["duckdb_code"]), icon="braces"),
        Samp("'In the above data, which of the labels is the most common?'", icon="corner-down-right"), cls="dialog")
    webapp = Figure(Figcaption("Turn your learnings into a web app"), Pre(Code(d["brew_code"]), icon="braces"),
        Samp("Your app is running at: https://peaceful-fox-guards-86d0ln.solveit.pub", icon="corner-down-right"), cls="dialog")
    top = Header(Div(H1("Take back your agency."), P("Achieve mastery and love your craft."),
        P(A("Start free", cls="button primary", href="signin.html"), A("How it works", cls="button", href="#how")),
        Small(Strong("$3"), " free credits when you add a card")), hero)
    how = Section(Header(H2("How it works"), P("Built to fight cognitive offloading. Understand, master, and own your work.")),
        Div(paper, webapp), id="how")
    cases = Section(Header(H2("What you can do with Solveit.")),
        Ol(*[Li(A(text, href=href, target="_blank", rel="noopener")) for href, text in d["use_cases"]]), id="use-cases")
    values = Section(Header(H2("Don't outsource your thinking to AI.")),
        Div(Figure(Blockquote(P(d["pitch"]), P(d["method"])),
            Figcaption(Img(src="static/photos/howard.webp", width=40, height=40, alt=""), Strong("Jeremy Howard"),
                Small("fast.ai · answer.ai · ", A("Watch the talk", href="https://www.youtube.com/live/NmjGfdZLNIs?t=1139",
                                                  target="_blank", rel="noopener"))))), id="values")
    community = Section(Header(H2("From our community")),
        Div(*[Figure(Blockquote(P(text)), Figcaption(Img(src=f"static/photos/{photo}.webp", width=40, height=40, alt=""),
            Strong(name), Small(role)), cls="card") for text, photo, name, role in d["quotes"]],
            A("More stories", cls="button", href="stories.html")), id="community")
    pricing = Section(Header(H2("Pay for what you use.")),
        Div(H3("Usage-based"), P(Strong("$3"), " free credits when you add a card"),
            P("After that, only pay for what you actually run."), Ul(*[Li(p) for p in d["points"]]),
            A("Start free", cls="button primary", href="signin.html"), cls="card"), id="pricing")
    return Shell(site, "Take back your agency", Main(top, how, cases, values, community, pricing, id="landing"), page=page)


def Stories(data, page="stories"):
    s = data["stories"]
    head = Header(H1("Stories"), P("Write-ups and quotes from the community. More projects in the ",
        A("community showcase", href=s["showcase"], target="_blank", rel="noopener"), "."))
    projects = Section(Header(H2("Made with Solveit"),
        P("Write-ups on DNA experiments, Cloudflare tunnels, flow matching, and more.")),
        Ul(*[Li(A(p["title"], href=p["href"], target="_blank", rel="noopener"), P(p["summary"]), Small(f"by {p['author']}"))
        for p in s["projects"]]), id="projects")
    quotes = Section(Header(H2("What people are saying"), P("Course feedback from engineers, professors, and students.")),
        Ul(*[Li(Figure(Blockquote(q["text"]), Figcaption(Img(src=f"static/photos/{q['photo']}", width=36, height=36,
        alt="", cls="avatar"), Strong(q["name"]), Small(q["role"])))) for q in s["quotes"]]), id="quotes")
    return Shell(site, "Stories", Main(head, projects, quotes, id="stories"), page=page)


def Legal(page, title, body): return Shell(site, title, Main(NotStr(body), id="legal"), page=page)


def Usage(usage, user=None, page="usage"):
    scale = usage["scale"].lower()
    prev = A(icon="chevron-left", aria_label=f"Previous {scale}", href=usage["previous"])
    nxt = A(icon="chevron-right", aria_label=f"Next {scale}", href=usage["next"])
    period = Header(Nav(prev, H2(Small(usage["scale"]), f" {usage['title']}"), nxt, aria_label="Period"),
        Nav(*[A(s["name"], href=s["href"], aria_current="page" if s["current"] else None) for s in usage["scales"]],
        aria_label="Scale"))
    bars = [Li(A(*[I(data_kind=k, style=f"--amount: {v}") for k, v in bar["parts"].items()], href=bar["href"],
        aria_current=bar["current"], data_label=bar["label"], data_total=bar["total"])) for bar in usage["bars"]]
    chart = Figure(Ol(*[Li(label) for label in usage["axis"]], aria_hidden="true"), Ol(*bars),
        Figcaption(*[Span(bar["tick"]) for bar in usage["bars"]], aria_hidden="true"), style=f"--max: {usage['max']}")
    legend = Ul(*[Li(kind["name"], " ", B(kind["spent"]), data_kind=kind["id"]) for kind in usage["kinds"]], aria_label="Legend")
    rows = [Li(Span(i["name"]), Span(*[I(data_kind=k, style=f"flex: {v}") for k, v in i["parts"].items()],
        aria_hidden="true", style=f"width: {i['width']}%"), B(i["spent"])) for i in usage["instances"]]
    article = Article(period, P(Strong(usage["total"]), " spent"), chart, legend, Section(H3("By instance"), Ol(*rows)),
        cls="card")
    return Shell(site, "Usage", Main(A("Instances", cls="back-link", icon="arrow-left", href="index.html"), H1("Usage"),
        article, id="usage"), page=page, user=user)
