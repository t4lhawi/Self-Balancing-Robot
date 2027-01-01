# Robot | Mechanical prototype

Open [Robot.step](Robot.step) in FreeCAD. Dimensions are millimetres. The wheel axle is the origin, X forward, Y left, Z up. The attached reference.urdf is unchanged. The CAD replaces the simulated solid chassis with four decks on through-rods. Reference wheels, electronics, gearmotors, shafts, straps and simplified fasteners illustrate packaging. Threads, wiring, connector sweeps, encoder extensions and hub retention are omitted.

## Parts and assembly

1. Review both sheets in [Robot-drawings.pdf](Robot-drawings.pdf). Each flat part has a DXF profile and STEP/STL solid in parts/. Use millimetres on STL import. Make one drive, one IMU, one controller and one battery deck. IMU and controller have identical outlines. All are 4 mm thick. Check material, flatness, stiffness and actual hole allowances before machining.
2. Trial-fit one split clamp to the actual cylindrical gearbox housing with the motor disconnected. The 37 mm bore is nominal, with no print allowance. Each saddle has a 1.5 mm crown where it meets the drive deck. Confirm strength and clearance or redesign around a vendor mount. Never clamp a rotating part, vent, cable exit or encoder. Verify resistance to slip under torque.
3. Fit two saddle/cap pairs with their bores along Y at Y = ±50. The saddle flat touches the drive deck underside at Z = 20. Put the cap below and pass two M3 bolts per motor up through cap, saddle and drive deck. Check thread engagement and clearance. Align shafts on Z = 0. Motor bodies extend from |Y| = 25 to 85. The assumed 6 mm shaft, length 28, and wheel coupling need vendor dimensions. Verify a positive hub lock and 2 mm nominal axial clearance through full rotation.
4. Fit four corner rods through the drive deck. Install 19.5 mm spacers, IMU deck, 80.5 mm spacers, controller deck, 104 mm spacers and battery deck. Secure both ends. Check that the stack is square. Keep wiring out of the wheels and protect slot edges.
5. Rigidly fix the IMU centered and aligned, accounting for actual PCB height and adhesive thickness. Fit insulated board carriers on the controller deck after measuring the Uno, driver and connector access. Carrier blocks are placeholders. Add mounting holes to match the purchased carriers.
6. Trial-fit a dummy battery at the top with two retaining straps. Add lateral stops and a protective pad to match the final pack before powered operation. Recheck strap routing, fasteners, clearance and balance.
7. Weigh the assembly and measure its center of mass. The URDF targets 1.31 kg total and a fixed-body center 135.4 mm above the axle, excluding wheels. The CAD does not establish those mass properties. Update the simulator before final PPO training.

## Rebuild

Run python build_cad.py with CadQuery 2.7. Dimensions are in the script. If the URDF changes, edit the matching parameters manually. The script checks solids and pairwise positive-volume intersections and writes temporary _render_meshes. Run blender -b -P render.py with Blender 4.3, then python build_drawings.py with ReportLab. The drawings are manually dimensioned and must be updated separately after geometry changes.

This concept has no structural or physical test results. Confirm the fit, rigidity, tolerances and retention before fabrication or use.
