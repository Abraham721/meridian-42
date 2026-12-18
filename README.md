# Meridian 42 · R4

A 42 mm hand-wound wandering-hours watch concept. The question behind this revision was whether tooth contact alone could hold the fork against each stop and release it on the next swing.

[Design film and downloads](https://github.com/Abraham721/meridian-42/releases/tag/r4) · [Project on Behance](https://www.behance.net/gallery/260145437/Meridian-42-Watch-Design-and-Escapement-Simulation) · [한국어 설계 및 검증 기록](Readme_KO.txt)

![Exploded view with the mainplate hidden to expose the train](media/assembly.jpg)

## Explore the design

- [FreeCAD assembly](R4/Out/M42_R4.FCStd) · [STEP assembly](R4/Out/M42_R4.step) · [207-part bill of materials](R4/Out/BOM_R4.csv)
- [12 revised solids](R4/Out/R4_12_parts.step) · [Escape wheel](R4/Out/F16.step) · [Pallet fork](R4/Out/F21.step) · [First](R4/Out/F17.step) and [second](R4/Out/F19.step) ruby pallets
- [Interactive replay](R4/Out/R4_Replay.html) — download the HTML and open it locally. The CAD file opens in a neutral pose. The replay shows the calculated motion.
- [28 selected fit checks](R4/Out/CAD_checks.csv) · [Two strokes](R4/Out/strokes.csv) · [Return to banking](R4/Out/return.csv) · [Sensitivity](R4/Out/sensitivity.csv)

Three satellites carry four numerals each. Follow the outer numeral and its pointer along the 120° minute arc. The central carrier makes a revolution in three hours. The exploded view omits the mainplate and strap to expose the wheels.

## What changed

The previous solver imposed a lock. R4 uses unilateral contact with a 15-tooth wheel, 25 µm tip radii and two 115 µm radius pallets. The fork has 36 µm axial clearance from the wheel. Eight balance weights were reduced from 140.2 to 137.8 µm in thickness. A return test started with the fork displaced by 0.4° and the wheel backed up 0.18°. The fork reached the two stops in 1.795 and 1.625 ms respectively.

![Slow replay of 350 ms of calculated motion, with variable time scaling](media/escapement.gif)

## What the model predicts

| Run | Drive and time step | Escape wheel | Result |
| --- | --- | --- | --- |
| [60 seconds](R4/Out/direct_60s.csv) | Constant, direct integration at 10 µs | 360 advances | 4,320° total, 3.000005 Hz mean balance frequency |
| [12 hours](R4/Out/continuous.csv) | Declining, contact at 25 µs | 259,196 advances | Final amplitude 60.59° |
| [12 hours](R4/Out/fine.csv) | Declining, contact at 10 µs | 259,196 advances | Final amplitude 60.72° |

The reference count at 3 Hz is 259,200 advances in 12 hours. The four-step difference is a modeled count difference. It does not establish a physical daily rate. The two long runs integrate contact and use the damped free-oscillation solution between encounters after checking the load and stop conditions.

The planar model solves wheel, fork and balance motion. It reduces the train to a 7,200:1 ratio and reflected inertia, with an equivalent linear spring. Inputs include four turns of wind, a 65° initial swing, Q of 240, pallet friction of 0.025 and 78% transmission efficiency. The model tests sustained motion. Self-start, lubrication, tolerances, shock response and physical accuracy remain untested. The 28 CAD checks cover specific pairs and poses. Materials are design assumptions. This is a digital prototype.

![Amplitude against simulated time](media/trace.jpg)

## Reproduce

From the repository root with Python 3.10, run the first command to check the supplied records without dependencies. The remaining commands overwrite generated outputs, so use a working copy.

```sh
python check_results.py
python -m pip install -r requirements.txt
python R4/tests.py
python R4/player.py
python R4/longrun.py
python R4/fine.py
python check_results.py
```

The numeric runs use the supplied geometry and inertia inputs. To regenerate the solids, see [the CAD notes](Readme_KO.txt) and run R4/build.py before R4/free.py with the FreeCAD modules available. The earlier assembly under Regulation is an input. R4/cadfilm.py is an optional capture script that exits its host process. Use a separate FreeCAD session with no unsaved work.

The display takes inspiration from the Audemars Piguet Starwheel. This independent project used AI-assisted scripting, FreeCAD, Tripo AI, Blender and Python. The reel combines CAD screen captures, rendered assembly and modeled motion.

