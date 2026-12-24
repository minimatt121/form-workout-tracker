#!/bin/bash
# Puts the test files where the scripts expect them and serves the app on :8765. Run from the repo root.
mkdir -p /tmp/bh/app /tmp/bh/t /tmp/social /tmp/demo /tmp/gym
cp index.html phone.html sw.js manifest.webmanifest privacy.html support.html icon* apple-touch-icon.png favicon-32.png supabase.js 591.supabase.js /tmp/bh/app/; cp -r fonts /tmp/bh/app/
cp dev/t/*.py /tmp/bh/t/; cp dev/mock.js dev/mock-state.js /tmp/bh/; cp dev/video/mock-social.js /tmp/social/mock.js
cp dev/video/demo_rec.py /tmp/demo/rec.py; cp dev/video/rec.py dev/video/compose.py /tmp/gym/
pkill -f "http.server 8765"; (cd /tmp/bh/app && nohup python3 -m http.server 8765 >/dev/null 2>&1 &)
echo "ready: python3 /tmp/bh/t/t23.py"
