"""Frame X drone mini untuk motor coreless 8520 + XIAO ESP32-S3 di perfboard. Satuan mm.
Dicetak rata di bed, tanpa support. +Y = depan."""
import math
import manifold3d as m
import trimesh

SEG = 96
WB = 90.0            # jarak diagonal antar motor (props 55 mm -> celah ~8.6 mm)
T = 2.0              # tebal pelat & lengan
ARM_W = 6.0
RIB_W, RIB_H = 1.6, 3.0           # rusuk penguat di atas lengan
MOTOR_ID = 8.6       # 8520 = 8.5 mm; +0.1 karena lubang cetakan biasanya menyusut
TUBE_WALL, TUBE_H, SLIT = 1.4, 9.0, 0.8
BODY_W, BODY_L, BODY_R = 38.0, 48.0, 4.0
HOLE_DX, HOLE_DY, HOLE_D = 30.48, 40.64, 2.2   # 12 x 16 pitch perfboard, baut/standoff M2
STRAP_W, STRAP_L, STRAP_X = 2.0, 11.0, 12.5    # slot strap velcro 10 mm
CUT_W, CUT_L = 16.0, 24.0                      # lubang peringan tengah

def rrect(w, l, r, h):
    return m.CrossSection.square([w - 2 * r, l - 2 * r], center=True).offset(r, m.JoinType.Round, circular_segments=SEG).extrude(h)

def box(w, l, h, x=0, y=0, z=0, rot=0):
    return m.Manifold.cube([w, l, h], center=True).rotate([0, 0, rot]).translate([x, y, z + h / 2])

R = WB / 2
motors = [(R * math.cos(math.radians(a)), R * math.sin(math.radians(a)), a) for a in (45, 135, 225, 315)]
tube_or = MOTOR_ID / 2 + TUBE_WALL

frame = rrect(BODY_W, BODY_L, BODY_R, T)
for x, y, a in motors:
    frame += box(R, ARM_W, T, x / 2, y / 2, 0, a)
    # rusuk mulai dari tepi badan sampai tabung motor
    rib_start, rib_end = 18.0, R - tube_or + 0.5
    mid = (rib_start + rib_end) / 2
    frame += box(rib_end - rib_start, RIB_W, T + RIB_H, mid * math.cos(math.radians(a)), mid * math.sin(math.radians(a)), 0, a)
    frame += m.Manifold.cylinder(TUBE_H, tube_or, circular_segments=SEG).translate([x, y, 0])

for x, y, a in motors:
    frame -= m.Manifold.cylinder(TUBE_H + 2, MOTOR_ID / 2, circular_segments=SEG).translate([x, y, -1])
    # celah jepit di sisi luar tabung
    ox, oy = math.cos(math.radians(a)), math.sin(math.radians(a))
    frame -= box(tube_or + 1, SLIT, TUBE_H + 2, x + ox * (tube_or / 2 + 0.5), y + oy * (tube_or / 2 + 0.5), -1, a)

for sx in (-1, 1):
    for sy in (-1, 1):
        frame -= m.Manifold.cylinder(T + 2, HOLE_D / 2, circular_segments=48).translate([sx * HOLE_DX / 2, sy * HOLE_DY / 2, -1])
    frame -= box(STRAP_W, STRAP_L, T + 2, sx * STRAP_X, 0, -1)
frame -= rrect(CUT_W, CUT_L, 3.0, T + 2).translate([0, 0, -1])
# penanda DEPAN: takik segitiga di tepi depan
notch = m.CrossSection([[(-3, BODY_L / 2 + 0.1), (0, BODY_L / 2 - 4), (3, BODY_L / 2 + 0.1)]]).extrude(T + 2).translate([0, 0, -1])
frame -= notch

mesh = frame.to_mesh()
tm = trimesh.Trimesh(vertices=mesh.vert_properties[:, :3], faces=mesh.tri_verts)
assert frame.status() == m.Error.NoError and tm.is_watertight
assert frame.genus() >= 0 and len(frame.decompose()) == 1, "frame harus satu bagian utuh"
vol_cm3 = frame.volume() / 1000
print(f"bounds {tm.bounds.round(2).tolist()}  volume {vol_cm3:.2f} cm3  massa PLA ~{vol_cm3 * 1.24:.1f} g (infill 100%)")
tm.export("/mnt/user-data/outputs/drone-mini-frame-8520.stl")
tm.export("/home/claude/frame_preview.stl")
