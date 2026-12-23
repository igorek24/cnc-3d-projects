#!/usr/bin/env python3
"""Illustrated step-by-step build guide (plain language) for the AltMill spoilboard.
Reads every size from make_spoilboard.py, draws the step pictures (SVG -> PNG)
and writes docs/Build_Guide.pdf and docs/Build_Guide.md.   python3 make_guide.py
"""
import os, subprocess, math
import make_spoilboard as M

HERE = M.HERE
IMG = os.path.join(HERE, "images", "steps")
os.makedirs(IMG, exist_ok=True)

# ---------------------------------------------------------------- units
def frac(v, den=32):
    v = float(v)
    n = round(v * den); whole, rem = divmod(n, den)
    if rem == 0: return f"{whole}"
    g = math.gcd(rem, den); s = f"{rem//g}/{den//g}"
    return f"{whole} {s}" if whole else s

def D(v):
    """mm first, tape-measure inch fraction in brackets"""
    return f'{v*25.4:.1f} mm ({frac(v, 64 if v < 1 and abs(v*32 - round(v*32)) > 0.2 else 32)}")'

def DD(a, b):
    return f'{a*25.4:.0f} x {b*25.4:.0f} mm ({frac(a)}" x {frac(b)}")'

def MM(v, p=2):
    """a VCarve / console value in mm"""
    t = f"{v*25.4:.{p}f}"
    return t.rstrip("0").rstrip(".") if "." in t else t

capd = M.RAIL_D
LIM = [f"{a}: " + ((f"X {x}, Y {y}. " if y != "-" else f"{x}. ") if x != "-" else "") + n[:1].upper() + n[1:] for a, x, y, n in M.limits()]
bx, by = M.nest_blank()

# ---------------------------------------------------------------- drawing helpers
def lint(name, w, h, body):
    """warn about drawing labels that run off the picture or sit on top of each other"""
    import re, html
    bx_ = []
    for x, y, fs, an, wt, t in re.findall(r'<text x="([-\d.]+)" y="([-\d.]+)" font-size="([\d.]+)" text-anchor="(\w+)" font-weight="(\w+)"[^>]*>([^<]*)</text>', body):
        t = html.unescape(t); x, y, fs = float(x), float(y), float(fs); tw = M.text_w(t.strip(), fs, wt == "bold")
        x0 = x - (0 if an == "start" else tw / 2 if an == "middle" else tw)
        if not t.strip(): continue
        if x0 < 0 or x0 + tw > w or y - 0.75 * fs < 0 or y + 0.15 * fs > h: print(f"CLIPPED {name}: '{t}' x {x0:.0f}..{x0+tw:.0f} of {w}, y {y:.0f} of {h}")
        for a in bx_:
            if min(a[2], x0 + tw) - max(a[0], x0) > 2 and min(a[3], y + 0.1 * fs) - max(a[1], y - 0.7 * fs) > 1.5: print(f"OVERLAP {name}: '{a[4]}' / '{t}'")
        bx_.append((x0, y - 0.7 * fs, x0 + tw, y + 0.1 * fs, t))

def svg(name, w, h, body):
    lint(name, w, h, body)
    p = os.path.join(IMG, name + ".svg")
    open(p, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" font-family="DejaVu Sans">'
                       f'<rect width="100%" height="100%" fill="#fff"/>{body}</svg>')
    subprocess.run(["rsvg-convert", "-o", os.path.join(IMG, name + ".png"), p], check=True)
    os.remove(p)
    return os.path.join(IMG, name + ".png")

def T(x, y, s, size=18, anchor="start", weight="normal", fill="#111"):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{fill}">{s}</text>'

def R(x, y, w, h, fill, stroke="#333", sw=2, extra=""):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'

def L(x1, y1, x2, y2, col="#c0392b", sw=3, dash="10 6"):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="{sw}" stroke-dasharray="{dash}"/>'

def badge(x, y, n, col="#c0392b"):
    return f'<circle cx="{x}" cy="{y}" r="16" fill="{col}"/>' + T(x, y + 6, str(n), 17, "middle", "bold", "#fff")

def arrow(x1, y1, x2, y2, col="#1f4e99", sw=2.5):
    a = math.atan2(y2 - y1, x2 - x1); h = 12
    p1 = (x2 - h * math.cos(a - 0.4), y2 - h * math.sin(a - 0.4)); p2 = (x2 - h * math.cos(a + 0.4), y2 - h * math.sin(a + 0.4))
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="{sw}"/>'
            f'<polygon points="{x2:.1f},{y2:.1f} {p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}" fill="{col}"/>')

def dim(x1, y1, x2, y2, label, col="#1f4e99", off=0, size=16):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return arrow(mx, my, x1, y1, col) + arrow(mx, my, x2, y2, col) + T(mx + off, my - 8, label, size, "middle", "bold", col)

MDF, MDF2, BASEC, AL = "#e9d2ad", "#d9b98f", "#b8916a", "#9ea7b0"

# ---------------------------------------------------------------- illustrations
def ill_routes():
    b = []
    def box(x, y, w, t, col):
        b.append(R(x, y, w, 54, col, "#333", 2, 'rx="10"'))
        b.append(T(x + w / 2, y + 33, t, 14, "middle", "bold"))
    b.append(T(30, 40, "Two ways to build it - same base, same result", 24, weight="bold"))
    b.append(T(30, 100, "BY HAND (table saw / track saw)", 19, weight="bold", fill="#1f6f3a"))
    b.append(T(30, 290, "ON THE MACHINE (the AltMill cuts its own strips)", 19, weight="bold", fill="#7a3d00"))
    xs = [30, 190, 350, 510, 670, 830]
    hand = ["1-3 Measure", "4-5 Cut base", "6-7 Install", "8-11 Cut base", "12H Rip strips", "13-18 Finish"]
    mach = ["1-3 Measure", "4-5 Cut base", "6-7 Install", "12M Cut strips", "8-11 Cut base", "13-18 Finish"]
    for i, t in enumerate(hand):
        box(xs[i], 120, 150, t, "#cfe8d6" if "12H" in t else "#eee")
        if i: b.append(arrow(xs[i] - 10, 147, xs[i] - 1, 147, "#333"))
    for i, t in enumerate(mach):
        box(xs[i], 310, 150, t, "#f7dcc0" if "12M" in t else "#eee")
        if i: b.append(arrow(xs[i] - 10, 337, xs[i] - 1, 337, "#333"))
    b.append(T(30, 420, "On the machine route you cut the first strips BEFORE machining the base,", 17))
    b.append(T(30, 444, "so the base's skim cut cleans up the marks the strip cutting leaves.", 17))
    return svg("ill_routes", 1000, 470, "".join(b))

def ill_measure():
    S = 300; cx = 260; by0 = 330
    X = lambda x: cx + x * S; Y = lambda z: by0 - z * S
    tw, th, sw, t = M.TRACK_W, M.TRACK_H, M.SLOT_W, 0.06
    pts = [(-tw/2, 0), (tw/2, 0), (tw/2, th), (sw/2, th), (sw/2, th-t), (tw/2-t, th-t), (tw/2-t, t), (-tw/2+t, t), (-tw/2+t, th-t), (-sw/2, th-t), (-sw/2, th), (-tw/2, th)]
    b = [T(30, 40, "Measure your T-track (end view, 3x size)", 22, weight="bold")]
    b.append('<polygon points="' + " ".join(f"{X(a):.1f},{Y(c):.1f}" for a, c in pts) + f'" fill="{AL}" stroke="#222" stroke-width="2"/>')
    b.append(dim(X(-tw/2), Y(0) + 40, X(tw/2), Y(0) + 40, f"A  width {D(tw)}"))
    b.append(dim(X(-sw/2), Y(th) - 40, X(sw/2), Y(th) - 40, f"C  slot opening {D(sw)}"))
    b.append(dim(X(tw/2) + 60, Y(0), X(tw/2) + 60, Y(th), "", ))
    b.append(T(X(tw/2) + 75, (Y(0) + Y(th)) / 2 + 6, f"B  height {D(th)}", 16, weight="bold", fill="#1f4e99"))
    b.append(T(690, 110, "Also measure:", 19, weight="bold"))
    b += [T(690, 142 + 27 * i, s, 15) for i, s in enumerate([
        "D  MDF thickness (calipers)",
        "E  that the rear crossbeam top is clear",
        "    (the new base rests on all 5 beams)",
        "    and the exact LENGTH of your tracks",
        "F  machine travel: gSender console,",
        "    type $$ - note $130 (X) and $131 (Y)",
        "G  drill a 23/64\" test hole in scrap MDF",
        "    and screw in one insert"])]
    b.append(T(30, 420, "Write them into the PARAMETERS at the top of make_spoilboard.py and run it again.", 17, fill="#7a0000"))
    return svg("ill_measure", 1040, 440, "".join(b))

def ill_underside():
    S = 11; ox, oy = 60, 70
    X = lambda x: ox + x * S; Y = lambda y: oy + (M.D_TOTAL - y) * S
    b = [T(30, 40, "Screw the base down from underneath (view from above)", 21, weight="bold")]
    b.append(R(X(0), Y(M.D_TOTAL), M.BED_W * S, M.D_TOTAL * S, BASEC, "#5a4029", 2))
    for a, e in M.CROSSBEAMS_MM:
        b.append(R(X(0), Y(e / 25.4), M.BED_W * S, (e - a) / 25.4 * S, "#9ea7b0", "none", 0, 'fill-opacity="0.55"'))
    for c in M.tracks: b.append(R(X(c - M.DADO_W / 2), Y(M.STRIP_L), M.DADO_W * S, M.STRIP_L * S, "#fff", "#5a4029", 1, 'fill-opacity="0.5" stroke-dasharray="4 3"'))
    b.append(L(X(0), Y(M.SEAM_Y), X(M.BED_W), Y(M.SEAM_Y), "#5a4029", 2.5, "6 4"))
    safe = M.cb_safe()
    for y in M.CB_HOLE_Y:
        for x in M.CB_HOLE_X:
            if x in safe: b.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="7" fill="#1f6f3a" stroke="#fff" stroke-width="1.5"/>')
            else: b.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="4" fill="none" stroke="#c0392b" stroke-width="2"/>')
    for i, x in enumerate(safe):
        anc = "end" if i == 1 else ("start" if i == 2 else "middle")
        b.append(T(X(x) + (-3 if i == 1 else 3 if i == 2 else 0), Y(0) + 22, f"{x*25.4:.0f}", 14, anc, "bold", "#1f6f3a"))
    b.append(T(X(0), Y(0) + 48, "FRONT.  Green = use these holes (distance from the base's left edge).", 16, weight="bold"))
    b.append(T(X(0), Y(0) + 72, "Red rings = leave empty.  Grey = crossbeams.", 16))
    b.append(T(X(0), Y(0) + 96, "Pale bars = where the track grooves will be cut.  Dashed line = seam (glue it).", 16))
    return svg("ill_underside", 760, int(Y(0) + 112), "".join(b))

def sheet_drawing(name, title, pieces, cuts, note):
    S = 8.6; ox, oy = 40, 80; L_, W_ = M.SHEET
    b = [T(30, 40, title, 22, weight="bold")]
    b.append(R(ox, oy, L_ * S, W_ * S, "#f3f3f3", "#000", 2))
    late = []
    for x, y, w, h, lab, col in pieces:
        b.append(R(ox + x * S, oy + y * S, w * S, h * S, col, "#555", 1.5))
        ls = lab.split("\n")
        thin = h * S < 26        # a narrow piece: its label goes just below it, clear of the cut lines
        for j, l in enumerate(ls):
            if thin: late.append(T(ox + (x + w / 2) * S, oy + (y + h) * S + 24, "^  " + l, 14, "middle", "bold"))
            else: b.append(T(ox + (x + w / 2) * S, oy + (y + h / 2) * S + 6 + (j - (len(ls) - 1) / 2) * 20, l, 15, "middle", "bold"))
    for i, (x1, y1, x2, y2, *fr) in enumerate(cuts):
        f_ = fr[0] if fr else 0.5   # where along the cut line its number sits
        b.append(L(ox + x1 * S, oy + y1 * S, ox + x2 * S, oy + y2 * S, "#c0392b", 4))
        bxp = ox + (x1 + (x2 - x1) * f_) * S; byp = oy + (y1 + (y2 - y1) * f_) * S
        b.append(badge(bxp, byp, i + 1))
    b += late
    for i, s in enumerate(note): b.append(T(40, oy + W_ * S + 36 + 24 * i, s, 17))
    return svg(name, 920, int(oy + W_ * S + 40 + 24 * len(note)), "".join(b))

def ill_sheet1():
    k = M.KERF
    return sheet_drawing("ill_sheet1", "Sheet 1 - two cuts",
        [(0, 0, M.BED_W, M.BASE_FRONT, f"BASE FRONT HALF\n{DD(M.BED_W, M.BASE_FRONT)}", "#d9c2a0"),
         (0, M.BASE_FRONT + k, M.BED_W, M.SHEET[1] - M.BASE_FRONT - k, "spare stock", "#eee"),
         (M.BED_W + k, 0, bx, M.SHEET[1], "strip blank", "#f2e1c4")],
        [(M.BED_W, 0, M.BED_W, M.SHEET[1]), (0, M.BASE_FRONT, M.BED_W, M.BASE_FRONT)],
        [f"Cut 1: crosscut at {D(M.BED_W)} from the end (track saw or circular saw + straightedge).",
         f"Cut 2: rip that piece to {D(M.BASE_FRONT)}. This is the BASE FRONT HALF.",
         f"Keep the offcut ({DD(by, bx)}): it becomes strips S1-S6."])

def ill_sheet2():
    k = M.KERF
    return sheet_drawing("ill_sheet2", "Sheet 2 - four cuts",
        [(0, 0, M.BED_W, M.BASE_REAR, f"BASE REAR HALF\n{DD(M.BED_W, M.BASE_REAR)}", "#d9c2a0"),
         (0, M.BASE_REAR + k, M.TOP_W, capd, f"REAR RAIL  {DD(M.TOP_W, capd)}", "#f2d9b3"),
         (0, M.BASE_REAR + capd + 2 * k, M.BED_W, M.SHEET[1] - M.BASE_REAR - capd - 2 * k, "\n\nspare", "#eee"),
         (M.BED_W + k, 0, bx, M.SHEET[1], "strip blank 2", "#f2e1c4")],
        [(M.BED_W, 0, M.BED_W, M.SHEET[1]), (0, M.BASE_REAR, M.BED_W, M.BASE_REAR, 0.08), (0, M.BASE_REAR + capd + k, M.BED_W, M.BASE_REAR + capd + k, 0.22), (M.TOP_W, M.BASE_REAR, M.TOP_W, M.BASE_REAR + capd + k, 1.0)],
        [f"Cut 1 crosscut at {D(M.BED_W)}. Cut 2 rips the BASE REAR HALF {D(M.BASE_REAR)} wide.",
         f"Cut 3 rips the REAR RAIL {D(capd)} wide.",
         f"Cut 4 trims the REAR RAIL to {D(M.TOP_W)} long. Offcut = strip blank 2 (S7 + spares)."])

def ill_coords():
    S = 11; ox, oy = 60, 70
    X = lambda x: ox + x * S; Y = lambda y: oy + (M.D_TOTAL - y) * S
    b = [T(30, 40, "Two reference points (seen from above)", 21, weight="bold")]
    b.append(R(X(0), Y(M.D_TOTAL), M.BED_W * S, M.D_TOTAL * S, BASEC, "#5a4029", 2))
    for a, e in M.CROSSBEAMS_MM:
        b.append(R(X(0), Y(e / 25.4), M.BED_W * S, (e - a) / 25.4 * S, "#9ea7b0", "none", 0, 'fill-opacity="0.45"'))
    b.append(L(X(0), Y(M.SEAM_Y), X(M.BED_W), Y(M.SEAM_Y), "#5a4029", 2.5, "6 4"))
    b.append(T(X(M.BED_W) + 8, Y(M.SEAM_Y) + 5, "seam", 15, weight="bold", fill="#5a4029"))
    b.append(T(X(M.BED_W) + 8, Y(M.CROSSBEAMS_MM[4][0] / 25.4) - 4, "grey =", 14, fill="#555"))
    b.append(T(X(M.BED_W) + 8, Y(M.CROSSBEAMS_MM[4][0] / 25.4) + 14, "crossbeams", 14, fill="#555"))
    b.append(f'<circle cx="{X(0)}" cy="{Y(0)}" r="10" fill="#1f4e99"/>')
    b.append(f'<circle cx="{X(M.DATUM_X)}" cy="{Y(M.DATUM_Y)}" r="10" fill="#c0392b"/>')
    b.append(arrow(X(0) + 150, Y(0) + 40, X(0) + 12, Y(0) + 6, "#1f4e99"))
    b.append(T(X(0) + 155, Y(0) + 46, "BOARD CORNER = G57 (out of the bit's reach)", 17, weight="bold", fill="#1f4e99"))
    b.append(arrow(X(12), Y(9), X(M.DATUM_X) + 10, Y(M.DATUM_Y) - 10, "#c0392b"))
    b.append(T(X(12) + 5, Y(9) - 26, "DATUM = G54 = your VCarve X0/Y0", 17, weight="bold", fill="#c0392b"))
    b.append(T(X(12) + 5, Y(9) - 5, f"{M.DATUM_X*25.4:g} mm in from both edges", 17, weight="bold", fill="#c0392b"))
    ry1 = min(M.REACH_Y1, M.D_TOTAL)
    b.append(R(X(M.REACH_X0), Y(ry1), M.TRAVEL_X * S, (ry1 - M.REACH_Y0) * S, "none", "#c0392b", 2, 'stroke-dasharray="8 5"'))
    b.append(T(X(M.REACH_X1) - 6, Y(ry1) + 20, "red dashes = how far the spindle centre reaches", 14, "end", fill="#c0392b"))
    b.append(T(X(M.BED_W / 2), Y(M.D_TOTAL / 2), f"base {DD(M.BED_W, M.D_TOTAL)}", 20, "middle", "bold", "#3d2a17"))
    b.append(T(X(0), Y(0) + 86, "FRONT", 18, weight="bold"))
    return svg("ill_coords", 760, int(Y(0) + 100), "".join(b))

def ill_datum_mark():
    """close-up of the base's front-left corner: where the pencil cross goes"""
    S = 62; ox, oy = 150, 90; W_, H_ = 9.7, 6.2
    X = lambda x: ox + x * S; Y = lambda y: oy + (H_ - y) * S
    dx, dy = M.DATUM_X, M.DATUM_Y
    b = [T(30, 40, "Where the cross goes (front-left corner of the base, from above)", 19, weight="bold")]
    b.append(f'<path d="M{X(0)},{Y(H_)} L{X(0)},{Y(0)} L{X(W_)},{Y(0)}" fill="none" stroke="#5a4029" stroke-width="5"/>')
    b.append(f'<rect x="{X(0)}" y="{Y(H_)}" width="{W_*S}" height="{H_*S}" fill="{BASEC}" fill-opacity="0.55" stroke="none"/>')
    b.append(T(X(W_ - 0.2), Y(H_ - 1.0), "top face of the MDF base", 16, "end", fill="#5a4029"))
    b.append(T(X(0) - 14, Y(H_ / 2 + 1.5), "LEFT edge", 18, "end", "bold", "#5a4029"))
    b.append(T(X(0) - 14, Y(H_ / 2 + 1.5) + 22, "of the base", 15, "end", fill="#5a4029"))
    b.append(T(X(W_ / 2), Y(0) + 34, "FRONT edge of the base (where you stand)", 18, "middle", "bold", "#5a4029"))
    # pencil lines
    b.append(L(X(dx), Y(dy + 2.6), X(dx), Y(dy - 1.2), "#444", 2, "none"))
    b.append(L(X(dx - 1.2), Y(dy), X(dx + 3.4), Y(dy), "#444", 2, "none"))
    b.append(badge(X(dx), Y(dy + 2.9), 1, "#555")); b.append(badge(X(dx + 3.75), Y(dy), 2, "#555"))
    b.append(T(X(dx) + 24, Y(dy + 2.9) + 6, "pencil line 1: square hooked on the LEFT edge", 15))
    b.append(T(X(dx + 3.75) + 24, Y(dy) - 3, "pencil line 2: square", 15)); b.append(T(X(dx + 3.75) + 24, Y(dy) + 16, "hooked on the FRONT edge", 15))
    # dimensions
    yd = Y(dy + 1.5); xd = X(dx + 2.2)
    b.append(arrow(X(dx) - 4, yd, X(0) + 3, yd, "#1f4e99")); b.append(arrow(X(0) + 4, yd, X(dx) - 3, yd, "#1f4e99"))
    b.append(T(X(dx / 2), yd - 9, f"{dx*25.4:g} mm", 18, "middle", "bold", "#1f4e99"))
    b.append(arrow(xd, Y(dy) + 4, xd, Y(0) - 3, "#1f4e99")); b.append(arrow(xd, Y(0) - 4, xd, Y(dy) + 3, "#1f4e99"))
    b.append(T(xd + 10, Y(dy / 2) + 2, f"{dy*25.4:g} mm", 19, weight="bold", fill="#1f4e99"))
    # the point
    b.append(f'<circle cx="{X(dx)}" cy="{Y(dy)}" r="13" fill="none" stroke="#c0392b" stroke-width="4"/><circle cx="{X(dx)}" cy="{Y(dy)}" r="3.5" fill="#c0392b"/>')
    b.append(arrow(X(dx + 2.6), Y(dy + 1.9), X(dx) + 13, Y(dy) - 11, "#c0392b"))
    b.append(T(X(dx + 2.7), Y(dy + 1.9) - 20, "the crossing = DATUM", 19, weight="bold", fill="#c0392b"))
    b.append(T(X(dx + 2.7), Y(dy + 1.9) + 2, "put the V-bit point exactly here", 16, fill="#c0392b"))
    b.append(f'<circle cx="{X(0)}" cy="{Y(0)}" r="9" fill="#1f4e99"/>')
    b.append(T(X(0) - 14, Y(0) + 6, "board corner", 15, "end", "bold", "#1f4e99")); b.append(T(X(0) - 14, Y(0) + 24, "(G57 zero)", 14, "end", fill="#1f4e99"))
    b.append(L(X(M.REACH_X0), Y(H_), X(M.REACH_X0), Y(M.REACH_Y0), "#c0392b", 1.5, "7 5")); b.append(L(X(M.REACH_X0), Y(M.REACH_Y0), X(W_), Y(M.REACH_Y0), "#c0392b", 1.5, "7 5"))
    b.append(T(X(M.REACH_X0) + 6, Y(H_) + 18, "red dashes: about as far left / forward as the bit can go", 13, fill="#c0392b"))
    return svg("ill_datum_mark", 770, int(Y(0) + 60), "".join(b))

def ill_rip():
    S = 14; ox, oy = 40, 80
    b = [T(30, 40, "Blank 1 = S1-S6.  Blank 2 = S7 + 5 spares.", 22, weight="bold")]
    b.append(R(ox, oy, bx * S, by * S, "#f2e1c4", "#000", 2))
    y = 0
    for i in range(6):
        w = M.EDGE_W if i == 0 else M.STRIP_W
        b.append(R(ox, oy + y * S, M.STRIP_L * S, w * S, "#e8c89a" if i == 0 else MDF2, "#7a5a3a", 1.5))
        lab = f"S1, edge strip {w*25.4:.0f} mm  (blank 2: S7)" if i == 0 else f"S{i+1}  {w*25.4:.1f} mm  (blank 2: spare)"
        b.append(T(ox + M.STRIP_L * S / 2, oy + (y + w / 2) * S + 6, lab, 16, "middle", "bold"))
        y += w + M.KERF
        b.append(L(ox, oy + (y - M.KERF / 2) * S, ox + bx * S, oy + (y - M.KERF / 2) * S, "#c0392b", 3))
        b.append(badge(ox + bx * S + 22, oy + (y - M.KERF / 2) * S, i + 1))
    b.append(L(ox + M.STRIP_L * S, oy, ox + M.STRIP_L * S, oy + by * S, "#1f4e99", 3, "4 4"))
    b.append(T(ox + M.STRIP_L * S + 6, oy + by * S + 26, f"crosscut to {frac(M.STRIP_L)}\" ({M.STRIP_L*25.4:.0f} mm)", 16, "end", fill="#1f4e99"))
    b.append(T(30, oy + by * S + 58, f"First rip at {D(M.EDGE_W)} (the edge strip), then set the fence to {D(M.STRIP_W)}.", 17))
    b.append(T(30, oy + by * S + 84, "Label each strip on the BOTTOM: S1 ... S7, with an arrow pointing to the FRONT.", 17))
    return svg("ill_rip", 820, int(oy + by * S + 100), "".join(b))

def ill_machine_strips():
    S = 12; ox, oy = 60, 90
    X = lambda x: ox + x * S; Y = lambda y: oy + (M.D_TOTAL - y) * S
    b = [T(30, 40, "Machine route: blank lying left-to-right on the bed", 22, weight="bold")]
    b.append(R(X(0), Y(M.D_TOTAL), M.BED_W * S, M.D_TOTAL * S, BASEC, "#5a4029", 2))
    for c in M.tracks: b.append(R(X(c - M.TRACK_W / 2), Y(M.STRIP_L), M.TRACK_W * S, M.STRIP_L * S, AL, "#555", 1))
    x0, y0 = (M.BED_W - bx) / 2, 1.0
    b.append(R(X(x0), Y(y0 + by), bx * S, by * S, "#f2e1c4", "#000", 2, 'fill-opacity="0.93"'))
    for (x, y, w, h) in M.nest_strips():
        b.append(R(X(x0 + x), Y(y0 + y + h), w * S, h * S, "none", "#c0392b", 2.5, 'stroke-dasharray="9 5"'))
    for cx in M.tracks[1::2]:
        for yy, lab in ((y0 - 0.2, "front"), (y0 + by + 0.2, "rear")):
            b.append(R(X(cx) - 16, Y(yy) - 10, 32, 20, "#2e6fb2", "#123", 1.5, 'rx="4"'))
    b.append(T(X(M.BED_W) + 14, Y(y0 + by + 0.3) + 6, "T-track clamps", 16, weight="bold", fill="#2e6fb2"))
    b.append(T(X(M.BED_W) + 14, Y(y0 + by / 2) + 6, "red = cut lines", 16, weight="bold", fill="#c0392b"))
    b.append(T(X(M.BED_W) + 14, Y(y0 + by / 2) + 30, "(6 strips + tabs)", 16, fill="#c0392b"))
    b.append(T(X(0), Y(0) + 34, "FRONT", 18, weight="bold"))
    return svg("ill_machine_strips", 900, int(Y(0) + 50), "".join(b))

def section_base(b, X, Y, x0, x1):
    b.append(R(X(x0), Y(M.THK), (x1 - x0) * 70, M.THK * 70, BASEC, "#5a4029", 2))

def ill_spacers():
    S = 70; cx = 470; base_y = 300
    X = lambda x: cx + x * S; Y = lambda z: base_y - z * S
    b = [T(30, 40, "Lay strips with spacers in the slots, then clamp", 22, weight="bold")]
    b.append(R(X(-6), Y(M.THK), 12 * S, M.THK * S, BASEC, "#5a4029", 2))
    for sx in (-M.PITCH / 2, M.PITCH / 2):
        b.append(R(X(sx - M.TRACK_W / 2), Y(M.THK), M.TRACK_W * S, M.TRACK_H * S, AL, "#333", 1.5))
    xs = [-6, -M.PITCH / 2 + M.SLOT_W / 2, M.PITCH / 2 + M.SLOT_W / 2]
    xe = [-M.PITCH / 2 - M.SLOT_W / 2, M.PITCH / 2 - M.SLOT_W / 2, 6]
    for a, e in zip(xs, xe): b.append(R(X(a), Y(2 * M.THK), (e - a) * S, M.THK * S, MDF2, "#7a5a3a", 2))
    for sx in (-M.PITCH / 2, M.PITCH / 2):
        b.append(R(X(sx - M.SLOT_W / 2) + 1, Y(2 * M.THK + 0.3), M.SLOT_W * S - 2, (M.THK + 0.3) * S, "#e67e22", "#7a3d00", 1.5))
    b.append(T(X(-M.PITCH / 2), Y(2 * M.THK + 0.3) - 12, f"spacer {D(M.SLOT_W)}", 15, "middle", "bold", "#7a3d00"))
    b.append(T(X(M.PITCH / 2), Y(2 * M.THK + 0.3) - 12, "spacer", 15, "middle", "bold", "#7a3d00"))
    b.append(T(X(0), Y(1.5 * M.THK) + 6, "new strip", 16, "middle", "bold"))
    b.append(T(X(-5.8), Y(0.5 * M.THK) + 6, "base", 15, weight="bold"))
    b.append(T(30, base_y + 50, "Front ends flush with the base front edge. Spacers: drill-bit shanks, a hardwood stick or a 3D-printed gauge", 16))
    b.append(T(30, base_y + 74, f"the size of the track's slot opening. Clamp with T-track clamps in the neighbouring slots.", 16))
    return svg("ill_spacers", 1000, base_y + 90, "".join(b))

def ill_flip():
    S = 60
    b = [T(30, 40, "Flip, insert from below, flip back", 22, weight="bold")]
    for i, (lab, flipped) in enumerate((("1. drilled on the machine", False), ("2. upside down: drive insert", True), ("3. right way up again", False))):
        ox = 40 + i * 320; base_y = 250
        b.append(T(ox, 90, lab, 17, weight="bold"))
        b.append(R(ox, base_y - M.THK * S, 280, M.THK * S, MDF2, "#7a5a3a", 2))
        hx = ox + 140; hd = M.INSERT_D * S
        b.append(R(hx - hd / 2, base_y - M.THK * S, hd, M.THK * S, "#fff", "#7a5a3a", 1.5))
        if i >= 1:
            il = 0.512 * S
            top = base_y - M.THK * S if flipped else base_y - il
            b.append(R(hx - hd / 2 - 2, top, hd + 4, il, "#c9a227", "#6b5200", 1.5))
            for k in range(5): b.append(L(hx - hd / 2 - 2, top + 5 + k * il / 5, hx + hd / 2 + 2, top + 9 + k * il / 5, "#6b5200", 1, "0"))
        if flipped:
            b.append(R(hx - 5, base_y - M.THK * S - 70, 10, 70, "#555", "#222", 1))
            b.append(arrow(hx + 40, base_y - M.THK * S - 60, hx + 40, base_y - M.THK * S - 10, "#c0392b"))
            b.append(T(ox, base_y + 30, "bottom face up", 15, fill="#555"))
            b.append(T(ox, base_y + 52, "insert flush with the bottom", 15, fill="#555"))
        if i == 2:
            b.append(T(ox, base_y + 30, "insert sits at the bottom:", 15, fill="#555"))
            b.append(T(ox, base_y + 52, "clamp pulls it INTO the wood", 15, fill="#555"))
    b.append(T(30, 340, "Use FLUSH inserts (no lip), 13 mm long or less, so the strip sits flat. Drive them square.", 16))
    return svg("ill_flip", 1000, 360, "".join(b))

def ill_clamp_insert():
    S = 3.6; ox = 40; base_y = 470
    X = lambda x: ox + x * S; Y = lambda z: base_y - z * S
    t = M.THK * 25.4; il = M.HOLD_INSERT_LEN * 25.4; rd = M.HOLD_RELIEF_DEPTH * 25.4
    smin, smax = (v * 25.4 for v in M.stud_depth_limits())
    cx = 80; wt = 19; wx0 = cx + 22; BW = 175
    b = [T(30, 40, "Clamping with a strip insert (side cut-away, to scale)", 22, weight="bold")]
    b.append(R(X(0), Y(t), BW * S, t * S, BASEC, "#5a4029", 2)); b.append(T(X(2), Y(t / 2) + 5, "base", 15, fill="#fff"))
    b.append(R(X(0), Y(2 * t), BW * S, t * S, MDF2, "#7a5a3a", 2)); b.append(T(X(2), Y(1.5 * t) + 5, "strip", 15))
    hd = M.INSERT_D * 25.4
    b.append(R(X(cx - hd / 2), Y(2 * t), hd * S, t * S, "#fff", "#7a5a3a", 1))
    b.append(R(X(cx - M.HOLD_RELIEF_D * 25.4 / 2), Y(t), M.HOLD_RELIEF_D * 25.4 * S, rd * S, "#fff", "#5a4029", 1))
    b.append(R(X(cx - hd / 2 - 0.8), Y(t + il), (hd + 1.6) * S, il * S, "#c9a227", "#6b5200", 1.5))
    # work, step block, bar
    b.append(R(X(wx0), Y(2 * t + wt), (BW - wx0) * S, wt * S, "#f6e7c8", "#333", 2)); b.append(T(X(wx0 + 40), Y(2 * t + wt / 2) + 5, "work", 16, weight="bold"))
    hx0 = cx - 70
    for i in range(3):
        b.append(R(X(hx0 + i * 7), Y(2 * t + 7 * (3 - i)), (21 - 7 * i) * S, 7 * (3 - i) * S, "#7f8c8d", "#333", 1.2))
    bt = 10; zh = 2 * t + 21; zn = 2 * t + wt
    b.append(f'<polygon points="{X(hx0 + 2):.1f},{Y(zh + bt):.1f} {X(wx0 + 14):.1f},{Y(zn + bt):.1f} {X(wx0 + 14):.1f},{Y(zn):.1f} {X(hx0 + 2):.1f},{Y(zh):.1f}" fill="#3b3f45" stroke="#111"/>')
    sb = 2 * t - smax + 3; st = zn + bt + 22
    b.append(R(X(cx - 3.2), Y(st), 6.4 * S, (st - sb) * S, "#999", "#111", 1))
    b.append(R(X(cx - 9), Y(zh + bt + 2.5), 18 * S, 2 * S, "#bbb", "#111", 1))
    b.append(R(X(cx - 11), Y(zh + bt + 14), 22 * S, 11 * S, "#2e6fb2", "#123", 1.5, 'rx="6"'))
    # labels
    r = X(BW) + 14
    b.append(L(X(cx + 6), Y(t + il / 2), r - 4, Y(t + il / 2), "#6b5200", 1.5, "0")); b.append(T(r, Y(t + il / 2) + 5, f"FLUSH insert, {il:.0f} mm or shorter, driven from below", 14))
    b.append(L(X(cx + 6), Y(t - rd / 2), r - 4, Y(t - rd / 2), "#5a4029", 1.5, "0")); b.append(T(r, Y(t - rd / 2) + 5, f"relief hole in the base: stud may run into it", 14))
    b.append(T(r, Y(t - rd / 2) + 23, f"(at most {smax:.0f} mm below the top: never bottom out)", 14, fill="#555"))
    b.append(T(r, Y(2 * t + 2), f"stud: at least {M.STUD_MIN_TURNS} turns in (min {smin:.0f} mm below the top)", 14))
    b.append(T(X(0), Y(0) + 24, "heel on a step block (left): work height or a bit higher", 14, weight="bold"))
    b.append(T(X(wx0 - 4), Y(zn + bt + 30), "stud close to the work = more grip", 14, weight="bold", fill="#1f4e99"))
    b.append(T(X(wx0 + 16), Y(zn) + 22, "nose 10-15 mm onto the work", 13, fill="#555"))
    b.append(T(X(cx + 14), Y(zh + bt + 14) + 4, "washer + star knob, hand tight", 14))
    return svg("ill_clamp_insert", 1080, base_y + 40, "".join(b))

def ill_grid():
    S = 0.21; ox, oy = 40, 60
    m = 25.4; xa, xb, ya, yb = (v * m for v in M.grid_extents())
    X = lambda x: ox + x * S; Y = lambda y: oy + (1290 - y) * S
    b = [T(30, 36, "One continuous cut per line, back and forth", 22, weight="bold")]
    for x0, y0, w, l in M.strips + [M.topcap]:
        b.append(R(X(x0 * m), Y((y0 + l) * m), w * m * S, l * m * S, MDF2, "#7a5a3a", 1))
    gx, gy, gw, gh = (v * m for v in M.grid_border())
    b.append(R(X(gx), Y(gy + gh), gw * S, gh * S, "none", "#2b2b2b", 2.2))
    segs = M.grid_lines(); flip = False; nv = 0
    for a, c, major in segs:
        a = (a[0] * m, a[1] * m); c = (c[0] * m, c[1] * m)
        b.append(L(X(a[0]), Y(a[1]), X(c[0]), Y(c[1]), "#2b2b2b" if major else "#8a6a4a", 2.2 if major else 1, "0"))
    for i, (a, c, major) in enumerate(segs[:4]):
        a = (a[0] * m, a[1] * m); c = (c[0] * m, c[1] * m)
        if i % 2: a, c = c, a
        b.append(arrow(X(a[0]) + 0, Y(a[1]) + (-12 if i % 2 else 12), X(c[0]), Y(c[1]) + (12 if i % 2 else -12), "#c0392b", 3))
    b.append(T(X(M.BED_W * m) + 14, Y(1200), "border first, 1 mm deep,", 15))
    b.append(T(X(M.BED_W * m) + 14, Y(1200) + 20, "then the lines inside:", 15))
    b.append(T(X(M.BED_W * m) + 14, Y(1000), f"{sum(1 for a, c, _ in segs if a[0] == c[0])} lines along Y,", 15))
    b.append(T(X(M.BED_W * m) + 14, Y(1000) + 20, f"then {sum(1 for a, c, _ in segs if a[1] == c[1])} along X", 15))
    b.append(T(X(M.BED_W * m) + 14, Y(1000) + 40, f"lift {M.GRID_SAFE:g} mm between lines", 15))
    b.append(T(X(M.BED_W * m) + 14, Y(700), "thin: every 25 mm, 0.5 mm deep", 15, fill="#8a6a4a"))
    b.append(T(X(M.BED_W * m) + 14, Y(700) + 20, "thick: every 100 mm, 1 mm deep", 15, weight="bold"))
    b.append(T(X(M.BED_W * m) + 14, Y(480), "lines cross holes and", 15))
    b.append(T(X(M.BED_W * m) + 14, Y(480) + 20, "slot gaps without lifting", 15))
    return svg("ill_grid", 660, int(Y(0) + 20), "".join(b))

def ill_vcarve_grid():
    """what the grid should look like in VCarve with only the two GRID layers of the top job visible"""
    m = 25.4; S = 0.36; ox, oy = 300, 70
    X = lambda x: ox + x * S; Y = lambda y: oy + (M.D_TOTAL * m - y) * S
    xa, xb, ya, yb = (v * m for v in M.grid_extents())
    b = [T(30, 40, "What VCarve should show: the grid only, one vector per line", 21, weight="bold")]
    # layer panel
    b.append(R(20, 62, 250, 172, "#f4f4f4", "#999", 1.5)); b.append(T(32, 86, "Layers List", 16, weight="bold"))
    for i, (nm, col, on) in enumerate((("GRID_MAJOR_100mm", "#d4b000", True), ("GRID_MINOR_25mm", "#19c219", True),
                                       ("all other layers", "#ccc", False))):
        y = 116 + i * 30
        b.append(f'<circle cx="38" cy="{y - 5}" r="6" fill="{"#111" if on else "#fff"}" stroke="#555"/>')
        b.append(R(50, y - 13, 16, 14, col, "#333", 1)); b.append(T(74, y, nm, 14, fill="#111" if on else "#999"))
    b.append(T(32, 204, "black dot = visible", 13, fill="#555")); b.append(T(32, 222, "white dot = hidden", 13, fill="#555"))
    # job area
    b.append(R(X(0), Y(M.D_TOTAL * m), M.BED_W * m * S, M.D_TOTAL * m * S, "#fff", "#000", 1.5))
    for a_, c_, major in M.grid_lines():
        a_ = (a_[0] * m, a_[1] * m); c_ = (c_[0] * m, c_[1] * m)
        b.append(L(X(a_[0]), Y(a_[1]), X(c_[0]), Y(c_[1]), "#d4b000" if major else "#19c219", 2 if major else 1, "0"))
    gx, gy, gw, gh = (v * m for v in M.grid_border())
    b.append(R(X(gx), Y(gy + gh), gw * S, gh * S, "none", "#1f4e99", 2.5))
    for a_, c_, major in M.grid_lines():
        a_ = (a_[0] * m, a_[1] * m)
        b.append(R(X(a_[0]) - 2.5, Y(a_[1]) - 2.5, 5, 5, "#111", "#111", 0))
    b.append(R(X(gx) - 3.5, Y(gy) - 3.5, 7, 7, "#1f4e99", "#1f4e99", 0))
    # callouts
    b.append(T(X(xa), Y(0) + 18, f"one start node per line ({len(M.grid_lines())}) + 1 for the blue border", 13, weight="bold"))
    b.append(T(X(M.BED_W * m) + 6, Y(yb) + 4, f"Y {yb:.0f}", 12)); b.append(T(X(M.BED_W * m) + 6, Y(ya) + 4, f"Y {ya:.0f}", 12))
    b.append(T(X(xa), Y(yb) - 8, f"X {xa:.0f}", 12, "middle")); b.append(T(X(xb), Y(yb) - 8, f"X {xb:.0f}", 12, "end"))
    b.append(T(X(M.BED_W * m) + 8, Y(700), "blue = border:", 13, fill="#1f4e99")); b.append(T(X(M.BED_W * m) + 8, Y(700) + 16, "one closed", 13, fill="#1f4e99"))
    b.append(T(X(M.BED_W * m) + 8, Y(700) + 32, "rectangle,", 13, fill="#1f4e99")); b.append(T(X(M.BED_W * m) + 8, Y(700) + 48, "MAJOR layer", 13, fill="#1f4e99"))
    b.append(T(30, int(Y(0)) + 44, "(positions in mm, G57 = base front-left corner)", 13, fill="#555"))
    return svg("ill_vcarve_grid", 900, int(Y(0)) + 58, "".join(b))

def ill_screw():
    S = 80; base_y = 330; ox = 80
    Y = lambda z: base_y - z * S
    b = [T(30, 40, "How it all holds together (side cut-away)", 22, weight="bold")]
    b.append(R(ox, Y(M.THK), 820, M.THK * S, BASEC, "#5a4029", 2))
    b.append(R(ox, Y(2 * M.THK), 820, M.THK * S, MDF2, "#7a5a3a", 2))
    # strip screw
    sx = ox + 200
    b.append(R(sx - M.CBORE_D * S / 2, Y(2 * M.THK), M.CBORE_D * S, M.CBORE_DEPTH * S, "#fff", "#7a5a3a", 1))
    b.append(R(sx - M.THRU_D * S / 2, Y(2 * M.THK) + M.CBORE_DEPTH * S, M.THRU_D * S, (M.THK - M.CBORE_DEPTH) * S, "#fff", "#7a5a3a", 1))
    b.append(R(sx - M.INSERT_D * S / 2, Y(M.THK), M.INSERT_D * S, M.INSERT_DEPTH * S, "#c9a227", "#6b5200", 1.5))
    b.append(R(sx - M.HEAD_D * S / 2, Y(2 * M.THK) + (M.CBORE_DEPTH - M.HEAD_H) * S, M.HEAD_D * S, M.HEAD_H * S, "#444", "#111", 1))
    b.append(R(sx - 0.125 * S, Y(2 * M.THK) + M.CBORE_DEPTH * S, 0.25 * S, 0.625 * S, "#777", "#111", 1))
    b.append(T(sx, Y(2 * M.THK) - 14, "strip screw into base insert", 15, "middle", "bold"))
    # clamp insert
    cx = ox + 600
    b.append(R(cx - M.INSERT_D * S / 2, Y(2 * M.THK), M.INSERT_D * S, M.THK * S, "#fff", "#7a5a3a", 1))
    b.append(R(cx - M.INSERT_D * S / 2 - 2, Y(M.THK + 0.512), M.INSERT_D * S + 4, 0.512 * S, "#c9a227", "#6b5200", 1.5))
    b.append(R(cx - M.HOLD_RELIEF_D * S / 2, Y(M.THK), M.HOLD_RELIEF_D * S, M.HOLD_RELIEF_DEPTH * S, "#fff", "#5a4029", 1))
    b.append(R(cx - 0.125 * S, Y(2 * M.THK) - 60, 0.25 * S, 60 + 1.0 * S, "#777", "#111", 1))
    b.append(R(cx - 50, Y(2 * M.THK) - 80, 100, 22, "#2e6fb2", "#123", 1.5, 'rx="4"'))
    b.append(T(cx, Y(2 * M.THK) - 92, "clamp stud into strip insert", 15, "middle", "bold"))
    b.append(T(ox + 10, Y(1.5 * M.THK) + 6, "top strip (replaceable)", 15))
    b.append(T(ox + 10, Y(0.5 * M.THK) + 6, "base (permanent)", 15))
    b.append(T(30, base_y + 40, f"Low-head screw: head sits {D(M.CBORE_DEPTH - M.HEAD_H)} below the top. Replace the strip when about 3 mm (1/8\") is left above it.", 16))
    return svg("ill_screw", 1000, base_y + 60, "".join(b))

def ill_sheet(pass_no):
    S = 10.0; ox, oy = 250, 64
    y_front = M.REG_ROWS[0] - 48 if pass_no == 1 else M.REG_ROWS[0]
    ylo = -21 if pass_no == 1 else -2                    # pass 1: the half hanging off the front is drawn cut short
    yhi = M.D_TOTAL + 1 if pass_no == 1 else y_front + 97
    X = lambda x: ox + x * S; Y = lambda y: oy + (yhi - y) * S
    OR = 'fill="#e67e22" stroke="#7a3b00" stroke-width="2.5"'
    b = [T(30, 40, f"Full 4x8 sheet - pass {pass_no} (top view, front at the bottom)", 26, weight="bold")]
    b.append(R(X(0), Y(M.D_TOTAL), M.BED_W * S, M.D_TOTAL * S, BASEC, "#5a4029", 2.5))
    b.append(R(X(M.MRG), Y(M.RAIL_END), M.TOP_W * S, M.RAIL_END * S, MDF2, "#7a5a3a", 1.5))
    b.append(L(X(M.MRG), Y(M.STRIP_L), X(M.MRG + M.TOP_W), Y(M.STRIP_L), "#7a5a3a", 1.5, "none"))
    rx = X(M.BED_W) + 16
    if pass_no == 1:
        b.append(f'<path d="M{X(M.DATUM_X)},{Y(ylo)} L{X(M.DATUM_X)},{Y(y_front + 96)} L{X(M.DATUM_X + 48)},{Y(y_front + 96)} L{X(M.DATUM_X + 48)},{Y(ylo)}" fill="#f2e1c4" fill-opacity="0.85" stroke="#000" stroke-width="2.5"/>')
        zz = " ".join(f"{X(M.DATUM_X + 48 * k / 16):.0f},{Y(ylo) + (8 if k % 2 else -8):.0f}" for k in range(17))
        b.append(f'<polyline points="{zz}" fill="none" stroke="#000" stroke-width="2"/>')
        b.append(T(X(M.DATUM_X + 24), Y(ylo) + 38, "the near half carries on to the roller stand", 20, "middle", fill="#444"))
        b.append(T(X(M.DATUM_X + 24), Y(-10), "near half: off the front of the machine", 20, "middle", fill="#444"))
    else:
        b.append(R(X(M.DATUM_X), Y(y_front + 96), 48 * S, 96 * S, "#f2e1c4", "#000", 2.5, 'fill-opacity="0.85"'))
        b.append(T(X(M.DATUM_X + 24), Y(M.D_TOTAL + 28), "far half: hangs off the back", 22, "middle", fill="#444"))
        b.append(T(rx, Y(M.D_TOTAL + 28) + 8, "needs support", 20, fill="#444"))
    b.append(R(X(M.DATUM_X), Y(M.REG_ROWS[0] + M.SHIFT), 48 * S, M.SHIFT * S, "none", "#c0392b", 3, 'stroke-dasharray="12 7"'))
    b.append(T(X(M.DATUM_X + 24), Y(27), f"TILE {2 if pass_no == 1 else 1}", 40, "middle", "bold", "#c0392b")); b.append(T(X(M.DATUM_X + 24), Y(27) + 34, "red dashes = area cut in this pass", 21, "middle", fill="#c0392b"))
    yb = M.REG_ROWS[0] if pass_no == 1 else M.REG_ROWS[0] + M.SHIFT
    for x in M.REG_X: b.append(f'<circle cx="{X(x)}" cy="{Y(yb)}" r="11" fill="#1f6fb2" stroke="#0d3a66" stroke-width="2.5"/>')
    b.append(T(rx, Y(yb) + (30 if pass_no == 1 else 34), "blue = the 2 pin", 20, weight="bold", fill="#1f4e99")); b.append(T(rx, Y(yb) + (54 if pass_no == 1 else 58), "holes through" if pass_no == 1 else "holes, now over", 20, fill="#1f4e99")); b.append(T(rx, Y(yb) + (78 if pass_no == 1 else 82), "the sheet" if pass_no == 1 else "the rear row", 20, fill="#1f4e99"))
    for (x, y) in M.EDGE_STOP: b.append(f'<circle cx="{X(x)}" cy="{Y(y)}" r="11" {OR}/>')
    ym = M.EDGE_STOP[1][1]
    b.append(T(X(0) - 16, Y(ym) - 16, "3 edge-stop pins", 20, "end", "bold", "#b9560e")); b.append(T(X(0) - 16, Y(ym) + 8, "(orange): the long", 20, "end", fill="#b9560e")); b.append(T(X(0) - 16, Y(ym) + 32, "edge rests on them", 20, "end", fill="#b9560e"))
    if pass_no == 1:
        for (x, y) in M.END_STOP: b.append(f'<circle cx="{X(x)}" cy="{Y(y)}" r="11" {OR}/>')
        b.append(T(rx, Y(M.END_STOP[0][1]) - 14, "2 end-stop pins", 20, weight="bold", fill="#b9560e")); b.append(T(rx, Y(M.END_STOP[0][1]) + 10, "(orange): the far", 20, fill="#b9560e")); b.append(T(rx, Y(M.END_STOP[0][1]) + 34, "end stops here", 20, fill="#b9560e"))
        b.append(arrow(X(M.DATUM_X + 24), Y(34), X(M.DATUM_X + 24), Y(46), "#333", 4)); b.append(T(X(M.DATUM_X + 24), Y(34) + 26, "push the sheet back to the pins", 20, "middle", fill="#333"))
    else:
        b.append(arrow(X(M.DATUM_X + 24), Y(64), X(M.DATUM_X + 24), Y(74), "#333", 4)); b.append(T(X(M.DATUM_X + 24), Y(64) + 26, f"sheet moved back exactly {frac(M.SHIFT)}\"", 20, "middle", fill="#333"))
    b.append(T(X(0) - 16, Y(0) + 6, "front edge", 20, "end", "bold")); b.append(T(X(0) - 16, Y(0) + 30, "of the board", 20, "end"))
    return svg(f"ill_fullsheet{pass_no}", 1000, int(Y(ylo) + (56 if pass_no == 1 else 20)), "".join(b))

def ill_replace():
    S = 11; ox, oy = 60, 70
    X = lambda x: ox + x * S; Y = lambda y: oy + (M.D_TOTAL - y) * S
    b = [T(30, 40, "Replacing one worn strip", 22, weight="bold")]
    b.append(R(X(0), Y(M.D_TOTAL), M.BED_W * S, M.D_TOTAL * S, BASEC, "#5a4029", 2))
    for k, (x, y, w, h) in enumerate(M.strips):
        col = "#f7c59f" if k == 3 else MDF2
        b.append(R(X(x), Y(y + h), w * S, h * S, col, "#7a5a3a", 2 if k != 3 else 4))
    b.append(R(X(M.topcap[0]), Y(M.topcap[1] + M.topcap[3]), M.topcap[2] * S, M.topcap[3] * S, MDF2, "#7a5a3a", 2))
    x, y, w, h = M.strips[3]
    b.append(T(X(x + w / 2), Y(h / 2), "S4", 24, "middle", "bold", "#7a0000"))
    lines = ["1  Unscrew the old strip, lift it out.", "2  Cut a new one (by hand or on the machine).",
             "3  Lay it in with spacers, clamp it.", "4  Run only that strip's layers (S4_...).", "5  Flip, drive 5 clamp inserts, flip back.",
             "6  Screw down, skim, re-engrave the grid."]
    for i, s in enumerate(lines): b.append(T(X(M.BED_W) + 24, Y(M.D_TOTAL) + 30 + 30 * i, s, 17))
    return svg("ill_replace", 1150, int(Y(0) + 30), "".join(b))

def ill_lay_base():
    S = 9; ox, oy = 190, 96
    X = lambda x: ox + x * S; Y = lambda y: oy + (M.D_TOTAL - y) * S
    g = (M.FRAME_IN_W - M.BED_W) / 2
    b = [T(30, 40, "Laying the two base halves on the frame (seen from above)", 21, weight="bold")]
    for x0 in (-g - 2.2, M.BED_W + g):
        b.append(R(X(x0), Y(M.D_TOTAL + 1.5), 2.2 * S, (M.D_TOTAL + 3) * S, "#5d646b", "#222", 1.5))
    b.append(T(X(-g - 1.1), Y(M.D_TOTAL + 1.5) - 8, "Y rail", 14, "middle", fill="#333")); b.append(T(X(M.BED_W + g + 1.1), Y(M.D_TOTAL + 1.5) - 8, "Y rail", 14, "middle", fill="#333"))
    for i, (a, e) in enumerate(M.CROSSBEAMS_MM):
        b.append(R(X(-g), Y(e / 25.4), M.FRAME_IN_W * S, (e - a) / 25.4 * S, AL, "#555", 1))
        b.append(T(X(M.BED_W + g + 2.6), Y((a + e) / 50.8) + 5, f"beam {i+1}", 14, fill="#555"))
    b.append(R(X(0), Y(M.SEAM_Y), M.BED_W * S, M.BASE_FRONT * S, "#d9c2a0", "#5a4029", 2, 'fill-opacity="0.9"'))
    b.append(R(X(0), Y(M.D_TOTAL), M.BED_W * S, M.BASE_REAR * S, "#c9ad84", "#5a4029", 2, 'fill-opacity="0.9"'))
    b.append(T(X(M.BED_W / 2), Y(M.SEAM_Y / 2) - 4, "FRONT HALF", 20, "middle", "bold", "#3d2a17")); b.append(T(X(M.BED_W / 2), Y(M.SEAM_Y / 2) + 18, DD(M.BED_W, M.BASE_FRONT), 15, "middle", fill="#3d2a17"))
    yr = (M.SEAM_Y + M.D_TOTAL) / 2
    b.append(T(X(M.BED_W / 2), Y(yr) - 4, "REAR HALF", 20, "middle", "bold", "#3d2a17")); b.append(T(X(M.BED_W / 2), Y(yr) + 18, DD(M.BED_W, M.BASE_REAR), 15, "middle", fill="#3d2a17"))
    b.append(L(X(0), Y(M.SEAM_Y), X(M.BED_W), Y(M.SEAM_Y), "#c0392b", 4, "none"))
    b.append(badge(X(M.BED_W * 0.8), Y(M.SEAM_Y), 2)); b.append(T(X(M.BED_W * 0.8) - 22, Y(M.SEAM_Y) - 12, "glue in the seam, on the middle of beam 3", 14, "end", "bold", "#c0392b"))
    b.append(badge(X(M.BED_W * 0.2), Y(0), 1)); b.append(T(X(M.BED_W * 0.2) + 24, Y(0) - 10, "front edge flush with the front of beam 1", 14, weight="bold", fill="#c0392b"))
    b.append(badge(X(0), Y(M.D_TOTAL * 0.72), 3)); b.append(T(X(0) - 22, Y(M.D_TOTAL * 0.72) - 8, "same small gap", 13, "end", "bold", "#c0392b")); b.append(T(X(0) - 22, Y(M.D_TOTAL * 0.72) + 10, f"both sides (~{g*25.4:.0f} mm)", 13, "end", fill="#c0392b"))
    b.append(badge(X(M.BED_W * 0.5), Y(M.D_TOTAL), 4)); b.append(T(X(M.BED_W * 0.5) + 24, Y(M.D_TOTAL) + 20, "back edge on beam 5", 14, weight="bold", fill="#c0392b"))
    b.append(T(X(0), Y(0) + 40, "FRONT of the machine", 18, weight="bold"))
    return svg("ill_lay_base", 860, int(Y(0) + 56), "".join(b))

def ill_reach():
    S = 62; ox, oy = 150, 90; W_, H_ = 9.7, 6.2
    X = lambda x: ox + x * S; Y = lambda y: oy + (H_ - y) * S
    rx, ry = M.REACH_X0, M.REACH_Y0
    b = [T(30, 40, "Finding the left and front limits (front-left corner, from above)", 19, weight="bold")]
    b.append(f'<rect x="{X(0)}" y="{Y(H_)}" width="{W_*S}" height="{H_*S}" fill="{BASEC}" fill-opacity="0.55" stroke="none"/>')
    b.append(f'<path d="M{X(0)},{Y(H_)} L{X(0)},{Y(0)} L{X(W_)},{Y(0)}" fill="none" stroke="#5a4029" stroke-width="5"/>')
    b.append(L(X(rx), Y(H_), X(rx), Y(ry), "#c0392b", 2, "7 5")); b.append(L(X(rx), Y(ry), X(W_), Y(ry), "#c0392b", 2, "7 5"))
    def bit(x, y): return f'<circle cx="{X(x)}" cy="{Y(y)}" r="{0.125*S+6:.0f}" fill="#fff" stroke="#222" stroke-width="2"/><circle cx="{X(x)}" cy="{Y(y)}" r="3" fill="#222"/>'
    b.append(arrow(X(4.2), Y(4.3), X(rx) + 22, Y(4.3), "#1f4e99", 4)); b.append(bit(rx, 4.3)); b.append(badge(X(4.6), Y(4.3), 1, "#1f4e99"))
    b.append(T(X(5.0), Y(4.3) - 4, "jog LEFT (X-) until it stops", 17, weight="bold", fill="#1f4e99"))
    b.append(R(X(5.0), Y(4.3) + 8, 190, 30, "#111", "#111", 1, 'rx="4"')); b.append(T(X(5.0) + 10, Y(4.3) + 29, f"G57   X  {rx*25.4:.2f}", 17, weight="bold", fill="#7CFC00"))
    b.append(T(X(5.0) + 200, Y(4.3) + 29, "= REACH_X0", 16, weight="bold", fill="#c0392b"))
    b.append(arrow(X(3.2), Y(2.6), X(3.2), Y(ry) - 22, "#1f4e99", 4)); b.append(bit(3.2, ry)); b.append(badge(X(3.2), Y(3.0), 2, "#1f4e99"))
    b.append(T(X(3.6), Y(2.6) - 6, "jog to the FRONT (Y-) until it stops", 17, weight="bold", fill="#1f4e99"))
    b.append(R(X(3.6), Y(2.6) + 6, 190, 30, "#111", "#111", 1, 'rx="4"')); b.append(T(X(3.6) + 10, Y(2.6) + 27, f"G57   Y  {ry*25.4:.2f}", 17, weight="bold", fill="#7CFC00"))
    b.append(T(X(3.6) + 200, Y(2.6) + 27, "= REACH_Y0", 16, weight="bold", fill="#c0392b"))
    b.append(T(X(rx) + 8, Y(H_) + 18, "red dashes = the limits you are finding", 13, fill="#c0392b"))
    b.append(T(X(0) - 14, Y(H_ / 2 + 1.5), "LEFT edge", 18, "end", "bold", "#5a4029")); b.append(T(X(W_ / 2), Y(0) + 34, "FRONT edge of the base", 18, "middle", "bold", "#5a4029"))
    b.append(T(X(W_ - 0.2), Y(H_ - 0.9), ("numbers shown = this machine, in mm" if getattr(M, "REACH_MEASURED", False) else "numbers shown are examples (mm): write down YOURS"), 15, "end", fill="#5a4029"))
    return svg("ill_reach", 850, int(Y(0) + 60), "".join(b))

def ill_scale():
    S = 8; ox, oy = 240, 70
    X = lambda x: ox + x * S; Y = lambda y: oy + (M.D_TOTAL - y) * S
    b = [T(30, 40, "Scale check: three V-bit pricks, two tape measurements", 21, weight="bold")]
    b.append(R(X(0), Y(M.D_TOTAL), M.BED_W * S, M.D_TOTAL * S, BASEC, "#5a4029", 2))
    pts = [(5, 5), (45, 5), (5, 45)]
    for x, y in pts: b.append(f'<circle cx="{X(x)}" cy="{Y(y)}" r="6" fill="#c0392b"/>')
    b.append(dim(X(5) + 8, Y(5) + 30, X(45) - 8, Y(5) + 30, 'along X: must measure 1000 mm', off=0, size=14))
    b.append(arrow(X(5) - 20, Y(25), X(5) - 20, Y(5) - 8, "#1f4e99")); b.append(arrow(X(5) - 20, Y(25), X(5) - 20, Y(45) + 8, "#1f4e99"))
    b.append(T(X(0) - 12, Y(25) - 6, "along Y:", 15, "end", "bold", "#1f4e99")); b.append(T(X(0) - 12, Y(25) + 14, 'must measure 1000 mm', 15, "end", "bold", "#1f4e99"))
    b.append(T(X(5) + 12, Y(5) - 12, "A  (G54 X75 Y75)", 14, fill="#7a0000")); b.append(T(X(45) - 12, Y(5) - 12, "B  (X1075 Y75)", 14, "end", fill="#7a0000")); b.append(T(X(5) + 12, Y(45) + 5, "C  (X75 Y1075)", 14, fill="#7a0000"))
    b.append(T(X(0), Y(0) + 30, "FRONT", 17, weight="bold"))
    return svg("ill_scale", 800, int(Y(0) + 44), "".join(b))

def ill_surface(which="base"):
    S = 9; ox, oy = 190, 70
    X = lambda x: ox + x * S; Y = lambda y: oy + (M.D_TOTAL - y) * S
    d = M.SURF_BITS[0]; x0, x1, ys = M.surf_passes(which, d)
    b = [T(30, 40, f"What the surfacing program does ({d:g}\" bit, seen from above)", 21, weight="bold")]
    b.append(R(X(0), Y(M.D_TOTAL), M.BED_W * S, M.D_TOTAL * S, BASEC, "#5a4029", 2))
    b.append(R(X(x0 - d / 2), Y(ys[-1] + d / 2), (x1 - x0 + d) * S, (ys[-1] - ys[0] + d) * S, "#f4e3c3", "#7a5a3a", 1.5))
    if which == "top":
        for c in M.tracks: b.append(R(X(c - M.SLOT_W / 2), Y(M.STRIP_L), M.SLOT_W * S, M.STRIP_L * S, "#2b2f33", "none", 0))
        b.append(L(X(M.MRG), Y(M.STRIP_L), X(M.MRG + M.TOP_W), Y(M.STRIP_L), "#7a5a3a", 1.5, "none"))
    rows = ys[::4]; left = True; path = [f"M{X(x0):.1f},{Y(rows[0]):.1f}"]
    for i, y in enumerate(rows):
        if i: path.append(f"L{X(x0 if left else x1):.1f},{Y(y):.1f}")
        path.append(f"L{X(x1 if left else x0):.1f},{Y(y):.1f}"); left = not left
    b.append(f'<path d="{" ".join(path)}" fill="none" stroke="#1f4e99" stroke-width="1.6"/>')
    b.append(f'<circle cx="{X(x0)}" cy="{Y(ys[0])}" r="{d/2*S:.1f}" fill="#c0392b" fill-opacity="0.5" stroke="#7a0000" stroke-width="2"/>')
    b.append(arrow(X(x0) - 70, Y(ys[0]) - 50, X(x0) - 6, Y(ys[0]) - 6, "#c0392b")); b.append(T(X(x0) - 74, Y(ys[0]) - 74, "starts here", 15, "end", "bold", "#c0392b")); b.append(T(X(x0) - 74, Y(ys[0]) - 56, "(front-left)", 14, "end", fill="#c0392b"))
    b.append(T(X(M.BED_W) + 12, Y(25), "blue = path of the", 14, fill="#1f4e99")); b.append(T(X(M.BED_W) + 12, Y(25) + 18, "bit centre (every", 14, fill="#1f4e99")); b.append(T(X(M.BED_W) + 12, Y(25) + 36, f"4th of {len(ys)} passes)", 14, fill="#1f4e99"))
    b.append(T(X(M.BED_W) + 12, Y(40), "pale = area that", 14, fill="#7a5a3a")); b.append(T(X(M.BED_W) + 12, Y(40) + 18, "gets skimmed", 14, fill="#7a5a3a"))
    b.append(T(X(M.BED_W) + 12, Y(54), "back of the base:", 14, fill="#5a4029")); b.append(T(X(M.BED_W) + 12, Y(54) + 18, "out of reach,", 14, fill="#5a4029")); b.append(T(X(M.BED_W) + 12, Y(54) + 36, "left as it is", 14, fill="#5a4029"))
    b.append(T(X(0), Y(0) + 34, "FRONT", 18, weight="bold"))
    return svg(f"ill_surface_{which}", 900, int(Y(0) + 50), "".join(b))

def ill_base_job():
    S = 9; ox, oy = 40, 70
    X = lambda x: ox + x * S; Y = lambda y: oy + (M.D_TOTAL - y) * S
    b = [T(30, 40, "What the base job cuts (01_BASE file, seen from above)", 21, weight="bold")]
    b.append(R(X(0), Y(M.D_TOTAL), M.BED_W * S, M.D_TOTAL * S, BASEC, "#5a4029", 2))
    for a, e in M.CROSSBEAMS_MM: b.append(R(X(0), Y(e / 25.4), M.BED_W * S, (e - a) / 25.4 * S, "#9ea7b0", "none", 0, 'fill-opacity="0.35"'))
    for c in M.tracks: b.append(R(X(c - M.DADO_W / 2), Y(M.DADO_Y1), M.DADO_W * S, (M.DADO_Y1 - max(M.DADO_Y0, 0)) * S, "#c0392b", "#7a0000", 1))
    for v in M.inserts.values():
        for x, y in v: b.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="5" fill="#f1c40f" stroke="#111" stroke-width="1.2"/>')
    for x, y in M.holds: b.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="3.2" fill="#1f6fb2" stroke="#fff" stroke-width="0.8"/>')
    lx = X(M.BED_W) + 24; ni = sum(len(v) for v in M.inserts.values())
    rows = [("#c0392b", "rect", f"{M.N_TRACKS} track grooves (DADO_POCKET)", f"{D(M.DADO_W)} wide, {D(M.TRACK_H)} deep"),
            ("#f1c40f", "big", f"{ni} insert holes (INSERT_HOLE + RECESS)", f"{MM(M.INSERT_D)} mm dia, {MM(M.INSERT_DEPTH,1)} mm deep; lip recess {MM(M.INSERT_FLANGE_D)} x {MM(M.INSERT_FLANGE_DEPTH)} mm"),
            ("#1f6fb2", "small", f"{len(M.holds)} relief holes (CLAMP_STUD_RELIEF)", f"{D(M.HOLD_RELIEF_D)} dia, {D(M.HOLD_RELIEF_DEPTH)} deep"),
            ("#9ea7b0", "rect", "grey bands = crossbeams underneath", "(REF layers: never cut these)")]
    for i, (col, k, t1, t2) in enumerate(rows):
        y = 150 + i * 92
        if k == "rect": b.append(R(lx, y - 14, 26, 18, col, "#333", 1))
        else: b.append(f'<circle cx="{lx+13}" cy="{y-5}" r="{9 if k == "big" else 6}" fill="{col}" stroke="#111"/>')
        b.append(T(lx + 36, y, t1, 15, weight="bold")); b.append(T(lx + 36, y + 20, t2, 14, fill="#444"))
    b.append(T(lx, 150 + 4 * 92, "Everything is cut with the", 15)); b.append(T(lx, 150 + 4 * 92 + 20, "1/4\" end mill, in G57.", 15))
    b.append(T(X(0), Y(0) + 34, "FRONT", 18, weight="bold"))
    return svg("ill_base_job", 980, int(Y(0) + 50), "".join(b))

def ill_dado_front():
    S = 300; ox, oy = 110, 110
    b = [T(30, 40, "Front end of a track groove: square it up, then check the track sits flush", 19, weight="bold")]
    w = M.DADO_W * S; r = M.BIT_D / 2 * S; y0 = max(M.DADO_Y0, 0) * S; fy = oy + 250          # fy = the base's front edge on the page
    b.append(R(ox - 90, oy, w + 180, 250, BASEC, "#5a4029", 2))
    b.append(T(ox - 84, oy + 22, "top view", 14, fill="#3d2a17"))
    b.append(f'<path d="M{ox},{oy} L{ox},{fy - y0 - r} A{r},{r} 0 0 0 {ox + r},{fy - y0} L{ox + w - r},{fy - y0} A{r},{r} 0 0 0 {ox + w},{fy - y0 - r} L{ox + w},{oy} Z" fill="#fff" stroke="#5a4029" stroke-width="2"/>')
    b.append(T(ox + w / 2, oy + 60, "groove cut", 15, "middle")); b.append(T(ox + w / 2, oy + 80, "by the machine", 15, "middle"))
    b.append(f'<path d="M{ox},{fy - y0 - r} A{r},{r} 0 0 0 {ox + r},{fy - y0} L{ox + w - r},{fy - y0} A{r},{r} 0 0 0 {ox + w},{fy - y0 - r} L{ox + w},{fy} L{ox},{fy} Z" fill="#c0392b" fill-opacity="0.75" stroke="#7a0000" stroke-width="1.5"/>')
    b.append(arrow(ox + w + 96, fy - 70, ox + w - 14, fy - y0 - 12, "#c0392b"))
    b.append(T(ox + w + 100, fy - 92, "red = pare this away", 15, weight="bold", fill="#c0392b")); b.append(T(ox + w + 100, fy - 72, f"with a chisel (front {frac(max(M.DADO_Y0,0)+M.BIT_D/2, 16)}\")", 14, fill="#c0392b"))
    b.append(T(ox + w / 2, fy + 24, "FRONT edge of the base", 15, "middle", "bold", "#5a4029"))
    # right: flush check (end view)
    S2 = 150; cx = 800; by_ = oy + 190
    tw, th, sw, t = M.TRACK_W * S2, M.TRACK_H * S2, M.SLOT_W * S2, 0.06 * S2
    b.append(T(cx - 150, oy + 22, "end view: flush check", 14, fill="#3d2a17"))
    b.append(R(cx - 150, by_ - th, 300, M.THK * S2, BASEC, "#5a4029", 2))
    b.append(R(cx - M.DADO_W * S2 / 2, by_ - th, M.DADO_W * S2, th, "#fff", "#5a4029", 1.5))
    pts = [(-tw/2, 0), (tw/2, 0), (tw/2, th), (sw/2, th), (sw/2, th-t), (tw/2-t, th-t), (tw/2-t, t), (-tw/2+t, t), (-tw/2+t, th-t), (-sw/2, th-t), (-sw/2, th), (-tw/2, th)]
    b.append('<polygon points="' + " ".join(f"{cx + a:.1f},{by_ - c:.1f}" for a, c in pts) + f'" fill="{AL}" stroke="#222" stroke-width="1.5"/>')
    b.append(R(cx - 170, by_ - th - 16, 340, 14, "#d5d8dc", "#333", 1.5)); b.append(T(cx, by_ - th - 26, "steel rule laid across the groove", 14, "middle", "bold"))
    b.append(T(cx, by_ + M.THK * S2 - th + 26, "track top flush with the MDF,", 14, "middle")); b.append(T(cx, by_ + M.THK * S2 - th + 46, "or up to 0.25 mm (0.010\") low. Never proud.", 14, "middle"))
    return svg("ill_dado_front", 1000, int(fy + 76), "".join(b))

def ill_insert_base():
    S = 150; ox = 60; top = 250
    b = [T(30, 40, "Driving a base insert (side cut-away), and the holes to leave empty", 19, weight="bold")]
    b.append(R(ox, top, 820, M.THK * S, BASEC, "#5a4029", 2))
    def hole(cx, d, dep): b.append(R(cx - d * S / 2, top - 1, d * S, dep * S + 1, "#fff", "#5a4029", 1.5))
    def insert(cx, ytop):
        il = M.INSERT_LEN * S; d = M.INSERT_D * S; fd = (M.INSERT_FLANGE_D - 0.02) * S; ft = 0.04 * S
        b.append(R(cx - d / 2 - 2, ytop, d + 4, il, "#c9a227", "#6b5200", 1.5)); b.append(R(cx - fd / 2, ytop, fd, ft, "#c9a227", "#6b5200", 1.5))
        for k in range(5): b.append(L(cx - d / 2 - 2, ytop + 6 + k * il / 5, cx + d / 2 + 2, ytop + 12 + k * il / 5, "#6b5200", 1, "none"))
    # 1: being driven
    c1 = ox + 150; hole(c1, M.INSERT_D, M.INSERT_DEPTH); hole(c1, M.INSERT_FLANGE_D, M.INSERT_FLANGE_DEPTH); insert(c1, top - 0.25 * S)
    b.append(R(c1 - 0.125 * S, top - 0.25 * S - 110, 0.25 * S, 112, "#9aa0a6", "#222", 1.2)); b.append(R(c1 - 0.22 * S, top - 0.25 * S - 22, 0.44 * S, 20, "#777", "#222", 1.2))
    b.append(R(c1 - 0.2 * S, top - 0.25 * S - 132, 0.4 * S, 24, "#555", "#222", 1.2))
    b.append(T(c1 + 60, top - 150, "1/4-20 bolt", 14)); b.append(T(c1 + 60, top - 88, "nut locked down", 14)); b.append(T(c1 + 60, top - 70, "onto the insert", 14))
    b.append(T(c1, top + M.THK * S + 42, "1  driving it in", 16, "middle", "bold")); b.append(T(c1, top + M.THK * S + 62, "(drill on slow, or a wrench)", 13, "middle", fill="#555"))
    # 2: done
    c2 = ox + 420; hole(c2, M.INSERT_D, M.INSERT_DEPTH); hole(c2, M.INSERT_FLANGE_D, M.INSERT_FLANGE_DEPTH); insert(c2, top + (M.INSERT_FLANGE_DEPTH - 0.04) * S)
    b.append(L(c2 - 110, top, c2 + 110, top, "#1f4e99", 1.5, "5 4")); b.append(T(c2, top - 14, f"lip in its {MM(M.INSERT_FLANGE_D)} x {MM(M.INSERT_FLANGE_DEPTH)} mm recess", 14, "middle", "bold", "#1f4e99"))
    b.append(T(c2 + 62, top + M.THK * S - 22, "hole goes right through;", 12, fill="#3d2a17")); b.append(T(c2 + 62, top + M.THK * S - 7, f"insert ends {(M.INSERT_LEN+M.INSERT_FLANGE_DEPTH-M.THK)*25.4:.1f} mm below", 12, fill="#3d2a17"))
    b.append(T(c2, top + M.THK * S + 42, f"2  done: {D(M.INSERT_D)} hole", 16, "middle", "bold")); b.append(T(c2, top + M.THK * S + 62, f"{sum(len(v) for v in M.inserts.values())} of these, in pairs across each strip", 13, "middle", fill="#555"))
    # 3: relief hole
    c3 = ox + 700; hole(c3, M.HOLD_RELIEF_D, M.HOLD_RELIEF_DEPTH)
    b.append(T(c3, top - 34, "NO insert here", 16, "middle", "bold", "#c0392b")); b.append(T(c3, top - 14, f"smaller hole, {frac(M.HOLD_RELIEF_D)}\"", 13, "middle", fill="#c0392b"))
    b.append(T(c3, top + M.THK * S + 42, "3  relief hole: leave empty", 16, "middle", "bold")); b.append(T(c3, top + M.THK * S + 62, f"{len(M.holds)} of these, single, on each strip's centre line", 13, "middle", fill="#555"))
    return svg("ill_insert_base", 960, int(top + M.THK * S + 80), "".join(b))

def ill_top_job():
    S = 17.5; ox, oy = 84, 100; k = 0
    x0, y0, w, l = M.strips[k]
    X = lambda y: ox + (y - y0) * S; Y = lambda x: oy + (x - x0) * S          # strip drawn lying down: its length runs left to right
    b = [T(30, 40, "What the top job drills in each strip (strip S1 shown, lying on its side)", 19, weight="bold")]
    b.append(R(X(y0), Y(x0), l * S, w * S, MDF2, "#7a5a3a", 2))
    b.append(T(X(y0) - 8, Y(x0 + w / 2) + 5, "FRONT", 14, "end", "bold")); b.append(T(X(y0 + l) + 8, Y(x0 + w / 2) + 5, "BACK", 14, weight="bold"))
    def own(pts): return [(x, y) for x, y in pts if M.owner(x, y) == f"S{k+1}"]
    for x, y in M.inserts[f"S{k+1}"]: b.append(f'<circle cx="{X(y):.1f}" cy="{Y(x):.1f}" r="{M.CBORE_D/2*S*1.5:.1f}" fill="#3a3a3a"/><circle cx="{X(y):.1f}" cy="{Y(x):.1f}" r="{M.THRU_D/2*S:.1f}" fill="#f1c40f"/>')
    for x, y in own(M.dogs): b.append(f'<circle cx="{X(y):.1f}" cy="{Y(x):.1f}" r="{M.DOG_D/2*S:.1f}" fill="#5b3f8c" stroke="#2d1f47"/>')
    for x, y in own(M.holds): b.append(f'<circle cx="{X(y):.1f}" cy="{Y(x):.1f}" r="{M.INSERT_D/2*S:.1f}" fill="#c9a227" stroke="#111" stroke-width="1.5"/>')
    for x, y in own(M.pins): b.append(f'<circle cx="{X(y):.1f}" cy="{Y(x):.1f}" r="{M.PIN_D/2*S:.1f}" fill="#1f6fb2"/>')
    thru = M.THK + M.THRU_OVER
    rows = [("#3a3a3a", "1  Counterbore", f"{D(M.CBORE_D)} dia, {D(M.CBORE_DEPTH)} deep", "8 per strip: seats the screw head"),
            ("#f1c40f", "2  Screw hole", f"{D(M.THRU_D)} dia, right through", "in the middle of each counterbore"),
            ("#1f6fb2", "3  Pin hole", f"{D(M.PIN_D)} dia, right through", "in S1, S7, the rail; one in S2"),
            ("#5b3f8c", "4  Dog hole", f"{D(M.DOG_D)} dia, right through", "6 per strip, on its centre line"),
            ("#c9a227", "5  Clamp-insert hole", f"{D(M.INSERT_D)} dia, right through", "5 per strip, between the dogs")]
    yl = Y(x0 + w) + 50
    for i, (col, t1, t2, t3) in enumerate(rows):
        cx = 40 + (i % 3) * 310; cy = yl + (i // 3) * 74
        b.append(f'<circle cx="{cx+10}" cy="{cy-5}" r="10" fill="{col}" stroke="#111"/>')
        b.append(T(cx + 28, cy, t1, 15, weight="bold")); b.append(T(cx + 28, cy + 19, t2, 13, fill="#333")); b.append(T(cx + 28, cy + 36, t3, 13, fill="#666"))
    b.append(T(40 + 2 * 310, yl + 74, f"\"Right through\" = {MM(thru)} mm:", 13, weight="bold")); b.append(T(40 + 2 * 310, yl + 93, f"the strip plus {MM(M.THRU_OVER)} mm into the base.", 13, fill="#333"))
    return svg("ill_top_job", 1000, int(yl + 130), "".join(b))

def ill_square():
    S = 30; ox, oy = 150, 80; H_ = 15.0
    X = lambda x: ox + x * S; Y = lambda y: oy + (H_ - y) * S
    b = [T(30, 40, "The datum square in place, with a workpiece pushed into its corner", 19, weight="bold")]
    b.append(R(X(0), Y(H_), 19 * S, H_ * S, MDF2, "#7a5a3a", 1.5, 'fill-opacity="0.5"'))
    b.append(f'<path d="M{X(0)},{Y(H_)} L{X(0)},{Y(0)} L{X(19)},{Y(0)}" fill="none" stroke="#5a4029" stroke-width="4"/>')
    b.append('<polygon points="' + " ".join(f"{X(p):.1f},{Y(q):.1f}" for p, q in M.square_poly()) + '" fill="#2e8b57" stroke="#14532d" stroke-width="2"/>')
    for x, y in M.DATUM_PINS: b.append(f'<circle cx="{X(x)}" cy="{Y(y)}" r="{M.PIN_D/2*S+1:.1f}" fill="#d5d8dc" stroke="#222" stroke-width="1.5"/>')
    b.append(R(X(M.DATUM_X), Y(M.DATUM_Y + 9), 13 * S, 9 * S, "#f6e7c8", "#333", 2)); b.append(T(X(M.DATUM_X + 6.5), Y(M.DATUM_Y + 4.5) - 6, "your workpiece", 19, "middle", "bold")); b.append(T(X(M.DATUM_X + 6.5), Y(M.DATUM_Y + 4.5) + 16, "pushed against both inside edges", 14, "middle", fill="#444"))
    b.append(f'<circle cx="{X(M.DATUM_X)}" cy="{Y(M.DATUM_Y)}" r="3" fill="#c0392b" stroke="#fff" stroke-width="0.8"/>')
    b.append(arrow(X(M.DATUM_X + 1.6), Y(M.DATUM_Y + 1.5), X(M.DATUM_X) + 4, Y(M.DATUM_Y) - 4, "#c0392b"))
    b.append(T(X(M.DATUM_X + 1.0), Y(M.DATUM_Y + 2.4), "X0 Y0 (G54) = the workpiece's front-left corner", 14, weight="bold", fill="#c0392b"))
    b.append(T(X(M.DATUM_X + 1.0), Y(M.DATUM_Y + 1.8), "(the round pocket there gives a sharp corner room)", 12, fill="#c0392b"))
    b.append(T(X(0) - 12, Y(9), "4 dowel pins", 14, "end", "bold")); b.append(T(X(0) - 12, Y(9) + 18, "hold the square", 13, "end", fill="#444")); b.append(arrow(X(0) - 8, Y(9) - 4, X(1.5) - 8, Y(9), "#333", 1.8))
    b.append(T(X(0) - 12, Y(13.2), "green L =", 14, "end", "bold", "#14532d")); b.append(T(X(0) - 12, Y(13.2) + 18, "datum square", 14, "end", "bold", "#14532d"))
    b.append(T(X(0) - 12, Y(0) + 6, "board corner", 13, "end", fill="#5a4029")); b.append(T(X(9.5), Y(0) + 30, "FRONT edge of the spoilboard", 16, "middle", "bold", "#5a4029"))
    return svg("ill_square", 760, int(Y(0) + 46), "".join(b))

def sq_xy():
    """X/Y travel of the bit centre over both datum-square toolpaths"""
    r = [t for t in tps_rest() if t["name"].startswith("Square")]
    f = lambda k: f"{k.upper()} {min(t[k][0] for t in r):.1f} to {max(t[k][1] for t in r):.1f}"
    return f("x") + ", " + f("y")

SAFE_TOP = math.ceil((M.THK * 25.4 + 5) / 5) * 5      # travel height above the spoilboard that clears the datum square (mm)
def ill_sq_clear():
    S = 6.0; gx, gy = 40, 262; H = M.THK * 25.4; st = 6; col = "#2e7d1e"
    Y = lambda z: gy - z * S
    b = [T(20, 34, "The square is higher than a thin workpiece", 21, weight="bold")]
    b.append(R(gx, gy, 520, 40, BASEC, "#5a4029", 2)); b.append(T(gx + 510, gy + 26, "spoilboard", 14, "end", fill="#3d2a17"))
    sx = gx + 60; sw = 100
    b.append(R(sx, Y(H), sw, H * S, "#2e8b57", "#14532d", 2)); b.append(T(sx + sw / 2, Y(H / 2) - 2, "square", 15, "middle", "bold", "#fff")); b.append(T(sx + sw / 2, Y(H / 2) + 17, f"{H:.1f} mm", 14, "middle", "bold", "#fff"))
    b.append(R(sx + sw, Y(st), 300, st * S, "#f6e7c8", "#333", 2)); b.append(T(sx + sw + 150, Y(st / 2) + 5, f"workpiece, {st} mm", 14, "middle", "bold"))
    zb = st + 5; b.append(L(sx + sw + 4, Y(zb), sx + sw + 300, Y(zb), "#c0392b", 3)); b.append(T(sx + sw + 60, Y(zb) - 8, f"Safe Z 5 mm: {zb} mm high, hits the square", 14, weight="bold", fill="#c0392b"))
    b.append(f'<circle cx="{sx+sw+4}" cy="{Y(zb):.1f}" r="8" fill="#c0392b"/>')
    b.append(L(gx, Y(SAFE_TOP), sx + sw + 300, Y(SAFE_TOP), col, 3)); b.append(T(sx + sw + 60, Y(SAFE_TOP) - 8, f"Safe Z {SAFE_TOP - st} mm: {SAFE_TOP} mm high, clears it", 14, weight="bold", fill=col))
    tx = 610; b.append(R(tx, 62, 350, 32, "#dfe6f0", "none", 0)); b.append(T(tx + 10, 84, "Workpiece", 14, weight="bold", fill="#1f3a66")); b.append(T(tx + 135, 84, "Safe Z (Z1) and start Z gap", 14, weight="bold", fill="#1f3a66"))
    for i, t in enumerate((3, 6, 9, 12, 18)):
        y = 94 + 30 * i; b.append(R(tx, y, 350, 30, "#f6f8fb" if i % 2 else "#fff", "#d5dbe5", 1)); b.append(T(tx + 10, y + 21, f"{t} mm", 15, weight="bold")); b.append(T(tx + 135, y + 21, f"{max(5, SAFE_TOP - t)} mm or more", 15))
    b.append(R(tx, 244, 350, 30, "#f6f8fb", "#d5dbe5", 1)); b.append(T(tx + 10, 265, f"{SAFE_TOP - 5} mm and up", 15, weight="bold")); b.append(T(tx + 135, 265, "5 mm or more", 15))
    b.append(T(tx, 298, f"Rule: workpiece + Safe Z = {SAFE_TOP} mm or more", 14.5, weight="bold", fill=col))
    return svg("ill_sq_clear", 980, 318, "".join(b))

def ill_sq_job():
    return form("ill_sq_job", "Job Setup for the datum square", "Job Setup",
        [("Job Type", "Single Sided", "Everything is cut from the top."),
         ("Width (X)", f"{MM(M.SQ_JOB, 1)} mm", "Filled in from the drawing. Another number? Wrong file, or the inch one."),
         ("Height (Y)", f"{MM(M.SQ_JOB, 1)} mm", "The same."),
         ("Thickness (Z)", f"{_t:.2f} mm", "Type what YOUR offcut measures with calipers."),
         ("Z Zero Position", "Machine Bed", "Z0 is the spoilboard under the offcut. Only if you will zero on top of the offcut: Material Surface."),
         ("XY Datum Position", "bottom-left", "X0 Y0 is the offcut's front-left corner."),
         ("Use Offset", "not ticked", "An offset would shift the zero away from the corner.")])

def ill_sq_pins():
    return form("ill_sq_pins", "Toolpath 1 of 2: the four pin holes", "Pocket Toolpath",
        [("Start Depth", "0", "The top of the offcut, also with Machine Bed."),
         ("Cut Depth", f"{_t + 0.25:.2f} mm", f"Your thickness + 0.25. Here {_t:.2f} + 0.25."),
         ("Tool", "1/4\" end mill", f"Edit...: real diameter, pass {END_PASS} mm, {END_RPM} rpm, feed {END_FEED}, plunge {END_PLUNGE} mm/min."),
         ("Clear Pocket", "Offset, Climb", "Rounds that follow the hole's edge."),
         ("Pocket Allowance", "0", "Or the value that gave you a good dowel fit in Step 14's pin test."),
         ("Ramp Plunge Moves", "ticked, 5 mm", "The bit slopes in instead of drilling straight down."),
         ("Name", "Square pins BOTTOM", "Zeroing on the offcut instead? Square pins TOP."),
         ("Calculate", "", "Blue circles appear inside the 4 holes. A depth warning is normal: the cut is 0.25 mm deeper than the offcut. OK.")])

def ill_sq_outline():
    return form("ill_sq_outline", "Toolpath 2 of 2: the outline of the L", "2D Profile Toolpath",
        [("Start Depth", "0", "The top of the offcut."),
         ("Cut Depth", f"{_t + 0.25:.2f} mm", "The same as the pin holes."),
         ("Tool", "1/4\" end mill", "The same bit. A 1/2\" bit does not fit in the round corner pocket."),
         ("Machine Vectors", "Outside / Right", "The bit runs beside the line, so the L keeps its exact size."),
         ("Direction", "Climb", "Cleaner edge in MDF."),
         ("Allowance offset", "0", "Anything else moves the two inside edges off the datum."),
         ("Ramps, Leads, Last Pass", "not ticked", "Not needed here."),
         ("Add tabs to toolpath", "ticked", "Length 10 mm, Thickness 3 mm. You place them on the next page."),
         ("Name", "Square outline BOTTOM", "Zeroing on the offcut instead? Square outline TOP.")])

def ill_sq_tabs():
    S = 1.25; J = M.SQ_JOB * 25.4; ox, oy = 60, 66
    X = lambda x: ox + x * S; Y = lambda y: oy + (J - y) * S; r = M.BIT_D / 2 * 25.4; k = 25.4; o = M.SQ_OFF
    b = [T(30, 40, "Where the tabs and the screws go (seen from above)", 21, weight="bold"), R(X(0), Y(J), J * S, J * S, "#f6e7c8", "#333", 2)]
    pts = " ".join(f"{X((x + o) * k):.1f},{Y((y + o) * k):.1f}" for x, y in M.square_poly())
    b.append(f'<polygon points="{pts}" fill="none" stroke="#8fc0ea" stroke-width="{4 * r * S:.1f}" stroke-linejoin="round"/>')
    b.append(f'<polygon points="{pts}" fill="#2e8b57" stroke="#14532d" stroke-width="1.5"/>')
    rc = M.SQUARE_NOTCH / 2 * k * S; cx, cy = X((M.DATUM_X + o) * k), Y((M.DATUM_Y + o) * k)
    b.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rc:.1f}" fill="#8fc0ea" stroke="#14532d" stroke-width="1"/>')
    for x, y in M.DATUM_PINS: b.append(f'<circle cx="{X((x + o) * k):.1f}" cy="{Y((y + o) * k):.1f}" r="{M.PIN_D / 2 * k * S:.1f}" fill="#fff" stroke="#222" stroke-width="1.5"/>')
    e = (M.SQUARE_IN + o) * k
    for v in (95, 265):
        b.append(R(X(e) - 2 * r * S - 2, Y(v) - 7, 2 * r * S + 4, 14, "#c0392b", "#7b1f14", 1)); b.append(R(X(v) - 7, Y(e) - 2, 14, 2 * r * S + 4, "#c0392b", "#7b1f14", 1))
    for x, y in ((7, 7), (J - 7, 7), (7, J - 7), (230, 230)):
        b.append(f'<circle cx="{X(x)}" cy="{Y(y)}" r="6" fill="#555" stroke="#111"/>'); b.append(L(X(x) - 4, Y(y), X(x) + 4, Y(y), "#fff", 1.5, "0")); b.append(L(X(x), Y(y) - 4, X(x), Y(y) + 4, "#fff", 1.5, "0"))
    b.append(T(X(200), Y(150), "waste", 17, "middle", fill="#777"))
    b.append(arrow(X(110), Y(105), cx + 12, cy - 12, "#1f4e99")); b.append(T(X(114), Y(108), "the bit goes into this pocket", 14, weight="bold", fill="#1f4e99"))
    lx = X(J) + 40
    def leg(y, sw, t1, t2):
        b.append(sw(y)); b.append(T(lx + 34, y + 1, t1, 15, weight="bold")); b.append(T(lx + 34, y + 20, t2, 14, fill="#444"))
    leg(110, lambda y: R(lx, y - 12, 22, 22, "#c0392b", "#7b1f14", 1), "4 tabs", "two on the left edge, two on the front edge")
    leg(170, lambda y: R(lx, y - 12, 22, 22, "#8fc0ea", "#5b9bd0", 1), "path of the bit, 6.35 mm wide", "all around the outside of the green L")
    leg(230, lambda y: f'<circle cx="{lx + 11}" cy="{y}" r="9" fill="#555" stroke="#111"/>', "4 screws", "three in the corners, one in the waste")
    leg(290, lambda y: R(lx, y - 12, 22, 22, "#2e8b57", "#14532d", 1), "the datum square", "NO tabs on its two inside edges:")
    b.append(T(lx + 34, 329, "your workpiece sits against them", 14, fill="#444"))
    return svg("ill_sq_tabs", 900, int(Y(0) + 20), "".join(b))

def ill_sq_check():
    p, q = [[t for t in tps_rest() if t["name"] == n][0] for n in ("Square pins", "Square outline")]
    f = lambda t: f"X {t['x'][0]:.1f} to {t['x'][1]:.1f}\nY {t['y'][0]:.1f} to {t['y'][1]:.1f}"
    c = f"{_t + 0.25:.2f}"
    return table("ill_sq_check", "The two files, and what gSender must show", [("File", 20), ("Cutting range", 290), ("Lowest Z", 510), ("Highest Z", 640), ("Where Z0 is", 800)],
        [("Square pins BOTTOM", f(p), "-0.25", f"about {_t + 10:.1f}", "spoilboard"), ("Square outline BOTTOM", f(q), "-0.25", f"about {_t + 10:.1f}", "spoilboard"),
         ("or  Square pins TOP", f(p), f"-{c}", "about 10", "offcut's top"), ("or  Square outline TOP", f(q), f"-{c}", "about 10", "offcut's top")],
        [f"Z values are for a {_t:.2f} mm offcut. Moves to the start position X0 Y0 come on top of the cutting range."])

def ill_sq_zero(bottom):
    gx, gy, S = 60, (260 if bottom else 330), 5.0; h = _t * S; col = "#2e7d1e" if bottom else "#1f4e99"
    b = [T(30, 40, "BOTTOM: Z zero on the spoilboard" if bottom else "TOP: Z zero on the offcut", 21, weight="bold")]
    b.append(R(gx, gy, 780, 60, BASEC, "#5a4029", 2)); b.append(T(gx + 14, gy + 37, "spoilboard (top strips)", 15, fill="#3d2a17"))
    ox = gx + 330; b.append(R(ox, gy - h, 300, h, "#f6e7c8", "#333", 2)); b.append(T(ox + 150, gy - h / 2 + 5, f"offcut, {_t:.2f} mm (measure yours)", 15, "middle", "bold"))
    zy = gy if bottom else gy - h
    b.append(L(gx, zy, gx + 780, zy, col, 3)); b.append(T(gx + 770, zy - 9, "Z0", 19, "end", "bold", col))
    cx = gx + 120 if bottom else ox + 90
    b.append(R(cx - 60, zy - 24, 120, 24, "#b9c0c7", "#333", 2)); b.append(T(cx, zy - 7, "touch plate", 14, "middle", "bold"))
    b.append(R(cx - 13, zy - 122, 26, 94, "#9aa0a6", "#222", 1.5)); b.append(R(cx - 32, zy - 158, 64, 38, "#5d646b", "#222", 2))
    b.append(arrow(cx + 52, zy - 112, cx + 52, zy - 42, col, 4)); b.append(T(cx + 64, zy - 78, "probe Z only", 14, weight="bold", fill=col))
    kx = ox + 238; b.append(R(kx - 13, gy - h - 60, 26, h + 62, "#c0392b", "#7b1f14", 1.5, 'fill-opacity="0.35"'))
    b.append(arrow(kx + 60, gy + 84, kx + 6, gy + 5, "#c0392b")); b.append(T(kx - 20, gy + 104, "cuts 0.25 mm into the board", 14, weight="bold", fill="#c0392b"))
    b.append(f'<circle cx="{ox}" cy="{gy}" r="7" fill="#c0392b" stroke="#fff" stroke-width="2"/>'); b.append(arrow(ox - 50, gy + 84, ox - 5, gy + 9, "#c0392b"))
    b.append(T(ox - 30, gy + 104, "X0 Y0 = the offcut's front-left corner", 14, "end", "bold", "#c0392b"))
    n = (f"In the file: lowest Z -0.25, highest about {_t + 10:.1f}." if bottom else f"In the file: lowest Z -{_t + 0.25:.2f}, highest about 10.")
    b.append(T(30, gy + 140, n, 16, weight="bold", fill=col))
    return svg("ill_sq_zero_" + ("bottom" if bottom else "top"), 900, int(gy + 158), "".join(b))

def ill_holddown():
    S = 78; base_y = 330
    Y = lambda z: base_y - z * S
    b = [T(30, 40, "Three ways to hold work down (side cut-aways)", 21, weight="bold")]
    def slab(ox, wid, gap_at=None):
        b.append(R(ox, Y(M.THK), wid, M.THK * S, BASEC, "#5a4029", 2))
        if gap_at is None: b.append(R(ox, Y(2 * M.THK), wid, M.THK * S, MDF2, "#7a5a3a", 2))
        else:
            g = M.SLOT_W * S
            b.append(R(gap_at - M.TRACK_W * S / 2, Y(M.THK), M.TRACK_W * S, M.TRACK_H * S, AL, "#333", 1.5)); b.append(R(gap_at - g / 2 + 4, Y(M.THK) + 5, g - 8, M.TRACK_H * S - 10, "#fff", "#333", 1))
            b.append(R(ox, Y(2 * M.THK), gap_at - g / 2 - ox, M.THK * S, MDF2, "#7a5a3a", 2)); b.append(R(gap_at + g / 2, Y(2 * M.THK), ox + wid - gap_at - g / 2, M.THK * S, MDF2, "#7a5a3a", 2))
    work = lambda x, wid, h=0.75: b.append(R(x, Y(2 * M.THK + h), wid, h * S, "#f6e7c8", "#333", 2)) or b.append(T(x + wid / 2, Y(2 * M.THK + h / 2) + 5, "work", 14, "middle", "bold"))
    # A: T-track clamp
    ox = 30; gx = ox + 150; slab(ox, 290, gx); work(ox + 4, 96)
    b.append(R(gx - 3.5, Y(2 * M.THK + 1.55), 7, (M.THK + 1.55 + 0.25) * S, "#777", "#111", 1)); b.append(R(gx - 16, Y(M.THK) + 14, 32, 9, "#555", "#111", 1))
    b.append('<polygon points="' + f"{ox+40},{Y(2*M.THK+0.75)-2} {gx+70},{Y(2*M.THK+0.95)} {gx+70},{Y(2*M.THK+1.12)} {ox+40},{Y(2*M.THK+0.92)-2}" + '" fill="#3b3f45" stroke="#111"/>')
    b.append(R(gx + 52, Y(2 * M.THK + 0.95), 18, 0.95 * S, "#8b6b45", "#333", 1)); b.append(R(gx - 26, Y(2 * M.THK + 1.85), 52, 22, "#c0392b", "#600", 1.5, 'rx="6"'))
    b.append(T(ox + 145, base_y + 28, "A  T-track clamp", 17, "middle", "bold")); b.append(T(ox + 145, base_y + 48, "T-bolt slides in the track from the front;", 13, "middle", fill="#444")); b.append(T(ox + 145, base_y + 66, "stud comes up through the slot gap", 13, "middle", fill="#444"))
    # B: dog as a fence
    ox = 350; slab(ox, 270); dx = ox + 70; dd = M.DOG_D * S
    b.append(R(dx - dd / 2, Y(2 * M.THK), dd, M.THK * S, "#fff", "#7a5a3a", 1)); b.append(R(dx - dd / 2 + 1, Y(2 * M.THK + 0.45), dd - 2, (M.THK + 0.45) * S, BRASS_, "#6b5200", 1.5)); work(dx + dd / 2, 150)
    b.append(arrow(ox + 262, Y(2 * M.THK + 0.38), dx + dd / 2 + 154, Y(2 * M.THK + 0.38), "#1f4e99", 3))
    b.append(T(ox + 135, base_y + 28, "B  Bench dog as a stop", 17, "middle", "bold")); b.append(T(ox + 135, base_y + 48, "dog stands on the base; push the work", 13, "middle", fill="#444")); b.append(T(ox + 135, base_y + 66, "against it. Keep dogs lower than the work", 13, "middle", fill="#444"))
    # C: stud into strip insert
    ox = 650; slab(ox, 290); cx = ox + 180; hd = M.INSERT_D * S
    b.append(R(cx - hd / 2, Y(2 * M.THK), hd, M.THK * S, "#fff", "#7a5a3a", 1)); b.append(R(cx - hd / 2 - 2, Y(M.THK + 0.512), hd + 4, 0.512 * S, "#c9a227", "#6b5200", 1.5))
    b.append(R(cx - M.HOLD_RELIEF_D * S / 2, Y(M.THK), M.HOLD_RELIEF_D * S, M.HOLD_RELIEF_DEPTH * S, "#fff", "#5a4029", 1)); work(ox + 4, 110)
    b.append(R(cx - 9, Y(2 * M.THK + 1.5), 18, (1.5 + 0.9) * S, "#777", "#111", 1))
    b.append('<polygon points="' + f"{ox+40},{Y(2*M.THK+0.75)-2} {cx+70},{Y(2*M.THK+0.95)} {cx+70},{Y(2*M.THK+1.12)} {ox+40},{Y(2*M.THK+0.92)-2}" + '" fill="#3b3f45" stroke="#111"/>')
    b.append(R(cx + 52, Y(2 * M.THK + 0.95), 18, 0.95 * S, "#8b6b45", "#333", 1)); b.append(R(cx - 26, Y(2 * M.THK + 1.8), 52, 22, "#2e6fb2", "#123", 1.5, 'rx="6"'))
    b.append(T(ox + 145, base_y + 28, "C  Stud in a clamp insert", 17, "middle", "bold")); b.append(T(ox + 145, base_y + 48, "1/4-20 stud threads into the gold insert", 13, "middle", fill="#444")); b.append(T(ox + 145, base_y + 66, "in the strip; step block at the back", 13, "middle", fill="#444"))
    return svg("ill_holddown", 960, base_y + 84, "".join(b))
BRASS_ = "#d9b23c"


def ill_macro():
    g54 = getattr(M, "G54_MACHINE_MM", None)
    a = (f"{g54[0]:.3f}", f"{g54[1]:.3f}") if g54 else ("xxx.xxx", "yyy.yyy")
    c = (f"{g54[0] - M.DATUM_X * 25.4:.3f}", f"{g54[1] - M.DATUM_Y * 25.4:.3f}") if g54 else ("xxx.xxx", "yyy.yyy")
    e = f"{g54[1] - M.DATUM_Y * 25.4 + M.REG_ROWS[0] * 25.4:.3f}" if g54 else "zzz.zzz"      # G56 = sheet origin
    mono = lambda x, y, s_, col="#e8e8e8", w="normal": f'<text x="{x}" y="{y}" font-family="DejaVu Sans Mono, monospace" font-size="16" font-weight="{w}" fill="{col}">{s_}</text>'
    b = [T(30, 40, "Reading the two zeros back, and the two macros", 21, weight="bold")]
    b.append(T(40, 82, "1  Type  $#  in the console. Look for these two lines:", 17, weight="bold"))
    b.append(R(40, 96, 400, 122, "#111", "#111", 1, 'rx="6"'))
    b.append(mono(56, 124, "$#", "#8a8a8a")); b.append(mono(56, 152, f"[G54:{a[0]},{a[1]},...]", "#7CFC00", "bold")); b.append(mono(56, 180, f"[G57:{c[0]},{c[1]},...]", "#6ec1ff", "bold")); b.append(mono(56, 206, "ok", "#8a8a8a"))
    b.append(T(460, 116, "first number = X, second = Y, in machine mm", 14, fill="#444"))
    b.append(T(460, 152, "G54 = the DATUM (your everyday X0 Y0)", 15, weight="bold", fill="#2e7d1e"))
    b.append(T(460, 180, f"G57 = the base corner ({M.DATUM_X*25.4:.1f} mm less in X and Y)", 15, weight="bold", fill="#1f4e99"))
    b.append(T(40, 262, "2  Make these two macros in gSender:", 17, weight="bold"))
    def card(x, title, col, lines, note):
        b.append(R(x, 278, 400, 44 + 28 * len(lines), "#fdfdfd", "#666", 1.5, 'rx="6"')); b.append(R(x, 278, 400, 34, col, col, 1, 'rx="6"')); b.append(T(x + 16, 301, title, 16, weight="bold", fill="#fff"))
        for k, (t, cc) in enumerate(lines): b.append(mono(x + 16, 342 + 28 * k, t, cc, "bold" if cc != "#111" else "normal"))
        for k, t in enumerate(note): b.append(T(x + 4, 346 + 28 * 5 + 18 * k, t, 13, fill="#555"))
    card(40, "Macro: Restore spoilboard zeros", "#2e6fb2",
         [("G21", "#111"), (f"G10 L2 P1 X{a[0]} Y{a[1]}", "#2e7d1e"), (f"G10 L2 P3 X{a[0]} Y{e}", "#7b3fa0"), (f"G10 L2 P4 X{c[0]} Y{c[1]}", "#1f4e99"), ("G54", "#111")],
         ["Description: Puts G54 (datum), G56 (sheet) and G57 (base", "corner) back. Bit does not move. Z is not changed.", "Home first."])
    card(460, "Macro: Go to DATUM", "#b9560e",
         [("G21", "#111"), ("G53 G0 Z-5", "#111"), (f"G53 G0 X{a[0]} Y{a[1]}", "#2e7d1e"), ("", "#111")],
         ["Description: Lifts Z, then moves the bit over the datum.", "Works whatever is zeroed. Changes no zero.", "Home first."])
    b.append(T(40, 552, ("These are the real numbers read from this machine." if g54 else "xxx / yyy = your own numbers.") + " No Z in either macro: Z is zeroed for every job.", 14, weight="bold", fill="#333"))
    return svg("ill_macro", 900, 570, "".join(b))

def ill_zprobe():
    b = [T(30, 40, "Zeroing Z for a base or strip job (work offset G57)", 21, weight="bold")]
    # left: what to select in gSender
    b.append(T(40, 84, "1  Select G57 first", 17, weight="bold"))
    b.append(R(40, 98, 250, 40, "#fff", "#333", 1.5, 'rx="6"')); b.append(T(52, 124, "Workspace:", 15, fill="#444")); b.append(R(140, 104, 138, 28, "#eaf2fb", "#2e6fb2", 2, 'rx="5"')); b.append(T(152, 124, "G57 (P4)", 16, weight="bold", fill="#1f4e99"))
    b.append(T(40, 160, "gSender goes back to G54 after every", 13, fill="#555")); b.append(T(40, 177, "job, so check this every time.", 13, fill="#555"))
    b.append(T(40, 222, "2  Probe Z only", 17, weight="bold"))
    def btn(x, t, ok):
        b.append(R(x, 236, 74, 40, "#e9f7ec" if ok else "#fbeaea", "#2e7d1e" if ok else "#c0392b", 2, 'rx="6"')); b.append(T(x + 37, 262, t, 17, "middle", "bold", "#2e7d1e" if ok else "#c0392b"))
        if not ok: b.append(L(x + 6, 242, x + 68, 270, "#c0392b", 3, "none")); b.append(L(x + 68, 242, x + 6, 270, "#c0392b", 3, "none"))
    btn(40, "Z", True); btn(126, "XYZ", False); btn(212, "XY", False)
    b.append(T(40, 298, "XYZ or XY probing would move the", 13, fill="#c0392b")); b.append(T(40, 315, "X/Y zero off the base corner.", 13, fill="#c0392b"))
    # right: side view
    gx = 400; gy = 300
    b.append(R(gx, gy, 480, 46, BASEC, "#5a4029", 2)); b.append(T(gx + 470, gy + 29, "base or strip surface", 14, "end", fill="#3d2a17"))
    b.append(R(gx + 150, gy - 26, 170, 26, "#b9c0c7", "#333", 2)); b.append(T(gx + 235, gy - 8, "touch plate", 14, "middle", "bold"))
    b.append(f'<path d="M{gx+320},{gy-13} C{gx+380},{gy-13} {gx+390},{gy-70} {gx+440},{gy-70}" fill="none" stroke="#c0392b" stroke-width="3"/>'); b.append(T(gx + 446, gy - 65, "lead", 13, fill="#c0392b"))
    cx = gx + 215
    b.append(R(cx - 14, gy - 230, 28, 110, "#9aa0a6", "#222", 1.5)); b.append(R(cx - 70, gy - 122, 140, 62, "#5d646b", "#222", 2)); b.append(T(cx, gy - 86, "surfacing bit", 14, "middle", "bold", "#fff"))
    b.append(R(cx - 70, gy - 60, 26, 30, "#f1c40f", "#111", 1.5)); b.append(R(cx + 44, gy - 60, 26, 22, "#f1c40f", "#111", 1.5))
    b.append(arrow(cx - 110, gy - 150, cx - 60, gy - 62, "#333", 2)); b.append(T(cx - 200, gy - 196, "turn the bit by hand so", 13)); b.append(T(cx - 200, gy - 179, "a cutting insert is lowest,", 13)); b.append(T(cx - 200, gy - 162, "over the plate", 13))
    b.append(arrow(cx + 110, gy - 190, cx + 110, gy - 130, "#1f4e99", 4)); b.append(T(cx + 122, gy - 160, "probes down", 14, fill="#1f4e99")); b.append(T(cx + 122, gy - 143, "until it touches", 14, fill="#1f4e99"))
    b.append(T(gx, gy + 72, "Put the plate on the HIGHEST spot of the surface.", 14, fill="#333")); b.append(T(gx, gy + 91, "gSender takes the plate thickness off for you.", 14, fill="#333"))
    return svg("ill_zprobe", 900, gy + 108, "".join(b))

def ill_workspaces():
    S = 64; ox, oy = 170, 62; W_, H_ = 10.4, 5.0
    X = lambda x: ox + x * S; Y = lambda y: oy + (H_ - y) * S
    b = [T(30, 40, "Four saved zero points on the same bed (front-left corner, from above)", 19, weight="bold")]
    b.append(f'<rect x="{X(0)}" y="{Y(H_)}" width="{W_*S}" height="{H_*S}" fill="{BASEC}" fill-opacity="0.5" stroke="none"/>')
    b.append(f'<path d="M{X(0)},{Y(H_)} L{X(0)},{Y(0)} L{X(W_)},{Y(0)}" fill="none" stroke="#5a4029" stroke-width="5"/>')
    b.append(T(X(0) - 14, Y(H_ - 0.5), "LEFT edge", 16, "end", "bold", "#5a4029")); b.append(T(X(W_ - 0.1), Y(0) + 30, "FRONT edge of the base", 16, "end", "bold", "#5a4029"))
    def origin(x, y, col, name, l1, l2, tx, ty, anchor="start", ax=1.1):
        b.append(arrow(X(x), Y(y), X(x + ax), Y(y), col, 3.5)); b.append(arrow(X(x), Y(y), X(x), Y(y + ax), col, 3.5))
        b.append(T(X(x + ax) + 4, Y(y) + 5, "X", 13, weight="bold", fill=col)); b.append(T(X(x) - 4, Y(y + ax) - 6, "Y", 13, "middle", "bold", col))
        b.append(f'<circle cx="{X(x)}" cy="{Y(y)}" r="9" fill="{col}" stroke="#fff" stroke-width="2"/>')
        b.append(T(tx, ty, name, 19, anchor, "bold", col)); b.append(T(tx, ty + 20, l1, 14, anchor, fill=col)); b.append(T(tx, ty + 38, l2, 14, anchor, fill=col))
    dx, dy = M.DATUM_X, M.DATUM_Y
    origin(0, 0, "#1f4e99", "G57", "the base's corner", "build + surfacing jobs", X(0) - 16, Y(0) + 4, "end")
    origin(dx, dy, "#c0392b", "G54", f"the DATUM, {dx*25.4:g} mm in", "everyday work", X(dx + 1.5), Y(dy + 1.45))
    origin(dx, M.REG_ROWS[0], "#7b3fa0", "G56", "the sheet origin", "full 4x8 sheets (Step 19)", X(dx + 2.6), Y(M.REG_ROWS[0]) - 22, ax=0.6)
    b.append(L(X(dx + 0.9), Y(M.REG_ROWS[0]) + 2, X(dx + 2.5), Y(M.REG_ROWS[0]) - 22, "#7b3fa0", 1.5, "none"))
    b.append(R(X(6.3), Y(4.7), 3.6 * S, 2.2 * S, "#f6e7c8", "#333", 2)); b.append(T(X(8.6), Y(3.9), "an offcut", 14, "middle", fill="#555"))
    origin(6.3, 2.5, "#2e7d1e", "G55", "wherever you zero it", "one-off jobs", X(6.3), Y(2.5) + 34, ax=0.9)
    return svg("ill_workspaces", 900, int(Y(0) + 62), "".join(b))

# ---------------------------------------------------------------- steps
# ---------------------------------------------------------------- G-code chapter
END_FEED, END_PLUNGE, END_PASS, END_RPM = 2500, 750, 6, 18000

def dxf_ents(fn):
    """[(layer, x0, x1, y0, y1)] in mm for every shape in dxf/mm/<fn>"""
    t = [l.strip() for l in open(os.path.join(HERE, "dxf", "mm", fn)).read().split("\n")]
    out = []; cur = None
    for c, v in zip(t[::2], t[1::2]):
        if c == "0":
            if v == "VERTEX" and out: cur = out[-1]; continue
            cur = {"t": v, "l": "", "x": [], "y": [], "r": 0}
            if v in ("LINE", "CIRCLE", "POLYLINE"): out.append(cur)
        elif cur is None: continue
        elif c == "8" and not cur["l"]: cur["l"] = v
        elif c in ("10", "11"): cur["x"].append(float(v))
        elif c in ("20", "21"): cur["y"].append(float(v))
        elif c == "40" and cur["t"] == "CIRCLE": cur["r"] = float(v)
    res = []
    for e in out:
        xs, ys = e["x"], e["y"]
        if e["t"] == "POLYLINE" and len(xs) > 4 and (xs[0], ys[0]) == (0.0, 0.0): xs, ys = xs[1:], ys[1:]     # dummy point of the POLYLINE header
        res.append((e["l"], min(xs) - e["r"], max(xs) + e["r"], min(ys) - e["r"], max(ys) + e["r"]))
    return res

def tp(fn, name, pat, kind, start, cut, first=False, show=None):
    """one toolpath: how many vectors, how deep, and where the bit centre must stay (checked against the DXF)"""
    import re
    e = [x for x in dxf_ents(fn) if re.search(pat, x[0]) and not x[0].startswith("REF")]
    assert e, (fn, pat)
    if first: e = [min(e, key=lambda x: x[1])]
    o = {"Pocket": -1, "Profile, On": 0, "Profile, Outside": 1}[kind] * M.BIT_D / 2 * 25.4
    return dict(name=name, layer=show or pat, n=len(e), kind=kind, start=start, cut=cut, z=-(start + cut),
                x=(min(v[1] for v in e) - o, max(v[2] for v in e) + o), y=(min(v[3] for v in e) - o, max(v[4] for v in e) + o))

F_BASE, F_TOP, F_NEST, F_SQ, F_GRID = "01_BASE_dados_inserts_relief_mm.dxf", "02_TOP_strips_rail_holes_grid_mm.dxf", "04_STRIP_NEST_blank_mm.dxf", "03_DATUM_SQUARE_mm.dxf", "02b_GRID_only_mm.dxf"
_t = M.THK * 25.4; _thr = (M.THK + M.THRU_OVER) * 25.4; _cb = M.CBORE_DEPTH * 25.4
def tps_base():
    return [tp(F_BASE, "Dado test", "^DADO_POCKET", "Pocket", 0, M.TRACK_H * 25.4, first=True, show="DADO_POCKET (1 groove)"),
            tp(F_BASE, "Dados", "^DADO_POCKET", "Pocket", 0, M.TRACK_H * 25.4, show="DADO_POCKET"),
            tp(F_BASE, "Insert recesses", "^INSERT_RECESS", "Pocket", 0, M.INSERT_FLANGE_DEPTH * 25.4, show="INSERT_RECESS"),
            tp(F_BASE, "Insert holes", "^INSERT_HOLE", "Pocket", 0, M.INSERT_DEPTH * 25.4, show="INSERT_HOLE"),
            tp(F_BASE, "Relief holes", "^CLAMP_STUD_RELIEF", "Pocket", 0, M.HOLD_RELIEF_DEPTH * 25.4, show="CLAMP_STUD_RELIEF")]
def tps_top():
    return [tp(F_TOP, "0 Pin test", "^S1_PIN_THRU", "Pocket", 0, _thr, first=True, show="S1_PIN_THRU (1 hole)"),
            tp(F_TOP, "1 Counterbores", "_CBORE", "Pocket", 0, _cb, show="all ..._CBORE"),
            tp(F_TOP, "2 Screw holes", "_THRU_HOLE$", "Pocket", _cb, _thr - _cb, show="all ..._THRU_HOLE"),
            tp(F_TOP, "3 Pin holes", "_PIN_THRU$", "Pocket", 0, _thr, show="all ..._PIN_THRU"),
            tp(F_TOP, "4 Dog holes", "_DOG_THRU$", "Pocket", 0, _thr, show="all ..._DOG_THRU"),
            tp(F_TOP, "5 Clamp holes", "_CLAMP_INSERT_THRU$", "Pocket", 0, _thr, show="all ..._CLAMP_INSERT_THRU")]
def tps_rest():
    return [tp(F_NEST, "Strips", "^STRIP_PROFILE", "Profile, Outside", 0, _t + 0.2, show="STRIP_PROFILE_OUTSIDE"),
            tp(F_SQ, "Square pins", "^SQUARE_PIN", "Pocket", 0, _t + 0.25, show="SQUARE_PIN_HOLES"),
            tp(F_SQ, "Square outline", "^SQUARE_PROFILE", "Profile, Outside", 0, _t + 0.25, show="SQUARE_PROFILE_OUTSIDE"),
            tp(F_GRID, "Grid minor", "^GRID_MINOR", "Profile, On", 0, M.GRID_DEPTH[0], show=M.GRID_MINOR_L),
            tp(F_GRID, "Grid major", "^GRID_MAJOR", "Profile, On", 0, M.GRID_DEPTH[1], show=M.GRID_MAJOR_L)]

def table(name, title, cols, rows, notes=(), fs=15, W=1000, bold=(0,)):
    """cols: [(heading, x)]"""
    b = [T(20, 34, title, 21, weight="bold"), R(12, 50, W - 24, 32, "#dfe6f0", "none", 0)]
    for h, x in cols: b.append(T(x, 72, h, fs - 1, weight="bold", fill="#1f3a66"))
    y = 82
    for i, r in enumerate(rows):
        cells = [str(c).split("\n") for c in r]; h = 14 + 20 * max(map(len, cells))
        b.append(R(12, y, W - 24, h, "#f6f8fb" if i % 2 else "#fff", "#d5dbe5", 1))
        for j, (c, (_, x)) in enumerate(zip(cells, cols)):
            for k, l in enumerate(c): b.append(T(x, y + 22 + 20 * k, l, fs, weight="bold" if j in bold else "normal"))
        y += h
    y += 10
    for n in notes: y += 20; b.append(T(20, y, n, 14, fill="#555"))
    return svg(name, W, int(y + 14), "".join(b))

def tp_table(name, title, rows, notes):
    g = lambda v: f"{v:.2f}".rstrip("0").rstrip(".")
    return table(name, title, [("Name it", 20), ("Select this layer", 165), ("Shapes", 420), ("Toolpath", 485), ("Start", 625), ("Cut", 680), ("Lowest Z", 740), ("X from / to", 822), ("Y", 0)][:8],
                 [(r["name"], r["layer"], r["n"], r["kind"], g(r["start"]), g(r["cut"]), g(r["z"]), f'X {r["x"][0]:.1f} / {r["x"][1]:.1f}\nY {r["y"][0]:.1f} / {r["y"][1]:.1f}') for r in rows], notes, fs=14)

RANGE_NOTE = f"X and Y = how far the bit's centre travels while cutting (6.35 mm bit). Moves to the start position X{MM(M.DATUM_X,0)} Y{MM(M.DATUM_Y,0)} Z10 come on top."

def form(name, title, head, rows, W=1000):
    """a VCarve form redrawn: field + value on the left, what it means on the right. rows: [(label, value, why)]"""
    b = [T(20, 34, title, 21, weight="bold")]
    y = 92; ys = []
    lines = [M.wrap(w, W - 530, 14.5) for _, _, w in rows]
    hs = [max(34, 19 * len(l) + 12) for l in lines]
    b.append(R(20, 50, 440, sum(hs) + 54, "#f3f4f6", "#8a93a0", 2, 'rx="6"')); b.append(R(20, 50, 440, 30, "#33415c", "none", 0, 'rx="6"'))
    b.append(T(32, 71, head, 15, weight="bold", fill="#fff"))
    for i, ((lab, val, _), l, h) in enumerate(zip(rows, lines, hs)):
        b.append(T(32, y + 18, lab, 14.5))
        if val: b.append(R(232, y, 180, 26, "#fff", "#8a93a0", 1.2)); b.append(T(240, y + 18, val, 14.5 if len(val) < 18 else 12, weight="bold", fill="#1f4e99"))
        b.append(f'<circle cx="438" cy="{y+13}" r="11" fill="#c0392b"/>' + T(438, y + 18, str(i + 1), 13, "middle", "bold", "#fff"))
        b.append(f'<circle cx="488" cy="{y+13}" r="11" fill="#c0392b"/>' + T(488, y + 18, str(i + 1), 13, "middle", "bold", "#fff"))
        for k, t in enumerate(l): b.append(T(508, y + 18 + 19 * k, t, 14.5))
        y += h
    b.append(T(20, y + 34, "Redrawn from VCarve Pro 12.5: the fields are the same, their exact place on your screen may differ.", 13, fill="#666"))
    return svg(name, W, int(y + 48), "".join(b))

def ill_gc_flow():
    b = [T(20, 34, "From drawing to cut", 22, weight="bold")]
    st = [("1  DXF file", "dxf/mm/...", "the shapes,", "no depths", "#e8eef7"), ("2  VCarve job", "size, zero, bit", "File > Open", "the DXF", "#e8eef7"),
          ("3  Toolpaths", "one per layer", "depth + bit,", "Calculate", "#e8eef7"), ("4  G-code file", "Save Toolpath", "Grbl (mm)", "(*.gcode)", "#dff0e3"), ("5  gSender", "load, check", "pick G57, zero Z,", "Start", "#f7e6d2")]
    for i, (t, a, c, d, col) in enumerate(st):
        x = 20 + i * 196; b.append(R(x, 60, 170, 112, col, "#445", 2, 'rx="10"')); b.append(T(x + 85, 86, t, 16, "middle", "bold"))
        for k, l in enumerate((a, c, d)): b.append(T(x + 85, 110 + 20 * k, l, 14, "middle", fill="#333"))
        if i: b.append(arrow(x - 24, 116, x - 3, 116, "#333"))
    b.append(L(118, 214, 690, 214, "#c0392b", 2, "0")); b.append(arrow(690, 214, 690, 178, "#c0392b")); b.append(L(118, 214, 118, 176, "#c0392b", 2, "0"))
    b.append(T(118, 238, "changed anything in 1, 2 or 3? Calculate again AND save again: the old file does not update itself", 14.5, "start", "bold", "#c0392b"))
    return svg("ill_gc_flow", 1000, 256, "".join(b))

def ill_gc_files():
    return table("ill_gc_files", "Every G-code file in this build", [("G-code file", 20), ("Where it comes from", 300), ("Bit", 565), ("Step", 745), ("Zero to use", 825)],
        [("surface_BASE_once_...", "ready-made, in gcode/", "surfacing bit", "8 (3)", "G57, Z only"),
         ("Dado test, Dados, Insert\nrecesses, Insert holes, Relief", "you, in VCarve, from\n01_BASE_..._mm.dxf", "1/4\" end mill", "9", "G57, Z only"),
         ("04_strips_mm", "you, from\n04_STRIP_NEST_..._mm.dxf", "1/4\" compression", "12M", "G55, X Y and Z\non the blank"),
         ("0 Pin test, 1 Counterbores\n... 5 Clamp holes", "you, from\n02_TOP_..._mm.dxf", "1/4\" end mill", "14", "G57, Z only"),
         ("surface_TOP_strips_rail_...", "ready-made, in gcode/", "surfacing bit", "17", "G57, Z only"),
         ("engrave_GRID_60deg_vbit", "ready-made, in gcode/", "60 degree V-bit", "17 (2)", "G57, Z only"),
         ("Square pins, Square outline", "you, from\n03_DATUM_SQUARE_mm.dxf", "1/4\" end mill", "18", "G55. X Y: offcut. Z:\nspoilboard or offcut")],
        ["\"Z only\" = never press Zero X, Zero Y or Zero All. G57 already holds the base corner (Step 7 (2))."])

def ill_gc_tool():
    return form("ill_gc_tool", "The bit: Select... or Edit... in any toolpath form", "Tool settings: 1/4\" end mill",
        [("Diameter", "6.35 mm", "The REAL diameter, measured with calipers. A 6.22 mm bit entered as 6.35 makes every hole and groove 0.13 mm too small."),
         ("Pass Depth", f"{END_PASS} mm", "How much it takes per level. VCarve splits a 20.45 mm hole into 4 levels by itself."),
         ("Stepover", "2.5 mm (40 %)", "Distance between neighbouring rounds when it clears a pocket."),
         ("Spindle Speed", f"{END_RPM} rpm", "Written into the file as S18000."),
         ("Feed Rate", f"{END_FEED} mm/min", "Sideways speed. Check the UNITS box next to it: mm/min, not mm/sec or inches/min."),
         ("Plunge Rate", f"{END_PLUNGE} mm/min", "Speed straight down."),
         ("Tool Number", "1", "Any number. Same bit = same number in every toolpath.")])

def ill_gc_pocket():
    return form("ill_gc_pocket", "Pocket Toolpath: clears everything inside a shape (grooves and all holes)", "Pocket Toolpath: example Insert holes",
        [("Start Depth", "0", "Where the cut begins. 0 = the surface. Only the screw holes differ: they begin at the bottom of the counterbore."),
         ("Cut Depth", f"{MM(M.INSERT_DEPTH)}", "How far below the START depth, not below the surface. Copy it from the table in the step."),
         ("Tool", "1/4\" end mill", "Select... picks the bit, Edit... shows its speeds."),
         ("Clear Pocket", "Offset", "Rounds that follow the shape. Direction: Climb."),
         ("Pocket Allowance", "0", "Leave at 0. A minus value makes the hole bigger: -0.05 adds 0.1 mm to its diameter."),
         ("Ramp Plunge Moves", "ticked, 5 mm", "The bit slopes down instead of drilling straight in: less heat."),
         ("Name", "Insert holes", "Use the name from the table: it becomes the file name."),
         ("Calculate", "", "Draws the blue path. No Calculate = no toolpath.")])

def ill_gc_profile():
    return form("ill_gc_profile", "Profile Toolpath: follows a line (strips, datum square, grid)", "Profile Toolpath: example Strips",
        [("Start Depth", "0", "The surface."),
         ("Cut Depth", MM(M.THK + 0.2 / 25.4), "Right through plus 0.2 mm. Grid: 0.5 or 1."),
         ("Tool", "1/4\" compression", "Grid: the 60 degree V-bit."),
         ("Machine Vectors", "Outside / Right", "Outside = the bit runs beside the line, the part keeps its size. On = the bit runs along the line itself: use it for the grid."),
         ("Direction", "Climb", "Cleaner edge in MDF on most bits."),
         ("Add tabs", "10 x 3 mm", "Little bridges that hold the part. Strips and square: yes. Grid: no."),
         ("Name", "Strips", "Then Calculate.")])

def ill_gc_save():
    return form("ill_gc_save", "Save Toolpath: this makes the G-code file", "Save Toolpaths",
        [("Toolpath list", "tick ONE", "Untick all the others in the list. Only the ticked one goes into the file."),
         ("Visible toolpaths to one file", "", "Leave it unticked. Separate files let you test, stop and repeat one kind of hole."),
         ("Machine", "your AltMill", "If the list below looks empty, pick another machine or the generic one here."),
         ("Post Processor", "Grbl (mm) (*.gcode)", "Writes mm for gSender. Not Grbl (inch) and not the .tap one."),
         ("Save Toolpath(s)...", "", "Save to the project's gcode folder. Keep the name VCarve proposes: it is the toolpath's name.")])

def ill_gc_read():
    x, y0, z = MM(M.DATUM_X, 0), MM(M.DATUM_Y, 0), 10
    r = [t for t in tps_base() if t["name"] == "Insert recesses"][0]
    rows = [("G17 G21 G90", "G21 = millimetres (G20 would be inches: wrong post). G90 = positions, not steps"),
            (f"G0Z{z}.000", "lift to 10 mm above your Z zero"),
            (f"G0X{x}.000Y{y0}.000", "go to the start position. X0 Y0 here? Home/Start Position was not set (Step 9 (2))"),
            (f"S{END_RPM}M3", "spindle on at 18000 rpm"),
            ("G0Z5.080", "Safe Z: the height for travelling between cuts (yours may differ)"),
            (f"G1Z-{r['cut']:.3f}F{END_PLUNGE}.0", "cut down at the plunge rate. The lowest Z in the file must match the table"),
            (f"G1X...Y...F{END_FEED}.0", "cut sideways at the feed rate. 7000 or more? That is the tool database's own speed"),
            ("...", ""),
            ("M5", "spindle off"), ("M2", "end of the file. Not there? The file was cut short: save it again")]
    b = [T(20, 34, "What is inside a VCarve file (open it in Notepad)", 21, weight="bold"), R(20, 50, 270, 34 * len(rows) + 14, "#15181d", "#000", 1, 'rx="6"')]
    for i, (c, t) in enumerate(rows):
        y = 78 + 34 * i
        b.append(T(34, y, c, 16, weight="bold", fill="#8ef08e"))
        if t: b.append(L(292, y - 5, 312, y - 5, "#999", 1.5, "0")); b.append(T(320, y, t, 14.5))
    yb = 78 + 34 * len(rows) + 14
    b.append(T(20, yb, "No G54 / G57 anywhere: VCarve never writes which zero to use. YOU choose it in gSender, every time.", 16, weight="bold", fill="#c0392b"))
    return svg("ill_gc_read", 1000, int(yb + 16), "".join(b))

def ill_gc_check():
    lim = lambda a, c: f"{a:.1f} to {c:.1f}"
    return table("ill_gc_check", "Before Start: compare gSender's file info with these limits",
        [("What to look at", 20), ("Must be", 330), ("If not", 620)],
        [("Units", "mm", "saved with the inch post: save it again"),
         ("Lowest Z", "the \"Lowest Z\" in the step's table", "wrong start or cut depth"),
         ("X smallest / largest (G57 files)", lim(M.REACH_X0 * 25.4, M.REACH_X1 * 25.4), "outside = Alarm 2: check the drawing and\nHome/Start Position"),
         ("Y smallest / largest (G57 files)", lim(M.REACH_Y0 * 25.4, M.REACH_Y1 * 25.4), "the same"),
         ("Feed", f"{END_FEED} mm/min (end mill)", "Edit... the tool, Calculate, save again"),
         ("Picture", "only the shapes of this toolpath", "more than one toolpath was ticked")],
        ["X and Y limits: how far this machine's spindle reaches, measured from the base corner (G57)."])

def ill_gc_fix():
    return table("ill_gc_fix", "When it goes wrong", [("What you see", 20), ("Why", 350), ("What to do", 660)],
        [("Alarm 2 as soon as it starts", "wrong zero, or Z never zeroed\nin G57", "type G57 (12M, 18: G55), zero Z,\nstart again"),
         ("Alarm 2 on the first move", "Home/Start Position is X0 Y0", f"set X{MM(M.DATUM_X,0)} Y{MM(M.DATUM_Y,0)}, save again"),
         ("Everything is 50 mm off", "the file ran in G54", "G57, then run it again on scrap\nor in the air"),
         ("The job is tiny (1/25 size)", "inch file read as mm", "use dxf/mm and Grbl (mm)"),
         ("A change does not show", "the old file is still loaded", "Calculate, Save, then load the\nfile again in gSender"),
         ("A ring is cut, a plug is left", "two circles, one inside the\nother, were selected together", "one layer at a time per toolpath"),
         ("Post asks about tool change", "toolpaths with different bits\nin one file", "tick one toolpath, one file each")])

def rng(name):
    r = [t for t in tps_rest() if t["name"] == name][0]
    return f"X {r['x'][0]:.1f} to {r['x'][1]:.1f}, Y {r['y'][0]:.1f} to {r['y'][1]:.1f}, lowest Z {r['z']:.2f}"

def gcode_steps():
    j = f"X {MM(M.DATUM_X,0)}, Y {MM(M.DATUM_Y,0)}, Z 10"
    return [
    ("BOTH", "G-code 1", "From drawing to cut", ill_gc_flow(), [],
     ["G-code is a plain list of moves (\"go there, cut down 2 mm\"). gSender reads it line by line. VCarve writes it for you: you never type it.",
      "A DXF holds only shapes. The depth, the bit and the speed come from the toolpath you make in VCarve.",
      "One toolpath = one layer, one bit, one depth. Save each into its own G-code file, so you can test one groove or one hole before cutting the rest.",
      "Three jobs need no VCarve at all: both surfacing programs and the grid are ready-made in the gcode folder.",
      "How to use this chapter: read it once here. When a step says \"make the toolpaths\", use the table in that step for the numbers and these pages for the clicks."],
     ["Work in mm all the way: dxf/mm files, a mm job, the Grbl (mm) post."]),
    ("BOTH", "G-code 2", "Which file comes from where", ill_gc_files(), [],
     ["Look up the job in the table: where its file comes from, which bit, and which zero (workspace) to choose in gSender.",
      "For everything on the base or the strips the zero is G57, the base corner. You only zero Z.",
      "The two jobs cut from a loose board (strips from the blank, datum square) use G55, and there you do zero X, Y and Z yourself. Step 18 shows both places for the datum square's Z zero: spoilboard or offcut."],
     ["Ready-made files already contain their G57 line. Files from VCarve do not: choose the workspace yourself."]),
    ("BOTH", "G-code 3", "Set up the job and the bit", ill_gc_tool(), [],
     ["File > Open the DXF from dxf/mm. In Job Setup: Single Sided, units mm, Z Zero = Material Surface (Machine Bed only for the BOTTOM way in Step 18), XY Datum = bottom-left, no offset, your real MDF thickness. OK.",
      f"Toolpaths tab > Material Setup > Set...: Home / Start Position {j} for the base and top jobs. For the strip blank and the datum square use X 0, Y 0, Z 10.",
      "Safe Z in the same window: 5 mm is fine on a bare board. With clamps on the bed, set it higher than the tallest clamp.",
      "Open the bit with Edit... and type the values from the picture. Do it once; VCarve keeps them for the job."],
     [f"60 degree V-bit for the grid: type V-Bit, angle 60, pass depth 1 mm, {M.GRID_RPM} rpm, {M.GRID_FEED} mm/min, plunge {M.GRID_PLUNGE} mm/min.",
      "File > Save the job as a .crv: next time you only open it and save the G-code again."]),
    ("BOTH", "G-code 4", "Pocket toolpath, field by field", ill_gc_pocket(), [],
     ["Select the shapes: in the Layers list right-click the layer > Select Layer Vectors. They turn dashed magenta. Several layers at once (all ..._CBORE): hide every other layer with its eye or bulb icon, then Ctrl+A. Ctrl+A takes only what is visible.",
      "Click the Pocket Toolpath icon, fill in the fields, Calculate, Close.",
      "Click an empty spot to unselect before the next toolpath."],
     [f"VCarve ADDS the two depths. Screw holes: start {MM(M.CBORE_DEPTH)}, cut {MM(M.THK + M.THRU_OVER - M.CBORE_DEPTH)}, bottom at {MM(M.THK + M.THRU_OVER)} mm. Typing {MM(M.THK + M.THRU_OVER)} as the cut depth there would go {MM(M.THK + M.THRU_OVER + M.CBORE_DEPTH)} mm deep, into the base."]),
    ("BOTH", "G-code 5", "Profile toolpath, field by field", ill_gc_profile(), [],
     ["Select the layer as before and click the Profile Toolpath icon (2D Profile).",
      "Cutting a part out: Machine Vectors = Outside. Following a line, like the grid: Machine Vectors = On.",
      "Tabs: tick Add tabs, then Edit Tabs. Click the outline to add one, drag it to move it, click it to remove it."],
     ["V-bit does not mean V-Carve. The V-Carve / Engraving toolpath fills closed shapes such as letters and works out the depth from their width. Grid lines have no width, so the grid is a Profile toolpath, On, with the V-bit as the tool.",
      "Compression bit: its first pass must be deeper than its upcut tip (often 5-6 mm), or the top edge frays."]),
    ("BOTH", "G-code 6", "Preview it, then save the file", ill_gc_save(), [],
     ["Toolpaths > Preview Toolpaths > Preview All Toolpaths. Look for grooves and holes in the right places and nothing cut along the REF_ outlines.",
      "Close the preview and click the Save Toolpath icon (the diskette). Fill it in as in the picture.",
      "Save, then tick the next toolpath and save again, until every row of the step's table has its own file.",
      "Changed a depth, a bit or a shape later? Open that toolpath, Calculate, save over the old file, and load it again in gSender."],
     []),
    ("BOTH", "G-code 7", "Read the file before you run it", ill_gc_read(), [],
     ["Open one file in Notepad the first time. The top ten lines tell you if the units, start position, speed and feed are right.",
      "Real files have a few lines in brackets at the top. They are notes; the machine skips them.",
      "Never edit depths in the file by hand: change them in VCarve and save again."], []),
    ("BOTH", "G-code 8", "Load it in gSender and check", ill_gc_check(), [],
     ["Home the machine, fit the bit, load the file.",
      "Compare the file information next to the preview with the picture above. The step's table has the exact X and Y range of that file.",
      "Zero Z as in Step 8 (2), in the workspace you will use.",
      "Click Outline: the machine traces the edge of the job in the air. Watch for clamps.",
      "Type  G57  (or G55) in the console as the last thing, then Start. Keep a hand on the stop button for the first plunge."],
     ["Not sure? Raise the Z zero by 30 mm, run the first minute in the air, then zero Z properly.",
      "gSender goes back to G54 after a job, a reset or an alarm: choose the workspace again every time."]),
    ("BOTH", "G-code 9", "When it goes wrong", ill_gc_fix(), [],
     ["After any alarm: Unlock, home, choose the workspace again, check Z, then start the file from the beginning. It lands in the same place, so cutting it twice does no harm."], []),
    ]

def steps():
    I = lambda n: os.path.join(IMG, n)
    P = lambda n: os.path.join(HERE, "images", n)
    return [
    ("BOTH", "Before you start", "Pick your route", ill_routes(), [],
     ["Everyone builds the same permanent base. The only difference is how the top strips get cut.",
      "By hand is quicker if you own a table saw or track saw.",
      "On the machine gives perfectly even strips and needs no saw beyond the first few big cuts."],
     ["Read the whole guide once before cutting anything."]),
    ("BOTH", "Step 1", "Measure your parts", ill_measure(),
     ["tape measure", "calipers", "scrap MDF"],
     ["Measure your T-track: width (A), height (B) and slot opening (C).",
      "Measure your MDF thickness (D) and the exact length of your tracks. Check that nothing sits on top of the rear crossbeam (E): the new base rests on it.",
      f"In gSender's console type $$ and write down $130 and $131 (X and Y travel in mm). This design is drawn for {M.TRAVEL_X*25.4:.0f} and {M.TRAVEL_Y*25.4:.0f} mm" + (", this machine's own settings." if getattr(M, "REACH_MEASURED", False) else ". Sienci's drawing says 1265 and 1251 mm."),
      "Drill a 9.1 mm (23/64\") hole in scrap and screw in one insert to check it grips."],
     ["If any number differs from the guide, put it in make_spoilboard.py and run it again. The program checks that everything still fits."]),
    ("BOTH", "Step 2", "Know where the spindle can reach", ill_coords(),
     ["nothing yet"],
     (["The spindle does not cover the whole board. The red dashed box shows how far its centre reaches on THIS machine (measured: see Step 7).",
       f"Every hole in this design sits at least {frac(min(M.cut_margins().values()), 16)}\" inside that box.",
       "If the machine's homing or travel settings ever change, measure again (Step 7 (3)) and re-make the files."]
      if getattr(M, "REACH_MEASURED", False) else
      ["The spindle does not cover the whole board. The red dashed box shows roughly how far its centre reaches.",
       f"Every hole in this design sits at least {frac(min(M.cut_margins().values()), 16)}\" inside that box, but the box is only an estimate scaled off Sienci's drawing.",
       "You will measure the real box in Step 7, type two numbers into make_spoilboard.py and let it re-draw the files. Don't cut with the files as shipped."]),
     [f"DATUM = the fixed reference point everything is measured from. Here it is the red dot, {M.DATUM_X*25.4:g} mm in from the left and front edges of the base: X0 Y0 for your everyday jobs (G54). The datum square and its pins put a workpiece's corner exactly on it.",
      "With the ATC tool rack fitted, Y travel drops to about 1087 mm (42.8\"). Set TRAVEL_Y to match; full sheets then take 3 passes (see the README, Part 5)."]),
    ("BOTH", "Step 3", "Buy the hardware", P("layout_top.png"),
     ["the shopping list on the last pages (also docs/Shopping_List.md)"],
     [f"{sum(len(v) for v in M.inserts.values())} + {len(M.holds)} = {sum(len(v) for v in M.inserts.values()) + len(M.holds)} hex-drive 1/4-20 inserts, two kinds: {sum(len(v) for v in M.inserts.values())} FLANGED (with a lip) for the base, up to {MM(M.INSERT_LEN,1)} mm long; {len(M.holds)} FLUSH (no lip) for the strips, 13 mm long or less. Plus a 1/4-20 CNC clamp kit (bars, step blocks, studs) and star knobs.",
      "100 x 1/4-20 x 5/8\" LOW-HEAD socket cap screws (head about 2.7 mm high, up to 12.7 mm across), 10 x 3/8\" x 1-1/2\" dowel pins, 3/4\" bench dogs, T-track clamps.",
      "20 x #8 x 5/8\" pan-head wood screws for the base, wood glue. Optional: a 1/2\" MDF or plywood filler for behind the rear rail and 6 x #8 x 1\" flat-head wood screws.",
      "A slot spacer for laying the strips: a 3/8\" x 3/4\" (9.5 x 19 mm) aluminium flat bar, 900-1200 mm long. Skip it if you have a 7th T-track.",
      "Bits: 1/4\" centre-cutting upcut end mill, 1/4\" compression bit (machine route), 60 degree V-bit, plus your 1-1/2\" or 1\" surfacing bit."],
     ["The picture shows every hole: purple = dog holes, gold = clamp inserts, black = strip screws, blue/red/orange = pins."]),
    ("BOTH", "Step 4", "Cut sheet 1 (two cuts)", ill_sheet1(),
     ["track saw or circular saw + straightedge", "2 sawhorses + foam board"],
     [f"Measure {D(M.BED_W)} from the end of the sheet and mark both edges.",
      "Clamp a straightedge and make the crosscut.",
      f"Rip that piece to {D(M.BASE_FRONT)} and label it BASE FRONT HALF.",
      "Keep the long offcut: it becomes strips S1-S6."],
     ["MDF dust is fine and nasty: cut outside or with dust extraction, and wear a mask."]),
    ("BOTH", "Step 5", "Cut sheet 2 (four cuts)", ill_sheet2(),
     ["track saw or circular saw + straightedge"],
     [f"Crosscut {D(M.BED_W)} off the end, as on sheet 1.",
      f"From that piece rip the BASE REAR HALF {D(M.BASE_REAR)} wide and the REAR RAIL {D(capd)} wide.",
      f"Trim the REAR RAIL to {D(M.TOP_W)} long. It sits behind the strips, at the same height, and is drilled and surfaced with them.",
      "The other offcut is strip blank 2 (S7 and spares)."],
     ["The base halves are longer than the machine's travel, so they are always cut by hand.",
      f"Optional FILLER: {DD(M.TOP_W, M.filler[3])} of {M.FILLER_THK:g}\" MDF or plywood for behind the rail. It is thinner on purpose, so it never needs surfacing."]),
    ("BOTH", "Step 6", "Lay the base on the machine", ill_lay_base(),
     ["wood glue", "a helper", "clamps or weights", "one base screw + ruler"],
     ["The AltMill comes as a bare frame, so the base goes straight onto the crossbeams. (If you already fitted a table sheet, unscrew it from underneath first.)",
      "While the beams are bare, push one of your base screws up through a crossbeam hole. It must stand no more than 14 mm (9/16\") above the beam; if it stands higher, get shorter screws.",
      "Lay the FRONT HALF with its front edge flush with the front of the machine. Run a bead of glue on its back edge and push the REAR HALF tight against it. Centre both between the side rails.",
      "Check the seam sits on the middle crossbeam and the back edge on the rear crossbeam."],
     ["The base halves are heavy and awkward: get a helper. Clamp the two halves down or weight them so they can't shift before you go underneath."]),
    ("BOTH", "Step 6 (2)", "Screw the base down from underneath", ill_underside(),
     ["#8 x 5/8\" pan-head or truss-head wood screws", "3 mm (7/64\") drill bit + tape", "drill/driver", "a helper"],
     [      "Pilot holes: wrap tape round a 3 mm (7/64\") bit 16 mm (5/8\") from its tip, the length of the screw. From underneath, drill up through each GREEN hole until the tape touches the beam: " + ", ".join(f"{x*25.4:.0f}" for x in M.cb_safe()) + " mm from the base's left edge, on all 5 crossbeams.",
      "Drive a #8 x 5/8\" wood screw into each pilot hole while a helper stands on the board above it. Snug only: MDF strips easily.",
      "Leave the other holes empty: they are under a track groove or an insert."],
     ["The hole positions are scaled from Sienci's drawing: measure your beams' holes from the left edge of the MDF and check they match before driving.",
      "Without a pilot hole the screw pushes up a ring of MDF between the base and the beam, and the base no longer sits flat."]),
    ("BOTH", "Step 7", "Mark the datum point on the base", ill_datum_mark(),
     ["combination square (or a ruler and a try square)", "sharp pencil"],
     ["Stand at the FRONT of the machine. You are marking the TOP face of the MDF base, in its FRONT-LEFT corner: the corner nearest your left hand.",
      f"Set the combination square to {M.DATUM_X*25.4:g} mm. Hook it on the LEFT edge of the base and draw a pencil line about 100 mm (4\") long, starting near the front. The line runs front-to-back, {M.DATUM_X*25.4:g} mm in from the left edge.",
      f"Hook the square on the FRONT edge of the base and draw a second line across the first. This one runs left-to-right, {M.DATUM_Y*25.4:g} mm back from the front edge.",
      "The point where the two lines cross is the DATUM. Everything in this build is measured from it."],
     ["Measure from the edges of the MDF base itself, not from the machine's frame or rails.",
      "Why not use the corner itself? The bit can't reach it. The cross is a point the bit CAN reach, at a known distance from the corner.",
      "The pencil cross is only needed for the next page. Skimming the base later removes it; the positions stay saved in the controller."]),
    ("BOTH", "Workspaces", "What G54, G55, G56 and G57 are", ill_workspaces(),
     [],
     ["A workspace is a saved zero point. The controller has several slots and each remembers its own X, Y and Z zero. Think of several rulers lying on the same bed, each starting somewhere else: you pick which one to read. Switching does not move the machine.",
      "G54 = the DATUM. Everyday work: a piece pushed into the datum square has its corner at X0 Y0. This is gSender's default.",
      "G55 = the free one. Zero it anywhere for a one-off job, so G54 stays untouched.",
      "G56 = the sheet origin, for full 4x8 sheets (Step 19).",
      "G57 = the corner of the base. Only for building and maintaining the spoilboard: skimming, grooves, holes, grid.",
      "Choose one in the Workspace menu at the top-right corner of gSender's preview window."],
     ["The zero buttons and the touch plate act on the SELECTED workspace only. Each workspace also keeps its own Z zero.",
      "gSender goes back to G54 after a job ends or the machine is reset. Look at the Workspace menu before you zero anything.",
      "The ready-made surfacing files select G57 themselves. VCarve files run in whatever is selected. G59.3, G28 and G30 in the $# list are not for jobs: leave them alone."]),
    ("BOTH", "Step 7 (2)", "Save the two reference points", ill_coords(),
     ["gSender", "V-bit"],
     ["Fit the V-bit and home the machine.",
      "Jog the bit over the pencil cross and lower it to about 1 mm above the MDF. Jog in 0.1 mm steps until the point sits exactly on the crossing. Look from the front, then from the side.",
      f"Don't move. In the gSender console type  G21  and press Enter, then  G10 L20 P4 X{MM(M.DATUM_X, 1)} Y{MM(M.DATUM_Y, 1)}  and Enter. That tells the machine \"this spot is {MM(M.DATUM_X, 1)} mm right of and {MM(M.DATUM_Y, 1)} mm behind the board corner\": G57 is now the board corner.",
      "Still without moving, type  G10 L20 P1 X0 Y0  and Enter. This spot is now X0 Y0 in G54: the DATUM, your everyday zero.",
      f"Check: choose G57 in gSender's work-offset menu and the position should read X {MM(M.DATUM_X, 1)}, Y {MM(M.DATUM_Y, 1)} (mm). Choose G54 and it should read X 0, Y 0."],
     ["G21 puts the console in millimetres. All commands in this guide are in mm.",
      "Only X and Y are set here; Z is set for each job. The offsets stay stored in the controller but are only right after homing: home every time you switch on."]),
    ("BOTH", "Step 7 (2b)", "Two macros: restore the zeros, go to the datum", ill_macro(),
     ["gSender"],
     ["Home the machine. Type  $#  in the console and press Run. Find the lines starting [G54: and [G57: and note the first two numbers of each (X and Y, in machine mm). Ignore the third: it is Z. G56, the sheet origin for Step 19, has G54's X, and its Y is G57's Y + 12.7.",
      "Open the Macros tab and add the two macros shown in the picture, typed exactly as shown. Paste the grey text under each into its Macro Description box.",
      "Restore spoilboard zeros: run it whenever a zero has been lost or moved (you zeroed X/Y somewhere else, a firmware update). The bit can be anywhere.",
      "Go to DATUM: run it to park the bit over the datum. It works even when G54 is zeroed somewhere else, and it does not change any zero."],
     ["Both need the machine homed once since it was switched on, not before every use.",
      "To keep the datum while you work elsewhere, choose G55 in gSender before pressing Zero X/Y. G54 then stays on the datum.",
      "If a homing sensor is moved or the pull-off setting changes, the numbers are wrong: redo Step 7 and update both macros."]),
    ("BOTH", "Step 7 (3)", "Find how far the spindle reaches", ill_reach(),
     ["gSender"],
     ["Home the machine. In the console send  $$  and check the list shows $20=1 (soft limits on). If it shows $20=0, send  $20=1.  Soft limits make the machine stop by itself at the end of its travel.",
      "Choose G57 in gSender's work-offset menu and raise Z well clear of the board.",
      "Hold the X- (left) jog button until the machine stops by itself. Tap it once more with a 0.1 mm step: if it refuses, you are at the limit. Write down the X position shown.",
      "Hold the Y- (towards you) jog button until it stops, check the same way, and write down the Y position shown.",
      "If gSender shows millimetres, divide each number by 25.4 to get inches."],
     ["These two numbers are REACH_X0 and REACH_Y0: how close to the left and front edges of the base the bit can get.",
      "Never do this with soft limits off: the gantry would run into its end stops."]),
    ("BOTH", "Step 7 (4)", "Put your numbers in, re-make the files", P("layout_top.png"),
     ["a computer with Python 3", "a text editor"],
     ["Open make_spoilboard.py in a text editor. Near the top find the lines starting REACH_X0 = and REACH_Y0 = and replace the numbers with yours (in inches). Save.",
      "While you are there, check the other numbers you measured in Step 1: TRACK_W, TRACK_H, SLOT_W, THK, STRIP_L.",
      "In a terminal in the project folder run:  python3 make_spoilboard.py   It must finish with ALL CHECKS PASS. If it prints FAIL, read that line: it says what does not fit.",
      "Then run  python3 make_guide.py  (and  python3 make_cad.py  first if you have SolidCraft and want the 3D pictures updated).",
      "The files in dxf/ and gcode/ are now made for your machine. Use those from here on."],
     ["The red dashed box in the picture is the reach the files are drawn for. The grid, the groove fronts and the surfacing programs are all fitted to it.",
      "Lines starting NOTE in the output are reminders, not errors."]),
    ("BOTH", "Step 7 (5)", "Check the machine measures true", ill_scale(),
     ["V-bit", "a good steel tape or long rule"],
     ["Choose G54. Lower the V-bit until it just pricks the MDF at X75 Y75 (point A). Lift, move to X1075 Y75 and prick again (B). Lift, move to X75 Y1075 and prick (C).",
      "Measure A to B and A to C with the tape. Both must be exactly 1000 mm.",
      "If either is out by more than 0.4 mm (1/64\"), calibrate that axis in gSender (Tools > Calibrate > Axis tuning) and repeat."],
     ["To move there type  G21  once, then for example  G0 X1075 Y75  in the console.",
      "Do this before cutting anything: a scale error would put every hole in the wrong place.",
      "MACHINE ROUTE: go to Step 12M now and cut your strips, then come back to Step 8."]),
    *gcode_steps(),
    ("BOTH", "Step 8", "Before a base or strip job: X and Y zero", ill_coords(),
     ["gSender"],
     ["You do not zero X and Y for these jobs. They work in G57, the base-corner zero saved in Step 7 (2) (the blue dot). The bit cannot reach that corner, which is why it was set from the pencil cross.",
      "Fit the bit and home the machine.",
      f"Check it: choose G57 in the Workspace menu (top-right corner of gSender's preview window), raise Z clear, and type  G21  then  G0 X{MM(M.DATUM_X, 1)} Y{MM(M.DATUM_Y, 1)}  in the console. The bit must stop right over your pencil cross (or the datum). If it doesn't, run the Restore spoilboard zeros macro and try again."],
     ["Steps 8, 9, 14 and 17 are all set up this way: home, check G57, zero Z only (next page).",
      "Never press Zero X, Zero Y or Zero All for these jobs: that would move G57."]),
    ("BOTH", "Step 8 (2)", "Before a base or strip job: Z zero", ill_zprobe(),
     ["touch plate (or a slip of paper)", "straightedge"],
     ["Find the highest spot of the surface with a straightedge and jog over it.",
      "Touch plate: select G57 in the Workspace menu (top-right corner of the preview window), put the plate under the bit and run a Z-only probe. Never an XYZ or XY probe here.",
      "No plate: lower Z in small steps until the bit just grips a slip of paper, then type  G10 L20 P4 Z0  in the console. That zeroes Z for G57 whichever workspace is selected.",
      "Check: type  $#  and look at the [G57: line. Its third number must be a negative number (about where machine Z is now), not 0.000.",
      "Tool length sensor: once Z is zeroed for the job, let gSender measure each new bit at a tool change. You then do not zero Z again until the next job."],
     ["Each workspace keeps its own Z zero. A Z zeroed in G54 does not count for G57: the job then stops at once with Alarm 2 (soft limit).",
      "Zero Z again at the start of each of Steps 8, 9, 14 and 17: the surface is at a different height each time.",
      "Everyday work after the build is in G54, gSender's default, so there the Z0 button and the probe work with nothing extra to select."]),
    ("BOTH", "Step 8 (3)", "Skim the base flat", ill_surface("base"),
     ["the gcode/surface_BASE_once file for your bit", "pencil", "dust extraction"],
     ["Scribble pencil lines all over the base. When every line is gone, the whole surface has been cut.",
      f"In gSender load gcode/surface_BASE_once_{M.bit_tag(M.SURF_BITS[0])}.gcode (or the _{M.bit_tag(M.SURF_BITS[-1])} file for the smaller bit). The preview should show a zig-zag over the front {frac(M.RAIL_END, 2)}\" of the base.",
      f"Start the spindle and dust extraction and run it. It takes {M.SURF_BASE_DEPTH*25.4:.1f} mm ({M.SURF_BASE_DEPTH:.3f}\") off, starting at the front-left.",
      "Pencil still showing in places? Jog Z down 0.3 mm, type  G10 L20 P4 Z0  and run it again."],
     ["Alarm 2 (soft limit) as soon as you press Start? Z was not zeroed in G57: see Step 8 (2).",
      "Alarm 2 part-way through? The X/Y zero is off or the files do not match the machine's real travel. Run the Restore spoilboard zeros macro; if it still happens, redo Steps 7 (3) and 7 (4).",
      "The skim removes the pencil cross. The zeros stay stored in the controller."]),
    ("BOTH", "Step 9", "The base job: what gets cut", ill_base_job(),
     ["nothing yet: this page explains the job"],
     [f"The base job cuts three things with the 1/4\" end mill: {M.N_TRACKS} long grooves for the T-tracks, {sum(len(v) for v in M.inserts.values())} holes for threaded inserts and {len(M.holds)} smaller relief holes.",
      f"The insert holes come in pairs across each strip position: the strips will be screwed into them. Each has a shallow {MM(M.INSERT_FLANGE_D)} mm recess, {MM(M.INSERT_FLANGE_DEPTH)} mm deep, for the lip of a flanged insert, and goes right through the base, because the inserts ({MM(M.INSERT_LEN,1)} mm) are longer than the base is thick.",
      "So every insert row lies between crossbeams: a through cut over a beam would hit aluminium.",
      f"The relief holes are for clamp studs. Each strip later gets {len(M.holds)//M.N_STRIPS if hasattr(M,'N_STRIPS') else 5} threaded inserts on its centre line for hold-down clamps, in holes that go right through the strip. A stud screwed down through one comes out underneath. The relief hole is an empty {MM(M.HOLD_RELIEF_D)} mm hole, {MM(M.HOLD_RELIEF_DEPTH, 1)} mm deep, in the base directly below, so the stud has room.",
      "Without it the stud would hit the base: the clamp would not tighten, or the stud would lift the strip. Nothing goes in a relief hole.",
      ],
     [f"The grooves are {D(M.DADO_REAR_EXT)} longer than the tracks at the back. That is on purpose: the round bit leaves rounded corners that a square track end can't enter."]),
    ("BOTH", "Step 9 (2)", "Build the base job in VCarve", None,
     ["VCarve Pro", "dxf/mm/01_BASE_dados_inserts_relief_mm.dxf"],
     ["File > Open (or double-click the file): dxf/mm/01_BASE_dados_inserts_relief_mm.dxf. VCarve makes a job the size of the drawing and shows the Job Setup form on the left.",
      f"Check Job Setup, change only what differs: Single Sided. Width (X) = {MM(M.BED_W)}. Height (Y) = {MM(M.D_TOTAL)}. Units = mm. Z Zero Position = Material Surface. XY Datum Position = bottom-left corner, Use Offset not ticked. Scale design with job size not ticked.",
      f"Set Thickness (Z) to what your MDF measures (about {MM(M.THK)}). Press OK.",
      "Check: the drawing's outer rectangle lies on the edge of the white job area, with the red datum square on its bottom-left corner.",
      f"Move the start position, or the job stops with a soft-limit alarm: menu Toolpaths > Show Toolpaths Tab. At the top of that panel is a Material Setup box with a Set... button: press it and under Home / Start Position enter X {MM(M.DATUM_X,0)}, Y {MM(M.DATUM_Y,0)}, Z 10. VCarve's default X0 Y0 is the corner of the base, which the bit cannot reach. (This is not the Material Settings button in Job Setup.)",
      "Click the Layers tab on the far left edge of the window. Each layer is named after what to do with it. Layers starting REF_ are drawings only: never make a toolpath from them."],
     ["Width not 1314.45 x 1472? You have opened the wrong file or the inch one (dxf/inch/). Check the file name in the title bar."]),
    ("BOTH", "Step 9 (2b)", "Make the five base toolpaths", tp_table("ill_tp_base", "Five Pocket toolpaths, all with the 1/4\" end mill (mm)", tps_base(), [RANGE_NOTE]),
     ["VCarve Pro, with the job from the last page open", "pages G-code 4 and G-code 6"],
     ["Make one Pocket toolpath per row: right-click the layer > Select Layer Vectors, Pocket Toolpath, type Start and Cut from the row, type the name, Calculate, Close. Clear Pocket = Offset, Climb.",
      "Dado test is one groove only, so you can try a track before cutting all six: click an empty spot, click the outline of the LEFTMOST groove, then make the pocket with the Dados numbers.",
      "Insert holes and Relief holes: also tick Ramp Plunge Moves, distance 5 mm.",
      "Recess and hole are two circles around the same centre. Never select both together: VCarve would cut a ring and leave a plug.",
      "Preview All Toolpaths and look: 6 grooves, pairs of holes beside them, single smaller holes between.",
      "Save Toolpath: tick ONE toolpath at a time, post-processor Grbl (mm) (*.gcode). You get five files."],
     ["Never make a toolpath from a REF_ layer.",
      "Why Pocket and not Drill? Each hole is wider than the bit, so the bit has to circle inside it."]),
    ("BOTH", "Step 9 (3)", "Run the base job", I("st_base_close.png"),
     ["1/4\" centre-cutting end mill", "the toolpath files from the last page", "one T-track"],
     ["Fit the 1/4\" end mill and home. Set up as in Step 8: G57, no X or Y zeroing.",
      "Zero Z on the skimmed base top (paper under the bit, or your touch plate).",
      "Run Dado test. Lay a track in the groove: it should drop in with no side play and sit flush or a hair low. Too tight or loose? Correct the tool diameter and re-make the toolpath.",
      "Run Dados (it re-cuts the test groove harmlessly), then Insert recesses, Insert holes and Relief holes.",
      "Vacuum out every groove and hole."],
     ["Type  G57  in the console as the LAST thing before Start. Every alarm reset puts the controller back in G54, where the job is 50 mm off and stops with Alarm 2.",
      "If a job is interrupted, home again and re-run that toolpath: it lands in the same place.",
      "Check one insert hole with an insert before running all of them: it should start by hand and need the tool after a turn or two."]),
    ("BOTH", "Step 10", "Square the groove fronts, test the tracks", ill_dado_front(),
     ["sharp chisel (3/4\" or narrower)", "steel rule", "6 T-tracks"],
     ([f"The bit could not reach the front edge, so each groove stops {frac(max(M.DADO_Y0,0), 32)}\" short of it with rounded corners. Pare the red area away with the chisel, down to the groove floor, so the groove runs out through the front edge at full width."] if M.DADO_Y0 > -M.BIT_D / 2 + 1e-6 else
      ["The grooves run out through the front edge, so there is nothing to pare."]) +
     ["Slide each track in from the front until its front end is flush with the front edge of the base.",
      "Lay a steel rule across the groove: the track must be flush with the MDF or up to 0.25 mm (0.010\") below it, never above.",
      "A track that stands proud: deepen the grooves a little (re-run Dados 0.1 mm deeper). A track more than 0.25 mm low: lay strips of tape under it."],
     ["Chisel with the flat side against the groove wall and take thin slices. MDF pares easily.",
      "Open at the front means T-bolts can be slid into the tracks from the front later."]),
    ("BOTH", "Step 11", "Screw the tracks down", I("st_tracks_close.png"),
     ["#6 x 3/8\" flat-head screws (or what fits your track)", "1.5 mm (1/16\") drill bit", "drill/driver"],
     ["With each track in place and flush at the front, mark through its screw holes, or drill straight through them: a 1/16\" pilot about 6 mm (1/4\") deep.",
      f"Drive the screws until the heads sit below the bottom of the slot. Only {D(M.THK - M.TRACK_H)} of MDF is left under the groove, so the screw must not be longer than 10 mm (3/8\").",
      "Slide a T-bolt along the whole length of every track. It must pass over every screw head without catching."],
     ["The strips will hold the tracks down along both edges. These screws only stop the track sliding.",
      "If a screw head catches the T-bolt, countersink the track hole slightly or use a smaller-headed screw."]),
    ("HAND", "Step 12H", "Rip the strips by hand", ill_rip(),
     ["table saw or track saw", "tape measure", "pencil"],
     [f"You need 7 strips, all {M.STRIP_L*25.4:.1f} mm ({frac(M.STRIP_L)}\") long: the two EDGE strips S1 and S7 {D(M.EDGE_W)} wide, and S2-S6 {D(M.STRIP_W)} wide. They come from the two strip blanks kept in Steps 4 and 5 (each about {DD(by, bx)}).",
      f"Rip blank 1 along its long side. First rip one edge strip at {D(M.EDGE_W)} (S1), then set the fence to {D(M.STRIP_W)} and rip 5 more (S2-S6).",
      f"Blank 2: rip S7 at {D(M.EDGE_W)}, then a few spares at {D(M.STRIP_W)}, so a replacement is ready when you need one.",
      f"Crosscut every strip to {M.STRIP_L*25.4:.1f} mm ({frac(M.STRIP_L)}\"). Take a little off BOTH ends, so both are square and clean.",
      "Stack them and check: all the same length within 1 mm. Label each on the BOTTOM: S1 to S7 (left to right on the bed) with an arrow to the FRONT. Mark the spares SP."],
     [f"Width within 0.8 mm (1/32\") is fine: spacers set the gaps and the holes are drilled in place. Edge strips: no wider than {(M.STRIP_W + M.MRG + (M.FRAME_IN_W - M.BED_W) / 2 - 0.03)*25.4:.0f} mm or they won't fit between the frame rails.",
      "Length matters more: every front end sits flush with the front of the base."]),
    ("MACHINE", "Step 12M", "Machine-cut strips: set up the blank", ill_machine_strips(),
     ["1/4\" compression or downcut bit", "6 wood screws (or T-track clamps)", "AutoZero touch plate"],
     [f"Each blank gives 6 strips: one {M.EDGE_W*25.4:.0f} mm edge strip and five {M.STRIP_W*25.4:.1f} mm. Run this job twice: blank 1 gives S1-S6, blank 2 gives S7 + 5 spares.",
      f"Lay the blank on the bed with its long side ({bx*25.4:.0f} mm) running LEFT-RIGHT, about 25 mm behind the front edge of the base and centred left-right (picture).",
      "Fasten it with 3 screws along the front edge and 3 along the rear edge, each about 12 mm in from that edge. Not on the ends: the cut runs there. Tracks already in? Use T-track clamps instead.",
      "Fit the 1/4\" bit. In the Workspace menu choose G55 (the spare one), so G54 and G57 stay untouched.",
      "Put the touch plate on the blank's front-left corner and probe XYZ (Probe tab). If the bit can't reach it, slide the blank a little right or back."],
     ["Why sideways? The X travel is the longer one, so a 48\" strip plus the bit fits.",
      "First set only: cut on the bare base BEFORE Step 8, so the skim cleans up the shallow marks the cut leaves."]),
    ("MACHINE", "Step 12M (2)", "Machine-cut strips: make the toolpath", P("strip_nest.png"),
     ["VCarve", "04_STRIP_NEST_blank_mm.dxf from dxf/mm"],
     [f"File > Open 04_STRIP_NEST_blank_mm.dxf. In Job Setup check the size reads {bx*25.4:.1f} x {by*25.4:.1f} mm, set Thickness to your blank ({MM(M.THK)} mm), Z zero = Material Surface, XY datum = bottom-left. OK.",
      "Toolpaths tab > Material Setup Set... > Home/Start Position X 0, Y 0, Z 10 (the blank's corner, which you just probed).",
      "In the Layers list right-click STRIP_PROFILE_OUTSIDE > Select Layer Vectors. Open Profile Toolpath.",
      f"Start depth 0, Cut depth {MM(M.THK + 0.008)} mm. Tool: your 1/4\" (6.35 mm) bit, pass depth {MM((M.THK + 0.008) / 3, 1)} mm (3 passes). Machine vectors: Outside.",
      "Tick Add tabs: length 10 mm, thickness 3 mm. Edit Tabs > Constant Number 8, then drag any tab off the short ends. Name it Strips, Calculate, then save it with the Grbl (mm) post as 04_strips_mm.gcode."],
     ["Every field is explained on page G-code 5. Red marks are the tabs. The cut goes 0.2 mm into whatever is under the blank: fine on a spoilboard.", f"Check in gSender (Outside, 6.35 mm bit): {rng('Strips')}."]),
    ("MACHINE", "Step 12M (3)", "Machine-cut strips: run it", ill_machine_strips(),
     ["gSender", "utility knife or flush-cut saw", "sandpaper"],
     ["In gSender load 04_strips_mm.gcode. Type  G55  in the console as the last thing before Start (after any alarm the controller goes back to G54).",
      "Use Outline to check the path stays inside the blank and clear of the screws. Then Start, with the dust shoe on.",
      "When it ends, take out the screws and lift the blank off. Cut the tabs with a utility knife or flush-cut saw and sand the marks flush.",
      "Label each strip on the BOTTOM with an arrow to the FRONT. The wide one is S1 (blank 2: S7), the rest S2-S6 (blank 2: spares SP).",
      "Repeat Steps 12M to 12M (3) for blank 2."],
     ["Feeds: 18000 rpm, 2500 mm/min (page G-code 3). Slow down if the strips chatter near the end of the last pass."]),
    ("BOTH", "Step 13", "Lay the strips in place", I("st_strips_half.png"),
     ["a slot spacer (Step 3: flat bar, 7th T-track or 3/8\" drill bits)", "T-track clamps"],
     [f"Put a spacer in the first slot. Lay S1 (wide) to its left, front end flush with the front of the base, pushed right against the spacer. Its outer edge ends about {M.strips[0][0]*25.4:.1f} mm in from the base edge.",
      "Move the spacer along: each next strip goes against it, S7 (wide) last on the right.",
      "Lay the REAR RAIL tight behind the strips, centred left-right.",
      "Clamp each strip with T-track clamps in the neighbouring slots. Hold the rail with two clamps reaching back over it.",
      f"Optional: lay the FILLER behind the rail with a 1.5 mm (1/16\") gap and fasten it by hand with {len(M.CAP_HAND)} countersunk #8 x 1\" wood screws."],
     ["The picture shows the first four strips laid; the holes come in the next step."]
     + ([f"Before you lay S1 and S7: the outer {M.edge_bands()[0]*25.4:.0f} mm (left) and {M.edge_bands()[1]*25.4:.0f} mm (right) of the base are beyond the skim, so they stand proud. Rip a rabbet {M.edge_rabbet()[0]} mm wide x {M.edge_rabbet()[1]:g} mm deep along the BOTTOM outer edge of S1 and S7 (table saw), so they sit flat."] if M.edge_rabbet() else [])),
    ("BOTH", "Step 13 (2)", "Spacers in the slot gaps", ill_spacers(), [],
     [f"A spacer is anything exactly {MM(M.SLOT_W, 1)} mm (3/8\") thick that drops into the slot opening and stands up between two strips. Check with calipers that it slides in without forcing.",
      "Best: a 3/8\" x 3/4\" (9.5 x 19 mm) aluminium flat bar, 900-1200 mm long, from a hardware store's metal rack or Amazon.",
      "A spare T-track turned on its side works too: its height becomes the gap.",
      "No bar? Use 3/8\" drill bits held by their shanks, two per gap, one near each end.",
      "One spacer is enough: lay a strip against it, clamp the strip, then move the spacer to the next gap."],
     ["The strips cover the edges of each track and leave only the slot open."]),
    ("BOTH", "Step 14", "The top job: what gets drilled", ill_top_job(),
     ["nothing yet: this page explains the job"],
     ["The strips are drilled where they lie. That is what makes every screw hole land exactly over its insert in the base.",
      "Each strip gets 8 counterbored screw holes (black with a gold centre), 6 dog holes (purple) and 5 clamp-insert holes (gold with a black rim).",
      f"S1, S7 and the rear rail also get pin holes (blue), and S2 gets one for the datum square. The rear rail gets {len(M.inserts['RAIL'])} screw holes and 2 pin holes.",
      "The grid lines are also in this file, but they are engraved later, after surfacing (Step 17)."],
     ["Layer names start with the piece: S1_, S2_ ... S7_, RAIL_. To re-drill one replacement strip later, select only that strip's layers."]),
    ("BOTH", "Step 14 (2)", "Build the top job in VCarve", tp_table("ill_tp_top", "Six Pocket toolpaths, all with the 1/4\" end mill (mm)", tps_top(), [RANGE_NOTE]),
     ["VCarve Pro", "dxf/mm/02_TOP_strips_rail_holes_grid_mm.dxf", "pages G-code 4 and G-code 6"],
     [f"File > Open the DXF. Job Setup as in Step 9 (2): {MM(M.BED_W)} x {MM(M.D_TOTAL)} mm, Material Surface, bottom-left, your MDF thickness. Home / Start Position X {MM(M.DATUM_X,0)}, Y {MM(M.DATUM_Y,0)}, Z 10.",
      "Each row uses the same layer of every strip and the rail. Hide all layers, show only those (S1_CBORE, S2_CBORE ... RAIL_CBORE), press Ctrl+A, then make the Pocket toolpath with the row's numbers.",
      f"2 Screw holes: START depth {MM(M.CBORE_DEPTH)}, cut depth {MM(M.THK + M.THRU_OVER - M.CBORE_DEPTH)}. VCarve adds them. Never type {MM(M.THK + M.THRU_OVER)} as the cut depth here.",
      "0 Pin test: one click on a single S1 pin hole, same numbers as 3 Pin holes.",
      "Preview, then save six files with the Grbl (mm) post. Leave the GRID layers for Step 17."],
     [f"Why {MM(M.THK + M.THRU_OVER)} mm? Strip thickness plus {MM(M.THRU_OVER)} mm, because MDF is never exactly its nominal size. If yours is thicker than {MM(M.THK)} mm, use your thickness + {MM(M.THRU_OVER)} mm.",
      f"Under every screw hole is the empty {MM(M.INSERT_FLANGE_D)} mm recess, so the over-cut hits nothing: that is why the base inserts go in later (Step 15)."]),
    ("BOTH", "Step 14 (3)", "Run the top job", I("st_strips_all.png"),
     ["1/4\" centre-cutting end mill", "the six toolpath files", "one dowel pin"],
     ["Check every strip is clamped and no clamp sits where a hole will be drilled (compare with the top-view picture in Step 3).",
      "Home, then set up as in Steps 8 and 8 (2): G57, no X or Y zeroing, Z zero on top of a strip.",
      "Run 0 Pin test and try a dowel pin in the hole. It should push in by hand with no wobble. Too tight? Set Pocket Allowance to -0.025 in Pin test and 3 Pin holes (0.05 mm wider), Calculate, save and run the test again. Too loose: +0.025, and test on a different hole.",
      "Run the rest: 1 Counterbores, 2 Screw holes, 3 Pin holes, 4 Dog holes, 5 Clamp holes. Move a clamp between files if it is in the way, one at a time, so the strips never shift.",
      "Vacuum the chips out of the holes."],
     ["All holes go through the strip only. The matching holes in the base are already there.",
      "If a strip moves while its clamp is off, push it back against its spacers before the next file."]),
    ("BOTH", "Step 15", "Lift the strips, drive the base inserts", ill_insert_base(),
     [f"{sum(len(v) for v in M.inserts.values())} FLANGED inserts (with a lip)", "bolt about 40 mm long + nut, or an insert tool / hex key", "drill/driver or wrench"],
     ["Number every strip (S1-S7) and the rail in pencil and mark which end is the front. Unclamp, lift them off, leave the spacers in.",
      "Thread a nut onto the bolt, then thread an insert on after it. Tighten the nut down against the insert so they turn together.",
      f"Start the insert in one of the LARGER holes ({D(M.INSERT_D)}) by hand, keeping the bolt upright. Drive it in slowly until the lip sits down in the recess, below the surface of the MDF. Its lower end comes out about {(M.INSERT_LEN+M.INSERT_FLANGE_DEPTH-M.THK)*25.4:.0f} mm under the base: that is expected.",
      "Back the nut off a quarter turn and unscrew the bolt. The insert stays in.",
      f"Repeat for all {sum(len(v) for v in M.inserts.values())}. Leave the {len(M.holds)} SMALLER holes on the centre lines empty."],
     ["Look from two sides while you start each one: an insert that goes in crooked won't line up with its strip screw.",
      f"Measure the lip of your inserts before cutting: the recess is {MM(M.INSERT_FLANGE_D)} mm wide and {MM(M.INSERT_FLANGE_DEPTH)} mm deep. A lip left standing proud would hold the strip off the base.",
      "The base inserts go in now, not before the top job: the screw holes in Step 14 cut 1 mm into the empty recesses, where the inserts would have been in the way."]),
    ("BOTH", "Step 15 (2)", "Fit the clamp inserts, lay the strips back", ill_flip(),
     [f"{len(M.holds)} FLUSH 1/4-20 inserts, {M.HOLD_INSERT_LEN*25.4:.0f} mm or shorter", "insert tool, or a 1/4-20 bolt with two nuts locked together", "a 1/4-20 stud", "thin CA glue (optional)"],
     [f"Test first: drive one insert into an offcut of the same MDF, in a {MM(M.INSERT_D, 1)} mm hole. It must go in straight, take firm effort and not bulge the face.",
      "Turn a strip upside down on a flat bench. Its clamp-insert holes are the 5 small holes on the centre line, between the big dog holes.",
      "Optional: a few drops of thin CA in each hole, left 5 minutes, hardens the MDF so the threads hold better.",
      "Drive each insert square to the face until it sits flush to 0.5 mm below. Nothing may stick out: the strip must lie flat on the base.",
      "Thread a stud in by hand to check it runs freely. Turn the strip back and lay it in its place, front flush, tight against the spacers. Repeat for each strip."],
     ["Inserts put in from below can't pull out: the clamp pulls them deeper into the wood. A stud that binds means a crooked insert: back it out and drive it again."]),
    ("BOTH", "Step 16", "Screw the strips down", ill_screw(),
     ["1/4-20 x 5/8\" low-head socket screws", "the hex key that fits them"],
     [f"Check one screw first: the head ({MM(M.HEAD_D, 1)} mm) must drop into a counterbore ({MM(M.CBORE_D, 1)} mm) without touching the sides, and sit below the top.",
      "Screw each strip and the rear rail down through the counterbored holes into the base inserts. Start every screw in a strip by hand before tightening any.",
      "Snug, not tight: MDF crushes.",
      "Pull the spacers out."],
     [f"Head won't drop in? The counterbores were cut smaller than {MM(M.CBORE_D, 1)} mm. Clamp the strips in place, correct the tool diameter in 1 Counterbores, Calculate, save and run only that file.",
      "A screw that won't start: the strip has shifted. Loosen the others, nudge the strip against its spacer and try again."]),
    ("BOTH", "Step 17", "Skim the top flat", ill_surface("top"),
     ["surfacing bit", "the gcode/surface_TOP_strips_rail file for that bit", "pencil"],
     ["Take out all dogs, pins, clamps and spacers. Check every strip screw is down in its counterbore.",
      "Scribble pencil lines over all the strips and the rear rail.",
      "Fit the surfacing bit and home. Set up as in Steps 8 and 8 (2): G57, no X or Y zeroing, Z zero on the highest point of the top.",
      f"Run gcode/surface_TOP_strips_rail_{M.bit_tag(M.SURF_BITS[0])}.gcode. Each run takes {M.SURF_TOP_DEPTH*25.4:.1f} mm ({M.SURF_TOP_DEPTH:.3f}\") off.",
      "Pencil left anywhere? Lower Z0 by 0.3 mm and run it again, until every line is gone."],
     ["The strips and the rear rail end up in one flat plane, parallel to the machine's own travel. The filler behind sits lower, so 8 ft sheets slide straight over it.",
      f"The screw heads are {D(M.CBORE_DEPTH - M.HEAD_H)} down, far below the cut."]
     + ([f"The bit can't reach the outer {M.edge_bands()[0]*25.4:.0f} mm of S1 or {M.edge_bands()[1]*25.4:.0f} mm of S7, so a small ledge is left there. Sand or plane it flush after each skim."] if M.edge_rabbet() else [])),
    ("BOTH", "Step 17 (2)", "Engrave the grid", ill_grid(),
     ["60 degree V-bit, 1/4\" shank", "touch plate", "gcode/engrave_GRID_60deg_vbit.gcode", "vacuum"],
     ["Do it straight after the skim (Step 17). Take out every dog, pin, stud and clamp: the lines run right across the top.",
      "Fit the V-bit and home. Choose G57 in the Workspace menu. Don't zero X or Y: the file uses the stored G57 zero.",
      "Zero Z only, on the skimmed top, with the touch plate (Probe > Z). Probe slowly: a V-bit tip chips easily.",
      f"Load engrave_GRID_60deg_vbit.gcode. Click Outline: the bit should trace a 1200 mm square, its back edge on the rear rail. Then Start. It runs about {round(M.write_grid_gcode()[4] / 5) * 5} minutes at {M.GRID_RPM} rpm.",
      "When it ends, vacuum the lines clean. A wipe of sanding sealer keeps them crisp."],
     [f"A 1 mm deep border goes round first, then {len(M.grid_lines())} lines inside it, each one cut from border to border over holes and slot gaps. Measured from the DATUM, so you read G54 positions straight off the board.",
      "The next skim removes the grid: run this file again after every skim."]),
    ("BOTH", "Step 17 (3)", "The grid in VCarve instead (optional)", ill_vcarve_grid(),
     ["VCarve + your top job from Step 14 (2)", "60 degree V-bit"],
     ["Skip this page if you ran the ready-made file in Step 17 (2): it cuts the same grid.",
      "Open the top job you made in Step 14 (2): the grid is already in it. Hide every layer except the two GRID layers.",
      f"Toolpath 1: right-click {M.GRID_MINOR_L} > Select Layer Vectors. Click the PROFILE Toolpath icon (not V-Carve). Start 0, Cut {M.GRID_DEPTH[0]:g}, Tool = 60 degree V-bit, Machine Vectors = On, no tabs. Name it Grid minor, Calculate.",
      f"Toolpath 2: click an empty spot, then the same with {M.GRID_MAJOR_L} and Cut {M.GRID_DEPTH[1]:g}. Name it Grid major, Calculate. The border is on this layer.",
      "Both use the same bit. Save each with the Grbl (mm) post and run them as in Step 17 (2): G57, Z zeroed on the top."],
     ["Why not V-Carve? It fills closed shapes such as letters and works out the depth from their width. Grid lines have no width: Profile, On, follows the line at the depth you type.", f"Check in gSender: both files {rng('Grid minor').split(', lowest')[0]}; lowest Z {M.GRID_DEPTH[0]:g} (minor) and {M.GRID_DEPTH[1]:g} (major) below zero."]),
    ("BOTH", "Step 18", "Datum square: set up the job in VCarve", ill_sq_job(),
     [f"3/4\" offcut at least {frac(M.SQ_JOB)}\" ({MM(M.SQ_JOB, 0)} mm) square", "calipers", "VCarve + dxf/mm/03_DATUM_SQUARE_mm.dxf"],
     ["Measure the offcut's thickness with calipers and write it down.",
      "In VCarve: File > Open > dxf/mm/03_DATUM_SQUARE_mm.dxf. The Job Setup form opens on the left.",
      "Fill it in as in the picture and press OK. You see an L with 4 circles inside a square.",
      "Menu Toolpaths > Show Toolpaths Tab. In the Material Setup box at the top press Set.... Enter: Clearance (Z1) 5 mm, Home / Start Position X 0, Y 0, Z gap 10 mm. OK.",
      "File > Save As: Datum square.crv."],
     ["Machine Bed is the better choice here: the bit always stops 0.25 mm into the spoilboard, even if the thickness is a little off. Use Material Surface only if there is no flat, clear spot beside the offcut for the touch plate."]),
    ("BOTH", "Step 18 (2)", "Toolpath 1: the pin holes", ill_sq_pins(),
     ["the VCarve job from the last page"],
     ["Click the Layers tab. Right-click SQUARE_PIN_HOLES > Select Layer Vectors. The 4 circles turn dashed magenta, the L does not.",
      "In the Toolpaths tab click the Pocket Toolpath icon.",
      "Fill in the form as in the picture, then click Calculate, then Close.",
      "Click an empty spot in the 2D view so nothing is selected."],
     ["Why Pocket and not Drill? The holes are 9.6 mm wide and the bit 6.35 mm, so it has to circle inside them."]),
    ("BOTH", "Step 18 (3)", "Toolpath 2: the outline", ill_sq_outline(),
     ["the same VCarve job"],
     ["Layers tab: right-click SQUARE_PROFILE_OUTSIDE > Select Layer Vectors. Now only the L is dashed magenta.",
      "Click the 2D Profile Toolpath icon.",
      "Fill in the form as in the picture. Don't press Calculate yet: the tabs come first, on the next page."],
     ["REF_STOCK_OUTLINE is only the edge of the offcut. Never make a toolpath from it."]),
    ("BOTH", "Step 18 (4)", "Place the tabs, calculate, preview", ill_sq_tabs(),
     ["the same VCarve job, outline form still open"],
     ["In the outline form click Edit Tabs. Click the L's line at the 4 red places: two on the LEFT outer edge, two on the FRONT outer edge. A T marks each tab. Click a wrong one again to remove it. Close the tab form.",
      "Click Calculate. A depth warning is normal here too: OK. Close.",
      "Preview All Toolpaths. You must see: 4 round holes right through, a groove all around the L, a round pocket in the inside corner, and 4 tabs.",
      "Something wrong? Double-click that toolpath in the list, correct it, Calculate again."],
     ["No round pocket in the preview? The tool's diameter is set too big: it must be 7 mm or less to get in."]),
    ("BOTH", "Step 18 (5)", "Save the two G-code files", ill_sq_check(),
     ["the same VCarve job"],
     ["Close the preview. In the toolpath list tick ONLY Square pins. Click the Save Toolpath icon (the diskette).",
      "Post Processor = Grbl (mm) (*.gcode). Leave Visible toolpaths to one file unticked. Save Toolpath(s)..., into the gcode folder.",
      "Untick Square pins, tick ONLY Square outline, and save it the same way.",
      "You now have two files. Load each one in gSender and compare it with the table.",
      "Go on with Step 18 (6) if you chose Machine Bed, or Step 18 (7) if you chose Material Surface."],
     ["Lowest Z tells the two kinds apart: about 0 = BOTTOM, about -20 = TOP.",
      "Switching to the other way later? Change Z Zero Position in Job Setup, open and Calculate both toolpaths again, rename them, save again."]),
    ("BOTH", "Step 18 (6)", "Cut it, zero on the spoilboard (BOTTOM)", ill_sq_zero(True),
     ["1/4\" end mill", "touch plate", "screws", "the two BOTTOM files"],
     ["Vacuum the spoilboard and the offcut's underside: a chip under it lifts it. Screw the offcut down flat through the waste, at the 4 places shown in Step 18 (4), heads sunk flush. Leave room for the touch plate beside it.",
      "Choose G55 in gSender. Jog to the offcut's front-left corner and zero X and Y there.",
      "Raise Z and jog beside the offcut. Lay the touch plate flat on a strip, not over a slot or a hole. Probe > Z only. Take the plate away.",
      "Raise Z before moving sideways: the bit is now LOWER than the offcut's top. Type  G55 , then  G21 G90 G0 Z40 .",
      f"Check: jog over the offcut and type  G90 G0 Z{_t + 5:.1f} . The tip must stop about 5 mm above the offcut. Then  G90 G0 Z40  again.",
      "Load Square pins BOTTOM, compare the Z values with the picture, type  G55 , Start. Then the same with Square outline BOTTOM. Cut the tabs and sand them flush."],
     ["Never run a TOP file with this zero: it would cut about 20 mm into the spoilboard.",
      f"Check in gSender: {sq_xy()} for both files together. Go back to G54 when you are done."]),
    ("BOTH", "Step 18 (7)", "Or cut it, zero on the offcut (TOP)", ill_sq_zero(False),
     ["1/4\" end mill", "touch plate", "screws", "the two TOP files"],
     ["Skip this page if you used BOTTOM.",
      "Clean both faces. Screw the offcut down flat through the waste, at the 4 places shown in Step 18 (4), heads sunk flush.",
      "Choose G55 in gSender. Jog to the offcut's front-left corner and zero X and Y there.",
      "Lay the touch plate flat on the offcut. Probe > Z only. Take the plate away. Type  G55 , then  G21 G90 G0 Z20 .",
      "Check: jog over the offcut and type  G90 G0 Z5 . The tip must stop about 5 mm above it. Then  G90 G0 Z20  again.",
      "Load Square pins TOP, compare the Z values with the picture, type  G55 , Start. Then the same with Square outline TOP. Cut the tabs and sand them flush."],
     ["Here the thickness in Job Setup matters: 0.5 mm too much cuts 0.75 mm into the spoilboard, 0.5 mm too little does not cut through.",
      f"Check in gSender: {sq_xy()} for both files together. Go back to G54 when you are done.",
      "A BOTTOM file run with this zero only scratches the offcut, 0.25 mm deep."]),
    ("BOTH", "Step 18 (8)", "Use the datum square", ill_square(),
     ["4 dowel pins"],
     ["Push the 4 dowel pins through the square into the 4 pin holes at the front-left of strip S1. The square's inside corner now sits exactly on the DATUM.",
      "Every job: push the workpiece into the corner against both inside edges and clamp it.",
      "In VCarve set the job's XY datum to bottom-left. Set Safe Z and the start position as in Step 18 (9). In gSender choose G54 and zero Z. That's all: X and Y are already right.",
      "Lift the square off its pins when you need the whole bed."],
     ["Test it once: cut a 100 mm square outline at X25 Y25 in a scrap pushed into the corner. Its edges should be 25 mm from the scrap's edges.",
      "Any bit works with the square, but keep it off the green L and its pins. Cutting a part out: draw it at least 8 mm inside the workpiece's left and front edges for a 1/4\" bit, 14 mm for a 1/2\" bit (bit diameter + a little).",
      "Cutting closer than that, or surfacing right over those two edges? Clamp the work, then lift the square and its pins off before Start. The zero stays."]),
    ("BOTH", "Step 18 (9)", "Keep the bit off the datum square", ill_sq_clear(),
     [],
     [f"Safe Z: in VCarve, Material Setup > Set..., give Clearance (Z1) the number from the table. Z1 counts from the top of the workpiece, wherever Z0 is. Taller clamps? {MM(5/25.4)} mm above the tallest clamp instead.",
      "Start position: in the same window enter X 50, Y 50 instead of X 0, Y 0, and a Z gap at least as big as Z1. X0 Y0 is the corner of the square itself: half of the bit would stand over it.",
      f"Side distance: the square fills X {MM(M.SQUARE_IN - M.DATUM_X, 0)} to {MM(M.SQUARE_LEG - M.DATUM_X, 0)}, Y {MM(M.SQUARE_IN - M.DATUM_Y, 0)} to 0 along the front, and the same turned along the left (G54). Below its top the bit's centre must stay more than half a bit from it: over X 3.2, Y 3.2 for a 1/4\" bit, over 6.4 for a 1/2\" bit.",
      "Bit length: when you cut deep close to the square, let the bit stick out at least 25 mm, or the collet nut comes down on it. Pins must not stand above the square.",
      "Before Start: lift the bit well up before Outline, then check that the smallest X and Y in gSender's file info are above those values.",
      "Not enough room? Clamp the work, lift the square and pins off, then Start. Always take it off for surfacing."],
     ["Calculate and save all toolpaths again after changing Safe Z or the start position."]),
    ("BOTH", "Step 19", "Full 4x8 sheet - pass 1", ill_sheet(1),
     ["2 roller stands", "dowel pins", "screws or plastic brads"],
     [f"Once only: select G57, type  G21 , then  G0 X{MM(M.DATUM_X, 1)} Y{MM(M.REG_ROWS[0], 1)} , then  G10 L20 P3 X0 Y0. That saves the sheet origin as G56.",
      "Remove the datum square. Put pins in the 3 edge-stop holes on the left and in the 2 end-stop holes in the rear rail (the orange dots).",
      "Slide the sheet in from the front with its long edge against the left pins, and push it back until its far end touches an end-stop pin. The near half rests on a roller stand.",
      "Fasten it in the waste margins, then pull the two end-stop pins. In G56 cut the two pin holes first, push pins through them into the board, then cut the rest of TILE 2 (the far half of your drawing)."],
     [f"In VCarve Pro: job 1219.2 x 2438.4 mm (48 x 96\"), Toolpaths > Tiling, tile height {MM(M.SHIFT)} mm. Draw the two {MM(M.PIN_D)} mm pin holes at X {MM(M.REG_X[0]-M.DATUM_X)} and {MM(M.REG_X[1]-M.DATUM_X)}, Y {MM(M.SHIFT)}. Keep parts 32 mm (1 1/4\") away from the long edges.",
      f"The long edge sets the angle: a sheet end that is not square touches only one end pin, which is fine. The far end is now Y {MM(2 * M.SHIFT)} of your drawing."]),
    ("BOTH", "Step 20", "Full 4x8 sheet - pass 2", ill_sheet(2),
     [], ["Pull the two blue pins (the left edge-stop pins can stay) and slide the sheet straight back until the holes line up with the rear row.",
      f"Drop the pins in. The sheet is now exactly {frac(M.SHIFT)}\" ({M.SHIFT*25.4:.0f} mm) further back.",
      "Fasten it and cut TILE 1 (the near half of your drawing), still in G56."],
     ["No stop pins are needed at the front for this pass: the two blue pins sit in holes the machine cut itself, so they place the sheet more exactly than any edge could.",
      "Nothing at the back of the machine may stand higher than the board surface (end-stop pins out!), and keep 4 ft (1.2 m) clear behind it."]),
    ("BOTH", "Step 21", "Replace a worn strip", ill_replace(),
     [], [f"Replace a strip when about 3 mm (1/8\") is left above the screw heads. With low-head screws that is after about {D(M.CBORE_DEPTH - M.HEAD_H - M.WEAR_MIN)} of surfacing.",
      "Cut the new one by hand (12H) or on the machine (12M), then repeat Steps 13-17 for that strip only (no base inserts: they stay in)."],
     ["The base, tracks, datum and grid positions never change."]),
    ("BOTH", "Step 22", "Hold your work down", ill_holddown(),
     ["T-track clamps", "bench dogs", "1/4-20 studs + knobs"],
     ["A  T-track clamps: slide a T-bolt into a track from the front, bring the stud up through the slot gap, and clamp over the edge of the work. Put a block the same height as the work under the back of the clamp.",
      "B  Bench dogs: two dogs in one strip make a straight fence, a third in the next strip makes an end stop. Push the work against them and clamp it.",
      "C  Clamp inserts: a 1/4-20 stud in a gold insert in a strip, with a clamp bar over it. Step by step on the next page.",
      "Thin or small parts: double-sided tape, or blue tape and CA glue, straight onto the strips. Screws or plastic brads into the strips are fine too: the strips are sacrificial."],
     ["Before every job, check in the preview that no toolpath crosses a clamp, a dog or a stud.",
      "T-bolt studs must be 19 mm (3/4\") longer than on a bare track, because the strip sits on top of it.",
      "Take dogs, pins and studs out before surfacing.",
      "Want to make your own? Clamps_Guide.pdf has cam clamps, clamp bars, wedges and packers, cut from one 342 x 514 mm sheet."]),
    ("BOTH", "Step 22 (2)", "Clamping with the strip inserts", ill_clamp_insert(),
     ["1/4-20 stud (work thickness + about 45 mm)", "clamp bar + step block", "washer + star knob"],
     [f"Pick the inserts nearest the work. They are on each strip's centre line at Y = " + ", ".join(f"{y*25.4 - M.DATUM_Y*25.4:.0f}" for y in M.HOLD_ROWS) + " mm in G54 (from the datum), on X = " + ", ".join(f"{M.strip_cx(k)*25.4 - M.DATUM_X*25.4:.0f}" for k in range(M.N_STR)) + " mm.",
      f"Thread the stud in by hand at least {M.STUD_MIN_TURNS} full turns. Never force it: if it stops hard it has reached the bottom of the relief hole, so back it out one turn, or it pushes the strip up.",
      "Slip the bar's slot over the stud. Nose 10-15 mm onto the work, heel on the step block at the work's height or a step higher.",
      "Slide the bar so the stud is as close to the work as it can be, then add the washer and star knob. Hand tight only: the insert sits in MDF.",
      "Use two or more clamps, on opposite sides of the work."],
     ["Clamps stand well above the work. In VCarve set Safe Z (Material Setup) higher than the tallest clamp, and check the gSender Outline clears every clamp.",
      "Vacuum chips out of the inserts before you surface, so studs thread in cleanly afterwards."]),
    ("BOTH", "Optional", "A Z floor just above the T-tracks", P("track_section.png"),
     ["your longest bit", "a slip of paper"],
     ["Home the machine. In the gSender console send $$ and check $20=1 (soft limits on). Write down your $132 value (Z travel in mm) so you can put it back.",
      "Fit your LONGEST bit. Jog over a slot gap and lower Z slowly until the tip just pinches a slip of paper on top of a T-track.",
      "Read the MACHINE Z position (MPos, not the work position). It is a negative number, for example -118.4.",
      "Send $132= that distance less 0.5 mm, without the minus sign: for example $132=117.9. The controller now refuses any move that takes the spindle lower."],
     ["The limit follows the spindle, not the tip of the bit. A LONGER bit can still reach the track: redo this when you fit one. A shorter bit stops higher by the difference in length.",
      "A job that tries to go below the floor stops with a soft-limit alarm; a jog is simply refused. Tool-length offsets are not taken into account.",
      f"The tracks sit {D(M.THK)} below the work surface and a normal through-cut goes only 0.2-0.5 mm into the strips, so this is a backstop against a wrong Z zero, not a substitute for zeroing carefully."]),
    ("BOTH", "Reference", "Bed size and cutting limits", P("layout_top.png"),
     [], LIM[:6],
     ["X is left-right, Y is front-back. Travel lengths are this machine's controller settings ($130, $131); where the travel sits on the bed is the red dashed box, measured in Step 7."]),
    ("BOTH", "Reference (2)", "Limits - sheets, surfacing and height", P("track_section.png"),
     [], LIM[6:], []),
    ]

TAGC = {"BOTH": "#555", "HAND": "#1f6f3a", "MACHINE": "#7a3d00"}
TAGT = {"BOTH": "both routes", "HAND": "BY HAND route", "MACHINE": "MACHINE route"}

def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def build_pdf(st):
    from PIL import Image
    PW, PH, Mg = 816, 1056, 48
    files = []
    # cover
    cov = [T(Mg, 120, "AltMill MK2 4x4", 34, weight="bold"), T(Mg, 170, "T-Track Spoilboard", 34, weight="bold"),
           T(Mg, 215, "Step-by-step build guide - by hand or on the machine", 20, fill="#555")]
    img = os.path.join(HERE, "images", "preview_iso.png")
    cov.append(f'<image x="{Mg}" y="250" width="{PW-2*Mg}" height="460" preserveAspectRatio="xMidYMid meet" href="data:image/png;base64,{M.b64(img)}"/>')
    y = 760
    for s in ["Sizes are written in millimetres, inches in brackets. All commands and VCarve settings are in mm.", "Green steps = BY HAND route.  Brown steps = MACHINE route.  Grey = both.",
              "Making the G-code has its own chapter: pages G-code 1 to G-code 9.", "Blue numbers like [#4] are items in the shopping list on the last pages. Click one to open its product link.",
              "Background and every DXF layer: AltMill_Spoilboard.pdf and VCarve_Pro_setup.md."]:
        for l in M.wrap(s, PW - 2 * Mg, 16): cov.append(T(Mg, y, l, 16)); y += 26
    pages = ["".join(cov)]
    ent = [(f"{num}  -  {title}" + ("" if tag == "BOTH" else f"   ({TAGT[tag]})"), i + 3, 0) for i, (tag, num, title, *_) in enumerate(st)]
    shop = M.shopping_svg(PW, PH, Mg)
    ent.append(("Shopping list", len(st) + 3, 0))
    toc, links = M.contents_page(ent, PW, Mg, "Contents", dy=min(27, 850 / len(ent)), fs=15 if len(ent) < 33 else 12.5 if len(ent) < 50 else 11)
    pages.append(toc)
    def textblock(y, tag, need, do, tips):
        b = []; lk = []
        def TR(x, y, l, fs):
            sv, k = M.ref_line(x, y, l, fs); lk.extend(k); return sv
        need = M.add_refs(", ".join(need), set()); seen = set()
        do = [M.add_refs(d, seen) for d in do]; tips = [M.add_refs(t, seen) for t in tips]
        if need:
            b.append(T(Mg, y, "You'll need:", 16, weight="bold")); y += 22
            for l in M.wrap(need, PW - 2 * Mg - 14, 15): b.append(TR(Mg + 14, y, l, 15)); y += 20
            y += 8
        for i, d in enumerate(do):
            b.append(f'<circle cx="{Mg+12}" cy="{y-6}" r="12" fill="{TAGC[tag]}"/>' + T(Mg + 12, y - 1, str(i + 1), 14, "middle", "bold", "#fff"))
            for l in M.wrap(d, PW - 2 * Mg - 34, 16): b.append(TR(Mg + 34, y, l, 16)); y += 22
            y += 8
        for tip in tips:
            ls = M.wrap("TIP: " + tip, PW - 2 * Mg - 24, 15)
            b.append(R(Mg, y - 16, PW - 2 * Mg, 22 * len(ls) + 12, "#fff7d6", "#e0c060", 1, 'rx="6"'))
            for l in ls: b.append(TR(Mg + 12, y + 2, l, 15)); y += 22
            y += 16
        return b, y - 16, lk
    ref_links = []
    for tag, num, title, img, need, do, tips in st:
        head = f"{num}  -  {title}"
        hs = min(26, 26 * (PW - 2 * Mg) / M.text_w(head, 26, True))
        b = [R(0, 0, PW, 70, TAGC[tag], "none", 0), T(Mg, 40, head, round(hs, 1), weight="bold", fill="#fff"),
             T(PW - Mg, 62, TAGT[tag], 12, "end", fill="#fff")]
        y = 120
        if img:
            room = PH - 50 - textblock(0, tag, need, do, tips)[1] - 126           # height left for the picture
            w, h = Image.open(img).size
            sc = min((PW - 2 * Mg) / w, min({"Step 20": 600}.get(num, 520 if num.startswith("G-code") else 440), room) / h); iw, ih = w * sc, h * sc
            if ih < min(230, h * (PW - 2 * Mg) / w * 0.75): print(f"SMALL PICTURE {num}: {iw:.0f} x {ih:.0f}")
            b.append(f'<image x="{(PW-iw)/2:.0f}" y="90" width="{iw:.0f}" height="{ih:.0f}" href="data:image/png;base64,{M.b64(img)}"/>')
            y = 90 + ih + 36
        body, end, lk = textblock(y, tag, need, do, tips); b += body
        ref_links += [(len(pages) + 1, r, u) for r, u in lk]
        if end > PH - 44: print(f"OVERFLOW {num}: text ends {end - (PH - 44):.0f} px too low")
        b.append(T(PW - Mg, PH - 24, "AltMill spoilboard build guide", 10, "end", fill="#888"))
        pages.append("".join(b))
    url_links = []
    for body, lk in shop:
        url_links += [(len(pages) + 1, r, u) for r, u in lk]; pages.append(body)
    for i, p in enumerate(pages):
        fn = os.path.join(HERE, "docs", f"_g{i:02d}.svg")
        num = "" if i == 0 else T(PW / 2, PH - 24, f"page {i+1} of {len(pages)}", 11, "middle", fill="#666")
        open(fn, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{PW}" height="{PH}" font-family="DejaVu Sans"><rect width="100%" height="100%" fill="#fff"/>{p}{num}</svg>')
        files.append(fn)
    out = os.path.join(HERE, "docs", "Build_Guide.pdf")
    subprocess.run(["rsvg-convert", "-f", "pdf", "-o", out] + files, check=True)
    for f in files: os.remove(f)
    M.add_menu(out, [("Cover", 1), ("Contents", 2)] + [(t, pg) for t, pg, _ in ent], [(2, r, pg) for r, pg in links] + ref_links + url_links)
    return out

def build_md(st):
    o = ["# AltMill MK2 4x4 T-Track Spoilboard - Step-by-step build guide", "",
         "Millimetres first, inches in brackets. Steps marked **BY HAND** or **MACHINE** belong to one route; all others are for both.", "",
         "![finished](../images/preview_iso.png)", ""]
    for tag, num, title, img, need, do, tips in st:
        o += [f"## {num} - {title}" + ("" if tag == "BOTH" else f"  ({TAGT[tag]})"), ""]
        if img: o += [f"![{title}]({os.path.relpath(img, os.path.join(HERE, 'docs'))})", ""]
        seen = set()
        do = [M.add_refs(d, seen, md=True) for d in do]; tips = [M.add_refs(t, seen, md=True) for t in tips]
        if need: o += [f"**You'll need:** {M.add_refs(', '.join(need), set(), md=True)}", ""]
        o += [f"{i+1}. {d}" for i, d in enumerate(do)] + [""]
        o += [f"> **Tip:** {t}" for t in tips] + ([""] if tips else [])
    o += ["## Shopping list", "", M.LINK_NOTE, "", M.ON_HAND, "", "| # | Item | Qty | Notes | Amazon |", "|---|---|---|---|---|"]
    o += [f"| | **{it}** | | | |" if q is None else f"| {M.ITEM_NO[s]} | {it} | {q} | {n} | {M.buy(s)} |" for it, q, n, s in M.SHOP]
    open(os.path.join(HERE, "docs", "Build_Guide.md"), "w").write("\n".join(o) + "\n")

if __name__ == "__main__":
    st = steps()
    build_md(st)
    print("PDF:", build_pdf(st))
