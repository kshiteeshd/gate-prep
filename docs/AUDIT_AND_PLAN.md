# GATE Prep — audit and plan (v3.6.0)

Findings come from reading the code, the built data and the running app. Not yet measured: real-device performance, screen-reader behaviour and anything on iOS.

## 1. Where the platform stands

| Subject | Lessons | Questions | Structure | Lesson depth (avg examples / interactive) |
|---|---|---|---|---|
| Databases | 89 | 5,558 | 14 modules / 70 chapters (new) | 4.1 / 9 of 89 |
| Operating Systems | 78 | 5,617 | 7 modules / 35 chapters (new) | 3.0 / 0 of 78 |
| Engineering Maths | 64 | 4,703 | 4 sections (new) | 6.0 / 13 of 64 |
| Algorithms | 51 | 2,129 | flat, 7 topics (old) | 2.0 / 9 of 51 |
| Programming & DS | 57 | 1,957 | flat, 7 topics (old) | 2.1 / 12 of 57 |
| Computer Networks | 28 | 1,499 | flat, 7 topics (old) | 2.0 / 3 of 28 |
| General Aptitude | 26 | 1,180 | flat, 4 topics (old) | 1.3 / 0 of 26 |
| Computer Org. & Arch. | 22 | 1,124 | flat, 5 topics (old) | 1.9 / 2 of 22 |
| Digital Logic | 22 | 867 | flat, 4 topics (old) | 1.8 / 4 of 22 |
| Theory of Computation | 23 | 746 | flat, 4 topics (old) | 1.7 / 3 of 23 |
| Compiler Design | 25 | 733 | flat, 5 topics (old) | 1.7 / 4 of 25 |

Main gap: only 3 of 11 subjects have been rewritten into section → chapter → sub-chapter lessons with verified question engines. The other 8 still use the first-generation lessons: 1.3–2.1 worked examples each, one-line chapter overviews next to "part 1/2/3" lessons that overlap them, and question pools of 700–2,100.

## 2. Findings by area

### Home
- One "next action" card, three "Also" links and four numbers. No picture of the whole journey.
- It cannot say "slide 12 of 30" for a lesson in progress, because the slide count isn't in the lesson index.
- Does not use the user's weak topics, due reviews or exam date beyond the single next action.

### Navigation and chrome
- Five tabs plus a subject drop-down. The subject switch changes everything silently; the page title does not say which subject you are in on Practice or Tests.
- Search (Ctrl+K) lists every lesson title but has no results for questions or concepts.
- No `aria-` attributes in core, runner or views, so screen-reader users get unlabelled buttons and no live regions for feedback.
- The mobile tab bar is fine, but the "Back" button and breadcrumb differ between pages.

### Learn (lesson list and lessons)
- The list is long and flat for the 8 old subjects: 51 Algorithms lessons appear as a chapter overview followed by "1 · …", "2 · …" parts that repeat it.
- Filter tabs are All / To do / Finished only. No per-chapter progress ring, no "continue where you left off" at the top.
- The new slide player is the main reading mode. Open items: slides are not yet checked in all 8 themes, long concepts can split awkwardly, and 8 practice questions run back to back.
- Interactive tools exist for only about 12% of lessons (OS has none), though OS scheduling, paging, deadlock and page-replacement are ideal for them.
- Lesson text is static HTML. No diagrams, so the picture-heavy topics (pipelines, ER diagrams, B+ trees, automata) rely on words.

### Practice (DPPs, drills, review)
- Instant-feedback runner and spaced review work. Review is shared across subjects.
- A topic row for each of 70 DBMS chapters makes the Practice page very long. No collapse, no search, no "weakest first".
- "Drill 10" is fixed. No choice of difficulty, count or question type.
- Wrong answers go to review, but there is no "why was I wrong" tag (concept, calculation, careless) and no notes or bookmarks.

### Tests
- Lists are flat: Full Test 01–04, Small Test 01…, with no grouping by section, chapter or sub-chapter in the list, although the tests are built that way.
- Results page shows score and answers. Missing: time per question, topic breakdown against the average, and a "redo only the wrong ones" action.
- No full-length GATE mock that mixes subjects with the real paper's weightage; the "full" tests are per subject.

### Progress and analytics
- Shows solved, accuracy, lessons done, credits, streak, a 5-week activity grid and a topic heat-map.
- The lessons counter is global (1/485) rather than for the chosen subject.
- No trend over time, no time-spent tracking, no readiness score per subject, no exam-date countdown and no "what to study this week" plan.

### Content and quality
- Verified engines exist for DBMS, OS, Maths and the new query-cost library. The 8 old subjects have fewer engines and no audit script like `audit_dbms.py` / `audit_os.py`.
- Past-paper questions are local only and cover CS (350), GA (303), DBMS (48) and OS (51); the remaining subjects rely on generated questions.
- The lesson checker reports 2,141 warnings (mostly short lessons, no proofs or notes). They are not errors but show where depth is thin.
- Hashing page warns that fewer than 3 practice questions show, although 130 exist; cause not found.

### UI and design
- Eight themes and text-size/density controls are good. The deck uses the same variables, so theme coverage should be checked, mainly the two dark themes.
- Typography and colour coding for definitions, mistakes and examples are consistent in the page view and now carried into slides.
- No empty-state or celebration moments outside the end-of-lesson slide.

### Platform, offline and data
- A service worker serves from cache and refreshes in the background, which is good, but the first load downloads up to 22 MB of data with no progress indicator.
- Desktop and web share one app; progress is in localStorage plus SQLite on desktop. Export/import exists. No automatic backup file and no sync between devices.
- Releases are manual (build, robocopy, commit, push). There is no automated test run on push.

## 3. Plan

### Phase 1 — finish the learning experience (highest value)
1. **Slide polish.** Check all 8 themes and tablet size; add a short break card before the practice run; let practice questions be skipped to the summary; save per-slide time.
2. **Slide count in the index** so Home and Learn can show "slide 12 of 30" and a progress ring per chapter.
3. **Visuals.** Add inline SVG diagrams to the slide player for the highest-weight topics: ER symbols, B+ tree split, schedule graphs, process states, pipelines, automata.
4. **Interactive tools for OS** (scheduling Gantt, page replacement, banker's algorithm, paging address translation). The verified OS engines in `content/oslib.py` can drive them.

### Phase 2 — rewrite the remaining 8 subjects the same way
Order by GATE weight and current weakness: Algorithms, Programming & DS, Computer Networks, COA, TOC, Digital Logic, Compiler Design, General Aptitude.
For each: roadmap → sections/chapters/sub-chapters, merged overview and part lessons, new lessons with 3+ verified examples, question engines, an audit script, structured section/chapter/sub-chapter tests, PYQ remap, and progress migration.

### Phase 3 — Home, Learn and navigation
1. **Home:** continue card with slide position, today's plan (due reviews + next lesson + one drill), weakest chapters, exam countdown.
2. **Learn:** collapsible modules, a ring per chapter, "continue" pinned at the top, and a search box that filters this subject.
3. **Navigation:** show the subject name in every page header, make Back consistent, extend search to concepts and question text, add aria labels and keyboard focus rings.

### Phase 4 — Practice, Tests and Analytics
1. **Practice:** collapse chapters by module, "weakest first" sort, custom drills (count, difficulty, type), bookmarks and a one-line note per question, mistake tags.
2. **Tests:** group tests by section/chapter/sub-chapter, redo-wrong action, per-question time and topic breakdown, and a mixed-subject GATE mock with the real weightage and the two-section structure.
3. **Progress:** per-subject lesson count, accuracy trend line, time spent, readiness per subject, weekly plan and a weekly summary card.

### Phase 5 — Platform and quality
1. Data loading: show progress on first load, split the question files by chapter so lessons load only what they need.
2. Automatic local backup of progress; optional export reminder.
3. Add a one-command release script and a test run (lesson check, audits, widget tests, a headless slide smoke test over all lessons) before every push.
4. Accessibility pass: labels, live regions for answer feedback, reduced-motion respect (already in the slide player), contrast check on all themes.

## 4. Suggested order

1. Phase 1 items 1–2, then Phase 3 Home and Learn (small, visible).
2. Phase 2 starting with Algorithms and Programming & DS.
3. Phase 4 Tests and Progress alongside Phase 2.
4. Phase 5 as a background track; the release script first.
