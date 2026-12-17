import numpy as np, cv2
exec(open('square.py').read().split('lab=np.load')[0])   # reuse skeletonize()
lab=np.load('lab_final5.npy').copy(); H,W=lab.shape
yy,xx=np.mgrid[0:H,0:W]; fx,fy=xx+26,yy+392
def polymask(P):
    m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[(np.asarray(P)-[26,392]).astype(np.int32)],1); return m>0
MAIN=polymask(np.load('main_poly.npy')); GATE=polymask(np.load('gate_poly.npy'))
R=(lab==3)
# Learning Ct strip from the mapped centerline (runs true through the junctions)
import json
cl=np.full((H,W),255,np.uint8)
for w in json.load(open('osm.json')):
    if w['hw']=='residential' and 'Learning' in w['name']:
        cv2.polylines(cl,[np.array([(x*2,y*2) for x,y in w['pts']],np.int32)],False,0,1)
dcl=cv2.distanceTransform(cl,cv2.DIST_L2,5)
dtR=cv2.distanceTransform(R.astype(np.uint8),cv2.DIST_L2,5)
band=(fy>1150)&(fy<2290)
hw=np.median(dtR[(cl==0)&band&R]); print('half width px',hw,'ft',round(2*hw*0.438,1))
keep=(dcl<=hw+3)&R
south=band
STRIP=MAIN|GATE|(keep&south)|(R&~band&~((fy<=1150)))
# loop: red pixels far from the main road strip stay red
D=cv2.distanceTransform((~STRIP).astype(np.uint8),cv2.DIST_L2,5)
apron=R&~STRIP
# give each apron pixel to the nearest side-street phase if one is close
dist=[cv2.distanceTransform(np.where(lab==k,0,1).astype(np.uint8),cv2.DIST_L2,5) for k in (1,2)]
dk=np.stack(dist); near=np.argmin(dk,0); dmin=dk.min(0)
to=apron&(dmin<70)
lab[to]=np.array([1,2])[near[to]]
lab[STRIP&(lab==0)]=3; lab[MAIN|GATE]=3
# clean crumbs of red left between strip and new aprons
r=(lab==3).astype(np.uint8); n,cc,st,_=cv2.connectedComponentsWithStats(r)
for i in range(1,n):
    if st[i,4]<1500: lab[cc==i]=0
np.save('lab_final6.npy',lab)
print('aprons moved px',int(to.sum()),'blue',int((to&(near==1)).sum()),'orange',int((to&(near==0)).sum()))
