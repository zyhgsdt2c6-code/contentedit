import re, sys
from html.parser import HTMLParser
VOID={'area','base','br','col','embed','hr','img','input','link','meta','source','track','wbr','path','circle','rect','line','polyline','polygon','ellipse','use','stop'}
PINK='#F0177A'
def bg_of(style):
    m=re.search(r'background(?:-color)?:\s*([^;"]+)',style or '')
    if not m: return None
    v=m.group(1).strip()
    if 'transparent' in v or v.startswith('none'): return None
    return PINK if PINK.lower() in v.lower() else 'other'
class P(HTMLParser):
    def __init__(s,src):
        super().__init__(convert_charrefs=False); s.src=src; s.stack=[]; s.edits=[]
        s.lines=[0]
        for m in re.finditer('\n',src): s.lines.append(m.end())
    def off(s): l,c=s.getpos(); return s.lines[l-1]+c
    def eff(s):
        for t,b in reversed(s.stack):
            if b: return b
        return None
    def handle_starttag(s,tag,attrs):
        raw=s.get_starttag_text(); o=s.off()
        style=dict(attrs).get('style') or ''
        own=bg_of(style)
        e=own or s.eff()
        if e==PINK and tag not in ('svg','path','circle','rect','line','g','polyline','ellipse'):
            new=re.sub(r'(?<![-\w])color:\s*#111111\b','color: #FFFFFF',raw)
            new=re.sub(r'(?<![-\w])color:\s*#111\b(?!1)','color: #FFFFFF',new)
            if new!=raw: s.edits.append((o,raw,new))
        if e==PINK and tag=='text' and 'fill="#111111"' in raw:
            s.edits.append((o,raw,raw.replace('fill="#111111"','fill="#FFFFFF"')))
        if tag not in VOID and not raw.endswith('/>'): s.stack.append((tag,own))
    def handle_endtag(s,tag):
        for i in range(len(s.stack)-1,-1,-1):
            if s.stack[i][0]==tag: del s.stack[i:]; break
def lh(src):
    def fix(m):
        st=m.group(0)
        if 'Oswald' not in st and 'Caveat' not in st: return st
        def r(mm):
            v=float(mm.group(1))
            if v<=0.6: return mm.group(0)
            if v<=0.9: return 'line-height: 1'
            if v<1.1: return 'line-height: 1.1'
            return mm.group(0)
        return re.sub(r'line-height:\s*([0-9.]+)',r,st)
    return re.sub(r'style="[^"]*"',fix,src)
for f in sys.argv[1:]:
    src=open(f).read(); p=P(src); p.feed(src)
    out=src; n=0
    for o,raw,new in sorted(p.edits,reverse=True):
        assert out[o:o+len(raw)]==raw; out=out[:o]+new+out[o+len(raw):]; n+=1
    out2=lh(out)
    print(f, 'colour fixes', n, 'line-height changes', sum(1 for a,b in zip(re.findall(r'line-height:\s*[0-9.]+',out),re.findall(r'line-height:\s*[0-9.]+',out2)) if a!=b))
    open(f,'w').write(out2)
