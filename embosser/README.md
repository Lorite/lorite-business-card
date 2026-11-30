# Robot embosser rollers

A pair of rollers for the [Business Card Embosser](https://makerworld.com/en/models/148536) by Makerspace.Online, with small Spot and Crazyflie silhouettes. The original design is licensed under CC BY-NC-SA 4.0, so these rollers use the same license: no commercial use, credit the designer, share alike.

- `robot_rollers.py`: the build123d models of the outer rings (radius 11.5 to 15 mm). The positive ring carries the raised robots (5 rows along the roller, Spot and drone rows alternating, one robot per 90 degrees per row, 1.2 mm high). The negative ring has mirrored recesses, 1.2 mm deep, widened by the card thickness plus a margin and stretched along the rolling direction.
- The negative ring closes gaps under 1.6 mm in each recess outline (`RECESS_CLOSE`), so no fin is thinner than a 0.4 mm nozzle can print. `cad model dfm <negative_ring id> --process printing --technology fdm --material petg` must say OK (thinnest wall 2.25 mm).
- `assemble.py`: joins each ring to the core of an original Polkadot roller (everything inside a radius of 12 mm, with the square gear sockets), so the gears and the body stay as the designer made them. Writes `build/robot_positive_roller.stl` and `build/robot_negative_roller.stl`.
- `check_fit.py`: turns the pair through the contact zone in steps of 0.02 rad and measures any overlap between the robots (widened by the 0.4 mm card) and the negative ring. A recess without clearance is the planted fault, which must overlap.
- `original/` (not in git): the designer's STL files from MakerWorld. Download them there yourself, the build needs the Polkadot rollers.

## Measured from the original rollers

- Base radius 15.0 mm, length 60 mm, 0.6 mm chamfer at both ends. Raised pattern 1.2 mm, recesses 1.2 mm deep. The axle holes of the body are 30.1 mm apart, so the surfaces almost touch and the card is squeezed at the recess bottom.
- Phase rule, fitted on the Confetti pair: both rollers stand the same way up, and a dot at angle t meets a recess at angle -t, modulo 90 degrees. The square socket fits in 4 positions, so the pattern repeats every 90 degrees and every socket position works. Install both rollers the same way up.

## Build

```bash
cd ~/git/lorite-business-card
cad run embosser/robot_rollers.py
cad model export <positive_ring id> embosser/build/positive_ring.stl --tolerance 0.01 --angle 2
cad model export <negative_ring id> embosser/build/negative_ring.stl --tolerance 0.01 --angle 2
uv run --with trimesh --with manifold3d --with numpy --with scipy --with networkx python embosser/assemble.py
systemd-run --user --scope -p MemoryMax=4G cad run embosser/check_fit.py   # expect "OK"
```

The `cad run` output prints the ids. Run the checks with a memory cap, because the CAD kernel can use a lot of memory.

## Print

Sliced for the Creality Hi at Helix Lab with OrcaSlicer 2.4.2 and the dotfiles `tools/3d-print/slice.py` (PETG, 240 °C nozzle, 80 °C High Temp Plate, 0.2 mm layers, 25 % infill like the designer's profile, 3 walls, no supports):

- `gcode/embosser_robot_rollers_knob_PETG_1h55m.gcode`: both robot rollers and the knob, with a 6 mm brim, because the 60 mm rollers stand on a small footprint.
- `gcode/embosser_body_gears_PETG_3h43m.gcode`: body, body top and the 4 gears, without brim, so no brim stubs stay on the gear teeth.

For a Prusa CORE One or CORE One+ (in parallel with the Creality), the same tool slices the rollers and knob with `--printer coreone` or `--printer coreone-hf` (PETG, 85 °C bed, 25 % infill, 3 walls, brim). Pick the file that matches the nozzle; the printer checks the nozzle type and the model at the start:

- `gcode/embosser_robot_rollers_knob_PETG_COREONE_std0.4_3h14m.gcode`: standard 0.4 nozzle (0.20mm STRUCTURAL).
- `gcode/embosser_robot_rollers_knob_PETG_COREONE_HF0.4_2h27m.gcode`: high-flow 0.4 nozzle (0.20mm SPEED).

The designer recommends PLA and grease on the gears. PETG is what the lab printer has loaded, so test the snap fits and the gears before you force them.

Assembly (from the designer's page): align the bottom gears at the marked dot and stripe, and the top gears at their marks, and grease between and under the gears. Install both robot rollers the same way up.

## Status

Modeled and checked in CAD, sliced (2026-11-30). Not yet printed.
