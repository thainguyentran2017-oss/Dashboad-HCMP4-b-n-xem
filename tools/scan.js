// node scan.js <file> [reset]  → visit every tab and every .seg button; flag bad cells
const {chromium} = require('playwright');
(async () => {
  const f = process.argv[2], reset = process.argv[3] === 'reset';
  const b = await chromium.launch(), p = await b.newPage({viewport: {width: 1500, height: 900}}), er = [];
  p.on('pageerror', e => er.push(e.message));
  await p.goto('file://' + require('path').resolve(f)); await p.waitForTimeout(5000);
  const tabs = await p.evaluate(() => [...document.querySelectorAll('[role=tab][id^=tab-]')].map(t => t.id.slice(4)));
  const out = [];
  let CT='';
  const grab = async (label) => {
    const r = await p.evaluate((T) => {
      const v = document.getElementById('view-'+T);
      const bad = [], big = [];
      v.querySelectorAll('td,th,.kpi,.num,.val,b,strong').forEach(td => {
        if (td.offsetParent === null) return;
        const t = (td.textContent || '').trim();
        if (/NaN|undefined|Infinity|\bnull\b|\[object|-Infinity/.test(t)) bad.push(t.slice(0, 60));
        const m = t.match(/^(-?[\d.,]+)\s*%$/);
        if (m) { const x = parseFloat(m[1].replace(/\./g, '').replace(',', '.')); if (Math.abs(x) > 500) big.push(t); }
      });
      const tbls = [...v.querySelectorAll('table')].filter(t => t.offsetParent !== null);
      const empty = tbls.filter(t => t.querySelectorAll('tbody tr').length === 0).map(t => (t.closest('section,.card,div') || {}).id || t.id || '?');
      return {bad: [...new Set(bad)].slice(0, 8), big: [...new Set(big)].slice(0, 8), tables: tbls.length, empty: empty.slice(0, 5)};
    }, CT);
    if (process.env.ALL || r.bad.length || r.big.length || r.empty.length) out.push(label + ' ' + JSON.stringify(r));
  };
  for (const t of tabs) {
    CT=t;
    await p.evaluate(t => { setTab(t); const v=document.getElementById('view-'+t); v.classList.remove('pickm'); v.querySelectorAll('section.panel').forEach(x=>{x.classList.add('picked'); try{ if (x._open) x._open(); else { const b2=x.querySelector('.colbtn'); if (x.classList.contains('collapsed')&&b2) b2.click(); } }catch(e){console.log('open',t,e.message)} }); }, t).catch(e => er.push(t + ': ' + e.message)); await p.waitForTimeout(2500);
    if (reset) { await p.evaluate(() => { const v = [...document.querySelectorAll('.view')].find(x => !x.hidden); const r = v && v.querySelector('.reset.gclr, button.reset'); }); }
    await grab(t);
    const n = await p.evaluate((T) => { const v = document.getElementById('view-'+T); return v ? v.querySelectorAll('.seg button').length : 0; }, t);
    for (let k = 0; k < n; k++) {
      const lab = await p.evaluate(([k,T]) => { const v = document.getElementById('view-'+T); const bt = v.querySelectorAll('.seg button')[k]; if (!bt || bt.offsetParent === null) return null; bt.click(); return (bt.closest('.seg').id || '') + ':' + bt.textContent.trim().slice(0, 20); }, [k,t]).catch(e => { er.push(t + ' btn ' + e.message); return null; });
      if (!lab) continue; await p.waitForTimeout(300); await grab(t + ' > ' + lab);
    }
  }
  console.log(out.join('\n')); console.log(er.length ? 'ERRORS:\n' + [...new Set(er)].join('\n') : 'no errors');
  await b.close();
})();
