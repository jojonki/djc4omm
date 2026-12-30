# /// script
# requires-python = ">=3.11"
# dependencies = ["reportlab","trimesh","numpy","scipy","networkx","manifold3d","rtree","shapely"]
# ///
"""djc4omm v2 を印刷する前に、手と基板を合わせる A4 原寸図。"""
from math import sin, cos, radians
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from v2 import printed, KEYS, ROOT, PADS, RAILS, row_x, POSTS, Y, PX, TOP, TAB, POCKET, WIRE_DROP

out = ROOT / 'docs/v2-template-a4.pdf'
out.parent.mkdir(parents=True,exist_ok=True)
c = canvas.Canvas(str(out),pagesize=A4,invariant=1)
c.setTitle('djc4omm v2   A04   |   1:1   |   A4')
c.scale(mm,mm)
c.setLineCap(1)


def pen(width,grey=0):
    c.setStrokeGray(grey)
    c.setLineWidth(width)


def label(x,y,s,size=3,face='Helvetica',align='left',grey=0):
    c.setFont(face,size)
    c.setFillGray(grey)
    {'left':c.drawString,'right':c.drawRightString,'center':c.drawCentredString}[align](x,y,s)


def cross(x,y,r):
    c.line(x-r,y,x+r,y)
    c.line(x,y-r,x,y+r)


label(14,277,'djc4omm v2',8,'Helvetica-Bold')
label(64,277,'A04',3.6,'Courier')
label(196,277,'A4    /    100%    /    1 : 1',3.6,'Courier','right')
pen(.36)
c.line(14,272,196,272)
# ボタンのつばが当たる面から、はんだ込みの先端と底板までを原寸で比較する。
label(14,263,'KEY   /   DEPTH',3.6,'Helvetica-Bold')
for y,depth,name in ((251, TOP-TAB+WIRE_DROP, 'WIRE'), (238, TOP-POCKET, 'FLOOR')):
    label(14,y+3.4,f'{name}  {depth:.1f} mm',3.1,'Courier')
    pen(.28)
    c.line(14,y,14+depth,y)
    for x in (14,14+depth):
        c.line(x,y-1.6,x,y+1.6)
c.saveState()
c.translate(105,193)
# 実際のボタンカバーの断面を写す。スリットやネジ穴は除く
curves = printed()['button_cover'].section(plane_normal=[0,0,1],plane_origin=[0,0,30]).discrete
outer = max(curves,key=lambda p:max(p[:,0])-min(p[:,0]))
path = c.beginPath()
path.moveTo(*outer[0,:2])
for x,y,z in outer[1:]:
    path.lineTo(x,y)
path.close()
pen(.5)
c.drawPath(path)
pen(.4)
c.circle(0,0,60)
pen(.15,.48)
c.circle(0,0,59)
pen(.24,.54)
for i in range(80):
    a = radians(4.5*i)
    r = 53 if i%10==0 else 55
    c.line(r*cos(a),r*sin(a),57*cos(a),57*sin(a))
pen(.32)
cross(0,0,1.8)
label(0,12,'Ø120',4.6,'Helvetica-Bold','center')
for k,(x,y) in KEYS.items():
    pen(.22,.55)
    c.circle(x,y,16.8)
    pen(.38)
    c.circle(x,y,15.1)
    pen(.2,.5)
    c.circle(x,y,13.25)
    label(x,y-1.8,k,5.3,'Helvetica-Bold','center')
for side in [-1,1]:
    pen(.9,.26)
    c.arc(-47,-47,47,47, startAng=-49 if side>0 else 205, extent=24)
    for angle in ([-49,-25] if side>0 else [205,229]):
        a=radians(angle)
        c.circle(47*cos(a),47*sin(a),1)
pen(.18,.35)
c.line(-28,-103,-14,-103)
c.line(14,-103,28,-103)
label(0,-104,'4 × Ø30',3.5,'Helvetica-Bold','center')
c.restoreState()
pen(.35)
c.line(14,81,196,81)
label(14,72,'01    /    50 mm',3.8,'Helvetica-Bold')
pen(.3)
for i in range(51):
    c.line(14+i,59,14+i,59+(4 if i%10==0 else 2 if i%5==0 else 1))
c.line(14,59,64,59)
label(14,50,'0',3,'Courier')
label(64,50,'50',3,'Courier','right')
label(14,37,'02    /    PCB',3.8,'Helvetica-Bold')
label(14,29,'88.9 × 52.1 × 1 mm',3.5,'Courier')
label(14,22,'M2  78.7 × 35.5',3.5,'Courier')
label(14,15,'M3  73.7',3.5,'Courier')
# 添付図と同じ向きで、取付穴と C11〜30、H11〜30 を示す。
c.saveState()
c.translate(111.5,43)
pen(.3)
c.roundRect(-44.45,-26.05,88.9,52.1,6)
pen(.15)
for x,y in POSTS:
    c.circle(x,y-Y,1.1)
    cross(x,y-Y,1.8)
for s in (-1,1):
    c.circle(s*36.85,0,1.6)
    cross(s*36.85,0,2.1)
    for y in (-1.27,1.27):
        c.circle(s*41.91,y,.6)
    pen(.33)
    c.roundRect(PX-25.4,s*8.89-1.27,50.8,2.54,.45)
    pen(.15)
for i in range(1,31):
    for y in (*PADS,*RAILS):
        pen(.14,.34)
        c.circle(row_x(i),y,.6)
    if i in (1,10,11,20,30):
        label(row_x(i),16.9,str(i),1.8,'Helvetica','center')
for y,k in ((8.89,'H'),(-8.89,'C')):
    label(-39.6,y-.65,k,2.2,'Helvetica-Bold','center')
label(-9,-.85,'< USB',2.7,'Courier-Bold','center')
label(18,-.85,'Pico 2 H',2.7,'Courier-Bold','center')
c.restoreState()
label(162,64,'03    /    Pico 2 H',3.7,'Helvetica-Bold')
label(162,53,'2 × 20   2.54 mm',3.4,'Courier')
label(162,42,'C11    01',3.4,'Courier')
label(162,35,'C30    20',3.4,'Courier')
label(162,26,'H11    40',3.4,'Courier')
label(162,19,'H30    21',3.4,'Courier')
c.showPage()
c.save()
print(out)
