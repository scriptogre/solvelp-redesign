"""Components the pages are built from, grouped by the page that uses them."""

from hashlib import sha256

from fasthtml.common import *
from fasthtml.common import fh_cfg

# FastHTML derives a field's name from its id. The design has ids without names, so keep the
# derived name off. Without this, the instance power checkbox gains name="power-1".
fh_cfg['auto_name'] = False

avatar_colors = ("blue", "green", "pink", "orange")


def avatar_label(name):
    "Initials from the first two words of a name"
    return "".join(part[0] for part in name.split()[:2]).upper()


def avatar_color(key):
    "A colour picked from a hash of key, so the same person always gets the same avatar"
    digest = sha256(key.encode()).digest()
    return avatar_colors[int.from_bytes(digest[:2]) % len(avatar_colors)]


# Shared

def Avatar(name, key=None):
    "A round badge with someone's initials"
    return Span(cls="avatar", data_label=avatar_label(name), data_color=avatar_color(key or name))


def BackLink():
    "A link back to the Instances page"
    return A("Instances", cls="back-link", icon="arrow-left", href="index.html")


def SectionHead(title, *c):
    "A section's heading, with any intro text or media below it"
    return Header(H2(title), *c)


def LinkList(links):
    "A numbered list of links that open in a new tab"
    return Ol(*[Li(A(text, href=href, target="_blank", rel="noopener")) for text, href in links])


def CopyButton(label):
    "A small button that copies the text of the block it sits in"
    js = "navigator.clipboard.writeText(parentNode.textContent).then(()=>this.animate({'--copied':[1,1]},2000))"
    return Button(cls="copy-button", type="button", icon="copy", aria_label=label, onclick=js)


def AddForm(label, *fields):
    "A button that opens a one-line form for adding an item, with a cancel button"
    return Details(
        Summary(label, cls="button ghost", icon="plus"),
        Form(*fields, Button(cls="ghost", type="reset", icon="x", aria_label="Cancel"), enctype=None))


# Instances

def InstanceRow(instance, user):
    "One instance: power and restart, its name and last use, then Open and its settings"
    running = instance["state"] == "running"
    inert = None if running else True
    name = instance["name"]
    power = Input(id=f"power-{instance['id']}", cls="button power", icon="power", type="checkbox",
        aria_label=f"Power {name}", checked=True if running else None,
        onchange="closest('.instance').querySelectorAll('.restart,.open').forEach(e=>e.inert=!checked)")
    details = Dl(
        Dt("Last used"),
        Dd(Time(instance["last_used"], datetime=instance["last_used_at"])),
        *([Dt("Owner"), Dd(instance["owner"])] if instance["owner"] else []))
    return Li(
        power,
        Button(cls="restart", icon="rotate-cw", aria_label=f"Restart {name}", inert=inert),
        H3(name),
        details,
        A("Open", cls="button primary open", href=instance["url"], inert=inert, aria_label=f"Open {name}"),
        Button(cls="ghost", icon="settings", commandfor=f"sidebar-{instance['id']}", command="show-modal",
            aria_label=f"Settings for {name}"),
        InstanceSidebar(instance, user),
        cls="instance card")


def InstanceSidebar(instance, user):
    "The panel that opens from an instance's settings button"
    inert = None if instance["state"] == "running" else True
    owner = instance["owner"]
    status = P(
        Span(role="status"),
        " · ",
        f"Shared by {owner} · " if owner else "",
        "Last used ",
        Time(instance["last_used"], datetime=instance["last_used_at"]))
    controls = Div(
        Label(cls="button power", icon="power", **{"for": f"power-{instance['id']}"}, aria_label="Power"),
        Button(cls="restart", icon="rotate-cw", aria_label="Restart", inert=inert),
        A("Open", cls="button primary open", href=instance["url"], inert=inert))
    head = Header(
        Button(cls="ghost", icon="x", commandfor=f"sidebar-{instance['id']}", command="close", aria_label="Close"),
        H2(instance["name"], contenteditable=None if owner else "plaintext-only"),
        status,
        controls)
    if owner: sections = [OwnerSection(owner)]
    else: sections = [PublicAccess(instance), Collaborators(instance, user), PublishedApps(instance), Memory(instance)]
    foot = Footer(
        Button("Download instance", icon="download"),
        None if owner else Button("Delete instance…", cls="danger", icon="trash-2"))
    return Dialog(head, *sections, foot,
        id=f"sidebar-{instance['id']}", cls="sidebar", aria_label=instance["name"], closedby="any")


def OwnerSection(owner):
    "Who owns a shared instance"
    return Section(
        H3("Owner", icon="users"),
        Avatar(owner),
        Strong(owner),
        Small("Pays for usage and manages access"))


def PublicAccess(instance):
    "The switch that lets anyone with the link open the instance, and the link itself"
    url = f"https://{instance['name']}.solve.it.com"
    return Section(
        H3("Public access", icon="globe"),
        Input(type="checkbox", role="switch", aria_label="Public access", checked=True if instance["guest_link"] else None),
        P("Anyone with the link can open it without signing in."),
        Pre(Code(url), CopyButton("Copy public link")))


def Collaborators(instance, user):
    "You as owner, then everyone you added, and a form to add more"
    def remove(name):
        "A button that takes one collaborator off the list"
        return Button(cls="danger ghost", icon="trash-2", aria_label=f"Remove {name}", onclick="parentNode.remove()")
    you = Li(Avatar(user["name"], user["email"]), Strong(user["name"], Small("Owner")), Small(user["email"]))
    others = [Li(Avatar(p["name"], p["email"]), Strong(p["name"]), Small(p["email"]), remove(p["name"]))
        for p in instance["people"]]
    return Section(
        H3("Collaborators", icon="users"),
        P("Can open, start & stop, and download files."),
        Ul(you, *others),
        AddForm("Add collaborator",
            Span(icon="user"),
            Input(type="email", placeholder="Email address", aria_label="Email address")))


def PublishedApps(instance):
    "Web addresses for apps on the instance; port 5001 is always Solveit itself"
    fixed = Form(
        Input(type="number", value="5001", aria_label="Port", disabled=True),
        Input(value=f"{instance['name']}.solve.it.com", aria_label="Web address", disabled=True),
        I(icon="lock", title="Solveit always uses port 5001"),
        enctype=None)
    apps = [Form(
        Input(type="number", value=str(app["port"]), aria_label="Port"),
        Input(value=app["address"], aria_label="Web address"),
        Button(cls="danger ghost", type="button", icon="trash-2", aria_label="Remove", onclick="parentNode.remove()"),
        enctype=None) for app in instance["apps"]]
    return Section(
        H3("Published apps", icon="link"),
        P("Give apps on ports 6000–9999 a web address."),
        fixed,
        *apps,
        AddForm("Publish an app",
            Input(type="number", placeholder="Port", aria_label="Port"),
            Input(placeholder="Web address", aria_label="Web address")))


def Memory(instance):
    "The memory size, picked from four buttons; the change applies on restart"
    def size(gb):
        "One memory size, as a button wrapping a hidden radio"
        radio = Input(type="radio", name=f"memory-{instance['id']}", checked=True if instance["memory"] == gb else None)
        return Label(radio, str(gb), cls="button")
    return Fieldset(
        Legend("Memory", icon="cpu"),
        P("Changes apply when the instance restarts."),
        *map(size, (2, 4, 8, 16)))


def NewInstance():
    "The dialog that asks for a name before creating an instance"
    form = Form(
        H2("New instance"),
        Input(placeholder="Enter instance name", aria_label="Instance name", required=True),
        Footer(Button("Create", cls="primary"), Button("Cancel", cls="ghost", formnovalidate=True)),
        method="dialog", enctype=None)
    return Dialog(form, id="new-instance", cls="card", closedby="any")


# Billing

def Wallet():
    "The balance, and a gauge that marks where auto top-up starts"
    return Section(
        H2("Balance"),
        Strong("$", Output("24.60", name="balance")),
        Figure(Figcaption("Auto top-up"), aria_label="Balance gauge, with the auto top-up trigger"),
        Ol(*map(Li, ("$0", "$50", "$100", "$150")), aria_hidden="true"),
        id="wallet", cls="card")


def AddCredits():
    "A typed amount and a slider that stay in sync, and the button that adds it to the balance"
    amount = Input(name="custom", type="number", min="1", max="100", value="20",
        aria_label="Credit amount in US dollars", required=True)
    add = Button("Add $", name="addMoney", cls="primary", type="button", onclick="""
        balance.value = (+balance.value + +amount.value).toFixed(2);
        form.oninput();
        document.querySelector('#account b').textContent = '$' + balance.value;
    """)
    return Section(
        H2("Add credits"),
        Label(amount),
        Input(name="amount", type="range", min="1", max="100", value="20", aria_label="Credit amount"),
        Ol(Li("$1"), Li("$100"), aria_hidden="true"),
        add,
        Small("Charged to •••• 4242"),
        P("Each top-up is final (EU/EEA: you waive the 14-day right of withdrawal)."),
        id="add-credits", cls="card")


def AutoTopUp():
    "The auto top-up switch, and the rule it follows once on"
    switch = Label(Input(type="checkbox", role="switch", onchange="settings.disabled = !checked"), "Auto top-up")
    rule = P(
        "When my balance drops below ",
        Label(Input(name="threshold", type="number", min="1", max="100", value="5", aria_label="Trigger")),
        ", add ",
        Label(Input(name="refill", type="number", min="5", max="500", value="20", aria_label="Amount")),
        ".")
    limit = P(
        "Add at most ",
        Label(Input(type="number", min="5", max="1000", placeholder="no limit", aria_label="Monthly limit")),
        " a month.")
    return Section(
        H2(switch),
        Fieldset(rule, limit, name="settings", disabled=True),
        P("Turning on lets us charge your card when your balance is low."),
        P("Each top-up is final (EU/EEA: you waive the 14-day right of withdrawal)."),
        id="auto-top-up", cls="card")


def PaymentCard():
    "The saved card, drawn as a small card face"
    face = Figure(
        Div("•••• 4242", aria_hidden="true"),
        Figcaption(B("Visa ending 4242"), Small("Expires 08/28")))
    return Section(
        H2("Payment card"),
        face,
        P("Charged only when you add credits or auto top-up runs."),
        id="payment-card", cls="card")


def CreditHistory(history, total):
    "Every credit added so far, as a receipt with a total"
    rows = [Tr(Td(Time(r["date"])), Td(r["description"]), Td(r["amount"])) for r in history]
    return Section(
        H2("Credit history"),
        Table(*rows, Tr(Th("Total", colspan="2"), Td(total))),
        id="credit-history", cls="card")


def Subscription(sub):
    "One AI subscription: its status, and the steps to connect it or the prompt to disconnect it"
    def panel(value):
        "A hidden radio that opens one of the subscription's panels"
        return Input(type="radio", name="panel", value=value, hidden=True)
    name = sub["name"]
    actions = Footer(
        Label(panel("guide"), cls="button ghost", icon="rotate-cw", aria_label=f"Replace {name} sign-in"),
        Label(panel("disconnect"), cls="button danger ghost", icon="trash-2", aria_label=f"Disconnect {name}"))
    disconnect = Aside(
        P(f"Disconnect {name}?"),
        Button("Cancel", cls="ghost", type="reset"),
        Button("Disconnect", cls="danger", type="reset", onclick="connected.defaultChecked=false"),
        cls="disconnect")
    steps = Ol(
        Li("Run this in a terminal", Pre(Code(sub["command"]), CopyButton("Copy command"))),
        Li("Sign in when your browser opens"),
        Li(Label(sub["paste"], Textarea(rows="2", spellcheck="false", placeholder=sub["placeholder"]))))
    guide = Aside(
        steps,
        Footer(
            Button("Cancel", cls="ghost", type="reset"),
            Button("Connect", cls="primary", type="reset", onclick="connected.defaultChecked=true")),
        cls="guide")
    return Form(
        Input(name="connected", type="checkbox", hidden=True, checked=True if sub["linked"] else None),
        I(icon=sub["id"]),
        Div(B(name), Small(sub["plan"], cls="on"), Small("Not connected", cls="off")),
        actions,
        Label("Connect", panel("guide"), cls="button", icon="plus"),
        disconnect,
        guide,
        cls="card", enctype=None)


def Subscriptions(subs):
    "The AI subscriptions you can connect"
    return Section(H2("Subscriptions"), *map(Subscription, subs), id="subscriptions", cls="card")


# Usage

def PeriodNav(usage):
    "Previous and next around the period's title, then the Day, Month and Year switch"
    scale = usage["scale"].lower()
    period = Nav(
        A(icon="chevron-left", aria_label=f"Previous {scale}", href=usage["previous"]),
        H2(Small(usage["scale"]), f" {usage['title']}"),
        A(icon="chevron-right", aria_label=f"Next {scale}", href=usage["next"]),
        aria_label="Period")
    scales = [A(s["name"], href=s["href"], aria_current="page" if s["current"] else None) for s in usage["scales"]]
    return Header(period, Nav(*scales, aria_label="Scale"))


def UsageChart(usage):
    "One stacked bar per day or month, a colour per kind of spend, with the axis beside it"
    def bar(b):
        "One bar, stacked from its kinds of spend, linking to that period"
        parts = [I(data_kind=kind, style=f"--amount: {amount}") for kind, amount in b["parts"].items()]
        return Li(A(*parts, href=b["href"], aria_current=b["current"], data_label=b["label"], data_total=b["total"]))
    return Figure(
        Ol(*map(Li, usage["axis"]), aria_hidden="true"),
        Ol(*map(bar, usage["bars"])),
        Figcaption(*[Span(b["tick"]) for b in usage["bars"]], aria_hidden="true"),
        style=f"--max: {usage['max']}")


def SpendLegend(kinds):
    "What each colour means, and how much went to it"
    return Ul(*[Li(k["name"], " ", B(k["spent"]), data_kind=k["id"]) for k in kinds], aria_label="Legend")


def ByInstance(instances):
    "Spend per instance, each bar sized against the biggest spender"
    def row(i):
        "One instance's name, spend bar and total"
        parts = [I(data_kind=kind, style=f"flex: {amount}") for kind, amount in i["parts"].items()]
        return Li(Span(i["name"]), Span(*parts, aria_hidden="true", style=f"width: {i['width']}%"), B(i["spent"]))
    return Section(H3("By instance"), Ol(*map(row, instances)))


# Landing

def Byline(photo, name, *about):
    "A photo, a name, and a line about the person"
    return Figcaption(
        Img(src=f"static/photos/{photo}.webp", width=40, height=40, alt=""),
        Strong(name),
        Small(*about))


def Hero(code):
    "The headline and calls to action, beside a short dialog about self attention"
    intro = Div(
        H1("Take back your agency."),
        P("Achieve mastery and love your craft."),
        P(A("Start free", cls="button primary", href="signin.html"), A("How it works", cls="button", href="#how")),
        Small(Strong("$3"), " free credits when you add a card"))
    dialog = Figure(
        P("Can you walk me through self attention slowly?", cls="prompt"),
        P("Compare each query to every key, softmax the scores, then use them to mix the values. Want to try?",
            icon="sparkle"),
        Pre(Code(code), icon="braces"),
        Samp("torch.Size([2, 4, 8])", icon="corner-down-right"),
        cls="dialog", aria_label="Example dialog")
    return Header(intro, dialog)


def HowItWorks(paper_code, app_code):
    "Two worked dialogs: close reading a paper, and turning what you learned into a web app"
    paper = Figure(
        Figcaption("Close read and replicate a paper"),
        P("Can you explain the three tasks in Figure 1?", cls="prompt"),
        P("S-NIAH finds one phrase, OOLONG classifies every line, and OOLONG-Pairs reasons over every pair.",
            icon="sparkle"),
        Pre(Code(paper_code), icon="braces"),
        Samp("'In the above data, which of the labels is the most common?'", icon="corner-down-right"),
        cls="dialog")
    webapp = Figure(
        Figcaption("Turn your learnings into a web app"),
        Pre(Code(app_code), icon="braces"),
        Samp("Your app is running at: https://peaceful-fox-guards-86d0ln.solveit.pub", icon="corner-down-right"),
        cls="dialog")
    return Section(
        SectionHead("How it works", P("Built to fight cognitive offloading. Understand, master, and own your work.")),
        Div(paper, webapp),
        id="how")


def UseCases(cases):
    "Shared dialogs that show what people do with Solveit"
    return Section(SectionHead("What you can do with Solveit."), LinkList(cases), id="use-cases")


def Values(pitch, method):
    "Jeremy's note on keeping control of your own thinking, signed, with a link to his talk"
    talk = A("Watch the talk", href="https://www.youtube.com/live/NmjGfdZLNIs?t=1139", target="_blank", rel="noopener")
    note = Figure(
        Blockquote(P(pitch), P(method)),
        Byline("howard", "Jeremy Howard", "fast.ai · answer.ai · ", talk))
    return Section(SectionHead("Don't outsource your thinking to AI."), Div(note), id="values")


def QuoteCard(text, photo, name, role):
    "A short quote from someone who took the course"
    return Figure(Blockquote(P(text)), Byline(photo, name, role), cls="card")


def Community(quotes):
    "Three quotes from the community, and a link to the rest"
    return Section(
        SectionHead("From our community"),
        Div(*[QuoteCard(*q) for q in quotes], A("More stories", cls="button", href="stories.html")),
        id="community")


def Pricing(points):
    "The usage-based offer: free credits, what you get, and a button to start"
    offer = Div(
        H3("Usage-based"),
        P(Strong("$3"), " free credits when you add a card"),
        P("After that, only pay for what you actually run."),
        Ul(*map(Li, points)),
        A("Start free", cls="button primary", href="signin.html"),
        cls="card")
    return Section(SectionHead("Pay for what you use."), offer, id="pricing")


# Tutorials

def Dialogs(dialogs):
    "Short interactive dialogs that teach Solveit itself"
    return Section(
        SectionHead("Using Solveit", P("Short interactive dialogs covering modes, shortcuts, Anki cards, and screen sharing.")),
        LinkList(dialogs),
        id="dialogs")


def Lessons(lessons, thumb):
    "The course recordings, led by a preview of the first lesson"
    title, href = lessons[0]
    preview = A(Img(src=thumb, alt="", width=1280, height=720, loading="lazy"), cls="video-preview card",
        href=href, target="_blank", rel="noopener", aria_label=f"Watch {title} on YouTube")
    return Section(
        SectionHead("Course lessons", P("Video sessions with Jeremy Howard and Eric Ries on coding, agents, and startups."), preview),
        LinkList(lessons),
        id="lessons")


# Stories

def Projects(projects):
    "Write-ups of things people built with Solveit"
    def item(p):
        "One write-up: its link, summary and author"
        return Li(A(p["title"], href=p["href"], target="_blank", rel="noopener"), P(p["summary"]), Small(f"by {p['author']}"))
    return Section(
        SectionHead("Made with Solveit", P("Write-ups on DNA experiments, Cloudflare tunnels, flow matching, and more.")),
        Ul(*map(item, projects)),
        id="projects")


def Quotes(quotes):
    "Every course quote, with the person's photo, name and role"
    def item(q):
        "One quote, with the person's photo, name and role"
        photo = Img(src=f"static/photos/{q['photo']}", width=36, height=36, alt="", cls="avatar")
        return Li(Figure(Blockquote(q["text"]), Figcaption(photo, Strong(q["name"]), Small(q["role"]))))
    return Section(
        SectionHead("What people are saying", P("Course feedback from engineers, professors, and students.")),
        Ul(*map(item, quotes)),
        id="quotes")
