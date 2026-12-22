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


FONT_FILES = [("Cormorant Garamond", 500, "normal", "cormorant-garamond-latin-500-normal"),
              ("Cormorant Garamond", 600, "normal", "cormorant-garamond-latin-600-normal"),
              ("Cormorant Garamond", 500, "italic", "cormorant-garamond-latin-500-italic"),
              ("Cormorant Garamond", 600, "italic", "cormorant-garamond-latin-600-italic"),
              ("Jost", 300, "normal", "jost-latin-300-normal"), ("Jost", 400, "normal", "jost-latin-400-normal"),
              ("Jost", 500, "normal", "jost-latin-500-normal")]
FONT_SRC = os.path.join(HERE, "fonts")
FONTS = ('<link rel="preload" href="/assets/fonts/cormorant-garamond-latin-500-normal.woff2" as="font" type="font/woff2" crossorigin>\n'
         '<link rel="preload" href="/assets/fonts/jost-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>')
FONT_CSS = "".join("@font-face{font-family:'%s';font-style:%s;font-weight:%d;font-display:swap;src:url(/assets/fonts/%s.woff2) format('woff2')}" % (f[0], f[2], f[1], f[3]) for f in FONT_FILES)


def head(path, title, desc, style, schemas, index=True, crumb_name=None):
    url = DOMAIN + (path if path != "/" else "/")
    lines = ['<!doctype html>', '<html lang="en-GB">', '<head>', '<meta charset="utf-8">',
             '<meta name="viewport" content="width=device-width, initial-scale=1">',
             f'<title>{html.escape(title)}</title>', f'<meta name="description" content="{html.escape(desc)}">',
             f'<link rel="canonical" href="{url}">' if index else "",
             '<meta name="robots" content="index, follow, max-image-preview:large">' if index else '<meta name="robots" content="noindex, nofollow">',
             '<meta name="theme-color" content="#FBF7F2">', '<link rel="icon" href="/favicon.svg" type="image/svg+xml">',
             '<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">',
             '<meta property="og:site_name" content="The Content Edit">', '<meta property="og:locale" content="en_GB">',
             '<meta property="og:type" content="website">', f'<meta property="og:title" content="{html.escape(title)}">',
             f'<meta property="og:description" content="{html.escape(desc)}">', f'<meta property="og:url" content="{url}">',
             f'<meta property="og:image" content="{DOMAIN}/assets/og-image.png">', '<meta property="og:image:alt" content="The Content Edit: from shared clips to a film worth revisiting">', '<meta property="og:image:width" content="1200">',
             '<meta property="og:image:height" content="630">', '<meta name="twitter:card" content="summary_large_image">',
             FONTS]
    if index:
        c = crumbs(path, crumb_name or title.split(" | ")[0])
        for sch in [org(), website()] + schemas + ([c] if c else []):
            lines.append('<script type="application/ld+json">' + json.dumps(sch, ensure_ascii=False) + "</script>")
    lines += ["<style>", FONT_CSS, style, ".skip{position:absolute;left:-9999px}.skip:focus{left:12px;top:12px;z-index:99;background:#2E2624;color:#FBF7F2;padding:10px 18px;border-radius:999px;font-family:Jost,sans-serif}", "</style>",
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
    """Header, footer and outer wrapper from the converted home page."""
    wrap_open = home_body[:home_body.index(">") + 1]
    header = home_body[home_body.index("<header"):home_body.index("</header>") + 9]
    footer = home_body[home_body.index("<footer"):home_body.index("</footer>") + 9]
    return wrap_open, "", header, footer


def hero(blobs, header, h1, lead, kicker=""):
    k = f'<p class="eyebrow">{kicker}</p>' if kicker else ""
    return (header + '\n  <section id="main" class="pagehead"><div class="wrap">' + k +
            f'<h1 class="display">{h1}</h1><p class="lead">{lead}</p></div></section>\n')


def band(bg, color, inner, pad=""):
    return f'  <section class="band"><div class="narrow" style="font-size: 18px; line-height: 1.75">{inner}</div></section>\n'


def h2(t, color=""):
    return f'<h2 class="h2" style="margin: 48px 0 14px; font-size: clamp(32px, 4vw, 44px)">{t}</h2>'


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
    byline = (f'<p class="muted" style="margin: 0; font-size: 15px">By Adam Chetter, wedding filmmaker, for The Content Edit · '
              f'Last checked {date.today().strftime("%-d %B %Y")}</p>')
    cta = (f'<p style="margin: 40px 0 0"><a class="btn" href="{cta_href}">{cta_text}</a></p>')
    return wrap_open + "\n" + hero(blobs, header, title, lead, "A quick guide") + band("#FFFCF5", "#111111", byline + body + cta) + footer + "\n</div>"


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
               "Real weddings") + ex +
               band("#FFFCF5", "#111111", h2("What changes in the edit") +
                    '<p style="margin: 0 0 16px">The clips go into the order they were filmed, with the start and end of each one tidied. '
                    'Portrait clips keep their framing between black sides, so nothing is cropped. Vows and speeches play in full, with their original sound.</p>'
                    '<p style="margin: 0"><a class="btn" href="/book">Book your edit</a></p>') + footer + "\n</div>")
    write("/examples", head("/examples", "Wedding Film Examples, Before and After | The Content Edit",
                            "See phone clips from a wedding content creator turned into one wedding film. Real before-and-after examples from UK couples.",
                            style, [], crumb_name="Examples") + "\n" + ex_body + "\n</body>\n</html>\n")

    # Guides
    cards = ""
    for slug, title, lead, sections, href, cta in GUIDES:
        write("/guides/" + slug, head("/guides/" + slug, title + " | The Content Edit", lead, style, [article_schema(slug, title, lead)], crumb_name=title)
              + "\n" + guide_page(blobs, header, footer, wrap_open, slug, title, lead, sections, href, cta) + "\n</body>\n</html>\n")
        cards += (f'<a href="/guides/{slug}" style="display: block; text-decoration: none; border-top: 1px solid #E6D6CF; padding: 26px 0 32px">'
                  f'<span class="serif" style="display: block; font-size: 32px; line-height: 1.15">{title}</span><span class="muted" style="display: block; margin-top: 10px">{lead}</span></a>')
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
        + hero(blobs, header, "Page not found", 'That page has moved or never existed. Try the <a href="/">home page</a> or <a href="/questions">questions</a>.')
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
                              ("/booking/cancelled", "Payment not taken", 'Nothing has been charged. Your details are saved, so you can <a href="/book">try again</a> whenever you are ready.')]:
        write(path, head(path, title + " | The Content Edit", lead, style, [], index=False) + "\n" + wrap_open + "\n" + hero(blobs, header, title, lead) + footer + "\n</div>\n</body>\n</html>\n")

    # Fonts, images and the form handlers
    os.makedirs(os.path.join(OUT, "assets", "fonts"), exist_ok=True)
    for f in FONT_FILES:
        shutil.copy(os.path.join(FONT_SRC, f[3] + ".woff2"), os.path.join(OUT, "assets", "fonts"))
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
               "d.style.cssText='margin:0 0 20px;padding:14px 18px;border-radius:14px;background:#F5E9E5;color:#2E2624;border:1px solid #C9A196;font-weight:500';f.prepend(d);}"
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
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><circle cx="32" cy="32" r="31" fill="#2E2624"/>'
        '<circle cx="32" cy="32" r="26" fill="none" stroke="#C9A196" stroke-width="1.5"/>'
        '<text x="32" y="41" text-anchor="middle" font-family="Cormorant Garamond, Georgia, serif" font-size="24" fill="#FBF7F2">CE</text></svg>')
    os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
    print("Built", sum(len(f) for _, _, f in os.walk(OUT)), "files for", DOMAIN)


if __name__ == "__main__":
    main()
