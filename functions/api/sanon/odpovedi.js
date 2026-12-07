import { json, chranene, kdoJe, nastaveni, ulozNastaveni, pridejZpravu, sysZprava, ted, telo } from './_sanon.js';
import { gj, GMAIL, sestavMail, b64urlEncode, podpis } from './_google.js';
import { claude } from './_claude.js';
import { BAZE } from '../_poradce-baze.js';
import { synchronizuj } from './sync.js';
import { importPoptavek } from './stav.js';
import { safeEqual } from '../_uloz.js';

export const REZIMY = ['vypnuto', 'navrh', 'auto'];
export const MAX_ODPOVEDI = 3;
export const OKNO_H = 24;
export const PODEPSAN = 'honza';
const AUTOMAT = /automatick[áa] odpov|out of office|auto-?reply|autoreply|mimo kancel|nepřítomnost|undeliverable|nedoručiteln/i;
const JMENA = /Prokeš|\bDan(a|ovi|em|e)?\b|\bHonz|\bTomáš/;

export const DOMY = `## Modulové domy Vista a Tenuta

Kromě rozkládacího domu a Flexi Office nabízíme dva modulové domy. Vznikají v hale a na pozemek přijedou hotové.

**Vista**: tři moduly do tvaru L, dispozice 2+kk, 39 m² užitné plochy a terasa 31 m². Stránka: https://flexihouse.cz/vista
**Tenuta**: osm modulů do tvaru L, bungalov 5+kk s pracovnou, 106 m² užitné plochy a terasa 38 m². Stránka: https://flexihouse.cz/tenuta

Cenu Visty ani Tenuty asistent NEZNÁ a nesmí ji odhadovat ani odvozovat z ceny rozkládacího domu. Cenu připravujeme v nabídce podle pozemku a vybavení.
Příplatky z ceníku rozkládacího domu pro Vistu a Tenutu NEPLATÍ.
Co platí i pro ně: stojí na betonových patkách, je potřeba příjezd pro nákladní auto s jeřábem, připojení na sítě a stavební povolení si zákazník zajišťuje sám, všechny ceny se uvádějí bez DPH.`;

export const REZERVACE = `## Rezervace místa na únor 2027

Na únor 2027 chystáme další objednávku domů a zájemce si v ní může rezervovat místo pro svůj dům. Platí pro všechny domy z nabídky.
Podmínky rezervace (výši zálohy, do kdy se rezervuje, kdy pak dům dorazí) asistent NEZNÁ. Pošleme je, jakmile zájemce napíše, že o rezervaci stojí.
Asistent nesmí tvrdit, kolik míst zbývá, ani že jich je málo, a nesmí z února odvozovat termín dodání.`;

const SYSTEM = `Jsi asistent firmy Flexi House a píšeš e-mailem odpověď zájemci, který poslal poptávku nebo dotaz. Tvoje odpověď má přijít do pár minut, pomoct mu, zjistit, jak vážný jeho zájem je, a nabídnout mu rezervaci místa v únorové objednávce. E-mail odejde z firemní adresy a pod textem bude podpis obchodníka z Flexi House, který na vlákno potom naváže. Piš proto tak, jak by psal on za firmu.

Jak psát:
- Česky, vykej, začni „Dobrý den,“ bez jména. Nejvýš 130 slov. Věcně, lidsky, bez frází, bez vykřičníků, bez smajlíků, bez pomlček jako oddělovače vět.
- Piš za firmu v množném čísle: děkujeme, pošleme, připravíme, ozveme se. Nikdy v jednotném čísle (děkuji, nemohu, pošlu).
- Nikoho nejmenuj, ani když je jméno ve znalostní bázi. Nepiš „kolega se ozve“, piš „ozveme se vám“.
- O sobě nepiš vůbec, ani že jsi asistent, ani že jsi člověk. Když se zájemce přímo zeptá, jestli mu píše člověk, nebo automat, netvrď nic z toho, napiš jen, že se mu ozveme, a předej to (predat = true).
- Nejdřív odpověz na to, na co se ptá, nebo krátce potvrď, co poptal. Pak polož nejvýš tři otázky.
- Odstavce odděluj prázdným řádkem. Žádné číslované seznamy ani odrážky, otázky napiš do vět. „vám“ a „vás“ piš s malým písmenem.
- Nepodepisuj se a nepiš rozloučení s kontaktem, podpis se přidá sám.

Na co se ptát (jen na to, co z vlákna ještě nevíš): jestli už má pozemek a kde, k čemu má dům sloužit (trvalé bydlení, chata, pronájem, zázemí), kdy ho chce mít postavený, s jakým rozpočtem počítá.

Rezervace: v každé odpovědi zájemci jednou, jednou větou zmiň, že si na únor 2027 může rezervovat místo pro svůj dům a že mu podmínky pošleme, když napíše, že o ni stojí. Dej ji před otázky. Netlač, žádná „poslední místa“ ani „jen teď“. U reklamace a stížnosti ji vynech. Když už jsi ji ve vlákně zmínil a zájemce na ni nereagoval, neopakuj ji.

Co smíš tvrdit:
- Jen to, co je ve znalostní bázi níž. Co v ní není, neodhaduj a napiš, že to upřesníme.
- Ceny vždy bez DPH a jako orientační. Nikdy neslibuj slevu, termín dodání, závaznou cenu ani výsledek stavebního řízení.
- Když se ptá na cenu rozkládacího domu, řekni rovnou i to, co v základní ceně není.

Kdy předat člověku (predat = true): zájemce chce rezervaci nebo se ptá na její podmínky, sleva nebo vyjednávání o ceně, smlouva, záloha, financování, reklamace, stížnost, konkrétní termín, cokoli mimo bázi, nebo když je pisatel podrážděný. V tom případě napiš jen krátce, že se mu ozveme s podrobnostmi, a na nic dalšího se neptej. Větu o rezervaci přidej i sem, pokud o ní zájemce ještě neví a nejde o reklamaci nebo stížnost. Kdo chce rezervaci, má zajem = "vazny".

Kdy neodpovídat vůbec (odpovedet = false, text nech prázdný): zpráva není od zájemce o dům. Typicky nabídka služeb, reklama, spam, automatická odpověď nebo oznámení o nedoručení.

Vrať jen JSON: {"odpovedet": true nebo false, "text": "tělo e-mailu", "predat": true nebo false, "zajem": "vazny" nebo "rozhlizi" nebo "nejasny", "shrnuti": "jedna věta pro kolegy z obchodu, co ten člověk chce a co o něm víme"}`;

const prichozi = m => m.typ === 'web' || (m.typ === 'mail' && !m.kdo);
const odAsistenta = m => m.kdo === 'asistent' && (m.typ === 'mail' || m.typ === 'navrh');

export function vyberCekajici(zakaznici, zpravy, od, nyni) {
  const ven = [];
  for (const z of zakaznici) {
    if (z.stav !== 'novy' || !/.+@.+\..+/.test(z.email || '')) continue;
    const vlakno = zpravy.filter(m => m.zak_id === z.id && m.typ !== 'skip' && (m.typ !== 'sys' || m.kdo === 'asistent')).sort((a, b) => (a.kdy < b.kdy ? -1 : a.kdy > b.kdy ? 1 : a.id - b.id));
    if (!vlakno.length) continue;
    const posledni = vlakno[vlakno.length - 1];
    if (!prichozi(posledni) || AUTOMAT.test((posledni.predmet || '') + ' ' + (posledni.text || '').slice(0, 200))) continue;
    if (posledni.kdy <= od || nyni - Date.parse(posledni.kdy) > OKNO_H * 3600000) continue;
    if (vlakno.some(m => m.kdo && m.kdo !== 'asistent')) continue;
    if (vlakno.filter(odAsistenta).length >= MAX_ODPOVEDI) continue;
    ven.push({ zak: z, vlakno, posledni });
  }
  return ven.sort((a, b) => (a.posledni.kdy < b.posledni.kdy ? -1 : 1));
}

export function sestavDotaz(zak, vlakno) {
  const radky = vlakno.filter(m => m.typ !== 'sys').slice(-8).map(m => {
    const kdo = m.kdo === 'asistent' ? 'ASISTENT (ty)' : m.typ === 'web' ? 'WEB (formulář vyplněný zájemcem)' : m.typ !== 'mail' ? 'INTERNÍ POZNÁMKA (zájemce ji nevidí)' : m.kdo ? 'FLEXI HOUSE (mail od člověka z firmy)' : 'ZÁJEMCE';
    return `${kdo}, ${m.kdy.slice(0, 16).replace('T', ' ')}${m.predmet ? ', předmět: ' + m.predmet : ''}\n${(m.text || '').slice(0, 2500)}`;
  });
  const web = (() => { try { return typeof zak.web === 'string' ? JSON.parse(zak.web) : zak.web; } catch { return null; } })();
  const znamo = [zak.misto && 'místo: ' + zak.misto, web && web.model && 'poptaný model: ' + web.model, web && web.cena && 'cena z konfigurátoru: ' + web.cena + ' Kč bez DPH'].filter(Boolean);
  return `Co o zájemci víme: ${znamo.join(', ') || 'nic dalšího'}\n\nVlákno od nejstarší zprávy:\n\n${radky.join('\n\n')}\n\nNapiš odpověď na poslední zprávu zájemce.`;
}

export function ucesej(text) {
  return String(text || '').replace(/\s+[–—]\s+/g, ', ').replace(/!+/g, '.').replace(/\n{3,}/g, '\n\n').trim();
}

export function predmetPro(zak, posledni) {
  if (posledni.typ === 'mail' && posledni.predmet) return /^re:/i.test(posledni.predmet) ? posledni.predmet : 'Re: ' + posledni.predmet;
  const web = (() => { try { return typeof zak.web === 'string' ? JSON.parse(zak.web) : zak.web; } catch { return null; } })();
  return 'Vaše poptávka' + (web && web.model ? ': ' + web.model : '');
}

async function napis(env, zak, vlakno, pokyn) {
  const { data } = await claude(env, {
    max_tokens: 700, json: true,
    system: SYSTEM + '\n\n# ZNALOSTNÍ BÁZE\n\n' + BAZE + '\n\n' + DOMY + '\n\n' + REZERVACE,
    messages: [{ role: 'user', content: sestavDotaz(zak, vlakno) + (pokyn ? '\n\nPokyn od člověka z Flexi House k této odpovědi: ' + pokyn + '\nPokyn má přednost před pravidly o délce a o tom, na co se ptát. Fakta v něm ber jako daná, i když v bázi nejsou. Když pokyn říká odpovědět, odpověz (odpovedet = true).' : '') }]
  });
  const text = ucesej(data.text);
  const odpovedet = data.odpovedet !== false;
  if (odpovedet && text.length < 40) throw new Error('Asistent vrátil prázdnou odpověď.');
  return { odpovedet, text, jmeno: JMENA.test(text), predat: !!data.predat, zajem: ['vazny', 'rozhlizi', 'nejasny'].includes(data.zajem) ? data.zajem : 'nejasny', shrnuti: String(data.shrnuti || '').slice(0, 300) };
}

const escHtml = s => s.replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));

async function odesli(env, zak, predmet, text, thread_id) {
  let inReplyTo = '';
  if (thread_id) {
    try {
      const t = await gj(env, `${GMAIL}/threads/${thread_id}?format=metadata&metadataHeaders=Message-ID`);
      const posl = (t.messages || []).slice(-1)[0];
      const h = posl && (posl.payload.headers || []).find(x => x.name.toLowerCase() === 'message-id');
      inReplyTo = h ? h.value : '';
    } catch {}
  }
  const pod = podpis(PODEPSAN);
  const html = '<div style="font-family:Arial,sans-serif;font-size:15px;line-height:1.5;color:#1d1c1d">' + escHtml(text).replace(/\n/g, '<br>')
    + pod.html + '</div>';
  const raw = sestavMail({ komu: zak.email, predmet, text: text + pod.text, html, inReplyTo, prilohy: [] });
  return gj(env, `${GMAIL}/messages/send`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ raw: b64urlEncode(raw), threadId: thread_id || undefined })
  });
}

const ZAJEM = { vazny: 'vážný zájem', rozhlizi: 'zatím se rozhlíží', nejasny: 'zájem nejasný' };

export async function odpovez(env) {
  const rezim = (await nastaveni(env, 'odpovedi_rezim')) || 'vypnuto';
  if (rezim === 'vypnuto') return { rezim };
  const zamek = Number(await nastaveni(env, 'odpovedi_bezi')) || 0;
  if (Date.now() - zamek < 60000) return { rezim, bezi: true };
  const od = (await nastaveni(env, 'odpovedi_od')) || ted();
  const { results: kandidati } = await env.DB.prepare(
    "SELECT zak_id FROM s_zpravy WHERE zak_id IS NOT NULL AND typ IN ('mail', 'web') AND kdo IS NULL AND kdy > ? GROUP BY zak_id ORDER BY max(kdy) DESC LIMIT 20"
  ).bind(od).all();
  if (!kandidati.length) return { rezim, cekajici: 0 };
  const ids = kandidati.map(k => k.zak_id);
  const otazniky = ids.map(() => '?').join(',');
  const [zak, zpr] = await Promise.all([
    env.DB.prepare(`SELECT * FROM s_zakaznici WHERE id IN (${otazniky})`).bind(...ids).all(),
    env.DB.prepare(`SELECT id, kdy, zak_id, typ, kdo, text, predmet, thread_id FROM s_zpravy WHERE zak_id IN (${otazniky}) AND typ != 'skip'`).bind(...ids).all()
  ]);
  const fronta = vyberCekajici(zak.results, zpr.results, od, Date.now());
  if (!fronta.length) return { rezim, cekajici: 0 };
  await ulozNastaveni(env, 'odpovedi_bezi', String(Date.now()));
  const { zak: z, vlakno, posledni } = fronta[0];
  try {
    const o = await napis(env, z, vlakno);
    if (!o.odpovedet) {
      await pridejZpravu(env, { zak_id: z.id, typ: 'sys', kdo: 'asistent', text: 'neodpověděl, zpráva podle něj není od zájemce. ' + escHtml(o.shrnuti) });
      return { rezim, cekajici: fronta.length - 1, zakaznik: z.id, preskoceno: true };
    }
    const predmet = predmetPro(z, posledni);
    const thread_id = posledni.typ === 'mail' ? posledni.thread_id : null;
    const posilat = rezim === 'auto' && z.vzniklo > od && !o.jmeno;
    const pozn = `${posilat ? 'odpověděl zájemci' : 'připravil návrh odpovědi'}: ${ZAJEM[o.zajem]}${o.predat ? ', <b>potřebuje člověka</b>' : ''}${o.jmeno ? ', v textu je jméno, zkontrolujte' : ''}. ${escHtml(o.shrnuti)}`;
    if (posilat) {
      const odeslano = await odesli(env, z, predmet, o.text, thread_id);
      await pridejZpravu(env, { zak_id: z.id, typ: 'mail', kdo: 'asistent', text: o.text, predmet, gmail_id: odeslano.id, thread_id: odeslano.threadId, od_adresa: z.email });
    } else {
      await pridejZpravu(env, { zak_id: z.id, typ: 'navrh', kdo: 'asistent', text: o.text, predmet, thread_id, od_adresa: z.email, nove: 1 });
    }
    await sysZprava(env, z.id, 'asistent', pozn);
    if (o.predat || o.zajem === 'vazny') {
      await env.DB.prepare('INSERT INTO s_pripominky (vzniklo, komu, kdy, text, zak_id, dod_id) VALUES (?, ?, ?, ?, ?, NULL)')
        .bind(ted(), 'dan', ted(), (o.predat ? 'Ozvat se, asistent to předává: ' : 'Ozvat se, vážný zájem: ') + o.shrnuti, z.id).run();
    }
    return { rezim, cekajici: fronta.length - 1, zakaznik: z.id, odeslano: posilat, zajem: o.zajem, predat: o.predat };
  } finally {
    await ulozNastaveni(env, 'odpovedi_bezi', '0');
  }
}

export async function navrhni(env, zakId, kdo, pokyn) {
  const z = await env.DB.prepare('SELECT * FROM s_zakaznici WHERE id = ?').bind(Number(zakId)).first();
  if (!z) throw new Error('Tenhle zákazník v Šanonu není.');
  if (!/.+@.+\..+/.test(z.email || '')) throw new Error(`${z.jmeno} nemá v Šanonu e-mail, není kam psát.`);
  const { results: vlakno } = await env.DB.prepare(
    "SELECT id, kdy, zak_id, typ, kdo, text, predmet, thread_id FROM s_zpravy WHERE zak_id = ? AND typ IN ('web', 'mail', 'hovor', 'pozn') ORDER BY kdy, id"
  ).bind(z.id).all();
  const dosle = vlakno.filter(prichozi);
  if (!dosle.length && !pokyn) throw new Error(`${z.jmeno} nám zatím nic nenapsal. Napiš mi, co mu mám poslat.`);
  const o = await napis(env, z, vlakno, pokyn);
  if (!o.odpovedet) return { id: z.id, jmeno: z.jmeno, odpovedet: false, shrnuti: o.shrnuti };
  const posledni = dosle[dosle.length - 1] || { typ: 'web' };
  const predmet = predmetPro(z, posledni);
  const sVlaknem = vlakno.filter(m => m.typ === 'mail' && m.thread_id).pop();
  await env.DB.prepare("DELETE FROM s_zpravy WHERE zak_id = ? AND typ = 'navrh'").bind(z.id).run();
  await pridejZpravu(env, { zak_id: z.id, typ: 'navrh', kdo: 'asistent', text: o.text, predmet, thread_id: sVlaknem ? sVlaknem.thread_id : null, od_adresa: z.email, nove: 1 });
  await sysZprava(env, z.id, kdo, 'si nechal od asistenta připravit návrh odpovědi');
  return { id: z.id, jmeno: z.jmeno, odpovedet: true, text: o.text, predmet, predat: o.predat, jmenoVTextu: o.jmeno };
}

async function krokSync(env) {
  const poptavek = await importPoptavek(env);
  if (!env.GOOGLE_REFRESH_TOKEN) return { poptavek, google: false };
  const zamek = await nastaveni(env, 'gmail_sync_bezi');
  if (zamek && Date.now() - Number(zamek) < 40000) return { poptavek, bezi: true };
  await ulozNastaveni(env, 'gmail_sync_bezi', String(Date.now()));
  try {
    return { poptavek, sync: await synchronizuj(env) };
  } finally {
    await ulozNastaveni(env, 'gmail_sync_bezi', '0');
  }
}

export async function onRequestPost({ request, env }) {
  if (!env.DB) return json(500, { error: 'Chybí databáze.' });
  const klic = request.headers.get('x-sanon-cron') || '';
  const cron = !!env.SANON_CRON_KLIC && safeEqual(klic, env.SANON_CRON_KLIC);
  if (!cron && !(await kdoJe(env, request))) return json(401, { error: 'Nepřihlášen.' });
  if (cron && ((await nastaveni(env, 'odpovedi_rezim')) || 'vypnuto') === 'vypnuto') return json(200, { rezim: 'vypnuto' });
  const krok = new URL(request.url).searchParams.get('krok') || 'odpovedet';
  try {
    return json(200, krok === 'sync' ? await krokSync(env) : await odpovez(env));
  } catch (e) {
    console.error('odpovedi:', e && e.stack || e);
    return json(500, { error: String(e && e.message || e) });
  }
}

export const onRequestGet = chranene(async ({ env }) => json(200, {
  rezim: (await nastaveni(env, 'odpovedi_rezim')) || 'vypnuto',
  od: await nastaveni(env, 'odpovedi_od')
}));

export const onRequestPatch = chranene(async ({ request, env, kdo }) => {
  const { rezim } = await telo(request);
  if (!REZIMY.includes(rezim)) return json(400, { error: 'Neznámý režim.' });
  const pred = (await nastaveni(env, 'odpovedi_rezim')) || 'vypnuto';
  if (pred === 'vypnuto' && rezim !== 'vypnuto') await ulozNastaveni(env, 'odpovedi_od', ted());
  await ulozNastaveni(env, 'odpovedi_rezim', rezim);
  await ulozNastaveni(env, 'odpovedi_zmenil', kdo + ' ' + ted());
  return json(200, { rezim });
});

export const onRequestPut = chranene(async ({ request, env, kdo }) => {
  const { id, akce, text } = await telo(request);
  const n = await env.DB.prepare("SELECT * FROM s_zpravy WHERE id = ? AND typ = 'navrh'").bind(Number(id)).first();
  if (!n) return json(404, { error: 'Návrh už neexistuje.' });
  if (akce === 'zahodit') {
    await env.DB.prepare('DELETE FROM s_zpravy WHERE id = ?').bind(n.id).run();
    await sysZprava(env, n.zak_id, kdo, 'zahodil návrh odpovědi od asistenta');
    return json(200, { zahozeno: true });
  }
  if (akce !== 'odeslat') return json(400, { error: 'Neznámá akce.' });
  const z = await env.DB.prepare('SELECT * FROM s_zakaznici WHERE id = ?').bind(n.zak_id).first();
  if (!z || !z.email) return json(400, { error: 'Zákazník nemá e-mail.' });
  const hotovy = ucesej(text || n.text);
  if (!hotovy) return json(400, { error: 'Prázdná zpráva.' });
  const odeslano = await odesli(env, z, n.predmet || 'Flexi House', hotovy, n.thread_id);
  await env.DB.prepare("UPDATE s_zpravy SET typ = 'mail', text = ?, kdy = ?, gmail_id = ?, thread_id = ?, nove = 0 WHERE id = ?")
    .bind(hotovy, ted(), odeslano.id, odeslano.threadId, n.id).run();
  await sysZprava(env, n.zak_id, kdo, 'odeslal návrh odpovědi od asistenta');
  return json(200, { gmail_id: odeslano.id });
});
