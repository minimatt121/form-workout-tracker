# App clips for promo 2: four made-up friends, one feature each. Writes the time of every tap to <clip>.marks.json. Run dev/setup.sh, then: rec_promo2.py, promo2.py out.mp4
import json, os, sys, time, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import rec34 as r, rec_promo as q
from playwright.sync_api import sync_playwright
ID = {n: '00000000-0000-0000-0000-00000000000%s' % c for n, c in (('Mia', 'a'), ('Ben', 'b'), ('Ana', 'c'), ('Leo', 'd'))}
mon = (r.now - dt.timedelta(days=r.today)).date(); iso = lambda days: (r.now + dt.timedelta(days=days)).isoformat()
r.MOCK += """;(()=>{const c=window.supabase.createClient;window.__mine=2;window.__sc=[0,0];window.supabase.createClient=function(){const o=c(),R=o.rpc;o.rpc=(n,a)=>{const P=window.__promo;if(n==='crew_progress')return Promise.resolve({data:P.prog.map(x=>x.me&&x.now?Object.assign({},x,{days:window.__mine}):x),error:null});if(n==='duel_scores')return Promise.resolve({data:P.duel.map((u,i)=>({user_id:u,score:window.__sc[i]})),error:null});return R(n,a)};return o}})();"""
def me(n, **k): return dict(q.ME, **{'form.name.v1': n, 'form.owner.v1': ID[n], 'form.avatar.v1': {'c': PIC[n]}}, **k)
PIC = dict(Mia='a3000000', Ben='a1121102', Ana='a2202220', Leo='a2303310')
prof = lambda n: dict(id=ID[n], username=n.lower(), display_name=n, share_log=True, avatar=PIC[n])
def world(n, posts, crews=(), duels=()):
    fr = [dict(id=i, requester=ID[n], addressee=ID[x], status='accepted', req=prof(n), add=prof(x)) for i, x in enumerate(ID) if x != n]
    return dict(session=ID[n], profiles=[prof(x) for x in ID], friendships=fr, posts=posts, crews=list(crews), duels=list(duels))
def post(i, n, mins, cap, w, likes, c): return dict(q.post(i, ID[n], n, n.lower(), mins, cap, w, [], c), tagged=[], profiles=prof(n), likes=[dict(user_id=ID[x], kind=k) for x, k in likes])
BP = dict(name='Bench press', type='strength', sets=3, reps=8, weightKg=62.5, isPB=True)
P1 = post(1, 'Ben', 4, 'Finally got it!!', BP, [('Leo', 'fire')], 3); P2 = post(2, 'Leo', 80, 'Squats before sunrise', dict(name='Squat', type='strength', sets=3, reps=6, weightKg=90), [('Mia', 'muscle'), ('Ben', 'fire')], 2)
CREW = dict(id='cr1', name='Sunday Crew', goal_per_week=3, created_by=ID['Mia'], created_at=iso(-38), crew_members=[dict(user_id=ID[x], joined_at=iso(-38), status='joined', profiles=prof(x)) for x in ('Ana', 'Mia', 'Ben', 'Leo')])
PROG = [dict(user_id=ID[x], me=x == 'Ana', now=w == 0, week_start=str(mon - dt.timedelta(days=7 * w)), days=3) for x in ID for w in range(6)]
DUEL = dict(id='du1', challenger=ID['Leo'], opponent=ID['Ana'], metric='workouts', days=7, status='pending', starts_at=iso(0), ends_at=iso(6.9), a=prof('Leo'), b=prof('Ana'))
MK = []
def mark(n): MK.append((n, time.time()))
def tp(pg, sel, name, after):
    el = pg.locator(sel).first; el.hover(); pg.wait_for_timeout(260); mark(name); el.click(); pg.wait_for_timeout(after)
def today(pg, tap, typ, w): mark('go'); tp(pg, '#today-sess .fm-tmins', 'open', 900); tp(pg, '#td-p [data-m="30"]', 'pick', 2200)
def bench(pg, tap, typ, w):
    pg.click('#today-sess [data-live]'); w(500); mark('go'); w(500); tp(pg, '[data-up]', 'up', 900) if pg.locator('[data-up]').count() else None; tp(pg, '.lv-row [data-tick]', 'tick', 2600)
def promo(pg): pg.evaluate('p=>{window.__promo=p}', dict(prog=PROG, duel=[ID['Ana'], ID['Leo']]))
def duel(pg, tap, typ, w):
    mark('go'); tp(pg, '[data-da]', 'yes', 900); pg.evaluate("window.__sc=[4,3];window.__db.duels.forEach(d=>d.ends_at=new Date(Date.now()+1.9*864e5).toISOString())"); mark('later'); pg.evaluate("document.querySelector('.fm-feed .fm-row .fm-btn-icon,.fm-feed .fm-row button:nth-child(2)').click()"); w(2000)
def crew(pg, tap, typ, w):
    mark('go'); w(500); pg.evaluate('window.__mine=3'); mark('done'); pg.evaluate("document.querySelector('.fm-feed .fm-row button:nth-child(2)').click()"); w(1500); tp(pg, '[data-crew]', 'open', 1800)
def react(pg, tap, typ, w): mark('go'); tp(pg, '[data-act=react]', 'react', 500); tp(pg, '[data-act=rk][data-k=muscle]', 'muscle', 1600)
def face(pg, tap, typ, w):
    mark('go'); tp(pg, '#me-face', 'open', 500)
    for n, v in (('h1', 2), ('h2', 9), ('h3', 3)): tp(pg, f'#fc-o [data-p="1"][data-v="{v}"]', n, 260)
    tp(pg, '#fc-t [data-t=extra]', 'tab', 260); tp(pg, '#fc-o [data-p="5"][data-v="1"]', 'glasses', 600); tp(pg, '#fc-s', 'save', 1500)
T = {'form.tip.live': '1', 'form.tip.home': '1'}
SC = {'today': (me('Mia', **T), '#log', today, world('Mia', [])), 'bench': (me('Ben', **T), '#log', bench, world('Ben', [])),
      'duel': (me('Ana', **T), '#feed', duel, world('Ana', [P2, P1], duels=[DUEL])), 'crew': (me('Ana', **T), '#feed', crew, world('Ana', [P1, P2], crews=[CREW])), 'face': (dict(me('Leo', **T), **{'form.avatar.v1': {'c': 'a2003300'}}), '#me', face, dict(world('Leo', []), profiles=[dict(prof(x), avatar='a2003300' if x == 'Leo' else PIC[x]) for x in ID])), 'react': (me('Mia', **T), '#feed', react, world('Mia', [P1, P2]))}
r.SC = SC; r.MOCK = 'window.__promo=%s;' % json.dumps(dict(prog=PROG, duel=[ID['Ana'], ID['Leo']])) + r.MOCK
THEMES = ('midnight', 'sunrise', 'steel', 'lagoon', 'grape', 'inferno')
def one(k):
    MK.clear(); x = r.one(k)
    if x[1] != 'ERROR': t0 = json.load(open(f'{r.OUT}/{k}.json'))['frames'][0][0]; json.dump({n: t - t0 for n, t in MK}, open(f'{r.OUT}/{k}.marks.json', 'w')); return x + ({n: round(t - t0, 2) for n, t in MK},)
    return x
def themes(names):
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        for n in names:
            c = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, service_workers='block'); c.route('**/supabase.js', lambda x: x.fulfill(body=r.MOCK, content_type='application/javascript'))
            ls = {k: v if isinstance(v, str) else json.dumps(v) for k, v in dict(me('Ana', **T), **{'form.theme.v1': n}).items()}
            c.add_init_script('window.__seed=%s;var d=%s;for(var k in d)localStorage.setItem(k,d[k]);' % (json.dumps(world('Ana', [])), json.dumps(ls))); pg = c.new_page(); pg.goto('http://localhost:8765/index.html#me'); pg.wait_for_timeout(900); pg.screenshot(path=f'{r.OUT}/th_{n}.jpg', type='jpeg', quality=92); c.close()
        b.close()
if __name__ == '__main__':
    ks = sys.argv[1:] or list(SC) + ['themes']
    with ProcessPoolExecutor(3) as ex:
        h = ex.submit(themes, THEMES) if 'themes' in ks else None
        for x in ex.map(one, [k for k in ks if k != 'themes']): print(*x, flush=True)
        if h: h.result()
