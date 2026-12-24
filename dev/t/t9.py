import sys, json; sys.path.insert(0,'/tmp/bh/t'); from h import *
def R(pg): return [(r['name'],r['days']) for r in json.loads(pg.evaluate("localStorage.getItem('form.routines.v1')") or '[]')]
def nxt(pg): pg.click('#wf button[type=submit]'); pg.wait_for_timeout(150)
def f(pg):
    print('welcome?', bool(pg.query_selector('.fm-welcome')))
    pg.fill('#w-name','Ana'); nxt(pg); nxt(pg)
    pg.click('[data-go=list]'); pg.click('[data-s=push-pull-legs-3]'); nxt(pg); print('A', R(pg))
    pg.click('#s-back'); pg.wait_for_timeout(150); print('back undoes it', R(pg)); pg.click('#s-back'); pg.click('#w-n [data-n="4"]'); pg.click('[data-s=upper-lower]'); nxt(pg); print('B', R(pg))
    for k in range(3): pg.click('#s-back'); pg.wait_for_timeout(100)
    print('C back at the choice', R(pg), pg.is_visible('[data-go=own]'))
    nxt(pg); print('D no plan', R(pg), 'goal', pg.evaluate("localStorage.getItem('form.goal.v1')"))
    # Tab trap
    for i in range(12): pg.keyboard.press('Tab')
    print('focus inside welcome', pg.evaluate("!!document.activeElement.closest('.fm-welcome')"))
    pg.keyboard.press('Escape'); print('welcome still', bool(pg.query_selector('.fm-welcome')))
    nxt(pg); print('done', bool(pg.query_selector('.fm-welcome')), R(pg), 'hash', pg.evaluate('location.hash'))
run(f, vp=(360,740))
