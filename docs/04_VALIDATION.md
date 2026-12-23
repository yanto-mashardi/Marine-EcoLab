# Tahap 04 — Protokol validasi Marine EcoLab
## Sasaran dan batas
Validasi bukan membandingkan hasil model dengan aplikasi lain. Diperlukan ground truth independen. Validator menguji replay steady-state terhadap STW, SOG, konsumsi BBM total dan daya poros. Model gerak 6DOF serta ETA berth-to-berth memerlukan dataset dan protokol tambahan; belum dihitung sebagai hasil validasi.
## Data kapal (profil statis)
| Parameter | Unit | Sumber |
|---|---|---|
| Identitas anonim kapal, tipe, tahun, konfigurasi propulsi | - | Ship particulars |
| LOA, LPP, lebar, draft depan/belakang | m | General arrangement, draft survey |
| Displacement kondisi kosong dan tiap muatan; DWT, GT | t, GT | Hydrostatic table / loading manual |
| MCR, RPM rated, kurva daya-speed, SFOC vs load | kW, RPM, g/kWh | OEM, sea trial |
| Gear ratio, diameter/pitch propeller, efisiensi | - | OEM/shaft system |
| GM, KG, radius girasi/inersia, added mass, damping, RAO / data roll decay | m, kg m², koefisien | Stability booklet/model test/sea trial |
| Auxiliary power/fuel, jenis BBM dan densitas suhu | kW, L/h, kg/L | Log/flowmeter, supplier |
| Kondisi hull fouling, umur sejak docking | - | Maintenance log |
Profil JSON validator saat ini hanya membutuhkan gt,dwt,mcr,vref,rref,aux. Contoh JSON merupakan angka sintetis; ganti dengan data tertelusur. Parameter lain diperlukan untuk model lanjut, bukan input aktif saat ini.
## Data dinamis dan metode
| Prioritas | Parameter | Unit | Sumber/frekuensi usulan |
|---|---|---|---|
| P1 | timestamp UTC, ID kapal/voyage, quality, source, phase | ISO 8601 | gateway; seluruh sampel |
| P1 | RPM aktual, engine load (% MCR) | RPM, % | pickup/PLC; 1 Hz |
| P1 | SOG, COG, posisi GNSS | kn, °, lat/lon | AIS/GNSS; 1–10 s jika tersedia |
| P1 | STW | kn | speed log; 1 Hz, bukan SOG |
| P1 | Flow supply dan return mesin induk, konsumsi bantu | L/h atau kg/h | flowmeter, log; 1 Hz + totalizer |
| P1 | Shaft torque dan shaft RPM → daya | Nm, RPM, kW | torsimeter; 1 Hz minimum untuk rerata |
| P1 | Kecepatan & arah angin relatif/true, Hs, wave period/direction | kn, °, m, s | anemometer/MRU/metocean; cap waktu sumber |
| P1 | Kecepatan dan arah arus sepanjang rute | kn, ° | ADCP atau model terverifikasi; signed projection |
| P1 | Muatan aktual, draft, trim, displacement | %, m, t | manifest/draft; setiap voyage |
| P1 | ATD, ATA aktual (definisi berth-to-berth konsisten), jarak lintasan | UTC, NM | log pelabuhan/GNSS |
| P2 | surge/sway/heave/roll/pitch/yaw + rates/accelerations | m, °, m/s², °/s | MRU/IMU GNSS terkalibrasi; 10–20 Hz minimum sementara, sesuai bandwidth |
| P2 | Rudder angle/order, heading gyro, thruster status | °, status | read-only bridge feeds |
| P2 | Mode operasi, manuver, stop, weather events | event | officer log / logger |
| P2 | Emisi CO₂ aktual (bila ada), fuel mass dan emission factor | kg | independen jika tersedia; CO₂ turunan BBM bukan validasi independen |
## Kontrak CSV aktif
Header tepat mengikuti `data/telemetry_synthetic.csv`. `ship` adalah ID profil, `load` = persen muatan kapal relatif referensi (bukan engine load). `current` komponen arus searah jalur, positif membantu. `fuel_lph_obs` = net main (supply − return, koreksi density/temperature jika diperlukan) + auxiliary. Jangan mengisi data kosong dengan nol. `source=real` membutuhkan profil kapal JSON terpisah, `source=synthetic` hanya demonstrasi. `quality=accepted` harus berasal dari QC terverifikasi upstream. Rentang input merupakan domain model, bukan batas operasi keselamatan.
## Prosedur
1. Izin kapal/operator, identifikasi sensor dan calibration certificate, konfigurasi read-only. Catat serial calibration, interval, unit, referensi koordinat, offset, uncertainty, firmware dan jam sinkron.
2. Simpan raw JSONL/CSV immutable di penyimpanan privat; checksum dan metadata. Gabung clock-aligned pada grid 5–10 s untuk steady state; jangan interpolasi gap >10 s; kaji lag dan invalid flag. Untuk gerak pakai dataset high-frequency terpisah dengan clock yang sama.
3. Identifikasi voyage dari keberangkatan dan kedatangan. Segmentasi steady underway; pisahkan manuver/berthing, percepatan, dan kondisi tidak memenuhi domain. Jangan menganggap titik yang dibuang sebagai cakupan pengukuran penuh; laporkan jumlah semua raw/matched/accepted.
4. Buat profil JSON kapal spesifik. Jalankan:
```
python validation.py path/private.csv --profiles path/vessel_profiles.json --output validation_report.json
```
   Python GUI menyediakan impor CSV dan simpan laporan; HTML offline menerima laporan JSON. Tidak ada upload.
5. Validator menolak missing, duplicate, nonfinite, quality flag buruk, di luar domain, serta real tanpa profil. Split kronologis per kapal: ~70% voyage untuk calibration dan sisanya holdout; tidak fit koefisien otomatis. Jangan tune model dari holdout. Catat versi model, data manifest dan profil.
6. Screening preregistrasi usulan: >=10 voyage calibration, >=5 voyage holdout, >=100 sampel holdout, accepted >=95% dari CSV masuk dan gap intra-voyage <=10 s. MAE STW dan SOG <=0,5 kn; NMAE BBM dan shaft power <=10% dari mean observasi. Laporkan juga RMSE dan bias. Semua batas ini provisional; revisi berbasis ketidakpastian sensor sebelum melihat holdout; cek performa per kapal/cuaca.
7. ETA: untuk tiap voyage hitung prediksi hanya menggunakan informasi yang tersedia saat departure/prediction; bandingkan ATA nyata, MAE/RMSE menit, bias dan coverage interval. Baseline distance/SOG dan jadwal; pisahkan sea leg vs turnaround. Gate usulan MAE <=10% durasi, ditinjau setelah pilot. Belum diimplementasikan sebagai metrik validator saat ini.
8. 6DOF: uji static/roll decay, regular wave dan sea trial; align sample, heading, encounter frequency, frame, phase, sensor lever arm. Kalibrasi damping, natural period dan excitation pada train voyage. Holdout: RMS amplitude/period, peak error roll/pitch/heave, phase error/spectrum; usulan nRMSE <=20% dengan toleransi absolut saat amplitudo kecil. Belum ada data nyata maupun evaluator gerak otomatis.
9. Optimasi energi: evaluasi dengan matched/paired voyage atau counterfactual terkalibrasi, ketidakpastian BBM, ETA, safety limits. Tidak menguji rekomendasi dengan langsung mengirim command ke kapal.
## Artefak
`data/telemetry_synthetic.csv`: 16 sampel fiktif, 4 voyage. `data/validation_synthetic_report.json`: 16 accepted, 8 holdout; **screening false** karena bukan data nyata. Jangan dipublikasikan sebagai hasil eksperimen.

Gateway ke validator: gunakan `prepare_telemetry.py` untuk menyelaraskan JSONL raw dari ESP32/PLC ke reference CSV privat, kemudian tinjau quality=pending_review, source timestamps serta field yang hilang sebelum menandai accepted. Tidak ada promosi otomatis ke accepted.
