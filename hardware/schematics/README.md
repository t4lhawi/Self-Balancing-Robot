# Self-Balancing Robot - Electrical schematic V1 (concept)

**Status:** module-level wiring design; NOT approved for powered assembly or a PCB. The Arduino Uno is known, but the exact motors, driver, encoders, IMU breakout, battery and regulator have not been purchased. Pin names refer to the module's labelled connections, not the physical order of pins or wire colours.

## Files

- `Self-Balancing-Robot.kicad_pro` / `Self-Balancing-Robot.kicad_sch`: editable KiCad project and schematic.
- `RobotModules.kicad_sym` / `sym-lib-table`: project-local library of simplified module symbols. Keep these alongside the project.
- `wiring_diagram.pdf`: A3 schematic exported directly from KiCad. Identical net names denote an electrical connection even if no long wire is drawn.
- `pin_mapping.csv`: planned Uno pin allocation, for use when writing firmware.
- `robot.net.xml` and `erc.rpt`: machine-readable exported netlist and ERC report. The two diamond symbols are ERC power flags, not physical parts.

Open the project in KiCad 9 or later. Tested by export/ERC with KiCad 10.0.8. This is a connection schematic, not a PCB design; board footprints are intentionally excluded.

## Power distribution

1. BT1 is a commercially protected pack with a compatible charger, voltage, discharge capability and protection selected for the measured/ specified motor load.
2. Battery positive passes through F1 (appropriately DC-rated fuse near battery) and S1 (DC-rated master switch). Determine their ratings, connector/wire gauge and battery protection from the real load, wire ampacity, interrupt capability and enclosure.
3. BAT_SW feeds the motor source stage U5. Use a direct connection only if the pack's full-charge voltage and transients are compatible with both motors and driver. Otherwise specify an appropriate supply stage that can safely handle regenerative energy.
4. S2 independently disconnects the motor supply after U5. U6 is a placeholder for the necessary downstream transient/energy handling and discharge circuit. Its design depends on pack voltage, motor energy, switch characteristics, driver limits and capacitance. S2 is not a certified safety system. Stored energy and robot inertia remain after cutoff.
5. BAT_SW also feeds U4, a provisional regulated 7.5 V DC-DC supply (buck/boost as appropriate to the final pack voltage) into Arduino VIN. The Uno's +5V header supplies only low-current logic loads. Check the total load and onboard regulator dissipation at VIN and worst ambient temperature; if insufficient, redesign the logic supply and power isolation rather than injecting an arbitrary voltage into the 5V header. The Uno Rev3 recommended VIN range is 7-12 V.
6. All GND labels form one reference: route the heavy motor return directly to the battery/distribution ground. Do not route motor current through the Arduino or a breadboard. Motor and logic supply voltage are distinct.
7. C1 (100 uF starting estimate), C2 (100 nF) are VM-to-GND; if C1 is polarized, + goes to VM and - to GND. C3 is logic-rail bypass. Place supply bypass near the driver, check its manufacturer's required local capacitors and actual module capacitors, and choose bulk capacitance/voltage rating based on transient testing/engineering analysis. These parts do not replace U6.

## Drive and sensing

- U2 is a TB6612FNG **candidate**, not a confirmed motor driver. Toshiba specifies a VM operating range of 2.5-13.5 V and continuous H-switch operating current up to 1.0 A/channel when VM >= 4.5 V (with conditions); the 1.2 A and 3.2 A figures are absolute maximum/short peak limits, not continuous design ratings. Check the actual breakout's supply, thermal and current limits against each motor's stall current and repeated acceleration/braking. Choose a more capable driver and update the schematic if required.
- R1 is a 10 kOhm external STBY-to-GND pull-down. Check the module has no hardwired enable or incompatible pull-up. Firmware must set D4 low and PWM zero until calibrated, explicitly armed and safe.
- Motors are on AO1/AO2 and BO1/BO2. M+ and M- identify terminals, not permanent supply polarity. Confirm direction with wheels lifted and current-limited; reverse software sign or physical terminal assignment if needed.
- M1/M2 encoder VCC and outputs must be explicitly 5 V compatible. The schematic assumes push-pull outputs; if open-drain/collector or different voltage, choose appropriate pull-ups/level shifting per actual encoder datasheet before connecting. D2/D3 handle A-channel interrupts; B on D11/D12 can be sampled for direction or use pin-change interrupts. Verify count rate against firmware timing. No unverified wire colour assignment is provided.
- U3 represents an MPU6050 breakout with onboard regulator and bidirectional I2C level shifting, such as the Adafruit MPU6050 board. A4 = SDA, A5 = SCL. Do **not** assume a bare MPU6050 or arbitrary GY-521 module tolerates 5 V I2C; if using one, verify its supply and I2C pull-up/level-shift circuitry and revise the design. Default I2C address depends on the breakout's AD0 configuration; check it with an I2C scan.
- Keep D0/D1 available for serial diagnostics; pin assignments assume Arduino Uno R3. Hardware PWM output D5/D6 shares Timer0; avoid modifying Timer0 prescaler if using Arduino timekeeping.

## Before applying power

- Finalize motor/encoder datasheets, driver module, pack, charger, regulator, motor feed/U6, fuse, switch and wiring ratings. Check pinouts and connector keying.
- Test with motor power disconnected, the robot secured and USB programming only; use an external current-limited bench supply for subsequent staged checks. Disconnect external VIN before USB bench checks. Verify all logic rails and current consumption.
- Validate sensor direction, encoder counting, motor polarity and standby behavior, then test motor supply cutoff and fault handling in a supported setup. No autonomous motion until independent power cutoff, latched safety faults, tilt/invalid sensor limits, safe startup and timing have been verified.
- A balanced robot is dynamically unstable without control; safe shutdown may result in a fall. Use test supports and keep people clear of moving wheels.

## Verification performed

KiCad export and ERC: **0 errors, 0 warnings**. Verified exported netlist matches the intended 25 connected nets and 71 non-flag terminal connections. These checks validate symbolic connectivity only. They do not establish real hardware fit, voltage/current compatibility, power/thermal design, surge safety, or operating stability. The modules appear as logical wiring blocks; exact circuit implementation and PCB layout are not represented.

## Design sources

- Arduino UNO R3 full pinout: https://docs.arduino.cc/resources/pinouts/A000066-full-pinout.pdf
- Arduino power pins and recommended VIN: https://docs.arduino.cc/learn/electronics/power-pins/
- Toshiba TB6612FNG IC datasheet (operating conditions and limits): https://toshiba.semicon-storage.com/info/datasheet_en_20141001.pdf?did=10660
- SparkFun TB6612FNG breakout signal names: https://learn.sparkfun.com/tutorials/tb6612fng-hookup-guide/board-overview
- Adafruit MPU6050 breakout, level shifting and regulated VIN: https://learn.adafruit.com/mpu6050-6-dof-accelerometer-and-gyro/pinouts
