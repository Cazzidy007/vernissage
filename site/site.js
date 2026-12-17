(() => {
  const $ = (s, r = document) => r.querySelector(s);

  // Zoom: opens at once with the picture already on the page, then swaps in the museum-quality scan.
  const c = $('.canvas');
  if (c) {
    const d = document.createElement('dialog');
    d.setAttribute('aria-label', 'Zoomed painting');
    d.innerHTML = '<div class="pan"><img alt=""></div><div class="bar"><button data-z>Zoom in</button><button data-x>Close</button></div>';
    document.body.append(d);
    const pan = $('.pan', d), img = $('img', d), zb = $('[data-z]', d);
    let on = false, moved = 0, drag = null;
    const set = (z, fx = .5, fy = .5) => {
      if (z) { const b = img.getBoundingClientRect(), k = Math.max(2.6, 1.6 * Math.max(innerWidth / b.width, innerHeight / b.height)); img.style.width = b.width * k + 'px'; img.style.height = b.height * k + 'px'; }
      else img.style.width = img.style.height = '';
      on = z; pan.classList.toggle('in', z); zb.textContent = z ? 'Zoom out' : 'Zoom in';
      if (z) { pan.scrollLeft = pan.scrollWidth * fx - innerWidth / 2; pan.scrollTop = pan.scrollHeight * fy - innerHeight / 2; }
    };
    const open = () => {
      const src = $('img', c); img.src = src.src; img.alt = src.alt; d.showModal(); set(false);
      const big = new Image(); big.onload = () => { img.src = big.src; }; if (c.dataset.zoom) big.src = c.dataset.zoom;
    };
    c.addEventListener('click', open);
    $('[data-zoom-open]')?.addEventListener('click', open);
    zb.onclick = () => set(!on); $('[data-x]', d).onclick = () => d.close();
    d.addEventListener('close', () => c.focus({ preventScroll: true }));
    pan.addEventListener('pointerdown', e => { moved = 0; if (on && e.pointerType === 'mouse') { drag = [e.clientX, e.clientY, pan.scrollLeft, pan.scrollTop]; e.preventDefault(); } });
    addEventListener('pointermove', e => { if (!drag) return; moved += Math.abs(e.movementX) + Math.abs(e.movementY); pan.scrollLeft = drag[2] - (e.clientX - drag[0]); pan.scrollTop = drag[3] - (e.clientY - drag[1]); });
    addEventListener('pointerup', () => { drag = null; });
    pan.addEventListener('click', e => { if (moved > 6) return; if (e.target !== img) return on ? set(false) : d.close(); const b = img.getBoundingClientRect(); set(!on, (e.clientX - b.left) / b.width, (e.clientY - b.top) / b.height); });
  }

  // The collection: search, filter, sort, and one shared ruler for true size.
  const s = $('#salon'), q = $('#q');
  if (s && q) {
    const all = [...s.children], f = { style: $('#style'), color: $('#color') }, sort = $('#sort'), v1 = $('#v1'), v2 = $('#v2');
    const fold = t => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
    all.forEach(a => a._q = fold(a.dataset.q));
    const by = { day: (a, b) => b.dataset.day.localeCompare(a.dataset.day), old: (a, b) => a.dataset.year - b.dataset.year, new: (a, b) => b.dataset.year - a.dataset.year, big: (a, b) => b.dataset.area - a.dataset.area };
    const run = () => {
      const w = fold(q.value).split(/\s+/).filter(Boolean); let n = 0;
      all.sort(by[sort.value]).forEach(a => {
        const ok = w.every(t => a._q.includes(t)) && (!f.style.value || a.dataset.style === f.style.value) && (!f.color.value || a.dataset.color.split(' ').includes(f.color.value));
        a.hidden = !ok; n += ok; s.append(a);
      });
      $('#none').hidden = n > 0; ruler();
    };
    const ruler = () => {
      if (!s.classList.contains('true')) return;
      const widest = Math.max(1, ...all.filter(a => !a.hidden).map(a => parseFloat(a.style.getPropertyValue('--w')) || 0));
      s.style.setProperty('--k', Math.min(.9, (s.clientWidth - 2 * parseFloat(getComputedStyle(s).paddingLeft)) / widest) + 'px');
    };
    [q, f.style, f.color, sort].forEach(x => x.addEventListener('input', run));
    const view = t => { s.classList.toggle('true', t); v1.setAttribute('aria-pressed', !t); v2.setAttribute('aria-pressed', t); ruler(); };
    v1.onclick = () => view(false); v2.onclick = () => view(true); addEventListener('resize', ruler);
  }
})();
