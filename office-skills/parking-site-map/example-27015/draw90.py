"""Hemingway Dr (EST 27015) parking layout, rev 7: 90-degree stalls, two-way aisle, gores at store entrances.
Units = feet, origin = top-left of hires.png (Esri World Imagery, FL State Plane West ft, 4 px/ft), x east, y SOUTH."""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle
from PIL import Image

OUT = sys.argv[1] if len(sys.argv) > 1 else "hemingway_layout"
img = Image.open("hires.png")
BX = 543 / 4                      # Building 3 east face
BN = 130 / 4; BS = BN + 249.0     # building N/S face; length field measured 11/30
BW = 285 / 4                      # building west face
IX = BX + 43.0                    # island edge, field measured 43' from building face
L, W = 18.0, 9.0                  # 90-degree stall
ADA_W, ADA_AISLE = 12.0, 5.0
EDGE = BX + L                     # stall/aisle line
SLAB_LEN = 10 + 8 / 12            # store entrance aprons 10'-8" (field call 12/01)
GAPS_FT = [20.0, 40.0, 39.0, 39.0, 39.0]   # north end to 1st apron, then apron to apron (field call 12/01; last one assumed)
slabs = []; _y = BN
for _g in GAPS_FT:
    _y += _g; slabs.append(_y); _y += SLAB_LEN
NSTALLS = [2, 4, None, 4, 4, 2]   # None = HC gap (between 2nd and 3rd apron): 11' std, 5' aisle, 12' HC, 11' std

def ftin(v):
    i = int(round(v * 12)); f, n = divmod(i, 12)
    return f"{f}'" if n == 0 else f"{f}'-{n}\""

# ---- segments along the building, north -> south ----
segs = []   # (kind, y0, y1)
gdims = []  # (y0, y1, label)
gaps = [(BN, slabs[0])] + [(slabs[k] + SLAB_LEN, slabs[k + 1]) for k in range(4)] + [(slabs[4] + SLAB_LEN, BS)]
for gi, (g0, g1) in enumerate(gaps):
    n = NSTALLS[gi]
    if n is None:
        side = (g1 - g0 - ADA_W - ADA_AISLE) / 2
        y = g0
        for kind, w in [("STD", side), ("AISLE", ADA_AISLE), ("ADA", ADA_W), ("STD", side)]:
            segs.append((kind, y, y + w)); y += w
        continue
    w = (g1 - g0) / n
    segs += [("STD", g0 + i * w, g0 + (i + 1) * w) for i in range(n)]
    gdims.append((g0, g1, f"{n} @ {ftin(w)}"))
for s in slabs:
    segs.append(("GORE", s, s + SLAB_LEN))
n_std = sum(1 for s in segs if s[0] == "STD"); n_ada = 1
ada = next(s for s in segs if s[0] == "ADA"); ais = next(s for s in segs if s[0] == "AISLE")

fig = plt.figure(figsize=(17, 11))
ax = fig.add_axes([0.02, 0.035, 0.47, 0.93])
ax.imshow(img, extent=[0, 230, 330, 0], alpha=0.55)
ax.set_xlim(0, 230); ax.set_ylim(318, 8); ax.set_aspect("equal"); ax.axis("off")
WHITE, BLUE, YEL = "#ffffff", "#1f5fd6", "#ffd400"
def line(p, q, c=WHITE, lw=2.6, **k): ax.plot([p[0], q[0]], [p[1], q[1]], color=c, lw=lw, solid_capstyle="butt", **k)
def poly(pts, **k): ax.add_patch(Polygon(pts, closed=True, **k))
def txt(x, y, s, size=7, c="black", **k):
    ax.text(x, y, s, fontsize=size, color=c, ha=k.pop("ha", "center"), va=k.pop("va", "center"),
            bbox=k.pop("bbox", dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.85)), **k)

limits = [(20, 20), (BX + 38, 20), (BX + 38, 41), (205, 41), (205, 66), (IX, 66), (IX, 222), (205, 222), (205, 247),
          (IX + 6, 250), (IX + 4, 296), (BX + 5, 300), (BX, BS), (BX, BN), (BW, BN), (BW, 178), (20, 178)]
poly(limits, fill=False, ec="#ff8c00", lw=1.6, ls="--")
poly([(BW, BN), (BX, BN), (BX, BS), (BW, BS)], fc="#e9e9e9", ec="black", lw=1.2)
ax.text((BW + BX) / 2, (BN + BS) / 2, "BUILDING 3\n(EXISTING)\nUNITS 1194–1230", ha="center", va="center",
        fontsize=9, weight="bold", rotation=90)

def stop(y0, y1):   # concrete parking block 2' off the building
    line((BX + 2.5, y0 + 1.5), (BX + 2.5, y1 - 1.5), c=YEL, lw=3.2)

for kind, y0, y1 in segs:
    if kind == "STD":
        line((BX, y0), (EDGE, y0)); line((BX, y1), (EDGE, y1)); stop(y0, y1)
    elif kind == "ADA":
        poly([(BX, y0), (EDGE, y0), (EDGE, y1), (BX, y1)], fc=BLUE, alpha=0.30, ec=BLUE, lw=2.6)
        ax.text(BX + L / 2 + 1, (y0 + y1) / 2, "♿", fontsize=15, color="white", ha="center", va="center", weight="bold",
                bbox=dict(boxstyle="square,pad=0.15", fc=BLUE, ec="white"))
        stop(y0, y1)
        ax.plot([BX + 0.8], [y0 + 1.5], marker="s", ms=6, color=BLUE, mec="white")   # sign
    elif kind == "AISLE":
        poly([(BX, y0), (EDGE, y0), (EDGE, y1), (BX, y1)], fc="none", ec=BLUE, lw=2.2, hatch="xxxx")
    else:  # gore at store entrance
        poly([(BX, y0), (EDGE, y0), (EDGE, y1), (BX, y1)], fc="none", ec=WHITE, lw=2.2, hatch="\\\\\\\\")
        txt(BX + L / 2, (y0 + y1) / 2, "NO PARKING\nSTORE ENTRANCE", 4.6, weight="bold")

# width dimensions along the row (county 11/30: widths must be shown)
DX = EDGE + 1.5
def vdim(y0, y1, s, dx=DX):
    ax.annotate("", (dx, y0), (dx, y1), arrowprops=dict(arrowstyle="<->", color="black", lw=0.7))
    txt(dx + 1.2, (y0 + y1) / 2, s, 4.8, ha="left")
for y0, y1, s in gdims:
    vdim(y0, y1, s)
for kind, y0, y1 in segs:
    if kind == "ADA": vdim(y0, y1, "12' HC")
    elif kind == "AISLE": vdim(y0, y1, "5' AISLE")
hc_std = [s for s in segs if s[0] == "STD" and gaps[2][0] - 0.01 <= s[1] < gaps[2][1]]
for _, y0, y1 in hc_std:
    vdim(y0, y1, ftin(y1 - y0))
vdim(slabs[0], slabs[0] + SLAB_LEN, f"{ftin(SLAB_LEN)} NO PARKING")

# two-way aisle
ax_x = IX - 6
txt(ax_x, 128, "TWO-WAY\nDRIVE AISLE", 7, weight="bold", rotation=90)
for yy in (80, 230):
    ax.annotate("", (ax_x - 2.5, yy - 10), (ax_x - 2.5, yy + 10), arrowprops=dict(arrowstyle="-|>", color="white", lw=2.2))
    ax.annotate("", (ax_x + 2.5, yy + 10), (ax_x + 2.5, yy - 10), arrowprops=dict(arrowstyle="-|>", color="white", lw=2.2))

yd = BS + 4
for a, b, s in [(BX, EDGE, f"{L:.0f}'\n90° STALL"), (EDGE, IX, f"{IX-EDGE:.0f}'\n2-WAY AISLE")]:
    ax.annotate("", (a, yd), (b, yd), arrowprops=dict(arrowstyle="<->", color="black", lw=0.8))
    txt((a + b) / 2, yd + 8, s, 5.8)
ax.annotate("", (BX, yd + 15), (IX, yd + 15), arrowprops=dict(arrowstyle="<->", color="black", lw=0.8))
txt((BX + IX) / 2, yd + 18.5, f"{IX-BX:.0f}' BLDG TO ISLAND (FIELD MEASURED)", 5.8)
txt((20 + BW) / 2, 100, "EXISTING DRIVE /\nLOADING AREA\nNO STALLS PROPOSED", 7)
txt(110, 26, "EXISTING DRIVE — NO STALLS", 6.5)
txt(213, 150, "EXIST.\nGRASS\nISLAND", 6.5)
txt(224, 290, "HEMINGWAY DR", 8, weight="bold", rotation=90)
for k in range(4):
    ax.add_patch(Rectangle((6 + k * 10, 305), 10, 3, fc="black" if k % 2 == 0 else "white", ec="black", lw=0.6))
txt(26, 313, "0     10     20     30     40 FT", 6, bbox=None)
ax.annotate("N", xy=(14, 270), xytext=(14, 292), ha="center", fontsize=12, weight="bold",
            arrowprops=dict(arrowstyle="-|>", lw=2, color="black"))

# ---------------- right panel ----------------
R = fig.add_axes([0.51, 0.035, 0.475, 0.93]); R.axis("off"); R.set_xlim(0, 1); R.set_ylim(0, 1)
R.add_patch(Rectangle((0, 0), 1, 1, fill=False, lw=1.5))
R.text(0.03, 0.975, "PROPOSED PARKING LAYOUT", fontsize=18, weight="bold", va="top")
R.text(0.03, 0.925, "Commercial Square Condominium - Building 3\n1194-1230 Hemingway Dr, Fort Myers, FL 33912\nMill & resurface existing lot", fontsize=11, va="top")
rows = [("Standard stalls (90 deg, 18' deep)", n_std), ("Handicap stall (van accessible)", n_ada), ("TOTAL STALLS", n_std + n_ada)]
yy0 = 0.78
for k, (lab, v) in enumerate(rows):
    yy = yy0 - k * 0.055
    R.text(0.05, yy, lab, fontsize=13, va="center", weight="bold" if k == 2 else "normal")
    R.text(0.62, yy, str(v), fontsize=15, va="center", weight="bold", ha="right")
R.plot([0.04, 0.64], [yy0 - 0.083, yy0 - 0.083], color="black", lw=1)
R.add_patch(Rectangle((0.03, yy0 - 0.145), 0.63, 0.18, fill=False, lw=1.2))
R.text(0.05, 0.52, "Two-way traffic in the 25' drive aisle (20' min.).\nNo parking in front of store entrances.\nHandicap stall (12') with 5' access aisle between the\n2nd and 3rd store entrances.", fontsize=10.5, va="top")
R.text(0.05, 0.43, "DRAINAGE NOTE", fontsize=10.5, va="top", weight="bold")
R.text(0.05, 0.405, "The mill and pave will not alter the existing grades or\ndrainage patterns. Finished grades and drainage will\nremain the same as existing.", fontsize=10.5, va="top")
ly = 0.30
R.text(0.03, ly + 0.03, "LEGEND", fontsize=9, weight="bold")
items = [("#ffffff", "6\" white stripe", "line"), (BLUE, "Handicap stall (blue outline) + 5' access aisle", "patch"),
         (YEL, "Concrete parking block", "line"), ("#ff8c00", "Limits of mill & resurface (approx.)", "dash"),
         ("#bbbbbb", "Striped no-parking area at store entrance", "hatch")]
for k, (c, s, t) in enumerate(items):
    yy = ly - k * 0.022
    if t == "line": R.plot([0.04, 0.08], [yy, yy], color=c, lw=3, zorder=3); R.plot([0.04, 0.08], [yy, yy], color="black", lw=4.2, zorder=2)
    elif t == "dash": R.plot([0.04, 0.08], [yy, yy], color=c, lw=1.6, ls="--")
    elif t == "patch": R.add_patch(Rectangle((0.04, yy - 0.007), 0.04, 0.014, fc=c, alpha=0.35, ec=c, lw=2))
    else: R.add_patch(Rectangle((0.04, yy - 0.007), 0.04, 0.014, fc="white", ec="black", hatch="\\\\\\\\", lw=0.6))
    R.text(0.095, yy, s, fontsize=7.5, va="center")
R.add_patch(Rectangle((0.52, 0.01), 0.47, 0.155, fill=False, lw=1))
R.text(0.535, 0.152, "PREPARED BY", fontsize=6.5, va="top", color="#555")
R.text(0.535, 0.135, "Paramount Asphalt & Sealcoating Corp.\nCGC 1539362  ·  (239) 348-0777", fontsize=8.5, va="top", weight="bold")
R.text(0.535, 0.085, "OWNER: Commercial Square Condominium Assn.\nDATE: 12/02/2026     SCALE: 1\" = 30' (11x17)\nSHEET 1 OF 1", fontsize=7.5, va="top")

fig.savefig(OUT + ".pdf"); fig.savefig(OUT + ".png", dpi=110)
print("std", n_std, "ada", n_ada, "aisle", IX - EDGE, [(k, round(a, 1), round(b, 1)) for k, a, b in segs if k in ("ADA", "AISLE")])
