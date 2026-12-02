<p align="center">
  <img src="images/banner.png" alt="Drone Mini FC v2: PCB flight controller dan frame cetak 3D" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/KiCad-10.0-314CB0?logo=kicad&logoColor=white" alt="KiCad 10">
  <img src="https://img.shields.io/badge/MCU-XIAO%20ESP32--S3-E7352C?logo=espressif&logoColor=white" alt="XIAO ESP32-S3">
  <img src="https://img.shields.io/badge/DRC-0%20error%20%C2%B7%200%20unconnected-2EA043" alt="DRC bersih">
  <img src="https://img.shields.io/badge/status-desain%20selesai-D29922" alt="Status">
  <img src="https://img.shields.io/badge/lisensi-MIT-8B949E" alt="Lisensi MIT">
</p>

# Drone Mini FC v2

**Flight controller custom untuk drone quadcopter mini berbasis Seeed XIAO ESP32-S3**, lengkap dengan IMU MPU6050, empat driver motor coreless 8520, dan frame cetak 3D yang dirancang khusus untuk PCB ini.

Proyek ini adalah kelanjutan dari prototipe perfboard dan desain PCB v1. Versi 2 dirancang ulang supaya lebih ringkas, jalur arusnya terhitung, dan bisa langsung dibaut ke frame.

## ✨ Sorotan

| | |
|---|---|
| 🧠 **Otak** | Seeed XIAO ESP32-S3, dicatu langsung dari LiPo 1S lewat pad BAT (bisa mengisi baterai via USB-C) |
| 🧭 **Sensor** | MPU6050 (modul GY-521) lewat I²C, dengan pin interupsi data-siap |
| ⚡ **Driver motor** | 4 × MOSFET low-side AO3400A + dioda flyback B5819W + resistor gate 100 Ω + pulldown 10 kΩ |
| 📐 **PCB** | 38 × 48 mm, 2 lapis, 27 komponen, lubang M2 30,48 × 40,64 mm |
| ✅ **Verifikasi** | DRC KiCad 10.0.8: **0 pelanggaran, 0 sambungan terputus** |
| 🪶 **Frame** | Quad-X 90 mm, **± 6,6 g** (PLA), dicetak tanpa support |
| 📄 **Dokumentasi** | [Panduan PDF 21 halaman](docs/Panduan_PCB_FC_Drone_Mini_v2.pdf): skematik, aturan routing, prosedur perakitan |

## 🖼️ Galeri

<table>
  <tr>
    <td align="center" width="50%"><img src="images/pcb-layout-reyhan.png" alt="Layout PCB hasil routing Reyhan"><br><sub><b>Layout PCB</b>: hasil routing manual saya (lapis atas)</sub></td>
    <td align="center" width="50%"><img src="images/frame-3d.png" alt="Frame quad-X cetak 3D"><br><sub><b>Frame cetak 3D</b>: dudukan jepit motor 8520, lengan berusuk</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="images/assembly_after.png" alt="Tampilan perakitan"><br><sub><b>Tampilan rakitan</b>: XIAO, GY-521, motor, dan baterai</sub></td>
    <td align="center"><img src="images/quadx.png" alt="Konfigurasi motor quad-X"><br><sub><b>Konfigurasi quad-X</b>: urutan dan arah putar motor (Betaflight, <i>props in</i>)</sub></td>
  </tr>
</table>

## 🔌 Skematik

<p align="center"><img src="images/system_after.png" alt="Skematik sistem lengkap" width="80%"></p>

<table>
  <tr>
    <td align="center" width="50%"><img src="images/driver_after.png" alt="Satu kanal driver motor"><br><sub>Satu kanal driver motor (n = 1–4)</sub></td>
    <td align="center" width="50%"><img src="images/power_after.png" alt="Catu daya dan sensor baterai"><br><sub>Catu daya, kapasitor penyangga, dan pembagi tegangan baterai</sub></td>
  </tr>
</table>

### Pemetaan pin XIAO ESP32-S3

| Pin | GPIO | Fungsi |
|---|---|---|
| D9 / D10 / D3 / D1 | 8 / 9 / 4 / 2 | PWM motor M1 / M2 / M3 / M4 |
| D4 / D5 | 5 / 6 | I²C SDA / SCL ke MPU6050 |
| D7 | 44 | Interupsi MPU6050 (pin RX, berstatus input saat boot) |
| D8 | 7 | ADC tegangan baterai (V<sub>BAT</sub> = 2 × V<sub>ADC</sub>) |
| D0, D2, D6, 5V | – | Tidak dipakai. D6/TX dihindari karena mengeluarkan data saat boot |

## 🧪 Keputusan desain

- **Lebar jalur dihitung, bukan ditebak.** Jalur motor dibuat 0,8 mm (≈ 2 A menurut IPC-2221, tembaga 1 oz), sinyal 0,25 mm. Aturan ini dipasang sebagai DRC khusus dalam file [`.kicad_dru`](hardware/fc-v2-reyhan/drone-fc-v2-reyhan.kicad_dru), sehingga KiCad menandai pelanggarannya otomatis.
- **Lapis bawah dibiarkan utuh sebagai bidang GND.** Semua jalur ada di lapis atas, dan setiap pad GND turun ke bidang GND lewat via pendek, sehingga loop arus motor kecil dan derau ke IMU berkurang.
- **Motor tidak berputar saat boot.** Pulldown 10 kΩ di setiap gate menahan MOSFET mati selama ESP32-S3 boot, dan pin D6 (TX) sengaja tidak dipakai.
- **Pembacaan baterai hemat daya.** Pembagi 100 kΩ/100 kΩ hanya mengambil sekitar 21 µA dan menghasilkan 2,1 V pada baterai penuh, masih dalam jangkauan ADC.

## 📁 Struktur repositori

```
drone-mini-fc/
├── hardware/
│   ├── fc-v2-reyhan/       # ⭐ PCB hasil routing saya sendiri (KiCad 10)
│   └── fc-v2-referensi/    # versi referensi yang di-routing dengan bantuan AI
├── mechanical/
│   └── drone-mini-frame-8520.stl
├── docs/
│   └── Panduan_PCB_FC_Drone_Mini_v2.pdf
├── images/                 # gambar untuk README
└── tools/                  # skrip Python pembuat board referensi, frame, dan dokumen
```

## 🚀 Cara membuka

1. Pasang [KiCad 10](https://www.kicad.org/download/).
2. Buka `hardware/fc-v2-reyhan/drone-fc-v2-reyhan.kicad_pro`, lalu buka PCB Editor.
3. Tekan **B** untuk mengisi zona GND, lalu jalankan **Inspect → Design Rules Checker**.
4. Frame: buka `mechanical/drone-mini-frame-8520.stl` di slicer, cetak rata di bed tanpa support (PLA/PETG, 0,2 mm, 3 perimeter).

<details>
<summary><b>📦 Daftar komponen (BOM)</b></summary>

| Referensi | Komponen | Nilai | Footprint | Jumlah |
|---|---|---|---|---|
| U1 | Seeed XIAO ESP32-S3 | – | Header 2 × 7 | 1 |
| U2 | Modul GY-521 (MPU6050) | – | Header 1 × 8 | 1 |
| Q1–Q4 | N-MOSFET logic-level | AO3400A | SOT-23 | 4 |
| D1–D4 | Dioda Schottky | B5819W | SOD-123 | 4 |
| R1–R4 | Resistor gate | 100 Ω | 0805 | 4 |
| R5–R8 | Resistor pulldown | 10 kΩ | 0805 | 4 |
| R9, R10 | Pembagi tegangan | 100 kΩ | 0805 | 2 |
| C1 | Kapasitor penyangga | 47 µF 6,3 V | 1206 | 1 |
| M1–M4 | Motor coreless | 8520 (2 CW, 2 CCW) | – | 4 |
| – | Baterai | LiPo 1S | – | 1 |

</details>

## 🤝 Kontribusi saya dan penggunaan AI

Saya ingin portofolio ini jujur tentang siapa mengerjakan apa.

- **Dikerjakan sendiri:** konsep drone dan pemilihan komponen, routing seluruh PCB versi [`fc-v2-reyhan`](hardware/fc-v2-reyhan) secara manual di KiCad 10 (118 segmen jalur, 9 via GND) sampai DRC bersih, serta pemilihan bentuk akhir (frame cetak 3D + PCB pengganti perfboard).
- **Dibantu asisten AI (Claude):** penataan ulang rangkaian dan penempatan komponen v2, board referensi [`fc-v2-referensi`](hardware/fc-v2-referensi), desain frame, aturan DRC, gambar skematik, dokumen PDF, panduan pemasangan KiCad dan tool pendukungnya, serta arahan di beberapa sesi sebelumnya. Skrip yang dipakai ada di folder [`tools/`](tools).

Saya mempelajari setiap keputusan desain di atas dan bisa menjelaskan alasannya.

## 🗺️ Rencana berikutnya

- [x] Desain rangkaian dan pemilihan komponen
- [x] Penempatan komponen dan routing PCB (DRC 0/0)
- [x] Frame cetak 3D
- [x] Dokumentasi teknis
- [ ] Fabrikasi PCB dan perakitan
- [ ] Uji di meja: putaran motor, pembacaan IMU, tegangan baterai
- [ ] Firmware: PWM motor, pembacaan MPU6050, kontrol PID
- [ ] Uji terbang

## 📜 Lisensi

Dirilis di bawah [lisensi MIT](LICENSE).

---

<p align="center"><b>Reyhan Saputra</b> · Teknik Elektro, Universitas Diponegoro · 2026</p>
