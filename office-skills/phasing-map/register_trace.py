"""Bring a polygon Mitch traced in Google Earth (Ruler > Polygon screenshot) onto our aerial.
usage: python register_trace.py <screenshot> <aerial_or_bare_png> '<json vertex list [[x,y],...]>' out.npy [--mask x0,y0,x1,y1 ...]
 - vertices: read them off the screenshot's red dots in path order (blue dot = last point; the
   closing edge back to the first point is often not drawn yellow, close it anyway)
 - --mask hides screen boxes from matching (the Ruler dialog, menus)
Matches SIFT features, fits a similarity (rotation+scale+shift, RANSAC), prints inliers, the
polygon in target pixels and its area. Good fits seen: 97/112 .. 1292/1384 inliers.
Check the area against the Ruler's 'Area' (should be within ~1-2%)."""
import sys, json, numpy as np, cv2
from PIL import Image
shot,target,verts,out=sys.argv[1],sys.argv[2],json.loads(sys.argv[3]),sys.argv[4]
mi=cv2.cvtColor(np.array(Image.open(shot).convert('RGB')),cv2.COLOR_RGB2GRAY)
mk=np.full(mi.shape,255,np.uint8)
a=sys.argv[5:]
for i,t in enumerate(a):
    if t=='--mask':
        x0,y0,x1,y1=map(int,a[i+1].split(',')); mk[y0:y1,x0:x1]=0
tg=cv2.imread(target,0)
sift=cv2.SIFT_create(8000)
k1,d1=sift.detectAndCompute(mi,mk); k2,d2=sift.detectAndCompute(tg,None)
g=[m for m,n in cv2.BFMatcher().knnMatch(d1,d2,k=2) if m.distance<0.75*n.distance]
p1=np.float32([k1[m.queryIdx].pt for m in g]); p2=np.float32([k2[m.trainIdx].pt for m in g])
A,inl=cv2.estimateAffinePartial2D(p1,p2,ransacReprojThreshold=4,maxIters=8000)
P=cv2.transform(np.float32(verts)[None],A)[0]
print('matches',len(g),'inliers',int(inl.sum()),'scale',round(float(np.hypot(A[0,0],A[1,0])),3),'rot',round(float(np.degrees(np.arctan2(A[1,0],A[0,0]))),1))
print('polygon px',P.round().astype(int).tolist(),'area px2',round(float(cv2.contourArea(P))))
np.save(out,P)
