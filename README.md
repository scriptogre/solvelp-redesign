# SolveLP Redesign

Uses native HTML controls and CSS (mostly `input[type=checkbox]` and `:has()`) for 99% of its [interactivity](https://solvelp.christiantanul.com/billing.html). 

For the other 1%, it uses small inline handlers:

```html
<!-- just to set attributes -->
onchange="settings.disabled = !checked"
```

The CSS is a single `styles.css` file split into `@layer`s: `reset`, `tokens`, `base`, `components`, `app`.

It drives all rendering from HTML attributes, which pairs well with [htmx](https://four.htmx.org/), and especially with [morphing](https://four.htmx.org/docs/morphing-swaps-guide/). 

This prototype ships no htmx (or `<script>` tag).

## Start 

```bash
uv run build.py  # renders every page into dist/
uv run python -m http.server -d dist 8000
```

<img src="static/docs/dashboard-light.webp" alt="Instances">

<img src="static/docs/billing-light.webp" alt="Billing">

<img src="static/docs/usage-light.webp" alt="Usage">

<img src="static/docs/signin-light-dark.webp" alt="Sign in, light and dark">
