"""Hemingway Dr (EST 27015) proposed parking layout. Units = feet, origin = top-left of hires.png
(Esri World Imagery, FL State Plane West ft, 4 px/ft), x east, y SOUTH (down)."""
import sys, math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, FancyArrow
from PIL import Image

ADA_MODULE = int(sys.argv[1]) if len(sys.argv) > 1 else 0   # which module slot the ADA stall takes (0 = north end)
OUT = sys.argv[2] if len(sys.argv) > 2 else "hemingway_layout"

img = Image.open("hires.png")
BX = 543 / 4          # Building 3 east face
BN = 130 / 4; BS = BN + 249.0   # building faces; length FIELD MEASURED 11/30 (20+4x39+5x10.6+20)
BW = 285 / 4          # building west face
IX = BX + 43.0        # island edge: FIELD MEASURED 11/30, 18' + 25' = 43' from building face
WALK = 7.0
HEAD = BX + WALK      # stall head line (wheel-stop side)
ANG = math.radians(45)
W_STD, L = 9.0, 18.0
DEPTH = L * math.sin(ANG) + W_STD * math.cos(ANG)        # 18.7
AISLE_EDGE = HEAD + DEPTH
MOD = W_STD / math.sin(ANG)                               # 12.02 along head line
ADA_W, ADA_AISLE = 12.0, 5.0
ADA_ALONG, AISLE_ALONG = ADA_W / math.sin(ANG), ADA_AISLE / math.sin(ANG)
Y0 = 50.0             # head-line y of first stripe
Y_END = BS - 3.0         # last stripe head must be <= this (building south end 284.5)
d = (math.cos(ANG), -math.sin(ANG))   # unit vector head -> aisle

def stripe_pts(yh):
    return (HEAD, yh), (HEAD + DEPTH, yh - DEPTH)

# ---- build module list ----
stalls = []   # (kind, y_start, y_end) along head line
y = Y0; i = 0
while True:
    if i == 0:   # north-end slot: its mouth sits in the entry drive, cars can't swing in -> striped gore
        stalls.append(("GORE", y, y + MOD)); y += MOD
    elif i == ADA_MODULE:
        if y + ADA_ALONG + AISLE_ALONG > Y_END: break
        stalls.append(("ADA", y, y + ADA_ALONG)); y += ADA_ALONG
        stalls.append(("AISLE", y, y + AISLE_ALONG)); y += AISLE_ALONG
    else:
        if y + MOD > Y_END: break
        stalls.append(("STD", y, y + MOD)); y += MOD
    i += 1
n_std = sum(1 for s in stalls if s[0] == "STD")
n_ada = sum(1 for s in stalls if s[0] == "ADA")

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

# limits of mill & resurface (approx, from owner's marked aerial on the calendar event)
limits = [(20, 20), (BX + 38, 20), (BX + 38, 41), (205, 41), (205, 66), (IX, 66), (IX, 222), (205, 222), (205, 247),
          (IX + 6, 250), (IX + 4, 296), (BX + 5, 300), (BX, BS), (BX, BN), (BW, BN), (BW, 178), (20, 178)]
poly(limits, fill=False, ec="#ff8c00", lw=1.6, ls="--")

# building
poly([(BW, BN), (BX, BN), (BX, BS), (BW, BS)], fc="#e9e9e9", ec="black", lw=1.2)
ax.text((BW + BX) / 2, (BN + BS) / 2, "BUILDING 3\n(EXISTING)\nUNITS 1194–1230\nNO CHANGE TO\nBUILDING OR USE",
        ha="center", va="center", fontsize=9, weight="bold", rotation=90)

# walkway (accessible route)
poly([(BX, BN), (HEAD, BN), (HEAD, BS), (BX, BS)], fc="#ffffff", ec=WHITE, lw=1.5, alpha=0.35, hatch="////")
line((HEAD, BN), (HEAD, BS), lw=2)

# stalls
first = stalls[1][1]; last = stalls[-1][2]
for kind, ya, yb in stalls:
    p1, q1 = stripe_pts(ya); p2, q2 = stripe_pts(yb)
    if kind == "STD":
        line(p1, q1); line(p2, q2)
        # wheel stop: 2 ft inside the stall end on the walkway side
        cx, cy = HEAD + 6.25 * d[0], (ya + yb) / 2 + 6.25 * d[1]
        n = (d[1], -d[0])
        line((cx - 3 * n[0], cy - 3 * n[1]), (cx + 3 * n[0], cy + 3 * n[1]), c=YEL, lw=3.2)
    elif kind == "ADA":
        poly([p1, q1, q2, p2], fc=BLUE, alpha=0.30, ec=BLUE, lw=2.6)
        mx, my = HEAD + DEPTH / 2, (ya + yb) / 2 - DEPTH / 2
        ax.text(mx, my, "♿", fontsize=17, color="white", ha="center", va="center", weight="bold",
                bbox=dict(boxstyle="square,pad=0.15", fc=BLUE, ec="white"))
        cx, cy = HEAD + 6.25 * d[0], (ya + yb) / 2 + 6.25 * d[1]
        n = (d[1], -d[0])
        line((cx - 3 * n[0], cy - 3 * n[1]), (cx + 3 * n[0], cy + 3 * n[1]), c=YEL, lw=3.2)
        ax.plot([HEAD - 1.2], [ya + 2], marker="s", ms=6, color=BLUE, mec="white")   # sign post
        ada_y = (ya, yb)
    elif kind == "GORE":
        line(p2, q2)
        poly([p1, q1, q2, p2], fc="none", ec=YEL, lw=1.8, hatch="\\\\\\\\")
        ax.text(HEAD + DEPTH / 2 + 0.5, (ya + yb) / 2 - DEPTH / 2, "GORE\nNO PARKING", fontsize=5.2, color="black",
                ha="center", va="center", rotation=45, weight="bold",
                bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.85))
    else:  # access aisle
        poly([p1, q1, q2, p2], fc="none", ec=BLUE, lw=2.2, hatch="xxxx")
        ax.text(HEAD + DEPTH / 2 + 0.5, (ya + yb) / 2 - DEPTH / 2, "NO\nPARKING", fontsize=5.5, color=BLUE,
                ha="center", va="center", rotation=45, weight="bold",
                bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.8))
line((HEAD + DEPTH, first - DEPTH), (HEAD + DEPTH, last - DEPTH), c=WHITE, lw=1, ls=":")

# one-way arrows in aisle
ax_x = (AISLE_EDGE + IX) / 2
for yy in (90, 150, 210):
    ax.add_patch(FancyArrow(ax_x, yy - 10, 0, 18, width=1.6, head_width=5, head_length=5, color="white", ec="black", lw=0.6))
txt(190, 53.5, "ENTER\n(ONE WAY IN)", 7.5, weight="bold")
txt(190, 234.5, "EXIT\n(ONE WAY OUT)", 7.5, weight="bold")
ax.add_patch(FancyArrow(205, 53.5, -22, 0, width=1.6, head_width=5, head_length=5, color="white", ec="black", lw=0.6))
ax.add_patch(FancyArrow(IX - 4, 234.5, 22, 0, width=1.6, head_width=5, head_length=5, color="white", ec="black", lw=0.6))

# existing structure in aisle (verify)

# dimensions (stacked across the lot at y=262)
yd = 268
for a, b, s in [(BX, HEAD, f"{WALK:.0f}'\nWALK"), (HEAD, AISLE_EDGE, f"{DEPTH:.1f}'\n45° STALL"),
                (AISLE_EDGE, IX, f"{IX-AISLE_EDGE:.1f}'\n1-WAY AISLE")]:
    ax.annotate("", (a, yd), (b, yd), arrowprops=dict(arrowstyle="<->", color="black", lw=0.8))
    txt((a + b) / 2, yd + 8, s, 5.8)
ax.annotate("", (BX, yd + 17), (IX, yd + 17), arrowprops=dict(arrowstyle="<->", color="black", lw=0.8))
txt((BX + IX) / 2, yd + 20.5, f"{IX-BX:.0f}' BLDG TO ISLAND (FIELD MEASURED)", 5.8)

txt((20 + BW) / 2, 100, "EXISTING DRIVE /\nLOADING AREA\n(UNIT DOORS)\nNO STALLS PROPOSED", 7)
txt(110, 26, "EXISTING DRIVE — NO STALLS", 6.5)
txt(213, 150, "EXIST.\nGRASS\nISLAND", 6.5)
txt(224, 290, "HEMINGWAY DR", 8, weight="bold", rotation=90)

# scale bar + north arrow
for k in range(4):
    ax.add_patch(Rectangle((6 + k * 10, 305), 10, 3, fc="black" if k % 2 == 0 else "white", ec="black", lw=0.6))
txt(26, 313, "0     10     20     30     40 FT", 6, bbox=None)
ax.annotate("N", xy=(14, 270), xytext=(14, 292), ha="center", fontsize=12, weight="bold",
            arrowprops=dict(arrowstyle="-|>", lw=2, color="black"))

# ---------------- right panel ----------------
R = fig.add_axes([0.51, 0.035, 0.475, 0.93]); R.axis("off"); R.set_xlim(0, 1); R.set_ylim(0, 1)
R.add_patch(Rectangle((0, 0), 1, 1, fill=False, lw=1.5))
R.text(0.03, 0.975, "PROPOSED PARKING LAYOUT", fontsize=18, weight="bold", va="top")
R.text(0.03, 0.925, "Commercial Square Condominium - Building 3" + chr(10) + "1194-1230 Hemingway Dr, Fort Myers, FL 33912" + chr(10) + "Mill & resurface existing lot", fontsize=11, va="top")
rows = [("Standard stalls (9' x 18', 45 deg)", n_std), ("Handicap stall (van accessible)", n_ada), ("TOTAL STALLS", n_std + n_ada)]
yy0 = 0.78
for k, (lab, v) in enumerate(rows):
    yy = yy0 - k * 0.055
    b = "bold" if k == 2 else "normal"
    R.text(0.05, yy, lab, fontsize=13, va="center", weight=b)
    R.text(0.62, yy, str(v), fontsize=15, va="center", weight="bold", ha="right")
R.plot([0.04, 0.64], [yy0 - 0.083, yy0 - 0.083], color="black", lw=1)
R.add_patch(Rectangle((0.03, yy0 - 0.145), 0.63, 0.18, fill=False, lw=1.2))
R.text(0.05, 0.52, "One-way traffic: enter at north drive, exit at south drive." + chr(10) + "Handicap stall in the middle of the row.", fontsize=10.5, va="top")
# legend
ly = 0.30
R.text(0.03, ly + 0.03, "LEGEND", fontsize=9, weight="bold")
items = [("#ffffff", "6\" white stripe", "line"), (BLUE, "Accessible space (blue outline)", "patch"),
         (YEL, "Concrete parking block", "line"), ("#ff8c00", "Limits of mill & resurface (approx.)", "dash"),
         ("#bbbbbb", f"{WALK:.0f}' striped walkway / accessible route", "hatch")]
for k, (c, s, t) in enumerate(items):
    yy = ly - k * 0.022
    if t == "line": R.plot([0.04, 0.08], [yy, yy], color=c, lw=3, path_effects=None, zorder=3); R.plot([0.04, 0.08], [yy, yy], color="black", lw=4.2, zorder=2)
    elif t == "dash": R.plot([0.04, 0.08], [yy, yy], color=c, lw=1.6, ls="--")
    elif t == "patch": R.add_patch(Rectangle((0.04, yy - 0.007), 0.04, 0.014, fc=c, alpha=0.35, ec=c, lw=2))
    else: R.add_patch(Rectangle((0.04, yy - 0.007), 0.04, 0.014, fc="white", ec="black", hatch="////", lw=0.6))
    R.text(0.095, yy, s, fontsize=7.5, va="center")
# title block
R.add_patch(Rectangle((0.52, 0.01), 0.47, 0.155, fill=False, lw=1))
R.text(0.535, 0.152, "PREPARED BY", fontsize=6.5, va="top", color="#555")
R.text(0.535, 0.135, "Paramount Asphalt & Sealcoating Corp.\nCGC 1539362  ·  (239) 348-0777", fontsize=8.5, va="top", weight="bold")
R.text(0.535, 0.085, f"OWNER: Commercial Square Condominium Assn.\nDATE: 11/30/2026      SCALE: 1\" = 30' (11x17)\n"
       f"SHEET 1 OF 1", fontsize=7.5, va="top")

fig.savefig(OUT + ".pdf"); fig.savefig(OUT + ".png", dpi=110)
print("std", n_std, "ada", n_ada, "depth", round(DEPTH, 2), "aisle", round(IX - AISLE_EDGE, 2), "span", stalls[0][1], stalls[-1][2])
