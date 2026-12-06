# SolveLP Redesign

It uses native HTML controls (e.g. `input[type=checkbox]`) & modern CSS (e.g. `:has()`) for 99% of its interactivity. 

For the other 1%, it uses minimal JS for inline handlers such as:

```html
onchange="settings.disabled = !checked"
```

The CSS is split into layers (`reset`, `tokens`, `base`, `components`, `app`).

## Start 

```bash
uv run build.py  # renders every page into dist/
uv run python -m http.server -d dist 8000
```

Open [it](https://solvelp.christiantanul.com/).

<img src="static/docs/dashboard-light.webp" alt="Instances">

<img src="static/docs/billing-light.webp" alt="Billing">

<img src="static/docs/usage-light.webp" alt="Usage">

<img src="static/docs/signin-light-dark.webp" alt="Sign in, light and dark">
