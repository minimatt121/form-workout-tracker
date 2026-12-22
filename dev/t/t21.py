import sys, json, datetime as dt; sys.path.insert(0,'/tmp/bh/t'); from h import *
td=dt.datetime.now().weekday()
R=[{"id":"rtpush0001","name":"Push day","days":[td],"exercises":[{"name":"Bench press","type":"strength","sets":3,"reps":8},{"name":"Shoulder press","type":"strength","sets":3,"reps":10},{"name":"Tricep pushdown","type":"strength","sets":3,"reps":12}],"updatedAt":1}]
old=(dt.datetime.now(dt.timezone.utc)-dt.timedelta(days=7)).isoformat().replace('+00:00','Z')
W=[{"id":"old%07d"%i,"name":n,"type":"strength","sets":3,"reps":r,"weightKg":w,"loggedAt":old,"updatedAt":1,"isPB":True} for i,(n,r,w) in enumerate([("Bench press",8,60),("Shoulder press",10,30),("Tricep pushdown",12,25)])]
base={'form.onboarded.v1':'1','form.toured.v1':'1','form.swiped.v1':'1','form.theme3.v1':'1','form.routines.v1':json.dumps(R)}
def today(pg): return pg.evaluate("JSON.parse(localStorage.getItem('form.workouts.v1')).filter(w=>!w.id.startsWith('old')).map(w=>w.name+' '+w.sets+'x'+w.reps+' '+w.weightKg)")
def same(pg):
    print('label', pg.text_content('#sess-all'), '|', pg.text_content('#sess-all-n'))
    pg.click('#sess-all'); pg.wait_for_timeout(300); print('logged', today(pg), '| head', pg.text_content('#today-sess .fm-card-head'), '| btn gone', pg.query_selector('#sess-all') is None)
run(same, vp=(390,844), ls=dict(base,**{'form.workouts.v1':json.dumps(W)}))
def changed(pg):
    op(pg,1); pg.fill('#today-sess .fm-check[data-i="1"] [data-k=weightKg]','32.5'); pg.wait_for_timeout(100)
    print('label', pg.text_content('#sess-all'), '|', pg.text_content('#sess-all-n'))
    pg.click('#sess-all'); pg.wait_for_timeout(300); print('logged', today(pg), '| head', pg.text_content('#today-sess .fm-card-head'))
run(changed, vp=(390,844), ls=dict(base,**{'form.workouts.v1':json.dumps(W)}))
def first(pg):
    print('label', pg.text_content('#sess-all'), '|', pg.text_content('#sess-all-n'))
    pg.click('#sess-all'); pg.wait_for_timeout(200); print('msg', pg.text_content('#sess-all-n'), 'bad', pg.evaluate("document.querySelectorAll('#today-sess .fm-bad').length"), 'logged', today(pg) if pg.evaluate("localStorage.getItem('form.workouts.v1')") else [])
run(first, vp=(390,844), ls=dict(base))
