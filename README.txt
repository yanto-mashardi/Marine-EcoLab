MARINE ECOLAB 1.0 — PROTOTIPE PENELITIAN INDEPENDEN
==================================================
HTML OFFLINE: buka MarineEcoLab_Offline.html di browser. Tidak memerlukan internet.
PYTHON DESKTOP: ekstrak ZIP, pastikan Python 3 dengan tkinter tersedia,
klik JALANKAN_WINDOWS.bat atau jalankan python MarineEcoLab.py dari folder ini.
Tidak memerlukan pip atau server. Python untuk Windows harus terpasang terlebih dahulu.

EKSPERIMEN
1. Gunakan kapal, jarak, RPM, ETA dan lingkungan yang identik pada kedua versi.
2. Klik Hitung & terapkan. A = baseline manual, B = optimasi.
3. Klik Mulai A/B; atur laju waktu, Jeda/Reset sesuai kebutuhan.
4. Ekspor CSV untuk membandingkan input dan seluruh proyeksi.
5. Ulangi untuk ETA ketat, perubahan arus, gelombang, serta muatan.
Baseline awal: A 792 RPM / 1221,22 L / 6,3996 jam. B 705 RPM / 1035,05 L / 7,1642 jam.
Model grid 5 RPM. 43/130 kandidat memenuhi batas pada skenario awal.
Bila baseline sudah melanggar batas, hasil A masih ditampilkan sebagai pembanding.
Bila ETA target tidak layak, B adalah alternatif tercepat dalam batas daya/STW, dengan peringatan.

BATAS ILMIAH
Koefisien, spesifikasi kapal, dan SFOC adalah asumsi ilustratif, bukan data kalibrasi.
Daya kubik terhadap RPM; speed correction sederhana; kondisi konstan selama satu voyage.
CO2 dari asumsi densitas 0,84 kg/L dan faktor 3,206 kg CO2/kg bahan bakar.
Indeks karbon DWT untuk penelitian; tidak menyatakan rating atau kepatuhan IMO.
Indeks proyeksi tahun = (emisi historis + emisi sisa jarak dengan intensitas
pelayaran saat ini) / (DWT x total jarak). Sisa tahun di luar pelayaran ini.
Visualisasi 2D skematis; tidak untuk navigasi. Belum ada model 6DOF, AI,
instalasi hardware, integrasi sensor fisik, atau kalibrasi hasil laut.
