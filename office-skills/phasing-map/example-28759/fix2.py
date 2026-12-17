import numpy as np, cv2
lab=np.load('lab_final.npy').copy(); H,W=lab.shape
def P(pts): return np.array([(x-26,y-392) for x,y in pts],np.int32)   # final -> lab coords
def poly(pts):
    m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[P(pts)],1); return m>0
yy,xx=np.mgrid[0:H,0:W]; fx,fy=xx+26,yy+392
# --- red: south entrance (tree cover) -> traced asphalt
sbox=(fx>840)&(fx<1060)&(fy>2165)&(fy<2460)
lab[sbox&(lab==3)]=0
lab[poly([(944,2160),(974,2160),(971,2280),(963,2350),(976,2388),(862,2376),(901,2352),(913,2280),(930,2200)])]=3
# --- red: north gate, stop where concrete apron starts
lab[(lab==3)&(fx>1960)&(fy<720)&(fy< 687-0.33*(fx-2006))]=0
# --- red: bulge into trees east of the gate road
lab[poly([(2009,737),(2050,706),(2100,737),(2094,800),(2050,806),(2016,812)])&(lab==3)]=0
# --- clubhouse lot: straight-edged trace, ends on the road edge at both entrances
lab[(lab==1)&(fx>1840)&(fy>1480)&(fx<2420)&(fy<2120)&~(fx<1880)]=0
LOT=[(2000,1520),(2150,1512),(2290,1612),(2337,1626),(2341,1650),(2298,1657),(2294,1719),(2342,1722),
     (2318,1768),(2300,1757),(2226,1751),(2212,1800),(2196,1832),        # north lot, island, building NE corner
     (2008,1720),(1978,1733),(1976,1788),(2150,1903),(2176,1946),(2252,1966),(2290,1932),(2300,1925),   # building + circle
     (2314,2018),(2296,2046),(2222,2057),(2003,1946),(1908,1872),(1903,1795),(1917,1760),(1994,1652)]
lab[poly(LOT)]=1
np.save('lab_final2.npy',lab)
