from urllib.parse import quote
import re, sys, json, os, shutil
S = sys.argv[1]
SRC, OUT = f'{S}/pages', f'{S}/out'
MAIN = {'index.html': '', 'products.html': 'products', 'shipping.html': 'shipping', 'about_us.html': 'about_us', 'pay.html': 'pay'}
LANGS = {'es': ('Español', 'Spanish'), 'fr': ('Français', 'French'), 'ar': ('العربية', 'Arabic'), 'ru': ('Русский', 'Russian'), 'pt': ('Português', 'Portuguese'), 'el': ('Ελληνικά', 'Greek'), 'hy': ('Հայերեն', 'Armenian'), 'vi': ('Tiếng Việt', 'Vietnamese'), 'ms': ('Bahasa Melayu', 'Malay'), 'th': ('ไทย', 'Thai'), 'sw': ('Kiswahili', 'Swahili'), 'af': ('Afrikaans', 'Afrikaans'), 'am': ('አማርኛ', 'Amharic'), 'ha': ('Hausa', 'Hausa'), 'id': ('Bahasa Indonesia', 'Indonesian'), 'tr': ('Türkçe', 'Turkish'), 'bn': ('বাংলা', 'Bengali'), 'tl': ('Filipino', 'Filipino'), 'pl': ('Polski', 'Polish'), 'uk': ('Українська', 'Ukrainian'), 'it': ('Italiano', 'Italian'), 'de': ('Deutsch', 'German'), 'fa': ('فارسی', 'Persian'), 'ko': ('한국어', 'Korean'), 'ja': ('日本語', 'Japanese'), 'uz': ('Oʻzbekcha', 'Uzbek'), 'az': ('Azərbaycanca', 'Azerbaijani'), 'km': ('ខ្មែរ', 'Khmer'), 'lo': ('ລາວ', 'Lao'), 'my': ('မြန်မာ', 'Burmese')}
RTL = {'ar': ('IBM+Plex+Sans+Arabic:wght@400;500;600;700', "'IBM Plex Sans Arabic', 'Segoe UI', Tahoma, 'Noto Sans Arabic', sans-serif"), 'fa': ('Vazirmatn:wght@400;500;600;700;800', "'Vazirmatn', 'Segoe UI', Tahoma, 'Noto Sans Arabic', sans-serif")}
BASE = 'https://www.lpgpumps.in'
units = json.load(open(f'{S}/tr/units.json', encoding='utf-8'))
PHONE = '⁦+91 83840 85062⁩'
def load(lang):
    d = {}
    for line in open(f'{S}/tr/{lang}.tsv', encoding='utf-8'):
        line = line.rstrip('\n')
        if not line.strip(): continue
        i, t = line.split('\t', 1)
        if lang in RTL: t = t.replace('{PHONE}', PHONE)
        if lang == 'fr':
            t = re.sub(r' ([?!:;])', ' \\1', t); t = t.replace('« ', '« ').replace(' »', ' »').replace(' %', ' %')
        d[units[int(i)][1]] = t
    return d
TOK = re.compile(r'(<!--.*?-->|<style.*?</style>|<script.*?</script>|<svg.*?</svg>|<[^>]+>)', re.S)
ARABIC = re.compile(r'[؀-ۿ]')
KEEP = {'Telegram @lpgpumps', 'Telegram', '@lpgpumps', 'YAM', 'info@wingz.in', 'PayPal', 'EMS Speed Post', 'DHL Express', 'WhatsApp / Viber', 'lpgpumps.in · propanepumps.in', 'WhatsApp +91 83840 85062', 'Web', 'Motor', 'Manual', 'Contact', 'FAQ', 'Message', '1 HP', 'Carton'}
missing = {}
def tr_text(s, d, lang):
    k = s.strip()
    if not k: return s
    lead, trail = s[:len(s) - len(s.lstrip())], s[len(s.rstrip()):]
    if k in d: out = d[k]
    else:
        out = k
        if re.search(r'[A-Za-z]', k) and k not in KEEP: missing.setdefault(lang, set()).add(k)
    if lang in RTL and not ARABIC.search(out) and re.search(r'\d\S*\s+\S*\d|^[+≈]', out):
        out = '⁦' + out + '⁩'
    return lead + out + trail
def tr_attr(tag, names, d, lang):
    def rep(m):
        if m.group(1) not in names: return m.group(0)
        v = m.group(2)
        if v in d: return f'{m.group(1)}="{d[v]}"'
        if re.search(r'[A-Za-z]', v) and v not in KEEP: missing.setdefault(lang, set()).add(v)
        return m.group(0)
    return re.sub(r'\b(alt|aria-label|content)="([^"]*)"', rep, tag)
def url(lang, path):
    p = f'/{lang}/' if lang else '/'
    return BASE + p + path
NAMES = dict([('', 'English')] + [(k, v[0]) for k, v in LANGS.items()])
GLOBE = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.8 3 2.8 15 0 18M12 3c-2.8 3-2.8 15 0 18"/></svg>'
def switcher(cur, path, rtl=False):
    links = []
    for code, name in NAMES.items():
        href = (f'/{code}/' if code else '/') + (path or '')
        on = code == cur
        st = 'color: #FFFFFF; font-weight: 500; text-decoration: underline' if on else 'color: #C9D1D6; text-decoration: none'
        links.append(f'<a href="{href}" lang="{code or "en"}" hreflang="{code or "en"}" dir="auto" style="{st}; display: inline-flex; align-items: center; min-height: 40px"{" aria-current=\"page\"" if on else ""}>{name}</a>')
    return ('<details style="max-width: 100%"><summary style="cursor: pointer; display: inline-flex; align-items: center; gap: 8px; min-height: 44px; color: #FFFFFF; font-weight: 500; list-style: none">' + GLOBE
            + f'<span lang="{cur or "en"}">{NAMES[cur]}</span><span aria-hidden="true">&#9662;</span></summary>'
            + '<nav aria-label="Language" style="display: flex; flex-wrap: wrap; gap: 0 20px; padding: 2px 0 10px; max-width: 760px">' + ''.join(links) + '</nav></details>' + '<script>document.addEventListener(\'click\',function(e){var a=e.target.closest&&e.target.closest(\'a[hreflang]\');if(!a||!a.closest(\'nav[aria-label="Language"]\'))return;try{localStorage.setItem(\'yamLang\',a.getAttribute(\'hreflang\'))}catch(x){}});</script>')
BAR = re.compile(r'(<div style="padding: 10px 0">[^<]*</div>)\s*')
def add_switcher(h, cur, path):
    h2, n = BAR.subn(lambda m: m.group(1) + '\n' + switcher(cur, path) + '\n', h, count=1); assert n == 1
    return h2
LANDING = {'tr':'turkey','id':'indonesia','ha':'nigeria','am':'ethiopia','bn':'bangladesh','pl':'poland','uk':'ukraine','tl':'philippines','vi':'vietnam','es':'peru','fr':'mauritius','th':'thailand','sw':'kenya','af':'south-africa'}
NEWC = {'turkey':'Turkey','indonesia':'Indonesia','nigeria':'Nigeria','ethiopia':'Ethiopia','bangladesh':'Bangladesh','poland':'Poland','ukraine':'Ukraine','philippines':'Philippines','vietnam':'Vietnam'}
# English-only product pages, linked from the English footer so they are not orphans.
EN_ONLY = {'lpg-hand-pump': 'Manual LPG hand pump', 'propane-transfer-pump': 'Propane transfer pump'}
GUIDE = 'guide-fill-car-lpg-tank-from-cylinder'
# Translated guides: slug -> translation file pattern. A guide is built in every language that has a file.
GUIDE_FILES = {GUIDE: 'tr/guides/{l}.json', 'guide-lpg-cylinder-to-cylinder-transfer': 'tr/guides/cylinder/{l}.json'}
GUIDE_LANGS_OF = {g: [l for l in LANGS if os.path.exists(f'{S}/' + p.format(l=l))] for g, p in GUIDE_FILES.items()}
GUIDE_LANGS = GUIDE_LANGS_OF[GUIDE]
FOOT = re.compile(r'(<a href="/lpg-pump-kenya" (style="color: #B4BDC3[^"]*")>[^<]*</a>)')
def head_links(h, lang, path, codes=None):
    alts = ''.join(f'<link rel="alternate" hreflang="{c or "en"}" href="{url(c, path)}">\n' for c in (codes if codes is not None else [''] + list(LANGS))) + f'<link rel="alternate" hreflang="x-default" href="{url("", path)}">\n'
    h2, n = re.subn(r'<link rel="canonical" href="[^"]*">\n', f'<link rel="canonical" href="{url(lang, path)}">\n' + alts, h, count=1); assert n == 1
    return h2
if os.path.exists(OUT): shutil.rmtree(OUT)
shutil.copytree(SRC, OUT)
# English pages: switcher + hreflang on main pages; switcher only on landing pages
for f in sorted(os.listdir(SRC)):
    if not f.endswith('.html'): continue
    h = open(f'{SRC}/{f}', encoding='utf-8').read()
    if f in MAIN:
        h = head_links(add_switcher(h, '', MAIN[f]), '', MAIN[f])
    else:
        h = add_switcher(h, '', '')
        slug = f[len('lpg-pump-'):-5]
        loc = [l for l, s in LANDING.items() if s == slug]
        if loc: h = head_links(h, '', f[:-5], ['', loc[0]])
        if f[:-5] in GUIDE_LANGS_OF and GUIDE_LANGS_OF[f[:-5]]: h = head_links(h, '', f[:-5], [''] + GUIDE_LANGS_OF[f[:-5]])
    h, n = FOOT.subn(lambda m: m.group(1) + ''.join(f'<a href="/lpg-pump-{s}" {m.group(2)}>{nm}</a>' for s, nm in NEWC.items()) + ''.join(f'<a href="/{p}" {m.group(2)}>{nm}</a>' for p, nm in EN_ONLY.items()), h); assert n == 1, f
    open(f'{OUT}/{f}', 'w', encoding='utf-8').write(h)
for lang, (lname, ename) in LANGS.items():
    d = load(lang); os.makedirs(f'{OUT}/{lang}')
    d.update(json.load(open(f'{S}/tr/pay/{lang}.json', encoding='utf-8')))
    todo = dict(MAIN)
    if lang in LANDING:
        ld = json.load(open(f'{S}/tr/landing/{lang}.json', encoding='utf-8'))
        if lang == 'fr': ld = {k: re.sub(r' ([?!:;])', '\u00a0\\1', v) for k, v in ld.items()}
        d.update(ld); todo[f'lpg-pump-{LANDING[lang]}.html'] = f'lpg-pump-{LANDING[lang]}'
    for g, gl in GUIDE_LANGS_OF.items():
        if lang not in gl: continue
        gd = json.load(open(f'{S}/' + GUIDE_FILES[g].format(l=lang), encoding='utf-8'))
        if lang == 'fr': gd = {k: re.sub(r' ([?!:;])', '\u00a0\\1', v) for k, v in gd.items()}
        d.update(gd); todo[g + '.html'] = g
    for f, path in todo.items():
        landing = f not in MAIN
        h = open(f'{SRC}/{f}', encoding='utf-8').read()
        parts = TOK.split(h); out = []
        for part in parts:
            if part.startswith('<'):
                if part.startswith('<meta') and re.search(r'name="description"|og:description|og:title', part): part = tr_attr(part, {'content'}, d, lang)
                elif part.startswith('<img') or 'aria-label=' in part: part = tr_attr(part, {'alt', 'aria-label'}, d, lang)
                out.append(part)
            else: out.append(tr_text(part, d, lang))
        h = ''.join(out)
        t = re.search(r'<title>(.*?)</title>', open(f'{SRC}/{f}', encoding='utf-8').read()).group(1)
        h = re.sub(r'<title>.*?</title>', lambda m: '<title>' + d[t] + '</title>', h, count=1)
        # The hand pump page is English only: translated pages keep linking to their own products page.
        h = h.replace('href="/lpg-hand-pump"', 'href="/products#manual"')
        # internal links
        h = re.sub(r'href="/((?:products|shipping|about_us|pay)?)((?:#[^"]*)?)"', lambda m: f'href="/{lang}/{m.group(1)}{m.group(2)}"', h)
        h = h.replace(f'value="{BASE}/about_us#contact"', f'value="{BASE}/{lang}/about_us#contact"')
        h = h.replace('value="New enquiry from lpgpumps.in"', f'value="New enquiry from lpgpumps.in ({ename} page)"')
        if lang in LANDING:
            s = LANDING[lang]
            h = h.replace(f'href="/lpg-pump-{s}"', f'href="/{lang}/lpg-pump-{s}"')
            if s in NEWC: h, n = FOOT.subn(lambda m: m.group(1) + f'<a href="/{lang}/lpg-pump-{s}" {m.group(2)}>{d[NEWC[s]]}</a>', h); assert n == 1
        for g, gl in GUIDE_LANGS_OF.items():
            if lang in gl: h = h.replace(f'href="/{g}"', f'href="/{lang}/{g}"')
        h = add_switcher(h, lang, '' if landing else path); h = head_links(h, lang, path, ([''] + GUIDE_LANGS_OF[path]) if path in GUIDE_LANGS_OF else (['', lang] if landing else None))
        if lang in RTL:
            h = h.replace('<html lang="en">', f'<html lang="{lang}" dir="rtl">')
            h = h.replace('display=swap">', 'display=swap">\n<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=' + RTL[lang][0] + '&display=swap">', 1)
            a, b = h.index('<body>'), h.index('</body>')
            body = h[a:b]
            body = body.replace('text-align: left', 'text-align: @@R').replace('text-align: right', 'text-align: left').replace('text-align: @@R', 'text-align: right')
            body = body.replace('padding: 22px 24px 22px 0', 'padding: 22px 0 22px 24px')
            body = re.sub(r'letter-spacing: [^;"]+(; )?', '', body)
            body = re.sub(r'line-height: 1\.[01]\d?(?=[;"])', 'line-height: 1.4', body)
            body = re.sub(r"font-family: [^;\"]+", "font-family: " + RTL[lang][1], body)
            h = h[:a] + body + h[b:]
        else:
            h = h.replace('<html lang="en">', f'<html lang="{lang}">')
            if lang == 'el':
                h = h.replace('display=swap">', 'display=swap">\n<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Manrope:wght@500;600;700;800&family=Roboto+Mono:wght@400;500&display=swap">', 1)
                h = h.replace("font-family: 'Archivo', sans-serif", "font-family: 'Manrope', 'Segoe UI', Arial, sans-serif")
                h = h.replace("font-family: 'IBM Plex Mono', monospace", "font-family: 'Roboto Mono', 'IBM Plex Mono', monospace")
            if lang == 'hy':
                h = h.replace('display=swap">', 'display=swap">\n<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+Armenian:wght@400;500;600;700;800&display=swap">', 1)
                a, b = h.index('<body'), h.index('</body>')
                h = h[:a] + re.sub(r"font-family: [^;\"]+", "font-family: 'Noto Sans Armenian', 'IBM Plex Sans', 'Segoe UI', Arial, sans-serif", h[a:b]) + h[b:]
            FULL = {'th': ('IBM+Plex+Sans+Thai:wght@400;500;600;700', "'IBM Plex Sans Thai', 'Leelawadee UI', Tahoma, sans-serif"),
                    'am': ('Noto+Sans+Ethiopic:wght@400;500;600;700;800', "'Noto Sans Ethiopic', 'Nyala', 'IBM Plex Sans', sans-serif"),
                    'bn': ('Noto+Sans+Bengali:wght@400;500;600;700;800', "'Noto Sans Bengali', 'Nirmala UI', 'IBM Plex Sans', sans-serif"),
                    'ko': ('Noto+Sans+KR:wght@400;500;700;800', "'Noto Sans KR', 'Malgun Gothic', sans-serif"),
                    'ja': ('Noto+Sans+JP:wght@400;500;700;800', "'Noto Sans JP', 'Yu Gothic', 'Hiragino Sans', sans-serif"),
                    'km': ('Noto+Sans+Khmer:wght@400;500;600;700;800', "'Noto Sans Khmer', 'Khmer OS', 'Leelawadee UI', sans-serif"),
                    'lo': ('Noto+Sans+Lao:wght@400;500;600;700;800', "'Noto Sans Lao', 'Phetsarath OT', 'Leelawadee UI', sans-serif"),
                    'my': ('Noto+Sans+Myanmar:wght@400;500;600;700;800', "'Noto Sans Myanmar', 'Myanmar Text', 'Padauk', sans-serif"),
                    'ha': ('Noto+Sans:wght@400;500;600;700;800', "'Noto Sans', 'Segoe UI', Arial, sans-serif")}
            if lang in FULL:
                fam, stack = FULL[lang]
                h = h.replace('display=swap">', f'display=swap">\n<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={fam}&display=swap">', 1)
                a, b2 = h.index('<body'), h.index('</body>')
                body = re.sub(r"font-family: [^;\"]+", "font-family: " + stack, h[a:b2])
                if lang in ('km', 'lo', 'my'):
                    body = re.sub(r'line-height: 1\.(?:5|55)(?=[;"])', 'line-height: 1.8', body)
                    body = re.sub(r'line-height: 1(?:\.[0-2]\d?)?(?=[;"])', 'line-height: 1.45', body)
                elif lang in ('th', 'am', 'bn', 'ko', 'ja'):
                    body = re.sub(r'line-height: 1\.[01]\d?(?=[;"])', 'line-height: 1.3', body)
                h = h[:a] + body + h[b2:]
                if lang in ('km', 'lo', 'my'):
                    h = h.replace('body{margin:0}', 'body{margin:0;overflow-wrap:anywhere}', 1)
            if lang in ('ru', 'uk'):
                h = h.replace('display=swap">', 'display=swap">\n<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Golos+Text:wght@500;600;700;800&display=swap">', 1)
                h = h.replace("font-family: 'Archivo', sans-serif", "font-family: 'Golos Text', 'Archivo', 'Segoe UI', Arial, sans-serif")
        open(f'{OUT}/{lang}/{f}', 'w', encoding='utf-8').write(h)
# sitemap
sm = open(f'{OUT}/sitemap.xml', encoding='utf-8').read()
extra = ''.join(f'<url><loc>{url(l, p)}</loc></url>\n' for l in LANGS for p in MAIN.values()) + ''.join(f'<url><loc>{url(l, "lpg-pump-" + s)}</loc></url>\n' for l, s in LANDING.items()) + ''.join(f'<url><loc>{url(l, g)}</loc></url>\n' for g, gl in GUIDE_LANGS_OF.items() for l in gl)
open(f'{OUT}/sitemap.xml', 'w', encoding='utf-8').write(sm.replace('</urlset>', extra + '</urlset>'))

# ---- structured data (JSON-LD) for Google, built from each finished page ----
import html as _html
def _txt(s): return _html.unescape(re.sub(r'<[^>]+>', '', s)).strip()
SITE = 'https://www.lpgpumps.in'
ORG = {"@type": "Organization", "@id": SITE + "/#org", "name": "Wingz", "brand": {"@type": "Brand", "name": "YAM"},
       "url": SITE + "/", "logo": SITE + "/assets/yam-logo-blue.png", "address": {"@type": "PostalAddress", "addressLocality": "New Delhi", "addressCountry": "IN"},
       "sameAs": ["https://t.me/lpgpumps"]}
VIDEO_DATES = {'/assets/video-12v-dc.mp4': '2026-10-28', '/assets/video-220v-ac.mp4': '2026-10-28', '/assets/video-1hp.mp4': '2026-10-28', '/assets/video-manual.mp4': '2026-10-28'}
def add_jsonld(path):
    h = open(path, encoding='utf-8').read()
    if 'application/ld+json' in h: return
    lang = re.search(r'<html lang="([^"]+)"', h).group(1)
    can = re.search(r'<link rel="canonical" href="([^"]+)"', h)
    if not can: return
    url_ = can.group(1)
    graph = [ORG, {"@type": "WebSite", "@id": SITE + "/#site", "url": SITE + "/", "name": "YAM LPG Pumps", "publisher": {"@id": SITE + "/#org"}},
             {"@type": "WebPage", "url": url_, "name": _txt(re.search(r'<title>(.*?)</title>', h, re.S).group(1)), "inLanguage": lang, "isPartOf": {"@id": SITE + "/#site"}}]
    # Breadcrumb trail for every page below a home page.
    home = url('' if lang == 'en' else lang, '')
    if url_ != home:
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "YAM LPG Pumps", "item": home},
            {"@type": "ListItem", "position": 2, "name": re.split(r'\s*[|:：]\s*', _txt(re.search(r'<title>(.*?)</title>', h, re.S).group(1)))[0], "item": url_}]})
    # Pump videos, so they can show in video results.
    seen = set()
    for poster, src, label in re.findall(r'<video[^>]*poster="([^"]+)" src="([^"]+)" aria-label="([^"]+)"', h):
        if src in seen: continue
        seen.add(src)
        name = _html.unescape(label).split(':', 1)[-1].strip(); name = name[:1].upper() + name[1:]
        graph.append({"@type": "VideoObject", "name": name, "description": name, "thumbnailUrl": SITE + poster,
                      "contentUrl": SITE + src, "uploadDate": VIDEO_DATES.get(src, "2026-10-28"), "inLanguage": lang})
    # No Product nodes: the site shows no prices, and Google requires offers, review or
    # aggregateRating on Product markup. Add them back only with real prices (Offer).
    # A question may not run past its own </summary> (the language menu is a <details> too).
    qa = re.findall(r'<details[^>]*><summary[^>]*>((?:(?!</summary>).)*)</summary>\s*<p[^>]*>(.*?)</p>', h, re.S)
    if len(qa) >= 3:
        graph.append({"@type": "FAQPage", "url": url_, "mainEntity": [{"@type": "Question", "name": _txt(q), "acceptedAnswer": {"@type": "Answer", "text": _txt(a)}} for q, a in qa]})
    tag = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace('</', '<\\/') + '</script>\n'
    open(path, 'w', encoding='utf-8').write(h.replace('</head>', tag + '</head>', 1))
GUIDES_LINK = {'': ('/guides', 'LPG guides')}
for _l in GUIDE_LANGS:
    _g = json.load(open(f'{S}/tr/guides/{_l}.json', encoding='utf-8'))
    GUIDES_LINK[_l] = (f'/{_l}/{GUIDE}', _g['How to fill a car LPG tank from a gas cylinder.'].rstrip('.。 '))
FOOT_Q = re.compile(r'(<a href="(/[a-z]{2})?/shipping#faq" style="color: #B4BDC3;[^"]*">[^<]*</a>)')
def add_guides_link(path, lang):
    if lang not in GUIDES_LINK: return
    href, label = GUIDES_LINK[lang]
    h = open(path, encoding='utf-8').read()
    if f'href="{href}" style="color: #B4BDC3' in h: return
    st = FOOT_Q.search(h)
    if not st: return
    a = st.group(1); style = re.search(r'style="([^"]*)"', a).group(1)
    open(path, 'w', encoding='utf-8').write(h.replace(a, a + f'<a href="{href}" style="{style}">{label}</a>', 1))
# Pre-fill every WhatsApp message with the page it was sent from, so each enquiry shows its source.
WA = 'https://wa.me/918384085062'
PAGE_NAMES = {'index': 'home page', 'products': 'pumps page', 'shipping': 'shipping page', 'about_us': 'contact page',
              'pay': 'PayPal page', 'guides': 'guides page', 'lpg-pump-for-car': 'car pump page',
              'lpg-cylinder-transfer-pump': 'cylinder pump page', 'propane-transfer-pump': 'propane pump page'}
def wa_label(fn, lang):
    stem = fn[:-5]
    if stem in PAGE_NAMES: name = PAGE_NAMES[stem]
    elif stem.startswith('lpg-pump-'): name = stem[len('lpg-pump-'):].replace('-', ' ').title() + ' page'
    elif stem.startswith('guide-'): name = 'guide: ' + stem[len('guide-'):].replace('-', ' ')
    else: name = stem.replace('-', ' ') + ' page'
    return name + (', ' + LANGS[lang][1] if lang else '')
def add_wa_tag(path, fn, lang):
    h = open(path, encoding='utf-8').read()
    if WA + '"' not in h: return
    msg = 'Hello, I found you on lpgpumps.in (' + wa_label(fn, lang) + '). Please send me the price of a pump.'
    open(path, 'w', encoding='utf-8').write(h.replace('href="' + WA + '"', 'href="' + WA + '?text=' + quote(msg) + '"'))
FLYERS = {'dc12': 'yam-12v-dc-lpg-pump', 'ac220': 'yam-220v-ac-lpg-pump', 'commercial': 'yam-1hp-commercial-lpg-pump', 'belt': 'yam-1hp-belt-drive-lpg-pump', 'manual': 'yam-manual-lpg-pump'}
FLY = json.load(open(f'{S}/tr/flyers.json', encoding='utf-8'))
def add_flyer_buttons(path, lang):
    # products page: a "Download flyer (PDF)" button beside each model's quote button
    h = open(path, encoding='utf-8').read()
    label = FLY.get(lang, {}).get('Download flyer (PDF)', 'Download flyer (PDF)')
    for mid, f in FLYERS.items():
        i = h.index(f'<section id="{mid}"'); j = h.index('</section>', i)
        sec = h[i:j]
        m = re.search(r'href="[^"]*about_us#contact"', sec); assert m, (lang, mid)
        k = sec.index('</a>', m.start()) + 4
        btn = (f'\n<a href="/flyers/{lang or "en"}/{f}.pdf" download style="background: #FFFFFF; color: #0F1419; text-decoration: none; font-weight: 600; display: inline-flex; align-items: center; gap: 8px; min-height: 50px; padding: 0 20px; border-radius: 6px; border: 1.5px solid #0F1419">'
               '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12m0 0l-5-5m5 5l5-5M4 19h16"/></svg>'
               f'{label}</a>')
        h = h[:i] + sec[:k] + btn + sec[k:] + h[j:]
    open(path, 'w', encoding='utf-8').write(h)
from PIL import Image as _Image
_SIZES = {}
def _size(src):
    if src not in _SIZES:
        try: _SIZES[src] = _Image.open(f'{OUT}{src}').size
        except Exception: _SIZES[src] = None
    return _SIZES[src]
def tune_images(path):
    # width/height stop layout shift; the first image loads first, the rest only when scrolled near.
    h = open(path, encoding='utf-8').read()
    a = h.index('<body'); n = [0]
    def rep(m):
        tag = m.group(0); n[0] += 1
        if 'width=' in tag or 'loading=' in tag: return tag
        src = re.search(r'src="(/assets/[^"]+)"', tag)
        wh = _size(src.group(1)) if src else None
        extra = f' width="{wh[0]}" height="{wh[1]}"' if wh else ''
        extra += ' fetchpriority="high"' if n[0] == 1 else ' loading="lazy" decoding="async"'
        return tag[:4] + extra + tag[4:]
    open(path, 'w', encoding='utf-8').write(h[:a] + re.sub(r'<img\b[^>]*>', rep, h[a:]))
for root, _, fs in os.walk(OUT):
    for fn in fs:
        if fn.endswith('.html'):
            tune_images(os.path.join(root, fn))
            rel = os.path.relpath(root, OUT)
            add_guides_link(os.path.join(root, fn), '' if rel == '.' else rel)
            add_jsonld(os.path.join(root, fn))
            add_wa_tag(os.path.join(root, fn), fn, '' if rel == '.' else rel)
            if fn == 'products.html': add_flyer_buttons(os.path.join(root, fn), '' if rel == '.' else rel)
for l, m in missing.items(): print('MISSING', l, len(m), sorted(m)[:40])
print('built', sum(len(fs) for _, _, fs in os.walk(OUT)), 'files')
