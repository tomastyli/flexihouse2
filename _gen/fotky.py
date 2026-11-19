import os, re

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def cti(jm):
    with open(os.path.join(KOREN, jm), encoding='utf-8') as f:
        return f.read()


def zapis(jm, text):
    with open(os.path.join(KOREN, jm), 'w', encoding='utf-8') as f:
        f.write(text)


def b(jm, alt, sirka=True, trida='', hned=False, sizes='(max-width:760px) 100vw, 50vw'):
    zaklad = f'img/blender/{jm}-sirka' if sirka else f'img/blender/{jm}'
    w, h = (1350, 844) if sirka else (1350, 1688)
    cls = f' class="{trida}"' if trida else ''
    nacti = 'fetchpriority="high" decoding="async"' if hned else 'loading="lazy" decoding="async"'
    return (f'<img{cls} src="{zaklad}-1350w.webp" width="{w}" height="{h}" {nacti} alt="{alt}" '
            f'srcset="{zaklad}-800w.webp 800w, {zaklad}-1350w.webp 1350w" sizes="{sizes}">')


VYREZ = ('<img class="vyrez vyrez--obtah pr-cta__vyrez" src="img/vyrez/vista-obtah.webp" width="900" height="{h}" '
         'loading="lazy" decoding="async" alt="">')

IMG = re.compile(r'<img\b[^>]*?>', re.S)


def vymen(s, plan, soubor):
    pocty = {}

    def nahrada(m):
        tag = m.group(0)
        src = re.search(r'src="([^"]+)"', tag).group(1)
        i = pocty.get(src, 0)
        pocty[src] = i + 1
        novy = plan.get((src, i)) or plan.get((src, None))
        return novy if novy else tag
    a = s.index('<main')
    z = s.index('</main>')
    stred = IMG.sub(nahrada, s[a:z])
    for (src, i) in plan:
        if src not in pocty:
            print('  nenalezeno:', soubor, src)
    return s[:a] + stred + s[z:]


def preload(s, jm, sirka=True):
    zaklad = f'img/blender/{jm}-sirka' if sirka else f'img/blender/{jm}'
    novy = (f'<link rel="preload" as="image" href="{zaklad}-1350w.webp" '
            f'imagesrcset="{zaklad}-800w.webp 800w, {zaklad}-1350w.webp 1350w" imagesizes="100vw" fetchpriority="high">')
    return re.sub(r'<link rel="preload" as="image"[^>]*>', novy, s, count=1)


def texty(s, pary, soubor):
    for stary, novy in pary:
        if stary not in s:
            if novy not in s:
                print('  text nenalezen:', soubor, stary[:60])
            continue
        s = s.replace(stary, novy)
    return s


VIZ = ', vizualizace'
H = 'pr-hero__foto'
CTA = ('img/vyrez/nas-slozeny-obtah.webp', None)

PLAN = {
    'cena': dict(
        hero='vista-kuchyn',
        img={('img/interier-cely.webp', None): b('vista-kuchyn', 'Kuchyň s jídelním stolem v modulovém domě Vista' + VIZ, trida=H, hned=True, sizes='100vw')},
    ),
    'kontakt': dict(
        hero=None,
        img={('img/realne/terasa-pod-840h.webp', None): b('vista-terasa-nizko', 'Terasa modulového domu Vista' + VIZ, trida='kthero__foto', hned=True, sizes='100vw')},
    ),
    'jak-to-probiha': dict(
        hero='tenuta-celek',
        img={('img/flexi-house-slozeny.webp', 0): b('tenuta-celek', 'Modulový dům Tenuta na zahradě' + VIZ, trida=H, hned=True, sizes='100vw'),
             ('img/flexi-house-slozeny.webp', 1): b('vista-celek', 'Modulový dům Vista na zahradě, tři moduly do tvaru L' + VIZ),
             ('img/dum-rozlozeny-venku.webp', None): b('tenuta-roh', 'Modulový dům Tenuta, pohled z rohu zahrady' + VIZ),
             ('img/terasa-detail.webp', None): b('vista-terasa-nizko', 'Terasa s posezením u domu Vista' + VIZ, sizes='100vw')},
        text=[('Rozkládací dům se&nbsp;staví na&nbsp;zakázku podle odsouhlasené sestavy.', 'Dům vzniká v&nbsp;hale na&nbsp;zakázku podle odsouhlasené sestavy.'),
              ('Na&nbsp;pozemek dorazí dům složený, jeřáb ho usadí na&nbsp;betonové patky a&nbsp;křídla se&nbsp;rozklopí.',
               'Modulový dům přijede po&nbsp;modulech, jeřáb je usadí na&nbsp;betonové patky a&nbsp;na&nbsp;místě se spojí. Rozkládací dům dorazí složený a&nbsp;křídla se rozklopí.'),
              ('<b>Takhle dorazí</b><span>2,20 × 5,90 m, vejde se na běžný návěs</span>', '<b>Vista</b><span>tři moduly do tvaru L, 2+kk s terasou</span>'),
              ('<b>Takhle stojí</b><span>rozklopený a usazený na betonových patkách</span>', '<b>Tenuta</b><span>osm modulů, 5+kk pro velkou rodinu</span>'),
              ('Obě fotky jsou naše domy, ne&nbsp;katalogové snímky výrobce. Složený v&nbsp;dekoru oranžová, rozložený v&nbsp;dekoru dřevo.', 'Vizualizace modulových domů Vista a&nbsp;Tenuta.'),
              ('Terasa na naší realizaci. V základní ceně domu není, stejně jako vstupní schody.', 'Terasa u&nbsp;domu Vista, vizualizace.')],
    ),
    'doprava-a-montaz': dict(
        hero='vista-kridlo',
        img={('img/dum-rozlozeny-venku.webp', 0): b('vista-kridlo', 'Modulový dům Vista, dřevěné křídlo a terasa' + VIZ, trida=H, hned=True, sizes='100vw'),
             ('img/flexi-house-slozeny.webp', 0): b('vista-celek', 'Modulový dům Vista na zahradě' + VIZ),
             ('img/dum-rozlozeny-venku.webp', 1): b('tenuta-roh', 'Modulový dům Tenuta, pohled z rohu zahrady' + VIZ),
             ('img/flexi-house-slozeny.webp', 1): b('tenuta-celek', 'Modulový dům Tenuta na rovném pozemku' + VIZ)},
        text=[('Dům se&nbsp;veze složený a&nbsp;váží zhruba 2&nbsp;000&nbsp;kg, proto ho&nbsp;na&nbsp;patky posadí jeřáb. Křídla se&nbsp;rozklopí až&nbsp;po&nbsp;usazení.',
               'Modulové domy Vista a&nbsp;Tenuta přijedou po&nbsp;modulech, jeřáb je posadí na&nbsp;patky a&nbsp;na&nbsp;místě se spojí. Rozkládací dům se veze složený na&nbsp;2,20&nbsp;×&nbsp;5,90&nbsp;m, váží zhruba 2&nbsp;000&nbsp;kg a&nbsp;křídla se rozklopí až po&nbsp;usazení.'),
              ('<b>Takhle přijede</b><span>2,20 × 5,90 m, vejde se na běžný návěs</span>', '<b>Vista</b><span>tři moduly, 14,5 × 6 m, tolik plochy pod ní srovnejte</span>'),
              ('<b>Takhle stojí</b><span>6,32 × 5,90 m bez terasy, tolik plochy pod ním srovnejte</span>', '<b>Tenuta</b><span>osm modulů, 16 × 10 m</span>'),
              ('Obě fotky jsou naše domy, ne&nbsp;katalogové snímky. Složený v&nbsp;dekoru oranžová, rozložený v&nbsp;dekoru dřevo.', 'Vizualizace modulových domů Vista a&nbsp;Tenuta. Rozložený rozkládací dům má 6,32&nbsp;×&nbsp;5,90&nbsp;m bez terasy.'),
              ('Zpevněná plocha pod domem a&nbsp;volno kolem.', 'Rovná plocha pod domem a&nbsp;volno kolem.')],
    ),
    'stavebni-povoleni': dict(
        hero='vista-celek',
        img={('img/realne/od-silnice-840h.webp', None): b('vista-celek', '', hned=True, sizes='100vw'),
             ('img/realne/dum-zepredu-840h.webp', None): b('vista-drevo', 'Modulový dům Vista na zahradě' + VIZ),
             ('img/realne/okno-obklad-840h.webp', None): b('tenuta-drevo', 'Dřevěný obklad a terasa domu Tenuta' + VIZ, sirka=False),
             ('img/realne/shora-orez-1260w.webp', None): b('tenuta-kridlo', 'Modulový dům Tenuta usazený na pozemku' + VIZ)},
    ),
    'caste-dotazy': dict(
        hero='vista-obyvak',
        img={('img/realne/prkna-detail-840h.webp', None): b('vista-obyvak', '', hned=True, sizes='100vw')},
    ),
    'celorocni-bydleni': dict(
        hero='vista-vecer-celek',
        img={('img/realne/terasa-840h.webp', None): b('vista-vecer-celek', '', hned=True, sizes='100vw'),
             ('img/realne/okno-obklad-840h.webp', None): b('tenuta-drevo', 'Dřevěný obklad domu Tenuta' + VIZ, sirka=False, sizes='(max-width:760px) 100vw, 30vw'),
             ('img/realne/kuchyne-840h.webp', None): b('vista-obyvak', 'Obývák modulového domu Vista' + VIZ, sirka=False, sizes='(max-width:760px) 100vw, 30vw'),
             ('img/realne/koupelna-840h.webp', None): b('vista-koupelna', 'Koupelna se sprchovým koutem v domě Vista' + VIZ, sirka=False, sizes='(max-width:760px) 100vw, 30vw'),
             ('img/realne/dvere-840h.webp', None): b('tenuta-kridlo', 'Modulový dům Tenuta na pozemku' + VIZ, sirka=False, sizes='(max-width:760px) 100vw, 30vw'),
             ('img/realne/shora-orez-1260w.webp', None): b('vista-roh', 'Modulový dům Vista na rovném pozemku' + VIZ)},
    ),
    'obytny-kontejner': dict(
        hero='tenuta-roh',
        img={('img/realne/dum-zepredu-840h.webp', None): b('tenuta-roh', '', hned=True, sizes='100vw'),
             ('img/realne/roh-840h.webp', None): b('vista-roh', 'Modulový dům Vista, pohled z rohu' + VIZ, sirka=False, sizes='(max-width:760px) 100vw, 30vw'),
             ('img/realne/okno-obklad-840h.webp', None): b('tenuta-drevo', 'Dřevěný obklad domu Tenuta' + VIZ, sirka=False, sizes='(max-width:760px) 100vw, 30vw'),
             ('img/realne/terasa-840h.webp', None): b('vista-terasa', 'Terasa modulového domu Vista' + VIZ, sirka=False, sizes='(max-width:760px) 100vw, 30vw'),
             ('img/realne/kuchyne-840h.webp', None): b('vista-kuchyn', 'Kuchyňská linka v modulovém domě Vista' + VIZ)},
    ),
    'glamping': dict(
        hero='vista-vecer-terasa',
        img={('img/flexi-house-rozkladaci.webp', None): b('vista-vecer-terasa', 'Modulový dům Vista večer, osvětlená terasa' + VIZ, trida=H, hned=True, sizes='100vw'),
             ('img/flexi-house-slozeny.webp', None): b('vista-terasa', 'Modulový dům Vista s terasou' + VIZ),
             ('img/dum-rozlozeny-venku.webp', None): b('vista-vecer-celek', 'Modulový dům Vista večer na zahradě' + VIZ),
             ('img/interier-cely.webp', None): b('vista-obyvak', 'Obývák modulového domu Vista' + VIZ),
             ('img/interier-kuchyne.webp', None): b('vista-kuchyn', 'Kuchyňská linka s jídelním stolem' + VIZ, sizes='(max-width:1040px) 50vw, 25vw'),
             ('img/interier-okno.webp', None): b('vista-koupelna', 'Koupelna se sprchovým koutem' + VIZ, sizes='(max-width:1040px) 50vw, 25vw'),
             ('img/interier-obyvak.webp', None): b('vista-loznice', 'Ložnice s dřevěným obkladem' + VIZ, sizes='(max-width:1040px) 50vw, 25vw'),
             ('img/terasa-detail.webp', None): b('vista-terasa-nizko', 'Terasa s posezením' + VIZ, sizes='(max-width:1040px) 50vw, 25vw')},
        text=[('Fotky ukazují náš rozkládací dům, u&nbsp;domku na&nbsp;míru je tvar i&nbsp;velikost podle projektu.', 'Vizualizace ukazují modulový dům Vista, u&nbsp;domku na&nbsp;míru je tvar i&nbsp;velikost podle projektu.'),
              ('<b>Takhle přijede</b><span>hotový z haly na návěsu, rozkládací dům složený na 2,20 m</span>', '<b>Hotový z haly</b><span>domek se dokončí v hale a na pozemek přijede na návěsu</span>'),
              ('<b>Takhle stojí</b><span>rozkládací dům 6,32 × 5,90 m na betonových patkách, bez základové desky</span>', '<b>Na patkách</b><span>stojí na betonových patkách, bez základové desky</span>'),
              ('Obě fotky jsou náš rozkládací dům, ne&nbsp;katalogové snímky. Hotový glampingový domek zatím vyfocený nemáme, každý vzniká k&nbsp;zadání.', 'Obě vizualizace jsou modulový dům Vista. Hotový glampingový domek zatím vyfocený nemáme, každý vzniká k&nbsp;zadání.'),
              ('Fotky jsou z&nbsp;našeho rozkládacího domu s&nbsp;vybavením.', 'Vizualizace jsou z&nbsp;modulového domu Vista s&nbsp;vybavením.'),
              ('<figcaption>Obývák s kuchyňským koutem</figcaption>', '<figcaption>Obývák</figcaption>'),
              ('<figcaption>Krytá terasa</figcaption>', '<figcaption>Terasa</figcaption>')],
    ),
}

if __name__ == '__main__':
    import subprocess
    vh = subprocess.check_output(['magick', 'identify', '-format', '%h', os.path.join(KOREN, 'img/vyrez/vista-obtah.webp')]).decode()
    for jm, p in PLAN.items():
        soubor = jm + '.html'
        s = cti(soubor)
        plan = dict(p['img'])
        plan[CTA] = VYREZ.format(h=vh)
        s = vymen(s, plan, soubor)
        if p.get('hero'):
            s = preload(s, p['hero'])
        s = texty(s, p.get('text', []), soubor)
        zapis(soubor, s)
        print('ok', soubor)
