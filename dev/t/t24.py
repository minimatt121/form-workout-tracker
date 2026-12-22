import sys, json, datetime as dt; sys.path.insert(0,'/tmp/bh/t'); from h import *
exec(open('/tmp/bh/t/t23.py').read().split("def full")[0].split('from h import *',1)[1])
def a(pg):
    pg.click('#today-sess [data-live]'); pg.click(row(0,0)+' [data-tick]'); pg.click('#live [data-min]'); pg.wait_for_timeout(200)
    print(pg.text_content('#today-sess'), '| rows', pg.evaluate("document.querySelectorAll('#today-sess .fm-check').length")); pg.reload(); pg.wait_for_timeout(600); print(pg.text_content('#today-sess'))
    pg.evaluate("location.hash='#week'"); pg.wait_for_timeout(300); pg.click('#live-bar'); pg.wait_for_timeout(100)
    print('overflow',pg.evaluate("[document.documentElement.scrollWidth,innerWidth,document.querySelector('.lv-body').scrollWidth,document.querySelector('.lv-body').clientWidth]")); pg.screenshot(path='/tmp/n1.png')
    # rest end fires
    pg.evaluate("var o=JSON.parse(localStorage.getItem('form.live.v1'));o.restEnd=Date.now()+2500;localStorage.setItem('form.live.v1',JSON.stringify(o))"); pg.reload(); pg.wait_for_timeout(300); pg.click('#live-bar'); pg.wait_for_timeout(3300); print('restover',pg.text_content('.lv-toast'), pg.is_hidden('.lv-rest'))
    pg.click(row(0,0)+' [data-tick]'); print('undo',pg.text_content('#lv-meta')); pg.click('[data-fin]'); pg.click('#scrim [data-f=del]'); pg.click('#scrim [data-f=del]'); pg.wait_for_timeout(200); print('gone',pg.is_hidden('#live'),pg.is_hidden('#live-bar'),pg.evaluate("JSON.parse(localStorage.getItem('form.workouts.v1')).length"), pg.evaluate("document.querySelectorAll('#today-sess .fm-check').length"))
run(a, vp=(320,640), ls=B)
def lb(pg):
    pg.click('#today-sess [data-live]'); print(pg.text_content('.lv-sug'), pg.input_value(row(0,0)+' [data-k=w]')); pg.click('.lv-sug'); pg.click('#live [data-plates]'); print(pg.text_content('#pc-o'))
run(lb, ls=dict(B,**{'form.units.v1':'lb'}))
def signed(pg):
    pg.click('[data-live]'); pg.wait_for_timeout(200)
    if pg.query_selector('#pk-q'): pg.click('#pk-l [data-n="Squat"]') if pg.query_selector('#pk-l [data-n="Squat"]') else pg.click('#pk-l button')
    pg.fill(row(0,0)+' [data-k=w]','100'); pg.fill(row(0,0)+' [data-k=r]','5'); pg.click(row(0,0)+' [data-tick]'); pg.click('[data-fin]'); pg.click('#scrim [data-f=ok]'); pg.wait_for_timeout(1500); print(pg.text_content('.fm-modal')); pg.click('#lv-post'); pg.wait_for_timeout(500); print(pg.text_content('#mt')); print(pg.evaluate("localStorage.getItem('form.sync.v1')"))
run(signed, signed=True, ls=B)
