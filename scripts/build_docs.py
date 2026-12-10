"""Builds the two documents the hub shows inside frames:
  src/embedded/design-system.html  (Tab 1)
  src/embedded/marketing.html      (Tab 4, sample website)
from source/design-system.html, the agreed design system page.
Usage: python3 scripts/build_docs.py"""
import json, os, re

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(f'{root}/source/design-system.html').read()

def cut(s, start, end, keep_end=True):
    a = s.index(start); b = s.index(end, a)
    return s[:a] + (s[b:] if keep_end else s[b + len(end):])

def swap(s, old, new, count=None):
    n = s.count(old)
    assert n > 0 and (count is None or n == count), (old[:60], n)
    return s.replace(old, new)

# ---------- MedSyn logo data, from the artwork the web app uses ----------
def logo_data():
    svg = open(f'{root}/source/medsyn-logo.svg').read()
    paths = re.findall(r'<path fill="(#[0-9A-Fa-f]{6})"[^>]*? d="([^"]+)"', svg)
    assert len(paths) == 2
    subs = []
    for fill, d in paths:
        for sub in re.findall(r'M[^M]+', d):
            pts = [(float(x), float(y)) for x, y in re.findall(r'(-?\d+\.?\d*),(-?\d+\.?\d*)', sub)]
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
            subs.append({'blue': fill.upper() == '#045082', 'd': sub.strip(), 'box': (min(xs), min(ys), max(xs), max(ys))})
    # The mark sits to the left of the wordmark: find the widest horizontal gap between shapes.
    edges = sorted((s['box'][0], s['box'][2]) for s in subs)
    reach = edges[0][1]; gap = (0, 0)
    for x0, x1 in edges[1:]:
        if x0 - reach > gap[1] - gap[0]: gap = (reach, x0)
        reach = max(reach, x1)
    split = (gap[0] + gap[1]) / 2
    def box(items):
        return [round(min(s['box'][0] for s in items), 1), round(min(s['box'][1] for s in items), 1),
                round(max(s['box'][2] for s in items), 1), round(max(s['box'][3] for s in items), 1)]
    mark = [s for s in subs if s['box'][2] < split]; word = [s for s in subs if s['box'][0] > split]
    assert len(mark) + len(word) == len(subs)
    role = lambda s: ('s1' if s['blue'] else 's2') if s in mark else ('med' if s['blue'] else 'ask')
    grouped = {}
    for s in subs: grouped.setdefault(role(s), []).append(s['d'])
    return {'paths': [[k, ' '.join(v)] for k, v in grouped.items()], 'mark': box(mark), 'word': box(word)}

a = src.index('const LOGO='); b = src.index('};', a) + 2
src = src[:a] + 'const LOGO=' + json.dumps(logo_data()) + ';' + src[b:]
src = swap(src, """'<path fill="'+f[ROLE[p[0]]]""", """'<path fill-rule="evenodd" fill="'+f[ROLE[p[0]]]""", 1)

# ---------- wording ----------
src = src.replace('medask.example', 'medsyn.example').replace('MedAsk', 'MedSyn')
src = swap(src, ' MedSyn and MedSyn share everything here except the wordmark.', '', 1)
src = swap(src, 'Brand guidelines, revised draft · 29 Nov 2026', 'Brand and design guidelines', 1)
src = swap(src, '<p>The same scale as the Figma kit. The numbers', '<p>One scale for every platform. The numbers', 1)
src = swap(src, "<p>The names are the Figma kit's and the code's: <b>spacing-xl</b> is 16 in both.</p>", '<p>Design and code use the same names: <b>spacing-xl</b> is 16 in both.</p>', 1)
src = swap(src, 'The name above each value is the one in the Figma kit and in code.', 'The name above each value is the one used in design and in code.', 1)
src = swap(src, '<h3>Same names in Figma and code</h3>', '<h3>Same names in design and code</h3>', 1)
src = swap(src, 'The Figma kit variable, the CSS variable', 'The design variable, the CSS variable', 1)
src = swap(src, '<th>Figma variable and CSS variable</th>', '<th>Variable</th>', 1)
src = swap(src, " The kit holds the full set, and each variable shows its CSS name in Figma's code panel.", '', 1)
src = swap(src, '>Deactivate</button>', '>Delete</button>', 1)

a = src.index('<p class="cap"', src.index('<section id="overview">')); b = src.index('</p>', a) + 4
assert 'recoloured from the vector artwork' in src[a:b]
src = src[:a] + src[b:]

# ---------- the sample marketing page becomes its own document (Tab 4) ----------
def balanced_div(s, start):
    depth = 0
    for m in re.finditer(r'<(/?)div\b', s[start:]):
        depth += -1 if m.group(1) else 1
        if depth == 0: return start + m.end() + 1
    raise ValueError('unbalanced')

head_end = src.index('</head>')
style = src[src.index('<style'):src.index('</style>') + 8]
m0 = src.index('<div class="mkp-root"'); m1 = balanced_div(src, m0)
logo_js = src[src.index('const LOGO='):src.index("document.getElementById('navLogo')")]
logo_js = logo_js[:logo_js.index('const ANCHOR=')] + logo_js[logo_js.index("const W='#FFFFFF'"):]
logo_js = re.sub(r'function lum\(h\).*?const f2=[^;]*;', '', logo_js, flags=re.S)
marketing = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>MedSyn sample website</title>
{style}
<style>html,body{{margin:0;padding:0;background:#FBFAF7}}.mkp-scroll{{height:auto;overflow:visible}}</style>
</head><body><div class="mkp"style="border:0;border-radius:0;box-shadow:none"><div class="mkp-scroll">{src[m0:m1]}</div></div>
<script>{logo_js}</script></body></html>"""

# ---------- Tab 1 keeps brand, foundations and components ----------
a = src.index('<h3>The second brand name</h3>'); b = src.index('</section>', a)
src = src[:a] + src[b:]
src = cut(src, '<section id="product">', '</main>')
for link in ('product', 'marketing', 'platforms', 'decisions'):
    src = swap(src, f'  <a href="#{link}">{link.capitalize()}</a>\n', '', 1)
src = swap(src, '  <h6>In use</h6>\n', '', 1)
src = re.sub(r'<link[^>]*fonts\.g(oogleapis|static)\.com[^>]*>\n?', '', src)
src = src.replace('url("fonts/', 'url("/fonts/')
marketing = marketing.replace('url("fonts/', 'url("/fonts/')

# The page script also drives the sections removed above. Give it empty, hidden
# stand-ins for the elements it looks up, so the rest of the script still runs.
script_at = src.index('<script>', src.index('</main>'))
stub = ("<script>(function(){var find=document.getElementById.bind(document);"
        "document.getElementById=function(id){var e=find(id);if(!e){e=document.createElement('div');"
        "e.id=id;e.hidden=true;document.body.appendChild(e)}return e}})();</script>\n")
src = src[:script_at] + stub + src[script_at:]

# Inside a frame, a "#section" link would load the hub itself into the frame.
# Scroll to the section instead.
anchors = ("<script>document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href]');"
           "if(!a)return;var h=a.getAttribute('href');if(h.charAt(0)!=='#'){e.preventDefault();return}"
           "e.preventDefault();var t=h.length>1&&document.getElementById(h.slice(1));"
           "if(t)t.scrollIntoView({behavior:'smooth',block:'start'})});</script>")
src = src.replace('</body>', '<style>#navLogo{display:none}</style>' + anchors + '</body>')  # the hub header already carries the logo
marketing = marketing.replace('</body>', anchors + '</body>')

for name, doc in (('design-system', src), ('marketing', marketing)):
    for word in ('MedAsk', 'Figma', '—', 'medask'):
        assert word not in doc, (name, word)
    os.makedirs(f'{root}/src/embedded', exist_ok=True)
    open(f'{root}/src/embedded/{name}.html', 'w').write(doc)
    print(name, len(doc))
