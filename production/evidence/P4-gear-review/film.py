"""Labels for the review movie. Draw only the original title and position strips.
FFmpeg stacks the unmodified Blender images and the strips at the same frame.
"""
from pathlib import Path
import json,subprocess
from PIL import Image,ImageFont,ImageDraw
base=Path.cwd()
out=base/'production/evidence/P4-r09'
tmp=base/'.research/gear-17/film'
frames=tmp/'P4-r09'
labels=tmp/'labels'
labels.mkdir(exist_ok=True,parents=True)
def font(sz,heavy=False):return ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc',sz,index=2 if heavy else 5)
night='#0c1823';text='#edf5f6';dim='#a5bec9';orange='#ffbd7a';aqua='#6fe3d0'
d=json.loads((out/'centres-r09.json').read_text())['centres']
def bar(height):
    img=Image.new('RGB',(1280,height),night)
    return img,ImageDraw.Draw(img)
def title(draw,xy,t,c=text,sz=22,h=False,anchor='lm'):
    draw.text(xy,t,font=font(sz,h),fill=c,anchor=anchor)
def px(f,w):return int(round(640+(d[str(f)][w+'_L'][0]-.83)*1280/7.58))
for f in range(241,338):
    a,b=bar(64)
    title(b,(26,32),'TEJAS  Mk1',aqua,24,True)
    title(b,(212,32),'Landing gear    /    P4-r09',text,23,True)
    title(b,(720,32),'SIDE   ·   NOSE RIGHT',dim,18,True,'mm')
    title(b,(1254,32),f'FRAME   {f}    /    337',text,21,True,'rm')
    a.save(labels/f'top_{f}.png')
    a,b=bar(78)
    for name,c,txt in [('MainWheel',orange,'MAIN'),('FrontWheel',aqua,'NOSE')]:
        u,v,z=px(241,name),px(f,name),px(337,name)
        b.line((min(u,z)-9,20,max(u,z)+9,20),fill='#425566',width=2)
        b.line((u,14,u,26),fill=c,width=2)
        b.line((u,20,v,20),fill=c,width=3)
        b.ellipse((v-6,14,v+6,26),fill=c)
        title(b,((u+z)//2,52),txt,c,18,True,'mm')
    title(b,(640,23),'Wheel centres along the body',dim,18,False,'mm')
    title(b,(640,52),'UNDERSIDE   ·   SAME FRAME',text,18,True,'mm')
    a.save(labels/f'mid_{f}.png')
a,b=bar(46)
title(b,(640,23),'Model positions include hidden wheels.    Half-speed study.    Panel layout and timing are provisional.',dim,18,False,'mm')
a.save(labels/'bottom.png')
target=out/'Tejas-P4-r09-gear.mp4'
assert not target.exists()
cmd=['ffmpeg','-nostdin','-v','error','-n']
for path in [labels/'top_%03d.png',frames/'side_%03d.png',labels/'mid_%03d.png',frames/'belly_%03d.png']:
    for f in range(241,338):assert Path(str(path)%f).is_file(),str(path)%f
    cmd+=['-framerate','12','-start_number','241','-i',str(path)]
cmd+=['-loop','1','-framerate','12','-i',str(labels/'bottom.png'),
      '-filter_complex','[0:v][1:v][2:v][3:v][4:v]vstack=inputs=5:shortest=1,tpad=start_mode=clone:start=12:stop_mode=clone:stop=15,fps=24,format=yuv420p[out]',
      '-map','[out]','-an','-c:v','libx264','-crf','15','-preset','medium','-movflags','+faststart',str(target)]
subprocess.run(cmd,check=True)
subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(target),'-f','null','-'],check=True)

