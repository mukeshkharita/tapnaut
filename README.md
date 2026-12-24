# Tapnaut website

The website for [Tapnaut](https://mukeshkharita.github.io/tapnaut/): agentic testing for mobile apps.

- `site/index.html`: the page (plain HTML, CSS and JavaScript; no build step)
- `site/llms.txt`: a plain-text summary for AI agents, with install steps and tools
- `site/docs/`: Tapnaut's documentation, generated from the tapnaut-core repo with
  `python3 scripts/build_docs.py /path/to/tapnaut-core` (needs `pip install markdown`)
- `site/demo/`: screenshots from a real test run, listed in `site/demo/run.json`

## Publishing

Every push to `main` that changes `site/` publishes it to GitHub Pages
(`.github/workflows/pages.yml`). One-time setup in the repo settings:

1. **Settings → Pages → Source:** GitHub Actions.

It is served at https://mukeshkharita.github.io/tapnaut/ (the repo's name).

### Adding a custom domain later (e.g. tapnaut.dev)

1. Add `site/CNAME` containing just the domain, and push.
2. **Settings → Pages → Custom domain:** the domain, then tick **Enforce HTTPS** once it's offered.
3. DNS at the domain registrar:
   - `A` records for `@`: `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`
   - `CNAME` for `www`: `mukeshkharita.github.io`

## Preview locally

```bash
cd site && python3 -m http.server 8000   # then open http://localhost:8000
```
