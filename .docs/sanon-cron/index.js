const ADRESA = 'https://flexihouse.cz/api/sanon/odpovedi';

async function krok(env, nazev) {
  const r = await fetch(`${ADRESA}?krok=${nazev}`, { method: 'POST', headers: { 'x-sanon-cron': env.SANON_CRON_KLIC } });
  if (!r.ok) throw new Error(`${nazev}: ${r.status} ${(await r.text()).slice(0, 200)}`);
  return r.json();
}

export default {
  async scheduled(udalost, env) {
    for (let i = 0; i < 3; i++) {
      const s = await krok(env, 'sync');
      if (!s.sync || !s.sync.zbyva) break;
    }
    for (let i = 0; i < 3; i++) {
      const o = await krok(env, 'odpovedet');
      console.log('odpovedi', JSON.stringify(o));
      if (!o.cekajici) break;
    }
  }
};
