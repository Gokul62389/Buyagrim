/* Agrim homepage: hero slider, nav dropdown, mobile menu, marquee loop, scroll reveals */
document.documentElement.classList.add('js');
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches;

/* ---- hero slider ---- */
(() => {
  const slides = $$('.slide'), tabs = $$('.bars button'), now = $('.pager .now');
  if (slides.length < 2) return;
  let i = 0, timer = 0;
  const card = $('.hero-card');
  const go = n => {
    i = (n + slides.length) % slides.length;
    slides.forEach((s, k) => { s.classList.toggle('is-on', k === i); s.toggleAttribute('inert', k !== i); });
    tabs.forEach((t, k) => t.setAttribute('aria-selected', k === i));
    now.textContent = String(i + 1).padStart(2, '0');
  };
  const play = () => { clearInterval(timer); card.classList.remove('paused', 'run'); void card.offsetWidth; if (!reduced()) card.classList.add('run'), timer = setInterval(() => go(i + 1), 5000); };
  tabs.forEach((t, k) => t.addEventListener('click', () => { go(k); play(); }));
  // the card fills the viewport, so pausing on hover would stop it almost always; pause only while keyboard focus is inside
  const pause = () => { clearInterval(timer); card.classList.add('paused'); };
  card.addEventListener('focusin', e => e.target.matches(':focus-visible') && pause());
  card.addEventListener('focusout', play);
  document.addEventListener('visibilitychange', () => document.hidden ? pause() : (go(i), play()));
  play();
})();

/* ---- nav dropdowns (Business, Company) ---- */
const dds = $$('.dd').map(dd => {
  const btn = $('button', dd), menu = $('.dd-menu', dd);
  const set = on => { btn.setAttribute('aria-expanded', on); menu.classList.toggle('open', on); };
  // opening one closes the others (stopPropagation keeps their click-outside check from seeing this click)
  btn.addEventListener('click', e => { e.stopPropagation(); const on = btn.getAttribute('aria-expanded') !== 'true'; if (on) dds.forEach(d => d !== set && d(false)); set(on); });
  document.addEventListener('click', e => { if (!menu.contains(e.target)) set(false); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && menu.classList.contains('open')) { set(false); btn.focus(); } });
  return set;
});

/* ---- mobile menu ---- */
(() => {
  const burger = $('.burger'), drawer = $('#drawer');
  const set = on => {
    burger.setAttribute('aria-expanded', on); burger.setAttribute('aria-label', on ? 'Close menu' : 'Open menu');
    drawer.hidden = !on; document.body.classList.toggle('menu-open', on);
    if (on) $('.dr-close').focus();
  };
  burger.addEventListener('click', () => set(burger.getAttribute('aria-expanded') !== 'true'));
  drawer.addEventListener('click', e => { if (e.target.closest('a, .dr-close')) set(false); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && !drawer.hidden) { set(false); burger.focus(); } });
  matchMedia('(min-width:1025px)').addEventListener('change', e => e.matches && set(false));
})();

/* ---- sticky nav: pin to the viewport once its spot in the hero card scrolls out of view ---- */
(() => {
  const nav = $('#nav'), card = nav && nav.closest('.hero-card'); if (!card) return;
  const set = () => {
    const c = card.getBoundingClientRect(), gap = innerWidth <= 760 ? 12 : 24;
    nav.classList.toggle('stuck', c.top + gap < 12);
    nav.style.setProperty('--nl', c.left + gap + 'px');
    nav.style.setProperty('--nr', document.documentElement.clientWidth - c.right + gap + 'px');
  };
  addEventListener('scroll', set, { passive: true }); addEventListener('resize', set); set();
})();

/* ---- marquee: two copies of the row so the loop is seamless ---- */
(() => {
  const row = $('.mq-row'); if (!row) return;
  // equal visual area: h = sqrt(area / aspect), capped to the tile
  row.querySelectorAll('img').forEach(img => {
    const r = img.getAttribute('width') / img.getAttribute('height');
    img.style.setProperty('--h', Math.round(Math.min(60, 140 / r, Math.sqrt(4200 / r))) + 'px');
  });
  const track = document.createElement('div'); track.className = 'mq-track';
  row.before(track); const copy = row.cloneNode(true); copy.setAttribute('aria-hidden', 'true'); track.append(row, copy);
})();

/* ---- reveal on scroll + 80+ count-up ---- */
(() => {
  const groups = [['.biz .head > *', .08], ['.cat', .08], ['.ab-copy > *', .06], ['.ab-grid > *', .08], ['.svc .head > *', .08], ['.card', .08], ['.social > *', .1], ['.ct-copy > *', .06], ['.q-card', 0], ['.ft-cols > *', .06],
    ['.ph-copy > *', .06], ['.area-grid > li', .06], ['.mv-card', .08], ['.as-card', .03], ['.gc-card', .03], ['.t-card', .06], ['.a-card', .04], ['.cta-in', 0], ['.o-cat', .03], ['.form-card', 0], ['.side-box', .06]];
  groups.forEach(([sel, step]) => $$(sel).forEach((el, k) => { el.classList.add('rv'); el.style.setProperty('--d', `${k * step}s`); }));
  const count = el => {
    const end = +el.dataset.count, suf = el.dataset.suffix || '', t0 = performance.now();
    const tick = t => { const p = Math.min((t - t0) / 1400, 1); el.textContent = Math.round(end * (1 - (1 - p) ** 3)) + suf; if (p < 1) requestAnimationFrame(tick); };
    requestAnimationFrame(tick);
  };
  const io = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    e.target.classList.add('in'); io.unobserve(e.target);
    const c = $('[data-count]', e.target); if (c && !reduced()) count(c);
  }), { rootMargin: '0px 0px -8% 0px' });
  $$('.rv').forEach(el => io.observe(el));
})();

/* ---- testimonials ---- */
(() => {
  const qs = $$('.q-slides figure'); if (qs.length < 2) return;
  let i = 0;
  $$('[data-q]').forEach(b => b.addEventListener('click', () => {
    qs[i].hidden = true; qs[i].classList.remove('is-on');
    i = (i + +b.dataset.q + qs.length) % qs.length;
    qs[i].hidden = false; qs[i].classList.add('is-on');
  }));
})();

/* ---- product catalogue: category chips + search (products.html) ---- */
(() => {
  const root = $('[data-catalog]'); if (!root) return;
  const cards = $$('.p-card', root), chips = $$('.f-chip', root), q = $('input[type=search]', root),
        count = $('.f-count', root), empty = $('.f-empty', root);
  let cat = new URLSearchParams(location.search).get('cat') || 'all';
  const run = () => {
    const words = q.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    let n = 0;
    cards.forEach(c => {
      const ok = (cat === 'all' || c.dataset.cat === cat) && words.every(w => c.dataset.q.includes(w));
      c.hidden = !ok; n += ok;
    });
    chips.forEach(b => b.setAttribute('aria-pressed', b.dataset.f === cat));
    count.textContent = `${n} product${n === 1 ? '' : 's'}`;
    empty.hidden = n > 0;
  };
  chips.forEach(b => b.addEventListener('click', () => { cat = b.dataset.f; run(); }));
  q.addEventListener('input', run);
  run();
})();

/* ---- forms: validate, then open the visitor's email app or WhatsApp with the message filled in ----
   ponytail: the site is static (GitHub Pages), so nothing is stored or sent from here. Swap in a form
   backend (e.g. the live WordPress form endpoint) if submissions must arrive without the visitor's app. */
(() => {
  const MAIL = 'sales@agrimprojects.com', WA = '96566976206';
  $$('form[data-form]').forEach(f => {
    const kind = f.dataset.form, ok = $('.form-ok', f), p = new URLSearchParams(location.search);
    if (f.product && p.get('product')) { f.product.value = p.get('product'); f.subject.value = 'Request a quote'; }
    if (f.subject && p.get('subject')) {
      const s = p.get('subject'), opt = [...f.subject.options].find(o => o.text.toLowerCase() === s.toLowerCase());
      if (opt) f.subject.value = opt.text; else if (f.product) f.product.value = s;
    }
    const check = el => {
      const v = el.value.trim(); let msg = '';
      if (el.required && !v) msg = 'Please fill this in.';
      else if (el.type === 'email' && v && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v)) msg = 'Please enter a valid email, like name@company.com.';
      else if (el.type === 'tel' && v && !/^\+?[\d\s\-()]{7,}$/.test(v)) msg = 'Please enter a valid number, like +965 6697 6206.';
      const err = $('#e-' + el.name, f);
      el.setAttribute('aria-invalid', !!msg); if (err) err.textContent = msg;
      if (msg) el.setAttribute('aria-describedby', 'e-' + el.name); else el.removeAttribute('aria-describedby');
      return !msg;
    };
    $$('input,select,textarea', f).forEach(el => el.addEventListener('blur', () => el.value && check(el)));
    f.addEventListener('submit', e => {
      e.preventDefault();
      const bad = $$('input,select,textarea', f).filter(el => !check(el));
      if (bad.length) { bad[0].focus(); return; }
      const v = Object.fromEntries(new FormData(f)), via = (e.submitter && e.submitter.dataset.via) || 'mail';
      const lines = kind === 'feedback'
        ? [`Feedback from ${v.name}${v.company ? ', ' + v.company : ''}`, '', v.message]
        : ['Hello Agrim,', '', `Subject: ${v.subject}`, v.product ? `Product / service: ${v.product}` : null, `Name: ${v.name}`,
           v.company ? `Company: ${v.company}` : null, `Mobile: ${v.phone}`, v.email ? `Email: ${v.email}` : null, '', v.message];
      const text = lines.filter(l => l !== null).join('\n');
      const subj = kind === 'feedback' ? 'Customer feedback' : `${v.subject}${v.product ? ': ' + v.product : ''}`;
      if (via === 'wa') window.open(`https://wa.me/${WA}?text=${encodeURIComponent(text)}`, '_blank', 'noopener');
      else location.href = `mailto:${MAIL}?subject=${encodeURIComponent(subj)}&body=${encodeURIComponent(text)}`;
      if (ok) ok.hidden = false;
    });
  });
})();

/* ---- gallery: filter chips + lightbox ---- */
(() => {
  const root = $('[data-gallery]'), dlg = $('.lightbox'); if (!root || !dlg) return;
  const items = $$('.g-grid li', root), img = $('img', dlg), cap = $('figcaption', dlg);
  let list = items, i = 0;
  $$('.f-chip', root).forEach(b => b.addEventListener('click', () => {
    $$('.f-chip', root).forEach(x => x.setAttribute('aria-pressed', x === b));
    items.forEach(li => { li.hidden = b.dataset.f !== 'all' && li.dataset.cat !== b.dataset.f; });
    list = items.filter(li => !li.hidden);
  }));
  const show = n => { i = (n + list.length) % list.length; const btn = $('.g-item', list[i]); img.src = btn.dataset.full; img.alt = btn.dataset.cap; cap.textContent = btn.dataset.cap; };
  items.forEach(li => $('.g-item', li).addEventListener('click', () => { show(list.indexOf(li)); dlg.showModal(); }));
  $('.lb-x', dlg).addEventListener('click', () => dlg.close());
  $('.lb-p', dlg).addEventListener('click', () => show(i - 1));
  $('.lb-n', dlg).addEventListener('click', () => show(i + 1));
  dlg.addEventListener('click', e => { if (e.target === dlg) dlg.close(); });
  dlg.addEventListener('keydown', e => { if (e.key === 'ArrowLeft') show(i - 1); if (e.key === 'ArrowRight') show(i + 1); });
})();

/* Damped wheel scrolling for a slower, premium feel (mouse and trackpad only).
   Touch, keyboard, scrollbar drags and reduced-motion users keep native scrolling. */
(() => {
  if (!matchMedia('(pointer:fine)').matches || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const root = document.documentElement, TAU = 0.2; // seconds to close ~63% of the gap; higher = slower, softer
  let y = scrollY, target = y, raf = 0, last = 0;
  const locked = () => getComputedStyle(document.body).overflowY === 'hidden' || getComputedStyle(root).overflowY === 'hidden';
  // an inner panel (drawer, filter list, sheet) that can still scroll this way keeps native scrolling
  const inner = (el, dy) => {
    for (; el && el !== document.body && el !== root; el = el.parentElement) {
      const s = getComputedStyle(el).overflowY;
      if ((s === 'auto' || s === 'scroll') && el.scrollHeight > el.clientHeight + 1 &&
          (dy > 0 ? el.scrollTop + el.clientHeight < el.scrollHeight - 1 : el.scrollTop > 0)) return true;
    }
    return false;
  };
  const step = now => {
    const dt = Math.min((now - last) / 1000, 0.05); last = now;
    y += (target - y) * (1 - Math.exp(-dt / TAU));
    if (Math.abs(target - y) < 0.5) { y = target; raf = 0; } else raf = requestAnimationFrame(step);
    scrollTo({ top: y, behavior: 'instant' });
  };
  addEventListener('wheel', e => {
    if (e.ctrlKey || Math.abs(e.deltaX) > Math.abs(e.deltaY) || locked() || inner(e.target, e.deltaY)) return;
    e.preventDefault();
    if (!raf) y = target = scrollY;
    const d = e.deltaMode === 1 ? e.deltaY * 40 : e.deltaMode === 2 ? e.deltaY * innerHeight : e.deltaY;
    target = Math.max(0, Math.min(root.scrollHeight - innerHeight, target + d));
    if (!raf) { last = performance.now(); raf = requestAnimationFrame(step); }
  }, { passive: false });
  // keyboard, scrollbar, anchor jumps and scrollIntoView move the page natively: follow them
  addEventListener('scroll', () => { if (!raf) y = target = scrollY; }, { passive: true });
})();
