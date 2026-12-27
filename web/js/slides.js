/* GATE Prep — lesson slideshow: every lesson becomes a deck you move through with Next. */
'use strict';
(() => {
const S = () => GP.S;
const WORDS = 100;                                           // most words that share one slide

/* split an html fragment into slide-sized chunks of top-level blocks; lists reveal item by item */
function chunks(html) {
  const box = document.createElement('div'); box.innerHTML = html;
  const out = []; let cur = [], w = 0;
  const flush = () => { if (cur.length) out.push(cur.join('')); cur = []; w = 0; };
  [...box.childNodes].forEach(n => {
    if (n.nodeType === 3 && !n.textContent.trim()) return;
    const el = n.nodeType === 1 ? n : Object.assign(document.createElement('p'), {textContent: n.textContent});
    const words = (el.textContent.match(/\S+/g) || []).length, list = /^(UL|OL)$/.test(el.tagName);
    if (list && el.children.length > 1) [...el.children].forEach(li => li.classList.add('frag'));
    if (cur.length && w + words > WORDS) flush();
    cur.push(el.outerHTML); w += words;
    if (/^(TABLE|PRE)$/.test(el.tagName) || el.querySelector('table,pre')) flush();
  });
  flush(); return out.length ? out : [html];
}
const fragN = html => (html.match(/class="[^"]*\bfrag\b/g) || []).length;

function build(l, prac, ctx) {
  const {esc, LET, numbered, stest} = ctx, num = numbered ? `${l.ch_no}.${l.no}` : '';
  const concepts = l.concepts || [...l.book.map(b => ({h: b[0], html: b[1], formulas: [], call: []})), ...l.sections];
  const sl = [];
  const add = (phase, tag, kind, title, html, x = {}) => sl.push(Object.assign({phase, tag, kind, title, html, frags: fragN(html)}, x));
  const callKind = k => ({key: 'key', tip: 'tip', trap: 'trap', warn: 'trap', note: 'note'}[k] || 'note');

  add('Start', numbered ? l.section.replace(/^\d+\.\s*/, '') : l.topic, 'title', l.title,
    `${l.chapter && l.chapter.replace(/^\d+(\.\d+)*\.?\s*/, '').toLowerCase() !== l.title.toLowerCase() ? `<div class="d-chap">${esc(l.chapter.replace(/^\d+(\.\d+)*\.?\s*/, ''))}</div>` : ''}
     <div class="d-meta"><span>${l.minutes} min</span><span>${'★'.repeat(l.weight)}${'☆'.repeat(5 - l.weight)} GATE weight</span>${l.examples.length ? `<span>${l.examples.length} worked examples</span>` : ''}${stest ? `<span>${stest.q.length}-question test</span>` : ''}</div>
     ${concepts.length > 1 ? `<ol class="d-goals">${concepts.map(c => `<li class="frag">${esc(c.h)}</li>`).join('')}</ol>` : ''}`);
  add('Idea', 'The big idea', 'key', 'In one line', `<p class="d-big">${l.key}</p>`);
  if (l.analogy) add('Idea', 'Think of it like this', 'analogy', l.analogy[1], `<div class="d-emoji">${l.analogy[0]}</div><p>${l.analogy[2]}</p>`);
  (l.defs || []).forEach((d, i) => add('Idea', `Definition ${i + 1} of ${l.defs.length}`, 'def', d[0], `<p class="d-big">${d[1]}</p>`));
  concepts.forEach((c, i) => {
    const parts = chunks(c.html), tag = `Concept ${i + 1} of ${concepts.length}`;
    parts.forEach((p, k) => add('Learn', tag, 'concept', c.h + (parts.length > 1 ? `  (${k + 1}/${parts.length})` : ''), `<div class="prose">${p}</div>`));
    (c.formulas || []).forEach(f => add('Learn', f[1] || 'Formula', 'thm', f[1] || 'Formula', `<div class="texd" data-tex="${esc(f[0])}">${esc(f[0])}</div>`));
    (c.call || []).forEach(x => add('Learn', x[1], callKind(x[0]), x[1], `<div class="prose"><p>${x[2]}</p></div>`));
  });
  if (l.widget !== 'none') add('Try', 'Try it yourself', 'widget', 'Play with it', `${l.hint ? `<p class="mut">${esc(l.hint)}</p>` : ''}<div class="wgt" data-w="${l.widget}"></div>`, {widget: l.widget});
  l.examples.forEach((e, i) => add('Examples', `Example ${i + 1} of ${l.examples.length}`, 'ex', e.title,
    `<div class="d-prob">${e.problem}</div><ol class="d-steps">${e.steps.map(s => `<li class="frag">${s}</li>`).join('')}</ol><div class="d-ans frag"><span>Answer</span>${e.answer}</div>`));
  l.proofs.forEach(x => add('Learn', 'Proof', 'thm', x[0], `<div class="prose">${x[1]}</div>`));
  l.notes.forEach(x => add('Learn', 'Note', 'note', x[0], `<div class="prose">${x[1]}</div>`));
  l.traps.forEach((t, i) => add('Check', `Common mistake ${i + 1} of ${l.traps.length}`, 'trap', t[0], `<div class="prose"><p>${t[1]}</p></div>`));
  l.quick.forEach((q, i) => add('Check', `Quick check ${i + 1} of ${l.quick.length}`, 'quick', q[0],
    `<div class="check quick"><div class="qopts">${q[1].map((o, k) => `<button class="opt" data-k="${k}"><span class="k">${LET[k]}</span><span>${esc(o)}</span></button>`).join('')}</div><div class="fbq"></div></div>`, {q}));
  prac.forEach((q, i) => add('Practice', `GATE practice ${i + 1} of ${prac.length}`, 'prac', 'Solve it ' + (i + 1), '<div class="check"></div>', {pq: q, pi: i, pn: prac.length}));
  add('Wrap', 'Summary', 'sum', 'Cheat sheet', `<ul class="ticks">${l.summary.map(b => `<li class="frag">${b}</li>`).join('')}</ul>`);
  add('Wrap', 'Done', 'end', 'Lesson complete', '');
  return sl;
}

GP.deck = function (l, prac, ctx) {
  const {esc, $, $$, typeset, lessonDone, nextHref, ensureWidgets, stest, numbered} = ctx;
  const slides = build(l, prac, ctx), L = S().lessons[l.slug] || (S().lessons[l.slug] = {});
  let at = Math.min(Math.max(+L.slide || 0, 0), slides.length - 1); if (at >= slides.length - 1) at = 0;
  L.n = slides.length;
  const shown = slides.map(() => 0), els = new Map(), phases = [...new Set(slides.map(s => s.phase))];
  const resumed = at > 0;
  const html = `<div class="deck" id="deck" tabindex="-1">
    <div class="d-top"><a class="d-x" href="#/learn" aria-label="Close and go to the lesson list" title="Close (Esc)">✕</a>
      <div class="d-ttl"><b>${esc(l.title)}</b><span id="d-phase"></span></div>
      <button class="d-btn" id="d-out" title="Slide list (O)" aria-label="Slide list" aria-expanded="false">☰ Slides</button><button class="d-btn" id="d-page" title="Read it as one page">Page</button></div>
    <div class="d-seg" id="d-seg">${phases.map(p => `<span data-p="${p}" style="flex:${slides.filter(x => x.phase === p).length}" title="${p}"><i></i></span>`).join('')}</div>
    <div class="d-stage" id="d-stage"><div class="d-slide" id="d-slide"></div></div>
    <div class="d-nav"><button class="btn" id="d-prev">← Back</button><span class="d-count" id="d-count"></span><button class="btn pri" id="d-next">Next →</button></div>
    <div class="d-scrim" id="d-scrim" hidden></div><div class="d-outline" id="d-outline" hidden></div></div>`;

  function mount(s, i) {                                   // build a slide's DOM once and keep it, so answers and widgets persist
    const d = document.createElement('div'); d.className = 'sl k-' + s.kind;
    d.innerHTML = `<div class="sl-tag">${esc(s.tag)}</div><h2 class="sl-h">${s.kind === 'title' ? esc(s.title) : s.title}</h2><div class="sl-b">${s.html}</div>`;
    if (s.kind === 'quick') {
      const card = $('.quick', d), q = s.q;
      $$('.opt', card).forEach(b => b.onclick = () => {
        if (card.dataset.done) return; card.dataset.done = 1; const ok = +b.dataset.k === q[2]; L.qc = L.qc || {}; L.qc[i] = ok ? 1 : 0;
        $$('.opt', card).forEach((x, k) => { x.disabled = true; if (k === q[2]) x.classList.add('right'); else if (x === b) x.classList.add('wrong'); });
        $('.fbq', card).innerHTML = `<div class="fb ${ok ? 'ok' : 'no'}"><p><b class="${ok ? 'ok' : 'no'}">${ok ? 'Correct' : 'Not quite'}</b></p><p>${esc(q[3])}</p></div>`; GP.save(); sync(); });
    }
    if (s.kind === 'prac') GP.mountQ($('.check', d), s.pq, {src: 'lesson', label: `Question ${s.pi + 1} of ${s.pn}`, onDone: ok => { L.pc = L.pc || {}; L.pc[s.pi] = ok ? 1 : 0; GP.save(); }});
    if (s.kind === 'end') {
      const qc = Object.values(L.qc || {}), good = qc.filter(Boolean).length;
      d.querySelector('.sl-b').innerHTML = `<div class="d-end"><div class="d-emoji">🎉</div><p class="d-big">${esc(l.title)} — finished.</p>
        ${qc.length ? `<p class="mut">Quick checks: ${good} of ${l.quick.length} right on the first try.</p>` : ''}${Object.keys(L.pc || {}).length ? `<p class="mut">Practice round: ${Object.values(L.pc).filter(Boolean).length} of ${prac.length} correct.</p>` : ''}
        <div class="d-acts">${stest ? `<a class="btn" href="#/test/${stest.id}">${S().done[stest.id] ? 'Retake the test' : 'Take the sub-chapter test'}</a>` : ''}
        <a class="btn" href="#/learn">All lessons</a>${nextHref ? `<a class="btn pri" href="${nextHref[0]}">Next: ${esc(nextHref[1])} →</a>` : ''}</div>
        <button class="d-again" id="d-restart">Review this lesson again</button></div>`;
      $('#d-restart', d).onclick = () => go(0);
    }
    return d;
  }
  function frags(d) { return $$('.frag', d); }
  function paint(d, n) { frags(d).forEach((f, k) => f.classList.toggle('on', k < n)); }
  function sync() {
    const s = slides[at], last = at === slides.length - 1, more = shown[at] < s.frags;
    $('#d-count').textContent = `${at + 1} / ${slides.length}`;
    $$('#d-seg span').forEach(sp => { const idx = slides.map((x, k) => x.phase === sp.dataset.p ? k : -1).filter(k => k >= 0), done = idx.filter(k => k <= at).length; sp.firstChild.style.width = (100 * done / idx.length) + '%'; sp.classList.toggle('cur', slides[at].phase === sp.dataset.p); });
    $('#d-phase').textContent = s.phase;
    $('#d-prev').disabled = at === 0 && !shown[0];
    const nx = $('#d-next'); nx.disabled = last; nx.textContent = more ? 'Next ↓' : s.kind === 'sum' ? 'Finish →' : 'Next →';
    $$('.d-outline li', document).forEach((li, k) => li.classList.toggle('on', k === at));
  }
  function show(i, dir) {
    at = i; const s = slides[i], st = $('#d-slide');
    let d = els.get(i); if (!d) { d = mount(s, i); els.set(i, d); }
    if (dir < 0) shown[i] = s.frags;                           // coming back: everything already revealed
    paint(d, shown[i]); st.replaceChildren(d); st.classList.remove('from-r', 'from-l'); void st.offsetWidth; st.classList.add(dir < 0 ? 'from-l' : 'from-r');
    $('#d-stage').scrollTop = 0; typeset(d);
    if (s.widget && !d.dataset.w) { d.dataset.w = 1; ensureWidgets().then(() => { const f = window.LW_W && window.LW_W[s.widget], el = $('.wgt', d); f ? f(el) : el.innerHTML = '<p class="mut">This tool is not available.</p>'; typeset(el); }).catch(console.error); }
    if (s.kind === 'end' && !lessonDone(l.slug)) { L.done = today(); const cr = l.credits || 20; S().credits += cr; S().days[today()] = (S().days[today()] || 0) + cr; toast('Lesson complete: +' + cr + ' credits'); GP.chrome(); }
    L.slide = i; GP.save(); sync();
  }
  const go = (i, dir) => show(Math.max(0, Math.min(slides.length - 1, i)), dir == null ? (i < at ? -1 : 1) : dir);
  function next() {
    const s = slides[at];
    if (shown[at] < s.frags) { shown[at]++; paint(els.get(at), shown[at]); const f = frags(els.get(at))[shown[at] - 1]; f && f.scrollIntoView({block: 'nearest', behavior: 'smooth'}); sync(); return; }
    if (at < slides.length - 1) go(at + 1, 1);
  }
  const prev = () => { if (at > 0) go(at - 1, -1); };

  GP.after = v => {
    const root = $('#deck', v); root.focus();
    $('#d-next', v).onclick = next; $('#d-prev', v).onclick = prev;
    $('#d-page', v).onclick = () => { S().readPage = 1; GP.save(); GP.route(); };
    const out = $('#d-outline', v);
    out.innerHTML = '<div class="d-oh"><b>Slides</b><button class="d-btn" id="d-oc" aria-label="Close slide list">✕ Close</button></div><ul>' + slides.map((s, i) => `<li data-i="${i}"><span class="ph">${esc(s.phase)}</span>${(s.title || '').replace(/<[^>]+>/g, '')}</li>`).join('') + '</ul>';
    const scrim = $('#d-scrim', v), toggle = () => { out.hidden = !out.hidden; scrim.hidden = out.hidden; $('#d-out', v).setAttribute('aria-expanded', !out.hidden); if (!out.hidden) { const on = $('li.on', out); on && on.scrollIntoView({block: 'center'}); } };
    $('#d-out', v).onclick = toggle;
    $$('li', out).forEach(li => li.onclick = () => { toggle(); go(+li.dataset.i); });
    $('#d-oc', v).onclick = toggle; scrim.onclick = toggle;
    const key = e => {
      if (!document.getElementById('deck') || /INPUT|TEXTAREA|SELECT/.test((e.target.tagName || '')) || e.ctrlKey || e.metaKey || e.altKey) return;
      if (['ArrowRight', 'PageDown', 'Enter', ' '].includes(e.key) && !/BUTTON|A/.test(e.target.tagName)) { e.preventDefault(); next(); }
      else if (['ArrowLeft', 'PageUp', 'Backspace'].includes(e.key)) { e.preventDefault(); prev(); }
      else if (e.key === 'Home') go(0); else if (e.key === 'End') go(slides.length - 1);
      else if (e.key === 'o' || e.key === 'O') toggle();
      else if (e.key === 'Escape') { if (!out.hidden) toggle(); else location.hash = '#/learn'; }
    };
    if (window._deckKey) document.removeEventListener('keydown', window._deckKey); window._deckKey = key; document.addEventListener('keydown', key);
    let x0 = null, y0 = 0; const stg = $('#d-stage', v);
    stg.addEventListener('touchstart', e => { x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; }, {passive: true});
    stg.addEventListener('touchend', e => { if (x0 == null) return; const dx = e.changedTouches[0].clientX - x0, dy = e.changedTouches[0].clientY - y0; x0 = null; if (Math.abs(dx) > 60 && Math.abs(dx) > 1.5 * Math.abs(dy)) (dx < 0 ? next : prev)(); }, {passive: true});
    show(at, 1); if (resumed) toast('Resumed at slide ' + (at + 1));
  };
  return html;
};
})();
