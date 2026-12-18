(() => {
  const root = document.documentElement;
  const body = document.body;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;

  const pct = document.querySelector('.loader-pct span');
  const bar = document.querySelector('.loader-bar i');
  let p = 0;
  const settle = () => setTimeout(() => body.classList.add('settled'), 1400);
  const done = () => { p = 100; paint(); setTimeout(() => { body.classList.add('loaded'); settle(); }, 200); };
  const paint = () => { if (pct) pct.textContent = Math.floor(p); if (bar) bar.style.width = p + '%'; };
  const tick = setInterval(() => { p = Math.min(p + Math.random() * 30, 92); paint(); }, 60);
  const finish = () => { clearInterval(tick); done(); };
  if (sessionStorage.getItem('seen') || reduced) { clearInterval(tick); body.classList.add('loaded'); settle(); }
  else { sessionStorage.setItem('seen', '1'); if (document.readyState !== 'loading') setTimeout(finish, 350); else document.addEventListener('DOMContentLoaded', () => setTimeout(finish, 350)); }

  let lenis = null;
  if (window.Lenis && !reduced) {
    lenis = new Lenis({ lerp: 0.1 });
    const raf = (t) => { lenis.raf(t); requestAnimationFrame(raf); };
    requestAnimationFrame(raf);
  }

  const top = document.querySelector('.top');
  let last = 0;
  const onScroll = () => {
    const y = window.scrollY;
    top.classList.toggle('solid', y > 40);
    top.classList.toggle('hide', y > last && y > 300 && !body.classList.contains('lock'));
    last = y;
  };
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  const btn = document.querySelector('.menu-btn');
  const menu = document.getElementById('menu');
  const setMenu = (open) => {
    btn.setAttribute('aria-expanded', open);
    body.classList.toggle('lock', open);
    if (open) { menu.hidden = false; requestAnimationFrame(() => menu.classList.add('open')); lenis && lenis.stop(); }
    else { menu.classList.remove('open'); setTimeout(() => { if (!menu.classList.contains('open')) menu.hidden = true; }, 700); lenis && lenis.start(); }
  };
  btn.addEventListener('click', () => setMenu(btn.getAttribute('aria-expanded') !== 'true'));
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && body.classList.contains('lock') && !document.querySelector('.lightbox.on')) setMenu(false); });

  const io = new IntersectionObserver((entries) => {
    entries.forEach((en) => { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } });
  }, { rootMargin: '0px 0px -8% 0px' });
  document.querySelectorAll('.reveal').forEach((el, i) => { el.style.transitionDelay = (i % 4) * 60 + 'ms'; io.observe(el); });

  const counter = new IntersectionObserver((entries) => {
    entries.forEach((en) => {
      if (!en.isIntersecting) return;
      const el = en.target, end = +el.dataset.count, t0 = performance.now();
      counter.unobserve(el);
      const step = (t) => {
        const k = Math.min((t - t0) / 1400, 1);
        el.textContent = Math.round(end * (1 - Math.pow(1 - k, 3)));
        if (k < 1) requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
    });
  });
  if (!reduced) document.querySelectorAll('[data-count]').forEach((el) => { el.textContent = '0'; counter.observe(el); });

  const toggles = document.querySelectorAll('[data-light]');
  let audio = null;
  const zap = (on) => {
    try {
      audio = audio || new (window.AudioContext || window.webkitAudioContext)();
      const t = audio.currentTime, o = audio.createOscillator(), g = audio.createGain();
      o.type = 'square'; o.frequency.setValueAtTime(on ? 1800 : 900, t); o.frequency.exponentialRampToValueAtTime(120, t + 0.05);
      g.gain.setValueAtTime(0.08, t); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.07);
      o.connect(g).connect(audio.destination); o.start(t); o.stop(t + 0.08);
    } catch (e) {}
  };
  const setLight = (on, animate) => {
    body.classList.toggle('lit', on);
    toggles.forEach((b) => { b.setAttribute('aria-pressed', on); b.classList.add('used'); });
    localStorage.setItem('lit', on ? '1' : '0');
    if (animate && on && !reduced) { body.classList.remove('flick'); void body.offsetWidth; body.classList.add('flick'); }
    const bulb = document.querySelector('.bulb');
    if (animate && bulb && !reduced) { bulb.classList.remove('swing'); void bulb.offsetWidth; bulb.classList.add('swing'); }
  };
  if (localStorage.getItem('lit') === '1') { setLight(true, false); }
  toggles.forEach((b) => b.addEventListener('click', () => { const on = !body.classList.contains('lit'); zap(on); setLight(on, true); }));

  const neon = new IntersectionObserver((entries) => {
    entries.forEach((en) => { if (en.isIntersecting) { en.target.classList.add('neon-in'); neon.unobserve(en.target); } });
  }, { threshold: 0.6 });
  if (!reduced) document.querySelectorAll('main .accent:not(.hero-name .accent), .foot-big .accent').forEach((el) => neon.observe(el));

  const hero = document.querySelector('[data-spot]');
  if (hero) {
    hero.addEventListener('pointermove', (e) => {
      const r = hero.getBoundingClientRect();
      hero.style.setProperty('--mx', (e.clientX - r.left) + 'px');
      hero.style.setProperty('--my', (e.clientY - r.top) + 'px');
    });
  }

  document.querySelectorAll('[data-preview]').forEach((list) => {
    const box = list.querySelector('.row-preview');
    const img = box.querySelector('img');
    let x = 0, y = 0, cx = 0, cy = 0, running = false;
    const loop = () => {
      cx += (x - cx) * 0.18; cy += (y - cy) * 0.18;
      box.style.left = cx + 'px'; box.style.top = cy + 'px';
      if (running) requestAnimationFrame(loop);
    };
    list.querySelectorAll('.row').forEach((row) => {
      row.addEventListener('pointerenter', (e) => {
        if (!row.dataset.img) return;
        img.src = row.dataset.img;
        if (!running) { cx = x = e.clientX; cy = y = e.clientY; running = true; loop(); }
        box.classList.add('on');
      });
      row.addEventListener('pointerleave', () => { box.classList.remove('on'); running = false; });
      row.addEventListener('pointermove', (e) => { x = e.clientX + 40; y = e.clientY; });
    });
  });

  document.querySelectorAll('[data-drag]').forEach((el) => {
    let down = false, sx = 0, sl = 0, moved = false;
    el.addEventListener('pointerdown', (e) => { if (e.pointerType !== 'mouse') return; down = true; moved = false; sx = e.clientX; sl = el.scrollLeft; el.classList.add('drag'); });
    window.addEventListener('pointerup', () => { down = false; el.classList.remove('drag'); });
    el.addEventListener('pointermove', (e) => { if (!down) return; const d = e.clientX - sx; if (Math.abs(d) > 4) moved = true; el.scrollLeft = sl - d; });
    el.addEventListener('click', (e) => { if (moved) e.preventDefault(); }, true);
  });

  const groups = document.querySelectorAll('[data-lightbox]');
  if (groups.length) {
    const lb = document.createElement('div');
    lb.className = 'lightbox';
    const t = root.lang === 'ru' ? ['Закрыть', 'Предыдущее', 'Следующее'] : ['Bağla', 'Əvvəlki', 'Növbəti'];
    lb.innerHTML = `<button class="lb-btn lb-close" aria-label="${t[0]}">&times;</button><button class="lb-btn lb-prev" aria-label="${t[1]}">&larr;</button><img alt=""><p></p><button class="lb-btn lb-next" aria-label="${t[2]}">&rarr;</button>`;
    body.appendChild(lb);
    const lbImg = lb.querySelector('img'), lbCap = lb.querySelector('p');
    let items = [], idx = 0;
    const show = (i) => { idx = (i + items.length) % items.length; const a = items[idx]; lbImg.src = a.href; lbCap.textContent = a.dataset.caption || ''; };
    const close = () => { lb.classList.remove('on'); body.classList.remove('lock'); lenis && lenis.start(); };
    groups.forEach((g) => {
      const links = [...g.querySelectorAll('a')];
      links.forEach((a, i) => a.addEventListener('click', (e) => {
        e.preventDefault(); items = links; show(i); lb.classList.add('on'); body.classList.add('lock'); lenis && lenis.stop();
      }));
    });
    lb.querySelector('.lb-close').onclick = close;
    lb.querySelector('.lb-prev').onclick = () => show(idx - 1);
    lb.querySelector('.lb-next').onclick = () => show(idx + 1);
    lb.addEventListener('click', (e) => { if (e.target === lb) close(); });
    document.addEventListener('keydown', (e) => {
      if (!lb.classList.contains('on')) return;
      if (e.key === 'Escape') close();
      if (e.key === 'ArrowLeft') show(idx - 1);
      if (e.key === 'ArrowRight') show(idx + 1);
    });
  }
})();
