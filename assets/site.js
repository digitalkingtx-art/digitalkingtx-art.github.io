// Shared header, footer, product catalog and email signup for the Digital King site.
const SITE = {
  name: "Digital King",
  youtube: "https://www.youtube.com/@DigitalKing-e3v",
  shop: "https://ry0stp-n4.myshopify.com",
  // Add profile links here as they are confirmed; empty ones are hidden.
  social: { YouTube: "https://www.youtube.com/@DigitalKing-e3v", TikTok: "https://www.tiktok.com/@digitalkingtx", Instagram: "https://www.instagram.com/digitalkingtx/", Facebook: "https://www.facebook.com/profile.php?id=61596978544523", Pinterest: "https://www.pinterest.com/digitalkingtx/" },
  // Klaviyo public (client-side) key and the "AI Starter Kit (free guide)" list.
  klaviyo: { company: "V6bNDg", list: "WTDQcG" },
};
const ROOT = document.currentScript.src.replace(/assets\/site\.js.*$/, "");
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const crown = '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M4 24 L6 10 L12 16 L16 6 L20 16 L26 10 L28 24 Z" fill="#e0115f"/><rect x="4" y="25" width="24" height="3" rx="1" fill="#fff"/></svg>';

function chrome() {
  const path = location.pathname.replace(/\/$/, "/index.html");
  const isHere = h => h === "index.html" ? path.endsWith("/index.html") && !path.includes("/blog/") : path.endsWith("/" + h);
  const links = [["index.html", "Home"], ["shop.html", "Shop"], ["free-kit.html", "Free AI Kit"], ["videos.html", "Videos"], ["blog/index.html", "Blog"], ["about.html", "About"]];
  const head = document.getElementById("top");
  if (head) head.innerHTML = `<div class="wrap"><a class="logo" href="${ROOT}index.html">${crown}Digital King</a><nav>${links.map(([h, t]) => `<a href="${ROOT}${h}"${isHere(h) ? ' aria-current="page"' : ""}>${t}</a>`).join("")}</nav></div>`;
  const foot = document.getElementById("bottom");
  if (foot) {
    const soc = Object.entries(SITE.social).filter(([, u]) => u).map(([n, u]) => `<a href="${esc(u)}" rel="noopener">${esc(n)}</a>`).join("<br>");
    foot.innerHTML = `<div class="wrap">
      <div><a class="logo" href="${ROOT}index.html">${crown}Digital King</a><p style="margin-top:10px">AI tools, prompts and guides that save you hours.</p></div>
      <div><b>Shop</b><br><a href="${ROOT}shop.html">All products</a><br><a href="${ROOT}free-kit.html">Free AI Starter Kit</a><br><a href="${SITE.shop}" rel="noopener">Shopify store</a></div>
      <div><b>Follow</b><br>${soc}</div>
      <div><b>Legal</b><br><a href="${ROOT}privacy.html">Privacy policy</a><br><a href="${ROOT}terms.html">Terms and refunds</a><br><a href="${ROOT}terms.html#affiliate">Affiliate disclosure</a></div>
    </div><div class="wrap small" style="color:#a7b1cc;padding-bottom:24px">© ${new Date().getFullYear()} Digital King. Some links are affiliate links; we may earn a commission at no cost to you.</div>`;
  }
}

function buyLink(p) {
  const order = ["payhip", "shopify", "gumroad", "etsy", "amazon"];
  for (const k of order) if (p.links && p.links[k]) return [k, p.links[k]];
  return [null, null];
}
function card(p) {
  const [, url] = buyLink(p);
  const price = p.price > 0 ? "$" + Number(p.price).toFixed(2) : "Free";
  return `<article class="card"><div class="img"><img src="${esc(p.image)}" alt="${esc(p.title)} cover" loading="lazy" width="600" height="600"></div>
  <div class="body"><span class="cat">${esc(p.category)}</span><h3>${esc(p.title)}</h3><p>${esc(p.description)}</p>
  <div class="foot"><span class="price">${price}</span>${url ? `<a class="btn" href="${esc(url)}" rel="noopener">${p.price > 0 ? "Buy now" : "Get it"}</a>` : `<span class="small">Coming soon</span>`}</div></div></article>`;
}
async function catalog(el, { featuredOnly = false, limit = 0, filters = null } = {}) {
  try {
    const r = await fetch(ROOT + "products.json", { cache: "no-cache" });
    let items = (await r.json()).products.filter(p => p.status === "live");
    if (featuredOnly) items = items.filter(p => p.featured);
    if (limit) items = items.slice(0, limit);
    const render = cat => { el.innerHTML = items.filter(p => !cat || p.category === cat).map(card).join(""); };
    if (filters) {
      const cats = [...new Set(items.map(p => p.category))];
      filters.innerHTML = ["All", ...cats].map((c, i) => `<button type="button" aria-pressed="${i === 0}" data-c="${i ? esc(c) : ""}">${esc(c)}</button>`).join("");
      filters.addEventListener("click", e => {
        const b = e.target.closest("button"); if (!b) return;
        filters.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", x === b));
        render(b.dataset.c);
      });
    }
    render("");
  } catch (e) { el.innerHTML = '<p>Products could not load. Visit the <a href="' + SITE.shop + '">Shopify store</a>.</p>'; }
}

function signup(form) {
  const msg = form.querySelector(".msg");
  form.addEventListener("submit", async e => {
    e.preventDefault();
    const email = form.querySelector("input[type=email]").value.trim();
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) { msg.textContent = "Please enter a valid email address."; return; }
    msg.textContent = "Sending...";
    const body = { data: { type: "subscription", attributes: { custom_source: "Website: " + (form.dataset.source || "AI Starter Kit"), profile: { data: { type: "profile", attributes: { email } } } }, relationships: { list: { data: { type: "list", id: SITE.klaviyo.list } } } } };
    try {
      const r = await fetch(`https://a.klaviyo.com/client/subscriptions?company_id=${SITE.klaviyo.company}`, { method: "POST", headers: { "Content-Type": "application/vnd.api+json", revision: "2024-10-15" }, body: JSON.stringify(body) });
      if (!r.ok && r.status !== 202) throw new Error(r.status);
      location.href = ROOT + "kit.html?welcome=1";
    } catch (err) { msg.textContent = "Something went wrong. Please try again in a minute."; }
  });
}

chrome();
document.querySelectorAll("form.signup-form").forEach(signup);
