# VCarve Pro setup sheet - AltMill spoilboard

VCarve's .crv format is closed, so these steps build it from the DXFs in a few minutes. Save the result as a .crv and reuse it.

Surfacing needs no VCarve at all: gcode/ holds ready-to-run gSender programs for each bit (1.5", 1"), in mm, in G57. They are written for the REACH_X0 / REACH_Y0 values in make_spoilboard.py, so re-run the script after measuring yours.

General: File > New, set the job size below, Z zero on the material surface (Job 3 can also use the machine bed), origin bottom-left. File > Import Vectors: the DXF from dxf/inch (job in inches) or dxf/mm (job in mm). Layers arrive named after their toolpath. Select a layer's vectors (Layers panel, right-click > Select Layer Vectors), then create the toolpath below.

Before every job: home the machine and pick the work offset named below in gSender (G54 / G55 / G56 / G57). VCarve does not put the offset in the file. Holes smaller than about 0.30" are pocketed with a straight plunge, so the end mill must be centre-cutting. The pocket toolpaths assume the bit really is 0.250": measure a test hole and correct the tool diameter in VCarve if it is not.

Starting feeds in MDF on the AltMill: 1/4" end mill 18,000 rpm, 2500 mm/min (100 ipm), 6 mm (1/4") per pass, 750 mm/min (30 ipm) plunge or ramp. V-bit 18,000 rpm, 2500 mm/min, 600 mm/min plunge. Surfacing: 1" bit 18,000 rpm, 1-1/2" bit 16,000 rpm (never above the max rpm marked on the bit), 197 ipm (5000 mm/min). Post processor: Grbl (mm) (*.gcode) for a mm job, Grbl (inch) (*.gcode) for an inch job; Sienci says not to use the .tap one. The G-code pages in Build_Guide.pdf show every form field by field.

## Job 1 - BASE program (once)
File: `01_BASE_dados_inserts_relief_inch.dxf` / `01_BASE_dados_inserts_relief_mm.dxf` - job size 1314.4 x 1472.0 mm (51.750" x 57.953") - origin bottom-left, Z0 = base top (after the skim), run in G57

| Layer | Toolpath | Tool | Cut depth | Notes |
|---|---|---|---|---|
| DADO_POCKET_deep_* | Pocket | 6.35 mm (1/4") 2-flute end mill | 9.5 mm (0.375") | offset or raster; cut one and test-fit a track before the other five. The vectors run 5.1 mm (0.20") past the track end on purpose |
| INSERT_RECESS_deep_* | Pocket | 6.35 mm (1/4") 2-flute end mill | 2.0 mm (0.079") | pocket the 12.0 mm (0.472") circles: a recess for the lip of a flanged insert |
| INSERT_HOLE_deep_* | Pocket | 6.35 mm (1/4") 2-flute end mill | 19.7 mm (0.776") | pocket the 9.1 mm (0.359") circles; right through (all rows are between the crossbeams); test-fit one insert in scrap first |
| CLAMP_STUD_RELIEF_deep_* | Pocket | 6.35 mm (1/4") 2-flute end mill | 9.5 mm (0.375") | relief under each strip clamp insert |
| REF_* | none | - | - | reference only, do not cut: base halves, crossbeams, track outlines, crossbeam screw holes (USE / AVOID), spindle reach |

## Job 2 - TOP program (strips + rear rail, in place)
File: `02_TOP_strips_rail_holes_grid_inch.dxf` / `02_TOP_strips_rail_holes_grid_mm.dxf` - job size 1314.4 x 1472.0 mm (51.750" x 57.953") - origin bottom-left, Z0 = strip top, run in G57

| Layer | Toolpath | Tool | Cut depth | Notes |
|---|---|---|---|---|
| Sx_CBORE_deep_* / RAIL_CBORE_deep_* | Pocket | 6.35 mm (1/4") 2-flute end mill | 12.7 mm (0.500") | screw counterbores; cut these first |
| Sx_THRU_HOLE / RAIL_THRU_HOLE | Pocket | 6.35 mm (1/4") 2-flute end mill | START 12.70 mm + CUT 7.75 mm | screw clearance 7.1 mm (0.281"). VCarve adds the two depths: the bottom is 20.45 mm down. Never enter 20.45 as the cut depth here. Run BEFORE the base inserts are driven: the 1 mm over-cut lands in the empty lip recess |
| Sx_PIN_THRU / RAIL_PIN_THRU | Pocket | 6.35 mm (1/4") 2-flute end mill | 20.4 mm (0.805") (thickness + 1 mm) | 9.6 mm (0.377") holes for 3/8" pins; test one pin and adjust PIN_D for a snug push fit |
| Sx_DOG_THRU | Pocket (or Profile inside) | 6.35 mm (1/4") 2-flute end mill | 20.4 mm (0.805") (thickness + 1 mm) | 19.2 mm (0.755") dog holes |
| Sx_CLAMP_INSERT_THRU | Pocket | 6.35 mm (1/4") 2-flute end mill | 20.4 mm (0.805") (thickness + 1 mm) | 9.1 mm (0.359"); insert driven from the underside |
| GRID_MINOR_25mm | Profile, Machine vectors On | 60 deg V-bit | 0.5 mm (0.020") | after surfacing; continuous lines, already inside the spindle reach. Easier: the ready-made gcode/engrave_GRID_60deg_vbit.gcode |
| GRID_MAJOR_100mm | Profile, Machine vectors On | 60 deg V-bit | 1.0 mm (0.040") | after surfacing; includes the border rectangle; the X0 and Y0 lines mark the datum. |
| REF_* | none | - | - | reference only: piece outlines, spindle reach, optional filler and its hand-drilled screws |

## Job 3 - DATUM SQUARE
File: `03_DATUM_SQUARE_inch.dxf` / `03_DATUM_SQUARE_mm.dxf` - job size 342.9 x 342.9 mm (13.50" x 13.50") - origin bottom-left = the leftover's front-left corner, Z0 = spoilboard top (Machine Bed, recommended) or stock top (Material Surface), G55 (zero X/Y on the leftover)

| Layer | Toolpath | Tool | Cut depth | Notes |
|---|---|---|---|---|
| SQUARE_PIN_HOLES | Pocket | 6.35 mm (1/4") 2-flute end mill | through + 0.25 mm (0.010") | cut first; same tool and same setup as the profile |
| SQUARE_PROFILE_OUTSIDE | Profile outside | 6.35 mm (1/4") 2-flute end mill | through + 0.25 mm (0.010") | 3-4 tabs on the OUTER edges only, none on the two inside edges; last pass full depth for a clean wall. The 10 mm round pocket at the inside corner is the corner relief |
| REF_STOCK_OUTLINE | none | - | - | minimum leftover size |

## Job 4 - STRIP NEST (machine-cut strips, option 2B)
File: `04_STRIP_NEST_blank_inch.dxf` / `04_STRIP_NEST_blank_mm.dxf` - job size 1244.6 x 1146.2 mm (49.00" x 45.12") - origin bottom-left = blank front-left corner, Z0 = blank top, any WCS

| Layer | Toolpath | Tool | Cut depth | Notes |
|---|---|---|---|---|
| STRIP_PROFILE_OUTSIDE | Profile outside | 6.35 mm (1/4") compression or downcut | through + 0.2 mm (0.008") | 3 passes, 3 tabs per long side 3 mm (0.125") thick |
| REF_BLANK_OUTLINE | none | - | - | blank outline |

## Job 5 - SURFACING (or just run the ready-made files in gcode/)
File: `05_SURFACING_inch.dxf` / `05_SURFACING_mm.dxf` - job size 1314.4 x 1472.0 mm (51.750" x 57.953") - origin bottom-left, run in G57, Z0 = the highest point of the surface being skimmed

| Layer | Toolpath | Tool | Cut depth | Notes |
|---|---|---|---|---|
| SURFACE_BASE_1.5in_bit_POCKET_deep_* / SURFACE_BASE_1in_bit_POCKET_deep_* | Pocket (raster along X) | surfacing bit named in the layer | 0.5 mm (0.020") | once only, before the dados. Use the ONE layer that matches your bit. 50 % stepover, no ramp needed |
| SURFACE_TOP_1.5in_bit_POCKET_deep_* / SURFACE_TOP_1in_bit_POCKET_deep_* | Pocket (raster along X) | surfacing bit named in the layer | 0.4 mm (0.016") | strips + rear rail; repeat until everything is cut. The rectangle is the spindle reach plus the bit radius, so the bit centre runs to the travel limits. It reaches outside the job at the front: intended; turn off any 'limit to material' option |
| REF_* | none | - | - | base outline, top pieces, spindle reach |
