import os, re, sys

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERZE_CSS = 8

STRANKY = ['cena', 'poptavka', 'kontakt', 'jak-to-probiha', 'doprava-a-montaz', 'stavebni-povoleni',
           'caste-dotazy', 'celorocni-bydleni', 'obytny-kontejner', 'glamping', 'podminky',
           'zasady-ochrany-soukromi', 'konfigurator', '404', 'odhlasit']


def cti(jm):
    with open(os.path.join(KOREN, jm), encoding='utf-8') as f:
        return f.read()


def zapis(jm, text):
    with open(os.path.join(KOREN, jm), 'w', encoding='utf-8') as f:
        f.write(text)


def vyrez(s, zacatek, konec):
    a = s.index(zacatek)
    b = s.index(konec, a) + len(konec)
    return a, b


INDEX = cti('index.html')
a, b = vyrez(INDEX, '<header class="top">', '</header>')
HLAVICKA = INDEX[a:b]
a, b = vyrez(INDEX, '<div class="menu" id="menu" hidden>', '\n</div>\n')
MENU = INDEX[a:b]
a, b = vyrez(INDEX, '<footer class="foot">', '</footer>')
PATA = INDEX[a:b]
for x, y in [('href="#kontakt">\n          <img src="/img/katalog/karta-vista', 'href="/vista">\n          <img src="/img/katalog/karta-vista'),
             ('<li><a href="/#domy">Modulový dům Vista</a></li>', '<li><a href="/vista">Modulový dům Vista</a></li>'),
             ('<li><a href="/#domy">Modulový dům Tenuta</a></li>', '<li><a href="/tenuta">Modulový dům Tenuta</a></li>')]:
    HLAVICKA = HLAVICKA.replace(x, y)
    PATA = PATA.replace(x, y)

PRELOAD = ('<link rel="preload" href="fonts/satoshi-500.woff2" as="font" type="font/woff2" crossorigin>\n'
           '<link rel="preload" href="fonts/satoshi-400.woff2" as="font" type="font/woff2" crossorigin>\n')


def sjednot(jm):
    soubor = jm + '.html'
    if not os.path.exists(os.path.join(KOREN, soubor)):
        return
    s = cti(soubor)
    if '<header class="top' not in s:
        print('bez hlavičky:', soubor)
        return
    cil = '/poptavka'
    if jm == 'poptavka':
        cil = '#formular'
    elif 'id="kontakt"' in s:
        cil = '#kontakt'
    hl = HLAVICKA.replace('href="#kontakt">Chci nabídku', f'href="{cil}">Chci nabídku')
    mn = MENU.replace('href="#kontakt">Chci nabídku', f'href="{cil}">Chci nabídku')
    for cesta in ('/cena', '/kontakt', '/konfigurator'):
        if cesta == '/' + jm:
            hl = hl.replace(f'<a href="{cesta}">', f'<a href="{cesta}" aria-current="page">')

    m = re.search(r'<header class="top[^"]*">', s)
    trida = m.group(0)
    a = m.start()
    b = s.index('</header>', a) + len('</header>')
    s = s[:a] + hl.replace('<header class="top">', trida) + s[b:]
    a, b = vyrez(s, '<div class="menu" id="menu" hidden>', '\n</div>\n')
    s = s[:a] + mn + s[b:]
    if '<footer class="foot">' in s:
        a, b = vyrez(s, '<footer class="foot">', '</footer>')
        s = s[:a] + PATA + s[b:]

    s = re.sub(r'<link rel="preload" href="fonts/(archivo|instrument)[^>]*>\n', '', s)
    s = re.sub(r'<link rel="preload" href="fonts/satoshi[^>]*>\n', '', s)
    s = re.sub(r'<link rel="stylesheet" href="assets/dum\.css[^>]*>\n', '', s)
    prvni = s.index('<link rel="stylesheet"')
    s = s[:prvni] + PRELOAD + s[prvni:]
    posledni = [m for m in re.finditer(r'<link rel="stylesheet" href="assets/[^>]*>\n', s[:s.index('</head>')])][-1]
    s = s[:posledni.end()] + f'<link rel="stylesheet" href="assets/dum.css?v={VERZE_CSS}">\n' + s[posledni.end():]
    zapis(soubor, s)
    print('ok', soubor)


if __name__ == '__main__':
    for jm in (sys.argv[1:] or STRANKY):
        sjednot(jm)
