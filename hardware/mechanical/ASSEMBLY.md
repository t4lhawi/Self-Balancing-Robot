# Mechanical assembly plan — V1 concept

## Coordinate convention
X forward; Y left; Z up; the common wheel axle is at Z=0. Keep the motor shafts coaxial, and keep the left and right wheels symmetric about the chassis centerline.

## Structural layout
1. Lower deck: 140 × 180 × 5 mm nominal, underside 24 mm above axle. Mount the two motor brackets underneath, and reserve the deck for the battery.
2. Fit both geared motors with compatible hubs and wheels, verifying that both wheels rotate without contacting the frame. The motor body and the bolt pattern in CAD are preliminary.
3. Attach four spacer assemblies between lower and middle deck (nominal face-to-face clearance 87 mm).
4. Middle deck: underside 116 mm above axle. Position Arduino, driver and rigidly mount the IMU with documented axis orientation. Use actual manufacturer hole patterns and safe connector clearances, not the generic grid blindly.
5. Attach four spacer assemblies between middle and upper deck (nominal clear length 79 mm).
6. Upper deck: underside 200 mm above axle; provides an open protective structure and a carrying slot. Verify that the slot and frame can safely bear the assembled weight before carrying.
7. Install the battery retention straps or proper battery holder, secure all wiring and provide strain relief. Keep the independent motor power disconnect accessible.

## Before ordering or fabricating
- [ ] Select the exact gearmotor, wheel/hub, battery, IMU and driver.
- [ ] Measure motor face hole pattern, motor body, shaft type/length and hub bore.
- [ ] Check wheel clearance and axle alignment. Confirm the motor can transmit required torque without loosening.
- [ ] Select deck/bracket material, thickness, manufacturing method and fasteners; verify stiffness and strength. A generic 5 mm plate is not a verified design.
- [ ] Update fastening holes, PCB standoffs, secure battery mounting and cable openings.
- [ ] Verify tolerances and fit against actual parts before machining or 3D printing.

## Unpowered acceptance checks
- [ ] No sharp edges or cracked brackets; parts are secure.
- [ ] Wheels rotate freely, do not scrape the chassis, and have secure hubs.
- [ ] Battery, boards and cables cannot move or contact the wheels.
- [ ] Chassis is laterally symmetric, upright axle is horizontal, and the IMU is rigid.
- [ ] Emergency motor-power cutoff and test supports are fitted before powered tests.
- [ ] Measure physical parameters in measurement_template.json and update the URDF; do not use assumed mass or inertia as measured results.

## Measurements for simulation
Weigh the entire robot and both wheels separately (including hubs). The simulation chassis mass is the total minus both wheel masses, with motors/boards/battery included in the chassis. Measure wheel radius at rolling contact, track between wheel centers, center-of-mass position relative to axle, and characterize encoders and motor response. Estimate chassis inertia from measured component masses and CAD or a validated test; document the method. Recheck the CAD after selecting and measuring parts.
