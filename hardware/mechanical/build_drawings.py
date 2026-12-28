"""Regenerate V1 engineering overview and exact deck DXF profiles from STEP.
Requires CadQuery and ReportLab. All distances in mm. Concept ONLY, not production drawings.
"""
from pathlib import Path
import math
import cadquery as cq
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A3, landscape
from reportlab.lib import colors
from reportlab.lib.utils import ImageReader
ROOT=Path(__file__).resolve().parent
DRAW=ROOT/'drawings'; DRAW.mkdir(exist_ok=True)
W,H=landscape(A3)
c=canvas.Canvas(str(DRAW/'Mechanical-drawings-V1.pdf'),pagesize=(W,H))
c.setTitle('Self-Balancing Robot | Concept mechanical drawings V1')
navy=colors.HexColor('#18344a'); blue=colors.HexColor('#17658b')
gray=colors.HexColor('#617484'); pale=colors.HexColor('#e8f2f6')
def text(x,y,s,size=11,bold=False,color=navy):
 c.setFillColor(color); c.setFont('Helvetica-Bold' if bold else 'Helvetica',size); c.drawString(x,y,s)
def center(x,y,s,size=11,bold=False,color=navy):
 c.setFillColor(color); c.setFont('Helvetica-Bold' if bold else 'Helvetica',size); c.drawCentredString(x,y,s)
def header(title,sub,page):
 c.setFillColor(navy);c.rect(0,H-92,W,92,fill=1,stroke=0)
 text(38,H-41,title,28,True,colors.white);text(40,H-65,sub,12,False,colors.HexColor('#d0e3ed'))
 c.setStrokeColor(gray);c.line(36,48,W-36,48)
 text(40,30,'CONCEPT V1  /  ALL DIMENSIONS IN mm  /  DO NOT FABRICATE UNTIL COMPONENTS ARE VERIFIED',10,True,gray)
 text(W-100,30,f'{page} / 2',10,False,gray)
def dim_h(x1,x2,y,ref,s):
 c.setStrokeColor(blue);c.setLineWidth(.8)
 c.line(x1,ref,x1,y+4);c.line(x2,ref,x2,y+4);c.line(x1,y,x2,y)
 for x,d in [(x1,1),(x2,-1)]:c.line(x,y,x+5*d,y+2.5);c.line(x,y,x+5*d,y-2.5)
 center((x1+x2)/2,y+6,s,10,True,blue)
def dim_v(y1,y2,x,ref,s):
 c.setStrokeColor(blue);c.setLineWidth(.8)
 c.line(ref,y1,x+4,y1);c.line(ref,y2,x+4,y2);c.line(x,y1,x,y2)
 for y,d in [(y1,1),(y2,-1)]:c.line(x,y,x+2.5,y+5*d);c.line(x,y,x-2.5,y+5*d)
 c.saveState();c.translate(x-7,(y1+y2)/2);c.rotate(90);center(0,0,s,10,True,blue);c.restoreState()
def rect(x,y,w,h,fill=None):
 c.setStrokeColor(navy);c.setLineWidth(1)
 if fill:c.setFillColor(fill)
 c.rect(x,y,w,h,stroke=1,fill=int(fill is not None))
# Sheet 1 - assembly envelope with documented approximate outer bounds
header('01  |  Assembly layout','Two-wheel inverted pendulum • nominal geometry • simplified orthographic views',1)
# render panel left
c.drawImage(str(ROOT/'CAD-preview.png'),36,225,width=370,height=370,mask='auto')
text(40,180,'Rendered CAD assembly',14,True)
text(40,160,'Reference electronics and motors are not vendor models.',10,False,gray)
# assembly front & side, schematic dimensions relative axle
s=1.66; z0=310; fx=660; sx=1002
def zz(z): return z0+s*z
def xx(x,origin): return origin+s*x
for x0,half,wheels in [(fx,90,'front'),(sx,70,'side')]:
    center(x0,705,'FRONT (+X)' if wheels=='front' else 'SIDE (+Y)',13,True)
    c.setStrokeColor(gray);c.setDash(4,3);c.line(xx(-half-30,x0),zz(0),xx(half+30,x0),zz(0));c.setDash()
    for z in (24,116,200):
        rect(xx(-half,x0),zz(z),2*half*s,5*s,pale)
    for p in (-half+16,half-16):
        for a,b in [(29,116),(121,200)]:rect(xx(p-4,x0),zz(a),8*s,(b-a)*s)
    # battery block schematic
    bw=64 if wheels=='front' else 80
    rect(xx(-bw/2,x0),zz(29),bw*s,39*s,colors.HexColor('#cfd6db'))
    # electronics envelope only
    rect(xx(-50,x0),zz(124),100*s,19*s,colors.HexColor('#afcfd7'))
    c.setStrokeColor(gray);c.setLineWidth(1);c.line(xx(-half-35,x0),zz(-40),xx(half+35,x0),zz(-40))
    if wheels=='front':
        for yy in (-105,105):rect(xx(yy-12.5,x0),zz(-40),25*s,80*s,colors.HexColor('#72808b'))
        dim_h(xx(-105,x0),xx(105,x0),zz(-66),zz(-40),'210 track')
        dim_h(xx(-90,x0),xx(90,x0),zz(224),zz(205),'180 deck')
        dim_v(zz(-40),zz(207),xx(-135,x0),xx(-118,x0),'247 overall (approx.)')
    else:
        c.setFillColor(colors.HexColor('#72808b'));c.setStrokeColor(navy);c.circle(x0,zz(0),40*s,fill=1,stroke=1)
        c.setFillColor(colors.HexColor('#d8e0e5'));c.circle(x0,zz(0),28*s,fill=1,stroke=1)
        dim_h(xx(-70,x0),xx(70,x0),zz(224),zz(205),'140 deck')
        dim_v(zz(-40),zz(40),xx(55,x0),xx(40,x0),'80 wheel dia.')
# Note block
text(460,182,'Vertical deck positions above axle: 24 / 116 / 200',12,True)
text(460,161,'Each deck nominally 5 mm thick. Nominal wheel width 25 mm.',11)
text(460,141,'Motor bracket geometry is provisional; update to the selected motor face.',11)
text(460,121,'Overall width including hub caps approx. 237 mm; no wiring is modeled.',11)
c.showPage()
# Sheet 2: true top profiles of deck STEP faces, dimensioned overall
header('02  |  Deck profiles','Exact planar contours extracted from CAD • DXF profiles supplied separately • not a release for manufacture',2)
scale=1.75
specs=[
 ('lower_deck','LOWER DECK','4 spacer holes dia. 4.4; 4 motor bracket holes dia. 3.6',
  '4 battery strap slots 5 x 20; spacer centres X ±56, Y ±74.'),
 ('middle_deck','MIDDLE DECK','4 spacer holes dia. 4.4; 40 grid holes dia. 3.4',
  'Grid X = -32,-16,0,16,32; Y = -56 to 56, pitch 16.'),
 ('upper_deck','UPPER DECK','4 spacer holes dia. 4.4; 2 cable holes dia. 8',
  'Carry slot 63 x 19; corners R8 on all three decks.')
]
for (name,title,l1,l2),ox in zip(specs,[205,596,986]):
    oy=480
    center(ox,710,title,14,True)
    face=cq.importers.importStep(str(ROOT/'parts'/f'{name}.step')).faces('>Z').val()
    wires=[w.translate((0,0,-5)) for w in face.Wires()]
    cq.exporters.exportDXF(wires,str(DRAW/f'{name}.dxf'))
    c.setLineWidth(.9);c.setStrokeColor(navy)
    for wire in wires:
      for edge in wire.Edges():
        points,_=edge.sample(48 if edge.geomType()!='LINE' else 2)
        path=c.beginPath()
        for i,p in enumerate(points):
            # X horizontal: depth 140; Y vertical: width 180
            a,b=ox+scale*p.x,oy+scale*p.y
            if i==0:path.moveTo(a,b)
            else:path.lineTo(a,b)
        c.drawPath(path)
    dim_h(ox-70*scale,ox+70*scale,oy-90*scale-26,oy-90*scale,'140')
    dim_v(oy-90*scale,oy+90*scale,ox-70*scale-25,ox-70*scale,'180')
    text(ox-160,236,'Thickness: 5 mm',11,True)
    text(ox-160,216,l1,9.8)
    text(ox-160,199,l2,9.2)
    text(ox-160,180,'Profiles include all openings. DXF units: mm.',9,False,gray)
text(40,123,'Before fabrication',14,True)
text(40,102,'Confirm actual motor/PCB hole patterns, strap attachment, material strength, thickness, fasteners and required clearances.',11)
text(40,83,'DXFs are exact concept contours, without kerf/tool compensation. Verify with the fabricator.',11)
c.showPage();c.save()
