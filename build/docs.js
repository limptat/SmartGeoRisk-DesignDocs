{
  const root = document.documentElement;
  const KEY = 'sgr.colorMode';
  const THEME_COLOR = { dark: '#020A1C', light: '#EAF2F5' };
  const TICK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg>';
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => Array.from(el.querySelectorAll(s));

  /* ── Colour mode (same attribute and storage key as the SmartGeoRisk app) ── */
  const mode = () => (root.dataset.colorMode === 'light' ? 'light' : 'dark');
  function syncMode() {
    const m = mode();
    $$('[data-set-mode]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.setMode === m)));
    const meta = $('meta[name="theme-color"]');
    if (meta) meta.content = THEME_COLOR[m];
  }
  function setMode(m) {
    if (m === mode()) return;
    root.classList.add('mode-switching');
    root.dataset.colorMode = m;
    try { localStorage.setItem(KEY, m); } catch (e) {}
    syncMode();
    requestAnimationFrame(() => requestAnimationFrame(() => root.classList.remove('mode-switching')));
  }
  window.addEventListener('storage', (e) => {
    if (e.key === KEY && e.newValue) { root.dataset.colorMode = e.newValue === 'light' ? 'light' : 'dark'; syncMode(); }
  });

  /* ── Copy ── */
  const outlet = $('.toast-outlet');
  function toast(text) {
    const t = document.createElement('div');
    t.className = 'toast toast-success';
    t.innerHTML = TICK + '<span></span>';
    t.querySelector('span').textContent = text;
    outlet.append(t);
    requestAnimationFrame(() => requestAnimationFrame(() => t.classList.add('is-in')));
    setTimeout(() => { t.classList.remove('is-in'); setTimeout(() => t.remove(), 320); }, 1800);
  }
  function fallbackCopy(text) {
    const a = document.createElement('textarea');
    a.value = text; a.setAttribute('readonly', ''); a.style.position = 'fixed'; a.style.opacity = '0';
    document.body.append(a); a.select();
    let ok = false;
    try { ok = document.execCommand('copy'); } catch (e) {}
    a.remove();
    return ok;
  }
  function copy(text, button, what) {
    const done = () => {
      if (button.dataset.tip) {
        const tip = button.dataset.tipDefault || button.dataset.tip;
        button.dataset.tipDefault = tip; button.dataset.tip = 'Copied';
        clearTimeout(button._t);
        button._t = setTimeout(() => { button.dataset.tip = tip; }, 1600);
      }
      toast(what || ('Copied ' + (text.length > 48 ? text.slice(0, 46) + '…' : text)));
    };
    const fail = () => { if (fallbackCopy(text)) done(); else toast('Copy is blocked here: select the text and copy it'); };
    try {
      if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(text).then(done, fail);
      else fail();
    } catch (e) { fail(); }
  }

  /* ── Downloads: links carry a plain download attribute, which any web host serves as a download.
        The Claude artifact viewer doesn't allow plain downloads, so there the file goes through its downloads capability. ── */
  const viewer = () => !!(window.claude && typeof window.claude.use === 'function');
  async function fileBlob(href) {
    const res = await fetch(href);
    if (!res.ok) throw { code: 'fetch' };
    return res.blob();
  }

  /* The kit: the zip itself where it's served. Where it isn't (the artifact viewer can't hold a .zip),
     build the same zip here from the files it holds, listed in #kit-data. Stored, not compressed. */
  async function kitBlob(href) {
    try {
      const res = await fetch(href);
      if (res.ok) {
        const blob = await res.blob();
        const head = new Uint8Array(await blob.slice(0, 2).arrayBuffer());
        if (head[0] === 0x50 && head[1] === 0x4b) return blob;   // "PK": a real zip, not a fallback page
      }
    } catch (e) {}
    const kit = JSON.parse($('#kit-data').textContent);
    const enc = new TextEncoder();
    const entries = Object.entries(kit.texts).map(([name, text]) => ({ name: kit.root + name, data: enc.encode(text) }));
    for (const f of kit.files) {
      const res = await fetch(f);
      if (!res.ok) throw { code: 'fetch' };
      entries.push({ name: kit.root + f, data: new Uint8Array(await res.arrayBuffer()) });
    }
    return zipStore(entries);
  }
  const CRC = (() => { const t = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
  const crc32 = (b) => { let c = 0xffffffff; for (let i = 0; i < b.length; i++) c = CRC[(c ^ b[i]) & 0xff] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; };
  function zipStore(entries) {
    const enc = new TextEncoder(), parts = [], central = [];
    const DATE = ((2026 - 1980) << 9) | (1 << 5) | 1;   // 1 Jan 2026, the same fixed date as the built zip
    let offset = 0;
    for (const e of entries) {
      const name = enc.encode(e.name), crc = crc32(e.data), size = e.data.length;
      const l = new DataView(new ArrayBuffer(30));
      l.setUint32(0, 0x04034b50, true); l.setUint16(4, 20, true); l.setUint16(6, 0x0800, true); l.setUint16(12, DATE, true);
      l.setUint32(14, crc, true); l.setUint32(18, size, true); l.setUint32(22, size, true); l.setUint16(26, name.length, true);
      parts.push(l, name, e.data);
      const c = new DataView(new ArrayBuffer(46));
      c.setUint32(0, 0x02014b50, true); c.setUint16(4, 20, true); c.setUint16(6, 20, true); c.setUint16(8, 0x0800, true); c.setUint16(14, DATE, true);
      c.setUint32(16, crc, true); c.setUint32(20, size, true); c.setUint32(24, size, true); c.setUint16(28, name.length, true); c.setUint32(42, offset, true);
      central.push(c, name);
      offset += 30 + name.length + size;
    }
    const cdSize = central.reduce((n, p) => n + p.byteLength, 0);
    const end = new DataView(new ArrayBuffer(22));
    end.setUint32(0, 0x06054b50, true); end.setUint16(8, entries.length, true); end.setUint16(10, entries.length, true);
    end.setUint32(12, cdSize, true); end.setUint32(16, offset, true);
    return new Blob([...parts, ...central, end], { type: 'application/zip' });
  }
  let saver = null;
  const getSaver = () => (saver = saver || Promise.resolve(window.claude.use('downloads')).catch(() => null));
  const hideDownloads = () => $$('a[data-download]').forEach((a) => { a.style.display = 'none'; });
  if (viewer()) getSaver().then((d) => { if (!d) hideDownloads(); });
  document.addEventListener('click', async (e) => {
    const a = e.target.closest('a[data-download]');
    if (!a || !viewer()) return;
    e.preventDefault();
    const name = a.getAttribute('download');
    try {
      const d = await getSaver();
      if (!d) { hideDownloads(); toast('Downloads aren’t available here: use Open instead'); return; }
      const data = a.hasAttribute('data-kit') ? await kitBlob(a.href) : await fileBlob(a.href);
      await d.save({ filename: name, data });
      toast('Saved ' + name);
    } catch (err) {
      const code = err && err.code;
      if (code === 'declined') return;
      if (code === 'rate_limited') { toast('A download is already waiting for you to confirm'); return; }
      if (code === 'host_unavailable') { toast('Open these docs in a browser to download files'); return; }
      if (code === 'fetch' || code === 'bad_request' || code === 'transform_error') { toast('Couldn’t download ' + name); return; }
      hideDownloads(); toast('Downloads aren’t available here: use Open instead');
    }
  });

  /* ── Build with Claude: once the site is online, show its own llms.txt address ── */
  if (!viewer() && /^https?:$/.test(location.protocol)) {
    const llms = new URL('llms.txt', location.href).href;
    $$('[data-llms-url]').forEach((el) => { el.textContent = llms; });
  }

  /* ── Pages: one per hash ── */
  const pages = $$('[data-page]');
  const navLinks = $$('.sidebar a[data-nav]');
  const main = $('#main');
  let current = null, tocObserver = null;

  function setupToc(page) {
    if (tocObserver) tocObserver.disconnect();
    const links = $$('.toc a', page);
    const byId = Object.fromEntries(links.map((a) => [a.dataset.toc, a]));
    links.forEach((a, i) => (i === 0 ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current')));
    if (!('IntersectionObserver' in window)) return;
    tocObserver = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        if (!en.isIntersecting || !byId[en.target.id]) return;
        links.forEach((a) => a.removeAttribute('aria-current'));
        byId[en.target.id].setAttribute('aria-current', 'true');
      });
    }, { rootMargin: '-80px 0px -70% 0px' });
    $$('.doc-sec h2', page).forEach((h) => tocObserver.observe(h));
  }

  function show(id, fromNav) {
    let target = id ? document.getElementById(id) : null;
    let page = target ? (target.matches('[data-page]') ? target : target.closest('[data-page]')) : null;
    if (!page) { page = pages[0]; target = page; }
    const changed = page !== current;
    if (changed) {
      pages.forEach((p) => { p.hidden = p !== page; });
      current = page;
      navLinks.forEach((a) => (a.dataset.nav === page.id ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current')));
      $('[data-crumb-group]').textContent = page.dataset.group;
      $('[data-crumb-page]').textContent = page.dataset.title;
      document.title = page.dataset.title + ' · SmartGeoRisk Design Docs';
      setupToc(page);
      const sideLink = navLinks.find((a) => a.dataset.nav === page.id);
      if (sideLink) sideLink.scrollIntoView({ block: 'nearest' });
    }
    if (target === page) {
      window.scrollTo(0, 0);
      if (changed && fromNav) { const h1 = $('h1', page); h1.setAttribute('tabindex', '-1'); h1.focus({ preventScroll: true }); }
    } else {
      target.scrollIntoView();
    }
    closeNav();
  }
  window.addEventListener('hashchange', () => show(location.hash.slice(1), true));

  /* ── Mobile navigation drawer ── */
  const sidebar = $('#sidebar'), scrim = $('.scrim'), menuBtn = $('.menu-btn');
  function openNav() { sidebar.classList.add('is-open'); scrim.hidden = false; menuBtn.setAttribute('aria-expanded', 'true'); const a = $('a[aria-current="page"]', sidebar) || $('a', sidebar); a.focus(); }
  function closeNav() { if (!sidebar.classList.contains('is-open')) return; sidebar.classList.remove('is-open'); scrim.hidden = true; menuBtn.setAttribute('aria-expanded', 'false'); }

  /* ── Search ── */
  const DATA = JSON.parse($('#search-data').textContent);
  const layer = $('[data-search]'), input = $('[data-search-input]'), list = $('[data-search-results]'), empty = $('[data-search-empty]');
  let results = [], active = 0, lastFocus = null;
  function esc(s) { return String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])); }
  function search(q) {
    q = q.trim().toLowerCase();
    if (!q) return DATA.filter((d) => d.h && document.getElementById(d.h) && document.getElementById(d.h).matches('[data-page]')).slice(0, 40);
    const words = q.split(/\s+/);
    return DATA.map((d) => {
      const t = d.t.toLowerCase(), s = (d.s + ' ' + d.k).toLowerCase();
      if (!words.every((w) => t.includes(w) || s.includes(w))) return null;
      const score = (t === q ? 8 : 0) + (t.startsWith(q) ? 4 : 0) + (t.includes(q) ? 2 : 0) + (t.replace(/^--color-|^--/, '').startsWith(q) ? 3 : 0);
      return { d, score };
    }).filter(Boolean).sort((a, b) => b.score - a.score).slice(0, 30).map((x) => x.d);
  }
  function render() {
    results = search(input.value);
    active = 0;
    list.innerHTML = results.map((d, i) => `<li role="option" id="sr-${i}" aria-selected="${i === 0}" data-i="${i}"><span class="sr-t">${esc(d.t)}</span><span class="sr-s">${esc(d.s)}</span></li>`).join('');
    empty.hidden = results.length > 0;
    input.setAttribute('aria-activedescendant', results.length ? 'sr-0' : '');
  }
  function move(step) {
    if (!results.length) return;
    active = (active + step + results.length) % results.length;
    $$('li', list).forEach((li, i) => li.setAttribute('aria-selected', String(i === active)));
    const li = $(`#sr-${active}`); li.scrollIntoView({ block: 'nearest' });
    input.setAttribute('aria-activedescendant', li.id);
  }
  function go(i) {
    const d = results[i]; if (!d) return;
    closeSearch(false);
    if (location.hash.slice(1) === d.h) show(d.h, true); else location.hash = d.h;
  }
  function openSearch() { lastFocus = document.activeElement; layer.hidden = false; input.value = ''; render(); input.focus(); }
  function closeSearch(restore = true) { if (layer.hidden) return; layer.hidden = true; if (restore && lastFocus) lastFocus.focus(); }
  input.addEventListener('input', render);
  input.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowDown') { e.preventDefault(); move(1); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); move(-1); }
    else if (e.key === 'Enter') { e.preventDefault(); go(active); }
  });
  list.addEventListener('click', (e) => { const li = e.target.closest('li'); if (li) go(+li.dataset.i); });
  layer.addEventListener('mousedown', (e) => { if (e.target === layer) closeSearch(); });

  document.addEventListener('keydown', (e) => {
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); layer.hidden ? openSearch() : closeSearch(); return; }
    if (e.key === '/' && layer.hidden && !e.target.closest('input, textarea, [contenteditable]')) { e.preventDefault(); openSearch(); return; }
    if (e.key === 'Escape') { if (!layer.hidden) closeSearch(); else if (sidebar.classList.contains('is-open')) { closeNav(); menuBtn.focus(); } }
  });
  const isMac = /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent);
  if (!isMac) $$('.search-btn .kbd').forEach((k) => { k.textContent = 'Ctrl K'; });

  /* ── Clicks ── */
  document.addEventListener('click', (e) => {
    const t = e.target;
    const b = t.closest('[data-set-mode]');
    if (b) { setMode(b.dataset.setMode); return; }
    if (t.closest('[data-open-search]')) { openSearch(); return; }
    if (t.closest('.menu-btn')) { openNav(); return; }
    if (t.closest('[data-close-nav]')) { closeNav(); menuBtn.focus(); return; }
    const c = t.closest('[data-copy]');
    if (c) { copy(c.dataset.copy, c); return; }
    const cc = t.closest('.cw-copy');
    if (cc) {
      const win = cc.closest('.code-window');
      const pane = $$('.cw-pane', win).find((p) => !p.hidden);
      const version = $$('.cw-variant', pane).find((v) => !v.hidden);
      copy((version || pane).textContent, cc, 'Code copied');
      return;
    }
    const ct = t.closest('.cw-tabs [role="tab"]');
    if (ct) { selectCodeTab(ct); return; }
    /* Make the component previews respond like the real thing */
    if (!t.closest('.ex-preview')) return;
    const link = t.closest('a[href="#"]');
    if (link) {
      e.preventDefault();
      if (link.classList.contains('nav-link')) $$('.nav-link', link.parentElement).forEach((o) => (o === link ? o.setAttribute('aria-current', 'page') : o.removeAttribute('aria-current')));
      return;
    }
    const sw = t.closest('[role="switch"]');
    if (sw) { sw.setAttribute('aria-checked', String(sw.getAttribute('aria-checked') !== 'true')); return; }
    const tab = t.closest('[role="tab"]');
    if (tab) { $$('[role="tab"]', tab.closest('[role="tablist"]')).forEach((o) => o.setAttribute('aria-selected', String(o === tab))); return; }
    const chip = t.closest('.user-chip');
    if (chip) {
      const open = chip.getAttribute('aria-expanded') !== 'true';
      chip.setAttribute('aria-expanded', String(open));
      const menu = document.getElementById(chip.getAttribute('aria-controls') || '');
      if (menu && menu.closest('.ex-preview')) menu.hidden = !open;   // the Profile dropdown example opens and closes its menu
      return;
    }
    const pressed = t.closest('[aria-pressed]');
    if (pressed) pressed.setAttribute('aria-pressed', String(pressed.getAttribute('aria-pressed') !== 'true'));
  });
  $$('.ex-preview form').forEach((f) => f.addEventListener('submit', (e) => e.preventDefault()));

  /* ── Code window tabs ── */
  function selectCodeTab(tab) {
    const list = tab.closest('[role="tablist"]'), win = tab.closest('.code-window');
    $$('[role="tab"]', list).forEach((o) => {
      const on = o === tab;
      o.setAttribute('aria-selected', String(on)); o.tabIndex = on ? 0 : -1;
      const pane = document.getElementById(o.getAttribute('aria-controls'));
      if (pane) pane.hidden = !on;
    });
    const picker = $('[data-fw-select]', win);
    if (picker) picker.hidden = document.getElementById(picker.dataset.pane).hidden;   // the menu only applies to the markup tab
    return win;
  }
  document.addEventListener('keydown', (e) => {
    const tab = e.target.closest && e.target.closest('.cw-tabs [role="tab"]');
    if (!tab || (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft')) return;
    const tabs = $$('[role="tab"]', tab.parentElement);
    const next = tabs[(tabs.indexOf(tab) + (e.key === 'ArrowRight' ? 1 : -1) + tabs.length) % tabs.length];
    selectCodeTab(next); next.focus(); e.preventDefault();
  });

  /* ── Framework picker: one choice for every code example, remembered ── */
  const FW_KEY = 'sgr.docs.framework';
  function setFramework(fw, save) {
    if (!$(`.cw-variant[data-fw="${fw}"]`)) fw = 'html';
    $$('[data-fw-select]').forEach((s) => { s.value = fw; });
    $$('.cw-variant').forEach((v) => { v.hidden = v.dataset.fw !== fw; });
    if (save) { try { localStorage.setItem(FW_KEY, fw); } catch (e) {} }
  }
  document.addEventListener('change', (e) => {
    const s = e.target.closest && e.target.closest('[data-fw-select]');
    if (s) { setFramework(s.value, true); toast('Showing code for ' + s.options[s.selectedIndex].text); }
  });
  let savedFw = null;
  try { savedFw = localStorage.getItem(FW_KEY); } catch (e) {}
  setFramework(savedFw || 'html', false);

  /* ── The cover's moving lights: the login page's glints. One by one, every 1.5 to 2.8 s, a short light runs in
     along a profile picked at random and stops at a visible spot. There it draws into a glowing dot that blinks
     three times, then stretches back into a line and runs on and out. ── */
  (function coverLights() {
    const svg = $('.hero-relief .cover-relief');
    const first = svg && $('.glint', svg);
    if (!first || !first.animate || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const at = (xs, vs, x) => {
      let i = 1;
      while (i < xs.length - 1 && xs[i] < x) i++;
      const t = Math.min(1, Math.max(0, (x - xs[i - 1]) / (xs[i] - xs[i - 1])));
      return vs[i - 1] + (vs[i] - vs[i - 1]) * t;
    };
    const lines = $$('.profile', svg).map((el) => {
      const n = el.getAttribute('d').slice(1).trim().split(/\s+/).map(Number);
      const x = [], y = [], len = [0];
      for (let i = 0; i < n.length; i += 2) { x.push(n[i]); y.push(n[i + 1]); }
      for (let i = 1; i < x.length; i++) len.push(len[i - 1] + Math.hypot(x[i] - x[i - 1], y[i] - y[i - 1]));
      return { el, x, y, len, mid: at(x, y, 500), busy: false };
    });
    const seen = (l, x) => {
      const y = at(l.x, l.y, x);
      for (let k = lines.indexOf(l) + 1; k < lines.length; k++) if (at(lines[k].x, lines[k].y, x) < y - 1) return false;
      return true;
    };
    const lights = [first];
    function launch() {
      let light = lights.find((g) => !g.running);
      if (!light && lights.length < 10) { light = first.cloneNode(); lights.push(light); }
      if (!light || !run(light)) return setTimeout(launch, 1000);
      setTimeout(launch, 1540 + Math.random() * 1260);
    }
    function run(light) {
      const r = svg.getBoundingClientRect(), m = svg.getScreenCTM();
      if (!r.width || !r.height || !m || document.hidden || svg.closest('[data-page]')?.hidden) return false;
      const inv = m.inverse(), p0 = new DOMPoint(r.left, r.top).matrixTransform(inv), p1 = new DOMPoint(r.right, r.bottom).matrixTransform(inv);
      const x0 = p0.x, x1 = p1.x, y0 = p0.y, h = p1.y - p0.y, s = r.width / (x1 - x0);
      const pool = lines.filter((l) => !l.busy && l.mid > y0 + h * 0.04 && l.mid < y0 + h * 0.75);
      if (!pool.length) return false;
      const lo = Math.min(...pool.map((p) => p.mid)), hi = Math.max(...pool.map((p) => p.mid)), want = lo + Math.random() * (hi - lo);
      const l = pool.reduce((best, p) => (Math.abs(p.mid - want) < Math.abs(best.mid - want) ? p : best));
      l.busy = true; light.running = true;
      const total = l.len[l.len.length - 1], dash = 80;
      let from = at(l.x, l.len, x0) - dash, to = at(l.x, l.len, x1);
      if (Math.random() < 0.5) [from, to] = [to, from];
      let sx = null;
      for (let t = 0; t < 8 && sx === null; t++) { const x = x0 + (x1 - x0) * (0.3 + Math.random() * 0.6); if (seen(l, x)) sx = x; }
      if (sx === null) sx = x0 + (x1 - x0) * 0.6;
      const mid = at(l.x, l.len, sx), stop = mid - dash / 2;
      light.setAttribute('d', l.el.getAttribute('d'));
      l.el.after(light);
      light.style.strokeWidth = (2 / s).toFixed(2);
      if (!light.dot) { light.dot = document.createElementNS('http://www.w3.org/2000/svg', 'circle'); light.dot.setAttribute('class', 'glint-dot'); }
      const dot = light.dot;
      light.after(dot);
      dot.setAttribute('cx', sx.toFixed(1)); dot.setAttribute('cy', at(l.x, l.y, sx).toFixed(1)); dot.setAttribute('r', (4 / s).toFixed(2));
      const travel = 3500 + Math.random() * 1350, morph = 220, blink = 900;
      const d1 = travel * Math.abs(stop - from) / Math.abs(to - from), d2 = travel - d1, ms = travel + 2 * morph + blink;
      const a = d1 / ms, a2 = (d1 + morph) / ms, b2 = (d1 + morph + blink) / ms, b = (d1 + 2 * morph + blink) / ms, q = blink / ms / 6;
      const full = `${dash} ${total + dash}`, none = `0 ${total + dash}`;
      light.animate([
        { offset: 0, strokeDashoffset: -from, strokeDasharray: full, easing: 'cubic-bezier(0.3, 0, 0.35, 1)' },
        { offset: a, strokeDashoffset: -stop, strokeDasharray: full, easing: 'ease-in' },
        { offset: a2, strokeDashoffset: -mid, strokeDasharray: none },
        { offset: b2, strokeDashoffset: -mid, strokeDasharray: none, easing: 'ease-out' },
        { offset: b, strokeDashoffset: -stop, strokeDasharray: full, easing: 'cubic-bezier(0.6, 0, 0.75, 1)' },
        { offset: 1, strokeDashoffset: -to, strokeDasharray: full },
      ], { duration: ms });
      light.animate([
        { offset: 0, opacity: 0 }, { offset: Math.min(400, d1 / 2) / ms, opacity: 1 }, { offset: a, opacity: 1 },
        { offset: a2, opacity: 0 }, { offset: b2, opacity: 0 }, { offset: b, opacity: 1 },
        { offset: 1 - Math.min(400, d2 / 2) / ms, opacity: 1 }, { offset: 1, opacity: 0 },
      ], { duration: ms });
      dot.animate([
        { offset: 0, opacity: 0, transform: 'scale(0)' },
        { offset: a, opacity: 1, transform: 'scale(0)', easing: 'cubic-bezier(0.3, 1.4, 0.6, 1)' },
        { offset: a2, opacity: 1, transform: 'scale(1)' },
        { offset: a2 + q, opacity: 0.15 }, { offset: a2 + 2 * q, opacity: 1 }, { offset: a2 + 3 * q, opacity: 0.15 },
        { offset: a2 + 4 * q, opacity: 1 }, { offset: a2 + 5 * q, opacity: 0.15 },
        { offset: b2, opacity: 1, transform: 'scale(1)', easing: 'ease-in' },
        { offset: b, opacity: 1, transform: 'scale(0)' },
        { offset: 1, opacity: 0, transform: 'scale(0)' },
      ], { duration: ms }).onfinish = () => { l.busy = false; light.running = false; };
      return true;
    }
    setTimeout(launch, 1400);
  })();

  syncMode();
  show(location.hash.slice(1), false);
}
