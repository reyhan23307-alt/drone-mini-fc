# tools/

Skrip Python yang dipakai asisten AI (Claude) untuk membuat board referensi, frame, gambar, dan dokumen.
Path di dalam skrip mengikuti lingkungan kerja saat skrip dijalankan, jadi perlu disesuaikan sebelum dipakai ulang.

| Skrip | Fungsi |
|---|---|
| `gen.py` | Penempatan komponen, jalur referensi, dan pengecek jarak tembaga |
| `write.py` | Menulis file `.kicad_pcb` / `.kicad_pro` |
| `pourcheck.py` | Simulasi pengisian zona GND untuk cek konektivitas |
| `frame.py` | Membuat frame quad-X (STL) dengan manifold3d |
| `figs.py` | Gambar skematik (schemdraw) dan diagram |
| `build_pdf.py` | Menyusun dokumen panduan PDF (reportlab) |
