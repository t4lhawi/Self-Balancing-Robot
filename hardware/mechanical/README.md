# Self-Balancing Robot — CAD concept V1

## What this package contains

- Self-Balancing-Robot.step — multi-component solid assembly with colors; open/import in FreeCAD, Fusion or another STEP-capable mechanical CAD program.
- build_cad.py — editable, parameter-driven CadQuery source, with dimensions at the top. Run with Python and CadQuery 2.7 to regenerate the assembly and individual components.
- parts/ — individual STEP and STL exports of the three structural decks and two provisional motor brackets.
- CAD-preview.png — studio render of the exported CAD geometry.
- BOM.md — provisional mechanical and electrical component list.

This is an original **layout/concept CAD**, not a release for manufacture. The board, battery, wheel, motor and encoder bodies are simplified clearance references, not exact supplier models. Bolt patterns, motor face geometry, strap routing, electrical mounting and the structural strength of printed parts must be revised and verified after selecting real components. The STL exports are for inspection and iteration, not a guaranteed fit.

## Dimensions (millimeters)

Coordinates: X forward, Y left, Z up; axle center at Z=0. Upright ground plane Z=-40.

| Parameter | Concept |
|---|---:|
| Deck length (front/back) | 140 |
| Deck width (left/right) | 180 |
| Deck thickness | 5 |
| Wheel diameter | 80 |
| Tire width | 25 |
| Wheel center-to-center track | 210 |
| Approximate overall width including hub caps | 237 |
| Approximate overall height including top screw heads | 247 |
| Deck lower face heights above axle | 24, 116, 200 |
| Spacer mounting coordinates | X ±56, Y ±74 |
| Motor envelope diameter / body length | 25 / 58 |
| Battery envelope | 80 × 64 × 39 |
| Arduino Uno envelope | 69 × 54 |

The lower deck carries the battery; the middle deck holds the Arduino Uno, IMU and driver; the upper deck protects electronics and provides a carrying opening. Threaded spacers connect the three decks. A generic mounting grid is provided rather than exact vendor-specific PCB fastener locations. The motor bracket has a provisional four-hole pattern and shaft opening.

## Relation to RL simulation

The wheel radius (0.04 m), track (0.21 m), tire width (0.025 m) and nominal deck footprint (0.14 × 0.18 m) agree with the earlier provisional PyBullet model. The CAD is an open three-deck frame rather than the simple solid URDF chassis. Do not assume its center of mass, mass or inertia match the simulation. After purchasing components, measure actual assembled mass, center of mass height, wheel geometry, motor and encoder behavior; update URDF quantities and dynamics before completing policy training. Avoid adding the full detailed assembly as collision geometry; use simple primitives or simplified collision parts.

## Next steps

1. Select motors, wheels, driver and battery. Verify voltage, stall current, torque and shaft/hub compatibility.
2. Obtain supplier drawings or measure the actual components. Update the motor bracket and PCB hole locations.
3. Determine the material, tolerances, fasteners and print orientation; check bracket strength and clearance, and consider reducing the deck mass.
4. Assemble with secure battery retention, insulated wiring and accessible motor power cutoff. Add physical test supports and independent safety mechanisms before powered balancing.
5. Weigh and characterize the robot, update simulation, retrain the RL actor, and verify real-time inference.

## Validation performed

Each CadQuery solid was checked for positive volume and validity. The STEP assembly was reopened and all 57 solids validated; the five individual structural STEP parts were reopened and validated. No physical fit, structural stress analysis, manufacturing tolerance, fastening analysis or electronics safety verification has been performed.

## Additional mechanical package files

- `drawings/Mechanical-drawings-V1.pdf`: dimensioned assembly layout and exact deck top-profile drawings.
- `drawings/*.dxf`: 2D CAD contours derived from the deck STEP faces; units mm, no kerf compensation.
- `build_drawings.py`: editable drawing generator (Python with CadQuery and ReportLab).
- `ASSEMBLY.md`: assembly plan and unpowered mechanical acceptance checks.
- `measurement_template.json`: separate nominal CAD geometry and unfilled measured physical parameters in SI units for subsequent URDF calibration.
