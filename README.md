# Marine EcoLab — development
Prototipe penelitian independen efisiensi energi kapal, simulasi gerak dan akuisisi telemetri. Bukan sistem navigasi, kontrol propulsi atau penilaian regulasi.

## Jalankan
- HTML: buka `MarineEcoLab_Offline.html` langsung di browser (tanpa internet).
- Python: Python 3.10+ dengan tkinter; `python MarineEcoLab.py` atau klik JALANKAN_WINDOWS.bat.
- Data: `python validation.py data/telemetry_synthetic.csv`; contoh sintetis, bukan data lapangan.
- Uji: `python -m unittest discover -s tests -v`, `node tests/test_node.js`, `node tests/test_motion.js`.
- Gateway: `python gateway.py --help` (serial ESP32 opsional memerlukan pyserial; PLC Modbus TCP memakai pustaka standar).
## Dokumentasi
1. [Baseline](docs/01_BASELINE.md)
2. [Visualisasi dan 6DOF](docs/02_MOTION.md)
3. [Akuisisi ESP32/PLC](docs/03_HARDWARE.md)
4. [Validasi kapal nyata](docs/04_VALIDATION.md)
5. [Release gate](docs/05_RELEASE.md)
6. [Riwayat](CHANGELOG.md)

Branch `development` untuk iterasi. `main` hanya setelah review dan bukti pengujian. Perangkat keras hanya menerima/membaca sinyal; tidak ada perintah aktuator. Jangan unggah data kapal nyata, credential, identitas awak, atau konfigurasi jaringan ke repo publik.
- Join awal gateway → CSV: `python prepare_telemetry.py --help`; output wajib ditinjau (pending_review) sebelum validator.
