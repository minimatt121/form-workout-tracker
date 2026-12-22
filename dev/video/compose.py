import json, subprocess, os
from playwright.sync_api import sync_playwright
d=json.load(open('/tmp/gym/frames.json')); fr=d['frames']
mk=d['marks']
CAP={'start':('Start workout','Today’s plan opens as a real training screen, set by set.'),
 'up':('Knows when to go heavier','Hit every rep last time? It suggests the next weight. One tap.'),
 'warm':('Warm-ups worked out','Built from your working weight, and never counted as working sets.'),
 'plates':('Plate calculator','See exactly what to load on each side of the bar.'),
 'pr':('Personal bests, live','Tick a set. Rest starts by itself and new bests show at once.'),
 'rest':('Keeps running','Check another page. Your rest and workout follow you.'),
 'finish':('Finish','Tick the rest in one tap if it all went to plan, then see your totals.'),
 'muscle':('Sets per muscle','What you’ve trained this week, and what you’ve missed.'),
 'chart':('Real strength progress','Heaviest weight, estimated 1-rep max and total lifted.'),
 'move':('Bring your history','Import your old workouts from Strong or Hevy.')}
SPEED={}
def seg(t):
    s=mk[0][1]
    for tt,l in mk:
        if t>=tt: s=l
    return s
lines=[]; out_t=0.0; seg_start={}
for i,(ts,fn) in enumerate(fr):
    nxt=fr[i+1][0] if i+1<len(fr) else ts+3.5
    s=seg(ts); du=min(nxt-ts,2.2)/SPEED.get(s,1)
    if s not in seg_start: seg_start[s]=out_t; du+=1.4
    if i==0: du+=0.8
    out_t+=du; lines.append("file '%s'\nduration %.4f\n"%(fn,du))
lines.append("file '%s'\n"%fr[-1][1]); open('/tmp/gym/list.txt','w').write(''.join(lines)); total=out_t
segs=[l for _,l in mk if l in seg_start]
print('total',round(total,1),seg_start)
# caption backgrounds
X,Y,W,H=194,372,693,1500
css="""@font-face{font-family:I;src:url(http://localhost:8765/fonts/inter-latin-800-normal.woff2) format('woff2');font-weight:800}
@font-face{font-family:I;src:url(http://localhost:8765/fonts/inter-latin-500-normal.woff2) format('woff2');font-weight:500}
@font-face{font-family:I;src:url(http://localhost:8765/fonts/inter-latin-600-normal.woff2) format('woff2');font-weight:600}
html,body{margin:0;width:1080px;height:1920px;overflow:hidden;font-family:I,sans-serif}
body{background:radial-gradient(900px 700px at 80%% 10%%,rgba(45,230,197,.20),transparent 60%%),radial-gradient(800px 800px at 0%% 100%%,rgba(60,110,255,.22),transparent 60%%),#081420;color:#f2f5f0}
.cap{position:absolute;left:70px;right:70px;top:66px}
.k{display:inline-flex;align-items:center;gap:12px;font-weight:700;font-size:26px;color:#0b0d0c;background:#2de6c5;border-radius:999px;padding:6px 18px;letter-spacing:.02em}
h1{margin:18px 0 8px;font-weight:800;font-size:64px;line-height:1.05;letter-spacing:-.02em}
p{margin:0;font-weight:500;font-size:30px;line-height:1.3;color:#a7b0a9}
.ph{position:absolute;left:%dpx;top:%dpx;width:%dpx;height:%dpx;border-radius:62px;background:#2a2f2b;box-shadow:0 30px 80px rgba(0,0,0,.6),0 0 0 2px #3a413b}
"""%(X-12,Y-12,W+24,H+24)
os.chdir('/tmp/gym'); os.makedirs('cap',exist_ok=True)
fnames=os.listdir('/tmp/bh/app/fonts'); print(fnames[:8])
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); pg=b.new_page(viewport={'width':1080,'height':1920})
    for i,s in enumerate(segs):
        n=i if s!='pre' else 0
        t,sub=CAP[s]; lab=str(segs.index(s)+1)+' / '+str(len(segs))
        pg.set_content('<style>'+css+'</style><div class="cap"><span class="k">'+lab+'</span><h1>'+t+'</h1><p>'+sub+'</p></div><div class="ph"></div>')
        pg.wait_for_timeout(250); pg.screenshot(path='cap/%02d.png'%i)
    # rounded mask for the screen
    pg.set_viewport_size({'width':W,'height':H})
    pg.set_content('<body style="margin:0;background:#000"><div style="width:%dpx;height:%dpx;border-radius:50px;background:#fff"></div></body>'%(W,H)); pg.screenshot(path='mask.png')
    b.close()
# caption track
cl=[]
for i,s in enumerate(segs):
    end=seg_start[segs[i+1]] if i+1<len(segs) else total
    cl.append("file 'cap/%02d.png'\nduration %.3f\n"%(i,end-seg_start[s]))
cl.append("file 'cap/%02d.png'\n"%(len(segs)-1)); open('caps.txt','w').write(''.join(cl))
cmd=['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','caps.txt','-f','concat','-safe','0','-i','/tmp/gym/list.txt','-loop','1','-i','mask.png',
 '-filter_complex','[0:v]fps=30,format=yuv420p[bg];[1:v]fps=30,scale=%d:%d:flags=lanczos,format=rgba[sc];[2:v]format=gray,scale=%d:%d[m];[sc][m]alphamerge[scm];[bg][scm]overlay=%d:%d:shortest=1,format=yuv420p[v]'%(W,H,W,H,X,Y),
 '-map','[v]','-t','%.2f'%total,'-c:v','libx264','-crf','20','-preset','veryfast','-movflags','+faststart','/tmp/gym/tmp_f.mp4']
subprocess.run(cmd,check=True); os.replace('/tmp/gym/tmp_f.mp4','/tmp/gym/Form-gym-upgrade.mp4'); print('done')
