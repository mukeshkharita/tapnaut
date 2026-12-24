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
<link rel="stylesheet" href="{fonts}">
<meta name="description" content="Tapnaut documentation: {title}">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#fff,#10191e);--ink:light-dark(#121212,#e9eef1);
--mute:light-dark(#4d5a61,#a9b6bd);--rule:light-dark(#c9d6dc,#2a3a43);--pale:light-dark(#eef3f5,#18252c);
--slate:light-dark(#2e6f8e,#6fb3d2);--red:light-dark(#e3120b,#ff4a3d)}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 Inter,system-ui,sans-serif}}
header{{border-bottom:1px solid var(--rule);padding:14px 24px;display:flex;gap:18px;align-items:center}}
header a{{color:var(--ink);text-decoration:none}} header b{{font-family:Georgia,serif;font-size:20px}}
.wrap{{display:grid;grid-template-columns:230px minmax(0,1fr);gap:40px;max-width:1150px;margin:0 auto;padding:28px 24px}}
nav a{{display:block;color:var(--mute);text-decoration:none;padding:4px 0;font-size:15px}}
nav a.on{{color:var(--ink);font-weight:600}}
main h1,main h2,main h3,header b{{font-family:"Source Serif 4",Georgia,serif;line-height:1.2}}
main a{{color:var(--slate)}}
pre{{background:#0a1115;color:#d5e2e8;padding:16px;border-radius:8px;overflow-x:auto;font-size:14px}}
code{{font:14px ui-monospace,SFMono-Regular,Menlo,monospace}}
:not(pre)>code{{background:var(--pale);padding:1px 5px;border-radius:4px}}
table{{border-collapse:collapse;display:block;overflow-x:auto}} th,td{{border:1px solid var(--rule);padding:6px 10px;text-align:left;vertical-align:top}}
@media(max-width:800px){{.wrap{{grid-template-columns:minmax(0,1fr)}} nav{{border-bottom:1px solid var(--rule);padding-bottom:12px}}}}
</style></head><body>
<header><a href="{home}"><b>Tapnaut</b></a><a href="{docs}">Docs</a><a href="https://pypi.org/project/tapnaut/">PyPI</a><a href="{privacy}">Privacy</a></header>
<div class="wrap"><nav>{nav}</nav><main>{body}</main></div>
</body></html>
"""


IN_DOCS = dict(home="../", docs="./", privacy="../privacy.html", fonts="../fonts/fonts.css")
AT_ROOT = dict(home="./", docs="docs/", privacy="privacy.html", fonts="fonts/fonts.css")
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
        nav = "".join(f'<a href="{o}"{" class=on" if o == out else ""}>{html.escape(t)}</a>' for _, o, t in PAGES)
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
