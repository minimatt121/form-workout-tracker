# 3.5: 2-3 sets, time in the gym, today-only time, old plan update, reminders, phone frame. Prints ok/FAIL.
import sys, json, re
sys.argv=sys.argv[:1]
exec(open('/tmp/bh/t/t26.py').read().split('def switch()')[0])
FRI='2026-12-18T09:00:00'; THU='2026-12-17T09:00:00'; MON='2026-12-14T09:00:00'
R=lambda pg:ls(pg,'form.routines.v1') or []
sets=lambda r:sum(x['sets'] for x in r['exercises'])
def use(pg,n,sid,m=None):
    pg.click('#routines [data-plan]'); 
    if pg.query_selector('[data-go=list]'): pg.click('[data-go=list]')
    pg.click(f'#w-n [data-n="{n}"]')
    if m: pg.click(f'#w-min [data-m="{m}"]')
    pg.click(f'[data-s="{sid}"]'); pg.click('#wf [type=submit]'); pg.wait_for_timeout(100)
    if pg.query_selector('#wf [type=submit]'): pg.click('#wf [type=submit]')
    pg.wait_for_timeout(200)
def plans():
    got={}
    for m in (30,45,60,90,120):
        with app(hash='#week',clock=MON) as pg:
            use(pg,4,'upper-lower',m); r=R(pg); got[m]=sum(len(x['exercises']) for x in r)
            ck(f'{m} min: 2 or 3 sets only',len(r)==4 and all(x['sets'] in (2,3) for q in r for x in q['exercises']))
            b=[x for q in r for x in q['exercises'] if x['name'] in ('Bench press','Squat','Romanian deadlift','Deadlift','Barbell row')]; ck(f'{m} min: big lifts 6 to 8',len(b)==5 and all((x['reps'],x['repsMax'])==(6,8) for x in b))
            go(pg,'#log'); t=int(re.search(r'About (\d+) min',pg.text_content('.fm-tmins'))[1]); ck(f'{m} min: fits',t<=m,t)
    ck('more time, more exercises',got[30]<got[45]<=got[60]<got[90]<got[120],got)
def change():
    with app(hash='#week',clock=MON) as pg:
        use(pg,4,'upper-lower'); a=R(pg); ck('one hour unless told otherwise','1 hour' in pg.text_content('#wk-mins'))
        a[1]['exercises'][0]['weightKg']=80; pg.evaluate("v=>localStorage.setItem('form.routines.v1',v)",json.dumps(a)); pg.reload(); pg.wait_for_timeout(500)
        pg.click('#wk-mins'); ck('says own days stay','changed yourself' in pg.text_content('.fm-modal')); pg.click('#mn-p [data-m="30"]'); b=R(pg)
        ck('ready-made days get shorter',sets(b[0])<sets(a[0]) and [x['id'] for x in a]==[x['id'] for x in b]); ck('changed day untouched',b[1]['exercises']==a[1]['exercises']); ck('shown','30 min' in pg.text_content('#wk-mins'))
        pg.click('#wk-mins'); pg.click('#mn-p [data-m="60"]'); ck('and back again',R(pg)[0]['exercises']==a[0]['exercises'])
def today():
    prev=dict(id='wkt-prev-00001',name='Bench press',type='strength',sets=5,reps=8,weightKg=60,loggedAt='2026-12-07T01:00:00.000Z',updatedAt=1)
    with app({'form.workouts.v1':[prev]},hash='#week',clock=MON) as pg:
        use(pg,4,'upper-lower'); full=R(pg); go(pg,'#log'); n=pg.locator('#today-sess .fm-check').count(); ck('plan decides the sets, last time the weight','3 × 8 · 60 kg' in pg.text_content('#today-sess .fm-check >> nth=0'),pg.text_content('#today-sess .fm-check >> nth=0'))
        pg.click('#today-sess .fm-tmins'); pg.click('#td-p [data-m="30"]'); m=pg.locator('#today-sess .fm-check').count(); ck('shorter today',m<n,(m,n)); ck('two sets','2 × 8 · 60 kg' in pg.text_content('#today-sess .fm-check >> nth=0'))
        ck('plan itself unchanged',R(pg)==full); go(pg,'#week'); ck('week counts the short version',f'{m} exercises' in pg.text_content('.fm-day-t')); go(pg,'#log')
        pg.fill('#today-sess .fm-check >> nth=0 >> [data-k=reps]','7') if pg.is_visible('#today-sess .fm-check >> nth=0 >> [data-k=reps]') else None
        pg.click('#today-sess [data-log="0"]'); ck('logged right one',ls(pg,'form.workouts.v1')[0]['name']=='Bench press' and ls(pg,'form.workouts.v1')[0]['sets']==2)
        pg.click('#today-sess [data-live]'); pg.wait_for_timeout(300); L=ls(pg,'form.live.v1'); ck('live workout is short too',len(L['ex'])==m,len(L['ex']))
    own={'id':'rt-own-000001','name':'Mine','days':[0],'updatedAt':1,'exercises':[dict(name='Bench press',type='strength',sets=4,reps=5,setList=[dict(w=60,r=5),dict(w=70,r=5),dict(w=80,r=5),dict(w=90,r=5)])]+[dict(name=x,type='strength',sets=4,reps=10) for x in ('Lift a','Lift b','Lift c','Lift d','Lift e')]}
    with app({'form.routines.v1':[own]},hash='#log',clock=MON) as pg:
        pg.click('#today-sess .fm-tmins'); pg.click('#td-p [data-m="30"]'); ck('own plan trims today','2 sets' in pg.text_content('#today-sess .fm-check >> nth=0') or '60, 70' in pg.text_content('#today-sess .fm-check >> nth=0'),pg.text_content('#today-sess .fm-check >> nth=0')); ck('own plan is safe',R(pg)[0]['exercises'][0]['sets']==4)
        pg.click('#today-sess .fm-tmins'); pg.click('.fm-modal [data-m="0"]'); ck('back to usual',pg.locator('#today-sess .fm-check').count()==6)
        pg.evaluate("localStorage.setItem('form.today.v1','{bad')"); pg.reload(); pg.wait_for_timeout(500); ck('damaged setting is ignored',pg.locator('#today-sess .fm-check').count()==6)
def old():
    q=lambda n,s,a,b,t:dict(name=n,type='strength',sets=s,reps=a,repsMax=b,restSec=t)
    o=dict(id='rt-old-000001',name='Push',days=[0],tpl=True,updatedAt=1,exercises=[q('Bench press',4,6,8,150),q('Incline dumbbell press',3,8,10,120),q('Overhead press',3,8,10,120),q('Cable fly',2,12,15,60),q('Lateral raise',5,12,15,60),q('Tricep pushdown',3,10,12,60)])
    with app({'form.routines.v1':[o]},hash='#week',clock=MON) as pg:
        ck('offers the update',pg.is_visible('#wk-up')); ck('changes nothing by itself',R(pg)[0]['exercises'][4]['sets']==5); pg.click('#wk-up'); pg.click('#mn-p [data-m="60"]')
        ck('3 sets at most now',max(x['sets'] for x in R(pg)[0]['exercises'])==3 and R(pg)[0]['days']==[0]); ck('offer is gone',not pg.query_selector('#wk-up'))
def reminders():
    up={'id':'rt-up-000001','name':'Upper, A','days':[0,3],'exercises':[dict(name='Bench press',type='strength',sets=3,reps=8)],'updatedAt':1}
    with app({'form.routines.v1':[up]},hash='#week',clock=MON) as pg:
        ck('off at first','Off' in pg.text_content('#wk-rem')); pg.click('#wk-rem'); pg.fill('#rm-at','18:30')
        with pg.expect_download() as d: pg.click('#rm-cal')
        t=open(d.value.path(),newline='').read(); ck('calendar file',t.count('BEGIN:VEVENT')==2 and 'DTSTART:20261214T183000\r\n' in t and 'DTSTART:20261217T183000' in t and 'BYDAY=MO' in t and 'BYDAY=TH' in t and 'SUMMARY:Train: Upper\\, A' in t,t[:400]); ck('time kept',ls(pg,'form.remind.v1')=={'on':False,'at':'18:30'})
        ck('asks for an account',('Sign in' in pg.text_content('.fm-modal'))); pg.click('#rm-on'); pg.wait_for_timeout(300); ck('goes to sign in',pg.evaluate('location.hash')=='#feed')
    # phone app: its own notifications
    cap="window.__n=[];window.Capacitor={isNativePlatform:()=>true,Plugins:{LocalNotifications:{requestPermissions:async()=>({display:window.__deny?'denied':'granted'}),getPending:async()=>({notifications:window.__n}),cancel:async(x)=>{window.__n=window.__n.filter(n=>!x.notifications.some(y=>y.id===n.id))},schedule:async(x)=>{window.__n=window.__n.concat(x.notifications)}}}};"
    with app({'form.routines.v1':[up]},hash='#week',clock='2026-12-13T20:00:00',init=cap) as pg:
        pg.click('#wk-rem'); pg.click('#rm-on'); pg.wait_for_timeout(200); N=pg.evaluate("window.__n.map(n=>({d:n.schedule.at.getDay(),h:n.schedule.at.getHours(),b:n.body}))"); ck('native: four weeks of training days',len(N)==8 and {x['d'] for x in N}=={1,4} and N[0]['h']==17 and N[0]['b']=='Upper, A is on today.',N[:2])
        ck('shows the time',pg.is_visible('#rm-off')); pg.click('#mclose'); ck('label',re.search('5:00',pg.text_content('#wk-rem')) is not None,pg.text_content('#wk-rem'))
        go(pg,'#log'); pg.fill('#today-sess [data-k=reps]','8') if pg.is_visible('#today-sess [data-k=reps]') else (pg.click('#today-sess [data-xo]'),pg.fill('#today-sess [data-k=reps]','8')); pg.click('#today-sess [data-log]'); pg.clock.run_for(2500); pg.wait_for_timeout(200); ck('trained already: no reminder today',pg.evaluate('window.__n.length')==7,pg.evaluate('window.__n.length'))
        go(pg,'#week'); pg.click('#wk-rem'); pg.click('#rm-off'); pg.wait_for_timeout(200); ck('off clears them',pg.evaluate('window.__n.length')==0)
        pg.evaluate('window.__deny=1'); pg.click('#rm-on'); pg.wait_for_timeout(200); ck('refused: stays off',ls(pg,'form.remind.v1')['on'] is False)
def push():
    sub="""(()=>{const e='https://fcm.googleapis.com/fcm/send/test';let s=null;const mk=()=>({endpoint:e,toJSON:()=>({endpoint:e,keys:{p256dh:'k',auth:'a'}}),unsubscribe:async()=>{s=null;return true}});const reg={pushManager:{getSubscription:async()=>s,subscribe:async(o)=>{window.__k=o.applicationServerKey.length;return s=mk()}},update:async()=>{}};
     Object.defineProperty(navigator,'serviceWorker',{value:{ready:Promise.resolve(reg),getRegistration:async()=>reg,register:async()=>reg,addEventListener(){},controller:null}});window.PushManager=window.PushManager||function(){};window.Notification=function(){};Notification.permission='default';Notification.requestPermission=async()=>Notification.permission=window.__deny?'denied':'granted'})();"""
    up={'id':'rt-up-000001','name':'Upper A','days':[0,3],'exercises':[dict(name='Bench press',type='strength',sets=3,reps=8)],'updatedAt':1}
    with app({'form.routines.v1':[up],'form.owner.v1':A},seed={'session':A},hash='#feed',init=sub) as pg:
        pg.wait_for_timeout(1500); go(pg,'#week'); pg.click('#wk-rem'); pg.fill('#rm-at','06:15'); pg.click('#rm-on'); pg.wait_for_timeout(500); d=db(pg,'reminders') or []; ck('saved for this phone',len(d)==1 and d[0]['at']=='06:15' and d[0]['days']=={'0':'Upper A','3':'Upper A'} and d[0]['tz']=='Pacific/Auckland' and pg.evaluate('window.__k')==65,d)
        ck('on',pg.is_visible('#rm-off')); pg.click('#rm-off'); pg.wait_for_timeout(400); ck('off removes it',(db(pg,'reminders') or [])==[])
        pg.evaluate('window.__deny=1'); pg.click('#rm-on'); pg.wait_for_timeout(300); ck('blocked is explained','blocked' in pg.text_content('.fm-modal') and pg.is_visible('#rm-cal'),pg.text_content('.fm-modal'))
def frame():
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); c=b.new_context(viewport={'width':1280,'height':800},service_workers='block'); pg=c.new_page(); E=[]; pg.on('pageerror',lambda e:E.append(str(e)))
        pg.goto('http://localhost:8765/#week'); pg.wait_for_timeout(1500); ck('computer: opens in the phone',pg.url.endswith('phone.html#week'),pg.url); f=pg.frame('fitkada-phone'); ck('page inside, setup showing',f is not None and f.is_visible('.fm-welcome')); ck('phone size',f.evaluate('innerWidth')==390)
        ck('no errors',not E,E); c.close()
        c=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,service_workers='block'); pg=c.new_page(); pg.goto('http://localhost:8765/phone.html#week'); pg.wait_for_timeout(900); ck('phone: always the app itself','phone.html' not in pg.url,pg.url); b.close()
if __name__=='__main__':
    for f in (plans,change,today,old,reminders,push,frame):
        print('--',f.__name__)
        try: f()
        except Exception as e: ck(f.__name__+' crashed',False,str(e)[:500])
    print('RESULT','FAILED '+str(fails) if fails else 'all ok')
