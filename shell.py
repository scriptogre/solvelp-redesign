"""The document shell: head, header, account menu, footer."""

from fasthtml.common import *

from components import avatar_label


def SiteHeader(page, user):
    def link(href, text, key):
        return A(text, href=href, aria_current="page" if page == key else None)
    nav = (A("How it works", href="home.html#how"), link("tutorials.html", "Tutorials", "tutorials"),
        link("stories.html", "Stories", "stories"), A("Pricing", href="home.html#pricing"))
    if user: tail = AccountMenu(user)
    else: tail = (A("Sign in", href="signin.html", cls="button ghost", aria_current="page" if page == "signin" else None),
        A("Sign up", href="signin.html", cls="button primary"))
    menu = [*nav] + ([] if user else [Hr(), A("Sign in", href="signin.html", aria_current="page" if page == "signin" else None)])
    return Header(A(Img(src="static/logo.svg", width=22, height=22, alt=""), "Solveit", href="index.html"),
        Nav(*nav, aria_label="Main"), *tail,
        Button(cls="ghost", icon="menu", popovertarget="site-menu", aria_label="Menu"),
        Div(*menu, id="site-menu", cls="card", popover=True), cls="header")


def AccountMenu(user):
    head = Header(Span(avatar_label(user["name"]), cls="avatar", aria_hidden="true"), Strong(user["email"]),
        Small("Balance ", B("$24.60")))
    links = (A("Billing", icon="credit-card", href="billing.html"), A("Usage", icon="chart-column", href="usage.html"),
        Hr(), A("Sign out", icon="log-out", href="signin.html"))
    return (Button(avatar_label(user["name"]), cls="avatar", popovertarget="account", aria_label="Account"),
        Nav(head, *links, id="account", cls="card", popover=True))


def SiteFooter():
    legal = Nav(A("Privacy", href="privacy.html"), A("Terms", href="terms.html"), aria_label="Legal")
    social = Nav(A(icon="x-logo", href="https://x.com/answerdotai", aria_label="X", target="_blank", rel="noopener"),
        A(icon="github", href="https://github.com/AnswerDotAI", aria_label="GitHub", target="_blank", rel="noopener"),
        aria_label="Social")
    return Footer(legal, Small("© 2024 onwards AnswerDotAI, Inc. All rights reserved."), social, cls="footer")


def PageHead(title):
    metas = [Meta(name="twitter:card", content="summary_large_image"), Meta(property="og:type", content="website"),
        Meta(property="og:site_name", content="Solveit"), Meta(property="og:title", content=f"{title} · Solveit"),
        Meta(property="og:description", content="Take back your agency. Achieve mastery and love your craft."),
        Meta(property="og:image", content="https://solvelp.christiantanul.com/static/og.png"),
        Meta(property="og:image:width", content="1200"), Meta(property="og:image:height", content="630")]
    return Head(Meta(charset="utf-8"), Meta(name="viewport", content="width=device-width, initial-scale=1"),
        Title(f"{title} · Solveit"), *metas, Link(rel="icon", href="static/logo.svg"),
        Link(rel="stylesheet", href="static/styles.css"))


def Shell(title, *content, page, user=None):
    return Html(PageHead(title), Body(SiteHeader(page, user), *content, SiteFooter(), ontouchstart=True), lang="en")
