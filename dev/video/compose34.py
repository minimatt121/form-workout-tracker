# Puts the rec34.py clips into one captioned 1080x1920 video. App served on :8765 (for the fonts). Usage: VID=dir compose34.py out.mp4 [shots.json]
import base64, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from playwright.sync_api import sync_playwright
D = os.environ.get('VID', '/tmp/vid34'); OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else D + '/fitkada.mp4'
HERE = os.path.dirname(os.path.abspath(__file__)); LOGO = open(HERE + '/../../assets/logo/logo-on-dark.svg').read()
X, Y, W, H = 194, 372, 693, 1500
SHOTS = [
    ('intro', None, 'What’s new in FitKada', '', ''),
    ('plan', 'WHAT CHANGED', 'A plan for the whole week', 'New users pick a ready-made week, or build their own.', 1.25),
    ('sets', 'WHAT CHANGED', 'A different weight for each set', '60, then 70, then 80 kg. Optional on any exercise.', 1.2),
    ('fixed', 'WHAT CHANGED', 'Removing exercises works', 'No more getting stuck on save. Undo if you slip.', 1.2),
    ('pick', 'IMPROVED', 'Tap to add an exercise', 'Search or browse by muscle. Less typing.', 1.2),
    ('week', 'IMPROVED', 'See which days are done', 'Finished days get a tick in My week.', 1),
    ('rest', 'IMPROVED', 'Rest days keep your streak', 'And you can see what’s on next.', 1),
    ('feed', 'IMPROVED', 'Friends see every set', 'Shared posts used to show only the top set.', 1.1),
    ('next', 'STILL TO IMPROVE', 'What’s next', '', ''),
]
NEXT = [('Test on real iPhones and Androids', 'So far it has only been tested on a computer'), ('Password reset emails', 'Needs an email service set up'), ('Workout reminders', 'A nudge on training days'), ('App Store and Google Play', 'Needs the store accounts and signing')]
if len(sys.argv) > 2: J = json.load(open(sys.argv[2])); SHOTS, NEXT = J['shots'], J['next']  # texts for a later version
CSS = ''.join("@font-face{font-family:I;src:url(http://localhost:8765/fonts/inter-latin-%d-normal.woff2) format('woff2');font-weight:%d}" % (w, w) for w in (500, 600, 700, 800)) + """
*{box-sizing:border-box}html,body{margin:0;width:1080px;height:1920px;overflow:hidden;font-family:I,sans-serif}
body{background:radial-gradient(900px 700px at 80% 10%,rgba(45,230,197,.20),transparent 60%),radial-gradient(800px 800px at 0% 100%,rgba(60,110,255,.22),transparent 60%),#081420;color:#f2f5f0}
.cap{position:absolute;left:70px;right:70px;top:66px}.k{display:inline-block;font-weight:700;font-size:26px;color:#04211b;background:#2de6c5;border-radius:999px;padding:8px 20px}
h1{margin:18px 0 8px;font-weight:800;font-size:60px;line-height:1.05;letter-spacing:-.02em;white-space:nowrap}p{margin:0;font-weight:500;font-size:32px;line-height:1.3;color:#b3bfc0}
.ph{position:absolute;left:%dpx;top:%dpx;width:%dpx;height:%dpx;border-radius:62px;background:#22313c;box-shadow:0 30px 80px rgba(0,0,0,.6)}
.pc{position:absolute;left:40px;top:560px;width:1000px;border-radius:28px;box-shadow:0 0 0 3px #34464f,0 30px 80px rgba(0,0,0,.6)}
.mid{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:56px;text-align:center}.mid svg{width:760px;height:auto}.mid h1{font-size:72px;margin:0}
.nx{position:absolute;left:70px;right:70px;top:430px}.nx div{padding:44px 0;border-top:2px solid rgba(255,255,255,.14)}.nx b{display:block;font-size:48px;font-weight:700;letter-spacing:-.01em;margin-bottom:10px}
""".replace('%dpx;top:%dpx;width:%dpx;height:%dpx', '%dpx;top:%dpx;width:%dpx;height:%dpx' % (X - 12, Y - 12, W + 24, H + 24))
os.chdir(D)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); pg = b.new_page(viewport={'width': 1080, 'height': 1920}); pg.goto('http://localhost:8765/privacy.html')
    for n, k, t, sub, _ in SHOTS:
        head = '<div class="cap"><span class="k">%s</span><h1>%s</h1><p>%s</p></div>' % (k, t, sub)
        body = '<div class="mid">%s<h1>%s</h1></div>' % (LOGO, t) if n == 'intro' else head + '<div class="nx">' + ''.join('<div><b>%s</b><p>%s</p></div>' % tuple(x) for x in NEXT) + '</div>' if n == 'next' else head + '<img class="pc" src="data:image/png;base64,%s">' % base64.b64encode(open(D + '/computer.png', 'rb').read()).decode() if n == 'computer' else head + '<div class="ph"></div>'
        pg.set_content('<style>' + CSS + '</style>' + body); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(250); pg.screenshot(path='cap_%s.png' % n)
        assert pg.evaluate("[...document.querySelectorAll('h1')].every(e=>e.scrollWidth<=1080-(e.closest('.cap')?140:0))"), t
    pg.set_viewport_size({'width': W, 'height': H}); pg.set_content('<body style="margin:0;background:#000"><div style="width:%dpx;height:%dpx;border-radius:50px;background:#fff"></div>' % (W, H)); pg.screenshot(path='mask.png'); b.close()
ENC = ['-r', '30', '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-threads', '2']

def seg(s):
    n, sp = s[0], s[4]; fade = lambda d: 'fade=t=in:st=0:d=0.25:color=0x081420,fade=t=out:st=%.2f:d=0.25:color=0x081420' % (d - .25)
    if not sp:
        d = 2.6 if n == 'intro' else 7 if n == 'next' else 4.5
        c = ['-loop', '1', '-t', str(d), '-i', 'cap_%s.png' % n, '-vf', 'fps=30,' + fade(d)]
    else:
        j = json.load(open(n + '.json')); f = j['frames']; ts = [t for t, _ in f] + [j['end']]
        L = [(fn, min(ts[i + 1] - ts[i], 2.4) / sp) for i, (_, fn) in enumerate(f)]
        d = sum(x for _, x in L)
        if d < 4.2: L[-1] = (L[-1][0], L[-1][1] + 4.2 - d); d = 4.2
        open('l_%s.txt' % n, 'w').write(''.join("file '%s'\nduration %.4f\n" % x for x in L) + "file '%s'\n" % L[-1][0])
        c = ['-loop', '1', '-i', 'cap_%s.png' % n, '-f', 'concat', '-safe', '0', '-i', 'l_%s.txt' % n, '-loop', '1', '-i', 'mask.png', '-filter_complex',
             '[1:v]fps=30,scale=%d:%d:flags=lanczos,format=rgba[s];[2:v]scale=%d:%d,format=gray[m];[s][m]alphamerge[a];[0:v]fps=30[b];[b][a]overlay=%d:%d,%s[v]' % (W, H, W, H, X, Y, fade(d)), '-map', '[v]', '-t', '%.2f' % d]
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + c + ENC + ['s_%s.mp4' % n], check=True); return n, round(d, 1)
with ThreadPoolExecutor(3) as ex: print(*ex.map(seg, SHOTS))
open('all.txt', 'w').write(''.join("file 's_%s.mp4'\n" % s[0] for s in SHOTS))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'all.txt', '-c', 'copy', '-movflags', '+faststart', OUT], check=True); print(OUT)
