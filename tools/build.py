"""Build the static site.

Pages:  _src/pages/<name>.html  -> <name>.html   (first line: <!-- title: ... | description: ... -->)
Blog:   _src/blog/<slug>.md      -> blog/<slug>.html, plus blog/index.html
Also writes sitemap.xml. Run: python tools/build.py   (needs: pip install markdown)
"""
import datetime, html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://digitalkingtx-art.github.io/"

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="{ogtype}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Cpath d='M4 24 L6 10 L12 16 L16 6 L20 16 L26 10 L28 24 Z' fill='%23e0115f'/%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Red+Hat+Display:wght@500;700;800&family=Red+Hat+Text:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{rel}assets/style.css">
{extra}
</head>
<body>
<header class="nav" id="top"></header>
<main>
{body}
</main>
<footer id="bottom"></footer>
<script src="{rel}assets/site.js"></script>
{scripts}
</body>
</html>
"""


# Organization data for search engines and AI answer engines (homepage only).
ORG_LD = '<script type="application/ld+json">' + json.dumps({
    "@context": "https://schema.org", "@type": "Organization", "name": "Digital King", "url": BASE,
    "description": "AI guides, prompt packs and templates for nurses, teachers, real estate agents and bookkeepers.",
    "sameAs": ["https://www.youtube.com/@DigitalKing-e3v", "https://www.tiktok.com/@digitalkingtx",
               "https://www.instagram.com/digitalkingtx/", "https://www.pinterest.com/digitalkingtx/",
               "https://www.facebook.com/profile.php?id=61596978544523",
               "https://ry0stp-n4.myshopify.com"]}) + "</script>"


def page(out, title, desc, body, rel="", ogtype="website", extra="", scripts=""):
    url = BASE + str(out.relative_to(ROOT)).replace("index.html", "")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(HEAD.format(title=html.escape(title), desc=html.escape(desc), url=url, ogtype=ogtype,
                               rel=rel, body=body.strip(), extra=extra, scripts=scripts), encoding="utf-8")
    return url


def meta(text):
    m = re.match(r"<!--\s*(.*?)\s*-->\s*", text, re.S)
    fields = dict(p.split(":", 1) for p in re.split(r"\s\|\s*(?=[a-z]+:)", m.group(1))) if m else {}
    fields = {k.strip(): v.strip() for k, v in fields.items()}
    return fields, text[m.end():] if m else text


def front(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    fm = dict(l.split(":", 1) for l in m.group(1).splitlines() if ":" in l) if m else {}
    return {k.strip(): v.strip().strip('"') for k, v in fm.items()}, text[m.end():] if m else text


def main():
    import markdown
    urls = []
    for src in sorted((ROOT / "_src/pages").glob("*.html")):
        f, body = meta(src.read_text(encoding="utf-8"))
        scripts = f.get("scripts", "")
        extra = ORG_LD if src.name == "index.html" else ""
        urls.append(page(ROOT / src.name, f.get("title", "Digital King"), f.get("description", ""), body, scripts=scripts,
                         extra=extra, rel="/" if src.name == "404.html" else ""))
    posts = []
    for src in sorted((ROOT / "_src/blog").glob("*.md")):
        fm, md = front(src.read_text(encoding="utf-8"))
        if fm.get("status", "published") != "published":
            continue
        slug = src.stem
        body_html = markdown.markdown(md, extensions=["tables"])
        date = fm.get("date", str(datetime.date.today()))
        ld = json.dumps({"@context": "https://schema.org", "@type": "BlogPosting", "headline": fm["title"],
                         "datePublished": date, "author": {"@type": "Organization", "name": "Digital King"},
                         "description": fm.get("description", "")})
        body = f"""<article class="band"><div class="wrap prose">
<p class="small"><a href="index.html">Blog</a> · {html.escape(date)}</p>
<h1>{html.escape(fm['title'])}</h1>
{body_html}
<div class="kit" style="margin-top:36px"><h3 style="color:#fff">Get the free AI Starter Kit</h3>
<p style="color:#dfe5f5">50 copy-paste prompts and 25 free AI tools, sent to your inbox.</p>
<a class="btn" href="../free-kit.html">Get the free kit</a></div>
</div></article>"""
        urls.append(page(ROOT / "blog" / f"{slug}.html", fm["title"] + " | Digital King", fm.get("description", ""), body,
                         rel="../", ogtype="article", extra=f'<script type="application/ld+json">{ld}</script>'))
        posts.append((date, slug, fm))
    posts.sort(reverse=True)
    items = "".join(f'<article class="card"><div class="body"><span class="cat">{html.escape(d)}</span><h3><a href="{s}.html">{html.escape(fm["title"])}</a></h3><p>{html.escape(fm.get("description", ""))}</p></div></article>' for d, s, fm in posts)
    body = f"""<section class="hero band"><div class="wrap"><h1>The Digital King blog</h1><p>Plain-English guides to AI tools, prompts and workflows that save you time.</p></div></section>
<section class="band"><div class="wrap grid3">{items or '<p>First articles coming soon.</p>'}</div></section>"""
    urls.append(page(ROOT / "blog/index.html", "Blog | Digital King", "Guides to AI tools, prompts and workflows.", body, rel="../"))
    today = datetime.date.today().isoformat()
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                      + "".join(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls if not u.endswith("404.html"))
                                      + "</urlset>\n", encoding="utf-8")
    print(f"Built {len(urls)} pages, {len(posts)} blog posts")


if __name__ == "__main__":
    main()
