import numpy as np, cv2, json
S=2
lab=np.load('lab_sep.npy'); H,W=lab.shape
road=np.load('road_raw.npy')
lot=np.load('lot_mask.npy')
osm=json.load(open('osm.json'))
z=np.full((H,W),255,np.uint8)
for w in osm:
    if w['hw']!='residential': continue
    cv2.polylines(z,[np.array([(x*S,y*S) for x,y in w['pts']],np.int32)],False,0,2)
dc=cv2.distanceTransform(z,cv2.DIST_L2,5)
fpp=0.21908792950691813*2
corr=dc<17/fpp
# lot zone
lotarea=cv2.morphologyEx(lot.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((61,61),np.uint8))>0
zone=cv2.dilate(lotarea.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(85,85)))>0
streets=road&corr&~zone&(cv2.dilate((lab>0).astype(np.uint8),np.ones((31,31),np.uint8))>0)
# --- regularize street edges: parallel to each street's centerline at its measured width
ways=[w for w in osm if w['hw']=='residential']
DW=[]
for w in ways:
    zz=np.full((H,W),255,np.uint8); cv2.polylines(zz,[np.array([(x*S,y*S) for x,y in w['pts']],np.int32)],False,0,2)
    DW.append(cv2.distanceTransform(zz,cv2.DIST_L2,5))
DW=np.stack(DW); wid=np.argmin(DW,0); dmin=DW.min(0)
reg=np.zeros((H,W),bool)
for i,w in enumerate(ways):
    terr=(wid==i)&streets
    if terr.sum()<2000: reg|=terr; continue
    d=dmin[terr]; hw=np.percentile(d,85)   # half-width: 85th pct of distance of road pixels to centerline
    inner=(DW[i]<hw-2)&corr&~zone
    outer=(wid==i)&(dmin<hw+1.5)
    reg|=(terr&outer)|inner
    print(w['name'],'width ft',round(2*hw*fpp,1))
# OSM breaks both streets at the Cypress Keep / Enclave line; pavement is continuous
for (xa,ya),(xb,yb),wft in [((301,505),(301,552),20.2),((549,500),(549,552),18.4)]:
    br=np.zeros((H,W),np.uint8); cv2.line(br,(xa*S,ya*S),(xb*S,yb*S),1,int(round(wft/fpp)),lineType=cv2.LINE_8)
    reg|=br>0
streets=reg
lotr=road&lotarea
lotr=lotr&cv2.dilate(lot.astype(np.uint8),np.ones((15,15),np.uint8)).astype(bool)
# nearest phase label
D=[]
for v in (1,2,3):
    zz=np.where(lab==v,0,255).astype(np.uint8); D.append(cv2.distanceTransform(zz,cv2.DIST_L2,5))
near=np.argmin(np.stack(D),0)+1
def clean(m,holes=4000):
    m=m.astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)))
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
    inv=(1-m).astype(np.uint8); n,cc,st,_=cv2.connectedComponentsWithStats(inv)
    for i in range(1,n):
        if st[i,4]<holes and st[i,0]>0 and st[i,1]>0: m[cc==i]=1
    n,cc,st,_=cv2.connectedComponentsWithStats(m)
    for i in range(1,n):
        if st[i,4]<3000: m[cc==i]=0
    return m
out=np.zeros((H,W),np.uint8)
for v in (1,2,3):
    out[clean(streets&(near==v))>0]=v
L=clean(lotr,holes=12000)
bld=lotarea&~lot&~road   # keep building out
out[L>0]=1
np.save('lab_snap.npy',out)
print({v:int((out==v).sum()) for v in (1,2,3)})
