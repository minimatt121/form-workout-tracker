# Bug hunt: FitKada ("Form") web app + Android shell

Line numbers: `index.html` as of 24 Dec (3529 lines; rename not yet applied to it when read). Android files, sw.js and icons were being renamed by someone else during the hunt.
Tested in Chrome at 390x844 and 360x740, timezone Pacific/Auckland, with a stateful fake backend (`/tmp/hunt/t/*.py`, `*.out`). The live site and backend were never contacted. "Server" below means that fake backend, which assumes `workouts.id` is a primary key and a row can only be changed by its owner.

## Ranked findings

1. **CRITICAL - data loss / privacy - index.html:2192-2211 (`sync.full`) - REPRODUCED**
   Switching account clears the log in memory and writes the new owner straight away, but the phone's saved log is only rewritten after every download succeeds (2240). If the download fails or the app is closed in between, the phone holds person A's log labelled as person B's.
   Steps: Anna used the phone, signs out; Ben signs in while signal drops; Ben reopens the app. Result: Anna's workouts show as Ben's and are uploaded to Ben's account.
   Second form: when Anna returns, `form.backup.<Anna>` is deleted (2196) before her log is saved. A drop there permanently loses her unsynced workouts and uploads Ben's log to her account.
   Fix: save workouts, routines and pending together with the owner change, and delete the backup only after that save works.

2. **HIGH - data loss - index.html:2235-2238 + 1452-1466, 1569 - REPRODUCED**
   The setup wizard has no "I already have an account", and it adds a starter plan even if none is picked. On first sign-in the newer plan wins each shared day, and the result is pushed to the server.
   Steps: account has "My Real Push" on Mon/Wed/Fri; open the app on a new phone (or move from the website to the APK); tap Next through setup with Mon/Wed/Fri; sign in. Result on server: "Full body" Mon+Fri, "My Real Push" Wed only. (They alternate because line 2237 bumps the loser's timestamp mid-loop.) All devices get the mangled plan.
   Fix: offer sign-in on the first wizard screen, and let account routines beat an untouched `tpl` routine at first sync.

3. **HIGH - data loss (Android) - android/app/build.gradle, .github/workflows/android.yml - READ-ONLY**
   CI runs `assembleDebug` with no signing config or stored keystore, so each runner makes its own debug key. Android refuses to install an update signed with a different key.
   Steps: friend installs today's APK; you send a fixed one; install fails with "App not installed"; they uninstall first, which wipes everything not synced (body entries, photos, all logs if not signed in).
   Fix: keep one keystore in GitHub secrets, sign every build with it, and raise `versionCode` each time.

4. **HIGH - data loss (Android) - index.html:1202-1211 - READ-ONLY**
   "Save a backup file" uses a browser blob download. `exportData` has no phone-app branch (unlike the share card at 3123), and nothing in the Android project handles WebView downloads, so no file should be written. The app still says "Backup saved to your downloads."
   Steps: in the APK, Settings > Backup > Save; uninstall or change phone; there is no file. Confirm on a real phone.
   Fix: in the app, write with Filesystem and open the Share sheet; only report success when that resolves.

5. **HIGH - account access - index.html:1705-1748 - READ-ONLY (no reset code exists in the file)**
   There is no "Forgot password" anywhere. A friend who forgets it is locked out for good. Also, if email confirmation is on, Supabase answers a sign-up with an already-registered email without an error, so 1738 says "Check your email" and no email comes.
   Fix: add `resetPasswordForEmail`, a set-new-password screen, and "Already have an account? Sign in" wording.

6. **HIGH - sync - index.html:2158-2163, 2174 - REPRODUCED (depends on the server rule noted above)**
   One workout the server refuses for ownership blocks all syncing for good. "violates row-level security" is not matched by the `BAD` pattern, so every flush stops there; later workouts, deletes and routines never upload, and nothing tells the user.
   Steps: restore a backup made under an old account into a new account, then log a workout. Result: nothing reaches the server and pending only grows.
   Fix: treat row-level-security errors per row (give the row a new id and retry, or skip it), and show "not backed up yet".

7. **HIGH - stale screen - index.html:3514, 3523 - REPRODUCED**
   Nothing redraws when the day changes. Phones keep the app in memory overnight.
   Steps: open Thursday evening, reopen Friday morning. Result: Thursday's plan, streak and "Today" labels are still shown. The Log buttons use that old plan (2555), so the wrong exercises get logged.
   Fix: on `visibilitychange`, if `dayKey` changed, call `renderAll()`.

8. **HIGH - sync / offline - index.html:1689-1704, 2135, 2252 - REPRODUCED**
   If the app starts offline, it never recovers by itself. `me` stays empty, so the `online` event's flush does nothing.
   Steps: signed in, open the app with no signal in the gym, log a workout, regain signal. Result: nothing uploads, and Friends stays on "Could not load your feed" until Try again or a restart. With an expired session the same path leads to the sign-up form (read-only).
   Fix: call `loadMe(true)` on `online` and on becoming visible when `state` isn't `in`.

9. **MEDIUM - privacy - index.html:2100, 1814, 3277 - REPRODUCED**
   After sign-out, `#feed-top` still shows the previous person's crews, duels, nudges and invites above the sign-in form.
   Steps: Anna in a crew, signs out, Friends tab. Result: "Private crew..." still visible.
   Fix: empty `#feed-top` and reset crews/invites/duels/nudges/blocked on sign-out.

10. **MEDIUM - privacy - index.html:2192-2198, 2107 - REPRODUCED (body entry, name, live workout; photos and notes read-only)**
    Switching account swaps only workouts and routines. Ben sees Anna's bodyweight entry, "Hi, Anna", and her workout in progress, which would be saved as his. Deleting the account also leaves name, body entries and exercise notes behind, although the button promises to delete "the log on this phone".
    Fix: key these by owner and swap them too; clear them on account deletion.

11. **MEDIUM - sign-in - index.html:1735 - REPRODUCED in the client; the exact link shape is from knowledge of Supabase**
    `emailRedirectTo` ends in `#feed`, so the confirmation link should return as `#feed#access_token=...`. The bundled client cannot read that.
    Steps: open `/#feed#access_token=...` with the real supabase.js. Result: not signed in, and the token stays in the address bar. Without the extra `#feed` the same link signs in.
    Fix: redirect to `APP_URL` with no hash.

12. **MEDIUM - sign-out - index.html:2100 - REPRODUCED with the real client**
    Offline sign-out looks successful but isn't: the client returns an error, which is ignored, and keeps the session.
    Steps: turn off network, Sign out, reopen online. Result: signed in again. Matters on a shared phone.
    Fix: use `signOut({scope:'local'})` and check the error. This also stops sign-out logging out their other devices.

13. **MEDIUM - wrong content shared - index.html:1916 - REPRODUCED**
    The share sheet lists only the newest 40 entries. Sharing an older one silently selects the newest.
    Steps: open entry 50 in History > Share. Result: "Lift 1" is selected instead of "Lift 50", so Post shares the wrong workout.
    Fix: always include `preId` in the list.

14. **MEDIUM - data loss - index.html:805-810 - REPRODUCED**
    When storage is full the save fails but the app reports success; the only warning goes into `#err` on the Log form, which is often folded or on another page.
    Steps: fill storage, restore a 50-workout backup. Result: "Restored 50 workouts.", but the stored log is `[]`, so they vanish on reopening.
    Fix: have `save()` return success, and show a visible warning everywhere it is called.

15. **MEDIUM - data loss - index.html:2214, 1216-1229 - REPRODUCED**
    Restoring a workout you deleted earlier can be undone. Deleted ids are remembered on the server and removed again at the next start.
    Steps: signed in, delete a workout, restore it from a backup with no signal, reopen online. Result: "Restored 1 workout", then it is gone everywhere.
    Fix: give restored workouts a new id if theirs was deleted, or skip the filter for ids still in `pend.w`.

16. **MEDIUM - performance - index.html:2134, 2244 - REPRODUCED**
    Every imported entry rewrites the whole pending list to storage, so time grows with the square of the size. Longest freeze on a desktop CPU: 2,000 entries 0.6 s, 5,000 3.6 s, 10,000 14.5 s. A phone will be several times slower, even when signed out.
    Fix: batch it: mark all ids, then call `keep()` once.

17. **MEDIUM - offline - sw.js fetch handler - REPRODUCED**
    Network-first with no time limit. When the server accepts but doesn't answer (typical weak gym signal), the installed app shows a blank page; still nothing after 12 s although a full copy is cached. Fully offline works.
    Fix: fall back to the cache after about 3 s.

18. **MEDIUM - Android - index.html:724-730 - REPRODUCED with a stand-in for the phone plugin**
    The Back button ignores the setup wizard, so it closes the app from the "Plan your week" step instead of going back. The tour isn't handled either. On the website, Back changes the page behind an open sheet and leaves the sheet up (Edit sheet still open on My week).
    Fix: handle `.fm-welcome` and `.fm-tour` in the back handler; close sheets on `hashchange`.

19. **MEDIUM - sync between devices - index.html:2190, 1694, 2156 - REPRODUCED (no refresh); overwrite READ-ONLY**
    Changes from another device are fetched only once per app start. A workout logged on the website doesn't appear in an app that is already open. Uploads also overwrite without comparing times, so an older edit can replace a newer one.
    Fix: re-run the merge on becoming visible (at most every few minutes) and before uploading edits.

20. **MEDIUM - setup / restore - index.html:1225, 1567-1571 - REPRODUCED**
    (a) New phone: finish setup with a starter plan, then restore a backup. Result: "My plan" comes back with no days, because the starter plan already holds them. The backup's kg/lb setting is ignored as well.
    (b) "Redo the setup steps": unticking Tuesday changes nothing, and the final screen still shows the old plan on Tuesday.
    Fix: let restored routines replace untouched starter ones; apply day changes on redo.

21. **MEDIUM - sign-up - index.html:1740 - REPRODUCED**
    With a taken username the message is wiped at once by `render()`.
    Steps: sign up as "anna" when it exists. Result: an unexplained "Finish your profile" form still holding "anna". The account already exists by then.
    Fix: show the message after `render()` in `#p-msg`.

22. **MEDIUM - lost typing - index.html:1778, 1826 - REPRODUCED**
    Each feed refresh rebuilds every post, closing open comments and losing a half-written one. It happens a moment after opening Friends on a slow connection.
    Fix: skip or delay the redraw while a comment box is open, or restore its text.

23. **MEDIUM - privacy - index.html:1957-1960 - READ-ONLY**
    Photos are re-encoded, which drops location data. Videos are uploaded as the original file, and phone videos often contain GPS position. Friends who save one can see where it was filmed (often home).
    Fix: warn before posting a video, or strip the metadata.

24. **LOW - accessibility - index.html:1072-1077 (theme colours) - REPRODUCED (calculated)**
    White text on main buttons is hard to read in two light themes: Sunrise 3.4:1 falling to 2.2:1 across the button, Lagoon 3.2 to 2.1. The guideline is 4.5. Sunrise is the automatic theme for anyone choosing "Woman" in setup.
    Fix: dark `on-lime` text or a darker gradient for those two.

25. **LOW - smaller faults, grouped**
    - 1430: changing rounds while intervals run shows "Work - Round 4 of 2". REPRODUCED. Fix: lock the steppers while running.
    - 1333/1434: switching "Keep screen on" off mid-timer keeps the screen on. REPRODUCED. Fix: release when `cfg.awake` is false.
    - 791: "1,000" is read as 1, with no warning. REPRODUCED. Fix: reject a comma followed by three digits.
    - 2033, 2065: "Remove" friend acts on one tap; every other delete asks twice. READ-ONLY.
    - 3008, 2084: with no signal, a friend's page says "Profile not found" or stays on "Loading...", and search says "No one with that username yet". READ-ONLY.
    - 3256: a very long name runs out of its crew chip at 360px. REPRODUCED (screenshot `/tmp/hunt/t/s_feed.png`).
    - 990, 2971: "workouts" counts exercises, so one session of 5 exercises shows as 5 workouts. READ-ONLY.
    - sw.js activate: deletes every cache on the origin, including those of other apps under minimatt121.github.io. REPRODUCED.

## Before renaming or moving
- Keep the `form.*` storage keys, the `form-photos` database and `app:'form'` in backups. Renaming them loses friends' data.
- A new web address (STATUS.md mentions Netlify) starts with empty storage. Anyone not signed in loses their log unless they export first. Decide the address before sharing the link. `APP_URL` (1664) and Supabase's allowed redirect list must change with it.
- The Android id is now `com.peterdelafuente.fitkada`: it installs beside the old "Form" app and does not inherit its data.
- `sw.js` now lists `apple-touch-icon.png`, which is not committed yet. If any listed file is missing on the site, nothing is saved for offline use and no error shows (reproduced: 1 file cached instead of 14).
- "Form" still appears in index.html: title, brand marks, tour, invite text, share card, storage warning, import messages, backup and image file names.

## What the client assumes about the server
Tables: profiles, friendships, posts, likes, comments, workouts, routines, deleted_items, blocks, reports, crews, crew_members, duels, nudges. RPCs: search_profiles, crew_progress, duel_scores, delete_my_account. Bucket: photos.
These are filtered only in the page, so the server must enforce them too:
- `hidden = false` on friends' workouts, and the "friends can see my log" switch for workouts and routines (3010-3013).
- Friends-only reads: posts are fetched with no filter (1761), and blocked people's posts are hidden only on the phone (1765).
- `friendships.status = accepted` must be settable only by the person asked (2064); same for duels (3367) and crew invites (3375).
- Photo links must be granted only for posts the viewer may see (1775).

## Checked and fine
- HTML/script text in exercise, routine, person, crew, duel, post, caption and comment names: nothing ran, no page errors.
- 360x740: no sideways page scroll on any tab, friend profile, People, crew, share, edit, live or options sheet, even with 80-character names.
- Negative, zero, huge, decimal and emoji numbers are refused; "62,5" is read as 62.5; blank weight means bodyweight.
- NZ dates: day keys, week start, streaks, crew weeks and nudges use local dates; reading the code found no UTC or daylight-saving slip.
- Logging with 5,000-10,000 entries takes about 40 ms.
- Fully offline reopening works once all listed files are cached.
- Finishing a live workout with "tick all" works; Android `allowBackup` is off; iOS camera and photo permission texts exist.
- Not tested: a real phone, the real backend, a screen reader, and real Strong/Hevy files (their import code was only read).
