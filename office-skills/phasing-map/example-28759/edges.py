import numpy as np, cv2, json, time
S=2
AER='C:/google drive mirror/GOOGLE DRIVE PARAMOUNT COWORK/PARAMOUNT OPS NEW NEW/_job files/28759 Cypress Keep/aerial/google.png'
lab=np.load('lab_sep.npy'); H,W=lab.shape
img=cv2.resize(cv2.imread(AER),(W,H),interpolation=cv2.INTER_AREA)
scope=(lab>0).astype(np.uint8)
ys,xs=np.nonzero(scope); x0,x1,y0,y1=max(xs.min()-80,0),min(xs.max()+80,W),max(ys.min()-80,0),min(ys.max()+80,H)
sub=img[y0:y1,x0:x1].copy(); sc=scope[y0:y1,x0:x1]
mask=np.full(sc.shape,cv2.GC_BGD,np.uint8)
mask[cv2.dilate(sc,np.ones((41,41),np.uint8))>0]=cv2.GC_PR_BGD
mask[sc>0]=cv2.GC_PR_FGD
# sure foreground: centerlines (OSM + lot core)
osm=json.load(open('osm.json'))
fg=np.zeros_like(sc)
for w in osm:
    if w['hw']!='residential': continue
    pts=np.array([(x*S-x0,y*S-y0) for x,y in w['pts']],np.int32)
    cv2.polylines(fg,[pts],False,1,18)
fg&=cv2.erode(sc,np.ones((9,9),np.uint8))
lot=np.load('lot_mask.npy')[y0:y1,x0:x1].astype(np.uint8)
fg|=cv2.erode(lot,np.ones((25,25),np.uint8))
mask[fg>0]=cv2.GC_FGD
t=time.time()
bg=np.zeros((1,65),np.float64); fgm=np.zeros((1,65),np.float64)
cv2.grabCut(sub,mask,None,bg,fgm,4,cv2.GC_INIT_WITH_MASK)
print('grabcut',round(time.time()-t,1),'s')
road=((mask==cv2.GC_FGD)|(mask==cv2.GC_PR_FGD)).astype(np.uint8)
full=np.zeros((H,W),np.uint8); full[y0:y1,x0:x1]=road
np.save('road_raw.npy',full>0)
v=img.copy(); v[full>0]=(v[full>0]*0.4+np.array([255,0,255])*0.6).astype(np.uint8)
cv2.imwrite('road_view.png',cv2.resize(v[y0:y1,x0:x1],None,fx=0.5,fy=0.5))
