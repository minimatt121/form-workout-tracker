# Builds the promo video: app clips from rec_promo.py, captions, 3D phone moves and an original beat made here. Usage: VID=clips promo.py out.mp4 [--sheet out.png | --sound]
import base64, json, os, subprocess, sys, wave
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from playwright.sync_api import sync_playwright
D = os.environ['VID']; ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); FPS = 30; DUR = 25.0
LOGO = open(ROOT + '/assets/logo/logo-on-dark.svg').read(); QR = open(ROOT + '/phone.html').read(); i = QR.index('<svg', QR.index('Made for your phone')); QR = QR[i:QR.index('</svg>', i) + 6]
FR = {k: json.load(open(f'{D}/{k}.json'))['frames'] for k in ('plan', 'live', 'feed', 'me', 'week')}
# start, end, clip, clip start, caption, small line
SC = [(0, 2, None, 0, 'Only got<br>30 minutes?', ''), (2, 7, 'plan', 2.0, 'Your plan fits<br><i>your time.</i>', '30 minutes to 2 hours'), (7, 11, 'live', 2.0, 'Tick a set.<br><i>Beat your best.</i>', ''),
      (11, 15, 'feed', 2.5, 'Train with<br><i>your friends.</i>', ''), (15, 19, 'me', 2.3, 'Watch it<br><i>add up.</i>', ''), (19, 25, None, 0, '', '')]
HTML = '''<base href="http://localhost:8765/"><style>
@font-face{font-family:I;src:url(/fonts/inter-latin-500-normal.woff2);font-weight:500}@font-face{font-family:I;src:url(/fonts/inter-latin-700-normal.woff2);font-weight:700}
*{box-sizing:border-box}body{margin:0;width:1080px;height:1920px;overflow:hidden;background:#07131c;color:#f1f7f6;font:500 40px I}
.g{position:absolute;border-radius:50%%;filter:blur(120px)}#g1{width:1100px;height:1100px;background:#12b99c;opacity:.36}#g2{width:1100px;height:1100px;background:#2455d8;opacity:.36}
.s{position:absolute;inset:0;visibility:hidden}.t{position:absolute;left:80px;right:80px;top:170px;text-align:center;font-size:104px;line-height:1.06;letter-spacing:-.035em;font-weight:700}.t i{font-style:normal;color:#2de6c5}.w{display:inline-block}
.sub{position:absolute;left:0;right:0;top:416px;text-align:center;font-size:40px;color:#b8c7ca}.hook .t{top:800px;font-size:148px}
.st{position:absolute;inset:0;perspective:2200px}.ph{position:absolute;left:220px;top:510px;width:640px;padding:16px;border-radius:92px;background:#16232c;box-shadow:0 0 0 3px #3a4f59,0 70px 140px rgba(0,0,0,.6)}canvas{display:block;width:608px;height:1316px;border-radius:76px}
#end .st .ph{top:330px;width:470px;left:305px;border-radius:70px;padding:12px}#end canvas{width:446px;height:965px;border-radius:58px}
#lg{position:absolute;left:0;right:0;top:130px}#lg svg{display:block;width:560px;height:auto;margin:auto}
#ct{position:absolute;left:0;right:0;top:1370px;text-align:center}#ct b{display:block;font-size:92px;letter-spacing:-.03em;margin-bottom:34px}#ct .q{display:inline-flex;align-items:center;gap:36px;text-align:left}#ct .q>span:first-child{background:#fff;border-radius:26px;padding:16px;display:block}#ct .q svg{display:block;width:220px;height:220px}#ct .q strong{display:block;font-size:46px;margin-bottom:8px}#ct .q em{font-style:normal;color:#b8c7ca;font-size:35px;line-height:1.35;display:block}
</style><div class=g id=g1></div><div class=g id=g2></div>%s<div class=s id=end><div class=st><div class=ph><canvas width=892 height=1930></canvas></div><div class=ph><canvas width=892 height=1930></canvas></div><div class=ph><canvas width=892 height=1930></canvas></div></div><div id=lg>%s</div><div id=ct><b>Train together.</b><div class=q><span>%s</span><span><strong>Scan to start</strong><em>Opens in your phone’s browser.<br>No download needed.</em></span></div></div></div>
<script>const SC=%s,IM={},$=(q,r)=>(r||document).querySelector(q),A=(q,r)=>[...(r||document).querySelectorAll(q)];
A('.t').forEach(t=>{const go=n=>{[...n.childNodes].forEach(c=>{if(c.nodeType===3){const f=document.createDocumentFragment();c.data.split(/( )/).forEach(x=>{if(x===' ')f.append(' ');else if(x){const s=document.createElement('span');s.className='w';s.textContent=x;f.append(s)}});c.replaceWith(f)}else go(c)})};go(t)});
const cl=x=>Math.max(0,Math.min(1,x)),out=x=>1-Math.pow(1-cl(x),4),inn=x=>Math.pow(cl(x),3);
window.load=async(k,u)=>{const i=new Image();i.src=u;await i.decode();IM[k]=i};
const put=(c,k)=>{const x=c.getContext('2d');if(IM[k])x.drawImage(IM[k],0,0,c.width,c.height)};
window.seek=(t,fr)=>{$('#g1').style.transform=`translate(${480+90*Math.sin(t*.7)}px,${-420+80*Math.cos(t*.5)}px)`;$('#g2').style.transform=`translate(${-520+90*Math.cos(t*.6)}px,${1180+80*Math.sin(t*.8)}px)`;
 SC.forEach(([a,b,k],n)=>{const s=$('#s'+n);if(!s)return;const on=t>=a&&t<b;s.style.visibility=on?'visible':'hidden';if(!on)return;const u=t-a,v=b-t,o=inn(1-v/.22);
  A('.w',s).forEach((w,j)=>{const e=out((u-j*.07)/.45);w.style.opacity=cl(e*1.4)*(1-o);w.style.transform=`translateY(${(1-e)*70-o*40}px) scale(${.9+.1*e})`});
  const sb=$('.sub',s);if(sb)sb.style.opacity=out((u-.35)/.4)*(1-o);
  const p=$('.ph',s);if(p){const e=out(u/.7),d=n%%2?1:-1,q=u/(b-a);p.style.opacity=cl(u/.12)*(1-o);p.style.transform=`translate3d(${-o*160*d}px,${(1-e)*520}px,0) rotateX(${(1-e)*24+4-3*q}deg) rotateY(${d*(13-15*q)+(1-e)*d*24}deg) scale(${.93+.07*q})`;put($('canvas',p),fr)}});
 const E=$('#end'),u=t-19;E.style.visibility=u>=0?'visible':'hidden';if(u>=0){const c=A('canvas',E),P=A('.ph',E);['x_plan','x_feed','x_live'].forEach((k,i)=>put(c[i],k));const e=out(u/.9);
  [[-1,.1],[1,.1],[0,0]].forEach(([d,q],i)=>{const m=out((u-(d?.18:0))/.9);P[i].style.opacity=cl(u/.15);P[i].style.transform=d?`translate3d(${d*330*m}px,${(1-e)*400+46+8*Math.sin(u*1.4+d)}px,-260px) rotateY(${-d*20*m}deg) rotateZ(${d*4*m}deg)`:`translate3d(0,${(1-e)*400+8*Math.sin(u*1.4)}px,0)`});
  const l=out((u-.45)/.5);$('#lg').style.opacity=l;$('#lg').style.transform=`translateY(${(1-l)*-50}px)`;const g=out((u-1)/.55);$('#ct').style.opacity=g;$('#ct').style.transform=`translateY(${(1-g)*60}px)`}}
</script>'''
def page():
    s = ''.join(f'<div class="s{"" if k else " hook"}" id=s{n}><div class=t>{c}</div>' + (f'<div class=sub>{q}</div>' if q else '') + ('<div class=st><div class=ph><canvas width=1216 height=2632></canvas></div></div>' if k else '') + '</div>' for n, (a, b, k, z, c, q) in enumerate(SC[:-1]))
    return HTML % (s, LOGO, QR, json.dumps([x[:3] for x in SC]))
def at(k, t):  # the recorded picture showing at clip time t
    f = FR[k]; j = 0
    for n, (x, _) in enumerate(f):
        if x - f[0][0] <= t: j = n
    return f[j][1]
def pic(t):
    for a, b, k, z, *_ in SC:
        if k and a <= t < b: return at(k, z + t - a)
def render(a):
    n, ts, out = a; uri = lambda p: 'data:image/%s;base64,' % ('png' if p.endswith('png') else 'jpeg') + base64.b64encode(open(os.path.join(D, p), 'rb').read()).decode()
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); pg = b.new_page(viewport={'width': 1080, 'height': 1920}); pg.goto('http://localhost:8765/privacy.html'); pg.set_content(page()); pg.evaluate('document.fonts.ready')
        for k, t in (('plan', 3.4), ('feed', 99), ('live', 5.6)): pg.evaluate('([k,u])=>load(k,u)', ['x_' + k, uri(at(k, t))])
        pg.evaluate('seek(1);0'); pg.wait_for_timeout(300); done = set()
        enc = None if out.endswith('/') else subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for t in ts:
            f = pic(t)
            if f and f not in done: pg.evaluate('([k,u])=>load(k,u)', [f, uri(f)]); done.add(f)
            pg.evaluate('([t,f])=>seek(t,f)', [t, f]); j = pg.screenshot(type='jpeg', quality=93)
            if enc: enc.stdin.write(j)
            else: open(f'{out}{t:06.2f}.jpg', 'wb').write(j)
        if enc: enc.stdin.close(); enc.wait()
        b.close()
    return out
def music(path):  # 120 beats a minute, so every scene change lands on a beat
    R = 44100; N = int(DUR * R); L = np.zeros(N); C = np.zeros(N); rng = np.random.default_rng(4); B = .5
    def add(buf, t, s, g=1):
        i = int(t * R); s = s[:max(0, N - i)]; buf[i:i + len(s)] += g * s
    T = lambda d: np.arange(int(d * R)) / R
    def lp(x, w): return np.convolve(x, np.ones(w) / w, 'same')
    k = T(.32); kick = np.sin(2 * np.pi * (48 * k + 9 * (1 - np.exp(-k * 28)))) * np.exp(-k * 11)
    c = T(.2); n = rng.standard_normal(len(c)); clap = (n - lp(n, 14)) * np.exp(-c * 24); h = T(.06); n = rng.standard_normal(len(h)); hat = (n - lp(n, 4)) * np.exp(-h * 80)
    f = lambda m: 440 * 2 ** ((m - 69) / 12)
    CH = [(45, (57, 60, 64, 71)), (41, (57, 60, 65, 69)), (48, (55, 60, 64, 71)), (43, (55, 59, 62, 69))]
    for b in range(int(DUR / B)):
        t = b * B; full = 2 <= t < 19 or 19 <= t < 23
        if full or t in (0, 1): add(L, t, kick, .85)
        if full and b % 2: add(L, t, clap, .2)
        if full: add(L, t + B / 2, hat, .16); add(L, t + B / 4, hat, .06); add(L, t + B * .75, hat, .07)
        root, ch = CH[int(t // 2) % 4]
        if t < 23:
            for q in (.25, .5, .75) if t >= 2 else (0,):
                d = T(.16); add(L, t + q * B, np.tanh(2.2 * np.sin(2 * np.pi * f(root - 12) * d)) * np.exp(-d * 9), .27)
            for q in range(4):
                m = ch[(b * 4 + q) % 4] + 12; d = T(.4); add(C, t + q * B / 4, (np.sin(2 * np.pi * f(m) * d) + .3 * np.sin(4 * np.pi * f(m) * d)) * np.exp(-d * 10), .085 if t >= 2 else .05)
    for x in range(0, 25, 2):  # soft chords
        _, ch = CH[(x // 2) % 4]; d = T(2.2); env = np.minimum(1, d / .06) * np.minimum(1, (2.2 - d) / .3) * np.exp(-d * .35)
        add(C, x, lp(sum(np.sign(np.sin(2 * np.pi * f(m) * d * y)) for m in ch for y in (.998, 1.003)), 40) * env, .028)
    for a, *_ in SC[1:]:  # whoosh into each scene
        d = T(.5); n = rng.standard_normal(len(d)); add(C, a - .4, (lp(n, 6) - lp(n, 60)) * (d / .5) ** 2 * np.minimum(1, (.5 - d) / .1), .3)
    from PIL import Image  # a chime when the set is ticked and the personal best shows
    for x, p in FR['live']:
        im = Image.open(os.path.join(D, p)).convert('RGB'); w, g = im.size; z = np.asarray(im, int)[int(g * .2):int(g * .34), int(w * .8):int(w * .89)]; on = ((z[..., 1] > 190) & (z[..., 0] < 120)).mean() > .15  # the filled tick, not green text
        if on and x - FR['live'][0][0] > 2.0:
            tk = 7 + x - FR['live'][0][0] - 2.0; print('chime at %.2f' % tk)
            for j, m in enumerate((76, 81, 88)): d = T(.9); add(C, tk + j * .08, np.sin(2 * np.pi * f(m) * d) * np.exp(-d * 6), .2)
            break
    C2 = np.roll(C, int(.375 * R)) * .3; C2[:int(.375 * R)] = 0; l = L + C + C2; r = L + C + np.roll(C2, int(.012 * R)); y = np.stack([l, r], 1)
    fade = np.ones(N); z = int(1.6 * R); fade[-z:] = np.linspace(1, 0, z); y = np.tanh(y * fade[:, None] * 1.15); y *= .85 / abs(y).max()
    w = wave.open(path, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((y * 32767).astype('<i2').tobytes()); w.close()
if __name__ == '__main__':
    O = sys.argv[1]; T0 = os.path.dirname(os.path.abspath(O)) + '/parts/'; os.makedirs(T0, exist_ok=True)
    if '--sheet' in sys.argv:
        from PIL import Image
        ts = [.3, 1.5, 2.25, 3, 4.2, 5.2, 6.6, 7.4, 8.4, 9.2, 10.5, 11.5, 12.6, 14.2, 15.5, 16.8, 18.4, 19.4, 20.3, 23]
        render((0, ts, T0)); o = Image.new('RGB', (10 * 240, 2 * 424))
        for n, t in enumerate(ts): o.paste(Image.open(f'{T0}{t:06.2f}.jpg').resize((236, 420)), (n % 10 * 240, n // 10 * 424))
        o.save(sys.argv[-1])
    else:
        N = int(DUR * FPS); q = [N * i // 4 for i in range(5)]
        if '--sound' in sys.argv: music(T0 + 'm.wav'); P = [f'{T0}{i}.mp4' for i in range(4)]  # new sound on the frames already made
        else:
          with ProcessPoolExecutor(5) as ex:
            m = ex.submit(music, T0 + 'm.wav'); P = list(ex.map(render, [(i, [f / FPS for f in range(q[i], q[i + 1])], f'{T0}{i}.mp4') for i in range(4)])); m.result()
        open(T0 + 'l.txt', 'w').write(''.join(f"file '{x}'\n" for x in P))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', T0 + 'l.txt', '-i', T0 + 'm.wav', '-c:v', 'copy', '-af', 'loudnorm=I=-15:TP=-1.5', '-ar', '44100', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', O], check=True); print(O)
