#!/usr/bin/env python3
"""Shop-made clamps for the spoilboard: dxf/*/06_CLAMPS_*.dxf (one sheet), cad/Cam_Clamp_print.stl / .step (3D print), docs/Clamps_Guide.pdf.
Sizes in mm. Run it after make_spoilboard.py. The 3D files need solidcraft-cli."""
import json, math, os, subprocess, sys, tempfile
import make_spoilboard as M
import make_guide as G
import make_workspaces as W
from make_guide import T, R, L, arrow, svg, table

k = 25.4; TH = M.THK * k; BIT = M.BIT_D * k
# ---- cam clamp
CAM_N, CAM_R, CAM_E = 4, 22.0, 3.0          # number, radius of the round end, pivot offset from its centre
TIP, TIP_R, R_UP, R_LOW = (105.0, -12.0), 9.0, 200.0, 90.0   # handle end; radii of the upper (convex) and lower (hollow) edge
PIVOT = (0.0, CAM_E)
HOLE, CB_D, CB_H = 7.0, 18.0, 8.0           # bolt hole; pocket for screw head + washer (wooden cam)
PRINT_T, PRINT_HOLE = 12.0, 6.8
WASHER, HEAD = 1.5, 6.35                    # 1/4-20 socket cap screw
SCREW = 38.1                                # 1-1/2" for both versions
# ---- the other parts
BAR_L, BAR_W, SLOT_A, SLOT_B, SLOT_WD = 130.0, 32.0, 38.0, 100.0, 7.0
WEDGE_L, WEDGE_A, WEDGE_B = 120.0, 15.0, 30.0
PACK_L, PACKS = 100.0, (10, 15, 20, 40)
GAP, EDGE = 20.0, 25.0
OVER = 0.25
# ---- full 4 x 4 ft sheet, bolted down through the sheet into the strips' clamp inserts (origin = datum, G54)
FS = 1219.2; FS_HOLE = 8.0; FS_KEEP = 20.0     # sheet; bolt hole; keep part outlines this far from a hole centre
FS_BOLT = {18: 44.45, 12: 38.1}                # sheet thickness -> 1/4-20 screw (1-3/4", 1-1/2")
g54 = lambda p: (p[0] * k - M.DATUM_X * k, p[1] * k - M.DATUM_Y * k)
FS_HOLES = [q for q in map(g54, M.holds) if FS_KEEP < q[0] < FS - FS_KEEP and FS_KEEP < q[1] < FS - FS_KEEP]
STRIP_SCREWS = [g54(q) for v in M.inserts.values() for q in v]
BOARD_HOLES = [(g54(q), M.DOG_D * k / 2) for q in M.dogs] + [(g54((x, y)), M.PIN_D * k / 2) for x in M.REG_X for y in M.REG_ROWS] + [(g54(q), M.PIN_D * k / 2) for q in M.EDGE_STOP + M.END_STOP + M.DATUM_PINS] + [(g54(q), M.INSERT_D * k / 2) for q in M.holds]
RAIL_Y = (M.RAIL_END - M.RAIL_D / 2 - M.DATUM_Y) * k; RAIL_BACK = (M.RAIL_END - M.DATUM_Y) * k      # middle and back edge of the rear rail
EDGE_SCREWS = [(x, 15) for x in (10, 200, 380, 560, 740, 930, 1209)] + [(x, RAIL_Y) for x in (105, 290, 470, 650, 840, 1025, 1110)] + [(x, y) for y in (270, 520, 770, 1090) for x in (10, 1209)]
FS_YMAX = (M.REACH_Y1 - M.DATUM_Y) * k         # furthest the bit's centre gets

def cam_outline():
    """[(x, y, bulge)] counter-clockwise, round end centred on 0,0, handle towards +X: four arcs that run smoothly into each other"""
    d = math.hypot(*TIP); at = math.atan2(TIP[1], TIP[0]); u = lambda a, r, c=(0, 0): (c[0] + r * math.cos(a), c[1] + r * math.sin(a))
    ang = lambda a, b: math.acos((a * a + d * d - b * b) / (2 * a * d))
    pu = u(at - ang(R_UP - CAM_R, R_UP - TIP_R), R_UP - CAM_R); pl = u(at - ang(R_LOW + CAM_R, R_LOW + TIP_R), R_LOW + CAM_R)
    a_up = math.atan2(-pu[1], -pu[0]); a_low = math.atan2(pl[1], pl[0]) % (2 * math.pi)
    t_up = math.atan2(TIP[1] - pu[1], TIP[0] - pu[0]); t_low = math.atan2(pl[1] - TIP[1], pl[0] - TIP[0])
    b1 = math.atan2(-pl[1], -pl[0]); b2 = math.atan2(TIP[1] - pl[1], TIP[0] - pl[0])
    seg = [(u(a_low, CAM_R), -((b1 - b2) % (2 * math.pi))), (u(t_low, TIP_R, TIP), (t_up - t_low) % (2 * math.pi)), (u(t_up, TIP_R, TIP), a_up - t_up), (u(a_up, CAM_R), (a_low - a_up) % (2 * math.pi))]
    return [(p[0], p[1], math.tan(s / 4)) for p, s in seg], math.degrees(a_up), math.degrees(a_low)

def flat(poly, step=3.0):
    """polyline with bulges -> plain points"""
    o = []
    for i, (x, y, b) in enumerate(poly):
        o.append((x, y)); x2, y2, _ = poly[(i + 1) % len(poly)]
        if not b: continue
        sw = 4 * math.atan(b); f = (1 - b * b) / (4 * b); cx, cy = (x + x2) / 2 - (y2 - y) * f, (y + y2) / 2 + (x2 - x) * f
        r = math.hypot(x - cx, y - cy); a = math.atan2(y - cy, x - cx); n = max(2, int(abs(math.degrees(sw)) / step))
        o += [(cx + r * math.cos(a + sw * j / n), cy + r * math.sin(a + sw * j / n)) for j in range(1, n)]
    return o

def reach_at(th):
    """distance from the pivot to a flat workpiece lying in direction th (degrees, cam frame), over the whole part"""
    a = math.radians(th); return max((x - PIVOT[0]) * math.cos(a) + (y - PIVOT[1]) * math.sin(a) for x, y in flat(cam_outline()[0], 0.5))
LOOSE, TIGHT = 100, 260
R_MIN, R_MAX = reach_at(LOOSE), reach_at(TIGHT); THROW = R_MAX - R_MIN

def bar():
    r = BAR_W / 2
    return [(r, 0, 0), (BAR_L - r, 0, 1), (BAR_L - r, BAR_W, 0), (r, BAR_W, 1)]
def slot():
    r = SLOT_WD / 2; c = BAR_W / 2
    return [(SLOT_A + r, c - r, 0), (SLOT_B - r, c - r, 1), (SLOT_B - r, c + r, 0), (SLOT_A + r, c + r, 1)]
def rect(w, h): return [(0, 0, 0), (w, 0, 0), (w, h, 0), (0, h, 0)]
WEDGE1 = [(0, 0, 0), (WEDGE_L, 0, 0), (WEDGE_L, WEDGE_A, 0), (0, WEDGE_B, 0)]
WEDGE2 = [(0, WEDGE_B - WEDGE_A, 0), (WEDGE_L, 0, 0), (WEDGE_L, WEDGE_B, 0), (0, WEDGE_B, 0)]

def layout():
    """parts on the sheet: [(name, outline, [(kind, geometry)])], (width, height)"""
    mv = lambda p, dx, dy: [(x + dx, y + dy, b) for x, y, b in p]
    cam = cam_outline()[0]; f = flat(cam, 1); cx0, cx1, cy0, cy1 = min(p[0] for p in f), max(p[0] for p in f), min(p[1] for p in f), max(p[1] for p in f)
    cw, ch = cx1 - cx0, cy1 - cy0; col = max(cw, BAR_L) + GAP; out = []; y = EDGE
    for r in range(2):
        for c in range(2):
            dx, dy = EDGE + c * col - cx0, y - cy0
            out.append(("cam clamp", mv(cam, dx, dy), [("CBORE", (dx + PIVOT[0], dy + PIVOT[1], CB_D)), ("HOLE", (dx + PIVOT[0], dy + PIVOT[1], HOLE))]))
        y += ch + GAP
    for r in range(2):
        for c in range(2): out.append(("clamp bar", mv(bar(), EDGE + c * col, y), [("SLOT", mv(slot(), EDGE + c * col, y))]))
        y += BAR_W + GAP
    lift = WEDGE_B + GAP - (WEDGE_B - WEDGE_A) + 1
    for c in range(2): out += [("wedge", mv(WEDGE1, EDGE + c * col, y), []), ("wedge", mv(WEDGE2, EDGE + c * col, y + lift), [])]
    y += lift + WEDGE_B + GAP
    for w in PACKS:
        for c in range(2): out.append((f"packer {w}", mv(rect(PACK_L, w), EDGE + c * col, y), []))
        y += w + GAP
    return out, (math.ceil(EDGE + col + cw + EDGE), math.ceil(y - GAP + EDGE))

PARTS, SHEET = layout()
LAY = {"CBORE": "CLAMP_1_HEAD_POCKET", "HOLE": "CLAMP_2_BOLT_HOLE", "SLOT": "CLAMP_3_SLOT", "OUT": "CLAMP_4_PROFILE_OUTSIDE"}

def checks():
    ok = True; o = []
    def c(t, good):
        nonlocal ok; ok &= bool(good); o.append(("ok   " if good else "FAIL ") + t)
    _, up, low = cam_outline()
    c(f"cam: round end is free from {up:.0f} to {low:.0f} deg, used {LOOSE} to {TIGHT}", up < LOOSE and low > TIGHT)
    c("cam: only the round end can touch the work in that range", all(abs(reach_at(t) - (CAM_R + CAM_E * math.cos(math.radians(t - 270)))) < 0.02 for t in range(LOOSE, TIGHT + 1, 5)))
    c(f"cam: reach {R_MIN:.1f} to {R_MAX:.1f} mm, throw {THROW:.1f} mm (packers step by 5)", THROW > 5.3)
    c(f"cam: steepest slope {math.degrees(math.asin(CAM_E / CAM_R)):.1f} deg: locks by itself when below about 10", CAM_E / CAM_R < 0.17)
    lo, hi = (v * k for v in M.stud_depth_limits())
    for n, g in (("wood", TH - CB_H), ("18 mm plywood", 18 - CB_H), ("print", PRINT_T)):
        d = SCREW - g - WASHER; c(f"{n} cam: 1-1/2 in screw ends {d:.1f} mm below the surface (allowed {lo:.1f} to {hi:.1f}); top of the screw {g + WASHER + HEAD:.1f} mm above the board", lo <= d <= hi and max(g + WASHER + HEAD, TH if n == "wood" else 18 if n[0] == "1" else 0) + 5 <= G.SAFE_TOP + .3)
    for t, l in FS_BOLT.items():
        d = l - t - WASHER; c(f"{t} mm sheet: {l:.1f} mm bolt ends {d:.1f} mm below the surface", lo <= d <= hi)
    c(f"4x4 sheet: {len(FS_HOLES)} bolt holes, all in reach and clear of the strip screws", len(FS_HOLES) == len(M.holds) and max(q[1] for q in FS_HOLES) < FS_YMAX and min(math.dist(a, b) for a in FS_HOLES for b in STRIP_SCREWS) > 20)
    far = min(min(math.dist(q, h) - r for h, r in BOARD_HOLES) for q in EDGE_SCREWS); met = min(math.dist(q, h) for q in EDGE_SCREWS for h in STRIP_SCREWS); sl = min(abs(q[0] - (t - M.DATUM_X) * k) - M.SLOT_W * k / 2 for q in EDGE_SCREWS for t in M.tracks)
    c(f"4x4 sheet: edge screws clear of holes by {far:.0f}, of metal screws by {met:.0f}, of slots by {sl:.0f} mm", far > 8 and met > 20 and sl > 8)
    c(f"holes wider than the bit: {HOLE}, {SLOT_WD}", min(HOLE, SLOT_WD) > BIT)
    fl = [flat(p, 4) for _, p, _ in PARTS]
    def dist(a, b):
        def ps(p, q, r):
            t = max(0, min(1, ((p[0]-q[0])*(r[0]-q[0]) + (p[1]-q[1])*(r[1]-q[1])) / ((r[0]-q[0])**2 + (r[1]-q[1])**2 or 1))); return math.hypot(p[0]-q[0]-t*(r[0]-q[0]), p[1]-q[1]-t*(r[1]-q[1]))
        return min(min(ps(p, b[i], b[(i+1) % len(b)]) for p in a for i in range(len(b))), min(ps(p, a[i], a[(i+1) % len(a)]) for p in b for i in range(len(a))))
    g = min(dist(a, b) for i, a in enumerate(fl) for b in fl[i+1:]); c(f"smallest gap between parts {g:.1f} mm (two bit widths + 5 = {2*BIT+5:.1f})", g >= 2 * BIT + 5)
    e = min(min(x, y, SHEET[0] - x, SHEET[1] - y) for f in fl for x, y in f); c(f"smallest distance to the sheet edge {e:.1f} mm", e >= EDGE - .1)
    return ok, o

def write_dxf():
    d = M.DXF(); q = lambda p: [(x / k, y / k, b) for x, y, b in p]
    d.rect(0, 0, SHEET[0] / k, SHEET[1] / k, "REF_STOCK_OUTLINE")
    for _, p, inner in PARTS:
        for kind, g in inner:
            if kind == "SLOT": d.poly(q(g), LAY[kind])
            else: d.circle((g[0] / k, g[1] / k), g[2] / k, LAY[kind])
        d.poly(q(p), LAY["OUT"])
    d.save(os.path.join(M.HERE, "dxf", "06_CLAMPS.dxf"))

def write_sheet_dxf():
    d = M.DXF(); q = lambda v: v / k
    d.rect(0, 0, q(FS), q(FS), "REF_SHEET_OUTLINE_4x4")
    for x, y in FS_HOLES: d.circle((q(x), q(y)), q(FS_HOLE), "SHEET_BOLT_HOLES")
    for x, y in FS_HOLES: d.circle((q(x), q(y)), q(2 * FS_KEEP), "REF_KEEP_PARTS_OUT")
    d.line((0, q(FS_YMAX)), (q(FS), q(FS_YMAX)), "REF_LAST_Y_FOR_BIT_CENTRE")
    for t in M.tracks: d.rect(t - M.DATUM_X - M.SLOT_W / 2, 0, M.SLOT_W, q(FS), "REF_NO_SCREWS_TRACK_SLOT")
    for x, y in STRIP_SCREWS:
        if 0 < x < FS and 0 < y < FS: d.circle((q(x), q(y)), M.CBORE_D, "REF_NO_SCREWS_STRIP_SCREW")
    for (x, y), r in BOARD_HOLES:
        if 0 < x < FS and 0 < y < FS and (x, y) not in FS_HOLES: d.circle((q(x), q(y)), q(2 * r), "REF_NO_SCREWS_HOLE")
    for x, y in EDGE_SCREWS: d.circle((q(x), q(y)), q(4), "REF_WOOD_SCREW_PLACES")
    d.save(os.path.join(M.HERE, "dxf", "07_SHEET_4x4_BOLT_HOLES.dxf"))

def write_3d():
    pts = [[round(x, 3), round(y, 3)] for x, y in flat(cam_outline()[0], 2)]
    cmd = [{"command": "sketch.create", "params": {"plane": "XY", "name": "CamProfile"}}, {"command": "sketch.line", "params": {"points": pts, "closed": True}},
           {"command": "sketch.circle.center", "params": {"center": list(PIVOT), "diameter": PRINT_HOLE}}, {"command": "sketch.finish", "params": {}},
           {"command": "solid.extrude", "params": {"sketch": "CamProfile", "distance": PRINT_T, "operation": "new", "body_name": "CamClamp", "name": "CamClamp"}}]
    t = tempfile.mkdtemp(prefix="clamp_"); s = os.path.join(t, "c.json"); json.dump({"commands": cmd}, open(s, "w"))
    for ext in ("stl", "step"):
        r = subprocess.run(["solidcraft-cli", "run", s, "--save", os.path.join(t, "c.sc"), "--quiet", "--out", os.path.join(M.HERE, "cad", "Cam_Clamp_print." + ext)], capture_output=True, text=True)
        print(ext, "rc", r.returncode, (r.stdout + r.stderr).strip()[-300:])

# ---------------------------------------------------------------- drawings
WOOD, STEEL = "#e2bd84", "#9aa0a6"
def poly(p, fill, st="#5a4029", sw=1.5, extra=""): return '<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in p) + f'" fill="{fill}" stroke="{st}" stroke-width="{sw}" {extra}/>'
def cam_at(px, py, s, turn, fill=WOOD, extra=""):
    """cam drawn with its pivot at px, py (page) and turned by turn degrees counter-clockwise"""
    c, n = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    f = [((x - PIVOT[0]), (y - PIVOT[1])) for x, y in flat(cam_outline()[0], 3)]
    return poly([(px + s * (x * c - y * n), py - s * (x * n + y * c)) for x, y in f], fill, extra=extra) + f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{HEAD*.75*s:.1f}" fill="{STEEL}" stroke="#222"/><circle cx="{px:.1f}" cy="{py:.1f}" r="{2.6*s:.1f}" fill="#333"/>'

def ill_which():
    return table("cl_which", "Which clamp for which job", [("Method", 20), ("Best for", 285), ("Holds", 545), ("Height above board", 720)],
        [("A  Cam clamps (this file)", "boards 6 mm and thicker,\nmany pieces of the same size", "sideways, into the\ndatum square", f"{max(TH, PRINT_T+WASHER+HEAD):.0f} mm"),
         ("B  Clamp bars (this file)", "pieces with room on top,\ndeep cuts", "down: strongest", "work + 40 mm or more"),
         ("C  Wedge pairs (this file)", "pushing from a bench dog,\nno screw needed", "sideways", f"{TH:.0f} mm"),
         ("D  Tape + CA glue", "thin sheet, small parts, cutting\nright around without tabs", "down, whole surface", "0"),
         ("E  Screws in the waste", "big sheets, warped boards", "down", "2 mm, or 0 if sunk"),
         ("F  Plastic brads", "sheets; the bit can hit them", "down", "0"),
         ("G  Fence of bench dogs", "long pieces, repeat work", "a stop, not a clamp", "depends on the dog"),
         ("H  Double-sided turner's tape", "templates, plastic, engraving", "down, light cuts", "0"),
         ("I  Bolts through the sheet\n    (parts 8 and 9)", "full 4 x 4 ft sheet, warped", "down: strongest", f"{WASHER+HEAD:.0f} mm above the sheet")],
        ["Two methods together work best: cams push the piece into the square, one bar or a strip of tape keeps it down."])

def ill_cam():
    s = 1.7; b = [T(20, 34, "How the cam clamp works (seen from above)", 21, weight="bold")]
    wx = 40; edge = 210
    for j, (th, name, col) in enumerate(((LOOSE, "1  loose", "#1f4e99"), (TIGHT, "2  tight", "#2e7d1e"))):
        oy = 60 + j * 0; ox = 20 + j * 480; px = ox + edge; r = reach_at(th); hy = 265
        b.append(R(ox + 10, 140, px - ox - 10 - R_MAX * s, 250, "#f6e7c8", "#333", 2)); b.append(T(ox + 24, 170, "workpiece", 15, weight="bold"))
        b.append(cam_at(px, hy, s, 180 - th)); b.append(T(ox + 10, 74, name, 18, weight="bold", fill=col))
        b.append(T(ox + 10, 96, f"round end reaches {r:.0f} mm", 14)); b.append(T(ox + 10, 114, "from the screw", 14))
    b.append(arrow(20 + 480 + 120, 265, 20 + 480 + 40, 265, "#2e7d1e", 5))
    b.append(T(20, 494, f"The screw sits {CAM_E:.0f} mm off the centre of the round end. Half a turn of the handle pushes {THROW:.0f} mm. It stays locked by friction.", 14.5))
    return svg("cl_cam", 980, 512, "".join(b))

def ill_side():
    s = 6; gx, gy = 40, 250; b = [T(20, 34, "The two versions, cut through at the screw", 21, weight="bold")]
    for j, (n, t, cb) in enumerate(((f"wood, {TH:.1f} mm", TH, CB_H), (f"3D print, {PRINT_T:.0f} mm", PRINT_T, 0))):
        x = gx + j * 480; c = x + 150; g = t - cb
        b.append(R(x, gy, 330, TH * s, G.MDF2, "#7a5a3a", 2)); b.append(R(x, gy + TH * s, 330, 60, G.BASEC, "#5a4029", 2)); b.append(T(x + 8, gy + 24, "strip", 14)); b.append(T(x + 8, gy + TH * s + 24, "base", 14, fill="#fff"))
        b.append(R(c - 24, gy + (TH - M.HOLD_INSERT_LEN * k) * s, 48, M.HOLD_INSERT_LEN * k * s, "#c9a227", "#6b5200", 1.5)); b.append(R(c - 24, gy + TH * s, 48, M.HOLD_RELIEF_DEPTH * k * s, "#fff", "#5a4029", 1))
        b.append(R(c - 21 * s, gy - t * s, 21 * s + 180 - 0, t * s, WOOD if cb else "#5b6470", "#333", 2)); 
        if cb: b.append(R(c - CB_D / 2 * s, gy - t * s, CB_D * s, cb * s, "#fff", "#333", 1.5))
        top = gy - g * s; b.append(R(c - 8 * s, top - WASHER * s, 16 * s, WASHER * s, "#ccc", "#222", 1)); b.append(R(c - 4.8 * s, top - (WASHER + HEAD) * s, 9.6 * s, HEAD * s, STEEL, "#222", 1.5))
        b.append(R(c - 3.2 * s, top - WASHER * s, 6.4 * s, SCREW * s, STEEL, "#222", 1.2)); b.append(T(x + 165, gy + TH * s + 88, n, 17, "middle", "bold"))
    b.append(T(gx + 200, gy + 80, "threaded insert", 13.5, weight="bold", fill="#6b5200"))
    b.append(T(20, gy + TH * s + 118, "Both use a 1/4-20 x 1-1/2\" (38 mm) socket cap screw and a washer, in any clamp insert of the strips.", 14.5))
    return svg("cl_side", 900, int(gy + TH * s + 134), "".join(b))

def ill_board():
    """two cams push left, two push to the front"""
    s = 0.62; X0 = 60; H = 560; Y0 = H + 60; X = lambda x: X0 + x * s; Y = lambda y: Y0 - y * s
    wd, ht = 1000, 850; b = [T(20, 34, "Four cams, one workpiece (seen from above)", 21, weight="bold"), R(X(0), Y(ht), wd * s, ht * s, G.MDF2, "#7a5a3a", 2, 'fill-opacity="0.55"')]
    for t in M.tracks:
        if t * k < wd: b.append(R(X(t * k - 5), Y(ht), 10 * s, ht * s, "#4a78b8", "none", 0, 'fill-opacity="0.75"'))
    for x, y in M.holds:
        if x * k < wd and y * k < ht: b.append(f'<circle cx="{X(x*k):.1f}" cy="{Y(y*k):.1f}" r="4.5" fill="#c9a227" stroke="#5a4500"/>')
    b.append(poly([(X(x * k), Y(y * k)) for x, y in M.square_poly()], "#2e8b57", "#14532d"))
    dx, dy = M.DATUM_X * k, M.DATUM_Y * k; ww, wh = 560, 450
    b.append(R(X(dx), Y(dy + wh), ww * s, wh * s, "#f6e7c8", "#333", 2)); b.append(T(X(dx + ww / 2), Y(dy + wh / 2), f"workpiece {ww} x {wh}", 17, "middle", "bold"))
    right = dx + ww; mid = reach_at(180)
    ins = sorted({round(x * k, 2) for x, _ in M.holds}); xp = min(x for x in ins if x >= right + R_MIN); need = xp - right - R_MIN; pk = [p for p in (0,) + tuple(range(10, 80, 5)) if xp - right - p <= R_MAX and xp - right - p >= R_MIN]
    p = pk[0]; ys = [y * k for x, y in M.holds if abs(x * k - xp) < 1 and dy + 40 < y * k < dy + wh - 20][:2]
    th = LOOSE + 0; gap = xp - right - p; th = min(range(LOOSE, TIGHT + 1), key=lambda a: abs(reach_at(a) - gap))
    for y in ys:
        if p: b.append(R(X(right), Y(y + 50), p * s, 100 * s, "#c98d4b", "#333", 1.2))
        b.append(cam_at(X(xp), Y(y), s, 180 - th))
    top = dy + wh; tr = [t * k for t in M.tracks if dx + 60 < t * k < right - 30]
    for t in (tr[0], tr[-1]):
        b.append(R(X(t - 50), Y(top + 15), 100 * s, 15 * s, "#c98d4b", "#333", 1.2)); b.append(cam_at(X(t), Y(top + 15 + mid), s, 270 - 180))
    b.append(arrow(X(right) - 12, Y(dy + 60), X(right) - 70, Y(dy + 60), "#c0392b", 4)); b.append(arrow(X(dx + 90), Y(top) + 12, X(dx + 90), Y(top) + 62, "#c0392b", 4))
    lx = X(wd) + 24
    for i, (c, t1, t2) in enumerate((("#2e8b57", "datum square", "the fixed side"), ("#c9a227", "clamp inserts", "every 183 mm in X, 203 mm in Y"), ("#4a78b8", "T-track slots", "cam slides to any Y"), (WOOD, "cam clamps", "2 push left, 2 push to the front"), ("#c98d4b", "packers", f"here {p} mm on the right"))):
        y = 96 + i * 56; b.append(R(lx, y - 14, 20, 20, c, "#333", 1)); b.append(T(lx + 30, y, t1, 15, weight="bold")); b.append(T(lx + 30, y + 19, t2, 13, fill="#444"))
    return svg("cl_board", 960, int(Y0 + 20), "".join(b))

def ill_sheet():
    s = 0.95; ox, oy = 30, 54; X = lambda x: ox + x * s; Y = lambda y: oy + (SHEET[1] - y) * s
    b = [T(20, 34, f"The sheet: {SHEET[0]} x {SHEET[1]} mm", 21, weight="bold"), R(X(0), Y(SHEET[1]), SHEET[0] * s, SHEET[1] * s, "#f6e7c8", "#333", 2)]
    for n, p, inner in PARTS:
        f = [(X(x), Y(y)) for x, y in flat(p, 4)]; b.append(poly(f, WOOD))
        for kind, g in inner:
            if kind == "SLOT": b.append(poly([(X(x), Y(y)) for x, y in flat(g, 10)], "#fff"))
            else: b.append(f'<circle cx="{X(g[0]):.1f}" cy="{Y(g[1]):.1f}" r="{g[2]/2*s:.1f}" fill="{"#8fc0ea" if kind == "CBORE" else "#fff"}" stroke="#333"/>')
        cx, cy = sum(q[0] for q in f) / len(f), sum(q[1] for q in f) / len(f)
        if n.startswith("packer"): b.append(T(X(EDGE + 50 if p[0][0] < 100 else p[0][0] + 50), cy + 4, n.split()[1], 11, "middle", "bold"))
    for x, y in ((9, 9), (SHEET[0] - 9, 9), (9, SHEET[1] - 9), (SHEET[0] - 9, SHEET[1] - 9)): b.append(f'<circle cx="{X(x)}" cy="{Y(y)}" r="5" fill="#444"/>')
    lx = X(SHEET[0]) + 30
    for i, (t1, t2) in enumerate(((f"{CAM_N} cam clamps", "for the clamp inserts or the T-track"), ("4 clamp bars", f"{BAR_L:.0f} x {BAR_W:.0f} mm, slot {SLOT_WD:.0f} mm"), ("2 wedge pairs", f"{WEDGE_L:.0f} mm long, 1 : 8"), ("2 sets of packers", "10, 15, 20, 40 mm: make 10 to 75 in steps of 5"), ("4 screws", "in the corners (dark dots)"))):
        b.append(T(lx, 90 + i * 62, t1, 16, weight="bold")); b.append(T(lx, 110 + i * 62, t2, 13.5, fill="#444"))
    return svg("cl_sheet", 760, int(Y(0) + 16), "".join(b))

def ill_paths():
    g = lambda v: f"{v:.2f}".rstrip("0").rstrip(".")
    pts = [q for _, p, _ in PARTS for q in flat(p, 2)]; r = BIT / 2
    rg = f"X {min(q[0] for q in pts)-r:.0f} to {max(q[0] for q in pts)+r:.0f}, Y {min(q[1] for q in pts)-r:.0f} to {max(q[1] for q in pts)+r:.0f}"
    return table("cl_paths", "Four toolpaths, all with the 1/4\" end mill (mm)", [("Name it", 20), ("Layer", 205), ("Toolpath", 465), ("Start", 625), ("Cut", 685), ("Lowest Z, BOTTOM / TOP", 755)],
        [("1 Head pockets", LAY["CBORE"], "Pocket", "0", g(CB_H), f"{TH-CB_H:.2f} / -{CB_H:g}"),
         ("2 Bolt holes", LAY["HOLE"], "Pocket", g(CB_H), g(TH + OVER - CB_H), f"-{OVER} / -{TH+OVER:.2f}"),
         ("3 Slots", LAY["SLOT"], "Pocket", "0", g(TH + OVER), f"-{OVER} / -{TH+OVER:.2f}"),
         ("4 Outlines", LAY["OUT"], "Profile, Outside,\n3 tabs per part", "0", g(TH + OVER), f"-{OVER} / -{TH+OVER:.2f}")],
        [f"For {TH:.2f} mm material. Yours differs? Cut = your thickness + {OVER} (bolt holes: your thickness - {CB_H - OVER:g}).", f"Whole job stays within {rg}."])

def ill_bars():
    s = 3.2; gy = 230; b = [T(20, 34, "Clamp bar and wedge pair", 21, weight="bold")]
    b.append(T(40, 66, "B  Clamp bar (from the side)", 16, weight="bold")); b.append(R(40, gy, 420, 40, G.MDF2, "#7a5a3a", 2)); b.append(R(270, gy - 18 * s, 190, 18 * s, "#f6e7c8", "#333", 2)); b.append(T(400, gy - 22, "work", 15, "middle", "bold"))
    b.append(R(60, gy - 20 * s, 34, 20 * s, "#c98d4b", "#333", 1.5)); b.append(T(100, gy - 22, "packer 20 on edge", 13)); y1, y2 = gy - 20 * s, gy - 18 * s
    b.append(poly([(56, y1), (310, y2), (310, y2 - 40), (56, y1 - 40)], WOOD)); b.append(R(232, y2 - 68, 12, 100 + 68, STEEL, "#222", 1.2)); b.append(R(218, y2 - 48, 40, 7, "#ccc", "#222", 1)); b.append(R(212, y2 - 70, 52, 20, "#2e6fb2", "#123", 1.5, 'rx="5"'))
    b.append(T(40, gy + 64, "Heel as high as the work or a little higher.", 13.5)); b.append(T(40, gy + 83, "Stud close to the work, knob hand tight.", 13.5))
    ox = 540; b.append(T(ox, 66, "C  Wedge pair (from above)", 16, weight="bold")); b.append(R(ox, 90, 150, 190, "#f6e7c8", "#333", 2)); b.append(T(ox + 75, 190, "work", 15, "middle", "bold"))
    q = 1.5; mvp = lambda p, dx, dy: [(ox + dx + y * q, dy + x * q) for x, y, _ in p]
    b.append(poly(mvp(WEDGE1, 150, 95), WOOD)); b.append(poly([(x + WEDGE_A * q, y + 14) for x, y in mvp(WEDGE2, 150, 95)], "#cfa566"))
    xr = ox + 150 + (WEDGE_A + WEDGE_B) * q; dd = M.DOG_D * k * q / 2; b.append(f'<circle cx="{xr+dd:.1f}" cy="185" r="{dd:.1f}" fill="#d9b23c" stroke="#6b5200" stroke-width="1.5"/>'); b.append(T(xr + 2 * dd + 8, 190, "bench dog", 14, weight="bold"))
    b.append(arrow(xr - 18, 330, xr - 18, 300, "#c0392b", 4)); b.append(T(xr - 4, 326, "tap here", 13.5, weight="bold", fill="#c0392b"))
    return svg("cl_bars", 960, 346, "".join(b))

def ill_fs_top():
    s = 0.45; ox, oy = 50, 60; X = lambda x: ox + x * s; Y = lambda y: oy + (FS - y) * s
    b = [T(20, 34, "A 4 x 4 ft sheet on the board (seen from above, G54)", 21, weight="bold"), R(X(0), Y(FS), FS * s, FS * s, "#f6e7c8", "#333", 2)]
    b.append(R(X(0), Y(FS), FS * s, (FS - FS_YMAX) * s, "#c0392b", "none", 0, 'fill-opacity="0.45"'))
    for t in M.tracks: b.append(R(X((t - M.DATUM_X - M.SLOT_W / 2) * k), Y(FS), M.SLOT_W * k * s, FS * s, "#4a78b8", "none", 0, 'fill-opacity="0.35"'))
    for x, y in STRIP_SCREWS:
        if 0 < x < FS and 0 < y < FS: b.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="3" fill="none" stroke="#777"/>')
    xs = sorted({round(q[0], 1) for q in FS_HOLES}); ys = sorted({round(q[1], 1) for q in FS_HOLES}); mx, my = xs[len(xs) // 2], ys[len(ys) // 2]
    for x, y in FS_HOLES: b.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="6" fill="#c9a227" stroke="#4a3a00" stroke-width="1.5"/>')
    b.append(f'<circle cx="{X(mx):.1f}" cy="{Y(my):.1f}" r="13" fill="none" stroke="#c0392b" stroke-width="3"/>')
    for x, y in EDGE_SCREWS: b.append(L(X(x) - 5, Y(y) - 5, X(x) + 5, Y(y) + 5, "#111", 2, "0")); b.append(L(X(x) - 5, Y(y) + 5, X(x) + 5, Y(y) - 5, "#111", 2, "0"))
    for x in xs: b.append(T(X(x), Y(0) + 18, f"{x:.0f}", 13, "middle", "bold"))
    for y in ys: b.append(T(X(0) - 6, Y(y) + 5, f"{y:.0f}", 13, "end", "bold"))
    b.append(T(X(FS / 2), Y(0) + 38, "FRONT.  Numbers = mm from the sheet's front-left corner (the datum)", 13.5, "middle", fill="#444"))
    lx = X(FS) + 30; dot = lambda y, f, st: f'<circle cx="{lx+10}" cy="{y-5}" r="7" fill="{f}" stroke="{st}" stroke-width="2"/>'
    for i, (m, t1, t2) in enumerate(((lambda y: dot(y, "#c9a227", "#4a3a00"), f"{len(FS_HOLES)} bolt places", "over the clamp inserts; use what you need"), (lambda y: dot(y, "none", "#c0392b"), "start here", "then work outwards"),
        (lambda y: L(lx + 4, y - 11, lx + 16, y + 1, "#111", 2, "0") + L(lx + 4, y + 1, lx + 16, y - 11, "#111", 2, "0"), "wood screws", "edges and rear rail, in the waste"), (lambda y: R(lx, y - 15, 20, 20, "#4a78b8", "none", 0, 'fill-opacity="0.35"'), "T-track slots", "no wood screws here"),
        (lambda y: f'<circle cx="{lx+10}" cy="{y-5}" r="4" fill="none" stroke="#777"/>', "strip screws", "metal: no wood screws here"), (lambda y: R(lx, y - 15, 20, 20, "#c0392b", "none", 0, 'fill-opacity="0.45"'), "out of reach", f"the bit's centre stops at Y {FS_YMAX:.0f}"))):
        y = 100 + i * 58; b.append(m(y)); b.append(T(lx + 32, y, t1, 15, weight="bold")); b.append(T(lx + 32, y + 19, t2, 13, fill="#444"))
    return svg("cl_fs_top", 960, int(Y(0) + 52), "".join(b))

def ill_fs_side():
    gx, W_ = 40, 860; b = [T(20, 34, "Hump down, then pull it flat from the middle outwards", 21, weight="bold")]
    def board(y): return R(gx, y, W_, 34, G.MDF2, "#7a5a3a", 2) + T(gx + 10, y + 22, "strips", 13)
    def sheet(y, h): return f'<path d="M{gx+20},{y-h-18} Q{gx+W_/2},{y+h-18} {gx+W_-20},{y-h-18} L{gx+W_-20},{y-h} Q{gx+W_/2},{y+h} {gx+20},{y-h} Z" fill="#f6e7c8" stroke="#333" stroke-width="2"/>'
    y = 130; b += [sheet(y, 26), board(y), T(gx, 70, "1  Before", 16, weight="bold"), T(gx + 110, 70, "middle touches the board, corners stand up", 14)]
    b.append(arrow(gx + W_ / 2, 70, gx + W_ / 2, 106, "#c0392b", 4))
    y = 290; b += [T(gx, 222, "2  After", 16, weight="bold"), T(gx + 110, 222, "bolts in the clamp inserts, wood screws at the edges", 14), R(gx + 20, y - 18, W_ - 40, 18, "#f6e7c8", "#333", 2), board(y)]
    for i, x in enumerate((-2, -1, 0, 1, 2)):
        cx = gx + W_ / 2 + x * 150; b.append(R(cx - 11, y + 13, 22, 21, "#c9a227", "#6b5200", 1)); b.append(R(cx - 4, y - 20, 8, 50, STEEL, "#222", 1)); b.append(R(cx - 13, y - 22, 26, 4, "#ccc", "#222", 1)); b.append(R(cx - 8, y - 33, 16, 11, STEEL, "#222", 1.2)); b.append(T(cx + 20, y - 26, str((4, 2, 1, 3, 5)[i]), 15, weight="bold", fill="#c0392b"))
    for x in (gx + 34, gx + W_ - 40): b.append(R(x, y - 20, 5, 34, "#555", "#111", 1))
    b.append(T(gx, y + 62, f"Bolt heads stand {WASHER + HEAD:.0f} mm above the sheet. Red numbers = tightening order.", 14))
    return svg("cl_fs_side", 940, y + 78, "".join(b))

def pages():
    return [
    ("1", "Which clamp to use", ill_which(),
     ["Start with the datum square and the cams: the piece is in the right place and held in one move.",
      "Cams and wedges push sideways only. If the bit pulls the work up (upcut bit, deep cut, thin sheet), add something that holds down: a bar, tape or screws in the waste.",
      "Cutting a part right out of the board? Hold the part AND the waste, or use tabs.",
      "Tape + CA glue: blue masking tape on the board and on the work, rubbed down hard, thin lines of CA glue between the two tapes, press 30 seconds. It peels off clean."],
     [f"Travel height: workpiece + Safe Z must be {G.SAFE_TOP} mm or more with the square, cams or wedges on the bed (Build Guide Step 18 (9)). For clamp bars: 5 mm above the top of the knob or stud."]),
    ("2", "Cam clamp: how it works", ill_cam(),
     ["Put the screw in so loosely that the cam still turns. Turn the handle so the round end is at its nearest point (picture 1).",
      "The cam must be 1 to 4 mm away from the work, or from the packer in front of it.",
      "Swing the handle until it grips firmly (picture 2 is the end of its travel). Firm, not hard: thin boards bow upwards.",
      "Now tighten the screw. That locks the handle so vibration cannot open it.",
      "To release: loosen the screw, swing the handle back."],
     ["Always put a packer or a strip of scrap between the cam and the work. The turning cam then cannot push the piece along or dent its edge.",
      "Reached the end of the travel and still loose? Use the next thicker packer."]),
    ("3", "Where to put the four cams", ill_board(),
     ["Push the work into the datum square by hand.",
      f"To push LEFT: use the clamp inserts beside the work. They are in fixed places, so fill the gap with packers until the cam is 1 to 4 mm away. The round end reaches {R_MIN:.0f} to {R_MAX:.0f} mm from the screw.",
      "To push TO THE FRONT: use a T-bolt in a T-track slot behind the work. It slides, so you only need one thin packer.",
      "Tighten one of the left-pushing cams lightly, then the front-pushing ones, then all of them firmly.",
      "Check with a slip of paper that the work touches both inside edges of the square."],
     ["Small piece? Two cams are enough: one from the right, one from the back.", "Turn the handles so they point away from the cut. Click Outline before Start."]),
    ("4", "Two ways to make the cams", ill_side(),
     [f"Wood: 3/4\" birch plywood or hardwood. MDF works, but its edge gets crushed after a while. The {CB_H:.0f} mm pocket hides the screw head and washer.",
      f"3D print: cad/Cam_Clamp_print.stl, {PRINT_T:.0f} mm thick, print 4. PETG or ASA, lying flat, 5 walls, 40 % infill, no supports. It can be used either side up.",
      "In a clamp insert: 1/4-20 x 1-1/2\" (38 mm) socket cap screw + 1/4\" washer. Not longer: it would hit the bottom of the hole in the base.",
      "In a T-track slot: 1/4-20 T-bolt for your track, 45 to 50 mm long, washer and lock nut on top. It should end just above the nut."],
     ["Round the handle's edges with sandpaper or a 3 mm roundover. Leave the round end square and smooth.",
      "Needed for 4 cams: 4 screws 1/4-20 x 1-1/2\", 2 T-bolts, 2 lock nuts, 4 washers."]),
    ("5", "The sheet with all the clamps", ill_sheet(),
     [f"Material: 3/4\" (18 to 19.5 mm) plywood, at least {SHEET[0]} x {SHEET[1]} mm.",
      "File > Open dxf/mm/06_CLAMPS_mm.dxf. Set up the job as in Build Guide Step 18: your measured thickness, Z Zero Position = Machine Bed, start position X 0, Y 0, Z gap 10 mm.",
      "Only want the cams? Select the other parts and delete them.",
      "Screw the sheet down at the four dark dots."],
     []),
    ("6", "Toolpaths for the sheet", ill_paths(),
     ["Make the four toolpaths in this order. For each one: right-click the layer > Select Layer Vectors, choose Pocket or Profile, type the numbers, Calculate.",
      "Bolt holes start at the bottom of the head pocket: Start 8, not 0. Never select head pockets and bolt holes together.",
      f"Bit settings as always: pass {G.END_PASS} mm, {G.END_RPM} rpm, {G.END_FEED} mm/min, plunge {G.END_PLUNGE} mm/min.",
      "Tabs: 3 per part, 10 x 3 mm. On the cams put them on the handle, not on the round end. On the long thin packers put them on the ends and one side.",
      "Save four files with the Grbl (mm) post. Run them in G55: X and Y zero on the sheet's front-left corner, Z zero on the spoilboard."],
     ["The sheet is cut on the spoilboard without the datum square. Take the square off first."]),
    ("7", "Clamp bars, wedges and packers", ill_bars(),
     ["B  Clamp bar: a stud in a clamp insert (work thickness + about 60 mm long, at least 10 turns in), or a T-bolt in a slot. Bar over it, heel on a packer, washer and knob.",
      "The nose lies 10 to 15 mm on the work. Use at least two bars, on opposite sides.",
      "C  Wedge pair: the bench dog must be 40 to 50 mm away from the work (fill a wider gap with packers). Lay the two wedges between them, thin end against thick end, and tap one in with a mallet.",
      "Packers lie flat beside the cams, or stand on edge as a heel for the bars: 10, 15, 20 or 40 mm high."],
     ["Mark the width on each packer. Seal plywood edges with sanding sealer, so they slide well.",
      "Bars and knobs stand high. Set Safe Z for them and look at the preview: no path may cross a clamp."]),
    ("8", "A warped 4 x 4 ft sheet: hold it down", ill_fs_top(),
     ["Cams are wrong here: pushing from the side makes the hump bigger, and there is no room beside the sheet. Bolt it down into the clamp inserts of the strips.",
      "Rocks more than about 10 mm before you fasten it? Cut it into smaller pieces, or take a flatter sheet.",
      "Vacuum the board. Lay the sheet hump DOWN and push it into the datum square.",
      "Press it flat along the edges and fasten it with wood screws at the crosses: #8 x 1-1/4\" (32 mm) for 18 mm plywood, #8 x 1\" (25 mm) for 12 mm. Only in the waste, never over a slot, a hole or a strip screw. The crosses are on the DXF too: REF_WOOD_SCREW_PLACES.",
      f"End your parts at Y {math.floor(FS_YMAX - BIT):.0f}: the machine cannot reach the last {FS - FS_YMAX:.0f} mm at the back."],
     [f"The sheet sticks out {FS - RAIL_BACK:.0f} mm behind the rear rail. That is fine; the back row of screws goes into the middle of the rail, {FS - RAIL_Y:.0f} mm from the sheet's back edge."]),
    ("9", "The bolt holes: let the machine drill them", ill_fs_side(),
     ["File > Open dxf/mm/07_SHEET_4x4_BOLT_HOLES_mm.dxf: 1219.2 x 1219.2 mm, your sheet's thickness, bottom-left, Z Zero Position = Machine Bed. Import your own drawing into this job.",
      f"Delete the bolt holes you cannot use. Every one you keep must lie in the waste, with your cut lines at least {FS_KEEP:.0f} mm from its centre (circles on REF_KEEP_PARTS_OUT). Keep one near the middle.",
      "Material Setup > Set...: Safe Z 25 mm (sheet not flat yet), start position X 50, Y 50, Z gap 25 mm.",
      f"Layer SHEET_BOLT_HOLES: Pocket, start 0, cut = thickness + {OVER} mm, 1/4\" end mill. Save it as its own file. Run it in G54, Z zero on the spoilboard.",
      f"Bit up, spindle off. 1/4-20 screws with washers, middle first, then outwards: 1-3/4\" (44 mm) long for 18 mm plywood, 1-1/2\" (38 mm) for 12 mm. Snug, not hard.",
      "Press all over the sheet. Moves or clicks? One more screw there. Then take the datum square off: G54 stays.",
      "Now run your own toolpaths: compression or downcut bit, small inside cuts first, big outlines last, with tabs. Safe Z at least 15 mm."],
     ["No waste in the middle? Use tape + CA glue there, only for a slight warp.",
      "V-carving and shallow pockets follow the warp that is left: put extra screws near them."]),
    ]

if __name__ == "__main__":
    ok, o = checks(); print("\n".join(o)); print("CLAMP CHECKS PASS" if ok else "CLAMP CHECKS FAILED")
    if not ok: sys.exit(1)
    write_dxf(); write_sheet_dxf()
    if "--no3d" not in sys.argv: write_3d()
    st = pages(); W.write_pdf("Clamps_Guide.pdf", W.render(st, "AltMill MK2 4x4 - clamps"), [(f"{s[0]} - {s[1]}", i + 1) for i, s in enumerate(st)])
