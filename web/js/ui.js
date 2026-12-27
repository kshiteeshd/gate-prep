/* GATE Prep v4.1 — interface rewritten from scratch.
   Principle: one screen = one job. Lists drill down (subject → module → lessons); nothing nests more than one level on a page. */
'use strict';
(() => {
const V = GP.views, S = () => GP.S, H = () => GP.h;
const clean = n => String(n || '').replace(/^\d+(\.\d+)*\.?\s+/, '');
const daysTo = d => Math.ceil((new Date(d + 'T00:00:00') - new Date(today() + 'T00:00:00')) / 864e5);
const doneToday = () => Object.values(S().lessons).filter(l => l.done === today()).length;
const bar = p => `<span class="u-bar"><i style="width:${Math.max(0, Math.min(100, Math.round(p)))}%"></i></span>`;
const chev = '<span class="u-chev">›</span>';

/* a "group" is what a page can hold: a module for the rewritten subjects, a chapter for the older ones */
function groups(sub) {
  const ls = GP.lessonsOf(sub), numbered = ls.some(l => l.section);
  const keys = [...new Set(ls.map(l => numbered ? l.section : l.ch_no))];
  return {numbered, list: keys.map((k, i) => {
    const mine = ls.filter(l => (numbered ? l.section : l.ch_no) === k), chs = [...new Set(mine.map(l => l.ch_no))].map(n => ({n, name: clean(mine.find(l => l.ch_no === n).chapter), lessons: mine.filter(l => l.ch_no === n)}));
    return {i, name: numbered ? clean(k) : clean(mine[0].chapter), lessons: mine, chapters: chs};
  })};
}
const topicsOf = sub => { const sec = {}; GP.lessonsOf(sub).forEach(l => { if (!(l.topic in sec)) sec[l.topic] = l.section || ''; }); return GP.subj(sub).topics.map((t, i) => ({t, i, sec: sec[t] || ''})); };
const lessonRow = (l, nl) => { const L = S().lessons[l.slug] || {}, dn = H().lessonDone(l), pr = !dn && L.slide > 0 && L.n ? `slide ${L.slide + 1} of ${L.n}` : '';
  return `<a class="u-row" href="#/lesson/${l.slug}" data-q="${esc((l.title + ' ' + l.chapter).toLowerCase())}"><span class="u-dot ${dn ? 'done' : pr ? 'part' : ''}">${dn ? '✓' : ''}</span>
    <span class="u-t"><b>${esc(l.title)}</b><span>${l.minutes} min${pr ? ' · ' + pr : ''}${l.widget !== 'none' ? ' · interactive' : ''}</span></span>
    <span class="u-go ${nl && nl.slug === l.slug ? 'now' : ''}">${dn ? 'Watch again' : pr ? 'Resume' : nl && nl.slug === l.slug ? 'Up next' : ''}</span>${chev}</a>`; };
const head = (title, sub, right = '') => `<div class="u-head"><div><h1>${esc(title)}</h1>${sub ? `<p>${sub}</p>` : ''}</div>${right}</div>`;
const back = (href, label) => `<a class="u-back" href="${href}">← ${esc(label)}</a>`;
const stat = (n, l, href) => `<${href ? 'a href="' + href + '"' : 'div'} class="u-stat"><b>${n}</b><span>${l}</span></${href ? 'a' : 'div'}>`;

/* ---------- Home ---------- */
V.home = async () => {
  const sub = S().subject, sj = GP.subj(sub), due = GP.dueIds().length, run = H().running(), nl = H().nextLesson(sub), w = H().weakest(sub);
  const solved = S().cnt[today()] || 0, plan = [];
  if (run) plan.push({k: 'resume', t: run.title, m: 'Your answers are saved' + (run.endAt ? ' and the clock is running' : ''), b: 'Resume', h: run.href});
  if (due) plan.push({k: 'review', t: `Review ${due} question${due > 1 ? 's' : ''}`, m: 'Missed questions return after 1, 3, 7 and 21 days', b: 'Start', h: '#/review'});
  if (nl) { const L = S().lessons[nl.slug] || {}, dt = doneToday() > 0;
    plan.push({k: 'lesson', t: dt ? `${doneToday()} lesson${doneToday() > 1 ? 's' : ''} finished today` : nl.title, m: dt ? `Next: ${nl.title}` : `${sj.name} · ${L.slide > 0 && L.n ? `slide ${L.slide + 1} of ${L.n}` : nl.minutes + ' min'}`, b: dt ? 'Next' : L.slide > 0 ? 'Continue' : 'Start', h: '#/lesson/' + nl.slug, done: dt}); }
  if (w) plan.push({k: 'drill', t: `Drill ${w.t}`, m: w.n >= 3 ? `${w.acc}% so far, your weakest chapter` : '10 questions, instant feedback', b: 'Drill', h: `#/drill/${sub}/${w.i}`, done: solved >= GOAL});
  const first = plan.find(x => !x.done), ex = S().exam ? daysTo(S().exam) : null;
  GP.after = v => { const e = $('#setexam', v); e && (e.onclick = () => GP.examSheet()); };
  return `<div class="page u-page">
   <p class="u-eyebrow">${esc(sj.name)} · ${new Date().toLocaleDateString(undefined, {weekday: 'long', day: 'numeric', month: 'long'})}</p>
   ${first ? `<div class="u-hero"><span class="u-kicker">${{resume: 'Pick up where you stopped', review: 'Due today', lesson: 'Up next', drill: 'Practice'}[first.k]}</span><h1>${esc(first.t)}</h1><p>${esc(first.m)}</p><a class="u-cta" href="${first.h}">${esc(first.b)} →</a></div>`
     : `<div class="u-hero calm"><span class="u-kicker">All done</span><h1>That's today.</h1><p>Everything planned is finished. Rest, or practise a little more.</p><a class="u-cta" href="#/practice">Practice →</a></div>`}
   <div class="u-card"><div class="u-card-h">Today's plan</div>${plan.map(x => `<a class="u-row ${x.done ? 'done' : ''}" href="${x.h}"><span class="u-dot ${x.done ? 'done' : ''}">${x.done ? '✓' : ''}</span><span class="u-t"><b>${esc(x.t)}</b><span>${esc(x.m)}</span></span><span class="u-go now">${esc(x.b)}</span>${chev}</a>`).join('')}</div>
   <div class="u-stats">${stat(GP.streak(), 'day streak')}${stat(solved + '/' + GOAL, 'solved today')}${ex === null ? `<a class="u-stat" id="setexam"><b>＋</b><span>Set exam date</span></a>` : `<a class="u-stat" id="setexam"><b>${Math.max(ex, 0)}</b><span>days to exam</span></a>`}</div></div>`;
};

/* ---------- Learn ---------- */
V.learn = async p => {
  const sub = S().subject, sj = GP.subj(sub), ls = GP.lessonsOf(sub);
  if (!ls.length) return `<div class="page u-page">${head(sj.name, 'Lessons for this subject are on the way.')}<a class="u-cta solid" href="#/practice">Practise it now →</a></div>`;
  const G = groups(sub), nl = H().nextLesson(sub), nd = ls.filter(H().lessonDone).length, kind = G.numbered ? 'module' : 'chapter';
  if (p[2] === 'g') {
    const g = G.list[+p[3]]; if (!g) return `<div class="page u-page">${back('#/learn', sj.name)}${head('Not found', '')}</div>`;
    const d = g.lessons.filter(H().lessonDone).length;
    return `<div class="page u-page">${back('#/learn', sj.name)}${head(g.name, `${d} of ${g.lessons.length} lessons done`)}${bar(pct(d, g.lessons.length))}
      ${g.chapters.map(c => `<div class="u-sec">${g.chapters.length > 1 ? `<h2>${esc(c.name)}</h2>` : ''}<div class="u-card">${c.lessons.map(l => lessonRow(l, nl)).join('')}</div></div>`).join('')}</div>`;
  }
  const L0 = nl && S().lessons[nl.slug] || {};
  GP.after = v => { const q = $('#lq', v); q.oninput = () => { const w = q.value.toLowerCase().trim().split(/\s+/).filter(Boolean), res = $('#lres', v);
    $('#lgroups', v).hidden = !!w.length; res.hidden = !w.length; if (!w.length) return;
    const hit = ls.filter(l => w.every(x => (l.title + ' ' + l.chapter + ' ' + l.topic).toLowerCase().includes(x))).slice(0, 40);
    res.innerHTML = hit.length ? `<div class="u-card">${hit.map(l => lessonRow(l, nl)).join('')}</div>` : '<p class="u-none">No lesson matches.</p>'; }; };
  return `<div class="page u-page">${head(sj.name, `${ls.length} lessons · ${G.list.length} ${kind}s · about ${Math.round(ls.reduce((a, l) => a + l.minutes, 0) / 60)} hours`, `<div class="u-big"><b>${pct(nd, ls.length)}%</b><span>done</span></div>`)}
   ${nl ? `<a class="u-cont" href="#/lesson/${nl.slug}"><span class="u-t"><span class="u-kicker">${nd ? 'Continue' : 'Start here'}</span><b>${esc(nl.title)}</b><span>${esc(clean(nl.chapter))} · ${L0.slide > 0 && L0.n ? `slide ${L0.slide + 1} of ${L0.n}` : nl.minutes + ' min'}</span></span><span class="u-cta sm">${L0.slide > 0 ? 'Continue' : 'Start'} →</span></a>` : ''}
   <input id="lq" class="u-search" type="search" placeholder="Search lessons in ${esc(sj.name)}" autocomplete="off" aria-label="Search lessons">
   <div id="lres" hidden></div>
   <div id="lgroups"><div class="u-card">${G.list.map(g => { const d = g.lessons.filter(H().lessonDone).length;
     return `<a class="u-row big" href="#/learn/g/${g.i}"><span class="u-num">${g.i + 1}</span><span class="u-t"><b>${esc(g.name)}</b><span>${d} of ${g.lessons.length} lessons${G.numbered ? ' · ' + g.chapters.length + ' chapters' : ''}</span>${bar(pct(d, g.lessons.length))}</span>${chev}</a>`; }).join('')}</div></div></div>`;
};

/* ---------- Practice ---------- */
const topicCard = (sub, x, tests) => { const st = GP.topicStat(sub, x.t), dp = tests.filter(t => t.t === x.t).sort((a, b) => a.n - b.n);
  return `<div class="u-topic" data-q="${esc(x.t.toLowerCase())}"><div class="u-trow"><span class="u-t"><b>${esc(clean(x.t))}</b><span>${st.n ? st.acc + '% of ' + st.n + ' solved' : 'not started'}</span></span><a class="u-pill" href="#/drill/${sub}/${x.i}">Drill 10</a></div>${bar(st.acc || 0)}
    ${dp.length ? `<div class="u-chips">${dp.map(d => { const dn = S().done[d.id], rn = S().running[d.id]; return `<a class="u-chip ${dn ? 'done' : ''}" href="#/dpp/${d.id}">DPP ${d.n}${dn ? ' ✓' : rn ? ' …' : ''}</a>`; }).join('')}</div>` : ''}</div>`; };
V.practice = async p => {
  const sub = S().subject, sj = GP.subj(sub), tests = (await GP.tests()).filter(t => t.k === 'dpp' && t.s === sub), due = GP.dueIds().length, T = topicsOf(sub), secs = [...new Set(T.map(x => x.sec))], grouped = secs.length > 1;
  if (p[2] === 'g') { const sn = secs[+p[3]]; if (sn === undefined) return `<div class="page u-page">${back('#/practice', 'Practice')}${head('Not found', '')}</div>`;
    return `<div class="page u-page">${back('#/practice', 'Practice')}${head(clean(sn), `${T.filter(x => x.sec === sn).length} chapters`)}<div class="u-stack">${T.filter(x => x.sec === sn).map(x => topicCard(sub, x, tests)).join('')}</div></div>`; }
  const nextDue = Object.values(S().review).map(r => r.due).filter(d => d > today()).sort()[0];
  GP.after = v => { const q = $('#pq', v); q.oninput = () => { const w = q.value.toLowerCase().trim(), res = $('#pres', v); $('#pmain', v).hidden = !!w; res.hidden = !w; if (!w) return;
    const hit = T.filter(x => x.t.toLowerCase().includes(w)).slice(0, 30); res.innerHTML = hit.length ? `<div class="u-stack">${hit.map(x => topicCard(sub, x, tests)).join('')}</div>` : '<p class="u-none">No chapter matches.</p>'; }; };
  return `<div class="page u-page">${head('Practice', esc(sj.name))}
   <div class="u-review"><span class="u-t"><b>${due ? `${due} question${due > 1 ? 's' : ''} due for review` : 'No reviews due'}</b><span>${due ? 'A few minutes now saves a re-read later.' : nextDue ? 'Next on ' + nextDue : 'Questions you miss come back here.'}</span></span>${due ? '<a class="u-cta sm" href="#/review">Review →</a>' : ''}</div>
   <input id="pq" class="u-search" type="search" placeholder="Search chapters" autocomplete="off" aria-label="Search chapters"><div id="pres" hidden></div>
   <div id="pmain">${grouped ? `<div class="u-card">${secs.map((sn, i) => { const ts = T.filter(x => x.sec === sn), st = ts.map(x => GP.topicStat(sub, x.t)), n = st.reduce((a, s) => a + s.n, 0), c = st.reduce((a, s) => a + s.c, 0);
      return `<a class="u-row big" href="#/practice/g/${i}"><span class="u-num">${i + 1}</span><span class="u-t"><b>${esc(clean(sn || 'Other'))}</b><span>${ts.length} chapters · ${n ? pct(c, n) + '% of ' + n + ' solved' : 'not started'}</span>${bar(n ? pct(c, n) : 0)}</span>${chev}</a>`; }).join('')}</div>`
     : `<div class="u-stack">${T.map(x => topicCard(sub, x, tests)).join('')}</div>`}</div></div>`;
};

/* ---------- Tests ---------- */
V.tests = async p => {
  const sub = S().subject, sj = GP.subj(sub), all = await GP.tests(), ls = GP.lessonsOf(sub), st = all.filter(t => t.s === sub && ['sect', 'chap', 'sub'].includes(t.k));
  const mine = all.filter(t => t.s === sub && (t.k === 'small' || t.k === 'sfull')), mocks = all.filter(t => t.k === 'full'), numbered = ls.some(l => l.section), secs = [...new Set(ls.map(l => l.section))];
  const tname = x => x.replace(/^Section test · \d+\.\s*(.*)$/, '$1 · module test').replace(/^Chapter \d+ test · \d+(\.\d+)*\.?\s*(.*)$/, '$2 · chapter test').replace(/^\d+(\.\d+)+\s+/, '');
  const row = t => { const dn = S().done[t.id], rn = S().running[t.id];
    return `<a class="u-row" href="#/test/${t.id}"><span class="u-t"><b>${esc(tname(t.ti))}</b><span>${t.q.length} questions · ${t.m >= 60 ? (t.m / 60) + ' h' : t.m + ' min'}${dn ? ` · best ${dn.best} of ${dn.max}` : ''}${rn ? ' · in progress' : ''}</span></span><span class="u-go now">${rn ? 'Resume' : dn ? 'Retake' : 'Start'}</span>${chev}</a>`; };
  if (p[2] === 'g') { const sn = secs[+p[3]]; if (sn === undefined) return `<div class="page u-page">${back('#/tests', 'Tests')}${head('Not found', '')}</div>`;
    const sls = ls.filter(l => l.section === sn), stt = st.find(t => t.k === 'sect' && t.n === +p[3] + 1);
    return `<div class="page u-page">${back('#/tests', 'Tests')}${head(clean(sn), 'Module test, chapter tests and sub-chapter tests')}
     ${stt ? `<div class="u-sec"><h2>Whole module</h2><div class="u-card">${row(stt)}</div></div>` : ''}
     ${[...new Set(sls.map(l => l.ch_no))].map(n => { const cls = sls.filter(l => l.ch_no === n), ct = st.find(t => t.k === 'chap' && t.t === cls[0].topic), subs = cls.map(l => st.find(t => t.id === 'sub-' + l.slug)).filter(Boolean);
       return `<div class="u-sec"><h2>${esc(clean(cls[0].chapter))}</h2><div class="u-card">${ct ? row(ct) : ''}${subs.map(row).join('')}</div></div>`; }).join('')}</div>`; }
  const tab = S().tab.tests || 'sub', hist = S().tests.slice().reverse().slice(0, 15);
  GP.after = v => { $$('.u-tabs button', v).forEach(b => b.onclick = () => { S().tab.tests = b.dataset.t; GP.save(); GP.route(); }); const d = $('#dry', v); d && (d.onchange = e => { S().dry = e.target.checked; GP.save(); }); };
  let body;
  if (tab === 'mock') body = `<p class="u-note">Full GATE CS papers: 65 questions, 3 hours, negative marking.</p><div class="u-card">${mocks.map(row).join('')}</div>`;
  else if (tab === 'hist') body = `<div class="u-card">${hist.map(h => `<a class="u-row" href="#/result/${S().tests.indexOf(h)}"><span class="u-t"><b>${esc(h.title)}</b><span>${h.when}${h.dry ? ' · dry run' : ''}</span></span><span class="u-score">${(+h.score).toFixed(1)} / ${h.max}</span>${chev}</a>`).join('') || '<p class="u-none">No attempts yet.</p>'}</div>`;
  else body = `${st.length && numbered ? `<div class="u-sec"><h2>By module</h2><p class="u-note">Each module, chapter and sub-chapter has its own timed test.</p><div class="u-card">${secs.map((sn, i) => { const ts = st.filter(t => ls.some(l => l.section === sn && (t.id === 'sub-' + l.slug || (t.k === 'chap' && t.t === l.topic)) ) || (t.k === 'sect' && t.n === i + 1)), dn = ts.filter(t => S().done[t.id]).length;
      return `<a class="u-row big" href="#/tests/g/${i}"><span class="u-num">${i + 1}</span><span class="u-t"><b>${esc(clean(sn))}</b><span>${dn} of ${ts.length} tests taken</span>${bar(pct(dn, ts.length))}</span>${chev}</a>`; }).join('')}</div></div>` : ''}
     <div class="u-sec"><h2>Full ${esc(sj.name)} tests</h2><div class="u-card">${mine.map(row).join('') || '<p class="u-none">No full tests for this subject yet.</p>'}</div></div>`;
  return `<div class="page u-page">${head('Tests', esc(sj.name))}
   <div class="u-tabs">${[['sub', sj.name], ['mock', 'GATE mocks'], ['hist', 'History']].map(([k, n]) => `<button data-t="${k}" class="${tab === k ? 'on' : ''}">${esc(n)}</button>`).join('')}</div>
   <label class="u-check"><input type="checkbox" id="dry" ${S().dry ? 'checked' : ''}><span><b>Exam-day dry run</b><span>Hides topic and difficulty tags and the per-question timer, like the real exam.</span></span></label>${body}</div>`;
};

/* ---------- Progress ---------- */
V.progress = async () => {
  const st = S(), sub = st.subject, sj = GP.subj(sub);
  const sstat = code => { const ls = GP.lessonsOf(code), d = ls.filter(H().lessonDone).length, a = Object.entries(st.acc).filter(([k]) => k.startsWith(code + '|')).reduce((x, [, v]) => [x[0] + v[0], x[1] + v[1]], [0, 0]);
    const lp = ls.length ? pct(d, ls.length) : 0, ap = a[0] ? pct(a[1], a[0]) : null; return {d, n: ls.length, ready: a[0] >= 10 ? Math.round(.4 * lp + .6 * ap) : null}; };
  const rows = GP.meta.subjects.map(s => ({s, ...sstat(s.code)}));
  const weak = sj.topics.map((t, i) => ({t, i, ...GP.topicStat(sub, t)})).filter(x => x.n >= 3).sort((a, b) => a.acc - b.acc).slice(0, 3);
  const dayv = [...Array(7)].map((_, k) => { const d = new Date(Date.now() - (6 - k) * 864e5); return {l: 'SMTWTFS'[d.getDay()], v: st.days[iso(d)] || 0, now: k === 6}; }), mx = Math.max(1, ...dayv.map(x => x.v));
  const tot = Object.values(st.acc).reduce((x, v) => [x[0] + v[0], x[1] + v[1]], [0, 0]);
  GP.after = v => $$('[data-sub]', v).forEach(a => a.onclick = () => { st.subject = a.dataset.sub; GP.save(); GP.chrome(); location.hash = '#/learn'; });
  return `<div class="page u-page">${head('Progress', '')}
   <div class="u-stats">${stat(GP.streak(), 'day streak')}${stat(st.solved, 'solved')}${stat(tot[0] ? pct(tot[1], tot[0]) + '%' : '—', 'accuracy')}${stat(st.credits, 'credits')}</div>
   <div class="u-sec"><h2>Readiness</h2><p class="u-note">40% lessons finished + 60% accuracy. Shows after 10 answers in a subject.</p>
    <div class="u-card">${rows.map(r => `<a class="u-row" data-sub="${r.s.code}"><span class="u-t"><b>${esc(r.s.name)}${r.s.code === sub ? ' <em>current</em>' : ''}</b>${bar(r.ready === null ? 0 : r.ready)}</span><span class="u-score">${r.ready === null ? `${r.d} of ${r.n} lessons` : r.ready + '%'}</span>${chev}</a>`).join('')}</div></div>
   <div class="u-sec"><h2>Work on next · ${esc(sj.name)}</h2><div class="u-card">${weak.length ? weak.map(x => `<a class="u-row" href="#/drill/${sub}/${x.i}"><span class="u-t"><b>${esc(clean(x.t))}</b><span>${x.acc}% of ${x.n} solved</span></span><span class="u-go now">Drill 10</span>${chev}</a>`).join('') : '<p class="u-none">Solve a few questions here and the chapters that need work will show up.</p>'}</div></div>
   <div class="u-sec"><h2>Last 7 days</h2><div class="u-card u-pad"><div class="u-week">${dayv.map(x => `<span class="${x.now ? 'now' : ''}"><i style="height:${Math.max(4, 100 * x.v / mx)}%" title="${x.v} credits"></i><em>${x.l}</em></span>`).join('')}</div></div></div></div>`;
};
})();
