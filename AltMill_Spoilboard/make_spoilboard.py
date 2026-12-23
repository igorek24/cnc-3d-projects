#!/usr/bin/env python3
"""AltMill MK2 4x4 two-layer spoilboard - parametric project generator.

Edit the PARAMETERS block, then run:   python3 make_spoilboard.py
Writes dxf/*.dxf, svg/*.svg, images/*.png, docs/*.pdf|md|csv (needs rsvg-convert
for PNG/PDF). Standard library only. All dimensions are INCHES.

Coordinate frame (same in every file):
  origin = front-left corner of the BASE layer (call it work offset G57)
  +X to the right, +Y toward the back of the machine, Z up.
  DATUM (your everyday VCarve X0/Y0, work offset G54) = (DATUM_X, DATUM_Y).
"""
import math, os, subprocess, csv

# ----------------------------------------------------------------- PARAMETERS
BED_W      = 51.75    # base width  (Sienci official 4x4 wasteboard width)
BASE_D     = 1472 / 25.4   # base depth: front face of crossbeam 1 to back face of crossbeam 5
                           # (stock wasteboard stops ~150 mm short of beam 5; measured in Sienci's Onshape CAD)
CROSSBEAMS_MM = [(0, 75), (354, 428), (708, 783), (1063, 1137), (1397, 1472)]  # measured, from base front edge
SEAM_Y     = 745.5 / 25.4  # base seam on the CENTRE of crossbeam 3 -> two ~50/50 halves
THK        = 19.45 / 25.4   # MDF thickness: US "3/4 in" MDF is typically ~19.45 mm. Measure your sheet.
TOP_W      = 50.0     # top layer width = Sienci's surfacing width (official 50" recess)
N_TRACKS   = 6
TRACK_W    = 0.75     # MEASURE your T-track: overall width
TRACK_H    = 0.375    # MEASURE: overall height (dado depth)
SLOT_W     = 0.375    # MEASURE: width of the opening at the top of the track
STRIP_L    = 48.0     # = T-track length
EDGE_W     = 195 / 25.4   # MEASURE: S1 and S7 are cut wider than the others so they reach out to the base edges (0 = same as the others)
DADO_CLR   = 0.010    # extra dado width
DATUM_X, DATUM_Y = 50 / 25.4, 50 / 25.4    # DATUM = 50 mm in from the base's left and front edges
INSERT_D   = 0.359    # 23/64" hole for 1/4-20 soft-wood insert (E-Z Lok spec) - test in scrap
INSERT_LEN = 19.8 / 25.4     # total length of the base inserts (flanged). Longer than the base is thick, so:
THRU_OVER = 1.0 / 25.4      # top job: through-holes go this far past the strip (strip thickness varies). Lands in the empty insert recess: base inserts go in AFTER the top job
INSERT_DEPTH = THK + 0.01    # base insert holes are cut RIGHT THROUGH, and every insert row must be clear of the crossbeams
INSERT_BEAM_CLR = 15 / 25.4  # minimum gap between an insert hole and a crossbeam edge
OLD_INSERT_ROWS = [17.0, 30.0, 43.0]   # rows already cut 14 mm deep in this base, on top of crossbeams: left unused
INSERT_FLANGE_D = 12 / 25.4      # recess for the lip of a flanged insert (measure your flange: recess = flange + about 0.5 mm)
INSERT_FLANGE_DEPTH = 2 / 25.4   # the lip sits this far down, below the base top
THRU_D     = 0.281    # 9/32 clearance for 1/4-20
HEAD_D     = 12.4 / 25.4   # MEASURED head diameter of your 1/4-20 x 5/8" low-head socket screws
CBORE_D    = 13.5 / 25.4   # counterbore = head + about 1 mm, so the head drops in even if a strip has shifted a little
CBORE_DEPTH= 0.50
HEAD_H     = 2.7 / 25.4   # MEASURED head height of the low-head screws (a standard socket head is 0.25 high)
WEAR_MIN   = 0.125    # replace a strip when this much is left above the screw heads
INSERT_DX  = 2.25     # inserts at strip centre +/- this
INSERT_ROWS= [4.0, 460 / 25.4, 840 / 25.4, 1175 / 25.4]   # all in the open spans between crossbeams
PIN_D      = 0.377    # 3/8 dowel pins, snug
DOG_D      = 0.755    # 3/4" bench/CNC dogs (use 0.790 for 20 mm dogs)
DOG_ROWS   = [6.0, 14.0, 22.0, 30.0, 38.0, 46.0]   # on each strip centreline
HOLD_ROWS  = [10.0, 18.0, 26.0, 34.0, 42.0]        # clamp inserts IN THE STRIP, driven from the underside
HOLD_RELIEF_D = 0.3125     # relief hole in the base under each clamp insert (stud run-out)
HOLD_RELIEF_DEPTH = 0.375
HOLD_INSERT_LEN = 13 / 25.4   # strip clamp inserts: FLUSH (no lip), this long at most
STUD_MIN_TURNS = 10           # 1/4-20 = 20 threads per inch: 10 turns = 12.7 mm of thread in the insert
def stud_depth_limits():
    """how far a clamp stud may reach below the work surface (min, max, inches): min = into the insert by 10 turns, max = 1 mm short of the relief-hole bottom"""
    return (THK - HOLD_INSERT_LEN + STUD_MIN_TURNS / 20, THK + HOLD_RELIEF_DEPTH - 1 / 25.4)
GRID_MINOR = 25 / 25.4     # engraved grid: a line every 25 mm, measured from the DATUM
GRID_MAJOR = 100 / 25.4    # deeper line every 100 mm
GRID_DEPTH = (0.5, 1.0)    # engraving depth, mm: minor, major lines (60 degree V-bit: 0.58 / 1.15 mm wide)
GRID_RPM, GRID_FEED, GRID_PLUNGE, GRID_SAFE = 18000, 2500, 600, 2.0   # V-bit engraving: rpm, mm/min, mm/min, lift between lines (mm)
GRID_MINOR_L = f"GRID_MINOR_{GRID_MINOR*25.4:.0f}mm"; GRID_MAJOR_L = f"GRID_MAJOR_{GRID_MAJOR*25.4:.0f}mm"; GRID_BORDER_L = GRID_MAJOR_L   # border shares the major layer: same depth, same toolpath, never hidden on its own   # DXF layer names
SHIFT      = 48.0     # tiling shift for 8-ft sheets (pins Y_a -> Y_a+SHIFT)
REG_X      = [DATUM_X + 1.0, DATUM_X + 47.0]   # sheet registration columns (1" inside a 48" sheet lying against the edge stops)
REG_ROW0   = 0.5                         # first registration row; REG_ROW0 + SHIFT must still be in reach
REG_ROWS   = [REG_ROW0 + 2 * k for k in range(24)] + [REG_ROW0 + SHIFT]   # 0.5..46.5 in strips, 48.5 in the rear rail
EDGE_STOP  = [(DATUM_X - PIN_D/2, y) for y in (16.0, 32.0, 44.0)]  # pin edge = the DATUM X line
END_STOP_K = (1, 5)                     # END STOP pins sit in the rear rail behind these strips (0 = S1); filled in below
DATUM_PINS = [(1.5, 5.0), (1.5, 9.0), (5.0, 1.5), (9.0, 1.5)]
SQUARE_LEG = 13.0; SQUARE_IN = 1.0      # datum square: legs X/Y 1..13, 1" wide
SQUARE_NOTCH = 10 / 25.4   # diameter of the round relief centred on the square's inside corner, so a sharp stock corner seats
KERF       = 0.125
SHEET      = (97.0, 49.0)    # retail 3/4" MDF "4x8" usually measures 49 x 97
TRAVEL_X   = (1260 - 1.5) / 25.4   # THIS machine: $130 = 1260 mm less the 1.5 mm homing pull-off, which grblHAL takes off the far end (Sienci drawing: 1265 mm)
TRAVEL_Y   = (1248 - 1.5) / 25.4   # THIS machine: $131 = 1248 mm less the pull-off; jogged to the front limit it reads machine Y -1246.50 (Sienci drawing: 1251 mm; 42.8" with ATC rack)
TRAVEL_Z   = 6.35     # same drawing: Z max travel 6.35" (161 mm); yours = $132/25.4
GANTRY_CLEAR = 6.25   # same drawing: clearance under the gantry, measured from the crossbeam tops
REACH_X0   = 31.837 / 25.4 # this machine: G54 was zeroed on a cross 50 mm in from the base edges and reads X 18.163 mm (machine); left limit = machine X 0 -> 50 - 18.163 mm from the base's left edge
REACH_Y0   = (1251.666 - 1246.5) / 25.4  # MEASURED: front limit = machine Y -1246.50; base front edge = G54 Y (-1201.666) - 50 = machine Y -1251.666
REACH_MEASURED = True       # False = REACH_X0/Y0 are still estimates scaled off Sienci's drawing
G57_MACHINE_MM = (18.163 - 50, -1201.666 - 50)   # this machine's base corner in machine mm: G54 read with $# on 2026-12-16 (18.163, -1201.666), zeroed on a cross 50 x 50 mm in; None if unknown
G54_MACHINE_MM = (G57_MACHINE_MM[0] + DATUM_X * 25.4, G57_MACHINE_MM[1] + DATUM_Y * 25.4) if G57_MACHINE_MM else None   # the DATUM in machine mm
                      # (defaults are scaled off Sienci's drawing, +/-0.2": replace them with your readings)
SURF_BITS  = [1.5, 1.0]   # surfacing bits on hand (cutting diameter). Files are written for each; the first is the one the text assumes
SURF_D     = SURF_BITS[0]
BIT_D      = 0.25     # 1/4" end mill for profiles/pockets
NEST_GAP   = 0.30     # gap between nested strip outlines (> bit)
CAP_ROW    = 0.75     # rear-rail inserts this far behind the strip ends (must stay inside the Y reach)
RAIL_D     = 1.5      # REAR RAIL depth (front-to-back): the full-height piece behind the strips. Keep it inside the surfacing reach
FILLER_THK = 0.5      # optional FILLER behind the rail: thinner than the top layer, so it never needs surfacing
SURF_STEP  = 0.50     # surfacing stepover as a fraction of the bit diameter
SURF_FEED  = 5000     # surfacing feed, mm/min (Sienci runs their 22 mm bit at up to 8000)
def surf_rpm(d): return 18000 if d <= 1.0 else 16000   # check the max rpm marked on your bit
SURF_EDGE  = 0.04     # the ready-made surfacing G-code keeps the bit centre this far inside the travel limits
SURF_BASE_DEPTH = 0.020   # one-time skim of the base
SURF_TOP_DEPTH  = 0.016   # each skim of the strips (0.4 mm)
DADO_REAR_EXT = 0.20  # dado runs this far past the track end: clears the bit-radius corners + track length tolerance
DADO_FRONT_EXT = 0.15 # dado vector runs this far in front of the base edge (if reachable) so the front corners come out square
FRAME_IN_W = 51.93    # clear width between the Y rails (Sienci drawing)
CB_HOLE_X_FRAME = [0.89 + d for p in range(6) for d in (8.73 * p, 8.73 * p + 6.5)]  # 12 factory screw holes per crossbeam
CB_HOLE_EDGE = 0.37   # hole row is this far inside one edge of each crossbeam (scaled off the drawing - verify)
CB_SCREW_D = 0.17
# ----------------------------------------------------------------------------

D_TOTAL = BASE_D
BASE_FRONT = SEAM_Y
BASE_REAR  = BASE_D - SEAM_Y
MRG     = (BED_W - TOP_W) / 2
N_STR   = N_TRACKS + 1
STRIP_W = (TOP_W - N_TRACKS * SLOT_W) / N_STR
PITCH   = STRIP_W + SLOT_W
HERE    = os.path.dirname(os.path.abspath(__file__))

def strip_x0(k): return MRG + k * PITCH
def strip_cx(k): return strip_x0(k) + STRIP_W / 2   # hole centreline: the same for every strip, so S1/S7 holes sit inboard of their centre
EDGE_W  = max(EDGE_W, STRIP_W)
def strip_w(k): return EDGE_W if k in (0, N_STR - 1) else STRIP_W
def edge_bands(sd=None):
    """(left, right) width of S1/S7 the surfacing bit can't reach (inches): those bands of the base stay unskimmed too"""
    sd = sd or SURF_BITS[0]
    return (max(0.0, REACH_X0 + SURF_EDGE - sd / 2 - strip_left(0)),
            max(0.0, strip_left(N_STR - 1) + EDGE_W - (REACH_X1 - SURF_EDGE + sd / 2)))
def edge_rabbet():
    """rabbet under the outer edge of S1/S7 (width, depth, mm) so they clear the unskimmed band of the base, or None"""
    w = max(edge_bands())
    return (math.ceil(w * 25.4 + 3), 1.5) if w > 0 else None
def strip_left(k): return strip_x0(k) + STRIP_W - EDGE_W if k == 0 else strip_x0(k)
def track_cx(k): return MRG + k * PITCH - SLOT_W / 2          # k = 1..N_TRACKS

REACH_X1 = REACH_X0 + TRAVEL_X
REACH_Y1 = REACH_Y0 + TRAVEL_Y
DADO_W  = TRACK_W + DADO_CLR
# dado front end: as far forward as the spindle can go, at most DADO_FRONT_EXT in front of the base edge
DADO_Y0 = max(-DADO_FRONT_EXT, REACH_Y0 - BIT_D / 2 + SURF_EDGE)   # tool centre stays SURF_EDGE inside the front travel limit
DADO_Y1 = STRIP_L + DADO_REAR_EXT
tracks  = [track_cx(k) for k in range(1, N_TRACKS + 1)]
strips  = [(strip_left(k), 0.0, strip_w(k), STRIP_L) for k in range(N_STR)]
RAIL_END = STRIP_L + RAIL_D
topcap  = (MRG, STRIP_L, TOP_W, RAIL_D)                       # the REAR RAIL (full height, machined and surfaced with the strips)
filler  = (MRG, RAIL_END, TOP_W, D_TOTAL - RAIL_END)           # optional thinner filler, fastened by hand
inserts = {}
for k in range(N_STR):
    inserts[f"S{k+1}"] = [(strip_cx(k) + s * INSERT_DX, y) for y in INSERT_ROWS for s in (-1, 1)]
cap_y = STRIP_L + CAP_ROW
inserts["RAIL"] = [(strip_cx(k), cap_y) for k in (0, 2, 4, 6)]
old_inserts = [(strip_cx(k) + s * INSERT_DX, y) for k in range(N_STR) for y in OLD_INSERT_ROWS for s in (-1, 1)]
reg = [(x, y) for x in REG_X for y in REG_ROWS]
dogs  = [(strip_cx(k), y) for k in range(N_STR) for y in DOG_ROWS]
holds = [(strip_cx(k), y) for k in range(N_STR) for y in HOLD_ROWS]
# end stops for pass 1 of a full sheet: pin FRONT edge on Y = REG_ROW0 + SHIFT, so the sheet end is exactly on the tile line
END_STOP = [(strip_cx(k), REG_ROW0 + SHIFT + PIN_D / 2) for k in END_STOP_K]
pins = DATUM_PINS + EDGE_STOP + END_STOP + reg
# the filler is beyond the Y travel: its screws are drilled BY HAND (countersunk wood screws into the base)
CAP_HAND = [(strip_cx(k), y) for k in (0, 3, 6) for y in (RAIL_END + 1.0, D_TOTAL - 1.5)]
# factory screw holes in the crossbeams (base is screwed from underneath), in G57, base centred between the rails
CB_HOLE_X = [x - (FRAME_IN_W - BED_W) / 2 for x in CB_HOLE_X_FRAME]
CB_HOLE_Y = [(b / 25.4 - CB_HOLE_EDGE) for a, b in CROSSBEAMS_MM[:-1]] + [CROSSBEAMS_MM[-1][0] / 25.4 + CB_HOLE_EDGE]

def cb_columns():
    """(x, clearance in X to the nearest dado / insert / relief hole in the base) for each crossbeam screw column"""
    feats = [(c - DADO_W / 2, c + DADO_W / 2) for c in tracks]
    feats += [(x - INSERT_FLANGE_D / 2, x + INSERT_FLANGE_D / 2) for v in inserts.values() for x, y in v]
    feats += [(x - HOLD_RELIEF_D / 2, x + HOLD_RELIEF_D / 2) for x, y in holds]
    out = []
    for x in CB_HOLE_X:
        c = min(max(a - x, x - b, 0) if not (a <= x <= b) else -1 for a, b in feats)
        out.append((x, c - CB_SCREW_D / 2))
    return out

def cb_safe(): return [x for x, c in cb_columns() if c >= 0.5]

def cut_extents():
    """tool-CENTRE extents of everything the machine cuts in G57 with the 1/4 in bit / V-bit: (name, x0, x1, y0, y1)"""
    r = BIT_D / 2; e = []
    for c in tracks: e.append(("dado", c - DADO_W / 2 + r, c + DADO_W / 2 - r, DADO_Y0 + r, DADO_Y1 - r))
    def circ(name, pts, d):
        o = max(0.0, (d - BIT_D) / 2)
        for x, y in pts: e.append((name, x - o, x + o, y - o, y + o))
    circ("base insert / counterbore", [p for v in inserts.values() for p in v], max(CBORE_D, INSERT_D))
    circ("pin hole", pins, PIN_D); circ("dog hole", dogs, DOG_D); circ("clamp insert hole", holds, INSERT_D)
    for a, b, m in grid_lines(): e.append(("grid line", min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1])))
    return e

def cut_margins():
    """reach to spare beyond the outermost hole / dado end (grid lines and dado fronts adapt to the reach)"""
    hc = [v for v in cut_extents() if v[0] not in ("grid line", "dado")]
    return {"left": min(v[1] for v in hc) - REACH_X0, "right": REACH_X1 - max(v[2] for v in hc),
            "front": min(v[3] for v in hc) - REACH_Y0, "rear": REACH_Y1 - max(max(v[4] for v in hc), DADO_Y1 - BIT_D / 2)}

def cut_span():
    e = cut_extents()
    return min(v[1] for v in e), max(v[2] for v in e), min(v[3] for v in e), max(v[4] for v in e)

def hole_span():
    pts = [p for v in inserts.values() for p in v] + pins + dogs + holds
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return min(xs), max(xs), min(ys), max(ys)

def nest_blank():
    """strip blank left after crosscutting BED_W off a sheet: (X length, Y depth)"""
    return SHEET[1], SHEET[0] - BED_W - KERF

def nest_strips():
    bx, by = nest_blank()
    ws = [EDGE_W] + [STRIP_W] * 5          # blank 1: S1 + S2-S6; blank 2: S7 + 5 spares
    tot = sum(ws) + (len(ws) - 1) * NEST_GAP
    y0 = (by - tot) / 2; x0 = (bx - STRIP_L) / 2
    out = []
    for w in ws: out.append((x0, y0, STRIP_L, w)); y0 += w + NEST_GAP
    return out

def owner(x, y):
    for k, (x0, y0, w, l) in enumerate(strips):
        if x0 <= x <= x0 + w and y0 <= y <= y0 + l: return f"S{k+1}"
    x0, y0, w, l = topcap
    if x0 <= x <= x0 + w and y0 <= y <= y0 + l: return "RAIL"
    return None

# ------------------------------------------------------------------ checks
def checks():
    out, ok = [], True
    allholes = [(x, y, CBORE_D / 2, "cbore") for v in inserts.values() for x, y in v] + \
               [(x, y, PIN_D / 2, "pin") for x, y in pins] + \
               [(x, y, DOG_D / 2, "dog") for x, y in dogs] + \
               [(x, y, INSERT_D / 2, "clamp insert") for x, y in holds]
    for x, y, r, kind in allholes:
        o = owner(x, y)
        if o is None: ok = False; out.append(f"FAIL {kind} at ({x:.3f},{y:.3f}) not on a top piece")
        else:
            x0, y0, w, l = topcap if o == "RAIL" else strips[int(o[1:]) - 1]
            m = min(x - x0, x0 + w - x, y - y0, y0 + l - y) - r
            if m < 0.15: ok = False; out.append(f"FAIL {kind} ({x:.3f},{y:.3f}) only {m:.3f} in from {o} edge")
    mind = 9
    for i in range(len(allholes)):
        for j in range(i + 1, len(allholes)):
            a, b = allholes[i], allholes[j]
            d = math.hypot(a[0] - b[0], a[1] - b[1]) - a[2] - b[2]
            mind = min(mind, d)
            if d < 0.2: ok = False; out.append(f"FAIL holes too close {a[:2]} {b[:2]} gap {d:.3f}")
    out.append(f"min web between any two holes: {mind:.3f} in")
    side = (FRAME_IN_W - BED_W) / 2
    if strips[0][0] < -side + 0.03 or strips[-1][0] + strips[-1][2] > BED_W + side - 0.03:
        ok = False; out.append(f"FAIL S1/S7 ({EDGE_W*25.4:.1f} mm) don't fit between the frame rails: max {(STRIP_W + MRG + side - 0.03)*25.4:.1f} mm")
    out.append(f"edge strips S1/S7 {EDGE_W*25.4:.1f} mm wide: outer edges {strips[0][0]*25.4:.1f} mm in from the base edges (max width that fits between the rails {(STRIP_W + MRG + side - 0.03)*25.4:.1f} mm)")
    flange = (TRACK_W - SLOT_W) / 2
    out.append(f"strip overlap on each track flange: {flange:.4f} in")
    if flange < 0.1: ok = False; out.append("FAIL strips barely cover the track flanges")
    for y in REG_ROWS:
        if y + SHIFT in REG_ROWS: break
    else: ok = False; out.append("FAIL no registration row pair SHIFT apart")
    base_holes = [(x, y, INSERT_FLANGE_D / 2) for v in inserts.values() for x, y in v] + [(x, y, HOLD_RELIEF_D / 2) for x, y in holds]
    for x, y in [p for v in inserts.values() for p in v]:
        g = min(min(abs(y * 25.4 - a), abs(y * 25.4 - b)) if not a <= y * 25.4 <= b else -1 for a, b in CROSSBEAMS_MM) / 25.4 - INSERT_FLANGE_D / 2
        if g < INSERT_BEAM_CLR: ok = False; out.append(f"FAIL insert hole at Y {y*25.4:.1f} mm is only {g*25.4:.1f} mm from a crossbeam: it is cut through"); break
    if old_inserts:
        g = min(math.hypot(x - a, y - b) for v in inserts.values() for x, y in v for a, b in old_inserts) - INSERT_FLANGE_D / 2 - INSERT_D / 2
        if g < 0.3: ok = False; out.append("FAIL a new insert hole is too close to an old one")
    tip = THK * 25.4 - 14.0   # base screws come up from below and stand at most 14 mm above the beam (Step 6 (2))
    out.append(f"top-job holes go {THRU_OVER*25.4:g} mm into the base; the base screw tips stay {tip:.1f} mm below its top")
    if tip < THRU_OVER * 25.4 + 2: ok = False; out.append("FAIL top-job over-cut could reach a base screw tip")
    ms = min(abs(y - SEAM_Y) - r for x, y, r in base_holes)
    out.append(f"closest base hole to the base seam: {ms:.3f} in")
    if ms < 0.25: ok = False; out.append("FAIL a base hole is too close to the base seam")
    a, b = CROSSBEAMS_MM[2]
    if not (a + 25 <= SEAM_Y * 25.4 <= b - 25): ok = False; out.append("FAIL seam not over the middle crossbeam")
    if max(BASE_FRONT, BASE_REAR) > SHEET[1]: ok = False; out.append("FAIL a base half is deeper than the sheet width")
    x0, x1, y0, y1 = cut_span()
    out.append(f"tool-centre span of all cuts: X {x0:.3f}..{x1:.3f} in, Y {y0:.3f}..{y1:.3f} in")
    out.append(f"spindle reach (G57):          X {REACH_X0:.3f}..{REACH_X1:.3f} in, Y {REACH_Y0:.3f}..{REACH_Y1:.3f} in")
    mg = cut_margins()
    out.append("reach to spare beyond the outermost hole/dado: " + ", ".join(f"{k} {v:.3f}" for k, v in mg.items()) + " in")
    for nm, a, b, c, d in cut_extents():
        if a < REACH_X0 - 1e-6 or b > REACH_X1 + 1e-6 or c < REACH_Y0 - 1e-6 or d > REACH_Y1 + 1e-6:
            ok = False; out.append(f"FAIL {nm} X {a:.3f}..{b:.3f} Y {c:.3f}..{d:.3f} is outside the spindle reach"); break
    if min(mg.values()) < 0.25:
        out.append("NOTE less than 1/4 in of reach to spare on one side: make sure REACH_X0/REACH_Y0 are your MEASURED values")
    if DADO_Y0 > -BIT_D / 2 + 1e-6:
        w = max(0.0, DADO_Y0)
        out.append(f"NOTE the spindle cannot get far enough forward to finish the dado fronts: the front {max(w, 0) + BIT_D/2:.3f} in of each dado "
                   f"keeps rounded corners" + (f" and a {w:.3f} in wall" if w > 0 else "") + " - pare them square with a chisel (Step 10)")
    for sd in SURF_BITS:
        sx0, sx1 = REACH_X0 - sd / 2, REACH_X1 + sd / 2
        out.append(f"surfacing bit {sd:.3f} in covers X {sx0:.3f}..{sx1:.3f}, Y {REACH_Y0 - sd/2:.3f}..{REACH_Y1 + sd/2:.3f}; top layer is X {MRG:.3f}..{MRG+TOP_W:.3f}, Y 0..{RAIL_END:.3f}")
        if sx0 > MRG or sx1 < MRG + TOP_W: ok = False; out.append(f"FAIL the {sd:g} in surfacing bit cannot cover the full width of the top layer: use a wider bit or reduce TOP_W")
        bl, br = edge_bands(sd)
        if sd == SURF_BITS[0] and (bl or br):
            out.append(f"NOTE the wide edge strips reach past the {sd:g} in surfacing bit: the outer {bl*25.4:.1f} mm of S1 and {br*25.4:.1f} mm of S7 (and the base under them) never get skimmed. Rabbet S1/S7 underneath {edge_rabbet()[0]} x {edge_rabbet()[1]} mm; sand the top ledge down after each resurface")
        if REACH_Y0 - sd / 2 > 0: out.append(f"NOTE the front {REACH_Y0 - sd/2:.3f} in of the strips cannot be surfaced with the {sd:g} in bit: use the wider bit or sand that lip")
        if REACH_Y1 + sd / 2 < RAIL_END: out.append(f"NOTE the rear {RAIL_END - REACH_Y1 - sd/2:.3f} in of the rear rail cannot be surfaced with the {sd:g} in bit: reduce RAIL_D")
    safe = cb_safe()
    out.append("crossbeam screw columns clear of every base cut (X, G57): " + ", ".join(f"{x:.2f}" for x in safe))
    if len(safe) < 4: ok = False; out.append("FAIL fewer than 4 crossbeam screw columns are clear of the dados/inserts")
    if STRIP_L + BIT_D > TRAVEL_X: ok = False; out.append("FAIL machine-cut strips longer than X travel")
    bx, by = nest_blank(); ns = nest_strips()
    if ns[0][1] < 0.25 or ns[-1][1] + ns[-1][3] > by - 0.25: ok = False; out.append("FAIL 6 strips don't fit the blank")
    if STRIP_L > bx: out.append("NOTE blank shorter than strip: leave factory ends, cut long sides only")
    if NEST_GAP <= BIT_D: ok = False; out.append("FAIL nest gap must exceed bit diameter")
    if REG_ROWS[0] + SHIFT != REG_ROWS[-1]: ok = False; out.append("FAIL last registration row must be REG_ROW0 + SHIFT")
    if HEAD_D > CBORE_D - 0.02: ok = False; out.append(f"FAIL screw head {HEAD_D*25.4:.1f} mm does not fit the {CBORE_D*25.4:.1f} mm counterbore")
    if cap_y + CBORE_D / 2 + 0.3 > RAIL_END: ok = False; out.append("FAIL RAIL_D too small for the rail screws")
    for sd in SURF_BITS:
        gp = surf_passes("top", sd); gb = surf_passes("base", sd)
        out.append(f"surfacing G-code, {sd:g} in bit: centre X {gp[0]:.3f}..{gp[1]:.3f}, base Y {gb[2][0]:.3f}..{gb[2][-1]:.3f} ({len(gb[2])} rows), top Y {gp[2][0]:.3f}..{gp[2][-1]:.3f} ({len(gp[2])} rows)")
        if gp[0] < REACH_X0 or gp[1] > REACH_X1 or gp[2][0] < REACH_Y0 or gp[2][-1] > REACH_Y1: ok = False; out.append("FAIL surfacing G-code leaves the spindle reach")
        if gb[2][-1] + sd / 2 < RAIL_END: ok = False; out.append(f"FAIL the {sd:g} in bit cannot skim the base under the whole rear rail: reduce RAIL_D")
    if SQUARE_NOTCH / 2 * math.sqrt(2) < BIT_D + 0.02: ok = False; out.append("FAIL datum square corner relief: its opening must be wider than the bit")
    if TRACK_H > THK - 0.25: ok = False; out.append("FAIL track too tall for the base (<1/4 in left under the dado)")
    out.append("ALL CHECKS PASS" if ok else "CHECKS FAILED")
    return ok, out

# ------------------------------------------------------------------ DXF (R12)
class DXF:
    def __init__(s): s.e = []; s.layers = set()
    def line(s, a, b, layer):
        s.layers.add(layer)
        s.e.append(f"0\nLINE\n8\n{layer}\n10\n{a[0]:.4f}\n20\n{a[1]:.4f}\n30\n0.0\n11\n{b[0]:.4f}\n21\n{b[1]:.4f}\n31\n0.0")
    def rect(s, x, y, w, h, layer):
        p = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
        s.layers.add(layer)
        v = "".join(f"0\nVERTEX\n8\n{layer}\n10\n{a:.4f}\n20\n{b:.4f}\n30\n0.0\n" for a, b in p)
        s.e.append(f"0\nPOLYLINE\n8\n{layer}\n66\n1\n70\n1\n{v}0\nSEQEND\n8\n{layer}")
    def poly(s, p, layer):
        s.layers.add(layer)
        v = "".join(f"0\nVERTEX\n8\n{layer}\n10\n{a:.4f}\n20\n{b:.4f}\n30\n0.0\n" + (f"42\n{k[0]:.6f}\n" if k and k[0] else "") for a, b, *k in p)
        s.e.append(f"0\nPOLYLINE\n8\n{layer}\n66\n1\n70\n1\n{v}0\nSEQEND\n8\n{layer}")
    def circle(s, c, d, layer):
        s.layers.add(layer)
        s.e.append(f"0\nCIRCLE\n8\n{layer}\n10\n{c[0]:.4f}\n20\n{c[1]:.4f}\n30\n0.0\n40\n{d/2:.4f}")
    def save(s, path):
        base, name = os.path.split(path)
        for unit, k in (("inch", 1.0), ("mm", 25.4)):
            os.makedirs(os.path.join(base, unit), exist_ok=True)
            s._save(os.path.join(base, unit, name.replace(".dxf", f"_{unit}.dxf")), k)
    def _save(s, path, k):
        import re
        def sc(t):  # scale all coordinate/radius group values (10,20,11,21,40)
            ls = t.split("\n"); o = []
            for i, l in enumerate(ls):
                if i > 0 and ls[i-1] in ("10", "20", "11", "21", "40"): l = f"{float(l)*k:.4f}"
                o.append(l)
            return "\n".join(o)
        ents = [sc(e) for e in s.e]
        lay = "".join(f"0\nLAYER\n2\n{l}\n70\n0\n62\n{i % 7 + 1}\n6\nCONTINUOUS\n" for i, l in enumerate(sorted(s.layers)))
        txt = ("0\nSECTION\n2\nHEADER\n9\n$ACADVER\n1\nAC1009\n0\nENDSEC\n"
               f"0\nSECTION\n2\nTABLES\n0\nTABLE\n2\nLAYER\n70\n{len(s.layers)}\n{lay}0\nENDTAB\n0\nENDSEC\n"
               "0\nSECTION\n2\nENTITIES\n" + "\n".join(ents) + "\n0\nENDSEC\n0\nEOF\n")
        open(path, "w").write(txt)

def grid_positions():
    """grid line positions (xs, ys, inches): whole GRID_MAJOR squares only, starting on the DATUM, as many as fit inside the
    top pieces and the spindle reach (1 mm to spare). No part squares at the edges."""
    e = 1 / 25.4
    nx = math.floor((min(REACH_X1, strips[-1][0] + strips[-1][2]) - e - DATUM_X) / GRID_MAJOR + 1e-9)
    ny = math.floor((min(REACH_Y1, RAIL_END) - e - DATUM_Y) / GRID_MAJOR + 1e-9)
    k = round(GRID_MAJOR / GRID_MINOR)
    return [DATUM_X + n * GRID_MINOR for n in range(nx * k + 1)], [DATUM_Y + n * GRID_MINOR for n in range(ny * k + 1)]

def grid_extents():
    """(xa, xb, ya, yb) inches: the outermost grid lines, which also close the grid off on all four sides"""
    xs, ys = grid_positions()
    return xs[0], xs[-1], ys[0], ys[-1]

def grid_border():
    """the grid's frame: one closed rectangle on the outermost grid lines (x0, y0, w, h, inches), cut at the major depth"""
    xa, xb, ya, yb = grid_extents()
    return xa, ya, xb - xa, yb - ya

def grid_lines():
    """the grid INSIDE the border, as CONTINUOUS lines, one per grid position, each running from border to border.
    They run straight over holes and slot gaps, so the machine cuts each line in one pass. Vertical lines first, then horizontal."""
    xs, ys = grid_positions(); xa, xb, ya, yb = xs[0], xs[-1], ys[0], ys[-1]
    major = lambda v, d0: abs((v - d0) / GRID_MAJOR - round((v - d0) / GRID_MAJOR)) < 1e-6
    return [((x, ya), (x, yb), major(x, DATUM_X)) for x in xs[1:-1]] + [((xa, y), (xb, y), major(y, DATUM_Y)) for y in ys[1:-1]]

def write_grid_gcode():
    """one program for the whole grid: serpentine order, each line at its own depth, short lifts between lines"""
    m = 25.4; segs = grid_lines(); L = []
    nv = sum(1 for a, b, _ in segs if a[0] == b[0]); nh = len(segs) - nv
    xa, xb, ya, yb = grid_extents()
    L += ["(AltMill spoilboard - engrave the GRID on the freshly surfaced top)",
          f"(60 degree V-bit. Lines every {GRID_MINOR*m:.0f} mm from the DATUM, {GRID_DEPTH[0]} mm deep; every {GRID_MAJOR*m:.0f} mm {GRID_DEPTH[1]} mm deep)",
          f"(the border first, then {nv} lines along Y and {nh} along X, back and forth; each line is one continuous cut over holes and slots)",
          f"(covers X {xa*m:.1f}..{xb*m:.1f}  Y {ya*m:.1f}..{yb*m:.1f} mm in G57 = base front-left corner)",
          "(BEFORE RUNNING: home, set Z0 on the surfaced top with the V-bit, remove dogs, pins, studs and clamps)",
          "(the program selects G57 itself and ends with M30, which puts the controller back in G54)",
          "G21 G90 G94 G17", "G57", "G0 Z10.000", f"M3 S{GRID_RPM}", "G4 P4"]
    bx, by, bw, bh = grid_border(); zb = -GRID_DEPTH[1]
    L += ["(border: one closed rectangle on the outermost grid lines)", f"G0 X{bx*m:.3f} Y{by*m:.3f}", f"G1 Z{zb:.3f} F{GRID_PLUNGE}",
          f"G1 X{(bx+bw)*m:.3f} F{GRID_FEED}", f"G1 Y{(by+bh)*m:.3f}", f"G1 X{bx*m:.3f}", f"G1 Y{by*m:.3f}", f"G0 Z{GRID_SAFE:.3f}", "(grid lines inside the border)"]
    flip = False; cut = 2 * (bw + bh) * m; air = 0.0; last = (bx, by)
    for a, b, major in segs:
        if flip: a, b = b, a
        flip = not flip
        z = -GRID_DEPTH[1 if major else 0]
        L += [f"G0 X{a[0]*m:.3f} Y{a[1]*m:.3f}", f"G1 Z{z:.3f} F{GRID_PLUNGE}", f"G1 X{b[0]*m:.3f} Y{b[1]*m:.3f} F{GRID_FEED}", f"G0 Z{GRID_SAFE:.3f}"]
        cut += math.hypot(b[0] - a[0], b[1] - a[1]) * m
        if last: air += math.hypot(a[0] - last[0], a[1] - last[1]) * m
        last = b
    L += ["G0 Z15.000", "M5", "M30", ""]
    fn = "engrave_GRID_60deg_vbit.gcode"
    open(os.path.join(HERE, "gcode", fn), "w").write("\n".join(L))
    mins = cut / GRID_FEED + len(segs) * (GRID_SAFE + 1) * 2 / GRID_PLUNGE + air / 5000
    return fn, len(segs) + 1, cut, air, mins

def LN(v):
    """depth tag for layer names, valid in both the inch and the mm file"""
    return f"{v:.3f}in_{v*25.4:.1f}mm"

def square_outline(ox=0.0, oy=0.0):
    """datum square outline [(x, y, bulge)]: a 3/4 circle centred on the inside corner gives a sharp stock corner room.
    bulge = DXF arc to the next point, -tan(270 deg / 4) = clockwise 270 deg"""
    a, b, r = SQUARE_IN, SQUARE_LEG, SQUARE_NOTCH / 2
    p = [(a, a, 0), (b, a, 0), (b, DATUM_Y, 0), (DATUM_X + r, DATUM_Y, -math.tan(math.radians(270 / 4))), (DATUM_X, DATUM_Y + r, 0), (DATUM_X, b, 0), (a, b, 0)]
    return [(x + ox, y + oy, k) for x, y, k in p]

def square_poly():
    """the same outline as plain points (arc in 7.5 degree steps) for drawings and the 3D model"""
    out = []
    for x, y, k in square_outline():
        out.append((x, y))
        if k: out += [(DATUM_X + SQUARE_NOTCH / 2 * math.cos(math.radians(-7.5 * i)), DATUM_Y + SQUARE_NOTCH / 2 * math.sin(math.radians(-7.5 * i))) for i in range(1, 36)]
    return out

SQ_OFF = 0.75 - SQUARE_IN        # datum-square job: the L sits 0.75 in inside its own job origin
SQ_JOB = SQUARE_LEG - SQUARE_IN + 1.5

def write_dxfs():
    # 01 base program (run once on the bare base layer)
    d = DXF()
    d.rect(0, 0, BED_W, BASE_FRONT, "REF_BASE_FRONT_HALF")
    d.rect(0, SEAM_Y, BED_W, BASE_REAR, "REF_BASE_REAR_HALF")
    for a, b in CROSSBEAMS_MM: d.rect(0, a / 25.4, BED_W, (b - a) / 25.4, "REF_CROSSBEAM_UNDER")
    dw = DADO_W
    for cx in tracks:
        d.rect(cx - dw / 2, DADO_Y0, dw, DADO_Y1 - DADO_Y0, f"DADO_POCKET_deep_{LN(TRACK_H)}")
        d.rect(cx - TRACK_W / 2, 0, TRACK_W, STRIP_L, "REF_TRACK")
    for k, v in inserts.items():
        for c in v: d.circle(c, INSERT_D, f"INSERT_HOLE_deep_{LN(INSERT_DEPTH)}"); d.circle(c, INSERT_FLANGE_D, f"INSERT_RECESS_deep_{LN(INSERT_FLANGE_DEPTH)}")
    for c in holds: d.circle(c, HOLD_RELIEF_D, f"CLAMP_STUD_RELIEF_deep_{LN(HOLD_RELIEF_DEPTH)}")
    safe = cb_safe()
    for y in CB_HOLE_Y:
        for x in CB_HOLE_X:
            d.circle((x, y), CB_SCREW_D, "REF_CROSSBEAM_SCREW_USE" if x in safe else "REF_CROSSBEAM_SCREW_AVOID")
    d.rect(REACH_X0, REACH_Y0, TRAVEL_X, min(TRAVEL_Y, D_TOTAL - REACH_Y0), "REF_SPINDLE_REACH")
    d.save(os.path.join(HERE, "dxf", "01_BASE_dados_inserts_relief.dxf"))
    # 02 top program (strips + rear rail): all pieces, one layer group per piece
    d = DXF()
    for k, (x0, y0, w, l) in enumerate(strips): d.rect(x0, y0, w, l, f"REF_OUTLINE_S{k+1}")
    d.rect(*topcap, "REF_OUTLINE_RAIL"); d.rect(*filler, "REF_OUTLINE_FILLER_optional")
    d.rect(0, 0, BED_W, D_TOTAL, "REF_BASE_OUTLINE")   # makes the drawing's extent = the job, so VCarve File > Open sizes the job right
    for k, v in inserts.items():
        for c in v:
            d.circle(c, CBORE_D, f"{k}_CBORE_deep_{LN(CBORE_DEPTH)}")
            d.circle(c, THRU_D, f"{k}_THRU_HOLE")
    for c in pins: d.circle(c, PIN_D, f"{owner(*c)}_PIN_THRU")
    for c in dogs: d.circle(c, DOG_D, f"{owner(*c)}_DOG_THRU")
    for c in holds: d.circle(c, INSERT_D, f"{owner(*c)}_CLAMP_INSERT_THRU")
    for a, b, major in grid_lines(): d.line(a, b, GRID_MAJOR_L if major else GRID_MINOR_L)
    d.rect(*grid_border(), GRID_BORDER_L)
    # (no separate DATUM_MARK: the grid's X0 and Y0 lines are major lines and mark the datum)
    for c in CAP_HAND: d.circle(c, 0.17, "REF_FILLER_SCREW_BY_HAND")
    d.rect(REACH_X0, REACH_Y0, TRAVEL_X, min(TRAVEL_Y, D_TOTAL - REACH_Y0), "REF_SPINDLE_REACH")
    d.save(os.path.join(HERE, "dxf", "02_TOP_strips_rail_holes_grid.dxf"))
    # 02b grid only: import this into an existing 02_TOP job to replace its grid without duplicating anything else
    d = DXF()
    d.rect(0, 0, BED_W, D_TOTAL, "REF_BASE_OUTLINE")
    for a, b, major in grid_lines(): d.line(a, b, GRID_MAJOR_L if major else GRID_MINOR_L)
    d.rect(*grid_border(), GRID_BORDER_L)
    d.save(os.path.join(HERE, "dxf", "02b_GRID_only.dxf"))
    # 03 datum square (cut from 3/4 MDF/plywood leftover), drawn in its installed position
    # own origin (cut it anywhere on the bed): only the pin-to-edge distances matter, and those are inside this one job
    d = DXF()
    d.rect(0, 0, SQ_JOB, SQ_JOB, "REF_STOCK_OUTLINE")
    d.poly(square_outline(SQ_OFF, SQ_OFF), "SQUARE_PROFILE_OUTSIDE")
    for x, y in DATUM_PINS: d.circle((x + SQ_OFF, y + SQ_OFF), PIN_D, "SQUARE_PIN_HOLES")
    d.save(os.path.join(HERE, "dxf", "03_DATUM_SQUARE.dxf"))
    # 04 strip nest (machine-cut strips), origin = blank front-left corner
    d = DXF(); bx, by = nest_blank()
    d.rect(0, 0, bx, by, "REF_BLANK_OUTLINE")
    for i, (x, y, w, h) in enumerate(nest_strips()): d.rect(x, y, w, h, "STRIP_PROFILE_OUTSIDE")
    d.save(os.path.join(HERE, "dxf", "04_STRIP_NEST_blank.dxf"))
    # 05 surfacing: one closed rectangle per skim. Pocket it (raster) with the surfacing bit; the tool centre then runs to the travel limits
    d = DXF()
    d.rect(0, 0, BED_W, D_TOTAL, "REF_BASE_OUTLINE")
    for k, (x0, y0, w, l) in enumerate(strips): d.rect(x0, y0, w, l, "REF_TOP_PIECES")
    d.rect(*topcap, "REF_TOP_PIECES")
    d.rect(REACH_X0, REACH_Y0, TRAVEL_X, min(TRAVEL_Y, D_TOTAL - REACH_Y0), "REF_SPINDLE_REACH")
    for bd in SURF_BITS:
        for nm, dp in (("base", SURF_BASE_DEPTH), ("top", SURF_TOP_DEPTH)):
            a, b, c, e = surf_rect(nm, bd)
            d.rect(a, c, b - a, e - c, f"SURFACE_{nm.upper()}_{bit_tag(bd)}_POCKET_deep_{LN(dp)}")
    d.save(os.path.join(HERE, "dxf", "05_SURFACING.dxf"))

def bit_tag(d): return f"{d:g}in_bit"

def surf_rect(which, d=None):
    """pocket boundary for the surfacing bit (x0, x1, y0, y1): the spindle reach grown by the bit radius, less SURF_EDGE (so the tool centre stays that far inside the travel limits)"""
    r = (d or SURF_D) / 2 - SURF_EDGE
    y1 = min(REACH_Y1 + r, RAIL_END + 0.25)
    return REACH_X0 - r, REACH_X1 + r, REACH_Y0 - r, y1

def surf_passes(which, d=None):
    """ready-made G-code raster: (x0, x1, [row Y...]) of the bit CENTRE, in G57 inches"""
    d = d or SURF_D; r = d / 2
    x0, x1, y0 = REACH_X0 + SURF_EDGE, REACH_X1 - SURF_EDGE, REACH_Y0 + SURF_EDGE
    y1 = min(REACH_Y1 - SURF_EDGE, RAIL_END)      # bit edge passes the back of the rear rail
    n = math.ceil((y1 - y0) / (d * SURF_STEP))
    return x0, x1, [y0 + i * (y1 - y0) / n for i in range(n + 1)]

def write_gcode():
    """grblHAL / gSender surfacing programs in mm. Z0 = the surface being skimmed."""
    os.makedirs(os.path.join(HERE, "gcode"), exist_ok=True)
    out = []
    for bd, which, depth, fn in [(bd, w, dp, f"surface_{nm}_{bit_tag(bd)}.gcode") for bd in SURF_BITS
                                 for w, dp, nm in (("base", SURF_BASE_DEPTH, "BASE_once"), ("top", SURF_TOP_DEPTH, "TOP_strips_rail"))]:
        x0, x1, ys = surf_passes(which, bd); m = 25.4; z = -depth * m; SURF_D = bd; SURF_RPM = surf_rpm(bd)
        L = [f"(AltMill spoilboard - surface the {'BASE, once, before the dados (strip + rear rail footprint)' if which == 'base' else 'TOP strips and rear rail'})",
             f"(written by make_spoilboard.py for REACH_X0 = {REACH_X0} in and REACH_Y0 = {REACH_Y0} in: re-run the script after measuring yours)",
             f"(for a {SURF_D:g} in / {SURF_D*m:.1f} mm surfacing bit, {SURF_RPM} rpm, {SURF_FEED} mm/min, depth {depth*m:.2f} mm, stepover {SURF_D*SURF_STEP*m:.1f} mm, {len(ys)} rows)",
             f"(bit centre runs X {x0*m:.1f}..{x1*m:.1f}  Y {ys[0]*m:.1f}..{ys[-1]*m:.1f} mm in G57 = base front-left corner)",
             "(BEFORE RUNNING: home, set G57 as in Step 7, set Z0 on the HIGHEST point of the surface, remove dogs, pins and clamps)",
             "(the program selects G57 itself and ends with M30, which puts the controller back in G54)",
             "G21 G90 G94 G17", "G57", "G0 Z10.000", f"M3 S{SURF_RPM}", "G4 P6",
             f"G0 X{x0*m:.3f} Y{ys[0]*m:.3f}", "G0 Z1.000",
             f"G1 X{x0*m+60:.3f} Z{z:.3f} F1000", f"G1 X{x0*m:.3f} F{SURF_FEED}"]
        left = True
        for i, y in enumerate(ys):
            if i: L.append(f"G1 Y{y*m:.3f}")
            L.append(f"G1 X{(x1 if left else x0)*m:.3f}"); left = not left
        L += ["G0 Z15.000", "M5", "M30", ""]
        open(os.path.join(HERE, "gcode", fn), "w").write("\n".join(L))
        dist = (len(ys) * (x1 - x0) + (ys[-1] - ys[0])) * m
        out.append((fn, bd, which, len(ys), dist / SURF_FEED))
    return out

# ------------------------------------------------------------------ SVG
def svg_top(path, scale=18, show_grid=True, labels=True, title=None):
    mmr = lambda v: f"{v*25.4:.0f}"
    S = scale; pad = 60; W = BED_W * S + 2 * pad; H = D_TOTAL * S + 2 * pad + (40 if title else 0)
    oy = H - pad
    X = lambda x: pad + x * S; Y = lambda y: oy - y * S
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" viewBox="0 0 {W:.0f} {H:.0f}" font-family="DejaVu Sans">',
         f'<rect width="100%" height="100%" fill="#ffffff"/>']
    if title: o.append(f'<text x="{pad}" y="34" font-size="24" font-weight="bold">{title}</text>')
    o.append(f'<rect x="{X(0)}" y="{Y(D_TOTAL)}" width="{BED_W*S}" height="{D_TOTAL*S}" fill="#b8916a" stroke="#5a4029" stroke-width="2"/>')
    o.append(f'<line x1="{X(0)}" y1="{Y(SEAM_Y)}" x2="{X(BED_W)}" y2="{Y(SEAM_Y)}" stroke="#5a4029" stroke-dasharray="8 6"/>')
    for cx in tracks:
        o.append(f'<rect x="{X(cx-TRACK_W/2)}" y="{Y(STRIP_L)}" width="{TRACK_W*S}" height="{STRIP_L*S}" fill="#9aa4ad" stroke="#555"/>')
        o.append(f'<rect x="{X(cx-SLOT_W/2)}" y="{Y(STRIP_L)}" width="{SLOT_W*S}" height="{STRIP_L*S}" fill="#2b2f33"/>')
    o.append(f'<rect x="{X(filler[0])}" y="{Y(D_TOTAL)}" width="{filler[2]*S}" height="{filler[3]*S}" fill="#c9a67c" stroke="#7a5a3a" stroke-width="1.5" stroke-dasharray="6 4"/>')
    for x0, y0, w, l in strips + [topcap]:
        o.append(f'<rect x="{X(x0)}" y="{Y(y0+l)}" width="{w*S}" height="{l*S}" fill="#d9b98f" stroke="#7a5a3a" stroke-width="1.5"/>')
    if show_grid:
        for a, b, major in grid_lines():
            o.append(f'<line x1="{X(a[0]):.1f}" y1="{Y(a[1]):.1f}" x2="{X(b[0]):.1f}" y2="{Y(b[1]):.1f}" stroke="{"#6b4a2a" if major else "#b08f6a"}" stroke-width="{1.4 if major else 0.6}"/>')
        gx, gy, gw, gh = grid_border()
        o.append(f'<rect x="{X(gx):.1f}" y="{Y(gy+gh):.1f}" width="{gw*S:.1f}" height="{gh*S:.1f}" fill="none" stroke="#6b4a2a" stroke-width="1.4"/>')
    for v in inserts.values():
        for x, y in v:
            o.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="{CBORE_D/2*S:.1f}" fill="#3a3a3a"/><circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="{THRU_D/2*S*0.6:.1f}" fill="#c9a227"/>')
    for (x, y) in DATUM_PINS: o.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="{PIN_D/2*S:.1f}" fill="#c0392b"/>')
    for (x, y) in EDGE_STOP + END_STOP: o.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="{PIN_D/2*S:.1f}" fill="#e67e22"/>')
    for (x, y) in reg: o.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="{PIN_D/2*S:.1f}" fill="#1f6fb2"/>')
    for (x, y) in dogs: o.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="{DOG_D/2*S:.1f}" fill="#5b3f8c" stroke="#2d1f47" stroke-width="1.5"/>')
    for (x, y) in holds: o.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="{INSERT_D/2*S+1:.1f}" fill="#c9a227" stroke="#111" stroke-width="2"/>')
    pts = square_poly()
    for (x, y) in CAP_HAND: o.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="{0.17*S:.1f}" fill="none" stroke="#111" stroke-width="2"/>')
    ry1 = min(REACH_Y1, D_TOTAL)
    o.append(f'<rect x="{X(REACH_X0):.1f}" y="{Y(ry1):.1f}" width="{TRAVEL_X*S:.1f}" height="{(ry1-REACH_Y0)*S:.1f}" fill="none" stroke="#c0392b" stroke-width="2" stroke-dasharray="10 6"/>')
    if labels: o.append(f'<text x="{X(REACH_X1)-8:.1f}" y="{Y(ry1)-8:.1f}" font-size="{max(11, S*0.7)}" text-anchor="end" fill="#c0392b">red dashes = spindle-centre reach (measure yours)</text>')
    o.append('<polygon points="' + " ".join(f"{X(p):.1f},{Y(q):.1f}" for p, q in pts) + '" fill="#2e8b57" fill-opacity="0.85" stroke="#14532d" stroke-width="2"/>')
    o.append(f'<circle cx="{X(DATUM_X)}" cy="{Y(DATUM_Y)}" r="6" fill="none" stroke="#c0392b" stroke-width="3"/>')
    if labels:
        fs = max(11, S * 0.75)
        o.append(f'<text x="{X(DATUM_X)+10}" y="{Y(DATUM_Y)-10}" font-size="{fs}" fill="#7a0000" font-weight="bold">DATUM X0 Y0 (G54)</text>')
        o.append(f'<text x="{X(0)}" y="{oy+fs+8}" font-size="{fs}">FRONT of machine   (base origin G57 = front-left corner)</text>')
        o.append(f'<text x="{X(MRG)+8}" y="{Y(D_TOTAL)+fs+4}" font-size="{fs}">REAR RAIL {mmr(TOP_W)} x {mmr(RAIL_D)} mm  |  behind it: optional FILLER {mmr(TOP_W)} x {mmr(filler[3])} x {FILLER_THK*25.4:.1f} mm</text>')
        for k, (x0, y0, w, l) in enumerate(strips):
            o.append(f'<text x="{X(x0+w/2)}" y="{Y(24.6)}" font-size="{fs*1.3}" text-anchor="middle" fill="#5a3d1e" font-weight="bold">S{k+1}</text>')
        lx = X(BED_W) - 330; ly = Y(D_TOTAL) - 8
    o.append('</svg>')
    open(path, "w").write("\n".join(o))

def svg_section(path):
    S = 70; W = 1000; H = 320
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="DejaVu Sans"><rect width="100%" height="100%" fill="#fff"/>',
         '<text x="20" y="32" font-size="22" font-weight="bold">Section through one T-track (seen from the front, to scale)</text>']
    cx = W / 2; base_y = 230
    X = lambda x: cx + x * S; Y = lambda z: base_y - z * S
    dw = TRACK_W + DADO_CLR
    # base with dado
    o.append(f'<path d="M{X(-6.5)},{Y(0)} L{X(6.5)},{Y(0)} L{X(6.5)},{Y(THK)} L{X(dw/2)},{Y(THK)} L{X(dw/2)},{Y(THK-TRACK_H)} L{X(-dw/2)},{Y(THK-TRACK_H)} L{X(-dw/2)},{Y(THK)} L{X(-6.5)},{Y(THK)} Z" fill="#b8916a" stroke="#5a4029" stroke-width="2"/>')
    # track simplified T profile
    t = 0.06
    tw, th, sw = TRACK_W, TRACK_H, SLOT_W
    z0 = THK - TRACK_H
    pts = [(-tw/2, z0), (tw/2, z0), (tw/2, z0+th), (sw/2, z0+th), (sw/2, z0+th-t), (tw/2-t, z0+th-t), (tw/2-t, z0+t),
           (-tw/2+t, z0+t), (-tw/2+t, z0+th-t), (-sw/2, z0+th-t), (-sw/2, z0+th), (-tw/2, z0+th)]
    o.append('<polygon points="' + " ".join(f"{X(a):.1f},{Y(b):.1f}" for a, b in pts) + '" fill="#9aa4ad" stroke="#333" stroke-width="1.5"/>')
    # strips
    o.append(f'<rect x="{X(-6.5)}" y="{Y(2*THK)}" width="{(6.5-sw/2)*S}" height="{THK*S}" fill="#d9b98f" stroke="#7a5a3a" stroke-width="2"/>')
    o.append(f'<rect x="{X(sw/2)}" y="{Y(2*THK)}" width="{(6.5-sw/2)*S}" height="{THK*S}" fill="#d9b98f" stroke="#7a5a3a" stroke-width="2"/>')
    o.append(f'<text x="{X(-6.4)}" y="{Y(1.5*THK)+6}" font-size="16">top strip (sacrificial, replaceable)</text>')
    o.append(f'<text x="{X(1.2)}" y="{Y(0.5*THK)+6}" font-size="16">base layer (permanent)</text>')
    o.append(f'<text x="{X(0)}" y="{Y(2*THK)-14}" font-size="15" text-anchor="middle">slot gap = track opening {SLOT_W*25.4:.1f} mm</text>')
    o.append(f'<text x="{X(-6.4)}" y="{base_y+40}" font-size="15">Track sits flush in a {dw*25.4:.1f} x {TRACK_H*25.4:.1f} mm groove. The strips overlap each flange by {(TRACK_W-SLOT_W)/2*25.4:.1f} mm and hold it down.</text>')
    o.append(f'<text x="{X(-6.4)}" y="{base_y+62}" font-size="15">T-bolt studs must be {THK*25.4:.0f} mm longer than on a bare track (use 65 to 75 mm, 2-1/2" to 3" studs).</text>')
    o.append('</svg>'); open(path, "w").write("\n".join(o))

def svg_sheets(path):
    """cut diagram for the two 4x8 sheets"""
    S = 9; W = 1000; H = 1100
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="DejaVu Sans"><rect width="100%" height="100%" fill="#fff"/>',
         '<text x="30" y="36" font-size="22" font-weight="bold">Cut diagram - two 4x8 sheets of 3/4" (19 mm) MDF, kerf 1/8" (3 mm)</text>']
    def sheet(ox, oy, name, pieces):
        o.append(f'<text x="{ox}" y="{oy-10}" font-size="17" font-weight="bold">{name}</text>')
        o.append(f'<rect x="{ox}" y="{oy}" width="{SHEET[0]*S}" height="{SHEET[1]*S}" fill="#eee" stroke="#000" stroke-width="2"/>')
        for x, y, w, h, lab, col in pieces:
            o.append(f'<rect x="{ox+x*S:.1f}" y="{oy+y*S:.1f}" width="{w*S:.1f}" height="{h*S:.1f}" fill="{col}" stroke="#333"/>')
            fs = 12 if h * S > 30 else 10
            o.append(f'<text x="{ox+(x+w/2)*S:.1f}" y="{oy+(y+h/2)*S+4:.1f}" font-size="{fs}" text-anchor="middle">{lab}</text>')
    p1 = [(0, 0, BED_W, BASE_FRONT, f"BASE FRONT HALF {BED_W*25.4:.1f} x {BASE_FRONT*25.4:.1f} mm", "#d9c2a0"),
          (0, BASE_FRONT + KERF, BED_W, SHEET[1] - BASE_FRONT - KERF, "spare stock", "#eee")]
    x = BED_W + KERF
    for k in range(6):
        p1.append((x, 0, strip_w(k), 48, f"S{k+1}", "#f2d9b3")); x += strip_w(k) + KERF
    sheet(30, 80, f"SHEET 1 ({SHEET[0]*25.4:.0f} x {SHEET[1]*25.4:.0f} mm) - base front half + strip blank 1", p1)
    capd = RAIL_D
    p2 = [(0, 0, BED_W, BASE_REAR, f"BASE REAR HALF {BED_W*25.4:.1f} x {BASE_REAR*25.4:.1f} mm", "#d9c2a0"),
          (0, BASE_REAR + KERF, TOP_W, capd, f"REAR RAIL {TOP_W*25.4:.0f} x {capd*25.4:.0f} mm", "#f2d9b3")]
    y = BASE_REAR + capd + 2 * KERF
    n = 0
    while y + STRIP_W <= SHEET[1] + 1e-6:
        p2.append((0, y, 48, STRIP_W, f"spare strip {STRIP_W*25.4:.1f} x 1219 mm", "#fbeed8")); y += STRIP_W + KERF; n += 1
    x = BED_W + KERF
    p2.append((x, 0, EDGE_W, 48, "S7", "#f2d9b3")); x += EDGE_W + KERF
    m = 0
    while x + STRIP_W <= SHEET[0] - 10.5:
        p2.append((x, 0, STRIP_W, 48, "spare", "#fbeed8")); x += STRIP_W + KERF; m += 1
    rest = SHEET[0] - x
    p2.append((x, 0, rest, 14, "DATUM SQUARE", "#9fd3b0"))
    p2.append((x, 14 + KERF, rest, 48 - 14 - KERF, "offcut", "#ddd"))
    sheet(30, 590, f"SHEET 2 ({SHEET[0]*25.4:.0f} x {SHEET[1]*25.4:.0f} mm) - base rear half, rear rail, strip blank 2 (S7 + spares), datum square", p2)
    o.append('<text x="30" y="1068" font-size="14">Retail 3/4" MDF "4x8" usually measures 1245 x 2464 mm (49 x 97"), some 1219 x 2438 - measure; extra becomes offcut.</text>')
    o.append('<text x="30" y="1086" font-size="14">Rip strips on a table/track saw; exact width is not critical (+/- 0.8 mm), the slot spacers set the gaps.</text>')
    o.append('</svg>'); open(path, "w").write("\n".join(o))
    return n + m

# ------------------------------------------------------------------ text content
def svg_nest(path):
    bx, by = nest_blank(); S = 18; pad = 50
    W = bx * S + 2 * pad; H = by * S + 2 * pad + 40
    X = lambda x: pad + x * S; Y = lambda y: H - pad - y * S
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" font-family="DejaVu Sans"><rect width="100%" height="100%" fill="#fff"/>',
         f'<text x="{pad}" y="32" font-size="20" font-weight="bold">Strip nest (option 2B): blank {bx*25.4:.1f} x {by*25.4:.1f} mm, strips along X</text>',
         f'<rect x="{X(0)}" y="{Y(by)}" width="{bx*S}" height="{by*S}" fill="#eee" stroke="#000" stroke-width="2"/>']
    for i, (x, y, w, h) in enumerate(nest_strips()):
        o.append(f'<rect x="{X(x)}" y="{Y(y+h)}" width="{w*S}" height="{h*S}" fill="#f2d9b3" stroke="#7a5a3a" stroke-width="2"/>')
        for tx in (0.2, 0.5, 0.8):
            for ty in (y, y + h):
                o.append(f'<rect x="{X(x+w*tx)-6}" y="{Y(ty)-4}" width="12" height="8" fill="#c0392b"/>')
        lab = "S1 / S7 (edge strip)" if i == 0 and EDGE_W > STRIP_W + 1e-6 else ("S2-S6 / spare" if EDGE_W > STRIP_W + 1e-6 else "strip")
        o.append(f'<text x="{X(x+w/2)}" y="{Y(y+h/2)+6}" font-size="16" text-anchor="middle">{lab}: {h*25.4:.1f} x {STRIP_L*25.4:.1f} mm</text>')
    o.append(f'<text x="{X(0)}" y="{H-14}" font-size="14">FRONT (origin = blank front-left). Red = tabs. Gap {NEST_GAP*25.4:.1f} mm, 1/4" bit, profile outside. Clamp the front and rear waste edges.</text>')
    o.append('</svg>'); open(path, "w").write("\n".join(o))

def mm_first(t):
    """turn every  1.5" (38.1 mm)  into  38.1 mm (1.5")  and  2" x 3" (50.8 x 76.2 mm)  into  50.8 x 76.2 mm (2" x 3")"""
    import re
    n = r'\d+(?:[-. ]\d+)?(?:/\d+)?(?:\.\d+)?"'
    t = re.sub(rf'({n} x {n}) \((\d[\d.]* x \d[\d.]*) mm\)', r'\2 mm (\1)', t)
    return re.sub(rf'(?<![\d./-])({n}) \((\d[\d.]*(?:-\d[\d.]*)?) mm\)', r'\2 mm (\1)', t)

def U(v, p=3):
    """inch value with metric in brackets"""
    return f'{v:.{p}f}" ({v*25.4:.1f} mm)'

def UU(a, b, p=3):
    return f'{a:.{p}f}" x {b:.{p}f}" ({a*25.4:.1f} x {b*25.4:.1f} mm)'

def frac_in(v, den=64):
    from fractions import Fraction
    return str(Fraction(round(v * den), den))

SPACER_TIP = (f"Spacer: anything exactly {SLOT_W*25.4:.1f} mm ({frac_in(SLOT_W)}\") thick that drops into the slot opening on edge and stands up between two strips. "
              f"Best: a {frac_in(SLOT_W)}\" x 3/4\" (9.5 x 19 mm) aluminium flat bar, 900-1200 mm (36-48\") long, from a hardware store's metal rack or Amazon. "
              + (f"A spare T-track turned on its side works the same way (its height becomes the gap). " if abs(TRACK_H - SLOT_W) < 0.003 else "")
              + f"No bar? Use {frac_in(SLOT_W)}\" drill bits held by their shanks, or drill blanks: two per gap, one near each end. "
              + "One spacer is enough: lay a strip against it, clamp the strip, then move the spacer to the next gap. Check with calipers that it slides into your slot without forcing.")

def limits():
    """size and cutting limits: (what, X, Y, note). Lengths come from Sienci's drawing; positions from REACH_X0/Y0."""
    d2 = lambda a: f'{a:.2f}" ({a*25.4:.1f} mm)'
    z = GANTRY_CLEAR - 2 * THK
    rows = [
     ("Bed (permanent base board)", d2(BED_W), d2(D_TOTAL), f"two halves, front {BASE_FRONT*25.4:.1f} mm and rear {BASE_REAR*25.4:.1f} mm deep; {d2(THK)} thick"),
     ("Clear width between the Y rails", d2(FRAME_IN_W), "-", "the widest sheet that physically fits"),
     ("Work surface (strips + rear rail)", d2(TOP_W), d2(RAIL_END), f"{d2(2*THK)} above the crossbeams"),
     ("Spindle travel", d2(TRAVEL_X), d2(TRAVEL_Y), (f"this machine's $130 / $131 less the 1.5 mm homing pull-off. Z: Sienci gives {d2(TRAVEL_Z)}, the controller is set to 170 mm ($132)" if REACH_MEASURED else f"Z travel {d2(TRAVEL_Z)}. Check yours: $130, $131, $132 in gSender (mm)")),
     (f"Largest part profiled all round, {BIT_D:g}\" bit", d2(TRAVEL_X - BIT_D), d2(TRAVEL_Y - BIT_D), f"travel minus one bit diameter, no margin. Plan on {d2(TRAVEL_X - BIT_D - 0.34)} x {d2(TRAVEL_Y - BIT_D - 0.25)}"),
     ("Largest part against the datum square (G54)", d2(REACH_X1 - DATUM_X - BIT_D / 2), d2(REACH_Y1 - DATUM_Y - BIT_D / 2), ("from this machine's measured reach" if REACH_MEASURED else "depends on REACH_X0 / REACH_Y0: exact once you have measured them (Step 7)")),
     ("Largest pocket / engraving area (bit centre)", d2(TRAVEL_X), d2(TRAVEL_Y), "plus the bit radius on each side"),
     ] + [(f"Area the {b:g}\" surfacing bit covers", d2(TRAVEL_X + b), d2(TRAVEL_Y + b), "") for b in SURF_BITS] + [
     ("Sheets longer than the travel", "48\" (1219 mm) wide", "96\" (2438 mm) in 2 passes", "registration pins, Part 5; only what is under the spindle in each pass is cut"),
     ("Height under the gantry", "-", "-", f"{d2(z)} above the work surface ({d2(GANTRY_CLEAR)} above the crossbeams less the two {d2(THK)} layers)"),
     ("Thickest through-cut", "-", "-", "raise Z fully and measure collet nut to work surface = H. Stock + bit stick-out must fit in H and the bit must stick out at least the stock thickness, so about H / 2"),
    ]
    return [tuple(mm_first(c) for c in r) for r in rows]

def content(spares):
    capd = RAIL_D; fd = filler[3]; wear = CBORE_DEPTH - HEAD_H - WEAR_MIN
    nb = nest_blank()
    rows = [
    ("h1", "AltMill MK2 4x4 - Two-Layer T-Track Spoilboard"),
    ("p", "A permanent MDF base layer with six T-tracks set flush in dados, covered by seven replaceable top strips and a narrow rear rail. "
          "Only the tracks' slot openings stay exposed. Every hole, dado and the grid is machined by the AltMill itself, so the strips always land in the same place. "
          "Sizes are given in millimetres with inches in brackets. The DXF files come in both units (dxf/inch and dxf/mm)."),
    ("h2", "Verified specs"),
    ("p", "Checked in December 2026 against Sienci's MK2 4x4 Key Dimensions drawing and assembly manual."),
    ("li", f"Machine: Sienci's MK2 4x4 Key Dimensions drawing gives X max travel 49.84\" (1265 mm), Y max travel 49.25\" (1251 mm), Z max travel 6.35\" (161 mm), 6.25\" (159 mm) under the gantry, 51.93\" (1319 mm) clear between the Y rails and a frame 57.95\" (1472 mm) deep. Overall machine size is 62.9\" x 62\" (1598 x 1575 mm). This design uses TRAVEL_X = {U(TRAVEL_X,2)} and TRAVEL_Y = {U(TRAVEL_Y,2)}" + (", which are this machine's own controller settings ($130 = 1260, $131 = 1248, read 2026-12-16; $132 = 170) less the 1.5 mm homing pull-off, which the controller takes off the far end of each axis." if REACH_MEASURED else ". Check yours in gSender ($130 = X, $131 = Y, in mm).")),
    ("li", (f"Where that travel sits on the board is not published, so it was measured on this machine: the spindle centre reaches from X {REACH_X0*25.4:.1f} to {REACH_X1*25.4:.1f} mm and Y {REACH_Y0*25.4:.1f} to {REACH_Y1*25.4:.1f} mm from the base's front-left corner ({REACH_X0:.3f}..{REACH_X1:.3f}\" and {REACH_Y0:.3f}..{REACH_Y1:.3f}\"). Every hole in this design sits at least {min(cut_margins().values()):.2f}\" ({min(cut_margins().values())*25.4:.1f} mm) inside that. If a homing sensor, the pull-off or $130/$131 ever change, measure again (Part 1.2) and re-run the script." if REACH_MEASURED else
f"Where that travel sits on the board is NOT published. Scaled off the drawing, the spindle centre reaches from about X {REACH_X0:.2f}\" to {REACH_X1:.2f}\" and Y {REACH_Y0:.2f}\" to {REACH_Y1:.2f}\" measured from the base's front-left corner, give or take 0.2\" (5 mm). Every hole in this design sits at least {min(cut_margins().values()):.2f}\" ({min(cut_margins().values())*25.4:.0f} mm) inside that, but you MUST replace REACH_X0 and REACH_Y0 with your own readings (Part 1.2) and re-run the script before cutting.")),
    ("li", "With the optional ATC tool rack installed, Sienci quotes the 4x4's usable cutting area as 42.8\" (1087 mm). Sienci doesn't say which axis; if it is Y, the 2-pass 8 ft sheet method needs 3 passes (see Part 5)."),
    ("li", f"Bed: 5 crossbeams about 75 mm (2.95\") wide; the drawing gives 13.96\" (354.6 mm) between their bolt lines. Measured in Sienci's CAD they span 0-75, 354-428, 708-783, 1063-1137 and 1397-1472 mm from the front. The AltMill ships as a bare frame with no table surface. The surface Sienci's manual tells you to make is one sheet {UU(BED_W, 48, 2)} of 3/4\" MDF, front edge flush with the front of the machine; it stops about 7\" (178 mm) short of the rear crossbeam. This base is the same width but runs the full {U(BASE_D,2)}, so it rests on all five."),
    ("li", f"Base fastening: Sienci's manual specifies #6 or #8 x 3/4\" wood screws for the single 3/4\" sheet it describes; this build uses #8 x 5/8\" because the base is skimmed and a tip that ends close under the surface raises a bump in MDF, right where the strips sit. Before driving any, push one screw up through a crossbeam hole and check it stands no more than 9/16\" (14 mm) above the beam. They are driven from UNDERNEATH through the factory holes in each crossbeam (12 holes of 0.17\" per beam, 60 in all; Sienci uses 4 per beam). A screw under a dado or insert hole would break through, so use only the hole columns at X = " + ", ".join(f"{x:.2f}\"" for x in cb_safe()) + f" (measured from the base's left edge). They are at least 0.9\" (23 mm) from every cut. These positions are scaled off the drawing: check them against your beams. They are drawn in 01_BASE as REF_CROSSBEAM_SCREW_USE / _AVOID."),
    ("li", f"MDF: retail '3/4\" 4x8' sheets measure 0.745-0.750\" (18.9-19.1 mm) x 49\" x 97\" (1245 x 2464 mm) at Home Depot and Lowe's; some sellers ship 48\" x 96\". The cut plans assume {UU(SHEET[1], SHEET[0], 1)}. Measure yours."),
    ("li", f"T-track: common 48\" tracks are 3/4\" (19.1 mm) wide. Height is 3/8\" (9.5 mm) on most (Grizzly and similar) but 1/2\" (12.7 mm) on some (McMaster-Carr). The slot opening is usually 3/8\" (9.5 mm). This design uses {U(TRACK_W)} x {U(TRACK_H)} with a {U(SLOT_W)} opening. MEASURE YOUR TRACK and set TRACK_W/TRACK_H/SLOT_W."),
    ("li", f"Threaded inserts: 1/4-20 soft-wood inserts (E-Z Lok / E-Z Hex type) take a 23/64\" hole. The design uses {U(INSERT_D)}. Test in a scrap of the same MDF first. The base inserts here are FLANGED (lipped) and {INSERT_LEN*25.4:.1f} mm long, longer than the base is thick: each base hole is cut right through with a {U(INSERT_FLANGE_D)} x {U(INSERT_FLANGE_DEPTH)} recess for the lip, the insert ends {(INSERT_LEN+INSERT_FLANGE_DEPTH-THK)*25.4:.1f} mm below the base, and so every insert row sits in an open span between crossbeams. The strip (clamp) inserts must be FLUSH and no longer than 13 mm."),
    ("li", f"Seam: on the centre of beam 3 ({U(SEAM_Y,2)} from the front). Beam 3's screw holes are about {CB_HOLE_Y[2]-SEAM_Y:.1f}\" behind the seam, so they only catch the REAR half: run a bead of wood glue along the seam when you lay the halves. The six tracks and seven strips also bridge it."),
    ("h2", "Bed size and cutting limits"),
    ] + [("li", f"{a}: " + ((f"X {x}, Y {y}. " if y != "-" else f"{x}. ") if x != "-" else "") + n[:1].upper() + n[1:]) for a, x, y, n in limits()] + [
    ("h2", "Design summary"),
    ("li", f"Layer 1 (permanent base): {UU(BED_W, D_TOTAL, 2)}, no gaps, resting on all 5 crossbeams. It's two halves split front/back: FRONT {UU(BED_W, BASE_FRONT, 2)} and REAR {UU(BED_W, BASE_REAR, 2)}. The seam sits on the centre of the middle crossbeam, so both edges are fully supported (about 37 mm / 1.5\" each) and can't sag. A side-by-side (left/right) split is NOT used: that seam would cross the beams and hang unsupported for 11\" (279 mm) between each pair."),
    ("li", f"T-tracks: {N_TRACKS} x 48\" (1219 mm) running front-to-back at {U(PITCH)} pitch in CNC-cut dados {U(DADO_W)} wide x {U(TRACK_H)} deep, flush with the base top. Each dado is cut {U(DADO_REAR_EXT,2)} longer than the track at the rear, because the round bit leaves radiused corners a square track end can't enter. Centres X = " + ", ".join(f"{c:.3f}" for c in tracks) + " in."),
    ("li", f"Layer 2 (sacrificial): 7 strips {UU(STRIP_W, STRIP_L)}, except the two edge strips S1 and S7, which are {U(EDGE_W, 3)} wide so they reach out to the base edges, plus a REAR RAIL {UU(TOP_W, capd, 2)} behind them, the same thickness, drilled and surfaced together with the strips. Behind the rail the base is left bare or covered with an optional FILLER {UU(TOP_W, fd, 2)} of {U(FILLER_THK,2)} MDF or plywood: it sits {U(THK - FILLER_THK,2)} below the work surface, so it never needs surfacing and 8 ft sheets slide over it. The strips cover the track flanges ({U((TRACK_W-SLOT_W)/2)} each side), leave only the slot open and hold the tracks down."),
    ("li", f"Strip mounting (repeatable): {sum(len(v) for v in inserts.values())} x 1/4-20 inserts in the base, with counterbored 1/4-20 x 5/8\" LOW-HEAD socket cap screws (head {U(HEAD_D)} x {U(HEAD_H)}; {U(CBORE_D)} x {U(CBORE_DEPTH)} counterbore). The head top sits {U(CBORE_DEPTH-HEAD_H)} below the surface, which gives {U(wear,2)} of surfacing wear per strip. Standard socket heads (1/4\" high) also fit but halve that."),
    ("li", f"Dog holes: {len(dogs)} x {U(DOG_D)} holes through the strips, 6 per strip on its centreline (Y = " + ", ".join(f"{y:g}" for y in DOG_ROWS) + " in). The dog rests on the base. They're renewed with the strip."),
    ("li", f"Clamp inserts: {len(holds)} x 1/4-20 inserts in the strips, 5 per strip between the dogs (Y = " + ", ".join(f"{y:g}" for y in HOLD_ROWS) + f" in). They're driven from the underside, so the clamp pulls the insert into the wood. Under each one is a {U(HOLD_RELIEF_D)} x {U(HOLD_RELIEF_DEPTH)} relief hole in the base."),
    ("li", f"Grid: V-engraved lines every {GRID_MINOR*25.4:.0f} mm ({GRID_DEPTH[0]:g} mm deep) with heavier lines every {GRID_MAJOR*25.4:.0f} mm and a border ({GRID_DEPTH[1]:g} mm deep), measured from the DATUM and kept inside machine reach."),
    ("li", f"Datum square: a CNC-cut L located on 4 x 3/8\" (9.5 mm) dowel pins. Its inside corner is the DATUM, {DATUM_X*25.4:g} mm in X and {DATUM_Y*25.4:g} mm in Y from the base corner = G54 = your VCarve X0/Y0 (bottom-left). A {U(SQUARE_NOTCH,2)} round relief at the inside corner lets a sharp stock corner seat fully."),
    ("li", f"Full-sheet registration: 3/8\" pin holes in two columns X = {REG_X[0]*25.4:.1f} and {REG_X[1]*25.4:.1f} mm ({REG_X[0]:.3f}\" and {REG_X[1]:.3f}\"; 1\" inside each long edge of a 48\" sheet), rows every 2\" (50.8 mm) from Y = {REG_ROWS[0]:g}\" to {REG_ROWS[-2]:g}\" plus Y = {REG_ROWS[-1]:g}\" in the rear rail. Rows {REG_ROWS[0]:g}\" and {REG_ROWS[0]+SHIFT:g}\" are exactly {U(SHIFT,1)} apart for 8 ft sheets, and both are inside the Y travel."),
    ("li", f"Fixturing: T-tracks, dogs, clamp inserts, pins/fences, screws or brads into the strips, tape and CA glue, and full-sheet pins."),
    ("h2", "Do I need more T-tracks?"),
    ("p", "No. Six tracks about 7.2\" (183 mm) apart, plus the dogs and clamp inserts between them, give a clamp point every 3.6\" (91 mm) across the bed and every 4\" (102 mm) along it. Buy clamps and longer studs instead."),
    ("h2", "Before you start - measure these"),
    ("li", "Machine travel: gSender console, send $$ and note $130 (X) and $131 (Y) in mm. Divide by 25.4 and set TRAVEL_X/TRAVEL_Y."),
    ("li", f"Where the travel sits on the base (Part 1.2): REACH_X0 and REACH_Y0. Re-run make_spoilboard.py; the self-check must end with ALL CHECKS PASS. The cuts need the spindle centre to cover X {cut_span()[0]:.2f}-{cut_span()[1]:.2f}\" and Y {cut_span()[2]:.2f}-{cut_span()[3]:.2f}\"."),
    ("li", "That the rear crossbeam's top is clear (the base rests on it), MDF thickness (THK), T-track width, height, slot opening AND length (TRACK_W/H, SLOT_W, STRIP_L) and a test hole for your inserts (INSERT_D)."),
    ("li", "Height: the two layers put the work surface 1.5\" (38 mm) above the crossbeams, 3/4\" (19 mm) higher than the single sheet in Sienci's manual, leaving about 4.75\" (120 mm) under the gantry. For 8 ft sheets nothing at the front or rear of the frame may stand above that surface; allow 4 ft (1.2 m) of clear space plus a roller stand at the front and the back."),

    ("h2", "PART 1 - Permanent spoilboard (base layer, built once)"),
    ("h3", "1.1 Manual cuts (always by hand: these parts are longer than the machine's travel)"),
    ("li", f"Sheet 1: crosscut a {U(BED_W,2)} piece, then rip BASE FRONT HALF {UU(BED_W, BASE_FRONT, 2)}. Keep the offcut ({UU(nb[0], nb[1], 2)}): it's the strip blank for Part 2."),
    ("li", f"Sheet 2: crosscut a {U(BED_W,2)} piece, then rip BASE REAR HALF {UU(BED_W, BASE_REAR, 2)} and the REAR RAIL {UU(TOP_W, capd, 2)}. Optional: cut the FILLER {UU(TOP_W, fd, 2)} from {FILLER_THK:g}\" MDF or plywood. Keep the offcut ({UU(nb[0], nb[1], 2)}) as the second strip blank."),
    ("li", "Use a track saw or a circular saw against a straightedge. The base edges only need to be straight; rip the rail with parallel edges; the CNC references everything else."),
    ("h3", "1.2 Install and set coordinates"),
    ("li", "The AltMill comes as a bare frame, so the base goes straight onto the crossbeams (if a sheet is already fitted, unscrew it from underneath first). Lay the FRONT HALF with its front edge flush with the front of the machine and the REAR HALF tight behind it (glue in the seam), centred between the Y rails. From underneath, drill a 7/64\" (3 mm) pilot hole up through each crossbeam hole you will use, no deeper than the screw (tape on the bit 5/8\" from the tip), so the screw doesn't push up a ring of MDF between base and beam. Then drive #8 x 5/8\" wood screws through the crossbeam holes at X = " + ", ".join(f"{x:.2f}\"" for x in cb_safe()) + " only (4 per beam). The front half gets beams 1 and 2, the rear half beams 3, 4 and 5."),
    ("li", f"Home the machine (always home before using these offsets). With a square, mark a cross {DATUM_X*25.4:g} mm from the base's left edge and {DATUM_Y*25.4:g} mm from its front edge, and jog a V-bit exactly over it. The spindle cannot reach the corner itself. In the gSender console, in mm mode (G21), run  G10 L20 P4 X{DATUM_X*25.4:g} Y{DATUM_Y*25.4:g}  (G57 = base corner) and  G10 L20 P1 X0 Y0  (G54 = DATUM)."),
    ("li", "Measure the reach: select G57, jog slowly to the left travel limit and note the X work position, then to the front limit and note Y. Put them in REACH_X0 and REACH_Y0 (inches), run make_spoilboard.py again and use the DXFs it writes. Do not skip this: the grid, the dado fronts and all the checks depend on it."),
    ("li", "Check the scale: with the V-bit, prick two marks 40\" (1000 mm) apart along X and two along Y, and measure them with a good tape or rule. If either is off by more than 1/64\" (0.4 mm), calibrate the axis in gSender before cutting anything."),
    ("li", "If you'll machine the strips (Part 2B), cut the first set NOW, on the bare base before it is surfaced, so the surfacing pass removes the cut marks. There are no tracks yet, so screw the blank down through its waste edges."),
    ("h3", "1.3 Machine the base"),
    ("li", f"Surface the base lightly, {SURF_BASE_DEPTH*25.4:.1f} mm ({SURF_BASE_DEPTH:.3f}\"), over the whole footprint of the strips and the rear rail (front edge to just past Y = {U(RAIL_END,1)}) and across the full X reach. Ready-made programs: gcode/surface_BASE_once_{bit_tag(SURF_BITS[0])}.gcode" + (f" (or _{bit_tag(SURF_BITS[1])} for the smaller bit)" if len(SURF_BITS) > 1 else "") + ", with Z0 set on the base top. Or pocket the SURFACE_BASE layer of 05_SURFACING in VCarve, or use gSender's Surfacing tool. Strips and rail then all sit on the same skimmed surface."),
    ("li", f"VCarve job {UU(BED_W, D_TOTAL)}, thickness {U(THK)}, origin bottom-left, G57. Import dxf/inch or dxf/mm 01_BASE... Toolpaths with a 1/4\" (6.35 mm) end mill: DADO pockets {U(TRACK_H)} deep; INSERT holes {U(INSERT_D)} x {U(INSERT_DEPTH)}; CLAMP STUD RELIEF holes {U(HOLD_RELIEF_D)} x {U(HOLD_RELIEF_DEPTH)}. Leave every REF layer alone."),
    ("li", "Cut ONE dado first and test-fit a track: its top should be flush or up to 0.010\" (0.25 mm) low, with no side play. Adjust the depth or DADO_CLR if not, then cut the rest. " + (f"The spindle stops just short of the front edge, so pare the front {max(DADO_Y0,0)+BIT_D/2:.2f}\" ({(max(DADO_Y0,0)+BIT_D/2)*25.4:.0f} mm) of each dado square with a chisel. " if DADO_Y0 > -BIT_D/2 + 1e-6 else "") + "Screw the tracks through their own holes with screws that can't exit the base (#6 x 3/8\" / M3.5 x 10 typical). Tracks start flush at the front edge, so T-bolts slide in from the front."),
    ("li", "Do NOT drive the base inserts yet: the top job cuts 1 mm into their recesses (Part 2C)."),

    ("h2", "PART 2 - Top strips (choose A or B, then do C and D)"),
    ("h3", "2A. Manual cuts (table saw or track saw)"),
    ("li", f"Rip strip blank 1 into S1 ({U(EDGE_W, 3)} wide) and 5 strips {UU(STRIP_W, STRIP_L)} (S2-S6); rip blank 2 into S7 ({U(EDGE_W, 3)}) plus spares. The width tolerance is +/-1/32\" (0.8 mm); the slot spacers set the gaps. Crosscut to {U(STRIP_L,1)} long."),
    ("li", "Label each strip S1 to S7 on the underside, with the front end marked. Optional: seal the edges and underside with shellac."),
    ("h3", "2B. Machine cuts (the AltMill cuts its own strips)"),
    ("li", f"Lay a strip blank ({UU(nb[0], nb[1], 2)}) with its long side left-right (along X). The strips run along X because 48\" + bit (about 48.3\", 1226 mm) fits the {TRAVEL_X:g}\" X travel with room to spare."),
    ("li", "Hold the blank by its front and rear waste edges: screws into the base for the first set (no tracks yet), T-track clamps for later sets. Add double-sided tape under the middle."),
    ("li", f"VCarve job {UU(nb[0], nb[1], 2)}, origin bottom-left = the blank's front-left corner (jog to it; X/Y accuracy here doesn't matter). Import 04_STRIP_NEST_blank.dxf from dxf/inch or dxf/mm. Profile OUTSIDE each strip outline with a 1/4\" (6.35 mm) compression or downcut bit, 3 passes, through plus 0.2 mm (0.008\"), with 3 tabs per long side (0.125\" / 3 mm thick)."),
    ("li", f"The nest places one edge strip {U(EDGE_W, 3)} wide and 5 strips {UU(STRIP_W, STRIP_L)}, {U(NEST_GAP)} apart. Blank 1 gives S1-S6; blank 2 gives S7 plus 5 spares. Cut the tabs, sand the tab marks flush and label the strips."),
    ("li", "For later replacements, cut on top of the existing strips (that's what they're for), or with the blank raised on a scrap sheet."),
    ("h3", "2C. Install and drill in place (both A and B)"),
    ("li", f"Lay the strips front-flush with slot spacers ({U(SLOT_W)} drill blanks or hardwood) in each gap, then the REAR RAIL tight behind them, centred left-right. " + SPACER_TIP + f" Hold the strips with T-track clamps in the neighbouring slots and the rail with two T-track clamps reaching back over it (or a small screw near each end, clear of the hole positions)."),
    ("li", f"With 02_TOP... in G57: CBORE pockets {U(CBORE_DEPTH)}, then the THRU, PIN, DOG and CLAMP_INSERT holes, through the strip and {THRU_OVER*25.4:g} mm more ({(THK+THRU_OVER)*25.4:.2f} mm). Select one piece's layers to drill a single replacement strip."),
    ("li", f"The rear rail gets {len(inserts['RAIL'])} machine screws and the two rear registration pin holes, all inside the machine's reach. The optional FILLER behind it is out of reach: fasten it BY HAND with {len(CAP_HAND)} countersunk #8 x 1\" wood screws (REF_FILLER_SCREW_BY_HAND), leaving a 1/16\" (1.5 mm) gap to the rail so the rail can be lifted out."),
    ("li", f"Lift the strips and drive the {sum(len(v) for v in inserts.values())} FLANGED inserts into the base, square, until each lip sits below the surface in its recess."),
    ("li", "Lift each strip, flip it, drive its 5 clamp inserts from the underside flush to 1/32\" (0.8 mm) below the bottom face, and flip it back. Use flush hex-drive inserts so nothing sticks out under the strip."),
    ("li", "Screw down with 1/4-20 x 5/8\" low-head socket cap screws. Remove the spacers."),
    ("h3", "2D. Surface and engrave"),
    ("li", f"Surface the strips and rear rail {SURF_TOP_DEPTH*25.4:.1f} mm ({SURF_TOP_DEPTH:.3f}\") per pass with gcode/surface_TOP_strips_rail_{bit_tag(SURF_BITS[0])}.gcode (Z0 on the highest point of the top; repeat until the whole surface is cut), or the SURFACE_TOP layer of 05_SURFACING in VCarve. Then engrave the grid with gcode/engrave_GRID_60deg_vbit.gcode (60 degree V-bit, Z0 on the surfaced top): continuous lines, 0.5 mm deep every 25 mm and 1 mm deep every 100 mm, cut back and forth with a 2 mm lift between lines. Or use the GRID layers in VCarve."),
    ("li", f"The {U(SURF_BITS[0],1)} bit reaches {REACH_Y1 + SURF_BITS[0]/2 - RAIL_END:.2f}\" ({(REACH_Y1 + SURF_BITS[0]/2 - RAIL_END)*25.4:.0f} mm) past the back of the rail, so the whole top layer is surfaced and nothing stands above it. Remove dogs, pins and clamp studs first; the low screw heads are {U(CBORE_DEPTH-HEAD_H)} down."),

    ("h2", "PART 3 - Datum square (common square for VCarve)"),
    ("li", f"Cut 03_DATUM_SQUARE.dxf from a 3/4\" leftover at least {SQ_JOB:g}\" ({SQ_JOB*25.4:.0f} mm) square, anywhere on the bed (job origin = the leftover's front-left corner). Z zero: best on the spoilboard beside it (VCarve: Machine Bed), so the cut stops 0.25 mm into the board whatever the leftover's thickness; or on the leftover's top (VCarve: Material Surface). Cut the 4 pin holes first, then profile OUTSIDE. The pin holes and both inside edges come from the same job, so once pinned its inside edges sit on X = {U(DATUM_X,1)} and Y = {U(DATUM_Y,1)}."),
    ("li", "Pin it in and push the stock into the corner. In VCarve set origin = bottom-left and run in G54. Only Z needs probing. Check it once: clamp a scrap in the corner, cut a 4\" (100 mm) square profile at X1 Y1, and measure that its edges are 1\" (25.4 mm) from the scrap's edges."),

    ("h2", "PART 4 - Using the dogs and clamp inserts"),
    ("li", "Dogs: two dogs in a row make a fence, and a third in the next strip makes a stop. Clamp with T-track clamps or a cam clamp in a dog hole. Keep dogs lower than the stock."),
    ("li", f"Clamp inserts: thread a 1/4-20 stud into the strip's insert at least {STUD_MIN_TURNS} full turns; it may reach at most {U(stud_depth_limits()[1], 2)} below the work surface, into the base relief hole, and must never bottom out there or it jacks the strip up. Slot a clamp bar over it with the nose on the work and the heel on a step block the same height as the work or slightly higher, keep the stud closer to the work than to the heel, then a washer and star knob, hand tight. Set the toolpath Safe Z above the tallest clamp. Vacuum chips out of the inserts before surfacing."),

    ("h2", "PART 5 - Full 4x8 sheet in two passes"),
    ("li", f"One-time setup, the work offset for sheets: select G57, send  G21  then  G0 X{DATUM_X*25.4:g} Y{REG_ROWS[0]*25.4:g}  (mm), then  G10 L20 P3 X0 Y0. G56 is now the sheet origin: X0 = the edge-stop line, Y0 = registration row {REG_ROWS[0]:g}\"."),
    ("li", f"VCarve Pro/Aspire: job 48\" x 96\", origin bottom-left, Toolpaths > Tiling, tile height {U(SHIFT,1)}. Tile 1 is the sheet's front half, tile 2 its rear half. Add two {PIN_D:.3f}\" pin holes on the tile line at X = {REG_X[0]-DATUM_X:g}\" and {REG_X[1]-DATUM_X:g}\", Y = {SHIFT:g}\" (in tile 2 they are at Y = 0). Keep parts 1/4\" (6 mm) from the sheet ends and 1-1/4\" (32 mm) from the long edges."),
    ("li", f"Pass 1 (tile 2): pull the datum square. Put pins in 2-3 EDGE STOP holes (X = {EDGE_STOP[0][0]:.4f}\"; their edges are on X = {DATUM_X*25.4:g} mm). Put two more pins in the END STOP holes in the rear rail (X = {END_STOP[0][0]:.3f}\" and {END_STOP[1][0]:.3f}\", Y = {END_STOP[0][1]:.4f}\"; their front edges are on Y = {SHIFT+REG_ROWS[0]:g}\"). Slide the sheet in from the front, long edge on the edge-stop pins, until its REAR end touches an end-stop pin; the front half rests on a roller stand. The long edge sets the angle: if the sheet's end is not square it touches only one end pin, which is fine. The sheet's rear end is now exactly on G56 Y = {SHIFT:g}\". Fasten it in the margins and pull the end-stop pins."),
    ("li", "In G56, cut the two pin holes first, drop pins through the sheet into the strip holes below, then run the rest of tile 2."),
    ("li", f"Pass 2 (tile 1): pull the pins, slide the sheet straight back until its two holes sit over row Y = {REG_ROWS[0]+SHIFT:g}\" ({(REG_ROWS[0]+SHIFT)*25.4:.1f} mm), drop the pins in, fasten and run tile 1 in G56. The sheet has moved exactly {U(SHIFT,1)}."),
    ("li", "If the ATC rack shortens your Y travel to 42.8\": use 3 passes with a 32\" (812.8 mm) tile and rows " + f"{REG_ROWS[0]:g}\" and {REG_ROWS[0]+32:g}\" (set G56 the same way)."),

    ("h2", "Optional - a Z floor just above the T-tracks"),
    ("li", "The controller's Z soft limit can stop the spindle before a bit reaches the tracks. Home, check $20=1, and note your $132 (Z travel, mm). Fit your longest bit, lower it until it pinches a slip of paper on top of a T-track (over a slot gap), read the MACHINE Z position (for example -118.4) and send $132= that distance less 0.5 mm (for example $132=117.9)."),
    ("li", "The limit follows the spindle, not the bit tip: a longer bit can still reach the track (redo the setting), a shorter bit stops higher by the difference, and tool-length offsets are ignored. A job that goes below the floor stops with a soft-limit alarm. It is a backstop against a wrong Z zero; restore your original $132 to remove it."),
    ("h2", "PART 6 - Maintenance and strip replacement"),
    ("li", f"Surface 0.3-0.5 mm at a time. Replace a strip (or the rail) when about 1/8\" (3 mm) is left above the screw heads: that is after about {U(wear,2)} of total surfacing with low-head screws."),
    ("li", "Replacement: cut a strip by hand (2A) or on the machine (2B), then do 2C for that strip's layers only, then 2D. The base, tracks, datum and grid coordinates never change."),
    ("li", "Never surface the base again. Re-engrave the grid after each surfacing."),
    ]
    return [(k, mm_first(t)) for k, t in rows]

def vcarve_jobs():
    """VCarve Pro setup: (job title, file, job size, origin/WCS, [(layer, toolpath, tool, depth, notes)])"""
    bx, by = nest_blank()
    E = "1/4\" (6.35 mm) 2-flute end mill"
    T10 = f"{U(THK+THRU_OVER)} (thickness + {THRU_OVER*25.4:g} mm)"
    return [
     ("Job 1 - BASE program (once)", "01_BASE_dados_inserts_relief", UU(BED_W, D_TOTAL), "bottom-left, Z0 = base top (after the skim), run in G57", [
        ("DADO_POCKET_deep_*", "Pocket", E, U(TRACK_H), f"offset or raster; cut one and test-fit a track before the other five. The vectors run {U(DADO_REAR_EXT,2)} past the track end on purpose" + (f" and {-DADO_Y0:.2f}\" past the front edge (outside the job: that is intended)" if DADO_Y0 < 0 else "")),
        ("INSERT_RECESS_deep_*", "Pocket", E, U(INSERT_FLANGE_DEPTH), f"pocket the {U(INSERT_FLANGE_D)} circles: a recess for the lip of a flanged insert"),
        ("INSERT_HOLE_deep_*", "Pocket", E, U(INSERT_DEPTH), f"pocket the {U(INSERT_D)} circles; right through (all rows are between the crossbeams); test-fit one insert in scrap first"),
        ("CLAMP_STUD_RELIEF_deep_*", "Pocket", E, U(HOLD_RELIEF_DEPTH), "relief under each strip clamp insert"),
        ("REF_*", "none", "-", "-", "reference only, do not cut: base halves, crossbeams, track outlines, crossbeam screw holes (USE / AVOID), spindle reach")]),
     ("Job 2 - TOP program (strips + rear rail, in place)", "02_TOP_strips_rail_holes_grid", UU(BED_W, D_TOTAL), "bottom-left, Z0 = strip top, run in G57", [
        ("Sx_CBORE_deep_* / RAIL_CBORE_deep_*", "Pocket", E, U(CBORE_DEPTH), "screw counterbores; cut these first"),
        ("Sx_THRU_HOLE / RAIL_THRU_HOLE", "Pocket", E, f"START {CBORE_DEPTH*25.4:.2f} mm + CUT {(THK+THRU_OVER-CBORE_DEPTH)*25.4:.2f} mm", f"screw clearance {U(THRU_D)}. VCarve adds the two depths: the bottom is {(THK+THRU_OVER)*25.4:.2f} mm down. Never enter {(THK+THRU_OVER)*25.4:.2f} as the cut depth here. Run BEFORE the base inserts are driven: the {THRU_OVER*25.4:g} mm over-cut lands in the empty lip recess"),
        ("Sx_PIN_THRU / RAIL_PIN_THRU", "Pocket", E, T10, f"{U(PIN_D)} holes for 3/8\" pins; test one pin and adjust PIN_D for a snug push fit"),
        ("Sx_DOG_THRU", "Pocket (or Profile inside)", E, T10, f"{U(DOG_D)} dog holes"),
        ("Sx_CLAMP_INSERT_THRU", "Pocket", E, T10, f"{U(INSERT_D)}; insert driven from the underside"),
        (GRID_MINOR_L, "Profile, Machine vectors On", "60 deg V-bit", '0.020" (0.5 mm)', "after surfacing; continuous lines, already inside the spindle reach. Easier: the ready-made gcode/engrave_GRID_60deg_vbit.gcode"),
        (GRID_MAJOR_L, "Profile, Machine vectors On", "60 deg V-bit", '0.040" (1.0 mm)', "after surfacing; includes the border rectangle; the X0 and Y0 lines mark the datum."),
        ("REF_*", "none", "-", "-", "reference only: piece outlines, spindle reach, optional filler and its hand-drilled screws")]),
     ("Job 3 - DATUM SQUARE", "03_DATUM_SQUARE", UU(SQ_JOB, SQ_JOB, 2), "bottom-left = the leftover's front-left corner, Z0 = spoilboard top (Machine Bed, recommended) or stock top (Material Surface), G55 (zero X/Y on the leftover)", [
        ("SQUARE_PIN_HOLES", "Pocket", E, "through + 0.010\" (0.25 mm)", "cut first; same tool and same setup as the profile"),
        ("SQUARE_PROFILE_OUTSIDE", "Profile outside", E, "through + 0.010\" (0.25 mm)", f"3-4 tabs on the OUTER edges only, none on the two inside edges; last pass full depth for a clean wall. The {SQUARE_NOTCH*25.4:g} mm round pocket at the inside corner is the corner relief"),
        ("REF_STOCK_OUTLINE", "none", "-", "-", "minimum leftover size")]),
     ("Job 4 - STRIP NEST (machine-cut strips, option 2B)", "04_STRIP_NEST_blank", UU(bx, by, 2), "bottom-left = blank front-left corner, Z0 = blank top, any WCS", [
        ("STRIP_PROFILE_OUTSIDE", "Profile outside", "1/4\" (6.35 mm) compression or downcut", "through + 0.008\" (0.2 mm)", "3 passes, 3 tabs per long side 0.125\" (3 mm) thick"),
        ("REF_BLANK_OUTLINE", "none", "-", "-", "blank outline")]),
     ("Job 5 - SURFACING (or just run the ready-made files in gcode/)", "05_SURFACING", UU(BED_W, D_TOTAL), "bottom-left, run in G57, Z0 = the highest point of the surface being skimmed", [
        (" / ".join(f"SURFACE_BASE_{bit_tag(b)}_POCKET_deep_*" for b in SURF_BITS), "Pocket (raster along X)", "surfacing bit named in the layer", U(SURF_BASE_DEPTH), f"once only, before the dados. Use the ONE layer that matches your bit. {int(SURF_STEP*100)} % stepover, no ramp needed"),
        (" / ".join(f"SURFACE_TOP_{bit_tag(b)}_POCKET_deep_*" for b in SURF_BITS), "Pocket (raster along X)", "surfacing bit named in the layer", U(SURF_TOP_DEPTH), "strips + rear rail; repeat until everything is cut. The rectangle is the spindle reach plus the bit radius, so the bit centre runs to the travel limits. It reaches outside the job at the front: intended; turn off any 'limit to material' option"),
        ("REF_*", "none", "-", "-", "base outline, top pieces, spindle reach")]),
    ]

def vcarve_md():
    o = ["# VCarve Pro setup sheet - AltMill spoilboard", "",
         "VCarve's .crv format is closed, so these steps build it from the DXFs in a few minutes. Save the result as a .crv and reuse it.", "",
         "Surfacing needs no VCarve at all: gcode/ holds ready-to-run gSender programs for each bit (" + ", ".join(f'{b:g}\"' for b in SURF_BITS) + "), in mm, in G57. They are written for the REACH_X0 / REACH_Y0 values in make_spoilboard.py, so re-run the script after measuring yours.", "",
         "General: File > New, set the job size below, Z zero on the material surface (Job 3 can also use the machine bed), origin bottom-left. File > Import Vectors: the DXF from dxf/inch (job in inches) or dxf/mm (job in mm). Layers arrive named after their toolpath. Select a layer's vectors (Layers panel, right-click > Select Layer Vectors), then create the toolpath below.", "",
         "Before every job: home the machine and pick the work offset named below in gSender (G54 / G55 / G56 / G57). VCarve does not put the offset in the file. Holes smaller than about 0.30\" are pocketed with a straight plunge, so the end mill must be centre-cutting. The pocket toolpaths assume the bit really is 0.250\": measure a test hole and correct the tool diameter in VCarve if it is not.", "",
         f"Starting feeds in MDF on the AltMill: 1/4\" end mill 18,000 rpm, 2500 mm/min (100 ipm), 6 mm (1/4\") per pass, 750 mm/min (30 ipm) plunge or ramp. V-bit 18,000 rpm, 2500 mm/min, 600 mm/min plunge. Surfacing: 1\" bit 18,000 rpm, 1-1/2\" bit 16,000 rpm (never above the max rpm marked on the bit), {SURF_FEED/25.4:.0f} ipm ({SURF_FEED} mm/min). Post processor: Grbl (mm) (*.gcode) for a mm job, Grbl (inch) (*.gcode) for an inch job; Sienci says not to use the .tap one. The G-code pages in Build_Guide.pdf show every form field by field.", ""]
    for title, f, size, org, rows in vcarve_jobs():
        o += [f"## {title}", (f"File: `{f}_inch.dxf` / `{f}_mm.dxf`" if f else "No DXF") + f" - job size {size} - origin {org}", "",
              "| Layer | Toolpath | Tool | Cut depth | Notes |", "|---|---|---|---|---|"]
        o += [f"| {a} | {b} | {c} | {d} | {e} |" for a, b, c, d, e in rows] + [""]
    return mm_first("\n".join(o))

def H(t): return (t, None, None, None)       # heading row in the shopping list
SHOP = [
 H("Hardware for the build"),
 ("48\" T-track, 3/4\" wide x 3/8\" high, 3/8\" slot, for 1/4\" T-bolts", str(N_TRACKS), "measure yours before cutting the dados", "48 inch t-track aluminum"),
 ("1/4\"-20 FLANGED threaded inserts for soft wood, hex-drive (BASE)", "60 + spares", f"{sum(len(v) for v in inserts.values())} in the base. Lip up to {INSERT_FLANGE_D*25.4 - 0.5:.1f} mm across sits in a {INSERT_FLANGE_D*25.4:g} mm recess; sold as 20 mm long, {INSERT_LEN*25.4:.1f} mm measured (the holes go right through). {INSERT_D*25.4:.1f} mm (23/64\") hole", "1/4-20 flanged threaded insert wood hex drive"),
 ("1/4\"-20 FLUSH threaded inserts for soft wood, hex-drive, no lip, 13 mm (1/2\") long or less (STRIPS)", f"{len(holds)} + 5 spare", f"5 per strip, driven from the strip's underside. Same {INSERT_D*25.4:.1f} mm (23/64\") hole. No lip, or the strip won't sit flat", "1/4-20 threaded insert wood hex drive 1/2 inch"),
 ("Threaded insert installation tool 1/4-20", "1", "keeps inserts square", "threaded insert installation tool 1/4-20"),
 ("1/4\"-20 x 5/8\" LOW-HEAD socket cap screws (head about 2.7 mm high)", "100", f"need {sum(len(v) for v in inserts.values())}; head up to {(CBORE_D*25.4 - 0.8):.1f} mm across fits the {CBORE_D*25.4:.1f} mm counterbore. Standard socket heads also fit but halve the wear life", "1/4-20 x 5/8 low head socket cap screw"),
 ("3/8\" x 1-1/2\" steel dowel pins", "10-pack", "datum square (4); for full sheets instead: edge stops (3) + end stops (2) + registration (2)", "3/8 x 1-1/2 dowel pins"),
 ("#8 x 5/8\" pan-head wood screws (base to crossbeams, from underneath)", "20", "4 per crossbeam. Sienci's spec is 3/4\" long; 5/8\" keeps the tip well below the skimmed base top", "#8 x 5/8 wood screws pan head"),
 ("7/64\" (3 mm) drill bit", "1", "pilot holes for the base screws, drilled from underneath through the crossbeam holes", "7/64 inch drill bit"),
 ("Flat-head screws for the track (#6 x 3/8\" or what fits your track's countersinks)", "1 box", "must not exit the 3/4\" base", "#6 x 3/8 flat head wood screws"),
 ("Wood glue", "1 small bottle", "base seam", "wood glue"),
 H("Bits (1/4\" shank)"),
 ("Spoilboard surfacing bit, 1-1/2\" (or 1\"), 1/4\" shank", "1", "surfaces the base once, then the strips and rail. Never run it above the max rpm marked on the bit", "spoilboard surfacing router bit 1-1/2 inch 1/4 shank"),
 ("1/4\" 2-flute UPCUT spiral end mill, solid carbide, centre-cutting, 1\" cut length", "1 (+1 spare)", "dados, every hole, datum square. Must be centre-cutting: the small holes are plunged. Measure its real diameter and enter it in VCarve", "1/4 inch upcut spiral end mill 2 flute carbide 1 inch cut length"),
 ("1/4\" COMPRESSION spiral bit, 2-flute carbide, 7/8\" to 1\" cut length (or a 1/4\" downcut)", "1", "machine route only (Step 12M): cuts the strips out of the blank with clean top and bottom edges", "1/4 inch compression spiral router bit 2 flute carbide"),
 ("60 degree V-bit, 1/4\" shank, carbide (a 90 degree works too, lines come out wider)", "1", "grid, 0.5-1 mm deep", "60 degree v groove router bit 1/4 shank carbide"),
 ("Countersink bit for #8 screws (hand drill)", "1", "only for the optional filler's screws", "countersink drill bit #8"),
 H("Work holding"),
 ("T-track hold-down clamp kit with 2-1/2\" to 3\" T-bolt studs (match YOUR track's bolt: 1/4-20 or 5/16-18)", "1 kit (8 clamps)", "studs must be 3/4\" longer than on a bare track", "t-track hold down clamp kit"),
 ("3/4\" round bench dogs (aluminium or brass) or low-profile CNC dogs", "4-8", "dog holes are 0.755\" through the 3/4\" strip; for 20 mm dogs set DOG_D = 0.790", "3/4 inch bench dogs"),
 ("CNC hold-down clamp kit, 1/4\"-20: slotted clamp bars, step blocks, studs, flange nuts (for the strip inserts)", "1 kit (4-6 clamps)", "must be 1/4-20 to fit the strip inserts. Studs 2\" to 4\" (50-100 mm): work thickness + about 45 mm", "1/4-20 cnc hold down clamp kit step block"),
 ("1/4\"-20 star knobs (through-hole or female) + flat washers", "6", "hand-tighten the clamps; snug is enough in MDF", "1/4-20 star knob female thread"),
 ("Roller stands (outfeed support for 8 ft sheets)", "2", "set to bed height", "roller stand adjustable"),
 H("Optional"),
 ("CNC low-profile clamps / cam clamps for 3/4\" dog holes", "2-4", "push stock against the dogs", "3/4 dog hole cam clamp"),
 ("1/4\"-20 x 1-1/2\" (38 mm) socket cap screws + 1/4\" flat washers", "4", "for the shop-made cam clamps in the strip inserts (Clamps_Guide.pdf), or to bolt down a 12 mm sheet. Not longer. For an 18 mm sheet: 1-3/4\" (44 mm), 9 or more", "1/4-20 x 1-1/2 socket head cap screw"),
 ("T-track stop blocks / flip stops", "2", "", "t-track stop block"),
 ("SLOT SPACER: 3/8\" x 3/4\" aluminium flat bar, 36\" to 48\" long (skip it if you have a 7th T-track)", "1", "stands on edge in a slot and sets the gap between strips (Step 13). Must slide into the slot opening: check with calipers. Or use 3/8\" drill bits by the shank", "3/8 x 3/4 aluminum flat bar 36 inch"),
 ("1/2\" MDF or plywood, 50\" x 8-1/2\" (filler behind the rear rail)", "1", "any offcut; leave it out if you don't need the support", "1/2 inch mdf project panel"),
 ("#8 x 1\" flat-head wood screws (filler, by hand)", "6", "countersink flush", "#8 x 1 flat head wood screws"),
 ("Plastic brad nailer brads (Raptor-type) or #8 x 1-1/4 wood screws", "1 box", "sheet hold-down in waste margins", "plastic brad nails"),
 ("Shellac / sanding sealer", "1 can", "seal MDF edges against humidity", "sanding sealer"),
]
AMAZON = [r for r in SHOP if r[1] is not None]
ON_HAND = "Also needed: 2 sheets of 4 x 8 ft, 3/4\" MDF. Buy those at a local store."

# ---- small pictures for the shopping list (72 x 56 box each), keyed by the item's search text
def _thr(x0, x1, y0, y1, n, col="#555", slant=3):
    return "".join(f'<line x1="{x0}" y1="{y0+(y1-y0)*i/n+slant:.1f}" x2="{x1}" y2="{y0+(y1-y0)*i/n:.1f}" stroke="{col}" stroke-width="1"/>' for i in range(n + 1))
def _r(x, y, w, h, f, st="#222", rx=0): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}" stroke="{st}" stroke-width="1.2" rx="{rx}"/>'
def _p(pts, f, st="#222"): return '<polygon points="' + " ".join(f"{a},{b}" for a, b in pts) + f'" fill="{f}" stroke="{st}" stroke-width="1.2" stroke-linejoin="round"/>'
def _c(x, y, r, f, st="#222"): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" stroke="{st}" stroke-width="1.2"/>'
STEEL, BRASS, DARK, CARB, WOOD, BLUE = "#c9ced4", "#d9b23c", "#3b3f45", "#8e959c", "#d9b98f", "#4a78b8"
def _bit(flutes):   # router bit standing upright: shank on top, cutter below
    return _r(29, 3, 14, 22, STEEL) + flutes
def _wood_screw(head):
    return head + _p([(31, 16), (41, 16), (41, 40), (36, 52), (31, 40)], STEEL) + _thr(31, 41, 20, 40, 5)
ICONS = {
 "E-Z Lok 1/4-20 hex drive insert soft wood flush": lambda: _r(22, 12, 28, 32, BRASS) + _thr(22, 50, 14, 40, 6, "#7a5c00", 4) + _p([(31, 4), (41, 4), (44, 8), (41, 12), (31, 12), (28, 8)], "#f1d77a"),
 "threaded insert installation tool 1/4-20": lambda: _r(10, 6, 52, 9, DARK, rx=4) + _r(32, 15, 8, 22, STEEL) + _r(33, 37, 6, 14, STEEL) + _thr(33, 39, 39, 50, 4, slant=2),
 "1/4-20 x 5/8 low head socket cap screw": lambda: _r(22, 8, 28, 7, DARK) + _r(29, 15, 14, 34, STEEL) + _thr(29, 43, 18, 47, 8) + '<text x="54" y="16" font-size="8" fill="#444">1/8"</text>',
 "3/8 x 1-1/2 dowel pins": lambda: _r(8, 20, 56, 15, STEEL, rx=3) + '<line x1="12" y1="24" x2="60" y2="24" stroke="#fff" stroke-width="2"/>',
 "#8 x 5/8 wood screws pan head": lambda: _wood_screw('<path d="M24,16 Q36,2 48,16 Z" fill="%s" stroke="#222" stroke-width="1.2"/>' % STEEL),
 "7/64 inch drill bit": lambda: _r(32, 3, 8, 18, STEEL) + _p([(32, 21), (40, 21), (40, 46), (36, 53), (32, 46)], CARB) + _thr(32, 40, 23, 45, 5, "#222", 5),
 "#6 x 3/8 flat head wood screws": lambda: _wood_screw(_p([(23, 6), (49, 6), (41, 16), (31, 16)], STEEL)),
 "#8 x 1 flat head wood screws": lambda: _wood_screw(_p([(23, 6), (49, 6), (41, 16), (31, 16)], STEEL)),
 "wood glue": lambda: _r(22, 20, 28, 32, "#f3e9c6", rx=4) + _p([(30, 20), (42, 20), (38, 10), (34, 10)], "#f3e9c6") + _p([(34, 10), (38, 10), (36, 2)], "#d35400") + _r(25, 30, 22, 12, "#e8a23a", "#a86b00"),
 "1/4 inch upcut spiral end mill 2 flute carbide 1 inch cut length": lambda: _bit(_r(29, 25, 14, 27, CARB) + _thr(29, 43, 26, 48, 5, "#222", 6)),
 "1/4 inch compression spiral router bit 2 flute carbide": lambda: _bit(_r(29, 25, 14, 27, CARB) + _thr(29, 43, 26, 34, 2, "#222", -6) + _thr(29, 43, 40, 48, 2, "#222", 6)),
 "60 degree v groove router bit 1/4 shank carbide": lambda: _bit(_r(22, 25, 28, 6, CARB) + _p([(22, 31), (50, 31), (36, 53)], CARB)),
 "countersink drill bit #8": lambda: _r(31, 3, 10, 26, STEEL) + _p([(25, 29), (47, 29), (36, 44)], CARB) + _r(34.5, 44, 3, 9, STEEL),
 "t-track hold down clamp kit": lambda: _r(6, 44, 60, 8, BLUE) + _p([(10, 30), (56, 20), (58, 27), (12, 38)], DARK) + _r(34, 6, 4, 40, STEEL) + _c(36, 9, 8, "#c0392b"),
 "3/4 inch bench dogs": lambda: _r(26, 16, 20, 34, BRASS, rx=2) + _r(20, 6, 32, 10, BRASS, rx=3),
 "1/4-20 flanged threaded insert wood hex drive": lambda: _r(20, 10, 32, 6, BRASS) + _r(24, 16, 24, 34, BRASS) + _thr(24, 48, 16, 50, 6, "#6b5200"),
 "1/4-20 threaded insert wood hex drive 1/2 inch": lambda: _r(24, 12, 24, 34, BRASS) + _thr(24, 48, 12, 46, 6, "#6b5200"),
 "1/4-20 cnc hold down clamp kit step block": lambda: _p([(6, 30), (50, 22), (52, 28), (8, 36)], DARK) + _r(28, 6, 4, 44, STEEL) + _p([(46, 30), (66, 30), (66, 50), (46, 50), (46, 44), (54, 44), (54, 37), (46, 37)], "#7f8c8d"),
 "1/4-20 star knob female thread": lambda: _c(36, 28, 13, DARK) + "".join(_c(36 + 13 * math.cos(a * math.pi / 2.5), 28 + 13 * math.sin(a * math.pi / 2.5), 4, DARK) for a in range(5)) + _c(36, 28, 3, "#fff"),
 "1/4-20 star knob threaded stud": lambda: _c(36, 14, 12, DARK) + "".join(_c(36 + 12 * math.cos(a * math.pi / 2.5), 14 + 12 * math.sin(a * math.pi / 2.5), 4, DARK) for a in range(5)) + _r(33, 26, 6, 26, STEEL) + _thr(33, 39, 28, 50, 7, slant=2),
 "roller stand adjustable": lambda: _r(12, 4, 48, 8, STEEL, rx=4) + _r(33, 12, 6, 30, DARK) + '<path d="M36,36 L14,52 M36,36 L58,52 M36,36 L36,53" stroke="#222" stroke-width="3" fill="none"/>',
 "3/4 dog hole cam clamp": lambda: _c(28, 30, 14, "#e67e22") + _c(32, 30, 3, "#fff") + _p([(36, 20), (66, 8), (68, 13), (40, 28)], DARK),
 "t-track stop block": lambda: _r(6, 40, 60, 10, BLUE) + _r(24, 20, 24, 20, "#c0392b", rx=2) + _c(36, 14, 7, DARK),
 "3/8 x 3/4 aluminum flat bar 36 inch": lambda: _p([(6, 40), (56, 14), (66, 18), (16, 44)], "#b8c2cc") + _p([(16, 44), (66, 18), (66, 26), (16, 52)], "#8a96a3") + _p([(6, 40), (16, 44), (16, 52), (6, 48)], "#6b7681"),
 "48 inch t-track aluminum": lambda: _p([(8, 44), (14, 28), (20, 28), (20, 31), (17, 31), (13, 41), (41, 41), (45, 31), (42, 31), (42, 28), (48, 28), (42, 44)], BLUE) + _p([(14, 28), (36, 10), (70, 10), (48, 28)], "#7fa3d6") + '<line x1="20" y1="28" x2="42" y2="10" stroke="#222"/><line x1="42" y1="28" x2="64" y2="10" stroke="#222"/>',
 "spoilboard surfacing router bit 1-1/2 inch 1/4 shank": lambda: _bit(_r(14, 25, 44, 12, CARB) + _r(12, 33, 10, 8, "#666") + _r(50, 33, 10, 8, "#666")),
 "1/2 inch mdf project panel": lambda: _p([(6, 36), (26, 14), (68, 14), (48, 36)], WOOD) + _p([(6, 36), (48, 36), (48, 42), (6, 42)], "#b8916a") + _p([(48, 36), (68, 14), (68, 20), (48, 42)], "#a57f58"),
 "plastic brad nails": lambda: "".join(_r(14 + 5 * i, 12, 4, 34, "#e9e2c8", "#8a8366") for i in range(9)) + _r(13, 10, 46, 5, "#cfc7a6", "#8a8366"),
 "sanding sealer": lambda: _r(18, 14, 36, 38, "#b9c4cf", rx=3) + f'<ellipse cx="36" cy="14" rx="18" ry="5" fill="#dfe5ea" stroke="#222" stroke-width="1.2"/>' + _r(21, 26, 30, 14, "#f6f1dd", "#888"),
}
def icon(key, x, y):
    f = ICONS.get(key)
    return f'<g transform="translate({x},{y})"><rect x="0" y="0" width="72" height="56" fill="#f6f7f9" stroke="#d5d9de" rx="5"/>{f() if f else ""}</g>'

def amz(s):
    import urllib.parse
    return "https://www.amazon.com/s?k=" + urllib.parse.quote_plus(s)

# Affiliate links for the MARKDOWN pages only (the PDFs keep plain searches: Amazon doesn't allow affiliate links in
# offline documents). Keyed by the item's search text: (link, label). Items not listed here get a plain search link.
LINKS = {
 "1/4-20 flanged threaded insert wood hex drive": ("B026wd0aD", "item used (40-pack, buy 2)"),
 "1/4-20 threaded insert wood hex drive 1/2 inch": ("B00vCiCtv", "item used (50-pack)"),
 "threaded insert installation tool 1/4-20": ("B0gYP55Z5", "item used (kit)"),
 "#8 x 5/8 wood screws pan head": ("B00yCSn6t", "item used (145-pack)"),
 "7/64 inch drill bit": ("B0el3L73d", "item used (20-pack)"),
 "#6 x 3/8 flat head wood screws": ("B0aMTPkno", "item used (100-pack)"),
 "wood glue": ("B01WVphm2", "item used"),
 "1/4 inch compression spiral router bit 2 flute carbide": ("B07atre4W", "item used"),
 "60 degree v groove router bit 1/4 shank carbide": ("B0gROjrY9", "item used"),
 "countersink drill bit #8": ("B04CIIh7P", "item used (set)"),
 "t-track hold down clamp kit": ("B09QxnuOI", "item used (2-pack, buy 4)"),
 "3/4 inch bench dogs": ("B018vtDhA", "item used (6-pack)"),
 "1/4-20 cnc hold down clamp kit step block": ("B06V3iO66", "search"),
 "1/4-20 star knob female thread": ("B0b0aOr1E", "item used (20-pack)"),
 "roller stand adjustable": ("B0aVIChBI", "item used (2-pack)"),
 "3/4 dog hole cam clamp": ("B02QosD0e", "search"),
 "t-track stop block": ("B09QgKG90", "search"),
 "3/8 x 3/4 aluminum flat bar 36 inch": ("B0gP1p1Oa", "search"),
 "1/2 inch mdf project panel": ("B04SkO0yA", "search"),
 "#8 x 1 flat head wood screws": ("B0iuL8F9a", "search"),
 "plastic brad nails": ("B0ip3IS1l", "search"),
 "sanding sealer": ("B07eFGSjp", "search"),
 "48 inch t-track aluminum": ("B04QSCMSQ", "item used (6-pack)"),
 "spoilboard surfacing router bit 1-1/2 inch 1/4 shank": ("B0hTFifqE", "item used"),
}
LINK_NOTE = ("\"Item used\" links open the product used for this build. \"Search\" links open an Amazon search: pick a well-reviewed listing that matches the description and size. "
             "Check the size on the page before you buy, because listings change.\n\n"
             "*Affiliate disclosure: as an Amazon Associate I earn from qualifying purchases. Most links here are affiliate links; they cost you nothing extra.*")
def buy_url(s): return f"https://link.amazon/{LINKS[s][0]}" if s in LINKS else amz(s)
def buy(s): return f"[{LINKS[s][1] if s in LINKS else 'search'}]({buy_url(s)})"

# ---- item numbers and the clickable [#n] references in the instructions
ITEM_NO = {r[3]: i + 1 for i, r in enumerate(r for r in SHOP if r[1] is not None)}
LIST_URL = "https://github.com/igorek24/cnc-3d-projects/blob/main/AltMill_Spoilboard/docs/Shopping_List.md"
REF_RULES = [   # (pattern, item's search text); the first mention of each item in a block of text gets the reference
 (r"#8 x 5/8\"(?: pan-head or truss-head)?(?: wood)?(?: screws?)?|\bbase screws?\b", "#8 x 5/8 wood screws pan head"),
 (r"3 mm \(7/64\"\)(?: drill bit| pilot holes?)?", "7/64 inch drill bit"),
 (r"#6 x 3/8\"(?: flat-head screws)?", "#6 x 3/8 flat head wood screws"),
 (r"\bwood glue\b", "wood glue"),
 (r"\bflanged inserts?\b|\bbase inserts?\b", "1/4-20 flanged threaded insert wood hex drive"),
 (r"\bflush 1/4-20 inserts?\b|\b(?:strip|clamp) inserts?\b", "1/4-20 threaded insert wood hex drive 1/2 inch"),
 (r"\binsert tool\b", "threaded insert installation tool 1/4-20"),
 (r"\blow-head (?:socket )?(?:cap )?screws?\b", "1/4-20 x 5/8 low head socket cap screw"),
 (r"\bdowel pins?\b", "3/8 x 1-1/2 dowel pins"),
 (r"\bsurfacing bits?\b", "spoilboard surfacing router bit 1-1/2 inch 1/4 shank"),
 (r"1/4\" (?:centre-cutting )?end mill\b", "1/4 inch upcut spiral end mill 2 flute carbide 1 inch cut length"),
 (r"\bcompression (?:or downcut )?bit\b", "1/4 inch compression spiral router bit 2 flute carbide"),
 (r"\b(?:60 degree )?V-bit\b", "60 degree v groove router bit 1/4 shank carbide"),
 (r"\bT-track clamps?\b", "t-track hold down clamp kit"),
 (r"\bbench dogs?\b", "3/4 inch bench dogs"),
 (r"\bstep blocks?\b", "1/4-20 cnc hold down clamp kit step block"),
 (r"\bstar knobs?\b|\bstuds \+ knobs\b", "1/4-20 star knob female thread"),
 (r"\broller stands?\b", "roller stand adjustable"),
 (r"\bslot spacer\b", "3/8 x 3/4 aluminum flat bar 36 inch"),
 (r"\bfiller\b", "1/2 inch mdf project panel"),
 (r"\bplastic brads?\b", "plastic brad nails"),
 (r"\bshellac\b", "sanding sealer"),
 (r"(?<!7th )\bT-tracks?\b(?! (?:clamp|hold|stop|spoil|slot))", "48 inch t-track aluminum"),
]
def add_refs(t, seen, md=False):
    """put [#n] after the first mention of each shopping item; seen = items already referenced in this block"""
    import re
    hits = []
    for pat, key in REF_RULES:
        if key in seen: continue
        for m in re.finditer(pat, t, re.I):
            if any(a < m.end() and m.start() < b for a, b, _ in hits): continue
            hits.append((m.start(), m.end(), key)); seen.add(key); break
    for a, b, key in sorted(hits, reverse=True):
        n = ITEM_NO[key]; u = buy_url(key)
        t = t[:b] + (f" [[#{n}]]({u})" if md else f" [#{n}]") + t[b:]
    return t
def ref_line(x, y, line, fs, weight="normal", fill="#222"):
    """one line of text with its [#n] parts in blue: (svg, [((x0, y0, x1, y1), url)])"""
    import re
    out, links, cx = [], [], x
    for part in re.split(r"(\[#\d+\])", line):
        if not part: continue
        m = re.fullmatch(r"\[#(\d+)\]", part); w = text_w(part, fs, weight == "bold")
        if m: links.append(((cx - 1, y - fs, cx + w + 1, y + fs * 0.3), f"{LIST_URL}#item-{m[1]}"))
        out.append(f'<tspan fill="#1f4e99">{esc(part)}</tspan>' if m else esc(part)); cx += w
    return f'<text x="{x}" y="{y:.1f}" font-size="{fs}" font-weight="{weight}" fill="{fill}" xml:space="preserve">{"".join(out)}</text>', links

def shopping_md():
    o = ["# Shopping list - AltMill spoilboard", "",
         LINK_NOTE, "",
         ON_HAND, "", "| # | Got it | Item | Qty | Notes | Amazon |", "|---|---|---|---|---|---|"]
    o += [f"| | | **{it}** | | | |" if q is None else f"| <a id=\"item-{ITEM_NO[s]}\"></a>{ITEM_NO[s]} | [ ] | {it} | {q} | {n} | {buy(s)} |" for it, q, n, s in SHOP]
    return "\n".join(o) + "\n"

def shopping_svg(PW, PH, M, title="Shopping list"):
    """pages of the shopping list: [(svg body, [((x0, y0, x1, y1), url)])] - a link to the online list and an Amazon search per item"""
    out = []; b = []; links = []
    def head(cont):
        nonlocal b, links, y
        b = [f'<text x="{M}" y="{M+34}" font-size="24" font-weight="bold">{title}{" (continued)" if cont else ""}</text>']; links = []; y = M + 62
        if not cont:
            for l in wrap("The numbers match the blue [#n] references in the instructions. Product link opens the item in the online shopping list, which has the products used for this build (some are affiliate links). Amazon search opens a plain search. The small pictures are sketches, not to scale. " + ON_HAND, PW - 2 * M, 12):
                b.append(f'<text x="{M}" y="{y}" font-size="12" fill="#555">{esc(l)}</text>'); y += 17
            y += 10
    y = 0; head(False)
    for it, q, n, s in SHOP:
        if q is None:
            if y + 120 > PH - M - 30: out.append(("".join(b), links)); head(True)
            y += 6; b.append(f'<rect x="{M}" y="{y-16}" width="{PW-2*M}" height="22" fill="#e8eef7"/><text x="{M+6}" y="{y}" font-size="13.5" font-weight="bold" fill="#1f3a66">{esc(it)}</text>'); y += 28
            continue
        no = ITEM_NO[s]; it = f"#{no}  {it}"
        il = wrap(it, PW - 2 * M - 106, 14.5, True); nl = wrap(f"Qty: {q}" + (f"  -  {n}" if n else ""), PW - 2 * M - 106, 12)
        need = max(20 * len(il) + 16 * len(nl) + 20, 59)
        if y + need - 20 > PH - M - 24: out.append(("".join(b), links)); head(True)
        y0 = y; tx = M + 106
        b.append(f'<rect x="{M}" y="{y-13}" width="14" height="14" fill="#fff" stroke="#333" stroke-width="1.5"/>')
        b.append(icon(s, M + 24, y - 15))
        for l in il: b.append(f'<text x="{tx}" y="{y}" font-size="14.5" font-weight="bold">{esc(l)}</text>'); y += 20
        y -= 3
        for l in nl: b.append(f'<text x="{tx}" y="{y}" font-size="12" fill="#444">{esc(l)}</text>'); y += 16
        t = f'Amazon search: "{s}"'
        sx = tx + 100
        for px, tt, uu in ((tx, "Product link", f"{LIST_URL}#item-{no}"), (sx, t, amz(s))):
            b.append(f'<text x="{px}" y="{y+1}" font-size="12" fill="#1f4e99" text-decoration="underline">{esc(tt)}</text>')
            links.append(((px, y - 11, px + text_w(tt, 12) + 2, y + 5), uu))
        y = max(y + 20, y0 + 59)
    out.append(("".join(b), links))
    return out

def write_docs(spares, check_lines):
    C = content(spares)
    md = []
    seen = set()
    for kind, t in C:
        if kind[0] == "h": seen = set()
        else: t = add_refs(t, seen, md=True)
        md.append({"h1": "# ", "h2": "\n## ", "h3": "\n### ", "p": "\n", "li": "- "}[kind] + t)
        if kind == "h1": md.append("\n![Finished spoilboard on the AltMill: seven MDF strips with an engraved grid, six T-tracks between them and the datum square at the front left](images/altmill-t-track-spoilboard.jpg)")   # photo of the finished build
    md.append("\n## Material list\n\n" + LINK_NOTE + "\n")
    md.append("| # | Item | Qty | Notes | Link |\n|---|---|---|---|---|")
    for it, q, n, s in SHOP: md.append(f"| | **{it}** | | | |" if q is None else f"| {ITEM_NO[s]} | {it} | {q} | {n} | {buy(s)} |")
    md.append("\n" + ON_HAND + " A printable checklist is in docs/Shopping_List.md.\n")
    open(os.path.join(HERE, "docs", "Shopping_List.md"), "w").write(shopping_md())
    md.append("## Files\n")
    for f, d in [("make_spoilboard.py", "parametric generator; edit PARAMETERS and run to regenerate everything"),
                 ("dxf/inch/*_inch.dxf, dxf/mm/*_mm.dxf", "VCarve Pro import files in both units: 01 base, 02 top strips/rear rail, 03 datum square, 04 strip nest, 05 surfacing rectangles. Layer names carry the cut depth in both units"),
                 ("gcode/surface_*.gcode", "ready-to-run gSender surfacing programs (mm, G57) for the base skim and the top skim, one per surfacing bit"),
                 ("docs/VCarve_Pro_setup.md", "job size, origin, and toolpath/tool/depth for every DXF layer"),
                 ("svg/*.svg", "drawings (layout, track section, cut diagram, strip nest)"),
                 ("cad/AltMill_Spoilboard.sc / .step", "SolidCraft model and STEP of the whole assembly"),
                 ("make_cad.py", "rebuilds the SolidCraft model and the 3D renders from the same numbers (needs solidcraft-cli)"),
                 ("docs/AltMill_Spoilboard.pdf", "this guide with drawings"),
                 ("docs/Build_Guide.pdf / .md", "illustrated step-by-step build, by hand or on the machine (run make_guide.py)"),
                 ("docs/Workspaces_Guide.pdf", "G54 to G57 explained; page 1 is a quick reference to print (run make_workspaces.py)"),
                 ("docs/Clamps_Guide.pdf, dxf/*/06_CLAMPS_*.dxf, cad/Cam_Clamp_print.stl", "shop-made clamps: 4 cam clamps, 4 clamp bars, 2 wedge pairs, packers; the cam also as a 3D print (run make_clamps.py)"),
                 ("dxf/*/07_SHEET_4x4_BOLT_HOLES_*.dxf", "bolt places over the clamp inserts for holding down a (warped) full 4 x 4 ft sheet; origin = datum, G54"),
                 ("docs/Shopping_List.md", "shopping checklist with an Amazon link per item (the last pages of both PDFs have plain search links)"),
                 ("docs/cut_list.csv, docs/hole_table.csv", "cut list and every hole coordinate")]:
        md.append(f"- `{f}`: {d}")
    md.append("\n## Generator self-check\n\n```\n" + "\n".join(check_lines) + "\n```\n")
    open(os.path.join(HERE, "README.md"), "w").write("\n".join(md))
    # csv
    capd = RAIL_D
    with open(os.path.join(HERE, "docs", "cut_list.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["part", "qty", "width_in", "length_in", "thickness_in", "width_mm", "length_mm", "thickness_mm", "sheet"])
        mm = lambda v: round(v * 25.4, 1)
        for nm, q, a, b, sh in (("BASE FRONT HALF", 1, BED_W, BASE_FRONT, 1), ("BASE REAR HALF", 1, BED_W, BASE_REAR, 2),
                                ("EDGE STRIPS S1 + S7", 2, EDGE_W, STRIP_L, "1 (S1), 2 (S7)"), ("TOP STRIPS S2-S6", 5, STRIP_W, STRIP_L, 1), ("REAR RAIL", 1, TOP_W, capd, 2),
                                (f"DATUM SQUARE (L, {(DATUM_X - SQUARE_IN)*25.4:.1f} mm legs)", 1, SQUARE_LEG - SQUARE_IN, SQUARE_LEG - SQUARE_IN, 2),
                                ("SPARE STRIPS", spares, STRIP_W, STRIP_L, 2), ("STRIP BLANK (offcut, option 2B)", 2, nest_blank()[0], nest_blank()[1], "1 and 2")):
            w.writerow([nm, q, round(a, 4), round(b, 4), round(THK, 4), mm(a), mm(b), mm(THK), sh])
    with open(os.path.join(HERE, "docs", "hole_table.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["type", "piece", "x_in(G57)", "y_in(G57)", "x_in(G54 datum)", "y_in(G54 datum)", "x_mm(G57)", "y_mm(G57)", "dia_in"])
        for k, v in inserts.items():
            for x, y in v: w.writerow(["insert/cbore", k, f"{x:.4f}", f"{y:.4f}", f"{x-DATUM_X:.4f}", f"{y-DATUM_Y:.4f}", f"{x*25.4:.2f}", f"{y*25.4:.2f}", f"{CBORE_D}/{THRU_D}/{INSERT_D}"])
        for nm, L in (("datum pin", DATUM_PINS), ("edge stop pin", EDGE_STOP), ("end stop pin", END_STOP), ("registration pin", reg), ("dog hole", dogs), ("clamp insert", holds)):
            for x, y in L: w.writerow([nm, owner(x, y), f"{x:.4f}", f"{y:.4f}", f"{x-DATUM_X:.4f}", f"{y-DATUM_Y:.4f}", f"{x*25.4:.2f}", f"{y*25.4:.2f}", DOG_D if nm == "dog hole" else (INSERT_D if nm == "clamp insert" else PIN_D)])
        for c in tracks: w.writerow(["track centre (dado)", "", f"{c:.4f}", "0..48", f"{c-DATUM_X:.4f}", "", f"{c*25.4:.2f}", "0..1219.2", TRACK_W + DADO_CLR])
    return C

def b64(path):
    import base64
    return base64.b64encode(open(path, "rb").read()).decode()

def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

_FONTS = {}
def text_w(t, fs, bold=False):
    """width in px of a line set in DejaVu Sans (needs Pillow; without it a safe over-estimate)"""
    if bold not in _FONTS:
        _FONTS[bold] = None
        try:
            from PIL import ImageFont
            f = subprocess.run(["fc-match", "-f", "%{file}", "DejaVu Sans" + (":bold" if bold else "")], capture_output=True, text=True).stdout
            _FONTS[bold] = ImageFont.truetype(f, 100)
        except Exception: print("NOTE Pillow or the DejaVu Sans font not found: line widths are estimated")
    return _FONTS[bold].getlength(t) * fs / 100 if _FONTS[bold] else len(t) * fs * (0.72 if bold else 0.64)

def wrap(t, px, fs, bold=False):
    """split t into lines no wider than px at font size fs"""
    out, line = [], ""
    for w in t.split():
        n = (line + " " + w).strip()
        if line and text_w(n, fs, bold) > px: out.append(line); line = w
        else: line = n
    if line: out.append(line)
    return out

def add_menu(path, marks, links=(), pt=0.75, PH=1056):
    """PDF bookmarks (the side menu in a reader) and clickable contents links, added with Ghostscript.
    marks: [(title, page)], links: [(source page, (x0, y0, x1, y1) in page pixels from the top-left, target page)]"""
    import shutil
    if not shutil.which("gs"): print("NOTE Ghostscript (gs) not found: the PDF has no bookmarks"); return
    ps = lambda t: "(" + t.encode("ascii", "replace").decode().replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)") + ")"
    L = [f"[/Title {ps(t)} /Page {pg} /View [/XYZ null null null] /OUT pdfmark" for t, pg in marks]
    L += [f"[/Rect [{a*pt:.1f} {(PH-d)*pt:.1f} {c*pt:.1f} {(PH-b)*pt:.1f}] /Border [0 0 0] /SrcPg {sp} " +
          (f"/Action << /Subtype /URI /URI {ps(dp)} >>" if isinstance(dp, str) else f"/Page {dp} /View [/XYZ null null null]") + " /Subtype /Link /ANN pdfmark"
          for sp, (a, b, c, d), dp in links]
    L.append("[/PageMode /UseOutlines /DOCVIEW pdfmark")
    mk = path + ".pdfmark"; tmp = path + ".tmp.pdf"
    open(mk, "w").write("\n".join(L) + "\n")
    keep = ["-dAutoFilterColorImages=false", "-dColorImageFilter=/FlateEncode", "-dDownsampleColorImages=false",
            "-dAutoFilterGrayImages=false", "-dGrayImageFilter=/FlateEncode", "-dDownsampleGrayImages=false"]
    r = subprocess.run(["gs", "-q", "-dBATCH", "-dNOPAUSE", "-sDEVICE=pdfwrite"] + keep + ["-o", tmp, path, mk], capture_output=True, text=True)
    os.remove(mk)
    if r.returncode: print("NOTE could not add bookmarks:", r.stderr[-300:]); return
    os.replace(tmp, path)

def contents_page(entries, PW, M, title="Contents", first_y=150, dy=25, fs=15):
    """(svg body, [(rect px, target page)]) for a clickable contents page. entries: [(text, page, indent)]"""
    b = [f'<text x="{M}" y="100" font-size="26" font-weight="bold">{title}</text>',
         f'<text x="{M}" y="122" font-size="11" fill="#777">Click a line to jump to it. The same list is in your PDF reader\'s bookmarks / outline panel.</text>']
    links = []; y = first_y
    for t, pg, ind in entries:
        b.append(f'<text x="{M + ind}" y="{y}" font-size="{fs}" fill="#1f4e99"' + (' font-weight="bold"' if ind == 0 else '') + f'>{esc(t)}</text>')
        b.append(f'<text x="{PW - M}" y="{y}" font-size="{fs}" text-anchor="end" fill="#555">{pg}</text>')
        b.append(f'<line x1="{M}" y1="{y + min(6, (dy - fs) * 0.5 + fs * 0.2):.1f}" x2="{PW - M}" y2="{y + min(6, (dy - fs) * 0.5 + fs * 0.2):.1f}" stroke="#ddd" stroke-width="0.6"/>')
        links.append(((M, y - fs - 2, PW - M, y + 6), pg)); y += dy
    return "".join(b), links

def pdf(C, images):
    PW, PH, M = 816, 1056, 56
    pages, cur, y = [], [], M
    marks = []; ref_links = []; seen = set()
    def newpage():
        nonlocal cur, y
        if cur: pages.append(cur)
        cur, y = [], M
    style = {"h1": (24, "bold", 14), "h2": (17, "bold", 10), "h3": (14, "bold", 6), "p": (11.5, "normal", 6), "li": (11.5, "normal", 3)}
    for kind, t in C:
        fs, fw, gap = style[kind]
        if kind[0] == "h": seen = set()
        else: t = add_refs(t, seen)
        lines = wrap(t, PW - 2 * M - (18 if kind == "li" else 0), fs, fw == "bold")
        need = len(lines) * fs * 1.35 + gap * 2
        if y + need > PH - M or (kind in ("h2", "h3") and y + need + 130 > PH - M): newpage()
        if kind in ("h1", "h2"): marks.append((t.split(" (")[0] if kind == "h2" else "Overview", len(pages) + 2))     # +1 for the contents page, +1 for 1-based
        y += gap
        for i, l in enumerate(lines):
            y += fs * 1.35
            xx = M + (18 if kind == "li" else 0)
            if kind == "li" and i == 0: cur.append(f'<text x="{M+4}" y="{y:.1f}" font-size="{fs}">&#8226;</text>')
            sv, lk = ref_line(xx, y, l, fs, fw, "#000"); cur.append(sv); ref_links += [(len(pages) + 2, r, u) for r, u in lk]
        y += gap
    # shopping list pages (clickable Amazon searches)
    newpage()
    marks.append(("Shopping list", len(pages) + 2)); url_links = []
    for body, lk in shopping_svg(PW, PH, M, "Shopping list"):
        url_links += [(len(pages) + 2, r, u) for r, u in lk]; pages.append([body])
    marks += [("Drawing: " + title.split(" - ")[0].split(" (")[0], len(pages) + 2 + i) for i, (img, title) in enumerate(images)]
    toc, links = contents_page([(t, pg, 0) for t, pg in marks], PW, M, "AltMill MK2 4x4 spoilboard - contents", dy=24, fs=13)
    pages.insert(0, [toc])
    files = []
    for i, p in enumerate(pages):
        fn = os.path.join(HERE, "docs", f"_p{i:02d}.svg")
        open(fn, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{PW}" height="{PH}" font-family="DejaVu Sans"><rect width="100%" height="100%" fill="#fff"/>' +
                            "".join(p) + f'<text x="{PW-M}" y="{PH-24}" font-size="9" text-anchor="end" fill="#777">AltMill MK2 4x4 spoilboard - page {i+1} of {len(pages)+len(images)}</text></svg>')
        files.append(fn)
    # drawing pages: embed images scaled to page
    for img, title in images:
        fn = os.path.join(HERE, "docs", f"_d{len(files):02d}.svg")
        open(fn, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{PW}" height="{PH}" font-family="DejaVu Sans"><rect width="100%" height="100%" fill="#fff"/>'
                            f'<text x="{M}" y="{M}" font-size="17" font-weight="bold">{esc(title)}</text><text x="{PW-M}" y="{PH-24}" font-size="9" text-anchor="end" fill="#777">AltMill MK2 4x4 spoilboard - page {len(files)+1} of {len(pages)+len(images)}</text>'
                            f'<image x="{M}" y="{M+16}" width="{PW-2*M}" height="{PH-2*M-30}" preserveAspectRatio="xMidYMin meet" xlink:href="data:image/png;base64,{b64(img)}"/></svg>')
        files.append(fn)
    out = os.path.join(HERE, "docs", "AltMill_Spoilboard.pdf")
    subprocess.run(["rsvg-convert", "-f", "pdf", "-o", out] + files, check=True)
    for f in files: os.remove(f)
    add_menu(out, [("Contents", 1)] + marks, [(1, r, pg) for r, pg in links] + ref_links + url_links)
    return out

if __name__ == "__main__":
    ok, lines = checks()
    print(f"strip width {STRIP_W:.4f}  pitch {PITCH:.4f}  total depth {D_TOTAL}  margin {MRG}")
    print("\n".join(lines))
    write_dxfs()
    for fn, bd, which, rows, mins in write_gcode(): print(f"gcode/{fn}: {rows} rows, about {mins:.0f} min at {SURF_FEED} mm/min")
    gfn, gn, gcut, gair, gmin = write_grid_gcode()
    print(f"gcode/{gfn}: border + {gn - 1} continuous lines, {gcut/1000:.1f} m of cut, {gair/1000:.2f} m of short moves between lines, about {gmin:.0f} min")
    svg_top(os.path.join(HERE, "svg", "layout_top.svg"), title="AltMill MK2 4x4 spoilboard - top view")
    svg_section(os.path.join(HERE, "svg", "track_section.svg"))
    spares = svg_sheets(os.path.join(HERE, "svg", "cut_diagram.svg"))
    svg_nest(os.path.join(HERE, "svg", "strip_nest.svg"))
    open(os.path.join(HERE, "docs", "VCarve_Pro_setup.md"), "w").write(vcarve_md())
    for n in ("layout_top", "track_section", "cut_diagram", "strip_nest"):
        subprocess.run(["rsvg-convert", "-o", os.path.join(HERE, "images", n + ".png"), os.path.join(HERE, "svg", n + ".svg")], check=True)
    C = write_docs(spares, lines)
    C = C + [("h2", "VCarve Pro setup (build the .crv from the DXFs)"),
             ("p", f"VCarve's .crv format is closed, so build each job from the DXF files. Use dxf/inch with an inch job or dxf/mm with a metric job; layers arrive named after their toolpath. Feeds to start with in MDF: 1/4\" end mill 18,000 rpm, 2500 mm/min, 6 mm per pass, 750 mm/min plunge; V-bit 2500 mm/min; surfacing {SURF_FEED} mm/min. Post processor: Grbl (mm) (*.gcode), or Grbl (inch) for an inch job; never a .tap one. The Build Guide's G-code chapter shows every form field by field.")]
    for title, f, size, org, rows in vcarve_jobs():
        C.append(("h3", mm_first(f"{title}: " + (f"{f}_inch.dxf / _mm.dxf, " if f else "") + f"job {size}, origin {org}")))
        C += [("li", mm_first(f"{a}: {b}, {c}, depth {d}" + (f" ({e})" if e != "-" else ""))) for a, b, c, d, e in rows]
    imgs = [(os.path.join(HERE, "images", "layout_top.png"), "Top view - purple dogs, gold clamp inserts, black screws, other = pins"),
            (os.path.join(HERE, "images", "track_section.png"), "Track section"),
            (os.path.join(HERE, "images", "cut_diagram.png"), "Cut diagram (manual cuts)"),
            (os.path.join(HERE, "images", "strip_nest.png"), "Strip nest (machine cuts, option 2B)")]
    iso = os.path.join(HERE, "images", "preview_iso.png")
    corner = os.path.join(HERE, "images", "preview_corner.png")
    if os.path.exists(corner): imgs.insert(0, (corner, "Front-left corner: datum square, tracks in base dados"))
    if os.path.exists(iso): imgs.insert(0, (iso, "3D preview (SolidCraft model: cad/AltMill_Spoilboard.sc / .step)"))
    print("PDF:", pdf(C, imgs))
