"""Parametric Signal K server case: Pi 5 + Pimoroni NVMe Base + MacArthur HAT.

Run inside FreeCAD (Python console / MCP execute_code):
    exec(open("/home/ron/Repos/signalk-server-case/case.py").read())

Orientation (as installed): Ethernet/USB end = BOTTOM (x = 0), far end = TOP,
lid faces the viewer, so the LEFT side is the long wall at y = OUT_W.
"""
import FreeCAD as App, FreeCADGui as Gui, Part, Mesh
from FreeCAD import Vector as V

OUT_DIR = "/home/ron/Repos/signalk-server-case/"
EXPORT = True

# ---------------- Parameters (mm) ----------------
W, FLOOR = 2.5, 2.5
STACK_L, STACK_W, STACK_H = 103.0, 69.0, 53.5
GAP_PORT = 1.0      # stack -> bottom (port) wall
GAP_TOP  = 16.0     # stack -> top wall (wiring, SD/PCIe flex)
GAP_RIGHT = 8.0     # stack -> right wall
GAP_LEFT  = 28.0    # stack -> left wall: room for panel-mount connector bodies + wiring
HEAD = 7.0          # clearance above IMU
R = 4.0             # outer corner radius

# Left-wall panel-mount connectors: (name, hole dia, x from top outer edge, z from base)
# x measured from the TOP end of the case; z from the outside bottom.
LEFT_HOLES = [
    ("NMEA2000",   15.75, 24.0, 45.0),   # upper row, near the top
    ("Power",      10.5,  50.0, 45.0),   # upper row, beside NMEA 2000
    ("NMEA0183_1", 15.75, 24.0, 19.0),   # lower row
    ("NMEA0183_2", 15.75, 52.0, 19.0),   # lower row
    ("SDCard",     20.5,  84.0, None),   # None -> vertically centred
]
RESERVED_0183 = []   # (x from top, z) ghost markers for not-yet-cut holes

# Wall-mount flanges (top & bottom ends, flush with the base)
FL_OUT, FL_W, FL_T = 14.0, 24.0, 4.0   # protrusion, width, thickness
FL_Y = 16.0                            # flange centre from each long side
FL_HOLE, FL_SLOT = 4.5, 4.0            # M4 / #8 screw, 4 mm horizontal slot for levelling
FL_RIB, FL_RIB_H = 3.0, 10.0           # gusset thickness, height up the end wall

IN_L = GAP_PORT + STACK_L + GAP_TOP
IN_W = GAP_RIGHT + STACK_W + GAP_LEFT
IN_H = STACK_H + HEAD
OUT_L, OUT_W = IN_L + 2*W, IN_W + 2*W
BODY_H = FLOOR + IN_H

PCB = 1.6
z_pi_top  = FLOOR + 6.75 + PCB + 6.5 + PCB
z_hat_bot = z_pi_top + 19.9

stack_x0, stack_y0 = W + GAP_PORT, W + GAP_RIGHT
pi_x0 = stack_x0 + 2.0                       # assumes ports protrude 2 mm past PCB
pi_y0 = stack_y0 + (STACK_W - 56) / 2        # assumes Pi centred in 69 mm
holes = [(pi_x0 + 85 - hx, pi_y0 + hy) for hx in (3.5, 61.5) for hy in (3.5, 52.5)]


def rbox(l, w, h, r, x=0, y=0, z=0):
    b = Part.makeBox(l, w, h, V(x, y, z))
    if r > 0:
        b = b.makeFillet(r, [e for e in b.Edges
                             if abs(e.Vertexes[0].Point.z - e.Vertexes[1].Point.z) > 1e-6])
    return b


def xslot(x, y, z, length, dia, h):
    s = Part.makeBox(length, dia, h, V(x - length/2, y - dia/2, z))
    for dx in (-length/2, length/2):
        s = s.fuse(Part.makeCylinder(dia/2, h, V(x + dx, y, z)))
    return s


doc = App.ActiveDocument if App.ActiveDocument and App.ActiveDocument.Name == "SignalK_Case" \
    else App.newDocument("SignalK_Case")
for o in list(doc.Objects):
    doc.removeObject(o.Name)

# ---------------- Body ----------------
body = rbox(OUT_L, OUT_W, BODY_H, R)
body = body.cut(rbox(IN_L, IN_W, IN_H + 1, R - W + 0.5, W, W, FLOOR))

P = 8.0
posts = [(px, py) for px in (W, W + IN_L - P) for py in (W, W + IN_W - P)]
for px, py in posts:
    body = body.fuse(Part.makeBox(P, P, IN_H, V(px, py, FLOOR)))
post_c = [(px + P/2, py + P/2) for px, py in posts]
for cx, cy in post_c:   # M3 heat-set inserts
    body = body.cut(Part.makeCylinder(2.0, 9, V(cx, cy, BODY_H - 9)))

for hx, hy in holes:    # slotted M2.5 floor holes + counterbore
    body = body.cut(xslot(hx, hy, -1, 6, 2.9, FLOOR + 2))
    body = body.cut(xslot(hx, hy, -1, 6, 5.5, 2.2))

# Ethernet + 4x USB opening (bottom wall)
op_w = 60.0
op_y = pi_y0 + 28 - op_w/2
op_z0, op_z1 = z_pi_top - 0.5, z_hat_bot - 1.0
body = body.cut(Part.makeBox(W + 2, op_w, op_z1 - op_z0, V(-1, op_y, op_z0)))

# Left-wall panel-mount holes
for name, d, xt, z in LEFT_HOLES:
    zc = BODY_H / 2 if z is None else z
    body = body.cut(Part.makeCylinder(d/2, W + 2, V(OUT_L - xt, OUT_W + 1, zc), V(0, -1, 0)))

# Low intake vent slots on the right wall (left wall is the connector panel)
for i in range(13):
    body = body.cut(Part.makeBox(3, W + 2, 12, V(W + 14 + i*7, -1, FLOOR + 3)))

# Wall-mount flanges: flush with the base (which sits against the wall), two on each end
for xe, sgn in ((0.0, -1), (OUT_L, 1)):          # bottom (port) end, top end
    for yc in (FL_Y, OUT_W - FL_Y):
        x0 = xe - FL_OUT if sgn < 0 else xe - 1
        tab = rbox(FL_OUT + 1, FL_W, FL_T, 0, x0, yc - FL_W/2, 0)
        edges = [e for e in tab.Edges if abs(e.Vertexes[0].Point.z - e.Vertexes[1].Point.z) > 1e-6
                 and abs(e.Vertexes[0].Point.x - (xe + sgn*FL_OUT)) < 1e-6]
        tab = tab.makeFillet(5.0, edges)
        for ry in (yc - FL_W/2, yc + FL_W/2 - FL_RIB):   # gussets at tab edges
            tri = Part.makePolygon([V(xe, ry, FL_T), V(xe + sgn*(FL_OUT - 3), ry, FL_T),
                                    V(xe, ry, FL_T + FL_RIB_H), V(xe, ry, FL_T)])
            rib = Part.Face(tri).extrude(V(0, FL_RIB, 0))
            tab = tab.fuse(rib)
        hx = xe + sgn*(FL_OUT/2 + 0.5)
        hole = Part.makeBox(FL_HOLE, FL_SLOT, FL_T + 2, V(hx - FL_HOLE/2, yc - FL_SLOT/2, -1))
        for dy in (-FL_SLOT/2, FL_SLOT/2):
            hole = hole.fuse(Part.makeCylinder(FL_HOLE/2, FL_T + 2, V(hx, yc + dy, -1)))
        body = body.fuse(tab).cut(hole)

body = body.removeSplitter()

# ---------------- Lid ----------------
LID_T, LIP_H, CLR = 2.5, 3.0, 0.3
lid = rbox(OUT_L, OUT_W, LID_T, R)
lip = rbox(IN_L - 2*CLR, IN_W - 2*CLR, LIP_H, max(R - W, 0.5), W + CLR, W + CLR, -LIP_H)
lip = lip.cut(rbox(IN_L - 2*CLR - 4, IN_W - 2*CLR - 4, LIP_H + 1, 0.5,
                   W + CLR + 2, W + CLR + 2, -LIP_H - 0.5))
for px, py in posts:
    lip = lip.cut(Part.makeBox(P + 2*CLR + 0.5, P + 2*CLR + 0.5, LIP_H + 1,
                               V(px - CLR - 0.25, py - CLR - 0.25, -LIP_H - 0.5)))
lid = lid.fuse(lip)
for cx, cy in post_c:
    lid = lid.cut(Part.makeCylinder(1.7, LID_T + 2, V(cx, cy, -1)))
    lid = lid.cut(Part.makeCone(1.7, 3.2, 1.6, V(cx, cy, LID_T - 1.5)))
for i in range(11):     # exhaust slots over the stack
    lid = lid.cut(Part.makeBox(3.5, 50, LID_T + 2,
                               V(stack_x0 + 15 + i*8, stack_y0 + STACK_W/2 - 25, -1)))
lid = lid.removeSplitter()

# ---------------- Document objects ----------------
b = doc.addObject("Part::Feature", "CaseBody"); b.Shape = body
l = doc.addObject("Part::Feature", "CaseLid"); l.Shape = lid
l.Placement.Base = V(0, 0, BODY_H)
env = doc.addObject("Part::Box", "Stack_Envelope")
env.Length, env.Width, env.Height = STACK_L, STACK_W, STACK_H
env.Placement.Base = V(stack_x0, stack_y0, FLOOR)
for xt, zr in RESERVED_0183:  # ghost markers for future NMEA 0183 connectors
    m = doc.addObject("Part::Cylinder", "Reserved_0183")
    m.Radius, m.Height = 6, W + 4
    m.Placement = App.Placement(V(OUT_L - xt, OUT_W + 1.5, zr), App.Rotation(V(1, 0, 0), 90))
doc.recompute()

if App.GuiUp:
    b.ViewObject.ShapeColor = (0.25, 0.25, 0.28)
    l.ViewObject.Transparency = 60
    env.ViewObject.ShapeColor = (0.2, 0.6, 0.2); env.ViewObject.Transparency = 75
    for o in doc.Objects:
        if o.Name.startswith("Reserved_0183"):
            o.ViewObject.ShapeColor = (0.9, 0.6, 0.1); o.ViewObject.Transparency = 50

if EXPORT:
    lp = lid.copy(); lp.rotate(V(0, 0, 0), V(1, 0, 0), 180)
    # Test strip: left-wall connector panel only, laid flat (outer face down)
    ts = body.common(Part.makeBox(IN_L, W, BODY_H - FLOOR - 4, V(W, OUT_W - W, FLOOR)))
    ts.rotate(V(0, 0, 0), V(1, 0, 0), 90)
    ts.translate(V(0, 0, -ts.BoundBox.ZMin))
    for name, s in (("case_body", body), ("case_lid", lp), ("test_strip_left_wall", ts)):
        Mesh.Mesh(s.tessellate(0.05)).write(OUT_DIR + name + ".stl")
        s.exportStep(OUT_DIR + name + ".step")
    doc.saveAs(OUT_DIR + "signalk_case.FCStd")

print("Outer %.1f x %.1f x %.1f (+lid %.1f); valid body=%s lid=%s"
      % (OUT_L, OUT_W, BODY_H, LID_T, body.isValid(), lid.isValid()))
