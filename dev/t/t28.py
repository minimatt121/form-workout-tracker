# Weekly plans and a different weight per set. Prints ok/FAIL per check.
import json, sys, tempfile, datetime as dt
from contextlib import contextmanager
from playwright.sync_api import sync_playwright
BASE='http://localhost:8765/index.html'; MOCK=open('/tmp/bh/mock-state.js').read(); APP='/tmp/bh/app/index.html'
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
def app(ls=None,seed=None,clock=None,hash='',init='',onb=True,vp=(390,844)):
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        c=b.new_context(viewport={'width':vp[0],'height':vp[1]},service_workers='block',timezone_id='Pacific/Auckland',locale='en-NZ',has_touch=True,accept_downloads=True)
        c.route('**/supabase.js',lambda r:r.fulfill(body=MOCK,content_type='application/javascript'))
        pg=c.new_page(); pg.set_default_timeout(6000); errs=[]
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
MON=dt.datetime(2026,12,21,1,0,tzinfo=dt.timezone.utc)   # a Monday in Auckland
R=lambda pg: ls(pg,'form.routines.v1') or []
WO=lambda pg: ls(pg,'form.workouts.v1') or []
def nxt(pg): pg.click('#wf [type=submit]'); pg.wait_for_timeout(120)
def fresh(pg): nxt(pg); nxt(pg)
def week(pg): return {d:[r for r in R(pg) if d in r['days']] for d in range(7)}
def goal(pg): return pg.evaluate("localStorage.getItem('form.goal.v1')")
def wide(pg): return pg.evaluate("Math.max(document.documentElement.scrollWidth-innerWidth,...[...document.querySelectorAll('.fm-welcome,.fm-modal,.lv-body')].map(e=>e.scrollWidth-e.clientWidth))")<=0
def small(pg,root): return pg.evaluate("r=>[...document.querySelectorAll(r+' button,'+r+' summary')].filter(b=>b.offsetParent&&(b.offsetHeight<44||b.offsetWidth<38)&&!b.closest('.fm-brand')).map(b=>b.className+b.textContent+b.offsetHeight)",root)
def saved(pg,rid=None):
    'ids in a saved routine, by name'
    return {r['name']:r for r in R(pg)}
def rows(pg,root): return pg.evaluate("r=>[...document.querySelectorAll(r+' .fm-pr')].map(x=>[...x.querySelectorAll('input')].map(i=>i.value))",root)
def setrow(pg,root,i,w,r): x=pg.locator(root+' .fm-pr').nth(i); x.locator('[data-k=weightKg]').fill(str(w)); x.locator('[data-k=reps]').fill(str(r))
def sl(x): return [(round(s['w'],6),s['r']) for s in x.get('setList') or []]
def rt(id,name,days,ex,**k): return dict(dict(id=id,name=name,days=days,exercises=ex,updatedAt=1),**k)
BP={'name':'Bench press','type':'strength','sets':3,'reps':8}

def splits():
    ids=[(2,'full-body-2'),(3,'full-body-3'),(3,'dumbbell-full-body-3'),(3,'push-pull-legs-3'),(4,'upper-lower'),(4,'anterior-posterior'),(5,'upper-lower-ppl'),(6,'push-pull-legs-6')]
    first={}; names=set()
    with app(onb=False) as pg:
        fresh(pg); pg.click('[data-go=list]'); ck('3 days is the default',pg.get_attribute('#w-n [data-n="3"]','aria-pressed')=='true')
        for n,i in ids:
            pg.click('#w-n [data-n="%d"]'%n); first.setdefault(n,(pg.get_attribute('#w-tpl .fm-tpl >> nth=0','data-s'),'Recommended' in pg.text_content('#w-tpl .fm-tpl >> nth=0')))
            pg.click('[data-s="%s"]'%i); ck(i+' shows 7 days, %d with a session'%n,pg.locator('#w-prev>*').count()==7 and pg.locator('#w-prev .fm-pd').count()==n and wide(pg)); nxt(pg)
            w=week(pg); used=[d for d in w if w[d]]; ck(i+' fills every training day',len(used)==n and all(len(w[d])==1 and len(w[d][0]['exercises'])>=5 for d in used),used)
            ck(i+' sessions are separate, goal follows',len(R(pg))==n and goal(pg)==str(n),(len(R(pg)),goal(pg)))
            ex=[x for r in R(pg) for x in r['exercises']]; names|={x['name'] for x in ex}
            ck(i+' has sets and a rep range or a hold',all(x['sets'] and x.get('restSec') and (x.get('repsMax',0)>x.get('reps',99) or x.get('holdSec')) and not x.get('weightKg') for x in ex))
            pg.click('#s-back'); ck(i+' undone with Back',R(pg)==[] and goal(pg) is None,goal(pg)); pg.click('#s-back')
        ck('recommended one comes first',first=={2:('full-body-2',True),3:('full-body-3',True),4:('upper-lower',True),5:('upper-lower-ppl',True),6:('push-pull-legs-6',True)},first)
        ck('labels','For experienced lifters' in pg.text_content('#w-tpl')); pg.click('#w-n [data-n="3"]'); ck('home label','Home, dumbbells only' in pg.text_content('#w-tpl'))
        ck('nothing too small to tap',small(pg,'.fm-welcome')==[],small(pg,'.fm-welcome'))
    # every exercise belongs to a muscle: log one set of each and read "Sets this week"
    lib=open(APP).read(); import re
    grp=re.search(r"var LIB_GROUPS = \{(.*?)\n  \};",lib,re.S).group(1); known={n.strip().lower() for l in re.findall(r"'(.*?)'",grp) for n in l.split(',')}
    ck('every exercise is in the library',not [n for n in names if n.lower() not in known],[n for n in names if n.lower() not in known])
    now=iso(0); log=[dict(id='mus-%05d-xx'%k,name=n,type='strength',sets=1,reps=5,weightKg=1,loggedAt=now,updatedAt=1) for k,n in enumerate(sorted(names))]
    with app({'form.workouts.v1':log},hash='#me') as pg: t=pg.evaluate("document.querySelector('#muscles').textContent"); ck('none count as Other','Other' not in t,t)
def monday():
    with app(onb=False,clock=MON) as pg:
        fresh(pg); pg.click('[data-go=list]'); pg.click('[data-s=full-body-3]'); pg.click('#w-move'); pg.click('#w-days [data-d="2"]'); pg.click('#w-days [data-d="4"]')
        ck('only Monday left: cannot be used yet',pg.is_disabled('#wf [type=submit]') and 'Pick 2 more days' in pg.text_content('#w-gap')); pg.click('#w-std'); ck('usual days come back',pg.is_enabled('#wf [type=submit]'))
        pg.click('#w-days [data-d="0"]'); pg.click('#w-days [data-d="5"]'); nxt(pg); ck('a moved day keeps its session',sorted(d for r in R(pg) for d in r['days'])==[2,4,5],R(pg)); pg.click('#s-back')
        for d in (1,3): pg.click('#w-move') if pg.query_selector('#w-move') else None; pg.click('#w-days [data-d="%d"]'%d)
        ck('too many days: says so',pg.is_disabled('#wf [type=submit]') and 'Turn 2 days off' in pg.text_content('#w-gap')); D=pg.eval_on_selector_all('#w-days [aria-pressed=true]','e=>e.map(x=>+x.dataset.d)')
        pg.click('#w-fit'); pg.click('[data-s=upper-lower-ppl]'); nxt(pg); ck('the plan that fits uses the same days',sorted(d for r in R(pg) for d in r['days'])==D and len(D)==5,(D,R(pg)))
        nxt(pg); pg.clock.run_for(900); ck('tour fits a finished plan',bool(pg.query_selector('.fm-tour'))); pg.click('#tour-skip'); pg.clock.run_for(600)
        go(pg,'#week',100); ck('five sessions in My week',pg.locator('#routines .fm-day:not(.fm-day-r)').count()==5 and 'about 2.5 kg' in pg.text_content('#routines .fm-tip'))
def own():
    with app(onb=False,vp=(360,740)) as pg:
        fresh(pg); ck('choice fits 360',wide(pg)); pg.click('[data-go=own]')
        for d in (0,2,4): pg.click('#w-days [data-d="%d"]'%d)
        ck('says what is empty','Plan Monday'==pg.text_content('#wf [type=submit]') and pg.locator('.fm-od-n').count()==3)
        def plan(name,ex): pg.fill('#r-name',name); pg.fill('#r-ex [data-f=name]',ex); pg.click('#rf [type=submit]'); pg.wait_for_timeout(150)
        nxt(pg); ck('editor sits on top',pg.evaluate("document.elementFromPoint(180,300).closest('#rf')!==null")); plan('Push','Bench press')
        ck('led to the next day','Next: plan Wednesday'==pg.text_content('#wf [type=submit]') and not pg.query_selector('.fm-modal') and '2 days to go' in pg.text_content('.fm-setup-p'),pg.text_content('.fm-welcome'))
        nxt(pg); ck('offers a new or planned session',pg.is_visible('[data-new]') and pg.is_visible('[data-rep]')); pg.click('[data-new]'); plan('Pull','Lat pulldown')
        pg.click('[data-oc="0"]'); pg.click('[data-to="4"]'); pg.wait_for_timeout(100); w=week(pg)
        ck('Monday copied to Friday',[w[d][0]['name'] if w[d] else None for d in range(7)]==['Push',None,'Pull',None,'Push',None,None]); ck('all planned','Done'==pg.text_content('#wf [type=submit]') and 'Every training day' in pg.text_content('.fm-setup-p'))
        pg.click('#w-days [data-d="5"]'); ck('own week fits 360',wide(pg) and small(pg,'.fm-welcome')==[],small(pg,'.fm-welcome')); pg.click('#w-later'); ck('goal is the training days',goal(pg)=='4'); nxt(pg); pg.wait_for_timeout(900); pg.click('#tour-skip'); go(pg,'#week')
        ck('My week says what is left','Still to plan: Sat' in pg.text_content('#routines')); pg.reload(); pg.wait_for_timeout(500); pg.click('#routines [data-plan=own]'); ck('picks up where it stopped','plan Saturday' in pg.text_content('#wf [type=submit]')); nxt(pg); pg.click('[data-rep] >> nth=0'); pg.wait_for_timeout(100); nxt(pg)
        ck('closed and complete',not pg.query_selector('.fm-welcome') and 'Still to plan' not in pg.text_content('#routines') and sum(map(bool,week(pg).values()))==4)
def change():
    mine=rt('rt-mine-0001','My push',[0,3],[dict(BP,sets=5)]); star=rt('rt-star-0001','Leg day',[4],[{'name':'Squat','type':'strength','sets':3,'reps':8},{'name':'Romanian deadlift','type':'strength','sets':3,'reps':10},{'name':'Leg press','type':'strength','sets':3,'reps':10},{'name':'Calf raise','type':'strength','sets':3,'reps':15}],tpl=True)
    with app({'form.routines.v1':[mine,star],'form.goal.v1':'3'},hash='#week') as pg:
        pg.click('#routines [data-plan=pick]'); pg.click('[data-go=list]'); pg.click('#w-n [data-n="4"]'); pg.click('[data-s=upper-lower]'); nxt(pg)
        ck('asks before replacing',len(R(pg))==2 and 'Yes, replace' in pg.text_content('#wf [type=submit]') and 'My push' in pg.text_content('.fm-box') and 'Leg day' not in pg.text_content('.fm-box')); nxt(pg)
        s=saved(pg); ck('old week kept, untouched starter gone',s['My push']['days']==[] and 'Leg day' not in s and len(s)==5,list(s)); ck('on My week with Other routines','Other routines' in pg.text_content('#routines') and not pg.query_selector('.fm-welcome')); ck('goal is now 4',goal(pg)=='4')
        pg.click('[data-day="0"]'); pg.click('.fm-modal [data-re]'); pg.fill('#r-ex [data-f=reps] >> nth=0','5-7'); pg.click('#r-days [data-d="6"]'); pg.click('#rf [type=submit]'); pg.wait_for_timeout(200); x=saved(pg)['Upper A']
        ck('every day stays editable',x['days']==[0,6] and (x['exercises'][0]['reps'],x['exercises'][0]['repsMax'],x['exercises'][0]['restSec'])==(5,7,150),x['exercises'][0]); ck('goal follows a day added later',goal(pg)=='5',goal(pg))
    with app(hash='#week') as pg:
        ck('no plan: prominent choice',pg.is_visible('#routines [data-plan=list].fm-btn-primary')); pg.click('#routines [data-plan=list]'); pg.click('[data-s=full-body-3]'); nxt(pg); ck('no question when there is nothing to replace',len(R(pg))==3)
def starters():
    old=rt('rt-star-0002','Full body',[0,2],[{'name':'Squat','type':'strength','sets':3,'reps':8},{'name':'Bench press','type':'strength','sets':3,'reps':8},{'name':'Seated cable row','type':'strength','sets':3,'reps':10},{'name':'Shoulder press','type':'strength','sets':3,'reps':10},{'name':'Plank','type':'misc','durationMin':3}],tpl=True)
    real=dict(id='real-push-1',user_id=A,name='My Real Push',days=[0,2],exercises=[dict(BP)],updated_at='2026-01-01T00:00:00Z')
    with app({'form.routines.v1':[old]},seed={'routines':[real]}) as pg: signin(pg,'a@x'); ck('old starter gives way to the account plan',[r['name'] for r in R(pg)]==['My Real Push'],R(pg))
    with app({'form.routines.v1':[dict(old,exercises=[dict(BP,sets=4)])]},seed={'routines':[real]}) as pg: signin(pg,'a@x'); ck('a changed one does not',sorted(r['name'] for r in R(pg))==['Full body','My Real Push'],R(pg))
    with app(seed={'routines':[real]},hash='#week') as pg:
        pg.click('#routines [data-plan=list]'); pg.click('[data-s=full-body-3]'); nxt(pg); pg.reload(); pg.wait_for_timeout(500); signin(pg,'a@x'); ck('new starter gives way too, after a reload',[r['name'] for r in R(pg)]==['My Real Push'],[r['name'] for r in R(pg)])
    with app({'form.routines.v1':[old]}) as pg: restore(pg,{'app':'form','workouts':[],'routines':[rt('rt-back-0001','Backup day',[0],[dict(BP,setList=[{'w':60,'r':8},{'w':70,'r':6}],restSec=120,repsMax=10)])]}); r=R(pg); ck('restore replaces the starter, keeps the sets',[x['name'] for x in r]==['Backup day'] and sl(r[0]['exercises'][0])==[(60,8),(70,6)] and r[0]['exercises'][0]['weightKg']==70,r)
def junk():
    bad=[dict(BP,repsMax='x',restSec=-4,setList='no'),dict(BP,name='B',repsMax=4,restSec=1e9,setList=[{'w':'a','r':0}]),{'name':'Plank','type':'flexibility','sets':3,'holdSec':40},{'name':'Hold','type':'flexibility','durationMin':5,'holdSec':'<b>'}]
    with app({'form.routines.v1':[rt('rt-junk-0001','<i>J</i>',[0],bad)]},hash='#week') as pg:
        pg.evaluate("document.querySelector('[data-day=\"0\"]').click()"); t=pg.text_content('.fm-modal'); ck('bad extras are dropped','NaN' not in t and 'undefined' not in t and '3 × 40 sec' in t,t); pg.click('[data-re]'); pg.click('#rf [type=submit]'); x=R(pg)[0]['exercises']; ck('and cleaned on save',not any(k in x[0] or k in x[1] for k in('repsMax','restSec','setList')) and x[2]['durationMin']==2 and x[2]['holdSec']==40 and 'holdSec' not in x[3],x)
def plan_sets(u,w):
    with app({'form.units.v1':u,'form.routines.v1':[rt('rt-sets-0001','Push',[0],[dict(BP,weightKg=60)])]},clock=MON,hash='#week') as pg:
        E='#r-ex .fm-exrow[data-i="0"]'
        def edit(): pg.click('[data-day="0"]') if not pg.query_selector('.fm-modal') else None; pg.click('.fm-modal [data-re]')
        edit(); ck(u+' starts simple',not rows(pg,E)); pg.click(E+' [data-ps]'); shown=rows(pg,E); ck(u+' prefilled from one weight',len(shown)==3 and shown[0][1]=='8' and wide(pg) and small(pg,E+' .fm-ps')==[],(shown,small(pg,E+' .fm-ps')))
        pg.click('#rf [type=submit]'); x=R(pg)[0]['exercises'][0]; ck(u+' untouched weight is exactly 60 kg',x['weightKg']==60 and all(s['w']==60 for s in x['setList']),x)
        edit(); pg.click(E+' [data-ps]'); [setrow(pg,E,i,w[i],r) for i,r in enumerate((8,8,6))]; pg.click(E+' [data-sadd]'); setrow(pg,E,3,'','12'); pg.click('#r-add'); ck(u+' typed sets survive adding an exercise',rows(pg,E)[3]==['','12'] and rows(pg,E)[1][0]==w[1],rows(pg,E))
        pg.click('#rf [type=submit]'); kg=[float(v)*(0.45359237 if u=='lb' else 1) for v in w]+[0]; x=R(pg)[0]['exercises'][0]
        ck(u+' plan stores every set',all(abs(a['w']-b)<1e-9 for a,b in zip(x['setList'],kg)) and [s['r'] for s in x['setList']]==[8,8,6,12] and (x['sets'],x['reps'])==(4,6) and abs(x['weightKg']-kg[2])<1e-9,x)
        pg.click('[data-day="0"]'); t=pg.text_content('.fm-plan'); ck(u+' plan text','4 sets · %s, %s, %s, BW %s'%(w[0],w[1],w[2],u) in t,t)
        pg.reload(); pg.clock.run_for(800); before=json.dumps(R(pg)[0]['exercises']); edit(); ck(u+' reopens per set',[r[0] for r in rows(pg,E)]==[*w,''],rows(pg,E)); pg.click('#rf [type=submit]'); ck(u+' saving again changes nothing',json.dumps(R(pg)[0]['exercises'])==before)
        edit(); pg.locator(E+' [data-sdel]').nth(3).click(); setrow(pg,E,0,w[0],''); pg.click('#rf [type=submit]'); ck(u+' blank reps are asked for',pg.query_selector('#rf') is not None and 'reps' in pg.text_content('#r-ex .fm-exrow .fm-error')); setrow(pg,E,0,w[0],8); pg.click(E+' [data-ps]'); pg.click('#rf [type=submit]'); x=R(pg)[0]['exercises'][0]
        ck(u+' back to one weight',not x.get('setList') and (x['sets'],x['reps'])==(3,6) and abs(x['weightKg']-kg[2])<1e-9,x)
def log_sets(u,w):
    kg=[float(v)*(0.45359237 if u=='lb' else 1) for v in w]; same=lambda x:len(x.get('setList') or [])==3 and all(abs(a['w']-b)<1e-9 for a,b in zip(x['setList'],kg))
    with app({'form.units.v1':u}) as pg:
        F='#fields'; pg.fill('#name','Bench press'); pg.fill(F+' [data-k=sets]','3'); pg.fill(F+' [data-k=reps]','8'); pg.fill(F+' [data-k=weightKg]',w[0]); pg.click(F+' [data-ps]'); [setrow(pg,F,i,w[i],8-i) for i in (1,2)]; ck(u+' quick form fits',wide(pg)); pg.click('#form [type=submit]'); x=WO(pg)[0]
        ck(u+' quick form stores every set',same(x) and [s['r'] for s in x['setList']]==[8,7,6] and x['sets']==3 and abs(x['weightKg']-kg[2])<1e-9 and x['reps']==6,x); ck(u+' form is empty again',not rows(pg,F) and pg.input_value(F+' [data-k=sets]')=='')
        pg.reload(); pg.wait_for_timeout(500); G='#edit'; pg.click('.fm-hist'); ck(u+' edit opens per set',[r[0] for r in rows(pg,G)]==w,rows(pg,G)); pg.fill('#e-name','Bench'); pg.click('#edit [type=submit]'); y=WO(pg)[0]; ck(u+' renaming keeps the sets',y['setList']==x['setList'] and y['name']=='Bench',y)
        pg.click('.fm-hist'); setrow(pg,G,1,w[2],5); pg.locator(G+' [data-sdel]').nth(0).click(); pg.click('#edit [type=submit]'); y=WO(pg)[0]; ck(u+' edited sets saved',y['sets']==2 and [s['r'] for s in y['setList']]==[5,6] and abs(y['setList'][0]['w']-kg[2])<1e-9 and y['setList'][1]['w']==x['setList'][2]['w'],y)
        pg.click('.fm-hist'); pg.click(G+' [data-ps]'); pg.click('#edit [type=submit]'); y=WO(pg)[0]; ck(u+' one weight again','setList' not in y and (y['sets'],y['reps'])==(2,6),y)
    P=dict(BP,setList=[{'w':kg[0],'r':8},{'w':kg[1],'r':8},{'w':kg[2],'r':8}])
    with app({'form.units.v1':u,'form.routines.v1':[rt('rt-sess-0001','Push',[0],[P,{'name':'Squat','type':'strength','sets':2,'reps':5}])]},clock=MON) as pg:
        S='#today-sess .fm-check[data-i="0"]'; ck(u+' today shows the planned sets','3 × 8 · %s %s'%(', '.join(w),u) in pg.text_content(S),pg.text_content(S)); pg.click(S+' [data-xo]'); setrow(pg,S,2,w[2],5); pg.reload(); pg.clock.run_for(800)
        pg.click(S+' [data-xo]'); ck(u+' draft survives a reload',rows(pg,S)==[[w[0],'8'],[w[1],'8'],[w[2],'5']],rows(pg,S)); T='#today-sess .fm-check[data-i="1"]'; pg.click(T+' [data-xo]'); pg.click(T+' [data-ps]'); setrow(pg,T,0,w[0],5); ck(u+' today fits',wide(pg) and small(pg,T+' .fm-ps')==[],small(pg,T+' .fm-ps'))
        pg.click('#sess-all'); ck(u+' log all waits for blank reps',len(WO(pg))==0 and 'highlighted' in pg.text_content('#sess-all-n')); setrow(pg,T,1,w[1],4); pg.click('#sess-all'); W1={x['name']:x for x in WO(pg)}
        ck(u+' log all stores every set',same(W1['Bench press']) and [s['r'] for s in W1['Bench press']['setList']]==[8,8,5] and [s['r'] for s in W1['Squat']['setList']]==[5,4],W1)
    last=dict(id='wkt-last-01',name='Bench press',type='strength',sets=3,reps=6,weightKg=kg[2],setList=[{'w':kg[i],'r':8-i} for i in range(3)],loggedAt='2026-12-14T01:00:00.000Z',updatedAt=1)
    for tag,lg,reps in (('the plan',[],['8','8','8']),('last time',[last],['8','7','6'])):
        with app({'form.units.v1':u,'form.workouts.v1':lg,'form.routines.v1':[rt('rt-live-0001','Push',[0],[dict(P,restSec=150)])]},clock=MON) as pg:
            pg.click('#today-sess .fm-btn-primary'); got=pg.eval_on_selector_all('.lv-row .lv-in[data-k=w]','e=>e.map(x=>x.value)'),pg.eval_on_selector_all('.lv-row .lv-in[data-k=r]','e=>e.map(x=>x.value)'); ck(u+' live starts from '+tag,got==(w,reps) and 'Rest 2:30' in pg.text_content('.lv-tools'),got)
            pg.click('.lv-row [data-tick] >> nth=0'); ck(u+' ticking keeps the other weights ('+tag+')',pg.eval_on_selector_all('.lv-row .lv-in[data-k=w]','e=>e.map(x=>x.value)')==w); [pg.click('.lv-row [data-tick] >> nth=%d'%k) for k in (1,2)]; pg.click('[data-fin]'); ck(u+' finished with every set ('+tag+')',same(WO(pg)[0]),WO(pg)[0])
def kg(): plan_sets('kg',['60','70','82.5']); log_sets('kg',['60','70','82.5'])
def lb(): plan_sets('lb',['135','155','182.5']); log_sets('lb',['135','155','182.5'])
def hold():
    ex=[{'name':'Plank','type':'flexibility','sets':3,'holdSec':45,'durationMin':2.25,'restSec':45},{'name':'Walking lunge','type':'strength','sets':3,'reps':10,'repsMax':12,'each':1,'restSec':90}]
    with app({'form.routines.v1':[rt('rt-hold-0001','Core',[0],ex)]},clock=MON) as pg:
        t=pg.text_content('#today-sess'); ck('holds and sides in plain words','3 × 45 sec' in t and '3 × 10–12 each side' in t,t); pg.click('#today-sess [data-log="0"]'); w=WO(pg)[0]; ck('a hold logs its time',w['durationMin']==2.25 and 'sets' not in w and '2 min 15 sec' in pg.text_content('#list'),(w,pg.text_content('#list')))
        pg.click('#today-sess .fm-btn-primary'); ck('live has one line per hold',pg.locator('.lv-row [data-k=hs]').count()==3 and pg.input_value('.lv-row [data-k=hs] >> nth=0')=='45'); pg.click('.lv-row [data-tick] >> nth=0'); ck('rest starts after a hold',pg.is_visible('.lv-rest') and pg.text_content('.lv-rest b')=='0:45',pg.text_content('.lv-rest b'))
        pg.fill('.lv-row [data-k=hs] >> nth=1','30'); pg.click('.lv-row [data-tick] >> nth=1'); pg.click('[data-fin]'); pg.click('[data-f=ok]'); ck('live holds add up',WO(pg)[0]['durationMin']==1.25 or WO(pg)[1]['durationMin']==1.25,WO(pg))
    ramp=dict(id='wkt-ramp-001',name='Bench press',type='strength',sets=3,reps=8,weightKg=80,setList=[{'w':w,'r':8} for w in (60,70,80)],loggedAt='2026-12-14T01:00:00.000Z',updatedAt=1)
    with app({'form.workouts.v1':[ramp],'form.routines.v1':[rt('rt-ramp-0001','P',[0],[BP])]},clock=MON) as pg: pg.click('#today-sess .fm-btn-primary'); pg.click('.lv-sug'); got=pg.eval_on_selector_all('.lv-row .lv-in[data-k=w]','e=>e.map(x=>x.value)'); ck('going up keeps the steps between sets',got==['62.5','72.5','82.5'],got)
    done=dict(id='wkt-lun-0001',name='Bench press',type='strength',sets=3,reps=8,weightKg=60,loggedAt='2026-12-14T01:00:00.000Z',updatedAt=1)
    for r,want in ((8,False),(10,True)):
        with app({'form.workouts.v1':[dict(done,reps=r)],'form.routines.v1':[rt('rt-prog-0001','P',[0],[dict(BP,repsMax=10)])]},clock=MON) as pg: pg.click('#today-sess .fm-btn-primary'); ck('more weight is suggested only at the top of the range (%d)'%r,bool(pg.query_selector('.lv-sug'))==want)
def syncing():
    P=dict(BP,setList=[{'w':60,'r':8},{'w':70,'r':8},{'w':80,'r':6}],repsMax=10,restSec=150); wk=dict(id='wkt-sync-001',name='Bench press',type='strength',sets=2,reps=5,weightKg=80,setList=[{'w':60,'r':8},{'w':80,'r':5}],loggedAt=iso(30),updatedAt=1700000000000)
    with app({'form.routines.v1':[rt('rt-sync-0001','Push',[0],[P])],'form.workouts.v1':[wk]}) as pg:
        signin(pg,'a@x'); D=ls(pg,'__db'); ck('uploaded with every set',D['workouts'][0]['set_list']==wk['setList'] and len(D['routines'][0]['exercises'][0]['setList'])==3,D['workouts'])
    with app({'form.owner.v1':A},seed=D) as pg:
        pg.wait_for_timeout(1800); x=R(pg)[0]['exercises'][0]; ck('a second phone gets the plan',sl(x)==[(60,8),(70,8),(80,6)] and x['restSec']==150 and x['weightKg']==80,x); ck('and the log',sl(WO(pg)[0])==[(60,8),(80,5)])
        go(pg,'#log'); pg.click('.fm-hist'); pg.click('#edit [data-ps]'); pg.click('#edit [type=submit]'); pg.wait_for_timeout(1500); D2=ls(pg,'__db'); ck('one weight again reaches the account',D2['workouts'][0]['set_list'] is None,D2['workouts'])
    D2['session']=A
    with app({'form.owner.v1':A,'form.workouts.v1':[wk]},seed=D2) as pg: pg.wait_for_timeout(1800); ck('and the first phone',not WO(pg)[0].get('setList') and WO(pg)[0]['reps']==5,WO(pg)); pg.evaluate("location.hash='#p-anna'"); pg.wait_for_timeout(700); t=pg.text_content('#prof-root'); ck('profile shows the planned sets','60, 70, 80 kg' in t,t[:300])
ALL=dict(splits=splits,monday=monday,own=own,change=change,starters=starters,junk=junk,kg=kg,lb=lb,hold=hold,syncing=syncing)
for n in (sys.argv[1:] or ALL):
    print('--',n)
    try: ALL[n]()
    except Exception as e: ck(n+' ran',False,repr(e)[:400])
print('RESULT','FAILED '+str(fails) if fails else 'all ok'); sys.exit(bool(fails))
