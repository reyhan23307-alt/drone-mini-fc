"""Gambar skematik (schemdraw) + konfigurasi quad-X & tampilan perakitan (matplotlib) untuk dokumen PDF."""
import sys, math
import schemdraw, schemdraw.elements as elm
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle, Circle, FancyBboxPatch
sys.path.insert(0, "/home/claude/pcb")
schemdraw.use("matplotlib")
OUT = "/home/claude/doc/fig"
FS = 11

def power(after):
    with schemdraw.Drawing(show=False) as d:
        d.config(fontsize=FS, unit=2.5)
        elm.Ground()
        if after:
            elm.Battery().up().reverse().label("LiPo 1S\n3,7 V nominal", loc="top")
        else:
            elm.Line().up(0.5)
            elm.Dot(open=True).label("BT1-2 (−)", loc="left")
            gp = elm.Gap().up(2.0)
            elm.Dot(open=True).label("BT1-1 (+)", loc="left")
            elm.Label().at((gp.center[0] - 0.3, gp.center[1])).label("(baterai belum\ndipasang)", loc="left", fontsize=9)
        elm.Line().up(0.5)
        a = elm.Dot()
        elm.Vdd().label("VBAT")
        elm.Line().right(2.4).at(a.center); b = elm.Dot()
        elm.Capacitor(polar=True).down().label("C1\n47 µF", loc="bottom"); elm.Ground()
        elm.Line().right(2.4).at(b.center); c = elm.Dot()
        elm.Line().down(0.5)
        elm.Dot(open=True).label("J5-1 (BAT+)", loc="left")
        g = elm.Gap().down(1.6)
        elm.Dot(open=True).label("J5-2 (BAT−)", loc="left")
        e2 = elm.Line().down(0.5); elm.Ground()
        if after:
            elm.Line().right(2.0).at((c.center[0], c.center[1] - 0.5)).linestyle("--")
            elm.Dot().label("pad BAT+\nXIAO", loc="right")
            elm.Line().right(2.0).at((c.center[0], c.center[1] - 2.1)).linestyle("--")
            elm.Dot().label("pad BAT−\nXIAO", loc="right")
        elm.Line().right(5.0 if after else 2.6).at(c.center); r = elm.Dot()
        elm.Resistor().down().label("R9\n100 kΩ", loc="bottom"); s = elm.Dot()
        elm.Resistor().down().label("R10\n100 kΩ", loc="bottom"); elm.Ground()
        elm.Line().right(1.2).at(s.center)
        elm.Dot(open=True).label("VSENSE\n→ D8 (GPIO7)", loc="right")
        d.save(f"{OUT}/power_{'after' if after else 'before'}.png", dpi=220)

def driver(after):
    with schemdraw.Drawing(show=False) as d:
        d.config(fontsize=FS, unit=2.5)
        elm.Vdd().label("VBAT")
        n1 = elm.Dot()
        if after:
            elm.Motor().down(3).label("Mn\nmotor 8520", loc="top")
        else:
            elm.Line().down(0.4)
            elm.Dot(open=True).label("Jn-1 (+)", loc="left")
            gp = elm.Gap().down(2.2)
            elm.Dot(open=True).label("Jn-2 (−)", loc="left")
            elm.Line().down(0.4)
            elm.Label().at((gp.center[0] - 0.3, gp.center[1])).label("(motor belum\ndipasang)", loc="left", fontsize=9)
        n2 = elm.Dot().label("MOTn−", loc="left")
        elm.Line().right(2.6).at(n1.center)
        elm.Schottky().down(3).reverse().label("Dn\nB5819W", loc="bottom")
        elm.Line().left(2.6)
        elm.Line().down(0.6).at(n2.center)
        q = elm.NFet(anchor="drain").right().label("Qn\nAO3400A", loc="left")
        elm.Ground().at(q.source)
        elm.Line().right(1.2).at(q.gate); g = elm.Dot().label("Gn", loc="top")
        elm.Resistor().right().label("Rn (gate)\n100 Ω", loc="top")
        elm.Dot(open=True).label("PWMn\n(pin XIAO)", loc="right")
        elm.Resistor().down().at(g.center).label("R(n+4)\n10 kΩ", loc="bottom"); elm.Ground()
        d.save(f"{OUT}/driver_{'after' if after else 'before'}.png", dpi=220)

def headers():
    with schemdraw.Drawing(show=False) as d:
        d.config(fontsize=10, unit=2.5)
        L = [("NC", "1"), ("PWM4", "2"), ("NC", "3"), ("PWM3", "4"), ("SDA", "5"), ("SCL", "6"), ("NC", "7")]
        R = [("INT", "8"), ("VSENSE", "9"), ("PWM1", "10"), ("PWM2", "11"), ("+3V3", "12"), ("GND", "13"), ("NC", "14")]
        pins = [elm.IcPin(name=n, pin=p, side="left") for n, p in reversed(L)] + [elm.IcPin(name=n, pin=p, side="right") for n, p in R]
        elm.Ic(pins=pins, edgepadW=1.8, pinspacing=0.9, leadlen=0.6).label("U1 – soket XIAO (2 × 7)", loc="top", ofst=0.3)
        pins2 = [elm.IcPin(name=n, pin=str(i + 1), side="left") for i, n in reversed(list(enumerate(["+3V3", "GND", "SCL", "SDA", "NC", "NC", "NC", "INT"])))]
        elm.Ic(pins=pins2, edgepadW=1.0, pinspacing=0.9, leadlen=0.6).at((8.5, 0.9)).label("U2 – header GY-521 (1 × 8)", loc="top", ofst=0.3)
        d.save(f"{OUT}/headers_before.png", dpi=220)

def system_after():
    d = schemdraw.Drawing(show=False); d.config(fontsize=10, unit=2.2)
    L = [("D0", "D0", None), ("D1", "D1", "PWM4"), ("D2", "D2", None), ("D3", "D3", "PWM3"), ("D4/SDA", "D4", "SDA"), ("D5/SCL", "D5", "SCL"), ("D6/TX", "D6", None)]
    R = [("5V", "V5", None), ("GND", "GND", "GND"), ("3V3", "V33", "+3V3"), ("D10", "D10", "PWM2"), ("D9", "D9", "PWM1"), ("D8", "D8", "VSENSE"), ("D7/RX", "D7", "INT")]
    pins = [elm.IcPin(name=n, side="left", pin=str(i + 1), anchorname=a) for i, (n, a, _) in reversed(list(enumerate(L)))]
    pins += [elm.IcPin(name=n, side="right", pin=str(14 - i), anchorname=a) for i, (n, a, _) in reversed(list(enumerate(R)))]
    pins += [elm.IcPin(name="BAT+", side="bottom", anchorname="BATP", slot="1/3"), elm.IcPin(name="BAT−", side="bottom", anchorname="BATN", slot="3/3")]
    x = d.add(elm.Ic(pins=pins, edgepadW=2.6, edgepadH=1.4, pinspacing=1.0, leadlen=0.7).right().label("U1 – Seeed XIAO ESP32-S3\n(USB menghadap depan)", "top", ofst=0.2))
    def net(p, net, side):
        if net is None:
            d.add(elm.NoConnect().at(p)); return
        if net == "GND":
            d.add(elm.Line().at(p).right(0.8)); d.add(elm.Ground()); return
        ln = d.add(elm.Line().at(p).left(1.0) if side == "left" else elm.Line().at(p).right(1.0))
        d.add(elm.Dot(open=True).at(ln.end).label(net, loc=side))
    for n, a, nt in L: net(getattr(x, a), nt, "left")
    for n, a, nt in R: net(getattr(x, a), nt, "right")
    bp = d.add(elm.Line().at(x.BATP).down(1.0).linestyle("--")); d.add(elm.Dot(open=True).at(bp.end).label("J5-1\n(VBAT)", loc="bottom"))
    bn = d.add(elm.Line().at(x.BATN).down(1.0).linestyle("--")); d.add(elm.Dot(open=True).at(bn.end).label("J5-2\n(GND)", loc="bottom"))
    # MPU6050
    M = ["VCC", "GND", "SCL", "SDA", "XDA", "XCL", "AD0", "INT"]
    mn = {"VCC": "+3V3", "GND": "GND", "SCL": "SCL", "SDA": "SDA", "INT": "INT"}
    mp = [elm.IcPin(name=n, side="left", pin=str(i + 1), anchorname="m" + n) for i, n in reversed(list(enumerate(M)))]
    m = d.add(elm.Ic(pins=mp, edgepadW=1.4, pinspacing=1.0, leadlen=0.7).right().at((x.xy[0] + 12.5, x.xy[1] - 0.5)).label("U2 – MPU6050\n(modul GY-521)", "top", ofst=0.2))
    for n in M:
        p = getattr(m, "m" + n)
        if n == "GND":
            d.add(elm.Line().at(p).left(0.8)); d.add(elm.Ground())
        elif n in mn:
            ln = d.add(elm.Line().at(p).left(1.0)); d.add(elm.Dot(open=True).at(ln.end).label(mn[n], loc="left"))
        else:
            d.add(elm.NoConnect().at(p))
    # blok driver + motor
    dp = [elm.IcPin(name=f"PWM{k}", side="left", anchorname=f"p{k}") for k in (4, 3, 2, 1)] + \
         [elm.IcPin(name=f"MOT{k}−", side="right", anchorname=f"o{k}") for k in (4, 3, 2, 1)]
    dr = d.add(elm.Ic(pins=dp, edgepadW=3.0, pinspacing=1.6, leadlen=0.7).right().at((x.xy[0] + 2.0, x.xy[1] - 10.5))
               .label("4 × driver low-side\n(Q1–Q4, D1–D4, R1–R8)", "center", fontsize=10))
    for k in (1, 2, 3, 4):
        ln = d.add(elm.Line().at(getattr(dr, f"p{k}")).left(1.0)); d.add(elm.Dot(open=True).at(ln.end).label(f"PWM{k}", loc="left"))
        arah = {1: "CW", 2: "CCW", 3: "CCW", 4: "CW"}[k]
        mo = d.add(elm.Motor().at(getattr(dr, f"o{k}")).right(3.0).label(f"M{k} ({arah})", loc="top"))
        d.add(elm.Dot(open=True).at(mo.end).label("VBAT", loc="right"))
    d.save(f"{OUT}/system_after.png", dpi=220)

def quadx():
    fig, ax = plt.subplots(figsize=(7.2, 7.2))
    R = 45.0 / math.sqrt(2) * 1.0
    mot = {1: (R, -R, "CW", "D9 (GPIO8)"), 2: (R, R, "CCW", "D10 (GPIO9)"), 3: (-R, -R, "CCW", "D3 (GPIO4)"), 4: (-R, R, "CW", "D1 (GPIO2)")}
    for k, (mx, my, arah, pin) in mot.items():
        ax.plot([0, mx], [0, my], color="#888", lw=7, solid_capstyle="round", zorder=1)
    ax.add_patch(Rectangle((-19, -24), 38, 48, fc="#e8f1e8", ec="#2f6b3a", lw=1.6, zorder=2))
    ax.text(0, 4, "PCB FC v2\n38 × 48 mm", ha="center", va="center", fontsize=10, zorder=3)
    ax.annotate("", xy=(0, 21), xytext=(0, 10), arrowprops=dict(arrowstyle="-|>", lw=2, color="black"), zorder=3)
    ax.text(0, 49, "DEPAN", ha="center", fontsize=12, fontweight="bold")
    ax.annotate("", xy=(0, 46), xytext=(0, 36), arrowprops=dict(arrowstyle="-|>", lw=2, color="black"))
    for k, (mx, my, arah, pin) in mot.items():
        ax.add_patch(Circle((mx, my), 27.5, fc="none", ec="#999", ls="--", lw=1, zorder=1))
        ax.add_patch(Circle((mx, my), 4.25, fc="white", ec="black", lw=1.6, zorder=4))
        ax.text(mx, my, f"M{k}", ha="center", va="center", fontsize=10, fontweight="bold", zorder=5)
        col = "#b03a2e" if arah == "CW" else "#1f5fa8"
        a0, a1 = (60, -200) if arah == "CW" else (-200, 60)
        th = [math.radians(a0 + (a1 - a0) * t / 40) for t in range(41)]
        xs = [mx + 9.5 * math.cos(t) for t in th]; ys = [my + 9.5 * math.sin(t) for t in th]
        ax.plot(xs[:-3], ys[:-3], color=col, lw=2.2, zorder=3)
        ax.annotate("", xy=(xs[-1], ys[-1]), xytext=(xs[-4], ys[-4]), arrowprops=dict(arrowstyle="-|>", color=col, lw=2.2), zorder=3)
        ty = my + (15 if my > 0 else -15)
        ax.text(mx, ty, f"M{k} – {arah}\n{pin}", ha="center", va="center", fontsize=9.5,
                bbox=dict(fc="white", ec=col, lw=1.2, boxstyle="round,pad=0.3"), zorder=6)
    ax.set_xlim(-62, 62); ax.set_ylim(-60, 56); ax.set_aspect("equal"); ax.axis("off")
    ax.text(0, -57, "Dilihat dari atas. Lingkaran putus-putus = jangkauan baling-baling 55 mm.", ha="center", fontsize=9)
    fig.savefig(f"{OUT}/quadx.png", dpi=220, bbox_inches="tight"); plt.close(fig)

def assembly(after):
    import gen
    from shapely.geometry import box, LineString
    fig, ax = plt.subplots(figsize=(7.2, 7.2))
    b = box(gen.BX0, gen.BY0, gen.BX1, gen.BY1).buffer(-gen.BR).buffer(gen.BR)
    ax.fill(*b.exterior.xy, color="#2e6b3a", zorder=1)
    for pts, w, l, n in gen.T:
        if l == "F.Cu":
            g = LineString(pts).buffer(w / 2); ax.fill(*g.exterior.xy, color="#4f8f5c", zorder=2)
    for hx, hy in gen.HOLES: ax.add_patch(Circle((hx, hy), 1.1, color="white", zorder=3))
    for p in gen.P:
        for pd in gen.LIB[p["fp"]]["pads"]:
            if pd["kind"] == "npth": continue
            g = gen.pad_poly(p, pd); ax.fill(*g.exterior.xy, color="#d9a520", zorder=3)
    lab = {"J1": (6, 0), "J2": (6, 0), "J3": (-6, 0), "J4": (-6, 0)}
    if not after:
        for ref, txt, (x, y) in [("U1", "U1 (soket XIAO)", (100, 79)), ("U2", "U2 (header GY-521)", (100, 103)), ("BT1", "BT1 (baterai)", (100, 125.6)), ("J5", "J5 (BAT XIAO)", (102.3, 94.5))]:
            ax.text(x, y, txt, ha="center", va="center", fontsize=8, color="white" if y < 124 else "black", zorder=6, fontweight="bold")
        for p in gen.P:
            if p["ref"] in lab:
                ax.text(120.0 if p["x"] > 100 else 80.0, p["y"] + 1.27 * (1 if p["y"] < 100 else -1), p["ref"], fontsize=9, color="black", ha="left" if p["x"] > 100 else "right", va="center", zorder=6, fontweight="bold")
        ax.set_xlim(75, 125); ax.set_ylim(127, 73)
    else:
        ax.add_patch(FancyBboxPatch((91.1, 76.6), 17.8, 21.0, boxstyle="round,pad=0,rounding_size=1.2", fc="#3a3a3a", ec="black", alpha=0.92, zorder=7))
        ax.add_patch(Rectangle((95.5, 74.8), 9, 3.0, fc="#bdbdbd", ec="black", zorder=8))
        ax.text(100, 87, "XIAO\nESP32-S3", ha="center", va="center", color="white", fontsize=9, fontweight="bold", zorder=8)
        ax.text(100, 73.2, "USB-C (depan)", ha="center", fontsize=8, zorder=8)
        ax.add_patch(Rectangle((89.85, 99.3), 20.3, 15.6, fc="#1f4f8f", ec="black", alpha=0.92, zorder=7))
        ax.text(100, 107.5, "GY-521\nMPU6050", ha="center", va="center", color="white", fontsize=9, fontweight="bold", zorder=8)
        R = 45.0 / math.sqrt(2)
        pos = {"J1": (100 + R, 100 + R, "M1 CW"), "J2": (100 + R, 100 - R, "M2 CCW"), "J3": (100 - R, 100 + R, "M3 CCW"), "J4": (100 - R, 100 - R, "M4 CW")}
        for p in gen.P:
            if p["ref"] in pos:
                mx, my, t = pos[p["ref"]]
                pads = {pd["n"]: gen.pad_world(p, pd) for pd in gen.LIB[p["fp"]]["pads"]}
                for pn, col, ls in (("1", "#c0392b", "-"), ("2", "#222222", "--")):
                    px, py = pads[pn]
                    ax.plot([px, mx + (0.8 if pn == "1" else -0.8)], [py, my], color=col, lw=1.8, ls=ls, zorder=6)
                ax.add_patch(Circle((mx, my), 4.25, fc="#cfcfcf", ec="black", lw=1.4, zorder=8))
                ax.text(mx, my + (7 if my > 100 else -7), t, ha="center", va="center", fontsize=9, fontweight="bold", zorder=9)
        bx, by = [gen.pad_world(p, pd) for p in gen.P if p["ref"] == "BT1" for pd in gen.LIB["BATT"]["pads"]][0], (103.0, 121.9)
        ax.plot([97.0, 92.0], [121.9, 134.0], color="#c0392b", lw=2, zorder=6); ax.plot([103.0, 108.0], [121.9, 134.0], color="#222", lw=2, ls="--", zorder=6)
        ax.add_patch(Rectangle((86, 134), 28, 6, fc="#f3d36b", ec="black", zorder=7)); ax.text(100, 137, "LiPo 1S (di bawah frame)", ha="center", va="center", fontsize=8, zorder=8)
        ax.text(100, 64.5, "garis merah = kabel + (ke pad kotak, pin 1)   ·   garis hitam putus-putus = kabel −", fontsize=8, ha="center")
        ax.set_xlim(60, 140); ax.set_ylim(142, 60)
    ax.set_aspect("equal"); ax.axis("off")
    fig.savefig(f"{OUT}/assembly_{'after' if after else 'before'}.png", dpi=220, bbox_inches="tight"); plt.close(fig)

if __name__ == "__main__":
    import os; os.makedirs(OUT, exist_ok=True)
    power(False); power(True); driver(False); driver(True); headers(); system_after(); quadx(); assembly(False); assembly(True)
