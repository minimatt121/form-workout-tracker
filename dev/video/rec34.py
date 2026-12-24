# Records the 3.4 feature video, one clip per scene, from the real app. Run dev/setup.sh first, then: rec34.py, compose34.py
import json, time, os, base64, datetime as dt, sys
from concurrent.futures import ProcessPoolExecutor
from playwright.sync_api import sync_playwright
OUT = os.environ.get('VID', '/tmp/vid34'); os.makedirs(OUT, exist_ok=True)
FINGER = open('/tmp/demo/rec.py').read().split('FINGER = """')[1].split('"""')[0]
MOCK = open('/tmp/bh/mock-state.js').read()
BASE = {'form.onboarded.v1': '1', 'form.toured.v1': '1', 'form.swiped.v1': '1', 'form.theme3.v1': '1', 'form.theme.v1': 'midnight', 'form.name.v1': 'Peter', 'form.tip.prog': '1'}
A = '00000000-0000-0000-0000-00000000000a'; B = '00000000-0000-0000-0000-00000000000b'
now = dt.datetime.now().astimezone(); today = now.weekday()
S = lambda n, s, r, m, **k: dict(name=n, type='strength', sets=s, reps=r, repsMax=m, **k)
UA = [S('Bench press', 4, 6, 8), S('Barbell row', 4, 6, 8), S('Overhead press', 3, 8, 10), S('Lat pulldown', 3, 8, 10)]
LA = [S('Squat', 4, 5, 8), S('Romanian deadlift', 4, 8, 10), S('Leg press', 3, 10, 12), S('Standing calf raise', 4, 10, 15)]
def rt(i, n, d, ex): return dict(id='rt-demo-%04d' % i, name=n, days=d, exercises=ex, updatedAt=1)
def logs(ex, days_ago, k):
    t = (now - dt.timedelta(days=days_ago)).replace(hour=0, minute=30) if days_ago else now - dt.timedelta(minutes=5)
    return [dict(id='wk-demo-%d-%04d' % (k, i), name=x['name'], type='strength', sets=x['sets'], reps=x['reps'], weightKg=[60, 55, 40, 50][i], loggedAt=t.isoformat(), updatedAt=1) for i, x in enumerate(ex)]

def scene(name, ls, path, act, mock=None):
    frames = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--force-device-scale-factor=2'])
        c = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, service_workers='block', locale='en-NZ')
        c.route('**/supabase.js', lambda r: r.fulfill(body=MOCK, content_type='application/javascript'))
        c.add_init_script(FINGER)
        d = {k: v if isinstance(v, str) else json.dumps(v) for k, v in ls.items()}
        c.add_init_script('window.__seed=%s;if(!sessionStorage.__x){sessionStorage.__x=1;localStorage.clear();var d=%s;for(var k in d)localStorage.setItem(k,d[k]);}' % (json.dumps(mock or {}), json.dumps(d)))
        pg = c.new_page(); pg.set_default_timeout(6000); cdp = c.new_cdp_session(pg)
        def onf(ev):
            fn = '%s/%s_%04d.jpg' % (OUT, name, len(frames)); open(fn, 'wb').write(base64.b64decode(ev['data'])); frames.append((ev['metadata']['timestamp'], fn))
            try: cdp.send('Page.screencastFrameAck', {'sessionId': ev['sessionId']})
            except Exception: pass
        cdp.on('Page.screencastFrame', onf)
        W = pg.wait_for_timeout
        def tap(sel, after=500, nth=0):
            el = pg.locator(sel).nth(nth); el.evaluate("e=>{const r=e.getBoundingClientRect();if(r.top<70||r.bottom>innerHeight-90)e.scrollIntoView({block:'center',behavior:'smooth'})}"); W(420); el.hover(); W(200); el.click(); W(after)
        def typ(sel, t, nth=0): el = pg.locator(sel).nth(nth); el.click(); el.fill(''); pg.keyboard.type(t, delay=90); W(250)
        pg.goto('http://localhost:8765/index.html' + path); W(900)
        cdp.send('Page.startScreencast', {'format': 'jpeg', 'quality': 92, 'maxWidth': 2000, 'maxHeight': 2000}); W(1300)
        act(pg, tap, typ, W); W(1100); end = time.time()
        cdp.send('Page.stopScreencast'); c.close(); b.close()
    json.dump({'frames': frames, 'end': end}, open('%s/%s.json' % (OUT, name), 'w')); return name, len(frames), round(end - frames[0][0], 1)

def plan(pg, tap, typ, W):
    tap('#wf [type=submit]', 300); tap('#wf [type=submit]', 900); tap('[data-go=list]', 900); tap('#w-n [data-n="4"]', 900); tap('[data-s=upper-lower]', 1100)
    tap('#w-prev summary', 1900); tap('#w-prev summary', 700); tap('#wf [type=submit]', 1900)
def fixed(pg, tap, typ, W):
    tap('[data-day="0"]', 700); tap('.fm-modal [data-re]', 900); tap('#r-ex [data-x="1"]', 1300); tap('#r-undo', 1300)
    tap('#r-ex [data-x="2"]', 800); tap('#rf [type=submit]', 1500)
def pick(pg, tap, typ, W):
    tap('[data-day="2"]', 600); tap('#dy-plan', 1100); tap('.fm-sg [data-g=Chest]', 1000); tap('.fm-sg [data-n="Incline bench press"]', 900)
    tap('#r-add', 700); typ('#r-ex [data-f=name]', 'curl', 1); W(900); tap('.fm-sg [data-n="Hammer curl"]', 900)
def sets(pg, tap, typ, W):
    tap('[data-day="0"]', 600); tap('.fm-modal [data-re]', 800); tap('#r-ex [data-ps]', 900)
    for i, v in enumerate(('60', '70', '80')): typ('#r-ex .fm-pr [data-k=weightKg]', v, i)
    W(500); tap('#rf [type=submit]', 1900)
def week(pg, tap, typ, W): W(2600)
def rest(pg, tap, typ, W): W(2600)
def feed(pg, tap, typ, W): W(1200); tap('[data-act=react]', 700); tap('[data-act=rk][data-k=muscle]', 1500)
d = lambda k: (today + k) % 7
WK = [rt(1, 'Upper A', [d(-3)], UA), rt(2, 'Lower A', [d(-2)], LA), rt(3, 'Upper B', [d(1)], UA), rt(4, 'Lower B', [d(2)], LA)]
# the week view needs earlier days in the same week, whatever today is
MON = [rt(1, 'Upper A', [0], UA)]
def post():
    return dict(id='11111111-1111-1111-1111-111111111111', user_id=B, caption='New top set today!', photo_path=None, media=[], tagged=[A], created_at=(now - dt.timedelta(minutes=4)).isoformat(), profiles=dict(username='ben', display_name='Ben'), likes=[], comments=[{'count': 0}],
        workout=dict(name='Bench press', type='strength', sets=3, reps=6, weightKg=80, isPB=True, loggedAt=now.isoformat(), setList=[dict(w=60, r=8), dict(w=70, r=7), dict(w=80, r=6)]))
FR = dict(session=A, posts=[post()], friendships=[dict(id=1, requester=A, addressee=B, status='accepted', req=dict(id=A, username='peter', display_name='Peter'), add=dict(id=B, username='ben', display_name='Ben'))], profiles=[dict(id=A, username='peter', display_name='Peter', share_log=True), dict(id=B, username='ben', display_name='Ben', share_log=True)])
HI = logs(UA, 3, 1) + logs(LA, 2, 2)
SC = {
    'plan': ({k: v for k, v in BASE.items() if k not in ('form.onboarded.v1',)}, '', plan, None),
    'fixed': (dict(BASE, **{'form.routines.v1': MON}), '#week', fixed, None),
    'pick': (dict(BASE, **{'form.routines.v1': MON}), '#week', pick, None),
    'sets': (dict(BASE, **{'form.routines.v1': MON}), '#week', sets, None),
    'week': (dict(BASE, **{'form.routines.v1': WK, 'form.workouts.v1': sorted(HI, key=lambda w: w['loggedAt'], reverse=True), 'form.goal.v1': '4'}), '#week', week, None),
    'rest': (dict(BASE, **{'form.routines.v1': WK, 'form.workouts.v1': sorted(HI, key=lambda w: w['loggedAt'], reverse=True), 'form.goal.v1': '4'}), '#log', rest, None),
    'feed': (dict(BASE, **{'form.owner.v1': A}), '#feed', feed, FR),
}
def one(k):
    try: return scene(k, *SC[k])
    except Exception as e: return k, 'ERROR', str(e)[:300]
if __name__ == '__main__':
    with ProcessPoolExecutor(3) as ex:
        for r in ex.map(one, sys.argv[1:] or SC): print(*r, flush=True)
