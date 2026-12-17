import numpy as np, cv2
def skeletonize(img):
    # Zhang-Suen thinning, vectorized
    I=np.pad(img.astype(np.uint8),1)
    while True:
        changed=False
        for step in (0,1):
            P=[np.roll(np.roll(I,-dy,0),-dx,1) for dy,dx in ((-1,0),(-1,1),(0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1))]
            B=sum(P); seq=P+[P[0]]
            A=sum(((seq[i]==0)&(seq[i+1]==1)).astype(np.uint8) for i in range(8))
            if step==0: c=(P[0]*P[2]*P[4]==0)&(P[2]*P[4]*P[6]==0)
            else: c=(P[0]*P[2]*P[6]==0)&(P[0]*P[4]*P[6]==0)
            rm=(I==1)&(B>=2)&(B<=6)&(A==1)&c
            if rm.any(): I[rm]=0; changed=True
        if not changed: break
    return I[1:-1,1:-1]>0
lab=np.load('lab_final4.npy').copy(); H,W=lab.shape
def L(P): return (np.asarray(P)-[26,392]).astype(np.int32)      # final -> lab
# 1) red to the gate circle (Mitch's polygon)
g=np.zeros((H,W),np.uint8); cv2.fillPoly(g,[L(np.load('gate_poly.npy'))],1); lab[(g>0)]=3
# 2) square every dead end
yy,xx=np.mgrid[0:H,0:W]
out=lab.copy(); report=[]
for k in (1,2):
    m=(lab==k).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(21,21)))
    sk=skeletonize(m>0).astype(np.uint8)
    K=np.ones((3,3),np.float32)
    for _ in range(25):   # prune fork spurs at blunt ends
        nb=cv2.filter2D(sk,-1,K,borderType=cv2.BORDER_CONSTANT)-1
        sk[(sk>0)&(nb<=1)]=0
    nb=cv2.filter2D(sk,-1,K,borderType=cv2.BORDER_CONSTANT)-1
    ends=np.argwhere((sk>0)&(nb==1))
    dt=cv2.distanceTransform(m,cv2.DIST_L2,5)
    other=((lab>0)&(lab!=k)).astype(np.uint8)
    od=cv2.distanceTransform(1-other,cv2.DIST_L2,5)
    for ey,ex in ends:
        # walk back along skeleton 45 px
        path=[(ey,ex)]; seen={(ey,ex)}
        while len(path)<45:
            y,x=path[-1]; nxt=[(y+dy,x+dx) for dy in (-1,0,1) for dx in (-1,0,1) if (dy or dx) and 0<=y+dy<H and 0<=x+dx<W and sk[y+dy,x+dx] and (y+dy,x+dx) not in seen]
            if not nxt: break
            if len(nxt)>1 and not all(max(abs(a[0]-b[0]),abs(a[1]-b[1]))<=1 for a in nxt for b in nxt): break
            nxt.sort(key=lambda p:-((p[0]-ey)**2+(p[1]-ex)**2))
            path.append(nxt[0]); seen.update(nxt)
        if len(path)<45: continue               # spur or branch -> not a real street end
        by,bx=path[-1]; w=dt[by,bx]
        if w<12 or w>45: continue
        d=np.array([ex-bx,ey-by],float); d/=np.linalg.norm(d); n=np.array([-d[1],d[0]])
        rx,ry=xx-bx,yy-by; along=rx*d[0]+ry*d[1]; across=rx*n[0]+ry*n[1]
        corr=(along>0)&(np.abs(across)<w+6)&(along<w*4+90)
        cap=corr&(m>0)
        if not cap.any(): continue
        tip=along[cap].max()
        if od[ey,ex]<25 or od[by,bx]<25: continue   # touches another phase -> junction, not a dead end
        out[(cap)&(out==k)]=0
        rect=(along>=0)&(along<=tip)&(np.abs(across)<=w)
        out[rect&((out==0)|(out==k))]=k
        report.append((k,int(ex+26),int(ey+392),round(w*2*0.438,1)))
np.save('lab_final5.npy',out)
for r in report: print('label',r[0],'end at final',r[1:3],'width ft',r[3])
