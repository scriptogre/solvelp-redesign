"""Page builders for the Solveit redesign.

One function per page plus the shared shell. build.py owns the fixture data and writes each
page with to_xml, so this module only decides what the markup is.
"""

from hashlib import sha256

from fasthtml.common import *
from fasthtml.common import fh_cfg

# FastHTML derives a field's name from its id. The design has ids without names, so keep
# the derived name off. Without this, the instance power checkbox gains name="power-1".
fh_cfg['auto_name'] = False

AVATAR_COLORS = ("blue", "green", "pink", "orange")


def avatar_label(name): return "".join(part[0] for part in name.split()[:2]).upper()


def avatar_color(identity): return AVATAR_COLORS[int.from_bytes(sha256(identity.encode()).digest()[:2]) % len(AVATAR_COLORS)]


def avatar(identity, label): return Span(cls="avatar", data_label=label, data_color=avatar_color(identity))


def copy_button(label):
    js = "navigator.clipboard.writeText(parentNode.textContent).then(()=>this.animate({'--copied':[1,1]},2000))"
    return Button(cls="copy-button", type="button", icon="copy", aria_label=label, onclick=js)


def on(value): return True if value else None


def current(flag, page, key): return "page" if page == key and flag else None


def site_header(page, user):
    def item(href, text, key): return A(text, href=href, aria_current=current(True, page, key))
    nav = (A("How it works", href="home.html#how"), item("tutorials.html", "Tutorials", "tutorials"),
        item("stories.html", "Stories", "stories"), A("Pricing", href="home.html#pricing"))
    if user: tail = account_menu(user)
    else: tail = (A("Sign in", href="signin.html", cls="button ghost", aria_current=current(True, page, "signin")),
        A("Sign up", href="signin.html", cls="button primary"))
    menu = [*nav] + ([] if user else [Hr(), A("Sign in", href="signin.html", aria_current=current(True, page, "signin"))])
    return Header(A(Img(src="static/logo.svg", width=22, height=22, alt=""), "Solveit", href="index.html"),
        Nav(*nav, aria_label="Main"), *tail,
        Button(cls="ghost", icon="menu", popovertarget="site-menu", aria_label="Menu"),
        Div(*menu, id="site-menu", cls="card", popover=True), cls="header")


def account_menu(user):
    head = Header(Span(avatar_label(user["name"]), cls="avatar", aria_hidden="true"), Strong(user["email"]),
        Small("Balance ", B("$24.60")))
    links = (A("Billing", icon="credit-card", href="billing.html"), A("Usage", icon="chart-column", href="usage.html"),
        Hr(), A("Sign out", icon="log-out", href="signin.html"))
    return (Button(avatar_label(user["name"]), cls="avatar", popovertarget="account", aria_label="Account"),
        Nav(head, *links, id="account", cls="card", popover=True))


def site_footer():
    legal = Nav(A("Privacy", href="privacy.html"), A("Terms", href="terms.html"), aria_label="Legal")
    social = Nav(A(icon="x-logo", href="https://x.com/answerdotai", aria_label="X", target="_blank", rel="noopener"),
        A(icon="github", href="https://github.com/AnswerDotAI", aria_label="GitHub", target="_blank", rel="noopener"),
        aria_label="Social")
    return Footer(legal, Small("© 2024 onwards AnswerDotAI, Inc. All rights reserved."), social, cls="footer")


def head(title):
    metas = [Meta(name="twitter:card", content="summary_large_image"), Meta(property="og:type", content="website"),
        Meta(property="og:site_name", content="Solveit"), Meta(property="og:title", content=f"{title} · Solveit"),
        Meta(property="og:description", content="Take back your agency. Achieve mastery and love your craft."),
        Meta(property="og:image", content="https://solvelp.christiantanul.com/static/og.png"),
        Meta(property="og:image:width", content="1200"), Meta(property="og:image:height", content="630")]
    return Head(Meta(charset="utf-8"), Meta(name="viewport", content="width=device-width, initial-scale=1"),
        Title(f"{title} · Solveit"), *metas, Link(rel="icon", href="static/logo.svg"),
        Link(rel="stylesheet", href="static/styles.css"))


def shell(title, *content, page, user=None):
    return Html(head(title), Body(site_header(page, user), *content, site_footer(), ontouchstart=True), lang="en")


def instance_sidebar(instance, user):
    running = on(instance["state"] == "running")
    head = Header(Button(cls="ghost", icon="x", commandfor=f"sidebar-{instance['id']}", command="close", aria_label="Close"),
        H2(instance["name"], contenteditable=None if instance["owner"] else "plaintext-only"),
        P(Span(role="status"), " · ", f"Shared by {instance['owner']} · " if instance["owner"] else "",
        "Last used ", Time(instance["last_used"], datetime=instance["last_used_at"])),
        Div(Label(cls="button power", icon="power", **{"for": f"power-{instance['id']}"}, aria_label="Power"),
        Button(cls="restart", icon="rotate-cw", aria_label="Restart", inert=None if running else True),
        A("Open", cls="button primary open", href=instance["url"], inert=None if running else True)))
    if instance["owner"]: body = (owner_section(instance),)
    else: body = public_sections(instance, user)
    foot = Footer(Button("Download instance", icon="download"),
        None if instance["owner"] else Button("Delete instance…", cls="danger", icon="trash-2"))
    return Dialog(head, *body, foot, id=f"sidebar-{instance['id']}", cls="sidebar", aria_label=instance["name"], closedby="any")


def owner_section(instance):
    return Section(H3("Owner", icon="users"),
        Span(cls="avatar", data_label=avatar_label(instance["owner"]), data_color=avatar_color(instance["owner"])),
        Strong(instance["owner"]), Small("Pays for usage and manages access"))


def public_sections(instance, user):
    return (public_access(instance), collaborators(instance, user), published_apps(instance), memory(instance))


def public_access(instance):
    return Section(H3("Public access", icon="globe"),
        Input(type="checkbox", role="switch", aria_label="Public access", checked=on(instance["guest_link"])),
        P("Anyone with the link can open it without signing in."),
        Pre(Code(f"https://{instance['name']}.solve.it.com"), copy_button("Copy public link")))


def collaborators(instance, user):
    people = [Li(Span(cls="avatar", data_label=avatar_label(user["name"]), data_color=avatar_color(user["email"])),
        Strong(user["name"], Small("Owner")), Small(user["email"]))]
    people += [Li(Span(cls="avatar", data_label=avatar_label(p["name"]), data_color=avatar_color(p["email"])),
        Strong(p["name"]), Small(p["email"]),
        Button(cls="danger ghost", icon="trash-2", aria_label=f"Remove {p['name']}", onclick="parentNode.remove()"))
        for p in instance["people"]]
    add = Details(Summary("Add collaborator", cls="button ghost", icon="plus"),
        Form(Span(icon="user"), Input(type="email", placeholder="Email address", aria_label="Email address"),
        Button(cls="ghost", type="reset", icon="x", aria_label="Cancel"), enctype=None))
    return Section(H3("Collaborators", icon="users"), P("Can open, start & stop, and download files."), Ul(*people), add)


def published_apps(instance):
    rows = [Form(Input(type="number", value=str(app["port"]), aria_label="Port"),
        Input(value=app["address"], aria_label="Web address"),
        Button(cls="danger ghost", type="button", icon="trash-2", aria_label="Remove", onclick="parentNode.remove()"),
        enctype=None) for app in instance["apps"]]
    fixed = Form(Input(type="number", value="5001", aria_label="Port", disabled=True),
        Input(value=f"{instance['name']}.solve.it.com", aria_label="Web address", disabled=True),
        I(icon="lock", title="Solveit always uses port 5001"), enctype=None)
    publish = Details(Summary("Publish an app", cls="button ghost", icon="plus"),
        Form(Input(type="number", placeholder="Port", aria_label="Port"), Input(placeholder="Web address", aria_label="Web address"),
        Button(cls="ghost", type="reset", icon="x", aria_label="Cancel"), enctype=None))
    return Section(H3("Published apps", icon="link"), P("Give apps on ports 6000–9999 a web address."), fixed, *rows, publish)


def memory(instance):
    radios = [Label(Input(type="radio", name=f"memory-{instance['id']}", checked=on(instance["memory"] == gb)), str(gb),
        cls="button") for gb in (2, 4, 8, 16)]
    return Fieldset(Legend("Memory", icon="cpu"), P("Changes apply when the instance restarts."), *radios)


def instance_row(instance, user):
    running = instance["state"] == "running"
    meta = [Dt("Last used"), Dd(Time(instance["last_used"], datetime=instance["last_used_at"]))]
    if instance["owner"]: meta += [Dt("Owner"), Dd(instance["owner"])]
    power = Input(id=f"power-{instance['id']}", cls="button power", icon="power", type="checkbox",
        aria_label=f"Power {instance['name']}",
        onchange="closest('.instance').querySelectorAll('.restart,.open').forEach(e=>e.inert=!checked)",
        checked=on(running), )
    return Li(power, Button(cls="restart", icon="rotate-cw", aria_label=f"Restart {instance['name']}", inert=None if running else True),
        H3(instance["name"]), Dl(*meta),
        A("Open", cls="button primary open", href=instance["url"], inert=None if running else True, aria_label=f"Open {instance['name']}"),
        Button(cls="ghost", icon="settings", commandfor=f"sidebar-{instance['id']}", command="show-modal",
        aria_label=f"Settings for {instance['name']}"),
        instance_sidebar(instance, user), cls="instance card")


def dashboard_page(data, page="dashboard"):
    user = data["user"]
    new = Dialog(Form(H2("New instance"), Input(placeholder="Enter instance name", aria_label="Instance name", required=True),
        Footer(Button("Create", cls="primary"), Button("Cancel", cls="ghost", formnovalidate=True)), method="dialog", enctype=None),
        id="new-instance", cls="card", closedby="any")
    return shell("Instances", Main(H1("Instances"), Button(icon="plus", commandfor="new-instance", command="show-modal"),
        Section(H2("Yours"), Ul(*[instance_row(i, user) for i in data["instances"] if not i["owner"]])),
        Section(H2("Shared with you"), Ul(*[instance_row(i, user) for i in data["instances"] if i["owner"]])),
        new, id="dashboard"), page=page, user=user)


def billing_page(data, page="billing"):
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
    subs = Section(H2("Subscriptions"), *[subscription(s) for s in data["subscriptions"]], id="subscriptions", cls="card")
    return shell("Billing", Main(A("Instances", cls="back-link", icon="arrow-left", href="index.html"), H1("Billing"), form, subs,
        id="billing"), page=page, user=data["user"])


def subscription(sub):
    head = Div(B(sub["name"]), Small(sub["plan"], cls="on"), Small("Not connected", cls="off"))
    tools = Footer(Label(Input(type="radio", name="panel", value="guide", hidden=True), cls="button ghost",
        icon="rotate-cw", aria_label=f"Replace {sub['name']} sign-in"),
        Label(Input(type="radio", name="panel", value="disconnect", hidden=True), cls="button danger ghost",
        icon="trash-2", aria_label=f"Disconnect {sub['name']}"))
    connect = Label("Connect", Input(type="radio", name="panel", value="guide", hidden=True), cls="button", icon="plus")
    disconnect = Aside(P(f"Disconnect {sub['name']}?"), Button("Cancel", cls="ghost", type="reset"),
        Button("Disconnect", cls="danger", type="reset", onclick="connected.defaultChecked=false"), cls="disconnect")
    steps = Ol(Li("Run this in a terminal", Pre(Code(sub["command"]), copy_button("Copy command"))),
        Li("Sign in when your browser opens"),
        Li(Label(sub["paste"], Textarea(rows="2", spellcheck="false", placeholder=sub["placeholder"]))))
    guide = Aside(steps, Footer(Button("Cancel", cls="ghost", type="reset"),
        Button("Connect", cls="primary", type="reset", onclick="connected.defaultChecked=true")), cls="guide")
    return Form(Input(name="connected", type="checkbox", hidden=True, checked=on(sub["linked"])), I(icon=sub["id"]), head,
        tools, connect, disconnect, guide, cls="card", enctype=None)


def signin_page(page="signin"):
    card = Section(Header(Img(src="static/logo.svg", width=64, height=64, alt="")), H1("Sign in to Solveit"),
        P("New here? Signing in creates your account."),
        A(Img(src="static/google.svg", width=18, height=18, alt=""), "Continue with Google", cls="button google",
        href="index.html"), cls="card")
    return shell("Sign in", Main(card, id="signin"), page=page)


def tutorials_page(data, page="tutorials"):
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
    return shell("Tutorials", Main(head, dialogs, courses, id="tutorials"), page=page)


def landing_page(data, page="landing"):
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
    return shell("Take back your agency", Main(top, how, cases, values, community, pricing, id="landing"), page=page)


def stories_page(data, page="stories"):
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
    return shell("Stories", Main(head, projects, quotes, id="stories"), page=page)


def legal_page(page, title, body): return shell(title, Main(NotStr(body), id="legal"), page=page)


def usage_page(usage, user=None, page="usage"):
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
    return shell("Usage", Main(A("Instances", cls="back-link", icon="arrow-left", href="index.html"), H1("Usage"),
        article, id="usage"), page=page, user=user)
