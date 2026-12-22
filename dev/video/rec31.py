import json, time, os, base64
from playwright.sync_api import sync_playwright
MOCK=open('/tmp/social/mock.js').read()
FINGER=open('/tmp/demo/rec.py').read().split('FINGER = """')[1].split('"""')[0]
DRAG=open('/tmp/demo/rec.py').read().split('DRAG = """')[1].split('"""')[0]
marks=[]; frames=[]
import datetime as dt
td=dt.datetime.now().weekday(); X=lambda n,s,r:{"name":n,"type":"strength","sets":s,"reps":r}
R=[{"id":"rtpush0001","name":"Push day","days":[td],"exercises":[X("Bench press",3,8),X("Shoulder press",3,10),X("Tricep pushdown",3,12)],"updatedAt":1}]
W=[];ago=lambda d:(dt.datetime.now(dt.timezone.utc)-dt.timedelta(days=d)).isoformat().replace('+00:00','Z')
for k in range(6):
    for n,rr,w,inc in (("Bench press",8,60,2.5),("Shoulder press",10,30,1.25),("Tricep pushdown",12,25,1.25)): W.append({"id":"old%s%04d"%(n[0]*4,k),"name":n,"type":"strength","sets":3,"reps":rr,"weightKg":w-inc*k,"loggedAt":ago(7*(k+1)),"updatedAt":1})
for i,(n,rr,w,s) in enumerate((("Squat",8,80,4),("Romanian deadlift",10,70,3),("Lat pulldown",10,55,4),("Bicep curl",12,12.5,3))): W.append({"id":"week%06d"%i,"name":n,"type":"strength","sets":s,"reps":rr,"weightKg":w,"loggedAt":ago(0.02),"updatedAt":1})
LS={'form.onboarded.v1':'1','form.toured.v1':'1','form.swiped.v1':'1','form.theme3.v1':'1','form.theme.v1':'midnight','form.routines.v1':json.dumps(R),'form.workouts.v1':json.dumps(sorted(W,key=lambda w:w['loggedAt'],reverse=True))}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--force-device-scale-factor=2'])
    c=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,service_workers='block')
    c.route('**/supabase.js',lambda r:r.fulfill(body=MOCK,content_type='application/javascript'))
    c.add_init_script(FINGER)
    c.add_init_script("if(!sessionStorage.__x){sessionStorage.__x=1;localStorage.clear();var d="+json.dumps(LS)+";for(var k in d)localStorage.setItem(k,d[k]);}")
    pg=c.new_page(); os.makedirs('/tmp/gym/fr',exist_ok=True); cdp=c.new_cdp_session(pg)
    def onf(ev):
        fn='/tmp/gym/fr/%05d.jpg'%len(frames); open(fn,'wb').write(base64.b64decode(ev['data'])); frames.append((ev['metadata']['timestamp'],fn))
        try: cdp.send('Page.screencastFrameAck',{'sessionId':ev['sessionId']})
        except Exception: pass
    cdp.on('Page.screencastFrame',onf)
    def M(l): marks.append((time.time(),l)); print('mark',l,flush=True)
    def W_(ms): pg.wait_for_timeout(ms)
    def tap(sel,after=250):
        el=pg.locator(sel).first; el.scroll_into_view_if_needed(); W_(100); el.hover(); W_(230); el.click(); W_(after)
    def drag(x0,x1,y=430,ms=700): pg.evaluate(DRAG,[x0,x1,y,ms]); W_(500)
    OLD=open('/tmp/w/old.html').read()
    def scroll(y,ms):
        pg.evaluate("([y,ms])=>new Promise(r=>{const s=scrollY,t0=performance.now();(function f(t){const k=Math.min(1,(t-t0)/ms),e=k<.5?2*k*k:1-Math.pow(-2*k+2,2)/2;scrollTo(0,s+(y-s)*e);k<1?requestAnimationFrame(f):r()})(t0)})",[y,ms])
    pg.route('**/index.html',lambda r:r.fulfill(body=OLD,content_type='text/html'))
    pg.goto('http://localhost:8765/index.html'); W_(800)
    cdp.send('Page.startScreencast',{'format':'jpeg','quality':90,'maxWidth':2000,'maxHeight':2000}); W_(300)
    M('old'); W_(900); scroll(1500,2600); W_(500)
    pg.unroute('**/index.html'); pg.evaluate("scrollTo(0,0)"); pg.reload(); W_(900)
    row=lambda i,j:'.lv-row[data-i="%d"][data-j="%d"]'%(i,j)
    M('new'); W_(900); scroll(500,1500); W_(700); scroll(0,700); W_(300)
    M('edit'); tap('#today-sess .fm-check[data-i="0"] [data-xo]',500); pg.locator('#today-sess .fm-check[data-i="0"] [data-k=weightKg]').click(click_count=3); W_(150); pg.keyboard.type('62.5',delay=110); W_(700)
    tap('#today-sess .fm-check[data-i="0"] .fm-round',1500)
    M('quick'); tap('#form-tog',1500); tap('#types [data-t=cardio]',1000); tap('#form-tog',500)
    M('hist'); pg.evaluate("document.querySelector('.fm-history').scrollIntoView({behavior:'smooth',block:'start'})"); W_(1500); tap('#hist-tog',500); pg.keyboard.type('squat',delay=110); W_(1300); tap('#hist-tog',500); scroll(0,500)
    M('live'); tap('#today-sess [data-live]',1300); [tap(row(0,j)+' [data-tick]',550) for j in range(3)]; W_(1500); tap('#live [data-min]',500)
    M('week'); pg.evaluate("location.hash='#week'"); W_(2300)
    M('me'); pg.evaluate("location.hash='#me'"); W_(1500); scroll(420,900); tap('.fm-more summary',900); tap('#page-dashboard .fm-foldd summary',500); pg.evaluate("document.querySelector('#stats').scrollIntoView({behavior:'smooth',block:'center'})"); W_(1500)
    M('timer'); pg.evaluate("location.hash='#timer'"); W_(1100); tap('[data-rs-len="120"]',700); tap('#page-timer .fm-foldd summary',1300)
    M('set'); tap('#page-timer [data-theme-open]',1000); tap('.fm-set >> nth=0',900); tap('[data-th=sunrise]',900); tap('#mclose',300); pg.evaluate("location.hash='#log'"); W_(1700)
    W_(500); cdp.send('Page.stopScreencast'); c.close(); b.close()
json.dump({'frames':frames,'marks':marks},open('/tmp/gym/frames.json','w')); print(len(frames),[m[1] for m in marks])
