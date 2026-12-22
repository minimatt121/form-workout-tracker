import sys, json, datetime as dt; sys.path.insert(0,'/tmp/bh/t'); from h import *
td=(dt.datetime.now().weekday())
R=[{"id":"rtpush0001","name":"Push day","days":[td],"exercises":[{"name":"Bench press","type":"strength","sets":3,"reps":8},{"name":"Shoulder press","type":"strength","sets":3,"reps":10},{"name":"Treadmill run","type":"cardio","durationMin":20}],"updatedAt":1}]
def vals(pg): return pg.evaluate("[...document.querySelectorAll('#today-sess .fm-check')].map(r=>[r.querySelector('.fm-hist-name').textContent,r.querySelector('.fm-muted').textContent,[...r.querySelectorAll('.fm-num')].map(i=>i.dataset.k+'='+i.value+(i.placeholder?'('+i.placeholder+')':''))])")
def f(pg):
    print('head', pg.text_content('#today-sess .fm-card-head')); 
    for v in vals(pg): print(' ', v)
    pg.click('#today-sess [data-log="0"]'); print('blank log err', pg.text_content('#today-sess .fm-check[data-i="0"] .fm-sess-err'))
    op(pg,1); pg.fill('#today-sess .fm-check[data-i="1"] [data-k=reps]','12')   # typed, not logged yet
    pg.fill('#today-sess .fm-check[data-i="0"] [data-k=reps]','8'); pg.fill('#today-sess .fm-check[data-i="0"] [data-k=weightKg]','60')
    pg.click('#today-sess [data-log="0"]'); pg.wait_for_timeout(300)
    print('after log', pg.text_content('#today-sess .fm-card-head')); 
    for v in vals(pg): print(' ', v)
    print('history top', pg.text_content('#list .fm-hist >> nth=0')[:60])
    pg.screenshot(path='/tmp/bh/sess.png', full_page=False)
run(f, vp=(390,844), ls={'form.onboarded.v1':'1','form.toured.v1':'1','form.swiped.v1':'1','form.theme3.v1':'1','form.routines.v1':json.dumps(R)})
# next time: earlier session exists
old=(dt.datetime.utcnow()-dt.timedelta(days=7)).isoformat()+'Z'
W=[{"id":"oldbench001","name":"Bench press","type":"strength","sets":3,"reps":8,"weightKg":57.5,"loggedAt":old,"updatedAt":1,"isPB":True}]
def g(pg):
    for v in vals(pg): print(' next', v)
run(g, vp=(390,844), ls={'form.onboarded.v1':'1','form.toured.v1':'1','form.swiped.v1':'1','form.theme3.v1':'1','form.routines.v1':json.dumps(R),'form.workouts.v1':json.dumps(W)})
