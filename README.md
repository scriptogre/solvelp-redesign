# SolveLP Redesign

Static HTML + CSS redesign prototype for [Solveit](https://solve.it.com).

[Instances](https://solvelp.christiantanul.com/dashboard.html) · [Billing](https://solvelp.christiantanul.com/billing.html) · [Usage](https://solvelp.christiantanul.com/usage.html) · [Sign in](https://solvelp.christiantanul.com/signin.html)

```bash
uv run build.py
uv run python -m http.server -d dist 8000
```

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/dashboard-dark.webp">
  <img src="docs/dashboard-light.webp" alt="Instances">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/billing-dark.webp">
  <img src="docs/billing-light.webp" alt="Billing">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/usage-dark.webp">
  <img src="docs/usage-light.webp" alt="Usage">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/signin-dark.webp">
  <img src="docs/signin-light.webp" alt="Sign in">
</picture>
