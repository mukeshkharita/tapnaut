"""Builds site/docs/ from Tapnaut's documentation (the Markdown files in the tapnaut-core repo).

Usage: python3 scripts/build_docs.py /path/to/tapnaut-core
Needs: pip install markdown

Also builds the site's own pages from content/*.md (the privacy page) at the site's root.

Only the user documentation is published: docs/*.md (never docs/internal/), SECURITY.md,
CHANGELOG.md, LICENSE, the Codex guide and the example tests. Links between them are rewritten
to the generated pages.
"""

from __future__ import annotations

import html
import re
import shutil
import sys
from pathlib import Path

import markdown

OUT = Path(__file__).resolve().parent.parent / "site" / "docs"

# Pages: (source path in the repo, output name, title in the sidebar)
PAGES = [
    ("docs/README.md", "index.html", "Overview"),
    ("docs/getting-started.md", "getting-started.html", "Getting started"),
    ("docs/writing-tests.md", "writing-tests.html", "Writing tests"),
    ("docs/explore.md", "explore.html", "Exploring an app"),
    ("docs/logging-in.md", "logging-in.html", "Logging in"),
    ("docs/ios.md", "ios.html", "iPhone and iPad"),
    ("docs/web.md", "web.html", "Browser phones"),
    ("docs/cli.md", "cli.html", "Command line"),
    ("docs/agents-and-mcp.md", "agents-and-mcp.html", "Coding agents and MCP"),
    ("integrations/codex/README.md", "codex.html", "Codex"),
    ("docs/ci.md", "ci.html", "CI"),
    ("docs/how-it-works.md", "how-it-works.html", "How it works"),
    ("docs/configuration.md", "configuration.html", "Configuration"),
    ("docs/reports.md", "reports.html", "Reports"),
    ("docs/troubleshooting.md", "troubleshooting.html", "Troubleshooting"),
    ("docs/enterprise.md", "enterprise.html", "Enterprise"),
    ("SECURITY.md", "security.html", "Security"),
    ("CHANGELOG.md", "changelog.html", "Changelog"),
]
# Plain files copied as they are: (source, output)
FILES = [
    ("examples/checkout-steps.yaml", "examples/checkout-steps.yaml"),
    ("examples/checkout.yaml", "examples/checkout.yaml"),
    ("examples/login.yaml", "examples/login.yaml"),
    ("e2e/wikipedia/search.yaml", "examples/wikipedia-search.yaml"),
    ("e2e/wikipedia-ai/search.yaml", "examples/wikipedia-search-ai.yaml"),
]


def link_map() -> dict[str, str]:
    """Repo path -> published page, for rewriting links."""
    m = {src: out for src, out, _ in PAGES}
    m.update({src: out for src, out in FILES})
    m["LICENSE"] = "license.html"
    return m


def rewrite_links(md: str, source: str, links: dict[str, str]) -> str:
    base = Path(source).parent

    def fix(match: re.Match) -> str:
        text, target = match.group(1), match.group(2)
        if re.match(r"^[a-z]+:", target) or target.startswith("#"):
            return match.group(0)
        path, _, anchor = target.partition("#")
        resolved = str((Path("/") / base / path).resolve())[1:]
        if resolved in links:
            return f"[{text}]({links[resolved]}{'#' + anchor if anchor else ''})"
        # Not published (e.g. source code): drop the link, keep the text.
        return text

    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", fix, md)


TEMPLATE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · Tapnaut</title>
<script src="{theme}"></script>
<link rel="stylesheet" href="{fonts}">
<meta name="theme-color" content="#0b1020">
<link rel="icon" href="{icon}" type="image/svg+xml">
<meta name="description" content="Tapnaut documentation: {title}">
<style>
:root{{color-scheme:dark;--bg:#0b1020;--ink:#e8ecf8;--mute:#9aa5c4;--rule:#252e52;--pale:#141c3a;
--slate:#22d3ee;--acc:#7c5cff;--red:#ff5c6c;--grad:linear-gradient(120deg,#7c5cff,#22d3ee)}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 Inter,system-ui,sans-serif}}
header{{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--bg) 92%,transparent);backdrop-filter:blur(8px);border-bottom:1px solid var(--rule)}}
.top{{display:flex;align-items:center;gap:20px;max-width:1240px;margin:0 auto;padding:10px max(5vw,16px)}}
.logo{{display:flex;align-items:center;gap:10px;font:700 21px Inter,system-ui,sans-serif;text-decoration:none;color:var(--ink)}}
.logo i{{width:30px;height:30px;border-radius:9px;background:var(--grad);position:relative}}
.logo i::after{{content:"";position:absolute;inset:8px;border:3px solid #fff;border-radius:50%}}
.links{{display:flex;align-items:center;gap:2px;margin-left:auto}}
.links a{{padding:10px 11px;text-decoration:none;color:var(--mute);font-weight:500;white-space:nowrap;border-radius:6px}}
.links a:hover{{color:var(--ink);background:var(--pale)}}
.links a[aria-current]{{color:var(--ink);box-shadow:inset 0 -2px 0 var(--slate);border-radius:0}}
.btn{{display:inline-flex;align-items:center;min-height:42px;padding:0 16px;border-radius:6px;font-weight:600;text-decoration:none;background:var(--grad);color:#fff}}
.skip{{position:absolute;left:-999px;top:8px;z-index:9;background:var(--ink);color:var(--bg);padding:8px 14px;border-radius:6px}}
.skip:focus{{left:12px}}
a:focus-visible,button:focus-visible,summary:focus-visible{{outline:3px solid var(--slate);outline-offset:2px}}
.menu{{display:none;width:44px;height:44px;border:1px solid var(--rule);border-radius:6px;background:transparent;color:var(--ink);cursor:pointer;align-items:center;justify-content:center;padding:0}}
.menu span,.menu span::before,.menu span::after{{display:block;width:18px;height:2px;background:currentColor;position:relative}}
.menu span::before,.menu span::after{{content:"";position:absolute;left:0}} .menu span::before{{top:-6px}} .menu span::after{{top:6px}}
.top.open .menu span{{background:transparent}} .top.open .menu span::before{{transform:translateY(6px) rotate(45deg)}}
.top.open .menu span::after{{transform:translateY(-6px) rotate(-45deg)}}
@media(max-width:900px){{
  .menu{{display:inline-flex}} .theme{{margin-left:auto}}
  .links{{display:none;position:absolute;top:100%;left:0;right:0;flex-direction:column;align-items:stretch;gap:0;margin:0;background:var(--bg);border-bottom:1px solid var(--rule);padding:6px max(5vw,16px) 14px}}
  .top.open .links{{display:flex}}
  .links a{{padding:13px 4px;border-bottom:1px solid var(--rule);border-radius:0}} .links a[aria-current]{{box-shadow:none;color:var(--slate)}}
}}
details.pages summary{{display:none;cursor:pointer;font-weight:600;padding:6px 0;list-style:none}}
details.pages summary::after{{content:" ▾";color:var(--mute)}} details.pages[open] summary::after{{content:" ▴"}}
.wrap{{display:grid;grid-template-columns:230px minmax(0,1fr);gap:40px;max-width:1150px;margin:0 auto;padding:28px 24px}}
.side a{{display:block;color:var(--mute);text-decoration:none;padding:4px 0;font-size:15px}}
.side a.on{{color:var(--ink);font-weight:600}}
main h1,main h2,main h3,header b{{font-family:Inter,system-ui,sans-serif;font-weight:700;letter-spacing:-.02em;line-height:1.2}}
main a{{color:var(--slate)}}
/* light theme: same layout and accents, light surfaces */
:root[data-theme=light]{{color-scheme:light;--bg:#f6f7fc;--ink:#141834;--mute:#535c7e;--acc:#6847f5;--acc2:#0e7490;--red:#d42a3c;
--slate:#0e7490;--pale:rgb(232 235 248 / .75);--rule:#d9deee;--card:#ffffff;--ok:#15803d}}
:root[data-theme=light] body::before{{opacity:0}}
.theme{{display:inline-flex;align-items:center;justify-content:center;width:42px;height:42px;flex:none;border:1px solid var(--rule);border-radius:8px;background:transparent;color:var(--ink);cursor:pointer;padding:0}}
.theme:hover{{border-color:var(--acc2)}}
.theme svg{{width:19px;height:19px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round}}
.theme .moon{{display:none}}:root[data-theme=light] .theme .sun{{display:none}}:root[data-theme=light] .theme .moon{{display:block}}
:root[data-theme=light] .links a:hover{{background:rgb(20 24 52 / .06)}}
pre{{background:#060a18;border:1px solid var(--rule);color:#dbe2f5;padding:16px;border-radius:8px;overflow-x:auto;font-size:14px}}
code{{font:14px ui-monospace,SFMono-Regular,Menlo,monospace}}
:not(pre)>code{{background:var(--pale);padding:1px 5px;border-radius:4px}}
table{{border-collapse:collapse;display:block;overflow-x:auto}} th,td{{border:1px solid var(--rule);padding:6px 10px;text-align:left;vertical-align:top}}
@media(max-width:800px){{.wrap{{grid-template-columns:minmax(0,1fr)}} .side{{border-bottom:1px solid var(--rule);padding-bottom:8px}}
  details.pages summary{{display:block}} details.pages:not([open]) a{{display:none}}}}
</style></head><body>
<a class="skip" href="#content">Skip to content</a>
<header><nav class="top" aria-label="Main">
  <a class="logo" href="{home}"><i aria-hidden="true"></i>Tapnaut</a>
  <div class="links" id="navlinks">
    <a href="{home}#how">How it works</a><a href="{home}#explore">Explore</a><a href="{docs}"{docs_current}>Docs</a>
    <a href="https://github.com/mukeshkharita/tapnaut-examples">Examples</a><a href="https://pypi.org/project/tapnaut/">PyPI</a>
    <a href="{privacy}"{privacy_current}>Privacy</a>
  </div>
  <button class="theme" type="button" aria-label="Switch theme"><svg class="sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.5"/><path d="M12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22M4.9 4.9l1.8 1.8M17.3 17.3l1.8 1.8M4.9 19.1l1.8-1.8M17.3 6.7l1.8-1.8"/></svg><svg class="moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M20.5 14.5A8.5 8.5 0 0 1 9.5 3.5a8.5 8.5 0 1 0 11 11Z"/></svg></button>
  <a class="btn" href="{home}#install">Install</a>
  <button class="menu" type="button" aria-expanded="false" aria-controls="navlinks" aria-label="Menu"><span></span></button>
</nav></header>
<div class="wrap"><nav class="side" aria-label="Documentation"><details class="pages" open><summary>Pages</summary>{nav}</details></nav>
<main id="content">{body}</main></div>
<script>
{{
const top = document.querySelector('.top'), menu = top.querySelector('.menu');
const set = open => {{ top.classList.toggle('open', open); menu.setAttribute('aria-expanded', open); menu.setAttribute('aria-label', open ? 'Close menu' : 'Menu'); }};
menu.addEventListener('click', () => set(!top.classList.contains('open')));
addEventListener('keydown', e => {{ if (e.key === 'Escape' && top.classList.contains('open')) {{ set(false); menu.focus(); }} }});
// On phones the page list starts folded.
if (matchMedia('(max-width: 800px)').matches) document.querySelector('details.pages').removeAttribute('open');
}}
</script>
</body></html>
"""


IN_DOCS = dict(home="../", docs="./", privacy="../privacy.html", fonts="../fonts/fonts.css", icon="../favicon.svg", theme="../theme.js",
               docs_current=' aria-current="page"', privacy_current="")
AT_ROOT = dict(home="./", docs="docs/", privacy="privacy.html", fonts="fonts/fonts.css", icon="favicon.svg", theme="theme.js",
               docs_current="", privacy_current=' aria-current="page"')
CONTENT = Path(__file__).resolve().parent.parent / "content"


def build(repo: Path) -> None:
    links = link_map()
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "examples").mkdir(parents=True)
    for src, out, title in PAGES:
        md = (repo / src).read_text(encoding="utf-8")
        md = rewrite_links(md, src, links)
        body = markdown.markdown(md, extensions=["tables", "fenced_code", "toc"])
        nav = "".join(f'<a href="{o}"{" class=on aria-current=page" if o == out else ""}>{html.escape(t)}</a>' for _, o, t in PAGES)
        (OUT / out).write_text(TEMPLATE.format(title=html.escape(title), nav=nav, body=body, **IN_DOCS),
                               encoding="utf-8")
    nav = "".join(f'<a href="{o}">{html.escape(t)}</a>' for _, o, t in PAGES)
    lic = html.escape((repo / "LICENSE").read_text(encoding="utf-8"))
    (OUT / "license.html").write_text(TEMPLATE.format(title="Licence", nav=nav, body=f"<h1>Licence</h1><pre>{lic}</pre>",
                                                      **IN_DOCS), encoding="utf-8")
    # Site pages written here (content/*.md), e.g. the privacy page, at the site's root.
    root_nav = "".join(f'<a href="docs/{o}">{html.escape(t)}</a>' for _, o, t in PAGES)
    for page in sorted(CONTENT.glob("*.md")):
        md = page.read_text(encoding="utf-8")
        title = next((l[2:].strip() for l in md.splitlines() if l.startswith("# ")), page.stem)
        body = markdown.markdown(md, extensions=["tables", "fenced_code", "toc"])
        (OUT.parent / f"{page.stem}.html").write_text(
            TEMPLATE.format(title=html.escape(title), nav=root_nav, body=body, **AT_ROOT), encoding="utf-8")
    for src, out in FILES:
        shutil.copyfile(repo / src, OUT / out)
    print(f"built {len(PAGES) + 1} pages and {len(FILES)} files into {OUT}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    build(Path(sys.argv[1]))
