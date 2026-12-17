import numpy as np, cv2
S=2
lab=np.load('lab_clean.npy'); H,W=lab.shape
def poly(pts): return np.array([(((1700+x)/2-13)*2, ((1200+y)/2-196)*2) for x,y in pts],np.int32)
OUT=[(410,292),(470,298),(560,355),(610,420),(612,515),(640,505),(642,532),(600,575),(602,700),(598,800),(592,852),(520,862),(420,845),(330,812),(255,758),(222,690),(218,600),(240,520),(282,430),(340,350)]
BLD=[(275,530),(300,518),(495,640),(550,665),(560,720),(540,748),(470,745),(270,610)]
GRS=[(548,640),(600,585),(600,690),(570,700)]
lot=np.zeros((H,W),np.uint8); cv2.fillPoly(lot,[poly(OUT)],1); cv2.fillPoly(lot,[poly(BLD)],0); cv2.fillPoly(lot,[poly(GRS)],0)
# which old orange pixels belonged to the lot: nearest phase-2 centerline is the lot one
roads=[[(985,200),(1060,240),(1145,320)],[(1155,150),(1150,330),(1110,420),(1060,500)],[(780,370),(1000,540)],[(720,665),(930,790)],[(585,830),(860,1065)]]
lotc=[(1000,600),(1100,640),(1050,760),(980,700)]
def dist(ls):
    z=np.full((H,W),255,np.uint8)
    for pl in ls: cv2.polylines(z,[np.array([(x*S,y*S) for x,y in pl],np.int32)],False,0,2)
    return cv2.distanceTransform(z,cv2.DIST_L2,5)
Dr=dist(roads); Dl=dist([lotc+[lotc[0]]])
out=lab.copy()
out[(lab==1)&(Dl<Dr)]=0
area=np.zeros((H,W),np.uint8); cv2.fillPoly(area,[poly(OUT)],1)
zone=cv2.dilate(area,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(85,85)))>0
out[zone&(out==1)]=0
gap=np.zeros((H,W),bool)
out[lot>0]=1
for v in (1,2,3):
    n,cc,st,_=cv2.connectedComponentsWithStats((out==v).astype(np.uint8))
    for i in range(1,n):
        if st[i,4]<3000: out[cc==i]=0
np.save('lab_sep.npy',out); np.save('lot_mask.npy',(lot>0)&~gap)
# Raleigh Ln (east) and Abbey Dr dead-end at the trees: cut the link between them
cut=np.zeros((H,W),np.uint8)
cv2.fillPoly(cut,[np.array([(1700+x-26,1200+y-392) for x,y in [(368,200),(440,192),(442,242),(372,292)]],np.int32)],1)
out[(cut>0)&(out==1)]=0
for v in (1,):
    n,cc,st,_=cv2.connectedComponentsWithStats((out==v).astype(np.uint8))
    for i in range(1,n):
        if st[i,4]<3000: out[cc==i]=0
np.save('lab_sep.npy',out)
# smooth street ends near the lot (box in final-crop coords 120..500 x 100..850), lot itself untouched
box=np.zeros((H,W),bool); box[1200+100-392:1200+850-392, 1700+120-26:1700+500-26]=True
lotm=np.load('lot_mask.npy')
st_=((out==1)&~lotm).astype(np.uint8)
inner=np.zeros((H,W),bool); inner[1200+140-392:1200+830-392, 1700+150-26:1700+480-26]=True
sm=cv2.morphologyEx(st_,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(31,31)))
out[(st_>0)&(sm==0)&inner]=0
n,cc,st2,_=cv2.connectedComponentsWithStats((out==1).astype(np.uint8))
for i in range(1,n):
    if st2[i,4]<3000: out[cc==i]=0
np.save('lab_sep.npy',out)
