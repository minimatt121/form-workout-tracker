# Records the 3.5 feature video with the tools in rec34.py. Run dev/setup.sh first, then: rec35.py, compose34.py out.mp4 shots35.json
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import rec34 as r
from playwright.sync_api import sync_playwright
# a phone that supports notifications, so the real reminder screens can be filmed
r.MOCK += """;(()=>{let s=null;const mk=()=>({endpoint:'https://fcm.googleapis.com/fcm/send/demo',toJSON:()=>({endpoint:'https://fcm.googleapis.com/fcm/send/demo',keys:{p256dh:'k',auth:'a'}}),unsubscribe:async()=>{s=null;return true}});const g={pushManager:{getSubscription:async()=>s,subscribe:async()=>s=mk()},update:async()=>{}};
Object.defineProperty(navigator,'serviceWorker',{value:{ready:Promise.resolve(g),getRegistration:async()=>g,register:async()=>g,addEventListener(){},controller:null}});window.PushManager=window.PushManager||function(){};window.Notification=function(){};Notification.permission='default';Notification.requestPermission=async()=>Notification.permission='granted'})();"""
BASE = dict(r.BASE, **{'form.tip.home': '1'}); d = lambda k: (r.today + k) % 7
X = lambda n, s, a, b, t: dict(name=n, type='strength', sets=s, reps=a, repsMax=b, restSec=t)
UA = [X('Bench press', 3, 6, 8, 150), X('Barbell row', 3, 6, 8, 120), X('Overhead press', 3, 6, 8, 120), X('Lat pulldown', 3, 6, 8, 120), X('Lateral raise', 3, 12, 15, 60), X('Tricep pushdown', 2, 10, 12, 60), X('Dumbbell curl', 2, 10, 12, 60)]
OLD = [X('Bench press', 4, 6, 8, 150), X('Incline dumbbell press', 3, 8, 10, 120), X('Overhead press', 3, 8, 10, 120), X('Cable fly', 2, 12, 15, 60), X('Lateral raise', 5, 12, 15, 60), X('Tricep pushdown', 3, 10, 12, 60)]
def rt(i, n, days, ex): return dict(r.rt(i, n, days, ex), tpl=True)
WK = [rt(1, 'Upper A', [d(0)], UA), rt(2, 'Lower A', [d(1)], r.LA), rt(3, 'Upper B', [d(3)], UA[1:]), rt(4, 'Lower B', [d(4)], r.LA)]

def fit(pg, tap, typ, W):
    tap('#routines [data-plan=list]', 700); tap('#w-n [data-n="4"]', 700); tap('#w-min [data-m="30"]', 900); tap('[data-s=upper-lower]', 1500)
    tap('#w-min [data-m="60"]', 1500); tap('#w-min [data-m="120"]', 1800)
def sets(pg, tap, typ, W):
    tap('#routines [data-plan=list]', 400); tap('#w-n [data-n="4"]', 300); tap('[data-s=upper-lower]', 700); tap('#w-prev summary', 3400)
def today(pg, tap, typ, W): W(900); tap('#today-sess .fm-tmins', 1000); tap('#td-p [data-m="30"]', 2600)
def old(pg, tap, typ, W): W(1000); tap('#wk-up', 1200); tap('#mn-p [data-m="60"]', 700); tap(f'[data-day="{d(0)}"]', 2600)
def remind(pg, tap, typ, W):
    tap('#wk-rem', 900); pg.fill('#rm-at', '18:00'); W(900); tap('#rm-on', 1700); tap('#mclose', 1500)
W4 = dict(BASE, **{'form.routines.v1': WK, 'form.goal.v1': '4'})
r.SC = {'fit': (BASE, '#week', fit, None), 'sets': (BASE, '#week', sets, None), 'today': (W4, '#log', today, None),
        'old': (dict(BASE, **{'form.routines.v1': [rt(9, 'Push', [d(0)], OLD)]}), '#week', old, None),
        'remind': (dict(W4, **{'form.owner.v1': r.A}), '#week', remind, r.FR)}
def still():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); c = b.new_context(viewport={'width': 1000, 'height': 720}, device_scale_factor=2, service_workers='block'); pg = c.new_page()
        pg.add_init_script(';'.join('localStorage.setItem(%s,%s)' % (json.dumps(k), json.dumps(v if isinstance(v, str) else json.dumps(v))) for k, v in W4.items()))
        pg.goto('http://localhost:8765/#log'); pg.wait_for_timeout(2500); pg.screenshot(path=r.OUT + '/computer.png'); b.close()
if __name__ == '__main__':
    with ProcessPoolExecutor(3) as ex:
        st = ex.submit(still)
        for x in ex.map(r.one, sys.argv[1:] or r.SC): print(*x, flush=True)
        st.result()
