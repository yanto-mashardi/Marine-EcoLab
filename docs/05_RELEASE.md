# Tahap 05 — Release gate
| Gate | Status saat commit |
|---|---|
| Baseline model & parity | Lulus unit test lokal |
| Extreme 96 kombinasi | Lulus unit test lokal |
| 6DOF model numerik tenang/gelombang/parity | Lulus unit test lokal |
| 3D mesh/GUI desktop dan browser | Implementasi tersedia; smoke test perangkat nyata belum dilakukan |
| Gateway parser dan mock PLC input register | Lulus unit test lokal |
| ESP32 firmware kompilasi/bench/PLC vendor | Belum diuji |
| Validasi CSV, duplikat, outlier, source synthetic | Lulus unit test lokal |
| Kalibrasi/validasi kapal nyata | Menunggu dataset dan izin |
| Persetujuan penggunaan operasional | Di luar scope prototipe |

## Alur Git
- `main`: repo bootstrap/versi review stabil. Tidak merge otomatis.
- `development`: milestones yang dikomit dan dapat diuji.
- Sebelum release: jalankan uji Python dan Node, smoke test Windows/desktop & browser offline, test hardware bench dengan map OEM, review dokumentasi, evaluasi lapangan sesuai kebutuhan, buat PR. Owner menyetujui merge ke main.
- Gunakan tag v1.x hanya setelah acceptance; kesenjangan field validation wajib dicatat.
