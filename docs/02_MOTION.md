# Tahap 02 — Mesh 3D dan gerak 6DOF
## Implementasi
Mesh hull, deck, bridge dan funnel asli, dibangun dari vertex dan face. Proyeksi ortografis 3D CPU, rotasi Euler (roll, pitch, yaw), depth sorting dan orbit kamera; tidak memakai aset eksternal/WebGL. Surge ditunjukkan oleh progres voyage dan angka; sway/heave diterapkan pada mesh dengan skala visual.
## Model
`q = [x,y,z,phi,theta,psi]` dalam m/rad; `v = dq/dt`. Untuk heave/roll/pitch/yaw: akselerasi = gaya eksitasi tereduksi - 2 ζ ω v - ω² q. Surge/sway memakai relaksasi kecepatan dan eksitasi gelombang. Integrasi semi-implicit Euler dt 0,05 s. RPM menentukan STW dari model energi. Wave forcing harmonik, periode 2–20 s; rudder adalah masukan eksitasi latihan, bukan model rudder hydrodynamic yang terkalibrasi. Waktu gerak 1× independen dari percepatan waktu voyage.
## Batas
Model linear diagonal (tidak ada matriks added mass, cross-coupling, nonlinear damping, encounter spectrum, hull-specific RAO, shallow water atau propeller-rudder interaction). Yaw dipulihkan ke heading referensi secara sederhana. Tidak mengklaim prediksi gerak kapal sesungguhnya atau simulasi CFD. Nilai input dan koefisien ilustratif.
## Uji
Calm-water equilibrium, respons gelombang terbatas dan lintas bahasa untuk 1200 langkah (toleransi 1e-8). Uji GUI perangkat aktual tetap menjadi release gate.
