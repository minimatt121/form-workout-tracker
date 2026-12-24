# 3.2 fixes: account switching, sync, password reset, stale day, restore, storage full. Prints ok/FAIL per check.
import json, sys, tempfile, datetime as dt
from contextlib import contextmanager
from playwright.sync_api import sync_playwright
BASE='http://localhost:8765/index.html'; MOCK=open('/tmp/bh/mock-state.js').read()
A='00000000-0000-0000-0000-00000000000a'; B='00000000-0000-0000-0000-00000000000b'
DONE={'form.onboarded.v1':'1','form.toured.v1':'1','form.swiped.v1':'1'}
fails=[]
def ck(n,ok,x=''):
    print('ok  ' if ok else 'FAIL',n,'' if ok else x)
    if not ok: fails.append(n)
def iso(h): return (dt.datetime.now(dt.timezone.utc)-dt.timedelta(hours=h)).strftime('%Y-%m-%dT%H:%M:%S.000Z')
def W(i,name='Squat',h=30): return dict(id='wkt-%05d-xx'%i,name=name,type='strength',sets=3,reps=5,weightKg=50,loggedAt=iso(h),updatedAt=1700000000000)
def row(w,u): return dict(id=w['id'],user_id=u,name=w['name'],type='strength',sets=3,reps=5,weight_kg=50,is_pb=False,hidden=False,logged_at=w['loggedAt'],updated_at='2026-01-01T00:00:00Z')
@contextmanager
def app(ls=None,seed=None,clock=None,hash='',init='',onb=True):
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        c=b.new_context(viewport={'width':390,'height':844},service_workers='block',timezone_id='Pacific/Auckland',locale='en-NZ',has_touch=True,accept_downloads=True)
        c.route('**/supabase.js',lambda r:r.fulfill(body=MOCK,content_type='application/javascript'))
        pg=c.new_page(); errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        d={k:(v if isinstance(v,str) else json.dumps(v)) for k,v in dict(DONE if onb else {},**(ls or {})).items()}
        pg.add_init_script('window.__seed=%s;if(!sessionStorage.__x){sessionStorage.__x=1;localStorage.clear();var d=%s;for(var k in d)localStorage.setItem(k,d[k]);}%s'%(json.dumps(seed or {}),json.dumps(d),init))
        if clock: pg.clock.install(time=clock)
        pg.goto(BASE+hash)
        if clock: pg.clock.run_for(800)
        pg.wait_for_timeout(500)
        try: yield pg
        finally: ck('no page errors',not errs,errs[:3]); b.close()
def ls(pg,k): return pg.evaluate('k=>JSON.parse(localStorage.getItem(k))',k)
def db(pg,t): return pg.evaluate("t=>JSON.parse(localStorage.getItem('__db'))[t]",t)
def go(pg,h,ms=400): pg.evaluate("h=>{location.hash=h}",h); pg.wait_for_timeout(ms)
def signin(pg,e,ms=2200): go(pg,'#feed'); pg.click('#auth-mode [data-m=in]'); pg.fill('#a-email',e); pg.fill('#a-pass','secret1'); pg.click('#auth [type=submit]'); pg.wait_for_timeout(ms)
def settings(pg): pg.evaluate("document.querySelector('[data-theme-open]').click()"); pg.wait_for_timeout(100); pg.evaluate("document.querySelectorAll('.fm-modal details').forEach(d=>d.open=true)")
def signout(pg): settings(pg); pg.click('#s-out'); pg.wait_for_timeout(500)
def restore(pg,data):
    f=tempfile.NamedTemporaryFile('w',suffix='.json',delete=False); json.dump(data,f); f.close(); settings(pg); pg.set_input_files('#s-file',f.name); pg.wait_for_timeout(500); m=pg.text_content('#s-msg'); pg.click('#mclose'); return m
ANNA={'form.workouts.v1':[W(1,'Anna squat')],'form.owner.v1':A,'form.name.v1':'Anna','form.body.v1':[{'id':'body-00001','date':'2026-12-01','weightKg':61}]}

def switch():
    with app(ANNA) as pg:
        pg.evaluate("sessionStorage.__fail=JSON.stringify({workouts:1,routines:1})")   # signal drops for the second person
        signin(pg,'b@x'); ck('Ben never sees Anna log offline',ls(pg,'form.workouts.v1')==[],ls(pg,'form.workouts.v1'))
        ck('body and name put away',not ls(pg,'form.body.v1') and pg.evaluate("localStorage.getItem('form.name.v1')")!='Anna')
        pg.evaluate("sessionStorage.removeItem('__fail')"); pg.reload(); pg.wait_for_timeout(2200)
        ck('nothing of Anna uploaded as Ben',db(pg,'workouts')==[],db(pg,'workouts'))
        signout(pg); pg.evaluate("sessionStorage.__fail=JSON.stringify({workouts:1})"); signin(pg,'a@x')
        ck('Anna gets hers back',[w['name'] for w in ls(pg,'form.workouts.v1')]==['Anna squat'] and len(ls(pg,'form.body.v1'))==1)
        pg.evaluate("sessionStorage.removeItem('__fail')"); pg.reload(); pg.wait_for_timeout(2200)
        ck('and it uploads as Anna',[(r['name'],r['user_id']) for r in db(pg,'workouts')]==[('Anna squat',A)],db(pg,'workouts'))
def starter():
    real=dict(id='real-push-1',user_id=A,name='My Real Push',days=[0,2,4],exercises=[{'name':'Bench press','type':'strength','sets':5,'reps':5}],updated_at='2026-01-01T00:00:00Z')
    with app(seed={'routines':[real]},onb=False) as pg:
        ck('sign-in offered in setup',pg.is_visible('#s-have')); pg.click('#wf [type=submit]'); pg.click('#wf [type=submit]')
        for d in (0,2,4): pg.click('#w-days [data-d="%d"]'%d)
        pg.click('#wf [type=submit]'); pg.click('#wf [type=submit]'); pg.wait_for_timeout(600); pg.click('#tour-skip'); pg.wait_for_timeout(300)
        signin(pg,'a@x'); r=db(pg,'routines'); ck('real plan kept',[(x['name'],x['days']) for x in r]==[('My Real Push',[0,2,4])],r)
        ck('phone shows real plan',[x['name'] for x in ls(pg,'form.routines.v1')]==['My Real Push'])
    with app(onb=False) as pg:
        pg.click('#s-have'); pg.wait_for_timeout(400); ck('goes to sign in',pg.get_attribute('#auth-mode [data-m=in]','aria-pressed')=='true' and pg.is_visible('#a-forgot'))
        pg.fill('#a-email','a@x'); pg.click('#a-forgot'); pg.wait_for_timeout(200); ck('reset email asked for',pg.evaluate('window.__reset[0]')=='a@x' and '#' not in pg.evaluate('window.__reset[1].redirectTo'))
def refuse():
    with app({'form.workouts.v1':[]},seed={'workouts':[row(W(7),A)]}) as pg:
        signin(pg,'b@x'); restore(pg,{'app':'form','workouts':[W(7),W(8,'Row')]}); pg.wait_for_timeout(2500)
        mine=[r['name'] for r in db(pg,'workouts') if r['user_id']==B]; ck('refused id does not block sync',sorted(mine)==['Row','Squat'],mine)
        ck('nothing left waiting',not any(ls(pg,'form.sync.v1').values()),ls(pg,'form.sync.v1'))
def undelete():
    with app({'form.workouts.v1':[],'form.owner.v1':A},seed={'session':A,'deleted_items':[{'kind':'workout','id':W(3)['id'],'user_id':A}]}) as pg:
        pg.wait_for_timeout(1500); m=restore(pg,{'app':'form','units':'lb','workouts':[W(3,'Back again')]}); pg.wait_for_timeout(2000); pg.reload(); pg.wait_for_timeout(2000)
        ck('restored workout stays',[w['name'] for w in ls(pg,'form.workouts.v1')]==['Back again'],m); ck('units restored',pg.evaluate("localStorage.getItem('form.units.v1')")=='lb')
def day():
    R=[dict(id='rt-day-%04d'%i,name=n,days=[i],exercises=[{'name':'Squat','type':'strength','sets':3,'reps':5}],updatedAt=1) for i,n in enumerate(['Mon plan','Tue plan','Wed plan','Thu plan','Fri plan','Sat plan','Sun plan'])]
    with app({'form.routines.v1':R},clock=dt.datetime(2026,12,24,7,0,tzinfo=dt.timezone.utc)) as pg:
        a=pg.text_content('#today-sess h2'); pg.clock.fast_forward(12*3600*1000); pg.clock.run_for(31000); b=pg.text_content('#today-sess h2'); ck('plan follows the day',(a,b)==('Thu plan','Fri plan'),(a,b))
def offline():
    with app(dict(ANNA,**{'form.auth.v1':'x'}),seed={'session':A},init="if(!window.__f1){window.__f1=1;window.__failP=1}") as pg:
        pg.wait_for_timeout(1500)
        pg.evaluate("sessionStorage.__fail=JSON.stringify({profiles:1})"); pg.reload(); pg.wait_for_timeout(600); go(pg,'#feed'); ck('offline start says so',pg.is_visible('#retry'))
        pg.evaluate("sessionStorage.removeItem('__fail');window.__fail={};window.dispatchEvent(new Event('online'))"); pg.wait_for_timeout(2000); ck('reconnects by itself',pg.is_visible('#f-share') and len(db(pg,'workouts'))==1)
        pg.evaluate("window.__offline=1"); signout(pg); ck('offline sign-out sticks',pg.evaluate("localStorage.getItem('form.auth.v1')") is None and pg.is_visible('#auth')); ck('signs out this phone only',pg.evaluate("window.__out.scope")=='local')
def leave():
    crew=[dict(id='c1',name='Private crew',goal_per_week=3,created_by=A,created_at=iso(500),crew_members=[dict(user_id=A,joined_at=iso(500),status='joined',profiles={'username':'anna','display_name':'Anna'})])]
    many=[W(i,'Lift %d'%i,h=30+i) for i in range(60)]
    with app({'form.owner.v1':A,'form.workouts.v1':many},seed={'session':A,'crews':crew}) as pg:
        go(pg,'#feed',1200); ck('crew shown','Private crew' in pg.text_content('#feed-top')); go(pg,'#log')
        for _ in range(6):
            if pg.query_selector('[data-id="wkt-00050-xx"]'): break
            m=pg.query_selector('#more-hist'); 
            if not m: break
            m.click()
        e=pg.query_selector('[data-id="wkt-00050-xx"]')
        if e: pg.evaluate("document.querySelector('[data-id=\"wkt-00050-xx\"]').click()"); pg.click('#e-share'); pg.wait_for_timeout(500); ck('older workout shared','Lift 50' in pg.evaluate("document.querySelector('#sh-w').selectedOptions[0].textContent")); pg.click('#mclose')
        else: ck('found entry 50',False)
        signout(pg); go(pg,'#feed'); ck('crew hidden after sign out',pg.text_content('#feed-top')=='')
def signup():
    with app() as pg:
        go(pg,'#feed'); pg.fill('#a-name','Ann'); pg.fill('#a-user','anna'); pg.fill('#a-email','new@x'); pg.fill('#a-pass','secret1'); pg.click('#auth [type=submit]'); pg.wait_for_timeout(700)
        ck('taken username explained','taken' in (pg.text_content('#p-msg') or '')); pg.fill('#p-user','ann2'); pg.click('#pf [type=submit]'); pg.wait_for_timeout(900); ck('then lets you in',pg.is_visible('#f-share'))
    with app(seed={'session':A},hash='#access_token=t&type=recovery') as pg:
        pg.evaluate("window.__emit('PASSWORD_RECOVERY')"); pg.wait_for_timeout(500); pg.fill('#np-p','brandnew1'); pg.click('#np [type=submit]'); pg.wait_for_timeout(700); ck('new password saved',pg.evaluate('window.__pw')=='brandnew1' and pg.is_visible('#f-share'))
    with app(hash='#error=access_denied&error_code=otp_expired&error_description=x') as pg: ck('expired link explained','expired' in (pg.text_content('#a-msg') or ''))
def full():
    with app() as pg:
        pg.evaluate("(()=>{let s='x'.repeat(1<<20),i=0;for(;s.length>200;){try{localStorage.setItem('z'+(i++),s)}catch(e){s=s.slice(0,s.length>>1)}}})()")
        m=restore(pg,{'app':'form','workouts':[W(i) for i in range(50)]}); ck('storage full is said','full' in m,m)
    with app() as pg:
        t=pg.evaluate("performance.now()"); restore(pg,{'app':'form','workouts':[W(i,'L%d'%(i%40),h=30+i) for i in range(8000)]}); pg.wait_for_function("(JSON.parse(localStorage.getItem('form.workouts.v1'))||[]).length===8000",timeout=20000); ck('8000 entries import fast',pg.evaluate("performance.now()")-t<6000,pg.evaluate("performance.now()")-t)
        ck('all marked to upload',len(ls(pg,'form.sync.v1')['w'])==8000)
def small():
    with app() as pg:
        pg.fill('#name','Leg press'); pg.fill('#fields [data-k=sets]','3'); pg.fill('#fields [data-k=reps]','5'); pg.fill('#fields [data-k=weightKg]','1,000'); pg.click('#form [type=submit]'); ck('1,000 is a thousand',ls(pg,'form.workouts.v1')[0]['weightKg']==1000)
        settings(pg); go(pg,'#week',200); 
        with pg.expect_download() as d: settings(pg); pg.click('#s-exp')
        ck('backup file named FitKada',d.value.suggested_filename.startswith('fitkada-backup-')); pg.wait_for_timeout(700); go(pg,'#log'); ck('going back closes the sheet',not pg.query_selector('.fm-modal'))
        go(pg,'#timer'); pg.click('#tm-modes [data-m=int]'); pg.click('#tm-go'); ck('rounds locked while running',pg.is_disabled('#tm-opts [data-st=rounds]')); pg.click('#tm-go'); ck('unlocked when paused',pg.is_enabled('#tm-opts [data-st=rounds][data-max]'))
        settings(pg); pg.click('#s-redo'); pg.wait_for_timeout(200); ck('no name left behind','Form' not in pg.evaluate("document.title+document.querySelector('.fm-brand').textContent"))
def redo():
    R=[dict(id='rt-redo-0001',name='Mine',days=[1,3],exercises=[{'name':'Squat','type':'strength','sets':3,'reps':5}],updatedAt=1)]
    with app({'form.routines.v1':R}) as pg:
        settings(pg); pg.click('#s-redo'); pg.click('#wf [type=submit]'); pg.click('#wf [type=submit]'); pg.click('#w-days [data-d="1"]'); pg.click('#wf [type=submit]'); ck('redo drops the day',ls(pg,'form.routines.v1')[0]['days']==[3]); pg.click('#s-back'); pg.click('#w-days [data-d="1"]'); pg.click('#wf [type=submit]'); ck('back brings it back',ls(pg,'form.routines.v1')[0]['days']==[1,3])
ALL=dict(switch=switch,starter=starter,refuse=refuse,undelete=undelete,day=day,offline=offline,leave=leave,signup=signup,full=full,small=small,redo=redo)
for n in (sys.argv[1:] or ALL):
    print('--',n)
    try: ALL[n]()
    except Exception as e: ck(n+' ran',False,repr(e)[:400])
print('RESULT','FAILED '+str(fails) if fails else 'all ok'); sys.exit(bool(fails))
