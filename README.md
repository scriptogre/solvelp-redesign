# SolveLP Redesign

A static HTML and CSS redesign of [Solveit](https://solve.it.com), rendered with FastHTML.

**Live:** https://solvelp.christiantanul.com

## What this is

It uses native HTML controls (`input[type=checkbox]`) & modern CSS (`:has()`) for 99% of its interactivity.

The power key on an instance is a checkbox, and CSS sets the status line and the key's colour from it. No JS:

```html
<input type="checkbox" class="button power" checked>
```

```css
.instance:has(.power:checked) [role="status"]::before { content: "Running"; }
```

A subscription shows its connect guide when a radio is checked, and its disconnect confirmation when that radio and the connected checkbox are both checked:

```css
&:not(:has([value="guide"]:checked)) > aside.guide { display: none; }
&:has(> [name="connected"]:checked):has([value="disconnect"]:checked) > aside.disconnect { display: flex; }
```

The rest is a handful of one-line handlers that switch a DOM attribute, like the auto top-up switch:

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
