// Browser check for the language selector and Google Translate.
//
// Checks, in headless Chromium: the selector sits inside the header at six widths (and after
// scrolling), choosing a language translates the page and the next page, code is left alone,
// "EN" switches back, a phone with a long language name still fits, and a browser where
// Retype's scripts fail (eval blocked) still gets a selector.
//
// Run against a build served by wiki-serve.js (BASE) with the live site as the width baseline:
//   docker run --rm --network host -v "$PWD/audit/browser-checks":/work -w /work \
//     -e BASE=http://localhost:5175 mcr.microsoft.com/playwright:v1.49.1-noble \
//     bash -c "npm i --silent playwright@1.49.1 && node translate.js"
// BASE must be https or localhost (the site's scripts need a secure context).
const { chromium } = require('playwright');
const BASE = process.env.BASE || 'http://localhost:5175';
const baseline = {};
const fails = [];
const check = (name, ok, detail) => { console.log((ok ? 'PASS ' : 'FAIL ') + name + (detail ? '  ' + detail : '')); if (!ok) fails.push(name); };
const measure = page => page.evaluate(() => {
  const hdr = document.getElementById('retype-header'), gt = document.getElementById('gt-wrap'), sel = document.getElementById('gt-lang');
  const hb = hdr.getBoundingClientRect(), gb = sel.getBoundingClientRect();
  const hit = (a, b) => a.width && a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom;
  const overlaps = [...hdr.querySelectorAll('a,button,input')].filter(e => !gt.contains(e) && hit(e.getBoundingClientRect(), gb)).map(e => (e.id || e.tagName) + ':' + (e.innerText || '').trim().slice(0, 15));
  return { inHeader: !!gt.closest('#retype-header'), fixed: getComputedStyle(gt).position, hdr: [Math.round(hb.top), Math.round(hb.height)], sel: [Math.round(gb.left), Math.round(gb.top), Math.round(gb.width), Math.round(gb.height)], centreOff: Math.round((gb.top + gb.height / 2) - (hb.top + hb.height / 2)), inside: gb.top >= hb.top && gb.bottom <= hb.bottom && gb.left >= 0 && gb.right <= window.innerWidth, overlaps, vue: !document.querySelector('[v-cloak]'), count: document.querySelectorAll('#gt-lang').length, fixedFallback: !!document.querySelector('#gt-wrap.gt-fixed'), hdrOverflow: hdr.scrollWidth > window.innerWidth, docW: document.documentElement.scrollWidth, winW: window.innerWidth };
});
(async () => {
  const browser = await chromium.launch();
  // A. layout
  for (const [w, h] of [[1920, 900], [1440, 900], [1100, 800], [820, 900], [390, 800], [340, 700]]) {
    const ctx = await browser.newContext({ viewport: { width: w, height: h } });
    const page = await ctx.newPage();
    await page.goto(BASE + '/getting-started/installation/', { waitUntil: 'networkidle' });
    await page.waitForTimeout(1500);
    const lp = await ctx.newPage(); await lp.goto((process.env.LIVE || 'https://wiki.autobb.app') + '/getting-started/installation/', { waitUntil: 'networkidle' }); const liveW = await lp.evaluate(() => document.documentElement.scrollWidth); await lp.close();
    let m = await measure(page);
    check(`layout ${w}: one selector, in header, centred, no overlap, page no wider than live (${liveW})`, m.count === 1 && !m.fixedFallback && m.inHeader && m.fixed !== 'fixed' && m.inside && Math.abs(m.centreOff) <= 2 && m.overlaps.length === 0 && !m.hdrOverflow && m.docW <= liveW, JSON.stringify(m));
    await page.screenshot({ path: `/work/new_top_${w}.png`, clip: { x: 0, y: 0, width: w, height: 100 } });
    await page.evaluate(() => window.scrollTo(0, 1200)); await page.waitForTimeout(300);
    m = await measure(page);
    check(`layout ${w} scrolled: still in header`, m.inside && m.hdr[0] === 0 && m.overlaps.length === 0, JSON.stringify({ hdr: m.hdr, sel: m.sel }));
    await ctx.close();
  }
  // B. translate through the selector
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  const page = await ctx.newPage();
  const errs = []; page.on('console', m => { if (m.type() === 'error') errs.push(m.text().slice(0, 200)); });
  await page.goto(BASE + '/getting-started/installation/', { waitUntil: 'networkidle' });
  const before = await page.evaluate(() => ({ h1: document.querySelector('h1').innerText, code: [...document.querySelectorAll('pre')].slice(0, 6).map(e => e.innerText), inline: [...document.querySelectorAll('p code, li code, td code')].slice(0, 25).map(e => e.innerText) }));
  await Promise.all([page.waitForNavigation({ timeout: 30000 }), page.selectOption('#gt-lang', 'es')]);
  await page.waitForLoadState('networkidle'); await page.waitForTimeout(7000);
  const after = await page.evaluate(() => ({ h1: document.querySelector('h1').innerText, cls: document.documentElement.className, sel: document.getElementById('gt-lang').value, code: [...document.querySelectorAll('pre')].slice(0, 6).map(e => e.innerText), inline: [...document.querySelectorAll('p code, li code, td code')].slice(0, 25).map(e => e.innerText) }));
  check('select Spanish: page translated', /translated/.test(after.cls) && after.h1 !== before.h1, `"${before.h1.replace(/\n/g, ' ')}" -> "${after.h1.replace(/\n/g, ' ')}"`);
  check('selector shows the chosen language after reload', after.sel === 'es', after.sel);
  const codeSame = JSON.stringify(before.code) === JSON.stringify(after.code), inlineSame = JSON.stringify(before.inline) === JSON.stringify(after.inline);
  check('code blocks left untranslated', codeSame, codeSame ? '' : JSON.stringify(after.code.filter((c, i) => c !== before.code[i]).slice(0, 2)).slice(0, 400));
  check('inline code left untranslated', inlineSame, inlineSame ? '' : JSON.stringify(after.inline.map((c, i) => [before.inline[i], c]).filter(x => x[0] !== x[1]).slice(0, 5)));
  let m = await measure(page);
  check('layout while translated', m.inside && Math.abs(m.centreOff) <= 2 && m.overlaps.length === 0, JSON.stringify(m));
  await page.screenshot({ path: '/work/new_translated.png' });
  await page.goto(BASE + '/faq/general/', { waitUntil: 'networkidle' }); await page.waitForTimeout(6000);
  const next = await page.evaluate(() => ({ cls: document.documentElement.className, sel: document.getElementById('gt-lang').value, h1: document.querySelector('h1').innerText }));
  check('next page stays translated', /translated/.test(next.cls) && next.sel === 'es', JSON.stringify(next));
  await Promise.all([page.waitForNavigation({ timeout: 30000 }), page.selectOption('#gt-lang', '')]);
  await page.waitForLoadState('networkidle'); await page.waitForTimeout(3000);
  const back = await page.evaluate(() => ({ cls: document.documentElement.className, sel: document.getElementById('gt-lang').value, h1: document.querySelector('h1').innerText, cookie: document.cookie }));
  check('back to EN: English again, cookie cleared', !/translated/.test(back.cls) && back.sel === '' && !/googtrans/.test(back.cookie), JSON.stringify(back));
  console.log('console errors during B:', JSON.stringify([...new Set(errs)], null, 1));
  await ctx.close();
  // C. phone with a long language name
  const c2 = await browser.newContext({ viewport: { width: 390, height: 800 } });
  await c2.addCookies([{ name: 'googtrans', value: '/en/pt', url: BASE }]);
  const p2 = await c2.newPage();
  await p2.goto(BASE + '/', { waitUntil: 'networkidle' }); await p2.waitForTimeout(6000);
  m = await measure(p2);
  const st = await p2.evaluate(() => ({ cls: document.documentElement.className, sel: document.getElementById('gt-lang').value }));
  check('phone, Portuguese selected: fits, no overlap, translated', m.count === 1 && m.inside && m.overlaps.length === 0 && !m.hdrOverflow && m.docW <= m.winW && /translated/.test(st.cls) && st.sel === 'pt', JSON.stringify({ m, st }));
  await p2.screenshot({ path: '/work/new_phone_pt.png', clip: { x: 0, y: 0, width: 390, height: 100 } });
  await c2.close();
  // D. browser where Retype's scripts fail (eval blocked): header is removed, selector must still be there
  for (const w of [390, 1440]) {
    const c3 = await browser.newContext({ viewport: { width: w, height: 800 } });
    await c3.addCookies([{ name: 'googtrans', value: '/en/de', url: BASE }]);
    const p3 = await c3.newPage();
    await p3.route('**/*', async route => { const rq = route.request(); if (rq.resourceType() !== 'document' || !rq.url().startsWith(BASE)) return route.continue(); const r = await route.fetch(); const hd = { ...r.headers() }; hd['content-security-policy'] = (hd['content-security-policy'] || '').replace(" 'unsafe-eval'", ''); await route.fulfill({ response: r, headers: hd }); });
    await p3.goto(BASE + '/', { waitUntil: 'networkidle' }); await p3.waitForTimeout(4000);
    const d = await p3.evaluate(() => { const all = document.querySelectorAll('#gt-lang'); const s = all[0]; const b = s && s.getBoundingClientRect(); return { header: !!document.getElementById('retype-header'), count: all.length, value: s && s.value, box: b && [Math.round(b.left), Math.round(b.top), Math.round(b.width), Math.round(b.height)], visible: !!b && b.width > 0 && b.right <= window.innerWidth && b.top >= 0, pos: s && getComputedStyle(s.parentNode).position }; });
    check(`eval blocked ${w}: one visible fixed selector showing the chosen language`, d.count === 1 && d.visible && d.pos === 'fixed' && d.value === 'de', JSON.stringify(d));
    await p3.screenshot({ path: `/work/new_noeval_${w}.png`, clip: { x: 0, y: 0, width: w, height: 100 } });
    await c3.close();
  }
  await browser.close();
  console.log(fails.length ? `\n${fails.length} FAILED: ${fails.join(' | ')}` : '\nALL PASSED');
})().catch(e => { console.log('SCRIPT ERROR', e.message); process.exit(1); });
