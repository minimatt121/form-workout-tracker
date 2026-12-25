# 3.6: profile pictures. Prints ok/FAIL.
import sys, json
sys.argv=sys.argv[:1]
exec(open('/tmp/bh/t/t26.py').read().split('def switch()')[0])
P=[dict(id=A,username='anna',display_name='Anna',share_log=True,avatar=None),dict(id=B,username='ben',display_name='Ben',share_log=True,avatar='a1121102')]
def seed(**k):
    fr=dict(id=1,requester=A,addressee=B,status='accepted',req=P[0],add=P[1]); po=lambda i,u,pf:dict(id=i,user_id=u,caption='x',photo_path=None,media=[],tagged=[],created_at='2026-12-14T00:00:00Z',profiles=pf,likes=[],comments=[{'count':0}],workout=dict(name='Squat',type='strength',sets=3,reps=8,weightKg=60))
    evil=dict(P[1],avatar='"><img src=x onerror=window.__x=1>')
    return dict(dict(session=A,profiles=json.loads(json.dumps(P)),friendships=[fr],posts=[po('p1',B,P[1]),po('p2',A,P[0]),po('p3',B,evil)]),**k)
av=lambda pg:(ls(pg,'form.avatar.v1') or {})
def signedout():
    with app({'form.name.v1':'Anna'},hash='#me') as pg:
        ck('starts as a letter',pg.text_content('#me-face .fm-av')=='A' and pg.query_selector('#me-face svg.fm-ico') is not None); pg.click('#me-face'); pg.wait_for_timeout(150); ck('face shown',pg.is_visible('#fc-big svg'))
        for t in ('hair','skin','extra','look'):
            pg.click(f'#fc-t [data-t={t}]'); n=pg.locator('#fc-o button').count(); ck(t+' choices',n in (18,9,4,16),n)
            for i in range(n): pg.locator('#fc-o button').nth(i).click()
        ck('last choices kept',pg.locator('#fc-o [aria-pressed=true]').count()==2); w=pg.evaluate("(()=>{const m=document.querySelector('.fm-modal').getBoundingClientRect();return [m.bottom<=innerHeight+1,document.documentElement.scrollWidth<=innerWidth]})()"); ck('fits the screen',all(w),w)
        pg.click('#fc-s'); pg.wait_for_timeout(150); c=av(pg); ck('saved',c.get('p')==1 and len(c['c'])==8,c); ck('shown on Me',pg.is_visible('#me-face .fm-av-p svg')); pg.reload(); pg.wait_for_timeout(500); ck('still there',pg.is_visible('#me-face .fm-av-p svg'))
        pg.click('#me-face'); pg.click('#fc-x'); ck('back to the letter',pg.text_content('#me-face .fm-av')=='A' and av(pg)['c']=='')
def signedin():
    with app({'form.owner.v1':A,'form.avatar.v1':{'c':'a2202220','p':1}},seed=seed(),hash='#feed') as pg:
        pg.wait_for_timeout(1500); d=[x for x in db(pg,'profiles') if x['id']==A][0]; ck('picture made earlier is sent after sign-in',d['avatar']=='a2202220',d); ck('marked as sent','p' not in av(pg),av(pg))
        ck('pictures in the feed',pg.locator('.fm-post .fm-av-p svg').count()==2,pg.locator('.fm-post .fm-av-p').count()); ck('bad code shows a letter',pg.locator('.fm-post .fm-av:not(.fm-av-p)').count()==1 and pg.evaluate('window.__x')is None)
        go(pg,'#me'); pg.click('#me-face'); pg.click('#fc-t [data-t=skin]'); pg.click('#fc-o [data-p="0"][data-v="4"]'); pg.click('#fc-s'); pg.wait_for_timeout(500); d=[x for x in db(pg,'profiles') if x['id']==A][0]; ck('change is sent',d['avatar']=='a4202220',d)
        pg.evaluate("window.__fail.profiles=1"); pg.click('#me-face'); pg.click('#fc-t [data-t=skin]'); pg.click('#fc-o [data-p="0"][data-v="0"]'); pg.click('#fc-s'); pg.wait_for_timeout(500); ck('no signal: kept for later',av(pg)=={'c':'a0202220','p':1},av(pg))
def otherphone():
    s=seed(); s['profiles'][0]['avatar']='a5900000'
    with app({'form.owner.v1':A},seed=s,hash='#me') as pg:
        pg.wait_for_timeout(1500); ck('new phone gets the saved picture',av(pg).get('c')=='a5900000',av(pg)); ck('and shows it',pg.is_visible('#me-face .fm-av-p svg'))
        go(pg,'#p-ben'); pg.wait_for_timeout(600); ck('friend’s picture on their page',pg.is_visible('#prof-root .fm-av-lg.fm-av-p svg'))
if __name__=='__main__':
    for f in (signedout,signedin,otherphone):
        print('--',f.__name__)
        try: f()
        except Exception as e: ck(f.__name__+' crashed',False,str(e)[:500])
    print('RESULT','FAILED '+str(fails) if fails else 'all ok')
