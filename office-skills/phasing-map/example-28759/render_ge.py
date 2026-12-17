import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
S=2
AER='C:/google drive mirror/GOOGLE DRIVE PARAMOUNT COWORK/PARAMOUNT OPS NEW NEW/_job files/28759 Cypress Keep/aerial2/google.png'
full=Image.open(AER).convert('RGB'); lab0=np.load('lab_final6.npy')
OX,OY=343,286   # old preview -> new preview offset (template match 1372,1144 full px)
W0,H0=full.width//4*S, full.height//4*S
lab=np.zeros((H0+10,W0+10),lab0.dtype); lab[OY*S:OY*S+lab0.shape[0], OX*S:OX*S+lab0.shape[1]]=lab0; lab=lab[:H0,:W0]
img=full.resize((W0,H0),Image.LANCZOS)
arr=np.array(img)
COL={2:(30,90,255),1:(255,150,0),3:(235,25,25)}   # lab id -> color ; lab2=blue day1, lab1=orange day2, lab3=red day3
EPS=7.0
for k,c in COL.items():
    m=(lab==k).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(21,21)))
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)))
    cnts,_=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
    cnts=[cv2.approxPolyDP(c,11.0 if k==3 else EPS,True) for c in cnts if cv2.contourArea(c)>400]
    cv2.polylines(arr,cnts,True,(255,255,255),8,lineType=cv2.LINE_AA)
    cv2.polylines(arr,cnts,True,c,5,lineType=cv2.LINE_AA)
LP=(np.load('lot_poly_final.npy')+[660,180]).astype(np.int32)   # Mitch's Google Earth lot polygon (final -> render px)
cv2.polylines(arr,[LP],True,(255,255,255),8,lineType=cv2.LINE_AA); cv2.polylines(arr,[LP],True,COL[1],5,lineType=cv2.LINE_AA)
img=Image.fromarray(arr); d=ImageDraw.Draw(img)
F=lambda s,b=True: ImageFont.truetype('arialbd.ttf' if b else 'arial.ttf',s)
def pin(x,y,text,size=30):
    x,y=(x+OX)*S,(y+OY)*S
    d.line([(x,y),(x+10,y-34)],fill=(90,90,90),width=4)
    d.ellipse([x+1,y-52,x+25,y-28],fill=(255,215,0),outline=(120,95,0),width=2)
    d.ellipse([x+7,y-46,x+13,y-40],fill=(255,250,200))
    d.text((x+32,y-40),text,font=F(size),fill='white',stroke_width=4,stroke_fill='black',anchor='lm')
pin(303,172,'BEGIN HERE',32)
pin(400,326,'Raleigh Ln'); pin(552,240,'Thatcher Ct'); pin(302,640,'Raleigh Ln'); pin(400,773,'Downing Ln')
pin(706,560,'Learning Ct'); pin(470,900,'Learning Ct'); pin(842,150,'Abbey Dr')
pin(1150,250,'Abbey Dr'); pin(1015,232,'Abbey Dr'); pin(860,420,'Raleigh Ln'); pin(830,725,'Markham Ln'); pin(735,975,'Downing Ln'); pin(1070,700,'Clubhouse lot')
X0,Y0,X1,Y1=330*S,90*S,1597*S,1426*S
img=img.crop((X0,Y0,X1,Y1)); d=ImageDraw.Draw(img); W,H=img.size
# title box
lines=[((30,90,255),'PHASE 1','Raleigh Ln, Thatcher Ct + The Enclave','Mill Mon 2/1  /  Pave Tue 2/2'),
       ((255,150,0),'PHASE 2','Abbey Dr, Raleigh Ln (east), Markham Ln, Downing Ln, clubhouse lot (own entrance)','Mill Tue 2/2  /  Pave Wed 2/3'),
       ((235,25,25),'PHASE 3','Learning Ct (main road, entrance to gate) + Abbey Dr loop','Mill Wed 2/3  /  Pave Thu 2/4')]
bw,bh=1400,420
d.rectangle([20,20,20+bw,20+bh],fill=(255,255,255),outline=(170,170,170),width=2)
d.text((45,38),'Milling and Paving: Cypress Keep and Enclave Phasing Plan',font=F(46),fill=(30,30,30))
y=118
for c,day,where,when in lines:
    d.rectangle([45,y+6,95,y+38],fill=c)
    d.text((110,y),day+' - '+where,font=F(30,False),fill=(30,30,30))
    d.text((110,y+38),when,font=F(26,True),fill=(70,70,70)); y+=88
d.text((45,y+4),'Striping + car stops Fri 2/5.  Cars out by 7:00 AM on mill and pave days.',font=F(24,False),fill=(170,0,0))
# north arrow + scale
nx,ny=W-90,H-190
d.polygon([(nx,ny-70),(nx-26,ny+10),(nx,ny-8),(nx+26,ny+10)],fill='white',outline='black')
d.text((nx,ny+38),'N',font=F(40),fill='white',stroke_width=4,stroke_fill='black',anchor='mm')
fpp=0.21908792950691813*4/S; L=200/fpp
sx,sy=W-90-L,H-60
d.rectangle([sx-14,sy-40,W-40,sy+24],fill=(0,0,0,0))
d.line([(sx,sy),(sx+L,sy)],fill='white',width=6); d.line([(sx,sy-14),(sx,sy+6)],fill='white',width=5); d.line([(sx+L,sy-14),(sx+L,sy+6)],fill='white',width=5)
d.text((sx+L/2,sy-28),'200 ft',font=F(30),fill='white',stroke_width=4,stroke_fill='black',anchor='mm')
d.text((30,H-50),'EST 28759 / 28760  |  13720 Thatcher Ct, Fort Myers  |  Paramount Asphalt & Sealcoating',font=F(26),fill='white',stroke_width=4,stroke_fill='black')
img.save('EST28759_Cypress_Keep_Phasing.png'); print(img.size)
img.resize((W*2//5,H*2//5)).save('ge_small.png')
