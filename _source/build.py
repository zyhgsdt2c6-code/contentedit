"""Builds The Content Edit's static website from the design pages.

    python3 build.py            # writes ./public
    DOMAIN=https://www.example.co.uk python3 build.py

Every public page is plain HTML: the words, links, headings and structured data are in the file as sent,
so Google, ChatGPT search, Claude and Perplexity can read it without running JavaScript.
"""
import json, os, re, shutil, html
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.environ.get("TCE_DESIGN", os.path.join(HERE, "design"))
OUT = os.path.join(HERE, "public")
DOMAIN = os.environ.get("DOMAIN", "https://contentedit.co.uk").rstrip("/")
TODAY = date.today().isoformat()
PRICE = os.environ.get("PRICE", "£149")
INSTAGRAM = os.environ.get("INSTAGRAM", "")      # e.g. https://www.instagram.com/thecontentedit
TIKTOK = os.environ.get("TIKTOK", "")

DESC = ("Wedding film editing for couples across the UK. The Content Edit edits wedding content creator "
        "footage into one film in under a week.")

LINKS = {"Home.dc.html#examples": "/examples", "FAQ.dc.html#contact": "/questions#contact", "Home.dc.html": "/",
         "HowItWorks.dc.html": "/how-it-works", "Book.dc.html": "/book", "Creators.dc.html": "/for-creators",
         "FAQ.dc.html": "/questions", "Terms.dc.html": "/terms", "Privacy.dc.html": "/privacy"}

PAGES = {  # source file -> (path, title, description, extra schema kinds)
    "Home": ("/", "Wedding Content Edited Into One Film | The Content Edit",
             "We edit your wedding content creator's phone clips into one film you can watch together, with vows and speeches. Under a week, UK-wide.", ["service"]),
    "HowItWorks": ("/how-it-works", "How We Edit Your Wedding Footage | The Content Edit",
                   "Book, send your original clips by link or USB, and get one wedding film in under a week. Vows, speeches and one round of changes included.", []),
    "Book": ("/book", "Book Your Wedding Film Edit | The Content Edit",
             "Book your wedding film edit. Add your names and date, pay, then send your footage. Any wedding date.", ["service"]),
    "Creators": ("/for-creators", "Editing for Wedding Content Creators | The Content Edit",
                 "Refer your couples for a fee, or sell a full wedding film under your own name. We edit; you keep your clients.", []),
    "FAQ": ("/questions", "Wedding Film Editing Questions | The Content Edit",
            "Turnaround, formats, missing files, refunds, changes and downloads: answers before you book your wedding film edit.", ["faq"]),
}


# ---------------------------------------------------------------- converting a design page

def strip_sc_if(s, keep, drop):
    """Unwrap <sc-if> blocks whose value is in keep, remove those in drop (innermost first)."""
    pat = re.compile(r'<sc-if value="\{\{ (\w+) \}\}"[^>]*>((?:(?!<sc-if ).)*?)</sc-if>', re.S)
    while True:
        m = pat.search(s)
        if not m:
            return s
        name, inner = m.group(1), m.group(2)
        if name in keep:
            s = s[:m.start()] + inner + s[m.end():]
        elif name in drop:
            s = s[:m.start()] + s[m.end():]
        else:
            raise SystemExit("Unknown sc-if: " + name)


RADIOS = [("wetransfer", "WeTransfer", "Paste a link on your order page", True),
          ("dropbox", "Dropbox", "Share a folder link instead", False),
          ("usb", "USB stick", "Post it with your order reference", False)]


def convert(name):
    raw = open(os.path.join(SRC, name + ".dc.html")).read()
    helmet = re.search(r"<helmet>(.*?)</helmet>", raw, re.S).group(1)
    style = re.search(r"<style>(.*?)</style>", helmet, re.S).group(1).strip()
    body = re.search(r"<x-dc>(.*?)</x-dc>", raw, re.S).group(1)
    body = re.sub(r"<helmet>.*?</helmet>", "", body, flags=re.S)
    body = strip_sc_if(body, keep={"showForm", "isLink"},
                       drop={"showDone", "showThanks", "error", "namesError", "detailsError", "agreeError", "isUsb"})
    # the booking page's transfer choices, written out
    if "<sc-for" in body:
        m = re.search(r'<sc-for list="\{\{ methods \}\}"[^>]*>(.*?)</sc-for>', body, re.S)
        tpl, out = m.group(1), ""
        for val, label, note, on in RADIOS:
            out += (tpl.replace("{{ m.border }}", "#111111").replace("{{ m.bg }}", "#FFFFFF" if on else "#FFF6B8")
                    .replace('value="{{ m.id }}"', f'value="{val}"').replace('checked="{{ m.checked }}"', "checked" if on else "")
                    .replace('onChange="{{ m.pick }}"', "").replace("{{ m.label }}", label).replace("{{ m.note }}", note))
        body = body[:m.start()] + out + body[m.end():]
    NAMES = {"setName1": 'name="name1" required', "setName2": 'name="name2" required', "setEmail": 'name="email" required',
             "setDate": 'name="wedding_date" required', "setCode": 'name="referral_code" id="refcode"',
             "togglePerm": 'name="permission" value="yes" required', "toggleTerms": 'name="terms" value="yes" required',
             "setName": 'name="name" required', "setBiz": 'name="business" required', "setRoute": 'name="route"',
             "setPortfolio": 'name="portfolio"', "setMsg": 'name="message" required'}
    body = re.sub(r'onChange="\{\{ (\w+) \}\}"', lambda m: NAMES.get(m.group(1), ""), body)
    body = body.replace('placeholder="TCE-"', 'placeholder="TCE-" name="order_ref"')
    body = re.sub(r'\s(?:onChange|onClick|onSubmit)="\{\{[^}]*\}\}"', "", body)
    kind = {"Book": "book", "Creators": "creator", "FAQ": "contact"}.get(name)
    if kind:
        action = "/api/book.php" if kind == "book" else "/api/enquiry.php"
        hp = ('<input type="hidden" name="form" value="%s"><div aria-hidden="true" style="position: absolute; left: -9999px">'
              '<label>Leave this empty <input type="text" name="website" tabindex="-1" autocomplete="off"></label></div>') % kind
        body = re.sub(r'<form([^>]*)>', lambda m: '<form action="%s" method="post"%s>%s' % (action, m.group(1), hp), body, count=1)
    body = re.sub(r'\svalue="\{\{ route \}\}"', "", body)
    body = re.sub(r"\{\{ \w+Border \}\}", "#111111", body)
    body = body.replace("{{ coupleLine }}", "For you both")
    body = body.replace(' novalidate="novalidate"', "")
    if "{{" in body:
        raise SystemExit(name + " still has holes: " + ", ".join(sorted(set(re.findall(r"\{\{[^}]*\}\}", body)))))
    for k, v in LINKS.items():
        body = body.replace(f'href="{k}"', f'href="{v}"')
    body = body.replace("[YOUR PRICE]", PRICE)
    # forms: where each goes once the back end exists (see README)
    return style, body.strip()


# ---------------------------------------------------------------- head, schema

def org():
    o = {"@context": "https://schema.org", "@type": "Organization", "@id": DOMAIN + "/#organization",
         "name": "The Content Edit", "alternateName": "The Content Edit wedding film editing", "url": DOMAIN + "/",
         "logo": DOMAIN + "/assets/logo.png", "description": DESC, "areaServed": {"@type": "Country", "name": "United Kingdom"},
         "parentOrganization": {"@type": "Organization", "name": "Northern Education Videos Limited"}}
    same = [u for u in (INSTAGRAM, TIKTOK) if u]
    if same:
        o["sameAs"] = same
    return o


def website():
    return {"@context": "https://schema.org", "@type": "WebSite", "@id": DOMAIN + "/#website", "name": "The Content Edit",
            "url": DOMAIN + "/", "publisher": {"@id": DOMAIN + "/#organization"}, "inLanguage": "en-GB"}


def service():
    s = {"@context": "https://schema.org", "@type": "Service", "name": "Wedding content edited into one film",
         "serviceType": "Wedding video editing", "provider": {"@id": DOMAIN + "/#organization"},
         "areaServed": {"@type": "Country", "name": "United Kingdom"},
         "description": "We edit the original footage from your wedding content creator into one 16:9 MP4 film, "
                        "with vows and speeches, in under a week from complete footage."}
    if not PRICE.startswith("["):
        s["offers"] = {"@type": "Offer", "price": re.sub(r"[^\d.]", "", PRICE), "priceCurrency": "GBP", "url": DOMAIN + "/book"}
    return s


def faq_schema(body):
    qs = []
    for q, a in re.findall(r"<summary[^>]*>(.*?)<svg.*?</summary>\s*<p[^>]*>(.*?)</p>", body, re.S):
        qs.append({"@type": "Question", "name": html.unescape(re.sub("<[^>]+>", "", q)).strip(),
                   "acceptedAnswer": {"@type": "Answer", "text": html.unescape(re.sub("<[^>]+>", "", a)).strip()}})
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": qs}


def crumbs(path, title):
    if path == "/":
        return None
    items = [{"@type": "ListItem", "position": 1, "name": "Home", "item": DOMAIN + "/"}]
    parts = [p for p in path.strip("/").split("/") if p]
    if len(parts) > 1:
        items.append({"@type": "ListItem", "position": 2, "name": "Guides", "item": DOMAIN + "/guides"})
    items.append({"@type": "ListItem", "position": len(items) + 1, "name": title, "item": DOMAIN + path})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}


FONT_FILES = [("Oswald", 600, "oswald-latin-600-normal"), ("Oswald", 700, "oswald-latin-700-normal"),
              ("Figtree", 400, "figtree-latin-400-normal"), ("Figtree", 500, "figtree-latin-500-normal"),
              ("Figtree", 600, "figtree-latin-600-normal"), ("Figtree", 700, "figtree-latin-700-normal"),
              ("Figtree", 800, "figtree-latin-800-normal"), ("Caveat Brush", 400, "caveat-brush-latin-400-normal")]
FONT_SRC = os.path.join(HERE, "fonts")
FONTS = ('<link rel="preload" href="/assets/fonts/oswald-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>\n'
         '<link rel="preload" href="/assets/fonts/figtree-latin-600-normal.woff2" as="font" type="font/woff2" crossorigin>')
FONT_CSS = "".join("@font-face{font-family:'%s';font-style:normal;font-weight:%d;font-display:swap;src:url(/assets/fonts/%s.woff2) format('woff2')}" % f for f in FONT_FILES)


def head(path, title, desc, style, schemas, index=True, crumb_name=None):
    url = DOMAIN + (path if path != "/" else "/")
    lines = ['<!doctype html>', '<html lang="en-GB">', '<head>', '<meta charset="utf-8">',
             '<meta name="viewport" content="width=device-width, initial-scale=1">',
             f'<title>{html.escape(title)}</title>', f'<meta name="description" content="{html.escape(desc)}">',
             f'<link rel="canonical" href="{url}">' if index else "",
             '<meta name="robots" content="index, follow, max-image-preview:large">' if index else '<meta name="robots" content="noindex, nofollow">',
             '<meta name="theme-color" content="#F0177A">', '<link rel="icon" href="/favicon.svg" type="image/svg+xml">',
             '<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">',
             '<meta property="og:site_name" content="The Content Edit">', '<meta property="og:locale" content="en_GB">',
             '<meta property="og:type" content="website">', f'<meta property="og:title" content="{html.escape(title)}">',
             f'<meta property="og:description" content="{html.escape(desc)}">', f'<meta property="og:url" content="{url}">',
             f'<meta property="og:image" content="{DOMAIN}/assets/og-image.png">', '<meta property="og:image:alt" content="The Content Edit logo on pink: from shared clips to a film worth revisiting">', '<meta property="og:image:width" content="1200">',
             '<meta property="og:image:height" content="630">', '<meta name="twitter:card" content="summary_large_image">',
             FONTS]
    if index:
        c = crumbs(path, crumb_name or title.split(" | ")[0])
        for sch in [org(), website()] + schemas + ([c] if c else []):
            lines.append('<script type="application/ld+json">' + json.dumps(sch, ensure_ascii=False) + "</script>")
    lines += ["<style>", FONT_CSS, style, ".skip{position:absolute;left:-9999px}.skip:focus{left:12px;top:12px;z-index:99;background:#FFE94A;color:#111;padding:10px 16px;border-radius:999px;font-weight:700}", "</style>",
              "</head>", "<body>", '<a class="skip" href="#main">Skip to the content</a>']
    return "\n".join(l for l in lines if l)


def mark_main(body):
    """The first section after the header is where the content starts: give it an id for the skip link."""
    i = body.find("</header>")
    j = body.find("<section", i)
    if j < 0:
        return body
    return body[:j] + '<section id="main"' + body[j + len("<section"):]


def write(path, text):
    p = os.path.join(OUT, path.strip("/"), "index.html") if not path.endswith(".html") else os.path.join(OUT, path.strip("/"))
    if path == "/":
        p = os.path.join(OUT, "index.html")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write(text)


# ---------------------------------------------------------------- the new pages, built from the home page's frame

def frame_parts(home_body):
    """Header (in its pink band), footer and outer wrapper from the converted home page."""
    wrap_open = home_body[:home_body.index(">") + 1]
    top_start = home_body.index('<div style="background: #F0177A; position: relative')
    header = home_body[home_body.index("<header", top_start):home_body.index("</header>") + 9]
    blobs = home_body[top_start:home_body.index("<header", top_start)]
    footer = home_body[home_body.index("<footer"):home_body.index("</footer>") + 9]
    return wrap_open, blobs, header, footer


OSW = "font-family: 'Oswald', sans-serif; font-weight: 700; text-transform: uppercase;"


def hero(blobs, header, h1, lead, kicker=""):
    k = (f'<div style="font-family: \'Caveat Brush\', cursive; color: #FFFFFF; text-shadow: 2px 2px 0 #111111; '
         f'font-size: clamp(26px, 3vw, 38px); transform: rotate(-3deg); margin-bottom: 14px">{kicker}</div>') if kicker else ""
    return (blobs + header + '\n  <section id="main" style="max-width: 1100px; margin: 0 auto; padding: 72px 24px 88px">' + k +
            f'<h1 style="{OSW} color: #FFFFFF; text-shadow: 5px 5px 0 #111111; margin: 0; font-size: clamp(44px, 7vw, 104px); line-height: 1.1">{h1}</h1>'
            f'<p style="margin: 24px 0 0; max-width: 34em; font-size: 20px; font-weight: 600; color: #FFFFFF">{lead}</p></section>\n  </div>\n')


def band(bg, color, inner, pad="88px 24px"):
    return f'  <section style="background: {bg}; color: {color}"><div style="max-width: 900px; margin: 0 auto; padding: {pad}; font-size: 18px; line-height: 1.7">{inner}</div></section>\n'


def h2(t, color="#111111"):
    return f'<h2 style="{OSW} margin: 48px 0 12px; font-size: clamp(30px, 4vw, 48px); line-height: 1.02; color: {color}">{t}</h2>'


GUIDES = [
    ("what-to-do-with-wedding-content-creator-footage", "What to do with your wedding content creator's footage",
     "Your content creator has sent a folder of clips. Here is how to keep them safe, share the best ones and watch the whole day.",
     [("Start with a safe copy", ["Your clips arrive by link, and links expire. Download everything as soon as it lands, before you watch a single clip.",
                                  "Keep two copies in different places: one on a computer or drive at home, one in cloud storage you already pay for."]),
      ("Keep the original files", ["Clips saved from Instagram or WhatsApp are smaller copies with lower quality. The files your creator sent are the originals.",
                                   "If you ever want a film made, the originals are what an editor needs. Keep them exactly as they came."]),
      ("Share the moments you love", ["The short edits your creator made are built for sharing, so post those first.",
                                       "For family who aren't on social media, a private shared album works better than a long chain of messages."]),
      ("Watch the whole day", ["Most couples find the folder hard to watch: dozens of separate files, out of order, in portrait and landscape.",
                               "A single film puts every moment in the order it happened. The vows and speeches play in full, and you press play once.",
                               "That is what we do at The Content Edit: we edit your creator's original clips into one wedding film in under a week."])],
     "/how-it-works", "See how it works"),
    ("how-to-send-large-wedding-video-files", "How to send large wedding video files",
     "Wedding footage is big. Here are three simple ways to send it, and how to check nothing was left behind.",
     [("WeTransfer", ["Free accounts suit smaller sets. A paid plan sends much larger files and keeps the link open longer.",
                      "Add every clip at once, send it to yourself first, and check the number of files matches your folder."]),
      ("Dropbox", ["Share the whole folder rather than single files, so nothing gets missed.",
                   "Set the link so anyone with it can view, and keep the folder in place until your film arrives."]),
      ("A USB stick or drive", ["For very large sets, posting a USB stick is often the quickest way.",
                                "Copy the files, check they open on another computer, and put a note inside with your order reference."]),
      ("Before you send", ["Send the original files your creator gave you, not copies saved from social media.",
                           "Include the full vows and speeches if you have them. They are the heart of the film."])],
     "/book", "Book your edit"),
]


def guide_page(blobs, header, footer, wrap_open, slug, title, lead, sections, cta_href, cta_text):
    body = ""
    for h, paras in sections:
        body += h2(h) + "".join(f'<p style="margin: 0 0 16px">{p}</p>' for p in paras)
    byline = (f'<p style="margin: 0; font-size: 15px; color: #222222">By Adam Chetter, wedding filmmaker, for The Content Edit · '
              f'Last checked {date.today().strftime("%-d %B %Y")}</p>')
    cta = (f'<p style="margin: 40px 0 0"><a href="{cta_href}" style="display: inline-block; background: #111111; color: #FFFFFF; '
           f'text-decoration: none; padding: 18px 32px; border-radius: 999px; font-weight: 700">{cta_text}</a></p>')
    return wrap_open + "\n" + hero(blobs, header, title, lead, "a quick guide") + band("#FFFCF5", "#111111", byline + body + cta) + footer + "\n</div>"


def article_schema(slug, title, lead):
    return {"@context": "https://schema.org", "@type": "Article", "headline": title, "description": lead,
            "author": {"@type": "Person", "name": "Adam Chetter"}, "publisher": {"@id": DOMAIN + "/#organization"},
            "datePublished": TODAY, "dateModified": TODAY, "mainEntityOfPage": DOMAIN + "/guides/" + slug, "inLanguage": "en-GB"}


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    built, styles = {}, {}
    for name, (path, title, desc, extra) in PAGES.items():
        style, body = convert(name)
        styles[name] = style
        schemas = [service() if e == "service" else faq_schema(body) for e in extra]
        page = head(path, title, desc, style, schemas, crumb_name=re.sub(r"<[^>]+>", "", title.split(" | ")[0])) + "\n" + mark_main(body) + "\n</body>\n</html>\n"
        write(path, page)
        built[name] = body
    wrap_open, blobs, header, footer = frame_parts(built["Home"])
    style = styles["Home"]

    # Examples
    ex_start = built["Home"].index('<section id="examples"')
    ex = built["Home"][ex_start:built["Home"].index("</section>", ex_start) + 10].replace(' id="examples"', "")
    ex_body = (wrap_open + "\n" + hero(blobs, header, "Before and after",
               "Phone clips from a wedding content creator, and the same wedding as one film. These examples come from real UK couples who agreed to share them.",
               "real weddings") + ex +
               band("#FFFCF5", "#111111", h2("What changes in the edit") +
                    '<p style="margin: 0 0 16px">The clips go into the order they were filmed, with the start and end of each one tidied. '
                    'Portrait clips keep their framing between black sides, so nothing is cropped. Vows and speeches play in full, with their original sound.</p>'
                    '<p style="margin: 0"><a href="/book" style="display: inline-block; background: #111111; color: #FFFFFF; text-decoration: none; '
                    'padding: 18px 32px; border-radius: 999px; font-weight: 700">Book your edit</a></p>') + footer + "\n</div>")
    write("/examples", head("/examples", "Wedding Film Examples, Before and After | The Content Edit",
                            "See phone clips from a wedding content creator turned into one wedding film. Real before-and-after examples from UK couples.",
                            style, [], crumb_name="Examples") + "\n" + ex_body + "\n</body>\n</html>\n")

    # Guides
    cards = ""
    for slug, title, lead, sections, href, cta in GUIDES:
        write("/guides/" + slug, head("/guides/" + slug, title + " | The Content Edit", lead, style, [article_schema(slug, title, lead)], crumb_name=title)
              + "\n" + guide_page(blobs, header, footer, wrap_open, slug, title, lead, sections, href, cta) + "\n</body>\n</html>\n")
        cards += (f'<a href="/guides/{slug}" style="display: block; text-decoration: none; color: #111111; border-top: 4px solid #F0177A; padding: 20px 0 28px">'
                  f'<span style="{OSW} display: block; font-size: 30px; line-height: 1.05">{title}</span><span style="display: block; margin-top: 8px">{lead}</span></a>')
    write("/guides", head("/guides", "Wedding Video Guides | The Content Edit",
                          "Practical guides for couples with wedding content creator footage: keeping it safe, sending it and turning it into a film.", style, [], crumb_name="Guides")
          + "\n" + wrap_open + "\n" + hero(blobs, header, "Guides", "Practical help with your wedding footage, from keeping it safe to sending it and watching it back.")
          + band("#FFFCF5", "#111111", cards) + footer + "\n</div>\n</body>\n</html>\n")

    # Terms and privacy: the structure, waiting for the owner's approved wording
    for path, title, heads in [("/terms", "Booking terms", ["Who we are", "What you are booking", "Price and payment", "Your footage and permission",
                                                             "Turnaround", "Refunds", "Changes to your film", "Downloads and how long they last", "Contact"]),
                               ("/privacy", "Privacy policy", ["Who we are", "What we collect", "How we use it", "Your footage",
                                                               "How long we keep things", "Who we share it with", "Your rights", "Contact"])]:
        inner = "".join(h2(h) + '<p style="margin: 0">[Owner-approved wording to come]</p>' for h in heads)
        inner += '<p style="margin: 40px 0 0; font-size: 15px">The Content Edit is run by Northern Education Videos Limited, company number 13932342.</p>'
        write(path, head(path, title + " | The Content Edit", f"The Content Edit's {title.lower()}.", style, [], crumb_name=title)
              + "\n" + wrap_open + "\n" + hero(blobs, header, title, "Last updated [DATE].") + band("#FFFCF5", "#111111", inner) + footer + "\n</div>\n</body>\n</html>\n")

    # 404
    open(os.path.join(OUT, "404.html"), "w").write(
        head("/404", "Page not found | The Content Edit", "This page has moved or doesn't exist.", style, [], index=False) + "\n" + wrap_open + "\n"
        + hero(blobs, header, "Page not found", 'That page has moved or never existed. Try the <a href="/" style="color: #FFFFFF">home page</a> or <a href="/questions" style="color: #FFFFFF">questions</a>.')
        + footer + "\n</div>\n</body>\n</html>\n")

    # The couple's private film page: a template, never indexed
    raw = open(os.path.join(SRC, "Film.dc.html")).read()
    fstyle = re.search(r"<style>(.*?)</style>", raw, re.S).group(1)
    fbody = re.sub(r"<helmet>.*?</helmet>", "", re.search(r"<x-dc>(.*?)</x-dc>", raw, re.S).group(1), flags=re.S)
    for k, v in LINKS.items():
        fbody = fbody.replace(f'href="{k}"', f'href="{v}"')
    os.makedirs(os.path.join(OUT, "film", "example"), exist_ok=True)
    open(os.path.join(OUT, "film", "example", "index.html"), "w").write(
        head("/film/example", "Your wedding film | The Content Edit", "Your private film page.", fstyle, [], index=False) + "\n" + fbody + "\n</body>\n</html>\n")

    # Links between the new pages: Examples and Guides in every footer
    for root, _, files in os.walk(OUT):
        for f in files:
            if f.endswith(".html"):
                p = os.path.join(root, f)
                s = open(p).read()
                if '<nav aria-label="Footer"' in s and 'href="/guides" style="color: #FFFFFF"' not in s:
                    s = s.replace('<a href="/terms" style="color: #FFFFFF">Terms</a>',
                                  '<a href="/examples" style="color: #FFFFFF">Examples</a>\n        <a href="/guides" style="color: #FFFFFF">Guides</a>\n'
                                  '        <a href="/for-creators" style="color: #FFFFFF">For creators</a>\n        <a href="/terms" style="color: #FFFFFF">Terms</a>', 1)
                    s = s.replace('<nav aria-label="Footer" style="display: flex; flex-wrap: wrap; gap: 10px 28px;',
                                  '<nav aria-label="Footer" style="display: flex; flex-wrap: wrap; gap: 4px 28px; line-height: 44px;', 1)
                open(p, "w").write(s)

    # Thank-you and booking pages (kept out of search)
    for path, title, lead in [("/thanks", "Thank you", "Your message is with us. We'll reply by email as soon as we can."),
                              ("/booking/confirmed", "Payment received", "Thank you. We've emailed your order reference and how to send your footage. If it hasn't arrived within the hour, check your junk folder or contact us."),
                              ("/booking/cancelled", "Payment not taken", 'Nothing has been charged. Your details are saved, so you can <a href="/book" style="color: #FFFFFF">try again</a> whenever you are ready.')]:
        write(path, head(path, title + " | The Content Edit", lead, style, [], index=False) + "\n" + wrap_open + "\n" + hero(blobs, header, title, lead) + footer + "\n</div>\n</body>\n</html>\n")

    # Fonts, images and the form handlers
    os.makedirs(os.path.join(OUT, "assets", "fonts"), exist_ok=True)
    for f in FONT_FILES:
        shutil.copy(os.path.join(FONT_SRC, f[2] + ".woff2"), os.path.join(OUT, "assets", "fonts"))
    for f in os.listdir(os.path.join(HERE, "images")):
        shutil.copy(os.path.join(HERE, "images", f), os.path.join(OUT, "assets", f))
    shutil.copytree(os.path.join(HERE, "api"), os.path.join(OUT, "api"))
    for f in os.listdir(os.path.join(OUT, "api")):
        if f.endswith(".php"):
            p2 = os.path.join(OUT, "api", f)
            txt2 = open(p2).read()
            open(p2, "w").write(txt2.replace("[YOUR-DOMAIN]", DOMAIN.replace("https://", "").replace("www.", "")))
    open(os.path.join(OUT, "api", ".htaccess"), "w").write("<FilesMatch \"^(lib|config|dropbox|admin-auth)\\.php$\">\n  Require all denied\n</FilesMatch>\n")

    # Forms: show a message sent back by the handler, and fill a creator's referral code from ?ref=
    FORM_JS = ("<script>(function(){var q=new URLSearchParams(location.search),e=q.get('error'),f=document.querySelector('form');"
               "if(e&&f){var d=document.createElement('p');d.setAttribute('role','alert');d.textContent=e;"
               "d.style.cssText='margin:0 0 20px;padding:14px 18px;border-radius:14px;background:#111111;color:#FFE94A;font-weight:700';f.prepend(d);}"
               "var r=q.get('ref'),c=document.getElementById('refcode');if(r&&c){c.value=r.toUpperCase();try{localStorage.setItem('tce-ref',c.value)}catch(x){}}"
               "else if(c){try{var s=localStorage.getItem('tce-ref');if(s)c.value=s}catch(x){}}})();</script>")
    for path in ("/book", "/for-creators", "/questions"):
        fp = os.path.join(OUT, path.strip("/"), "index.html")
        txt = open(fp).read()
        open(fp, "w").write(txt.replace("</body>", FORM_JS + "\n</body>"))
    # A creator's link to any page (?ref=CODE) is remembered for the booking form
    REF_JS = "<script>(function(){var r=new URLSearchParams(location.search).get('ref');if(r){try{localStorage.setItem('tce-ref',r.toUpperCase())}catch(x){}}})();</script>"
    for path in ("/", "/how-it-works", "/examples"):
        fp = os.path.join(OUT, path.strip("/"), "index.html") if path != "/" else os.path.join(OUT, "index.html")
        txt = open(fp).read()
        open(fp, "w").write(txt.replace("</body>", REF_JS + "\n</body>"))

    # robots, sitemap, llms.txt, headers, favicon
    public = ["/", "/how-it-works", "/examples", "/book", "/for-creators", "/questions", "/guides"] + ["/guides/" + g[0] for g in GUIDES] + ["/terms", "/privacy"]
    open(os.path.join(OUT, "sitemap.xml"), "w").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        "".join(f"  <url><loc>{DOMAIN}{p}</loc><lastmod>{TODAY}</lastmod></url>\n" for p in public) + "</urlset>\n")
    open(os.path.join(OUT, "robots.txt"), "w").write(
        "User-agent: *\nAllow: /\nDisallow: /film/\nDisallow: /booking/\nDisallow: /api/\nDisallow: /thanks\n\n"
        "# AI search crawlers: allowed, so The Content Edit can appear in ChatGPT, Claude and Perplexity answers\n"
        "User-agent: OAI-SearchBot\nAllow: /\nDisallow: /film/\n\nUser-agent: ChatGPT-User\nAllow: /\nDisallow: /film/\n\n"
        "User-agent: Claude-SearchBot\nAllow: /\nDisallow: /film/\n\nUser-agent: PerplexityBot\nAllow: /\nDisallow: /film/\n\n"
        f"Sitemap: {DOMAIN}/sitemap.xml\n")
    open(os.path.join(OUT, "llms.txt"), "w").write(
        "# The Content Edit\n\n> Wedding film editing for couples across the UK. We edit the original footage from a couple's wedding "
        "content creator into one wedding film, in under a week from complete footage.\n\n"
        f"- Price: one fixed price of {PRICE}, paid when you book\n- Turnaround: under a week from complete footage\n"
        "- Included: one main film, vows and speeches with their original sound, a 16:9 MP4 to download, with files stored for 6 months, one round of small changes\n"
        "- Portrait clips are kept between black sides, never cropped\n- Footage: sent by WeTransfer or Dropbox link, or posted on a USB stick\n"
        "- Full refund if the footage can't be used\n- Run by Northern Education Videos Limited\n\n## Pages\n\n"
        + "".join(f"- [{t}]({DOMAIN}{p})\n" for p, t in [("/", "Home"), ("/how-it-works", "How it works"), ("/examples", "Examples"),
                                                      ("/questions", "Questions"), ("/for-creators", "For wedding content creators"), ("/book", "Book")]))
    open(os.path.join(OUT, ".htaccess"), "w").write(
        "# Apache (Hostinger): HTTPS, clean addresses, private film pages kept out of search\n"
        "# The source and notes for this site are in the repository, not for visitors.\nRedirectMatch 404 ^/(_source|CLAUDE\\.md|README\\.md|\\.git|\\.gitignore)(/|$)\n"
        "RewriteEngine On\nRewriteCond %{HTTPS} !=on\nRewriteRule ^ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]\n"
        "RewriteRule ^(.+)/$ /$1 [L,R=301]\n"
        "# Couples' addresses, e.g. /megan-kyle: anything that isn't a real file or folder goes to api/couple.php\n"
        "RewriteCond %{REQUEST_FILENAME} !-f\nRewriteCond %{REQUEST_FILENAME} !-d\nRewriteCond %{REQUEST_FILENAME}.html !-f\nRewriteRule ^([a-z0-9][a-z0-9-]{2,59})$ /api/couple.php?s=$1 [L,QSA]\nRewriteRule ^([a-z0-9][a-z0-9-]{2,59})/footage$ /api/couple.php?s=$1&p=footage [L,QSA]\n"
        "ErrorDocument 404 /404.html\n"
        "<IfModule mod_headers.c>\n  <If \"%{REQUEST_URI} =~ m#^/(film|order)/#\">\n    Header set X-Robots-Tag \"noindex, nofollow\"\n  </If>\n"
        "  <FilesMatch \"\\.(css|js|svg|png|jpg|webp|avif|woff2)$\">\n    Header set Cache-Control \"public, max-age=31536000, immutable\"\n  </FilesMatch>\n</IfModule>\n"
        "DirectorySlash Off\nRewriteCond %{REQUEST_FILENAME}/index.html -f\nRewriteRule ^(.*)$ /$1/index.html [L]\n")
    open(os.path.join(OUT, "favicon.svg"), "w").write(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect x="4" y="4" width="56" height="56" rx="14" fill="#FFE94A" stroke="#111" stroke-width="4"/>'
        '<text x="32" y="43" text-anchor="middle" font-family="Oswald, Arial Narrow, sans-serif" font-weight="700" font-size="26" fill="#111">TCE</text></svg>')
    os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
    print("Built", sum(len(f) for _, _, f in os.walk(OUT)), "files for", DOMAIN)


if __name__ == "__main__":
    main()
