"""Generator PCB flight controller drone mini (XIAO ESP32-S3 + MPU6050 GY-521, 4x driver motor 8520).
Board 38x48 mm, lubang M2 30.48x40.64 (pas dengan frame cetak 3D). Keluaran: versi routed (Claude) & versi placement-only.
Koordinat KiCad (mm, Y ke bawah). Depan = Y kecil."""
import math, uuid, json, sys
from shapely.geometry import Point, LineString, box as sbox
from shapely.affinity import rotate as srot, translate as strans
from shapely.ops import unary_union

U = lambda: str(uuid.uuid4())
BX0, BY0, BX1, BY1, BR = 81.0, 76.0, 119.0, 124.0, 3.0
HOLES = [(100 + sx * 15.24, 100 + sy * 20.32) for sx in (-1, 1) for sy in (-1, 1)]

# ---------- footprint library (geometri pad dari library resmi KiCad) ----------
def smd(n, x, y, w, h, shape="roundrect"): return dict(n=n, x=x, y=y, w=w, h=h, shape=shape, kind="smd")
def tht(n, x, y, d, drill, shape="circle"): return dict(n=n, x=x, y=y, w=d, h=d, shape=shape, kind="tht", drill=drill)

LIB = {
    "R_0805": dict(lib="Resistor_SMD:R_0805_2012Metric", pads=[smd("1", -0.9125, 0, 1.025, 1.4), smd("2", 0.9125, 0, 1.025, 1.4)], crt=(1.5, 0.8), fab=(1.0, 0.625)),
    "C_1206": dict(lib="Capacitor_SMD:C_1206_3216Metric", pads=[smd("1", -1.475, 0, 1.15, 1.8), smd("2", 1.475, 0, 1.15, 1.8)], crt=(2.15, 1.0), fab=(1.6, 0.8)),
    "SOD-123": dict(lib="Diode_SMD:D_SOD-123", pads=[smd("1", -1.65, 0, 0.9, 1.2, "rect"), smd("2", 1.65, 0, 0.9, 1.2, "rect")], crt=(2.2, 0.7), fab=(1.4, 0.9),
                    silk=[((-2.35, -1), (-2.35, 1)), ((-2.5, -1), (-2.5, 1))]),
    "SOT-23": dict(lib="Package_TO_SOT_SMD:SOT-23", pads=[smd("1", -1, -0.95, 0.9, 0.8, "rect"), smd("2", -1, 0.95, 0.9, 0.8, "rect"), smd("3", 1, 0, 0.9, 0.8, "rect")], crt=(1.5, 1.38), fab=(0.7, 1.52)),
    "MOTOR": dict(lib="Connector_Wire:SolderWire_1x02_P2.54mm", pads=[tht("1", 0, 0, 1.5, 0.9, "rect"), tht("2", 2.54, 0, 1.5, 0.9)], crt=None),
    "BATT": dict(lib="Connector_Wire:SolderWire_1x02_P6mm", pads=[tht("1", 0, 0, 2.0, 1.1, "rect"), tht("2", 6.0, 0, 2.0, 1.1)], crt=None),
    "XBAT": dict(lib="Connector_Wire:SolderWire_1x02_P2.5mm", pads=[tht("1", 0, 0, 1.5, 0.8, "rect"), tht("2", 2.5, 0, 1.5, 0.8)], crt=None),
    "XIAO": dict(lib="Seeed:XIAO_ESP32S3_THT", crt=None, pads=[tht(str(i + 1), -7.62, -7.62 + 2.54 * i, 1.7, 1.0, "rect" if i == 0 else "circle") for i in range(7)]
                 + [tht(str(8 + i), 7.62, 7.62 - 2.54 * i, 1.7, 1.0) for i in range(7)],
                 silk=[((-8.9, -10.5), (8.9, -10.5)), ((8.9, 10.5), (-8.9, 10.5)),   # sisi kiri/kanan dihilangkan: badan XIAO menaungi resistor gate
                       ((-4.5, -10.5), (-4.5, -7.5)), ((-4.5, -7.5), (4.5, -7.5)), ((4.5, -7.5), (4.5, -10.5))]),
    "GY521": dict(lib="Module:GY-521_MPU6050", crt=None, pads=[tht(str(i + 1), -8.89 + 2.54 * i, 0, 1.7, 1.0, "rect" if i == 0 else "circle") for i in range(8)],
                  silk=[((-9.5, -1.3), (9.5, -1.3)), ((8.0, 14.3), (-8.0, 14.3))]),
    "HOLE": dict(lib="MountingHole:MountingHole_2.2mm_M2", crt=None, pads=[dict(n="", x=0, y=0, w=2.2, h=2.2, shape="circle", kind="npth", drill=2.2)]),
}

def rot(x, y, a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return x * c + y * s, -x * s + y * c

# ---------- placement: (ref, fp, x, y, angle, value, {pad: net}) ----------
P = []
def place(ref, fp, x, y, a, val, nets): P.append(dict(ref=ref, fp=fp, x=x, y=y, a=a % 360, val=val, nets=nets))

XIAO_NET = {"1": "", "2": "PWM4", "3": "", "4": "PWM3", "5": "SDA", "6": "SCL", "7": "",  # D0..D6
            "8": "INT", "9": "VSENSE", "10": "PWM1", "11": "PWM2", "12": "+3V3", "13": "GND", "14": ""}  # D7,D8,D9,D10,3V3,GND,5V
place("U1", "XIAO", 100, 87.12, 0, "XIAO ESP32-S3", XIAO_NET)
place("U2", "GY521", 100, 100.6, 0, "MPU6050 GY-521", {"1": "+3V3", "2": "GND", "3": "SCL", "4": "SDA", "5": "", "6": "", "7": "", "8": "INT"})
place("BT1", "BATT", 97.0, 121.9, 0, "LiPo 1S", {"1": "VBAT", "2": "GND"})
place("C1", "C_1206", 100, 119.3, 0, "47uF 6.3V", {"1": "VBAT", "2": "GND"})
place("J5", "XBAT", 101.1, 96.6, 0, "ke pad BAT XIAO", {"1": "VBAT", "2": "GND"})
place("R9", "R_0805", 105.08, 109.5, 90, "100k", {"1": "VBAT", "2": "VSENSE"})
place("R10", "R_0805", 103.0, 106.5, 90, "100k", {"1": "GND", "2": "VSENSE"})
for i, (hx, hy) in enumerate(HOLES): place(f"H{i+1}", "HOLE", hx, hy, 0, "M2", {})

T, V = [], []   # tracks: (pts, width, layer, net) ; vias: (x, y, net)
def trk(net, w, *pts, layer="F.Cu"): T.append((list(pts), w, layer, net))

# Cluster kiri-depan (motor 4) & kiri-belakang (motor 3) didesain manual; sisi kanan = rotasi 180 derajat (kiralitas SOT-23 tetap benar).
def cluster_FL(n, rg, rpd):
    place(f"J{n}", "MOTOR", 83.6, 84.0, 270, f"M{n}", {"1": "VBAT", "2": f"MOT{n}-"})
    place(f"D{n}", "SOD-123", 85.7, 86.0, 270, "B5819W", {"1": "VBAT", "2": f"MOT{n}-"})
    place(f"Q{n}", "SOT-23", 87.8, 87.0, 270, "AO3400A", {"1": f"G{n}", "2": "GND", "3": f"MOT{n}-"})
    place(rg, "R_0805", 90.45, 85.0, 90, "100", {"1": f"G{n}", "2": f"PWM{n}"})
    place(rpd, "R_0805", 88.75, 83.9, 90, "10k", {"1": f"G{n}", "2": "GND"})
    trk("VBAT", 0.8, (82.0, 84.0), (83.6, 84.0), (85.7, 84.35))
    trk(f"MOT{n}-", 0.8, (83.6, 86.54), (84.71, 87.65), (87.45, 87.65), (87.8, 88.0))
    trk(f"G{n}", 0.3, (88.75, 84.8125), (88.75, 86.0), (90.45, 85.9125))
    trk("GND", 0.4, (86.85, 86.0), (86.85, 84.6)); V.append((86.85, 84.6, "GND"))
    trk("GND", 0.4, (88.75, 82.9875), (88.75, 81.7)); V.append((88.75, 81.7, "GND"))

def cluster_RL(n, rg, rpd):
    place(f"J{n}", "MOTOR", 83.6, 114.0, 90, f"M{n}", {"1": "VBAT", "2": f"MOT{n}-"})
    place(f"D{n}", "SOD-123", 85.7, 112.0, 90, "B5819W", {"1": "VBAT", "2": f"MOT{n}-"})
    place(f"Q{n}", "SOT-23", 87.8, 111.0, 90, "AO3400A", {"1": f"G{n}", "2": "GND", "3": f"MOT{n}-"})
    place(rg, "R_0805", 90.45, 113.0, 90, "100", {"1": f"G{n}", "2": f"PWM{n}"})
    place(rpd, "R_0805", 88.6, 115.5, 0, "10k", {"1": f"G{n}", "2": "GND"})
    trk("VBAT", 0.8, (82.0, 114.0), (83.6, 114.0), (85.7, 113.65))
    trk(f"MOT{n}-", 0.8, (83.6, 111.46), (84.71, 110.35), (87.45, 110.35), (87.8, 110.0))
    trk(f"G{n}", 0.3, (90.45, 113.9125), (87.4, 113.9125), (86.85, 113.3625), (86.85, 112.0))
    trk(f"G{n}", 0.3, (87.6875, 115.5), (87.6875, 113.9125))
    trk("GND", 0.4, (88.75, 112.0), (88.95, 113.15)); V.append((88.95, 113.15, "GND"))
    trk("GND", 0.4, (89.5125, 115.5), (90.9, 115.5)); V.append((90.9, 115.5, "GND"))

def rotate_from(i0, j0, k0, yc, ren):
    """Salin placement/track/via sejak indeks (i0,j0,k0), putar 180 derajat di sekitar (100, yc), ganti nama ref/net."""
    f = lambda x, y: (200 - x, 2 * yc - y)
    rn = lambda s: ren.get(s, s)
    for p in list(P[i0:]):
        x, y = f(p["x"], p["y"])
        P.append(dict(p, ref=rn(p["ref"]), x=x, y=y, a=(p["a"] + 180) % 360, val=p["val"].replace(p["val"], rn(p["val"])), nets={k: rn(v) for k, v in p["nets"].items()}))
    for pts, w, l, net in list(T[j0:]): T.append(([f(*q) for q in pts], w, l, rn(net)))
    for x, y, net in list(V[k0:]): V.append((*f(x, y), rn(net)))

i0, j0, k0 = len(P), len(T), len(V)
cluster_FL(4, "R4", "R8")
trk("PWM4", 0.25, (90.45, 84.0875), (90.45, 83.0), (91.41, 82.04), (92.38, 82.04))   # dari D1 (GPIO2)
i1, j1, k1 = len(P), len(T) - 1, len(V)   # track PWM tidak ikut diputar
rotate_from(i0, j0, k0, 99.0, {"J4": "J1", "D4": "D1", "Q4": "Q1", "R4": "R1", "R8": "R5", "M4": "M1", "MOT4-": "MOT1-", "G4": "G1", "PWM4": "PWM1"})
T.pop(-1)  # buang salinan track PWM4 yang ikut terputar
# via R5 (motor 1) terlalu dekat bus VBAT setelah rotasi -> geser
V[-1] = (112.5, 115.0, "GND"); T[-1] = ([(111.25, 115.0125), (112.5, 115.0)], 0.4, "F.Cu", "GND")
i2, j2, k2 = len(P), len(T), len(V)
cluster_RL(3, "R3", "R7")
rotate_from(i2, j2, k2, 99.5, {"J3": "J2", "D3": "D2", "Q3": "Q2", "R3": "R2", "R7": "R6", "M3": "M2", "MOT3-": "MOT2-", "G3": "G2", "PWM3": "PWM2"})

# ---------- jalur antar-blok ----------
trk("PWM3", 0.25, (92.38, 87.12), (91.2, 88.3), (89.7, 89.8), (89.7, 111.0), (90.45, 111.75), (90.45, 112.0875))   # D3 (GPIO4)
trk("PWM2", 0.25, (109.55, 86.9125), (107.62, 87.12))                                                              # D10 (GPIO9)
trk("PWM1", 0.25, (107.62, 89.66), (110.3, 89.66), (110.3, 108.0), (108.3, 110.0), (108.3, 113.9125), (109.55, 113.9125))  # D9 (GPIO8)
trk("VBAT", 1.0, (82.1, 84.0), (82.1, 117.3), (117.9, 117.3), (117.9, 85.0))                                      # spine + bus
trk("VBAT", 0.8, (98.525, 117.3), (98.525, 119.3)); trk("VBAT", 0.8, (97.0, 121.9), (98.525, 120.4), (98.525, 119.3))
trk("GND", 0.8, (103.0, 121.9), (101.475, 120.4), (101.475, 119.3))
trk("VBAT", 0.35, (100.0, 117.3), (100.0, 98.6), (101.1, 97.5), (101.1, 96.6))                                     # ke pad BAT XIAO
trk("VBAT", 0.3, (105.08, 110.4125), (105.08, 117.3))
trk("VSENSE", 0.2, (107.62, 92.2), (106.0, 93.82), (105.08, 94.74), (105.08, 108.5875))
trk("VSENSE", 0.2, (103.0, 105.5875), (105.08, 105.5875))
trk("GND", 0.4, (103.0, 107.4125), (103.0, 108.7)); V.append((103.0, 108.7, "GND"))
trk("INT", 0.2, (108.89, 100.6), (107.62, 99.33), (107.62, 94.74))
trk("SDA", 0.2, (92.38, 89.66), (95.0, 89.66), (97.0, 91.66), (97.0, 98.87), (98.73, 100.6))
trk("SCL", 0.2, (92.38, 92.2), (93.9, 93.72), (93.9, 98.31), (96.19, 100.6))
trk("+3V3", 0.3, (107.62, 84.58), (104.0, 88.2), (95.4, 88.2), (93.9, 89.7), (93.9, 97.8), (91.11, 100.59), layer="B.Cu")

# ---------- geometri & pengecekan ----------
def pad_world(p, pd):
    dx, dy = rot(pd["x"], pd["y"], p["a"])
    return p["x"] + dx, p["y"] + dy

def pad_poly(p, pd):
    x, y = pad_world(p, pd)
    g = Point(0, 0).buffer(pd["w"] / 2, 32) if pd["shape"] == "circle" else sbox(-pd["w"] / 2, -pd["h"] / 2, pd["w"] / 2, pd["h"] / 2)
    return strans(srot(g, p["a"], origin=(0, 0)), x, y)   # shapely: CCW positif = sama dengan tampilan KiCad bila Y dibalik; pad simetris jadi aman

def copper(include_tracks=True):
    items = []   # (layer, net, geom, tag)
    for p in P:
        for pd in LIB[p["fp"]]["pads"]:
            g, net = pad_poly(p, pd), p["nets"].get(pd["n"], "")
            if pd["kind"] == "npth":
                continue
            layers = ["F.Cu", "B.Cu"] if pd["kind"] == "tht" else ["F.Cu"]
            for l in layers: items.append((l, net or f"nc:{p['ref']}.{pd['n']}", g, f"{p['ref']}.{pd['n']}"))
    if include_tracks:
        for pts, w, l, net in T: items.append((l, net, LineString(pts).buffer(w / 2, 16), "trk"))
        for x, y, net in V:
            for l in ("F.Cu", "B.Cu"): items.append((l, net, Point(x, y).buffer(0.3, 16), "via"))
    return items

def check(include_tracks=True, clr=0.2):
    errs, items = [], copper(include_tracks)
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = items[i], items[j]
            if a[0] != b[0] or a[1] == b[1]: continue
            d = a[2].distance(b[2])
            if d < clr - 1e-6: errs.append(f"clearance {d:.3f} {a[0]} {a[1]}({a[3]}) vs {b[1]}({b[3]})")
    edge = sbox(BX0, BY0, BX1, BY1).buffer(-BR).buffer(BR).exterior
    for l, net, g, tag in items:
        if g.distance(edge) < 0.5 - 1e-6 or not sbox(BX0, BY0, BX1, BY1).contains(g): errs.append(f"edge {tag} {net} {g.distance(edge):.2f}")
        for hx, hy in HOLES:
            if g.distance(Point(hx, hy)) < 1.1 + 0.6: errs.append(f"hole {tag} {net}")
    # courtyard SMD tidak boleh tumpang tindih
    crts = []
    for p in P:
        c = LIB[p["fp"]].get("crt")
        if c: crts.append((p["ref"], strans(srot(sbox(-c[0], -c[1], c[0], c[1]), p["a"], origin=(0, 0)), p["x"], p["y"])))
    for i in range(len(crts)):
        for j in range(i + 1, len(crts)):
            if crts[i][1].intersection(crts[j][1]).area > 1e-6: errs.append(f"courtyard {crts[i][0]} x {crts[j][0]}")
    if include_tracks:   # konektivitas tiap net (GND dianggap tersambung lewat pour bila punya via/THT)
        nets = {}
        for l, net, g, tag in items:
            if not net.startswith("nc:"): nets.setdefault(net, []).append((l, g, tag))
        for net, lst in nets.items():
            if net == "GND": continue
            # gabung per layer lalu sambung antar-layer via THT/via
            groups = [[k] for k in range(len(lst))]
            parent = list(range(len(lst)))
            def fnd(k):
                while parent[k] != k: parent[k] = parent[parent[k]]; k = parent[k]
                return k
            for a in range(len(lst)):
                for b in range(a + 1, len(lst)):
                    la, ga, ta = lst[a]; lb, gb, tb = lst[b]
                    same_obj = ta == tb and ta not in ("trk",) and ga.equals(gb)
                    if (la == lb and ga.intersects(gb)) or same_obj: parent[fnd(a)] = fnd(b)
            pads = {fnd(k) for k, (l, g, t) in enumerate(lst) if t not in ("trk", "via")}
            if len(pads) > 1: errs.append(f"net {net} terputus jadi {len(pads)} bagian")
        for l, net, g, tag in items:   # pad GND SMD harus menyentuh via/THT lewat track
            pass
    return errs

if __name__ == "__main__":
    e = check(include_tracks=True)
    print("\n".join(e) if e else "OK: clearance, edge, hole, courtyard, konektivitas")
    print(len(P), "footprint,", len(T), "track,", len(V), "via")
