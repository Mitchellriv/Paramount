import numpy as np, cv2
S=2
lab=np.load('lab.npy'); H,W=lab.shape
def z2o(pts):  # zoom-crop coords -> old preview *S
    return np.array([(((850+x/2)/2-13)*S,((1780+y/2)/2-196)*S) for x,y in pts],np.int32)
# fill Downing Ln mouth between blue end and main road edge
mouth=np.zeros((H,W),np.uint8); cv2.fillPoly(mouth,[z2o([(470,312),(492,330),(296,484),(258,472),(250,392)])],1)
scope=(lab>0)|(mouth>0)
out=np.zeros_like(lab)
k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11))
for v in (1,2,3):
    m=((lab==v)&(mouth==0)).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,k)
    n,cc,st,_=cv2.connectedComponentsWithStats(m)
    keep=np.zeros_like(m)
    for i in range(1,n):
        if st[i,cv2.CC_STAT_AREA]>4000: keep[cc==i]=1
    out[keep>0]=v
# reassign leftover scope pixels to nearest kept label; mouth -> blue
rest=scope&(out==0)
D=[]
for v in (1,2,3):
    z=np.where(out==v,0,255).astype(np.uint8); D.append(cv2.distanceTransform(z,cv2.DIST_L2,5))
near=np.argmin(np.stack(D),0)+1
out[rest]=near[rest]
out[(mouth>0)&(out!=3)]=2
out[(mouth>0)&(out==3)&(D[2]>0)]=2
np.save('lab_clean.npy',out)
print({v:int((out==v).sum()) for v in (1,2,3)})
