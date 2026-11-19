import os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import domy as D

KOREN = D.KOREN
VERZE = 5
STRANKY = ['cena', 'jak-to-probiha', 'doprava-a-montaz', 'glamping', 'stavebni-povoleni', 'caste-dotazy',
           'celorocni-bydleni', 'obytny-kontejner', 'kontakt', 'poptavka', 'podminky', 'zasady-ochrany-soukromi', '404', 'odhlasit']
ODDEL = '<span aria-hidden="true">/</span>'


def cti(jm):
    with open(os.path.join(KOREN, jm), encoding='utf-8') as f:
        return f.read()


def zapis(jm, text):
    with open(os.path.join(KOREN, jm), 'w', encoding='utf-8') as f:
        f.write(text)


def cisty(t):
    return re.sub(r'\s+', ' ', t).strip()


def drobky(vnitrek):
    casti = [cisty(c) for c in re.split(r'\s/\s', cisty(vnitrek))]
    return '<nav class="dh-kde" aria-label="Drobečková navigace">' + ODDEL.join(casti) + '</nav>'


def obraz(tag):
    tag = re.sub(r'\sclass="[^"]*"', '', tag)
    tag = re.sub(r'sizes="[^"]*"', 'sizes="(max-width:900px) 100vw, 680px"', tag)
    if 'alt=""' in tag:
        tag = tag.replace('alt=""', 'alt="Modulový dům Flexi House, vizualizace"')
    return tag


def tlacitka(blok):
    out = []
    for i, m in enumerate(re.finditer(r'<a class="(btn|link)[^"]*" href="([^"]+)">(.*?)</a>', blok, re.S)):
        if i == 0:
            out.append(f'<a class="rd-tl rd-tl--tmave" href="{m.group(2)}">{cisty(m.group(3))}{D.SIP_TL}</a>')
        else:
            out.append(f'<a class="dh-odkaz" href="{m.group(2)}">{cisty(m.group(3))}</a>')
    return '\n        '.join(out)


def hero(kde, h1, perex, cena, pozn, akce, img):
    radky = [f'      {kde}', f'      <h1 id="dh-h1">{h1}</h1>']
    if perex:
        radky.append(f'      <p class="dh-perex">{perex}</p>')
    if cena:
        radky.append(f'      <p class="dh-cena">{cena}</p>')
    if pozn:
        radky.append(f'      <p class="ob2-hero__pozn">{pozn}</p>')
    if akce:
        radky.append(f'      <div class="dh-akce">\n        {akce}\n      </div>')
    return ('<section class="dh-hero ob2-hero" aria-labelledby="dh-h1">\n  <div class="wrap dh-hero__in">\n    <div class="dh-hero__text">\n'
            + '\n'.join(radky) + f'\n    </div>\n    <div class="dh-obraz dh-obraz--foto">\n      {obraz(img)}\n    </div>\n  </div>\n</section>\n')


def hero_pr(s):
    m = re.search(r'<section class="pr-hero">.*?\n</section>\n', s, re.S)
    if not m:
        return s
    b = m.group(0)
    img = re.search(r'<img class="pr-hero__foto"[^>]*>', b, re.S).group(0)
    kde = drobky(re.search(r'<p class="pr-hero__kde">(.*?)</p>', b, re.S).group(1))
    h1 = cisty(re.search(r'<h1>(.*?)</h1>', b, re.S).group(1))
    p = re.search(r'</h1>\s*<p>(.*?)</p>', b, re.S)
    c = re.search(r'<p class="pr-hero__cena">(.*?)(?:<small>(.*?)</small>)?</p>', b, re.S)
    go = re.search(r'<div class="pr-hero__go">(.*?)</div>', b, re.S)
    novy = hero(kde, h1, cisty(p.group(1)) if p else '', cisty(c.group(1)) if c else '',
                cisty(c.group(2)) if c and c.group(2) else '', tlacitka(go.group(1)) if go else '', img)
    return s[:m.start()] + novy + s[m.end():]


def hero_ob(s):
    m = re.search(r'<div class="ob-hero[^"]*">.*?<nav class="wrap ob-kde"[^>]*>(.*?)</nav>\n', s, re.S)
    if not m:
        return s
    b = m.group(0)
    img = re.search(r'<img[^>]*>', b, re.S).group(0)
    kde = drobky(m.group(1).replace('Flexi&nbsp;House', 'Domů'))
    h1 = cisty(re.search(r'<h1>(.*?)</h1>', b, re.S).group(1))
    p = re.search(r'<p class="ob-hero__lead">(.*?)</p>', b, re.S)
    go = re.search(r'<div class="ob-hero__go">(.*?)</div>', b, re.S)
    novy = hero(kde, h1, cisty(p.group(1)) if p else '', '', '', tlacitka(go.group(1)) if go else '', img)
    return s[:m.start()] + novy + s[m.end():]


def hero_kt(s):
    m = re.search(r'<div class="wrap">\s*<div class="kthero">.*?</div>\s*</div>\s*</div>\n', s, re.S)
    if not m:
        return s
    b = m.group(0)
    img = re.search(r'<img class="kthero__foto"[^>]*>', b, re.S).group(0)
    kde = drobky(re.search(r'<nav class="kthero__kde"[^>]*>(.*?)</nav>', b, re.S).group(1))
    novy = hero(kde, 'Kontakt', 'Zavolejte, napište nebo se přijeďte podívat do&nbsp;Litomyšle. Na&nbsp;poptávku odpovídáme do&nbsp;24&nbsp;hodin.', '', '',
                f'<a class="rd-tl rd-tl--tmave" href="tel:+420607321543">607 321 543{D.SIP_TL}</a>\n        <a class="dh-odkaz" href="/poptavka">Poslat poptávku</a>', img)
    return s[:m.start()] + novy + s[m.end():]


PLNE = {
    'cena': ('img/blender/vista-banner-1200w.webp 1200w, img/blender/vista-banner-2050w.webp 2050w', 'img/blender/vista-banner-2050w.webp', 2050, 1070,
             'Modulový dům Vista na zahradě s terasou a fotovoltaikou, vizualizace', '62% 62%'),
    'kontakt': ('img/blender/vista-vecer-pruh-800w.webp 800w, img/blender/vista-vecer-pruh-1350w.webp 1350w', 'img/blender/vista-vecer-pruh-1350w.webp', 1350, 760,
                'Modulový dům Vista večer s rozsvícenou terasou, vizualizace', '50% 60%'),
}


def hero_plny(s, jm):
    if jm not in PLNE or 'ob2-plny' in s:
        return s
    m = re.search(r'<section class="dh-hero ob2-hero".*?</section>\n', s, re.S)
    if not m:
        return s
    b = m.group(0)
    srcset, src, w, h, alt, poz = PLNE[jm]
    h1 = re.search(r'<h1 id="dh-h1">(.*?)</h1>', b, re.S).group(1)
    p = re.search(r'<p class="dh-perex">(.*?)</p>', b, re.S)
    akce = []
    for i, a in enumerate(re.finditer(r'<a class="(?:rd-tl rd-tl--tmave|dh-odkaz)" href="([^"]+)">(.*?)</a>', b, re.S)):
        if i == 0:
            akce.append(f'<a class="rd-tl" href="{a.group(1)}">{a.group(2)}</a>')
        else:
            akce.append(f'<a class="rd-hero__tel" href="{a.group(1)}">{a.group(2)}</a>')
    perex = f'\n      <p class="rd-hero__perex">{p.group(1)}</p>' if p else ''
    novy = f"""<section class="rd-hero ob2-plny" aria-labelledby="dh-h1">
  <img class="rd-hero__video" src="{src}" srcset="{srcset}" sizes="100vw" width="{w}" height="{h}" alt="{alt}" fetchpriority="high" decoding="async" style="object-position:{poz}">
  <div class="hero__hlidac" aria-hidden="true"></div>
  <div class="rd-hero__in">
    <div class="wrap">
      <h1 id="dh-h1">{h1}</h1>{perex}
      <div class="rd-hero__akce">
        {chr(10).join(akce)}
      </div>
    </div>
  </div>
</section>
"""
    s = s[:m.start()] + novy + s[m.end():]
    s = re.sub(r'<header class="top[^"]*">', '<header class="top top--nad top--nad-tmava">', s, count=1)
    s = re.sub(r'<link rel="preload" as="image"[^>]*>\n', '', s)
    s = s.replace('</head>', f'<link rel="preload" as="image" href="{src}" imagesrcset="{srcset}" imagesizes="100vw" fetchpriority="high">\n</head>', 1)
    return s


def zaver(s, jm):
    for vzor in (r'<section class="pr-cta[^"]*">.*?</section>\n', r'<section class="ob-zaver"[^>]*>.*?</section>\n'):
        m = re.search(vzor, s, re.S)
        if not m:
            continue
        b = m.group(0)
        h2 = cisty(re.search(r'<h2[^>]*>(.*?)</h2>', b, re.S).group(1))
        p = cisty(re.search(r'</h2>\s*<p>(.*?)</p>', b, re.S).group(1))
        s = s[:m.start()] + D.poptat(h2, p) + '\n' + s[m.end():]
        if "getElementById('lead')" not in s:
            skripty = D.SKRIPT_LEAD.replace("form:'homepage'", "form:'" + jm + "'") + '\n' + D.skript_pruvodce() + '\n'
            s = s.replace('</body>', skripty + '</body>')
    return s


def hlava(s):
    if 'assets/domov.css' not in s:
        s = re.sub(r'(<link rel="stylesheet" href="assets/flexi\.css[^>]*>\n)', r'\1<link rel="stylesheet" href="assets/domov.css?v=56">\n', s, count=1)
    s = re.sub(r'<link rel="stylesheet" href="assets/obsah2\.css[^>]*>\n', '', s)
    s = re.sub(r'(<link rel="stylesheet" href="assets/dum\.css[^>]*>\n)', rf'\1<link rel="stylesheet" href="assets/obsah2.css?v={VERZE}">\n', s, count=1)
    s = s.replace('<body class="ob-str ob2">', '<body class="ob2">').replace('<body class="ob-str">', '<body>')
    m = re.search(r'<body([^>]*)>', s)
    if 'ob2' not in m.group(1):
        c = re.search(r'class="([^"]*)"', m.group(1))
        novy = f'<body class="{c.group(1)} ob2">' if c else '<body class="ob2">'
        s = s[:m.start()] + novy + s[m.end():]
    if 'ob2-plny' not in s:
        s = s.replace('  <div class="hero__hlidac" aria-hidden="true"></div>\n', '')
    elif 'hero__hlidac' not in s:
        s = s.replace('  <div class="rd-hero__in">', '  <div class="hero__hlidac" aria-hidden="true"></div>\n  <div class="rd-hero__in">', 1)
    return s


if __name__ == '__main__':
    for jm in (sys.argv[1:] or STRANKY):
        soubor = jm + '.html'
        s = cti(soubor)
        s = hero_pr(s)
        s = hero_ob(s)
        s = hero_kt(s)
        s = hero_plny(s, jm)
        s = zaver(s, jm)
        s = hlava(s)
        zapis(soubor, s)
        print('ok', soubor)
