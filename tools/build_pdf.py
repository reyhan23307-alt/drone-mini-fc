"""Bangun PDF panduan PCB FC v2. A4, margin 4-3-3-3 cm (kiri-atas-kanan-bawah), spasi 1,5."""
import math
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Image, Table, TableStyle,
                                PageBreak, KeepTogether, NextPageTemplate)
from reportlab.platypus.tableofcontents import TableOfContents
from PIL import Image as PILImage

F = "/usr/share/fonts/truetype/liberation/LiberationSerif-"
for name, f in (("Serif", "Regular"), ("Serif-Bold", "Bold"), ("Serif-Italic", "Italic"), ("Serif-BoldItalic", "BoldItalic")):
    pdfmetrics.registerFont(TTFont(name, F + f + ".ttf"))
addMapping("Serif", 0, 0, "Serif"); addMapping("Serif", 1, 0, "Serif-Bold"); addMapping("Serif", 0, 1, "Serif-Italic"); addMapping("Serif", 1, 1, "Serif-BoldItalic")

LM, TM, RM, BM = 4 * cm, 3 * cm, 3 * cm, 3 * cm
TW = A4[0] - LM - RM   # lebar teks 14 cm
FIG = "/home/claude/doc/fig/"
import shutil; shutil.copy("/mnt/user-data/outputs/pcb/drone-fc-v2-preview.png", FIG + "layout_preview.png")

body = ParagraphStyle("body", fontName="Serif", fontSize=12, leading=18, alignment=TA_JUSTIFY, firstLineIndent=1.25 * cm, spaceAfter=6)
body0 = ParagraphStyle("body0", parent=body, firstLineIndent=0)
item = ParagraphStyle("item", parent=body, firstLineIndent=0, leftIndent=0.9 * cm, bulletIndent=0.2 * cm, spaceAfter=3)
bab = ParagraphStyle("bab", fontName="Serif-Bold", fontSize=14, leading=21, alignment=TA_CENTER, spaceAfter=18)
sub = ParagraphStyle("sub", fontName="Serif-Bold", fontSize=12, leading=18, spaceBefore=12, spaceAfter=6, keepWithNext=1)
cap = ParagraphStyle("cap", fontName="Serif", fontSize=11, leading=16.5, alignment=TA_CENTER, spaceBefore=4, spaceAfter=12)
tcap = ParagraphStyle("tcap", parent=cap, spaceBefore=6, spaceAfter=4)
cell = ParagraphStyle("cell", fontName="Serif", fontSize=10.5, leading=13, alignment=TA_LEFT)
cellb = ParagraphStyle("cellb", parent=cell, fontName="Serif-Bold", alignment=TA_CENTER)
note = ParagraphStyle("note", parent=body0, fontSize=11, leading=16.5, fontName="Serif-Italic")

class Doc(BaseDocTemplate):
    def __init__(self, fn):
        super().__init__(fn, pagesize=A4, leftMargin=LM, rightMargin=RM, topMargin=TM, bottomMargin=BM,
                         title="Panduan PCB Flight Controller Drone Mini v2", author="Reyhan Saputra")
        fr = Frame(LM, BM, TW, A4[1] - TM - BM, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([PageTemplate("cover", [fr]), PageTemplate("main", [fr], onPage=self.footer)])
    def footer(self, c, d):
        c.setFont("Serif", 11); c.drawCentredString(LM + TW / 2, 1.8 * cm, str(c.getPageNumber()))
    def afterFlowable(self, fl):
        if isinstance(fl, Paragraph) and fl.style.name in ("bab", "sub"):
            txt = getattr(fl, "_toc", None) or fl.getPlainText()
            key = "h%d" % id(fl)
            self.canv.bookmarkPage(key)
            self.notify("TOCEntry", (0 if fl.style.name == "bab" else 1, txt, self.page, key))

S = []
P = lambda t, st=body: S.append(Paragraph(t, st))
def items(lst, numbered=True):
    for i, t in enumerate(lst, 1):
        S.append(Paragraph(t, item, bulletText=f"{i}." if numbered else "•"))
def _lead():   # subjudul tepat sebelum gambar/tabel ikut dijaga satu halaman
    if S and isinstance(S[-1], Paragraph) and S[-1].style.name == "sub":
        return [S.pop()]
    return []
def fig(name, width_cm, caption, max_h_cm=17.5):
    w, h = PILImage.open(FIG + name).size
    W = width_cm * cm; H = W * h / w
    if H > max_h_cm * cm: H = max_h_cm * cm; W = H * w / h
    S.append(KeepTogether(_lead() + [Image(FIG + name, W, H), Paragraph(caption, cap)]))
def table(caption, rows, widths, head=True, zebra=True):
    data = [[Paragraph(str(c), cellb if (head and r == 0) else cell) for c in row] for r, row in enumerate(rows)]
    t = Table(data, colWidths=[w * cm for w in widths], repeatRows=1 if head else 0)
    st = [("GRID", (0, 0), (-1, -1), 0.5, colors.black), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
          ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    if head: st.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#d9d9d9")))
    t.setStyle(TableStyle(st))
    S.append(KeepTogether(_lead() + [Paragraph(caption, tcap), t])); S.append(Spacer(1, 10))
def bab_(n, title):
    S.append(PageBreak()); p = Paragraph(f"BAB {n}<br/>{title}", bab); p._toc = f"BAB {n}  {title}"; S.append(p)

# ---------------- SAMPUL ----------------
S.append(Spacer(1, 1.5 * cm))
S.append(Paragraph("PANDUAN DESAIN DAN PERAKITAN", ParagraphStyle("c1", fontName="Serif-Bold", fontSize=16, leading=24, alignment=TA_CENTER)))
S.append(Paragraph("PCB FLIGHT CONTROLLER DRONE MINI v2", ParagraphStyle("c2", fontName="Serif-Bold", fontSize=16, leading=24, alignment=TA_CENTER, spaceAfter=10)))
S.append(Paragraph("Seeed XIAO ESP32-S3 · MPU6050 (GY-521) · Motor Coreless 8520", ParagraphStyle("c3", fontName="Serif-Italic", fontSize=12, leading=18, alignment=TA_CENTER, spaceAfter=24)))
w, h = PILImage.open(FIG + "quadx.png").size
S.append(Image(FIG + "quadx.png", 9 * cm, 9 * cm * h / w))
S.append(Spacer(1, 1.5 * cm))
cc = ParagraphStyle("cc", fontName="Serif", fontSize=12, leading=18, alignment=TA_CENTER)
S.append(Paragraph("Disusun oleh:", cc)); S.append(Paragraph("<b>Reyhan Saputra</b>", cc)); S.append(Spacer(1, 1.2 * cm))
for t in ("PROGRAM STUDI TEKNIK ELEKTRO", "FAKULTAS TEKNIK", "UNIVERSITAS DIPONEGORO", "SEMARANG", "2026"):
    S.append(Paragraph(f"<b>{t}</b>", cc))
S.append(NextPageTemplate("main")); S.append(PageBreak())

# ---------------- DAFTAR ISI ----------------
S.append(Paragraph("DAFTAR ISI", ParagraphStyle("toc", parent=bab)))
toc = TableOfContents()
toc.levelStyles = [ParagraphStyle("t0", fontName="Serif-Bold", fontSize=12, leading=18, leftIndent=0),
                   ParagraphStyle("t1", fontName="Serif", fontSize=12, leading=18, leftIndent=0.9 * cm)]
toc.dotsMinLevel = 0
S.append(toc)

# ---------------- BAB I ----------------
bab_("I", "PENDAHULUAN")
P("1.1 Latar Belakang dan Tujuan", sub)
P("Drone mini membutuhkan papan pengendali (<i>flight controller</i>) yang ringan, ringkas, dan mampu mengalirkan arus motor "
  "dengan aman. PCB <i>Flight Controller</i> Drone Mini v2 (selanjutnya disebut FC v2) dirancang sebagai pengganti perfboard. "
  "Papan ini memakai Seeed XIAO ESP32-S3 sebagai mikrokontroler, modul GY-521 (MPU6050) sebagai sensor inersia, serta empat "
  "kanal driver MOSFET untuk motor coreless 8520. Ukurannya disesuaikan dengan frame cetak 3D yang telah dirancang sebelumnya.")
P("Dokumen ini disusun dengan tiga tujuan. Pertama, mendokumentasikan skematik rangkaian pada dua kondisi, yaitu sebelum dan "
  "sesudah XIAO ESP32-S3 serta motor 8520 dipasang. Kedua, menetapkan aturan routing beserta alasan teknisnya sebagai pedoman "
  "pengerjaan versi PCB yang di-routing sendiri. Ketiga, menetapkan aturan perakitan dan pemeriksaan sebelum drone dinyalakan.")
P("1.2 Spesifikasi Board", sub)
table("Tabel 1.1 Spesifikasi PCB FC v2", [
    ["Parameter", "Nilai"],
    ["Dimensi", "38 × 48 mm, sudut membulat (radius 3 mm)"],
    ["Lapisan tembaga", "2 lapis (F.Cu dan B.Cu), tebal board 1,6 mm"],
    ["Lubang pemasangan", "4 × M2 (Ø 2,2 mm), jarak 30,48 × 40,64 mm, sesuai frame cetak 3D"],
    ["Catu daya", "Baterai LiPo 1S, 3,7 V nominal (4,2 V saat penuh)"],
    ["Mikrokontroler", "Seeed XIAO ESP32-S3, dipasang dengan header 2 × 7 (2,54 mm)"],
    ["Sensor inersia", "MPU6050 pada modul GY-521, header 1 × 8 (2,54 mm)"],
    ["Penggerak motor", "4 kanal driver low-side: MOSFET AO3400A, dioda B5819W"],
    ["Motor", "4 × motor coreless 8520 (2 CW, 2 CCW), baling-baling 55 mm"],
    ["Berkas KiCad", "drone-fc-v2-claude (sudah di-routing) dan drone-fc-v2-kamu (tanpa jalur)"],
], [4.0, 10.0])
P("1.3 Daftar Komponen", sub)
table("Tabel 1.2 Daftar komponen (<i>bill of materials</i>)", [
    ["Referensi", "Komponen", "Nilai/Tipe", "Footprint", "Jml"],
    ["U1", "Mikrokontroler", "Seeed XIAO ESP32-S3", "Header 2 × 7", "1"],
    ["U2", "Modul IMU", "GY-521 (MPU6050)", "Header 1 × 8", "1"],
    ["Q1–Q4", "N-MOSFET logic-level", "AO3400A", "SOT-23", "4"],
    ["D1–D4", "Dioda Schottky", "B5819W (1 A, 40 V)", "SOD-123", "4"],
    ["R1–R4", "Resistor gate", "100 Ω", "0805", "4"],
    ["R5–R8", "Resistor pulldown", "10 kΩ", "0805", "4"],
    ["R9, R10", "Pembagi tegangan", "100 kΩ", "0805", "2"],
    ["C1", "Kapasitor penyangga", "47 µF, 6,3 V", "1206", "1"],
    ["BT1", "Pad kabel baterai", "jarak pad 6 mm", "THT", "1"],
    ["J1–J4", "Pad kabel motor", "jarak pad 2,54 mm", "THT", "4"],
    ["J5", "Pad kabel BAT XIAO", "jarak pad 2,5 mm", "THT", "1"],
    ["H1–H4", "Lubang baut", "M2", "NPTH Ø 2,2 mm", "4"],
    ["M1–M4", "Motor coreless", "8520 (2 CW, 2 CCW)", "–", "4"],
    ["–", "Baterai", "LiPo 1S", "–", "1"],
], [2.0, 3.6, 3.6, 3.1, 1.7])

# ---------------- BAB II ----------------
bab_("II", "SKEMATIK RANGKAIAN")
P("Skematik disajikan dalam dua kondisi. Kondisi <i>sebelum</i> menggambarkan PCB yang sudah difabrikasi dan komponen SMD-nya "
  "sudah disolder, tetapi XIAO ESP32-S3, modul GY-521, motor, dan baterai belum dipasang, sehingga yang tersedia hanyalah pad "
  "dan soket. Kondisi <i>sesudah</i> menggambarkan sistem lengkap setelah semua modul dan motor 8520 terpasang. Nama net pada "
  "gambar sama dengan nama net pada berkas KiCad, sehingga setiap garis pada skematik dapat ditelusuri langsung di layout.")
P("2.1 Kondisi Sebelum XIAO dan Motor Dipasang", sub)
P("Bagian catu daya ditunjukkan pada Gambar 2.1. Tegangan baterai masuk melalui pad BT1 dan menjadi net VBAT. Kapasitor C1 "
  "menahan tegangan ketika keempat motor menarik arus bersamaan. Resistor R9 dan R10 membentuk pembagi tegangan yang "
  "menghasilkan VSENSE untuk pembacaan tegangan baterai. Pad J5 disediakan untuk kabel menuju pad BAT pada sisi bawah XIAO.")
fig("power_before.png", 13.0, "<b>Gambar 2.1</b> Catu daya dan sensor tegangan baterai sebelum baterai dipasang")
P("Setiap motor dikendalikan oleh satu kanal driver low-side yang identik, seperti pada Gambar 2.2. Huruf <i>n</i> pada gambar "
  "menyatakan nomor kanal (1 sampai 4). Sebelum motor dipasang, pad Jn-1 dan Jn-2 masih terbuka. Pemetaan komponen setiap "
  "kanal terhadap motor dan pin XIAO diberikan pada Tabel 2.1.")
fig("driver_before.png", 8.5, "<b>Gambar 2.2</b> Satu kanal driver motor (n = 1–4) sebelum motor dipasang")
table("Tabel 2.1 Pemetaan kanal driver motor", [
    ["Kanal", "Posisi motor", "Arah", "Pad", "Komponen (Q, D, R gate, R pulldown)", "Pin XIAO"],
    ["1", "Belakang-kanan", "CW", "J1", "Q1, D1, R1, R5", "D9 (GPIO8)"],
    ["2", "Depan-kanan", "CCW", "J2", "Q2, D2, R2, R6", "D10 (GPIO9)"],
    ["3", "Belakang-kiri", "CCW", "J3", "Q3, D3, R3, R7", "D3 (GPIO4)"],
    ["4", "Depan-kiri", "CW", "J4", "Q4, D4, R4, R8", "D1 (GPIO2)"],
], [1.4, 2.9, 1.4, 1.2, 4.2, 2.9])
P("Soket U1 dan header U2 hanya berupa deretan pad sebelum modul dipasang. Net yang terhubung ke setiap pad ditunjukkan pada "
  "Gambar 2.3. Pad yang bertanda NC (<i>not connected</i>) tidak terhubung ke rangkaian mana pun.")
fig("headers_before.png", 13.5, "<b>Gambar 2.3</b> Peta net pada soket XIAO (U1) dan header GY-521 (U2) sebelum modul dipasang")

P("2.2 Kondisi Sesudah XIAO dan Motor 8520 Dipasang", sub)
P("Setelah semua modul terpasang, hubungan antarbagian sistem ditunjukkan pada Gambar 2.4. Garis yang berakhir pada label "
  "dengan nama sama (misalnya PWM1 atau SDA) saling terhubung. Pin XIAO yang bertanda silang tidak dipakai. Tabel 2.2 "
  "merangkum fungsi setiap pin XIAO yang perlu diperhatikan saat menulis firmware.")
fig("system_after.png", 13.5, "<b>Gambar 2.4</b> Skematik sistem lengkap setelah XIAO ESP32-S3, GY-521, dan motor 8520 dipasang", max_h_cm=16)
table("Tabel 2.2 Fungsi pin XIAO ESP32-S3", [
    ["Pin", "GPIO", "Net", "Fungsi dan catatan"],
    ["D1", "2", "PWM4", "PWM motor M4 (depan-kiri, CW)"],
    ["D3", "4", "PWM3", "PWM motor M3 (belakang-kiri, CCW)"],
    ["D4", "5", "SDA", "Data I2C ke MPU6050"],
    ["D5", "6", "SCL", "Clock I2C ke MPU6050"],
    ["D7", "44", "INT", "Interupsi data-siap dari MPU6050 (pin RX, berstatus input saat boot)"],
    ["D8", "7", "VSENSE", "ADC tegangan baterai, V<sub>BAT</sub> = 2 × V<sub>ADC</sub>"],
    ["D9", "8", "PWM1", "PWM motor M1 (belakang-kanan, CW)"],
    ["D10", "9", "PWM2", "PWM motor M2 (depan-kanan, CCW)"],
    ["3V3", "–", "+3V3", "Catu modul GY-521"],
    ["GND", "–", "GND", "Ground bersama"],
    ["BAT+/BAT−", "–", "VBAT/GND", "Melalui kabel ke J5. XIAO mendapat daya dan mengisi baterai lewat USB"],
    ["D0, D2, D6, 5V", "–", "–", "Tidak dipakai. D6 (TX) dihindari karena mengeluarkan data saat boot"],
], [2.6, 1.3, 2.0, 8.1])
P("Gambar 2.5 dan Gambar 2.6 menunjukkan bagian catu daya dan satu kanal driver setelah baterai, kabel BAT XIAO, dan motor "
  "terpasang. Garis putus-putus menyatakan kabel yang disolder secara manual, bukan jalur tembaga pada PCB.")
fig("power_after.png", 13.0, "<b>Gambar 2.5</b> Catu daya setelah baterai dan kabel BAT XIAO dipasang")
fig("driver_after.png", 8.5, "<b>Gambar 2.6</b> Satu kanal driver setelah motor 8520 dipasang")
P("Susunan dan arah putar motor mengikuti konfigurasi quad-X standar Betaflight (<i>props in</i>), seperti pada Gambar 2.7. "
  "Motor yang bersilangan diagonal berputar ke arah yang sama, sehingga torsi reaksi keempat motor saling meniadakan.")
fig("quadx.png", 11.5, "<b>Gambar 2.7</b> Konfigurasi motor quad-X dilihat dari atas, lengkap dengan arah putar dan pin XIAO")

P("2.3 Prinsip Kerja Rangkaian", sub)
P("Saat pin PWMn bernilai HIGH (3,3 V), MOSFET Qn menghantar sehingga arus mengalir dari VBAT melalui motor Mn, net MOTn−, "
  "saluran drain–source Qn, lalu ke GND. Kecepatan motor diatur oleh <i>duty cycle</i> sinyal PWM. AO3400A dipilih karena "
  "merupakan MOSFET <i>logic-level</i> yang sudah menghantar penuh pada tegangan gate 3,3 V dari ESP32-S3.")
P("Ketika MOSFET mati, kumparan motor berusaha mempertahankan arusnya. Dioda Dn menyalurkan arus tersebut kembali ke VBAT "
  "sehingga tidak muncul lonjakan tegangan pada drain yang dapat merusak MOSFET. Resistor gate 100 Ω membatasi arus puncak "
  "pengisian gate sekitar 3,3 V / 100 Ω ≈ 33 mA. Resistor pulldown 10 kΩ menjaga gate tetap LOW selama ESP32-S3 boot atau "
  "reset, ketika pin belum dikendalikan firmware, sehingga motor tidak berputar sendiri.")
P("Pembagi tegangan R9 dan R10 menghasilkan V<sub>SENSE</sub> = V<sub>BAT</sub> × R10 / (R9 + R10) = V<sub>BAT</sub> / 2. "
  "Pada baterai penuh 4,2 V, tegangan VSENSE bernilai 2,1 V, masih dalam jangkauan ADC ESP32-S3 dengan atenuasi maksimum. "
  "Arus yang terbuang pada pembagi hanya sekitar 4,2 V / 200 kΩ = 21 µA. Modul GY-521 pada umumnya sudah memiliki resistor "
  "pull-up I2C dan resistor pulldown pada pin AD0 (alamat 0x68), sehingga keduanya tidak ditambahkan pada PCB.")

# ---------------- BAB III ----------------
bab_("III", "ATURAN ROUTING")
P("Aturan pada bab ini berlaku untuk kedua versi berkas, dan menjadi pedoman utama untuk versi <i>drone-fc-v2-kamu</i> yang "
  "di-routing sendiri. Sebagian aturan sudah dipasang sebagai aturan DRC khusus pada berkas <i>.kicad_dru</i>, sehingga KiCad "
  "akan menandai pelanggarannya secara otomatis. Aturan tersebut telah diuji pada KiCad 10.0.8.")
P("3.1 Aturan Umum", sub)
table("Tabel 3.1 Aturan routing umum", [
    ["Aturan", "Nilai", "Dijaga DRC"],
    ["Jarak antar tembaga (clearance)", "≥ 0,2 mm", "Ya (bawaan)"],
    ["Lebar jalur sinyal", "0,25 mm; boleh 0,2 mm di celah sempit", "Ya, minimum 0,2 mm"],
    ["Jalur motor MOT1− s/d MOT4−", "≥ 0,8 mm", "Ya (aturan khusus)"],
    ["VBAT", "Jalur utama 1,0 mm; cabang ≥ 0,3 mm", "Ya, minimum 0,3 mm"],
    ["Via", "Diameter 0,6 mm, bor 0,3 mm", "Ya (bawaan)"],
    ["Tembaga ke tepi board", "≥ 0,5 mm", "Ya (bawaan)"],
    ["Tembaga ke lubang baut M2", "≥ 0,8 mm", "Ya (aturan khusus)"],
    ["Sudut belokan", "45°; hindari 90° dan sudut lancip", "Tidak, periksa manual"],
    ["Lapisan bawah (B.Cu)", "GND penuh; hanya jalur pendek", "Tidak, periksa manual"],
], [5.6, 5.0, 3.4])
P("3.2 Aturan per Net", sub)
table("Tabel 3.2 Aturan routing per net", [
    ["Net", "Menghubungkan", "Lebar", "Lapisan", "Catatan"],
    ["VBAT (utama)", "BT1+ → C1 → tepi kiri/kanan → Jn-1 dan katoda Dn", "1,0 mm", "Atas", "Tiap sisi mengalirkan arus dua motor"],
    ["VBAT (cabang)", "Bus → R9; bus → J5-1", "0,3–0,35 mm", "Atas", "Ke J5 lewat celah pin SDA–XDA U2"],
    ["MOTn−", "Jn-2 ↔ anoda Dn ↔ drain Qn", "0,8 mm", "Atas", "Sependek mungkin"],
    ["GND", "Source Qn, R5–R8, R10, C1−, BT1−", "0,4 mm ke via", "Atas → via → bawah", "Satu via di samping tiap source"],
    ["PWMn", "Pin XIAO → R1–R4", "0,25 mm", "Atas", "Lihat Tabel 2.1"],
    ["Gn", "R1–R4 ↔ gate Qn ↔ R5–R8", "0,3 mm", "Atas", "Tetap di dalam blok motor"],
    ["SDA, SCL, INT", "XIAO D4/D5/D7 → U2", "0,2–0,25 mm", "Atas", "Berdampingan, jauh dari jalur motor"],
    ["+3V3", "XIAO 3V3 → VCC U2", "0,3 mm", "Bawah", "Kedua ujung pad THT, tanpa via"],
    ["VSENSE", "XIAO D8 → R9/R10", "0,2 mm", "Atas", "Lewat celah pin XCL–AD0 U2"],
], [2.2, 4.4, 1.9, 2.0, 3.5])
P("3.3 Urutan Routing", sub)
P("Routing dikerjakan dari jalur yang paling kritis ke yang paling fleksibel. Urutan berikut mencegah jalur sinyal menutup "
  "ruang yang dibutuhkan jalur daya.", body)
items([
    "Jalur daya: BT1 → C1 → bus VBAT di bagian belakang, lalu jalur VBAT di tepi kiri dan kanan menuju keempat blok motor.",
    "Jalur motor: Jn-2 → anoda Dn → drain Qn dengan lebar 0,8 mm.",
    "Via GND di samping setiap source MOSFET, pad GND resistor pulldown, dan R10.",
    "PWM dan gate. PWM3 melewati koridor kiri (sekitar x = 89,7 mm), PWM1 melewati koridor kanan (sekitar x = 110,3 mm) lalu "
    "berbelok ke kiri di bawah baris pin U2.",
    "Sinyal MPU: SDA, SCL, INT, VSENSE, lalu +3V3 di lapisan bawah.",
    "Cabang VBAT menuju J5 dan R9.",
    "Isi zona GND dengan menekan B, lalu jalankan DRC hingga 0 error dan 0 <i>unconnected</i>.",
])
P("Posisi komponen pada kedua versi sama persis. Jika ragu terhadap suatu jalur, versi <i>drone-fc-v2-claude</i> dapat "
  "dibuka sebagai contoh (Gambar 3.1).")
fig("layout_preview.png", 14.0, "<b>Gambar 3.1</b> Layout versi Claude yang sudah di-routing (kiri) dan versi kamu yang belum di-routing (kanan)")

P("3.4 Keterangan Aturan", sub)
def ipc(w_mm, dT):   # IPC-2221 lapisan luar, tembaga 1 oz (35 µm)
    area_mil2 = (w_mm / 0.0254) * 1.378
    return 0.048 * dT ** 0.44 * area_mil2 ** 0.725
P("<b>Lebar jalur ditentukan oleh arus.</b> Motor 8520 dapat menarik arus sekitar 1,5–2 A saat beban puncak (perkiraan; periksa "
  "data motor yang dipakai). Tabel 3.3 memuat perkiraan kemampuan arus jalur menurut rumus IPC-2221 untuk lapisan luar dengan "
  "tembaga 1 oz. Jalur VBAT memikul arus dua motor, tetapi arus puncaknya hanya sesaat, sehingga lebar 1,0 mm masih memadai.")
table("Tabel 3.3 Perkiraan kemampuan arus jalur (IPC-2221, lapisan luar, tembaga 1 oz)", [
    ["Lebar jalur", "Kenaikan suhu 10 °C", "Kenaikan suhu 20 °C", "Penggunaan pada board"],
] + [[f"{w:.2f} mm".replace(".", ","), f"≈ {ipc(w, 10):.1f} A".replace(".", ","), f"≈ {ipc(w, 20):.1f} A".replace(".", ","), u]
     for w, u in ((0.25, "Sinyal PWM, I2C"), (0.5, "–"), (0.8, "Jalur motor MOTn−"), (1.0, "VBAT utama"))],
    [3.0, 3.4, 3.4, 4.2])
P("<b>Loop arus motor harus kecil.</b> Arus PWM motor berubah sangat cepat. Loop yang luas (VBAT → motor → MOSFET → GND) "
  "berperilaku seperti antena dan dapat menginduksikan derau ke IMU. Karena itu Jn, Dn, dan Qn diletakkan berdekatan, dan "
  "jalurnya tidak boleh dibuat memutar.")
P("<b>Lapisan bawah dijadikan bidang GND penuh.</b> Arus balik mengalir tepat di bawah jalur pasangannya. Bidang GND yang "
  "terpotong memaksa arus balik memutar sehingga luas loop dan derau bertambah. Hanya jalur +3V3 yang melewati lapisan bawah, "
  "dan jalurnya pendek.")
P("<b>Komponen pendukung harus dekat dengan komponen yang dilayaninya.</b> Dioda flyback efektif hanya jika dekat dengan pad "
  "motor. Kapasitor C1 harus dekat BT1 agar tegangan tidak anjlok saat keempat motor menyala bersamaan, yang dapat membuat "
  "ESP32-S3 reset (<i>brownout</i>). Jalur VSENSE berimpedansi tinggi (100 kΩ) sehingga mudah menangkap derau, maka jalurnya "
  "dibuat pendek dan dijauhkan dari jalur motor.")
P("<b>Batas jalur yang melewati celah antarpin.</b> Pad berdiameter 1,7 mm dengan jarak antarpusat 2,54 mm menyisakan celah "
  "0,84 mm. Dengan clearance 0,2 mm di kedua sisi, lebar jalur maksimum yang dapat lewat adalah 0,84 − 2 × 0,2 = 0,44 mm, dan "
  "hanya satu jalur per celah.")
P("3.5 Tips Pengerjaan di KiCad", sub)
items([
    "Tambahkan lebar jalur 0,25; 0,3; 0,8; dan 1,0 mm pada <i>Board Setup → Pre-defined Sizes</i>. Saat routing, tekan W "
    "atau Shift+W untuk berganti lebar.",
    "Saat routing, tekan V untuk menaruh via sekaligus berpindah lapisan, dan / untuk mengganti arah belokan.",
    "Periksa <i>Board Setup → Net Classes</i>. Jika netclass <i>Power</i> (0,8 mm) terbaca, jalur VBAT, MOT, dan GND otomatis "
    "memakai lebar tersebut.",
    "Setelah routing selesai, tekan B untuk mengisi zona GND, lalu jalankan <i>Inspect → Design Rules Checker</i>.",
], numbered=False)

# ---------------- BAB IV ----------------
bab_("IV", "ATURAN PERAKITAN")
P("Bab ini mengatur langkah pemasangan komponen, XIAO ESP32-S3, modul GY-521, dan motor 8520. Gambar 4.1 menunjukkan PCB "
  "sebelum dirakit, sedangkan Gambar 4.2 menunjukkan posisi modul, motor, dan kabel setelah perakitan.")
fig("assembly_before.png", 10.5, "<b>Gambar 4.1</b> PCB sebelum dirakit (versi sudah di-routing, tampak atas)")
fig("assembly_after.png", 12.5, "<b>Gambar 4.2</b> PCB setelah XIAO, GY-521, motor 8520, dan baterai dipasang (tampak atas)")
P("4.1 Urutan Penyolderan", sub)
items([
    "Periksa PCB kosong dengan multimeter: pastikan tidak ada hubungan singkat antara VBAT dan GND pada pad BT1.",
    "Solder komponen SMD terlebih dahulu: R1–R10, lalu D1–D4 (perhatikan garis katoda pada silkscreen), Q1–Q4, dan C1.",
    "Solder header XIAO (2 × 7) dan header GY-521 (1 × 8).",
    "Solder kabel pendek dari pad BAT XIAO ke J5.",
    "Pasang XIAO ESP32-S3 dan modul GY-521.",
    "Solder kabel motor dan kabel baterai paling akhir.",
])
P("4.2 Pemasangan Seeed XIAO ESP32-S3", sub)
items([
    "Port USB-C menghadap DEPAN, ke arah tulisan USB pada silkscreen dan takik pada frame.",
    "Pin 1 (D0) berada pada pad persegi di kiri atas soket U1.",
    "Hubungkan pad BAT+ di sisi bawah XIAO ke J5-1 (+) dan BAT− ke J5-2 (−) dengan kabel pendek. Polaritas yang terbalik "
    "dapat merusak rangkaian pengisi baterai XIAO.",
    "Pin 5V tidak dihubungkan. Jangan memberi tegangan baterai ke pin 5V.",
    "Unggah dan uji firmware melalui USB sebelum motor dipasang. Saat USB tersambung dan baterai terpasang, XIAO akan mengisi "
    "baterai.",
], numbered=False)
P("4.3 Pemasangan Modul GY-521", sub)
items([
    "Cocokkan urutan pin modul dengan label silkscreen VCC, GND, SCL, SDA, XDA, XCL, AD0, INT sebelum menyolder. Jika "
    "terpasang terbalik, VCC tertukar dengan INT.",
    "Badan modul mengarah ke belakang dan dipasang sejajar permukaan board. Catat orientasi sumbu sensor untuk firmware.",
    "Pusat IMU berada sekitar 6,5 mm di belakang titik tengah board. Selisih ini dapat dikompensasi pada firmware.",
], numbered=False)
P("4.4 Pemasangan Motor Coreless 8520", sub)
items([
    "Masukkan motor ke tabung jepit pada frame dari atas dengan poros menghadap ke atas.",
    "Tempatkan motor sesuai Gambar 2.7: M1 belakang-kanan (CW), M2 depan-kanan (CCW), M3 belakang-kiri (CCW), M4 depan-kiri (CW).",
    "Kabel positif motor ke pin 1 (pad persegi, terhubung ke VBAT) dan kabel negatif ke pin 2 (pad bulat, net MOTn−). Pada "
    "motor 8520 umumnya pasangan merah–biru adalah motor CW dan putih–hitam adalah motor CCW, dengan merah atau putih sebagai "
    "kabel positif. Pastikan konvensi ini kepada penjual.",
    "Jika arah putar terbalik, tukar kedua kabel motor tersebut. Motor DC brushed berbalik arah bila polaritasnya dibalik, dan "
    "rangkaian tetap aman karena dioda terpasang paralel dengan motor. Meskipun demikian, motor yang memang dibuat untuk arah "
    "tersebut bekerja lebih efisien.",
    "Pilin pasangan kabel motor dan rapikan sepanjang lengan frame.",
    "Pasang baling-baling sesuai arah putarnya setelah semua pengujian tanpa baling-baling selesai.",
], numbered=False)
P("4.5 Pemeriksaan Sebelum Dinyalakan", sub)
table("Tabel 4.1 Daftar pemeriksaan sebelum drone dinyalakan", [
    ["No", "Pemeriksaan", "Cara", "Hasil yang diharapkan"],
    ["1", "Hubungan singkat VBAT–GND", "Ukur resistansi pada pad BT1", "Tidak mendekati 0 Ω (C1 dapat membuat bunyi sesaat)"],
    ["2", "Polaritas dioda D1–D4", "Lihat garis katoda", "Garis katoda mengarah ke pad VBAT"],
    ["3", "Orientasi MOSFET Q1–Q4", "Bandingkan dengan silkscreen", "Kaki tunggal (drain) sesuai gambar"],
    ["4", "Orientasi GY-521", "Cocokkan label pin", "VCC pada pad persegi U2"],
    ["5", "Tegangan 3V3", "XIAO dicatu USB, ukur pin 3V3", "≈ 3,3 V"],
    ["6", "Tegangan VSENSE", "Baterai penuh, ukur di R10", "≈ 2,1 V"],
    ["7", "Gate saat boot", "Tekan reset XIAO dengan baterai terpasang", "Motor tetap diam"],
    ["8", "Uji tiap motor", "Tanpa baling-baling, PWM 10–20 %", "Berputar sesuai arah pada Gambar 2.7"],
], [1.0, 3.6, 4.4, 5.0])

# ---------------- BAB V ----------------
bab_("V", "CATATAN DAN BATASAN")
P("Beberapa hal pada rancangan ini belum dapat dipastikan tanpa pengujian fisik atau tanpa membuka berkas di KiCad. Hal-hal "
  "berikut perlu diperiksa sebelum PCB dipesan dan sebelum drone diterbangkan.")
items([
    "Berkas KiCad hanya berisi PCB tanpa berkas skematik. Net didefinisikan langsung pada board, sehingga pemeriksaan "
    "kesesuaian skematik–PCB oleh KiCad tidak tersedia. Dokumen ini berperan sebagai skematik acuannya.",
    "DRC KiCad 10.0.8 pada versi Claude tidak menemukan pelanggaran jarak, tepi, maupun silkscreen. Peringatan yang tersisa "
    "hanya berasal dari zona GND yang belum diisi. Hasil simulasi pengisian zona menunjukkan seluruh GND tersambung, tetapi "
    "hasil akhirnya perlu dipastikan dengan menekan B lalu menjalankan DRC di KiCad.",
    "Footprint SMD diambil dari salinan pustaka KiCad versi lama. Ukuran padnya standar, tetapi tetap periksa sebelum memesan.",
    "Pembacaan netclass <i>Power</i> dari berkas proyek oleh KiCad 10 belum dipastikan. Aturan DRC khusus (<i>.kicad_dru</i>) "
    "sudah terbukti aktif.",
    "Kemampuan arus pada Tabel 3.3 merupakan perkiraan rumus IPC-2221, bukan hasil pengukuran. Lebarkan jalur jika motor "
    "menarik arus lebih besar.",
    "Urutan pin modul GY-521 dan letak pad BAT pada XIAO perlu dicocokkan dengan modul yang dimiliki.",
    "Konvensi warna kabel motor 8520 berbeda-beda antarprodusen.",
])

if __name__ == "__main__":
    out = "/mnt/user-data/outputs/Panduan_PCB_FC_Drone_Mini_v2.pdf"
    Doc(out).multiBuild(S)
    print("ok", out)
