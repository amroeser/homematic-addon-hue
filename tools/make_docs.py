#!/usr/bin/env python3
"""Build the documentation: docs/site/*.md -> addon/www/docs/*.html

One source for two places:
  - the addon page on the CCU links to /addons/hue/docs/ (works without internet)
  - GitHub Pages publishes the same directory (.github/workflows/docs.yml)

Standard library only. The Markdown subset is small on purpose:
  front matter (title, slug, section, description), # to #### headings,
  paragraphs, lists (- and 1.), tables, fenced code, notes (> [!note] / > [!warn] / > [!tip]),
  raw HTML blocks (a line starting with "<"), inline `code`, **bold**, *italic*, [links](page.md#anchor).

A page can take its content from a document kept elsewhere in the repository, so it exists once:
  include: SECURITY.md      the page's own text comes first, then that file without its "# " title.
Relative links in an included file are rewritten: to the page that includes or replaces the target
(INCLUDE_ALIASES), otherwise to the file on GitHub.

The output is deterministic (no dates), so a test can check that it is up to date:
  python3 tools/make_docs.py           build
  python3 tools/make_docs.py --check   fail if addon/www/docs differs from a fresh build
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "docs" / "site"
OUT = ROOT / "addon" / "www" / "docs"
REPO = "https://github.com/amroeser/homematic-addon-hue"
SECTIONS = ["Handbuch", "Technik"]
# Ids that the page layout itself provides
LAYOUT_IDS = {"inhalt", "nav", "search"}
# Repository documents that a page of the site replaces, for links in included files
INCLUDE_ALIASES = {"README.md": "index", "docs/ARCHITECTURE.md": "architektur"}


class DocError(Exception):
    pass


def slugify(text):
    text = text.lower()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):
        text = text.replace(a, b)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return text or "abschnitt"


def inline(text):
    """Inline Markdown to HTML. Code spans become placeholders first, so their content stays literal
    and a link may still have code as its label."""
    codes = []

    def keep(m):
        codes.append("<code>" + html.escape(m.group(1), quote=False) + "</code>")
        return f"\x00{len(codes) - 1}\x00"
    text = re.sub(r"`([^`]+)`", keep, text)
    # Raw inline HTML tags are kept (<br>, <kbd>), everything else is escaped
    tag = r"<(?:/?(?:br|kbd|sub|sup|b|i|span)[^>]*)>"
    text = "".join(tok if re.fullmatch(tag, tok or "") else html.escape(tok, quote=False)
                   for tok in re.split("(" + tag + ")", text))
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", text)

    def link(m):
        label, target = m.group(1), html.unescape(m.group(2))
        if re.match(r"^[a-z0-9-]+\.md(#.*)?$", target):
            target = target.replace(".md", ".html", 1)
        ext = target.startswith("http")
        attrs = ' rel="noopener" target="_blank"' if ext else ""
        return f'<a href="{html.escape(target)}"{attrs}>{label}</a>'
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, text)
    return re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], text)


def parse_page(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        raise DocError(f"{path.name}: front matter missing")
    meta = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        v = v.strip()
        if len(v) > 1 and v[0] == v[-1] == '"':
            v = v[1:-1]
        meta[k.strip()] = v
    for k in ("title", "slug", "section"):
        if not meta.get(k):
            raise DocError(f"{path.name}: '{k}' missing in front matter")
    if meta["section"] not in SECTIONS:
        raise DocError(f"{path.name}: section must be one of {SECTIONS}")
    meta["body"] = text[m.end():]
    meta["file"] = path.name
    meta["source"] = "docs/site/" + path.name
    if meta.get("include"):
        inc = (ROOT / meta["include"]).resolve()
        if ROOT not in inc.parents or not inc.is_file():
            raise DocError(f"{path.name}: include {meta['include']} not found")
        meta["include_path"] = inc
        meta["source"] = inc.relative_to(ROOT).as_posix()
    return meta


def include_text(page, targets):
    """Text of an included file: without its title, relative links pointing to pages or GitHub."""
    inc = page["include_path"]
    text = inc.read_text(encoding="utf-8")
    text = re.sub(r"\A# [^\n]*\n+", "", text)

    def link(m):
        label, target = m.group(1), m.group(2)
        if re.match(r"^(https?:|mailto:|#)", target):
            return m.group(0)
        path, _, anchor = target.partition("#")
        rel = (inc.parent / path).resolve().relative_to(ROOT).as_posix()
        frag = "#" + anchor if anchor else ""
        if rel in targets:
            return f"[{label}]({targets[rel]}.html{frag})"
        kind = "tree" if (ROOT / rel).is_dir() else "blob"
        return f"[{label}]({REPO}/{kind}/master/{rel}{frag})"
    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, text)


def render_body(md, page_slug):
    """Returns (html, headings[(level, id, text)], search sections[(id, title, text)])."""
    lines = md.split("\n")
    out, heads, search = [], [], []
    used_ids = set(LAYOUT_IDS)
    cur = {"id": "", "title": "", "text": []}
    i = 0

    def heading_id(text):
        base = slugify(text)
        hid, n = base, 2
        while hid in used_ids:
            hid = f"{base}-{n}"
            n += 1
        used_ids.add(hid)
        return hid

    def flush_search():
        if cur["text"] or cur["title"]:
            search.append((cur["id"], cur["title"], " ".join(cur["text"])))

    def plain(s):
        return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s)).strip()

    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        # Fenced code
        if line.startswith("```"):
            lang = line[3:].strip()
            i += 1
            buf = []
            while i < len(lines) and not lines[i].startswith("```"):
                buf.append(lines[i])
                i += 1
            if i >= len(lines):
                raise DocError(f"{page_slug}: code block not closed")
            i += 1
            cls = f' class="lang-{html.escape(lang)}"' if lang else ""
            out.append(f"<pre><code{cls}>{html.escape(chr(10).join(buf), quote=False)}</code></pre>")
            cur["text"].append(" ".join(buf))
            continue
        # Heading
        m = re.match(r"^(#{1,4}) (.+)$", line)
        if m:
            level = len(m.group(1))
            text = m.group(2).strip()
            hid = heading_id(text)
            if level == 1:
                out.append(f"<h1>{inline(text)}</h1>")
            else:
                out.append(f'<h{level} id="{hid}">{inline(text)}<a class="anchor" href="#{hid}" aria-label="Link zu diesem Abschnitt">#</a></h{level}>')
                heads.append((level, hid, plain(inline(text))))
                if level <= 3:
                    flush_search()
                    cur = {"id": hid, "title": plain(inline(text)), "text": []}
            i += 1
            continue
        # Raw HTML block
        if line.startswith("<"):
            buf = []
            while i < len(lines) and lines[i].strip():
                buf.append(lines[i])
                i += 1
            out.append("\n".join(buf))
            cur["text"].append(plain("\n".join(buf)))
            continue
        # Note
        if line.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].startswith(">"):
                buf.append(lines[i][1:].lstrip())
                i += 1
            kind = "note"
            m = re.match(r"^\[!(note|warn|tip)\]\s*(.*)$", buf[0])
            if m:
                kind = m.group(1)
                buf[0] = m.group(2)
            label = {"note": "Hinweis", "warn": "Achtung", "tip": "Tipp"}[kind]
            body = inline(" ".join(b for b in buf if b))
            out.append(f'<div class="callout {kind}"><span class="callout-label">{label}</span><p>{body}</p></div>')
            cur["text"].append(plain(body))
            continue
        # Table
        if line.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|$", lines[i + 1].strip()):
            def cells(row):
                row = row.strip()[1:-1]
                # "\|" is a literal pipe inside a cell
                return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", row)]
            head = cells(line)
            i += 2
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(cells(lines[i]))
                i += 1
            t = ['<div class="table"><table><thead><tr>']
            t += [f"<th>{inline(c)}</th>" for c in head]
            t.append("</tr></thead><tbody>")
            for r in rows:
                if len(r) != len(head):
                    raise DocError(f"{page_slug}: table row has {len(r)} cells, header {len(head)}: {r}")
                t.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>")
            t.append("</tbody></table></div>")
            out.append("".join(t))
            cur["text"].append(plain(" ".join(" ".join(r) for r in [head] + rows)))
            continue
        # Lists
        m = re.match(r"^(-|\d+\.) ", line)
        if m:
            ordered = m.group(1) != "-"
            tag = "ol" if ordered else "ul"
            items = []
            while i < len(lines):
                mm = re.match(r"^(-|\d+\.) (.*)$", lines[i])
                if mm and (mm.group(1) != "-") == ordered:
                    items.append(mm.group(2))
                    i += 1
                elif items and lines[i].startswith("  ") and lines[i].strip():
                    items[-1] += " " + lines[i].strip()
                    i += 1
                else:
                    break
            out.append(f"<{tag}>" + "".join(f"<li>{inline(it)}</li>" for it in items) + f"</{tag}>")
            cur["text"].append(plain(" ".join(items)))
            continue
        # Paragraph
        buf = []
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#{1,4} |```|>|\||- |\d+\. |<)", lines[i]):
            buf.append(lines[i].strip())
            i += 1
        p = inline(" ".join(buf))
        out.append(f"<p>{p}</p>")
        cur["text"].append(plain(p))
    flush_search()
    return "\n".join(out), heads, search


PAGE = """<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · Hue für HomeMatic</title>
<meta name="description" content="{description}">
<link rel="stylesheet" href="style.css">
<script>document.documentElement.dataset.js = "1";</script>
</head>
<body>
<a class="skip" href="#inhalt">Zum Inhalt</a>
<header class="top">
	<button class="menu" aria-label="Navigation" aria-expanded="false" aria-controls="nav">☰</button>
	<a class="brand" href="index.html"><span class="logo" aria-hidden="true"></span>Hue für HomeMatic <span class="muted">Dokumentation</span></a>
	<div class="search">
		<input id="search" type="search" placeholder="Suchen …" aria-label="Dokumentation durchsuchen" autocomplete="off">
		<div id="results" class="results" role="listbox" hidden></div>
	</div>
	<span class="version">Version {version}</span>
</header>
<div class="layout">
<nav id="nav" class="nav" aria-label="Seiten">
{nav}
</nav>
<main id="inhalt" class="content">
<p class="crumb">{section}</p>
{body}
<nav class="pager" aria-label="Weiter">{pager}</nav>
<footer class="foot">
	<p>Hue für HomeMatic {version} · GPL-3.0 · <a href="{repo}" rel="noopener" target="_blank">GitHub</a> · <a href="{repo}/blob/master/{source}" rel="noopener" target="_blank">Diese Seite bearbeiten</a></p>
	<p class="muted">Philips Hue ist eine Marke von Signify. Dieses Projekt steht in keiner Verbindung zu Signify oder eQ-3.</p>
</footer>
</main>
<aside class="toc" aria-label="Auf dieser Seite">{toc}</aside>
</div>
<script src="search-index.js"></script>
<script src="docs.js"></script>
</body>
</html>
"""


def build():
    pages = [parse_page(p) for p in sorted(SRC.glob("*.md"))]
    if not pages:
        raise DocError("no pages in docs/site")
    slugs = [p["slug"] for p in pages]
    if len(set(slugs)) != len(slugs):
        raise DocError("duplicate slug")
    if "index" not in slugs:
        raise DocError("a page with slug 'index' is required")
    targets = dict(INCLUDE_ALIASES)
    for p in pages:
        if p.get("include_path"):
            targets[p["include_path"].relative_to(ROOT).as_posix()] = p["slug"]
    for p in pages:
        if p.get("include_path"):
            p["body"] = p["body"].rstrip("\n") + "\n\n" + include_text(p, targets)
    version = (ROOT / "VERSION").read_text().strip()
    order = sorted(pages, key=lambda p: (SECTIONS.index(p["section"]), p["file"]))

    rendered, anchors, index = {}, {}, []
    for p in order:
        body, heads, search = render_body(p["body"], p["slug"])
        rendered[p["slug"]] = (body, heads)
        anchors[p["slug"]] = {h[1] for h in heads} | LAYOUT_IDS
        for sid, title, text in search:
            index.append({"p": p["slug"] + ".html" + (f"#{sid}" if sid else ""), "page": p["title"],
                          "t": title or p["title"], "x": text[:1200]})

    files = {}
    for n, p in enumerate(order):
        body, heads = rendered[p["slug"]]
        nav = []
        for sec in SECTIONS:
            nav.append(f'<p class="nav-head">{sec}</p><ul>')
            for q in order:
                if q["section"] != sec:
                    continue
                cur = ' aria-current="page"' if q is p else ""
                nav.append(f'<li><a href="{q["slug"]}.html"{cur}>{html.escape(q["title"])}</a></li>')
            nav.append("</ul>")
        toc = ""
        h2 = [h for h in heads if h[0] == 2]
        if len(h2) > 1:
            toc = '<p class="toc-head">Auf dieser Seite</p><ul>' + "".join(
                f'<li><a href="#{hid}">{html.escape(t)}</a></li>' for _, hid, t in h2) + "</ul>"
        pager = []
        if n > 0:
            q = order[n - 1]
            pager.append(f'<a class="prev" href="{q["slug"]}.html"><span>Zurück</span>{html.escape(q["title"])}</a>')
        if n + 1 < len(order):
            q = order[n + 1]
            pager.append(f'<a class="next" href="{q["slug"]}.html"><span>Weiter</span>{html.escape(q["title"])}</a>')
        files[p["slug"] + ".html"] = PAGE.format(
            title=html.escape(p["title"]), description=html.escape(p.get("description", "")), version=version,
            nav="\n".join(nav), section=html.escape(p["section"]), body=body, pager="".join(pager),
            toc=toc, repo=REPO, source=p["source"])

    # Every internal link must point to an existing page and anchor
    problems = []
    for name, content in files.items():
        for target in re.findall(r'href="([^"]+)"', content):
            if target.startswith(("http", "mailto:")) or target.endswith((".css", ".js")):
                continue
            page, _, anchor = target.partition("#")
            slug = (page or name)[:-5] if (page or name).endswith(".html") else None
            if slug not in anchors:
                problems.append(f"{name}: link to unknown page {target}")
            elif anchor and anchor not in anchors[slug]:
                problems.append(f"{name}: link to unknown anchor {target}")
    if problems:
        raise DocError("\n".join(problems))

    files["search-index.js"] = "window.DOCS_INDEX = " + json.dumps(index, ensure_ascii=False, separators=(",", ":")) + ";\n"
    for asset in ("style.css", "docs.js"):
        files[asset] = (SRC / "assets" / asset).read_text(encoding="utf-8")
    return files


def main():
    check = "--check" in sys.argv
    try:
        files = build()
    except DocError as e:
        print(f"docs: {e}", file=sys.stderr)
        return 1
    if check:
        existing = {p.name for p in OUT.glob("*")} if OUT.exists() else set()
        stale = [n for n, c in files.items() if not (OUT / n).exists() or (OUT / n).read_text(encoding="utf-8") != c]
        extra = sorted(existing - set(files))
        if stale or extra:
            print("docs out of date, run: python3 tools/make_docs.py", file=sys.stderr)
            for n in stale + extra:
                print(f"  {n}", file=sys.stderr)
            return 1
        print(f"docs up to date ({len(files)} files)")
        return 0
    OUT.mkdir(parents=True, exist_ok=True)
    for p in OUT.glob("*"):
        if p.name not in files:
            p.unlink()
    for n, c in files.items():
        (OUT / n).write_text(c, encoding="utf-8")
    print(f"built {len(files)} files in {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
