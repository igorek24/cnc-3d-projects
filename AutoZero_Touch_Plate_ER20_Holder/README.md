# AutoZero Touch Plate and ER20 Collet Holder

Holds a CNC touch plate, its magnetic probe wire and four ER20 collets on the front rail of the machine. It is one printed part, held by two M6 bolts and twist-in T-nuts. Designed for the Sienci AutoZero touch plate on an AltMill, but unofficial: not made, endorsed or checked by Sienci Labs.

**Status: not test-printed yet.** Measure your rail before printing.

![Holder with stand-ins for the plate and collets](images/holder_loaded.jpg)

## What it fits

| Item | Size |
|---|---|
| Touch plate | Sienci AutoZero, standing corner down with its cutout at the bottom. The tray is 29.6 mm front to back and follows the plate's rounded outline |
| Probe wire | Round 8 x 2 mm magnet sealed inside the front wall during the print, for the wire's magnetic end. An engraved ring on the front shows where it is |
| Collets | 4 x ER20 (21 mm diameter, 31.5 mm long), wide end up, standing about 14 mm out of the block |
| Mounting | 2 x M6 bolts, 166 mm apart in one horizontal slot |
| Overall | 220 x 42 x 64 mm |

The cutout goes down, over the rounded hump in the middle of the tray. That is the only way it fits, and it keeps the plug sockets on the upper sides.

The collets stand on the floor of their pockets, with clearance around the taper so they can't wedge. Gravity holds them. Every pocket has drain openings for dust.

## Parts to buy

| Part | Qty | What to look for | Amazon (affiliate links) |
|---|---|---|---|
| Round magnet, 8 x 2 mm | 1 | Neodymium disc, no hole | [100 pack](https://link.amazon/B0gGa38Sd) |
| M6 twist-in T-nut | 2 | For an 8 mm slot, the kind that drops in from the front and turns to lock (sold as hammer head T-nuts, 40 series) | [50 pack](https://link.amazon/B0bG8NR0N) |
| M6 x 16 mm button head screw | 2 | ISO 7380, 4 mm hex key | [50 pack](https://link.amazon/B0fITyWNJ) |
| M6 flat washer | 2 | 12 mm outside diameter | [100 pack](https://link.amazon/B0bwevWZe) |
| Superglue | a drop | Keeps the magnet down while the print seals it | |

The AltMill MK2 manual uses M6 twist-in T-nuts and M6 button head screws in the same kind of crossbeam slot, so you may have spares from the build. On another machine, or an older AltMill, measure your slot first: some need M5.

*Affiliate disclosure: as an Amazon Associate I earn from qualifying purchases. The links cost you nothing extra.*

## Print

**Ready to print on a Bambu Lab X2D:** `AutoZero_Touch_Plate_ER20_Holder_X2D_ABS-GF.gcode.3mf`. ABS-GF, 0.4 mm hardened nozzle, about 6 hours and 147 g. The pause for the magnet is already in it. The printer shows no preview picture.

**Any other printer:** slice the `.3mf` or `.stl` yourself:

- Upright, as the file loads, with no supports.
- ABS-GF, ASA or PETG. Use a hardened nozzle for glass-filled filament.
- **0.20 mm layers, first layer included**, 5 walls, 30 % gyroid infill, 5 mm brim. Use a closed chamber for ABS types.
- **Add a pause at 15.2 mm**, before layer 77 prints (the slicer may label that layer 15.4 mm). With other layer heights, pause before the first layer that starts at or above 15.2 mm, and check in the preview that the slot is still open there.

### At the pause: put the magnet in

Do this before you start the print: let the wire's magnet pull the 8 x 2 mm magnet onto itself. The side that sticks to the wire must face the **front** of the holder. Mark it with a pen. A magnet put in backwards pushes the wire away, and it can't be taken out again.

1. When the printer pauses, find the narrow slot in the front wall, on the right, just behind the engraved ring. The nozzle, bed and chamber are hot, so use plastic or wooden tweezers. Steel ones grab the magnet.
2. Put a small drop of superglue in the slot. Without it the steel nozzle can pull the magnet out.
3. Drop the magnet in on its edge, marked side to the front, and push it to the bottom. Its top must sit **below** the printed surface, or the nozzle will hit it.
4. Give the glue a minute, close the printer and resume. The next layers seal the slot.

The magnet sits behind 0.9 mm of plastic, so it holds the wire more gently than bare metal would.

## Mount

1. Start each M6x16 screw, with its washer, through the holder and one or two turns into a T-nut. Hold the holder against the front rail, push both T-nuts into the same horizontal slot, and tighten: the nuts turn and lock. The holes are 166 mm apart.
2. Tug the holder to make sure both nuts have turned and gripped. The back plate is 8 mm thick, so an M6x16 with a washer puts about 6 mm of thread in the nut. Check that the screw tightens before it touches the bottom of the slot. The holder hangs 52 mm below the bolts, so make sure that space is free.
3. On a machine with front-loading T-tracks, centre the holder between two tracks: the plate stands about 40 mm above the bolts (80 mm plate) and could block a track opening.
4. Lift the plate out before cutting sheets that hang over the front, and check that nothing on the machine can hit the holder.

## Files

- `AutoZero_Touch_Plate_ER20_Holder_X2D_ABS-GF.gcode.3mf`: sliced for the X2D, with the magnet pause
- `AutoZero_Touch_Plate_ER20_Holder_X2D_ABS-GF.3mf`: the same as an unsliced Bambu Studio project, pause included
- `AutoZero_Touch_Plate_ER20_Holder.3mf`, `.stl`: plain model for other slicers. **No pause in these: add it yourself**
- `AutoZero_Touch_Plate_ER20_Holder.step`: for editing in CAD

## Credit

The inside of the tray has the same outline as Liturgical 3D's "Cradle for AutoZero Touch Plate (Sienci Labs)", because both follow the shape of the plate. It was redrawn from measurements; none of that model's files are included. The rest of the holder is a new design.
