"""Draft one SEO blog post with the Claude API and save it to _src/blog/.

Picks the first unused line from _src/blog/topics.txt (marks it [done]); if the list is empty,
asks Claude to choose a topic that links to a product in products.json.
Env: ANTHROPIC_API_KEY, optional DK_MODEL.
"""
import datetime, json, os, pathlib, re
import anthropic

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODEL = os.getenv("DK_MODEL", "claude-sonnet-5-5")
PROMPT = (ROOT / "tools/prompts/seo-blog-post.md").read_text(encoding="utf-8")


def next_topic():
    f = ROOT / "_src/blog/topics.txt"
    lines = f.read_text(encoding="utf-8").splitlines() if f.exists() else []
    for i, l in enumerate(lines):
        if l.strip() and not l.startswith(("#", "[done]")):
            lines[i] = "[done] " + l
            f.write_text("\n".join(lines) + "\n", encoding="utf-8")
            return l.strip()
    return ""


def main():
    products = [f'- {p["title"]} ({p["category"]}, ${p["price"]}): {p["description"]}'
                for p in json.loads((ROOT / "products.json").read_text())["products"] if p["status"] == "live"]
    existing = [p.stem for p in (ROOT / "_src/blog").glob("*.md")]
    topic = next_topic() or "Choose the best topic yourself (see instructions)."
    msg = PROMPT.replace("{{TOPIC}}", topic).replace("{{PRODUCTS}}", "\n".join(products)) \
                .replace("{{EXISTING}}", "\n".join(existing) or "(none yet)").replace("{{DATE}}", str(datetime.date.today()))
    client = anthropic.Anthropic()
    r = client.messages.create(model=MODEL, max_tokens=6000, messages=[{"role": "user", "content": msg}])
    text = "".join(b.text for b in r.content if b.type == "text").strip()
    text = re.sub(r"^```(?:markdown)?\n|\n```$", "", text)
    m = re.search(r"^title:\s*(.+)$", text, re.M)
    if not text.startswith("---") or not m:
        raise SystemExit("Model did not return front matter:\n" + text[:500])
    slug = re.sub(r"[^a-z0-9]+", "-", m.group(1).lower()).strip("-")[:70]
    out = ROOT / "_src/blog" / f"{datetime.date.today()}-{slug}.md"
    out.write_text(text + "\n", encoding="utf-8")
    print(out.name)


if __name__ == "__main__":
    main()
