#!/usr/bin/env python3
"""Builds /ar/index.html and /ru/index.html from /index.html (the English homepage).

Edit index.html (and tools/home-i18n.json for translations), then run:  python3 tools/build-homes.py
Do not edit ar/index.html or ru/index.html by hand: they are overwritten."""
import html, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
dic = json.load(open(os.path.join(ROOT, 'tools/home-i18n.json'), encoding='utf-8'))
TEXT, ATTR = dic['text'], dic['attributes']
META = {
  'ar': {'title': 'تأجير سيارات فاخرة في دبي: رولز رويس، جي 63 | EliteFleet',
         'desc': 'استأجر رولز رويس، لامبورغيني، فيراري، جي 63 والمزيد في دبي. بدون تأمين، بالساعة أو اليوم أو الشهر، مع التوصيل إلى الفندق أو المطار. مفتوحة يومياً.',
         'og': 'EliteFleet — تأجير سيارات فاخرة في دبي', 'locale': 'ar_AE', 'biz': 'تأجير سيارات فاخرة ورياضية في دبي: رولز رويس، لامبورغيني، مرسيدس AMG، رينج روفر، جي إم سي، فيراري وبي إم دبليو.',
         'fonts': '&family=Amiri:wght@400;700&family=IBM+Plex+Sans+Arabic:wght@300;400;500;600;700'},
  'ru': {'title': 'Аренда авто люкс в Дубае: Rolls-Royce, G 63 | EliteFleet',
         'desc': 'Аренда авто люкс в Дубае: Rolls-Royce, Lamborghini, Ferrari, G 63. Без депозита, от часа до месяца, доставка в отель, аэропорт. Ежедневно.',
         'og': 'EliteFleet — аренда авто люкс в Дубае', 'locale': 'ru_RU', 'biz': 'Аренда люксовых и спортивных авто в Дубае: Rolls-Royce, Lamborghini, Mercedes-AMG, Range Rover, GMC, Ferrari и BMW.',
         'fonts': '&family=Playfair+Display:ital,wght@0,400..700;1,400..700'},
}
TOK = re.compile(r'<(script|style|svg)\b.*?</\1>|<!--.*?-->|<[^>]*>|[^<]+', re.S)
esc = lambda t: html.escape(t, quote=False)
ruPl = lambda n, a, b, c: a if n % 10 == 1 and n % 100 != 11 else b if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else c

def translate(s, lang):
    if s in TEXT: return TEXT[s][lang]
    m = re.match(r'^Reserve the (.+)$', s)
    if m: return {'ru': 'Забронировать ', 'ar': 'احجز '}[lang] + m.group(1)
    m = re.match(r'^See all (\d+) cars$', s)
    if m:
        n = int(m.group(1))
        return 'Все %d %s' % (n, ruPl(n, 'автомобиль', 'автомобиля', 'автомобилей')) if lang == 'ru' else 'شاهد جميع السيارات (%d)' % n
    return s

def attribute(v, lang):
    t = html.unescape(v)
    if t in ATTR: return ATTR[t][lang]
    if t in TEXT: return TEXT[t][lang]
    m = re.match(r'^Share the (.+) on WhatsApp$', t)
    if m: return {'ru': 'Поделиться %s в WhatsApp', 'ar': 'شارك %s عبر واتساب'}[lang] % m.group(1)
    m = re.match(r'^Save (.+) to your shortlist$', t)
    if m: return {'ru': 'Добавить %s в избранное', 'ar': 'حفظ %s في المفضلة'}[lang] % m.group(1)
    return t

def one(s, a, b, count=1):
    assert s.count(a) >= 1 and (count is None or s.count(a) == count), 'expected %s of: %s' % (count, a[:90])
    return s.replace(a, b)

def rebase(s):
    """cars/, rent/ exist inside each language folder; img/, videos/ and blog/ are shared"""
    s = re.sub(r'(?<![\w./-])(img|videos)/(?=[\w-]+(?:/[\w-]+)?\.(?:webp|mp4|jpg|png))', r'../\1/', s)
    return s.replace('href="blog/"', 'href="../blog/"')

def build(lang):
    M = META[lang]; url = 'https://efcars.ae/%s/' % lang
    i = src.index('<body'); head, body = src[:i], src[i:]
    title = re.search(r'<title>(.*?)</title>', head).group(1); desc = re.search(r'<meta name="description" content="([^"]*)"', head).group(1)
    head = one(head, '<html lang="en"', '<html lang="%s"%s' % (lang, ' dir="rtl"' if lang == 'ar' else ''))
    head = one(head, '<title>%s</title>' % title, '<title>%s</title>' % esc(M['title']))
    head = one(head, desc, html.escape(M['desc'], quote=True), 2)
    head = one(head, '<meta property="og:title" content="EliteFleet — Luxury Car Rental in Dubai">', '<meta property="og:title" content="%s">' % M['og'])
    head = one(head, '<meta property="og:locale" content="en_GB">', '<meta property="og:locale" content="%s">' % M['locale'])
    head = one(head, '<meta property="og:locale:alternate" content="%s">' % M['locale'], '<meta property="og:locale:alternate" content="en_GB">')
    head = one(head, '<meta property="og:url" content="https://efcars.ae/">', '<meta property="og:url" content="%s">' % url)
    head = one(head, '<link rel="canonical" href="https://efcars.ae/">', '<link rel="canonical" href="%s">' % url)
    head = one(head, 'content="EliteFleet luxury car rental in Dubai"', 'content="%s"' % attribute('EliteFleet luxury car rental in Dubai', lang))
    head = one(head, '&family=Manrope:wght@300..800', '&family=Manrope:wght@300..800' + M['fonts'], 2)
    # structured data: same business, links to this language's car pages
    j = re.search(r'(<script type="application/ld\+json">)(.*?)(</script>)', head, re.S); d = json.loads(j.group(2))
    raw = json.dumps(d, ensure_ascii=False, separators=(',', ':'))
    raw = re.sub(r'https://efcars\.ae/cars/([\w-]+)\.html', r'https://efcars.ae/%s/cars/\1.html' % lang, raw); d = json.loads(raw)
    d['@graph'][0]['description'] = M['biz']
    head = head[:j.start(2)] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + head[j.end(2):]
    # body text, image descriptions and placeholders
    out, intro = [], body.index('<a class="skip"')
    left = []
    for m in TOK.finditer(body):
        t = m.group(0)
        if m.start() >= intro and not t.startswith('<'):
            k = html.unescape(t).strip()
            if k:
                v = translate(k, lang)
                if v == k: left.append(k)
                a, b = len(t) - len(t.lstrip()), len(t.rstrip())
                t = t[:a] + esc(v) + t[b:]
        elif m.start() >= intro and not m.group(1) and not t.startswith('<!'):
            t = re.sub(r'\b(aria-label|alt|placeholder|title|data-(?:wide|tall)-(?:alt|label))="([^"]+)"', lambda x: '%s="%s"' % (x.group(1), html.escape(attribute(x.group(2), lang), quote=True)) if 'data-lang' not in t else x.group(0), t)
        out.append(t)
    body = ''.join(out)
    # language links
    for l, h in (('en', './'), ('ru', 'ru/'), ('ar', 'ar/')):
        new = './' if l == lang else '../' + ('' if l == 'en' else l + '/')
        body = one(body, 'href="%s" data-lang="%s"' % (h, l), 'href="%s" data-lang="%s"' % (new, l), 2)
    body = re.sub(r'(data-lang="en"[^>]*?) aria-current="true"', r'\1', body)
    body = re.sub(r'(data-lang="%s" [^>]*?)>' % lang, r'\1 aria-current="true">', body)
    # this language's dictionary, for text the script writes
    body = re.sub(r'const I18N = \{\};[^\n]*', lambda _: 'const I18N = ' + json.dumps({k: {lang: v[lang]} for k, v in TEXT.items()}, ensure_ascii=False, separators=(',', ':')) + ';', body, count=1)
    page = rebase(head + body)
    page = page.replace('<!doctype html>', '<!doctype html>\n<!-- Built from /index.html by tools/build-homes.py. Edit that file, not this one. -->', 1)
    os.makedirs(os.path.join(ROOT, lang), exist_ok=True)
    open(os.path.join(ROOT, lang, 'index.html'), 'w', encoding='utf-8', newline='').write(page)
    return page, sorted(set(left))

if __name__ == '__main__':
    for l in ('ar', 'ru'):
        p, left = build(l)
        print(l, len(p), 'characters; kept as is:', [x for x in left if re.search(r'[A-Za-z]{3}', x)] if '-v' in sys.argv else len(left))
