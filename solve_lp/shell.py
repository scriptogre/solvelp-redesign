'The page shell: head, site header, account menu and footer.'

from fasthtml.common import *

from .components import avatar_label


def SiteHeader(page, user):
    "Logo and main links, then the account menu or sign in, and a menu button for small screens"
    def link(text, href, key, **kw):
        "A nav link, marked current on its own page"
        return A(text, href=href, aria_current="page" if page == key else None, **kw)
    links = (
        A("How it works", href="home.html#how"),
        link("Tutorials", "tutorials.html", "tutorials"),
        link("Stories", "stories.html", "stories"),
        A("Pricing", href="home.html#pricing"))
    if user: account = AccountMenu(user)
    else: account = (link("Sign in", "signin.html", "signin", cls="button ghost"), A("Sign up", href="signin.html", cls="button primary"))
    menu = (*links, *([] if user else [Hr(), link("Sign in", "signin.html", "signin")]))
    return Header(
        A(Img(src="static/logo.svg", width=22, height=22, alt=""), "Solveit", href="index.html"),
        Nav(*links, aria_label="Main"),
        *account,
        Button(cls="ghost", icon="menu", popovertarget="site-menu", aria_label="Menu"),
        Div(*menu, id="site-menu", cls="card", popover=True),
        cls="header")


def AccountMenu(user):
    "Your initials as a button, opening your email, balance, billing, usage and sign out"
    initials = avatar_label(user.name)
    menu = Nav(
        Header(
            Span(initials, cls="avatar", aria_hidden="true"),
            Strong(user.email),
            Small("Balance ", B("$24.60"))),
        A("Billing", icon="credit-card", href="billing.html"),
        A("Usage", icon="chart-column", href="usage.html"),
        Hr(),
        A("Sign out", icon="log-out", href="signin.html"),
        id="account", cls="card", popover=True)
    return Button(initials, cls="avatar", popovertarget="account", aria_label="Account"), menu


def SiteFooter():
    "Legal links, copyright, and links to X and GitHub"
    def social_link(name, href, icon):
        "An icon link to one of AnswerDotAI's profiles, opening in a new tab"
        return A(icon=icon, href=href, aria_label=name, target="_blank", rel="noopener")
    return Footer(
        Nav(A("Privacy", href="privacy.html"), A("Terms", href="terms.html"), aria_label="Legal"),
        Small("© 2024 onwards AnswerDotAI, Inc. All rights reserved."),
        Nav(
            social_link("X", "https://x.com/answerdotai", "x-logo"),
            social_link("GitHub", "https://github.com/AnswerDotAI", "github"),
            aria_label="Social"),
        cls="footer")


def PageHead(site, title):
    "Title, sharing tags, icon and stylesheet"
    full = f"{title} · {site.name}"
    return Head(
        Meta(charset="utf-8"),
        Meta(name="viewport", content="width=device-width, initial-scale=1"),
        Title(full),
        Meta(name="twitter:card", content="summary_large_image"),
        Meta(property="og:type", content="website"),
        Meta(property="og:site_name", content=site.name),
        Meta(property="og:title", content=full),
        Meta(property="og:description", content=site.description),
        Meta(property="og:image", content=site.og_image),
        Meta(property="og:image:width", content="1200"),
        Meta(property="og:image:height", content="630"),
        Link(rel="icon", href="static/logo.svg"),
        Link(rel="stylesheet", href="static/styles.css"))


def Shell(site, title, *content, page, user=None):
    "A whole page: head, then header, the page's content, and footer"
    body = Body(SiteHeader(page, user), *content, SiteFooter(), ontouchstart=True)
    return Html(PageHead(site, title), body, lang="en")
