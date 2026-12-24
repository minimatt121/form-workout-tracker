const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const s=Date.now().toString(36);const mail=n=>`fitkada-ui-${n}-${s}@example.com`,pw='Pw!7'+s;
const errs=[];const w=(id,n)=>({id,name:n,type:'strength',sets:3,reps:5,weightKg:50,loggedAt:new Date(Date.now()-3600e3).toISOString(),updatedAt:Date.now(),setList:[{r:5,w:50},{r:5,w:55}]});
const open=async(ls)=>{const c=await b.newContext({viewport:{width:390,height:844},serviceWorkers:'block',timezoneId:'Pacific/Auckland',hasTouch:true});const p=await c.newPage();p.setDefaultTimeout(8000);p.on('pageerror',e=>errs.push('page '+e));p.on('requestfailed',r=>errs.push('net '+r.url().slice(0,90)+r.failure().errorText));p.on('response',r=>{if(r.status()>=300&&/supabase\.co/.test(r.url()))errs.push(r.status()+' '+r.url().slice(40,160))});
 await p.addInitScript(d=>{if(!sessionStorage.__x){sessionStorage.__x=1;for(const k in d)localStorage.setItem(k,d[k])}},{'form.onboarded.v1':'1','form.toured.v1':'1','form.swiped.v1':'1',...ls});await p.goto('http://localhost:8765/index.html#feed');await p.waitForTimeout(1200);return p};
const up=async(p,n)=>{await p.click('#auth-mode [data-m=up]');await p.fill('#a-name','Test '+n);await p.fill('#a-user',n+s);await p.fill('#a-email',mail(n));await p.fill('#a-pass',pw);await p.click('#auth [type=submit]');await p.waitForTimeout(5000)};
const store=(p,k)=>p.evaluate(k=>JSON.parse(localStorage.getItem(k)),k);
const plan=[{id:'rt-ui-'+s,name:'Upper A',days:[0],updatedAt:Date.now(),exercises:[{name:'Bench press',type:'strength',sets:3,reps:6,repsMax:8,restSec:150,weightKg:80,setList:[{w:60,r:8},{w:70,r:7},{w:80,r:6}]}]}];
const A=await open({'form.routines.v1':JSON.stringify(plan),'form.workouts.v1':JSON.stringify([w('wkt-ui-'+s,'Bench press')])}),B=await open({});
try{await Promise.all([up(A,'ana'),up(B,'ben')]);
console.log('signed up',!(await A.$('#auth')),!(await B.$('#auth')));
console.log('feed ok',await A.textContent('#feed-root'));await A.click('#friends-btn');await A.fill('#fr-q','ben'+s);await A.waitForTimeout(1500);if(!await A.$('[data-fa=add]')){await A.press('#fr-q','Enter');await A.waitForTimeout(1500)}
await A.click('[data-fa=add]');await A.waitForTimeout(1200);
await B.click('#friends-btn');await B.waitForTimeout(1500);await B.click('[data-fa=acc]');await B.waitForTimeout(1500);console.log('request accepted',!!(await B.$('[data-fa=rm]')));
await A.click('#mclose');await A.click('#feed-root .fm-btn-primary');await A.waitForTimeout(700);
await A.fill('#sh-cap','Leg day');await A.setInputFiles('#sh-file',require('path').join(__dirname,'../../icon-512.png'));await A.waitForTimeout(2500);await A.screenshot({path:require('os').tmpdir()+'/fitkada-share.png'});
await A.click('#modal-root .fm-modal > .fm-btn-primary, #sh-post, #modal-root [type=submit]');await A.waitForTimeout(5000);
await B.click('#mclose');await B.reload();await B.waitForTimeout(4000);
await B.click('[data-act=react]');await B.waitForTimeout(800);if(await B.$('[data-act=rk]:visible'))await B.click('[data-act=rk]:visible');await B.waitForTimeout(1200);
await B.click('[data-act=cmt]');await B.waitForTimeout(1500);await B.fill('.fm-comments input','Nice one');await B.click('.fm-comments [type=submit]');await B.waitForTimeout(2000);
console.log('B sees',(await B.textContent('.fm-post')).replace(/\s+/g,' ').slice(0,200),'| photo',await B.evaluate(()=>[...document.querySelectorAll('.fm-post img')].map(i=>i.naturalWidth)));await B.screenshot({path:require('os').tmpdir()+'/fitkada-feed.png'});
const A2=await open({});await A2.click('#auth-mode [data-m=in]');await A2.fill('#a-email',mail('ana'));await A2.fill('#a-pass',pw);await A2.click('#auth [type=submit]');await A2.waitForTimeout(5000);
const got=await store(A2,'form.workouts.v1');console.log('second phone gets plan',JSON.stringify((await store(A2,'form.routines.v1'))?.map(r=>[r.name,r.days,r.exercises])));console.log('second phone gets log + sets',JSON.stringify(got?.map(x=>[x.name,x.setList])));
await B.click('[data-act=more]');await B.waitForTimeout(500);await B.click('#rp-block');await B.click('#rp-block');await B.waitForTimeout(3000);console.log('B blocked A; posts left',await B.evaluate(()=>document.querySelectorAll('.fm-post').length));
await B.click('#friends-btn');await B.waitForTimeout(1500);console.log('people:',(await B.textContent('#fr-lists')));await B.click('#mclose');
}catch(e){console.log('stop',String(e).slice(0,400));await A.screenshot({path:require('os').tmpdir()+'/fitkada-a.png'});await B.screenshot({path:require('os').tmpdir()+'/fitkada-b.png'})}
for(const p of [A,B]){try{await p.reload();await p.waitForTimeout(2500);await p.evaluate(()=>document.querySelector('[data-theme-open]').click());await p.evaluate(()=>document.querySelectorAll('.fm-modal details').forEach(d=>d.open=true));await p.click('#s-delacc');await p.click('#s-delacc');await p.waitForTimeout(4000);console.log('deleted; log left on phone:',JSON.stringify(await store(p,'form.workouts.v1')))}catch(e){console.log('del',String(e).slice(0,300))}}
console.log('errors',[...new Set(errs)]);await b.close()})();
