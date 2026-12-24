# 3.4: exercise list in the plan editor, undo, week progress, rest day, shared sets, update prompt. Prints ok/FAIL.
import sys, json, shutil, tempfile, threading, http.server, functools
sys.argv=sys.argv[:1]
exec(open('/tmp/bh/t/t26.py').read().split('def switch()')[0])
MON='2026-12-14T09:00:00'; WED='2026-12-16T09:00:00'  # Monday, Wednesday
E_=lambda n:{'name':n,'type':'strength','sets':3,'reps':8}
UP={'id':'rt-up-000001','name':'Upper A','days':[0],'exercises':[E_('Bench press'),E_('Barbell row')],'updatedAt':1}
LO={'id':'rt-lo-000001','name':'Lower A','days':[3],'exercises':[E_('Squat'),E_('Leg press')],'updatedAt':1}
def L(i,n,at): return dict(id='wkt-%05d-xx'%i,name=n,type='strength',sets=3,reps=5,weightKg=50,loggedAt=at,updatedAt=1700000000000)
def names(pg): return pg.evaluate("[...document.querySelectorAll('#r-ex [data-f=name]')].map(x=>x.value)")
def editor():
    with app(hash='#week',ls={'form.workouts.v1':[W(1,'My odd lift')]}) as pg:
        pg.click('[data-day="0"]'); pg.click('#dy-plan'); ck('list is ready at once',pg.is_visible('.fm-sg .lv-pick button')); ck('recent ones first',pg.text_content('.fm-sg .lv-pick button b')=='My odd lift')
        pg.click('.fm-sg [data-g=Chest]'); pg.click('.fm-sg [data-n="Incline bench press"]'); ck('one tap picks it',names(pg)==['Incline bench press'] and not pg.is_visible('.fm-sg'))
        pg.click('#r-add'); pg.fill('#r-ex [data-f=name] >> nth=1','tread'); ck('typing filters',pg.locator('.fm-sg [data-n]').count()==2); pg.click('.fm-sg [data-n="Treadmill run"]')
        ck('cardio switches to minutes',pg.locator('#r-ex [data-f=type]').nth(1).input_value()=='cardio' and pg.is_visible('#r-ex [data-f=durationMin]')); pg.fill('#r-ex [data-f=durationMin]','20')
        pg.click('#r-add'); pg.fill('#r-ex [data-f=name] >> nth=2','<i>Sled</i>'); pg.click('.fm-sg [data-n] >> nth=0'); ck('own exercise, escaped',names(pg)[2]=='<i>Sled</i>')
        pg.click('#r-ex [data-ps] >> nth=0'); pg.locator('#r-ex .fm-pr [data-k=weightKg]').nth(1).fill('70')
        pg.click('#r-ex [data-x="0"]'); ck('undo offered',pg.text_content('#r-undo b')=='Incline bench press' and len(names(pg))==2); pg.click('#r-undo')
        ck('undo restores it in place with its sets',names(pg)[0]=='Incline bench press' and pg.locator('#r-ex .fm-pr [data-k=weightKg]').nth(1).input_value()=='70' and not pg.is_visible('#r-undo'))
        ck('no sideways scroll',pg.evaluate('document.documentElement.scrollWidth<=innerWidth&&document.querySelector(".fm-modal").scrollWidth<=document.querySelector(".fm-modal").clientWidth'))
        pg.click('#rf [type=submit]'); ck('saved',[x['name'] for x in ls(pg,'form.routines.v1')[0]['exercises']]==['Incline bench press','Treadmill run','<i>Sled</i>'])
def progress():
    logs=[L(1,'Bench press','2026-12-13T21:00:00.000Z'),L(2,'Barbell row','2026-12-13T21:00:00.000Z')]
    with app({'form.routines.v1':[UP,LO],'form.workouts.v1':logs},clock=WED,hash='#week') as pg:
        t=[x.strip() for x in pg.locator('.fm-day').all_text_contents()]; ck('finished day says Done','Done' in t[0] and pg.locator('.fm-day-ck').count()==1,t); ck('later day does not','2 exercises' in t[3],t)
        go(pg,'#log',0); pg.clock.run_for(500); s=pg.text_content('#today-sess'); ck('rest day says what is next','Rest day' in s and 'Tomorrow: Lower A, 2 exercises' in s,s)
    with app({'form.routines.v1':[UP,LO],'form.workouts.v1':logs[:1]},clock=MON,hash='#week') as pg: ck('part done counts and can go on','1 of 2 done' in pg.text_content('.fm-day >> nth=0') and pg.is_visible('.fm-day [data-rs]'))
    with app({'form.routines.v1':[UP],'form.workouts.v1':[L(1,'Bench press','2026-12-06T21:00:00.000Z')]},clock=MON,hash='#week') as pg: ck('last week does not count','2 exercises' in pg.text_content('.fm-day >> nth=0'))
def streak():
    get=lambda pg:(pg.is_visible('#streak-n') and pg.text_content('#streak-n')) or '0'
    both=[L(1,'Bench press','2026-12-13T21:00:00.000Z'),L(2,'Squat','2026-12-09T21:00:00.000Z')]  # Mon 14, Thu 10 (Auckland)
    with app({'form.routines.v1':[UP,LO],'form.workouts.v1':both},clock=WED) as pg: ck('rest days keep the streak',get(pg)=='2',get(pg))
    top=".fm-profstats b:visible >> nth=0"
    with app({'form.routines.v1':[UP,LO],'form.workouts.v1':both},clock=WED,hash='#me') as pg: ck('Me shows the same streak',pg.text_content(top)=='2',pg.text_content(top))
    row=lambda w:dict(id=w['id'],user_id=B,name=w['name'],type='strength',sets=3,reps=5,weight_kg=50,logged_at=w['loggedAt'],updated_at=w['loggedAt'],hidden=False)
    rr=lambda r:dict(id=r['id'],user_id=B,name=r['name'],days=r['days'],exercises=r['exercises'],updated_at='2026-12-01T00:00:00Z')
    with app({'form.owner.v1':A},clock=WED,hash='#p-ben',seed={'session':A,'workouts':[row(w) for w in both],'routines':[rr(UP),rr(LO)],'friendships':[dict(id=1,requester=A,addressee=B,status='accepted')]}) as pg:
        pg.clock.run_for(2500); pg.wait_for_selector(top); ck("a friend's profile too",pg.text_content(top)=='2',pg.text_content(top))
    with app({'form.routines.v1':[UP,LO],'form.workouts.v1':both[1:]},clock=WED) as pg: ck('a missed training day ends it',get(pg)=='0',get(pg))
    with app({'form.workouts.v1':both},clock=WED) as pg: ck('no plan: every day counts, as before',get(pg)=='0',get(pg))
def update():
    d=tempfile.mkdtemp(); shutil.copytree('/tmp/bh/app',d+'/a'); H=type('H',(http.server.SimpleHTTPRequestHandler,),{'log_message':lambda *a:None})
    s=http.server.ThreadingHTTPServer(('localhost',8766),functools.partial(H,directory=d+'/a')); threading.Thread(target=s.serve_forever,daemon=True).start()
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); c=b.new_context(viewport={'width':390,'height':844}); pg=c.new_page(); pg.add_init_script("localStorage.setItem('form.onboarded.v1','1');localStorage.setItem('form.toured.v1','1')")
        pg.goto('http://localhost:8766/index.html'); pg.wait_for_timeout(2500); ck('no prompt on first visit',not pg.query_selector('#fm-upd'))
        f=d+'/a/sw.js'; t=open(f).read(); open(f,'w').write(t+'\n// new'); pg.evaluate("navigator.serviceWorker.getRegistration().then(r=>r.update())"); pg.wait_for_timeout(2500); ck('prompt when a new version lands',pg.is_visible('#fm-upd'))
        pg.click('#fm-upd'); pg.wait_for_timeout(1200); ck('refreshes and goes away',not pg.query_selector('#fm-upd')); b.close()
    s.shutdown()
for f in (editor,progress,streak,update): print('--',f.__name__); f()
print('RESULT','FAILED '+str(fails) if fails else 'all ok')
