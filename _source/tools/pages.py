"""Writes the six design pages (_source/design/*.dc.html) in the Blush and ink look.

    python3 _source/tools/pages.py

Every page shares one stylesheet (CSS below), one header and one footer, so the site stays consistent.
The same files are copied to the design canvas (project/site/) so the two match.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "design")

IVORY, BLUSH, TINT, ROSE, INK, MUTED, LINE = "#FBF7F2", "#EBD5CF", "#F5E9E5", "#A06D61", "#2E2624", "#6B5E58", "#E6D6CF"

FONTS_LINK = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
              '<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500;1,600'
              '&family=Jost:wght@300;400;500&display=swap" rel="stylesheet">')

CSS = f"""
body{{margin:0;background:{IVORY}}}
a{{color:{INK}}}a:hover{{color:{ROSE}}}
.ce{{background:{IVORY};color:{INK};font-family:'Jost',sans-serif;font-weight:400;font-size:18px;line-height:1.7;overflow-x:hidden}}
.ce *{{box-sizing:border-box}}
.wrap{{max-width:1200px;margin:0 auto;padding:0 28px}}
.narrow{{max-width:820px;margin:0 auto;padding:0 28px}}
.serif{{font-family:'Cormorant Garamond',serif;font-weight:500}}
.it{{font-style:italic}}
.eyebrow{{margin:0;font-size:13px;font-weight:500;letter-spacing:0.28em;text-transform:uppercase;color:{MUTED};line-height:1.6}}
.display{{margin:0;font-family:'Cormorant Garamond',serif;font-weight:500;font-size:clamp(46px,6.4vw,88px);line-height:1.06;letter-spacing:-0.005em}}
.h2{{margin:0;font-family:'Cormorant Garamond',serif;font-weight:500;font-size:clamp(36px,4.6vw,60px);line-height:1.1}}
.h3{{margin:0;font-family:'Cormorant Garamond',serif;font-weight:600;font-size:30px;line-height:1.15}}
.lead{{margin:0;font-size:20px;font-weight:300;line-height:1.7;color:{MUTED};max-width:34em}}
.muted{{color:{MUTED}}}
.btn{{display:inline-flex;align-items:center;justify-content:center;min-height:52px;padding:15px 32px;border-radius:999px;background:{INK};color:{IVORY};border:1px solid {INK};text-decoration:none;font-family:'Jost',sans-serif;font-size:14px;font-weight:500;letter-spacing:0.12em;text-transform:uppercase;line-height:1.3;cursor:pointer}}
.btn:hover{{background:#4A3E3B;color:{IVORY}}}
.btn-line{{background:transparent;color:{INK}}}.btn-line:hover{{background:{INK};color:{IVORY}}}
.btn-light,.dark a.btn-light{{background:{IVORY};color:{INK};border-color:{IVORY}}}.btn-light:hover,.dark a.btn-light:hover{{background:{BLUSH};color:{INK}}}
.dark a.btn-line{{color:{IVORY};border-color:{IVORY}}}.dark a.btn-line:hover{{background:{IVORY};color:{INK}}}
.btns{{display:flex;flex-wrap:wrap;gap:14px;align-items:center}}
.top{{border-bottom:1px solid {LINE};background:{IVORY}}}
.top .wrap{{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:14px 32px;padding-top:18px;padding-bottom:18px}}
.logo{{display:inline-flex;align-items:center;gap:12px;text-decoration:none;color:{INK}}}
.logo b{{display:block;font-family:'Cormorant Garamond',serif;font-weight:500;font-size:27px;line-height:1.05;letter-spacing:0.01em}}
.logo small{{display:block;font-size:10px;letter-spacing:0.3em;text-transform:uppercase;color:{MUTED};margin-top:3px}}
.nav{{display:flex;flex-wrap:wrap;align-items:center;gap:6px 30px;font-size:15px}}
.nav a{{text-decoration:none;padding:10px 0}}.nav a.btn{{padding:12px 24px;min-height:46px;font-size:13px}}
.mnav{{display:none}}.mnav summary{{list-style:none;cursor:pointer;display:inline-flex;align-items:center;gap:10px;min-height:46px;padding:10px 20px;border:1px solid {INK};border-radius:999px;font-size:13px;font-weight:500;letter-spacing:0.12em;text-transform:uppercase}}
.mnav summary::-webkit-details-marker{{display:none}}.mnav .x{{display:none}}.mnav[open] .x{{display:inline}}.mnav[open] .o{{display:none}}
.mnav[open]{{flex:1 1 100%}}.mnav ul{{list-style:none;margin:14px 0 4px;padding:0;border-top:1px solid {LINE}}}.mnav li a{{display:block;padding:14px 2px;border-bottom:1px solid {LINE};text-decoration:none;font-family:'Cormorant Garamond',serif;font-size:26px}}
@media (max-width:820px){{.nav{{display:none}}.mnav{{display:block}}.logo small{{display:none}}}}
@media (max-width:480px){{.top .wrap{{padding-left:20px;padding-right:20px}}.logo{{gap:9px}}.logo svg{{width:40px;height:40px}}.logo b{{font-size:22px}}.mnav summary{{padding:8px 16px}}}}
.band{{padding:112px 0}}.band-s{{padding:80px 0}}
.tint{{background:{TINT}}}
.dark{{background:{INK};color:{IVORY}}}.dark a{{color:{IVORY}}}.dark .eyebrow,.dark .muted,.dark .lead{{color:{BLUSH}}}
.hero{{padding:96px 0 104px}}
.hero-grid{{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,0.9fr);gap:64px;align-items:center}}
@media (max-width:900px){{.hero-grid{{grid-template-columns:1fr}}.hero{{padding:64px 0 72px}}.band{{padding:80px 0}}}}
.pagehead{{padding:96px 0 88px;background:{TINT};border-bottom:1px solid {LINE}}}
.pagehead .display{{font-size:clamp(44px,5.6vw,76px);margin-top:14px}}.pagehead .lead{{margin-top:22px}}
.rule{{height:1px;background:{LINE};border:0;margin:0}}
.facts{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:28px 36px}}
.fact{{border-top:1px solid {LINE};padding-top:18px}}.fact b{{display:block;font-family:'Cormorant Garamond',serif;font-weight:500;font-size:34px;line-height:1.1}}.fact span{{display:block;margin-top:6px;font-size:15px;color:{MUTED};line-height:1.5}}
.steps{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(280px,100%),1fr));gap:48px}}
.num{{font-family:'Cormorant Garamond',serif;font-style:italic;font-weight:500;font-size:60px;line-height:1;color:{ROSE}}}
.dark .num{{color:{BLUSH}}}
.ticks{{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:16px}}
.ticks li{{display:flex;gap:14px;align-items:flex-start;line-height:1.55}}.ticks svg{{flex:0 0 auto;margin-top:5px}}
.two{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(380px,100%),1fr));gap:56px 88px;align-items:center}}
.quote{{border-top:1px solid {LINE};padding-top:26px;margin:0}}.quote blockquote{{margin:0;font-family:'Cormorant Garamond',serif;font-style:italic;font-size:26px;line-height:1.4}}.quote figcaption{{margin-top:16px;font-size:13px;letter-spacing:0.2em;text-transform:uppercase;color:{MUTED}}}
.row{{display:grid;grid-template-columns:140px minmax(0,1fr);gap:24px 48px;padding:56px 0;border-top:1px solid {LINE}}}
.row:last-child{{border-bottom:1px solid {LINE}}}.row p{{margin:14px 0 0}}.row .h2{{font-size:clamp(32px,3.6vw,46px)}}
@media (max-width:700px){{.row{{grid-template-columns:1fr;padding:44px 0}}}}
.faq details{{border-top:1px solid {LINE}}}.faq details:last-child{{border-bottom:1px solid {LINE}}}
.faq summary{{list-style:none;cursor:pointer;display:flex;justify-content:space-between;align-items:center;gap:24px;padding:24px 0;font-family:'Cormorant Garamond',serif;font-weight:500;font-size:clamp(22px,2.4vw,28px);line-height:1.3}}
.faq summary::-webkit-details-marker{{display:none}}.faq summary svg{{flex:0 0 auto;transition:transform .2s}}.faq details[open] summary svg{{transform:rotate(45deg)}}
.faq details p{{margin:0 0 26px;max-width:40em;color:{MUTED}}}
.form{{display:flex;flex-direction:column;gap:22px}}
.form fieldset{{border:0;margin:0;padding:0;display:flex;flex-direction:column;gap:16px}}
.form legend{{padding:0;margin:0 0 4px;font-family:'Cormorant Garamond',serif;font-weight:600;font-size:28px;line-height:1.2}}
.field{{display:flex;flex-direction:column;gap:7px;font-size:15px;font-weight:500}}
.field input,.field select,.field textarea{{font:inherit;font-weight:400;font-size:17px;color:{INK};background:#FFFFFF;border:1px solid #CDB9B1;border-radius:10px;padding:14px 16px;min-height:52px;width:100%}}
.field input:focus,.field select:focus,.field textarea:focus{{border-color:{INK};outline:none;box-shadow:0 0 0 3px {BLUSH}}}
.pair{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(240px,100%),1fr));gap:16px}}
.choice{{display:flex;gap:14px;align-items:flex-start;padding:16px 18px;border:1px solid #CDB9B1;border-radius:12px;background:#FFFFFF;cursor:pointer;font-size:16px;line-height:1.45}}
.choice input{{width:20px;height:20px;margin:2px 0 0;accent-color:{INK};flex:0 0 auto}}.choice b{{display:block;font-weight:500}}.choice span span{{display:block;color:{MUTED};font-size:15px}}
.tick{{display:flex;gap:12px;align-items:flex-start;font-size:16px;line-height:1.5;cursor:pointer}}.tick input{{width:20px;height:20px;margin:2px 0 0;accent-color:{INK};flex:0 0 auto}}
.panel{{background:{TINT};border-radius:16px;padding:36px}}
.foot{{background:{INK};color:{IVORY}}}.foot .wrap{{padding-top:64px;padding-bottom:56px;display:flex;flex-wrap:wrap;justify-content:space-between;gap:36px 48px}}
.foot .logo{{color:{IVORY}}}.foot .logo small{{color:{BLUSH}}}
.foot a{{color:{IVORY}}}.foot nav{{display:flex;flex-wrap:wrap;gap:0 28px;line-height:44px;font-size:15px}}.foot nav a{{text-decoration:none}}.foot nav a:hover{{color:{BLUSH}}}
.foot p{{margin:0;font-size:14px;color:{BLUSH}}}
a:focus-visible,button:focus-visible,summary:focus-visible,input:focus-visible,select:focus-visible,textarea:focus-visible{{outline:2px solid {INK};outline-offset:3px}}
.dark a:focus-visible,.dark button:focus-visible{{outline-color:{IVORY}}}
""".strip()

MONO = (f'<svg width="{{s}}" height="{{s}}" viewBox="0 0 60 60" aria-hidden="true">'
        f'<circle cx="30" cy="30" r="28.5" fill="none" stroke="{ROSE}" stroke-width="1.2"></circle>'
        f'<circle cx="30" cy="30" r="24.5" fill="none" stroke="{ROSE}" stroke-width="0.6"></circle>'
        f'<text x="30" y="37" text-anchor="middle" font-family="Cormorant Garamond, serif" font-size="21" fill="{{c}}">CE</text></svg>')


def logo(dark=False, href="Home.dc.html"):
    c = IVORY if dark else INK
    inner = (MONO.replace("{s}", "50").replace("{c}", c) +
             '<span><b>The Content <span class="it">Edit</span></b><small>Wedding content, edited</small></span>')
    if href:
        return f'<a class="logo" href="{href}" aria-label="The Content Edit, home">{inner}</a>'
    return f'<span class="logo">{inner}</span>'


NAV = [("Home.dc.html#examples", "Examples"), ("HowItWorks.dc.html", "How it works"),
       ("Creators.dc.html", "For creators"), ("FAQ.dc.html", "Questions")]


def header():
    links = "".join(f'<a href="{h}">{t}</a>' for h, t in NAV)
    mob = "".join(f'<li><a href="{h}">{t}</a></li>' for h, t in [("Home.dc.html", "Home")] + NAV + [("Book.dc.html", "Book your edit")])
    return (f'<header class="top"><div class="wrap">{logo()}'
            f'<nav class="nav" aria-label="Main">{links}<a class="btn" href="Book.dc.html">Book your edit</a></nav>'
            f'<details class="mnav"><summary><span class="o">Menu</span><span class="x">Close</span></summary>'
            f'<nav aria-label="Main, small screens"><ul>{mob}</ul></nav></details></div></header>')


def footer():
    links = [("FAQ.dc.html", "Questions"), ("FAQ.dc.html#contact", "Contact"), ("Home.dc.html#examples", "Examples"),
             ("/guides", "Guides"), ("Creators.dc.html", "For creators"), ("Terms.dc.html", "Terms"), ("Privacy.dc.html", "Privacy")]
    nav = "".join(f'<a href="{h}">{t}</a>' for h, t in links)
    return (f'<footer class="foot"><div class="wrap"><div style="display: flex; flex-direction: column; gap: 18px">{logo(True, None)}'
            f'<p>Wedding film editing for couples across the UK.</p></div>'
            f'<div style="display: flex; flex-direction: column; gap: 10px"><nav aria-label="Footer">{nav}</nav>'
            f'<p>© 2026 The Content Edit · run by Northern Education Videos Limited</p></div></div></footer>')


def page(title, desc, body, h, script=""):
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


def tick(color=ROSE):
    return (f'<svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><path d="M3 9.5 L7.2 13.5 L15 4.5" fill="none" '
            f'stroke="{color}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"></path></svg>')


def ticks(items, color=ROSE):
    return '<ul class="ticks">' + "".join(f"<li>{tick(color)}<span>{i}</span></li>" for i in items) + "</ul>"


def head_band(eyebrow, h1, lead):
    return (f'<section class="pagehead"><div class="wrap"><p class="eyebrow">{eyebrow}</p>'
            f'<h1 class="display">{h1}</h1><p class="lead">{lead}</p></div></section>')


HERO_ART = f"""<svg viewBox="0 0 520 470" role="img" aria-label="Phone clips of the vows, speeches and first dance, gathered into one wedding film" style="display: block; width: 100%; height: auto">
<circle cx="260" cy="225" r="220" fill="{BLUSH}" opacity="0.55"></circle>
<g transform="translate(64 70) rotate(-8)"><rect width="104" height="184" rx="17" fill="{IVORY}" stroke="{INK}" stroke-width="1.4"></rect><rect x="11" y="20" width="82" height="130" rx="6" fill="#D9B8AE"></rect><path d="M40 70 L40 100 L64 85 Z" fill="{IVORY}"></path><circle cx="52" cy="167" r="5.5" fill="none" stroke="{INK}"></circle></g>
<g transform="translate(206 44) rotate(3)"><rect width="104" height="184" rx="17" fill="{IVORY}" stroke="{INK}" stroke-width="1.4"></rect><rect x="11" y="20" width="82" height="130" rx="6" fill="#C9A196"></rect><path d="M40 70 L40 100 L64 85 Z" fill="{IVORY}"></path><circle cx="52" cy="167" r="5.5" fill="none" stroke="{INK}"></circle></g>
<g transform="translate(340 78) rotate(10)"><rect width="104" height="184" rx="17" fill="{IVORY}" stroke="{INK}" stroke-width="1.4"></rect><rect x="11" y="20" width="82" height="130" rx="6" fill="{BLUSH}"></rect><path d="M40 70 L40 100 L64 85 Z" fill="{IVORY}"></path><circle cx="52" cy="167" r="5.5" fill="none" stroke="{INK}"></circle></g>
<g font-family="Cormorant Garamond, serif" font-style="italic" font-size="21" fill="{INK}"><text x="78" y="48">vows</text><text x="236" y="28">first dance</text><text x="400" y="62">speeches</text></g>
<path d="M140 296 C 200 336, 320 336, 380 296" fill="none" stroke="{INK}" stroke-width="1.2" stroke-dasharray="2 7"></path>
<rect x="96" y="318" width="328" height="136" rx="10" fill="{INK}"></rect>
<polygon points="246,360 246,402 282,381" fill="{IVORY}"></polygon>
<line x1="122" y1="436" x2="398" y2="436" stroke="{IVORY}" stroke-opacity="0.35" stroke-width="2"></line><line x1="122" y1="436" x2="236" y2="436" stroke="#D9B8AE" stroke-width="2"></line>
</svg>"""

PLAY_ART = f"""<svg viewBox="0 0 560 380" role="img" aria-label="One film playing on a screen, with the vows, speeches, first dance and confetti in the order they happened" style="display: block; width: 100%; height: auto">
<rect x="30" y="20" width="500" height="282" rx="14" fill="none" stroke="{BLUSH}" stroke-width="1.4"></rect>
<rect x="46" y="36" width="468" height="250" rx="6" fill="#3E3431"></rect>
<circle cx="280" cy="161" r="40" fill="none" stroke="{BLUSH}" stroke-width="1.4"></circle><polygon points="270,141 270,181 302,161" fill="{BLUSH}"></polygon>
<line x1="46" y1="330" x2="514" y2="330" stroke="{BLUSH}" stroke-opacity="0.4" stroke-width="2"></line><line x1="46" y1="330" x2="210" y2="330" stroke="{BLUSH}" stroke-width="2"></line>
<g fill="{BLUSH}"><circle cx="80" cy="330" r="5"></circle><circle cx="200" cy="330" r="5"></circle><circle cx="340" cy="330" r="5"></circle><circle cx="470" cy="330" r="5"></circle></g>
<g font-family="Jost, sans-serif" font-size="13" letter-spacing="2.5" fill="{BLUSH}" text-anchor="middle"><text x="80" y="362">VOWS</text><text x="200" y="362">SPEECHES</text><text x="340" y="362">FIRST DANCE</text><text x="470" y="362">CONFETTI</text></g>
</svg>"""

ICONS = {
    "book": '<rect x="8" y="12" width="48" height="42" rx="8"></rect><path d="M8 24 H56 M20 6 V16 M44 6 V16"></path><path d="M22 38 l7 7 l14 -14"></path>',
    "send": '<rect x="18" y="6" width="28" height="52" rx="6"></rect><path d="M28 12 H36"></path><path d="M32 42 V22 M24 30 L32 22 L40 30"></path>',
    "watch": '<rect x="6" y="10" width="52" height="34" rx="6"></rect><path d="M28 20 L28 34 L39 27 Z"></path><path d="M22 52 H42 M32 44 V52"></path>',
}


def icon(k, color=ROSE):
    return (f'<svg width="56" height="56" viewBox="0 0 64 64" aria-hidden="true"><g fill="none" stroke="{color}" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICONS[k]}</g></svg>')


PLUS = (f'<svg width="22" height="22" viewBox="0 0 22 22" aria-hidden="true"><path d="M11 3 V19 M3 11 H19" stroke="{INK}" '
        f'stroke-width="1.4" stroke-linecap="round"></path></svg>')


# ---------------------------------------------------------------- Home

def home():
    facts = [("[YOUR PRICE]", "One fixed price, paid when you book"), ("Under a week", "From your complete footage"),
             ("Vows and speeches", "Included, with their original sound"), ("16:9 MP4", "To download, stored for 6 months"),
             ("UK-wide", "Send by link, or post a USB stick")]
    fh = "".join(f'<div class="fact"><b>{a}</b><span>{b}</span></div>' for a, b in facts)
    steps = [("01", "book", "Book", "Add your names and wedding date, then pay the fixed price."),
             ("02", "send", "Send your clips", "Share the original files by WeTransfer or Dropbox, or post a USB stick."),
             ("03", "watch", "Watch together", "Your film arrives in under a week, ready to download.")]
    sh = "".join(f'<div><div class="num" aria-hidden="true">{n}</div><div style="margin-top: 22px">{icon(i)}</div>'
                 f'<h3 class="h3" style="margin-top: 14px">{t}</h3><p style="margin: 10px 0 0" class="muted">{p}</p></div>' for n, i, t, p in steps)
    inc = ticks(["One main wedding film from your clips", "Vows and speeches, with their original sound",
                 "Portrait and landscape clips in one frame", "An MP4 download, stored for 6 months",
                 "One round of small changes within 14 days", "A full refund if your footage can't be used"], BLUSH)
    clips = "".join(f'<div style="aspect-ratio: 9 / 16; background: {c}; border-radius: 6px"></div>'
                    for c in ["#D9B8AE", BLUSH, "#C9A196", BLUSH, "#C9A196", "#D9B8AE", "#C9A196", "#D9B8AE", BLUSH])
    quote = ('<figure class="quote"><blockquote>[Couple review to add once you have it]</blockquote>'
             '<figcaption>[First names] · [Wedding year]</figcaption></figure>')
    body = f"""<section class="hero"><div class="wrap hero-grid">
  <div style="display: flex; flex-direction: column; gap: 26px">
    <h1 class="eyebrow">Wedding content, edited into one film</h1>
    <p class="display">From shared clips to a film <span class="it">worth revisiting.</span></p>
    <p class="lead">We edit the original footage from your wedding content creator into one wedding film you can watch together.</p>
    <div class="btns" style="margin-top: 6px"><a class="btn" href="Book.dc.html">Book your edit · [YOUR PRICE]</a><a class="btn btn-line" href="HowItWorks.dc.html">How it works</a></div>
  </div>
  <div style="max-width: 520px; width: 100%; justify-self: center">{HERO_ART}</div>
</div></section>

<section aria-labelledby="facts-title" class="tint band-s"><div class="wrap">
  <h2 id="facts-title" class="eyebrow">Key facts</h2>
  <p style="margin: 14px 0 40px; max-width: 44em" class="muted">The Content Edit edits wedding content creator footage into one wedding film, in under a week, for one fixed price of [YOUR PRICE].</p>
  <div class="facts">{fh}</div>
</div></section>

<section class="dark band"><div class="wrap two">
  <div>
    <p class="eyebrow">Your whole day. One film. Under a week.</p>
    <h2 class="h2" style="margin-top: 18px; font-size: clamp(44px, 5.6vw, 76px)">Press play <span class="it">once.</span></h2>
    <p style="margin: 28px 0 0; max-width: 30em" class="lead">Your content creator caught brilliant moments all through the day. Now you can watch them all together, in the order they happened.</p>
    <p style="margin: 18px 0 0; max-width: 30em" class="lead">No more opening one file after another. Sit down on the sofa with your partner or family. Pour a glass and watch the whole day together.</p>
    <div class="btns" style="margin-top: 34px"><a class="btn btn-light" href="Book.dc.html">Book your edit</a></div>
  </div>
  <div>{PLAY_ART}</div>
</div></section>

<section class="band"><div class="wrap">
  <p class="eyebrow" style="text-align: center">Three simple steps</p>
  <h2 class="h2" style="text-align: center; margin-top: 14px">How it works</h2>
  <div class="steps" style="margin-top: 64px">{sh}</div>
  <div class="btns" style="margin-top: 56px; justify-content: center"><a class="btn btn-line" href="HowItWorks.dc.html">See every step</a></div>
</div></section>

<section class="tint band"><div class="wrap two" style="align-items: start">
  <div>
    <p class="eyebrow">One fixed price</p>
    <h2 class="h2" style="margin-top: 14px">What's <span class="it">included</span></h2>
    <div class="serif" style="margin-top: 26px; font-size: clamp(64px, 8vw, 96px); line-height: 1">[YOUR PRICE]</div>
    <p style="margin: 10px 0 0" class="muted">Paid once, when you book</p>
    <div class="btns" style="margin-top: 32px"><a class="btn" href="Book.dc.html">Book your edit</a></div>
  </div>
  <div style="font-size: 19px">{ticks(["One main wedding film from your clips", "Vows and speeches, with their original sound", "Portrait and landscape clips in one frame", "An MP4 download, stored for 6 months", "One round of small changes within 14 days", "A full refund if your footage can't be used"])}</div>
</div></section>

<section id="examples" class="band"><div class="wrap">
  <p class="eyebrow">Before and after</p>
  <h2 class="h2" style="margin-top: 14px">See the <span class="it">difference</span></h2>
  <p class="lead" style="margin-top: 18px">The same wedding, before and after. On the left, the clips as they arrive. On the right, the finished film.</p>
  <div style="margin-top: 56px; display: flex; flex-wrap: wrap; gap: 40px; align-items: flex-end">
    <figure style="margin: 0; flex: 1 1 240px; max-width: 320px"><div style="background: #FFFFFF; border: 1px solid {LINE}; border-radius: 34px; padding: 22px 16px"><div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px">{clips}</div></div>
      <figcaption class="eyebrow" style="margin-top: 16px">Before · lots of separate clips</figcaption></figure>
    <svg width="72" height="24" viewBox="0 0 72 24" aria-hidden="true" style="flex: 0 0 auto; align-self: center"><path d="M2 12 H66 M56 4 L68 12 L56 20" fill="none" stroke="{ROSE}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"></path></svg>
    <figure style="margin: 0; flex: 2 1 420px; min-width: 0"><div style="aspect-ratio: 16 / 9; background: {INK}; border-radius: 12px; display: flex; flex-direction: column; gap: 18px; align-items: center; justify-content: center; padding: 24px; text-align: center"><span style="width: 84px; height: 84px; border-radius: 50%; border: 1px solid {BLUSH}; display: flex; align-items: center; justify-content: center"><svg width="26" height="30" viewBox="0 0 26 30" aria-hidden="true"><path d="M2 2 L24 15 L2 28 Z" fill="{BLUSH}"></path></svg></span><span style="color: {BLUSH}; font-size: 15px">[Example film — add footage cleared for marketing]</span></div>
      <figcaption class="eyebrow" style="margin-top: 16px">After · one film, ready to watch</figcaption></figure>
  </div>
</div></section>

<section aria-labelledby="reviews-title" class="tint band"><div class="wrap">
  <p class="eyebrow">Kind words</p>
  <h2 id="reviews-title" class="h2" style="margin-top: 14px">What couples say</h2>
  <div style="margin-top: 56px; display: grid; grid-template-columns: repeat(auto-fit, minmax(min(280px, 100%), 1fr)); gap: 40px">{quote * 3}</div>
</div></section>

<section class="band" style="text-align: center"><div class="narrow">
  <p class="eyebrow">For wedding content creators</p>
  <h2 class="h2" style="margin-top: 14px">Content creator?</h2>
  <p class="lead" style="margin: 18px auto 0">Refer your couples, or offer the film under your own name.</p>
  <div class="btns" style="margin-top: 32px; justify-content: center"><a class="btn btn-line" href="Creators.dc.html">Working with creators</a></div>
</div></section>"""
    return page("Wedding Content Edited Into One Film | The Content Edit",
                "We edit your wedding content creator's phone clips into one film you can watch together, with vows and speeches. Under a week, UK-wide.",
                body, 5600)


# ---------------------------------------------------------------- How it works

def how():
    rows = [("01", "Booking and payment", ["Tell us both names as they should appear on the film, your email and your wedding date.",
                                             "The full price is paid when you book, before you send any footage. Once payment is confirmed, we email your order reference and a link to your private order page."]),
            ("02", "Sending your footage", ["Please send every original clip your content creator gave you. If you have the full vows and speeches, include those too.",
                                             "You can paste a WeTransfer or Dropbox link on your order page. If a link runs out, simply add a new one there.",
                                             "You can also post the files on a USB stick. Your order page shows the address, and you just add a note with your order reference."]),
            ("03", "Checking your footage", ["First, we check that everything downloads and the sound is usable. We also look at how much of the day is covered.",
                                              "If something is missing, we'll email to tell you exactly what we need. Your film is then ready in under a week.",
                                              "If the footage can't be made into a film, we refund the full amount. You'll receive an email once the refund has gone through."]),
            ("04", "Your film", ["You receive one main wedding film. The running time depends on how much usable footage there is, and how varied it is.",
                                 "Your vows and speeches go into the main film with their original sound. Portrait clips sit in a horizontal frame with black at the sides, so nothing is cropped.",
                                 "The film comes as one MP4, which plays on a television, laptop or phone."]),
            ("05", "Delivery and changes", ["Your film arrives in under a week once we have the complete footage. We email a secure link to your private film page.",
                                             "We store your files for 6 months, and you can download them from there at any time. After that, the page closes, so please keep a copy somewhere safe.",
                                             "One round of small changes is included, such as a spelling correction or a swapped clip. Please send them together within 14 days of delivery."])]
    rh = "".join(f'<section class="row"><div class="num" aria-hidden="true">{n}</div><div><h2 class="h2">{t}</h2>'
                 + "".join(f'<p class="muted">{p}</p>' for p in ps) + "</div></section>" for n, t, ps in rows)
    body = (head_band("From booking to your film", "How we edit your wedding footage",
                      "How your wedding content creator footage becomes one wedding film, from booking to the day it arrives. We email you at each stage.")
            + f'<div class="band"><div class="wrap">{rh}</div></div>'
            + '<section class="dark band-s" style="text-align: center"><div class="narrow"><h2 class="h2">Ready when you are</h2>'
              '<div class="btns" style="margin-top: 30px; justify-content: center"><a class="btn btn-light" href="Book.dc.html">Book your edit</a>'
              f'<a class="btn btn-line" href="FAQ.dc.html">Read the questions</a></div></div></section>')
    return page("How We Edit Your Wedding Footage | The Content Edit",
                "Book, send your original clips by link or USB, and get one wedding film in under a week. Vows, speeches and one round of changes included.",
                body, 3700)


# ---------------------------------------------------------------- Book

def book():
    radios = [("wetransfer", "WeTransfer", "Paste a link on your order page", True), ("dropbox", "Dropbox", "Share a folder link instead", False),
              ("usb", "USB stick", "Post it with your order reference", False)]
    rh = "".join(f'<label class="choice"><input type="radio" name="method" value="{v}"{" checked" if on else ""}><span><b>{l}</b><span>{n}</span></span></label>'
                 for v, l, n, on in radios)
    order = ticks(["One main film from your original clips", "Vows and speeches included", "Delivered in under a week from your complete footage",
                   "Downloadable MP4, stored for 6 months", "One round of minor changes within 14 days"])
    body = (head_band("About two minutes", "Book your edit",
                      "It takes about two minutes. You'll send your footage after payment, so there's nothing to upload yet.")
            + f"""<section class="band"><div class="wrap" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(360px, 100%), 1fr)); gap: 56px 72px; align-items: start">
  <form class="form" style="grid-column: span 1; max-width: 640px">
    <fieldset><legend>Your names</legend>
      <div class="pair"><label class="field">First name, as on the film<input type="text" name="name1" required autocomplete="given-name" placeholder="e.g. Sophie"></label>
      <label class="field">Partner's first name, as on the film<input type="text" name="name2" required placeholder="e.g. Tom"></label></div>
    </fieldset>
    <fieldset><legend>Your details</legend>
      <div class="pair"><label class="field">Email address<input type="email" name="email" required autocomplete="email" placeholder="you@example.com"></label>
      <label class="field">Wedding date<input type="date" name="wedding_date" required></label></div>
    </fieldset>
    <fieldset><legend>How will you send your footage?</legend>
      <p style="margin: -6px 0 0; font-size: 15px" class="muted">You can change this later from your order page.</p>
      {rh}
    </fieldset>
    <label class="field">Creator or discount code (optional)<input type="text" name="referral_code" id="refcode" placeholder="e.g. CREATOR10"></label>
    <div style="display: flex; flex-direction: column; gap: 12px">
      <label class="tick"><input type="checkbox" name="permission" value="yes" required><span>I have permission to supply this footage for editing.</span></label>
      <label class="tick"><input type="checkbox" name="terms" value="yes" required><span>I agree to the <a href="Terms.dc.html">booking terms</a> and <a href="Privacy.dc.html">privacy policy</a>.</span></label>
    </div>
    <div style="display: flex; flex-direction: column; gap: 12px; align-items: flex-start"><button type="submit" class="btn">Continue to secure payment</button>
      <span style="font-size: 14px" class="muted">Card details are handled by our payment provider.</span></div>
  </form>
  <aside class="panel" aria-label="Your order" style="position: sticky; top: 24px">
    <p class="eyebrow">Your order</p>
    <h2 class="h3" style="margin-top: 10px">Wedding film edit</h2>
    <p style="margin: 4px 0 24px" class="muted">For you both</p>
    <div style="font-size: 16px">{order}</div>
    <hr class="rule" style="margin: 28px 0 20px">
    <div style="display: flex; justify-content: space-between; align-items: baseline"><span>Total today</span><span class="serif" style="font-size: 44px; line-height: 1">[YOUR PRICE]</span></div>
    <p style="margin: 14px 0 0; font-size: 15px" class="muted">Full refund if your footage can't be used.</p>
  </aside>
</div></section>""")
    return page("Book Your Wedding Film Edit | The Content Edit",
                "Book your wedding film edit. Add your names and date, pay, then send your footage. Any wedding date.", body, 2200)


# ---------------------------------------------------------------- For creators

def creators():
    body = (head_band("Two ways to work together", "For wedding content creators",
                      "Your couples already love the clips you capture. We can turn them into a film, in one of two ways.")
        + f"""<section class="band"><div class="wrap" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(380px, 100%), 1fr)); gap: 56px 80px">
  <div style="border-top: 1px solid {LINE}; padding-top: 32px"><div class="num" aria-hidden="true">01</div><h2 class="h2" style="margin-top: 18px">Refer your couples</h2>
    <p class="muted" style="margin: 16px 0 0">You share your own referral link or code. Your couple books and pays on this site, and we deliver the film to them directly.</p>
    <p class="muted" style="margin: 14px 0 0">You earn a referral fee of [REFERRAL FEE] on each qualifying booking. There's nothing else for you to manage.</p></div>
  <div style="border-top: 1px solid {LINE}; padding-top: 32px"><div class="num" aria-hidden="true">02</div><h2 class="h2" style="margin-top: 18px">Offer it under your own name</h2>
    <p class="muted" style="margin: 16px 0 0">You sell the film as part of your own service and pay us an agreed trade rate. We edit it from your footage.</p>
    <p class="muted" style="margin: 14px 0 0">The finished MP4 comes back to you, without our name on it. You deliver it to your couple in your own way.</p></div>
</div></section>
<section class="tint band"><div class="wrap two" style="align-items: start">
  <div><p class="eyebrow">Let's talk</p><h2 class="h2" style="margin-top: 14px">Become a partner</h2>
    <p class="lead" style="margin-top: 18px">Tell us a little about your business. We'll reply by email with the details for your chosen route.</p></div>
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
                "Refer your couples for a fee, or sell a full wedding film under your own name. We edit; you keep your clients.", body, 2600)


# ---------------------------------------------------------------- Questions

QA = [("My wedding was years ago. Can I still book?", "Yes. You can book after your wedding, as long as you still have the original footage."),
      ("What is wedding content creator footage?", "It's the short phone clips a wedding content creator films through the day, in portrait and landscape. Couples usually get them all as separate files. We edit them into one film."),
      ("Can guests' phone videos go in too?", "Yes, if they're the original files. Send them with your creator's footage and we'll place them in the right part of the day."),
      ("How long will my film be?", "It depends on how much usable footage there is, and how varied it is. Every vow and speech you send is included in full."),
      ("How much does it cost?", "One fixed price of [YOUR PRICE], paid when you book. That covers the film, 6 months of storage to download your files and one round of small changes."),
      ("How do I send my footage?", "After you book, your private order page lets you paste a WeTransfer or Dropbox link. You can also post a USB stick, and the page shows the address."),
      ("What if some of my files are missing?", "We'll email to tell you exactly what we need. The clock starts once we have the complete set."),
      ("My transfer link has expired. What now?", "Just add a new link on your order page. You can add extra links there too."),
      ("What will my film look like?", "It's one MP4 in a horizontal frame. Portrait clips keep their framing, with black at the sides. The running time depends on how much usable footage there is."),
      ("Are the vows and speeches included?", "Yes. If they were filmed, they go into the main film with their original sound."),
      ("How long does it take?", "Your film arrives in under a week once we have the complete footage."),
      ("Can I get a refund?", "If your footage can't be made into a film, we refund the full amount. Our booking terms cover everything else."),
      ("Can I ask for changes?", "One round of small changes is included, such as a spelling correction or a swapped clip. Please send them together within 14 days of delivery."),
      ("How long can I download my film?", "We store your files for 6 months from delivery, and your private film page stays open for that time. Please keep a copy somewhere safe.")]


def faq():
    qh = "".join(f"<details><summary>{q}{PLUS}</summary>\n<p>{a}</p></details>" for q, a in QA)
    body = (head_band("Before you book", "Questions about your wedding film",
                      "What couples ask before they send us their wedding content creator footage. If yours isn't here, send us a message below.")
            + f'<section class="band"><div class="narrow faq">{qh}</div></section>'
            + """<section id="contact" class="tint band"><div class="wrap two" style="align-items: start">
  <div><p class="eyebrow">Contact</p><h2 class="h2" style="margin-top: 14px">Get in touch</h2>
    <p class="lead" style="margin-top: 18px">If you've already booked, please add your order reference so we can find it quickly.</p></div>
  <form class="form">
    <div class="pair"><label class="field">Your name<input type="text" name="name" required autocomplete="name"></label>
    <label class="field">Email address<input type="email" name="email" required autocomplete="email"></label></div>
    <label class="field">Order reference (optional)<input type="text" placeholder="TCE-"></label>
    <label class="field">Your message<textarea rows="5" name="message" required></textarea></label>
    <div><button type="submit" class="btn">Send message</button></div>
  </form>
</div></section>""")
    return page("Wedding Film Editing Questions | The Content Edit",
                "Turnaround, formats, missing files, refunds, changes and downloads: answers before you book your wedding film edit.", body, 3000)


# ---------------------------------------------------------------- the couple's viewing page (a mock-up; the live one is api/film.php)

def film():
    rows = "".join(f'<li style="display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 14px; padding: 20px 0; border-top: 1px solid {LINE}">'
                   f'<div><b class="serif" style="font-size: 24px; font-weight: 600">{t}</b><div style="font-size: 15px" class="muted">{m}</div></div>'
                   f'<div class="btns"><a class="btn btn-line" href="#" style="min-height: 44px; padding: 10px 22px">Play</a><a class="btn" href="#" style="min-height: 44px; padding: 10px 22px">Download</a></div></li>'
                   for t, m in [("Wedding film", "48 min 12 sec · 3.0 GB · MP4"), ("Couple film", "6 min 40 sec · 0.6 GB · MP4")])
    body = f"""<section class="band-s"><div class="wrap">
  <div style="aspect-ratio: 16 / 9; background: {INK}; border-radius: 12px; display: flex; align-items: center; justify-content: center"><span style="width: 92px; height: 92px; border-radius: 50%; border: 1px solid {BLUSH}; display: flex; align-items: center; justify-content: center"><svg width="28" height="32" viewBox="0 0 28 32" aria-hidden="true"><path d="M3 2 L26 16 L3 30 Z" fill="{BLUSH}"></path></svg></span></div>
  <p class="eyebrow" style="margin-top: 16px">Now playing · Wedding film</p>
  <div class="two" style="margin-top: 48px; align-items: start">
    <div><p class="eyebrow">Your wedding film</p><h1 class="display" style="margin-top: 12px">Sophie and Tom</h1>
      <h2 class="h3" style="margin-top: 40px">Your 2 films</h2><ul style="list-style: none; margin: 14px 0 0; padding: 0">{rows}</ul>
      <p style="font-size: 15px; margin: 18px 0 0" class="muted">2 films, 3.6 GB in all. Download each one to keep it.</p></div>
    <div class="panel"><p class="eyebrow">Keep a copy</p><p class="serif" style="margin: 10px 0 0; font-size: 30px; line-height: 1.2">Files stored and downloadable until 22 June 2027</p>
      <p class="muted" style="margin: 14px 0 0; font-size: 16px">Please keep a copy somewhere safe. Any questions? Reply to your film email.</p></div>
  </div>
</div></section>"""
    return page("Your wedding film | The Content Edit", "Your private film page.", body, 1900)


if __name__ == "__main__":
    for name, fn in [("Home", home), ("HowItWorks", how), ("Book", book), ("Creators", creators), ("FAQ", faq), ("Film", film)]:
        open(os.path.join(OUT, name + ".dc.html"), "w").write(fn())
    print("Design pages written.")
