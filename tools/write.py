"""Tulis proyek KiCad (format KiCad 7, dibuka & di-upgrade otomatis oleh KiCad 10)."""
import json, os, sys
import gen
from gen import P, T, V, LIB, U

def q(s): return '"' + str(s).replace('"', '\\"') + '"'
def f(v): return f"{v:.4f}".rstrip("0").rstrip(".")

NETS = ["", "GND"] + sorted({n for p in P for n in p["nets"].values() if n and n != "GND"})
NID = {n: i for i, n in enumerate(NETS)}
def netref(n): return f"(net {NID[n]} {q(n)})" if n else ""
STROKE = lambda w, t="solid": f"(stroke (width {w}) (type {t}))"
FONT = lambda s, th=0.12: f"(effects (font (size {s} {s}) (thickness {th})))"
FONT_M = lambda s, th=0.12: f"(effects (font (size {s} {s}) (thickness {th})) (justify mirror))"

SILK = [  # (teks, x, y, ukuran, layer)
    ("M4 CW", 85.0, 89.4, 0.8, "F.SilkS"), ("M3 CCW", 85.2, 108.6, 0.8, "F.SilkS"),
    ("M2 CCW", 114.8, 90.4, 0.8, "F.SilkS"), ("M1 CW", 115.0, 108.6, 0.8, "F.SilkS"),
    ("+", 94.8, 121.9, 1.0, "F.SilkS"), ("-", 105.2, 121.9, 1.0, "F.SilkS"), ("BATT", 100.0, 122.9, 0.8, "F.SilkS"),
    ("+", 101.1, 95.0, 0.8, "F.SilkS"), ("-", 103.6, 95.0, 0.8, "F.SilkS"), ("USB", 100.0, 78.6, 0.8, "F.SilkS"),
] + [(t, 91.11 + 2.54 * i, 98.75, 0.8, "F.SilkS") for i, t in enumerate("VCC GND SCL SDA XDA XCL AD0 INT".split())] + [
    ("DRONE MINI FC v2", 100.0, 104.0, 1.0, "B.SilkS"), ("Reyhan Saputra", 100.0, 105.8, 0.8, "B.SilkS"),
    ("Teknik Elektro UNDIP 2026", 100.0, 107.5, 0.8, "B.SilkS"), ("^ DEPAN ^", 100.0, 80.5, 0.9, "B.SilkS")]

def footprint(p):
    L = LIB[p["fp"]]; a = p["a"]
    smdpart = any(pd["kind"] == "smd" for pd in L["pads"])
    out = [f'  (footprint {q(L["lib"])} (layer "F.Cu") (tstamp {U()}) (at {f(p["x"])} {f(p["y"])} {f(a)})',
           f'    (attr {"smd" if smdpart else ("exclude_from_pos_files exclude_from_bom" if p["fp"] == "HOLE" else "through_hole")})',
           f'    (fp_text reference {q(p["ref"])} (at 0 0 {f(a)}) (layer "F.Fab") (tstamp {U()}) {FONT(0.5, 0.08)})',
           f'    (fp_text value {q(p["val"])} (at 0 1.6 {f(a)}) (layer "F.Fab") hide (tstamp {U()}) {FONT(0.5, 0.08)})']
    for (x0, y0), (x1, y1) in L.get("silk", []):
        out.append(f'    (fp_line (start {f(x0)} {f(y0)}) (end {f(x1)} {f(y1)}) {STROKE(0.12)} (layer "F.SilkS") (tstamp {U()}))')
    if L.get("crt"):
        cx, cy = L["crt"]
        out.append(f'    (fp_rect (start {f(-cx)} {f(-cy)}) (end {f(cx)} {f(cy)}) {STROKE(0.05)} (fill none) (layer "F.CrtYd") (tstamp {U()}))')
    if L.get("fab"):
        fx, fy = L["fab"]
        out.append(f'    (fp_rect (start {f(-fx)} {f(-fy)}) (end {f(fx)} {f(fy)}) {STROKE(0.1)} (fill none) (layer "F.Fab") (tstamp {U()}))')
    for pd in L["pads"]:
        at = f'(at {f(pd["x"])} {f(pd["y"])} {f(a)})'
        if pd["kind"] == "npth":
            out.append(f'    (pad "" np_thru_hole circle {at} (size {f(pd["w"])} {f(pd["h"])}) (drill {f(pd["drill"])}) (layers "*.Cu" "*.Mask") (tstamp {U()}))')
        elif pd["kind"] == "tht":
            out.append(f'    (pad {q(pd["n"])} thru_hole {pd["shape"]} {at} (size {f(pd["w"])} {f(pd["h"])}) (drill {f(pd["drill"])}) (layers "*.Cu" "*.Mask") {netref(p["nets"].get(pd["n"], ""))} (tstamp {U()}))')
        else:
            rr = " (roundrect_rratio 0.25)" if pd["shape"] == "roundrect" else ""
            out.append(f'    (pad {q(pd["n"])} smd {pd["shape"]} {at} (size {f(pd["w"])} {f(pd["h"])}) (layers "F.Cu" "F.Paste" "F.Mask"){rr} {netref(p["nets"].get(pd["n"], ""))} (tstamp {U()}))')
    out.append("  )")
    return "\n".join(out)

def outline():
    x0, y0, x1, y1, r = gen.BX0, gen.BY0, gen.BX1, gen.BY1, gen.BR
    k = r * (1 - 2 ** -0.5)
    E = lambda s: f'{s} {STROKE(0.1, "default")} (layer "Edge.Cuts") (tstamp {U()}))'
    return "\n".join([
        E(f"  (gr_line (start {f(x0+r)} {f(y0)}) (end {f(x1-r)} {f(y0)})"), E(f"  (gr_line (start {f(x1)} {f(y0+r)}) (end {f(x1)} {f(y1-r)})"),
        E(f"  (gr_line (start {f(x1-r)} {f(y1)}) (end {f(x0+r)} {f(y1)})"), E(f"  (gr_line (start {f(x0)} {f(y1-r)}) (end {f(x0)} {f(y0+r)})"),
        E(f"  (gr_arc (start {f(x0)} {f(y0+r)}) (mid {f(x0+k)} {f(y0+k)}) (end {f(x0+r)} {f(y0)})"),
        E(f"  (gr_arc (start {f(x1-r)} {f(y0)}) (mid {f(x1-k)} {f(y0+k)}) (end {f(x1)} {f(y0+r)})"),
        E(f"  (gr_arc (start {f(x1)} {f(y1-r)}) (mid {f(x1-k)} {f(y1-k)}) (end {f(x1-r)} {f(y1)})"),
        E(f"  (gr_arc (start {f(x0+r)} {f(y1)}) (mid {f(x0+k)} {f(y1-k)}) (end {f(x0)} {f(y1-r)})")])

def zone(layer):
    return (f'  (zone (net {NID["GND"]}) (net_name "GND") (layer {q(layer)}) (tstamp {U()}) (hatch edge 0.5)\n'
            f'    (connect_pads (clearance 0.3)) (min_thickness 0.25) (filled_areas_thickness no)\n'
            f'    (fill (thermal_gap 0.3) (thermal_bridge_width 0.5))\n'
            f'    (polygon (pts (xy {f(gen.BX0)} {f(gen.BY0)}) (xy {f(gen.BX1)} {f(gen.BY0)}) (xy {f(gen.BX1)} {f(gen.BY1)}) (xy {f(gen.BX0)} {f(gen.BY1)}))))')

LAYERS = """  (layers
    (0 "F.Cu" signal) (31 "B.Cu" signal) (32 "B.Adhes" user "B.Adhesive") (33 "F.Adhes" user "F.Adhesive")
    (34 "B.Paste" user) (35 "F.Paste" user) (36 "B.SilkS" user "B.Silkscreen") (37 "F.SilkS" user "F.Silkscreen")
    (38 "B.Mask" user) (39 "F.Mask" user) (40 "Dwgs.User" user "User.Drawings") (41 "Cmts.User" user "User.Comments")
    (42 "Eco1.User" user "User.Eco1") (43 "Eco2.User" user "User.Eco2") (44 "Edge.Cuts" user) (45 "Margin" user)
    (46 "B.CrtYd" user "B.Courtyard") (47 "F.CrtYd" user "F.Courtyard") (48 "B.Fab" user) (49 "F.Fab" user)
  )"""

def board(routed):
    s = ['(kicad_pcb (version 20221018) (generator pcbnew)', '  (general (thickness 1.6))', '  (paper "A4")',
         '  (title_block (title "Drone Mini FC v2") (company "Reyhan Saputra - Teknik Elektro UNDIP"))', LAYERS,
         '  (setup (pad_to_mask_clearance 0))']
    s += [f"  (net {i} {q(n)})" for i, n in enumerate(NETS)]
    s += [footprint(p) for p in P]
    s.append(outline())
    for t, x, y, sz, layer in SILK:
        s.append(f'  (gr_text {q(t)} (at {f(x)} {f(y)}) (layer {q(layer)}) (tstamp {U()}) {(FONT_M if layer.startswith("B.") else FONT)(sz, 0.12 if sz < 0.9 else 0.15)})')
    if routed:
        for pts, w, layer, net in T:
            for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
                s.append(f'  (segment (start {f(xa)} {f(ya)}) (end {f(xb)} {f(yb)}) (width {f(w)}) (layer {q(layer)}) (net {NID[net]}) (tstamp {U()}))')
        for x, y, net in V:
            s.append(f'  (via (at {f(x)} {f(y)}) (size 0.6) (drill 0.3) (layers "F.Cu" "B.Cu") (net {NID[net]}) (tstamp {U()}))')
    s += [zone("F.Cu"), zone("B.Cu"), ")"]
    return "\n".join(s) + "\n"

NETCLASS = lambda name, w: {"name": name, "clearance": 0.2, "track_width": w, "via_diameter": 0.6, "via_drill": 0.3,
    "microvia_diameter": 0.3, "microvia_drill": 0.1, "diff_pair_width": 0.2, "diff_pair_gap": 0.25, "diff_pair_via_gap": 0.25,
    "wire_width": 6, "bus_width": 12, "line_style": 0, "pcb_color": "rgba(0, 0, 0, 0.000)", "schematic_color": "rgba(0, 0, 0, 0.000)"}

def project(name):
    return {"meta": {"filename": f"{name}.kicad_pro", "version": 1},
            "board": {"design_settings": {"rule_severities": {"lib_footprint_issues": "ignore", "lib_footprint_mismatch": "ignore"}}},
            "net_settings": {"classes": [NETCLASS("Default", 0.25), NETCLASS("Power", 0.8)], "meta": {"version": 3},
                             "net_colors": None, "netclass_assignments": None,
                             "netclass_patterns": [{"netclass": "Power", "pattern": p} for p in ("VBAT", "MOT*", "GND")]}}

if __name__ == "__main__":
    out = sys.argv[1]
    for name, routed in (("drone-fc-v2-claude", True), ("drone-fc-v2-kamu", False)):
        d = os.path.join(out, name); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, f"{name}.kicad_pcb"), "w").write(board(routed))
        json.dump(project(name), open(os.path.join(d, f"{name}.kicad_pro"), "w"), indent=2)
        print("ditulis", d)
    # pengecekan sintaks: kurung harus seimbang
    for name in ("drone-fc-v2-claude", "drone-fc-v2-kamu"):
        txt = open(os.path.join(out, name, f"{name}.kicad_pcb")).read()
        depth = 0
        for ch in txt.replace('\\"', ""):
            depth += ch == "("; depth -= ch == ")"; assert depth >= 0
        assert depth == 0, name
    print("nets:", NETS)
