import numpy as np, cv2, json
from PIL import Image, ImageDraw, ImageFont
AER='C:/google drive mirror/GOOGLE DRIVE PARAMOUNT COWORK/PARAMOUNT OPS NEW NEW/_job files/28759 Cypress Keep/aerial/google.png'
S=2   # work scale vs preview (preview = full/4)
full=Image.open(AER).convert('RGB')
W0,H0=full.width//4*S, full.height//4*S
base=full.resize((W0,H0),Image.LANCZOS)
def fit(src,dst):
    A=[];B=[]
    for (x,y),(u,v) in zip(src,dst): A+=[[x,y,1,0,0,0],[0,0,0,x,y,1]]; B+=[u,v]
    p=np.linalg.lstsq(np.array(A,float),np.array(B,float),rcond=None)[0]
    return np.array([[p[0],p[1],p[2]*1],[p[3],p[4],p[5]]])*S
def area_mask(img,colorfn,M,CL=3,seeds=None):
    a=np.array(Image.open(img).convert('RGB')).astype(int)
    m=colorfn(a).astype(np.uint8)*255
    m=cv2.dilate(m,np.ones((3,3),np.uint8))
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(CL,CL))
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,k)
    h,w=m.shape
    if seeds is None and CL<10:
        ff=m.copy(); fm=np.zeros((h+2,w+2),np.uint8); cv2.floodFill(ff,fm,(0,0),128)
        inside=((ff!=128)).astype(np.uint8)*255
    else:
        inside=m.copy()
        for sd in (seeds or []):
            ff=m.copy(); fm=np.zeros((h+2,w+2),np.uint8); cv2.floodFill(ff,fm,sd,77)
            inside[ff==77]=255
    Image.fromarray(inside).save('dbg_'+img[:4]+'.png')
    return cv2.warpAffine(inside,M,(W0,H0),flags=cv2.INTER_NEAREST)
Mr=fit([(515,185),(186,160),(262,632),(598,483),(682,170),(500,690)],[(870,190),(300,155),(455,990),(1030,710),(1160,150),(860,1060)])
red=area_mask('Cypress Keep.png',lambda a:(a[:,:,0]>200)&(a[:,:,1]<60)&(a[:,:,2]<60),Mr,CL=27)
My=fit([(255,135),(255,425),(440,135)],[(300,525),(300,920),(548,525)])
yel=area_mask('Enclave at Cypress Keep.png',lambda a:(a[:,:,0]>200)&(a[:,:,1]>200)&(a[:,:,2]<90),My)
cv2.imwrite('m_red.png',red); cv2.imwrite('m_yel.png',yel)
def cp(pts): return np.array([((920+x/3)*S,(540+y/3)*S) for x,y in pts],np.int32)
LOT=[(355,25),(470,40),(610,160),(695,235),(680,330),(640,360),(600,400),(540,390),(520,440),(510,520),(560,560),(600,620),(640,690),(660,760),(655,880),(560,905),(450,870),(330,830),(250,780),(140,700),(70,640),(40,520),(60,430),(130,330),(220,230),(290,120)]
BLD=[(165,375),(215,365),(500,540),(600,600),(590,720),(520,725),(440,690),(160,470)]
lot=np.zeros((H0,W0),np.uint8); cv2.fillPoly(lot,[cp(LOT)],255); cv2.fillPoly(lot,[cp(BLD)],0)
red[lot>0]=255; red[(lot==0)&(cv2.fillPoly(np.zeros((H0,W0),np.uint8),[cp(BLD)],255)>0)]=0
scope=(red>0)|(yel>0)
# centerlines (preview coords) per phase
L={1:[[(985,200),(1060,240),(1145,320)],[(1155,150),(1150,330),(1110,420),(1060,500)],
      [(780,370),(1000,540)],[(720,665),(930,790)],[(585,830),(860,1065)],[(1000,600),(1100,640),(1050,760),(980,700)]],
   2:[[(300,155),(300,920)],[(300,320),(740,330)],[(548,155),(548,770),(575,800)],[(300,770),(530,775)]],
   3:[[(455,995),(462,850),(500,815),(560,800),(600,770),(650,705),(700,640),(705,560),(705,480),(725,420),(770,365),(830,320),(890,270),(950,215),(1000,165),(1030,120)],[(820,190),(870,130),(925,190),(870,250),(820,190)]]}
D={}
for k,ls in L.items():
    z=np.full((H0,W0),255,np.uint8)
    for pl in ls: cv2.polylines(z,[np.array([(x*S,y*S) for x,y in pl],np.int32)],False,0,2)
    D[k]=cv2.distanceTransform(z,cv2.DIST_L2,5)
lab=np.argmin(np.stack([D[1],D[2],D[3]]),0)+1
lab[D[3]<30*S]=3
lab[~scope]=0
yel_only=(yel>0)
lab[yel_only&(lab!=2)&(D[3]>=30*S)]=2
np.save('lab.npy',lab)
print({k:int((lab==k).sum()) for k in (1,2,3)})
