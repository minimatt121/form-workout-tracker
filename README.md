# FitKada: workout tracker

A phone-first workout tracker with a friends-only social side. Developed by Peter Dela Fuente.

- **Website / installable web app:** https://minimatt121.github.io/form-workout-tracker/
- **Back end:** Supabase project `form-workout-tracker` (Sydney). Database, logins and photo storage. Privacy is enforced by row level security: only accepted friends can see each other's posts and logs.

## What's in this repo
| Path | What it is |
|---|---|
| `index.html` | The whole app (HTML, CSS, JavaScript) |
| `supabase.js`, `591.supabase.js` | Supabase client library (bundled, no CDN) |
| `sw.js`, `manifest.webmanifest`, icons | Offline support and home-screen install |
| `privacy.html`, `support.html` | Pages the app stores require |
| `android/`, `ios/` | Native phone projects made by Capacitor |
| `capacitor.config.json` | Phone app settings (app ID, name, splash, status bar) |
| `assets/` | Source icon and splash images for the phone apps |
| `store/` | Store listing text and screenshots |
| `.github/workflows/android.yml` | Builds an Android test APK on every push |

## Get the Android test app
GitHub → **Actions** → latest **Android test build** → download **fitkada-android-test-apk** → unzip → open the `.apk` on an Android phone (allow "install unknown apps").

## Developing
- The website updates about a minute after a push to `main`.
- Phone apps: `npm install`, then `npm run sync` (copies the web app into `android/` and `ios/`). `npm run android` opens Android Studio. The iPhone app needs a Mac with Xcode: `npx cap open ios`.
- Bump `CACHE` in `sw.js` on each release so phones pick up the update.

## Features
Logging with personal bests, routines and weekly split, rest timer, kg/lb, themes, backup/restore, progress charts, shareable summary card, body tracking (on device), accounts and sync, friends, feed with photo/video posts, reactions, comments, tagging, crews with group streaks, duels, Spot me nudges, friend profiles with privacy controls, account deletion.
