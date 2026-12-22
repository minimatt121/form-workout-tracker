import sys, json; sys.path.insert(0,'/tmp/bh/t'); from h import *
R=json.dumps([{"id":"rrrrrrrr01","name":"Push day","days":[0,2,4],"exercises":[{"name":"Bench press","type":"strength","sets":3,"reps":8}],"updatedAt":1}])
JS="""([a,b,end])=>{const el=document.querySelector('.fm-main section:not([hidden]) .fm-head');const mk=x=>new Touch({identifier:1,target:el,clientX:x,clientY:400});
el.dispatchEvent(new TouchEvent('touchstart',{touches:[mk(a)],changedTouches:[mk(a)],bubbles:true,cancelable:true}));
for(let i=1;i<=8;i++){const x=a+(b-a)*i/8;el.dispatchEvent(new TouchEvent('touchmove',{touches:[mk(x)],changedTouches:[mk(x)],bubbles:true,cancelable:true}));}
if(end) el.dispatchEvent(new TouchEvent('touchend',{touches:[],changedTouches:[mk(b)],bubbles:true,cancelable:true}));}"""
def drag(pg,a,b,end=True,wait=400):
    pg.evaluate(JS,[a,b,end]); pg.wait_for_timeout(wait)
def f(pg):
    pg.wait_for_timeout(300)
    drag(pg,300,140,end=False,wait=50); pg.screenshot(path='/tmp/bh/drag_mid.png')
    print('mid peek', pg.evaluate("document.querySelector('.fm-peek')&&document.querySelector('.fm-peek').id"))
    pg.evaluate(JS.replace("for(let i=1;i<=8;i++)","for(let i=8;i<=7;i++)"),[140,140,True]); pg.wait_for_timeout(400)
    print('after release at 160px', pg.evaluate("location.hash"), 'peek gone', pg.evaluate("!document.querySelector('.fm-peek')"))
    pg.evaluate("location.hash='#log'"); pg.wait_for_timeout(300)
    drag(pg,200,160); print('short drag back to', pg.evaluate("location.hash"), pg.evaluate("document.querySelector('#page-log').style.transform||'clean'"))
    drag(pg,100,300); print('drag right ->', pg.evaluate("location.hash"))
    drag(pg,100,300); print('drag right at first page ->', pg.evaluate("location.hash"))
    for _ in range(4): drag(pg,320,60)
    print('drag left x4 ->', pg.evaluate("location.hash"))
    pg.go_back(); pg.wait_for_timeout(300); print('back button ->', pg.evaluate("location.hash"), 'visible', pg.evaluate("[...document.querySelectorAll('.fm-main>section')].filter(s=>!s.hidden).map(s=>s.id)"))
    print('hscroll', pg.evaluate("document.documentElement.scrollWidth"))
run(f, vp=(360,740), ls={'form.onboarded.v1':'1','form.swiped.v1':'1','form.routines.v1':R})
