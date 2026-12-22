import json, sys, subprocess, time, os
from playwright.sync_api import sync_playwright
BASE='http://localhost:8765/'
MOCK=open('/tmp/bh/mock.js').read()
def op(pg,i):
    'open one exercise in today\'s plan so its boxes can be typed in'
    r=pg.query_selector('#today-sess .fm-check[data-i="%d"]'%i)
    if r and 'fm-open' not in r.get_attribute('class'): pg.click('#today-sess .fm-check[data-i="%d"] [data-xo]'%i)
def run(fn, signed=False, vp=(390,844), ls=None, mock=None):
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        c=b.new_context(viewport={'width':vp[0],'height':vp[1]}, service_workers='block')
        errs=[]
        if signed:
            c.route('**/supabase.js', lambda r: r.fulfill(body=mock or MOCK, content_type='application/javascript'))
        else:
            c.route('**/supabase.js', lambda r: r.fulfill(body='', content_type='application/javascript'))
        pg=c.new_page()
        pg.on('pageerror', lambda e: errs.append('PAGEERR '+str(e)))
        pg.on('console', lambda m: errs.append('CONSOLE '+m.text) if m.type=='error' else None)
        pg.on('dialog', lambda d: (errs.append('DIALOG '+d.message), d.dismiss()))
        if ls is not None:
            pg.add_init_script('if(!sessionStorage.__x){sessionStorage.__x=1;localStorage.clear();var d=%s;for(var k in d)localStorage.setItem(k,d[k]);}'%json.dumps(ls))
        pg.goto(BASE+'index.html')
        pg.wait_for_timeout(800)
        try: fn(pg)
        finally:
            print('ERRORS:', errs)
            b.close()
