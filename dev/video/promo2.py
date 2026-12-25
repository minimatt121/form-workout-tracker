# Builds promo 2 from rec_promo2.py clips. Usage: VID=clips SFX=folder-of-sounds promo2.py out.mp4 [--sheet out.png | --sound]
# Sounds: Mixkit free licence, not stored here because the licence does not allow sharing the raw files. The music is made below.
import base64, json, os, subprocess, sys, wave
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from playwright.sync_api import sync_playwright
D = os.environ['VID']; H = os.path.dirname(os.path.abspath(__file__)); ROOT = H + '/../..'; FPS = 30
T = dict(mia=4, ben=10, cheer=15, duel=18, crew=23, face=28, look=33, end=36); DUR = 42.0
J = lambda k: json.load(open(f'{D}/{k}.json'))['frames']
M = lambda k: json.load(open(f'{D}/{k}.marks.json'))
# clip: which part plays when, as (seconds into the scene, tap in the clip, offset). lift: the part of the screen that comes out, [x, y, w, h] on a 390 px phone.
SC = [dict(k='today', a=T['mia'], b=T['ben'], hue='#ff9d7a', cls='', name='Mia', line='Nurse. 30 minutes between shifts.', t='Plans that<br><i>fit your day.</i>', sub='Short on time? Two taps trim today’s workout.', map=[(0, 'go', -.2), (1.1, 'open', 0), (2.5, 'pick', 0)], lift=dict(t=2.9, r=[16, 112, 358, 160], y=915), pill=3.5, ptop=1390, ph=['55 → 30 min', '7 → 5 exercises']),
      dict(k='bench', a=T['ben'], b=T['cheer'], hue='#5aa9ff', cls='', name='Ben', line='First month. Chasing 62.5 kg.', t='Always know<br><i>what to beat.</i>', sub='It suggests your next weight.', map=[(0, 'go', 0), (1, 'up', 0), (2, 'tick', 0)], lift=dict(t=2.35, r=[16, 172, 358, 84], y=990), pill=2.75, ptop=1250, ph=['New personal best']),
      dict(k='react', a=T['cheer'], b=T['duel'], hue='#5aa9ff', cls='', name='Ben’s big day', line='Mia and Leo saw it first.', t='Friends who<br><i>cheer you on.</i>', sub='Share a workout. Get a reaction.', map=[(0, 'go', 0), (.7, 'react', 0), (1.4, 'muscle', 0)], lift=None),
      dict(k='duel', a=T['duel'], b=T['crew'], hue='#ffd166', cls='c', name='Ana vs Leo', line='Siblings. Both hate losing.', t='Challenge<br><i>a friend.</i>', sub='Most workouts, weight or minutes wins.', map=[(0, 'go', 0), (1.3, 'yes', 0), (3, 'later', 0)], lift=dict(t=2.1, r=[16, 76, 358, 104], y=960), pill=3.1, ptop=1270, ph=['A few days later…']),
      dict(k='crew', a=T['crew'], b=T['face'], hue='#2de6c5', cls='r', name='The Sunday Crew', line='3 workout days each, every week', t='One crew. <i>One streak.</i>', sub='It only grows when everyone shows up.', map=[(0, 'go', 0), (2, 'done', 0)], lift=dict(t=1, r=[16, 80, 358, 166], y=960, grow=[2.05, 190]), pill=2.4, ptop=1500, ph=['6 weeks strong']),
      dict(k='face', a=T['face'], b=T['look'], hue='#ffd166', cls='', name='Leo', line='Yep, that’s him.', t='Look like you,<br><i>not a letter.</i>', sub='Make your own face. No photo needed.', map=[(0, 'go', 0), (.55, 'open', 0)], lift=None),
      dict(k='look', a=T['look'], b=T['end'], hue='#c79bff', cls='r', name='Same app, your style', line='Pick the look that feels like you', t='Make it <i>yours.</i>', sub='16 themes', map=None, lift=None)]
S = lambda k: next(c for c in SC if c['k'] == k)['a']
HAPPY = [([0, 1, 2, 3], 2.0, 3.6), ([0], T['mia'] + 2.6, T['ben'] - .3), ([1], T['ben'] + 2.05, T['duel'] - .3), ([0, 3], T['cheer'] + .9, T['duel'] - .3), ([2], T['duel'] + 3.1, T['crew'] - .3), ([0, 1, 2, 3], T['crew'] + 2.1, T['face'] - .3), ([3], T['face'] + 3.8, T['look'] - .3), ([0, 1, 2, 3], T['end'] + .8, DUR)]
BUB = [(3, T['cheer'] + .6, T['duel'] - .35, '🔥'), (0, T['cheer'] + 1.5, T['duel'] - .35, '💪'), (3, T['duel'] + .5, T['duel'] + 2, '😤'), (2, T['duel'] + 1.3, T['duel'] + 2.8, '😎'), (2, T['duel'] + 3.2, T['crew'] - .35, '🏆'), (3, T['duel'] + 3.4, T['crew'] - .35, '😅')]
CONF = [(T['ben'] + 2.05, 540, 1050), (T['crew'] + 2.1, 540, 1050), (T['end'] + .1, 540, 580)]
HUE = [(-9, '#12b99c')] + [(c['a'], c['hue']) for c in SC] + [(T['end'], '#12b99c')]
TH = ('midnight', 'sunrise', 'grape', 'lagoon', 'inferno', 'steel')
def html():
    q = open(ROOT + '/phone.html').read(); i = q.index('<svg', q.index('Made for your phone')); q = q[i:q.index('</svg>', i) + 6]; s = ''
    for n, c in enumerate(SC):
        l = c['lift']; t = c['t'].replace('One crew. <i>', 'One crew.<br><i>').replace('Make it <i>', 'Make it<br><i>')
        s += f'<div class="s {c["cls"]}" id=s{n} style="--k:{c["hue"]}"><div class=nm><b>{c["name"]}</b><span>{c["line"]}</span></div><div class=t>{t}</div><div class=sub>{c["sub"]}</div><div class=st><div class=ph><canvas width=780 height=1688></canvas><div class=dim></div></div></div>'
        if l: s += f'<div class=lift><canvas width=1860 height={round(1860 * l.get("grow", l["r"][2:])[1] / l["r"][2])}></canvas></div><div class=pill style="top:{c["ptop"]}px">' + ''.join(f'<span>{x}</span>' for x in c['ph']) + '</div>'
        s += '</div>'
    h = open(H + '/promo2.html').read(); js = [dict(k=c['k'], a=c['a'], b=c['b'], lift=c['lift'], pill=c.get('pill')) for c in SC]
    for k, v in dict(SCENES=s, LOGO=open(ROOT + '/assets/logo/logo-on-dark.svg').read(), QR=q, SC=json.dumps(js), END=T['end'], T=json.dumps(T), HAPPY=json.dumps(HAPPY), BUB=json.dumps(BUB), CONF=json.dumps(CONF), HUE=json.dumps(HUE)).items(): h = h.replace(f'__{k}__', str(v))
    return h
def pics(t, C={}):  # the recorded picture each visible scene shows at video time t
    o = {}
    for n, c in enumerate(SC):
        if c['map'] and c['a'] - .25 <= t < c['b'] + .4:
            k = c['k']; f, m = C.setdefault(k, (J(k), M(k))); u = min(t, c['b']) - c['a']; i = max([i for i, x in enumerate(c['map']) if x[0] <= u] or [0]); s, tap, off = c['map'][i]; z = m[tap] + off + max(0, u - s)
            if i + 1 < len(c['map']): z = min(z, m[c['map'][i + 1][1]] - .02)
            elif k == 'crew': z = min(z, m['open'] - .3)
            o[n] = [p for x, p in f if x - f[0][0] <= max(0, z)][-1]
    return o
def render(a):
    ts, out = a; uri = lambda p: 'data:image/jpeg;base64,' + base64.b64encode(open(os.path.join(D, p), 'rb').read()).decode()
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); pg = b.new_page(viewport={'width': 1080, 'height': 1920}); er = []; pg.on('pageerror', lambda e: er.append(str(e))); pg.goto('http://localhost:8765/privacy.html'); pg.set_content(html()); done = set()
        for i, n in enumerate(TH): pg.evaluate('([k,u])=>load(k,u)', ['x%d' % i, uri(f'th_{n}.jpg')])
        def show(t):
            fs = pics(t)
            for f in fs.values():
                if f not in done: pg.evaluate('([k,u])=>load(k,u)', [f, uri(f)]); done.add(f)
            pg.evaluate('([t,f])=>seek(t,f)', [t, fs])
        show(max(0, ts[0] - 1)); pg.wait_for_timeout(300)
        enc = None if out.endswith('/') else subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for t in ts:
            show(t); j = pg.screenshot(type='jpeg', quality=93)
            if enc: enc.stdin.write(j)
            else: open(f'{out}{t:06.2f}.jpg', 'wb').write(j)
        if enc: enc.stdin.close(); enc.wait()
        b.close()
    if er: print('PAGE ERROR', er[:2])
    return out
def sound(path):  # 120 beats a minute, so scenes change on a beat
    R = 44100; N = int(DUR * R); L = np.zeros(N); C = np.zeros(N); F = np.zeros(N); rng = np.random.default_rng(7); B = .5
    def add(buf, t, s, g=1):
        i = max(0, int(t * R)); s = s[:max(0, N - i)]; buf[i:i + len(s)] += g * s
    X = lambda d: np.arange(int(d * R)) / R; lp = lambda x, w: np.convolve(x, np.ones(w) / w, 'same'); f = lambda m: 440 * 2 ** ((m - 69) / 12); sin = lambda m, d: np.sin(2 * np.pi * f(m) * d)
    k = X(.34); kick = np.sin(2 * np.pi * (47 * k + 10 * (1 - np.exp(-k * 30)))) * np.exp(-k * 13) + .5 * np.sin(2 * np.pi * 190 * k * np.exp(-k * 9)) * np.exp(-k * 34) + .25 * rng.standard_normal(len(k)) * np.exp(-k * 260); c = X(.22); n = rng.standard_normal(len(c)); clap = (n - lp(n, 14)) * np.exp(-c * 22); h = X(.06); n = rng.standard_normal(len(h)); hat = (n - lp(n, 4)) * np.exp(-h * 80)
    CH = [(41, (60, 65, 69, 72)), (43, (59, 62, 67, 74)), (45, (60, 64, 69, 72)), (48, (60, 64, 67, 76))]; HOOK = [0, 2, 3, None, 2, 1, None, 2]; duck = np.ones(N)
    for b in range(int(DUR / B)):
        t = b * B; quiet = t < 4 or T['look'] <= t < T['end']; stop = t >= T['end'] + 4; root, ch = CH[int(t // 2) % 4]
        if stop: continue
        if not quiet or b % 4 == 0: add(L, t, kick, .85); i = int(t * R); q = X(.3); duck[i:i + len(q)] = np.minimum(duck[i:i + len(q)], (1 - .55 * np.exp(-q * 11))[:N - i])
        if not quiet and b % 2: add(L, t, clap, .34)
        for q, g in ((.25, .11), (.5, .28), (.75, .13)):
            if not quiet or q == .5: add(L, t + q * B, hat, g)
        if t >= 4:
            for q in (.5, .75) if b % 4 else (.25, .5, .75): d = X(.2); add(C, t + q * B, np.tanh(4 * sin(root, d)) * np.exp(-d * 8), .13)
        m = HOOK[b % 8]
        if m is not None and (t >= 4 or b % 2 == 0): d = X(.7); s = (sin(ch[m] + 12, d) + .35 * sin(ch[m] + 24, d) + .12 * sin(ch[m] + 31, d)) * np.exp(-d * 6); s = s + .5 * np.sign(sin(ch[m] + 12, d)) * np.exp(-d * 14); add(C, t, s, .3); add(C, t + .375, s, .11)
        if not quiet and b % 2:  # bright chord on the off beat
            d = X(.22); add(C, t + .25, lp(sum(2 * ((f(q + 12) * d * y) % 1) - 1 for q in ch for y in (.996, 1.004)), 7) * np.exp(-d * 13), .1)
    for x in range(0, int(T['end']) + 4, 2):
        _, ch = CH[(x // 2) % 4]; d = X(2.25); env = np.minimum(1, d / .08) * np.minimum(1, (2.25 - d) / .3); add(C, x, lp(sum(2 * ((f(m) * d * y) % 1) - 1 for m in ch for y in (.997, 1.004)), 15) * env, .035)
    d = X(4); add(C, T['end'] + 4, sum(sin(m, d) for m in (48, 60, 64, 67, 72, 76)) * np.exp(-d * 1.3), .07)
    if os.environ.get('SFX'):
        def fx(name, t, g=.5, at='start'):
            r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{os.environ["SFX"]}/{name}.mp3', '-ac', '1', '-ar', str(R), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; s = np.frombuffer(r, 'f4').astype(float); s /= abs(s).max(); on = np.argmax(abs(s) > .12); pk = np.argmax(abs(lp(abs(s), 900)))
            add(F, t - (pk / R if at == 'peak' else 0), s if at == 'peak' else s[max(0, on - 60):], g)
        for i in range(4): fx('ui/ui-message-pop', max(.02, -.3 + i * .42), .5)
        for n, x in enumerate(list(T.values())): fx('transition/swoosh-quick' if n % 2 else 'transition/air-woosh-quick', x, .42, 'peak')
        for x in [T['face'] + .55 + v - M('face')['open'] for k, v in M('face').items() if k not in ('go', 'save')] + [T['mia'] + 1.1, T['mia'] + 2.5, T['ben'] + 1, T['ben'] + 2, T['cheer'] + .7, T['cheer'] + 1.4, T['duel'] + 1.3]: fx('ui/ui-select-click', x, .6)
        for c in SC:
            if c['lift']: fx('ui/ui-popup-dry', c['a'] + c['lift']['t'], .3)
        for x in (T['ben'] + 2.1, T['crew'] + 2.1): fx('ui/ui-success-soft', x, .6); fx('light/sparkle-touch', x + .1, .45)
        for i, x, *_ in BUB: fx('ui/ui-popup-dry', x, .24)
        fx('ui/ui-success-soft', T['duel'] + 3.05, .3); fx('impact/bass-hit-short', T['end'], .5); fx('light/shimmer-sparkle-sweep', T['end'] + .1, .22)
    C *= duck; w = int(.013 * R); l = L + C + F; r = L + np.concatenate([np.zeros(w), C[:-w]]) * .5 + C * .5 + F; y = np.stack([l, r], 1); z = int(1.2 * R); y[-z:] *= np.linspace(1, 0, z)[:, None]; y = np.tanh(y * 1.1); y *= .85 / abs(y).max()
    v = wave.open(path, 'wb'); v.setnchannels(2); v.setsampwidth(2); v.setframerate(R); v.writeframes((y * 32767).astype('<i2').tobytes()); v.close()
if __name__ == '__main__':
    O = sys.argv[1]; W = os.path.dirname(os.path.abspath(O)) + '/parts/'; os.makedirs(W, exist_ok=True)
    if '--sheet' in sys.argv:
        from PIL import Image
        ts = [0, .5, 3, 4.6, 7.2, 12.3, 14, 16, 17.3, 18.6, 20.5, 22, 23.6, 24.6, 25.6, 27, 28.6, 29.8, 30.8, 31.8, 32.6, 33.4, 34.2, 35.5, 37, 40]
        with ProcessPoolExecutor(4) as ex: list(ex.map(render, [(ts[i::4], W) for i in range(4)]))
        o = Image.new('RGB', (13 * 214, 2 * 378))
        for n, t in enumerate(ts): o.paste(Image.open(f'{W}{t:06.2f}.jpg').resize((210, 374)), (n % 13 * 214, n // 13 * 378))
        o.save(sys.argv[-1])
    else:
        N = int(DUR * FPS); Z = 8; q = [N * i // Z for i in range(Z + 1)]; P = [f'{W}{i}.mp4' for i in range(Z)]; sound(W + 'm.wav')
        if '--sound' not in sys.argv:
            with ProcessPoolExecutor(4) as ex: list(ex.map(render, [([f / FPS for f in range(q[i], q[i + 1])], P[i]) for i in range(Z)]))
        open(W + 'l.txt', 'w').write(''.join(f"file '{x}'\n" for x in P))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', W + 'l.txt', '-i', W + 'm.wav', '-c:v', 'copy', '-af', 'highpass=f=60,equalizer=f=120:t=q:w=0.8:g=-5,equalizer=f=2200:t=q:w=0.7:g=3,acompressor=threshold=-18dB:ratio=3:attack=8:release=120:makeup=2,loudnorm=I=-14:TP=-2', '-ar', '44100', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', O], check=True); print(O)
