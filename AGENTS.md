# FitKada — handoff for AI assistants (ChatGPT, Codex, Claude)

Read this first. It tells you how the project works so you can change it safely.

## What it is
"FitKada" (fit + barkada; called "Form" before 3.2) is a friends-first workout tracker. Owner: Peter Dela Fuente (NZ). Goal: App Store + Google Play release. Users are beginners, so keep every screen simple.

- Live app: https://minimatt121.github.io/form-workout-tracker/
- Repo: https://github.com/minimatt121/form-workout-tracker (public, branch `main`; pushing deploys via GitHub Pages)

## Stack
- **One file app**: `index.html` (~3000 lines, vanilla HTML/CSS/JS in one IIFE). No framework, no bundler.
- `sw.js` service worker: **bump `CACHE` name (e.g. `fitkada-v34` → `fitkada-v35`) on every release** or phones keep the old version.
- `supabase.js` (vendored client), backend = Supabase project `vbzvwvtgdbpndrowrwsh` (auth, feed, friends, crews, comments, storage). Only the public anon key is in the code; RLS protects data.
- Capacitor 8 wraps it for Android (`android/`) and iOS (`ios/`). `npm run build` copies to `www/`; `npm run sync` = build + `npx cap sync`.
- `privacy.html`, `support.html`, `store/` = store listing material.

## Pages (swipe or tab bar)
`PAGES = ['feed','log','week','timer','me']` → Friends, Log, My week, Timer, Me. Drag paging shows the next page while swiping.

## Key features (don't break)
- **Setup** wizard → optional "which describes you" picks default theme (m→steel, f→sunrise, x→midnight). Then a 7-step guided **tour** (`tour()`), stored `form.toured.v1`, replay in Settings.
- **Log page**: today's routine (`#today-sess`) ready to log. First time: sets prefilled, user enters reps + weight. After: last session's numbers prefill. `#sess-all` logs all ("Same as last time" / "with your changes"). Unlogged typed numbers saved in `form.sessdraft.v1`, keyed by exercise name, type and occurrence (not row position) with their unit; always go through `draftGet`/`draftRow`. Light themes: use `--acc-t` for accent-coloured text, `--lime` only for fills.
- **Calm layout (3.1), keep it this way**: one main button per screen; no subtitles; extras sit behind a tap. Today's exercises are one line each (`data-xo` opens the boxes, the round tick logs as shown). The quick form (`#form-tog`) folds when today has a plan. History is one line per exercise grouped by day (`histDays`), search and filters behind `#hist-tog`. Live workout shows one open exercise (`cur`), the rest are `.lv-shut`. My week is a 7-row list. Settings and all-time totals use `<details class="fm-foldd">`. Units go in the label (`flab`), never inside the box. Styles are in the "calm layer" block at the end of the CSS.
- **Weekly plans**: 8 ready-made splits (sources in `notes/splits-research.md`), chosen in setup or My week > Change plan. Every training day gets its own routine. `isStarter` must keep recognising old and new starter plans. Routine exercises may carry `setList`, `repsMax`, `restSec`, `holdSec`, `each` (checked in `cleanR`); chosen but unplanned days sit in `form.todo.v1`.
- **Plan rules (owner's choice)**: ready-made plans use 2 or 3 sets, never more, and 6 to 8 reps on big lifts. `fitEx`/`planEx` fit a session to 30, 45, 60, 90 or 120 minutes (`form.mins.v1`); `sessOf(id)` gives a routine as trained today, including the today-only time (`form.today.v1`). Always use `sessOf` for today's session. `OLD_PLANS` recognises untouched 3.3/3.4 plans.
- **Reminders** (`remind`): web push through the `remind` Edge Function (called by pg_cron every 5 minutes, table `reminders`), local notifications in the phone apps, or a calendar file without an account. The signing key lives only in `push_keys`; do not delete that row, or every phone must turn reminders on again.
- **Invite link**: `join/` is the page the owner sends to friends (video, install steps, chat preview picture). It is a plain page outside the app; update its video and `preview.jpg` when the look changes.
- **Phone first**: on a computer `index.html` sends people to `phone.html`, which shows the app inside a phone with a QR code (`?wide` skips it). Keep touch targets 44px. `dev/shots.py` makes the phone mockups to send the owner with the link.
- **Profile pictures** (`face`): a drawn face made on Me, stored as a short code (`profiles.avatar`, `form.avatar.v1`), never a photo or free text. Show people with `face.av(code, name)`, which falls back to their first letter. The order of the digits and of every list in `face` must not change, only grow, or saved faces change.
- **Weight per set**: one shared helper (`psHTML`, `psRead`) used by the plan editor, Edit workout, quick form and today's session.
- **Plan editor**: a refused save must never change `draft` without repainting; the name is always optional. Exercises come from one shared list (`exList`), inline under an empty name.
- **Streak**: `streakOf(workouts, routines)`; planned rest days never break it.
- **Live workout** (`live` module, `#live`): set-by-set logging, auto rest, warm-ups (`u`), plate calculator, live bests, weight suggestions, exercise library (`LIB_GROUPS`), swap/add/reorder. In-progress state in `form.live.v1`; per-exercise rest `form.rest.v1`, notes `form.exnotes.v1`. Entries may carry `setList: [{w:kg, r:reps, u?:1}]`; `sets/reps/weightKg` hold the working-set count and top set. Always use `wSets(w)`, `vol(w)`, `e1rm()` for maths.
- **Import**: Strong/Hevy CSV via `importCSV`.
- **Timer**: modes rest, interval, EMOM, stopwatch; presets; beeps, vibrate, wake lock; floating chip on other pages.
- **Themes**: 16, gradient vars `--grad-bg`, `--grad-acc`, patterns in `PAT`. Default Midnight.
- **Social**: feed, friends, comments, crews, block/report.
- Data lives in `localStorage` keys `form.*.v1`, synced to Supabase when signed in. **Never rename these keys, the `form-photos` database or `app: 'form'` in backups**: friends would lose their data.
- **Account switching**: `sync.switchOwner` swaps everything personal (`PRIVATE` + `LOGS`) in one step, then reloads. Add any new personal storage key to `PRIVATE`.
- **Logo**: `assets/logo/` (mark + wordmark, dark/light/one colour). An F whose two arms end in round heads: two friends side by side. In the app it is `.fm-brand-mark` and follows the theme.
- **Tests**: `bash dev/setup.sh`, then `python3 /tmp/bh/t/t26.py` (prints ok/FAIL; needs `pip install playwright`). Run t7 to t31 before a release.

## Rules
1. Keep it one file and dependency-free unless asked.
2. Validate new user input via `readField`; stored values via lenient `num()`.
3. Escape anything user-written before putting it in HTML.
4. Test on a phone-size viewport (390×844) with no console errors before pushing.
5. Bump `sw.js` cache, run `npm run build`, commit with a plain-English message, push to `main`.
6. Changed anything that talks to Supabase? Run `node dev/live/api.cjs` and `node dev/live/ui.cjs` (app served on :8765). They use throwaway accounts on the live project and delete them; the fake backend misses real database errors. Database changes are saved in `supabase/migrations/`.
7. After a change, show the owner what changed (screenshot or short video) — he doesn't want to click through himself.

## Open to-dos
- Support email for Apple listing.
- Password-reset emails to friends need an email service (custom SMTP) in Supabase.
- GitHub secrets `TEST_KEYSTORE_BASE64` and `TEST_KEYSTORE_PASSWORD`, so test APKs can update without uninstalling.
