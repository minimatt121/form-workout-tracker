# Records the app clips for the promo video (sample data, made-up friends). Run dev/setup.sh first, then: rec_promo.py, promo.py out.mp4
import json, os, sys, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import rec34 as r, rec35 as q
d = q.d; now = r.now; rt = q.rt
BASE = dict(q.BASE, **{'form.name.v1': 'Sam', 'form.units.v1': 'kg', 'form.goal.v1': '4', 'form.tip.live': '1'})
UP, LO = q.UA, [q.X('Squat', 3, 6, 8, 150), q.X('Romanian deadlift', 3, 6, 8, 120), q.X('Leg press', 3, 6, 8, 120), q.X('Standing calf raise', 3, 10, 15, 60)]
KG = {'Bench press': 60, 'Barbell row': 55, 'Overhead press': 35, 'Lat pulldown': 50, 'Lateral raise': 8, 'Tricep pushdown': 25, 'Dumbbell curl': 12, 'Squat': 80, 'Romanian deadlift': 70, 'Leg press': 120, 'Standing calf raise': 60}
W = [rt(1, 'Upper A', [d(0)], UP), rt(2, 'Lower A', [d(1)], LO), rt(3, 'Upper B', [d(-3)], UP), rt(4, 'Lower B', [d(-2)], LO)]
log = []
for wk in range(0, 7):
    for off, ex in ((0, UP), (3, UP), (2, LO), (6, LO)):
        ago = wk * 7 + off
        if ago == 0: continue
        t = (now - dt.timedelta(days=ago)).replace(hour=6, minute=30)
        for i, x in enumerate(ex): log.append(dict(id='wk-pr-%03d-%d' % (ago, i), name=x['name'], type='strength', sets=x['sets'], reps=8, weightKg=KG[x['name']] - 2.5 * wk * (0.4 if KG[x['name']] < 30 else 1), loggedAt=(t + dt.timedelta(minutes=8 * i)).isoformat(), updatedAt=1))
log.sort(key=lambda w: w['loggedAt'], reverse=True)
ME = dict(BASE, **{'form.routines.v1': W, 'form.workouts.v1': log})
A, B, C = r.A, r.B, '00000000-0000-0000-0000-00000000000c'
def post(i, uid, name, user, mins, cap, w, likes, n):
    return dict(id='%d1111111-1111-1111-1111-111111111111' % i, user_id=uid, caption=cap, photo_path=None, media=[], tagged=[A], created_at=(now - dt.timedelta(minutes=mins)).isoformat(), profiles=dict(username=user, display_name=name), likes=[dict(user_id=C if uid == B else B, kind=k) for k in likes], comments=[{'count': n}], workout=dict(w, loggedAt=now.isoformat()))
P = [post(1, B, 'Ben', 'ben', 4, 'New top set today!', dict(name='Bench press', type='strength', sets=3, reps=6, weightKg=80, isPB=True, setList=[dict(w=60, r=8), dict(w=70, r=7), dict(w=80, r=6)]), ['fire'], 2),
     post(2, C, 'Mia', 'mia', 95, 'Leg day done. Who’s in on Friday?', dict(name='Squat', type='strength', sets=3, reps=8, weightKg=70), ['muscle', 'fire'], 3)]
pr = lambda i, u, n: dict(id=i, username=u, display_name=n, share_log=True)
FR = dict(session=A, posts=P, profiles=[pr(A, 'sam', 'Sam'), pr(B, 'ben', 'Ben'), pr(C, 'mia', 'Mia')], friendships=[dict(id=k, requester=A, addressee=x, status='accepted', req=pr(A, 'sam', 'Sam'), add=pr(x, u, n)) for k, x, u, n in ((1, B, 'ben', 'Ben'), (2, C, 'mia', 'Mia'))])

def plan(pg, tap, typ, w):
    for s in ('#routines [data-plan=list]', '#w-n [data-n="4"]', '#w-min [data-m="30"]', '[data-s=upper-lower]'): pg.click(s)
    pg.evaluate("window.__t0=1"); w(1500); tap('#w-min [data-m="60"]', 900); tap('#w-min [data-m="120"]', 1200)
def live(pg, tap, typ, w):
    pg.click('#today-sess [data-live]'); w(600)
    k = pg.locator('.lv-row input').first; k.click(); k.fill('62.5'); w(500)
    tap('.lv-row [data-tick]', 2600)
def feed(pg, tap, typ, w): w(1200); tap('[data-act=react]', 500); tap('[data-act=rk][data-k=muscle]', 1500)
def me(pg, tap, typ, w): w(1500); pg.mouse.move(195, 500); [(pg.mouse.wheel(0, 6), w(16)) for _ in range(100)]; w(900)
r.SC = {'plan': (BASE, '#week', plan, None), 'live': (ME, '#log', live, None), 'feed': (dict(ME, **{'form.owner.v1': A}), '#feed', feed, FR), 'me': (dict(ME, **{'form.owner.v1': A}), '#me', me, FR), 'week': (ME, '#week', lambda *a: a[3](500), None)}
if __name__ == '__main__':
    with ProcessPoolExecutor(3) as ex:
        for x in ex.map(r.one, sys.argv[1:] or r.SC): print(*x, flush=True)
