# Tahap 03 — Gateway ESP32/PLC (read-only)
## Arsitektur
Sensor → pengondisi/isolator sinyal sesuai OEM → ESP32 atau gateway PLC → JSONL mentah → sinkronisasi UTC/join sensor → CSV validasi → model. Tidak ada command ke governor, telegraph, kemudi atau kontrol keselamatan. Sistem aktual harus tetap independen; pemasangan di kapal hanya setelah izin operator, kajian keselamatan, dokumentasi OEM dan persetujuan pihak kompeten.
## ESP32
Sketch `hardware/esp32/MarineEcoLabTelemetry.ino`: pulse count RPM dan flow supply dalam interval ~1 s; JSON serial dengan uptime. Kalibrasi PPR serta pulses/L di bench; default nol menonaktifkan channel. Hanya input digital yang sudah sesuai level/isolasi; tidak menghubungkan langsung ke jaringan kapal, tegangan tinggi, atau sensor eksisting tanpa persetujuan. Supply saja bukan konsumsi bersih mesin dengan return line. Pisahkan auxiliary.
```
python -m pip install pyserial
python gateway.py --output telemetry_live/esp32.jsonl --count 60 serial --port COM3
```
Uptime bukan UTC pengukuran; gateway memberi received UTC. Ukur drift/latency; untuk studi gerak gunakan MRU/IMU dengan sinkronisasi perangkat.
## PLC
Contoh map nonaktif, alamat dan skala hanya ilustrasi. Gunakan input register shadow yang telah dipetakan OEM/engineer, function 04 read only; gateway tidak mengirim write. Aktifkan approved_map hanya setelah map benar dan akses jaringan read-only disetujui. Salin config ke lokasi privat. Tipe u16/i16/u32 big endian/f32 big endian; untuk word-swapped OEM sesuaikan decoder setelah bench test. Request per register membuat timestamp tidak serempak, jangan menganggap data simultan.
```
python gateway.py --output telemetry_live/plc.jsonl --count 60 plc --config /path/to/approved_map.json
```
## Status
Unit test serial parser dan mock Modbus server lokal (function 04), bukan hardware-in-the-loop. Kompilasi firmware, uji serial fisik, uji PLC vendor, kalibrasi dan verifikasi loading jaringan belum dilakukan. HTML offline tidak membuka socket/serial otomatis: data masuk lewat CSV. Python gateway terpisah menjaga aplikasi sebagai advisory.

## Penyelarasan awal ke CSV
`prepare_telemetry.py` melakukan nearest-neighbor join satu-ke-satu maksimum 2 s pada waktu terima gateway terhadap reference CSV (timestamp UTC, vessel_id, voyage_id, ship, kolom lain sesuai kontrak). Mempertahankan data reference yang sudah ada; nilai hilang tetap kosong. Semua baris output diberi quality=pending_review. Hasil join ini bukan sinkronisasi sensor yang tervalidasi; periksa offset dan jitter perangkat di laboratorium dan lakukan QC sebelum memberi accepted. Waspadai data suplai BBM tanpa return/aux. Jalankan:
```
python prepare_telemetry.py telemetry_live/esp32.jsonl reference_private.csv prepared_private.csv --source esp32_serial
```
