#!/usr/bin/env python3
"""Build the static RedotPay referral site into ./dist.

Stdlib only (Pillow is optional, for share images). Country restriction lists come live from
RedotPay's help center on every build (data/facts.json is the fallback). Everything else is
written from RedotPay's help center articles; facts.py reports when one of them changes.
"""
import datetime as dt
import hashlib
import html
import json
import os
import re
import shutil
import sys

import countries as C
import facts as F

ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, "dist")
FACTS = os.path.join(ROOT, "data", "facts.json")
LASTMOD = os.path.join(ROOT, "data", "lastmod.json")
CHANGED = os.path.join(ROOT, "facts-changed.txt")   # read by the workflow, not committed

DOMAIN = os.environ.get("SITE_DOMAIN", "redotpayreferral.com")
BASE = f"https://{DOMAIN}"
CODE = "j0h7f"
LINK = "https://url.hk/i/en/j0h7f"
SITE_NAME = "RedotPay Referral Code"
INDEXNOW_KEY = "3f7c2a9e5b1d4c8e9a06b2d7f4e1c385"

e = html.escape


def src(key, label="RedotPay help center"):
    return f'<a href="{e(F.url(key))}" rel="noopener">{e(label)}</a>'


# ---------------------------------------------------------------- layout

CSS = """
:root{--bg:#0a0c14;--panel:#11141f;--panel2:#171b29;--line:#252a3b;--text:#e7e9f1;--muted:#9aa0b4;
--accent:#2f6bff;--accent2:#7aa2ff;--ok:#3ecf8e;--warn:#f0b429;--bad:#f46060;--radius:12px}
@media (prefers-color-scheme: light){:root:not([data-theme="dark"]){--bg:#f6f7fb;--panel:#fff;--panel2:#eef0f7;
--line:#dcdfea;--text:#131622;--muted:#565d72;--accent:#1f55e0;--accent2:#1f55e0;--ok:#0f8a57;--warn:#a26600;--bad:#c62828}}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-padding-top:16px}
body{margin:0;background:var(--bg);color:var(--text);font:16px/1.65 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
a{color:var(--accent2)}
.wrap{max-width:960px;margin:0 auto;padding:0 16px}
header.top{border-bottom:1px solid var(--line)}
header.top .wrap{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:4px 16px;min-height:56px;padding-top:8px;padding-bottom:8px}
.brand{font-weight:700;color:var(--text);text-decoration:none;display:flex;align-items:center;gap:8px}
.brand svg{width:24px;height:24px;flex:none}
.brand span{color:var(--accent2)}
nav{display:flex;gap:4px 16px;flex-wrap:wrap}
nav a{color:var(--muted);text-decoration:none;font-size:15px}
nav a:hover,nav a[aria-current]{color:var(--text)}
h1{font-size:clamp(28px,5vw,42px);line-height:1.15;margin:40px 0 12px;letter-spacing:-.02em}
h2{font-size:24px;line-height:1.25;margin:48px 0 12px;letter-spacing:-.01em}
h3{font-size:18px;margin:24px 0 6px}
.lead{color:var(--muted);font-size:18px;max-width:700px}
.codebox{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);padding:20px;margin:24px 0;
display:flex;flex-wrap:wrap;align-items:center;gap:12px}
.codebox .label{width:100%;color:var(--muted);font-size:14px}
.code{font:700 clamp(24px,5vw,32px)/1.2 ui-monospace,SFMono-Regular,Menlo,monospace;letter-spacing:.06em;
background:var(--panel2);border:1px dashed var(--accent2);border-radius:8px;padding:8px 18px;user-select:all}
.btn{display:inline-block;border:0;border-radius:8px;padding:12px 18px;font:600 15px system-ui,sans-serif;cursor:pointer;
text-decoration:none;background:var(--accent);color:#fff}
.btn.ghost{background:transparent;color:var(--text);border:1px solid var(--line)}
.btn:hover{filter:brightness(1.1)}
.small{font-size:13px;color:var(--muted)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,160px),1fr));gap:12px;margin:16px 0}
.card{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);padding:16px}
.card b{display:block;font-size:22px;line-height:1.3}
.card span{color:var(--muted);font-size:14px}
a.card{text-decoration:none;color:inherit}
a.card:hover{border-color:var(--accent2)}
ol.steps{padding-left:22px}
ol.steps li{margin:8px 0}
.tablewrap{overflow-x:auto;border:1px solid var(--line);border-radius:var(--radius);margin:12px 0}
table{border-collapse:collapse;width:100%;font-size:15px;background:var(--panel)}
th,td{text-align:left;padding:10px 12px;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--muted);font-weight:600;font-size:13px;background:var(--panel2)}
tr:last-child td{border-bottom:0}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
tr.sec td{background:var(--panel2);font-weight:700}
.yes{color:var(--ok);font-weight:600}
.no{color:var(--bad);font-weight:600}
.badge{display:inline-block;font-weight:700;border-radius:99px;padding:4px 14px;border:1px solid currentColor;margin:4px 0 8px}
.badge.ok{color:var(--ok)}.badge.warn{color:var(--warn)}.badge.bad{color:var(--bad)}
.note{border-left:3px solid var(--warn);padding:10px 14px;background:var(--panel);border-radius:0 8px 8px 0;font-size:15px;color:var(--muted)}
.note b{color:var(--text)}
details{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);padding:12px 16px;margin:8px 0}
summary{cursor:pointer;font-weight:600}
details p{margin:8px 0 2px}
.checker{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);padding:16px 20px;margin:16px 0}
.checker label{display:block;font-weight:600;margin-bottom:8px}
.checker input{width:100%;max-width:420px;font:16px system-ui,sans-serif;padding:10px 12px;border-radius:8px;border:1px solid var(--line);
background:var(--panel2);color:var(--text)}
.checker input:focus{outline:2px solid var(--accent2);outline-offset:1px}
.checker output{display:block;margin-top:12px;min-height:1.6em}
.cols{columns:3 180px;column-gap:24px;padding-left:0;list-style:none}
.cols li{break-inside:avoid;padding:2px 0}
.dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:8px;vertical-align:1px}
.dot.ok{background:var(--ok)}.dot.warn{background:var(--warn)}.dot.bad{background:var(--bad)}
.toc{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0;padding:0;list-style:none}
.toc a{display:inline-block;border:1px solid var(--line);border-radius:99px;padding:4px 12px;font-size:14px;text-decoration:none;color:var(--muted)}
.toc a:hover{color:var(--text)}
footer{border-top:1px solid var(--line);margin-top:64px;padding:24px 0 40px;color:var(--muted);font-size:13px}
footer nav{margin-bottom:12px}
.crumbs{font-size:14px;color:var(--muted);margin-top:24px}
.crumbs a{color:var(--muted)}
@media (max-width:640px){th,td{padding:9px 8px}.hide-sm{display:none}}
"""

COPY_JS = """
<script>
document.querySelectorAll('[data-copy]').forEach(function(b){b.addEventListener('click',function(){
var t=b.getAttribute('data-copy'),o=b.textContent,done=function(){b.textContent='Copied!';setTimeout(function(){b.textContent=o},1500)};
if(navigator.clipboard){navigator.clipboard.writeText(t).then(done,function(){})}else{var r=document.createRange();
r.selectNodeContents(b.parentNode.querySelector('.code'));var s=getSelection();s.removeAllRanges();s.addRange(r);document.execCommand('copy');done()}
})});
</script>
"""

ICON = ('<svg viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="14" fill="#2f6bff"/>'
        '<rect x="12" y="19" width="40" height="26" rx="5" fill="none" stroke="#fff" stroke-width="4.5"/>'
        '<rect x="12" y="26" width="40" height="5" fill="#fff"/><rect x="18" y="36" width="12" height="4" rx="2" fill="#fff"/></svg>')
FAVICON = '<svg xmlns="http://www.w3.org/2000/svg"' + ICON[4:].replace(' aria-hidden="true"', '')

NAV = [("/fees", "Fees"), ("/sign-up", "Sign up"), ("/virtual-vs-physical-card", "Cards"), ("/countries", "Countries"),
       ("/referral-program", "Referral program")]

STATE = {"images": False, "checked": "", "checked_iso": "", "today": "", "lastmod": {}, "seen": {}}


def canonical(path):
    return BASE + ("/" if path == "index.html" else "/" + path.replace(".html", ""))


def breadcrumbs(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u}
                                for i, (n, u) in enumerate(items)]}


def lastmod_for(path, body):
    """The date this page's content last changed (the 'facts checked' date doesn't count)."""
    h = hashlib.sha256(body.replace(STATE["checked"], "").encode()).hexdigest()[:16]
    old = STATE["lastmod"].get(path)
    if old and old["hash"] == h:
        d = old["date"]
    else:
        d = STATE["today"]
    STATE["seen"][path] = {"hash": h, "date": d}
    return d


def page(path, title, desc, body, jsonld=None, og=None, og_alt=None, crumbs=None, noindex=False, js=""):
    canon = canonical(path)
    modified = lastmod_for(path, body)
    docs = list(jsonld or [])
    if crumbs:
        docs.append(breadcrumbs([(SITE_NAME, BASE + "/")] + crumbs))
    if not noindex:
        docs.append({"@context": "https://schema.org", "@type": "WebPage", "url": canon, "name": title,
                     "description": desc, "inLanguage": "en", "dateModified": modified,
                     "isPartOf": {"@type": "WebSite", "name": SITE_NAME, "url": BASE + "/"}})
    ld = "".join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False).replace("</", "<\\/")
                 + "</script>" for x in docs)
    img = ""
    if STATE["images"]:
        og = og or "/og/home.png"
        img = f"""<meta property="og:image" content="{BASE}{og}">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(og_alt or title)}">
<meta name="twitter:image" content="{BASE}{og}">
<meta name="twitter:image:alt" content="{e(og_alt or title)}">"""
    robots = "noindex" if noindex else "index,follow,max-image-preview:large,max-snippet:-1"
    here = "/" + path.replace(".html", "")
    nav = "".join(f'<a href="{h}"{" aria-current=page" if here == h or (h == "/countries" and here.startswith("/countries/")) else ""}>{t}</a>'
                  for h, t in NAV)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{canon}">
<meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:locale" content="en_US">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="{'website' if path == 'index.html' else 'article'}">
<meta property="og:url" content="{canon}">
{f'<meta property="article:modified_time" content="{modified}">' if path != 'index.html' else ''}
<meta name="twitter:card" content="{'summary_large_image' if STATE['images'] else 'summary'}">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
{img}
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta name="theme-color" content="#0a0c14" media="(prefers-color-scheme: dark)">
<meta name="theme-color" content="#f6f7fb" media="(prefers-color-scheme: light)">
<style>{CSS}</style>
{ld}
</head>
<body>
<header class="top"><div class="wrap">
<a class="brand" href="/">{ICON}<span style="color:var(--text)">RedotPay</span><span>Referral Code</span></a>
<nav aria-label="Main">{nav}</nav>
</div></header>
<main class="wrap">
{body}
</main>
<footer><div class="wrap">
<nav aria-label="Footer"><a href="/">Referral code</a>{nav}</nav>
<p>Unofficial site. Not affiliated with, endorsed by or operated by RedotPay. “RedotPay” is used only to describe the service.</p>
<p>Disclosure: {e(CODE)} is our referral code. If you sign up with it and order a card, RedotPay pays us part of the card fee and a
small share of what you spend with the card. It costs you nothing extra and gives you no extra discount.</p>
<p>RedotPay holds crypto for you, and crypto prices can move fast. Nothing here is financial advice. This site isn't aimed at people in
countries where RedotPay isn't available or where promoting crypto services is restricted. Facts are taken from RedotPay's
help center and were last checked on {e(STATE['checked'])}. Terms change; check the app before you pay.</p>
</div></footer>
{COPY_JS}{js}
</body>
</html>
"""


def codebox(label="RedotPay referral code"):
    return f"""<div class="codebox">
<div class="label">{e(label)}</div>
<span class="code">{e(CODE)}</span>
<button class="btn ghost" data-copy="{e(CODE)}">Copy code</button>
<a class="btn" href="{e(LINK)}" rel="nofollow sponsored">Sign up with this code →</a>
<div class="small" style="width:100%">The link opens RedotPay's own invite page with the code filled in. In the app, tap
“Referral Code (Optional)” on the login screen and enter <b>{e(CODE)}</b>. It only works while you create your account.</div>
</div>"""


def faq_html(items):
    return "".join(f"<details><summary>{e(q)}</summary><p>{a}</p></details>" for q, a in items)


def faq_ld(items):
    strip = lambda s: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in items]}


def crumbs_html(*items):
    parts = ['<a href="/">RedotPay referral code</a>'] + [f'<a href="{u}">{e(n)}</a>' if u else e(n) for n, u in items]
    return f'<div class="crumbs">{" › ".join(parts)}</div>'


# ---------------------------------------------------------------- countries

def country_status(name, lists):
    k = C.rp_key(name)
    has = {lst: any(C.norm(x) == k for x in entries) for lst, entries in lists.items()}
    blocked = has["citizenship"] or has["location"]
    no_card = has["issuance"]
    no_ship = has["delivery"] or no_card
    if blocked:
        verdict, color = "Not available", "bad"
    elif no_card:
        verdict, color = "App only: no card for residents", "warn"
    elif no_ship:
        verdict, color = "Virtual card only: no physical card delivery", "warn"
    else:
        verdict, color = "Available: app, virtual and physical card", "ok"
    usable = not blocked and not no_card
    if name in CLOSED_TO_NEW:
        verdict, color, usable = CLOSED_TO_NEW[name], "bad", False
    return {"name": name, "slug": C.slug(name), "has": has, "verdict": verdict, "color": color,
            "usable": usable, "cta": usable and name not in NO_CTA}


# Not on RedotPay's lists, but closed to new users (see COUNTRY_NOTES).
CLOSED_TO_NEW = {"Japan": "Not available: new sign-ups stopped"}
# Promoting crypto services to UK residents is restricted, so no referral code on that page.
NO_CTA = {"United Kingdom"}


LIST_INFO = {
    "citizenship": ("citizenship", "Can citizens sign up and verify their identity?",
                    "Citizens of these countries can't complete identity verification, so they can't use RedotPay at all."),
    "location": ("location", "Does the app work while you're there?",
                 "If you're located in one of these countries, the app can't be accessed."),
    "issuance": ("issuance", "Can residents get a card?",
                 "Residents can't get a virtual or a physical card, and these countries can't be used as a billing address."),
    "delivery": ("delivery", "Can a physical card be shipped there?",
                 "Physical cards can't be shipped to these countries. A virtual card may still be possible."),
}
LIST_TITLES = {"citizenship": "Unsupported Countries/Regions", "location": "Location-Based Access Restrictions",
               "issuance": "Card Issuance Restrictions", "delivery": "Card Delivery Restrictions"}

COUNTRY_NOTES = {
    "Japan": ("RedotPay has stopped new sign-ups in Japan and removed its app from the Japanese App Store and Google Play. "
              "It says existing Japanese users' services will be restricted and later ended, and that it bought BTCBOX, "
              f"a registered Japanese exchange, to serve Japan in future ({src('japan', 'RedotPay notice, in Japanese')})."),
    "Brazil": ("From 29 October 2026, a Brazilian RedotPay company (RedotPay Brasil) provides the crypto services to residents "
               "of Brazil, as part of adapting to the Central Bank of Brazil's rules for virtual asset service providers."),
    "United Kingdom": ("RedotPay's help center says some assets can't be bought by card in the UK, for example USDT. "
                       "The UK also has strict rules on promoting crypto services."),
    "Hong Kong": "RedotPay cards issued before 21 January 2026 could be billed in HKD; all new cards are issued in USD.",
}


def build_country(st, all_st, lists):
    name, has = st["name"], st["has"]
    yes, no = '<span class="yes">Yes</span>', '<span class="no">No</span>'
    closed = name in CLOSED_TO_NEW
    rows = [
        ("Sign up and verify your identity (as a citizen)", no if (has["citizenship"] or closed) else yes, "citizenship"),
        (f"Use the app while you're in {e(name)}", no if has["location"] else yes, "location"),
        ("Get a virtual card (as a resident)", no if (has["issuance"] or has["citizenship"] or closed) else yes, "issuance"),
        (f"Have a physical card shipped to {e(name)}", no if (has["delivery"] or has["issuance"]) else yes, "delivery"),
    ]
    table = "".join(f"<tr><td>{a}</td><td>{b}</td><td class='small hide-sm'>{src(k, LIST_TITLES[k])}</td></tr>" for a, b, k in rows)
    if name in CLOSED_TO_NEW:
        expl = (f"RedotPay has stopped new sign-ups in {e(name)}. Its four restriction lists don't include {e(name)}, "
                "but the app has been removed from the local app stores and new registrations are closed.")
    elif has["citizenship"] and has["location"]:
        expl = (f"RedotPay isn't available in {e(name)}. Citizens of {e(name)} can't complete identity verification, "
                f"and the app can't be used from inside the country.")
    elif has["citizenship"]:
        expl = (f"Citizens of {e(name)} can't complete RedotPay's identity verification, so they can't use RedotPay, "
                "wherever they live.")
    elif has["location"]:
        expl = (f"The RedotPay app can't be used while you're in {e(name)}. RedotPay's list of countries whose citizens are "
                f"refused doesn't include {e(name)}, but being located there is enough to block access.")
    elif has["issuance"]:
        expl = (f"People in {e(name)} can use the RedotPay app, but residents can't get a RedotPay card, virtual or physical, "
                f"and {e(name)} can't be used as the card's billing address. Without a card, the main feature of RedotPay "
                "isn't available to you.")
    elif has["delivery"]:
        expl = (f"Residents of {e(name)} can sign up and get a virtual card for online payments and Apple Pay or Google Pay, "
                f"but RedotPay can't ship physical cards to {e(name)}. Without a physical card you can't withdraw cash at ATMs.")
    else:
        expl = (f"{e(name)} isn't on any of RedotPay's four restriction lists, so you can sign up, get a virtual card and "
                "have a physical card shipped. Whether a particular shop or ATM accepts the card is up to the merchant and local rules.")
    note = COUNTRY_NOTES.get(name)
    faq = [
        (f"Is RedotPay available in {name}?", f"{st['verdict']}. " + re.sub(r"<[^>]+>", "", expl)),
        (f"Can I get a RedotPay card in {name}?",
         ("No. " if not st["usable"] else "Yes. ")
         + ("New sign-ups are closed there." if name in CLOSED_TO_NEW else f"{name} is on RedotPay's card issuance restriction list." if has["issuance"] else
            f"Citizens of {name} can't verify their identity." if has["citizenship"] else
            f"The app can't be used in {name}." if has["location"] else
            "" if name in CLOSED_TO_NEW else
            "A virtual card costs 10 USD and a physical card 100 USD, both one-time fees."
            + (" Physical cards can't be shipped there, so only the virtual card is an option." if has["delivery"] else ""))),
        (f"Does RedotPay ship physical cards to {name}?",
         "No. RedotPay isn't open to new users there." if name in CLOSED_TO_NEW else
         ("No. " + f"{name} is on RedotPay's card delivery or issuance restriction list.") if (has["delivery"] or has["issuance"] or has["citizenship"] or has["location"]) else
         "Yes. Standard mail is free and usually takes 5–30 days; DHL Express usually takes 3–10 days and costs extra. "
         "Production takes about 10–15 business days before shipping."),
    ]
    same = [s for s in all_st if s["color"] == st["color"] and s["slug"] != st["slug"]]
    i = next((n for n, s in enumerate(all_st) if s["slug"] == st["slug"]), 0)
    near = sorted(same, key=lambda s: abs(all_st.index(s) - i))[:8]
    near_html = "".join(f'<li><span class="dot {s["color"]}"></span><a href="/countries/{s["slug"]}">{e(s["name"])}</a></li>'
                        for s in sorted(near, key=lambda s: s["name"]))
    cta = (codebox(f"Signing up from {name}? Use our referral code") if st["cta"] else
           f'<p class="small">We don\'t show a referral code on this page'
           + (f' because RedotPay isn\'t open to new users in {e(name)}' if not st["usable"] else '')
           + '. See the <a href="/countries">full country list</a>.</p>')
    year = STATE["today"][:4]
    body = f"""
{crumbs_html(("Countries", "/countries"), (name, None))}
<h1>Is RedotPay available in {e(name)}?</h1>
<span class="badge {st['color']}">{e(st['verdict'])}</span>
<p class="lead">{expl}</p>
<div class="tablewrap"><table>
<thead><tr><th>What you want to do</th><th>{e(name)}</th><th class="hide-sm">Based on</th></tr></thead>
<tbody>{table}</tbody></table></div>
<p class="small">{f'The “No” answers for {e(name)} come from RedotPay\'s notice below, not from the lists. ' if closed else ''}From RedotPay's four restriction lists, checked {e(STATE['checked'])}. The first list goes by citizenship,
the second by where you are, the last two by where you live.</p>
{f'<p class="note"><b>Note for {e(name)}:</b> {note}</p>' if note else ''}
{cta}
<h2>{e(name)}: FAQ</h2>
{faq_html(faq)}
<h2>Countries with the same status</h2>
<ul class="cols">{near_html}</ul>
<p><a href="/countries">Check another country →</a></p>
"""
    title = f"Is RedotPay Available in {name}? ({year})"
    if len(title) < 46:
        title = f"Is RedotPay Available in {name}? Card Status {year}"
    desc = f"RedotPay in {name}: {st['verdict'].lower()}. Sign-up, app, virtual card and card delivery, per RedotPay's own lists."
    return page(f"countries/{st['slug']}.html", title, desc, body, [faq_ld(faq)],
                og=f"/og/countries/{st['slug']}.png", og_alt=f"RedotPay in {name}: {st['verdict']}",
                crumbs=[("Countries", BASE + "/countries"), (name, canonical(f"countries/{st['slug']}.html"))])


def checker(all_st, compact=False):
    data = {C.norm(s["name"]): [s["name"], s["slug"], s["verdict"], s["color"]] for s in all_st}
    for alias, target in C.ALIASES.items():
        if C.norm(target) in data:
            data[C.norm(alias)] = data[C.norm(target)]
    opts = "".join(f'<option value="{e(s["name"])}">' for s in all_st)
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html_ = f"""<div class="checker">
<label for="cc">Is RedotPay available in your country?</label>
<input id="cc" list="cc-list" placeholder="Type a country, e.g. Germany" autocomplete="off">
<datalist id="cc-list">{opts}</datalist>
<output for="cc" id="cc-out" aria-live="polite">{'' if compact else '<span class="small">Start typing to see RedotPay’s status for your country.</span>'}</output>
</div>"""
    js = f"""<script>
(function(){{var D={payload},i=document.getElementById('cc'),o=document.getElementById('cc-out');
function n(s){{return s.normalize('NFKD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim()}}
function show(){{var v=n(i.value),h=D[v];if(!h&&v.length>2){{for(var k in D){{if(k.indexOf(v)===0){{h=D[k];break}}}}}}
if(!h){{o.innerHTML=v?'<span class="small">No match yet. Keep typing.</span>':'';return}}
o.innerHTML='<span class="dot '+h[3]+'"></span><b>'+h[0]+':</b> '+h[2]+' · <a href="/countries/'+h[1]+'">details →</a>'}}
i.addEventListener('input',show);i.addEventListener('change',show)}})();
</script>"""
    return html_, js


def build_countries(all_st, lists, extras):
    groups = [("ok", "Available: app, virtual and physical card"), ("warn", "Limited"), ("bad", "Not available")]
    sections = ""
    for color, label in groups:
        items = [s for s in all_st if s["color"] == color]
        lis = "".join(f'<li><span class="dot {color}"></span><a href="/countries/{s["slug"]}">{e(s["name"])}</a>'
                      + (f' <span class="small">({"virtual card only" if "Virtual" in s["verdict"] else "no card"})</span>' if color == "warn" else "")
                      + "</li>" for s in items)
        sections += f'<h3 id="{color}">{label} ({len(items)})</h3><ul class="cols">{lis}</ul>'
    raw = ""
    for k, (_, q, expl) in LIST_INFO.items():
        raw += (f"<details><summary>{e(LIST_TITLES[k])}: {len(lists[k])} entries</summary><p>{e(expl)} "
                f"Source: {src(k)}.</p><ul class='cols'>{''.join('<li>' + e(x) + '</li>' for x in lists[k])}</ul></details>")
    chk, js = checker(all_st)
    n_ok = sum(s["color"] == "ok" for s in all_st)
    faq = [
        ("Is RedotPay available in the United States?",
         "No. The United States is on all four of RedotPay's restriction lists: US citizens can't verify their identity, "
         "the app can't be used from the US, and cards can't be issued or shipped there."),
        ("Is RedotPay available in India?",
         "Partly. India isn't on the citizenship or location lists, so the app can be used, but residents of India can't get a "
         "RedotPay card and cards can't be shipped there."),
        ("Is RedotPay available in Turkey?",
         "Partly. The app can be used, but residents of Turkey can't get a RedotPay card, virtual or physical, and cards can't be shipped there."),
        ("Which countries can't use RedotPay at all?",
         f"Countries on the citizenship list or the location list: {sum(s['color'] == 'bad' and s['name'] not in CLOSED_TO_NEW for s in all_st)} countries, "
         "including the United States, mainland China, Russia, Iran and North Korea. See the lists above."),
        ("Why are there four different lists?",
         "They answer different questions: the citizenship list decides who can verify their identity, the location list decides "
         "where the app works, and the two card lists decide where residents can get a card and where physical cards can be shipped."),
        ("Do these lists change?",
         "Yes. RedotPay updates them as regulations change. This page reads them from RedotPay's help center every day "
         f"(last check {STATE['checked']})."),
    ]
    year = STATE["today"][:4]
    body = f"""
{crumbs_html(("Countries", None))}
<h1>RedotPay supported countries ({year})</h1>
<p class="lead">RedotPay works in most countries, but it keeps four restriction lists: who can sign up, where the app works,
where residents can get a card, and where physical cards can be shipped. Check any country below.</p>
{chk}
<ul class="toc"><li><a href="#ok">Available ({n_ok})</a></li><li><a href="#warn">Limited</a></li><li><a href="#bad">Not available</a></li><li><a href="#lists">RedotPay's lists</a></li></ul>
<h2>Every country at a glance</h2>
<p class="small">Based on RedotPay's own lists, read from its help center on {e(STATE['checked'])}.
“Limited” means the app works but there is no card for residents, or no physical card delivery.</p>
{sections}
<h2 id="lists">RedotPay's four restriction lists</h2>
<p>Copied as published by RedotPay. {'They also include ' + ', '.join(map(e, extras)) + '.' if extras else ''}</p>
{raw}
{codebox("In a supported country? Sign up with our referral code")}
<h2>FAQ</h2>
{faq_html(faq)}
"""
    return page("countries.html", f"RedotPay Supported Countries {year}: Full List & Checker",
                "Is RedotPay available in your country? Sign-up, app, virtual card and card delivery status for every country, "
                "from RedotPay's own lists, updated daily.",
                body, [faq_ld(faq)], og="/og/countries.png", og_alt="RedotPay supported countries",
                crumbs=[("Countries", BASE + "/countries")], js=js)


# ---------------------------------------------------------------- pages

def build_index(all_st):
    chk, js = checker(all_st, compact=True)
    year = STATE["today"][:4]
    faq = [
        ("What is the RedotPay referral code?",
         f'<b>{e(CODE)}</b>. Enter it in the “Referral Code (Optional)” field on the RedotPay app\'s login screen when you create your account, '
         f'or open <a href="{e(LINK)}" rel="nofollow sponsored">this invite link</a>, which fills it in for you.'),
        ("Does the referral code give me a discount or a bonus?",
         "No extra discount. Every new RedotPay user gets a 5 USDs sign-up reward, with or without a code. The code only tells RedotPay "
         "who invited you, and RedotPay pays the inviter a share of the card fee and of card spending. Your prices are the same either way."),
        ("Can I add a referral code after I've signed up?",
         f"No. RedotPay only accepts a referral code during registration ({src('referral_code')})."),
        ("What is the 5 USD sign-up reward and how do I use it?",
         "It's 5 USDs, RedotPay's in-app token, given to new users as a welcome reward. It's valid for 30 days and can be spent on purchases "
         f"once you have an active card. It can't pay the card fee and can't be withdrawn ({src('welcome_reward')})."),
        ("How much does a RedotPay card cost?",
         "A virtual card costs 10 USD and a physical card 100 USD, both one-time fees taken from your balance. They aren't refunded if you "
         "delete the card. There's no monthly or annual fee. See <a href=\"/fees\">all RedotPay fees</a>."),
        ("What fees does RedotPay charge when I pay?",
         "No fee in your card's own currency (USD for new cards), 1.2% in other currencies, and a 1% transaction fee that RedotPay describes "
         "as its crypto conversion fee. ATM withdrawals cost 2% (3% above 10,000 USD a month). Details on the <a href=\"/fees\">fees page</a>."),
        ("Is RedotPay available in my country?",
         "In most countries, yes. It isn't available at all in a few dozen, including the United States and mainland China, and residents of "
         "some others, such as India, Indonesia, Turkey and Singapore, can't get a card. Use the <a href=\"/countries\">country checker</a>."),
        ("Which crypto can I spend with RedotPay?",
         f"RedotPay lists BTC, ETH, BNB, SOL, S, SUI, TRX, XRP, USDT and USDC among its supported assets ({src('services')}). "
         "It converts them to the payment currency when you pay; each coin can only be deposited on the networks shown in the app."),
        ("Do I have to verify my identity?",
         "Yes. You must be 18 or older and provide an original, valid ID, a face scan, your home address and a short questionnaire. "
         "Review usually takes minutes. See the <a href=\"/sign-up\">sign-up guide</a>."),
        ("Is RedotPay safe?",
         "RedotPay holds your crypto for you, like an exchange does, so you depend on the company. It screens transactions and says it may "
         f"hold a transaction, freeze an account or ask for more documents when something looks suspicious ({src('kyt', 'RedotPay on KYT')}). "
         "Users do report long checks with frozen funds. Keep only what you plan to spend on the card, and don't treat it as a savings account."),
        ("Is this site run by RedotPay?",
         "No. It's an independent site that shares a referral code and explains RedotPay using its public help center."),
    ]
    body = f"""
<h1>RedotPay Referral Code ({year}): {e(CODE)}</h1>
<p class="lead">Enter <b>{e(CODE)}</b> as the referral code when you sign up for RedotPay, the crypto card app. New users get a
5 USD sign-up reward to spend with the card.</p>
{codebox()}
<p class="note"><b>Honest note:</b> the code gives you no extra discount. The 5 USD reward is the same for every new user. If you order a
card, RedotPay pays us part of the card fee and a small share of your spending. You pay the same either way.</p>
<div class="grid">
<div class="card"><b>5 USD</b><span>sign-up reward for new users, spend within 30 days</span></div>
<div class="card"><b>10 USD</b><span>one-time fee for a virtual card</span></div>
<div class="card"><b>100 USD</b><span>one-time fee for a physical card</span></div>
<div class="card"><b>0</b><span>monthly or annual fees</span></div>
</div>

<h2>How to use the referral code</h2>
<ol class="steps">
<li>Download the RedotPay app from the App Store or Google Play, or open <a href="{e(LINK)}" rel="nofollow sponsored">our invite link</a>.</li>
<li>On the login screen, tap <b>Referral Code (Optional)</b> and enter <b>{e(CODE)}</b>. It can't be added later.</li>
<li>Sign up with e-mail, Google or Apple ID, then verify your identity: ID, face scan, address and a short questionnaire.</li>
<li>Add crypto to your account, then go to <b>Card</b> and order a virtual card (10 USD) or a physical card (100 USD).</li>
<li>Spend your 5 USD reward within 30 days. It works for purchases, not for the card fee.</li>
</ol>
<p><a href="/sign-up">Full step-by-step sign-up guide →</a></p>

<h2>What RedotPay is</h2>
<p>RedotPay is an app with a crypto-funded payment card. You hold crypto such as USDT, USDC or BTC in the app, and when you pay with
the card, RedotPay converts it to the payment currency on the spot. The card works online, in shops and, if it's a physical card, at ATMs,
anywhere the major card networks are accepted. It also works with Apple Pay and Google Pay.</p>

<h2>Is RedotPay available where you live?</h2>
{chk}
<p class="small">Not available at all in, for example, the United States and mainland China. No card for residents of India, Indonesia,
Turkey, Singapore and some others. <a href="/countries">See every country →</a></p>

<h2>RedotPay fees at a glance</h2>
<div class="tablewrap"><table>
<thead><tr><th>What</th><th class="num">Fee</th></tr></thead>
<tbody>
<tr><td>Virtual card</td><td class="num">10 USD once</td></tr>
<tr><td>Physical card (standard mail delivery free)</td><td class="num">100 USD once</td></tr>
<tr><td>Payment in your card's currency (USD)</td><td class="num">No fee</td></tr>
<tr><td>Payment in another currency</td><td class="num">1.2%</td></tr>
<tr><td>Transaction fee (crypto conversion)</td><td class="num">1%</td></tr>
<tr><td>ATM withdrawal, USD card</td><td class="num">2% (3% above 10,000 USD/month)</td></tr>
<tr><td>Monthly or annual fee</td><td class="num">None</td></tr>
</tbody></table></div>
<p><a href="/fees">All fees and limits →</a></p>

<h2>Virtual or physical card?</h2>
<div class="grid">
<a class="card" href="/virtual-vs-physical-card"><b>Virtual · 10 USD</b><span>ready in minutes; online shopping, Apple Pay and Google Pay; no ATM</span></a>
<a class="card" href="/virtual-vs-physical-card"><b>Physical · 100 USD</b><span>shops and ATMs too; usable online right after you order; 5–30 days by mail</span></a>
</div>

<h2 id="faq">FAQ</h2>
{faq_html(faq)}
"""
    title = f"RedotPay Referral Code {year}: {CODE} (+5 USD Sign-Up Reward)"
    desc = (f"RedotPay referral code: {CODE}. Enter it when you sign up. Card fees, the 5 USD sign-up reward, "
            "supported countries, and what the code really gives you.")
    site_ld = {"@context": "https://schema.org", "@type": "WebSite", "name": SITE_NAME, "alternateName": DOMAIN,
               "url": BASE + "/", "inLanguage": "en"}
    return page("index.html", title, desc, body, [site_ld, faq_ld(faq)], og="/og/home.png",
                og_alt=f"RedotPay referral code {CODE}", js=js)


def build_fees():
    year = STATE["today"][:4]
    rows = [
        ("sec", "Card application"),
        ("Virtual card", "10 USD", "One-time. Not refunded if you delete the card."),
        ("Physical card", "100 USD", "One-time. Not refunded if you delete the card."),
        ("Physical card delivery, standard mail", "Free", "Usually 5–30 days."),
        ("Physical card delivery, DHL Express", "Varies by country", "Usually 3–10 days. Price shown at checkout."),
        ("Virtual card replacement", "5 USD, then 10 USD", "First replacement 5 USD, each one after that 10 USD. New CVV and expiry, same number."),
        ("sec", "Payments"),
        ("Payment in your card's currency", "No fee", "New cards are issued in USD."),
        ("Payment in another currency", "1.2%", ""),
        ("Transaction fee", "1%", "RedotPay describes it as the cryptocurrency conversion fee."),
        ("Small payments (1 USD or less)", "0.20 USD", "First 5 per card each month free."),
        ("Declined payment", "0.50 USD", "First 3 per card each month free. E.g. insufficient balance, frozen card, wrong card details."),
        ("Some merchants (games, Facebook Ads, Discord…)", "1.5%, min. 0.50 USD", "First 3 per card each month free."),
        ("sec", "ATM withdrawals (physical card)"),
        ("USD card", "2%, 3% above 10,000 USD", "2% up to 10,000 USD a month, 3% on the amount above that."),
        ("HKD card (older cards)", "2%", ""),
        ("sec", "Account"),
        ("Account maintenance", "None", "No monthly or annual fees."),
        ("Deposit fee", "Free", "Network fees of the sending wallet still apply."),
    ]
    tbody = ""
    for r in rows:
        if r[0] == "sec":
            tbody += f"<tr class='sec'><td colspan='3'>{e(r[1])}</td></tr>"
        else:
            tbody += f"<tr><td>{e(r[0])}</td><td class='num'>{e(r[1])}</td><td class='small'>{e(r[2])}</td></tr>"
    faq = [
        ("Does RedotPay have a monthly fee?", f"No. RedotPay charges no card management, monthly or annual fees ({src('no_monthly_fee')})."),
        ("How much does the RedotPay card cost?",
         f"10 USD for a virtual card and 100 USD for a physical card, paid once from your balance ({src('issuance_fee')}). "
         "The 5 USD sign-up reward can't be used for it."),
        ("What are RedotPay's ATM fees?",
         f"2% of the amount for USD cards up to 10,000 USD a month, and 3% on the amount above that. Older HKD cards pay 2% ({src('atm')}). "
         "The ATM's own operator may add a fee."),
        ("What is the 1% RedotPay transaction fee?",
         "RedotPay lists a 1% transaction fee and describes it as the cryptocurrency conversion fee: the cost of turning your crypto into "
         "the currency you pay in. RedotPay converts at a weighted average rate from the five biggest crypto exchanges."),
        ("Is there a fee for paying in euros or other currencies?",
         "Yes, 1.2% when you pay in a currency other than your card's currency. New cards are in USD, so a payment in EUR, GBP or TRY costs 1.2%."),
        ("Why was I charged for a declined payment?",
         "RedotPay waives the first 3 declined payments per card each month and charges 0.50 USD for each one after that."),
        ("Are there limits?",
         "Per RedotPay's table effective 1 December 2025: up to 100,000 USD per payment and 1,000,000 USD a day; ATM withdrawals up to "
         "3 a day and 30 a month, 3,750 USD a day and 50,000 USD a month on USD cards (3,000 and 10,000 USD in some countries). "
         "No balance limit."),
    ]
    body = f"""
{crumbs_html(("Fees", None))}
<h1>RedotPay fees and limits ({year})</h1>
<p class="lead">Every RedotPay card fee in one table: the one-time card fee, what each payment costs, ATM fees and the limits.
There are no monthly fees.</p>
<div class="tablewrap"><table>
<thead><tr><th>What</th><th class="num">Fee</th><th>Details</th></tr></thead>
<tbody>{tbody}</tbody></table></div>
<p class="small">From RedotPay's {src('fees', 'Card Fees & Limits')} table, {src('merchant_fee', 'merchant fee list')},
{src('atm', 'ATM fees')} and {src('replace_virtual', 'card replacement')} articles, checked {e(STATE['checked'])}.</p>

<h2>What a payment costs</h2>
<p>When you pay with a RedotPay card, up to three things can apply:</p>
<ul>
<li><b>Currency:</b> nothing if you pay in your card's currency (USD for all cards issued since 21 January 2026), 1.2% otherwise.</li>
<li><b>Transaction fee:</b> 1%, which RedotPay describes as the fee for converting your crypto.</li>
<li><b>Merchant fee:</b> 1.5% (at least 0.50 USD) at a short list of merchants, such as some mobile games, Facebook Ads and Discord, after
the first 3 such payments in a month.</li>
</ul>
<p>Small payments of 1 USD or less and declined payments are free a few times a month, then cost 0.20 USD and 0.50 USD each.</p>

<h2>Limits</h2>
<div class="tablewrap"><table>
<thead><tr><th>Limit</th><th class="num">USD card</th></tr></thead>
<tbody>
<tr><td>Per payment</td><td class="num">100,000 USD</td></tr>
<tr><td>Per day</td><td class="num">1,000,000 USD</td></tr>
<tr><td>ATM withdrawals</td><td class="num">3 a day, 30 a month</td></tr>
<tr><td>ATM amount per day</td><td class="num">3,750 USD*</td></tr>
<tr><td>ATM amount per month</td><td class="num">50,000 USD*</td></tr>
<tr><td>Account balance</td><td class="num">Unlimited</td></tr>
</tbody></table></div>
<p class="small">*In some countries 3,000 USD a day and 10,000 USD a month. Limits effective 1 December 2025.</p>

<h2>How to keep fees low</h2>
<ul>
<li>Get the virtual card if you only pay online. It costs 10 USD instead of 100 USD.</li>
<li>Avoid tiny test payments and failed payments after the free ones each month.</li>
<li>Withdraw cash in fewer, larger amounts: you get only 3 ATM withdrawals a day.</li>
<li>Delete cards you don't use carefully: you can only ever have 5 cards, deleted ones included.</li>
</ul>

{codebox("Getting a card? Sign up with our referral code")}

<h2>FAQ</h2>
{faq_html(faq)}
"""
    return page("fees.html", f"RedotPay Fees {year}: Card Fee, ATM Fees, Limits (Full Table)",
                "All RedotPay fees: 10 USD virtual card, 100 USD physical card, 1% transaction fee, 1.2% foreign currency, "
                "2% ATM fee, limits. No monthly fees.",
                body, [faq_ld(faq)], og="/og/fees.png", og_alt="RedotPay fees and limits", crumbs=[("Fees", BASE + "/fees")])


def build_signup():
    year = STATE["today"][:4]
    steps = [
        ("Install the app", f'Download RedotPay from the App Store or Google Play, or open <a href="{e(LINK)}" rel="nofollow sponsored">our invite link</a>, '
                            "which shows RedotPay's own sign-up page."),
        ("Enter the referral code", f"On the login screen, tap <b>Referral Code (Optional)</b> and enter <b>{e(CODE)}</b>. "
                                    "Do it now: a code can't be added after the account exists."),
        ("Create your account", "Sign up with your e-mail address, Google account or Apple ID."),
        ("Verify your identity", "Tap your profile picture, then <b>Identity verification</b>. Enter your country, name and date of birth "
                                 "exactly as on your ID, photograph the original ID, do the face scan, check the details it read, "
                                 "add your home address and answer the 4–5 question questionnaire."),
        ("Wait for the review", "It usually takes a few minutes. If RedotPay asks for more documents, such as a source of funds, "
                                "upload them within 14 days; they're reviewed in 1–3 business days."),
        ("Add crypto", "Tap <b>Deposit</b>, choose the coin and the network, and send it from your wallet or exchange on exactly that network. "
                       "You can also buy crypto with a bank card in the app."),
        ("Order your card", "Go to <b>Card</b> and apply for a virtual card (10 USD) or a physical card (100 USD). Enter the billing address "
                            "in English; the name on it is printed on the card and can't be changed."),
        ("Use your 5 USD reward", "Spend it on any purchase within 30 days. It can't pay the card fee."),
    ]
    ol = "".join(f"<li><b>{e(t)}.</b> {d}</li>" for t, d in steps)
    howto = {"@context": "https://schema.org", "@type": "HowTo", "name": "How to sign up for RedotPay with a referral code",
             "totalTime": "PT15M", "estimatedCost": {"@type": "MonetaryAmount", "currency": "USD", "value": "10"},
             "step": [{"@type": "HowToStep", "position": i + 1, "name": t, "text": re.sub(r"<[^>]+>", "", d)} for i, (t, d) in enumerate(steps)]}
    faq = [
        ("How old do I have to be to use RedotPay?", f"At least 18 ({src('kyc')})."),
        ("Which ID can I use?",
         "A passport, national identity card or driver's license, depending on what the app offers for your country. It must be the original "
         "document, valid for at least 3 more months. Copies, screenshots and photos of a screen are rejected."),
        ("Why was my verification rejected?",
         "The most common reasons are a name or birthday that doesn't exactly match the ID, a blurry or cropped ID photo, glare, or someone else "
         "visible in the face scan. Small typos are rejected automatically."),
        ("Can I have more than one RedotPay account?", "No. RedotPay allows one verified account per person."),
        ("Do my phone number and ID have to be from the same country?",
         "No. As long as your ID and the country you live in are supported, they can differ."),
        ("I forgot to enter the referral code. Can I add it now?",
         "No. RedotPay only accepts a referral code during registration."),
    ]
    body = f"""
{crumbs_html(("Sign up", None))}
<h1>How to sign up for RedotPay ({year}): step by step</h1>
<p class="lead">From download to your first payment in about 15 minutes, including identity verification.
Have your ID with you, and enter the referral code before you create the account.</p>
{codebox()}
<h2>Steps</h2>
<ol class="steps">{ol}</ol>
<h2>Before you start</h2>
<ul>
<li><b>Check your country.</b> RedotPay isn't available everywhere, and in some countries you can't get a card.
<a href="/countries">Check your country</a>.</li>
<li><b>Have the original ID.</b> Valid for at least 3 more months. Photos of a screen and copies don't work.</li>
<li><b>Plan your first deposit.</b> You need at least 10 USD on your balance for a virtual card, or 100 USD for a physical one.</li>
<li><b>Use the right network when depositing.</b> A coin sent on the wrong network may be lost.</li>
</ul>
<h2>FAQ</h2>
{faq_html(faq)}
<p class="small">Based on RedotPay's {src('verify', 'identity verification')}, {src('kyc', 'verification requirements')},
{src('referral_code', 'referral code')} and {src('virtual_card', 'card')} articles, checked {e(STATE['checked'])}.</p>
"""
    return page("sign-up.html", f"How to Sign Up for RedotPay ({year}): Step-by-Step Guide",
                "How to create a RedotPay account: enter a referral code, verify your identity (KYC), deposit crypto and order "
                "your card. Requirements and tips.",
                body, [howto, faq_ld(faq)], og="/og/sign-up.png", og_alt="How to sign up for RedotPay",
                crumbs=[("Sign up", BASE + "/sign-up")])


def build_cards():
    year = STATE["today"][:4]
    rows = [
        ("Price", "10 USD once", "100 USD once"),
        ("Ready to use", "Minutes", "Online right after ordering; the plastic card takes 10–15 business days to make, then 5–30 days by mail"),
        ("Online payments", "Yes", "Yes"),
        ("Apple Pay / Google Pay", "Yes", "Yes"),
        ("In-store payments", "Through Apple Pay or Google Pay", "Yes, tap or chip and PIN"),
        ("ATM cash withdrawals", "No", "Yes, 2% fee"),
        ("PIN", "No", "Yes, 4 or 6 digits"),
        ("Valid for", "3 years", "3 years"),
        ("Delivery", "None", "Standard mail free, DHL Express paid"),
        ("Not available for residents of", "Countries on the card issuance list", "Card issuance list plus the delivery list"),
    ]
    tbody = "".join(f"<tr><td>{e(a)}</td><td>{e(b)}</td><td>{e(c)}</td></tr>" for a, b, c in rows)
    faq = [
        ("Can I upgrade my virtual card to a physical card?",
         "No. RedotPay doesn't let you upgrade or pay the difference. You order a physical card separately for 100 USD."),
        ("Can I use the physical card before it arrives?",
         "Yes. As soon as you order it, you can use it online like a virtual card."),
        ("How many RedotPay cards can I have?",
         f"Up to 5 in total, virtual and physical together, for the life of your account. Deleted cards still count ({src('card_count')})."),
        ("How long does the physical card take to arrive?",
         f"Production usually takes 10–15 business days. Then standard mail takes about 5–30 days and DHL Express 3–10 days ({src('delivery_time')})."),
        ("Is the RedotPay card a credit card?",
         "No. It's a card funded by the crypto in your RedotPay account: you can only spend what you hold."),
        ("Can I get a refund of the card fee?", "No. The application can't be canceled or refunded once paid, and deleting the card doesn't refund it."),
    ]
    body = f"""
{crumbs_html(("Virtual vs physical card", None))}
<h1>RedotPay virtual vs physical card ({year})</h1>
<p class="lead">The virtual card costs 10 USD and is ready in minutes. The physical card costs 100 USD and adds in-store chip payments and
ATM withdrawals. For online shopping and phone payments, the virtual card is enough.</p>
<div class="tablewrap"><table>
<thead><tr><th></th><th>Virtual card</th><th>Physical card</th></tr></thead>
<tbody>{tbody}</tbody></table></div>
<h2>Which one should you get?</h2>
<div class="grid">
<div class="card"><b>Virtual</b><span>if you pay online, use Apple Pay or Google Pay in shops, and never need cash.</span></div>
<div class="card"><b>Physical</b><span>if you want to withdraw cash abroad or pay where phone payments aren't accepted.</span></div>
</div>
<p>You can't turn a virtual card into a physical one later, so if you know you'll need cash, order the physical card first: it works
online straight away. Check that your country can receive physical cards on the <a href="/countries">country page</a>.</p>
{codebox("Ordering a card? Sign up with our referral code")}
<h2>FAQ</h2>
{faq_html(faq)}
<p class="small">Based on RedotPay's {src('virtual_card', 'virtual card')}, {src('physical_card', 'physical card')},
{src('card_validity', 'card validity')} and {src('delivery_time', 'delivery')} articles, checked {e(STATE['checked'])}.</p>
"""
    return page("virtual-vs-physical-card.html", f"RedotPay Virtual vs Physical Card {year}: Fees, ATM, Delivery",
                "RedotPay virtual card (10 USD) vs physical card (100 USD): online and in-store use, ATM withdrawals, Apple Pay, "
                "delivery times, which to choose.",
                body, [faq_ld(faq)], og="/og/cards.png", og_alt="RedotPay virtual vs physical card",
                crumbs=[("Virtual vs physical card", BASE + "/virtual-vs-physical-card")])


def build_referral():
    year = STATE["today"][:4]
    faq = [
        ("How much do you earn from RedotPay referrals?",
         "A share of each card fee your invitees pay, a small percentage of what they spend with the card, and 10% of what the people they "
         "invite earn you. The percentages rise with your referral level; the current rates are shown on the Referral page in the app."),
        ("How are RedotPay referral rewards paid?",
         "In USDT. Card order commissions are paid right away; payment commissions are settled every 30 days."),
        ("Does the person I invite get anything?",
         "Every new user gets the 5 USD sign-up reward, with or without a code. The referral code itself doesn't add a discount."),
        ("When don't I earn a commission?",
         "If your invitee buys their card with a discount code of 50% or more, there's no commission on that card. If a purchase is refunded, "
         "the commission is taken back. And the invitee must enter your code when signing up and complete identity verification."),
        ("Can I use my own referral code?",
         "No. RedotPay allows one verified account per person, so you can't invite yourself."),
    ]
    body = f"""
{crumbs_html(("Referral program", None))}
<h1>How the RedotPay referral program works ({year})</h1>
<p class="lead">Every RedotPay user gets a referral code. Here's what the person who invites earns, what the new user gets, and the rules.</p>
<h2>What the new user gets</h2>
<p>The same as everyone else: a 5 USD sign-up reward to spend within 30 days. A referral code adds no extra discount; it only
records who invited you. Want to sign up? Use ours:</p>
{codebox()}
<h2>What the inviter earns</h2>
<div class="grid">
<div class="card"><b>Card order commission</b><span>a share of the 10 or 100 USD card fee, paid straight away</span></div>
<div class="card"><b>Payment commission</b><span>a small percentage of the invitee's card spending, settled every 30 days</span></div>
<div class="card"><b>Second level</b><span>10% of what the people you invited earn from their own invites</span></div>
<div class="card"><b>Levels</b><span>rates go up as more people you invite get a card</span></div>
</div>
<p>Rewards are paid in USDT. People with a large audience can apply for RedotPay's Partner Program from the Referral page
for higher rates.</p>
<h2>The rules</h2>
<ul>
<li>The invitee must use your link or enter your code during sign-up, and complete identity verification.</li>
<li>A code can't be added to an account that already exists.</li>
<li>No commission on a card bought with a discount code of 50% or more.</li>
<li>If a referred purchase is refunded, the commission is deducted from your balance.</li>
<li>RedotPay's affiliate terms add more conditions for websites and social media, and can end your participation at any time.
Read them in the app before you promote your code.</li>
</ul>
<h2>How to find your own code</h2>
<ol class="steps"><li>Open the RedotPay app and go to <b>Referral</b>.</li><li>Tap <b>Invite Now</b>.</li><li>Copy your link or code and share it.</li></ol>
<h2>FAQ</h2>
{faq_html(faq)}
<p class="small">Based on RedotPay's {src('referral_rules', 'Invite Friends and Earn Rewards')} article, checked {e(STATE['checked'])}.</p>
"""
    return page("referral-program.html", f"RedotPay Referral Program {year}: How Invites and Commissions Work",
                "How the RedotPay referral program works: card order and payment commissions in USDT, second-level rewards, levels, "
                "what new users get, and the rules.",
                body, [faq_ld(faq)], og="/og/referral-program.png", og_alt="How the RedotPay referral program works",
                crumbs=[("Referral program", BASE + "/referral-program")])


# ---------------------------------------------------------------- main

def load_facts():
    prev = None
    if os.path.exists(CHANGED):
        os.remove(CHANGED)
    if os.path.exists(FACTS):
        with open(FACTS) as f:
            prev = json.load(f)
    try:
        facts, changed = F.fetch(prev)
        with open(FACTS, "w") as f:
            json.dump(facts, f, indent=1, sort_keys=True)
        if changed:
            with open(CHANGED, "w") as f:
                f.write("\n".join(f"- {k}: {F.url(k.split(':')[-1])}" for k in changed) + "\n")
        return facts, True
    except Exception as ex:
        print(f"help center fetch failed ({ex}); using the saved facts", file=sys.stderr)
        if prev is None:
            raise
        return prev, False


def main():
    facts, live = load_facts()
    lists = facts["lists"]
    t = dt.datetime.fromisoformat(facts["checked_at"].replace("Z", "+00:00"))
    STATE["checked"] = t.strftime("%-d %b %Y")
    STATE["today"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    if os.path.exists(LASTMOD):
        with open(LASTMOD) as f:
            STATE["lastmod"] = json.load(f)

    all_st = [country_status(n, lists) for n in sorted(C.COUNTRIES, key=C.norm)]
    known = {C.rp_key(n) for n in C.COUNTRIES}
    extras = sorted({x for v in lists.values() for x in v if C.norm(x) not in known})

    if os.path.exists(DIST):
        shutil.rmtree(DIST)
    os.makedirs(os.path.join(DIST, "countries"))

    try:
        import og
        os.makedirs(os.path.join(DIST, "og", "countries"))
        y = STATE["today"][:4]
        og.page(os.path.join(DIST, "og", "home.png"), "RedotPay Referral Code", "Crypto card app · 5 USD sign-up reward", CODE,
                "5 USD", "sign-up reward", "Fees · supported countries · virtual vs physical card")
        og.page(os.path.join(DIST, "og", "fees.png"), f"RedotPay Fees {y}", "Card fee · payment fees · ATM fees · limits", CODE,
                "0", "monthly fees", "Virtual card 10 USD · physical card 100 USD · ATM 2%")
        og.page(os.path.join(DIST, "og", "sign-up.png"), "How to Sign Up for RedotPay", "Referral code · identity check · first card", CODE,
                "15 min", "start to card", "Step-by-step guide")
        og.page(os.path.join(DIST, "og", "cards.png"), "Virtual vs Physical Card", "RedotPay: which card should you get?", CODE,
                "10 vs 100", "USD, one-time", "ATM · Apple Pay · delivery times")
        og.page(os.path.join(DIST, "og", "referral-program.png"), "RedotPay Referral Program", "How invites and commissions work", CODE,
                footer="Card order commission · payment commission · second level")
        n_ok = sum(s["color"] == "ok" for s in all_st)
        og.page(os.path.join(DIST, "og", "countries.png"), "RedotPay Supported Countries", "Check sign-up, app and card status", CODE,
                str(n_ok), "fully available", "From RedotPay's own restriction lists, updated daily")
        for s in all_st:
            h = s["has"]
            lines = [f"Sign-up: {'no' if h['citizenship'] else 'yes'}  ·  App: {'no' if h['location'] else 'yes'}",
                     f"Card for residents: {'no' if (h['issuance'] or h['citizenship']) else 'yes'}",
                     f"Physical card delivery: {'no' if (h['delivery'] or h['issuance']) else 'yes'}"]
            if s["name"] in CLOSED_TO_NEW:
                lines = ["Not on RedotPay's restriction lists,", "but new sign-ups are closed", "and the app left local stores"]
            og.country(os.path.join(DIST, "og", "countries", s["slug"] + ".png"), CODE if s["cta"] else None, s["name"], s["verdict"], s["color"], lines)
        og.icons(DIST)
        STATE["images"] = True
    except ImportError as ex:
        print(f"Pillow not available ({ex}); building without share images", file=sys.stderr)

    def write(rel, text):
        with open(os.path.join(DIST, rel), "w") as f:
            f.write(text)

    pages = {"index.html": build_index(all_st), "fees.html": build_fees(), "sign-up.html": build_signup(),
             "virtual-vs-physical-card.html": build_cards(), "referral-program.html": build_referral(),
             "countries.html": build_countries(all_st, lists, extras)}
    for s in all_st:
        pages[f"countries/{s['slug']}.html"] = build_country(s, all_st, lists)
    for rel, text in pages.items():
        write(rel, text)

    write("404.html", page("404.html", "Page not found | RedotPay Referral Code", "Page not found.",
                           f"<h1>Page not found</h1><p>Looking for the RedotPay referral code? It's <b>{e(CODE)}</b>.</p>{codebox()}",
                           noindex=True))
    STATE["seen"].pop("404.html", None)
    write("site.webmanifest", json.dumps({"name": SITE_NAME, "short_name": "RedotPay code", "start_url": "/", "display": "browser",
                                          "background_color": "#0a0c14", "theme_color": "#0a0c14",
                                          "icons": [{"src": "/icon-192.png", "sizes": "192x192", "type": "image/png"},
                                                    {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png"}]}))
    write(f"{INDEXNOW_KEY}.txt", INDEXNOW_KEY)
    write("favicon.svg", FAVICON)
    write("CNAME", DOMAIN + "\n")
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")

    order = ["index.html", "countries.html", "fees.html", "sign-up.html", "virtual-vs-physical-card.html", "referral-program.html"]
    order += sorted(p for p in pages if p.startswith("countries/"))
    prio = {"index.html": "1.0", "countries.html": "0.9", "fees.html": "0.9", "sign-up.html": "0.8"}
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"<url><loc>{canonical(p)}</loc><lastmod>{STATE['seen'][p]['date']}</lastmod>"
                    f"<priority>{prio.get(p, '0.7' if '/' not in p else '0.5')}</priority></url>\n" for p in order)
          + "</urlset>\n")
    changed = [canonical(p) for p in order if STATE["seen"][p]["date"] == STATE["today"]
               and STATE["lastmod"].get(p, {}).get("hash") != STATE["seen"][p]["hash"]]
    write("urls.txt", "\n".join(canonical(p) for p in order) + "\n")
    write("changed-urls.txt", "\n".join(changed) + ("\n" if changed else ""))  # for the IndexNow ping in CI
    with open(LASTMOD, "w") as f:
        json.dump(STATE["seen"], f, indent=1, sort_keys=True)

    n = {c: sum(s["color"] == c for s in all_st) for c in ("ok", "warn", "bad")}
    lines = [f"# RedotPay referral code: {CODE}", "",
             f"> Unofficial site. RedotPay is a crypto-funded payment card app. Enter referral code {CODE} in 'Referral Code (Optional)' "
             f"on the app's login screen, or sign up at {LINK}. Every new user gets a 5 USDs sign-up reward (spending only, 30 days); "
             "the code adds no discount. Virtual card 10 USD, physical card 100 USD, no monthly fees.", "",
             "## Pages", "",
             f"- [Fees and limits]({BASE}/fees)", f"- [Sign-up guide]({BASE}/sign-up)",
             f"- [Virtual vs physical card]({BASE}/virtual-vs-physical-card)", f"- [Referral program]({BASE}/referral-program)",
             f"- [Supported countries]({BASE}/countries): {n['ok']} fully available, {n['warn']} limited, {n['bad']} not available "
             f"(checked {STATE['checked']})", "",
             "## Country status", ""]
    lines += [f"- [{s['name']}]({BASE}/countries/{s['slug']}): {s['verdict']}" for s in all_st]
    write("llms.txt", "\n".join(lines) + "\n")

    print(f"built {len(pages)} pages ({'live' if live else 'saved'} facts, checked {STATE['checked']}); "
          f"{len(changed)} changed URLs; countries ok/limited/none = {n['ok']}/{n['warn']}/{n['bad']}; "
          f"list entries without a page: {extras}", file=sys.stderr)


if __name__ == "__main__":
    main()
