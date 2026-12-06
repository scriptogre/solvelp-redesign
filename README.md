# SolveLP Redesign

Uses native HTML controls and CSS (mostly `input[type=checkbox]` and `:has()`) for 99% of its [interactivity](https://solvelp.christiantanul.com/billing.html). 

For the other 1%, it uses small inline handlers:

```html
// just to set attributes
onchange="settings.disabled = !checked"
```

The CSS is one `styles.css` split into layers (`reset`, `tokens`, `base`, `components`, `app`).

It drives all rendering from HTML attributes, which pairs perfectly with [htmx](https://four.htmx.org/), and especially with [morphing](https://four.htmx.org/docs/morphing-swaps-guide/). 

Being declarative, it's much easier to reason about compared to a parallel JavaScript state machine.

## Start 

```bash
uv run build.py  # renders every page into dist/
uv run python -m http.server -d dist 8000
```

<img src="static/docs/dashboard-light.webp" alt="Instances">

<img src="static/docs/billing-light.webp" alt="Billing">

<img src="static/docs/usage-light.webp" alt="Usage">

<img src="static/docs/signin-light-dark.webp" alt="Sign in, light and dark">
