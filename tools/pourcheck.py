"""Simulasi pour GND (clearance 0.3, lebar min 0.25) untuk memastikan semua item GND tersambung setelah zona di-fill."""
from shapely.geometry import box, Point
from shapely.ops import unary_union
import gen
board = box(gen.BX0, gen.BY0, gen.BX1, gen.BY1).buffer(-gen.BR).buffer(gen.BR).buffer(-0.5)
holes = unary_union([Point(x, y).buffer(1.1 + 0.25) for x, y in gen.HOLES])
items = gen.copper(True)
pour = {}
for L in ("F.Cu", "B.Cu"):
    other = unary_union([g.buffer(0.3) for l, n, g, t in items if l == L and n != "GND"])
    pz = board.difference(other).difference(holes).buffer(-0.125).buffer(0.125)
    pour[L] = list(pz.geoms) if hasattr(pz, "geoms") else [pz]
# graph: node = (layer, idx) pour pieces + GND items
nodes = [(L, g, f"pour{i}") for L in pour for i, g in enumerate(pour[L])] + [(l, g, t) for l, n, g, t in items if n == "GND"]
par = list(range(len(nodes)))
def fd(k):
    while par[k] != k: par[k] = par[par[k]]; k = par[k]
    return k
for a in range(len(nodes)):
    for b in range(a + 1, len(nodes)):
        la, ga, ta = nodes[a]; lb, gb, tb = nodes[b]
        if (la == lb and ga.intersects(gb)) or (ta == tb and ta not in ("trk",) and not ta.startswith("pour") and ga.equals(gb)):
            par[fd(a)] = fd(b)
gnd = [k for k, (l, g, t) in enumerate(nodes) if not t.startswith("pour") and t not in ("trk",)]
roots = {fd(k) for k in gnd}
print("GND groups:", len(roots), "| pour pieces F/B:", len(pour["F.Cu"]), len(pour["B.Cu"]))
if len(roots) > 1:
    for r in roots: print([nodes[k][2] for k in gnd if fd(k) == r])
