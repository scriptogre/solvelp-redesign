# SolveLP Redesign

A static HTML and CSS redesign of [Solveit](https://solve.it.com), rendered with FastHTML.

**Live:** https://solvelp.christiantanul.com

## What this is

Nine pages of markup, one stylesheet, and a small Python file that holds the sample data.

Interactivity comes from native HTML and modern CSS instead of JavaScript. The instance panel and the new-instance dialog are `<dialog closedby="any">` opened with `commandfor`; the account and mobile menus are `popover`; the add and publish forms are `<details>`; the subscription panels are hidden radios that CSS shows with `:has(:checked)`.

The rest of the behaviour is a handful of one-line handlers that flip a DOM attribute and let CSS redraw from the new state. The smallest, from the auto top-up switch:

```html
onchange="settings.disabled = !checked"
```

## Pages

- [Instances](https://solvelp.christiantanul.com/)
- [Home](https://solvelp.christiantanul.com/home.html)
- [Billing](https://solvelp.christiantanul.com/billing.html)
- [Usage](https://solvelp.christiantanul.com/usage.html)
- [Sign in](https://solvelp.christiantanul.com/signin.html)
- [Tutorials](https://solvelp.christiantanul.com/tutorials.html)
- [Stories](https://solvelp.christiantanul.com/stories.html)
- [Privacy](https://solvelp.christiantanul.com/privacy.html)
- [Terms](https://solvelp.christiantanul.com/terms.html)

## Inside

- `solve_lp/app.py`: one function per page
- `solve_lp/components.py`: the parts the pages are built from
- `solve_lp/shell.py`: head, header, account menu, footer
- `build.py`: the fixture data, written out with `to_xml`
- `static/`: one stylesheet in five layers, the fonts, the photos

```bash
uv run build.py  # renders every page into dist/
uv run python -m http.server -d dist 8000
```

<img src="static/docs/dashboard-light.webp" alt="Instances">

<img src="static/docs/billing-light.webp" alt="Billing">

<img src="static/docs/usage-light.webp" alt="Usage">

<img src="static/docs/signin-light-dark.webp" alt="Sign in, light and dark">
