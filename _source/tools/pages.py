"""Writes the design pages (_source/design/*.dc.html) in The Cut brand (petrol, coral, Archivo).

    python3 _source/tools/pages.py

Every page shares one stylesheet (CSS), one header and one footer. The logo is the supplied outlined SVG
(_source/logos), placed inline so it renders in the design canvas too. Copy the pages to the canvas's
project/site/ folder after a change, so the two match.
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "design")
LOGOS = os.path.join(HERE, "..", "logos")

PETROL, OCEAN, CORAL, GLACIER, SAND, PAPER = "#153541", "#285566", "#E28B72", "#AFDCE1", "#E7D2B6", "#F5F3EF"
LINE = "#D5DADA"

FONTS_LINK = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
              '<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@400;500;700;800&family=Archivo+Black'
              '&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">')

CSS = f"""
body{{margin:0;background:{PAPER}}}
a{{color:{PETROL}}}a:hover{{color:{OCEAN}}}
.ce{{background:{PAPER};color:{PETROL};font-family:'Archivo',Arial,Helvetica,sans-serif;font-weight:400;font-size:18px;line-height:1.6;overflow-x:hidden}}
.ce *{{box-sizing:border-box}}
.wrap{{max-width:1280px;margin:0 auto;padding:0 clamp(20px,5vw,72px)}}
.narrow{{max-width:860px;margin:0 auto;padding:0 clamp(20px,5vw,72px)}}
.serif{{font-family:'Archivo',Arial,sans-serif;font-weight:800}}
.eyebrow{{margin:0;font-family:'IBM Plex Mono',monospace;font-size:13px;font-weight:500;letter-spacing:0.08em;text-transform:uppercase;line-height:1.5;color:{OCEAN}}}
.display{{margin:0;font-family:'Archivo Black','Archivo',Arial,sans-serif;font-weight:400;font-size:clamp(42px,6.4vw,88px);line-height:1.02;letter-spacing:-0.03em;text-wrap:balance}}
.h2{{margin:0;font-family:'Archivo',Arial,sans-serif;font-weight:800;font-size:clamp(32px,4.2vw,56px);line-height:1.05;letter-spacing:-0.02em;text-wrap:balance}}
.h3{{margin:0;font-family:'Archivo',Arial,sans-serif;font-weight:800;font-size:24px;line-height:1.2;letter-spacing:-0.01em}}
.dot{{color:{CORAL}}}
.lead{{margin:0;font-size:clamp(18px,1.6vw,21px);line-height:1.55;max-width:34em}}
.muted{{color:{OCEAN}}}
.btn{{display:inline-flex;align-items:center;justify-content:center;min-height:52px;padding:14px 28px;border-radius:2px;background:{CORAL};color:{PETROL};border:2px solid {CORAL};text-decoration:none;font-family:'Archivo',Arial,sans-serif;font-size:16px;font-weight:700;line-height:1.25;cursor:pointer}}
.btn:hover{{background:{PETROL};border-color:{PETROL};color:{PAPER}}}
.btn-line{{background:transparent;border-color:{PETROL};color:{PETROL}}}.btn-line:hover{{background:{PETROL};color:{PAPER}}}
.dark a.btn,.pagehead a.btn{{color:{PETROL}}}
.dark .btn:hover,.dark a.btn:hover{{background:{PAPER};border-color:{PAPER};color:{PETROL}}}
.dark .btn-line,.dark a.btn-line{{background:transparent;border-color:{PAPER};color:{PAPER}}}
.btns{{display:flex;flex-wrap:wrap;gap:14px;align-items:center}}
.cut{{display:block;height:3px;background:{CORAL};border:0;margin:0}}
.top{{background:{PAPER};border-bottom:1px solid {LINE}}}
.top .wrap{{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:14px 32px;padding-top:16px;padding-bottom:16px}}
.logo{{display:inline-flex;text-decoration:none;line-height:0}}.logo svg{{display:block;width:150px;height:auto}}
.nav{{display:flex;flex-wrap:wrap;align-items:center;gap:4px 28px;font-size:16px;font-weight:500}}
.nav a{{text-decoration:none;padding:10px 0}}.nav a:hover{{text-decoration:underline;text-decoration-color:{CORAL};text-decoration-thickness:3px;text-underline-offset:8px}}
.nav a.btn{{padding:12px 22px;min-height:48px}}.nav a.btn:hover{{text-decoration:none}}
.mnav{{display:none}}.mnav summary{{list-style:none;cursor:pointer;display:inline-flex;align-items:center;min-height:48px;padding:10px 18px;border:2px solid {PETROL};border-radius:2px;font-weight:700;font-size:16px}}
.mnav summary::-webkit-details-marker{{display:none}}.mnav .x{{display:none}}.mnav[open] .x{{display:inline}}.mnav[open] .o{{display:none}}
.mside{{display:flex;gap:10px;align-items:center}}
.mnav ul{{list-style:none;margin:12px 0 4px;padding:0;border-top:3px solid {CORAL}}}
.mnav li a{{display:block;padding:14px 2px;border-bottom:1px solid {LINE};text-decoration:none;font-weight:800;font-size:22px}}
.mcta{{display:none}}
.mnav[open]{{position:static}}.mnav[open] nav{{position:absolute;left:0;right:0;top:100%;background:{PAPER};padding:0 clamp(20px,5vw,72px) 16px;z-index:20;border-bottom:1px solid {LINE}}}
.top{{position:relative}}
@media (max-width:980px){{.nav{{display:none}}.mnav{{display:block}}.ce a.mcta{{display:inline-flex}}.logo svg{{width:128px}}}}
@media (max-width:420px){{.ce a.mcta{{padding:10px 14px;font-size:15px}}.top .wrap{{gap:10px}}.logo svg{{width:112px}}}}
.band{{padding:clamp(72px,9vw,128px) 0}}.band-s{{padding:clamp(56px,7vw,96px) 0}}
.dark{{background:{PETROL};color:{PAPER}}}.dark a{{color:{PAPER}}}.dark .eyebrow,.dark .muted{{color:{GLACIER}}}
.glacier{{background:{GLACIER}}}.sand{{background:{SAND}}}.glacier .eyebrow,.sand .eyebrow,.glacier .muted,.sand .muted{{color:{PETROL}}}
.hero{{padding:clamp(56px,8vw,112px) 0}}
.hero-grid{{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,0.95fr);gap:clamp(40px,5vw,80px);align-items:center}}
@media (max-width:900px){{.hero-grid{{grid-template-columns:1fr}}}}
.pagehead{{padding:clamp(64px,8vw,112px) 0 clamp(56px,6vw,88px);background:{PETROL};color:{PAPER}}}
.pagehead .eyebrow{{color:{GLACIER}}}.pagehead .display{{margin-top:18px;font-size:clamp(40px,5.6vw,76px)}}.pagehead .lead{{margin-top:24px;color:{PAPER}}}
.pagehead a{{color:{PAPER}}}
.pagehead .cut{{width:120px;margin-top:32px}}
.photo{{position:relative;background:#2A3C43;color:{GLACIER};display:flex;align-items:flex-end;padding:18px;font-family:'IBM Plex Mono',monospace;font-size:13px;letter-spacing:0.04em;line-height:1.5;overflow:hidden}}
.split{{position:absolute;left:0;right:0;height:3px;background:{CORAL};z-index:1}}
.phtag{{position:absolute;left:12px;top:12px;z-index:2;background:rgba(21,53,65,0.82);color:{PAPER};font-family:'IBM Plex Mono',monospace;font-size:11px;letter-spacing:0.06em;text-transform:uppercase;padding:5px 8px;line-height:1.3}}
.ph{{position:relative;overflow:hidden}}.ph img{{display:block;width:100%;height:100%;object-fit:cover}}
.facts{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(190px,100%),1fr));gap:20px}}
.fact{{display:flex;flex-direction:column;gap:14px;background:{PAPER};padding:28px 24px 30px;border-bottom:3px solid {CORAL}}}.fact i{{display:flex;align-items:center;justify-content:center;width:64px;height:64px;background:{PETROL}}}.fact b{{display:block;font-weight:800;font-size:24px;line-height:1.15;letter-spacing:-0.01em}}.fact span{{display:block;font-size:16px;line-height:1.5}}
.steps{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(240px,100%),1fr));gap:40px 32px}}
.step{{border-top:3px solid {CORAL};padding-top:18px}}.step .eyebrow{{margin-bottom:10px}}
.ticks{{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:14px}}
.ticks li{{display:flex;gap:14px;align-items:flex-start;line-height:1.5}}.ticks svg{{flex:0 0 auto;margin-top:4px}}
.two{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(400px,100%),1fr));gap:48px clamp(40px,6vw,96px);align-items:center}}
.row{{display:grid;grid-template-columns:minmax(0,0.9fr) minmax(0,1.6fr);gap:20px 64px;padding:56px 0;border-top:1px solid {LINE}}}
.row:last-child{{border-bottom:1px solid {LINE}}}.row p{{margin:0 0 14px}}.row p:last-child{{margin:0}}
@media (max-width:760px){{.row{{grid-template-columns:1fr;padding:40px 0}}}}
.faq details{{border-top:1px solid {LINE}}}.faq details:last-child{{border-bottom:1px solid {LINE}}}
.faq summary{{list-style:none;cursor:pointer;display:flex;justify-content:space-between;align-items:center;gap:24px;padding:22px 0;font-weight:700;font-size:clamp(19px,2vw,22px);line-height:1.35}}
.faq summary::-webkit-details-marker{{display:none}}.faq summary svg{{flex:0 0 auto;transition:transform .2s}}.faq details[open] summary svg{{transform:rotate(45deg)}}
.faq details p{{margin:0 0 24px;max-width:42em}}
.form{{display:flex;flex-direction:column;gap:22px}}
.form fieldset{{border:0;margin:0;padding:0;display:flex;flex-direction:column;gap:16px}}
.form legend{{padding:0;margin:0 0 4px;font-weight:800;font-size:24px;line-height:1.2}}
.field{{display:flex;flex-direction:column;gap:7px;font-size:16px;font-weight:700}}
.field input,.field select,.field textarea{{font:inherit;font-weight:400;font-size:17px;color:{PETROL};background:#FFFFFF;border:2px solid #8FA3A9;border-radius:2px;padding:12px 14px;min-height:52px;width:100%}}
.field input:focus,.field select:focus,.field textarea:focus{{border-color:{PETROL};outline:3px solid {GLACIER};outline-offset:0}}
.pair{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(240px,100%),1fr));gap:16px;align-items:end}}
.choice{{display:flex;gap:14px;align-items:flex-start;padding:16px 18px;border:2px solid #8FA3A9;border-radius:2px;background:#FFFFFF;cursor:pointer;font-size:16px;line-height:1.45}}
.choice input{{width:20px;height:20px;margin:2px 0 0;accent-color:{PETROL};flex:0 0 auto}}.choice b{{display:block;font-weight:700}}.choice span span{{display:block;color:{OCEAN};font-size:15px}}
.tick{{display:flex;gap:12px;align-items:flex-start;font-size:16px;line-height:1.5;cursor:pointer}}.tick input{{width:20px;height:20px;margin:2px 0 0;accent-color:{PETROL};flex:0 0 auto}}
.panel{{background:#FFFFFF;border-top:3px solid {CORAL};padding:32px}}
.price{{font-family:'Archivo Black','Archivo',Arial,sans-serif;font-size:clamp(72px,10vw,128px);line-height:0.95;letter-spacing:-0.04em}}
.foot{{background:{PETROL};color:{PAPER};border-top:3px solid {CORAL}}}.foot a{{color:{PAPER}}}.foot a.btn{{color:{PETROL}}}.foot a.btn:hover{{background:{PAPER};border-color:{PAPER}}}
.foot .wrap{{padding-top:72px;padding-bottom:56px;display:flex;flex-wrap:wrap;justify-content:space-between;gap:40px 56px}}
.foot .logo svg{{width:170px}}
.foot nav{{display:grid;grid-template-columns:repeat(2,minmax(140px,auto));gap:0 40px;line-height:44px;font-size:16px}}.foot nav a{{text-decoration:none}}.foot nav a:hover{{text-decoration:underline}}
.foot p{{margin:0;font-size:14px;color:{GLACIER}}}
.mono{{font-family:'IBM Plex Mono',monospace;font-size:14px;letter-spacing:0.02em}}
a:focus-visible,button:focus-visible,summary:focus-visible,input:focus-visible,select:focus-visible,textarea:focus-visible{{outline:3px solid {PETROL};outline-offset:4px}}
.dark a:focus-visible,.dark button:focus-visible,.foot a:focus-visible,.pagehead a:focus-visible{{outline-color:{PAPER}}}
""".strip()


def svg(name, uid):
    """The supplied logo file, inline. Its clipPath id is made unique for each use on a page."""
    s = open(os.path.join(LOGOS, name + ".svg")).read()
    s = re.sub(r"<\?xml[^>]*>", "", s).strip()
    s = s.replace('id="splice"', f'id="splice-{uid}"').replace("url(#splice)", f"url(#splice-{uid})")
    s = s.replace('role="img"', 'role="img" aria-label="The Content Edit"', 1)
    return s


def logo(dark=False, href="Home.dc.html", uid="h"):
    mark = svg("tce-stacked-reversed" if dark else "tce-stacked-petrol", uid)
    if href:
        return f'<a class="logo" href="{href}" aria-label="The Content Edit, home">{mark}</a>'
    return f'<span class="logo">{mark}</span>'


NAV = [("Edit.dc.html", "The Edit"), ("HowItWorks.dc.html", "How it works"), ("Watch.dc.html", "Watch"),
       ("Pricing.dc.html", "Pricing"), ("FAQ.dc.html", "FAQs")]


def header():
    links = "".join(f'<a href="{h}">{t}</a>' for h, t in NAV)
    mob = "".join(f'<li><a href="{h}">{t}</a></li>' for h, t in
                  [("Home.dc.html", "Home")] + NAV + [("Creators.dc.html", "For content creators"), ("Contact.dc.html", "Contact")])
    return (f'<header class="top"><div class="wrap">{logo()}'
            f'<nav class="nav" aria-label="Main">{links}<a class="btn" href="Order.dc.html">Order your film</a></nav>'
            f'<div class="mside"><a class="btn mcta" href="Order.dc.html">Order</a>'
            f'<details class="mnav"><summary><span class="o">Menu</span><span class="x">Close</span></summary>'
            f'<nav aria-label="Main, small screens"><ul>{mob}</ul></nav></details></div></div></header>')


def footer():
    links = [("Edit.dc.html", "The Edit"), ("HowItWorks.dc.html", "How it works"), ("Watch.dc.html", "Watch"), ("Pricing.dc.html", "Pricing"),
             ("FAQ.dc.html", "FAQs"), ("Creators.dc.html", "For content creators"), ("/guides", "Guides"), ("Contact.dc.html", "Contact"),
             ("Terms.dc.html", "Terms"), ("Privacy.dc.html", "Privacy")]
    nav = "".join(f'<a href="{h}">{t}</a>' for h, t in links)
    return (f'<footer class="foot"><div class="wrap"><div style="display: flex; flex-direction: column; gap: 22px; max-width: 360px">{logo(True, None, "f")}'
            f'<p style="font-size: 16px; color: {PAPER}">Made to be watched, not scrolled.</p>'
            f'<a class="btn" href="Order.dc.html" style="align-self: flex-start">Order your film</a></div>'
            f'<div style="display: flex; flex-direction: column; gap: 18px"><nav aria-label="Footer">{nav}</nav>'
            f'<p>© 2026 The Content Edit · run by Northern Education Videos Limited, company 13932342</p></div></div></footer>')


def page(title, desc, body, h):
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<title>{title}</title>
<meta name="description" content="{desc}">
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
{FONTS_LINK}
<style>
{CSS}
</style>
</helmet>
<div class="ce">
{header()}
{body}
{footer()}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1440,"height":{h}}}}}'>
class Component extends DCLogic {{
  renderVals() {{
    return {{}};
  }}
}}
</script>
</body>
</html>
"""


def tick(color=CORAL):
    return (f'<svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><path d="M2.5 9.5 L7 14 L15.5 4" fill="none" '
            f'stroke="{color}" stroke-width="2.6" stroke-linecap="square"></path></svg>')


def ticks(items, color=CORAL):
    return '<ul class="ticks">' + "".join(f"<li>{tick(color)}<span>{i}</span></li>" for i in items) + "</ul>"


def head_band(eyebrow, h1, lead):
    return (f'<section class="pagehead"><div class="wrap"><p class="eyebrow">{eyebrow}</p>'
            f'<h1 class="display">{h1}</h1><p class="lead">{lead}</p><span class="cut" aria-hidden="true"></span></div></section>')


PH = "https://contentedit.co.uk/assets/ph-"   # placeholder images (generated, black and white) until Adam has real stills
TAG = '<span class="phtag">Placeholder image</span>'


def photo(label, ratio="16 / 9", split="58%", extra="", img=None):
    """A wedding still. Until real, permission-cleared photos arrive, a labelled placeholder image fills it.
    The coral line is the brand's editing cut."""
    pic = (f'<img src="{PH}{img}.jpg" alt="Placeholder image: {label}" loading="lazy" '
           f'style="position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover">' + TAG) if img else f'<span style="position: relative">{label}</span>'
    return (f'<div class="photo" data-picture-slot style="aspect-ratio: {ratio}; width: 100%; {extra}">{pic}'
            f'<span class="split" aria-hidden="true" style="top: {split}"></span></div>')


PLUS = (f'<svg width="22" height="22" viewBox="0 0 22 22" aria-hidden="true"><path d="M11 3 V19 M3 11 H19" stroke="{PETROL}" '
        f'stroke-width="2.4"></path></svg>')

INCLUDED = ["One main wedding film from your clips", "Vows and speeches, with their original sound",
            "Portrait and landscape clips in one frame", "An MP4 download, stored for 6 months",
            "One round of small changes within 14 days", "A full refund if your footage can't be used"]


def transformation():
    """Portrait clips on the left, one widescreen film on the right (a portrait clip kept whole between black sides), joined by the coral cut."""
    clips = "".join(f'<div class="ph" style="aspect-ratio: 9 / 16; flex: 1 1 0"><img src="{PH}{k}.jpg" alt="Placeholder image: a portrait phone clip" loading="lazy"></div>'
                    for k in ("confetti", "speech", "rings"))
    return (f'<div style="display: grid; grid-template-columns: minmax(0, 0.8fr) 48px minmax(0, 1.6fr); gap: 16px; align-items: center">'
            f'<figure style="margin: 0"><div class="ph" style="display: flex; gap: 8px; overflow: visible">{clips}</div>'
            f'<figcaption class="eyebrow" style="margin-top: 14px">Before · separate clips</figcaption></figure>'
            f'<span class="cut" aria-hidden="true"></span>'
            f'<figure style="margin: 0"><div class="ph" style="aspect-ratio: 16 / 9; background: #000000; display: flex; justify-content: center">'
            f'<img src="{PH}speech.jpg" alt="Placeholder image: a portrait clip inside the widescreen film" loading="lazy" style="width: auto; height: 100%; aspect-ratio: 9 / 16">{TAG}</div>'
            f'<figcaption class="eyebrow" style="margin-top: 14px">After · one film, portrait clips kept whole</figcaption></figure></div>')


def film_slot(label, img="first-dance"):
    return (f'<div class="ph" style="aspect-ratio: 16 / 9; background: #0E242C">'
            f'<img src="{PH}{img}.jpg" alt="Placeholder image: {label}" loading="lazy" style="position: absolute; inset: 0; opacity: 0.85">{TAG}'
            f'<div style="position: absolute; inset: 0; display: flex; align-items: center; justify-content: center">'
            f'<span style="width: 76px; height: 76px; border-radius: 50%; background: {CORAL}; display: flex; align-items: center; justify-content: center">'
            f'<svg width="24" height="28" viewBox="0 0 24 28" aria-hidden="true"><path d="M3 2 L22 14 L3 26 Z" fill="{PETROL}"></path></svg></span></div></div>')


FACT_ICONS = {
    "price": '<path d="M5 17 L17 5 H27 V15 L15 27 Z"></path><circle cx="22" cy="10" r="2"></circle>',
    "clock": '<circle cx="16" cy="16" r="11"></circle><path d="M16 9 V16 L21 19"></path>',
    "voice": '<rect x="12" y="4" width="8" height="14" rx="4"></rect><path d="M8 15 a8 8 0 0 0 16 0 M16 23 V28 M11 28 H21"></path>',
    "film": '<rect x="4" y="6" width="24" height="16"></rect><path d="M16 10 V17 M12.5 13.5 L16 17 L19.5 13.5 M11 27 H21"></path>',
    "send": '<path d="M16 28 C16 28 7 19 7 12.5 a9 9 0 0 1 18 0 C25 19 16 28 16 28 Z"></path><circle cx="16" cy="12.5" r="3"></circle>',
}
WHAT_ICONS = {
    "you": '<rect x="9" y="3" width="14" height="26" rx="3"></rect><path d="M16 21 V9 M11.5 13.5 L16 9 L20.5 13.5"></path>',
    "we": '<path d="M4 16 H28"></path><rect x="4" y="6" width="24" height="20"></rect><path d="M11 6 V26 M21 6 V26"></path>',
    "get": '<rect x="4" y="7" width="24" height="15"></rect><path d="M14 11.5 V17.5 L19 14.5 Z M11 27 H21"></path>',
}
WHAT = [("you", "You send", "The original clips your wedding content creator gave you, by link or on a USB stick."),
        ("we", "We edit", "We put every clip in the order of the day, tidy each one and build one film."),
        ("get", "You receive", "One wedding film with your vows and speeches, as an MP4 to download and keep.")]


def what_html():
    return "".join(f'<div class="fact" style="background: #FFFFFF"><i aria-hidden="true"><svg width="34" height="34" viewBox="0 0 32 32"><g fill="none" stroke="{PAPER}" '
                   f'stroke-width="2.2" stroke-linejoin="round">{WHAT_ICONS[k]}</g></svg></i><b>{t}</b><span>{d}</span></div>' for k, t, d in WHAT)


FACTS = [("price", "[YOUR PRICE]", "One fixed price, paid when you order"), ("clock", "Under a week", "From your complete footage"),
         ("voice", "Vows and speeches", "Included, with their original sound"), ("film", "16:9 MP4", "To download, stored for 6 months"),
         ("send", "UK-wide", "Send by link, or post a USB stick")]


def facts_html():
    return "".join(f'<div class="fact"><i aria-hidden="true"><svg width="34" height="34" viewBox="0 0 32 32"><g fill="none" stroke="{PAPER}" '
                   f'stroke-width="2.2" stroke-linejoin="round">{FACT_ICONS[k]}</g></svg></i><b>{t}</b><span>{d}</span></div>' for k, t, d in FACTS)


# ---------------------------------------------------------------- Home

def home():
    steps = [("Step 1", "Order", "Add your names and wedding date, then pay the fixed price."),
             ("Step 2", "Send footage", "Share the original files by WeTransfer or Dropbox, or post a USB stick."),
             ("Step 3", "We edit", "We put every clip in order and build one film, with your vows and speeches."),
             ("Step 4", "Watch together", "Your film arrives in under a week from your complete footage.")]
    sh = "".join(f'<div class="step"><p class="eyebrow">{a}</p><h3 class="h3">{t}</h3><p style="margin: 10px 0 0">{p}</p></div>' for a, t, p in steps)
    qs = [("What is The Content Edit?", "A UK wedding film editing service. We edit the clips from your wedding content creator into one film."),
          ("Do you film our wedding?", "No. We edit the wedding footage you send to us."),
          ("Can I send portrait footage?", "Yes. Portrait clips keep their framing, with black at the sides, so nothing is cropped."),
          ("How long does it take?", "Your film arrives in under a week once we have the complete footage."),
          ("My wedding was years ago. Can I still order?", "Yes, as long as you still have the original footage.")]
    qh = "".join(f"<details><summary>{q}{PLUS}</summary>\n<p>{a}</p></details>" for q, a in qs)
    body = f"""<section class="hero dark"><div class="wrap hero-grid">
  <div style="display: flex; flex-direction: column; gap: 26px">
    <h1 class="eyebrow">Wedding content, edited into one film</h1>
    <p class="display">Your wedding. Beyond the camera roll<span class="dot">.</span></p>
    <p class="lead">We turn the clips captured by your wedding content creator into a complete film you can watch together.</p>
    <div class="btns" style="margin-top: 6px"><a class="btn" href="Order.dc.html">Order your film</a><a class="btn btn-line" href="Watch.dc.html">See an example</a></div>
  </div>
  {photo("a couple outside their venue after the ceremony", "4 / 5", "62%", "max-width: 520px; justify-self: end", "hero")}
</div></section>

<section aria-labelledby="what-title" class="band-s"><div class="wrap">
  <div class="two" style="align-items: start">
    <div><p class="eyebrow">What we do</p><h2 id="what-title" class="h2" style="margin-top: 16px">What is The Content Edit<span class="dot">?</span></h2></div>
    <div><p class="lead">The Content Edit is a UK wedding film editing service. We edit the clips from your wedding content creator into one film.</p>
      <p style="margin: 16px 0 0">We don't film weddings. We work with the footage you already have, so you can watch your whole day together.</p></div>
  </div>
  <div class="facts" style="margin-top: 48px">{what_html()}</div>
</div></section>

<section class="band" style="padding-top: 0"><div class="wrap">
  <div class="two" style="align-items: end">
    <div><p class="eyebrow">The transformation</p><h2 class="h2" style="margin-top: 16px">Hundreds of clips. One film<span class="dot">.</span></h2></div>
    <p class="lead">Your content creator caught the moments as they happened. We put them in order, tidy each one and edit them into a film you sit down to watch.</p>
  </div>
  <div style="margin-top: 56px">{transformation()}</div>
</div></section>

<section aria-labelledby="facts-title" class="sand band-s"><div class="wrap">
  <h2 id="facts-title" class="eyebrow">Key facts</h2>
  <p style="margin: 14px 0 40px; max-width: 46em">The Content Edit edits wedding content creator footage into one wedding film, in under a week, for one fixed price of [YOUR PRICE].</p>
  <div class="facts">{facts_html()}
  </div>
</div></section>

<section class="dark band"><div class="wrap two">
  <div>
    <p class="eyebrow">Watch an edit</p>
    <h2 class="h2" style="margin-top: 16px">Made to be watched, not scrolled<span class="dot">.</span></h2>
    <p class="lead" style="margin-top: 22px">No more opening one file after another. Sit down with your partner or family and watch the whole day, in the order it happened.</p>
    <div class="btns" style="margin-top: 32px"><a class="btn" href="Watch.dc.html">Watch the films</a></div>
  </div>
  {film_slot("a first dance from an example film")}
</div></section>

<section class="band"><div class="wrap">
  <p class="eyebrow">How it works</p>
  <h2 class="h2" style="margin-top: 16px">Four steps to your film<span class="dot">.</span></h2>
  <div class="steps" style="margin-top: 52px">{sh}</div>
  <div class="btns" style="margin-top: 48px"><a class="btn btn-line" href="HowItWorks.dc.html">See every step</a></div>
</div></section>

<section class="glacier band"><div class="wrap two" style="align-items: start">
  <div>
    <p class="eyebrow">What you receive</p>
    <h2 class="h2" style="margin-top: 16px">One fixed price<span class="dot">.</span></h2>
    <div class="price" style="margin-top: 28px">[YOUR PRICE]</div>
    <p style="margin: 12px 0 0">Paid once, when you order. No extras.</p>
    <div class="btns" style="margin-top: 30px"><a class="btn" href="Order.dc.html">Order your film</a><a class="btn btn-line" href="Pricing.dc.html">Pricing</a></div>
  </div>
  <div style="font-size: 19px; padding-top: 8px">{ticks(INCLUDED, PETROL)}</div>
</div></section>

<section class="band"><div class="wrap two">
  {photo("editing a wedding film", "4 / 3", "48%", "", "editor")}
  <div>
    <p class="eyebrow">Who edits your film</p>
    <h2 class="h2" style="margin-top: 16px">Edited by an experienced wedding filmmaker<span class="dot">.</span></h2>
    <p class="lead" style="margin-top: 22px">Every film is edited by Adam Chetter, a wedding filmmaker. He watches every clip you send and builds your film by hand, not from a template.</p>
  </div>
</div></section>

<section class="band" style="padding-top: 0"><div class="narrow faq">
  <p class="eyebrow">FAQs</p>
  <h2 class="h2" style="margin: 16px 0 28px">Good to know<span class="dot">.</span></h2>
  {qh}
  <div class="btns" style="margin-top: 32px"><a class="btn btn-line" href="FAQ.dc.html">All FAQs</a></div>
</div></section>

<section class="dark band" style="text-align: center"><div class="narrow">
  <h2 class="display" style="font-size: clamp(40px, 5.6vw, 76px)">Ready to watch your wedding<span class="dot">?</span></h2>
  <div class="btns" style="margin-top: 36px; justify-content: center"><a class="btn" href="Order.dc.html">Order your film</a></div>
  <p class="muted" style="margin: 28px 0 0">Content creator? <a href="Creators.dc.html">Work with us</a>.</p>
</div></section>"""
    return page("Wedding Content Edited Into One Film | The Content Edit",
                "We edit your wedding content creator's clips into one film you can watch together, with vows and speeches. Under a week, UK-wide.",
                body, 6200)


# ---------------------------------------------------------------- The Edit

def edit():
    can = ["Every clip put in the order of the day", "Shaky starts and ends trimmed from each clip", "Unusable shots removed",
           "Vows and speeches played in full, with their original sound", "Sound crossfaded between clips, so it flows",
           "Portrait clips kept whole between black sides", "Titles with your names"]
    cant = ["We can't recreate moments that weren't filmed", "We can't fix sound or picture that wasn't recorded well",
            "We don't film weddings: we edit the footage you send", "The running time depends on how much usable footage there is"]
    cant_h = "".join(f'<li style="display: flex; gap: 14px"><span aria-hidden="true" style="flex: 0 0 18px; height: 3px; background: {PETROL}; margin-top: 13px"></span><span>{c}</span></li>' for c in cant)
    body = (head_band("The Edit", "One film from the clips you already have<span class=\"dot\">.</span>",
                      "What you receive, what we can do with your footage, and what we can't.")
            + f"""<section class="band"><div class="wrap two" style="align-items: start">
  <div><p class="eyebrow">What you receive</p><h2 class="h2" style="margin-top: 16px">One main wedding film<span class="dot">.</span></h2>
    <p class="lead" style="margin-top: 22px">You receive one MP4 in a horizontal frame, which plays on a television, laptop or phone. Your vows and speeches go in with their original sound.</p>
    <p style="margin: 18px 0 0">The running time depends on how much usable footage there is, and how varied it is.</p></div>
  <div style="font-size: 19px; padding-top: 8px">{ticks(INCLUDED)}</div>
</div></section>
<section class="sand band"><div class="wrap two" style="align-items: start">
  <div><p class="eyebrow">What we do</p><h2 class="h2" style="margin-top: 16px">In the edit<span class="dot">.</span></h2><div style="margin-top: 28px; font-size: 18px">{ticks(can, PETROL)}</div></div>
  <div><p class="eyebrow">What we can't do</p><h2 class="h2" style="margin-top: 16px">Being honest<span class="dot">.</span></h2>
    <ul style="margin: 28px 0 0; padding: 0; list-style: none; display: flex; flex-direction: column; gap: 14px; font-size: 18px">{cant_h}</ul></div>
</div></section>
<section class="band"><div class="wrap">
  <p class="eyebrow">Portrait and landscape</p><h2 class="h2" style="margin-top: 16px">Nothing is cropped<span class="dot">.</span></h2>
  <p class="lead" style="margin-top: 20px">Portrait clips sit in the horizontal frame with black at the sides, so faces and moments stay whole.</p>
  <div style="margin-top: 48px">{transformation()}</div>
</div></section>
<section class="dark band-s"><div class="wrap" style="display: flex; flex-wrap: wrap; gap: 24px 48px; align-items: center; justify-content: space-between">
  <h2 class="h2">Scope and delivery<span class="dot">.</span></h2>
  <p style="margin: 0; max-width: 34em">Your film arrives in under a week from your complete footage. It stays on your private film page for 6 months.</p>
  <a class="btn" href="Order.dc.html">Order your film</a>
</div></section>""")
    return page("What's in Your Wedding Film Edit | The Content Edit",
                "One main wedding film from your content creator's clips: vows and speeches with their sound, portrait clips kept whole, MP4 download.", body, 3500)


# ---------------------------------------------------------------- How it works

def how():
    rows = [("Step 1", "Order and payment", ["Tell us both names as they should appear on the film, your email and your wedding date.",
                                             "The full price is paid when you order, before you send any footage. Once payment is confirmed, we email your order reference and a link to your private order page."]),
            ("Step 2", "Sending your footage", ["Please send every original clip your content creator gave you. If you have the full vows and speeches, include those too.",
                                                "You can paste a WeTransfer or Dropbox link on your order page. If a link runs out, simply add a new one there.",
                                                "You can also post the files on a USB stick. Your order page shows the address, and you just add a note with your order reference."]),
            ("Step 3", "Checking your footage", ["First, we check that everything downloads and the sound is usable. We also look at how much of the day is covered.",
                                                 "If something is missing, we'll email to tell you exactly what we need. Your film is then ready in under a week.",
                                                 "If the footage can't be made into a film, we refund the full amount. You'll receive an email once the refund has gone through."]),
            ("Step 4", "Your film", ["You receive one main wedding film. The running time depends on how much usable footage there is, and how varied it is.",
                                     "Your vows and speeches go into the main film with their original sound. Portrait clips sit in a horizontal frame with black at the sides, so nothing is cropped.",
                                     "The film comes as one MP4, which plays on a television, laptop or phone."]),
            ("Step 5", "Delivery and changes", ["Your film arrives in under a week once we have the complete footage. We email a secure link to your private film page.",
                                                "We store your files for 6 months, and you can download them from there at any time. After that, the page closes, so please keep a copy somewhere safe.",
                                                "One round of small changes is included, such as a spelling correction or a swapped clip. Please send them together within 14 days of delivery."])]
    rh = "".join(f'<section class="row"><div><p class="eyebrow">{n}</p><h2 class="h2" style="margin-top: 10px; font-size: clamp(28px, 3.2vw, 40px)">{t}<span class="dot">.</span></h2></div><div>'
                 + "".join(f"<p>{p}</p>" for p in ps) + "</div></section>" for n, t, ps in rows)
    body = (head_band("How it works", "How we edit your wedding footage<span class=\"dot\">.</span>",
                      "How your wedding content creator footage becomes one wedding film, from ordering to the day it arrives. We email you at each stage.")
            + f'<div class="band"><div class="wrap">{rh}</div></div>'
            + '<section class="dark band-s" style="text-align: center"><div class="narrow"><h2 class="h2">Ready when you are<span class="dot">.</span></h2>'
              '<div class="btns" style="margin-top: 30px; justify-content: center"><a class="btn" href="Order.dc.html">Order your film</a>'
              '<a class="btn btn-line" href="FAQ.dc.html">Read the FAQs</a></div></div></section>')
    return page("How We Edit Your Wedding Footage | The Content Edit",
                "Order, send your original clips by link or USB, and get one wedding film in under a week. Vows, speeches and one round of changes included.",
                body, 3900)


# ---------------------------------------------------------------- Watch

def watch():
    figs = "".join(f'<figure style="margin: 0">{film_slot(f"example film {i}", ("first-dance", "hero")[i - 1])}'
                   f'<figcaption style="margin-top: 14px"><b>[First names] · [Venue]</b><span class="muted" style="display: block; font-size: 15px">'
                   f'Clips by [content creator, credited with their permission]</span></figcaption></figure>' for i in (1, 2))
    body = (head_band("Watch the films", "Before and after<span class=\"dot\">.</span>",
                      "Phone clips from a wedding content creator, and the same wedding as one film. Examples appear here once couples agree to share them.")
            + f"""<section class="band"><div class="wrap">{transformation()}</div></section>
<section class="dark band"><div class="wrap">
  <p class="eyebrow">Example films</p><h2 class="h2" style="margin-top: 16px">Watch an edit<span class="dot">.</span></h2>
  <div style="margin-top: 48px; display: grid; grid-template-columns: repeat(auto-fit, minmax(min(420px, 100%), 1fr)); gap: 40px">{figs}</div>
</div></section>
<section class="band"><div class="narrow">
  <p class="eyebrow">What changes in the edit</p><h2 class="h2" style="margin-top: 16px">From clips to a film<span class="dot">.</span></h2>
  <p class="lead" style="margin-top: 22px">The clips go into the order they were filmed, with the start and end of each one tidied. Portrait clips keep their framing between black sides, so nothing is cropped. Vows and speeches play in full, with their original sound.</p>
  <div class="btns" style="margin-top: 32px"><a class="btn" href="Order.dc.html">Order your film</a></div>
</div></section>""")
    return page("Wedding Film Examples, Before and After | The Content Edit",
                "See phone clips from a wedding content creator turned into one wedding film, before and after.", body, 3000)


# ---------------------------------------------------------------- Pricing

def pricing():
    body = (head_band("Pricing", "One film. One fixed price<span class=\"dot\">.</span>",
                      "No packages and no extras. You pay once, when you order.")
            + f"""<section class="band"><div class="wrap two" style="align-items: start">
  <div class="panel" style="padding: 40px">
    <p class="eyebrow">Wedding film edit</p>
    <div class="price" style="margin-top: 18px">[YOUR PRICE]</div>
    <p style="margin: 12px 0 28px">Paid once, when you order</p>
    <div class="btns"><a class="btn" href="Order.dc.html">Order your film</a></div>
    <p class="muted" style="margin: 22px 0 0; font-size: 15px">Full refund if your footage can't be used.</p>
  </div>
  <div><h2 class="h2">What's included<span class="dot">.</span></h2><div style="margin-top: 28px; font-size: 19px">{ticks(INCLUDED)}</div></div>
</div></section>
<section class="sand band-s"><div class="wrap two" style="align-items: start">
  <div><p class="eyebrow">Good to know</p><h2 class="h2" style="margin-top: 16px">The details<span class="dot">.</span></h2></div>
  <div style="display: flex; flex-direction: column; gap: 16px">
    <p style="margin: 0">Your film arrives in under a week once we have the complete footage.</p>
    <p style="margin: 0">The running time depends on how much usable footage there is, and how varied it is.</p>
    <p style="margin: 0">We store your files for 6 months, and you can download them at any time in that period.</p>
  </div>
</div></section>""")
    return page("Wedding Film Edit Price | The Content Edit",
                "One fixed price for your wedding film edit, paid when you order. Vows and speeches, MP4 download and one round of changes included.", body, 2500)


# ---------------------------------------------------------------- Creators

def creators():
    body = (head_band("For content creators", "Your clips, as a film<span class=\"dot\">.</span>",
                      "Your couples already love the clips you capture. We can turn them into a film, in one of two ways.")
            + f"""<section class="band"><div class="wrap" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(400px, 100%), 1fr)); gap: 56px clamp(40px, 6vw, 96px)">
  <div style="border-top: 3px solid {CORAL}; padding-top: 28px"><p class="eyebrow">Route 1</p><h2 class="h2" style="margin-top: 12px">Refer your couples<span class="dot">.</span></h2>
    <p style="margin: 18px 0 0">You share your own referral link or code. Your couple orders and pays on this site, and we deliver the film to them directly.</p>
    <p style="margin: 14px 0 0">You earn a referral fee of [REFERRAL FEE] on each qualifying order. There's nothing else for you to manage.</p></div>
  <div style="border-top: 3px solid {CORAL}; padding-top: 28px"><p class="eyebrow">Route 2</p><h2 class="h2" style="margin-top: 12px">Offer it under your own name<span class="dot">.</span></h2>
    <p style="margin: 18px 0 0">You sell the film as part of your own service and pay us an agreed trade rate. We edit it from your footage.</p>
    <p style="margin: 14px 0 0">The finished MP4 comes back to you, without our name on it. You deliver it to your couple in your own way.</p></div>
</div></section>
<section class="glacier band"><div class="wrap two" style="align-items: start">
  <div><p class="eyebrow">Let's talk</p><h2 class="h2" style="margin-top: 16px">Become a partner<span class="dot">.</span></h2>
    <p class="lead" style="margin-top: 20px">Tell us a little about your business. We'll reply by email with the details for your chosen route.</p></div>
  <form class="form">
    <div class="pair"><label class="field">Your name<input type="text" name="name" required autocomplete="name"></label>
    <label class="field">Business name<input type="text" name="business" required autocomplete="organization"></label></div>
    <label class="field">Email address<input type="email" name="email" required autocomplete="email"></label>
    <label class="field">Which route suits you?<select name="route"><option>Refer my couples</option><option>Under my own name</option><option>I'm not sure yet</option></select></label>
    <label class="field">Portfolio or Instagram link (optional)<input type="url" name="portfolio" placeholder="https://"></label>
    <div><button type="submit" class="btn">Send enquiry</button></div>
  </form>
</div></section>""")
    return page("Editing for Wedding Content Creators | The Content Edit",
                "Refer your couples for a fee, or sell a full wedding film under your own name. We edit; you keep your clients.", body, 2700)


# ---------------------------------------------------------------- FAQs

QA = [("What is The Content Edit?", "The Content Edit is a UK wedding film editing service. We edit the clips from your wedding content creator into one film you can watch together."),
      ("What do you do?", "You send us the original clips from your wedding day. We put them in order, tidy each one and edit them into one film with your vows and speeches. You download it as an MP4."),
      ("Who is it for?", "Couples who had a wedding content creator and now have lots of separate clips. It works for recent weddings and older ones."),
      ("Do you film our wedding?", "No. We edit the wedding footage you send to us."),
      ("My wedding was years ago. Can I still order?", "Yes. You can order after your wedding, as long as you still have the original footage."),
      ("What is wedding content creator footage?", "It's the short phone clips a wedding content creator films through the day, in portrait and landscape. Couples usually get them all as separate files. We edit them into one film."),
      ("Can guests' phone videos go in too?", "Yes, if they're the original files. Send them with your creator's footage and we'll place them in the right part of the day."),
      ("How long will my film be?", "It depends on how much usable footage there is, and how varied it is. Every vow and speech you send is included in full."),
      ("How much does it cost?", "One fixed price of [YOUR PRICE], paid when you order. That covers the film, 6 months of storage to download your files and one round of small changes."),
      ("How do I send my footage?", "After you order, your private order page lets you paste a WeTransfer or Dropbox link. You can also post a USB stick, and the page shows the address."),
      ("What if some of my files are missing?", "We'll email to tell you exactly what we need. The clock starts once we have the complete set."),
      ("What if something wasn't recorded?", "We work with the footage available. We can't recreate moments that weren't captured."),
      ("My transfer link has expired. What now?", "Just add a new link on your order page. You can add extra links there too."),
      ("What will my film look like?", "It's one MP4 in a horizontal frame. Portrait clips keep their framing, with black at the sides. The running time depends on how much usable footage there is."),
      ("Are the vows and speeches included?", "Yes. If they were filmed, they go into the main film with their original sound."),
      ("How long does it take?", "Your film arrives in under a week once we have the complete footage."),
      ("Can I get a refund?", "If your footage can't be made into a film, we refund the full amount. Our booking terms cover everything else."),
      ("Can I ask for changes?", "One round of small changes is included, such as a spelling correction or a swapped clip. Please send them together within 14 days of delivery."),
      ("How long can I download my film?", "We store your files for 6 months from delivery, and your private film page stays open for that time. Please keep a copy somewhere safe.")]


def faq():
    qh = "".join(f"<details><summary>{q}{PLUS}</summary>\n<p>{a}</p></details>" for q, a in QA)
    body = (head_band("FAQs", "Questions about your wedding film<span class=\"dot\">.</span>",
                      "What couples ask before they send us their wedding content creator footage. If yours isn't here, <a href=\"Contact.dc.html\">get in touch</a>.")
            + f'<section class="band"><div class="narrow faq">{qh}</div></section>'
            + '<section class="dark band-s" style="text-align: center"><div class="narrow"><h2 class="h2">Still have a question<span class="dot">?</span></h2>'
              '<div class="btns" style="margin-top: 30px; justify-content: center"><a class="btn" href="Contact.dc.html">Contact us</a>'
              '<a class="btn btn-line" href="Order.dc.html">Order your film</a></div></div></section>')
    return page("Wedding Film Editing FAQs | The Content Edit",
                "Turnaround, formats, missing files, refunds, changes and downloads: answers before you order your wedding film edit.", body, 3200)


# ---------------------------------------------------------------- Order

def order():
    radios = [("wetransfer", "WeTransfer", "Paste a link on your order page", True), ("dropbox", "Dropbox", "Share a folder link instead", False),
              ("usb", "USB stick", "Post it with your order reference", False)]
    rh = "".join(f'<label class="choice"><input type="radio" name="method" value="{v}"{" checked" if on else ""}><span><b>{l}</b><span>{n}</span></span></label>'
                 for v, l, n, on in radios)
    summary = ticks(["One main film from your original clips", "Vows and speeches included", "Delivered in under a week from your complete footage",
                     "Downloadable MP4, stored for 6 months", "One round of minor changes within 14 days"])
    body = (head_band("Order your film", "Order your film<span class=\"dot\">.</span>",
                      "It takes about two minutes. You'll send your footage after payment, so there's nothing to upload yet.")
            + f"""<section class="band"><div class="wrap" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(380px, 100%), 1fr)); gap: 56px clamp(40px, 6vw, 96px); align-items: start">
  <form class="form" style="max-width: 660px">
    <fieldset><legend>Your names</legend>
      <div class="pair"><label class="field">First name, as on the film<input type="text" name="name1" required autocomplete="given-name" placeholder="e.g. Sophie"></label>
      <label class="field">Partner's first name, as on the film<input type="text" name="name2" required placeholder="e.g. Tom"></label></div>
    </fieldset>
    <fieldset><legend>Your details</legend>
      <div class="pair"><label class="field">Email address<input type="email" name="email" required autocomplete="email" placeholder="you@example.com"></label>
      <label class="field">Wedding date<input type="date" name="wedding_date" required></label></div>
    </fieldset>
    <fieldset><legend>How will you send your footage?</legend>
      <p class="muted" style="margin: -6px 0 0; font-size: 15px">You can change this later from your order page.</p>
      {rh}
    </fieldset>
    <label class="field">Creator or discount code (optional)<input type="text" name="referral_code" id="refcode" placeholder="e.g. CREATOR10"></label>
    <div style="display: flex; flex-direction: column; gap: 12px">
      <label class="tick"><input type="checkbox" name="permission" value="yes" required><span>I have permission to supply this footage for editing.</span></label>
      <label class="tick"><input type="checkbox" name="terms" value="yes" required><span>I agree to the <a href="Terms.dc.html">booking terms</a> and <a href="Privacy.dc.html">privacy policy</a>.</span></label>
    </div>
    <div style="display: flex; flex-direction: column; gap: 12px; align-items: flex-start"><button type="submit" class="btn">Continue to secure payment</button>
      <span class="muted" style="font-size: 15px">Card details are handled by our payment provider.</span></div>
  </form>
  <aside class="panel" aria-label="Your order" style="position: sticky; top: 24px">
    <p class="eyebrow">Your order</p>
    <h2 class="h3" style="margin-top: 10px">Wedding film edit</h2>
    <p class="muted" style="margin: 4px 0 24px">For you both</p>
    <div style="font-size: 16px">{summary}</div>
    <span class="cut" aria-hidden="true" style="margin: 28px 0 20px"></span>
    <div style="display: flex; justify-content: space-between; align-items: baseline"><span style="font-weight: 700">Total today</span><span class="price" style="font-size: 48px">[YOUR PRICE]</span></div>
    <p class="muted" style="margin: 14px 0 0; font-size: 15px">Full refund if your footage can't be used.</p>
  </aside>
</div></section>""")
    return page("Order Your Wedding Film Edit | The Content Edit",
                "Order your wedding film edit. Add your names and date, pay, then send your footage. Any wedding date.", body, 2300)


# ---------------------------------------------------------------- Contact

def contact():
    body = (head_band("Contact", "Get in touch<span class=\"dot\">.</span>",
                      "If you've already ordered, please add your order reference so we can find it quickly.")
            + """<section class="band"><div class="wrap two" style="align-items: start">
  <form class="form">
    <div class="pair"><label class="field">Your name<input type="text" name="name" required autocomplete="name"></label>
    <label class="field">Email address<input type="email" name="email" required autocomplete="email"></label></div>
    <label class="field">Order reference (optional)<input type="text" placeholder="TCE-"></label>
    <label class="field">Your message<textarea rows="6" name="message" required></textarea></label>
    <label class="tick"><input type="checkbox" name="consent" value="yes" required><span>I'm happy for you to reply to me by email.</span></label>
    <div><button type="submit" class="btn">Send message</button></div>
  </form>
  <div class="panel"><p class="eyebrow">Email</p><p class="h3" style="margin-top: 10px; overflow-wrap: anywhere"><a href="mailto:hello@contentedit.co.uk">hello@contentedit.co.uk</a></p>
    <p style="margin: 16px 0 0">We reply by email as soon as we can.</p>
    <p class="muted" style="margin: 16px 0 0; font-size: 15px">Quick answers are on the <a href="FAQ.dc.html">FAQs</a> page.</p></div>
</div></section>""")
    return page("Contact The Content Edit", "Questions about your wedding film edit or an order? Send us a message.", body, 1900)


# ---------------------------------------------------------------- the couple's viewing page (a mock-up; the live one is api/film.php)

def film():
    rows = "".join(f'<li style="display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 14px; padding: 18px 0; border-top: 1px solid {LINE}">'
                   f'<div><b style="font-size: 20px">{t}</b><div class="muted mono" style="font-size: 13px">{m}</div></div>'
                   f'<div class="btns"><a class="btn btn-line" href="#" style="min-height: 44px; padding: 8px 18px">Play</a><a class="btn" href="#" style="min-height: 44px; padding: 8px 18px">Download</a></div></li>'
                   for t, m in [("Wedding film", "48:12 · 3.0 GB · MP4"), ("Couple film", "06:40 · 0.6 GB · MP4")])
    body = f"""<section class="dark band-s"><div class="wrap">
  {film_slot("the wedding film playing")}
</div></section>
<section class="band-s"><div class="wrap two" style="align-items: start">
  <div><p class="eyebrow">Your wedding film</p><h1 class="display" style="margin-top: 12px">Sophie and Tom<span class="dot">.</span></h1>
    <h2 class="h3" style="margin-top: 40px">Your 2 films</h2><ul style="list-style: none; margin: 14px 0 0; padding: 0">{rows}</ul>
    <p class="muted" style="font-size: 15px; margin: 18px 0 0">2 films, 3.6 GB in all. Download each one to keep it.</p></div>
  <div class="panel"><p class="eyebrow">Files stored and downloadable until</p><p class="h2" style="margin-top: 10px; font-size: 34px">22 June 2027</p>
    <p class="muted" style="margin: 14px 0 0; font-size: 16px">Please keep a copy somewhere safe. Any questions? Reply to your film email.</p></div>
</div></section>"""
    return page("Your wedding film | The Content Edit", "Your private film page.", body, 1800)


PAGES = [("Home", home), ("Edit", edit), ("HowItWorks", how), ("Watch", watch), ("Pricing", pricing), ("Creators", creators),
         ("FAQ", faq), ("Order", order), ("Contact", contact), ("Film", film)]

if __name__ == "__main__":
    for old in ("Book",):
        p = os.path.join(OUT, old + ".dc.html")
        if os.path.exists(p):
            os.remove(p)
    for name, fn in PAGES:
        open(os.path.join(OUT, name + ".dc.html"), "w").write(fn())
    print("Design pages written:", ", ".join(n for n, _ in PAGES))
