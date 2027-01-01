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
import math
teal=(.05,.43,.44)
ink=(.12,.17,.23)
silver=(.7,.75,.78)
orange=(.98,.53,.15)
rubber=(.075,.09,.115)
def save(name,q,flat=False):
    assert len(q.solids().vals())==1 and q.val().isValid()
    for ext in ['step','stl']:
        cq.exporters.export(q,str(PARTS/(name+'.'+ext)),tolerance=.04,angularTolerance=.09)
    if flat: cq.exporters.export(q.section(2),str(PARTS/(name+'.dxf')))
# XY : deck profiles centered on axle
for i,(name,z) in enumerate([('drive',20),('imu',43.5),('controller',128),('battery',236)]):
    q=box(80,150,4,z=2).edges('|Z').fillet(6)
    for x in [-33,33]:
        for y in [-67,67]:
            q=q.cut(zcyl(2.2,6,x,y,-1))
    if i==0:
        for x in [-25,25]:
            for y in [-50,50]: q=q.cut(zcyl(1.75,6,x,y,-1))
    if i==3:
        for x in [-24,24]:
            for y in [-34,34]:q=q.cut(box(4,16,6,x,y,2))
    else:
        for x in [-30,30]:
            q=q.cut(box(9,30,6,x,0,2).edges('|Z').fillet(3))
    save(name,q,True)
    add(name+'_deck',q.translate((0,0,z)),teal if i in (0,3) else silver,'deck')
for x in [-33,33]:
    for y in [-67,67]:
        for z,end in [(24,43.5),(47.5,128),(132,236)]:
            add(f'post_{x}_{y}_{z}',zcyl(4,end-z,x,y,z).cut(zcyl(2.2,end-z+2,x,y,z-1)),ink)
        add(f'rod_{x}_{y}',zcyl(2,231,x,y,15),silver)
        for z in [16,240]:
            nut=cq.Workplane('XY').polygon(6,8).extrude(4).cut(zcyl(2,6,z=-1))
            add(f'nut_{x}_{y}_{z}',nut.translate((x,y,z)),silver)
# Split motor clamps. 0.8 mm separation before preload.
for name,a,b in [('saddle',.4,20),('cap',-22,-.4)]:
    q=box(60,18,b-a,z=(a+b)/2).cut(ycyl(18.5,20,0,-10,0))
    for x in [-25,25]:q=q.cut(zcyl(1.75,50,x,0,-25))
    save(name,q.translate((0,0,-a)))
    for side in [-1,1]:add(name+str(side),q.translate((0,50*side,0)),orange,'clamp')
for side in [-1,1]:
    tag='L' if side==1 else 'R'
    def mount(n,q,col):add(tag+n,q if side==1 else q.mirror('XZ'),col)
    mount('motor',ycyl(18.5,60,0,25),silver)
    mount('shaft',ycyl(3,28,0,85),silver)
    tire=ycyl(50,26,0,87).cut(ycyl(34,28,0,86))
    for y in [92,99,106]:
        tire=tire.cut(ycyl(51,2,0,y).cut(ycyl(48,2,0,y)))
    mount('tyre',tire,rubber)
    hub=ycyl(34,23,0,88.5).cut(ycyl(3,26,0,87))
    for i in range(6):
        t=i*math.pi/3
        hub=hub.cut(ycyl(7,26,21*math.cos(t),87,21*math.sin(t)))
    mount('hub',hub,teal)
    for x in [-25,25]:
        mount('bolt'+str(x),zcyl(1.5,50,x,50,-22),silver)
        mount('head'+str(x),zcyl(3,3,x,50,-25),ink)
        mount('nut'+str(x),zcyl(3,3,x,50,24).cut(zcyl(1.5,4,x,50,24)),ink)
add('battery',box(40,110,35,z=257.5),(.13,.31,.61))
for y in [-34,34]:
    for x in [-24,24]:add(f'band_{x}_{y}',box(1,12,40,x,y,255),ink)
    for z in [234.5,275.5]:add(f'wrap_{y}_{z}',box(49,12,1,0,y,z),ink)
add('IMU',box(20,20,5,z=50),(.09,.58,.32))
for n,w,l,y,col in [('UNO',54,69,-26,(.05,.36,.65)),('driver',32,32,36,(.62,.18,.22))]:
    add(n+'_mount',box(24,26,6,0,y,135),ink)
    add(n,box(w,l,2,0,y,139),col)
    for x in [-w/2+3,w/2-3]:add(n+str(x),box(4,l-14,9,x,y,144.5),ink)
    add(n+'_IC',box(9,l*.4,4,0,y,142),rubber)
add('USB',box(12,16,11,-12,-54,145.5),silver)
assembly.export(str(OUT/'Robot.step'),exportType='STEP')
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
for i,(n,s,*_) in enumerate(items):
    for m,t,*_ in items[:i]:
        a,b=s.BoundingBox(),t.BoundingBox()
        if all(min(getattr(a,k+'max'),getattr(b,k+'max'))-max(getattr(a,k+'min'),getattr(b,k+'min'))>1e-5 for k in 'xyz'):
            v=s.intersect(t).Volume()
            assert v<1e-4,(n,m,v)
print('No volume intersections')
