(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const show = $('.show');

  if (show) {
    const pic = $('img', show), cards = $$('.card', show), dots = $$('.dots button', show), prev = $('.prev', show), next = $('.next', show);
    const stops = JSON.parse(show.dataset.stops); let at = 0;
    // Each stop is [x, y, zoom] on the painting, where zoom 1 just covers the screen. A stop of 0 shows the whole painting.
    const aim = (n, extra = 1) => {
      if (!pic) return;
      const W = show.clientWidth, H = show.clientHeight, w = +pic.getAttribute('width'), h = +pic.getAttribute('height'), s = stops[n];
      if (!s) { const pad = W < 700 ? 170 : 150, k = Math.min((W * (W < 700 ? .92 : .9)) / w, (H - pad - 86) / h); pic.style.transform = `translate(${(W - w * k) / 2}px,${86 + (H - pad - 86 - h * k) / 2}px) scale(${k})`; return; }
      const cover = Math.max(W / w, H / h), r = (w / h) / (W / H), ease = Math.min(r, 1 / r) ** .6;  // a tall picture on a wide screen is already cropped close
      const k = Math.min(cover * Math.max(1, s[2] * ease), Math.max(cover, 1.7)) * extra;
      const fit = (c, size, view, want) => Math.min(0, Math.max(view - size * k, want * view - c * size * k));
      // Words sit low on the screen, so the spot to look at sits a little above the middle.
      pic.style.transform = `translate(${fit(s[0], w, W, .5)}px,${fit(s[1], h, H, n ? .36 : .4)}px) scale(${k})`;
    };
    const go = n => {
      at = Math.max(0, Math.min(cards.length - 1, n)); show.dataset.at = stops[at] ? 0 : 1; aim(at);
      cards.forEach((c, i) => { c.classList.toggle('on', i === at); c.inert = i !== at; });
      dots.forEach((d, i) => i === at ? d.setAttribute('aria-current', 'true') : d.removeAttribute('aria-current'));
      prev.disabled = at === 0; next.disabled = at === cards.length - 1;
    };
    show.classList.add('still'); aim(0, 1.16); cards.forEach((c, i) => c.inert = i !== 0); prev.disabled = true;
    const begin = () => { void show.offsetWidth; show.classList.remove('still'); go(0); };
    !pic || pic.complete ? requestAnimationFrame(begin) : pic.addEventListener('load', begin, { once: true });
    prev.onclick = () => go(at - 1); next.onclick = () => go(at + 1); dots.forEach((d, i) => d.onclick = () => go(i));
    addEventListener('keydown', e => { if ($('dialog[open]') || e.target.matches('input,select') || scrollY > innerHeight * .6) return; if (e.key === 'ArrowRight') go(at + 1); if (e.key === 'ArrowLeft') go(at - 1); });
    let x0 = null, y0; show.addEventListener('pointerdown', e => { x0 = e.target.closest('button,a') ? null : e.clientX; y0 = e.clientY; });
    addEventListener('pointerup', e => { if (x0 === null) return; const dx = e.clientX - x0, dy = e.clientY - y0; x0 = null; if (Math.abs(dx) > 46 && Math.abs(dx) > Math.abs(dy) * 1.4 && !String(getSelection())) go(at + (dx < 0 ? 1 : -1)); });
    addEventListener('pointercancel', () => { x0 = null; });
    let t; addEventListener('resize', () => { show.classList.add('still'); aim(at); clearTimeout(t); t = setTimeout(() => show.classList.remove('still'), 120); });

    // Zoom opens at once with the picture already here, then swaps in the museum scan.
    const z = $('.z', show);
    if (z) z.onclick = () => {
      const d = document.createElement('dialog'); d.setAttribute('aria-label', 'Zoomed painting'); d.innerHTML = '<div class="pan"><img alt=""></div><div class="bar"><button data-z>Zoom in</button><button data-x>Close</button></div>'; document.body.append(d);
      const pan = $('.pan', d), img = $('img', d), zb = $('[data-z]', d); let on = false, moved = 0, drag = null;
      const set = (v, fx = .5, fy = .5) => {
        if (v) { const b = img.getBoundingClientRect(), k = Math.max(2.6, 1.6 * Math.max(innerWidth / b.width, innerHeight / b.height)); img.style.width = b.width * k + 'px'; img.style.height = b.height * k + 'px'; } else img.style.width = img.style.height = '';
        on = v; pan.classList.toggle('in', v); zb.textContent = v ? 'Zoom out' : 'Zoom in'; if (v) { pan.scrollLeft = pan.scrollWidth * fx - innerWidth / 2; pan.scrollTop = pan.scrollHeight * fy - innerHeight / 2; }
      };
      img.src = pic.currentSrc || pic.src; img.alt = pic.alt; d.showModal(); const big = new Image(); big.onload = () => { img.src = big.src; }; if (z.dataset.hi) big.src = z.dataset.hi;
      zb.onclick = () => set(!on); $('[data-x]', d).onclick = () => d.close(); const ac = new AbortController(); d.addEventListener('close', () => { ac.abort(); d.remove(); z.focus({ preventScroll: true }); });
      pan.addEventListener('pointerdown', e => { moved = 0; if (on && e.pointerType === 'mouse') { drag = [e.clientX, e.clientY, pan.scrollLeft, pan.scrollTop]; e.preventDefault(); } });
      addEventListener('pointermove', e => { if (!drag) return; moved += Math.abs(e.movementX) + Math.abs(e.movementY); pan.scrollLeft = drag[2] - e.clientX + drag[0]; pan.scrollTop = drag[3] - e.clientY + drag[1]; }, { signal: ac.signal });
      addEventListener('pointerup', () => { drag = null; }, { signal: ac.signal });
      pan.addEventListener('click', e => { if (moved > 6) return; if (e.target !== img) return on ? set(false) : d.close(); const b = img.getBoundingClientRect(); set(!on, (e.clientX - b.left) / b.width, (e.clientY - b.top) / b.height); });
    };
  }

  const m = $('#mosaic'), q = $('#q');
  if (m && q) {
    const all = [...m.children], style = $('#style'), color = $('#color'), sort = $('#sort'), fold = t => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase(); all.forEach(a => a._q = fold(a.dataset.q));
    const by = { day: (a, b) => b.dataset.day.localeCompare(a.dataset.day), old: (a, b) => a.dataset.year - b.dataset.year, new: (a, b) => b.dataset.year - a.dataset.year, big: (a, b) => b.dataset.area - a.dataset.area };
    const run = () => { const w = fold(q.value).split(/\s+/).filter(Boolean); let n = 0; all.sort(by[sort.value]).forEach(a => { const ok = w.every(t => a._q.includes(t)) && (!style.value || a.dataset.style === style.value) && (!color.value || a.dataset.color.split(' ').includes(color.value)); a.hidden = !ok; n += ok; m.append(a); }); m.classList.toggle('few', n < 5); $('#none').hidden = n > 0; };
    [q, style, color, sort].forEach(x => x.addEventListener('input', run));
  }
})();
