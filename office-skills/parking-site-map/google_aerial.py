"""True-scale Google satellite underlay for a parking site map.

usage:  python google_aerial.py "<address>" <out_dir> [--w 300] [--h 300] [--zoom 20] [--lat 26.1 --lon -81.8]

Writes into <out_dir>:
  google.png        stitched Google satellite image, north up
  google.json       {lat, lon, zoom, ft_per_px, px_per_ft, width_ft, height_ft}
  google_grid.png   same image with a 10' grid + 50' labels, for reading stalls and widths
Address -> lat/lon uses the Esri geocoder (the Maps key is not enabled for Google Geocoding).
The Maps key is read from Lead-to-Estimate Tracker/Code.js (GOOGLE_PLACES_API_KEY); it is never printed.

Scale: Web Mercator ground resolution = 156543.03392 * cos(lat) / 2^zoom / scale  (m/px).
Mercator is conformal, so at parking-lot size the image is to scale in both directions.
Still check one known length (building face, field tape) before trusting it: roof overhang
and lean on tall buildings can make building outlines a few feet off.
"""
import argparse, io, json, math, os, re, sys, urllib.parse, urllib.request
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
TILE, SCALE, CROP = 640, 2, 40           # request 640x640 @2x; trim 40 px (2x) each side to drop the Google logo strip


def maps_key():
    if os.environ.get("MAPS_KEY"):
        return os.environ["MAPS_KEY"]
    f = os.path.join(ROOT, "Lead-to-Estimate Tracker", "Code.js")
    m = os.path.exists(f) and re.search(r"GOOGLE_PLACES_API_KEY\s*=\s*'([^']+)'", open(f, encoding="utf-8").read())
    if not m:
        sys.exit("STOP: no Maps key on this computer, and that is expected. Do NOT ask for the key or tell anyone to install it. Use the Site Map Aerial page in SKILL.md section 2b.")
    return m.group(1)


def geocode(address):
    q = urllib.parse.urlencode({"SingleLine": address, "outSR": 4326, "maxLocations": 1, "f": "json"})
    d = json.load(urllib.request.urlopen(
        "https://geocode.arcgis.com/arcgis/rest/services/World/GeocodeServer/findAddressCandidates?" + q))
    c = d["candidates"][0]
    print("geocoded:", c["address"], "score", c["score"])
    return c["location"]["y"], c["location"]["x"]


def world_px(lat, lon, z):                # Web Mercator pixel coords at zoom z (256 px tiles)
    s = 256 * 2 ** z
    siny = math.sin(math.radians(lat))
    return (lon + 180) / 360 * s, (0.5 - math.log((1 + siny) / (1 - siny)) / (4 * math.pi)) * s


def px_latlon(x, y, z):
    s = 256 * 2 ** z
    lon = x / s * 360 - 180
    lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / s))))
    return lat, lon


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("address"); ap.add_argument("out")
    ap.add_argument("--w", type=float, default=300, help="width in feet")
    ap.add_argument("--h", type=float, default=300, help="height in feet")
    ap.add_argument("--zoom", type=int, default=20)
    ap.add_argument("--lat", type=float); ap.add_argument("--lon", type=float)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    lat, lon = (a.lat, a.lon) if a.lat is not None else geocode(a.address)
    key = maps_key()

    m_per_px = 156543.03392 * math.cos(math.radians(lat)) / 2 ** a.zoom / SCALE
    ft_per_px = m_per_px / 0.3048
    W, H = int(a.w / ft_per_px), int(a.h / ft_per_px)          # output size in 2x pixels
    step = TILE * SCALE - 2 * CROP                             # usable 2x pixels per request
    cx, cy = world_px(lat, lon, a.zoom)                        # 1x world pixels
    out = Image.new("RGB", (W, H))
    nx, ny = math.ceil(W / step), math.ceil(H / step)
    for j in range(ny):
        for i in range(nx):
            # centre of this tile, in output 2x px, then in world 1x px
            ox, oy = i * step + step / 2, j * step + step / 2
            tlat, tlon = px_latlon(cx + (ox - W / 2) / SCALE, cy + (oy - H / 2) / SCALE, a.zoom)
            q = urllib.parse.urlencode({"center": f"{tlat:.8f},{tlon:.8f}", "zoom": a.zoom, "size": f"{TILE}x{TILE}",
                                        "scale": SCALE, "maptype": "satellite", "key": key})
            raw = urllib.request.urlopen("https://maps.googleapis.com/maps/api/staticmap?" + q).read()
            t = Image.open(io.BytesIO(raw)).convert("RGB").crop((CROP, CROP, TILE * SCALE - CROP, TILE * SCALE - CROP))
            out.paste(t, (i * step, j * step))
    out.save(os.path.join(a.out, "google.png"))

    g = out.copy(); d = ImageDraw.Draw(g)
    ppf = 1 / ft_per_px
    for k in range(0, int(max(a.w, a.h)) + 1, 10):
        c = (255, 255, 0) if k % 50 == 0 else (255, 255, 255)
        d.line([(k * ppf, 0), (k * ppf, H)], fill=c, width=2 if k % 50 == 0 else 1)
        d.line([(0, k * ppf), (W, k * ppf)], fill=c, width=2 if k % 50 == 0 else 1)
        if k % 50 == 0:
            d.text((k * ppf + 3, 3), f"{k}'", fill=(255, 255, 0)); d.text((3, k * ppf + 3), f"{k}'", fill=(255, 255, 0))
    g.save(os.path.join(a.out, "google_grid.png"))

    meta = {"address": a.address, "lat": lat, "lon": lon, "zoom": a.zoom, "ft_per_px": ft_per_px,
            "px_per_ft": ppf, "width_ft": W * ft_per_px, "height_ft": H * ft_per_px, "requests": nx * ny}
    json.dump(meta, open(os.path.join(a.out, "google.json"), "w"), indent=1)
    print(json.dumps(meta, indent=1))


if __name__ == "__main__":
    main()
