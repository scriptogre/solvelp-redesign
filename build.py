# /// script
# dependencies = ["python-fasthtml"]
# ///

"""Build the static redesign with deterministic fixture data."""

import shutil
from calendar import monthrange
from datetime import date
from decimal import Decimal
from pathlib import Path

from fasthtml.common import dict2obj, to_xml

from solve_lp import app

KINDS = {"compute": "Instances", "ai": "AI"}


def make_instance(identifier, name, **changes):
    return {
        "id": identifier,
        "name": name,
        "url": f"https://{name}.solveit.example",
        "state": "stopped",
        "last_used": "yesterday",
        "last_used_at": "2026-10-18T16:20",
        "owner": None,
        "memory": 4,
        "people": [],
        "apps": [],
        "guest_link": False,
        **changes,
    }


def make_data():
    names = ("research-notes", "fastai-lesson-7", "sandbox")
    daily = [
        ("2026-10-01", "0.30", "0.14", "0.00", "0.10", "0.05", "0.00"),
        ("2026-10-02", "0.56", "0.28", "0.00", "0.14", "0.07", "0.00"),
        ("2026-10-03", "0.41", "0.00", "0.06", "0.05", "0.00", "0.00"),
        ("2026-10-04", "0.61", "0.00", "0.00", "0.07", "0.00", "0.00"),
        ("2026-10-05", "0.38", "0.19", "0.00", "0.07", "0.03", "0.00"),
        ("2026-10-06", "0.48", "0.24", "0.08", "0.06", "0.03", "0.01"),
        ("2026-10-07", "0.31", "0.15", "0.00", "0.06", "0.03", "0.00"),
        ("2026-10-08", "0.40", "0.19", "0.00", "0.06", "0.03", "0.00"),
        ("2026-10-09", "0.52", "0.25", "0.08", "0.11", "0.05", "0.01"),
        ("2026-10-10", "0.51", "0.00", "0.00", "0.07", "0.00", "0.00"),
        ("2026-10-11", "0.18", "0.00", "0.00", "0.02", "0.00", "0.00"),
        ("2026-10-12", "0.41", "0.19", "0.06", "0.10", "0.04", "0.01"),
        ("2026-10-13", "0.40", "0.19", "0.00", "0.04", "0.02", "0.00"),
        ("2026-10-14", "0.56", "0.27", "0.00", "0.02", "0.00", "0.00"),
        ("2026-10-15", "0.35", "0.16", "0.05", "0.06", "0.03", "0.01"),
        ("2026-10-16", "0.48", "0.23", "0.00", "0.19", "0.09", "0.00"),
        ("2026-10-17", "0.41", "0.00", "0.00", "0.01", "0.00", "0.00"),
        ("2026-10-18", "0.30", "0.00", "0.05", "0.02", "0.00", "0.00"),
        ("2026-10-19", "0.38", "0.18", "0.00", "0.09", "0.04", "0.00"),
    ]
    rows = [
        {"date": values[0], "instance": name, "kind": kind, "spend": amount}
        for values in daily
        for kind, amounts in zip(KINDS, (values[1:4], values[4:]))
        for name, amount in zip(names, amounts)
        if amount != "0.00"
    ]
    return {
        "user": {"name": "Chris Thomas", "email": "chris@example.com"},
        "instances": [
            make_instance(
                1,
                names[0],
                state="running",
                last_used="12 min ago",
                last_used_at="2026-10-19T13:48",
                people=[{"name": "Maya Chen", "email": "maya@example.com"}],
                apps=[{"port": 8080, "address": "research.example.org"}],
            ),
            make_instance(2, names[2]),
            make_instance(
                3,
                names[1],
                memory=8,
                guest_link=True,
                people=[{"name": "Jeremy Howard", "email": "jeremy@example.com"}],
            ),
            make_instance(4, "team-onboarding", state="running", owner="Jeremy Howard"),
        ],
        "credit_history": [
            {"date": "Oct 14", "description": "Auto top-up", "amount": "+$20.00"},
            {"date": "Sep 30", "description": "Added credits", "amount": "+$25.00"},
            {"date": "Sep 3", "description": "Welcome credit", "amount": "+$3.00"},
        ],
        "credit_total": "+$48.00",
        "subscriptions": [
            {
                "id": "claude",
                "name": "Claude Code",
                "plan": "Max plan",
                "linked": True,
                "command": "claude setup-token",
                "paste": "Paste the token it prints",
                "placeholder": "sk-ant-oat01-…",
            },
            {
                "id": "openai",
                "name": "Codex",
                "plan": "ChatGPT Plus",
                "linked": False,
                "command": "codex login && cat ~/.codex/auth.json",
                "paste": "Paste what it prints",
                "placeholder": '{ "tokens": … }',
            },
        ],
        "usage": rows,
        "landing": {
            "pitch": "Use AI to become a better problem solver, clearer thinker, and more elegant coder.",
            "method": "Often it feels like the AI ends up in control rather than us being in control of the work we're doing. The Solveit method is an alternative. It is built around working in small, iterative steps, where you are the one driving the direction of your explorations and building.",
            "attn_code": """def attn(q, k, v):
    s = q @ k.transpose(-2, -1) / k.shape[-1]**.5
    return s.softmax(-1) @ v

attn(q, k, v).shape""",
            "duckdb_code": """df = duckdb.sql(f"select * from '{path}' limit 1").df()
df.iloc[0].question""",
            "brew_code": """@rt
def index():
    return Titled('Brew', P('Fresh coffee, roasted daily.'))

srv = JupyUvi(app, port=8000)""",
            "use_cases": [
                ("Implement the Recursive Language Models paper", "https://share.solveit.pub/d/116cc7ae098b30901b3807c8914512d5"),
                ("Learn to structure CSS without Tailwind", "https://share.solveit.pub/d/e84c961f286ff8b130d66d6667c787d1"),
                ("Explore colour theory and build palette ladders", "https://share.solveit.pub/d/38ab7b1fd0dafd15f7a201a34794db9b"),
                ("Read a psychology research paper", "https://share.solveit.pub/d/84fe5ea7cc7bf88b5ec39b79cc357fb4"),
            ],
            "quotes": [
                ("SolveIt is a really positive use of AI. It's augmenting your skills rather than trying to replace them.",
                 "christopher-thomas", "Christopher Thomas", "Independent AI Consultant and Solutions Developer"),
                ("It helps you better understand the problem you are tackling and makes solving it more enjoyable.",
                 "daniel-jelinko", "Daniel Jelinko", "Software, ML engineer @ rebuz.fr"),
                ("The SolveIt approach comes out of a philosophy of AI that fits with a deep commitment to craft and attention to detail.",
                 "dr-daniel-plate", "Dr. Daniel Plate", "Professor of English at Lindenwood University"),
            ],
            "points": ("Your own Linux instances", "20+ frontier and open models", "Bring your own subscription",
                       "Top up anytime", "No surprise charges", "Join our community", "Free courses",
                       "Pay only for real CPU and RAM use"),
        },
        "tutorials": {
            "discord": "https://discord.gg/9nkG33kKbM",
            "lesson_thumb": "https://i.ytimg.com/vi/7T83srD0Mu4/maxresdefault.jpg",
            "dialogs": [
                (
                    "Switch between selection and editor modes with your mouse",
                    "https://share.solveit.pub/d/bb42f627f06b7a7f334ee05c0de7ce09",
                ),
                (
                    "Switch between selection and editor modes with keyboard shortcuts",
                    "https://share.solveit.pub/d/9d51a26db83d3185f056c43eb9b8e441",
                ),
                (
                    "Keyboard shortcuts to run, add, cut, paste, and copy messages",
                    "https://share.solveit.pub/d/a3db0d892ea271efed671939a8c5964c",
                ),
                (
                    "Spaced repetition and creating Anki cards",
                    "https://share.solveit.pub/d/7f78eb913b9acd8ea3d6ccb57af6ca84",
                ),
                (
                    "Share your screen from other apps",
                    "https://share.solveit.pub/d/3f390cc8b7d08531aeaf6c4277a40ccd",
                ),
            ],
            "lessons": [
                (
                    "How to solve it: intro and examples",
                    "https://youtube.com/live/7T83srD0Mu4",
                ),
                (
                    "Create an agent from scratch",
                    "https://www.youtube.com/watch?v=uSkO1BDfcNM",
                ),
                ("Algorithms!", "https://youtube.com/live/ZUu302-sNSY"),
                (
                    "Write Solveit in Solveit",
                    "https://youtube.com/live/MBemRQkxcjs",
                ),
                (
                    "Solveit in solveit, part 2",
                    "https://youtube.com/live/WrcLvdddQr8",
                ),
                (
                    "Sysadmin, devops, and web scraping",
                    "https://youtube.com/live/Ap4DmaB0gLY",
                ),
                (
                    "Controlling other computers",
                    "https://youtube.com/live/tgZ7QgvcEfg",
                ),
                (
                    "Get ready for Advent of Code",
                    "https://youtube.com/live/XR-u3HRPhBo",
                ),
                ("Reading and writing", "https://youtube.com/live/D5LzneYh3DU"),
                (
                    "Startups and building in an AI-enabled world",
                    "https://youtube.com/live/hKysglwdjZU",
                ),
                ("Q&A with Eric Ries", "https://youtube.com/live/BitHasvJ1xc"),
            ],
        },
        "stories": {
            "showcase": "https://solveit-project-showcase.pla.sh/",
            "projects": [
                {
                    "title": "The Human is the Agent",
                    "author": "Chris Thomas",
                    "href": "https://christhomas.co.uk/blog/2025/09/24/the-human-is-the-agent-how-solveit-changed-my-programming-journey-after-25-years/",
                    "summary": "How Solveit transformed a 25-year programming journey, revealing new perspectives on the relationship between humans and AI in software development.",
                },
                {
                    "title": "Solveit Course Key Takeaways",
                    "author": "Rens Dimmendaal",
                    "href": "https://rensdimmendaal.com/posts/solveit-course-key-take-aways",
                    "summary": "Reflections on the most valuable lessons learned from the Solveit course, highlighting practical insights and transformative approaches to problem-solving with AI.",
                },
                {
                    "title": "How I Built Solveit Project Showcase",
                    "author": "Aditya Kabra",
                    "href": "https://himalayanhacker.substack.com/p/how-i-built-solve-it-project-showcase",
                    "summary": "From manually collecting Discord messages to building an AI-powered system that filtered 4,500 messages and organized 200+ community projects into a searchable showcase using FastHTML.",
                },
                {
                    "title": "The Meselson-Stahl Experiment",
                    "author": "Jay Suh",
                    "href": "https://galopyz.github.io/delicious-nbdev/blog/posts/2025-09-21-meselson-stahl/",
                    "summary": "Using the Solveit approach to create an interactive blog post exploring the famous DNA replication experiment, built with nbdev and FastHTML.",
                },
                {
                    "title": "Simple Cloudflare Tunnels",
                    "author": "Mat Miller",
                    "href": "https://blog.matdmiller.com/posts/2025-09-24_til_simple_cloudflare_tunnels/",
                    "summary": "A practical guide to setting up Cloudflare tunnels, making it easy to expose local development servers securely without complex networking configurations.",
                },
                {
                    "title": "Deep Dive into Flow Matching",
                    "author": "Pol Avec",
                    "href": "https://gist.github.com/kafkasl/d76e3b1c59d5075f72b46c953e392566",
                    "summary": "An in-depth technical exploration of flow matching algorithms, breaking down the mathematics and implementation details for understanding this powerful AI technique.",
                },
            ],
            "quotes": [
                {
                    "text": "SolveIt is a really positive use of AI. It's augmenting your skills rather than trying to replace them.",
                    "name": "Christopher Thomas",
                    "role": "Independent AI Consultant and Solutions Developer",
                    "photo": "christopher-thomas.webp",
                },
                {
                    "text": "Where SolveIt makes all the difference is that it doesn't just help you reach your initial goal, but it helps you better understand the problem you are tackling and makes solving it more enjoyable. As a result, it gives you more confidence to aim higher and take on more challenging problems.",
                    "name": "Daniel Jelinko",
                    "role": "Software, ML engineer @ rebuz.fr",
                    "photo": "daniel-jelinko.webp",
                },
                {
                    "text": "One of the advantages of the SolveIt approach is it provides a hedge against AI tools that totally replace the human creator. The SolveIt approach comes out of a philosophy of AI that fits with a deep commitment to craft and attention to detail, and this is more amenable to creative writers and English professors.",
                    "name": "Dr. Daniel Plate",
                    "role": "Professor of English at Lindenwood University",
                    "photo": "dr-daniel-plate.webp",
                },
                {
                    "text": "My learning ability went up drastically. I can dig deeper into exploring a concept in any subject. It was like having an office hour with a professor that was very smart and patient without any appointment.",
                    "name": "Jay Suh",
                    "role": "College Student",
                    "photo": "jay-suh.webp",
                },
                {
                    "text": "I think I got into some better habits around approaching programming, and then other problems, by taking more time to plan before jumping in, and then building incrementally. … The biggest benefit was increasing my confidence that (with some curiosity and determination) problems that seemed overwhelming were actually possible for me to tackle.",
                    "name": "Andrew Nanton",
                    "role": "Forensic Child and Adolescent Psychiatrist",
                    "photo": "andrew-nanton.webp",
                },
                {
                    "text": "I was very impressed with the solveit tool and also the inherent process of using AI to solve problems. I have beginners and expert developers in my org., and many still struggle to use AI effectively in their software engineering process. This course and your approach of how to educate was very helpful for me.",
                    "name": "Jagannathan Anand",
                    "role": "EVP of Engineering, Automation Anywhere Inc",
                    "photo": "jagannathan-anand.webp",
                },
                {
                    "text": "Many people know about the Coursera course \"Learning How To Learn.\" This was close to a \"Learning How To Learn using Code and LLMs\"",
                    "name": "Daniel Becker",
                    "role": "AI Engineer with ~15 years of experience. Ex VP of AI Development@DataRobot. Ex Google. Currently doing independent AI Consulting.",
                    "photo": "daniel-becker.webp",
                },
                {
                    "text": "One thing I realized while following the course is that I do have problem-solving skills—in fact, we all have a problem-solving mindset. If we are provided with the right set of tools, we can do pretty well. This course has turned out to be that source of tools for me.",
                    "name": "Vikas Awasthi",
                    "role": "Executive at Exl Services",
                    "photo": "vikas-awasthi.webp",
                },
                {
                    "text": "I had incredible success using the SolveIt methodology in SDE & MLE interviews. I received a job offer and feedback from every interview was: 'They really liked how you solved the problem. They said you methodically tested code along the way and collaborated nicely with the interviewer'.",
                    "name": "Ryan Perrizo",
                    "role": "Software Engineer - Clubhouse",
                    "photo": "ryan-perrizo.webp",
                },
                {
                    "text": "Having AI by my side and a clear framework for solving problems has drastically lowered the activation energy required to start a project. My mindset has shifted from 'This is going to be a lot of work, but you can do it' to 'This is going to be fairly easy and enjoyable.' … Devising a plan (with the help of the AI!) keeps the momentum going much more effortlessly, even if I have to update the plan midway.",
                    "name": "Pierre Porcher",
                    "role": "Self employed machine learning engineer",
                    "photo": "pierre-porcher.webp",
                },
                {
                    "text": "Solveit feels like Jupyter with AI baked in, in a smart way. The Solveit course was a great introduction to how to effectively use AI in this Jupyter-like interface.",
                    "name": "Mathew Miller",
                    "role": "Lead Strategist, Lead Data Engineer, Developer, Product Owner, SME at large non-tech company",
                    "photo": "mathew-miller.webp",
                },
                {
                    "text": "I really enjoyed learning about the Advent of Code approach using SolveIt.",
                    "name": "Dr. Daniel Plate",
                    "role": "Professor of English at Lindenwood University",
                    "photo": "dr-daniel-plate.webp",
                },
            ],
        },
    }


def usage_page(period):
    return f"usage-{period}.html"


def usage_periods(rows):
    """Every year, month, and day with spend gets a page."""
    days = {row["date"] for row in rows}
    return days | {day[:7] for day in days} | {day[:4] for day in days}


legal_pages = {
    "privacy": {"title": "Privacy Policy", "file": "privacy.html"},
    "terms": {"title": "Terms and Conditions", "file": "terms.html"},
}


def money(amount):
    return f"${amount:.2f}"


def spent(rows, **match):
    return sum(
        (
            row["spend"]
            for row in rows
            if all(row[key] == value for key, value in match.items())
        ),
        Decimal(),
    )


def prepare_usage(rows, period):
    """One usage page: its total, a chart of its year or month, the legend, and the instance split."""
    rows = [dict(row, spend=Decimal(row["spend"])) for row in rows]
    periods = usage_periods(rows)
    today = max(row["date"] for row in rows)
    scale = {4: "Year", 7: "Month", 10: "Day"}[len(period)]
    in_period = [row for row in rows if row["date"].startswith(period)]

    # The chart shows the months of a year, or the days of a month
    if scale == "Year":
        keys = [f"{period}-{month:02d}" for month in range(1, 13)]
    else:
        year, month = int(period[:4]), int(period[5:7])
        keys = [
            f"{period[:7]}-{day:02d}"
            for day in range(1, monthrange(year, month)[1] + 1)
        ]
    bars = []
    for key in keys:
        in_bar = [row for row in rows if row["date"].startswith(key)]
        parts = {kind: spent(in_bar, kind=kind) for kind in KINDS}
        when = date.fromisoformat(key if len(key) == 10 else key + "-01")
        bars.append(
            {
                "href": usage_page(key) if key in periods else None,
                "label": when.strftime("%B" if len(key) == 7 else "%a %-d %b")
                + (" so far" if today.startswith(key) else ""),
                "total": sum(parts.values()),
                "current": "page"
                if key == period
                else "date"
                if today.startswith(key)
                else None,
                "parts": {kind: amount for kind, amount in parts.items() if amount},
                "tick": when.strftime("%b")[0]
                if len(key) == 7
                else when.day
                if when.day % 5 == 1
                else "",
            }
        )
    peak = max(bar["total"] for bar in bars)
    top = next(
        step * 5
        for step in map(
            Decimal,
            ("0.05", "0.1", "0.25", "0.5", "1", "2", "2.5", "4", "5", "10", "20"),
        )
        if step * 5 >= peak
    )

    siblings = sorted(other for other in periods if len(other) == len(period))
    index = siblings.index(period)
    day = period if scale == "Day" else max(row["date"] for row in in_period)
    names = list(dict.fromkeys(row["instance"] for row in rows))
    by_name = {name: spent(in_period, instance=name) for name in names}
    largest = max(by_name.values())
    return {
        "scale": scale,
        "title": date.fromisoformat(day).strftime(
            {"Year": "%Y", "Month": "%B %Y", "Day": "%-d %B %Y"}[scale]
        ),
        "previous": usage_page(siblings[index - 1]) if index else None,
        "next": usage_page(siblings[index + 1]) if index + 1 < len(siblings) else None,
        "scales": [
            {"name": name, "href": usage_page(target), "current": target == period}
            for name, target in (("Day", day), ("Month", day[:7]), ("Year", day[:4]))
        ],
        "total": money(spent(in_period)),
        "max": top,
        "axis": [money(top * step / 5) for step in range(6)],
        "bars": [dict(bar, total=money(bar["total"])) for bar in bars],
        "kinds": [
            {"id": kind, "name": name, "spent": money(spent(in_period, kind=kind))}
            for kind, name in KINDS.items()
        ],
        "instances": [
            {
                "name": name,
                "spent": money(by_name[name]),
                "width": float(by_name[name] / largest * 100),
                "parts": {
                    kind: spent(in_period, instance=name, kind=kind) for kind in KINDS
                },
            }
            for name in names
            if by_name[name]
        ],
    }


def write(output, name, node): (output / f"{name}.html").write_text(to_xml(node, indent=False))


def build():
    data = dict2obj(make_data())
    output = Path("dist")
    output.mkdir(exist_ok=True)
    shutil.copytree("static", output / "static", dirs_exist_ok=True)
    write(output, "index", app.Instances(data.instances, data.user))
    write(output, "billing", app.Billing(data.credit_history, data.credit_total, data.subscriptions, data.user))
    for page, legal in dict2obj(legal_pages).items():
        body = (Path("static/content") / legal.file).read_text()
        write(output, page, app.Legal(page, legal.title, body))
    write(output, "signin", app.SignIn())
    write(output, "stories", app.Stories(data.stories))
    write(output, "tutorials", app.Tutorials(data.tutorials))
    write(output, "home", app.Landing(data.landing))

    # Usage: one page per period, so every chart link resolves; usage.html is the latest month
    for stale in output.glob("usage*.html"):
        stale.unlink()
    for period in usage_periods(data.usage):
        node = app.Usage(dict2obj(prepare_usage(data.usage, period)), data.user)
        (output / usage_page(period)).write_text(to_xml(node, indent=False))
    shutil.copy(
        output / usage_page(max(row["date"] for row in data["usage"])[:7]),
        output / "usage.html",
    )


if __name__ == "__main__":
    build()
