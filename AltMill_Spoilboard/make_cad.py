#!/usr/bin/env python3
"""Build the SolidCraft model + 3D renders from the numbers in make_spoilboard.py.
Needs solidcraft-cli. Run AFTER make_spoilboard.py and BEFORE make_guide.py.
Writes cad/AltMill_Spoilboard.sc / .step, images/preview_*.png, images/steps/st_*.png"""
import json, os, subprocess, sys, tempfile
import make_spoilboard as M

HERE = M.HERE
mm = lambda v: round(v * 25.4, 4)
T = mm(M.THK)
BEAM_H = 40.0
TOPS = [f"S{k+1}" for k in range(M.N_STR)] + ["Rail"]
COL = {"base": "#b8916a", "top": "#dcbf95", "filler": "#c4a27a", "track": "#4a78b8", "beam": "#8d9399",
       "square": "#2e8b57", "pin": "#d5d8dc", "dog": "#c9a227"}

def box(name, x, y, z, l, w, h, **kw):
    return {"command": "solid.box", "params": dict(corner=[mm(x), mm(y), z], length=mm(l), width=mm(w), height=h, body_name=name, name=name, **kw)}

def cutbox(name, x, y, z, l, w, h, targets):
    return {"command": "solid.box", "params": dict(corner=[mm(x), mm(y), z], length=mm(l), width=mm(w), height=h, operation="cut", targets=targets, name=name)}

def holes(name, pts, dia, z_top, depth, targets):
    """one sketch of circles on the plane Z = z_top, cut downwards by depth (mm)"""
    c = [{"command": "sketch.create", "params": {"plane": "XY", "offset": z_top, "name": name + " sk"}}]
    c += [{"command": "sketch.circle.center", "params": {"center": [mm(x), mm(y)], "diameter": mm(dia)}} for x, y in pts]
    c += [{"command": "sketch.finish", "params": {}},
          {"command": "solid.extrude", "params": {"sketch": name + " sk", "distance": depth, "direction": "negative", "operation": "cut", "targets": targets, "name": name}}]
    return c

def color(bodies, col):
    return {"command": "appearance.assign", "params": {"bodies": bodies, "color": col}}

def cyl(name, x, y, z, dia, h):
    return {"command": "solid.cylinder", "params": dict(base=[mm(x), mm(y), z], diameter=mm(dia), height=h, operation="new", body_name=name, name=name)}

def stage_base():
    c = []
    for i, (a, b) in enumerate(M.CROSSBEAMS_MM):
        c.append({"command": "solid.box", "params": dict(corner=[-15, a, -BEAM_H], length=mm(M.BED_W) + 30, width=b - a, height=BEAM_H, body_name=f"Crossbeam{i+1}", name=f"Crossbeam{i+1}")})
    c.append(box("BaseFront", 0, 0, 0, M.BED_W, M.BASE_FRONT, T))
    c.append(box("BaseRear", 0, M.SEAM_Y, 0, M.BED_W, M.BASE_REAR, T))
    B = ["BaseFront", "BaseRear"]
    for i, cx in enumerate(M.tracks):   # dados as finished: open at the front, 0.2 in past the track at the rear
        c.append(cutbox(f"Dado{i+1}", cx - M.DADO_W / 2, -0.1, T - mm(M.TRACK_H), M.DADO_W, M.DADO_Y1 + 0.1, mm(M.TRACK_H) + 1, B))
    c += holes("BaseInsertHoles", [p for v in M.inserts.values() for p in v], M.INSERT_D, T, mm(M.INSERT_DEPTH), B)
    c += holes("OldInsertHoles", M.old_inserts, M.INSERT_D, T, 13.97, B)
    c += holes("BaseInsertRecess", [p for v in M.inserts.values() for p in v], M.INSERT_FLANGE_D, T, mm(M.INSERT_FLANGE_DEPTH), B)
    c += holes("ClampStudRelief", M.holds, M.HOLD_RELIEF_D, T, mm(M.HOLD_RELIEF_DEPTH), B)
    c += [color(B, COL["base"]), color([f"Crossbeam{i+1}" for i in range(5)], COL["beam"])]
    return c

def stage_tracks():
    tw, th, sw, t = mm(M.TRACK_W), mm(M.TRACK_H), mm(M.SLOT_W), 1.6
    z0 = T - th; x0 = mm(M.tracks[0])
    prof = [(-tw/2, z0), (tw/2, z0), (tw/2, z0+th), (sw/2, z0+th), (sw/2, z0+th-t), (tw/2-t, z0+th-t), (tw/2-t, z0+t),
            (-tw/2+t, z0+t), (-tw/2+t, z0+th-t), (-sw/2, z0+th-t), (-sw/2, z0+th), (-tw/2, z0+th)]
    c = [{"command": "sketch.create", "params": {"plane": "XZ", "name": "TrackProfile"}},
         {"command": "sketch.line", "params": {"points": [[round(x0 + a, 4), round(-b, 4)] for a, b in prof], "closed": True}},
         {"command": "sketch.finish", "params": {}},
         {"command": "solid.extrude", "params": {"sketch": "TrackProfile", "distance": mm(M.STRIP_L), "operation": "new", "body_name": "Track", "name": "Track"}},
         {"command": "solid.pattern.rectangular", "params": {"bodies": ["Track"], "dir1": [1, 0, 0], "count1": M.N_TRACKS, "spacing1": mm(M.PITCH), "name": "Tracks"}},
         color(["Track"] + [f"Track ({i})" for i in range(2, M.N_TRACKS + 1)], COL["track"])]
    return c

def strip_box(k):
    x0, y0, w, l = M.strips[k]
    return box(f"S{k+1}", x0, y0, T, w, l, T)

def stage_strips_half():
    return [strip_box(k) for k in range(4)] + [color([f"S{k+1}" for k in range(4)], COL["top"])]

def stage_strips_all():
    c = [strip_box(k) for k in range(4, M.N_STR)]
    c.append(box("Rail", *M.topcap[:2], T, M.topcap[2], M.topcap[3], T))
    c.append(color(TOPS, COL["top"]))
    ins = [p for v in M.inserts.values() for p in v]
    c += holes("Counterbores", ins, M.CBORE_D, 2 * T, mm(M.CBORE_DEPTH), TOPS)
    c += holes("ScrewHoles", ins, M.THRU_D, 2 * T - mm(M.CBORE_DEPTH), T - mm(M.CBORE_DEPTH), TOPS)
    c += holes("PinHoles", M.pins, M.PIN_D, 2 * T, T, TOPS)
    c += holes("DogHoles", M.dogs, M.DOG_D, 2 * T, T, TOPS)
    c += holes("ClampInsertHoles", M.holds, M.INSERT_D, 2 * T, T, TOPS)
    return c

def stage_final():
    fx, fy, fw, fl = M.filler
    g = 1 / 16
    c = [box("Filler", fx, fy + g, T, fw, fl - g, mm(M.FILLER_THK)), color(["Filler"], COL["filler"])]
    c += [{"command": "sketch.create", "params": {"plane": "XY", "offset": 2 * T, "name": "SquareProfile"}},
          {"command": "sketch.line", "params": {"points": [[mm(x), mm(y)] for x, y in M.square_poly()], "closed": True}},
          {"command": "sketch.finish", "params": {}},
          {"command": "solid.extrude", "params": {"sketch": "SquareProfile", "distance": T, "operation": "new", "body_name": "DatumSquare", "name": "DatumSquare"}}]
    c += holes("SquarePinHoles", M.DATUM_PINS, M.PIN_D, 3 * T, T, ["DatumSquare"])
    names = []
    for i, (x, y) in enumerate(M.DATUM_PINS):
        names.append(f"DatumPin{i+1}"); c.append(cyl(names[-1], x, y, T + 0.02, 0.375, mm(1.6)))
    for i, (x, y) in enumerate(M.EDGE_STOP[1:] + M.END_STOP):
        names.append(f"EdgePin{i+1}"); c.append(cyl(names[-1], x, y, T + 0.02, 0.375, mm(1.6)))
    dn = []
    for i, k in enumerate((3, 4)):
        dn.append(f"Dog{i+1}"); c.append(cyl(dn[-1], *M.dogs[k * len(M.DOG_ROWS) + 2], T + 0.02, 0.75, mm(1.25)))
    c += [color(["DatumSquare"], COL["square"]), color(names, COL["pin"]), color(dn, COL["dog"])]
    return c

def cam(tx, ty, tz, yaw, pitch, dist):
    import math
    return json.dumps({"target": [mm(tx), mm(ty), tz], "yaw": math.radians(yaw), "pitch": math.radians(pitch), "distance": dist})

FAR = dict(tx=M.BED_W / 2, ty=M.D_TOTAL / 2 - 3, tz=0, yaw=-28, pitch=38, dist=1750)
CLOSE = dict(tx=6, ty=3, tz=20, yaw=-32, pitch=30, dist=520)
SHOTS = {  # stage -> [(file, camera)]
    "base":   [("steps/st_base.png", FAR), ("steps/st_base_close.png", CLOSE)],
    "tracks": [("steps/st_tracks.png", FAR), ("steps/st_tracks_close.png", CLOSE)],
    "half":   [("steps/st_strips_half.png", FAR)],
    "all":    [("steps/st_strips_all.png", FAR)],
    "final":  [("preview_iso.png", FAR), ("preview_corner.png", dict(tx=7, ty=6, tz=30, yaw=-35, pitch=35, dist=700))],
}

def main(only=None):
    tmp = tempfile.mkdtemp(prefix="spoil_cad_")
    prev = None
    for name, fn in (("base", stage_base), ("tracks", stage_tracks), ("half", stage_strips_half), ("all", stage_strips_all), ("final", stage_final)):
        script = os.path.join(tmp, name + ".json")
        out = os.path.join(HERE, "cad", "AltMill_Spoilboard.sc") if name == "final" else os.path.join(tmp, name + ".sc")
        json.dump({"commands": fn()}, open(script, "w"))
        cmd = ["solidcraft-cli", "run", script, "--save", out, "--quiet"] + (["--in", prev] if prev else [])
        if name == "final":
            cmd += ["--out", os.path.join(HERE, "cad", "AltMill_Spoilboard.step")]
        r = subprocess.run(cmd, capture_output=True, text=True)
        print(name, "rc", r.returncode, (r.stdout + r.stderr).strip()[-600:])
        if r.returncode: sys.exit(1)
        for png, c in SHOTS[name]:
            subprocess.run(["solidcraft-cli", "snapshot", "--in", out, "--out", os.path.join(HERE, "images", png), "--width", "1600", "--height", "1000",
                            "--no-grid", "--no-axes", "--camera", cam(**c)], check=True, capture_output=True)
        prev = out
    import shutil; shutil.rmtree(tmp, ignore_errors=True)

if __name__ == "__main__":
    main()
