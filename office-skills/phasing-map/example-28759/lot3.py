import numpy as np, cv2
im=cv2.imread('bare_final.png'); HF,WF=im.shape[:2]
lb=cv2.cvtColor(cv2.GaussianBlur(im,(0,0),2),cv2.COLOR_BGR2LAB).astype(int)
asph=(lb[...,2]<126)&(lb[...,1]>=123)&(lb[...,0]<170)
D=[(220,90),(430,80),(610,170),(625,250),(575,275),(580,340),(650,345),(640,400),(600,420),(585,560),(590,650),(600,720),(580,800),(470,815),(330,740),(210,660),(150,610),(100,565),(55,520),(60,440),(110,370),(150,300),(200,190)]
ext=np.zeros((HF,WF),np.uint8); cv2.fillPoly(ext,[np.array([(1850+x/1.3,1450+y/1.3) for x,y in D],np.int32)],1)
m=(asph&(ext>0)).astype(np.uint8)
m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(27,27)))
inv=1-m; n,cc,st,_=cv2.connectedComponentsWithStats(inv)
for i in range(1,n):
    if st[i,4]<6000: m[cc==i]=1
m=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))
n,cc,st,_=cv2.connectedComponentsWithStats(m); k=1+np.argmax(st[1:,4]); m=(cc==k).astype(np.uint8)
cn,_=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
cn=[cv2.approxPolyDP(c,3.5,True) for c in cn]
m2=np.zeros_like(m); cv2.drawContours(m2,cn,-1,1,-1)
# contours with holes: redraw properly
m2=np.zeros_like(m)
cn,hi=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
for i,c in enumerate(cn):
    cv2.drawContours(m2,[cv2.approxPolyDP(c,9,True)],-1,0 if hi[0][i][3]>=0 else 1,-1)
lotF=m2>0
# into lab coords (final -> lab: -26,-392)
lab=np.load('lab_final2.npy'); H,W=lab.shape
yy,xx=np.mgrid[0:H,0:W]; fx,fy=xx+26,yy+392
lab[(lab==1)&(fx>1880)&(fy>1480)&(fx<2420)&(fy<2120)]=0
L=np.zeros((H,W),bool); L[:HF-392,:WF-26]=lotF[392:392+min(H,HF-392),26:26+min(W,WF-26)][:H,:W] if False else lotF[392:,26:][:H,:W]
lab[L&(lab==0)]=1
np.save('lab_final3.npy',lab); np.save('lot_final3.npy',L)
fpp=0.21908792950691813*2; print('lot SY',round(L.sum()*fpp*fpp/9))
# red: straight stop line across both lanes at the north gate concrete
lab=np.load('lab_final3.npy')
yy,xx=np.mgrid[0:H,0:W]; fx,fy=xx+26,yy+392
lab[(lab==3)&(fx>1960)&(fx<2170)&(fy<720)&(fy<688-0.13*(fx-2006))]=0
np.save('lab_final3.npy',lab)
