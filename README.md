# tapwright.fyi

The website for [Tapwright](https://tapwright.fyi): agentic testing for mobile apps.

- `site/index.html`: the page (plain HTML, CSS and JavaScript; no build step)
- `site/llms.txt`: a plain-text summary for AI agents, with install steps and tools
- `site/demo/`: screenshots from a real test run, listed in `site/demo/run.json`
- `site/CNAME`: the custom domain

## Publishing

Every push to `main` that changes `site/` publishes it to GitHub Pages
(`.github/workflows/pages.yml`). One-time setup in the repo settings:

1. **Settings → Pages → Source:** GitHub Actions.
2. **Custom domain:** `tapwright.fyi`, then tick **Enforce HTTPS** once it's offered.
3. DNS at the domain registrar:
   - `A` records for `@`: `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`
   - `CNAME` for `www`: `mukeshkharita.github.io`

## Preview locally

```bash
cd site && python3 -m http.server 8000   # then open http://localhost:8000
```
