import sys, json; sys.path.insert(0,'/tmp/bh/t'); from h import *
def R(pg): return [(r['name'],r['days']) for r in json.loads(pg.evaluate("localStorage.getItem('form.routines.v1')") or '[]')]
def nxt(pg): pg.click('#wf button[type=submit]'); pg.wait_for_timeout(150)
def f(pg):
    print('welcome?', bool(pg.query_selector('.fm-welcome')))
    pg.fill('#w-name','Ana'); nxt(pg); nxt(pg)
    for d in [0,2,4]: pg.click('#w-days [data-d="%d"]'%d); pg.wait_for_timeout(100)
    pg.click('#w-tpl [data-t=ppl]'); nxt(pg); print('A', R(pg))
    pg.click('#s-back'); pg.wait_for_timeout(150); pg.click('#w-tpl [data-t=ul]'); nxt(pg); print('B', R(pg))
    pg.click('#s-back'); pg.click('#s-back'); pg.wait_for_timeout(100); nxt(pg); print('C step2 again', R(pg), 'pressed', pg.eval_on_selector_all('#w-tpl [aria-pressed=true]','e=>e.map(x=>x.dataset.t)'))
    # unselect all days
    for d in [0,2,4]: pg.click('#w-days [data-d="%d"]'%d); pg.wait_for_timeout(100)
    nxt(pg); print('D no days', R(pg), 'goal', pg.evaluate("localStorage.getItem('form.goal.v1')"))
    # Tab trap
    for i in range(12): pg.keyboard.press('Tab')
    print('focus inside welcome', pg.evaluate("!!document.activeElement.closest('.fm-welcome')"))
    pg.keyboard.press('Escape'); print('welcome still', bool(pg.query_selector('.fm-welcome')))
    nxt(pg); print('done', bool(pg.query_selector('.fm-welcome')), R(pg), 'hash', pg.evaluate('location.hash'))
run(f, vp=(360,740))
