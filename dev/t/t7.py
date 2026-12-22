import sys, json; sys.path.insert(0,'/tmp/bh/t'); from h import *
def f(pg):
    pg.fill('#name','Pushups'); inp=pg.query_selector_all('#fields input')
    print('fields', [i.get_attribute('data-k') for i in inp])
    inp[0].fill('3'); inp[1].fill('7.5'); pg.click('#form button[type=submit]'); print('err', pg.text_content('#err'))
    inp[1].fill('20'); pg.click('#form button[type=submit]'); pg.wait_for_timeout(200)
    print('hist', pg.text_content('#list .fm-hist')[:120])
    # lb edit round trip
    pg.evaluate("localStorage.setItem('form.units.v1','lb')"); pg.reload(); pg.wait_for_timeout(500)
    pg.fill('#name','Bench'); inp=pg.query_selector_all('#fields input'); inp[0].fill('3'); inp[1].fill('5'); inp[2].fill('100'); pg.click('#form button[type=submit]'); pg.wait_for_timeout(200)
    ws=json.loads(pg.evaluate("localStorage.getItem('form.workouts.v1')")); print('kg', ws[0]['weightKg'])
    pg.click('#list .fm-hist'); pg.wait_for_timeout(200); pg.click('#edit button[type=submit]'); pg.wait_for_timeout(200)
    ws=json.loads(pg.evaluate("localStorage.getItem('form.workouts.v1')")); print('kg after edit', ws[0]['weightKg'])
    # me tab after logging
    pg.evaluate("location.hash='#me'"); pg.wait_for_timeout(300); print('me stats', pg.text_content('#me-top')[:150]); print('dash', pg.text_content('#stats')[:150])
    pg.evaluate("location.hash='#log'"); pg.wait_for_timeout(200)
    pg.fill('#name','Run'); pg.click('#types [data-type=cardio]') if pg.query_selector('#types [data-type=cardio]') else pg.click('#types .fm-pill >> nth=1')
    inp=pg.query_selector_all('#fields input'); print('cardio fields',[i.get_attribute('data-k') for i in inp]); inp[0].fill('30'); pg.click('#form button[type=submit]'); pg.wait_for_timeout(200)
    print('err', pg.text_content('#err')); print('hist', pg.text_content('#list .fm-hist')[:120])
    pg.evaluate("location.hash='#me'"); pg.wait_for_timeout(300); print('me stats', pg.text_content('#me-top')[:150])
run(f, ls={'form.onboarded.v1':'1','form.toured.v1':'1'})
