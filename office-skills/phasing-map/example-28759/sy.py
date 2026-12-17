import numpy as np, cv2, json
from PIL import Image
AER='C:/google drive mirror/GOOGLE DRIVE PARAMOUNT COWORK/PARAMOUNT OPS NEW NEW/_job files/28759 Cypress Keep/aerial/google.png'
lab=np.load('lab.npy'); H,W=lab.shape; yel=cv2.imread('m_yel.png',0)>0
im=np.array(Image.open(AER).convert('RGB').resize((W,H),Image.LANCZOS)).astype(int)
r,g,b=im[...,0],im[...,1],im[...,2]; V=im.max(-1)
green=(g>r+10)&(g>b)
asph=(V<120)&~green
asph=cv2.morphologyEx(asph.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
asph=cv2.morphologyEx(asph,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))>0
fpp=0.21908792950691813*2; sf=fpp*fpp
def sy(m): return m.sum()*sf/9
enc=(lab==2)&yel; nw=(lab==2)&~yel
parts={'P1 NW':nw,'P1 Enc':enc,'P2':lab==1,'P3':lab==3}
res={k:sy(m&asph) for k,m in parts.items()}
for k,v in res.items(): print(k, round(v))
ck=res['P1 NW']+res['P2']+res['P3']; print('CK',round(ck),'vs 8611; Enc',round(res['P1 Enc']),'vs 1603')
json.dump(res,open('sy.json','w'))
v=im.copy().astype(np.uint8); sc=lab>0
v[sc&asph]=(255,0,255); v[sc&~asph]=(v[sc&~asph]*0.5).astype(np.uint8)
Image.fromarray(v).resize((W//2,H//2)).crop((140,60,1200,1100)).save('asph_view.png')
