"""Street names + centerlines from OpenStreetMap for a google_aerial.py image.
usage: python fetch_osm.py "<job>/aerial" out.json [--scale 0.5]
Points come out in FULL-RES aerial pixels times --scale (0.5 = the S=2 work grid
used by the phasing scripts, i.e. full/4*2). No API key, no personal data sent."""
import json, math, sys, urllib.request, urllib.parse
from PIL import Image
aer=sys.argv[1]; out=sys.argv[2]; sc=float(sys.argv[sys.argv.index('--scale')+1]) if '--scale' in sys.argv else 0.5
g=json.load(open(aer+'/google.json')); lat0,lon0,fpp=g['lat'],g['lon'],g['ft_per_px']
W,H=Image.open(aer+'/google.png').size
def ll2p(lat,lon):
    dy=(lat0-lat)*364000; dx=(lon-lon0)*364000*math.cos(math.radians(lat0))
    return ((dx/fpp+W/2)*sc,(dy/fpp+H/2)*sc)
hf=H*fpp/2/364000*1.1; wf=W*fpp/2/(364000*math.cos(math.radians(lat0)))*1.1
q=f'[out:json][timeout:25];way["highway"]({lat0-hf},{lon0-wf},{lat0+hf},{lon0+wf});out geom;'
req=urllib.request.Request('https://overpass-api.de/api/interpreter',data=urllib.parse.urlencode({'data':q}).encode(),headers={'User-Agent':'site-map-tool'})
r=json.load(urllib.request.urlopen(req,timeout=60))
res=[{'name':(w.get('tags') or {}).get('name'),'hw':(w.get('tags') or {}).get('highway'),'pts':[ll2p(p['lat'],p['lon']) for p in w['geometry']]} for w in r['elements']]
json.dump(res,open(out,'w')); print(len(res),'ways;',sorted({w['name'] for w in res if w['name']}))
