# 3.1 fixes: drafts follow the exercise and unit, start carries everything, duplicates, resume, focus, contrast, small screens
import sys, json, datetime as dt; sys.path.insert(0,'/tmp/bh/t'); from h import *
exec(open('/tmp/bh/t/t23.py').read().split("def full")[0].split('from h import *',1)[1])
X=lambda n,s=3,r=8:{"name":n,"type":"strength","sets":s,"reps":r}
def rt(ex): return json.dumps([{"id":"rtpush0001","name":"Push day","days":[td],"exercises":ex,"updatedAt":1}])
def new(pg): return pg.evaluate("JSON.parse(localStorage.getItem('form.workouts.v1')).filter(w=>!w.id.startsWith('old')).map(w=>[w.name,w.sets,w.reps,Math.round(w.weightKg*10)/10,w.durationMin,w.distanceKm])")
S='#today-sess .fm-check[data-i="%d"] '
def ty(pg,i,k,v): op(pg,i); pg.fill(S%i+'[data-k=%s]'%k,v)
def note(pg,i): return pg.text_content(S%i+'.fm-muted')
def ck(n,ok,x=''): print('ok  ' if ok else 'FAIL',n,x)
def unit(pg):
    ty(pg,0,'weightKg','70'); pg.click('#page-log [data-theme-open]'); pg.click('#s-units [data-u=lb]'); pg.click('#mclose'); n=note(pg,0)
    ty(pg,0,'reps','9'); pg.click(S%0+'[data-log]'); ck('unit switch',new(pg)[0][3]==70.0,(n,new(pg)))
run(unit,ls=B)
def edit(pg):
    ty(pg,0,'weightKg','70'); ty(pg,0,'reps','5'); pg.evaluate("location.hash='#week'"); pg.wait_for_timeout(500); pg.click('.fm-day-t [data-day]'); pg.wait_for_timeout(200); pg.click('.fm-modal [data-re]'); pg.click('#r-ex [data-x="0"]'); pg.click('#rf [type=submit]'); pg.wait_for_timeout(200)
    if pg.query_selector('#mclose'): pg.click('#mclose')
    pg.evaluate("location.hash='#log'"); pg.wait_for_timeout(500); pg.click('#sess-all'); ck('routine edit',sorted(new(pg))[0][:4]==['Shoulder press',3,10,30],new(pg))
run(edit,ls=B)
def start(pg):
    ty(pg,0,'sets','5'); ty(pg,0,'weightKg','70'); ty(pg,1,'durationMin','30'); ty(pg,1,'distanceKm','5.5'); ck('km in line',note(pg,1)=='30 min · 5.5 km',note(pg,1))
    pg.click('#today-sess [data-live]'); ck('5 sets',len(pg.query_selector_all('.lv-ex[data-i="0"] [data-tick]'))==5 and pg.input_value(row(0,4)+' [data-k=w]')=='70')
    pg.focus('.lv-ex[data-i="1"] [data-open]'); pg.keyboard.press('Enter'); ck('focus kept',pg.evaluate("!!document.activeElement.closest('.lv-ex')")); ck('cardio carried',pg.input_value(row(1,0)+' [data-k=m]')=='30' and pg.input_value(row(1,0)+' [data-k=km]')=='5.5')
    pg.reload(); pg.wait_for_timeout(600); pg.click('#live-bar'); ck('resume where left',pg.query_selector('.lv-ex:not(.lv-shut)').get_attribute('data-i')=='1')
run(start,ls=dict(B,**{'form.routines.v1':rt([X("Bench press"),{"name":"Treadmill run","type":"cardio","durationMin":20}])}))
def dup(pg):
    pg.click(S%0+'[data-log]'); pg.wait_for_timeout(200); a=pg.text_content('#today-sess .fm-card-head'); ck('focus after log',pg.evaluate("!!document.activeElement.closest('.fm-check')")); pg.click(S%1+'[data-log]'); pg.wait_for_timeout(200); ck('same exercise twice','1 of 2' in a and 'All done' in pg.text_content('#today-sess .fm-card-head') and len(new(pg))==2,a)
run(dup,ls=dict(B,**{'form.routines.v1':rt([X("Bench press",3,5),X("Bench press",3,12)])}))
def err(pg):
    pg.click(S%0+'[data-log]'); a=pg.query_selector('.fm-sess-err'); pg.fill(S%0+'[data-k=reps]','8'); ck('error clears',a is not None and pg.query_selector('.fm-sess-err') is None)
run(err,ls=dict(B,**{'form.workouts.v1':'[]'}))
def rest(pg):
    pg.click('#today-sess [data-live]')
    for i in range(3):
        for j in range(3): pg.click(row(i,j)+' [data-tick]')
        pg.wait_for_timeout(150); g=pg.evaluate("[document.querySelector('.lv-ex:not(.lv-shut)').getBoundingClientRect().bottom,document.querySelector('.lv-rest').getBoundingClientRect().top]"); ck('rest bar clear %d'%i,g[0]<=g[1]+1,g)
run(rest,vp=(360,640),ls=dict(B,**{'form.routines.v1':rt([X(n) for n in "Bench press,Shoulder press,Squat,Deadlift,Barbell row,Lat pulldown,Leg press,Bicep curl".split(',')])}))
CON="""(sel)=>{const c=document.createElement('canvas').getContext('2d',{willReadFrequently:true});const e=document.querySelector(sel);const L=a=>{const f=a.map(v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4});return .2126*f[0]+.7152*f[1]+.0722*f[2]};
const st=[];for(let n=e;n;n=n.parentElement)st.unshift(getComputedStyle(n).backgroundColor);c.fillStyle='#fff';c.fillRect(0,0,1,1);for(const b of st){c.fillStyle=b;c.fillRect(0,0,1,1)}const b=[...c.getImageData(0,0,1,1).data].slice(0,3);c.fillStyle=getComputedStyle(e).color;c.fillRect(0,0,1,1);const f=[...c.getImageData(0,0,1,1).data].slice(0,3);const x=L(b),y=L(f);return Math.round((Math.max(x,y)+.05)/(Math.min(x,y)+.05)*100)/100}"""
for th in ('sunrise','lagoon','blush','daylight','midnight'):
    def con(pg):
        v=[pg.evaluate(CON,'#sess-all'),pg.evaluate(CON,'.fm-tab[aria-current=page]')]; pg.click('#form-tog'); v.append(pg.evaluate(CON,'#types [aria-pressed=true]')); ck('contrast '+th,min(v)>=4.5,v)
    run(con,ls=dict(B,**{'form.theme.v1':th}))
def small(pg):
    pg.click('#today-sess [data-live]'); g=pg.evaluate("(()=>{const e=document.querySelector('.lv-row:not(.lv-hd) .lv-prev');return [e.scrollWidth,e.clientWidth]})()"); ck('last time readable',g[0]<=g[1],g); pg.screenshot(path='/tmp/s320.png')
run(small,vp=(320,640),ls=B)
