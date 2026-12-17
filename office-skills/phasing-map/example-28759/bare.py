import numpy as np, cv2, sys
from PIL import Image, ImageDraw, ImageFont
S=2
full=Image.open('C:/google drive mirror/GOOGLE DRIVE PARAMOUNT COWORK/PARAMOUNT OPS NEW NEW/_job files/28759 Cypress Keep/aerial2/google.png').convert('RGB')
W0,H0=full.width//4*S, full.height//4*S
img=full.resize((W0,H0),Image.LANCZOS).crop((660,180,1597*S,1426*S)); img.save('bare_final.png')
def grid(box,name,step=50):
    c=img.crop(box).copy(); d=ImageDraw.Draw(c); F=ImageFont.truetype('arial.ttf',14)
    for x in range((box[0]//step+1)*step,box[2],step):
        d.line([(x-box[0],0),(x-box[0],c.height)],fill=(255,255,0) if x%100==0 else (255,255,0,80),width=1)
        if x%100==0: d.text((x-box[0]+2,2),str(x),font=F,fill='yellow')
    for y in range((box[1]//step+1)*step,box[3],step):
        d.line([(0,y-box[1]),(c.width,y-box[1])],fill=(255,255,0),width=1)
        if y%100==0: d.text((2,y-box[1]+2),str(y),font=F,fill='yellow')
    c.save(name)
grid((1750,1350,2534,2150),'g_lot.png')
grid((700,450,1900,1250),'g_red_n.png')
grid((700,1150,1500,2600),'g_red_s.png')
