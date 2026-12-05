#!/usr/bin/env python3
"""Build the tbctwin.com SEO pages from _build/content/*.json.

Writes one folder per page (e.g. /ai-for-legal/index.html), the /industries/ and /regions/
hubs, assets/site.css, assets/favicon.svg, assets/tbctwin-logo.svg, sitemap.xml and llms.txt.
Run from the repository root:  python3 _build/build.py
"""
import datetime
import html
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "_build" / "content"
SITE = "https://tbctwin.com"
TODAY = datetime.date.today().isoformat()
EMAIL = "support@tbctwin.com"
E = html.escape

# ---------- logo (same glyphs as the home page) ----------
GL = {
    "T": (80, [("k", "M0 0H80V22H51V100H29V22H0Z")]),
    "B": (84, [("g", "M22 0H62L84 22V75H62V58H22V75H0V22Z M22 22V38H62V22Z"), ("k", "M0 78H84L62 100H0Z")]),
    "C": (78, [("k", "M18 0H78V22H26L22 26V74L26 78H78V100H18L0 82V18Z")]),
    "W": (118, [("k", "M0 0H22V78H48V30H70V78H96V0H118V100H0Z")]),
    "I": (22, [("g", "M0 0H22V100H0Z")]),
    "N": (82, [("k", "M0 0H24L60 62V0H82V100H58L22 38V100H0Z")]),
}


def glyph_runs():
    x, out = 0, []
    for word, gap in (("TBC", 40), ("TWIN", 0)):
        for ch in word:
            w, parts = GL[ch]
            out.append((x, parts))
            x += w + 12
        if gap:
            x += gap - 12
    return out, x - 12


def wordmark(tag=False, ink="currentColor", green="#22B455", cls="wm"):
    runs, W = glyph_runs()
    body = "".join(
        f'<path fill="{green if c == "g" else ink}" fill-rule="evenodd" transform="translate({x} 0)" d="{d}"/>'
        for x, parts in runs for c, d in parts)
    H = 152 if tag else 100
    t = (f'<text fill="{ink}" x="2" y="147" textLength="{W - 4}" lengthAdjust="spacing" font-family="Inter,Arial,sans-serif" '
         f'font-weight="600" font-size="20">AI CONSULTATION BOUTIQUE</text>') if tag else ""
    return f'<svg class="{cls}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">{body}{t}</svg>'


LOGOS = json.loads(re.search(r"=\s*(\{.*\});", (ROOT / "_build" / "logos.js").read_text(), re.S).group(1))


def logo(name, label):
    return f'<i class="lg {name}" role="img" aria-label="{E(label)}">' + LOGOS[name].replace("<svg ", '<svg aria-hidden="true" ', 1) + "</i>"


# ---------- brush art (static copy of the home page's strokes) ----------
ART_DEFS = (
    '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>'
    + "".join(
        f'<filter id="br{k}" filterUnits="userSpaceOnUse" x="-300" y="-300" width="1000" height="900" color-interpolation-filters="sRGB">'
        f'<feTurbulence type="fractalNoise" baseFrequency="0.003 0.11" numOctaves="3" seed="{sd}" result="n"/>'
        '<feColorMatrix in="n" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 2.1 -.45" result="m"/>'
        '<feComposite in="SourceGraphic" in2="m" operator="in" result="s"/>'
        f'<feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="2" seed="{sd + 5}" result="d"/>'
        '<feDisplacementMap in="s" in2="d" scale="14" xChannelSelector="R" yChannelSelector="G" result="x"/>'
        '<feGaussianBlur in="x" stdDeviation=".7"/></filter>'
        for k, sd in enumerate((3, 11, 27)))
    + '<filter id="wash" filterUnits="userSpaceOnUse" x="-300" y="-300" width="1000" height="900"><feGaussianBlur stdDeviation="22"/></filter>'
    + "".join(
        f'<radialGradient id="fg{k}" cx="{cx}" cy="{cy}" r="1"><stop offset="0" stop-color="#fff"/><stop offset=".45" stop-color="#fff" stop-opacity=".75"/>'
        f'<stop offset="1" stop-color="#000"/></radialGradient><mask id="fade{k}"><rect width="400" height="300" fill="url(#fg{k})"/></mask>'
        for k, (cx, cy) in enumerate(((1, 0), (1, 1), (1, .5), (0, 1))))
    + "</defs></svg>")
PAL = {"card": ["currentColor", "currentColor", "#0B2E5E"], "tile": ["#E7BE6A", "#22B455", "#6F9BE0"],
       "band": ["#E7BE6A", "#6F9BE0", "#22B455"]}


def art(kind, seed):
    r = random.Random(seed).random
    pal = PAL[kind]
    wy = 90 + r() * 140
    d = (f'<path filter="url(#wash)" d="M-60 {wy:.0f}C140 {wy - 60:.0f} 280 {wy + 60:.0f} 460 {wy - 20:.0f}" fill="none" '
         f'stroke="{pal[0]}" stroke-opacity=".45" stroke-width="170" stroke-linecap="round"/>')
    strokes = ""
    for j, (w, op) in enumerate(((96, .7), (44, .85), (10, .8))):
        y = 70 + r() * 170
        y1 = y + (r() - .5) * 140
        strokes += (f'<path d="M-80 {y:.0f}C120 {y + (r() - .5) * 180:.0f} 260 {y + (r() - .5) * 180:.0f} 480 {y1:.0f}" fill="none" '
                    f'stroke="{pal[j]}" stroke-opacity="{op}" stroke-width="{w * (.75 + r() * .5):.0f}" stroke-linecap="round"/>')
    return (f'<svg class="art" viewBox="0 0 400 300" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><g mask="url(#fade{seed % 4})">'
            f'{d}<g filter="url(#br{seed % 3})" transform="rotate({(r() - .5) * 56:.0f} 200 150)">{strokes}</g></g></svg>')


# ---------- content ----------
pages = []
for f in sorted(CONTENT.glob("*.json")):
    pages.extend(json.loads(f.read_text()))
BY = {p["slug"]: p for p in pages}
SERVICES = [p for p in pages if p["kind"] == "service"]
DOMAINS = [p for p in pages if p["kind"] == "domain"]
REGIONS = [p for p in pages if p["kind"] == "region"]
TONES = ["t-gold", "t-blue", "t-green", "t-orange"]

# which team the home form preselects when a visitor comes from an industry page
TEAM = {"ai-for-software": "Software", "ai-for-embedded-systems": "Embedded Systems", "ai-for-automotive": "Automotive",
        "ai-for-semiconductor": "Semiconductor", "ai-for-hardware": "Hardware", "ai-for-robotics": "Robotics & Physical AI",
        "ai-for-rnd": "R&D", "ai-for-product-design": "Product Design", "ai-for-quality": "Quality",
        "ai-for-project-management": "Project Management", "ai-for-construction": "Construction", "ai-for-fmcg": "FMCG",
        "ai-for-food-and-beverage": "F&B", "ai-for-legal": "Legal", "ai-for-consulting-firms": "Consultations",
        "ai-for-investment": "Investment", "ai-for-media": "Media", "ai-for-digital": "Digital", "ai-for-marketing": "Marketing",
        "ai-for-sales": "Sales", "ai-for-government": "Governmental"}

RESULTS = [("ROI", "5×", "return on what you invest", ""), ("Adoption", "90%+", "of people using AI every week", ""),
           ("Coverage", "80%+", "of each team’s work covered by AI", ""),
           ("Savings", "25 · 50 · 70<small>%</small>", "time saved, rising with every autonomy level", " mid"),
           ("Speed", "2–5×", "faster on core work", ""), ("Autonomy", "A1 → A5", "from AI that assists to AI that runs the routine", " mid")]

ORG_ID = SITE + "/#org"
ORG = {
    "@context": "https://schema.org", "@type": "Organization", "@id": ORG_ID, "name": "TBC Twin",
    "alternateName": "TBC Twin AI Consultation Boutique", "url": SITE + "/", "logo": SITE + "/assets/tbctwin-logo.png",
    "email": EMAIL, "slogan": "AI with certainty",
    "description": "TBC Twin is an AI consultation boutique for enterprise AI Transformation: Transform, Build, Comply and Deploy. "
                   "Claude Partner Network, AWS Partner and NVIDIA Partner.",
    "areaServed": ["United States", "Europe", "United Kingdom", "Saudi Arabia", "United Arab Emirates", "Qatar", "Kuwait", "Bahrain",
                   "Oman", "Egypt", "Singapore", "India", "Asia Pacific"],
    "knowsAbout": ["AI Transformation", "AI Center of Excellence", "Enterprise AI agents", "LLMOps", "Retrieval-augmented generation",
                   "ISO/IEC 42001", "AI governance", "Forward Deployed Engineers", "Claude", "Amazon Web Services", "NVIDIA"],
    "memberOf": [{"@type": "Organization", "name": n} for n in ("Claude Partner Network", "AWS Partner Network", "NVIDIA Partner Network")],
    "contactPoint": {"@type": "ContactPoint", "contactType": "sales", "email": EMAIL, "availableLanguage": ["English", "Arabic"]},
}


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def url(slug):
    return f"{SITE}/{slug}/"


# ---------- shared chrome ----------
HEAD_LINKS = """<link rel="icon" type="image/svg+xml" href="/assets/favicon.svg">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32.png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400&display=swap">
<link rel="stylesheet" href="/assets/site.css">"""


def util_strip():
    return ('<div class="util"><div class="wrap"><div class="plist"><span>Official partner</span>'
            + logo("claude", "Claude Partner Network") + logo("aws", "AWS Partner") + logo("nvidia", "NVIDIA Partner")
            + '</div><a href="/#contact">Request a call &rarr;</a></div></div>')


def header(active=""):
    def n(href, label, key):
        cur = ' aria-current="page"' if key == active else ""
        return f'<a class="n" href="{href}"{cur}>{label}</a>'
    return ('<header class="site"><div class="wrap">'
            f'<a class="brand" href="/" aria-label="TBC Twin home">{wordmark()}<small>AI with certainty</small></a>'
            '<nav aria-label="Main">' + n("/ai-transformation/", "Services", "services") + n("/industries/", "Industries", "industries")
            + n("/regions/", "Regions", "regions") + n("/faq/", "FAQ", "faq")
            + '<a class="btn sm" href="/#contact">Request a call</a></nav></div></header>')


def footer():
    svc = "".join(f'<li><a href="/{p["slug"]}/">{E(p["nav_label"])}</a></li>' for p in SERVICES)
    ind = "".join(f'<li><a href="/{p["slug"]}/">AI for {E(p["nav_label"])}</a></li>' for p in DOMAINS)
    reg = "".join(f'<li><a href="/{p["slug"]}/">{E(p["nav_label"])}</a></li>' for p in REGIONS)
    return ('<footer><div class="wrap"><div class="cols">'
            f'<div>{wordmark(tag=True, cls="wm")}<p class="fq">AI with certainty.</p>'
            f'<p class="fm"><a href="/#contact">Request a call</a><br>{EMAIL}</p></div>'
            f'<div><h4>Services</h4><ul>{svc}<li><a href="/faq/">FAQ</a></li></ul></div>'
            f'<div><h4>Industries</h4><ul class="two">{ind}</ul></div>'
            f'<div><h4>Regions</h4><ul>{reg}</ul></div>'
            '</div><div class="base"><span>© 2026 TBC Twin · AI Consultation Boutique · <a href="/sitemap/">Site map</a></span>'
            '<span>Claude Partner Network · AWS Partner · NVIDIA Partner</span></div></div></footer>')


def home_footer():
    """Home page footer: no links to the SEO pages (they are reached from search, not from the home page)."""
    return ('<footer><div class="wrap"><div class="cols home">'
            f'<div>{wordmark(tag=True, cls="wm")}<p class="fq">AI with certainty.</p></div>'
            '<div><h4>Services</h4><ul><li><a href="#services">Transform</a></li><li><a href="#services">Build</a></li>'
            '<li><a href="#services">Comply</a></li><li><a href="#services">Deploy</a></li></ul></div>'
            f'<div><h4>Contact</h4><ul><li><a href="#contact">Request a call</a></li><li>{EMAIL}</li></ul></div>'
            '</div><div class="base"><span>© 2026 TBC Twin · AI Consultation Boutique · <a href="/sitemap/">Site map</a></span>'
            '<span>Claude Partner Network · AWS Partner · NVIDIA Partner</span></div></div></footer>')


def partner_band():
    return ('<section class="partners" aria-label="Partners"><div class="wrap"><h2>Official partner of the platforms enterprise AI runs on.</h2>'
            '<div class="plogos">'
            f'<div class="pl">{logo("claude", "Claude")}<span>Claude Partner Network</span></div>'
            f'<div class="pl">{logo("aws", "AWS")}<span>AWS Partner</span></div>'
            f'<div class="pl">{logo("nvidia", "NVIDIA")}<span>NVIDIA Partner</span></div>'
            '</div></div></section>')


def results(note, seed):
    tiles = "".join(f'<article class="tile">{art("tile", seed + i)}<span class="k">{k}</span><b class="{c.strip()}">{v}</b><p>{t}</p></article>'
                    for i, (k, v, t, c) in enumerate(RESULTS))
    return (f'<section class="results"><div class="wrap"><div class="head"><h2>What AI Transformation with TBC Twin delivers.</h2>'
            f'<p class="lead">{E(note)}</p></div><div class="tiles">{tiles}</div></div></section>')


def cta(team=""):
    q = f"?team={E(team)}" if team else ""
    return ('<div class="statement" role="region" aria-label="Request a call">' + art("band", 7) +
            '<div class="wrap"><div class="rule" aria-hidden="true"></div>'
            '<p class="bq">TBC Twin. Your AI Transformation partner.</p>'
            '<p>Tell us where you are. We call you back within two working days with a clear first step.</p>'
            f'<div class="ctas"><a class="btn light" href="/{q}#contact">Request a call</a><span class="mail">{EMAIL}</span></div></div></div>')


def page_shell(title, desc, path, body, lds, active="", og_type="website"):
    canon = SITE + path
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="TBC Twin">
<meta property="og:url" content="{canon}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:image" content="{SITE}/assets/og-image.png">
<meta name="twitter:card" content="summary_large_image">
{HEAD_LINKS}
{''.join(ld(x) for x in lds)}
</head>
<body>
{ART_DEFS}
{util_strip()}
{header(active)}
<main id="top">
{body}
</main>
{footer()}
</body>
</html>
"""


def crumbs(items):
    vis = " <span aria-hidden=\"true\">/</span> ".join(
        f'<a href="{h}">{E(n)}</a>' if h else f'<span aria-current="page">{E(n)}</span>' for n, h in items)
    data = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + (h or "")} for i, (n, h) in enumerate(items) if h or i == len(items) - 1]}
    return f'<nav class="crumbs" aria-label="Breadcrumb">{vis}</nav>', data


def faq_block(faq, h2="Questions buyers ask us"):
    items = "".join(f'<details><summary>{E(x["q"])}</summary><p>{E(x["a"])}</p></details>' for x in faq)
    return f'<section class="faq"><div class="wrap narrow"><h2>{E(h2)}</h2><div class="qs">{items}</div></div></section>'


def faq_ld(faq):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": x["q"], "acceptedAnswer": {"@type": "Answer", "text": x["a"]}} for x in faq]}


def related_block(slugs):
    cards = "".join(f'<a class="rel" href="/{s}/"><span>{E(BY[s]["kicker"])}</span><b>{E(BY[s]["h1"])}</b></a>'
                    for s in slugs if s in BY)
    return f'<section class="related"><div class="wrap"><h2>Keep exploring</h2><div class="rels">{cards}</div></div></section>' if cards else ""


def render(p, seed):
    slug, kind = p["slug"], p["kind"]
    path = f"/{slug}/"
    if kind == "faq":
        trail = [("Home", "/"), ("FAQ", None)]
    elif kind == "domain":
        trail = [("Home", "/"), ("Industries", "/industries/"), (p["nav_label"], None)]
    elif kind == "region":
        trail = [("Home", "/"), ("Regions", "/regions/"), (p["nav_label"], None)]
    else:
        trail = [("Home", "/"), ("Services", "/ai-transformation/"), (p["nav_label"], None)] if slug != "ai-transformation" else [("Home", "/"), ("AI Transformation", None)]
    cr_html, cr_ld = crumbs(trail)
    team = TEAM.get(slug, "")
    q = f"?team={E(team)}" if team else ""
    hero = (f'<section class="phero"><div class="wrap">{cr_html}<p class="kicker">{E(p["kicker"])}</p><h1>{E(p["h1"])}</h1>'
            f'<p class="plead">{E(p["lead"])}</p><div class="ctas"><a class="btn" href="/{q}#contact">Request a call</a>'
            '<a class="btn ghost" href="/#services">Our services</a></div></div></section>')
    body = [hero]
    if p.get("usecases"):
        cards = "".join(
            f'<article class="uc {TONES[i % 4]}">{art("card", seed * 31 + i)}<h3>{E(u["title"])}</h3><p>{E(u["text"])}</p></article>'
            for i, u in enumerate(p["usecases"]))
        body.append(f'<section class="ucs"><div class="wrap"><h2>{E(p["usecases_h2"])}</h2><div class="ucg">{cards}</div></div></section>')
    for i, s in enumerate(p.get("sections") or []):
        paras = "".join(f"<p>{E(x)}</p>" for x in s.get("paras", []))
        bl = "".join(f"<li>{E(b)}</li>" for b in s.get("bullets") or [])
        body.append(f'<section class="txt{" alt" if i % 2 else ""}"><div class="wrap tcols"><h2>{E(s["h2"])}</h2><div class="tb">{paras}'
                    + (f"<ul>{bl}</ul>" if bl else "") + "</div></div></section>")
    if kind != "faq":
        body.append(results(p.get("results_note") or "Typical results across our clients.", seed * 7))
        body.append(partner_band())
    if p.get("faq"):
        body.append(faq_block(p["faq"], "Frequently asked questions" if kind == "faq" else "Questions buyers ask us"))
    body.append(related_block(p.get("related") or []))
    body.append(cta(team))
    lds = [cr_ld]
    if kind in ("service", "domain", "region"):
        svc = {"@context": "https://schema.org", "@type": "Service", "name": p["h1"], "serviceType": p.get("primary_keyword", p["h1"]),
               "description": p["description"], "url": url(slug), "provider": {"@type": "Organization", "@id": ORG_ID, "name": "TBC Twin", "url": SITE + "/"},
               "areaServed": p.get("area_served") or ORG["areaServed"]}
        lds.append(svc)
    if p.get("faq"):
        lds.append(faq_ld(p["faq"]))
    active = {"domain": "industries", "region": "regions", "faq": "faq"}.get(kind, "services")
    return page_shell(p["title"], p["description"], path, "\n".join(body), lds, active)


def hub(kind, slug, title, desc, h1, lead, items):
    cr_html, cr_ld = crumbs([("Home", "/"), (h1.split(".")[0] if kind == "industries" else "Regions", None)])
    cards = "".join(
        f'<a class="hubc {TONES[i % 4]}" href="/{p["slug"]}/">{art("card", 500 + i)}<span>{E(p["kicker"])}</span><b>{E(p["h1"])}</b>'
        f'<p>{E(p["lead"][:150].rsplit(" ", 1)[0])}…</p><em>Read more &rarr;</em></a>' for i, p in enumerate(items))
    body = (f'<section class="phero"><div class="wrap">{cr_html}<p class="kicker">AI Transformation</p><h1>{E(h1)}</h1><p class="plead">{E(lead)}</p></div></section>'
            f'<section class="ucs"><div class="wrap"><div class="hubg">{cards}</div></div></section>'
            + results("The same results, team after team, country after country.", 900) + partner_band() + cta())
    lst = {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "url": url(p["slug"]), "name": p["h1"]} for i, p in enumerate(items)]}
    return page_shell(title, desc, f"/{slug}/", body, [cr_ld, lst], kind)


def sitemap_page():
    cr_html, cr_ld = crumbs([("Home", "/"), ("Site map", None)])

    def group(h, items):
        li = "".join(f'<li><a href="/{p["slug"]}/">{E(p["h1"])}</a></li>' for p in items)
        return f'<div class="smg"><h2>{h}</h2><ul>{li}</ul></div>'
    body = (f'<section class="phero"><div class="wrap">{cr_html}<p class="kicker">TBC Twin</p><h1>Site map</h1>'
            '<p class="plead">Every page on tbctwin.com: our AI Transformation services, the industries and teams we work with, '
            'and the regions we serve.</p></div></section>'
            '<section><div class="wrap smap">'
            + group("AI Transformation services", SERVICES + [BY["faq"]])
            + group("AI Transformation by industry", DOMAINS)
            + group("AI Transformation by region", REGIONS)
            + '<div class="smg"><h2>More</h2><ul><li><a href="/">Home</a></li><li><a href="/industries/">All industries</a></li>'
              '<li><a href="/regions/">All regions</a></li><li><a href="/#contact">Request a call</a></li></ul></div>'
            + "</div></section>" + cta())
    return page_shell("Site Map | TBC Twin", "Every page on tbctwin.com: AI Transformation services, 21 industries and teams, and the regions TBC Twin serves worldwide.",
                      "/sitemap/", body, [cr_ld])


def write(rel, text):
    out = ROOT / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)


def patch_home():
    """Refresh the shared parts of the hand-made home page: structured data, footer and footer styles."""
    home = ROOT / "index.html"
    s = home.read_text()
    site = {"@context": "https://schema.org", "@type": "WebSite", "@id": SITE + "/#site", "name": "TBC Twin", "url": SITE + "/",
            "publisher": {"@id": ORG_ID}}
    css = (ROOT / "_build" / "site.css").read_text()
    fcss = css[css.index("/* footer */") + len("/* footer */"):css.index("@media(prefers-reduced-motion")].strip()
    for start, end, new in (("<!--LD-->", "<!--/LD-->", ld(ORG) + ld(site)), ("<!--FOOTER-->", "<!--/FOOTER-->", home_footer()),
                            ("/*FCSS*/", "/*/FCSS*/", fcss)):
        i, j = s.index(start) + len(start), s.index(end)
        s = s[:i] + new + s[j:]
    home.write_text(s)


def main():
    patch_home()
    for i, p in enumerate(pages):
        write(f'{p["slug"]}/index.html', render(p, i + 1))
    write("industries/index.html", hub(
        "industries", "industries", "AI Transformation by Industry and Team | TBC Twin",
        "AI Transformation for 21 industries and teams: software, automotive, semiconductor, construction, legal, FMCG, government and more.",
        "AI Transformation for every industry and team.",
        "We put AI to work inside the teams that run your business, from chip design and construction sites to legal, sales and government services. Pick your team and see what AI Transformation looks like there.",
        DOMAINS))
    write("regions/index.html", hub(
        "regions", "regions", "AI Transformation Consulting Worldwide | TBC Twin",
        "TBC Twin runs AI Transformation for enterprises in the United States, Europe, the Gulf, Egypt and Asia Pacific, remotely and with engineers on site.",
        "AI Transformation, wherever your teams are.",
        "TBC Twin serves enterprises across the United States, Europe, the Gulf, Egypt and Asia Pacific. Our Forward Deployed Engineers work inside your teams, and our method travels: same certainty, local rules.",
        REGIONS))
    write("sitemap/index.html", sitemap_page())
    # site css, favicon, logo
    (ROOT / "assets" / "site.css").write_text((ROOT / "_build" / "site.css").read_text())
    write("assets/tbctwin-logo.svg", wordmark(tag=True, ink="#0B2E5E", cls="wm").replace('class="wm" ', ""))
    write("assets/favicon.svg", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128"><rect width="128" height="128" rx="24" fill="#fff"/>'
          f'<g transform="translate(22 14) scale(1)"><path fill="#22B455" fill-rule="evenodd" d="{GL["B"][1][0][1]}"/><path fill="#0B2E5E" d="{GL["B"][1][1][1]}"/></g></svg>')
    # sitemap and llms.txt
    urls = ["/", "/industries/", "/regions/", "/sitemap/"] + [f'/{p["slug"]}/' for p in pages]
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{TODAY}</lastmod></url>\n" for u in urls) + "</urlset>\n")
    lines = ["# TBC Twin", "",
             "> TBC Twin is an AI consultation boutique for enterprise AI Transformation. Four services: Transform (AI Center of Excellence, adoption, capability building, ROI engine), Build (enterprise AI agents, LLMOps, RAG, automation, cloud or on-premise), Comply (ISO/IEC 42001 readiness, AI governance, portfolio management) and Deploy (Forward Deployed Engineers, AI Solution Architects, outcome-priced packages). Claude Partner Network, AWS Partner and NVIDIA Partner. Serves enterprises in the United States, Europe, the Gulf, Egypt and Asia Pacific. Contact: support@tbctwin.com.",
             "", "Track record: 16 mega clients, 80,000 employees working with our AI, 300+ AI use cases delivered. Typical results: ROI 5x, 90%+ weekly adoption, 80%+ work coverage, 25/50/70% time saved by autonomy level, 2-5x speed, autonomy levels A1 to A5.",
             "", "## Services"] + [f'- [{p["h1"]}]({url(p["slug"])}): {p["description"]}' for p in SERVICES] + \
            ["", "## Industries"] + [f'- [{p["h1"]}]({url(p["slug"])}): {p["description"]}' for p in DOMAINS] + \
            ["", "## Regions"] + [f'- [{p["h1"]}]({url(p["slug"])}): {p["description"]}' for p in REGIONS] + \
            ["", "## More", f"- [FAQ]({url('faq')})", f"- [Request a call]({SITE}/#contact)", ""]
    write("llms.txt", "\n".join(lines))
    print(f"built {len(pages)} pages + 2 hubs; {len(urls)} urls in sitemap")


if __name__ == "__main__":
    main()
