import sys, json; sys.path.insert(0,'/tmp/bh/t'); from h import *
def nxt(pg): pg.click('#wf button[type=submit]'); pg.wait_for_timeout(200)
def tourrun(pg, tag):
    pg.wait_for_timeout(900); steps=[]
    for k in range(10):
        if not pg.query_selector('.fm-tour'): break
        steps.append((pg.text_content('#tour-n'), pg.text_content('#tour-t'), pg.evaluate('location.hash'), pg.text_content('#tour-next')))
        if k in (1,6): pg.screenshot(path='/tmp/bh/tour_%s_%d.png'%(tag,k))
        pg.click('#tour-next'); pg.wait_for_timeout(450)
    for s in steps: print(' ', s)
    print(' end hash', pg.evaluate('location.hash'), 'editor open', bool(pg.query_selector('#rf')), 'toured', pg.evaluate("localStorage.getItem('form.toured.v1')"))
def plan(pg):
    pg.fill('#w-name','Ana'); nxt(pg); nxt(pg)
    pg.click('[data-go=list]'); pg.click('[data-s=push-pull-legs-3]'); nxt(pg); nxt(pg); tourrun(pg,'plan')
def own(pg):
    pg.fill('#w-name','Bo'); nxt(pg); nxt(pg)
    pg.click('[data-go=own]')
    for d in [1,3]: pg.click('#w-days [data-d="%d"]'%d); pg.wait_for_timeout(80)
    pg.click('#w-later'); nxt(pg); tourrun(pg,'own')
    print(' plan choice open', pg.is_visible('[data-go=list]')); pg.click('[data-go=own]'); print(' days remembered', pg.eval_on_selector_all('#w-days [aria-pressed=true]','e=>e.map(x=>x.dataset.d)'))
def skip(pg):
    pg.wait_for_timeout(300); pg.click('#s-skip'); pg.wait_for_timeout(900)
    print('skip setup -> tour?', bool(pg.query_selector('.fm-tour'))); pg.click('#tour-skip'); pg.wait_for_timeout(300)
    print(' after skip hash', pg.evaluate('location.hash'), 'tour gone', not pg.query_selector('.fm-tour'))
    pg.reload(); pg.wait_for_timeout(1500); print(' reload no tour', not pg.query_selector('.fm-tour'))
    pg.click('#page-week [data-theme-open]') if pg.is_visible('#page-week [data-theme-open]') else pg.click('#page-log [data-theme-open]') if pg.is_visible('#page-log [data-theme-open]') else None
    pg.wait_for_timeout(300); pg.click('.fm-set:has(#s-tour) > summary'); pg.click('#s-tour'); pg.wait_for_timeout(700); print(' replay from settings', bool(pg.query_selector('.fm-tour')))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200); print(' escape closes', not pg.query_selector('.fm-tour'))
for fn in (plan, own, skip):
    print('###', fn.__name__); run(fn, vp=(360,740))
