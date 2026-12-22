import { TEXT } from './i18n.js';

const PHONE = '919929686144'; // WhatsApp number that receives every enquiry
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const store = { get: k => { try { return localStorage.getItem(k); } catch { return null; } }, set: (k, v) => { try { localStorage.setItem(k, v); } catch { /* private mode */ } } };
const wa = text => `https://wa.me/${PHONE}?text=${encodeURIComponent(text)}`;

/* ---------- language ---------- */
let lang = store.get('lang') || ({ hi: 'hi', gu: 'gu' })[(navigator.language || '').slice(0, 2)] || 'en';
if (!TEXT[lang]) lang = 'en';
const t = k => TEXT[lang][k];
function setLang(l) {
  lang = l; store.set('lang', l); document.documentElement.lang = l;
  $$('[data-t]').forEach(e => { e.textContent = t(e.dataset.t); });
  $$('[data-step]').forEach((b, i) => { b.querySelector('span').textContent = t('steps')[i]; b.setAttribute('aria-label', t('steps')[i]); });
  $$('#type option').forEach((o, i) => { o.textContent = t('types')[i]; });
  $$('[data-lang]').forEach(b => b.setAttribute('aria-pressed', b.dataset.lang === l));
  $('.steps').setAttribute('aria-label', t('stepsLabel')); $('.tabs').setAttribute('aria-label', t('rangeLabel')); $('.langs').setAttribute('aria-label', t('langLabel')); $('#sizes').setAttribute('aria-label', t('sizeLabel'));
  $('[data-wa=ask]').href = wa(`${t('mHello')}\n${t('mAsk')}`);
  $('#e-name').textContent = $('#e-city').textContent = ''; about(); message();
}
$$('[data-lang]').forEach(b => b.addEventListener('click', () => setLang(b.dataset.lang)));

/* ---------- products ---------- */
const SIZES = { k: ['100 ml', '200 ml', '500 ml', '1 Ltr', '2 Ltr', '5 Ltr', '15 kg'], s: ['100 ml', '200 ml', '400 g', '800 g', '1.6 kg', '4 kg', '15 Ltr', '15 kg'] }; SIZES.f = SIZES.k;
let range = 'k', size = 3;
function about() {
  $('#products').dataset.brand = range; $('#pName').textContent = t(range + 'Name'); $('#pText').textContent = t(range + 'Text'); $('#pFor').textContent = t(range + 'For');
  $$('[data-range]').forEach(b => b.setAttribute('aria-pressed', b.dataset.range === range));
  $$('#sizes button').forEach((b, i) => b.setAttribute('aria-pressed', i === size));
  const name = `${t(range + 'Name')} ${SIZES[range][size]}`; $('#pack').setAttribute('aria-label', name); $('#packWa').href = wa(`${t('mHello')}\n${t('mPack')} ${name}`);
}
function sizes() {
  $('#sizes').replaceChildren(...SIZES[range].map((s, i) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = s; b.addEventListener('click', () => { size = i; about(); show(); }); return b; }));
}
$$('[data-range]').forEach(b => b.addEventListener('click', () => { range = b.dataset.range; size = Math.min(size, SIZES[range].length - 1); sizes(); about(); show(); }));

/* ---------- enquiry ---------- */
function message() {
  const v = id => $('#' + id).value.trim(), oils = ['k', 'f', 's'].filter(b => $('#oil-' + b).checked).map(b => t(b + 'Name')).join(', ');
  const lines = [t('mHello'), t('mAsk'), '', `${t('mName')}: ${v('name')}`, v('biz') === '' ? null : `${t('mBiz')}: ${v('biz')}`, `${t('mCity')}: ${v('city')}`, `${t('mType')}: ${t('types')[+v('type')]}`, !oils ? null : `${t('mOils')}: ${oils}`, v('msg') === '' ? null : `${t('mMsg')}: ${v('msg')}`];
  const text = lines.filter(x => x !== null).join('\n'); $('#send').href = wa(text); return text;
}
function check() {
  let bad = null; for (const [id, k] of [['name', 'needN'], ['city', 'needC']]) { const e = $('#' + id), no = !e.value.trim(); $('#e-' + id).textContent = no ? t(k) : ''; e.setAttribute('aria-invalid', no); if (no) bad ||= e; }
  bad?.focus(); return !bad;
}
$('#form').addEventListener('input', e => { message(); if (e.target.value && $('#e-' + e.target.id)) { $('#e-' + e.target.id).textContent = ''; e.target.removeAttribute('aria-invalid'); } });
$('#form').addEventListener('submit', e => { e.preventDefault(); if (check()) $('#send').click(); });
$('#send').addEventListener('click', e => { message(); if (!check()) e.preventDefault(); });
$('#copy').addEventListener('click', async e => {
  if (!check()) return; const b = e.currentTarget, text = message();
  try { await navigator.clipboard.writeText(text); b.textContent = t('copied'); setTimeout(() => { b.textContent = t('copy'); }, 2200); }
  catch { const m = $('#msg'); m.value = text; m.focus(); m.select(); }
});

/* ---------- pack photos, and a bottle you can turn ---------- */
const TURN = 36, turns = {}, pack = $('#pack'), shot = $('#shot'), turn = $('#turn'), pen = turn.getContext('2d');
let yaw = 0, near = false, intro = 0;
const turnable = () => size === 3;
const draw = () => { const f = turns[range]?.[((Math.round(yaw) % TURN) + TURN) % TURN]; if (f?.complete && f.naturalWidth) pen.drawImage(f, 0, 0, turn.width, turn.height); };
async function show() {
  const r = range, n = size; cancelAnimationFrame(intro); pack.classList.remove('turning'); pack.classList.toggle('turnable', turnable()); $('.hint').style.visibility = turnable() ? '' : 'hidden';
  shot.src = `assets/packs/${r}-${n}.webp`; if (!still) shot.animate([{ opacity: 0.35, transform: 'scale(1.025)' }, { opacity: 1, transform: 'none' }], { duration: 420, easing: 'cubic-bezier(0.23, 1, 0.32, 1)' });
  if (!turnable() || !near) return;
  const set = turns[r] ||= Array.from({ length: TURN }, (_, i) => { const im = new Image(); im.src = `assets/turn/${r}-${String(i).padStart(2, '0')}.webp`; return im; });
  try { await Promise.all(set.map(i => i.decode())); } catch { delete turns[r]; return; } // keep the photo if the frames cannot load
  if (r !== range || n !== size) return;
  yaw = 0; draw(); pack.classList.add('turning');
  if (!still) { const t0 = performance.now(), spin = now => { const k = Math.min(1, (now - t0) / 3600), e = k < 0.5 ? 4 * k ** 3 : 1 - (-2 * k + 2) ** 3 / 2; yaw = e * TURN; draw(); if (k < 1) intro = requestAnimationFrame(spin); else yaw = 0; }; intro = requestAnimationFrame(spin); }
}
let drag = null, speed = 0; // sideways drags turn the bottle; up and down still scrolls the page
const glide = () => { if (drag || Math.abs(speed) < 0.02) return; yaw += speed; speed *= 0.94; draw(); intro = requestAnimationFrame(glide); };
pack.addEventListener('pointerdown', e => { if (!pack.classList.contains('turning')) return; cancelAnimationFrame(intro); drag = e.clientX; speed = 0; pack.setPointerCapture(e.pointerId); });
pack.addEventListener('pointermove', e => { if (drag === null) return; const d = (drag - e.clientX) / pack.clientWidth * TURN * 0.9; drag = e.clientX; yaw += d; speed = still ? 0 : d; draw(); });
for (const n of ['pointerup', 'pointercancel']) pack.addEventListener(n, () => { if (drag === null) return; drag = null; glide(); });
pack.addEventListener('keydown', e => { const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (d && pack.classList.contains('turning')) { e.preventDefault(); cancelAnimationFrame(intro); yaw = Math.round(yaw) + d; draw(); } });
new IntersectionObserver((es, o) => { if (es.at(-1).isIntersecting) { near = true; o.disconnect(); show(); } }, { rootMargin: '300px' }).observe(pack);

sizes(); setLang(lang); show();

/* ---------- the journey: nine films, one per step ---------- */
const journey = $('#journey'), caps = $$('.cap'), steps = $$('[data-step]'), stage = $('.stage'), films = $$('.film'), tall = matchMedia('(max-aspect-ratio: 1/1)');
const FILM = [0, 1, 2, 8, 3, 4, 5, 6, 7], LAST = FILM.length - 1; // file number for each step
let now = 0, inView = true;
const span = () => journey.offsetHeight - stage.offsetHeight, where = () => Math.max(0, Math.min(1, -journey.getBoundingClientRect().top / span())) * LAST;
const saver = navigator.connection?.saveData; // people saving data get the still pictures
function load(i, film) {
  const v = films[i]; if (!v) return; const base = `assets/films/${FILM[i]}-${tall.matches ? 'p' : 'l'}`;
  if (v.dataset.base !== base) { v.dataset.base = base; v.poster = base + '.webp'; v.removeAttribute('src'); if (v.readyState) v.load(); }
  if (film && !still && !saver && !v.getAttribute('src')) { v.preload = 'auto'; v.src = base + '.mp4'; }
}
const play = () => films.forEach((v, i) => { if (i === now && inView && !document.hidden && !still && !saver) { v.muted = true; v.play()?.catch(() => {}); } else if (!v.paused) v.pause(); });
function setStage(i, force) {
  if (i === now && !force) return head(); now = i;
  stage.dataset.scene = i; films.forEach((v, k) => v.classList.toggle('on', k === i)); caps.forEach((c, k) => { c.classList.toggle('on', k === i); c.inert = k !== i; });
  steps.forEach((s, k) => { s.classList.toggle('done', k <= i); s.toggleAttribute('aria-current', k === i); });
  load(i, true); load(i + 1, true); load(i - 1, false); play(); head();
}
function head() { $('header').classList.toggle('solid', journey.getBoundingClientRect().bottom <= 60); }
function follow() { const p = where(), i = Math.round(p); setStage(i); if (!still) films[i].style.transform = `scale(${(1.025 + (p - i) * 0.05).toFixed(4)})`; } // slow push-in that follows the thumb
const goTo = i => scrollTo({ top: journey.offsetTop + span() * i / LAST, behavior: still ? 'auto' : 'smooth' });
steps.forEach((s, i) => s.addEventListener('click', () => goTo(i)));
let queued = false; addEventListener('scroll', () => { if (queued) return; queued = true; requestAnimationFrame(() => { queued = false; follow(); }); }, { passive: true });
tall.addEventListener('change', () => setStage(now, true)); document.addEventListener('visibilitychange', play); addEventListener('pointerdown', play, { passive: true }); // a tap starts films that battery saver held back
new IntersectionObserver(es => { inView = es.at(-1).isIntersecting; play(); }).observe(journey);
// some browsers refuse a film that the host cannot send in pieces: fetch the whole file once and play that copy
films.forEach(v => v.addEventListener('error', async () => {
  const src = v.getAttribute('src'); if (!src?.endsWith('.mp4')) return;
  try { const r = await fetch(src); if (!r.ok) return; const copy = URL.createObjectURL(new Blob([await r.arrayBuffer()], { type: 'video/mp4' })); if (v.getAttribute('src') === src) { v.src = copy; play(); } } catch { /* the still picture stays */ }
}));
setStage(Math.round(where()), true); follow();
