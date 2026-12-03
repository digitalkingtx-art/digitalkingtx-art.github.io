# Digital King website

Static site on GitHub Pages: https://digitalkingtx-art.github.io/

- **Edit pages** in `_src/pages/` and blog posts in `_src/blog/`, then run `python tools/build.py` (needs `pip install markdown`). The built `.html` files at the root and in `blog/` are what GitHub Pages serves; commit both.
- **Products** live in `products.json`. Only `status: "live"` items show. The first store link in `payhip`, `shopify`, `gumroad`, `etsy`, `amazon` order becomes the Buy button.
- **Email signups** go to the Klaviyo list "AI Starter Kit (free guide)" through Klaviyo's public client API (settings at the top of `assets/site.js`).
- **Daily blog**: `.github/workflows/daily-blog.yml` drafts one post a day from `_src/blog/topics.txt` and opens a pull request. Merge it to publish.
- The privacy page keeps the YouTube uploader section that Google's OAuth verification needs.
