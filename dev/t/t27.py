# Planning a day, with real finger taps: remove, name, save problems, every way into the editor. Prints ok/FAIL per check.
import json, sys
from contextlib import contextmanager
from concurrent.futures import ProcessPoolExecutor
from playwright.sync_api import sync_playwright
BASE='http://localhost:8765/index.html'; MOCK=open('/tmp/bh/mock-state.js').read()
A='00000000-0000-0000-0000-00000000000a'
DONE={'form.onboarded.v1':'1','form.toured.v1':'1','form.swiped.v1':'1'}
fails=[]
def ck(n,ok,x=''):
    print('ok  ' if ok else 'FAIL',n,'' if ok else x)
    if not ok: fails.append(n)
def X(n): return dict(name=n,type='strength',sets=3,reps=8,weightKg=60)
def R(i,n,days,ex): return dict(id='rt-plan-%04d'%i,name=n,days=days,exercises=[X(e) for e in ex],updatedAt=1)
PUSH=R(1,'Push',[1],['Bench press','Incline press','Dips'])
@contextmanager
def app(ls=None,vp=(390,844),signed=False,onb=True):
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        c=b.new_context(viewport={'width':vp[0],'height':vp[1]},service_workers='block',timezone_id='Pacific/Auckland',locale='en-NZ',has_touch=True,is_mobile=True)
        c.set_default_timeout(4000); c.route('**/supabase.js',lambda r:r.fulfill(body=MOCK,content_type='application/javascript'))
        pg=c.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        d=dict(DONE if onb else {},**(ls or {}));
        if signed: d['form.owner.v1']=A
        d={k:(v if isinstance(v,str) else json.dumps(v)) for k,v in d.items()}
        pg.add_init_script('window.__seed=%s;if(!sessionStorage.__x){sessionStorage.__x=1;localStorage.clear();var d=%s;for(var k in d)localStorage.setItem(k,d[k]);}'%(json.dumps({'session':A} if signed else {}),json.dumps(d)))
        pg.goto(BASE); pg.wait_for_timeout(700)
        try: yield pg
        finally: ck('no page errors',not errs,errs[:2]); b.close()
def rs(pg): return json.loads(pg.evaluate("localStorage.getItem('form.routines.v1')") or '[]')
def week(pg): pg.evaluate("location.hash='#week'"); pg.wait_for_timeout(700)
def plan(pg,d=0): week(pg); pg.tap('[data-day="%d"]'%d); pg.tap('#dy-plan')
def edit(pg,d=1): week(pg); pg.tap('[data-day="%d"]'%d); pg.tap('.fm-modal [data-re]')
def n(pg): return pg.locator('#r-ex .fm-exrow').count()
def save(pg): pg.tap('#rf [type=submit]'); pg.wait_for_timeout(150)
def is_open(pg): return bool(pg.query_selector('#rf'))
def name(pg,i,t): pg.locator('#r-ex [data-f=name]').nth(i).fill(t)
def names(pg): return pg.evaluate("[...document.querySelectorAll('#r-ex [data-f=name]')].map(x=>x.value)")
def finger(pg,sel):
    'taps the middle of every match by position, and reports what a finger would hit'
    return pg.evaluate("""s=>[...document.querySelectorAll(s)].map(b=>{b.scrollIntoView({block:'center'});var r=b.getBoundingClientRect(),t=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return {w:r.width,h:r.height,hit:b.contains(t),inside:r.left>=0&&r.right<=innerWidth}})""",sel)
def seen(pg): return pg.evaluate("""()=>{var p=[...document.querySelectorAll('#rf .fm-error')].filter(x=>x.textContent)[0];if(!p)return null;var r=p.getBoundingClientRect();return {t:p.textContent,vis:r.top>=0&&r.bottom<=innerHeight&&p.contains(document.elementFromPoint(r.x+5,r.y+r.height/2)),f:document.activeElement.dataset.f||document.activeElement.id}}""")

def owner():
    'exactly what the owner hit: a refused save, then nothing worked any more'
    with app() as pg:
        plan(pg); pg.tap('#r-add'); pg.fill('#r-name',''); save(pg); ck('blank plan stays open',is_open(pg)); s=seen(pg); ck('says what is missing, in view',bool(s) and s['vis'] and s['f']=='name',s)
        k=n(pg); pg.locator('#r-ex [data-x]').last.tap(); ck('remove works after a refused save',n(pg)==k-1,(k,n(pg)))
        pg.tap('#r-add'); ck('add works after a refused save',n(pg)==k,n(pg)); name(pg,0,'Bench press'); save(pg)
        ck('saves without a name',[(r['name'],r['days'],[e['name'] for e in r['exercises']]) for r in rs(pg)]==[('Monday workout',[0],['Bench press'])],rs(pg)); ck('shows the saved day',not is_open(pg) and 'Monday workout' in (pg.text_content('#mt') if pg.query_selector('#mt') else ''))
    with app() as pg:
        plan(pg); pg.fill('#r-name','Chest'); save(pg); name(pg,0,'Bench press') if n(pg) else None; save(pg); ck('named, refused, then saves',[r['name'] for r in rs(pg)]==['Chest'],rs(pg))
def remove():
    for vp in ((390,844),(360,640),(360,360)):
        with app({'form.routines.v1':[PUSH]},vp=vp) as pg:
            edit(pg); pg.wait_for_timeout(400); f=finger(pg,'#r-ex [data-x]'); ck('%dx%d remove is 44px and reachable'%vp,len(f)==3 and all(b['w']>=44 and b['h']>=44 and b['hit'] and b['inside'] for b in f),f)
            f=finger(pg,'#rf [type=submit],#r-add,#r-del'); ck('buttons not squashed',all(b['h']>=40 and b['hit'] for b in f),f); w=pg.evaluate("document.querySelector('#r-ex [data-f=name]').clientWidth"); ck('exercise name readable',w>=200,w)
            pg.locator('#r-ex [data-f=name]').nth(1).tap(); pg.tap('#r-ex [data-x="1"]'); ck('middle one goes, with the box focused',names(pg)==['Bench press','Dips'],names(pg))
            pg.tap('#r-ex [data-dn="0"]'); pg.tap('#r-ex [data-x="0"]'); ck('right one goes after moving',names(pg)==['Bench press'],names(pg))
            pg.tap('#r-ex [data-x="0"]'); ck('last one goes, clear empty state',n(pg)==0 and pg.is_visible('#r-none') and pg.is_visible('#r-add')); save(pg); s=seen(pg); ck('empty plan says so, in view',bool(s) and s['vis'] and s['f']=='r-add',s)
            pg.tap('#r-add'); name(pg,0,'Row'); save(pg); ck('saved after emptying',[[e['name'] for e in r['exercises']] for r in rs(pg)]==[['Row']],rs(pg))
def naming():
    with app({'form.routines.v1':[R(2,'Monday workout',[0],['Squat'])]}) as pg:
        plan(pg,2); ck('name filled in',pg.input_value('#r-name')=='Wednesday workout'); pg.tap('#r-days [data-d="2"]'); pg.tap('#r-days [data-d="0"]'); ck('follows the day, stays unique',pg.input_value('#r-name')=='Monday workout 2',pg.input_value('#r-name'))
        pg.fill('#r-name','<b>Legs</b> & "x"'); pg.tap('#r-days [data-d="4"]'); ck('typed name kept',pg.input_value('#r-name')=='<b>Legs</b> & "x"'); name(pg,0,'<img src=x>'); save(pg); ck('shows where it went, escaped',not pg.query_selector('.fm-modal b b,.fm-modal img') and '<b>Legs</b>' in pg.text_content('#mt'),pg.text_content('#mt'))
    with app({'form.routines.v1':[PUSH]}) as pg: edit(pg); pg.fill('#r-name','  '); save(pg); ck('emptied name keeps the old one',not is_open(pg) and rs(pg)[0]['name']=='Push',rs(pg))
def fields():
    with app({'form.routines.v1':[PUSH]},vp=(360,640)) as pg:
        edit(pg); pg.locator('#r-ex [data-f=reps]').first.fill('8.5'); save(pg); s=seen(pg); ck('bad number shown at its box',bool(s) and s['vis'] and s['f']=='reps' and 'whole' in s['t'],s)
        pg.locator('#r-ex [data-f=reps]').first.fill('9'); pg.tap('#r-add'); pg.locator('#r-ex [data-f=reps]').last.fill('abc'); save(pg); ck('blank row ignored, even with a bad number',not is_open(pg) and len(rs(pg)[0]['exercises'])==3 and rs(pg)[0]['exercises'][0]['reps']==9,rs(pg))
    with app() as pg:
        plan(pg); pg.tap('#r-ex [data-f=name]'); pg.keyboard.type('Squat'); pg.keyboard.press('Enter'); ck('keyboard Next does not save',is_open(pg) and rs(pg)==[] and pg.evaluate("document.activeElement.dataset.f")=='sets')
        pg.touchscreen.tap(4,400); ck('stray tap beside keeps the plan',is_open(pg)); pg.tap('#mclose') if is_open(pg) else None; ck('X closes',not is_open(pg))
def routes():
    def make(pg,label):
        ck(label+': editor open, nothing over it',is_open(pg) and not pg.query_selector('.fm-tour') and pg.evaluate("(()=>{const e=document.querySelector('#r-ex [data-x]');e.scrollIntoView({block:'center'});const r=e.getBoundingClientRect();return !!document.elementFromPoint(r.x+r.width/2,r.y+r.height/2).closest('[data-x]')})()")); pg.tap('#r-add'); pg.tap('#r-ex [data-x="0"]'); ck(label+': removes',n(pg)==1); save(pg); name(pg,0,'Squat'); save(pg); ck(label+': saves',not is_open(pg) and rs(pg)[-1]['name']=='Monday workout',rs(pg))
    def setup(pg):
        for _ in range(2): pg.tap('#wf [type=submit]')
        pg.tap('[data-go=own]'); pg.tap('#w-days [data-d="0"]'); pg.tap('#wf [type=submit]'); pg.wait_for_timeout(300)
    with app(onb=False) as pg:
        setup(pg); make(pg,'in first setup')
    with app() as pg:
        pg.evaluate("document.querySelector('[data-theme-open]').click();document.querySelectorAll('.fm-modal details').forEach(d=>d.open=true)"); pg.tap('#s-redo'); pg.wait_for_timeout(200); setup(pg); make(pg,'in redo setup')
    with app(signed=True) as pg:
        pg.wait_for_timeout(900); plan(pg); make(pg,'signed in'); pg.wait_for_timeout(2200); d=pg.evaluate("JSON.parse(localStorage.getItem('__db')).routines.map(r=>r.name)"); ck('signed in: uploaded',d==['Monday workout'],d)
    with app() as pg:
        week(pg); pg.tap('[data-day="0"]'); pg.wait_for_timeout(700); pg.go_back(); pg.wait_for_timeout(300); ck('Back closes the day',not pg.query_selector('.fm-modal')); plan(pg); pg.wait_for_timeout(700); make(pg,'after Back')
    with app({'form.routines.v1':[dict(PUSH,days=[])]}) as pg: week(pg); pg.tap('.fm-rname[data-re]'); ck('loose routine opens',n(pg)==3); pg.tap('#r-ex [data-x="2"]'); save(pg); ck('loose routine saves',len(rs(pg)[0]['exercises'])==2)
ALL=dict(owner=owner,remove=remove,naming=naming,fields=fields,routes=routes)
def one(k):
    import io, contextlib; o=io.StringIO(); fails.clear()
    with contextlib.redirect_stdout(o):
        print('--',k)
        try: ALL[k]()
        except Exception as e: ck(k+' ran',False,repr(e)[:300])
    return o.getvalue(),list(fails)
if __name__=='__main__':
    bad=[]
    with ProcessPoolExecutor(5) as ex:
        for out,f in ex.map(one,sys.argv[1:] or ALL): print(out,end=''); bad+=f
    print('RESULT','FAILED '+str(bad) if bad else 'all ok'); sys.exit(bool(bad))
