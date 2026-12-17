"""Removable snap-fit blanking plug for the 20.5 mm SD-card hole in the case's left wall.

Run inside FreeCAD:
    exec(open("/home/ron/Repos/signalk-server-case/plug.py").read())

Printed cap-face down (z = 0 is the outside face). The fingers are rooted on a thin
floor at the bottom of the cap, inside an annular relief groove, which makes them
longer and keeps the bending strain low enough for PETG-CF (~2 %). The catch has a
45 deg retaining face so the plug can be pulled out (or pried via the notch).
"""
import FreeCAD as App, Part, Mesh
from FreeCAD import Vector as V

OUT_DIR = "/home/ron/Repos/signalk-server-case/"

HOLE_D   = 20.5     # case hole (printed true in the test strip)
WALL     = 2.5      # case wall thickness
CLR      = 0.15     # radial clearance of finger barrel in the hole
CATCH    = 0.30     # radial catch interference beyond the hole edge
PRELOAD  = 0.05     # catch contacts slightly inside the wall -> pulls cap tight

CAP_D    = 25.0     # cap diameter (covers hole with 2.25 mm overlap)
FLOOR_T  = 1.0      # cap floor; fingers root here
CAP_T    = 5.0      # total cap height (outside face -> wall-contact face)
GROOVE   = 0.7      # relief gap between fingers and the cap rim
FING_ROOT_T = 1.6   # finger thickness at the root (tapers toward the catch)
FING_TIP_T  = 1.2   # finger thickness from the catch to the tip
ROOT_FILLET = 0.8   # 45 deg fillet where the fingers meet the floor (inside)
N_FING   = 6
SLOT_W   = 1.5
LEADIN_L = 2.5      # lead-in ramp length
FLAT_L   = 0.5      # catch land

r_hole = HOLE_D / 2
r_bar  = r_hole - CLR                 # finger outer radius
r_in_root = r_bar - FING_ROOT_T
r_in   = r_bar - FING_TIP_T
r_catch = r_hole + CATCH
r_rim_in = r_bar + GROOVE
z_wall = CAP_T                        # wall-contact face
# retaining cone: r_bar at z_a -> r_catch at z_b (45 deg); hole edge (r_hole) meets it at z_wall+WALL-PRELOAD
z_a = z_wall + WALL - PRELOAD - (r_hole - r_bar)
z_b = z_a + (r_catch - r_bar)
z_c = z_b + FLAT_L
z_tip = z_c + LEADIN_L
r_tip = r_bar - 0.2


def ring(r_out, r_inn, z0, z1):
    return Part.makeCylinder(r_out, z1 - z0, V(0, 0, z0)).cut(
        Part.makeCylinder(r_inn, z1 - z0, V(0, 0, z0)))


def cone_ring(r0, r1, z0, z1, r_inn):
    return Part.makeCone(r0, r1, z1 - z0, V(0, 0, z0)).cut(
        Part.makeCylinder(r_inn, z1 - z0, V(0, 0, z0)))


# Cap: floor + rim that bears on the wall
cap = Part.makeCylinder(CAP_D / 2, FLOOR_T)
cap = cap.fuse(ring(CAP_D / 2, r_rim_in, FLOOR_T, CAP_T))
cap = cap.makeChamfer(0.6, [e for e in cap.Edges
                            if hasattr(e.Curve, "Radius") and abs(e.BoundBox.ZMax) < 1e-6
                            and e.Curve.Radius > CAP_D/2 - 0.01])

# Fingers: tube rooted on the floor + catch cone + land + lead-in
# Outer profile, then a tapered bore (thick root -> thinner at catch) and a root fillet
fing = Part.makeCylinder(r_bar, z_a - FLOOR_T, V(0, 0, FLOOR_T))
fing = fing.fuse(Part.makeCone(r_bar, r_catch, z_b - z_a, V(0, 0, z_a)))
fing = fing.fuse(Part.makeCylinder(r_catch, z_c - z_b, V(0, 0, z_b)))
fing = fing.fuse(Part.makeCone(r_catch, r_tip, z_tip - z_c, V(0, 0, z_c)))
bore = Part.makeCone(r_in_root - ROOT_FILLET, r_in_root, ROOT_FILLET, V(0, 0, FLOOR_T))
bore = bore.fuse(Part.makeCone(r_in_root, r_in, z_a - FLOOR_T - ROOT_FILLET, V(0, 0, FLOOR_T + ROOT_FILLET)))
bore = bore.fuse(Part.makeCylinder(r_in, z_tip - z_a + 1, V(0, 0, z_a)))
fing = fing.cut(bore)
for i in range(N_FING):
    s = Part.makeBox(r_catch + 2, SLOT_W, z_tip, V(0, -SLOT_W / 2, FLOOR_T))
    s.rotate(V(0, 0, 0), V(0, 0, 1), i * 360.0 / N_FING + 30)
    fing = fing.cut(s)

plug = cap.fuse(fing)
# Pry notch on the wall-contact side of the rim
notch = Part.makeBox(4, 3, 1.6, V(CAP_D / 2 - 2.0, -1.5, CAP_T - 1.6))
plug = plug.cut(notch).removeSplitter()

doc = App.ActiveDocument if App.ActiveDocument and App.ActiveDocument.Name == "SD_Plug" \
    else App.newDocument("SD_Plug")
for o in list(doc.Objects):
    doc.removeObject(o.Name)
p = doc.addObject("Part::Feature", "SD_Plug"); p.Shape = plug
doc.recompute()
Mesh.Mesh(plug.tessellate(0.02)).write(OUT_DIR + "plug_sd_hole.stl")
plug.exportStep(OUT_DIR + "plug_sd_hole.step")
doc.saveAs(OUT_DIR + "plug_sd_hole.FCStd")

bending_L = (z_a + (r_hole - r_bar)) - FLOOR_T
strain = 1.5 * FING_ROOT_T * (CATCH + CLR) / bending_L ** 2  # conservative (taper lowers it)
print("valid=%s  height=%.2f  finger flex length=%.2f  peak strain=%.1f%%  catch OD=%.2f"
      % (plug.isValid(), z_tip, bending_L, strain * 100, 2 * r_catch))
