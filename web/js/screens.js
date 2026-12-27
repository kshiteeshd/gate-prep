/* GATE Prep v4 — Today (home), Learn map, Practice and Progress. Replaces the first-generation screens in views.js. */
'use strict';
(() => {
const V = GP.views, S = () => GP.S, H = () => GP.h;
const ring = (p, label = '') => `<span class="ring" style="--p:${Math.round(p)}" data-t="${esc(label)}"><b>${Math.round(p)}</b></span>`;
const daysTo = iso0 => Math.ceil((new Date(iso0 + 'T00:00:00') - new Date(today() + 'T00:00:00')) / 864e5);
const doneToday = () => Object.values(S().lessons).filter(l => l.done === today()).length;

/* ---------- Today ---------- */
V.home = async () => {
  const sub = S().subject, sj = GP.subj(sub), due = GP.dueIds().length, run = H().running(), nl = H().nextLesson(sub), w = H().weakest(sub);
  const solved = S().cnt[today()] || 0, plan = [];
  if (run) plan.push({k: 'resume', t: run.title, m: 'Your answers are saved' + (run.endAt ? ' and the clock is running' : ''), b: 'Resume', h: run.href, done: false});
  if (due) plan.push({k: 'review', t: `Review ${due} due question${due > 1 ? 's' : ''}`, m: 'Spaced review: missed questions return after 1, 3, 7 and 21 days', b: 'Start review', h: '#/review', done: false});
  if (nl) { const L = S().lessons[nl.slug] || {}, started = L.slide > 0;
    const dt = doneToday() > 0;
    plan.push({k: 'lesson', t: dt ? `${doneToday()} lesson${doneToday() > 1 ? 's' : ''} finished today` : nl.title, m: dt ? `Next: ${nl.title}` : `${sj.name} · ${nl.chapter} · ` + (started && L.n ? `slide ${L.slide + 1} of ${L.n}` : `${nl.minutes} min`), b: started ? 'Continue' : 'Start lesson', h: '#/lesson/' + nl.slug, done: dt}); }
  if (w) plan.push({k: 'drill', t: `Drill: ${w.t}`, m: w.n >= 3 ? `${w.acc}% accuracy so far, your weakest chapter` : 'Ten questions with instant feedback', b: 'Drill 10', h: `#/drill/${sub}/${w.i}`, done: solved >= GOAL});
  const first = plan.find(x => !x.done), left = plan.filter(x => !x.done).length;
  const ex = S().exam ? daysTo(S().exam) : null;
  return `<div class="page today">
   <div class="eyebrow">${esc(sj.name)} · ${new Date().toLocaleDateString(undefined, {weekday: 'long', day: 'numeric', month: 'long'})}</div>
   ${first ? `<div class="hero"><div class="eyebrow">${first.k === 'resume' ? 'Pick up where you stopped' : first.k === 'review' ? 'Due today' : first.k === 'lesson' ? 'Up next' : 'Practice'}</div><h1 class="h1">${esc(first.t)}</h1><p>${esc(first.m)}</p><a class="btn pri big" href="${first.h}">${esc(first.b)} →</a></div>`
     : `<div class="hero"><div class="eyebrow">All done</div><h1 class="h1">You're done for today</h1><p>Everything planned is finished. Rest, or keep going with a drill.</p><a class="btn big" href="#/practice">Practice more →</a></div>`}
   <div class="plan"><div class="eyebrow" style="margin-bottom:var(--s1)">Today's plan · ${left ? left + ' to go' : 'complete'}</div>
    ${plan.map(x => `<a class="prow ${x.done ? 'done' : ''}" href="${x.h}"><span class="tick">${x.done ? '✓' : ''}</span><span><b>${esc(x.t)}</b><span class="sm mut">${esc(x.m)}</span></span><span class="link">${x.done ? (x.k === 'lesson' ? 'Next →' : 'Again') : esc(x.b)}</span></a>`).join('')}</div>
   <div class="foot"><span><b>${GP.streak()}</b> day streak</span><span><b>${solved}</b>/${GOAL} solved today</span>${ex === null ? '<a class="link" id="setexam">Set exam date</a>' : `<a class="link" id="setexam" title="Change exam date"><b>${ex > 0 ? ex : 0}</b> day${ex === 1 ? '' : 's'} to the exam</a>`}</div></div>`;
};
GP.afterHome = v => { const e = $('#setexam', v); e && (e.onclick = () => GP.examSheet()); };

/* ---------- Learn: collapsible map ---------- */
V.learn = async () => {
  const sub = S().subject, sj = GP.subj(sub), ls = GP.lessonsOf(sub), f = S().tab.learn || 'all', open = S().tab.lo = S().tab.lo || {};
  if (!ls.length) return `<div class="page"><h1 class="h1">${esc(sj.name)}</h1><p class="mut" style="margin-top:var(--s2)">Lessons for this subject are on the way. You can already practise it.</p><p style="margin-top:var(--s2)"><a class="btn pri" href="#/practice">Go to practice →</a></p></div>`;
  const done = l => H().lessonDone(l.slug), nl = H().nextLesson(sub), nd = ls.filter(done).length, numbered = ls.some(l => l.section);
  const keep = l => f === 'all' || !done(l);
  const lrow = (c, l) => { const L = S().lessons[l.slug] || {}, pr = !done(l) && L.slide > 0 && L.n ? `slide ${L.slide + 1}/${L.n}` : '';
    return `<a class="lrow" href="#/lesson/${l.slug}" data-q="${esc((l.title + ' ' + l.chapter).toLowerCase())}"><span class="dot ${done(l) ? 'done' : ''}">${done(l) ? '✓' : ''}</span>
      <span><b>${numbered ? `<span class="num">${c.n}.${l.no}</span> ` : ''}${esc(l.title)}</b><span class="sm mut">${l.minutes} min${pr ? ' · ' + pr : ''}${l.widget !== 'none' ? ' · interactive' : ''}</span></span>
      <span class="go ${nl && nl.slug === l.slug ? 'now' : ''}">${done(l) ? '↺' : pr ? 'Resume' : nl && nl.slug === l.slug ? 'Next' : '→'}</span></a>`; };
  const chapters = [...new Set(ls.map(l => l.ch_no))].map(n => { const all = ls.filter(l => l.ch_no === n); return {n, name: all[0].chapter, section: all[0].section || '', all, ls: all.filter(keep)}; });
  const isOpen = (key, has) => key in open ? open[key] : has;
  const chap = c => { if (!c.ls.length) return ''; const d = c.all.filter(done).length, key = sub + ':c' + c.n, has = nl && c.all.some(l => l.slug === nl.slug);
    return `<details class="grp ch" data-k="${key}" ${isOpen(key, has) ? 'open' : ''}><summary>${ring(pct(d, c.all.length))}<span class="gt"><b>${numbered && !/^\d/.test(c.name) ? c.n + '. ' : ''}${esc(c.name)}</b><span class="sm mut">${d}/${c.all.length} done</span></span></summary>${c.ls.map(l => lrow(c, l)).join('')}</details>`; };
  let body;
  if (numbered) body = [...new Set(chapters.map(c => c.section))].map((sn, i) => { const cs = chapters.filter(c => c.section === sn), all = cs.flatMap(c => c.all), d = all.filter(done).length, key = sub + ':s' + i, has = nl && all.some(l => l.slug === nl.slug);
      if (!cs.some(c => c.ls.length)) return '';
      return `<details class="grp sec" data-k="${key}" ${isOpen(key, has) ? 'open' : ''}><summary>${ring(pct(d, all.length))}<span class="gt"><b>${esc(sn)}</b><span class="sm mut">${cs.length} chapters · ${d}/${all.length} done</span></span></summary>${cs.map(chap).join('')}</details>`; }).join('');
  else body = chapters.map(chap).join('');
  const L0 = nl && S().lessons[nl.slug] || {};
  return `<div class="page"><div class="lhd"><div><h1 class="h1">${esc(sj.name)}</h1><p class="mut sm">${ls.length} ${numbered ? 'sub-chapters' : 'lessons'} · about ${Math.round(ls.reduce((a, l) => a + l.minutes, 0) / 60)} hours</p></div>${ring(pct(nd, ls.length), 'overall')}</div>
   ${nl ? `<a class="cont" href="#/lesson/${nl.slug}"><span><span class="eyebrow">${nd ? 'Continue' : 'Start here'}</span><b>${esc(nl.title)}</b><span class="sm mut">${esc(nl.chapter)} · ${L0.slide > 0 && L0.n ? `slide ${L0.slide + 1} of ${L0.n}` : nl.minutes + ' min'}</span></span><span class="btn pri">${L0.slide > 0 ? 'Continue' : 'Start'} →</span></a>` : ''}
   <div class="lbar"><input id="lq" type="search" placeholder="Find a lesson in ${esc(sj.name)}" autocomplete="off" aria-label="Find a lesson"><span class="seg">${[['all', 'All'], ['todo', 'To do']].map(([k, n]) => `<button data-f="${k}" class="${f === k ? 'on' : ''}">${n}</button>`).join('')}</span></div>
   <div id="lmap">${body || '<p class="mut" style="margin-top:var(--s3)">Everything here is finished.</p>'}</div><p class="mut" id="lnone" hidden style="margin-top:var(--s3)">No lesson matches.</p></div>`;
};
GP.afterLearn = v => {
  $$('.seg button', v).forEach(b => b.onclick = () => { S().tab.learn = b.dataset.f; GP.save(); GP.route(); });
  $$('details.grp', v).forEach(d => d.addEventListener('toggle', () => { if (!d.dataset.q) { S().tab.lo[d.dataset.k] = d.open; GP.save(); } }));
  const q = $('#lq', v);
  q.oninput = () => { const w = q.value.toLowerCase().trim().split(/\s+/).filter(Boolean); let n = 0;
    $$('.lrow', v).forEach(r => { const ok = !w.length || w.every(x => r.dataset.q.includes(x)); r.hidden = !ok; n += ok; });
    $$('details.grp', v).slice().reverse().forEach(d => { const has = !!$$('.lrow:not([hidden])', d).length; d.hidden = !has; if (w.length) { d.dataset.q = 1; d.open = has; } else { delete d.dataset.q; d.open = S().tab.lo[d.dataset.k] !== undefined ? S().tab.lo[d.dataset.k] : d.open; } });
    $('#lnone', v).hidden = !w.length || n > 0; };
};

/* ---------- Practice: grouped, searchable ---------- */
V.practice = async () => {
  const sub = S().subject, sj = GP.subj(sub), tests = (await GP.tests()).filter(t => t.k === 'dpp' && t.s === sub), due = GP.dueIds().length;
  const by = [0, 1, 2, 3].map(i => Object.values(S().review).filter(r => r.stage === i));
  const nextDue = Object.values(S().review).map(r => r.due).filter(d => d > today()).sort()[0];
  const secOf = {}; GP.lessonsOf(sub).forEach(l => { if (!(l.topic in secOf)) secOf[l.topic] = l.section || ''; });
  const trow = (t, i) => { const st = GP.topicStat(sub, t), dp = tests.filter(x => x.t === t).sort((a, b) => a.n - b.n);
    return `<div class="trw" data-q="${esc(t.toLowerCase())}"><div class="row sp wrap" style="gap:var(--s1) var(--s2)"><div style="min-width:0"><b>${esc(t)}</b><div class="sm mut">${st.n ? st.acc + '% of ' + st.n + ' solved' : 'not started'}</div></div><a class="btn sm" href="#/drill/${sub}/${i}">Drill 10</a></div>
      <div class="bar" style="margin:var(--s1) 0"><i style="width:${st.acc || 0}%"></i></div>
      ${dp.length ? `<div class="chips">${dp.map(d => { const dn = S().done[d.id], rn = S().running[d.id]; return `<a class="chip ${dn ? 'done' : ''}" href="#/dpp/${d.id}" title="${dn ? 'best ' + dn.best + '/' + dn.max : rn ? 'in progress' : '30 questions'}">DPP ${d.n}${dn ? ' ✓' : rn ? ' …' : ''}</a>`; }).join('')}</div>` : ''}</div>`; };
  const rows = sj.topics.map((t, i) => [t, i]), secs = [...new Set(rows.map(([t]) => secOf[t] || ''))], grouped = secs.length > 1;
  const body = grouped ? secs.map((sn, k) => { const rs = rows.filter(([t]) => (secOf[t] || '') === sn), n = rs.reduce((a, [t]) => a + GP.topicStat(sub, t).n, 0);
      return `<details class="grp sec" ${k === 0 ? 'open' : ''}><summary><span class="gt"><b>${esc(sn || 'Other')}</b><span class="sm mut">${rs.length} chapters${n ? ' · ' + n + ' solved' : ''}</span></span></summary>${rs.map(([t, i]) => trow(t, i)).join('')}</details>`; }).join('')
    : rows.map(([t, i]) => trow(t, i)).join('');
  GP.after = v => { const q = $('#pq', v); q.oninput = () => { const w = q.value.toLowerCase().trim(); $$('.trw', v).forEach(r => r.hidden = !!w && !r.dataset.q.includes(w)); $$('details.grp', v).forEach(d => { const has = !!$$('.trw:not([hidden])', d).length; d.hidden = !has; if (w) d.open = has; }); }; };
  return `<div class="page"><h1 class="h1">Practice</h1><p class="mut" style="margin-top:var(--s1)">${esc(sj.name)} · spaced review is shared across all subjects</p>
   <div class="revcard"><div><b>${due ? `${due} question${due > 1 ? 's' : ''} due for review` : 'Nothing due'}</b><div class="sm mut">${due ? 'A few minutes now saves a re-read later.' : nextDue ? 'Next on ' + nextDue : 'Questions you miss will appear here.'}</div></div>${due ? '<a class="btn pri" href="#/review">Review →</a>' : ''}</div>
   <div class="tiers sm">${STEPS.map((d, i) => `<div class="${by[i].some(r => r.due <= today()) ? 'due' : ''}"><b>${by[i].length}</b>every ${d} day${d > 1 ? 's' : ''}</div>`).join('')}</div>
   <div class="lbar"><input id="pq" type="search" placeholder="Find a chapter" autocomplete="off" aria-label="Find a chapter"></div>${body}</div>`;
};

/* ---------- Progress: decisions, not decoration ---------- */
V.progress = async () => {
  const st = S(), sub = st.subject, sj = GP.subj(sub);
  const sstat = code => { const ls = GP.lessonsOf(code), d = ls.filter(l => H().lessonDone(l)).length, a = Object.entries(st.acc).filter(([k]) => k.startsWith(code + '|')).reduce((x, [, v]) => [x[0] + v[0], x[1] + v[1]], [0, 0]);
    const lp = ls.length ? pct(d, ls.length) : 0, ap = a[0] ? pct(a[1], a[0]) : null; return {d, n: ls.length, lp, ap, an: a[0], ready: a[0] >= 10 ? Math.round(.4 * lp + .6 * ap) : null}; };
  const rows = GP.meta.subjects.map(s => ({s, ...sstat(s.code)}));
  const weak = sj.topics.map((t, i) => ({t, i, ...GP.topicStat(sub, t)})).filter(x => x.n >= 3).sort((a, b) => a.acc - b.acc).slice(0, 3);
  const dayv = [...Array(7)].map((_, k) => { const d = new Date(Date.now() - (6 - k) * 864e5); return {l: 'SMTWTFS'[d.getDay()], v: st.days[iso(d)] || 0, now: k === 6}; }), mx = Math.max(1, ...dayv.map(x => x.v));
  const tot = Object.values(st.acc).reduce((x, v) => [x[0] + v[0], x[1] + v[1]], [0, 0]);
  const now = new Date(), first = new Date(now.getTime() - 34 * 864e5); first.setDate(first.getDate() - ((first.getDay() + 6) % 7));
  const mxc = Math.max(1, ...Object.values(st.days)), cells = []; let d = new Date(first);
  while (d <= now) { const v = st.days[iso(d)] || 0; cells.push(`<i class="${v ? 'l' + (1 + Math.min(3, Math.floor(4 * v / (mxc + 1)))) : ''}" title="${iso(d)} · ${v} credits"></i>`); d = new Date(d.getTime() + 864e5); }
  GP.after = v => $$('[data-sub]', v).forEach(a => a.onclick = () => { st.subject = a.dataset.sub; GP.save(); GP.chrome(); location.hash = '#/learn'; });
  return `<div class="page"><h1 class="h1">Progress</h1>
   <div class="stats"><span><b>${GP.streak()}</b> day streak</span><span><b>${st.solved}</b> solved</span><span><b>${tot[0] ? pct(tot[1], tot[0]) + '%' : '—'}</b> accuracy</span><span><b>${st.credits}</b> credits</span></div>
   <h2 class="h2 sh">Readiness by subject</h2><p class="mut sm">40% lessons finished + 60% accuracy. Needs 10 answers in a subject to show.</p>
   <div class="rd">${rows.map(r => `<a class="rdr" data-sub="${r.s.code}"><span class="rn">${esc(r.s.name)}${r.s.code === sub ? ' <em>current</em>' : ''}</span><span class="rb"><i style="width:${r.ready === null ? 0 : r.ready}%"></i></span><span class="rv">${r.ready === null ? '<span class="mut">' + r.d + '/' + r.n + ' lessons</span>' : r.ready + '%'}</span></a>`).join('')}</div>
   <h2 class="h2 sh">Work on next · ${esc(sj.name)}</h2>
   ${weak.length ? weak.map(x => `<div class="wk"><span><b>${esc(x.t)}</b><span class="sm mut">${x.acc}% of ${x.n} solved</span></span><a class="btn sm" href="#/drill/${sub}/${x.i}">Drill 10</a></div>`).join('') : '<p class="mut">Solve a few questions in this subject and the chapters that need work will appear here.</p>'}
   <h2 class="h2 sh">Last 7 days</h2><div class="wkbar">${dayv.map(x => `<span class="${x.now ? 'now' : ''}"><i style="height:${Math.max(4, 100 * x.v / mx)}%" title="${x.v} credits"></i><em>${x.l}</em></span>`).join('')}</div>
   <details class="grp more"><summary><span class="gt"><b>Activity calendar and topic heat-map</b><span class="sm mut">for the details</span></span></summary>
    <div class="dow" style="margin-top:var(--s2)">${['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].map(x => `<span>${x}</span>`).join('')}</div><div class="cal">${cells.join('')}</div>
    <div class="heat" style="margin-top:var(--s3)">${GP.meta.subjects.map(s => `<div class="hr"><b>${esc(s.name)}</b><div class="hcs">${s.topics.map((t, i) => { const x = GP.topicStat(s.code, t); return `<a class="hc ${x.acc === null ? 'z' : x.acc < 40 ? 'b' : x.acc < 70 ? 'm' : 'g'}" href="#/drill/${s.code}/${i}" title="${esc(t)}">${esc(t.length > 26 ? t.slice(0, 25) + '…' : t)}${x.acc !== null ? ' · ' + x.acc + '%' : ''}</a>`; }).join('')}</div></div>`).join('')}</div></details></div>`;
};

/* post-render hooks for the screens above */
['home', 'learn'].forEach(n => { const f = V[n], hook = n === 'home' ? 'afterHome' : 'afterLearn'; V[n] = async p => { const h = await f(p); GP.after = v => GP[hook](v); return h; }; });
})();
