# AltMill MK2 4x4 T-Track Spoilboard - Step-by-step build guide

Millimetres first, inches in brackets. Steps marked **BY HAND** or **MACHINE** belong to one route; all others are for both.

![finished](../images/preview_iso.png)

## Before you start - Pick your route

![Pick your route](../images/steps/ill_routes.png)

1. Everyone builds the same permanent base. The only difference is how the top strips get cut.
2. By hand is quicker if you own a table saw or track saw.
3. On the machine gives perfectly even strips and needs no saw beyond the first few big cuts.

> **Tip:** Read the whole guide once before cutting anything.

## Step 1 - Measure your parts

![Measure your parts](../images/steps/ill_measure.png)

**You'll need:** tape measure, calipers, scrap MDF

1. Measure your T-track [[#1]](https://link.amazon/B04QSCMSQ): width (A), height (B) and slot opening (C).
2. Measure your MDF thickness (D) and the exact length of your tracks. Check that nothing sits on top of the rear crossbeam (E): the new base rests on it.
3. In gSender's console type $$ and write down $130 and $131 (X and Y travel in mm). This design is drawn for 1258 and 1246 mm, this machine's own settings.
4. Drill a 9.1 mm (23/64") hole in scrap and screw in one insert to check it grips.

> **Tip:** If any number differs from the guide, put it in make_spoilboard.py and run it again. The program checks that everything still fits.

## Step 2 - Know where the spindle can reach

![Know where the spindle can reach](../images/steps/ill_coords.png)

**You'll need:** nothing yet

1. The spindle does not cover the whole board. The red dashed box shows how far its centre reaches on THIS machine (measured: see Step 7).
2. Every hole in this design sits at least 3/16" inside that box.
3. If the machine's homing or travel settings ever change, measure again (Step 7 (3)) and re-make the files.

> **Tip:** DATUM = the fixed reference point everything is measured from. Here it is the red dot, 50 mm in from the left and front edges of the base: X0 Y0 for your everyday jobs (G54). The datum square and its pins put a workpiece's corner exactly on it.
> **Tip:** With the ATC tool rack fitted, Y travel drops to about 1087 mm (42.8"). Set TRAVEL_Y to match; full sheets then take 3 passes (see the README, Part 5).

## Step 3 - Buy the hardware

![Buy the hardware](../images/layout_top.png)

**You'll need:** the shopping list on the last pages (also docs/Shopping_List.md)

1. 60 + 35 = 95 hex-drive 1/4-20 inserts, two kinds: 60 FLANGED (with a lip) for the base, up to 19.8 mm long; 35 FLUSH (no lip) for the strips, 13 mm long or less. Plus a 1/4-20 CNC clamp kit (bars, step blocks [[#18]](https://link.amazon/B06V3iO66), studs) and star knobs [[#19]](https://link.amazon/B0b0aOr1E).
2. 100 x 1/4-20 x 5/8" LOW-HEAD socket cap screws [[#5]](https://www.amazon.com/s?k=1%2F4-20+x+5%2F8+low+head+socket+cap+screw) (head about 2.7 mm high, up to 12.7 mm across), 10 x 3/8" x 1-1/2" dowel pins [[#6]](https://www.amazon.com/s?k=3%2F8+x+1-1%2F2+dowel+pins), 3/4" bench dogs [[#17]](https://link.amazon/B018vtDhA), T-track clamps [[#16]](https://link.amazon/B09QxnuOI).
3. 20 x #8 x 5/8" [[#7]](https://link.amazon/B00yCSn6t) pan-head wood screws for the base, wood glue [[#10]](https://link.amazon/B01WVphm2). Optional: a 1/2" MDF or plywood filler [[#25]](https://link.amazon/B04SkO0yA) for behind the rear rail and 6 x #8 x 1" flat-head wood screws.
4. A slot spacer [[#24]](https://link.amazon/B0gP1p1Oa) for laying the strips: a 3/8" x 3/4" (9.5 x 19 mm) aluminium flat bar, 900-1200 mm long. Skip it if you have a 7th T-track.
5. Bits: 1/4" centre-cutting upcut end mill, 1/4" compression bit [[#13]](https://link.amazon/B07atre4W) (machine route), 60 degree V-bit [[#14]](https://link.amazon/B0gROjrY9), plus your 1-1/2" or 1" surfacing bit [[#11]](https://link.amazon/B0hTFifqE).

> **Tip:** The picture shows every hole: purple = dog holes, gold = clamp inserts [[#3]](https://link.amazon/B00vCiCtv), black = strip screws, blue/red/orange = pins.

## Step 4 - Cut sheet 1 (two cuts)

![Cut sheet 1 (two cuts)](../images/steps/ill_sheet1.png)

**You'll need:** track saw or circular saw + straightedge, 2 sawhorses + foam board

1. Measure 1314.4 mm (51 3/4") from the end of the sheet and mark both edges.
2. Clamp a straightedge and make the crosscut.
3. Rip that piece to 745.5 mm (29 11/32") and label it BASE FRONT HALF.
4. Keep the long offcut: it becomes strips S1-S6.

> **Tip:** MDF dust is fine and nasty: cut outside or with dust extraction, and wear a mask.

## Step 5 - Cut sheet 2 (four cuts)

![Cut sheet 2 (four cuts)](../images/steps/ill_sheet2.png)

**You'll need:** track saw or circular saw + straightedge

1. Crosscut 1314.4 mm (51 3/4") off the end, as on sheet 1.
2. From that piece rip the BASE REAR HALF 726.5 mm (28 19/32") wide and the REAR RAIL 38.1 mm (1 1/2") wide.
3. Trim the REAR RAIL to 1270.0 mm (50") long. It sits behind the strips, at the same height, and is drilled and surfaced with them.
4. The other offcut is strip blank 2 (S7 and spares).

> **Tip:** The base halves are longer than the machine's travel, so they are always cut by hand.
> **Tip:** Optional FILLER [[#25]](https://link.amazon/B04SkO0yA): 1270 x 215 mm (50" x 8 7/16") of 0.5" MDF or plywood for behind the rail. It is thinner on purpose, so it never needs surfacing.

## Step 6 - Lay the base on the machine

![Lay the base on the machine](../images/steps/ill_lay_base.png)

**You'll need:** wood glue [[#10]](https://link.amazon/B01WVphm2), a helper, clamps or weights, one base screw [[#7]](https://link.amazon/B00yCSn6t) + ruler

1. The AltMill comes as a bare frame, so the base goes straight onto the crossbeams. (If you already fitted a table sheet, unscrew it from underneath first.)
2. While the beams are bare, push one of your base screws [[#7]](https://link.amazon/B00yCSn6t) up through a crossbeam hole. It must stand no more than 14 mm (9/16") above the beam; if it stands higher, get shorter screws.
3. Lay the FRONT HALF with its front edge flush with the front of the machine. Run a bead of glue on its back edge and push the REAR HALF tight against it. Centre both between the side rails.
4. Check the seam sits on the middle crossbeam and the back edge on the rear crossbeam.

> **Tip:** The base halves are heavy and awkward: get a helper. Clamp the two halves down or weight them so they can't shift before you go underneath.

## Step 6 (2) - Screw the base down from underneath

![Screw the base down from underneath](../images/steps/ill_underside.png)

**You'll need:** #8 x 5/8" pan-head or truss-head wood screws [[#7]](https://link.amazon/B00yCSn6t), 3 mm (7/64") drill bit [[#8]](https://link.amazon/B0el3L73d) + tape, drill/driver, a helper

1. Pilot holes: wrap tape round a 3 mm (7/64") [[#8]](https://link.amazon/B0el3L73d) bit 16 mm (5/8") from its tip, the length of the screw. From underneath, drill up through each GREEN hole until the tape touches the beam: 20, 629, 686, 1294 mm from the base's left edge, on all 5 crossbeams.
2. Drive a #8 x 5/8" wood screw [[#7]](https://link.amazon/B00yCSn6t) into each pilot hole while a helper stands on the board above it. Snug only: MDF strips easily.
3. Leave the other holes empty: they are under a track groove or an insert.

> **Tip:** The hole positions are scaled from Sienci's drawing: measure your beams' holes from the left edge of the MDF and check they match before driving.
> **Tip:** Without a pilot hole the screw pushes up a ring of MDF between the base and the beam, and the base no longer sits flat.

## Step 7 - Mark the datum point on the base

![Mark the datum point on the base](../images/steps/ill_datum_mark.png)

**You'll need:** combination square (or a ruler and a try square), sharp pencil

1. Stand at the FRONT of the machine. You are marking the TOP face of the MDF base, in its FRONT-LEFT corner: the corner nearest your left hand.
2. Set the combination square to 50 mm. Hook it on the LEFT edge of the base and draw a pencil line about 100 mm (4") long, starting near the front. The line runs front-to-back, 50 mm in from the left edge.
3. Hook the square on the FRONT edge of the base and draw a second line across the first. This one runs left-to-right, 50 mm back from the front edge.
4. The point where the two lines cross is the DATUM. Everything in this build is measured from it.

> **Tip:** Measure from the edges of the MDF base itself, not from the machine's frame or rails.
> **Tip:** Why not use the corner itself? The bit can't reach it. The cross is a point the bit CAN reach, at a known distance from the corner.
> **Tip:** The pencil cross is only needed for the next page. Skimming the base later removes it; the positions stay saved in the controller.

## Workspaces - What G54, G55, G56 and G57 are

![What G54, G55, G56 and G57 are](../images/steps/ill_workspaces.png)

1. A workspace is a saved zero point. The controller has several slots and each remembers its own X, Y and Z zero. Think of several rulers lying on the same bed, each starting somewhere else: you pick which one to read. Switching does not move the machine.
2. G54 = the DATUM. Everyday work: a piece pushed into the datum square has its corner at X0 Y0. This is gSender's default.
3. G55 = the free one. Zero it anywhere for a one-off job, so G54 stays untouched.
4. G56 = the sheet origin, for full 4x8 sheets (Step 19).
5. G57 = the corner of the base. Only for building and maintaining the spoilboard: skimming, grooves, holes, grid.
6. Choose one in the Workspace menu at the top-right corner of gSender's preview window.

> **Tip:** The zero buttons and the touch plate act on the SELECTED workspace only. Each workspace also keeps its own Z zero.
> **Tip:** gSender goes back to G54 after a job ends or the machine is reset. Look at the Workspace menu before you zero anything.
> **Tip:** The ready-made surfacing files select G57 themselves. VCarve files run in whatever is selected. G59.3, G28 and G30 in the $# list are not for jobs: leave them alone.

## Step 7 (2) - Save the two reference points

![Save the two reference points](../images/steps/ill_coords.png)

**You'll need:** gSender, V-bit [[#14]](https://link.amazon/B0gROjrY9)

1. Fit the V-bit [[#14]](https://link.amazon/B0gROjrY9) and home the machine.
2. Jog the bit over the pencil cross and lower it to about 1 mm above the MDF. Jog in 0.1 mm steps until the point sits exactly on the crossing. Look from the front, then from the side.
3. Don't move. In the gSender console type  G21  and press Enter, then  G10 L20 P4 X50 Y50  and Enter. That tells the machine "this spot is 50 mm right of and 50 mm behind the board corner": G57 is now the board corner.
4. Still without moving, type  G10 L20 P1 X0 Y0  and Enter. This spot is now X0 Y0 in G54: the DATUM, your everyday zero.
5. Check: choose G57 in gSender's work-offset menu and the position should read X 50, Y 50 (mm). Choose G54 and it should read X 0, Y 0.

> **Tip:** G21 puts the console in millimetres. All commands in this guide are in mm.
> **Tip:** Only X and Y are set here; Z is set for each job. The offsets stay stored in the controller but are only right after homing: home every time you switch on.

## Step 7 (2b) - Two macros: restore the zeros, go to the datum

![Two macros: restore the zeros, go to the datum](../images/steps/ill_macro.png)

**You'll need:** gSender

1. Home the machine. Type  $#  in the console and press Run. Find the lines starting [G54: and [G57: and note the first two numbers of each (X and Y, in machine mm). Ignore the third: it is Z. G56, the sheet origin for Step 19, has G54's X, and its Y is G57's Y + 12.7.
2. Open the Macros tab and add the two macros shown in the picture, typed exactly as shown. Paste the grey text under each into its Macro Description box.
3. Restore spoilboard zeros: run it whenever a zero has been lost or moved (you zeroed X/Y somewhere else, a firmware update). The bit can be anywhere.
4. Go to DATUM: run it to park the bit over the datum. It works even when G54 is zeroed somewhere else, and it does not change any zero.

> **Tip:** Both need the machine homed once since it was switched on, not before every use.
> **Tip:** To keep the datum while you work elsewhere, choose G55 in gSender before pressing Zero X/Y. G54 then stays on the datum.
> **Tip:** If a homing sensor is moved or the pull-off setting changes, the numbers are wrong: redo Step 7 and update both macros.

## Step 7 (3) - Find how far the spindle reaches

![Find how far the spindle reaches](../images/steps/ill_reach.png)

**You'll need:** gSender

1. Home the machine. In the console send  $$  and check the list shows $20=1 (soft limits on). If it shows $20=0, send  $20=1.  Soft limits make the machine stop by itself at the end of its travel.
2. Choose G57 in gSender's work-offset menu and raise Z well clear of the board.
3. Hold the X- (left) jog button until the machine stops by itself. Tap it once more with a 0.1 mm step: if it refuses, you are at the limit. Write down the X position shown.
4. Hold the Y- (towards you) jog button until it stops, check the same way, and write down the Y position shown.
5. If gSender shows millimetres, divide each number by 25.4 to get inches.

> **Tip:** These two numbers are REACH_X0 and REACH_Y0: how close to the left and front edges of the base the bit can get.
> **Tip:** Never do this with soft limits off: the gantry would run into its end stops.

## Step 7 (4) - Put your numbers in, re-make the files

![Put your numbers in, re-make the files](../images/layout_top.png)

**You'll need:** a computer with Python 3, a text editor

1. Open make_spoilboard.py in a text editor. Near the top find the lines starting REACH_X0 = and REACH_Y0 = and replace the numbers with yours (in inches). Save.
2. While you are there, check the other numbers you measured in Step 1: TRACK_W, TRACK_H, SLOT_W, THK, STRIP_L.
3. In a terminal in the project folder run:  python3 make_spoilboard.py   It must finish with ALL CHECKS PASS. If it prints FAIL, read that line: it says what does not fit.
4. Then run  python3 make_guide.py  (and  python3 make_cad.py  first if you have SolidCraft and want the 3D pictures updated).
5. The files in dxf/ and gcode/ are now made for your machine. Use those from here on.

> **Tip:** The red dashed box in the picture is the reach the files are drawn for. The grid, the groove fronts and the surfacing programs are all fitted to it.
> **Tip:** Lines starting NOTE in the output are reminders, not errors.

## Step 7 (5) - Check the machine measures true

![Check the machine measures true](../images/steps/ill_scale.png)

**You'll need:** V-bit [[#14]](https://link.amazon/B0gROjrY9), a good steel tape or long rule

1. Choose G54. Lower the V-bit [[#14]](https://link.amazon/B0gROjrY9) until it just pricks the MDF at X75 Y75 (point A). Lift, move to X1075 Y75 and prick again (B). Lift, move to X75 Y1075 and prick (C).
2. Measure A to B and A to C with the tape. Both must be exactly 1000 mm.
3. If either is out by more than 0.4 mm (1/64"), calibrate that axis in gSender (Tools > Calibrate > Axis tuning) and repeat.

> **Tip:** To move there type  G21  once, then for example  G0 X1075 Y75  in the console.
> **Tip:** Do this before cutting anything: a scale error would put every hole in the wrong place.
> **Tip:** MACHINE ROUTE: go to Step 12M now and cut your strips, then come back to Step 8.

## G-code 1 - From drawing to cut

![From drawing to cut](../images/steps/ill_gc_flow.png)

1. G-code is a plain list of moves ("go there, cut down 2 mm"). gSender reads it line by line. VCarve writes it for you: you never type it.
2. A DXF holds only shapes. The depth, the bit and the speed come from the toolpath you make in VCarve.
3. One toolpath = one layer, one bit, one depth. Save each into its own G-code file, so you can test one groove or one hole before cutting the rest.
4. Three jobs need no VCarve at all: both surfacing programs and the grid are ready-made in the gcode folder.
5. How to use this chapter: read it once here. When a step says "make the toolpaths", use the table in that step for the numbers and these pages for the clicks.

> **Tip:** Work in mm all the way: dxf/mm files, a mm job, the Grbl (mm) post.

## G-code 2 - Which file comes from where

![Which file comes from where](../images/steps/ill_gc_files.png)

1. Look up the job in the table: where its file comes from, which bit, and which zero (workspace) to choose in gSender.
2. For everything on the base or the strips the zero is G57, the base corner. You only zero Z.
3. The two jobs cut from a loose board (strips from the blank, datum square) use G55, and there you do zero X, Y and Z yourself. Step 18 shows both places for the datum square's Z zero: spoilboard or offcut.

> **Tip:** Ready-made files already contain their G57 line. Files from VCarve do not: choose the workspace yourself.

## G-code 3 - Set up the job and the bit

![Set up the job and the bit](../images/steps/ill_gc_tool.png)

1. File > Open the DXF from dxf/mm. In Job Setup: Single Sided, units mm, Z Zero = Material Surface (Machine Bed only for the BOTTOM way in Step 18), XY Datum = bottom-left, no offset, your real MDF thickness. OK.
2. Toolpaths tab > Material Setup > Set...: Home / Start Position X 50, Y 50, Z 10 for the base and top jobs. For the strip blank and the datum square use X 0, Y 0, Z 10.
3. Safe Z in the same window: 5 mm is fine on a bare board. With clamps on the bed, set it higher than the tallest clamp.
4. Open the bit with Edit... and type the values from the picture. Do it once; VCarve keeps them for the job.

> **Tip:** 60 degree V-bit [[#14]](https://link.amazon/B0gROjrY9) for the grid: type V-Bit, angle 60, pass depth 1 mm, 18000 rpm, 2500 mm/min, plunge 600 mm/min.
> **Tip:** File > Save the job as a .crv: next time you only open it and save the G-code again.

## G-code 4 - Pocket toolpath, field by field

![Pocket toolpath, field by field](../images/steps/ill_gc_pocket.png)

1. Select the shapes: in the Layers list right-click the layer > Select Layer Vectors. They turn dashed magenta. Several layers at once (all ..._CBORE): hide every other layer with its eye or bulb icon, then Ctrl+A. Ctrl+A takes only what is visible.
2. Click the Pocket Toolpath icon, fill in the fields, Calculate, Close.
3. Click an empty spot to unselect before the next toolpath.

> **Tip:** VCarve ADDS the two depths. Screw holes: start 12.7, cut 7.75, bottom at 20.45 mm. Typing 20.45 as the cut depth there would go 33.15 mm deep, into the base.

## G-code 5 - Profile toolpath, field by field

![Profile toolpath, field by field](../images/steps/ill_gc_profile.png)

1. Select the layer as before and click the Profile Toolpath icon (2D Profile).
2. Cutting a part out: Machine Vectors = Outside. Following a line, like the grid: Machine Vectors = On.
3. Tabs: tick Add tabs, then Edit Tabs. Click the outline to add one, drag it to move it, click it to remove it.

> **Tip:** V-bit [[#14]](https://link.amazon/B0gROjrY9) does not mean V-Carve. The V-Carve / Engraving toolpath fills closed shapes such as letters and works out the depth from their width. Grid lines have no width, so the grid is a Profile toolpath, On, with the V-bit as the tool.
> **Tip:** Compression bit [[#13]](https://link.amazon/B07atre4W): its first pass must be deeper than its upcut tip (often 5-6 mm), or the top edge frays.

## G-code 6 - Preview it, then save the file

![Preview it, then save the file](../images/steps/ill_gc_save.png)

1. Toolpaths > Preview Toolpaths > Preview All Toolpaths. Look for grooves and holes in the right places and nothing cut along the REF_ outlines.
2. Close the preview and click the Save Toolpath icon (the diskette). Fill it in as in the picture.
3. Save, then tick the next toolpath and save again, until every row of the step's table has its own file.
4. Changed a depth, a bit or a shape later? Open that toolpath, Calculate, save over the old file, and load it again in gSender.

## G-code 7 - Read the file before you run it

![Read the file before you run it](../images/steps/ill_gc_read.png)

1. Open one file in Notepad the first time. The top ten lines tell you if the units, start position, speed and feed are right.
2. Real files have a few lines in brackets at the top. They are notes; the machine skips them.
3. Never edit depths in the file by hand: change them in VCarve and save again.

## G-code 8 - Load it in gSender and check

![Load it in gSender and check](../images/steps/ill_gc_check.png)

1. Home the machine, fit the bit, load the file.
2. Compare the file information next to the preview with the picture above. The step's table has the exact X and Y range of that file.
3. Zero Z as in Step 8 (2), in the workspace you will use.
4. Click Outline: the machine traces the edge of the job in the air. Watch for clamps.
5. Type  G57  (or G55) in the console as the last thing, then Start. Keep a hand on the stop button for the first plunge.

> **Tip:** Not sure? Raise the Z zero by 30 mm, run the first minute in the air, then zero Z properly.
> **Tip:** gSender goes back to G54 after a job, a reset or an alarm: choose the workspace again every time.

## G-code 9 - When it goes wrong

![When it goes wrong](../images/steps/ill_gc_fix.png)

1. After any alarm: Unlock, home, choose the workspace again, check Z, then start the file from the beginning. It lands in the same place, so cutting it twice does no harm.

## Step 8 - Before a base or strip job: X and Y zero

![Before a base or strip job: X and Y zero](../images/steps/ill_coords.png)

**You'll need:** gSender

1. You do not zero X and Y for these jobs. They work in G57, the base-corner zero saved in Step 7 (2) (the blue dot). The bit cannot reach that corner, which is why it was set from the pencil cross.
2. Fit the bit and home the machine.
3. Check it: choose G57 in the Workspace menu (top-right corner of gSender's preview window), raise Z clear, and type  G21  then  G0 X50 Y50  in the console. The bit must stop right over your pencil cross (or the datum). If it doesn't, run the Restore spoilboard zeros macro and try again.

> **Tip:** Steps 8, 9, 14 and 17 are all set up this way: home, check G57, zero Z only (next page).
> **Tip:** Never press Zero X, Zero Y or Zero All for these jobs: that would move G57.

## Step 8 (2) - Before a base or strip job: Z zero

![Before a base or strip job: Z zero](../images/steps/ill_zprobe.png)

**You'll need:** touch plate (or a slip of paper), straightedge

1. Find the highest spot of the surface with a straightedge and jog over it.
2. Touch plate: select G57 in the Workspace menu (top-right corner of the preview window), put the plate under the bit and run a Z-only probe. Never an XYZ or XY probe here.
3. No plate: lower Z in small steps until the bit just grips a slip of paper, then type  G10 L20 P4 Z0  in the console. That zeroes Z for G57 whichever workspace is selected.
4. Check: type  $#  and look at the [G57: line. Its third number must be a negative number (about where machine Z is now), not 0.000.
5. Tool length sensor: once Z is zeroed for the job, let gSender measure each new bit at a tool change. You then do not zero Z again until the next job.

> **Tip:** Each workspace keeps its own Z zero. A Z zeroed in G54 does not count for G57: the job then stops at once with Alarm 2 (soft limit).
> **Tip:** Zero Z again at the start of each of Steps 8, 9, 14 and 17: the surface is at a different height each time.
> **Tip:** Everyday work after the build is in G54, gSender's default, so there the Z0 button and the probe work with nothing extra to select.

## Step 8 (3) - Skim the base flat

![Skim the base flat](../images/steps/ill_surface_base.png)

**You'll need:** the gcode/surface_BASE_once file for your bit, pencil, dust extraction

1. Scribble pencil lines all over the base. When every line is gone, the whole surface has been cut.
2. In gSender load gcode/surface_BASE_once_1.5in_bit.gcode (or the _1in_bit file for the smaller bit). The preview should show a zig-zag over the front 49 1/2" of the base.
3. Start the spindle and dust extraction and run it. It takes 0.5 mm (0.020") off, starting at the front-left.
4. Pencil still showing in places? Jog Z down 0.3 mm, type  G10 L20 P4 Z0  and run it again.

> **Tip:** Alarm 2 (soft limit) as soon as you press Start? Z was not zeroed in G57: see Step 8 (2).
> **Tip:** Alarm 2 part-way through? The X/Y zero is off or the files do not match the machine's real travel. Run the Restore spoilboard zeros macro; if it still happens, redo Steps 7 (3) and 7 (4).
> **Tip:** The skim removes the pencil cross. The zeros stay stored in the controller.

## Step 9 - The base job: what gets cut

![The base job: what gets cut](../images/steps/ill_base_job.png)

**You'll need:** nothing yet: this page explains the job

1. The base job cuts three things with the 1/4" end mill [[#12]](https://www.amazon.com/s?k=1%2F4+inch+upcut+spiral+end+mill+2+flute+carbide+1+inch+cut+length): 6 long grooves for the T-tracks [[#1]](https://link.amazon/B04QSCMSQ), 60 holes for threaded inserts and 35 smaller relief holes.
2. The insert holes come in pairs across each strip position: the strips will be screwed into them. Each has a shallow 12 mm recess, 2 mm deep, for the lip of a flanged insert [[#2]](https://link.amazon/B026wd0aD), and goes right through the base, because the inserts (19.8 mm) are longer than the base is thick.
3. So every insert row lies between crossbeams: a through cut over a beam would hit aluminium.
4. The relief holes are for clamp studs. Each strip later gets 5 threaded inserts on its centre line for hold-down clamps, in holes that go right through the strip. A stud screwed down through one comes out underneath. The relief hole is an empty 7.94 mm hole, 9.5 mm deep, in the base directly below, so the stud has room.
5. Without it the stud would hit the base: the clamp would not tighten, or the stud would lift the strip. Nothing goes in a relief hole.

> **Tip:** The grooves are 5.1 mm (13/64") longer than the tracks at the back. That is on purpose: the round bit leaves rounded corners that a square track end can't enter.

## Step 9 (2) - Build the base job in VCarve

**You'll need:** VCarve Pro, dxf/mm/01_BASE_dados_inserts_relief_mm.dxf

1. File > Open (or double-click the file): dxf/mm/01_BASE_dados_inserts_relief_mm.dxf. VCarve makes a job the size of the drawing and shows the Job Setup form on the left.
2. Check Job Setup, change only what differs: Single Sided. Width (X) = 1314.45. Height (Y) = 1472. Units = mm. Z Zero Position = Material Surface. XY Datum Position = bottom-left corner, Use Offset not ticked. Scale design with job size not ticked.
3. Set Thickness (Z) to what your MDF measures (about 19.45). Press OK.
4. Check: the drawing's outer rectangle lies on the edge of the white job area, with the red datum square on its bottom-left corner.
5. Move the start position, or the job stops with a soft-limit alarm: menu Toolpaths > Show Toolpaths Tab. At the top of that panel is a Material Setup box with a Set... button: press it and under Home / Start Position enter X 50, Y 50, Z 10. VCarve's default X0 Y0 is the corner of the base, which the bit cannot reach. (This is not the Material Settings button in Job Setup.)
6. Click the Layers tab on the far left edge of the window. Each layer is named after what to do with it. Layers starting REF_ are drawings only: never make a toolpath from them.

> **Tip:** Width not 1314.45 x 1472? You have opened the wrong file or the inch one (dxf/inch/). Check the file name in the title bar.

## Step 9 (2b) - Make the five base toolpaths

![Make the five base toolpaths](../images/steps/ill_tp_base.png)

**You'll need:** VCarve Pro, with the job from the last page open, pages G-code 4 and G-code 6

1. Make one Pocket toolpath per row: right-click the layer > Select Layer Vectors, Pocket Toolpath, type Start and Cut from the row, type the name, Calculate, Close. Clear Pocket = Offset, Climb.
2. Dado test is one groove only, so you can try a track before cutting all six: click an empty spot, click the outline of the LEFTMOST groove, then make the pocket with the Dados numbers.
3. Insert holes and Relief holes: also tick Ramp Plunge Moves, distance 5 mm.
4. Recess and hole are two circles around the same centre. Never select both together: VCarve would cut a ring and leave a plug.
5. Preview All Toolpaths and look: 6 grooves, pairs of holes beside them, single smaller holes between.
6. Save Toolpath: tick ONE toolpath at a time, post-processor Grbl (mm) (*.gcode). You get five files.

> **Tip:** Never make a toolpath from a REF_ layer.
> **Tip:** Why Pocket and not Drill? Each hole is wider than the bit, so the bit has to circle inside it.

## Step 9 (3) - Run the base job

![Run the base job](../images/steps/st_base_close.png)

**You'll need:** 1/4" centre-cutting end mill [[#12]](https://www.amazon.com/s?k=1%2F4+inch+upcut+spiral+end+mill+2+flute+carbide+1+inch+cut+length), the toolpath files from the last page, one T-track [[#1]](https://link.amazon/B04QSCMSQ)

1. Fit the 1/4" end mill [[#12]](https://www.amazon.com/s?k=1%2F4+inch+upcut+spiral+end+mill+2+flute+carbide+1+inch+cut+length) and home. Set up as in Step 8: G57, no X or Y zeroing.
2. Zero Z on the skimmed base top (paper under the bit, or your touch plate).
3. Run Dado test. Lay a track in the groove: it should drop in with no side play and sit flush or a hair low. Too tight or loose? Correct the tool diameter and re-make the toolpath.
4. Run Dados (it re-cuts the test groove harmlessly), then Insert recesses, Insert holes and Relief holes.
5. Vacuum out every groove and hole.

> **Tip:** Type  G57  in the console as the LAST thing before Start. Every alarm reset puts the controller back in G54, where the job is 50 mm off and stops with Alarm 2.
> **Tip:** If a job is interrupted, home again and re-run that toolpath: it lands in the same place.
> **Tip:** Check one insert hole with an insert before running all of them: it should start by hand and need the tool after a turn or two.

## Step 10 - Square the groove fronts, test the tracks

![Square the groove fronts, test the tracks](../images/steps/ill_dado_front.png)

**You'll need:** sharp chisel (3/4" or narrower), steel rule, 6 T-tracks [[#1]](https://link.amazon/B04QSCMSQ)

1. The bit could not reach the front edge, so each groove stops 1/8" short of it with rounded corners. Pare the red area away with the chisel, down to the groove floor, so the groove runs out through the front edge at full width.
2. Slide each track in from the front until its front end is flush with the front edge of the base.
3. Lay a steel rule across the groove: the track must be flush with the MDF or up to 0.25 mm (0.010") below it, never above.
4. A track that stands proud: deepen the grooves a little (re-run Dados 0.1 mm deeper). A track more than 0.25 mm low: lay strips of tape under it.

> **Tip:** Chisel with the flat side against the groove wall and take thin slices. MDF pares easily.
> **Tip:** Open at the front means T-bolts can be slid into the tracks from the front later.

## Step 11 - Screw the tracks down

![Screw the tracks down](../images/steps/st_tracks_close.png)

**You'll need:** #6 x 3/8" flat-head screws [[#9]](https://link.amazon/B0aMTPkno) (or what fits your track), 1.5 mm (1/16") drill bit, drill/driver

1. With each track in place and flush at the front, mark through its screw holes, or drill straight through them: a 1/16" pilot about 6 mm (1/4") deep.
2. Drive the screws until the heads sit below the bottom of the slot. Only 9.9 mm (25/64") of MDF is left under the groove, so the screw must not be longer than 10 mm (3/8").
3. Slide a T-bolt along the whole length of every track. It must pass over every screw head without catching.

> **Tip:** The strips will hold the tracks down along both edges. These screws only stop the track sliding.
> **Tip:** If a screw head catches the T-bolt, countersink the track hole slightly or use a smaller-headed screw.

## Step 12H - Rip the strips by hand  (BY HAND route)

![Rip the strips by hand](../images/steps/ill_rip.png)

**You'll need:** table saw or track saw, tape measure, pencil

1. You need 7 strips, all 1219.2 mm (48") long: the two EDGE strips S1 and S7 195.0 mm (7 11/16") wide, and S2-S6 173.3 mm (6 13/16") wide. They come from the two strip blanks kept in Steps 4 and 5 (each about 1146 x 1245 mm (45 1/8" x 49")).
2. Rip blank 1 along its long side. First rip one edge strip at 195.0 mm (7 11/16") (S1), then set the fence to 173.3 mm (6 13/16") and rip 5 more (S2-S6).
3. Blank 2: rip S7 at 195.0 mm (7 11/16"), then a few spares at 173.3 mm (6 13/16"), so a replacement is ready when you need one.
4. Crosscut every strip to 1219.2 mm (48"). Take a little off BOTH ends, so both are square and clean.
5. Stack them and check: all the same length within 1 mm. Label each on the BOTTOM: S1 to S7 (left to right on the bed) with an arrow to the FRONT. Mark the spares SP.

> **Tip:** Width within 0.8 mm (1/32") is fine: spacers set the gaps and the holes are drilled in place. Edge strips: no wider than 197 mm or they won't fit between the frame rails.
> **Tip:** Length matters more: every front end sits flush with the front of the base.

## Step 12M - Machine-cut strips: set up the blank  (MACHINE route)

![Machine-cut strips: set up the blank](../images/steps/ill_machine_strips.png)

**You'll need:** 1/4" compression or downcut bit [[#13]](https://link.amazon/B07atre4W), 6 wood screws (or T-track clamps [[#16]](https://link.amazon/B09QxnuOI)), AutoZero touch plate

1. Each blank gives 6 strips: one 195 mm edge strip and five 173.3 mm. Run this job twice: blank 1 gives S1-S6, blank 2 gives S7 + 5 spares.
2. Lay the blank on the bed with its long side (1245 mm) running LEFT-RIGHT, about 25 mm behind the front edge of the base and centred left-right (picture).
3. Fasten it with 3 screws along the front edge and 3 along the rear edge, each about 12 mm in from that edge. Not on the ends: the cut runs there. Tracks already in? Use T-track clamps [[#16]](https://link.amazon/B09QxnuOI) instead.
4. Fit the 1/4" bit. In the Workspace menu choose G55 (the spare one), so G54 and G57 stay untouched.
5. Put the touch plate on the blank's front-left corner and probe XYZ (Probe tab). If the bit can't reach it, slide the blank a little right or back.

> **Tip:** Why sideways? The X travel is the longer one, so a 48" strip plus the bit fits.
> **Tip:** First set only: cut on the bare base BEFORE Step 8, so the skim cleans up the shallow marks the cut leaves.

## Step 12M (2) - Machine-cut strips: make the toolpath  (MACHINE route)

![Machine-cut strips: make the toolpath](../images/strip_nest.png)

**You'll need:** VCarve, 04_STRIP_NEST_blank_mm.dxf from dxf/mm

1. File > Open 04_STRIP_NEST_blank_mm.dxf. In Job Setup check the size reads 1244.6 x 1146.2 mm, set Thickness to your blank (19.45 mm), Z zero = Material Surface, XY datum = bottom-left. OK.
2. Toolpaths tab > Material Setup Set... > Home/Start Position X 0, Y 0, Z 10 (the blank's corner, which you just probed).
3. In the Layers list right-click STRIP_PROFILE_OUTSIDE > Select Layer Vectors. Open Profile Toolpath.
4. Start depth 0, Cut depth 19.65 mm. Tool: your 1/4" (6.35 mm) bit, pass depth 6.6 mm (3 passes). Machine vectors: Outside.
5. Tick Add tabs: length 10 mm, thickness 3 mm. Edit Tabs > Constant Number 8, then drag any tab off the short ends. Name it Strips, Calculate, then save it with the Grbl (mm) post as 04_strips_mm.gcode.

> **Tip:** Every field is explained on page G-code 5. Red marks are the tabs. The cut goes 0.2 mm into whatever is under the blank: fine on a spoilboard.
> **Tip:** Check in gSender (Outside, 6.35 mm bit): X 9.5 to 1235.1, Y 20.2 to 1126.0, lowest Z -19.65.

## Step 12M (3) - Machine-cut strips: run it  (MACHINE route)

![Machine-cut strips: run it](../images/steps/ill_machine_strips.png)

**You'll need:** gSender, utility knife or flush-cut saw, sandpaper

1. In gSender load 04_strips_mm.gcode. Type  G55  in the console as the last thing before Start (after any alarm the controller goes back to G54).
2. Use Outline to check the path stays inside the blank and clear of the screws. Then Start, with the dust shoe on.
3. When it ends, take out the screws and lift the blank off. Cut the tabs with a utility knife or flush-cut saw and sand the marks flush.
4. Label each strip on the BOTTOM with an arrow to the FRONT. The wide one is S1 (blank 2: S7), the rest S2-S6 (blank 2: spares SP).
5. Repeat Steps 12M to 12M (3) for blank 2.

> **Tip:** Feeds: 18000 rpm, 2500 mm/min (page G-code 3). Slow down if the strips chatter near the end of the last pass.

## Step 13 - Lay the strips in place

![Lay the strips in place](../images/steps/st_strips_half.png)

**You'll need:** a slot spacer [[#24]](https://link.amazon/B0gP1p1Oa) (Step 3: flat bar, 7th T-track or 3/8" drill bits), T-track clamps [[#16]](https://link.amazon/B09QxnuOI)

1. Put a spacer in the first slot. Lay S1 (wide) to its left, front end flush with the front of the base, pushed right against the spacer. Its outer edge ends about 0.5 mm in from the base edge.
2. Move the spacer along: each next strip goes against it, S7 (wide) last on the right.
3. Lay the REAR RAIL tight behind the strips, centred left-right.
4. Clamp each strip with T-track clamps [[#16]](https://link.amazon/B09QxnuOI) in the neighbouring slots. Hold the rail with two clamps reaching back over it.
5. Optional: lay the FILLER [[#25]](https://link.amazon/B04SkO0yA) behind the rail with a 1.5 mm (1/16") gap and fasten it by hand with 6 countersunk #8 x 1" wood screws.

> **Tip:** The picture shows the first four strips laid; the holes come in the next step.
> **Tip:** Before you lay S1 and S7: the outer 13 mm (left) and 6 mm (right) of the base are beyond the skim, so they stand proud. Rip a rabbet 17 mm wide x 1.5 mm deep along the BOTTOM outer edge of S1 and S7 (table saw), so they sit flat.

## Step 13 (2) - Spacers in the slot gaps

![Spacers in the slot gaps](../images/steps/ill_spacers.png)

1. A spacer is anything exactly 9.5 mm (3/8") thick that drops into the slot opening and stands up between two strips. Check with calipers that it slides in without forcing.
2. Best: a 3/8" x 3/4" (9.5 x 19 mm) aluminium flat bar, 900-1200 mm long, from a hardware store's metal rack or Amazon.
3. A spare T-track [[#1]](https://link.amazon/B04QSCMSQ) turned on its side works too: its height becomes the gap.
4. No bar? Use 3/8" drill bits held by their shanks, two per gap, one near each end.
5. One spacer is enough: lay a strip against it, clamp the strip, then move the spacer to the next gap.

> **Tip:** The strips cover the edges of each track and leave only the slot open.

## Step 14 - The top job: what gets drilled

![The top job: what gets drilled](../images/steps/ill_top_job.png)

**You'll need:** nothing yet: this page explains the job

1. The strips are drilled where they lie. That is what makes every screw hole land exactly over its insert in the base.
2. Each strip gets 8 counterbored screw holes (black with a gold centre), 6 dog holes (purple) and 5 clamp-insert holes (gold with a black rim).
3. S1, S7 and the rear rail also get pin holes (blue), and S2 gets one for the datum square. The rear rail gets 4 screw holes and 2 pin holes.
4. The grid lines are also in this file, but they are engraved later, after surfacing (Step 17).

> **Tip:** Layer names start with the piece: S1_, S2_ ... S7_, RAIL_. To re-drill one replacement strip later, select only that strip's layers.

## Step 14 (2) - Build the top job in VCarve

![Build the top job in VCarve](../images/steps/ill_tp_top.png)

**You'll need:** VCarve Pro, dxf/mm/02_TOP_strips_rail_holes_grid_mm.dxf, pages G-code 4 and G-code 6

1. File > Open the DXF. Job Setup as in Step 9 (2): 1314.45 x 1472 mm, Material Surface, bottom-left, your MDF thickness. Home / Start Position X 50, Y 50, Z 10.
2. Each row uses the same layer of every strip and the rail. Hide all layers, show only those (S1_CBORE, S2_CBORE ... RAIL_CBORE), press Ctrl+A, then make the Pocket toolpath with the row's numbers.
3. 2 Screw holes: START depth 12.7, cut depth 7.75. VCarve adds them. Never type 20.45 as the cut depth here.
4. 0 Pin test: one click on a single S1 pin hole, same numbers as 3 Pin holes.
5. Preview, then save six files with the Grbl (mm) post. Leave the GRID layers for Step 17.

> **Tip:** Why 20.45 mm? Strip thickness plus 1 mm, because MDF is never exactly its nominal size. If yours is thicker than 19.45 mm, use your thickness + 1 mm.
> **Tip:** Under every screw hole is the empty 12 mm recess, so the over-cut hits nothing: that is why the base inserts [[#2]](https://link.amazon/B026wd0aD) go in later (Step 15).

## Step 14 (3) - Run the top job

![Run the top job](../images/steps/st_strips_all.png)

**You'll need:** 1/4" centre-cutting end mill [[#12]](https://www.amazon.com/s?k=1%2F4+inch+upcut+spiral+end+mill+2+flute+carbide+1+inch+cut+length), the six toolpath files, one dowel pin [[#6]](https://www.amazon.com/s?k=3%2F8+x+1-1%2F2+dowel+pins)

1. Check every strip is clamped and no clamp sits where a hole will be drilled (compare with the top-view picture in Step 3).
2. Home, then set up as in Steps 8 and 8 (2): G57, no X or Y zeroing, Z zero on top of a strip.
3. Run 0 Pin test and try a dowel pin [[#6]](https://www.amazon.com/s?k=3%2F8+x+1-1%2F2+dowel+pins) in the hole. It should push in by hand with no wobble. Too tight? Set Pocket Allowance to -0.025 in Pin test and 3 Pin holes (0.05 mm wider), Calculate, save and run the test again. Too loose: +0.025, and test on a different hole.
4. Run the rest: 1 Counterbores, 2 Screw holes, 3 Pin holes, 4 Dog holes, 5 Clamp holes. Move a clamp between files if it is in the way, one at a time, so the strips never shift.
5. Vacuum the chips out of the holes.

> **Tip:** All holes go through the strip only. The matching holes in the base are already there.
> **Tip:** If a strip moves while its clamp is off, push it back against its spacers before the next file.

## Step 15 - Lift the strips, drive the base inserts

![Lift the strips, drive the base inserts](../images/steps/ill_insert_base.png)

**You'll need:** 60 FLANGED inserts [[#2]](https://link.amazon/B026wd0aD) (with a lip), bolt about 40 mm long + nut, or an insert tool [[#4]](https://link.amazon/B0gYP55Z5) / hex key, drill/driver or wrench

1. Number every strip (S1-S7) and the rail in pencil and mark which end is the front. Unclamp, lift them off, leave the spacers in.
2. Thread a nut onto the bolt, then thread an insert on after it. Tighten the nut down against the insert so they turn together.
3. Start the insert in one of the LARGER holes (9.1 mm (23/64")) by hand, keeping the bolt upright. Drive it in slowly until the lip sits down in the recess, below the surface of the MDF. Its lower end comes out about 2 mm under the base: that is expected.
4. Back the nut off a quarter turn and unscrew the bolt. The insert stays in.
5. Repeat for all 60. Leave the 35 SMALLER holes on the centre lines empty.

> **Tip:** Look from two sides while you start each one: an insert that goes in crooked won't line up with its strip screw.
> **Tip:** Measure the lip of your inserts before cutting: the recess is 12 mm wide and 2 mm deep. A lip left standing proud would hold the strip off the base.
> **Tip:** The base inserts [[#2]](https://link.amazon/B026wd0aD) go in now, not before the top job: the screw holes in Step 14 cut 1 mm into the empty recesses, where the inserts would have been in the way.

## Step 15 (2) - Fit the clamp inserts, lay the strips back

![Fit the clamp inserts, lay the strips back](../images/steps/ill_flip.png)

**You'll need:** 35 FLUSH 1/4-20 inserts [[#3]](https://link.amazon/B00vCiCtv), 13 mm or shorter, insert tool [[#4]](https://link.amazon/B0gYP55Z5), or a 1/4-20 bolt with two nuts locked together, a 1/4-20 stud, thin CA glue (optional)

1. Test first: drive one insert into an offcut of the same MDF, in a 9.1 mm hole. It must go in straight, take firm effort and not bulge the face.
2. Turn a strip upside down on a flat bench. Its clamp-insert holes are the 5 small holes on the centre line, between the big dog holes.
3. Optional: a few drops of thin CA in each hole, left 5 minutes, hardens the MDF so the threads hold better.
4. Drive each insert square to the face until it sits flush to 0.5 mm below. Nothing may stick out: the strip must lie flat on the base.
5. Thread a stud in by hand to check it runs freely. Turn the strip back and lay it in its place, front flush, tight against the spacers. Repeat for each strip.

> **Tip:** Inserts put in from below can't pull out: the clamp pulls them deeper into the wood. A stud that binds means a crooked insert: back it out and drive it again.

## Step 16 - Screw the strips down

![Screw the strips down](../images/steps/ill_screw.png)

**You'll need:** 1/4-20 x 5/8" low-head socket screws [[#5]](https://www.amazon.com/s?k=1%2F4-20+x+5%2F8+low+head+socket+cap+screw), the hex key that fits them

1. Check one screw first: the head (12.4 mm) must drop into a counterbore (13.5 mm) without touching the sides, and sit below the top.
2. Screw each strip and the rear rail down through the counterbored holes into the base inserts [[#2]](https://link.amazon/B026wd0aD). Start every screw in a strip by hand before tightening any.
3. Snug, not tight: MDF crushes.
4. Pull the spacers out.

> **Tip:** Head won't drop in? The counterbores were cut smaller than 13.5 mm. Clamp the strips in place, correct the tool diameter in 1 Counterbores, Calculate, save and run only that file.
> **Tip:** A screw that won't start: the strip has shifted. Loosen the others, nudge the strip against its spacer and try again.

## Step 17 - Skim the top flat

![Skim the top flat](../images/steps/ill_surface_top.png)

**You'll need:** surfacing bit [[#11]](https://link.amazon/B0hTFifqE), the gcode/surface_TOP_strips_rail file for that bit, pencil

1. Take out all dogs, pins, clamps and spacers. Check every strip screw is down in its counterbore.
2. Scribble pencil lines over all the strips and the rear rail.
3. Fit the surfacing bit [[#11]](https://link.amazon/B0hTFifqE) and home. Set up as in Steps 8 and 8 (2): G57, no X or Y zeroing, Z zero on the highest point of the top.
4. Run gcode/surface_TOP_strips_rail_1.5in_bit.gcode. Each run takes 0.4 mm (0.016") off.
5. Pencil left anywhere? Lower Z0 by 0.3 mm and run it again, until every line is gone.

> **Tip:** The strips and the rear rail end up in one flat plane, parallel to the machine's own travel. The filler [[#25]](https://link.amazon/B04SkO0yA) behind sits lower, so 8 ft sheets slide straight over it.
> **Tip:** The screw heads are 10.0 mm (25/64") down, far below the cut.
> **Tip:** The bit can't reach the outer 13 mm of S1 or 6 mm of S7, so a small ledge is left there. Sand or plane it flush after each skim.

## Step 17 (2) - Engrave the grid

![Engrave the grid](../images/steps/ill_grid.png)

**You'll need:** 60 degree V-bit [[#14]](https://link.amazon/B0gROjrY9), 1/4" shank, touch plate, gcode/engrave_GRID_60deg_vbit.gcode, vacuum

1. Do it straight after the skim (Step 17). Take out every dog, pin, stud and clamp: the lines run right across the top.
2. Fit the V-bit [[#14]](https://link.amazon/B0gROjrY9) and home. Choose G57 in the Workspace menu. Don't zero X or Y: the file uses the stored G57 zero.
3. Zero Z only, on the skimmed top, with the touch plate (Probe > Z). Probe slowly: a V-bit tip chips easily.
4. Load engrave_GRID_60deg_vbit.gcode. Click Outline: the bit should trace a 1200 mm square, its back edge on the rear rail. Then Start. It runs about 50 minutes at 18000 rpm.
5. When it ends, vacuum the lines clean. A wipe of sanding sealer keeps them crisp.

> **Tip:** A 1 mm deep border goes round first, then 94 lines inside it, each one cut from border to border over holes and slot gaps. Measured from the DATUM, so you read G54 positions straight off the board.
> **Tip:** The next skim removes the grid: run this file again after every skim.

## Step 17 (3) - The grid in VCarve instead (optional)

![The grid in VCarve instead (optional)](../images/steps/ill_vcarve_grid.png)

**You'll need:** VCarve + your top job from Step 14 (2), 60 degree V-bit [[#14]](https://link.amazon/B0gROjrY9)

1. Skip this page if you ran the ready-made file in Step 17 (2): it cuts the same grid.
2. Open the top job you made in Step 14 (2): the grid is already in it. Hide every layer except the two GRID layers.
3. Toolpath 1: right-click GRID_MINOR_25mm > Select Layer Vectors. Click the PROFILE Toolpath icon (not V-Carve). Start 0, Cut 0.5, Tool = 60 degree V-bit [[#14]](https://link.amazon/B0gROjrY9), Machine Vectors = On, no tabs. Name it Grid minor, Calculate.
4. Toolpath 2: click an empty spot, then the same with GRID_MAJOR_100mm and Cut 1. Name it Grid major, Calculate. The border is on this layer.
5. Both use the same bit. Save each with the Grbl (mm) post and run them as in Step 17 (2): G57, Z zeroed on the top.

> **Tip:** Why not V-Carve? It fills closed shapes such as letters and works out the depth from their width. Grid lines have no width: Profile, On, follows the line at the depth you type.
> **Tip:** Check in gSender: both files X 50.0 to 1250.0, Y 50.0 to 1250.0; lowest Z 0.5 (minor) and 1 (major) below zero.

## Step 18 - Datum square: set up the job in VCarve

![Datum square: set up the job in VCarve](../images/steps/ill_sq_job.png)

**You'll need:** 3/4" offcut at least 13 1/2" (343 mm) square, calipers, VCarve + dxf/mm/03_DATUM_SQUARE_mm.dxf

1. Measure the offcut's thickness with calipers and write it down.
2. In VCarve: File > Open > dxf/mm/03_DATUM_SQUARE_mm.dxf. The Job Setup form opens on the left.
3. Fill it in as in the picture and press OK. You see an L with 4 circles inside a square.
4. Menu Toolpaths > Show Toolpaths Tab. In the Material Setup box at the top press Set.... Enter: Clearance (Z1) 5 mm, Home / Start Position X 0, Y 0, Z gap 10 mm. OK.
5. File > Save As: Datum square.crv.

> **Tip:** Machine Bed is the better choice here: the bit always stops 0.25 mm into the spoilboard, even if the thickness is a little off. Use Material Surface only if there is no flat, clear spot beside the offcut for the touch plate.

## Step 18 (2) - Toolpath 1: the pin holes

![Toolpath 1: the pin holes](../images/steps/ill_sq_pins.png)

**You'll need:** the VCarve job from the last page

1. Click the Layers tab. Right-click SQUARE_PIN_HOLES > Select Layer Vectors. The 4 circles turn dashed magenta, the L does not.
2. In the Toolpaths tab click the Pocket Toolpath icon.
3. Fill in the form as in the picture, then click Calculate, then Close.
4. Click an empty spot in the 2D view so nothing is selected.

> **Tip:** Why Pocket and not Drill? The holes are 9.6 mm wide and the bit 6.35 mm, so it has to circle inside them.

## Step 18 (3) - Toolpath 2: the outline

![Toolpath 2: the outline](../images/steps/ill_sq_outline.png)

**You'll need:** the same VCarve job

1. Layers tab: right-click SQUARE_PROFILE_OUTSIDE > Select Layer Vectors. Now only the L is dashed magenta.
2. Click the 2D Profile Toolpath icon.
3. Fill in the form as in the picture. Don't press Calculate yet: the tabs come first, on the next page.

> **Tip:** REF_STOCK_OUTLINE is only the edge of the offcut. Never make a toolpath from it.

## Step 18 (4) - Place the tabs, calculate, preview

![Place the tabs, calculate, preview](../images/steps/ill_sq_tabs.png)

**You'll need:** the same VCarve job, outline form still open

1. In the outline form click Edit Tabs. Click the L's line at the 4 red places: two on the LEFT outer edge, two on the FRONT outer edge. A T marks each tab. Click a wrong one again to remove it. Close the tab form.
2. Click Calculate. A depth warning is normal here too: OK. Close.
3. Preview All Toolpaths. You must see: 4 round holes right through, a groove all around the L, a round pocket in the inside corner, and 4 tabs.
4. Something wrong? Double-click that toolpath in the list, correct it, Calculate again.

> **Tip:** No round pocket in the preview? The tool's diameter is set too big: it must be 7 mm or less to get in.

## Step 18 (5) - Save the two G-code files

![Save the two G-code files](../images/steps/ill_sq_check.png)

**You'll need:** the same VCarve job

1. Close the preview. In the toolpath list tick ONLY Square pins. Click the Save Toolpath icon (the diskette).
2. Post Processor = Grbl (mm) (*.gcode). Leave Visible toolpaths to one file unticked. Save Toolpath(s)..., into the gcode folder.
3. Untick Square pins, tick ONLY Square outline, and save it the same way.
4. You now have two files. Load each one in gSender and compare it with the table.
5. Go on with Step 18 (6) if you chose Machine Bed, or Step 18 (7) if you chose Material Surface.

> **Tip:** Lowest Z tells the two kinds apart: about 0 = BOTTOM, about -20 = TOP.
> **Tip:** Switching to the other way later? Change Z Zero Position in Job Setup, open and Calculate both toolpaths again, rename them, save again.

## Step 18 (6) - Cut it, zero on the spoilboard (BOTTOM)

![Cut it, zero on the spoilboard (BOTTOM)](../images/steps/ill_sq_zero_bottom.png)

**You'll need:** 1/4" end mill [[#12]](https://www.amazon.com/s?k=1%2F4+inch+upcut+spiral+end+mill+2+flute+carbide+1+inch+cut+length), touch plate, screws, the two BOTTOM files

1. Vacuum the spoilboard and the offcut's underside: a chip under it lifts it. Screw the offcut down flat through the waste, at the 4 places shown in Step 18 (4), heads sunk flush. Leave room for the touch plate beside it.
2. Choose G55 in gSender. Jog to the offcut's front-left corner and zero X and Y there.
3. Raise Z and jog beside the offcut. Lay the touch plate flat on a strip, not over a slot or a hole. Probe > Z only. Take the plate away.
4. Raise Z before moving sideways: the bit is now LOWER than the offcut's top. Type  G55 , then  G21 G90 G0 Z40 .
5. Check: jog over the offcut and type  G90 G0 Z24.4 . The tip must stop about 5 mm above the offcut. Then  G90 G0 Z40  again.
6. Load Square pins BOTTOM, compare the Z values with the picture, type  G55 , Start. Then the same with Square outline BOTTOM. Cut the tabs and sand them flush.

> **Tip:** Never run a TOP file with this zero: it would cut about 20 mm into the spoilboard.
> **Tip:** Check in gSender: X 15.9 to 327.0, Y 15.9 to 327.0 for both files together. Go back to G54 when you are done.

## Step 18 (7) - Or cut it, zero on the offcut (TOP)

![Or cut it, zero on the offcut (TOP)](../images/steps/ill_sq_zero_top.png)

**You'll need:** 1/4" end mill [[#12]](https://www.amazon.com/s?k=1%2F4+inch+upcut+spiral+end+mill+2+flute+carbide+1+inch+cut+length), touch plate, screws, the two TOP files

1. Skip this page if you used BOTTOM.
2. Clean both faces. Screw the offcut down flat through the waste, at the 4 places shown in Step 18 (4), heads sunk flush.
3. Choose G55 in gSender. Jog to the offcut's front-left corner and zero X and Y there.
4. Lay the touch plate flat on the offcut. Probe > Z only. Take the plate away. Type  G55 , then  G21 G90 G0 Z20 .
5. Check: jog over the offcut and type  G90 G0 Z5 . The tip must stop about 5 mm above it. Then  G90 G0 Z20  again.
6. Load Square pins TOP, compare the Z values with the picture, type  G55 , Start. Then the same with Square outline TOP. Cut the tabs and sand them flush.

> **Tip:** Here the thickness in Job Setup matters: 0.5 mm too much cuts 0.75 mm into the spoilboard, 0.5 mm too little does not cut through.
> **Tip:** Check in gSender: X 15.9 to 327.0, Y 15.9 to 327.0 for both files together. Go back to G54 when you are done.
> **Tip:** A BOTTOM file run with this zero only scratches the offcut, 0.25 mm deep.

## Step 18 (8) - Use the datum square

![Use the datum square](../images/steps/ill_square.png)

**You'll need:** 4 dowel pins [[#6]](https://www.amazon.com/s?k=3%2F8+x+1-1%2F2+dowel+pins)

1. Push the 4 dowel pins [[#6]](https://www.amazon.com/s?k=3%2F8+x+1-1%2F2+dowel+pins) through the square into the 4 pin holes at the front-left of strip S1. The square's inside corner now sits exactly on the DATUM.
2. Every job: push the workpiece into the corner against both inside edges and clamp it.
3. In VCarve set the job's XY datum to bottom-left. Set Safe Z and the start position as in Step 18 (9). In gSender choose G54 and zero Z. That's all: X and Y are already right.
4. Lift the square off its pins when you need the whole bed.

> **Tip:** Test it once: cut a 100 mm square outline at X25 Y25 in a scrap pushed into the corner. Its edges should be 25 mm from the scrap's edges.
> **Tip:** Any bit works with the square, but keep it off the green L and its pins. Cutting a part out: draw it at least 8 mm inside the workpiece's left and front edges for a 1/4" bit, 14 mm for a 1/2" bit (bit diameter + a little).
> **Tip:** Cutting closer than that, or surfacing right over those two edges? Clamp the work, then lift the square and its pins off before Start. The zero stays.

## Step 18 (9) - Keep the bit off the datum square

![Keep the bit off the datum square](../images/steps/ill_sq_clear.png)

1. Safe Z: in VCarve, Material Setup > Set..., give Clearance (Z1) the number from the table. Z1 counts from the top of the workpiece, wherever Z0 is. Taller clamps? 5 mm above the tallest clamp instead.
2. Start position: in the same window enter X 50, Y 50 instead of X 0, Y 0, and a Z gap at least as big as Z1. X0 Y0 is the corner of the square itself: half of the bit would stand over it.
3. Side distance: the square fills X -25 to 280, Y -25 to 0 along the front, and the same turned along the left (G54). Below its top the bit's centre must stay more than half a bit from it: over X 3.2, Y 3.2 for a 1/4" bit, over 6.4 for a 1/2" bit.
4. Bit length: when you cut deep close to the square, let the bit stick out at least 25 mm, or the collet nut comes down on it. Pins must not stand above the square.
5. Before Start: lift the bit well up before Outline, then check that the smallest X and Y in gSender's file info are above those values.
6. Not enough room? Clamp the work, lift the square and pins off, then Start. Always take it off for surfacing.

> **Tip:** Calculate and save all toolpaths again after changing Safe Z or the start position.

## Step 19 - Full 4x8 sheet - pass 1

![Full 4x8 sheet - pass 1](../images/steps/ill_fullsheet1.png)

**You'll need:** 2 roller stands [[#20]](https://link.amazon/B0aVIChBI), dowel pins [[#6]](https://www.amazon.com/s?k=3%2F8+x+1-1%2F2+dowel+pins), screws or plastic brads [[#27]](https://link.amazon/B0ip3IS1l)

1. Once only: select G57, type  G21 , then  G0 X50 Y12.7 , then  G10 L20 P3 X0 Y0. That saves the sheet origin as G56.
2. Remove the datum square. Put pins in the 3 edge-stop holes on the left and in the 2 end-stop holes in the rear rail (the orange dots).
3. Slide the sheet in from the front with its long edge against the left pins, and push it back until its far end touches an end-stop pin. The near half rests on a roller stand [[#20]](https://link.amazon/B0aVIChBI).
4. Fasten it in the waste margins, then pull the two end-stop pins. In G56 cut the two pin holes first, push pins through them into the board, then cut the rest of TILE 2 (the far half of your drawing).

> **Tip:** In VCarve Pro: job 1219.2 x 2438.4 mm (48 x 96"), Toolpaths > Tiling, tile height 1219.2 mm. Draw the two 9.58 mm pin holes at X 25.4 and 1193.8, Y 1219.2. Keep parts 32 mm (1 1/4") away from the long edges.
> **Tip:** The long edge sets the angle: a sheet end that is not square touches only one end pin, which is fine. The far end is now Y 2438.4 of your drawing.

## Step 20 - Full 4x8 sheet - pass 2

![Full 4x8 sheet - pass 2](../images/steps/ill_fullsheet2.png)

1. Pull the two blue pins (the left edge-stop pins can stay) and slide the sheet straight back until the holes line up with the rear row.
2. Drop the pins in. The sheet is now exactly 48" (1219 mm) further back.
3. Fasten it and cut TILE 1 (the near half of your drawing), still in G56.

> **Tip:** No stop pins are needed at the front for this pass: the two blue pins sit in holes the machine cut itself, so they place the sheet more exactly than any edge could.
> **Tip:** Nothing at the back of the machine may stand higher than the board surface (end-stop pins out!), and keep 4 ft (1.2 m) clear behind it.

## Step 21 - Replace a worn strip

![Replace a worn strip](../images/steps/ill_replace.png)

1. Replace a strip when about 3 mm (1/8") is left above the screw heads. With low-head screws [[#5]](https://www.amazon.com/s?k=1%2F4-20+x+5%2F8+low+head+socket+cap+screw) that is after about 6.8 mm (17/64") of surfacing.
2. Cut the new one by hand (12H) or on the machine (12M), then repeat Steps 13-17 for that strip only (no base inserts [[#2]](https://link.amazon/B026wd0aD): they stay in).

> **Tip:** The base, tracks, datum and grid positions never change.

## Step 22 - Hold your work down

![Hold your work down](../images/steps/ill_holddown.png)

**You'll need:** T-track clamps [[#16]](https://link.amazon/B09QxnuOI), bench dogs [[#17]](https://link.amazon/B018vtDhA), 1/4-20 studs + knobs [[#19]](https://link.amazon/B0b0aOr1E)

1. A  T-track clamps [[#16]](https://link.amazon/B09QxnuOI): slide a T-bolt into a track from the front, bring the stud up through the slot gap, and clamp over the edge of the work. Put a block the same height as the work under the back of the clamp.
2. B  Bench dogs [[#17]](https://link.amazon/B018vtDhA): two dogs in one strip make a straight fence, a third in the next strip makes an end stop. Push the work against them and clamp it.
3. C  Clamp inserts [[#3]](https://link.amazon/B00vCiCtv): a 1/4-20 stud in a gold insert in a strip, with a clamp bar over it. Step by step on the next page.
4. Thin or small parts: double-sided tape, or blue tape and CA glue, straight onto the strips. Screws or plastic brads [[#27]](https://link.amazon/B0ip3IS1l) into the strips are fine too: the strips are sacrificial.

> **Tip:** Before every job, check in the preview that no toolpath crosses a clamp, a dog or a stud.
> **Tip:** T-bolt studs must be 19 mm (3/4") longer than on a bare track, because the strip sits on top of it.
> **Tip:** Take dogs, pins and studs out before surfacing.
> **Tip:** Want to make your own? Clamps_Guide.pdf has cam clamps, clamp bars, wedges and packers, cut from one 342 x 514 mm sheet.

## Step 22 (2) - Clamping with the strip inserts

![Clamping with the strip inserts](../images/steps/ill_clamp_insert.png)

**You'll need:** 1/4-20 stud (work thickness + about 45 mm), clamp bar + step block [[#18]](https://link.amazon/B06V3iO66), washer + star knob [[#19]](https://link.amazon/B0b0aOr1E)

1. Pick the inserts nearest the work. They are on each strip's centre line at Y = 204, 407, 610, 814, 1017 mm in G54 (from the datum), on X = 59, 242, 424, 607, 790, 973, 1156 mm.
2. Thread the stud in by hand at least 10 full turns. Never force it: if it stops hard it has reached the bottom of the relief hole, so back it out one turn, or it pushes the strip up.
3. Slip the bar's slot over the stud. Nose 10-15 mm onto the work, heel on the step block [[#18]](https://link.amazon/B06V3iO66) at the work's height or a step higher.
4. Slide the bar so the stud is as close to the work as it can be, then add the washer and star knob [[#19]](https://link.amazon/B0b0aOr1E). Hand tight only: the insert sits in MDF.
5. Use two or more clamps, on opposite sides of the work.

> **Tip:** Clamps stand well above the work. In VCarve set Safe Z (Material Setup) higher than the tallest clamp, and check the gSender Outline clears every clamp.
> **Tip:** Vacuum chips out of the inserts before you surface, so studs thread in cleanly afterwards.

## Optional - A Z floor just above the T-tracks

![A Z floor just above the T-tracks](../images/track_section.png)

**You'll need:** your longest bit, a slip of paper

1. Home the machine. In the gSender console send $$ and check $20=1 (soft limits on). Write down your $132 value (Z travel in mm) so you can put it back.
2. Fit your LONGEST bit. Jog over a slot gap and lower Z slowly until the tip just pinches a slip of paper on top of a T-track [[#1]](https://link.amazon/B04QSCMSQ).
3. Read the MACHINE Z position (MPos, not the work position). It is a negative number, for example -118.4.
4. Send $132= that distance less 0.5 mm, without the minus sign: for example $132=117.9. The controller now refuses any move that takes the spindle lower.

> **Tip:** The limit follows the spindle, not the tip of the bit. A LONGER bit can still reach the track: redo this when you fit one. A shorter bit stops higher by the difference in length.
> **Tip:** A job that tries to go below the floor stops with a soft-limit alarm; a jog is simply refused. Tool-length offsets are not taken into account.
> **Tip:** The tracks sit 19.4 mm (49/64") below the work surface and a normal through-cut goes only 0.2-0.5 mm into the strips, so this is a backstop against a wrong Z zero, not a substitute for zeroing carefully.

## Reference - Bed size and cutting limits

![Bed size and cutting limits](../images/layout_top.png)

1. Bed (permanent base board): X 1314.4 mm (51.75"), Y 1472.0 mm (57.95"). Two halves, front 745.5 mm and rear 726.5 mm deep; 19.4 mm (0.77") thick
2. Clear width between the Y rails: 1319.0 mm (51.93"). The widest sheet that physically fits
3. Work surface (strips + rear rail): X 1270.0 mm (50.00"), Y 1257.3 mm (49.50"). 38.9 mm (1.53") above the crossbeams
4. Spindle travel: X 1258.5 mm (49.55"), Y 1246.5 mm (49.07"). This machine's $130 / $131 less the 1.5 mm homing pull-off. Z: Sienci gives 161.3 mm (6.35"), the controller is set to 170 mm ($132)
5. Largest part profiled all round, 0.25" bit: X 1252.2 mm (49.30"), Y 1240.2 mm (48.82"). Travel minus one bit diameter, no margin. Plan on 1243.5 mm (48.96") x 1233.8 mm (48.57")
6. Largest part against the datum square (G54): X 1237.2 mm (48.71"), Y 1198.5 mm (47.18"). From this machine's measured reach

> **Tip:** X is left-right, Y is front-back. Travel lengths are this machine's controller settings ($130, $131); where the travel sits on the bed is the red dashed box, measured in Step 7.

## Reference (2) - Limits - sheets, surfacing and height

![Limits - sheets, surfacing and height](../images/track_section.png)

1. Largest pocket / engraving area (bit centre): X 1258.5 mm (49.55"), Y 1246.5 mm (49.07"). Plus the bit radius on each side
2. Area the 1.5" surfacing bit [[#11]](https://link.amazon/B0hTFifqE) covers: X 1296.6 mm (51.05"), Y 1284.6 mm (50.57"). 
3. Area the 1" surfacing bit covers: X 1283.9 mm (50.55"), Y 1271.9 mm (50.07"). 
4. Sheets longer than the travel: X 1219 mm (48") wide, Y 2438 mm (96") in 2 passes. Registration pins, Part 5; only what is under the spindle in each pass is cut
5. Height under the gantry: 119.8 mm (4.72") above the work surface (158.8 mm (6.25") above the crossbeams less the two 19.4 mm (0.77") layers)
6. Thickest through-cut: Raise Z fully and measure collet nut to work surface = H. Stock + bit stick-out must fit in H and the bit must stick out at least the stock thickness, so about H / 2

## Shopping list

"Item used" links open the product used for this build. "Search" links open an Amazon search: pick a well-reviewed listing that matches the description and size. Check the size on the page before you buy, because listings change.

*Affiliate disclosure: as an Amazon Associate I earn from qualifying purchases. Most links here are affiliate links; they cost you nothing extra.*

Also needed: 2 sheets of 4 x 8 ft, 3/4" MDF. Buy those at a local store.

| # | Item | Qty | Notes | Amazon |
|---|---|---|---|---|
| | **Hardware for the build** | | | |
| 1 | 48" T-track, 3/4" wide x 3/8" high, 3/8" slot, for 1/4" T-bolts | 6 | measure yours before cutting the dados | [item used (6-pack)](https://link.amazon/B04QSCMSQ) |
| 2 | 1/4"-20 FLANGED threaded inserts for soft wood, hex-drive (BASE) | 60 + spares | 60 in the base. Lip up to 11.5 mm across sits in a 12 mm recess; sold as 20 mm long, 19.8 mm measured (the holes go right through). 9.1 mm (23/64") hole | [item used (40-pack, buy 2)](https://link.amazon/B026wd0aD) |
| 3 | 1/4"-20 FLUSH threaded inserts for soft wood, hex-drive, no lip, 13 mm (1/2") long or less (STRIPS) | 35 + 5 spare | 5 per strip, driven from the strip's underside. Same 9.1 mm (23/64") hole. No lip, or the strip won't sit flat | [item used (50-pack)](https://link.amazon/B00vCiCtv) |
| 4 | Threaded insert installation tool 1/4-20 | 1 | keeps inserts square | [item used (kit)](https://link.amazon/B0gYP55Z5) |
| 5 | 1/4"-20 x 5/8" LOW-HEAD socket cap screws (head about 2.7 mm high) | 100 | need 60; head up to 12.7 mm across fits the 13.5 mm counterbore. Standard socket heads also fit but halve the wear life | [search](https://www.amazon.com/s?k=1%2F4-20+x+5%2F8+low+head+socket+cap+screw) |
| 6 | 3/8" x 1-1/2" steel dowel pins | 10-pack | datum square (4); for full sheets instead: edge stops (3) + end stops (2) + registration (2) | [search](https://www.amazon.com/s?k=3%2F8+x+1-1%2F2+dowel+pins) |
| 7 | #8 x 5/8" pan-head wood screws (base to crossbeams, from underneath) | 20 | 4 per crossbeam. Sienci's spec is 3/4" long; 5/8" keeps the tip well below the skimmed base top | [item used (145-pack)](https://link.amazon/B00yCSn6t) |
| 8 | 7/64" (3 mm) drill bit | 1 | pilot holes for the base screws, drilled from underneath through the crossbeam holes | [item used (20-pack)](https://link.amazon/B0el3L73d) |
| 9 | Flat-head screws for the track (#6 x 3/8" or what fits your track's countersinks) | 1 box | must not exit the 3/4" base | [item used (100-pack)](https://link.amazon/B0aMTPkno) |
| 10 | Wood glue | 1 small bottle | base seam | [item used](https://link.amazon/B01WVphm2) |
| | **Bits (1/4" shank)** | | | |
| 11 | Spoilboard surfacing bit, 1-1/2" (or 1"), 1/4" shank | 1 | surfaces the base once, then the strips and rail. Never run it above the max rpm marked on the bit | [item used](https://link.amazon/B0hTFifqE) |
| 12 | 1/4" 2-flute UPCUT spiral end mill, solid carbide, centre-cutting, 1" cut length | 1 (+1 spare) | dados, every hole, datum square. Must be centre-cutting: the small holes are plunged. Measure its real diameter and enter it in VCarve | [search](https://www.amazon.com/s?k=1%2F4+inch+upcut+spiral+end+mill+2+flute+carbide+1+inch+cut+length) |
| 13 | 1/4" COMPRESSION spiral bit, 2-flute carbide, 7/8" to 1" cut length (or a 1/4" downcut) | 1 | machine route only (Step 12M): cuts the strips out of the blank with clean top and bottom edges | [item used](https://link.amazon/B07atre4W) |
| 14 | 60 degree V-bit, 1/4" shank, carbide (a 90 degree works too, lines come out wider) | 1 | grid, 0.5-1 mm deep | [item used](https://link.amazon/B0gROjrY9) |
| 15 | Countersink bit for #8 screws (hand drill) | 1 | only for the optional filler's screws | [item used (set)](https://link.amazon/B04CIIh7P) |
| | **Work holding** | | | |
| 16 | T-track hold-down clamp kit with 2-1/2" to 3" T-bolt studs (match YOUR track's bolt: 1/4-20 or 5/16-18) | 1 kit (8 clamps) | studs must be 3/4" longer than on a bare track | [item used (2-pack, buy 4)](https://link.amazon/B09QxnuOI) |
| 17 | 3/4" round bench dogs (aluminium or brass) or low-profile CNC dogs | 4-8 | dog holes are 0.755" through the 3/4" strip; for 20 mm dogs set DOG_D = 0.790 | [item used (6-pack)](https://link.amazon/B018vtDhA) |
| 18 | CNC hold-down clamp kit, 1/4"-20: slotted clamp bars, step blocks, studs, flange nuts (for the strip inserts) | 1 kit (4-6 clamps) | must be 1/4-20 to fit the strip inserts. Studs 2" to 4" (50-100 mm): work thickness + about 45 mm | [search](https://link.amazon/B06V3iO66) |
| 19 | 1/4"-20 star knobs (through-hole or female) + flat washers | 6 | hand-tighten the clamps; snug is enough in MDF | [item used (20-pack)](https://link.amazon/B0b0aOr1E) |
| 20 | Roller stands (outfeed support for 8 ft sheets) | 2 | set to bed height | [item used (2-pack)](https://link.amazon/B0aVIChBI) |
| | **Optional** | | | |
| 21 | CNC low-profile clamps / cam clamps for 3/4" dog holes | 2-4 | push stock against the dogs | [search](https://link.amazon/B02QosD0e) |
| 22 | 1/4"-20 x 1-1/2" (38 mm) socket cap screws + 1/4" flat washers | 4 | for the shop-made cam clamps in the strip inserts (Clamps_Guide.pdf), or to bolt down a 12 mm sheet. Not longer. For an 18 mm sheet: 1-3/4" (44 mm), 9 or more | [search](https://www.amazon.com/s?k=1%2F4-20+x+1-1%2F2+socket+head+cap+screw) |
| 23 | T-track stop blocks / flip stops | 2 |  | [search](https://link.amazon/B09QgKG90) |
| 24 | SLOT SPACER: 3/8" x 3/4" aluminium flat bar, 36" to 48" long (skip it if you have a 7th T-track) | 1 | stands on edge in a slot and sets the gap between strips (Step 13). Must slide into the slot opening: check with calipers. Or use 3/8" drill bits by the shank | [search](https://link.amazon/B0gP1p1Oa) |
| 25 | 1/2" MDF or plywood, 50" x 8-1/2" (filler behind the rear rail) | 1 | any offcut; leave it out if you don't need the support | [search](https://link.amazon/B04SkO0yA) |
| 26 | #8 x 1" flat-head wood screws (filler, by hand) | 6 | countersink flush | [search](https://link.amazon/B0iuL8F9a) |
| 27 | Plastic brad nailer brads (Raptor-type) or #8 x 1-1/4 wood screws | 1 box | sheet hold-down in waste margins | [search](https://link.amazon/B0ip3IS1l) |
| 28 | Shellac / sanding sealer | 1 can | seal MDF edges against humidity | [search](https://link.amazon/B07eFGSjp) |
