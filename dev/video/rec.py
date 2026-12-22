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
    pg.goto('http://localhost:8765/index.html')
    cdp.send('Page.startScreencast',{'format':'jpeg','quality':90,'maxWidth':2000,'maxHeight':2000}); W_(900)
    row=lambda i,j:'.lv-row[data-i="%d"][data-j="%d"]'%(i,j)
    M('start'); W_(900); tap('#today-sess [data-live]',1600)
    M('up'); W_(500); tap('.lv-ex[data-i="0"] .lv-sug',1300)
    M('warm'); tap('.lv-ex[data-i="0"] [data-wu]',1500); [tap(row(0,j)+' [data-tick]',500) for j in range(3)]
    M('plates'); tap('.lv-ex[data-i="0"] [data-plates]',2300); tap('#mclose',400)
    M('pr'); tap(row(0,3)+' [data-tick]',2600)
    M('rest'); W_(700); tap('#live [data-rd="15"]',900); tap('#live [data-min]',900); drag(330,60,y=160); W_(700); tap('#live-bar',700)
    tap(row(0,4)+' [data-tick]',500); pg.locator(row(0,5)+' [data-k=r]').click(); W_(150); pg.keyboard.type('7',delay=80); tap(row(0,5)+' [data-tick]',700)
    M('finish'); tap('#live [data-fin]',1100); tap('#scrim [data-f=all]',2800); tap('#mclose',300)
    M('muscle'); pg.evaluate("location.hash='#me'"); W_(700); pg.evaluate("document.querySelector('#muscles').scrollIntoView({behavior:'smooth',block:'center'})"); W_(2300)
    M('chart'); tap('#me-more [data-prog="Bench press"]',900); tap('#pg-m [data-m=e]',1600); tap('#mclose',300)
    M('move'); pg.evaluate("location.hash='#log'"); W_(500); tap('#page-log [data-theme-open]',500); pg.evaluate("document.querySelector('#s-csv').scrollIntoView({behavior:'smooth',block:'center'})"); W_(2300)
    W_(500); cdp.send('Page.stopScreencast'); c.close(); b.close()
json.dump({'frames':frames,'marks':marks},open('/tmp/gym/frames.json','w')); print(len(frames),[m[1] for m in marks])
