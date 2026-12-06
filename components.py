"""Components used by more than one page: the instance row and its side panel, the
subscription row, and the small helpers they share."""

from hashlib import sha256

from fasthtml.common import *
from fasthtml.common import fh_cfg

# FastHTML derives a field's name from its id. The design has ids without names, so keep the
# derived name off. Without this, the instance power checkbox gains name="power-1".
fh_cfg['auto_name'] = False

# Fixture values shown in the markup
site = AttrDict(name="Solveit", description="Take back your agency. Achieve mastery and love your craft.",
                og_image="https://solvelp.christiantanul.com/static/og.png")
billing = AttrDict(balance=24.60, amount=20, threshold=5, refill=20)
payment_card = AttrDict(last4="4242", brand="Visa", expires="08/28")


AVATAR_COLORS = ("blue", "green", "pink", "orange")


def avatar_label(name): return "".join(part[0] for part in name.split()[:2]).upper()


def avatar_color(identity): return AVATAR_COLORS[int.from_bytes(sha256(identity.encode()).digest()[:2]) % len(AVATAR_COLORS)]


def CopyButton(label):
    js = "navigator.clipboard.writeText(parentNode.textContent).then(()=>this.animate({'--copied':[1,1]},2000))"
    return Button(cls="copy-button", type="button", icon="copy", aria_label=label, onclick=js)


def InstanceSidebar(instance, user):
    running = instance["state"] == "running"
    head = Header(Button(cls="ghost", icon="x", commandfor=f"sidebar-{instance['id']}", command="close", aria_label="Close"),
        H2(instance["name"], contenteditable=None if instance["owner"] else "plaintext-only"),
        P(Span(role="status"), " · ", f"Shared by {instance['owner']} · " if instance["owner"] else "",
        "Last used ", Time(instance["last_used"], datetime=instance["last_used_at"])),
        Div(Label(cls="button power", icon="power", **{"for": f"power-{instance['id']}"}, aria_label="Power"),
        Button(cls="restart", icon="rotate-cw", aria_label="Restart", inert=None if running else True),
        A("Open", cls="button primary open", href=instance["url"], inert=None if running else True)))
    if instance["owner"]: body = (OwnerSection(instance),)
    else: body = public_sections(instance, user)
    foot = Footer(Button("Download instance", icon="download"),
        None if instance["owner"] else Button("Delete instance…", cls="danger", icon="trash-2"))
    return Dialog(head, *body, foot, id=f"sidebar-{instance['id']}", cls="sidebar", aria_label=instance["name"], closedby="any")


def OwnerSection(instance):
    return Section(H3("Owner", icon="users"),
        Span(cls="avatar", data_label=avatar_label(instance["owner"]), data_color=avatar_color(instance["owner"])),
        Strong(instance["owner"]), Small("Pays for usage and manages access"))


def public_sections(instance, user):
    return (PublicAccess(instance), Collaborators(instance, user), PublishedApps(instance), Memory(instance))


def PublicAccess(instance):
    return Section(H3("Public access", icon="globe"),
        Input(type="checkbox", role="switch", aria_label="Public access", checked=True if instance["guest_link"] else None),
        P("Anyone with the link can open it without signing in."),
        Pre(Code(f"https://{instance['name']}.solve.it.com"), CopyButton("Copy public link")))


def Collaborators(instance, user):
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


def PublishedApps(instance):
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


def Memory(instance):
    radios = [Label(Input(type="radio", name=f"memory-{instance['id']}", checked=True if instance["memory"] == gb else None), str(gb),
        cls="button") for gb in (2, 4, 8, 16)]
    return Fieldset(Legend("Memory", icon="cpu"), P("Changes apply when the instance restarts."), *radios)


def InstanceRow(instance, user):
    running = instance["state"] == "running"
    meta = [Dt("Last used"), Dd(Time(instance["last_used"], datetime=instance["last_used_at"]))]
    if instance["owner"]: meta += [Dt("Owner"), Dd(instance["owner"])]
    power = Input(id=f"power-{instance['id']}", cls="button power", icon="power", type="checkbox",
        aria_label=f"Power {instance['name']}",
        onchange="closest('.instance').querySelectorAll('.restart,.open').forEach(e=>e.inert=!checked)",
        checked=True if running else None, )
    return Li(power, Button(cls="restart", icon="rotate-cw", aria_label=f"Restart {instance['name']}", inert=None if running else True),
        H3(instance["name"]), Dl(*meta),
        A("Open", cls="button primary open", href=instance["url"], inert=None if running else True, aria_label=f"Open {instance['name']}"),
        Button(cls="ghost", icon="settings", commandfor=f"sidebar-{instance['id']}", command="show-modal",
        aria_label=f"Settings for {instance['name']}"),
        InstanceSidebar(instance, user), cls="instance card")


def Subscription(sub):
    head = Div(B(sub["name"]), Small(sub["plan"], cls="on"), Small("Not connected", cls="off"))
    tools = Footer(Label(Input(type="radio", name="panel", value="guide", hidden=True), cls="button ghost",
        icon="rotate-cw", aria_label=f"Replace {sub['name']} sign-in"),
        Label(Input(type="radio", name="panel", value="disconnect", hidden=True), cls="button danger ghost",
        icon="trash-2", aria_label=f"Disconnect {sub['name']}"))
    connect = Label("Connect", Input(type="radio", name="panel", value="guide", hidden=True), cls="button", icon="plus")
    disconnect = Aside(P(f"Disconnect {sub['name']}?"), Button("Cancel", cls="ghost", type="reset"),
        Button("Disconnect", cls="danger", type="reset", onclick="connected.defaultChecked=false"), cls="disconnect")
    steps = Ol(Li("Run this in a terminal", Pre(Code(sub["command"]), CopyButton("Copy command"))),
        Li("Sign in when your browser opens"),
        Li(Label(sub["paste"], Textarea(rows="2", spellcheck="false", placeholder=sub["placeholder"]))))
    guide = Aside(steps, Footer(Button("Cancel", cls="ghost", type="reset"),
        Button("Connect", cls="primary", type="reset", onclick="connected.defaultChecked=true")), cls="guide")
    return Form(Input(name="connected", type="checkbox", hidden=True, checked=True if sub["linked"] else None), I(icon=sub["id"]), head,
        tools, connect, disconnect, guide, cls="card", enctype=None)
