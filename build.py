# /// script
# dependencies = ["jinja2"]
# ///

"""Build the static redesign with deterministic fixture data."""

import shutil
from calendar import monthrange
from datetime import date
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

KINDS = {"compute": "Instances", "ai": "AI"}
AVATAR_COLORS = ("blue", "green", "pink", "orange")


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
    }


def usage_page(period):
    return f"usage-{period}.html"


def usage_periods(rows):
    """Every year, month, and day with spend gets a page."""
    days = {row["date"] for row in rows}
    return days | {day[:7] for day in days} | {day[:4] for day in days}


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


def build():
    data = make_data()
    templates = Environment(loader=FileSystemLoader("templates"), autoescape=True)
    templates.filters.update(
        avatar_label=lambda name: "".join(part[0] for part in name.split()[:2]).upper(),
        avatar_color=lambda identity: AVATAR_COLORS[
            int.from_bytes(sha256(identity.encode()).digest()[:2]) % len(AVATAR_COLORS)
        ],
    )
    output = Path("dist")
    output.mkdir(exist_ok=True)
    shutil.copytree("static", output / "static", dirs_exist_ok=True)
    for page in ("dashboard", "billing"):
        (output / f"{page}.html").write_text(
            templates.get_template(f"{page}.html").render(data | {"page": page})
        )
    for page in ("signin", "tutorials"):
        (output / f"{page}.html").write_text(
            templates.get_template(f"{page}.html").render(
                data | {"user": None, "page": page}
            )
        )

    # Usage: one page per period, so every chart link resolves; usage.html is the latest month
    for stale in output.glob("usage*.html"):
        stale.unlink()
    for period in usage_periods(data["usage"]):
        page = templates.get_template("usage.html").render(
            user=data["user"],
            page="usage",
            usage=prepare_usage(data["usage"], period),
        )
        (output / usage_page(period)).write_text(page)
    shutil.copy(
        output / usage_page(max(row["date"] for row in data["usage"])[:7]),
        output / "usage.html",
    )


if __name__ == "__main__":
    build()
