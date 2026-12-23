# AltMill MK2 4x4 - Two-Layer T-Track Spoilboard

![Finished spoilboard on the AltMill: seven MDF strips with an engraved grid, six T-tracks between them and the datum square at the front left](images/altmill-t-track-spoilboard.jpg)

A permanent MDF base layer with six T-tracks [[#1]](https://link.amazon/B04QSCMSQ) set flush in dados, covered by seven replaceable top strips and a narrow rear rail. Only the tracks' slot openings stay exposed. Every hole, dado and the grid is machined by the AltMill itself, so the strips always land in the same place. Sizes are given in millimetres with inches in brackets. The DXF files come in both units (dxf/inch and dxf/mm).

## Verified specs

Checked in December 2026 against Sienci's MK2 4x4 Key Dimensions drawing and assembly manual.
- Machine: Sienci's MK2 4x4 Key Dimensions drawing gives X max travel 1265 mm (49.84"), Y max travel 1251 mm (49.25"), Z max travel 161 mm (6.35"), 159 mm (6.25") under the gantry, 1319 mm (51.93") clear between the Y rails and a frame 1472 mm (57.95") deep. Overall machine size is 1598 x 1575 mm (62.9" x 62"). This design uses TRAVEL_X = 1258.5 mm (49.55") and TRAVEL_Y = 1246.5 mm (49.07"), which are this machine's own controller settings ($130 = 1260, $131 = 1248, read 2026-12-16; $132 = 170) less the 1.5 mm homing pull-off, which the controller takes off the far end of each axis.
- Where that travel sits on the board is not published, so it was measured on this machine: the spindle centre reaches from X 31.8 to 1290.3 mm and Y 5.2 to 1251.7 mm from the base's front-left corner (1.253..50.801" and 0.203..49.278"). Every hole in this design sits at least 4.7 mm (0.18") inside that. If a homing sensor, the pull-off or $130/$131 ever change, measure again (Part 1.2) and re-run the script.
- With the optional ATC tool rack installed, Sienci quotes the 4x4's usable cutting area as 1087 mm (42.8"). Sienci doesn't say which axis; if it is Y, the 2-pass 8 ft sheet method needs 3 passes (see Part 5).
- Bed: 5 crossbeams about 75 mm (2.95") wide; the drawing gives 354.6 mm (13.96") between their bolt lines. Measured in Sienci's CAD they span 0-75, 354-428, 708-783, 1063-1137 and 1397-1472 mm from the front. The AltMill ships as a bare frame with no table surface. The surface Sienci's manual tells you to make is one sheet 1314.4 x 1219.2 mm (51.75" x 48.00") of 3/4" MDF, front edge flush with the front of the machine; it stops about 178 mm (7") short of the rear crossbeam. This base is the same width but runs the full 1472.0 mm (57.95"), so it rests on all five.
- Base fastening: Sienci's manual specifies #6 or #8 x 3/4" wood screws for the single 3/4" sheet it describes; this build uses #8 x 5/8" [[#7]](https://link.amazon/B00yCSn6t) because the base is skimmed and a tip that ends close under the surface raises a bump in MDF, right where the strips sit. Before driving any, push one screw up through a crossbeam hole and check it stands no more than 14 mm (9/16") above the beam. They are driven from UNDERNEATH through the factory holes in each crossbeam (12 holes of 0.17" per beam, 60 in all; Sienci uses 4 per beam). A screw under a dado or insert hole would break through, so use only the hole columns at X = 0.80", 24.76", 26.99", 50.95" (measured from the base's left edge). They are at least 23 mm (0.9") from every cut. These positions are scaled off the drawing: check them against your beams. They are drawn in 01_BASE as REF_CROSSBEAM_SCREW_USE / _AVOID.
- MDF: retail '3/4" 4x8' sheets measure 0.745-0.750" (18.9-19.1 mm) x 1245 x 2464 mm (49" x 97") at Home Depot and Lowe's; some sellers ship 48" x 96". The cut plans assume 1244.6 x 2463.8 mm (49.0" x 97.0"). Measure yours.
- T-track [[#1]](https://link.amazon/B04QSCMSQ): common 48" tracks are 19.1 mm (3/4") wide. Height is 9.5 mm (3/8") on most (Grizzly and similar) but 12.7 mm (1/2") on some (McMaster-Carr). The slot opening is usually 9.5 mm (3/8"). This design uses 19.0 mm (0.750") x 9.5 mm (0.375") with a 9.5 mm (0.375") opening. MEASURE YOUR TRACK and set TRACK_W/TRACK_H/SLOT_W.
- Threaded inserts: 1/4-20 soft-wood inserts (E-Z Lok / E-Z Hex type) take a 23/64" hole. The design uses 9.1 mm (0.359"). Test in a scrap of the same MDF first. The base inserts [[#2]](https://link.amazon/B026wd0aD) here are FLANGED (lipped) and 19.8 mm long, longer than the base is thick: each base hole is cut right through with a 12.0 mm (0.472") x 2.0 mm (0.079") recess for the lip, the insert ends 2.4 mm below the base, and so every insert row sits in an open span between crossbeams. The strip (clamp) inserts must be FLUSH and no longer than 13 mm.
- Seam: on the centre of beam 3 (745.5 mm (29.35") from the front). Beam 3's screw holes are about 1.1" behind the seam, so they only catch the REAR half: run a bead of wood glue [[#10]](https://link.amazon/B01WVphm2) along the seam when you lay the halves. The six tracks and seven strips also bridge it.

## Bed size and cutting limits
- Bed (permanent base board): X 1314.4 mm (51.75"), Y 1472.0 mm (57.95"). Two halves, front 745.5 mm and rear 726.5 mm deep; 19.4 mm (0.77") thick
- Clear width between the Y rails: 1319.0 mm (51.93"). The widest sheet that physically fits
- Work surface (strips + rear rail): X 1270.0 mm (50.00"), Y 1257.3 mm (49.50"). 38.9 mm (1.53") above the crossbeams
- Spindle travel: X 1258.5 mm (49.55"), Y 1246.5 mm (49.07"). This machine's $130 / $131 less the 1.5 mm homing pull-off. Z: Sienci gives 161.3 mm (6.35"), the controller is set to 170 mm ($132)
- Largest part profiled all round, 0.25" bit: X 1252.2 mm (49.30"), Y 1240.2 mm (48.82"). Travel minus one bit diameter, no margin. Plan on 1243.5 mm (48.96") x 1233.8 mm (48.57")
- Largest part against the datum square (G54): X 1237.2 mm (48.71"), Y 1198.5 mm (47.18"). From this machine's measured reach
- Largest pocket / engraving area (bit centre): X 1258.5 mm (49.55"), Y 1246.5 mm (49.07"). Plus the bit radius on each side
- Area the 1.5" surfacing bit [[#11]](https://link.amazon/B0hTFifqE) covers: X 1296.6 mm (51.05"), Y 1284.6 mm (50.57"). 
- Area the 1" surfacing bit covers: X 1283.9 mm (50.55"), Y 1271.9 mm (50.07"). 
- Sheets longer than the travel: X 1219 mm (48") wide, Y 2438 mm (96") in 2 passes. Registration pins, Part 5; only what is under the spindle in each pass is cut
- Height under the gantry: 119.8 mm (4.72") above the work surface (158.8 mm (6.25") above the crossbeams less the two 19.4 mm (0.77") layers)
- Thickest through-cut: Raise Z fully and measure collet nut to work surface = H. Stock + bit stick-out must fit in H and the bit must stick out at least the stock thickness, so about H / 2

## Design summary
- Layer 1 (permanent base): 1314.4 x 1472.0 mm (51.75" x 57.95"), no gaps, resting on all 5 crossbeams. It's two halves split front/back: FRONT 1314.4 x 745.5 mm (51.75" x 29.35") and REAR 1314.4 x 726.5 mm (51.75" x 28.60"). The seam sits on the centre of the middle crossbeam, so both edges are fully supported (about 37 mm / 1.5" each) and can't sag. A side-by-side (left/right) split is NOT used: that seam would cross the beams and hang unsupported for 279 mm (11") between each pair.
- T-tracks [[#1]](https://link.amazon/B04QSCMSQ): 6 x 1219 mm (48") running front-to-back at 182.8 mm (7.196") pitch in CNC-cut dados 19.3 mm (0.760") wide x 9.5 mm (0.375") deep, flush with the base top. Each dado is cut 5.1 mm (0.20") longer than the track at the rear, because the round bit leaves radiused corners a square track end can't enter. Centres X = 7.884, 15.080, 22.277, 29.473, 36.670, 43.866 in.
- Layer 2 (sacrificial): 7 strips 173.3 x 1219.2 mm (6.821" x 48.000"), except the two edge strips S1 and S7, which are 195.0 mm (7.677") wide so they reach out to the base edges, plus a REAR RAIL 1270.0 x 38.1 mm (50.00" x 1.50") behind them, the same thickness, drilled and surfaced together with the strips. Behind the rail the base is left bare or covered with an optional FILLER [[#25]](https://link.amazon/B04SkO0yA) 1270.0 x 214.7 mm (50.00" x 8.45") of 12.7 mm (0.50") MDF or plywood: it sits 6.7 mm (0.27") below the work surface, so it never needs surfacing and 8 ft sheets slide over it. The strips cover the track flanges (4.8 mm (0.188") each side), leave only the slot open and hold the tracks down.
- Strip mounting (repeatable): 60 x 1/4-20 inserts in the base, with counterbored 1/4-20 x 5/8" LOW-HEAD socket cap screws [[#5]](https://www.amazon.com/s?k=1%2F4-20+x+5%2F8+low+head+socket+cap+screw) (head 12.4 mm (0.488") x 2.7 mm (0.106"); 13.5 mm (0.531") x 12.7 mm (0.500") counterbore). The head top sits 10.0 mm (0.394") below the surface, which gives 6.8 mm (0.27") of surfacing wear per strip. Standard socket heads (1/4" high) also fit but halve that.
- Dog holes: 42 x 19.2 mm (0.755") holes through the strips, 6 per strip on its centreline (Y = 6, 14, 22, 30, 38, 46 in). The dog rests on the base. They're renewed with the strip.
- Clamp inserts [[#3]](https://link.amazon/B00vCiCtv): 35 x 1/4-20 inserts in the strips, 5 per strip between the dogs (Y = 10, 18, 26, 34, 42 in). They're driven from the underside, so the clamp pulls the insert into the wood. Under each one is a 7.9 mm (0.312") x 9.5 mm (0.375") relief hole in the base.
- Grid: V-engraved lines every 25 mm (0.5 mm deep) with heavier lines every 100 mm and a border (1 mm deep), measured from the DATUM and kept inside machine reach.
- Datum square: a CNC-cut L located on 4 x 9.5 mm (3/8") dowel pins [[#6]](https://www.amazon.com/s?k=3%2F8+x+1-1%2F2+dowel+pins). Its inside corner is the DATUM, 50 mm in X and 50 mm in Y from the base corner = G54 = your VCarve X0/Y0 (bottom-left). A 10.0 mm (0.39") round relief at the inside corner lets a sharp stock corner seat fully.
- Full-sheet registration: 3/8" pin holes in two columns X = 75.4 and 1243.8 mm (2.969" and 48.969"; 1" inside each long edge of a 48" sheet), rows every 50.8 mm (2") from Y = 0.5" to 46.5" plus Y = 48.5" in the rear rail. Rows 0.5" and 48.5" are exactly 1219.2 mm (48.0") apart for 8 ft sheets, and both are inside the Y travel.
- Fixturing: T-tracks, dogs, clamp inserts, pins/fences, screws or brads into the strips, tape and CA glue, and full-sheet pins.

## Do I need more T-tracks?

No. Six tracks about 183 mm (7.2") apart, plus the dogs and clamp inserts [[#3]](https://link.amazon/B00vCiCtv) between them, give a clamp point every 91 mm (3.6") across the bed and every 102 mm (4") along it. Buy clamps and longer studs instead.

## Before you start - measure these
- Machine travel: gSender console, send $$ and note $130 (X) and $131 (Y) in mm. Divide by 25.4 and set TRAVEL_X/TRAVEL_Y.
- Where the travel sits on the base (Part 1.2): REACH_X0 and REACH_Y0. Re-run make_spoilboard.py; the self-check must end with ALL CHECKS PASS. The cuts need the spindle centre to cover X 1.44-49.86" and Y 0.24-49.21".
- That the rear crossbeam's top is clear (the base rests on it), MDF thickness (THK), T-track [[#1]](https://link.amazon/B04QSCMSQ) width, height, slot opening AND length (TRACK_W/H, SLOT_W, STRIP_L) and a test hole for your inserts (INSERT_D).
- Height: the two layers put the work surface 38 mm (1.5") above the crossbeams, 19 mm (3/4") higher than the single sheet in Sienci's manual, leaving about 120 mm (4.75") under the gantry. For 8 ft sheets nothing at the front or rear of the frame may stand above that surface; allow 4 ft (1.2 m) of clear space plus a roller stand [[#20]](https://link.amazon/B0aVIChBI) at the front and the back.

## PART 1 - Permanent spoilboard (base layer, built once)

### 1.1 Manual cuts (always by hand: these parts are longer than the machine's travel)
- Sheet 1: crosscut a 1314.4 mm (51.75") piece, then rip BASE FRONT HALF 1314.4 x 745.5 mm (51.75" x 29.35"). Keep the offcut (1244.6 x 1146.2 mm (49.00" x 45.12")): it's the strip blank for Part 2.
- Sheet 2: crosscut a 1314.4 mm (51.75") piece, then rip BASE REAR HALF 1314.4 x 726.5 mm (51.75" x 28.60") and the REAR RAIL 1270.0 x 38.1 mm (50.00" x 1.50"). Optional: cut the FILLER [[#25]](https://link.amazon/B04SkO0yA) 1270.0 x 214.7 mm (50.00" x 8.45") from 0.5" MDF or plywood. Keep the offcut (1244.6 x 1146.2 mm (49.00" x 45.12")) as the second strip blank.
- Use a track saw or a circular saw against a straightedge. The base edges only need to be straight; rip the rail with parallel edges; the CNC references everything else.

### 1.2 Install and set coordinates
- The AltMill comes as a bare frame, so the base goes straight onto the crossbeams (if a sheet is already fitted, unscrew it from underneath first). Lay the FRONT HALF with its front edge flush with the front of the machine and the REAR HALF tight behind it (glue in the seam), centred between the Y rails. From underneath, drill a 3 mm (7/64") pilot hole [[#8]](https://link.amazon/B0el3L73d) up through each crossbeam hole you will use, no deeper than the screw (tape on the bit 5/8" from the tip), so the screw doesn't push up a ring of MDF between base and beam. Then drive #8 x 5/8" wood screws [[#7]](https://link.amazon/B00yCSn6t) through the crossbeam holes at X = 0.80", 24.76", 26.99", 50.95" only (4 per beam). The front half gets beams 1 and 2, the rear half beams 3, 4 and 5.
- Home the machine (always home before using these offsets). With a square, mark a cross 50 mm from the base's left edge and 50 mm from its front edge, and jog a V-bit [[#14]](https://link.amazon/B0gROjrY9) exactly over it. The spindle cannot reach the corner itself. In the gSender console, in mm mode (G21), run  G10 L20 P4 X50 Y50  (G57 = base corner) and  G10 L20 P1 X0 Y0  (G54 = DATUM).
- Measure the reach: select G57, jog slowly to the left travel limit and note the X work position, then to the front limit and note Y. Put them in REACH_X0 and REACH_Y0 (inches), run make_spoilboard.py again and use the DXFs it writes. Do not skip this: the grid, the dado fronts and all the checks depend on it.
- Check the scale: with the V-bit, prick two marks 1000 mm (40") apart along X and two along Y, and measure them with a good tape or rule. If either is off by more than 0.4 mm (1/64"), calibrate the axis in gSender before cutting anything.
- If you'll machine the strips (Part 2B), cut the first set NOW, on the bare base before it is surfaced, so the surfacing pass removes the cut marks. There are no tracks yet, so screw the blank down through its waste edges.

### 1.3 Machine the base
- Surface the base lightly, 0.5 mm (0.020"), over the whole footprint of the strips and the rear rail (front edge to just past Y = 1257.3 mm (49.5")) and across the full X reach. Ready-made programs: gcode/surface_BASE_once_1.5in_bit.gcode (or _1in_bit for the smaller bit), with Z0 set on the base top. Or pocket the SURFACE_BASE layer of 05_SURFACING in VCarve, or use gSender's Surfacing tool. Strips and rail then all sit on the same skimmed surface.
- VCarve job 1314.4 x 1472.0 mm (51.750" x 57.953"), thickness 19.4 mm (0.766"), origin bottom-left, G57. Import dxf/inch or dxf/mm 01_BASE... Toolpaths with a 6.35 mm (1/4") end mill: DADO pockets 9.5 mm (0.375") deep; INSERT holes 9.1 mm (0.359") x 19.7 mm (0.776"); CLAMP STUD RELIEF holes 7.9 mm (0.312") x 9.5 mm (0.375"). Leave every REF layer alone.
- Cut ONE dado first and test-fit a track: its top should be flush or up to 0.25 mm (0.010") low, with no side play. Adjust the depth or DADO_CLR if not, then cut the rest. The spindle stops just short of the front edge, so pare the front 6 mm (0.24") of each dado square with a chisel. Screw the tracks through their own holes with screws that can't exit the base (#6 x 3/8" [[#9]](https://link.amazon/B0aMTPkno) / M3.5 x 10 typical). Tracks start flush at the front edge, so T-bolts slide in from the front.
- Do NOT drive the base inserts [[#2]](https://link.amazon/B026wd0aD) yet: the top job cuts 1 mm into their recesses (Part 2C).

## PART 2 - Top strips (choose A or B, then do C and D)

### 2A. Manual cuts (table saw or track saw)
- Rip strip blank 1 into S1 (195.0 mm (7.677") wide) and 5 strips 173.3 x 1219.2 mm (6.821" x 48.000") (S2-S6); rip blank 2 into S7 (195.0 mm (7.677")) plus spares. The width tolerance is +/-1/32" (0.8 mm); the slot spacers set the gaps. Crosscut to 1219.2 mm (48.0") long.
- Label each strip S1 to S7 on the underside, with the front end marked. Optional: seal the edges and underside with shellac [[#28]](https://link.amazon/B07eFGSjp).

### 2B. Machine cuts (the AltMill cuts its own strips)
- Lay a strip blank (1244.6 x 1146.2 mm (49.00" x 45.12")) with its long side left-right (along X). The strips run along X because 48" + bit (about 48.3", 1226 mm) fits the 49.5472" X travel with room to spare.
- Hold the blank by its front and rear waste edges: screws into the base for the first set (no tracks yet), T-track clamps [[#16]](https://link.amazon/B09QxnuOI) for later sets. Add double-sided tape under the middle.
- VCarve job 1244.6 x 1146.2 mm (49.00" x 45.12"), origin bottom-left = the blank's front-left corner (jog to it; X/Y accuracy here doesn't matter). Import 04_STRIP_NEST_blank.dxf from dxf/inch or dxf/mm. Profile OUTSIDE each strip outline with a 6.35 mm (1/4") compression or downcut bit [[#13]](https://link.amazon/B07atre4W), 3 passes, through plus 0.2 mm (0.008"), with 3 tabs per long side (0.125" / 3 mm thick).
- The nest places one edge strip 195.0 mm (7.677") wide and 5 strips 173.3 x 1219.2 mm (6.821" x 48.000"), 7.6 mm (0.300") apart. Blank 1 gives S1-S6; blank 2 gives S7 plus 5 spares. Cut the tabs, sand the tab marks flush and label the strips.
- For later replacements, cut on top of the existing strips (that's what they're for), or with the blank raised on a scrap sheet.

### 2C. Install and drill in place (both A and B)
- Lay the strips front-flush with slot spacers (9.5 mm (0.375") drill blanks or hardwood) in each gap, then the REAR RAIL tight behind them, centred left-right. Spacer: anything exactly 9.5 mm (3/8") thick that drops into the slot opening on edge and stands up between two strips. Best: a 9.5 x 19 mm (3/8" x 3/4") aluminium flat bar, 900-1200 mm (36-48") long, from a hardware store's metal rack or Amazon. A spare T-track [[#1]](https://link.amazon/B04QSCMSQ) turned on its side works the same way (its height becomes the gap). No bar? Use 3/8" drill bits held by their shanks, or drill blanks: two per gap, one near each end. One spacer is enough: lay a strip against it, clamp the strip, then move the spacer to the next gap. Check with calipers that it slides into your slot without forcing. Hold the strips with T-track clamps [[#16]](https://link.amazon/B09QxnuOI) in the neighbouring slots and the rail with two T-track clamps reaching back over it (or a small screw near each end, clear of the hole positions).
- With 02_TOP... in G57: CBORE pockets 12.7 mm (0.500"), then the THRU, PIN, DOG and CLAMP_INSERT holes, through the strip and 1 mm more (20.45 mm). Select one piece's layers to drill a single replacement strip.
- The rear rail gets 4 machine screws and the two rear registration pin holes, all inside the machine's reach. The optional FILLER [[#25]](https://link.amazon/B04SkO0yA) behind it is out of reach: fasten it BY HAND with 6 countersunk #8 x 1" wood screws (REF_FILLER_SCREW_BY_HAND), leaving a 1.5 mm (1/16") gap to the rail so the rail can be lifted out.
- Lift the strips and drive the 60 FLANGED inserts [[#2]](https://link.amazon/B026wd0aD) into the base, square, until each lip sits below the surface in its recess.
- Lift each strip, flip it, drive its 5 clamp inserts [[#3]](https://link.amazon/B00vCiCtv) from the underside flush to 0.8 mm (1/32") below the bottom face, and flip it back. Use flush hex-drive inserts so nothing sticks out under the strip.
- Screw down with 1/4-20 x 5/8" low-head socket cap screws [[#5]](https://www.amazon.com/s?k=1%2F4-20+x+5%2F8+low+head+socket+cap+screw). Remove the spacers.

### 2D. Surface and engrave
- Surface the strips and rear rail 0.4 mm (0.016") per pass with gcode/surface_TOP_strips_rail_1.5in_bit.gcode (Z0 on the highest point of the top; repeat until the whole surface is cut), or the SURFACE_TOP layer of 05_SURFACING in VCarve. Then engrave the grid with gcode/engrave_GRID_60deg_vbit.gcode (60 degree V-bit [[#14]](https://link.amazon/B0gROjrY9), Z0 on the surfaced top): continuous lines, 0.5 mm deep every 25 mm and 1 mm deep every 100 mm, cut back and forth with a 2 mm lift between lines. Or use the GRID layers in VCarve.
- The 38.1 mm (1.5") bit reaches 13 mm (0.53") past the back of the rail, so the whole top layer is surfaced and nothing stands above it. Remove dogs, pins and clamp studs first; the low screw heads are 10.0 mm (0.394") down.

## PART 3 - Datum square (common square for VCarve)
- Cut 03_DATUM_SQUARE.dxf from a 3/4" leftover at least 343 mm (13.5") square, anywhere on the bed (job origin = the leftover's front-left corner). Z zero: best on the spoilboard beside it (VCarve: Machine Bed), so the cut stops 0.25 mm into the board whatever the leftover's thickness; or on the leftover's top (VCarve: Material Surface). Cut the 4 pin holes first, then profile OUTSIDE. The pin holes and both inside edges come from the same job, so once pinned its inside edges sit on X = 50.0 mm (2.0") and Y = 50.0 mm (2.0").
- Pin it in and push the stock into the corner. In VCarve set origin = bottom-left and run in G54. Only Z needs probing. Check it once: clamp a scrap in the corner, cut a 100 mm (4") square profile at X1 Y1, and measure that its edges are 25.4 mm (1") from the scrap's edges.

## PART 4 - Using the dogs and clamp inserts
- Dogs: two dogs in a row make a fence, and a third in the next strip makes a stop. Clamp with T-track clamps [[#16]](https://link.amazon/B09QxnuOI) or a cam clamp in a dog hole. Keep dogs lower than the stock.
- Clamp inserts [[#3]](https://link.amazon/B00vCiCtv): thread a 1/4-20 stud into the strip's insert at least 10 full turns; it may reach at most 28.0 mm (1.10") below the work surface, into the base relief hole, and must never bottom out there or it jacks the strip up. Slot a clamp bar over it with the nose on the work and the heel on a step block [[#18]](https://link.amazon/B06V3iO66) the same height as the work or slightly higher, keep the stud closer to the work than to the heel, then a washer and star knob [[#19]](https://link.amazon/B0b0aOr1E), hand tight. Set the toolpath Safe Z above the tallest clamp. Vacuum chips out of the inserts before surfacing.

## PART 5 - Full 4x8 sheet in two passes
- One-time setup, the work offset for sheets: select G57, send  G21  then  G0 X50 Y12.7  (mm), then  G10 L20 P3 X0 Y0. G56 is now the sheet origin: X0 = the edge-stop line, Y0 = registration row 0.5".
- VCarve Pro/Aspire: job 48" x 96", origin bottom-left, Toolpaths > Tiling, tile height 1219.2 mm (48.0"). Tile 1 is the sheet's front half, tile 2 its rear half. Add two 0.377" pin holes on the tile line at X = 1" and 47", Y = 48" (in tile 2 they are at Y = 0). Keep parts 6 mm (1/4") from the sheet ends and 32 mm (1-1/4") from the long edges.
- Pass 1 (tile 2): pull the datum square. Put pins in 2-3 EDGE STOP holes (X = 1.7800"; their edges are on X = 50 mm). Put two more pins in the END STOP holes in the rear rail (X = 11.482" and 40.268", Y = 48.6885"; their front edges are on Y = 48.5"). Slide the sheet in from the front, long edge on the edge-stop pins, until its REAR end touches an end-stop pin; the front half rests on a roller stand [[#20]](https://link.amazon/B0aVIChBI). The long edge sets the angle: if the sheet's end is not square it touches only one end pin, which is fine. The sheet's rear end is now exactly on G56 Y = 48". Fasten it in the margins and pull the end-stop pins.
- In G56, cut the two pin holes first, drop pins through the sheet into the strip holes below, then run the rest of tile 2.
- Pass 2 (tile 1): pull the pins, slide the sheet straight back until its two holes sit over row Y = 1231.9 mm (48.5"), drop the pins in, fasten and run tile 1 in G56. The sheet has moved exactly 1219.2 mm (48.0").
- If the ATC rack shortens your Y travel to 42.8": use 3 passes with a 812.8 mm (32") tile and rows 0.5" and 32.5" (set G56 the same way).

## Optional - a Z floor just above the T-tracks
- The controller's Z soft limit can stop the spindle before a bit reaches the tracks. Home, check $20=1, and note your $132 (Z travel, mm). Fit your longest bit, lower it until it pinches a slip of paper on top of a T-track [[#1]](https://link.amazon/B04QSCMSQ) (over a slot gap), read the MACHINE Z position (for example -118.4) and send $132= that distance less 0.5 mm (for example $132=117.9).
- The limit follows the spindle, not the bit tip: a longer bit can still reach the track (redo the setting), a shorter bit stops higher by the difference, and tool-length offsets are ignored. A job that goes below the floor stops with a soft-limit alarm. It is a backstop against a wrong Z zero; restore your original $132 to remove it.

## PART 6 - Maintenance and strip replacement
- Surface 0.3-0.5 mm at a time. Replace a strip (or the rail) when about 3 mm (1/8") is left above the screw heads: that is after about 6.8 mm (0.27") of total surfacing with low-head screws [[#5]](https://www.amazon.com/s?k=1%2F4-20+x+5%2F8+low+head+socket+cap+screw).
- Replacement: cut a strip by hand (2A) or on the machine (2B), then do 2C for that strip's layers only, then 2D. The base, tracks, datum and grid coordinates never change.
- Never surface the base again. Re-engrave the grid after each surfacing.

## Material list

"Item used" links open the product used for this build. "Search" links open an Amazon search: pick a well-reviewed listing that matches the description and size. Check the size on the page before you buy, because listings change.

*Affiliate disclosure: as an Amazon Associate I earn from qualifying purchases. Most links here are affiliate links; they cost you nothing extra.*

| # | Item | Qty | Notes | Link |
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

Also needed: 2 sheets of 4 x 8 ft, 3/4" MDF. Buy those at a local store. A printable checklist is in docs/Shopping_List.md.

## Files

- `make_spoilboard.py`: parametric generator; edit PARAMETERS and run to regenerate everything
- `dxf/inch/*_inch.dxf, dxf/mm/*_mm.dxf`: VCarve Pro import files in both units: 01 base, 02 top strips/rear rail, 03 datum square, 04 strip nest, 05 surfacing rectangles. Layer names carry the cut depth in both units
- `gcode/surface_*.gcode`: ready-to-run gSender surfacing programs (mm, G57) for the base skim and the top skim, one per surfacing bit
- `docs/VCarve_Pro_setup.md`: job size, origin, and toolpath/tool/depth for every DXF layer
- `svg/*.svg`: drawings (layout, track section, cut diagram, strip nest)
- `cad/AltMill_Spoilboard.sc / .step`: SolidCraft model and STEP of the whole assembly
- `make_cad.py`: rebuilds the SolidCraft model and the 3D renders from the same numbers (needs solidcraft-cli)
- `docs/AltMill_Spoilboard.pdf`: this guide with drawings
- `docs/Build_Guide.pdf / .md`: illustrated step-by-step build, by hand or on the machine (run make_guide.py)
- `docs/Workspaces_Guide.pdf`: G54 to G57 explained; page 1 is a quick reference to print (run make_workspaces.py)
- `docs/Clamps_Guide.pdf, dxf/*/06_CLAMPS_*.dxf, cad/Cam_Clamp_print.stl`: shop-made clamps: 4 cam clamps, 4 clamp bars, 2 wedge pairs, packers; the cam also as a 3D print (run make_clamps.py)
- `dxf/*/07_SHEET_4x4_BOLT_HOLES_*.dxf`: bolt places over the clamp inserts for holding down a (warped) full 4 x 4 ft sheet; origin = datum, G54
- `docs/Shopping_List.md`: shopping checklist with an Amazon link per item (the last pages of both PDFs have plain search links)
- `docs/cut_list.csv, docs/hole_table.csv`: cut list and every hole coordinate

## Generator self-check

```
min web between any two holes: 0.329 in
edge strips S1/S7 195.0 mm wide: outer edges 0.5 mm in from the base edges (max width that fits between the rails 197.0 mm)
strip overlap on each track flange: 0.1875 in
top-job holes go 1 mm into the base; the base screw tips stay 5.4 mm below its top
closest base hole to the base seam: 3.194 in
tool-centre span of all cuts: X 1.437..49.855 in, Y 0.243..49.213 in
spindle reach (G57):          X 1.253..50.801 in, Y 0.203..49.278 in
reach to spare beyond the outermost hole/dado: left 0.183, right 0.946, front 0.233, rear 0.387 in
NOTE less than 1/4 in of reach to spare on one side: make sure REACH_X0/REACH_Y0 are your MEASURED values
NOTE the spindle cannot get far enough forward to finish the dado fronts: the front 0.243 in of each dado keeps rounded corners and a 0.118 in wall - pare them square with a chisel (Step 10)
surfacing bit 1.500 in covers X 0.503..51.551, Y -0.547..50.028; top layer is X 0.875..50.875, Y 0..49.500
NOTE the wide edge strips reach past the 1.5 in surfacing bit: the outer 13.3 mm of S1 and 5.6 mm of S7 (and the base under them) never get skimmed. Rabbet S1/S7 underneath 17 x 1.5 mm; sand the top ledge down after each resurface
surfacing bit 1.000 in covers X 0.753..51.301, Y -0.297..49.778; top layer is X 0.875..50.875, Y 0..49.500
crossbeam screw columns clear of every base cut (X, G57): 0.80, 24.76, 26.99, 50.95
surfacing G-code, 1.5 in bit: centre X 1.293..50.761, base Y 0.243..49.238 (67 rows), top Y 0.243..49.238 (67 rows)
surfacing G-code, 1 in bit: centre X 1.293..50.761, base Y 0.243..49.238 (99 rows), top Y 0.243..49.238 (99 rows)
ALL CHECKS PASS
```
