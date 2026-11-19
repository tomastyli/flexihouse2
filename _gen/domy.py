import os, re, json

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZDROJ = os.path.join(KOREN, '_gen', 'zdroj')
VERZE_CSS = 8


def cti(cesta):
    with open(cesta, encoding='utf-8') as f:
        return f.read()


def zapis(cesta, text):
    with open(os.path.join(KOREN, cesta), 'w', encoding='utf-8') as f:
        f.write(text)


def vyrez(s, zacatek, konec, vcetne=True):
    a = s.index(zacatek)
    b = s.index(konec, a) + (len(konec) if vcetne else 0)
    return s[a:b]


INDEX = cti(os.path.join(KOREN, 'index.html'))

HLAVICKA = vyrez(INDEX, '<header class="top">', '</header>') + '\n\n' + vyrez(INDEX, '<div class="menu" id="menu" hidden>', '\n</div>\n')
CESTA = vyrez(INDEX, '<section class="cesta"', '</section>')
POPTAT = vyrez(INDEX, '<section class="poptat" id="kontakt"', '</section>')
PATA = vyrez(INDEX, '<footer class="foot">', '</footer>')
SKRIPT_LEAD = vyrez(INDEX, '<script>\n(function(){\n  var f = document.getElementById(\'lead\');', '</script>')

ODKAZY = [
    ('href="#kontakt">\n          <img src="/img/katalog/vista-800w.webp"', 'href="/vista">\n          <img src="/img/katalog/vista-800w.webp"'),
    ('<li><a href="/#domy">Modulový dům Vista</a></li>', '<li><a href="/vista">Modulový dům Vista</a></li>'),
    ('<li><a href="/#domy">Modulový dům Tenuta</a></li>', '<li><a href="/tenuta">Modulový dům Tenuta</a></li>'),
]
for a, b in ODKAZY:
    HLAVICKA = HLAVICKA.replace(a, b)
    PATA = PATA.replace(a, b)

DOMY = {
    'vista': dict(nazev='Modulový dům Vista', kratce='Vista', url='/vista', karta='vista', model='Modulový dům Vista',
                  co='Dům do tvaru L s terasou', cena='cena na poptávku',
                  alt='Modulový dům Vista, tři moduly do tvaru L s terasou'),
    'tenuta': dict(nazev='Modulový dům Tenuta', kratce='Tenuta', url='/tenuta', karta='tenuta', model='Modulový dům Tenuta',
                   co='Velký bungalov 5+kk s terasou', cena='cena na poptávku',
                   alt='Modulový dům Tenuta, osm modulů do tvaru L s terasou'),
    'rozkladaci': dict(nazev='Rozkládací dům', kratce='Rozkládací dům', url='/rozkladaci-dum', karta='dum', model='Rozkládací dům Flexi House',
                       co='Přijede složený, rozloží se na místě', cena='od 399 000 Kč bez DPH',
                       alt='Rozkládací modulární dům s krytou terasou'),
    'office': dict(nazev='Kancelářský kontejner', kratce='Kancelář', url='/flexi-office', karta='office', model='Flexi Office',
                   co='Skladem, odjíždí za pár dní', cena='od 100 000 Kč bez DPH',
                   alt='Kancelářský kontejner, bílý kvádr s tmavým rámem'),
    'bistro': dict(nazev='Bistro kontejner', kratce='Bistro', url='/katalog#kontakt', karta='bistro', model='Bistro kontejner',
                   co='Výdejní okénko a pult, zbytek podle vás', cena='cena podle zadání',
                   alt='Bistro kontejner s výklopným výdejním okénkem'),
    'namiru': dict(nazev='Dům na míru', kratce='Na míru', url='/dum-na-miru', karta='namiru', model='Dům na míru',
                   co='Sestavíme podle vašeho zadání', cena='cena individuálně',
                   alt='Dvoupodlažní sestava kontejnerů s venkovním schodištěm'),
}
PORADI = ['vista', 'tenuta', 'rozkladaci', 'office', 'bistro', 'namiru']

SIP = '<span class="dum__sip" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 5 7 7-7 7"/></svg></span>'
SIP_TL = '<span class="rd-tl__sip" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M7 17 17 7M8 7h9v9"/></svg></span>'


def karta(klic, h='h2', sizes='(max-width:700px) 46vw, 380px'):
    d = DOMY[klic]
    k = d['karta']
    return f'''    <a class="dum fh-rv" href="{d['url']}">
      <img src="img/katalog/karta-{k}-800w.webp" width="800" height="600" alt="{d['alt']}" loading="lazy"
           srcset="img/katalog/karta-{k}-480w.webp 480w, img/katalog/karta-{k}-800w.webp 800w, img/katalog/karta-{k}-1200w.webp 1200w"
           sizes="{sizes}">
      <{h}>{d['nazev']}</{h}>
      <span class="dum__co">{d['co']}</span>
      <span class="dum__cena">{d['cena']}</span>
      {SIP}
    </a>'''


def poptat(nadpis, podnadpis, model=None):
    s = POPTAT
    s = s.replace('<h2 id="poptat-h">Pošleme vám cenu</h2>', f'<h2 id="poptat-h">{nadpis}</h2>')
    s = s.replace('<p>Pár otázek a máte to za sebou.</p>', f'<p>{podnadpis}</p>')
    volby = '\n'.join(
        f'            <button type="button" class="vol" data-q="dum" data-v="{DOMY[k]["model"]}" aria-pressed="false">'
        f'<img src="img/katalog/karta-{DOMY[k]["karta"]}-480w.webp" width="480" height="360" alt="" loading="lazy">'
        f'<span>{DOMY[k]["kratce"]}</span></button>' for k in PORADI)
    s = re.sub(r'<div class="vol__mriz">.*?</div>', '<div class="vol__mriz vol__mriz--6">\n' + volby + '\n          </div>', s, count=1, flags=re.S)
    if model:
        s = s.replace('<form class="pruv" id="lead" novalidate>', f'<form class="pruv" id="lead" novalidate data-dum="{model}">')
    return s


def skript_pruvodce():
    s = vyrez(INDEX, "<script>\n(function () {\n  var f = document.getElementById('lead');", '</script>')
    s = s.replace("  uloz();\n  ukaz(1);",
                  "  if (f.dataset.dum) {\n    odp.dum = f.dataset.dum;\n"
                  "    f.querySelectorAll('[data-q=\"dum\"]').forEach(function (x) { x.setAttribute('aria-pressed', String(x.dataset.v === odp.dum)); });\n"
                  "  }\n  uloz();\n  ukaz(f.dataset.dum ? 2 : 1);")
    return s


def hlava(titulek, popis, url, og, ld, preload=''):
    return f'''<!DOCTYPE html>
<html lang="cs">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script>document.documentElement.className+=" js-reveal"</script>
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="icon" href="/favicon.svg?v=10" type="image/svg+xml">
<link rel="icon" href="/favicon-96.png?v=10" type="image/png" sizes="96x96">
<link rel="apple-touch-icon" href="/apple-touch-icon.png?v=10">
<link rel="manifest" href="/site.webmanifest?v=10">
<link rel="canonical" href="https://flexihouse.cz{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Flexi House">
<meta property="og:locale" content="cs_CZ">
<meta property="og:title" content="{titulek}">
<meta property="og:description" content="{popis}">
<meta property="og:url" content="https://flexihouse.cz{url}">
<meta property="og:image" content="https://flexihouse.cz/img/og/{og}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<title>{titulek}</title>
<meta name="description" content="{popis}">
<link rel="stylesheet" href="assets/flexi.css?v=53">
<link rel="stylesheet" href="assets/domov.css?v=56">
<link rel="stylesheet" href="assets/flexi-poradce.css?v=11">
<link rel="stylesheet" href="assets/dum.css?v={VERZE_CSS}">
{ld}
<link rel="preload" href="fonts/satoshi-500.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/satoshi-400.woff2" as="font" type="font/woff2" crossorigin>
{preload}</head>
<body>

{HLAVICKA}

<main>
'''


def konec(formular):
    return f'''</main>

{PATA}

<script src="assets/cookies.js?v=13" defer></script>
<script src="assets/flexi.js?v=26" defer></script>
<script src="assets/flexi-poradce.js?v=10" defer></script>

{SKRIPT_LEAD.replace("form:'homepage'", "form:'" + formular + "'")}
{skript_pruvodce()}
</body>
</html>
'''


def drobky(nazev):
    return f'<nav class="dh-kde" aria-label="Drobečková navigace"><a href="/">Domů</a><span aria-hidden="true">/</span><a href="/katalog">Domy</a><span aria-hidden="true">/</span><span aria-current="page">{nazev}</span></nav>'


def hero(klic, h1, perex, cena, druhy=''):
    d = DOMY[klic]
    k = d['karta']
    return f'''<section class="dh-hero" aria-labelledby="dh-h1">
  <div class="wrap dh-hero__in">
    <div class="dh-hero__text">
      {drobky(d['nazev'])}
      <h1 id="dh-h1">{h1}</h1>
      <p class="dh-perex">{perex}</p>
      <p class="dh-cena">{cena}</p>
      <div class="dh-akce">
        <a class="rd-tl rd-tl--tmave" href="#kontakt">Nezávazná poptávka{SIP_TL}</a>
        {druhy}
      </div>
    </div>
    <div class="dh-obraz">
      <img src="img/katalog/karta-{k}-1200w.webp" width="1200" height="900" alt="{d['alt']}" fetchpriority="high"
           srcset="img/katalog/karta-{k}-800w.webp 800w, img/katalog/karta-{k}-1200w.webp 1200w" sizes="(max-width:900px) 100vw, 680px">
    </div>
  </div>
</section>
'''


def spec(radky):
    return '<dl class="dh-spec">\n' + '\n'.join(f'        <div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in radky) + '\n      </dl>'


def blok_pudorys(nadpis, obr, sirka, vyska, alt, popisek, text, radky, ton=True, akce=''):
    siroky = ' dh-dva--siroky' if sirka / vyska > 1.8 else ''
    return f'''<section class="dh-blok{' dh-blok--ton' if ton else ''}" id="pudorys" aria-labelledby="pud-h">
  <div class="wrap dh-dva{siroky}">
    <figure class="dh-plan fh-rv">
      <a class="dh-plan__zvetsit" href="img/pudorys/{obr}-1600w.webp" target="_blank" rel="noopener"><img src="img/pudorys/{obr}-1200w.webp" width="{sirka}" height="{vyska}" loading="lazy" decoding="async" alt="{alt}"
           srcset="img/pudorys/{obr}-800w.webp 800w, img/pudorys/{obr}-1200w.webp 1200w, img/pudorys/{obr}-1600w.webp 1600w" sizes="(max-width:900px) 100vw, 760px"></a>
      <figcaption>{popisek} <a href="img/pudorys/{obr}-1600w.webp" target="_blank" rel="noopener">Zvětšit půdorys</a></figcaption>
    </figure>
    <div class="dh-boky fh-rv">
      <h2 class="rd-h2" id="pud-h">{nadpis}</h2>
      {text}
      {spec(radky)}
      {akce}
    </div>
  </div>
</section>
'''


def blok_mozaika(nadpis, text, obrazky):
    v, s, d1, d2 = obrazky
    def img(o, cls, sizes):
        return (f'<img class="{cls}" src="{o[0]}" srcset="{o[1]}" sizes="{sizes}" width="{o[2]}" height="{o[3]}" '
                f'loading="lazy" decoding="async" alt="{o[4]}">')
    return f'''<section class="dh-blok" aria-labelledby="moz-h">
  <div class="wrap">
    <div class="dh-hlava fh-rv">
      <h2 class="rd-h2" id="moz-h">{nadpis}</h2>
      <p>{text}</p>
    </div>
    <div class="rd-mozaika fh-rv">
      <div class="rd-mozaika__levy">
        {img(v, 'rd-mozaika__vysoka', '(max-width:1080px) 100vw, 480px')}
      </div>
      <div class="rd-mozaika__pravy">
        {img(s, 'rd-mozaika__siroka', '(max-width:1080px) 100vw, 700px')}
        <div class="rd-mozaika__dvojice">
          {img(d1, '', '(max-width:1080px) 50vw, 340px')}
          {img(d2, '', '(max-width:1080px) 50vw, 340px')}
        </div>
      </div>
    </div>
  </div>
</section>
'''


def blok_siroky(nadpis, text, src, srcset, w, h, alt, ton=False):
    return f'''<section class="dh-blok{' dh-blok--ton' if ton else ''}" aria-labelledby="sir-h">
  <div class="wrap">
    <div class="dh-hlava fh-rv">
      <h2 class="rd-h2" id="sir-h">{nadpis}</h2>
      <p>{text}</p>
    </div>
    <div class="dh-siroky fh-rv"><img src="{src}" srcset="{srcset}" sizes="(max-width:1280px) 100vw, 1200px" width="{w}" height="{h}" loading="lazy" decoding="async" alt="{alt}"></div>
  </div>
</section>
'''


def blok_cena(nadpis, text, polozky, pod='', ton=False):
    karty = '\n'.join(f'''        <li class="dh-cena-k">
          <img src="{p[0]}" srcset="{p[1]}" sizes="(max-width:700px) 90vw, 380px" width="800" height="450" loading="lazy" decoding="async" alt="{p[2]}">
          <b>{p[3]}</b><span>{p[4]}</span>
        </li>''' for p in polozky)
    return f'''<section class="dh-blok{' dh-blok--ton' if ton else ''}" aria-labelledby="cena-h">
  <div class="wrap">
    <div class="dh-hlava fh-rv">
      <h2 class="rd-h2" id="cena-h">{nadpis}</h2>
      <p>{text}</p>
    </div>
    <ul class="dh-ceny fh-rv">
{karty}
    </ul>
    {pod}
  </div>
</section>
'''


def blok_vyzva(nadpis, text, tlacitko, odkaz, karta_obr):
    return f'''<section class="rd-vyzva dh-vyzva" aria-labelledby="vyz-h">
  <div class="wrap">
    <div class="rd-vyzva__karta fh-rv">
      <img class="rd-vyzva__dum" src="img/katalog/karta-{karta_obr}-1200w.webp" width="1200" height="900" loading="lazy" decoding="async" alt="">
      <div class="rd-vyzva__text">
        <h2 id="vyz-h">{nadpis}</h2>
        <p>{text}</p>
        <a class="rd-tl rd-tl--mala" href="{odkaz}">{tlacitko}{SIP_TL}</a>
      </div>
    </div>
  </div>
</section>
'''


def blok_dotazy(kusy, vic=True):
    polozky = '\n'.join(kusy)
    dal = '\n    <p class="dotazy__vic">Zbytek najdete na&nbsp;stránce <a class="link" href="/caste-dotazy">časté dotazy</a>.</p>' if vic else ''
    return f'''<section class="dotazy dh-dotazy" aria-labelledby="dotazy-h">
  <div class="wrap dotazy__in">
    <h2 id="dotazy-h">Na co se ptáte nejčastěji</h2>
    <div class="dotazy__seznam">
{polozky}
    </div>{dal}
  </div>
</section>
'''


def dotazy_ze_stranky(soubor):
    s = cti(os.path.join(ZDROJ, soubor))
    return re.findall(r'      <details class="dotazy__kus">.*?</details>', s, re.S)


def dotaz(otazka, odpoved):
    return (f'      <details class="dotazy__kus">\n        <summary><span>{otazka}</span></summary>\n'
            f'        <div class="dotazy__odp"><p>{odpoved}</p></div>\n      </details>')


def blok_dalsi(klic):
    ostatni = [k for k in PORADI if k != klic]
    karty = '\n'.join(karta(k, 'h3', '(max-width:700px) 46vw, 230px') for k in ostatni)
    return f'''<section class="wrap vyber dh-dalsi" aria-labelledby="dalsi-h">
  <h2 class="fh-rv" id="dalsi-h">Další domy</h2>
  <div class="vyber__obal">
  <div class="vyber__rada">
{karty}
  </div>
  </div>
</section>
'''


def ld_ze_stranky(soubor):
    s = cti(os.path.join(ZDROJ, soubor))
    return '\n'.join(re.findall(r'<script type="application/ld\+json">.*?</script>', s, re.S))


def ld_drobky(nazev, url):
    data = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Flexi House", "item": "https://flexihouse.cz/"},
        {"@type": "ListItem", "position": 2, "name": "Katalog", "item": "https://flexihouse.cz/katalog"},
        {"@type": "ListItem", "position": 3, "name": nazev, "item": "https://flexihouse.cz" + url}]}
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + '</script>'


def rada_fotek(jmeno, alt):
    return (f'img/realne/{jmeno}-840h.webp', f'img/realne/{jmeno}-560h.webp 560w, img/realne/{jmeno}-840h.webp 1260w', 1260, 840, alt)


def unreal(jmeno, alt):
    return (f'img/rada/{jmeno}-1080.webp', f'img/rada/{jmeno}-1080.webp 1080w, img/rada/{jmeno}-1920.webp 1920w', 1080, 608, alt)


def pd_hero(klic, h1, pohledy):
    obrazky = []
    prepinac = []
    for i, (nazev, soubor, sirka, vyska, alt) in enumerate(pohledy):
        nacitani = ' fetchpriority="high"' if i == 0 else ' loading="lazy"'
        skryty = '' if i == 0 else ' hidden'
        obrazky.append(
            f'<img class="pd-scena__dum" data-pohled="{i}"{skryty} src="img/domy/{soubor}-2000w.webp" '
            f'srcset="img/domy/{soubor}-1200w.webp 1200w, img/domy/{soubor}-2000w.webp 2000w, img/domy/{soubor}-3000w.webp 3000w" '
            f'sizes="(max-width:700px) 112vw, 92vw" width="{sirka}" height="{vyska}" alt="{alt}"{nacitani}>')
        prepinac.append(f'<button type="button" data-pohled="{i}" aria-pressed="{"true" if i == 0 else "false"}">{nazev}</button>')
    return f"""<section class="pd-hero" aria-labelledby="dh-h1">
  <h1 class="pd-hero__nazev" id="dh-h1">{h1}</h1>
  <div class="pd-scena">
    {chr(10).join(obrazky)}
  </div>
  <div class="rd-prepinac pd-prepinac" role="group" aria-label="Pohled na dům">{''.join(prepinac)}</div>
</section>
"""


def pd_uvod(klic, nadpis, odstavce, cena, pod_cenou, radky):
    d = DOMY[klic]
    texty = ''.join(f'<p class="dh-text">{t}</p>' for t in odstavce)
    return f"""<section class="pd-uvod" aria-labelledby="uvod-h">
  <div class="wrap">
    {drobky(d['nazev'])}
    <div class="pd-uvod__in">
      <div class="pd-uvod__text fh-rv">
        <h2 class="rd-h2" id="uvod-h">{nadpis}</h2>
        {texty}
        <div class="dh-akce">
          <a class="rd-tl rd-tl--tmave" href="#kontakt">Mám zájem{SIP_TL}</a>
          <a class="dh-odkaz" href="#gal-h">Prohlédnout galerii</a>
        </div>
      </div>
      <aside class="pd-box fh-rv" aria-label="Cena a parametry">
        <p class="pd-box__hlava">Cena</p>
        <p class="pd-box__cena">{cena}</p>
        <p class="pd-box__pod">{pod_cenou}</p>
        {spec(radky)}
        <a class="btn pd-box__akce" href="#kontakt">Mám zájem</a>
      </aside>
    </div>
  </div>
</section>
"""


def pd_galerie(nadpis, text, fotky):
    tlacitka = []
    for i, (soubor, sirka, vyska, alt) in enumerate(fotky):
        tlacitka.append(
            f'      <button type="button" class="pd-galerie__kus pd-galerie__kus--{i + 1}" data-velka="img/domy/{soubor}-2800w.webp" aria-label="Zvětšit: {alt}">'
            f'<img src="img/domy/{soubor}-1200w.webp" srcset="img/domy/{soubor}-1200w.webp 1200w, img/domy/{soubor}-2000w.webp 2000w" '
            f'sizes="(max-width:700px) 100vw, 800px" width="{sirka}" height="{vyska}" loading="lazy" decoding="async" alt="{alt}"></button>')
    return f"""<section class="dh-blok pd-galerie" aria-labelledby="gal-h">
  <div class="wrap">
    <div class="dh-hlava fh-rv">
      <h2 class="rd-h2" id="gal-h">{nadpis}</h2>
      <p>{text}</p>
    </div>
    <div class="pd-galerie__mriz fh-rv">
{chr(10).join(tlacitka)}
    </div>
  </div>
  <dialog class="pd-lb" aria-label="Galerie">
    <img class="pd-lb__img" alt="">
    <p class="pd-lb__popis"></p>
    <button type="button" class="pd-lb__zavrit" aria-label="Zavřít"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg></button>
    <button type="button" class="pd-lb__sip pd-lb__sip--l" data-smer="-1" aria-label="Předchozí"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m15 5-7 7 7 7"/></svg></button>
    <button type="button" class="pd-lb__sip pd-lb__sip--p" data-smer="1" aria-label="Další"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 5 7 7-7 7"/></svg></button>
  </dialog>
</section>
"""


def pd_vyzva(nadpis, text, soubor, sirka, vyska):
    return f"""<section class="rd-vyzva dh-vyzva pd-vyzva" aria-labelledby="vyz-h">
  <div class="wrap">
    <div class="rd-vyzva__karta fh-rv">
      <img class="rd-vyzva__dum" src="img/domy/{soubor}-2000w.webp" srcset="img/domy/{soubor}-1200w.webp 1200w, img/domy/{soubor}-2000w.webp 2000w" sizes="(max-width:700px) 100vw, 760px" width="{sirka}" height="{vyska}" loading="lazy" decoding="async" alt="">
      <div class="rd-vyzva__text">
        <h2 id="vyz-h">{nadpis}</h2>
        <p>{text}</p>
        <a class="rd-tl rd-tl--mala" href="#kontakt">Chci nabídku{SIP_TL}</a>
      </div>
    </div>
  </div>
</section>
"""


def pd_hero_foto(h1, cesta_s, cesta_l, w_l, h_l, alt, pozadi):
    return f"""<section class="pd-hero pd-hero--otocka pd-hero--foto" aria-labelledby="dh-h1" style="--pd-pozadi:{pozadi}">
  <div class="pd-otocka__lepidlo">
    <h1 class="pd-hero__nazev" id="dh-h1">{h1}</h1>
    <img class="pd-otocka__prvni" src="{cesta_l}" srcset="{cesta_s} 1200w, {cesta_l} {w_l}w" sizes="100vw" width="{w_l}" height="{h_l}" alt="{alt}" fetchpriority="high">
  </div>
  <span class="hero__hlidac" aria-hidden="true"></span>
</section>
"""


def pd_dvojblok(klic, nadpis, odstavce, fakta, plan):
    d = DOMY[klic]
    obr, sirka, vyska, alt = plan
    texty = ''.join(f'<p class="dh-text">{t}</p>' for t in odstavce)
    fk = ''.join(f'<div><dd>{a}</dd><dt>{b}</dt></div>' for a, b in fakta)
    return f"""<section class="pd-dvoj" aria-labelledby="uvod-h">
  <div class="wrap">
    {drobky(d['nazev'])}
    <div class="pd-dvoj__in">
      <figure class="pd-dvoj__plan fh-rv">
        <a href="img/pudorys/{obr}-1600w.webp" target="_blank" rel="noopener" class="dh-plan__zvetsit"><img src="img/pudorys/{obr}-1200w.webp" srcset="img/pudorys/{obr}-800w.webp 800w, img/pudorys/{obr}-1200w.webp 1200w, img/pudorys/{obr}-1600w.webp 1600w" sizes="(max-width:900px) 100vw, 780px" width="{sirka}" height="{vyska}" loading="lazy" decoding="async" alt="{alt}"></a>
      </figure>
      <div class="pd-dvoj__text fh-rv">
        <h2 class="rd-h2" id="uvod-h">{nadpis}</h2>
        {texty}
        <dl class="pd-fakta pd-fakta--vlevo">{fk}</dl>
        <div class="dh-akce">
          <a class="rd-tl rd-tl--tmave" href="#kontakt">Mám zájem{SIP_TL}</a>
          <button type="button" class="dh-odkaz pd-otevri-galerii">Prohlédnout celou galerii</button>
        </div>
      </div>
    </div>
  </div>
</section>
"""


def pd_nahled_galerie(fotky, viditelne=4):
    kusy = []
    for i, (src, srcset, velka, sirka, vyska, alt) in enumerate(fotky):
        skryty = ' hidden' if i >= viditelne else ''
        zbyva = len(fotky) - viditelne
        prekryv = f'<span class="pd-nahled__vic">+{zbyva} fotek</span>' if i == viditelne - 1 and zbyva > 0 else ''
        kusy.append(f'      <button type="button" class="pd-galerie__kus pd-nahled__kus"{skryty} data-velka="{velka}" aria-label="Zvětšit: {alt}">'
                    f'<img src="{src}" srcset="{srcset}" sizes="(max-width:700px) 50vw, 330px" width="{sirka}" height="{vyska}" loading="lazy" decoding="async" alt="{alt}">{prekryv}</button>')
    return f"""<section class="pd-nahled" aria-labelledby="gal-h">
  <div class="wrap">
    <h2 class="vh" id="gal-h">Galerie</h2>
    <div class="pd-nahled__rada fh-rv">
{chr(10).join(kusy)}
    </div>
  </div>
  <dialog class="pd-lb" aria-label="Galerie">
    <img class="pd-lb__img" alt="">
    <p class="pd-lb__popis"></p>
    <button type="button" class="pd-lb__zavrit" aria-label="Zavřít"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg></button>
    <button type="button" class="pd-lb__sip pd-lb__sip--l" data-smer="-1" aria-label="Předchozí"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m15 5-7 7 7 7"/></svg></button>
    <button type="button" class="pd-lb__sip pd-lb__sip--p" data-smer="1" aria-label="Další"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 5 7 7-7 7"/></svg></button>
  </dialog>
</section>
"""


def pd_cenik(nazev, hlavni, radky, pozn, akce):
    r = '\n'.join(f'        <div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in radky)
    return f"""<section class="pd-cenik" aria-labelledby="cenik-h">
  <div class="wrap">
    <div class="pd-cenik__karta fh-rv">
      <div class="pd-cenik__hlava">
        <p class="pd-cenik__co">Ceník</p>
        <h2 id="cenik-h">{nazev}</h2>
        <a class="rd-tl rd-tl--tmave" href="#kontakt">Mám zájem{SIP_TL}</a>
      </div>
      <div class="pd-cenik__telo">
        <p class="pd-cenik__hlavni"><span>{hlavni[0]}</span><b>{hlavni[1]}</b></p>
        <dl class="pd-cenik__radky">
{r}
        </dl>
        <p class="pd-cenik__pozn">{pozn}</p>
        {akce}
      </div>
    </div>
  </div>
</section>
"""


def pd_vybava(ident, nadpis, uvod, sloupce, ton=False, pod=''):
    bloky = []
    for (h, polozky) in sloupce:
        li = ''.join(f'<li><span>{a}</span>{f"<b>{b}</b>" if b else ""}</li>' for a, b in polozky)
        bloky.append(f'<div class="pd-vybava__sl"><h3>{h}</h3><ul>{li}</ul></div>')
    return f"""<section class="pd-vybava{' pd-vybava--ton' if ton else ''}" aria-labelledby="{ident}-h">
  <div class="wrap">
    <div class="dh-hlava fh-rv">
      <h2 class="rd-h2" id="{ident}-h">{nadpis}</h2>
      {f'<p>{uvod}</p>' if uvod else ''}
    </div>
    <div class="pd-vybava__in fh-rv">{''.join(bloky)}</div>
    {pod}
  </div>
</section>
"""


def pd_namiru():
    return f"""<section class="pd-namiru" aria-labelledby="nm-h">
  <div class="wrap">
    <div class="pd-namiru__karta fh-rv">
      <div>
        <h2 id="nm-h">Nevybrali jste si?</h2>
        <p>Jinou dispozici, víc modulů nebo vlastní zadání spočítáme jako dům na&nbsp;míru.</p>
      </div>
      <a class="rd-tl rd-tl--mala" href="/dum-na-miru">Dům na míru{SIP_TL}</a>
    </div>
  </div>
</section>
"""


PD_SKRIPT = """<script>
(function () {
  var ot = document.querySelector('.pd-360');
  if (ot) {
    var n = +ot.dataset.pocet, obr = ot.querySelector('img'), rozsah = document.querySelector('.pd-360__posuvnik input');
    var cesta = matchMedia('(max-width:900px)').matches ? ot.dataset.cestaS : ot.dataset.cestaL;
    var snimky = [], akt = 0, cil = 0;
    var jmeno = function (i) { return cesta + (i < 10 ? '0' : '') + i + '.webp'; };
    var platno = ot.querySelector('canvas'), ctx = platno.getContext('2d');
    akt = -1;
    var kresli = function () {
      var im = snimky[cil];
      if (cil === akt || !im || !im.complete || !im.naturalWidth) return;
      if (platno.width !== im.naturalWidth) { platno.width = im.naturalWidth; platno.height = im.naturalHeight; }
      ctx.drawImage(im, 0, 0);
      akt = cil; ot.classList.add('je-platno');
    };
    var ukaz360 = function (i) { cil = ((i % n) + n) % n; rozsah.value = cil; kresli(); };
    var nacti = function () {
      for (var i = 0; i < n; i++) {
        (function (j) { var im = new Image(); im.decoding = 'async'; im.onload = function () { if (j === cil) kresli(); }; im.src = jmeno(j); snimky.push(im); })(i);
      }
    };
    nacti();
    rozsah.addEventListener('input', function () { ukaz360(+rozsah.value); });
    var start = null, odkud = 0;
    ot.addEventListener('pointerdown', function (e) { start = e.clientX; odkud = cil; ot.setPointerCapture(e.pointerId); ot.classList.add('je-tazeno'); });
    ot.addEventListener('pointermove', function (e) { if (start === null) return; ukaz360(odkud - Math.round((e.clientX - start) / (ot.offsetWidth / n * 1.6))); });
    var konec = function () { start = null; ot.classList.remove('je-tazeno'); };
    ot.addEventListener('pointerup', konec);
    ot.addEventListener('pointercancel', konec);
  }
  var tl = document.querySelectorAll('.pd-prepinac button');
  tl.forEach(function (b) {
    b.addEventListener('click', function () {
      tl.forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
      document.querySelectorAll('.pd-scena__dum').forEach(function (i) { i.hidden = i.dataset.pohled !== b.dataset.pohled; });
    });
  });
  var lb = document.querySelector('.pd-lb');
  if (!lb || !lb.showModal) return;
  var kusy = [].slice.call(document.querySelectorAll('.pd-galerie__kus'));
  var obr = lb.querySelector('.pd-lb__img'), popis = lb.querySelector('.pd-lb__popis'), akt = 0;
  var ukaz = function (i) {
    akt = (i + kusy.length) % kusy.length;
    var m = kusy[akt].querySelector('img');
    obr.src = kusy[akt].dataset.velka; obr.alt = m.alt;
    popis.textContent = m.alt + '  ' + (akt + 1) + ' / ' + kusy.length;
  };
  kusy.forEach(function (k, i) { k.addEventListener('click', function () { ukaz(i); lb.showModal(); }); });
  document.querySelectorAll('.pd-otevri-galerii').forEach(function (b) { b.addEventListener('click', function () { ukaz(0); lb.showModal(); }); });
  lb.querySelectorAll('.pd-lb__sip').forEach(function (b) { b.addEventListener('click', function () { ukaz(akt + +b.dataset.smer); }); });
  lb.querySelector('.pd-lb__zavrit').addEventListener('click', function () { lb.close(); });
  lb.addEventListener('click', function (e) { if (e.target === lb) lb.close(); });
  lb.addEventListener('keydown', function (e) { if (e.key === 'ArrowRight') ukaz(akt + 1); if (e.key === 'ArrowLeft') ukaz(akt - 1); });
})();
</script>
"""


def rozmer(cesta):
    import subprocess
    w, h = subprocess.check_output(['magick', 'identify', '-format', '%w %h', os.path.join(KOREN, cesta)]).decode().split()
    return int(w), int(h)


def pc_foto(dum, jm, alt):
    z = f'img/domy/{dum}-{jm}'
    return (f'{z}-1200w.webp', f'{z}-1200w.webp 1200w, {z}-2000w.webp 2000w', f'{z}-2800w.webp', 1200, 675, alt)


def pc_360(dum, h1, alt):
    pocet = len([f for f in os.listdir(os.path.join(KOREN, 'img', 'domy', f'{dum}-otocka-l')) if f.endswith('.webp')])
    s_, l_ = f'img/domy/{dum}-otocka/', f'img/domy/{dum}-otocka-l/'
    return f"""<section class="pd-hero pd-hero--360" aria-labelledby="dh-h1">
  <h1 class="pd-hero__nazev" id="dh-h1">{h1}</h1>
  <div class="pd-360" data-pocet="{pocet}" data-cesta-s="{s_}" data-cesta-l="{l_}">
    <img class="pd-360__obr" src="{l_}00.webp" srcset="{s_}00.webp 1200w, {l_}00.webp 1920w" sizes="(max-width:700px) 125vw, 1180px" width="1920" height="1080" alt="" fetchpriority="high" draggable="false">
    <canvas class="pd-360__obr pd-360__platno" width="1920" height="1080" role="img" aria-label="{alt}"></canvas>
  </div>
  <label class="pd-otocka__posuvnik pd-360__posuvnik"><span class="vh">Otočit dům</span><input type="range" min="0" max="{pocet - 1}" value="0" step="1"></label>
  <span class="hero__hlidac" aria-hidden="true"></span>
</section>
"""


def pc_plan(dum, alt):
    w, h = rozmer(f'img/pudorys/{dum}-render-1600w.webp')
    return (f'{dum}-render', w, h, alt)


def pc_preload(dum):
    s_, l_ = f'img/domy/{dum}-otocka/00.webp', f'img/domy/{dum}-otocka-l/00.webp'
    return f'<link rel="preload" as="image" href="{l_}" imagesrcset="{s_} 1200w, {l_} 1920w" imagesizes="(max-width:700px) 125vw, 1180px">\n'


def nav_nad_herem(html, tmava):
    trida = 'top top--nad top--nad-tmava' if tmava else 'top top--nad'
    return html.replace('<header class="top">', f'<header class="{trida}">', 1)


def stranka_vista():
    titulek = 'Modulový dům Vista, 2+kk do tvaru L s terasou | Flexi House'
    popis = 'Modulový dům Vista: tři moduly do tvaru L, 2+kk, 39 m² užitné plochy a terasa 31 m². Vznikne v hale a přijede k vám hotový. Cenu pošleme na poptávku.'
    obsah = pc_360('vista45', 'Modulový dům Vista <span class="pd-jed">45&nbsp;m²</span>',
                   'Modulový dům Vista ve studiu: tmavá fasáda, prosklený obývák, dřevěné křídlo s ložnicí a terasa, otáčí se posuvníkem')
    obsah += pd_dvojblok('vista', 'Modulový dům Vista',
                         ['Tři moduly do tvaru L s&nbsp;prosklenou jižní stranou a&nbsp;terasou přes celou délku. Obývák s&nbsp;kuchyní, ložnice, koupelna a&nbsp;zádveří.',
                          'Dům vznikne v&nbsp;hale a&nbsp;na&nbsp;pozemek přijede hotový. Fasádu, vybavení i&nbsp;terasu doladíme podle vás.'],
                         [('2+kk', 'dispozice'), ('39 m²', 'užitná plocha'), ('31 m²', 'terasa'), ('14,5 × 6 m', 'rozměr')],
                         pc_plan('vista45', 'Zařízený půdorys domu Vista shora: obývák s jídelním stolem, kuchyň a zádveří, v dřevěném křídle ložnice a koupelna, před domem terasa'))
    obsah += pd_nahled_galerie([pc_foto('vista45', jm, alt) for jm, alt in FOTKY_VISTA if os.path.exists(os.path.join(KOREN, 'img', 'domy', f'vista45-{jm}-1200w.webp'))])
    obsah += pd_cenik('Modulový dům Vista 45 m²', ('Dům', 'na poptávku'),
                      [('Doprava a usazení', 'podle místa'), ('Patky a montáž', 'podle pozemku')],
                      'Ceník Visty připravujeme. Nabídku na&nbsp;váš pozemek pošleme do&nbsp;24 hodin.', '')
    obsah += pd_vybava('vybava', 'Co dům má', 'Podle návrhu dispozice. Co přesně bude v&nbsp;ceně, potvrdíme v&nbsp;nabídce.', [
        ('Obytná část', [('Obývák s kuchyní 20,97 m² a prosklenou jižní stranou', ''), ('Kuchyňská linka 3,3 m s indukcí, digestoří, myčkou a pračkou', ''), ('Posuvné stěny na terasu', '')]),
        ('Noční část a zázemí', [('Ložnice 9,67 m² se skříní přes celou šířku', ''), ('Koupelna se sprchovým koutem, WC a bojlerem 80 l', ''), ('Zádveří se šatní skříní, oddělené posuvnými dveřmi', '')])], ton=True)
    obsah += pd_namiru()
    obsah += poptat('Mám zájem o Vistu', 'Pár otázek a připravíme nabídku na váš pozemek.', DOMY['vista']['model'])
    ld = ld_drobky('Modulový dům Vista', '/vista')
    zapis('vista.html', nav_nad_herem(hlava(titulek, popis, '/vista', 'og-vista.jpg', ld, pc_preload('vista45')) + obsah + konec('vista').replace('</body>', PD_SKRIPT + '</body>'), True))


def stranka_tenuta():
    titulek = 'Modulový dům Tenuta, bungalov 5+kk do tvaru L | Flexi House'
    popis = 'Modulový dům Tenuta: osm modulů do tvaru L, 5+kk s pracovnou, 106 m² užitné plochy a terasa 38 m². Vznikne v hale a přijede hotový. Cenu pošleme na poptávku.'
    obsah = pc_360('tenuta', 'Modulový dům Tenuta <span class="pd-jed">120&nbsp;m²</span>',
                   'Modulový dům Tenuta ve studiu: bungalov do tvaru L s terasou ve vnitřním rohu, otáčí se posuvníkem')
    obsah += pd_dvojblok('tenuta', 'Modulový dům Tenuta',
                         ['Osm modulů do tvaru L. Noční část se třemi pokoji a&nbsp;dvěma koupelnami, denní část s&nbsp;obývákem, kuchyní a&nbsp;pracovnou. Terasa leží ve vnitřním rohu, chráněná ze dvou stran.',
                          'Dům vznikne v&nbsp;hale a&nbsp;na&nbsp;pozemek přijede hotový. Dispozici, fasádu i&nbsp;vybavení doladíme podle vás.'],
                         [('5+kk', 'dispozice'), ('106 m²', 'užitná plocha'), ('38 m²', 'terasa'), ('16 × 10 m', 'rozměr')],
                         pc_plan('tenuta', 'Zařízený půdorys domu Tenuta shora: vlevo ložnice s koupelnou a šatnou, dva pokoje a koupelna, vpravo zádveří, obývák s kuchyní a pracovna, v rohu terasa'))
    obsah += pd_nahled_galerie([pc_foto('tenuta', jm, alt) for jm, alt in FOTKY_TENUTA if os.path.exists(os.path.join(KOREN, 'img', 'domy', f'tenuta-{jm}-1200w.webp'))])
    obsah += pd_cenik('Modulový dům Tenuta 120 m²', ('Dům', 'na poptávku'),
                      [('Doprava a usazení', 'podle místa'), ('Patky a montáž', 'podle pozemku')],
                      'Ceník Tenuty připravujeme. Nabídku na&nbsp;váš pozemek pošleme do&nbsp;24 hodin.', '')
    obsah += pd_vybava('vybava', 'Co dům má', 'Podle návrhu dispozice. Co přesně bude v&nbsp;ceně, potvrdíme v&nbsp;nabídce.', [
        ('Denní část', [('Obývák s kuchyní 31,84 m² a posuvnými stěnami na terasu', ''), ('Pracovna 8,11 m²', ''), ('Zádveří, samostatné WC a spíž', '')]),
        ('Noční část', [('Ložnice 14,67 m² s vlastní koupelnou a šatnou', ''), ('Dva pokoje po 8,3 m²', ''), ('Koupelna se sprchovým koutem, pračkou a sušičkou', ''), ('Technická místnost s bojlerem 200 l', '')])], ton=True)
    obsah += pd_namiru()
    obsah += poptat('Mám zájem o Tenutu', 'Pár otázek a připravíme nabídku na váš pozemek.', DOMY['tenuta']['model'])
    ld = ld_drobky('Modulový dům Tenuta', '/tenuta')
    zapis('tenuta.html', nav_nad_herem(hlava(titulek, popis, '/tenuta', 'og-tenuta.jpg', ld, pc_preload('tenuta')) + obsah + konec('tenuta').replace('</body>', PD_SKRIPT + '</body>'), True))


FOTKY_VISTA = [
    ('ze-vzduchu', 'Vista z ptačí perspektivy, terasa a fotovoltaika na střeše'),
    ('exterier', 'Vista na zahradě, pohled přes trávník na terasu'),
    ('terasa', 'Terasa s posezením před obývákem'),
    ('obyvak', 'Obývák s televizní stěnou, pohovkou a křeslem'),
    ('jidelna', 'Jídelní stůl u kuchyňské linky'),
    ('kuchyn', 'Kuchyňská linka s pračkou a pohled do obýváku'),
    ('loznice', 'Ložnice s dřevěným obkladem a vestavěnou skříní'),
    ('koupelna', 'Koupelna se sprchovým koutem'),
    ('zadveri', 'Zádveří s posuvnými dveřmi do obýváku'),
]

FOTKY_TENUTA = [
    ('ze-vzduchu', 'Tenuta z ptačí perspektivy, dům do tvaru L s terasou v rohu'),
    ('exterier', 'Tenuta na zahradě, pohled přes trávník na celý dům'),
    ('terasa', 'Terasa ve vnitřním rohu domu'),
    ('obyvak', 'Obývák s kuchyní a jídelním stolem'),
    ('jidelna', 'Jídelní stůl u kuchyně s vysokými skříněmi'),
    ('pracovna', 'Pracovna s psacím stolem pod oknem'),
    ('loznice', 'Rodičovská ložnice s velkým oknem a vestavěnými skříněmi'),
    ('pokoj', 'Pokoj s psacím stolem a postelí'),
    ('koupelna', 'Koupelna se sprchovým koutem'),
]


def realne_foto(jm, alt):
    import subprocess
    w = int(subprocess.check_output(['magick', 'identify', '-format', '%w', os.path.join(KOREN, 'img', 'realne', jm + '-840h.webp')]).decode())
    return (f'img/realne/{jm}-840h.webp', f'img/realne/{jm}-560h.webp {round(w * 560 / 840)}w, img/realne/{jm}-840h.webp {w}w',
            f'img/realne/{jm}-840h.webp', w, 840, alt)


def stranka_rozkladaci():
    titulek = 'Rozkládací dům, 30 m² od 399 000 Kč | Flexi House'
    popis = 'Rozkládací dům přijede složený a na místě se rozklopí na 30 m² se dvěma ložnicemi. Od 399 000 Kč bez DPH za hrubou stavbu s elektroinstalací.'
    obsah = pd_hero_foto('Rozkládací dům <span class="pd-jed">30&nbsp;m²</span>', 'img/rozkladaci-hero-1200w.webp', 'img/rozkladaci-hero-3000w.webp', 3000, 1688,
                         'Rozkládací dům s dřevěnou fasádou, sedlovou střechou a krytou terasou',
                         'linear-gradient(180deg,#aac1cc 0,#a6bdc8 55%,#3c5d6b 100%)')
    obsah += pd_dvojblok('rozkladaci', 'Rozkládací dům',
                         ['Přijede složený na&nbsp;šířku návěsu a&nbsp;na&nbsp;místě se&nbsp;rozloží na&nbsp;30&nbsp;m². Dvě ložnice, obývák s&nbsp;kuchyní a&nbsp;koupelna.',
                          'Sestavení trvá 1 až 7 dní podle sestavy. Jinou dispozici spočítáme jako <a href="/dum-na-miru">dům na&nbsp;míru</a>.'],
                         [('30 m²', 'plocha'), ('6,32 × 5,90 m', 'rozložený'), ('2,20 m', 'složený'), ('2,48 m', 'světlá výška')],
                         ('rozkladaci', 2000, 1869, 'Půdorys rozloženého domu: vlevo obývací prostor s kuchyňskou linkou, jídelním stolem a pohovkou, uprostřed koupelna se sprchovým koutem a WC, vpravo dvě ložnice s postelemi'))
    obsah += pd_nahled_galerie([
        realne_foto('dum-zepredu', 'Rozkládací dům zepředu s krytou terasou'),
        realne_foto('obyvak', 'Obývací část domu s pohovkou a konferenčním stolkem'),
        realne_foto('kuchyne', 'Kuchyňská linka s dřezem a pracovní deskou'),
        realne_foto('koupelna', 'Koupelna se sprchovým koutem, umyvadlem a toaletou'),
        realne_foto('terasa', 'Krytá terasa u domu'),
        realne_foto('roh', 'Roh domu s dřevěným obkladem'),
        realne_foto('obyvak-linka', 'Obytný prostor domu s kuchyňskou linkou a dvěma okny'),
        realne_foto('sprchovy-kout', 'Sprchová souprava s dešťovou hlavicí a okno v koupelně'),
        realne_foto('terasa-pod', 'Pohled podél kryté terasy pod přesahem střechy'),
        realne_foto('shora', 'Dům shora')])
    obsah += pd_cenik('Rozkládací dům 30 m²', ('Hrubá stavba s elektroinstalací', '399 000 Kč'),
                      [('Doprava a usazení', '20 000 Kč a 100 Kč za km'), ('Betonové patky', '50 000 až 90 000 Kč'), ('Montáž', '30 000 až 80 000 Kč')],
                      'Ceny jsou bez DPH. Celou sestavu s&nbsp;vybavením spočítá konfigurátor.',
                      '<a class="dh-odkaz" href="/konfigurator">Spočítat v konfigurátoru</a>')
    obsah += pd_vybava('vybava', 'V základní ceně', '', [
        ('Konstrukce a obal', [('Nosná ocelová konstrukce', ''), ('Hliníková okna s izolačními dvojskly', ''), ('Vstupní dveře', ''), ('Zateplení Rockwool 75 mm', '')]),
        ('Fasáda, střecha a elektro', [('Fasádní obklad ve třech základních dekorech', ''), ('Plochá střecha', ''), ('Elektroinstalace: zásuvky, světla a jištění', '')])])
    obsah += pd_vybava('prikoupit', 'Můžete přikoupit', 'Ceny bez DPH, vybíráte si v&nbsp;<a href="/konfigurator">konfigurátoru</a>.', [
        ('Exteriér', [('Sedlová střecha', '90 000'), ('Dekor fasády místo základního obkladu', '23 600'), ('Terasa', '40 000'), ('Vstupní schody', '23 000')]),
        ('Interiér', [('Koupelna', '30 000'), ('Kuchyňská linka', '25 000'), ('Podlaha', '25 000'), ('Klimatizace, topí i chladí', '29 000'), ('Závěsy a záclony', '20 000')])], ton=True)
    obsah += pd_namiru()
    obsah += blok_dotazy(dotazy_ze_stranky('rozkladaci-dum.html'))
    obsah += poptat('Mám zájem o rozkládací dům', 'Pár otázek a nabídku pošleme do 24 hodin.', DOMY['rozkladaci']['model'])
    hl = hlava(titulek, popis, '/rozkladaci-dum', 'og-rozkladaci.jpg', ld_ze_stranky('rozkladaci-dum.html'), '<link rel="preload" as="image" href="img/rozkladaci-hero-3000w.webp" imagesrcset="img/rozkladaci-hero-1200w.webp 1200w, img/rozkladaci-hero-3000w.webp 3000w" imagesizes="100vw">\n')
    zapis('rozkladaci-dum.html', nav_nad_herem(hl + obsah + konec('rozkladaci-dum').replace('</body>', PD_SKRIPT + '</body>'), False))


def stranka_office():
    titulek = 'Kancelářský kontejner skladem od 100 000 Kč bez DPH | Flexi Office'
    popis = 'Flexi Office je kancelářský kontejner od 100 000 Kč bez DPH. Deset kusů skladem, dodání několik dní. Bílá místnost na práci, na zahradu i na stavbu.'
    obsah = hero('office', 'Kancelářský kontejner', 'Bílá místnost na práci, hotová v&nbsp;hale. Deset kusů máme skladem v&nbsp;Litomyšli.',
                 'Od 100&nbsp;000&nbsp;Kč bez&nbsp;DPH')
    obsah += blok_pudorys(
        'Půdorys a rozměry', 'office', 2362, 1034,
        'Půdorys kancelářského kontejneru Flexi Office: jedna místnost s dřevěnou podlahou, jednacím stolem pro čtyři a koutkem k sezení',
        'Jednací stůl a&nbsp;koutek k&nbsp;sezení ukazují měřítko. Kontejner se dodává prázdný.',
        '<p class="dh-text">Jedna místnost, okno a&nbsp;dveře. Od objednávky k&nbsp;odvozu je to několik dní, nic se nevyrábí, jen naloží.</p>',
        [('Vnější rozměr', '5,83 × 2,48 m'), ('Výška', '2,53 m'), ('Podlahová plocha', '12,8 m²'), ('Skladem', 'deset kusů v Litomyšli'),
         ('Dodání', 'několik dní')])
    obsah += blok_cena(
        'Co je v ceně', 'Za&nbsp;100&nbsp;000&nbsp;Kč bez&nbsp;DPH je kontejner váš, je to kupní cena, ne nájem. Ocelový rám, sendvičové panely, okno a&nbsp;dveře. Nábytek, doprava, patky ani montáž v&nbsp;ní nejsou.',
        [('img/bily-office-800w.webp', 'img/bily-office-480w.webp 480w, img/bily-office-800w.webp 800w', 'Kancelářský kontejner z čelního rohu, mřížované okno a otevřené dveře', 'Zvenku', 'ocelový rám a sendvičové panely'),
         ('img/office-interier.webp', 'img/office-interier.webp 2000w', 'Ilustrace zařízené kanceláře s jednacím stolem a židlemi', 'Uvnitř', 'ilustrace, ne fotka dodávaného kusu')],
        '<p class="dh-text dh-pod">Připojení na sítě, vyřízení povolení ani jiné barevné provedení neděláme.</p>',
        ton=True)
    obsah += CESTA + '\n'
    obsah += blok_dotazy(dotazy_ze_stranky('flexi-office.html'))
    obsah += blok_dalsi('office')
    obsah += poptat('Chcete kancelář na váš pozemek?', 'Pár otázek a nabídku pošleme do 24 hodin.', DOMY['office']['model'])
    zapis('flexi-office.html', hlava(titulek, popis, '/flexi-office', 'og-office.jpg', ld_ze_stranky('flexi-office.html')) + obsah + konec('flexi-office'))


CENIK_VZHLED = [('Plochá střecha', 'v ceně'), ('Sedlová střecha', '90 000'), ('Základní obklad fasády', 'v ceně'), ('Dekor fasády', '23 600'), ('Reflexní skla', 'teď zdarma')]
CENIK_UVNITR = [('Elektroinstalace', 'v ceně'), ('Koupelna', '30 000'), ('Kuchyňská linka', '25 000'), ('Podlaha', '25 000'),
                ('Závěsy a záclony', '20 000'), ('Klimatizace, topí i chladí', '29 000'), ('Terasa', '40 000'), ('Vstupní schody', '23 000')]
VZORKY = [('zaklad-drevo', 'Dřevěný obklad', 'v ceně'), ('zaklad-seda', 'Šedý obklad', 'v ceně'), ('zaklad-cerna', 'Černý obklad', 'v ceně'),
          ('pz-101', 'Andělská bílá', 'hladký'), ('pz-102', 'Slonová kost', 'hladký'), ('pz-201', 'Tmavě šedá', 'hladký'),
          ('tz-202', 'Světle šedá', 'omítkový'), ('tz-201', 'Betonově šedá', 'omítkový'), ('tz-501', 'Pudrová', 'omítkový'),
          ('tz-504', 'Krémová', 'omítkový'), ('tz-502', 'Pouštní žlutá', 'omítkový'), ('mz-0302', 'Tmavý ořech', 'dřevěná kresba'),
          ('mz-8043', 'Medové dřevo', 'dřevěná kresba'), ('mz-0301', 'Zlaté dřevo', 'dřevěná kresba')]


def stranka_namiru():
    titulek = 'Modulární dům na míru | Flexi House'
    popis = 'Plochá nebo sedlová střecha, tři obklady a jedenáct dekorů fasády, vybavení po položkách. Od 399 000 Kč bez DPH, jiná dispozice podle zadání.'
    obsah = hero('namiru', 'Dům na míru', 'Střechu, fasádu i&nbsp;vybavení si vyberete sami. Jinou dispozici nebo sestavu z&nbsp;více modulů spočítáme ze zadání.',
                 'Od 399&nbsp;000&nbsp;Kč bez&nbsp;DPH', '<a class="dh-odkaz" href="/konfigurator">Sestavit v konfigurátoru</a>')
    radky = lambda r: '\n'.join(f'        <div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in r)
    obsah += f'''<section class="dh-blok dh-blok--ton" aria-labelledby="cenik-h">
  <div class="wrap">
    <div class="dh-hlava fh-rv">
      <h2 class="rd-h2" id="cenik-h">Kolik to stojí</h2>
      <p>399&nbsp;000&nbsp;Kč bez&nbsp;DPH za&nbsp;hrubou stavbu s&nbsp;elektroinstalací, rozloženou 6,32 × 5,90&nbsp;m. K&nbsp;tomu si přidáte, co potřebujete.</p>
    </div>
    <div class="dh-cenik fh-rv">
      <div>
        <h3>Vzhled, bez DPH</h3>
        <dl class="dh-spec">
{radky(CENIK_VZHLED)}
        </dl>
      </div>
      <div>
        <h3>Uvnitř a venku, bez DPH</h3>
        <dl class="dh-spec">
{radky(CENIK_UVNITR)}
        </dl>
      </div>
    </div>
    <p class="dh-text dh-pod fh-rv">K&nbsp;tomu práce na&nbsp;pozemku: betonové patky 50&nbsp;000 až 90&nbsp;000 podle podloží, montáž 30&nbsp;000 až 80&nbsp;000 podle náročnosti, doprava a&nbsp;usazení 20&nbsp;000&nbsp;Kč a&nbsp;100&nbsp;Kč za&nbsp;kilometr. Připojení na&nbsp;sítě, povolení ani nábytek neděláme.</p>
  </div>
</section>
'''
    obsah += blok_mozaika('Podívejte se dovnitř', 'Fotky z&nbsp;našeho domu. Koupelna, linka a&nbsp;podlaha jsou volby k&nbsp;ceně, nábytek v&nbsp;dodávce není.', [
        rada_fotek('obyvak-stolek', 'Pohovka a konferenční stolek mezi dvěma okny'),
        rada_fotek('kuchyne-celek', 'Kuchyňský kout se dvěma okny a stropním světlem'),
        rada_fotek('koupelna', 'Koupelna se sprchovým koutem, umyvadlem a toaletou'),
        rada_fotek('terasa-pod', 'Pohled podél kryté terasy pod přesahem střechy')])
    vz = '\n'.join(f'''      <figure class="dh-vzorek"><img src="img/fasada/{a}.webp" width="120" height="120" loading="lazy" decoding="async" alt="Vzorek fasády {b}"><figcaption><b>{b}</b><span>{c}</span></figcaption></figure>''' for a, b, c in VZORKY)
    obsah += f'''<section class="dh-blok" aria-labelledby="fas-h">
  <div class="wrap">
    <div class="dh-hlava fh-rv">
      <h2 class="rd-h2" id="fas-h">Fasáda: tři obklady, jedenáct dekorů</h2>
      <p>Základní obklad je v&nbsp;ceně. Dekor se dává místo něj, u&nbsp;všech jedenácti stojí stejně 23&nbsp;600&nbsp;Kč bez&nbsp;DPH a&nbsp;navíc zatepluje.</p>
    </div>
    <div class="dh-vzorky fh-rv">
{vz}
    </div>
  </div>
</section>
'''
    obsah += blok_vyzva('Poskládejte si ho a uvidíte cenu', 'V&nbsp;konfigurátoru vidíte součet i&nbsp;3D náhled sestavy.', 'Sestavit si vlastní', '/konfigurator', 'namiru')
    obsah += CESTA + '\n'
    obsah += blok_dotazy([
        dotaz('Je cena z konfigurátoru závazná?', 'Ne, konfigurátor počítá orientačně. Závaznou nabídku s&nbsp;rozpisem položek posíláme písemně do&nbsp;24 hodin od&nbsp;poptávky.'),
        dotaz('Uděláte i jinou dispozici?', 'Konfigurátor počítá s&nbsp;rozloženým domem 6,32 × 5,90&nbsp;m a&nbsp;dispozicí dvě ložnice, obývací prostor s&nbsp;kuchyňským koutem a&nbsp;koupelna. Jiné rozměry nebo sestavu z&nbsp;více modulů napište do&nbsp;poptávky, cenu i&nbsp;termín potvrdíme v&nbsp;nabídce.'),
        dotaz('Co je v ceně 399 000 Kč?', 'Hrubá stavba a&nbsp;elektroinstalace: nosná konstrukce, hliníková okna s&nbsp;izolačními dvojskly, dveře, fasádní obklad, zateplení 75&nbsp;mm a&nbsp;elektroinstalace. Kuchyňská linka, koupelna, vytápění ani terasa v&nbsp;základní ceně nejsou.')])
    obsah += blok_dalsi('namiru')
    obsah += poptat('Máte vlastní zadání?', 'Napište, co potřebujete a&nbsp;kam to chcete postavit. Nabídku pošleme do&nbsp;24 hodin.', DOMY['namiru']['model'])
    zapis('dum-na-miru.html', hlava(titulek, popis, '/dum-na-miru', 'og-konfigurator.jpg', ld_ze_stranky('dum-na-miru.html')) + obsah + konec('dum-na-miru'))


def stranka_katalog():
    titulek = 'Katalog modulových domů | Flexi House'
    popis = 'Šest domů Flexi House: modulové domy Vista a Tenuta, rozkládací dům od 399 000 Kč bez DPH, kancelář skladem od 100 000 Kč, bistro a dům na míru.'
    def velka(klic, foto, alt, fakta):
        d = DOMY[klic]
        return f'''    <a class="kat-v fh-rv" href="{d['url']}">
      <span class="kat-v__foto"><img src="img/blender/{foto}-sirka-1350w.webp" width="1350" height="844" alt="{alt}" fetchpriority="high" decoding="async"
           srcset="img/blender/{foto}-sirka-800w.webp 800w, img/blender/{foto}-sirka-1350w.webp 1350w" sizes="(max-width:800px) 100vw, 580px"></span>
      <span class="kat-v__pod">
        <span class="kat-v__text"><h2>{d['nazev']}</h2><span class="kat-v__fakta">{fakta}</span><span class="kat-v__cena">{d['cena']}</span></span>
        {SIP}
      </span>
    </a>'''

    def mala(klic):
        d = DOMY[klic]
        k = d['karta']
        return f'''    <a class="kat-m fh-rv" href="{d['url']}">
      <span class="kat-m__foto"><img src="img/katalog/karta-{k}-800w.webp" width="800" height="600" alt="{d['alt']}" loading="lazy" decoding="async"
           srcset="img/katalog/karta-{k}-480w.webp 480w, img/katalog/karta-{k}-800w.webp 800w" sizes="(max-width:800px) 46vw, 280px"></span>
      <h3>{d['nazev']}</h3>
      <span class="kat-m__co">{d['co']}</span>
      <span class="kat-m__cena">{d['cena']}</span>
    </a>'''

    velke = '\n'.join([
        velka('vista', 'vista-celek', 'Modulový dům Vista na zahradě, vizualizace', '2+kk, 39&nbsp;m² a&nbsp;terasa 31&nbsp;m²'),
        velka('tenuta', 'tenuta-celek', 'Modulový dům Tenuta na zahradě, vizualizace', '5+kk, 106&nbsp;m² a&nbsp;terasa 38&nbsp;m²'),
    ])
    male = '\n'.join(mala(k) for k in ('rozkladaci', 'office', 'bistro', 'namiru'))
    obsah = f'''<section class="wrap dh-katalog" aria-labelledby="domy-h">
  {drobky('Katalog').replace('<a href="/katalog">Domy</a><span aria-hidden="true">/</span>', '')}
  <h1 class="fh-rv" id="domy-h">Katalog domů</h1>
  <p class="dh-perex fh-rv">Od kanceláře na&nbsp;zahradu po&nbsp;bungalov pro&nbsp;velkou rodinu. Všechny vzniknou v&nbsp;hale a&nbsp;přijedou k&nbsp;vám hotové.</p>
  <div class="kat-velke">
{velke}
  </div>
  <h2 class="kat-dalsi fh-rv">Další z&nbsp;nabídky</h2>
  <div class="kat-male">
{male}
  </div>
</section>
'''
    obsah += CESTA + '\n'
    obsah += poptat('Vybrali jste si?', 'Pár otázek a&nbsp;nabídku pošleme do&nbsp;24 hodin.')
    ld = ld_ze_stranky('katalog.html').replace('Katalog modulárních a mobilních domů | Flexi House', titulek)
    zapis('katalog.html', hlava(titulek, popis, '/katalog', 'og-katalog.jpg', ld) + obsah + konec('katalog'))


def css():
    bloky = re.findall(r'<style>(.*?)</style>', INDEX[:INDEX.index('</head>')], re.S)
    zaklad = '\n'.join(b.strip() for b in bloky).replace('url(fonts/', 'url(../fonts/')
    zapis('assets/dum.css', zaklad + '\n' + cti(os.path.join(KOREN, '_gen', 'dum-vlastni.css')))


def vysky():
    import subprocess
    out = {}
    for n in ('vista-celni', 'tenuta-celni'):
        p = os.path.join(KOREN, 'img', 'domy', n + '-1600w.webp')
        if os.path.exists(p):
            out[n] = subprocess.check_output(['magick', 'identify', '-format', '%h', p]).decode()
    return out


if __name__ == '__main__':
    css()
    stranka_vista()
    stranka_tenuta()
    stranka_rozkladaci()
    stranka_office()
    stranka_namiru()
    stranka_katalog()
    for soubor in ('vista.html', 'tenuta.html'):
        s = cti(os.path.join(KOREN, soubor))
        for n, h in vysky().items():
            s = s.replace('VYSKA_' + n, h)
        zapis(soubor, s)
    print('hotovo')
