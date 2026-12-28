"""Parametric concept assembly. Units mm; axle origin, X forward, Y left, Z up.
Run with Python + CadQuery 2.7: python build_cad.py
The motor/PCB/battery shapes are envelopes, not vendor CAD.
"""
from pathlib import Path
import cadquery as cq
import json

OUT = Path(__file__).resolve().parent
PARTS = OUT / "parts"
PARTS.mkdir(exist_ok=True)
# Primary design parameters (mm)
DEPTH, WIDTH = 140., 180.
WHEEL_R, WHEEL_W, TRACK = 40.,25.,210.
PLATE_T=5.
LOW, MID, TOP = 24.,116.,200.
POST_X,POST_Y=56.,74.
MOTOR_R,MOTOR_L=12.5,58.
BRACKET_Y=78.
assembly=cq.Assembly(name="Balance_RL_concept")
items=[]
def add(name, obj, rgb, kind="reference"):
    shape=obj.val() if isinstance(obj,cq.Workplane) else obj
    if not shape.isValid(): raise ValueError(f"Invalid part {name}")
    if shape.Volume() <= 0: raise ValueError(f"No solid {name}")
    assembly.add(shape,name=name,color=cq.Color(*rgb))
    items.append((name,shape,rgb,kind))
    return shape
def box(dx,dy,dz,x=0,y=0,z=0):
    return cq.Workplane("XY").box(dx,dy,dz).translate((x,y,z))
def zcyl(r,h,x=0,y=0,z=0):
    return cq.Workplane("XY").circle(r).extrude(h).translate((x,y,z))
def ycyl(r,h,x=0,y=0,z=0):
    # cylinder spans y to y+h (axis +Y)
    return zcyl(r,h).rotate((0,0,0),(1,0,0),-90).translate((x,y,z))
def plate(z,kind):
    q=cq.Workplane("XY").box(DEPTH,WIDTH,PLATE_T,centered=(True,True,False)).edges("|Z").fillet(8)
    # 4 spacer holes
    for x in (-POST_X,POST_X):
        for y in (-POST_Y,POST_Y):
            q=q.cut(zcyl(2.2,PLATE_T+2,x,y,-1))
    if kind=="lower":
        # Strap slots for battery; motor mount attachment holes
        for x in (-48,48):
            for y in (-24,24):
                q=q.cut(box(5,20,PLATE_T+2,x,y,PLATE_T/2))
        for x in (-18,18):
            for y in (-65,65): q=q.cut(zcyl(1.8,PLATE_T+2,x,y,-1))
    elif kind=="middle":
        # universal mounting grid and wire pass-through; not exact PCB holes
        for x in (-32,-16,0,16,32):
            for y in (-56,-40,-24,-8,8,24,40,56): q=q.cut(zcyl(1.7,PLATE_T+2,x,y,-1))
        for y in (-65,65): q=q.cut(box(16,7,PLATE_T+2,0,y,PLATE_T/2))
    else:
        # rounded carrying slot and cable pass-throughs
        q=q.cut(cq.Workplane("XY").slot2D(63,19,0).extrude(PLATE_T+2).translate((0,0,-1)))
        for x in (-38,38): q=q.cut(zcyl(4,PLATE_T+2,x,0,-1))
    return q.translate((0,0,z))

blue=(0.055,0.34,0.56)
silver=(.61,.68,.73)
dark=(.07,.085,.105)
cyan=(.03,.40,.50)
for z,kind in [(LOW,'lower'),(MID,'middle'),(TOP,'upper')]:
    p=add(kind+"_deck",plate(z,kind),blue,"concept_chassis")
    # local manufacturing coordinates: underside Z=0
    local=p.translate((0,0,-z))
    cq.exporters.export(local,str(PARTS/f"{kind}_deck.step"))
    cq.exporters.export(local,str(PARTS/f"{kind}_deck.stl"),tolerance=.05,angularTolerance=.12)

for x in (-POST_X,POST_X):
    for y in (-POST_Y,POST_Y):
        for a,b in [(LOW+PLATE_T,MID),(MID+PLATE_T,TOP)]:
            spacer=zcyl(4,b-a,x,y,a).cut(zcyl(2.2,b-a+2,x,y,a-1))
            add(f"spacer_{x}_{y}_{a}",spacer,silver,"standard_hardware")
        for z in (LOW-2,TOP+PLATE_T):
            add(f"fastener_{x}_{y}_{z}",zcyl(3.8,2,x,y,z),dark,"standard_hardware")

for side in (-1,1):
    tag="left" if side==1 else "right"
    # Motor bracket: face plate with M3 placeholder patterns and flange;
    # mirrored from positive side. Model is for layout until motor datasheet known.
    face=box(48,5,46,0,BRACKET_Y+2.5,1)
    face=face.cut(ycyl(7,7,0,BRACKET_Y-1,0))
    for x in (-9,9):
        for z in (-8,8): face=face.cut(ycyl(1.7,7,x,BRACKET_Y-1,z))
    flange=box(48,25,4,0,BRACKET_Y-7.5,LOW-2)
    for x in (-18,18): flange=flange.cut(zcyl(1.8,6,x,65,LOW-5))
    bracket=face.union(flange)
    if side==-1: bracket=bracket.mirror("XZ")
    add(tag+"_motor_mount",bracket,blue,"concept_chassis")
    cq.exporters.export(bracket,str(PARTS/f"{tag}_motor_mount.step"))
    cq.exporters.export(bracket,str(PARTS/f"{tag}_motor_mount.stl"),tolerance=.05,angularTolerance=.12)
    # Envelopes of gearmotor and encoder, aligned with wheel axle.
    mstart=BRACKET_Y-MOTOR_L
    motor=ycyl(MOTOR_R,MOTOR_L-14,0,mstart,0)
    gearbox=ycyl(MOTOR_R,14,0,BRACKET_Y-14,0)
    endcap=ycyl(10,8,0,mstart-8,0)
    shaft=ycyl(3,TRACK/2+WHEEL_W/2-BRACKET_Y,0,BRACKET_Y,0)
    def flip(s):return s if side==1 else s.mirror("XZ")
    add(tag+"_motor",flip(motor),silver)
    add(tag+"_gearbox",flip(gearbox),(.77,.70,.47))
    add(tag+"_encoder",flip(endcap),dark)
    add(tag+"_shaft",flip(shaft),silver)
    # Wheel: tire annulus and hub. Reference parts only.
    y0=TRACK/2-WHEEL_W/2
    tire=ycyl(WHEEL_R,WHEEL_W,0,y0,0).cut(ycyl(29,WHEEL_W+2,0,y0-1,0))
    # shallow circumferential grooves for a recognizable tire profile
    for g in [y0+5,y0+12,y0+19]:
        groove=ycyl(WHEEL_R+.2,1.1,0,g,0).cut(ycyl(WHEEL_R-1.2,1.1,0,g,0))
        tire=tire.cut(groove)
    hub=ycyl(28.8,WHEEL_W-3,0,y0+1.5,0).cut(ycyl(3.1,WHEEL_W+1,0,y0-.5,0))
    # six openings through the hub (envelope of wheel hub)
    import math
    for i in range(6):
        a=2*math.pi*i/6
        hub=hub.cut(ycyl(5,WHEEL_W+1,16*math.cos(a),y0-.5,16*math.sin(a)))
    add(tag+"_tire",flip(tire),dark)
    add(tag+"_hub",flip(hub),(.27,.33,.38))
    add(tag+"_hub_cap",flip(ycyl(9,2,0,y0+WHEEL_W-1,0)),silver)

# Battery envelope and straps on the lower shelf.
add("battery_envelope",box(80,64,39,0,0,LOW+PLATE_T+19.5),(.22,.25,.29))
for y in (-22,22):
    # visual strap (approximate top section and side pieces)
    add(f"battery_strap_top_{y}",box(82,9,2,0,y,LOW+PLATE_T+40),(.93,.56,.13))
    for x in (-41,41):
        add(f"battery_strap_side_{x}_{y}",box(2,9,39,x,y,LOW+PLATE_T+19.5),(.93,.56,.13))
# Electronics envelopes, clearance of connectors; not dimensioned vendor parts.
z=MID+PLATE_T
add("arduino_uno_envelope",box(69,54,2,10,-35,z+5),cyan)
add("uno_usb_envelope",box(16,12,11,-20,-51,z+11.5),silver)
add("uno_power_jack_envelope",box(13,10,13,-19,-17,z+12.5),dark)
add("uno_mcu_envelope",box(25,9,4,17,-33,z+8),dark)
for y in (-58,-12):
    add(f"uno_header_{y}",box(42,4,8,15,y,z+10),dark)
add("motor_driver_envelope",box(37,34,2,15,40,z+4),(.48,.10,.15))
add("driver_ic_envelope",box(13,13,3,15,40,z+6.5),dark)
for x in (0,30):
    add(f"driver_terminal_{x}",box(5,26,8,x,40,z+9),(.16,.47,.25))
add("imu_envelope",box(22,16,2,-37,5,z+4),(.12,.50,.27))
add("imu_chip_envelope",box(5,5,2,-37,5,z+6),dark)
# Board standoffs: reference only; holes in grid do not imply vendor alignment.
for name,x,y in [("uno",10,-35),("driver",15,40),("imu",-37,5)]:
    add(name+"_mount_pad",box(16,10,3,x,y,z+1.5),(.77,.79,.78))

# Full STEP assembly with components and colors; separate render meshes for local preview.
assembly.export(str(OUT/"Self-Balancing-Robot.step"),exportType="STEP")
meshdir=OUT/"_render_meshes"; meshdir.mkdir(exist_ok=True)
manifest=[]
for i,(name,s,rgb,kind) in enumerate(items):
    f=meshdir/f"{i:02d}.stl"
    cq.exporters.export(s,str(f),tolerance=.12,angularTolerance=.2)
    manifest.append(dict(name=name,file=f.name,color=rgb,kind=kind,volume_mm3=s.Volume()))
( meshdir/"manifest.json").write_text(json.dumps(manifest,indent=2))
compound=cq.Compound.makeCompound([s for _,s,_,_ in items])
bb=compound.BoundingBox()
print("Validated",len(items),"solid components; overall bounds (X,Y,Z):",bb.xlen,bb.ylen,bb.zlen)
print("Assembly size:",(OUT/"Self-Balancing-Robot.step").stat().st_size,"bytes")
