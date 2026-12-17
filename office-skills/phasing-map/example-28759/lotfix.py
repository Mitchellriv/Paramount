import numpy as np, cv2
lab=np.load('lab_snap.npy'); H,W=lab.shape
def P(pts): return np.array([(1824+x,1058+y) for x,y in pts],np.int32)
OUTER=[(285,62),(345,80),(405,128),(452,180),(468,262),(486,282),(455,292),(430,330),(445,395),(450,470),(445,585),(370,600),(300,590),(232,562),(175,532),(135,495),(96,445),(76,395),(70,330),(92,275),(128,228),(175,165),(215,105)]
BLD=[(122,290),(158,276),(310,335),(355,360),(400,400),(410,455),(395,495),(340,508),(290,470),(130,355)]
GRS=[(372,360),(430,330),(440,395),(445,462),(412,468),(400,400)]
old=np.zeros((H,W),np.uint8); cv2.fillPoly(old,[P(OUTER)],1)
old=cv2.dilate(old,np.ones((81,81),np.uint8))>0
out=lab.copy(); out[old&(out==1)]=0
m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[P(OUTER)],1); cv2.fillPoly(m,[P(BLD)],0); cv2.fillPoly(m,[P(GRS)],0)
out[m>0]=1
np.save('lab_final.npy',out); np.save('lot_final.npy',m>0)
