// Copies the web app into www/, the folder Capacitor packages into the phone apps.
import { cpSync, mkdirSync, rmSync, existsSync } from 'node:fs';
const files = ['fonts', 'index.html', 'supabase.js', '591.supabase.js', 'manifest.webmanifest', 'icon.svg', 'icon-192.png', 'icon-512.png', 'apple-touch-icon.png', 'favicon-32.png', 'privacy.html', 'support.html'];
rmSync('www', { recursive: true, force: true });
mkdirSync('www');
for (const f of files) if (existsSync(f)) cpSync(f, "www/" + f, { recursive: true });
console.log('www/ ready with', files.length, 'files');
