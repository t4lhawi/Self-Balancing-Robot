"""Generate the V1 dimensioned layout sheets (Robot-drawings.pdf).

Requires ReportLab. All distances are in mm. Concept ONLY, not production drawings.
If Robot-preview.png is next to this script it is placed on sheet 1.
"""
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A3, landscape
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parent
PREVIEW = ROOT / "Robot-preview.png"
OUTPUT = ROOT / "Robot-drawings.pdf"

# ---------------- Project ----------------
PROJECT = "Self-Balancing Robot Using Proximal Policy Optimization (PPO)"
AUTHORS = ["Mohamed Talhaoui", "Mohamed Hrir"]

# ---------------- Robot dimensions (edit here) ----------------
PLATE_X, PLATE_Y, PLATE_T, PLATE_R = 80, 150, 4, 6
DECKS = [("Drive", 20), ("IMU", 43.5), ("Controller", 128), ("Battery", 236)]  # underside Z
BATTERY_X, BATTERY_Y, BATTERY_H = 40, 110, 35
IMU_X, IMU_Y, IMU_H, IMU_Z = 20, 20, 5, 50          # IMU_Z = centre
MOTOR_D, MOTOR_L, MOTOR_Y = 37, 60, 55
WHEEL_D, WHEEL_W, WHEEL_Y = 100, 26, 100
CORNER_X, CORNER_Y = 33, 67                         # spacer/corner holes
CLAMP_Y, CLAMP_W, CLAMP_BOTTOM = 50, 18, -22
STRAP_T, STRAP_W, STRAP_X, STRAP_Y = 1, 12, 24, 34

# ---------------- Derived ----------------
BOTTOM_Z, TOP_Z = DECKS[0][1], DECKS[-1][1] + PLATE_T
BATTERY_TOP = TOP_Z + BATTERY_H
OVERALL_TOP = BATTERY_TOP + STRAP_T
GROUND_Z = -WHEEL_D / 2
TRACK = 2 * WHEEL_Y
OVERALL_W = TRACK + WHEEL_W
MOTOR_END = MOTOR_Y + MOTOR_L / 2
WHEEL_FACE = WHEEL_Y - WHEEL_W / 2
SPACERS = [hi - (lo + PLATE_T) for (_, lo), (_, hi) in zip(DECKS, DECKS[1:])]

# ---------------- Style ----------------
W, H = landscape(A3)
NAVY, BLUE, GRAY, PALE, SUBTITLE = map(
    colors.HexColor, ("#18344a", "#17658b", "#617484", "#e8f2f6", "#d0e3ed"))
PAGES = 2

c = canvas.Canvas(str(OUTPUT), pagesize=(W, H))
c.setTitle(f"{PROJECT} | Concept mechanical drawings V1")
c.setAuthor(", ".join(AUTHORS))


def text(x, y, s, size=11, bold=False, color=NAVY, align="left"):
    c.setFillColor(color)
    c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
    draw = {"left": c.drawString, "center": c.drawCentredString,
            "right": c.drawRightString}[align]
    draw(x, y, s)


def header(title, subtitle, page):
    c.setFillColor(NAVY)
    c.rect(0, H - 92, W, 92, fill=1, stroke=0)
    text(38, H - 41, title, 28, True, colors.white)
    text(40, H - 65, subtitle, 12, color=SUBTITLE)
    text(W - 38, H - 41, PROJECT, 13, True, colors.white, "right")
    text(W - 38, H - 65, "  &  ".join(AUTHORS), 12, color=SUBTITLE, align="right")
    c.setStrokeColor(GRAY)
    c.line(36, 48, W - 36, 48)
    text(40, 30, "CONCEPT V1  /  ALL DIMENSIONS IN mm  /  "
         "DO NOT FABRICATE UNTIL COMPONENTS ARE VERIFIED", 10, True, GRAY)
    text(W - 40, 30, f"{page} / {PAGES}", 10, color=GRAY, align="right")


def arrow(x, y, dx, dy):
    """Arrowhead with its tip at (x, y), opening towards (dx, dy)."""
    for side in (-1, 1):
        c.line(x, y, x + 5 * dx + side * 2.5 * dy, y + 5 * dy + side * 2.5 * dx)


def dim_h(x1, x2, y, ref, label):
    c.setStrokeColor(BLUE)
    c.setLineWidth(.8)
    over = 4 if y > ref else -4
    for x in (x1, x2):
        c.line(x, ref, x, y + over)
    c.line(x1, y, x2, y)
    arrow(x1, y, 1, 0)
    arrow(x2, y, -1, 0)
    text((x1 + x2) / 2, y + 6, label, 10, True, BLUE, "center")


def dim_v(y1, y2, x, ref, label):
    c.setStrokeColor(BLUE)
    c.setLineWidth(.8)
    over = 4 if x > ref else -4
    for y in (y1, y2):
        c.line(ref, y, x + over, y)
    c.line(x, y1, x, y2)
    arrow(x, y1, 0, 1)
    arrow(x, y2, 0, -1)
    c.saveState()
    c.translate(x - 7, (y1 + y2) / 2)
    c.rotate(90)
    text(0, 0, label, 10, True, BLUE, "center")
    c.restoreState()


def preview(x, y, size):
    if PREVIEW.exists():
        c.drawImage(str(PREVIEW), x, y, width=size, height=size,
                    preserveAspectRatio=True, mask="auto")
    else:
        c.setStrokeColor(GRAY)
        c.setDash(4, 4)
        c.rect(x + 30, y + 30, size - 60, size - 60)
        c.setDash()
        text(x + size / 2, y + size / 2, f"{PREVIEW.name} not found",
             12, color=GRAY, align="center")


def elevation(x0, front):
    """Front (Y-Z) or side (X-Z) view, centred on x0."""
    s, z0 = 1.31, 275

    def X(t):
        return x0 + s * t

    def Z(t):
        return z0 + s * t

    def box(centre, bottom, w, h):
        c.setStrokeColor(NAVY)
        c.setLineWidth(1)
        c.setFillColor(PALE)
        c.rect(X(centre - w / 2), Z(bottom), s * w, s * h, fill=1)

    width = PLATE_Y if front else PLATE_X
    text(x0, 693, "FRONT   /   Y-Z" if front else "SIDE   /   X-Z",
         13, True, align="center")
    for _, z in DECKS:
        box(0, z, width, PLATE_T)
    for d in (-1, 1):  # spacer columns
        box(d * (CORNER_Y if front else CORNER_X), BOTTOM_Z + PLATE_T,
            8, DECKS[-1][1] - BOTTOM_Z - PLATE_T)
    box(0, TOP_Z, BATTERY_Y if front else BATTERY_X, BATTERY_H)
    box(0, IMU_Z - IMU_H / 2, IMU_Y if front else IMU_X, IMU_H)
    box(-26 if front else 0, 138, 69 if front else 54, 2)  # controller board

    if front:
        for d in (-1, 1):
            box(d * STRAP_Y, BATTERY_TOP, STRAP_W, STRAP_T)
            box(d * MOTOR_Y, -MOTOR_D / 2, MOTOR_L, MOTOR_D)
            box(d * CLAMP_Y, CLAMP_BOTTOM, CLAMP_W, BOTTOM_Z - CLAMP_BOTTOM)
            box(d * WHEEL_Y, GROUND_Z, WHEEL_W, WHEEL_D)
        dim_h(X(-WHEEL_Y), X(WHEEL_Y), 169, Z(GROUND_Z), f"{TRACK} track")
        dim_h(X(-OVERALL_W / 2), X(OVERALL_W / 2), 133, Z(GROUND_Z),
              f"{OVERALL_W} overall")
    else:
        c.setStrokeColor(NAVY)
        path = c.beginPath()  # strap over the battery
        path.moveTo(X(-STRAP_X), Z(TOP_Z))
        path.lineTo(X(-STRAP_X), Z(OVERALL_TOP))
        path.lineTo(X(STRAP_X), Z(OVERALL_TOP))
        path.lineTo(X(STRAP_X), Z(TOP_Z))
        c.drawPath(path, fill=0)
        c.setFillColor(PALE)
        c.circle(x0, Z(0), s * WHEEL_D / 2, fill=1)
        c.circle(x0, Z(0), s * 34)
        dim_v(Z(GROUND_Z), Z(OVERALL_TOP), 1110, X(WHEEL_D / 2),
              f"{OVERALL_TOP - GROUND_Z:g} incl. straps")
        dim_h(X(GROUND_Z), X(-GROUND_Z), 168, Z(0), f"Ø{WHEEL_D}")

    dim_h(X(-width / 2), X(width / 2), 656, Z(TOP_Z), f"{width}")
    half = 122 if front else 64  # axle datum line
    c.setStrokeColor(GRAY)
    c.setDash(5, 4)
    c.line(X(-half), Z(0), X(half), Z(0))
    c.setDash()


def sheet_assembly():
    header("Robot   /   Mechanical assembly",
           "V1     |     Layout based on robot URDF     |     Axle datum Z = 0"
           "     |     Dimensions in mm     |     Schematic views", 1)
    preview(16, 213, 414)
    elevation(675, front=True)
    elevation(1000, front=False)
    text(45, 663, "Assembly reference", 15, True)
    text(45, 188, f"Chassis envelope    {PLATE_X} × {PLATE_Y} × {TOP_Z - BOTTOM_Z}", 13, True)
    rows = [
        f"Battery    {BATTERY_X} × {BATTERY_Y} × {BATTERY_H}    /    "
        f"centered at Z {TOP_Z + BATTERY_H / 2:g}",
        f"IMU    {IMU_X} × {IMU_Y} × {IMU_H}    /    centered at Z {IMU_Z}",
        f"Motors    Ø{MOTOR_D} × {MOTOR_L}    /    centered at Y ±{MOTOR_Y}",
        f"Wheel width    {WHEEL_W}    /    ground plane Z {GROUND_Z:g}",
    ]
    for i, row in enumerate(rows):
        text(45, 165 - 22 * i, row)
    text(505, 84, f"Motor shells end at |Y| = {MOTOR_END:g}. Wheel inner faces start at "
         f"|Y| = {WHEEL_FACE:g}. Verify the {WHEEL_FACE - MOTOR_END:g} mm gap under load.",
         11, True)
    c.showPage()


def plate(cx, cy, index, name, z):
    """Top view of one deck."""
    s = 2.12

    def hole(x, y, dia):
        c.circle(cx + x * s, cy + y * s, dia / 2 * s, fill=1)

    def slot(x, y, w, h, r=0):
        c.roundRect(cx + (x - w / 2) * s, cy + (y - h / 2) * s, w * s, h * s, r * s, fill=1)

    half_w, half_h = PLATE_X / 2 * s, PLATE_Y / 2 * s
    text(cx, 709, name, 15, True, align="center")
    c.setStrokeColor(NAVY)
    c.setLineWidth(1)
    c.setFillColor(PALE)
    c.roundRect(cx - half_w, cy - half_h, 2 * half_w, 2 * half_h, PLATE_R * s, fill=1)
    c.setFillColor(colors.white)
    for dx in (-1, 1):
        for dy in (-1, 1):
            hole(dx * CORNER_X, dy * CORNER_Y, 4.4)
            if name == "Drive":
                hole(dx * 25, dy * CLAMP_Y, 3.5)
            if name == "Battery":
                slot(dx * STRAP_X, dy * STRAP_Y, 4, 16)
        if name != "Battery":
            slot(dx * 30, 0, 9, 30, 3)
    c.setDash(3, 3)
    c.setStrokeColor(GRAY)
    c.line(cx - 94, cy, cx + 94, cy)
    c.line(cx, cy - 165, cx, cy + 165)
    c.setDash()
    dim_h(cx - half_w, cx + half_w, 316, cy - half_h, f"{PLATE_X}")
    if index == 0:  # same on every plate
        dim_v(cy - half_h, cy + half_h, cx - 104, cx - half_w, f"{PLATE_Y}")
    text(cx, 289, f"Underside Z = {z:g}", 12, True, BLUE, "center")


def sheet_decks():
    header("Deck profiles   /   Mounting details",
           "V1     |     Top views     |     X right, Y up     |     All feature centers "
           "measured from the plate center     |     DXF files use mm", 2)
    for i, (name, z) in enumerate(DECKS):
        plate(170 + i * 284, 503, i, name, z)
    notes = [
        ("All decks", [
            f"Thickness {PLATE_T}, corner radius {PLATE_R}.",
            f"4 × Ø4.4 at (±{CORNER_X}, ±{CORNER_Y}).",
            "Cable slots on first three decks only,", "9 × 30, R3 at (±30, 0)."]),
        ("Drive and battery", [
            f"Drive holes 4 × Ø3.5 at (±25, ±{CLAMP_Y}).",
            "Battery slots 4 × 4 wide × 16 long,",
            f"centered at (±{STRAP_X}, ±{STRAP_Y}).", f"Use two {STRAP_W} wide straps."]),
        ("Split clamps", [
            f"Each pair spans 60 X × {CLAMP_W} Y.",
            f"Bore Ø{MOTOR_D}, axis Y, split gap 0.8.",
            f"Saddle Z 0.4 to {BOTTOM_Z}, cap {CLAMP_BOTTOM} to -0.4.",
            f"Two Ø3.5 holes on {CLAMP_Y} pitch per pair."]),
        ("Stack and fit", [
            "Spacer lengths " + ", ".join(f"{v:g}" for v in SPACERS) + ".",
            "Check motor diameter and encoder.",
            f"Saddle crown is only {BOTTOM_Z - MOTOR_D / 2:g} thick.",
            "Verify preload and material strength."]),
    ]
    for i, (title, lines) in enumerate(notes):
        x = 46 + i * 285
        text(x, 225, title, 14, True)
        for j, line in enumerate(lines):
            text(x, 198 - 20 * j, line)
    text(46, 80, "No board-specific holes. Confirm carrier and connector clearances before "
         "adding holes. Use the STEP assembly for spatial reference.", 11, True, BLUE)
    c.showPage()


if __name__ == "__main__":
    sheet_assembly()
    sheet_decks()
    c.save()
    print(f"Wrote {OUTPUT}")