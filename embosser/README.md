# Robot embosser rollers

A pair of rollers for the [Business Card Embosser](https://makerworld.com/en/models/148536) by Makerspace.Online, with Spot and Crazyflie silhouettes. The original design is licensed under CC BY-NC-SA 4.0, so these rollers use the same license: no commercial use, credit the designer, share alike.

- `robot_rollers.py`: the build123d models, all in B-rep (no mesh booleans).
  - `positive_roller`: the plain roller with the raised robots, 1.2 mm high. v2 (2026-12-04): 3 rows along the roller (Spot, drone, Spot), one robot per 90 degrees per row, the drone row turned by 45 degrees. Spot is about 16 × 11 mm and the drone about 13.8 mm, every leg and arm 2.2 mm wide.
  - `negative_roller`: mirrored recesses, 1.2 mm deep, widened by 0.45 mm (the 0.35 mm card plus 0.1 mm) and stretched 0.8 mm each way along the rolling direction. Each recess outline closes gaps under 1.6 mm (`RECESS_CLOSE`), so no fin is thinner than the 0.8 mm printable wall.
  - `roller_pair`: the mechanism. Both rollers turn on their axles, coupled 1 to -1 by `gear_pair` (joint `roll`), and the card wrap (the robots widened by the 0.35 mm card) is fastened to the positive roller.
  - `roller_pair_no_clearance`: the same pair with recesses that have no clearance, the planted fault for the rolling check.
- The plain roller (radius 15, length 60, 1 mm round on the outer edges, a 12 mm square gear socket 11 mm deep with a 1 mm chamfer at both ends) is rebuilt from measurements of the designer's Polkadot roller, so the gears and the body stay as the designer made them.
- `checks/measure_original.py`: measures the original rollers, gear peg and body axles from the STL vertices with the plugin's `stl.read`.
- `checks/socket_matches.py`: every vertex of the original socket and outer rim must lie on the modeled plain roller (largest distance 0.008 mm).
- `checks/rolling_fit.py [step]`: `cad.model.interference` on `roller_pair` at every roll angle from 0 to 89 degrees (the pattern repeats every 90). The card wrap on the positive roller is a fit, so only a collision with the negative roller counts. The planted fault must collide first, which proves the check can fail.
- `original/` (not in git): the designer's STL files from MakerWorld. Download them there yourself, the checks need the Polkadot rollers.

## v1 and v2

v1 (2026-11-30) had 5 rows of robots about 10 mm long with 1.1 mm legs and arms, and a 0.6 mm recess clearance for a 0.4 mm card. On the 300 g ITU card (Invercote Creato, 0.345 mm) the robots were not recognizable, the card only looked wrinkled: a 0.35 mm board cannot follow a 1.1 mm leg, and the wide recess, closed over gaps under 1.6 mm, turned each robot into a blob. v2 has fewer, bigger and bolder robots and a tighter recess. The v1 gcode stays in `gcode/` under its old names, the v2 files carry `v2` in their names.

The robots cannot grow much more: `radial_prism` projects the flat motif onto the cylinder instead of wrapping it, so a Spot recess already covers about 43 of the 45 degrees available at the recess bottom. A bigger robot needs a real wrap of the motif, or a 180 degree period with marked gears.

## Measured from the original rollers

- Base radius 15.0 mm, length 60 mm, a 1 mm round on the outer edge at both ends (radius 14.00 at the end face). Raised pattern 1.2 mm, recesses 1.2 mm deep. The axle holes of the body are 30.1 mm apart, so the surfaces almost touch and the card is squeezed at the recess bottom.
- Phase rule, fitted on the Confetti pair: both rollers stand the same way up, and a dot at angle t meets a recess at angle -t, modulo 90 degrees. The square socket fits in 4 positions, so the pattern repeats every 90 degrees and every socket position works. Install both rollers the same way up.

## Build and check

Everything runs with the text-to-cad plugin's `cad` CLI.

```bash
cd ~/git/lorite-business-card
cad run embosser/robot_rollers.py
cad run embosser/checks/measure_original.py
cad run embosser/checks/socket_matches.py                  # expect "OK"
cad run embosser/checks/rolling_fit.py 1                   # expect "OK", about 11 min
cad model dfm <positive_roller id> --process printing --technology fdm --material petg
cad model dfm <negative_roller id> --process printing --technology fdm --material petg
cad model export <positive_roller id> embosser/build/robot_positive_roller.stl --tolerance 0.02
cad model export <negative_roller id> embosser/build/robot_negative_roller.stl --tolerance 0.02
```

The `cad run` output prints the ids. The CAD engine stops a build that uses more memory than `CAD_ENGINE_WORKER_CEILING_MB` (set to 6144 in the dotfiles), so a heavy check cannot fill the laptop's memory.

## Print

Sliced for the Creality Hi at Helix Lab with OrcaSlicer 2.4.2 and the dotfiles `tools/3d-print/slice.py` (PETG, 240 °C nozzle, 80 °C High Temp Plate, 0.2 mm layers, 25 % infill like the designer's profile, 3 walls, no supports):

- `gcode/embosser_robot_rollers_knob_PETG_1h55m.gcode`: both robot rollers and the knob, with a 6 mm brim, because the 60 mm rollers stand on a small footprint. Sliced from the STL files that `cad model export` writes (see Build and check).
- `gcode/embosser_body_gears_PETG_3h43m.gcode`: body, body top and the 4 gears, without brim, so no brim stubs stay on the gear teeth.

For a Prusa CORE One or CORE One+ (in parallel with the Creality), the same tool slices the rollers and knob with `--printer coreone` or `--printer coreone-hf` (PETG, 85 °C bed, 25 % infill, 3 walls, brim). Pick the file that matches the nozzle; the printer checks the nozzle type and the model at the start:

- `gcode/embosser_robot_rollers_knob_PETG_COREONE_std0.4_3h14m.gcode`: standard 0.4 nozzle (0.20mm STRUCTURAL).
- `gcode/embosser_robot_rollers_knob_PETG_COREONE_HF0.4_2h27m.gcode`: high-flow 0.4 nozzle (0.20mm SPEED).

v2 rollers only (2026-12-04, sliced from the v2 STL files, both rollers on one bed with a 6 mm brim, no knob: reuse the printed body, gears and knob):

- `gcode/embosser_robot_rollers_v2_PETG_1h46m.gcode`: Creality Hi.
- `gcode/embosser_robot_rollers_v2_PETG_COREONE_std0.4_2h57m.gcode`: CORE One, standard 0.4 nozzle.
- `gcode/embosser_robot_rollers_v2_PETG_COREONE_HF0.4_2h16m.gcode`: CORE One, high-flow 0.4 nozzle.

The designer recommends PLA and grease on the gears. PETG is what the lab printer has loaded, so test the snap fits and the gears before you force them.

Assembly (from the designer's page): align the bottom gears at the marked dot and stripe, and the top gears at their marks, and grease between and under the gears. Install both robot rollers the same way up.

## Status

Modeled and checked in CAD, sliced (2026-11-30). On 2026-11-30 the rollers moved to a full B-rep model checked with the text-to-cad plugin (`checks/`), and the gcode was sliced again from it. The first print at Helix Lab (2026-11-30) used the older gcode, whose negative roller had thin fins between Spot's legs. Not yet tested on a card.
