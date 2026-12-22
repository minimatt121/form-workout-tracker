import sys, json, datetime as dt; sys.path.insert(0,'/tmp/bh/t'); from h import *
td=dt.datetime.now().weekday()
R=[{"id":"rtpush0001","name":"Push day","days":[td,(td+1)%7],"exercises":[{"name":"Bench press","type":"strength","sets":3,"reps":8},{"name":"Shoulder press","type":"strength","sets":3,"reps":10}],"updatedAt":1}]
def v(pg,i): return pg.evaluate("[...document.querySelectorAll('#today-sess .fm-check[data-i=\"%d\"] .fm-num')].map(x=>x.value).join('/')+' | '+document.querySelector('#today-sess .fm-check[data-i=\"%d\"] .fm-muted').textContent"%(i,i))
def f(pg):
    op(pg,1); pg.fill('#today-sess .fm-check[data-i="1"] [data-k=reps]','10'); pg.fill('#today-sess .fm-check[data-i="1"] [data-k=weightKg]','30')
    pg.reload(); pg.wait_for_timeout(900); print('typed, not logged, after reload:', v(pg,1))
    op(pg,0); pg.fill('#today-sess .fm-check[data-i="0"] [data-k=reps]','8'); pg.fill('#today-sess .fm-check[data-i="0"] [data-k=weightKg]','60'); pg.click('#today-sess [data-log="0"]'); pg.wait_for_timeout(300)
    pg.reload(); pg.wait_for_timeout(900); print('logged, after reload:', v(pg,0)); print('other row kept:', v(pg,1))
    pg.evaluate("(()=>{const k='form.workouts.v1';const a=JSON.parse(localStorage.getItem(k));a.forEach(w=>w.loggedAt=new Date(new Date(w.loggedAt).getTime()-864e5).toISOString());localStorage.setItem(k,JSON.stringify(a));})()")
    pg.reload(); pg.wait_for_timeout(900); print('next session:', v(pg,0))
run(f, vp=(390,844), ls={'form.onboarded.v1':'1','form.toured.v1':'1','form.swiped.v1':'1','form.theme3.v1':'1','form.routines.v1':json.dumps(R)})
