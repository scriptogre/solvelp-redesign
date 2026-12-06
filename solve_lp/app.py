from fasthtml.common import *

from .components import *
from .shell import Shell

site = AttrDict(name="Solveit", description="Take back your agency. Achieve mastery and love your craft.",
    og_image="https://solvelp.christiantanul.com/static/og.png")


def Instances(instances, user):
    "Your instances, then the ones shared with you"
    yours = [InstanceRow(i, user) for i in instances if not i.owner]
    shared = [InstanceRow(i, user) for i in instances if i.owner]
    main = Main(
        H1("Instances"),
        Button("New instance", icon="plus", commandfor="new-instance", command="show-modal"),
        Section(H2("Yours"), Ul(*yours)),
        Section(H2("Shared with you"), Ul(*shared)),
        NewInstance(),
        id="dashboard")
    return Shell(site, "Instances", main, page="dashboard", user=user)


def Billing(history, total, subscriptions, user):
    "Balance, adding credits, auto top-up, the card and its history, then subscriptions"
    form = Form(
        Wallet(),
        AddCredits(),
        AutoTopUp(),
        PaymentCard(),
        CreditHistory(history, total),
        style="--balance: 24.6; --amount: 20; --threshold: 5; --refill: 20",
        oninput="""
            if (event?.target == custom) amount.value = custom.value;
            else custom.value = amount.value;
            for (const field of elements) if (field.checkValidity()) style.setProperty('--' + field.name, field.value);
            addMoney.disabled = !custom.checkValidity();
        """,
        enctype=None)
    main = Main(BackLink(), H1("Billing"), form, Subscriptions(subscriptions), id="billing")
    return Shell(site, "Billing", main, page="billing", user=user)


def Usage(usage, user):
    "Usage for a period (day/week/month) as a chart and a breakdown by instance"
    report = Article(
        PeriodNav(usage),
        P(Strong(usage.total), " spent"),
        UsageChart(usage),
        SpendLegend(usage.kinds),
        ByInstance(usage.instances),
        cls="card")
    return Shell(
        site,
        "Usage",
        Main(BackLink(), H1("Usage"), report, id="usage"),
        page="usage", user=user)


def SignIn():
    "A card with the logo, a line about accounts, and Continue with Google"
    card = Section(
        Header(Img(src="static/logo.svg", width=64, height=64, alt="")),
        H1("Sign in to Solveit"),
        P("New here? Signing in creates your account."),
        A(Img(src="static/google.svg", width=18, height=18, alt=""), "Continue with Google",
            cls="button google", href="index.html"),
        cls="card")
    return Shell(site, "Sign in", Main(card, id="signin"), page="signin")


def Landing(landing):
    "The public front page"
    main = Main(
        Hero(landing.attn_code),
        HowItWorks(landing.duckdb_code, landing.brew_code),
        UseCases(landing.use_cases),
        Values(landing.pitch, landing.method),
        Community(landing.quotes),
        Pricing(landing.points),
        id="landing")
    return Shell(site, "Take back your agency", main, page="landing")


def Tutorials(tutorials):
    "Places to learn Solveit, including the Discord, the short dialogs, and the course lessons"
    intro = Header(
        H1("Tutorials"),
        P("Short dialogs to learn Solveit, plus the ", Em("How to Solve It With Code"), " recordings."),
        P("If you get stuck, ask questions on our Discord."),
        A("Join Discord", icon="discord", href=tutorials.discord, target="_blank", rel="noopener", cls="button"))
    main = Main(
        intro,
        Dialogs(tutorials.dialogs),
        Lessons(tutorials.lessons, tutorials.lesson_thumb),
        id="tutorials")
    return Shell(site, "Tutorials", main, page="tutorials")


def Stories(stories):
    "Stories written by the community and quotes from the course"
    showcase = A("community showcase", href=stories.showcase, target="_blank", rel="noopener")
    intro = Header(
        H1("Stories"),
        P("Write-ups and quotes from the community. More projects in the ", showcase, "."))
    main = Main(intro, Projects(stories.projects), Quotes(stories.quotes), id="stories")
    return Shell(site, "Stories", main, page="stories")


def Legal(page, title, body):
    "A legal document, from its HTML"
    return Shell(site, title, Main(NotStr(body), id="legal"), page=page)
