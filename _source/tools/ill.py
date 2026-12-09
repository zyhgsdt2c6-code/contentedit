"""Hand-drawn style illustrations for The Content Edit website.
Shapes are filled (white / lemon / pink) with ink outlines so they read on any band colour.
`m` is the colour for loose marks (motion lines, sparkles, labels) — white on dark bands."""
P = "#F0177A"; L = "#FFE94A"; I = "#111111"; W = "#FFFFFF"

def _wrap(vb, label, body, maxw=420):
    return (f'<svg viewBox="{vb}" role="img" aria-label="{label}" '
            f'style="display: block; width: 100%; max-width: {maxw}px; height: auto; overflow: visible">'
            f'<g fill="none" stroke="{I}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">{body}</g></svg>')

def _txt(x, y, rot, t, m, size=26):
    return (f'<text x="{x}" y="{y}" transform="rotate({rot} {x} {y})" font-family="Caveat Brush, cursive" '
            f'font-size="{size}" fill="{m}" stroke="none">{t}</text>')

def sparkle(x, y, m, s=1):
    return f'<path d="M{x} {y-14*s} V{y-4*s} M{x} {y+4*s} V{y+14*s} M{x-14*s} {y} H{x-4*s} M{x+4*s} {y} H{x+14*s}" stroke="{m}"></path>'

def book(m=I):
    b = (
      '<g transform="rotate(-8 210 150)">'
      f'<rect x="140" y="26" width="140" height="244" rx="24" fill="{W}"></rect>'
      f'<rect x="154" y="52" width="112" height="190" rx="8" fill="{P}"></rect>'
      f'<rect x="168" y="66" width="84" height="22" rx="5" fill="{L}"></rect>'
      + ''.join(f'<rect x="{168+c*30}" y="{98+r*30}" width="22" height="22" rx="4" fill="{W}"></rect>' for r in range(3) for c in range(3)) +
      '<path d="M203 141 l5 6 l10 -12" stroke-width="3.5"></path>'
      f'<rect x="172" y="198" width="76" height="30" rx="15" fill="{I}"></rect>'
      f'<text x="210" y="219" text-anchor="middle" font-family="Oswald, sans-serif" font-weight="700" font-size="15" fill="{W}" stroke="none">BOOK</text>'
      '<path d="M196 38 H224"></path></g>'
      '<g transform="rotate(12 330 210)">'
      f'<rect x="275" y="176" width="116" height="72" rx="10" fill="{L}"></rect>'
      '<path d="M275 196 H391" stroke-width="7"></path><path d="M290 228 H330"></path></g>'
      + sparkle(96, 70, m) + sparkle(372, 72, m, .8) +
      f'<path d="M80 200 C96 190 104 214 120 204" stroke="{m}"></path>'
      + _txt(30, 268, -6, "pick your date", m))
    return _wrap("0 0 420 300", "A phone showing a booking calendar and a payment card", b)

def send(m=I):
    b = (
      '<g transform="rotate(-6 90 150)">'
      f'<rect x="40" y="50" width="104" height="190" rx="20" fill="{W}"></rect>'
      f'<rect x="56" y="76" width="30" height="52" rx="4" fill="{P}"></rect>'
      f'<rect x="96" y="76" width="30" height="52" rx="4" fill="{L}"></rect>'
      f'<rect x="56" y="138" width="30" height="52" rx="4" fill="{L}"></rect>'
      f'<rect x="96" y="138" width="30" height="52" rx="4" fill="{P}"></rect></g>'
      f'<path d="M160 110 C200 70 240 70 268 96" stroke="{m}" stroke-dasharray="2 11"></path>'
      f'<path d="M256 84 L270 98 L252 104" stroke="{m}"></path>'
      f'<path d="M262 104 H310 L322 118 H390 V214 H262 Z" fill="{L}"></path>'
      '<path d="M262 132 H390"></path>'
      '<g transform="rotate(-18 230 250)">'
      f'<rect x="196" y="232" width="74" height="34" rx="8" fill="{P}"></rect>'
      f'<rect x="270" y="240" width="24" height="18" rx="2" fill="{W}"></rect></g>'
      + _txt(290, 262, -4, "all of it", m) + sparkle(366, 60, m, .8))
    return _wrap("0 0 420 300", "Clips going from a phone into a folder, with a USB stick", b)

def check(m=I):
    holes = ''.join(f'<rect x="{70+k*46}" y="104" width="16" height="12" rx="2" fill="{I}"></rect><rect x="{70+k*46}" y="184" width="16" height="12" rx="2" fill="{I}"></rect>' for k in range(6))
    b = (
      '<g transform="rotate(-10 210 150)">'
      f'<rect x="50" y="96" width="300" height="108" rx="8" fill="{W}"></rect>' + holes +
      f'<rect x="72" y="124" width="58" height="52" rx="3" fill="{P}"></rect>'
      f'<rect x="164" y="124" width="58" height="52" rx="3" fill="{L}"></rect>'
      f'<rect x="256" y="124" width="58" height="52" rx="3" fill="{P}"></rect></g>'
      f'<circle cx="262" cy="118" r="62" fill="{L}" fill-opacity="0.55"></circle>'
      '<circle cx="262" cy="118" r="62" stroke-width="6"></circle>'
      '<path d="M306 162 L362 222" stroke-width="16"></path>'
      f'<path d="M236 118 l18 18 l34 -38" stroke="{P}" stroke-width="9"></path>'
      + sparkle(70, 50, m) + _txt(40, 270, -4, "every clip checked", m))
    return _wrap("0 0 420 300", "A magnifying glass checking a film strip, with a tick", b)

def edit(m=I):
    stripes = ''.join(f'<path d="M{96+k*44} 52 L{122+k*44} 52 L{104+k*44} 86 L{78+k*44} 86 Z" fill="{I if k%2==0 else P}" stroke="none"></path>' for k in range(5))
    b = (
      '<g transform="rotate(-6 200 120)">'
      f'<rect x="70" y="86" width="240" height="120" rx="8" fill="{W}"></rect>'
      f'<rect x="70" y="52" width="240" height="34" rx="4" fill="{W}"></rect>' + stripes +
      '<rect x="70" y="52" width="240" height="34" rx="4"></rect>'
      '<path d="M90 120 H200 M90 146 H170 M90 172 H220"></path></g>'
      '<g transform="translate(350 80) rotate(30)">'
      f'<circle cx="-14" cy="40" r="14" fill="{L}"></circle><circle cx="18" cy="40" r="14" fill="{L}"></circle>'
      '<path d="M-6 28 L24 -44 M10 28 L-20 -44"></path></g>'
      f'<rect x="60" y="236" width="80" height="22" rx="6" fill="{P}"></rect>'
      f'<rect x="146" y="236" width="120" height="22" rx="6" fill="{L}"></rect>'
      f'<rect x="272" y="236" width="70" height="22" rx="6" fill="{W}"></rect>'
      f'<path d="M210 222 V270" stroke="{m}" stroke-width="4"></path>'
      + _txt(24, 40, -6, "the edit", m))
    return _wrap("0 0 420 300", "A clapperboard, scissors and an edit timeline", b)

def deliver(m=I):
    b = (
      f'<rect x="80" y="50" width="230" height="150" rx="12" fill="{W}"></rect>'
      f'<rect x="96" y="66" width="198" height="118" rx="4" fill="{I}"></rect>'
      f'<rect x="166" y="66" width="58" height="118" fill="{P}" stroke="none"></rect>'
      f'<path d="M184 104 L184 146 L214 125 Z" fill="{W}"></path>'
      f'<path d="M56 200 H334 L318 222 H72 Z" fill="{W}"></path>'
      f'<circle cx="340" cy="90" r="36" fill="{L}"></circle>'
      '<path d="M340 70 V108 M326 96 L340 110 L354 96"></path>'
      '<g transform="rotate(8 70 120)">'
      f'<rect x="20" y="96" width="70" height="76" rx="8" fill="{W}"></rect>'
      f'<rect x="20" y="96" width="70" height="20" rx="6" fill="{P}"></rect>'
      f'<text x="55" y="158" text-anchor="middle" font-family="Oswald, sans-serif" font-weight="700" font-size="30" fill="{I}" stroke="none">14</text></g>'
      + sparkle(380, 170, m, .8) + _txt(130, 268, -3, "download and keep", m))
    return _wrap("0 0 420 300", "A laptop playing the film, a download button and a calendar", b)

def how_hero(m=I):
    phones = ''.join(
      f'<g transform="rotate({r} {x+30} {y+52})"><rect x="{x}" y="{y}" width="60" height="104" rx="12" fill="{W}"></rect>'
      f'<rect x="{x+10}" y="{y+14}" width="40" height="74" rx="4" fill="{c}"></rect></g>'
      for x, y, r, c in [(20, 40, -12, L), (96, 10, 8, P), (40, 170, 6, P), (120, 150, -8, L)])
    b = (phones +
      f'<path d="M200 140 C236 120 262 120 292 140" stroke="{m}" stroke-dasharray="2 11"></path>'
      f'<path d="M280 128 L294 141 L276 148" stroke="{m}"></path>'
      f'<rect x="300" y="80" width="200" height="130" rx="12" fill="{W}"></rect>'
      f'<rect x="314" y="94" width="172" height="102" rx="4" fill="{I}"></rect>'
      f'<rect x="372" y="94" width="56" height="102" fill="{L}" stroke="none"></rect>'
      f'<path d="M388 126 L388 164 L414 145 Z" fill="{P}"></path>'
      '<path d="M370 210 L356 236 M430 210 L444 236"></path>'
      + _txt(170, 108, -6, "the edit", m) + _txt(372, 270, -4, "one film", m) + sparkle(520, 60, m, .8))
    return _wrap("0 0 540 290", "Phone clips becoming one film on a TV", b, 520)

def book_page(m=I):
    confetti = ''.join(f'<rect x="{x}" y="{y}" width="12" height="20" rx="2" fill="{c}" transform="rotate({r} {x} {y})"></rect>'
                       for x, y, r, c in [(40, 40, 20, P), (90, 20, -30, L), (330, 30, 40, P), (380, 80, -20, W), (60, 120, 60, W), (360, 150, 15, L)])
    b = (confetti +
      '<g transform="rotate(-6 200 150)">'
      f'<rect x="130" y="40" width="130" height="220" rx="22" fill="{W}"></rect>'
      f'<rect x="144" y="64" width="102" height="172" rx="6" fill="{L}"></rect>'
      + ''.join(f'<rect x="156" y="{80+k*36}" width="22" height="22" rx="4" fill="{W}"></rect><path d="M161 {91+k*36} l5 6 l9 -11" stroke="{P}" stroke-width="3.5"></path><path d="M188 {91+k*36} H232"></path>' for k in range(4)) +
      '<path d="M182 52 H208"></path></g>'
      f'<path d="M290 150 C290 182 330 182 330 150 L326 118 H294 Z" fill="{P}"></path><path d="M310 180 V226 M294 228 H326"></path>'
      f'<path d="M336 160 C336 192 376 192 376 160 L372 128 H340 Z" fill="{W}"></path><path d="M356 190 V236 M340 238 H372"></path>'
      f'<path d="M322 106 L330 92 M344 108 L350 94 M333 104 V88" stroke="{m}"></path>'
      + _txt(270, 286, -4, "nearly there", m))
    return _wrap("0 0 420 300", "A phone with a ticked booking checklist and two glasses of wine", b)

def refer(m=I):
    b = (
      '<g transform="rotate(-8 120 150)">'
      f'<rect x="70" y="40" width="110" height="200" rx="20" fill="{W}"></rect>'
      f'<rect x="84" y="64" width="82" height="150" rx="6" fill="{P}"></rect>'
      f'<rect x="94" y="120" width="62" height="34" rx="17" fill="{W}"></rect>'
      f'<text x="125" y="143" text-anchor="middle" font-family="Oswald, sans-serif" font-weight="700" font-size="16" fill="{I}" stroke="none">CODE</text></g>'
      f'<path d="M196 150 C230 120 260 120 290 140" stroke="{m}" stroke-dasharray="2 11"></path>'
      f'<path d="M278 128 L292 141 L274 148" stroke="{m}"></path>'
      '<g transform="rotate(10 330 160)">'
      f'<path d="M290 120 H370 L392 160 L370 200 H290 Z" fill="{L}"></path>'
      f'<circle cx="372" cy="160" r="6" fill="{W}"></circle>'
      f'<text x="326" y="174" text-anchor="middle" font-family="Oswald, sans-serif" font-weight="700" font-size="40" fill="{I}" stroke="none">£</text></g>'
      + sparkle(380, 70, m) + _txt(250, 268, -4, "your fee", m))
    return _wrap("0 0 420 300", "A phone sharing a referral code and a fee tag", b)

def own_brand(m=I):
    b = (
      '<g transform="rotate(-6 200 160)">'
      f'<path d="M90 110 L200 70 L310 110 L200 150 Z" fill="{W}"></path>'
      f'<path d="M90 110 V210 L200 250 V150 Z" fill="{L}"></path>'
      f'<path d="M310 110 V210 L200 250 V150 Z" fill="{W}"></path>'
      f'<path d="M222 176 L292 152 V188 L222 212 Z" fill="{I}"></path>'
      f'<text x="257" y="190" transform="rotate(-19 257 190)" text-anchor="middle" font-family="Oswald, sans-serif" font-weight="700" font-size="14" fill="{W}" stroke="none">YOUR NAME</text>'
      f'<path d="M118 160 L118 192 L146 176 Z" fill="{P}"></path></g>'
      + sparkle(70, 70, m) + sparkle(350, 60, m, .8) + _txt(40, 280, -4, "your brand, our edit", m))
    return _wrap("0 0 420 300", "A film box labelled with your own brand name", b)

def faq(m=I):
    b = (
      f'<path d="M70 70 H250 A20 20 0 0 1 270 90 V160 A20 20 0 0 1 250 180 H140 L100 214 L106 180 H70 A20 20 0 0 1 50 160 V90 A20 20 0 0 1 70 70 Z" fill="{W}"></path>'
      '<path d="M84 110 H232 M84 140 H190"></path>'
      f'<path d="M250 150 H370 A18 18 0 0 1 388 168 V222 A18 18 0 0 1 370 240 H352 L356 268 L320 240 H250 A18 18 0 0 1 232 222 V168 A18 18 0 0 1 250 150 Z" fill="{L}"></path>'
      '<path d="M262 186 H356 M262 210 H324"></path>'
      f'<path d="M318 20 C350 20 370 38 370 60 C370 84 346 88 342 104 V112" stroke="{P}" stroke-width="12"></path>'
      f'<circle cx="342" cy="134" r="8" fill="{P}" stroke="{P}"></circle>'
      + sparkle(30, 40, m))
    return _wrap("0 0 420 300", "Two speech bubbles and a question mark", b)

def film_small(m=W):
    b = (
      f'<rect x="100" y="30" width="200" height="124" rx="10" fill="none" stroke="{m}"></rect>'
      f'<path d="M186 70 L186 114 L220 92 Z" fill="{P}" stroke="{m}"></path>'
      f'<path d="M170 154 L156 178 M230 154 L244 178" stroke="{m}"></path>'
      f'<path d="M60 250 V206 C60 192 72 188 84 188 H316 C328 188 340 192 340 206 V250" stroke="{m}"></path>'
      f'<circle cx="170" cy="190" r="20" fill="#111111" stroke="{m}"></circle>'
      f'<circle cx="232" cy="192" r="19" fill="#111111" stroke="{m}"></circle>'
      f'<path d="M356 220 C356 236 376 236 376 220 L372 204 H360 Z" fill="{L}" stroke="{m}"></path><path d="M366 236 V252 M358 252 H374" stroke="{m}"></path>')
    return _wrap("0 0 420 270", "A couple on the sofa watching their film", b, 360)
