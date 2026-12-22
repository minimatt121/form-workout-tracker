# touch dots and drag helper used by rec.py
FINGER = """
(function(){function mk(){var d=document.createElement('div');d.id='__f';d.style.cssText='position:fixed;z-index:99999;width:44px;height:44px;margin:-22px 0 0 -22px;border-radius:50%;background:rgba(255,255,255,.35);border:2px solid rgba(255,255,255,.85);pointer-events:none;opacity:0;transition:opacity .15s,transform .15s;transform:scale(.6)';document.documentElement.appendChild(d);return d;}
function at(x,y,on){var d=document.getElementById('__f')||mk();d.style.left=x+'px';d.style.top=y+'px';d.style.opacity=on?1:0;d.style.transform=on?'scale(1)':'scale(1.4)';}
window.__finger=at;
document.addEventListener('pointerdown',function(e){if(e.pointerType==='mouse'){at(e.clientX,e.clientY,1);setTimeout(function(){at(e.clientX,e.clientY,0);},260);}},true);
})();"""
DRAG = """async ([x0,x1,y,ms])=>{const el=document.elementFromPoint(x0,y);const mk=x=>new Touch({identifier:7,target:el,clientX:x,clientY:y});
const steps=Math.round(ms/16);window.__finger(x0,y,1);
el.dispatchEvent(new TouchEvent('touchstart',{touches:[mk(x0)],changedTouches:[mk(x0)],bubbles:true,cancelable:true}));
for(let i=1;i<=steps;i++){const t=i/steps,e=t<.5?2*t*t:1-Math.pow(-2*t+2,2)/2,x=x0+(x1-x0)*e;window.__finger(x,y,1);
el.dispatchEvent(new TouchEvent('touchmove',{touches:[mk(x)],changedTouches:[mk(x)],bubbles:true,cancelable:true}));await new Promise(r=>setTimeout(r,16));}
el.dispatchEvent(new TouchEvent('touchend',{touches:[],changedTouches:[mk(x1)],bubbles:true,cancelable:true}));window.__finger(x1,y,0);}"""
