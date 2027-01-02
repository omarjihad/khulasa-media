"""Build Khulasa Tech Shorts.
usage: python3 make.py still|film batch.json outdir
batch.json: see example.json. "starts" = start second of each voice line (5 lines per video: hook, 3 steps, end) plus the total length.
Leave out "voice" and "starts" for text and music only. "tail" = seconds kept after the last word (default 1.2)."""
import json,subprocess,sys,os,glob
from playwright.sync_api import sync_playwright
H=os.path.dirname(os.path.abspath(__file__));R=lambda f:open(os.path.join(H,f),encoding='utf-8').read()
mode,path,out=sys.argv[1:4];out=os.path.abspath(out);src=os.path.abspath(path);os.makedirs(out,exist_ok=True);os.chdir(out)
J=json.load(open(src,encoding='utf-8'));voice=J.get('voice')
if voice and not os.path.isabs(voice):voice=os.path.join(os.path.dirname(os.path.abspath(src)),voice)
D=[3.5,6.5,6.5,6.5,4.5];S=J.get('starts')
if not S:
  voice=None;S=[0]
  for _ in J['videos']:
    for x in D:S.append(S[-1]+x)
assert len(S)==5*len(J['videos'])+1,'starts must hold 5 per video plus the total'
exe=next((x for x in ['/usr/bin/google-chrome','/usr/bin/chromium']+glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome') if os.path.exists(x)),None)
with sync_playwright() as p:
  br=p.chromium.launch(**({'executable_path':exe} if exe else {}))
  for n,v in enumerate(J['videos']):
    name=v['name'];o=S[n*5];t=[round(x-o,3) for x in S[n*5:n*5+6]];ve=t[5];t[5]=round(ve+J.get('tail',1.2),2)
    sc=''.join(f"<div class=s><div class=h><em>{i+1}.</em> {x['title']}</div><div class=sub>{x['sub']}</div><div class=card>{x['card']}</div></div>" for i,x in enumerate(v['scenes']))
    html=f"<meta charset=utf-8><style>{R('common.css')}:root{{--bg:{v['bg']};--mut:{v['muted']};--line:{v['line']}}}body{{width:1080px;height:1920px;position:relative;background:var(--bg)}}{R('style.css')}</style><div class=bar><i></i></div><div class='s hook'><div class=h>{v['hook']}</div><div class=sub>{v['hook_sub']}</div></div>{sc}<div class='s end'>{R('logo.svg')}<div class=h>{v['end']}</div><div class=sub>{v['cta']}<br><b>Khulasa Tech</b></div><div class=follow data-a='.15'>{v.get('follow','اشترك، كل يوم معلومة تفيدك')}</div></div><script>const T={t},V={ve};{R('anim.js')}</script>"
    f=os.path.join(out,name+'.html');open(f,'w',encoding='utf-8').write(html)
    g=br.new_page(viewport=dict(width=1080,height=1920));g.goto('file://'+f);g.evaluate("Promise.all([500,700,900].map(w=>document.fonts.load(w+' 40px C','اa')))")
    if mode=='still':
      for i in range(5):g.evaluate(f'setT({t[i]+(min(t[i+1],ve)-t[i])*.93})');g.screenshot(path=f'q{i}.png')
      subprocess.run(f'ffmpeg -y -loglevel error -i q%d.png -vf scale=340:-1,tile=5x1 -frames:v 1 check-{name}.png',shell=True,check=True);continue
    s=R('snd.py').replace('n=30*r',f'n=int({t[5]}*r)').replace('range(60)',f'range({int(t[5]*2)})').replace('(4,11.5,19,25.5)',str(tuple(t[1:5]))).replace('(7.3,14.8,21.7)','()').replace('(30-t)/1.2',f'({t[5]}-t)/1.2').replace("'a.wav'","'mm.wav'").replace('(m-69)/12',f"(m-69+{v.get('key',0)})/12");exec(s,{})
    e=subprocess.Popen('ffmpeg -y -loglevel error -f image2pipe -c:v mjpeg -framerate 30 -i - -vf format=yuv420p -c:v libx264 -crf 18 -preset veryfast sl.mp4'.split(),stdin=subprocess.PIPE)
    for i in range(int(t[5]*30)):g.evaluate(f'setT({i/30})');e.stdin.write(g.screenshot(type='jpeg',quality=92))
    e.stdin.close();assert e.wait()==0
    cmd=['ffmpeg','-y','-loglevel','error','-i','sl.mp4']
    if voice:cmd+=['-ss',str(o),'-t',str(ve),'-i',voice,'-i','mm.wav','-filter_complex','[1:a]aresample=44100,aformat=channel_layouts=stereo,loudnorm=I=-15:TP=-2,aresample=44100,apad[v];[2:a]volume=-15dB,aformat=channel_layouts=stereo[m];[v][m]amix=2:duration=shortest:normalize=0,alimiter=limit=0.85[a]']
    else:cmd+=['-i','mm.wav','-filter_complex','[1:a]volume=-3dB,aformat=channel_layouts=stereo[a]']
    subprocess.run(cmd+['-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-shortest','-movflags','+faststart',name+'.mp4'],check=True)
    print('made',name+'.mp4',t[5],'s')
