#!/usr/bin/env python3
"""Writes docs/Workspaces_Guide.pdf: page 1 = quick reference to print, then the detailed explanation.
All numbers come from make_spoilboard.py. Run it after make_spoilboard.py."""
import math, os, subprocess
import make_spoilboard as M
import make_guide as G
from make_guide import T, R, L, arrow, svg, table

k = 25.4
PW, PH, Mg = 816, 1056, 48
RED, BLUE, PURPLE, GREEN = "#c0392b", "#1f4e99", "#7b3fa0", "#2e7d1e"
g54 = M.G54_MACHINE_MM[:2]
g57 = (g54[0] - M.DATUM_X * k, g54[1] - M.DATUM_Y * k)
g56 = (g54[0], g57[1] + M.REG_ROWS[0] * k)
P = lambda v: f"X{v[0]:.3f} Y{v[1]:.3f}"
SET54, SET57, SET56 = f"G10 L2 P1 {P(g54)}", f"G10 L2 P4 {P(g57)}", f"G10 L2 P3 {P(g56)}"
def reach(o):
    """whole mm that are surely inside the travel, seen from zero o (machine mm)"""
    x0, x1 = -o[0] + M.REACH_X0 * k + g57[0], -o[0] + M.REACH_X1 * k + g57[0]
    y0, y1 = -o[1] + M.REACH_Y0 * k + g57[1], -o[1] + M.REACH_Y1 * k + g57[1]
    return f"X {math.ceil(x0 - .01)} to {math.floor(x1 + .01)}", f"Y {math.ceil(y0 - .01)} to {math.floor(y1 + .01)}"
mono = lambda x, y, s, size=15, fill="#111", w="bold": f'<text x="{x}" y="{y}" font-family="DejaVu Sans Mono" font-size="{size}" font-weight="{w}" fill="{fill}">{s}</text>'

def bed(ox, oy, s, small=False):
    """the base from above with machine zero and the three fixed zeros; returns svg and the X/Y functions (G57 mm)"""
    W, D = M.BED_W * k, M.D_TOTAL * k
    X = lambda x: ox + x * s; Y = lambda y: oy + (D - y) * s
    b = [R(X(0), Y(D), W * s, D * s, G.BASEC, "#5a4029", 2, 'fill-opacity="0.35"')]
    b.append(f'<rect x="{X(M.REACH_X0*k):.1f}" y="{Y(M.REACH_Y1*k):.1f}" width="{M.TRAVEL_X*k*s:.1f}" height="{M.TRAVEL_Y*k*s:.1f}" fill="#fff" fill-opacity="0.45" stroke="#555" stroke-width="1.5" stroke-dasharray="7 5"/>')
    return b, X, Y

def ill_machine():
    s = 0.33; b, X, Y = bed(60, 70, s)
    b.insert(0, T(20, 34, "One fixed zero for the machine, several movable zeros for you", 21, weight="bold"))
    mx, my = X(-g57[0]), Y(-g57[1])
    for o, col in ((g54, RED), (g57, BLUE)):
        px, py = X(o[0] - g57[0]), Y(o[1] - g57[1])
        b.append(L(mx, my, px, py, col, 2, "6 4")); b.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="7" fill="{col}" stroke="#fff" stroke-width="2"/>')
    b.append(f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="8" fill="#111" stroke="#fff" stroke-width="2"/>')
    b.append(T(mx + 16, my + 24, "MACHINE ZERO", 15, weight="bold")); b.append(T(mx + 16, my + 43, "found by homing: rear left", 13.5))
    b.append(T(X(130), Y(95), "G54  the DATUM", 15, weight="bold", fill=RED)); b.append(T(X(0), Y(0) + 24, "G57  the base corner", 15, weight="bold", fill=BLUE))
    b.append(T(X(M.BED_W * k) - 8, Y(0) + 24, "FRONT", 14, "end", "bold", "#5a4029")); b.append(T(X(660), Y(600), "dashed = where the spindle can go", 13.5, "middle", fill="#444"))
    x = 540
    b.append(T(x, 100, "What the controller must have stored", 17, weight="bold"))
    b.append(R(x, 114, 400, 100, "#15181d", "#000", 1, 'rx="6"'))
    b.append(mono(x + 14, 142, f"[G54:{g54[0]:.3f},{g54[1]:.3f},...]", 15, "#ff9a8a")); b.append(mono(x + 14, 198, f"[G57:{g57[0]:.3f},{g57[1]:.3f},...]", 15, "#8fc3ff")); b.append(mono(x + 14, 170, f"[G56:{g56[0]:.3f},{g56[1]:.3f},...]", 15, "#d9a8ff"))
    y = 246
    for t in ("Each line = where that zero lies, counted in mm", "from MACHINE ZERO: X, then Y, then Z.", "", "Y is negative because machine zero is at the", "back and everything else is in front of it.", "", "G54 minus G57 = 50 mm in X and in Y:", "the datum is 50 mm in from the base's edges."):
        b.append(T(x, y, t, 15)); y += 23 if t else 10
    return svg("ws_machine", 960, int(Y(0) + 40), "".join(b))

def ill_which():
    r = lambda o: "\n".join(reach(o))
    return table("ws_which", "Which workspace for which job", [("Job", 20), ("Choose", 385), ("X and Y", 480), ("Z zero on", 720)],
        [("Everyday work: piece pushed\ninto the datum square", "G54", "already right: don't touch", "the workpiece, or the\nspoilboard (see part 5)"),
         ("Skim the base or the top strips", "G57", "already right: don't touch", "the surface you skim"),
         ("Base job, top job, grid", "G57", "already right: don't touch", "the base / top surface"),
         ("Full 4x8 sheet in two passes", "G56", "already right, once it is set", "the sheet"),
         ("A piece that is not against the\nsquare: offcut, odd shape, strip\nblank, the datum square itself", "G55", "zero X and Y on the piece", "the piece, or the\nspoilboard"),
         ("Two or three pieces set up at\nthe same time", "G55, G58,\nG59", "one zero per piece", "each piece")],
        ["G59.3 is already in use on this machine (a spot at the front right). Leave it, G28 and G30 alone."], bold=(0, 1))

def ill_z():
    return table("ws_z", "What happens to your zeros", [("When this happens", 20), ("X and Y zero", 355), ("Z zero", 640)],
        [("You change the bit", "stays right", "WRONG in every workspace:\nzero Z again"),
         ("Another workpiece thickness", "stays right", "wrong if it was on the workpiece"),
         ("You skim the spoilboard", "stays right", "wrong if it was on the spoilboard"),
         ("You choose another workspace", "that workspace's own X and Y", "that workspace's own Z"),
         ("Job ends, reset or alarm", "stored, but you are back in G54", "the same"),
         ("Power off", "stored: right again after homing", "right after homing, if the same\nbit is still in at the same height"),
         ("Machine lost steps or hit something", "wrong until you home", "wrong until you home"),
         ("A homing sensor was moved", "WRONG: set the datum again\n(Build Guide Step 7 (2))", "zero Z again")])

def ill_set():
    return table("ws_set", "Two kinds of command that change a zero", [("Command", 20), ("What it says", 400)],
        [("G10 L20 P1 X0 Y0", "\"The spot under the bit is X0 Y0 of G54.\"  P1 = G54"),
         ("G10 L20 P2 X0 Y0", "\"The spot under the bit is X0 Y0 of G55.\"  P2 = G55"),
         ("G10 L20 P2 Z0", "\"The tip is at Z0 of G55.\"  X and Y are not changed"),
         (SET54, "\"G54's zero lies at this machine position.\"\nThe bit can be anywhere"),
         ("P numbers", "P1 = G54, P2 = G55, P3 = G56, P4 = G57, P5 = G58, P6 = G59")],
        ["L20 = measured from where the bit is now.   L2 = typed as machine numbers.   Both work whichever workspace is selected.", "Neither moves the machine. Type G21 first, so the numbers are read as mm."])

def ill_cmd():
    return table("ws_cmd", "Console commands you may need", [("Type", 20), ("What it does", 420)],
        [("$H", "home the machine"), ("$#", "list every stored zero, to check them"), ("G21", "read the numbers I type as mm"),
         ("G54, G55, G56 or G57", "choose that workspace. Nothing moves"),
         ("G53 G0 Z-5", "lift the bit almost to the top. Safe in every workspace"),
         ("G90 G0 X0 Y0", "go to the zero of the chosen workspace. Lift Z first"),
         (f"G53 G0 {P(g54)}", "go over the datum, whatever is chosen. Lift Z first"),
         (SET54, "put G54 back on the datum"), (SET56, "put G56 on the sheet origin"), (SET57, "put G57 back on the base corner")],
        ["Home first, and type G21 before any line with numbers in it. The three G10 lines change X and Y only, never Z."])

def ill_trouble():
    r54, r57 = reach(g54), reach(g57)
    return table("ws_trouble", "When something looks wrong", [("What you see", 20), ("Most likely", 350), ("Do this", 640)],
        [("Everything is 50 mm off", "G54 and G57 mixed up", "choose the right one, start again"),
         ("Alarm 2 at Start (soft limit)", "wrong workspace, or Z was zeroed\nin another workspace", "Unlock, choose the workspace,\nzero Z in it"),
         ("Alarm 2 later in the job", "the drawing is bigger than the reach\nor starts at the wrong corner", "compare with the limits below"),
         ("Bit starts far too high or low", "Z belongs to another workspace,\nor the bit was changed", "stop, zero Z again"),
         ("G54 is no longer on the datum", "Zero X/Y pressed while in G54", "Restore spoilboard zeros macro,\nor the G10 line in part 8"),
         ("G56 goes to the rear left corner", "G56 was never set (0, 0 in $#)", "type the G56 line in part 8"),
         ("Every position is off by the same\nstrange amount", "not homed, or steps lost", "home, then check $#")],
        [f"Limits for the bit's centre. G54: {r54[0]}, {r54[1]}.  G56: {', '.join(reach(g56))}.  G57: {r57[0]}, {r57[1]}."])

def pages():
    return [
    ("1", "What a workspace is", ill_machine(),
     ["Homing gives the machine one fixed zero: MACHINE ZERO, at the rear left with Z at the top. It never changes, but it is useless for work because it lies nowhere near your material.",
      "A workspace is a second zero that you place where it suits you. The controller only remembers how far it lies from machine zero.",
      "There are several slots, named G54, G55, G56 and so on. Each one has its own X, Y and Z zero.",
      "When a file says \"go to X100 Y100\", the machine measures that from the zero of the workspace chosen at that moment. Same file, other workspace = other place on the bed.",
      "Choosing a workspace moves nothing. It only changes the numbers on the screen."],
     ["The stored zeros count from machine zero, so they are only right after homing. Home every time you switch on."]),
    ("2", "The four you use", G.ill_workspaces(),
     ["G54 = the DATUM, 50 mm in from the left and front edges of the base. A piece pushed into the datum square has its corner exactly here. This is the one gSender starts in.",
      "G55 = the free one. Zero it wherever you like for a one-off job. G54, G56 and G57 stay where they are.",
      "G56 = the sheet origin, for full 4x8 sheets. Same X as the datum, but Y is 12.7 mm from the base's front edge.",
      "G57 = the front-left corner of the base. Only for making and maintaining the spoilboard: skimming, grooves, holes, grid."],
     ["G54, G56 and G57 have a fixed place on the spoilboard: set once, then left alone. G55 is the only one whose X and Y you zero by hand."]),
    ("3", "Which one for which job", ill_which(),
     ["Look up the job and choose the workspace in the menu at the top-right corner of gSender's preview window.",
      "Set the matching origin in VCarve: XY Datum = bottom-left. X0 Y0 of the drawing lands on X0 Y0 of the workspace.",
      "Files from VCarve do not say which workspace they are for. Put it in the file name, for example \"tray G54.gcode\".",
      "The ready-made files (surfacing and grid) contain their own G57 line."],
     []),
    ("4", "What changes a zero, and what doesn't", ill_z(),
     ["X and Y of G54, G56 and G57 belong to the spoilboard. They stay right for months.",
      "Z belongs to the bit. A new bit has another length, so every Z zero is wrong after a bit change, in all workspaces.",
      "Each workspace has its own Z. Zeroing Z in G54 does nothing for G57. So first choose the workspace, then zero Z.",
      "After a job, a reset or an alarm you are back in G54. Choose the workspace again before every Start."],
     []),
    ("5", "Set a zero", ill_set(),
     ["With the buttons: choose the workspace, jog the bit to the spot, press Zero X, Zero Y or Zero Z. The buttons change the CHOSEN workspace only.",
      "With the touch plate: choose the workspace, then Probe > Z only. In G54, G56 and G57 never use XYZ or XY probing: it moves the X and Y zero.",
      "With the console: use a G10 line from the picture. It does not matter which workspace is chosen.",
      "Z zero on the workpiece or on the spoilboard? It must match the VCarve job: Material Surface = top of the workpiece, Machine Bed = spoilboard. The spoilboard is the safer one for cutting right through."],
     ["Zero All sets X, Y and Z together. Use it only in G55."]),
    ("6", "Run a job, step by step", ill_run(),
     ["Home, if you switched the machine on or had an alarm.",
      "Choose the workspace. Fix the workpiece: in G54 push it into the datum square, in G55 anywhere within reach.",
      "Fit the bit. Only in G55: jog to the piece's front-left corner and zero X and Y.",
      "Zero Z, then lift the bit clear of the workpiece and the clamps.",
      "Load the file. Compare its X, Y and Z range with the workpiece. Click Outline and watch for clamps.",
      "Look at the Workspace menu once more, then Start. After a bit change: only Z again."],
     [f"Datum square on the bed? It is {M.THK*k:.1f} mm high. Workpiece thickness + Safe Z must be {G.SAFE_TOP} mm or more, and the start position X 50, Y 50, not X 0, Y 0 (Build Guide Step 18 (9)).",
      "Not sure about the zero? Lift Z first, then type  G90 G0 X0 Y0 . The bit must stop over the corner you expect."]),
    ("7", "Two pieces, two zeros", ill_two(),
     ["Fix both pieces, both within reach and square to the machine.",
      "Choose G55. Zero X, Y and Z on piece A.",
      "Choose G58. Zero X, Y and Z on piece B.",
      "Choose G55 and run the file. When it ends, the controller is back in G54.",
      "Choose G58 and run the same file again. It cuts the same part on piece B."],
     ["Same thickness and same bit? Z must still be zeroed in both, because each workspace has its own."]),
    ("8", "Check and repair the zeros", ill_cmd(),
     ["Home the machine and type  $#  in the console. Compare G54, G56 and G57 with the numbers in the picture (first X, then Y). Ignore the third number: it is Z.",
      f"G56 shows 0.000,0.000? Then it was never set. Home, type  G21 , then  {SET56} . Do this once, before your first full sheet.",
      "Any of the three is different? Type its G10 line, or run the macro Restore spoilboard zeros: it puts all three back.",
      "Check: lift Z, run the macro Go to DATUM. The bit must stand over the inside corner of the datum square."],
     ["These numbers are for this machine as it is now. After moving a homing sensor or changing the pull-off, set the datum again (Build Guide Step 7 (2)) and note the new ones."]),
    ("9", "When something looks wrong", ill_trouble(),
     ["Stop first. Look at the Workspace menu: most problems are the wrong workspace or a Z zero made in another one.",
      "Home, choose the workspace, zero Z, and start the file from the beginning."],
     []),
    ]

def ill_run():
    st = [("1  Home", "after power-on", "or an alarm", "#e8eef7"), ("2  Workspace", "G54 normally", "G55 one-off", "#f9e3df"), ("3  X and Y", "G55: zero them", "others: don't touch", "#e8eef7"),
          ("4  Zero Z", "new bit or piece?", "always again", "#f9e3df"), ("5  Outline", "clamps, size,", "right place?", "#e8eef7"), ("6  Start", "check workspace", "once more", "#dff0e3")]
    b = [T(20, 34, "The same six steps every time", 21, weight="bold")]
    for i, (t, a, c, col) in enumerate(st):
        x = 20 + i * 162; b.append(R(x, 56, 140, 96, col, "#445", 2, 'rx="10"')); b.append(T(x + 70, 84, t, 16, "middle", "bold")); b.append(T(x + 70, 110, a, 13, "middle", fill="#333")); b.append(T(x + 70, 130, c, 13, "middle", fill="#333"))
        if i: b.append(arrow(x - 20, 104, x - 3, 104, "#333"))
    return svg("ws_run", 990, 170, "".join(b))

def ill_two():
    b = [T(20, 34, "One file, two pieces, two workspaces", 21, weight="bold"), R(40, 60, 820, 250, G.BASEC, "#5a4029", 2, 'fill-opacity="0.35"')]
    for x, n, w, col in ((110, "piece A", "G55", GREEN), (520, "piece B", "G58", BLUE)):
        b.append(R(x, 100, 250, 160, "#f6e7c8", "#333", 2)); b.append(R(x + 60, 135, 130, 80, "none", "#888", 2, 'stroke-dasharray="6 4"')); b.append(T(x + 125, 180, "same part", 14, "middle", fill="#666")); b.append(T(x + 125, 124, n, 16, "middle", "bold"))
        b.append(arrow(x, 260, x + 60, 260, col, 3.5)); b.append(arrow(x, 260, x, 200, col, 3.5)); b.append(f'<circle cx="{x}" cy="260" r="8" fill="{col}" stroke="#fff" stroke-width="2"/>'); b.append(T(x, 290, f"X0 Y0 of {w}", 16, weight="bold", fill=col))
    return svg("ws_two", 900, 326, "".join(b))

def write_pdf(name, pgs, marks=None, links=()):
    fs = []
    for i, p in enumerate(pgs):
        fn = os.path.join(M.HERE, "docs", f"_w{i:02d}.svg")
        open(fn, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{PW}" height="{PH}" font-family="DejaVu Sans"><rect width="100%" height="100%" fill="#fff"/>{p}</svg>'); fs.append(fn)
    out = os.path.join(M.HERE, "docs", name)
    subprocess.run(["rsvg-convert", "-f", "pdf", "-o", out] + fs, check=True)
    for f in fs: os.remove(f)
    if marks: M.add_menu(out, marks, links)
    print("PDF:", out)

def render(st, footer, first=0):
    """step pages (num, title, picture, instructions, tips) -> page bodies; first = pages in front of them"""
    from PIL import Image
    out = []
    for num, title, img, do, tips in st:
        b = [R(0, 0, PW, 70, "#33415c", "none", 0), T(Mg, 45, f"{num}  -  {title}", 26, weight="bold", fill="#fff")]
        w, h = Image.open(img).size; sc = min((PW - 2 * Mg) / w, 440 / h)
        b.append(f'<image x="{(PW-w*sc)/2:.0f}" y="90" width="{w*sc:.0f}" height="{h*sc:.0f}" href="data:image/png;base64,{M.b64(img)}"/>'); y = 90 + h * sc + 40
        for i, d in enumerate(do):
            b.append(f'<circle cx="{Mg+12}" cy="{y-6:.0f}" r="12" fill="#33415c"/>' + T(Mg + 12, y - 1, str(i + 1), 14, "middle", "bold", "#fff"))
            for l in M.wrap(d, PW - 2 * Mg - 34, 16): b.append(T(Mg + 34, y, l, 16)); y += 22
            y += 9
        for t in tips:
            ls = M.wrap("TIP: " + t, PW - 2 * Mg - 24, 15); b.append(R(Mg, y - 16, PW - 2 * Mg, 22 * len(ls) + 12, "#fff7d6", "#e0c060", 1, 'rx="6"'))
            for l in ls: b.append(T(Mg + 12, y + 2, l, 15)); y += 22
            y += 16
        if y > PH - 50: print("OVERFLOW", num, y)
        b.append(T(Mg, PH - 24, footer, 11, fill="#666")); b.append(T(PW - Mg, PH - 24, f"page {len(out)+1+first} of {len(st)+first}", 11, "end", fill="#666"))
        out.append("".join(b))
    return out

def detailed():
    st = pages(); out = render(st, "AltMill MK2 4x4 - workspaces", 1)
    write_pdf("Workspaces_Guide.pdf", [onepage()] + out, [("Quick reference (print this page)", 1)] + [(f"{s[0]} - {s[1]}", i + 2) for i, s in enumerate(st)])

def onepage():
    m = 40; b = [T(m, 58, "AltMill workspaces: quick reference", 26, weight="bold"), L(m, 72, PW - m, 72, "#111", 2, "0")]
    # map
    s = 0.182; bb, X, Y = bed(m, 92, s); b += bb
    for o, col, n, tx, ty, an in ((g57, BLUE, "G57", 0, 17, "start"), (g54, RED, "G54", 12, -6, "start")):
        px, py = X(o[0] - g57[0]), Y(o[1] - g57[1]); b.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="5" fill="{col}"/>'); b.append(T(px + tx, py + ty, n, 13, an, "bold", col))
    px, py = X(g56[0] - g57[0]), Y(g56[1] - g57[1]); b.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4" fill="{PURPLE}"/>'); b.append(T(px + 34, Y(0) + 17, "G56", 13, "start", "bold", PURPLE)); b.append(L(px + 5, py, px + 36, Y(0) + 6, PURPLE, 1, "0"))
    px, py = X(700), Y(560); b.append(R(px, Y(860), 330 * s, 300 * s, "#fff", "#333", 1.2)); b.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="5" fill="{GREEN}"/>'); b.append(T(px, py + 18, "G55 anywhere", 13, "start", "bold", GREEN))
    mx, my = X(-g57[0]), Y(-g57[1]); b.append(f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="5" fill="#111"/>'); b.append(T(mx + 9, my + 16, "machine zero", 12)); b.append(T(X(M.BED_W * k), Y(0) + 17, "FRONT", 12, "end", "bold", "#5a4029"))
    # four cards
    x = 306; y = 92; w = PW - m - x
    cards = [("G54", RED, "the DATUM: 50 mm in from the base's edges", "EVERYDAY WORK, piece in the datum square", "Zero Z only", reach(g54)),
             ("G55", GREEN, "wherever you zero it", "ONE-OFF JOBS, offcuts, odd shapes", "Zero X and Y on the piece, then Z", None),
             ("G56", PURPLE, "sheet origin: X like G54, Y 12.7 from the front", "FULL 4x8 SHEETS", "Zero Z only", reach(g56)),
             ("G57", BLUE, "the base's front-left corner", "SPOILBOARD: skimming, holes, grid", "Zero Z only", reach(g57))]
    for n, col, where, use, z, r in cards:
        b.append(R(x, y, w, 60, "#fff", col, 2, 'rx="6"')); b.append(T(x + 12, y + 39, n, 25, weight="bold", fill=col))
        b.append(T(x + 82, y + 18, use, 13, weight="bold")); b.append(T(x + 82, y + 35, where, 12.5)); b.append(T(x + 82, y + 52, z, 12.5, weight="bold", fill=col))
        if r: b.append(T(x + w - 10, y + 52, "reach " + ", ".join(r), 11, "end", fill="#444"))
        y += 68
    def head(x, y, t, w): b.append(R(x, y, w, 24, "#e6e9ee", "none", 0)); b.append(T(x + 8, y + 17, t, 14, weight="bold"))
    cw = (PW - 2 * m - 20) / 2; x2 = m + cw + 20
    y0 = 402
    head(m, y0, "BEFORE EVERY START", cw); y = y0 + 44
    for i, t in enumerate(["Home (after power-on or an alarm)", "Choose the workspace, fix the workpiece", "G55 only: zero X and Y on the piece", "Zero Z in that workspace, then lift the bit", "Load the file, check its X, Y and Z range", "Outline: clear of clamps, in the right place?", "Look at the Workspace menu again, Start"]):
        b.append(R(m + 4, y - 12, 13, 13, "#fff", "#111", 1.3)); b.append(T(m + 26, y, f"{i+1}  {t}", 13.5)); y += 22
    head(x2, y0, "REMEMBER", cw); y = y0 + 44
    for t in ["New bit = zero Z again, X and Y stay", "Each workspace has its own Z zero", "Job end, reset, alarm = back in G54", "VCarve files don't contain G54 / G57: you choose", "VCarve Material Surface = Z0 on the workpiece", "VCarve Machine Bed = Z0 on the spoilboard", f"Square on: work + Safe Z = {G.SAFE_TOP} mm or more", "NEVER zero or probe X / Y in G54, 56, 57"]:
        nv = t.startswith("NEVER"); b.append(f'<circle cx="{x2+10}" cy="{y-5}" r="3.5" fill="{RED if nv else "#111"}"/>'); b.append(T(x2 + 22, y, t, 13.5, weight="bold" if nv else "normal", fill=RED if nv else "#111")); y += 22
    y0 = 616; head(m, y0, "CONSOLE", PW - 2 * m); y = y0 + 44
    for (a, t), (c, u) in zip([("$H", "home"), ("$#", "list the stored zeros"), ("G21", "numbers are mm (type it first)")], [("G53 G0 Z-5", "lift the bit, always safe first"), ("G90 G0 X0 Y0", "go to the chosen zero (lift Z first)"), ("G10 L20 P2 X0 Y0", "zero G55 X, Y here")]):
        b.append(mono(m + 8, y, a, 13.5)); b.append(T(m + 70, y, t, 13)); b.append(mono(x2 - 60, y, c, 13.5)); b.append(T(x2 + 100, y, u, 13)); y += 22
    y0 = 738; head(m, y0, "PUT A ZERO BACK  (home first, then type G21, then the line; Z is not changed)", PW - 2 * m); y = y0 + 45
    for n, col, c, t in (("G54", RED, SET54, "datum"), ("G56", PURPLE, SET56, "sheet origin"), ("G57", BLUE, SET57, "base corner")):
        b.append(T(m + 8, y, n, 15, weight="bold", fill=col)); b.append(mono(m + 62, y, c, 15)); b.append(T(PW - m - 8, y, t, 13.5, "end")); y += 24
    b.append(T(m + 8, y, "$# must show these X and Y numbers. Homing sensor moved? Then they are no longer valid: set the datum again.", 11.5, fill="#444"))
    y0 = 870; head(m, y0, "SOMETHING WRONG?", PW - 2 * m); y = y0 + 45
    for a, t in [("Everything 50 mm off", "G54 and G57 mixed up"), ("Alarm 2 at Start", "wrong workspace, or Z not zeroed in this one: Unlock, choose, zero Z"), ("Much too high or low", "Z from another bit or another workspace: zero Z again"), ("G54 not on the datum", "home, then the G54 line above"), ("G56 goes to the rear left", "never set: type the G56 line above")]:
        b.append(T(m + 8, y, a, 13.5, weight="bold")); b.append(T(m + 222, y, t, 13.5)); y += 22
    b.append(T(PW - m, PH - 26, "AltMill MK2 4x4, all values in mm, for this machine only", 10.5, "end", fill="#666"))
    G.lint("one page", PW, PH, "".join(b)); return "".join(b)

if __name__ == "__main__":
    detailed()
