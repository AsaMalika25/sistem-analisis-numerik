# BAB III. Hasil Implementasi, Visualisasi dan Pengujian

## 3.1 Studi Kasus dan Hasil Perhitungan

Studi simulasi pengisian tangki selama 0–4 menit untuk menentukan waktu target debit, model debit, nilai antara pengamatan dan volume air masuk.

Asumsi studi kasus: Data simulasi akademik; Kapasitas tangki memadai; Tidak ada aliran keluar; Model hanya pada 0–4 menit.

Q(t) = (1)t² + (2)t + (4) liter/menit

Tabel 3.1 Data pengamatan simulasi

| Waktu (menit) | Debit (liter/menit) |
| --- | --- |
| 0 | 4 |
| 1 | 7.2 |
| 2 | 12 |
| 3 | 18.8 |
| 4 | 28 |

Tabel 3.2 Parameter aktif

| Parameter | Nilai |
| --- | --- |
| Rentang model (menit) | [0, 4] |
| Target debit (liter/menit) | 20 |
| Toleransi akar | 1e-06 |
| Maksimum iterasi | 100 |
| Interval Bisection | [3, 4] |
| Tebakan awal Newton (menit) | 3 |
| Waktu evaluasi (menit) | 2.5 |
| Derajat regresi | 2 |
| Jumlah pias utama | 10 |
| Variasi pias | [2, 4, 10, 20, 100] |

Tabel 3.3 Hasil perhitungan

| Metode | Input | Iterasi Pias | Hasil | Pembanding | Galat | Satuan |
| --- | --- | --- | --- | --- | --- | --- |
| Bisection | Q(t)−20=0; interval=[3, 4]; tol=1e-06; maks=100 | 20 iterasi | 3.12310504913 | 3.12310562562 (Rumus akar analitik) | 5.76484359804e-07 | menit |
| Newton-Raphson | Q(t)−20=0; Q′(t)=2(1)t+(2); x0=3; tol=1e-06; maks=100 | 3 iterasi | 3.12310562562 | 3.12310562562 (Rumus akar analitik) | 2.26485497024e-14 | menit |
| Eliminasi Gauss | Titik kalibrasi t=[0, 2, 4]; Ax=b; partial pivoting | Tidak memakai iterasi/pias | [a,b,c] = [1, 2, 4] | [1, 2, 4] (solusi langsung NumPy) | Norma residual = 0 | a: L/menit³; b: L/menit²; c: L/menit |
| Lagrange | Seluruh 5 titik pengamatan; evaluasi t=2.5 menit | Tidak memakai iterasi/pias | 15.125 | 15.25 (Model kalibrasi simulasi) | 0.125 | liter/menit |
| Regresi polinomial | Seluruh 5 titik; derajat=2; evaluasi t=2.5 menit | Tidak memakai iterasi/pias | 15.23 | 15.25 (Model kalibrasi simulasi) | 0.02 | liter/menit |
| Trapezoidal | Integral Q(t) pada [0,4] menit; n=10 | 10 pias | 53.44 | 53.3333333333 (Integral analitik model) | 0.106666666667 | liter |
| Simpson 1/3 | Integral Q(t) pada [0,4] menit; n=10 (genap) | 10 pias | 53.3333333333 | 53.3333333333 (Integral analitik model) | 7.1054273576e-15 | liter |

Pembanding akar dan integral berasal dari bentuk analitik model kalibrasi. Pembanding Lagrange/regresi adalah model simulasi, bukan pengukuran independen. Pembanding koefisien Gauss dihitung memakai np.linalg.solve; norma residual ||Ax−b||₂ ditampilkan sebagai pemeriksaan tambahan dalam liter/menit. Tanda tidak terdefinisi digunakan bila pembanding galat relatif nol.

Tabel 3.4 Matriks kalibrasi

| Waktu t | t² | t | 1 | Q(t) |
| --- | --- | --- | --- | --- |
| 0 | 0 | 0 | 1 | 4 |
| 2 | 4 | 2 | 1 | 12 |
| 4 | 16 | 4 | 1 | 28 |

Koefisien Gauss [1, 2, 4]; residual 0. Koefisien regresi (pangkat menurun): [1, 1.96, 4.08]; R²=0.999826689775.

Tabel 3.5 Variasi pias

| N | Trap | Simp | Galat Trap | Galat Simp |
| --- | --- | --- | --- | --- |
| 2 | 56 | 53.3333333333 | 2.66666666667 | 0 |
| 4 | 54 | 53.3333333333 | 0.666666666667 | 0 |
| 10 | 53.44 | 53.3333333333 | 0.106666666667 | 7.1054273576e-15 |
| 20 | 53.36 | 53.3333333333 | 0.0266666666667 | 1.42108547152e-14 |
| 100 | 53.3344 | 53.3333333333 | 0.00106666666667 | 7.1054273576e-15 |

## 3.2 Visualisasi Hasil dan Narasi Pembacaan

![Gambar 3.1 Akar persamaan target debit](../../grafik/akar.png)

Gambar 3.1 Akar persamaan target debit

Kurva menyatakan Q(t)−20. Perpotongan dengan sumbu nol menunjukkan waktu saat debit mencapai 20 liter/menit. Newton-Raphson memperoleh waktu 3.12310562562 menit; akar analitik pembanding adalah 3.12310562562 menit.

![Gambar 3.2 Perbandingan konvergensi akar](../../grafik/konvergensi.png)

Gambar 3.2 Perbandingan konvergensi akar

Pada toleransi 1e-06, Bisection memakai 20 iterasi dan Newton-Raphson 3 iterasi. Newton memakai iterasi lebih sedikit pada kasus ini. Sumbu vertikal menunjukkan galat mutlak terhadap akar analitik; nilai di bawah 1e−16 ditampilkan pada lantai grafik. Newton memerlukan turunan dan tebakan awal yang sesuai.

![Gambar 3.3 Pemeriksaan solusi Eliminasi Gauss](../../grafik/solusi_gauss.png)

Gambar 3.3 Pemeriksaan solusi Eliminasi Gauss

Batang membandingkan ruas kanan b dengan hasil Ax. Koefisien model adalah [a,b,c]=[1, 2, 4], dengan norma residual 0. Kedekatan batang menunjukkan pemenuhan persamaan kalibrasi, bukan bukti akurasi model terhadap pengukuran independen.

![Gambar 3.4 Interpolasi Lagrange](../../grafik/interpolasi.png)

Gambar 3.4 Interpolasi Lagrange

Kurva interpolasi dibentuk dari seluruh 5 titik pengamatan. Pada t=2.5 menit diperoleh debit 15.125 liter/menit, sedangkan model kalibrasi memberi 15.25 liter/menit. Galat terhadap model simulasi sebesar 0.125 liter/menit.

![Gambar 3.5 Regresi polinomial](../../grafik/regresi.png)

Gambar 3.5 Regresi polinomial

Regresi derajat 2 memiliki koefisien (pangkat menurun) [1, 1.96, 4.08] dan R²=0.999826689775. Prediksi pada t=2.5 menit adalah 15.23 liter/menit. Regresi mendekati seluruh data melalui kuadrat terkecil; R² tidak menjamin prediksi di luar rentang pengamatan.

![Gambar 3.6 Area pengisian dan pias integrasi](../../grafik/integrasi.png)

Gambar 3.6 Area pengisian dan pias integrasi

Luas di bawah kurva debit pada [0,4] menit menyatakan volume air dalam liter. Dengan 10 pias, Trapezoidal menghasilkan 53.44 liter dan Simpson 1/3 53.3333333333 liter. Volume analitik model adalah 53.3333333333 liter. Sisi atas pias trapesium digambar sebagai garis lurus antar titik.

![Gambar 3.7 Galat integrasi terhadap jumlah pias](../../grafik/galat.png)

Gambar 3.7 Galat integrasi terhadap jumlah pias

Galat Trapezoidal pada n=2 adalah 2.66666666667 liter; pada n=100 sebesar 0.00106666666667 liter. Untuk model kuadratik ini, galat Trapezoidal berorde 1/n². Simpson 1/3 eksak secara matematis untuk polinomial sampai derajat tiga; galat sangat kecil dapat berasal dari pembulatan floating-point. Lantai tampilan galat adalah 1e−16.

## 3.3 Pengujian Program

Eksekusi 2026-12-17T22:06:34+07:00 (WIB); Python 3.12.16; NumPy 2.3.5; sistem Linux.

Skenario memakai fixture tetap dari PDF dan masukan batas, bukan parameter aktif pada bagian 3.1. Penolakan input yang sesuai harapan diberi status LULUS.

| Id | Kategori | Metode | Skenario | Input | Diharapkan | Aktual | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TC-01 | Normal | Bisection | Waktu target debit | f=t²+2t−16; [3,4]; tol=1e-6; maks=100 | Akar ≈ √17−1, galat < 1e-6; konvergen | {"akar": 3.123105049133301, "iterasi": 20, "konvergen": true, "alasan": "Toleransi interval atau akar tepat tercapai."} | LULUS |
| TC-02 | Normal | Newton-Raphson | Waktu target debit | f=t²+2t−16; f′=2t+2; x0=3; tol=1e-6 | Akar ≈ √17−1, galat < 1e-6; konvergen | {"akar": 3.1231056256176837, "iterasi": 3, "konvergen": true, "alasan": "Toleransi langkah dan residual tercapai."} | LULUS |
| TC-03 | Normal | Gauss | Pivot pertama nol tetapi dapat ditukar | A=[[0,0,1],[4,2,1],[16,4,1]], b=[4,12,28] | Koefisien [1,2,4], toleransi 1e-12 | [1., 2., 4.] | LULUS |
| TC-04 | Normal | Lagrange | Evaluasi debit | t=[0,1,2,3,4]; Q=[4,7.2,12,18.8,28]; evaluasi=2.5 | 15.125 liter/menit, toleransi 1e-9 | 15.125 | LULUS |
| TC-05 | Normal | Regresi | Regresi kuadratik seluruh data | Lima titik PDF; derajat=2 | Koefisien [1,1.96,4.08]; prediksi Q(2.5)=15.23; toleransi 1e-9 | {"koefisien": [1.0000000000000007, 1.9599999999999955, 4.079999999999999], "r2": 0.9998266897746967, "prediksi_2_5": 15.229999999999993} | LULUS |
| TC-06 | Normal | Trapezoidal | Volume pengisian | Q=t²+2t+4; [0,4]; n=10 | 53.44 liter, toleransi 1e-9 | {"hasil": 53.44, "n": 10, "h": 0.4} | LULUS |
| TC-07 | Normal | Simpson 1/3 | Volume pengisian | Q=t²+2t+4; [0,4]; n=10 | 160/3 liter, toleransi 1e-9 | {"hasil": 53.333333333333336, "n": 10, "h": 0.4} | LULUS |
| TC-08 | Batas | Bisection | Interval tanpa perubahan tanda | f=t²+2t−16; interval=[0,2] | ValueError: tanda fungsi harus berlawanan | ValueError: Interval harus memiliki tanda fungsi berlawanan. | LULUS |
| TC-09 | Batas | Bisection | Akar di ujung interval | f(x)=x; interval=[0,1] | Akar 0; konvergen tanpa iterasi | {"akar": 0.0, "iterasi": 0, "konvergen": true, "alasan": "Akar tepat pada ujung interval."} | LULUS |
| TC-10 | Batas | Newton-Raphson | Pembagian oleh turunan nol | f=t²+2t−16; f′=2t+2; x0=−1 | ZeroDivisionError sebelum pembagian dilakukan | ZeroDivisionError: Turunan mendekati nol pada iterasi 1 (x=-1.0). | LULUS |
| TC-11 | Batas | Gauss | Matriks singular | A=[[1,2],[2,4]]; b=[1,2] | LinAlgError: tidak ada solusi tunggal | LinAlgError: Matriks singular atau hampir singular. | LULUS |
| TC-12 | Batas | Gauss | Dimensi tidak sesuai | A berukuran 2×2, b hanya satu elemen | ValueError | ValueError: Dimensi vektor b tidak sesuai dengan matriks A. | LULUS |
| TC-13 | Batas | Lagrange | Titik waktu duplikat | x=[0,0]; y=[4,7]; evaluasi=0.5 | ValueError sebelum pembagian dengan penyebut nol | ValueError: Titik waktu duplikat tidak diperbolehkan. | LULUS |
| TC-14 | Batas | Lagrange | Jumlah titik tidak sesuai | x=[0,1]; y=[4]; evaluasi=0.5 | ValueError | ValueError: x dan y harus vektor tidak kosong dengan panjang sama. | LULUS |
| TC-15 | Batas | Regresi | Derajat terlalu tinggi | Lima titik PDF; derajat=5 | ValueError: derajat harus lebih kecil dari jumlah titik | ValueError: Derajat harus bulat nonnegatif dan lebih kecil dari jumlah titik. | LULUS |
| TC-16 | Batas | Trapezoidal | Jumlah pias nol | Q=t²+2t+4; [0,4]; n=0 | ValueError | ValueError: Jumlah pias n harus bilangan bulat positif. | LULUS |
| TC-17 | Batas | Simpson 1/3 | Jumlah pias ganjil | Q=t²+2t+4; [0,4]; n=5 | ValueError: n harus bulat genap >=2 | ValueError: Jumlah pias Simpson 1/3 harus bilangan bulat genap >= 2. | LULUS |
| TC-18 | Batas | Simpson 1/3 | Jumlah pias pecahan | Q=t²+2t+4; [0,4]; n=2.5 | ValueError | ValueError: Jumlah pias Simpson 1/3 harus bilangan bulat genap >= 2. | LULUS |
| TC-19 | Batas | Galat | Pembanding nol | nilai_eksak=0; nilai_numerik=5 | Galat mutlak=5; relatif/persen tidak terdefinisi (NaN) | {"galat_mutlak": 5.0, "galat_relatif": NaN, "galat_persen": NaN} | LULUS |
| TC-20 | Batas | Bisection | Maksimum iterasi tercapai | f=t²+2t−16; [3,4]; max_iter=1 | konvergen=False, bukan hasil yang dinyatakan sukses | {"akar": 3.5, "iterasi": 1, "konvergen": false, "alasan": "Maksimum iterasi tercapai."} | LULUS |
| TC-21 | Batas | Trapezoidal | Fungsi menghasilkan NaN | f(x)=NaN; [0,4]; n=10 | ValueError | ValueError: Fungsi integrasi menghasilkan nilai tidak hingga. | LULUS |
| TC-22 | Batas | Simpson 1/3 | Interval berdurasi nol | Q=t²+2t+4; [1,1]; n=10 | Volume=0 liter | {"hasil": 0.0, "n": 10, "h": 0.0} | LULUS |

Hasil aktual: 22 dari 22 skenario lulus; 0 gagal. Penolakan input yang sesuai harapan berarti validasi bekerja.

### Pengujian menjalankan program di Linux

Status bukti Linux: LULUS

Bukti berasal dari eksekusi subprocess nyata pada Linux tanpa DISPLAY/Wayland. Ini menguji CLI dan pembuatan berkas/grafik, bukan membuka browser desktop.

Eksekusi 2026-12-17T22:05:56+07:00; Debian GNU/Linux 13 (trixie); Python 3.12.16; NumPy 2.3.5; Matplotlib 3.10.8; mode headless.

| Skenario | Perintah aktual | Exit harapan | Exit aktual | Hasil aktual | Status kasus |
| --- | --- | --- | --- | --- | --- |
| LINUX-01 CLI lengkap dari folder lain dengan spasi | /opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python /workspace/scratch/bd9eb730d81d/sistem-analisis-tangki-air/main.py --bab4 --tanpa-tampilan --output '/tmp/uji linux tangki vckgqmjn/hasil lengkap' | 0 | 0 | Hasil dan analisis lengkap, tujuh metode, 22 skenario numerik serta ringkasan tersedia; 10 PNG sesuai mode. | LULUS |
| LINUX-02 Mode tanpa grafik/headless | /opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python /workspace/scratch/bd9eb730d81d/sistem-analisis-tangki-air/main.py --semua --tanpa-grafik --output '/tmp/uji linux tangki vckgqmjn/hasil tanpa grafik' | 0 | 0 | Hasil dan analisis lengkap, tujuh metode, 22 skenario numerik serta ringkasan tersedia; 0 PNG sesuai mode. | LULUS |
| LINUX-03 Menu interaktif data dan laporan | /opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python /workspace/scratch/bd9eb730d81d/sistem-analisis-tangki-air/main.py --tanpa-tampilan --output '/tmp/uji linux tangki vckgqmjn/hasil menu' | 0 | 0 | Hasil dan analisis lengkap, tujuh metode, 22 skenario numerik serta ringkasan tersedia; 10 PNG sesuai mode. | LULUS |
| LINUX-04 Data tidak ditemukan | /opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python /workspace/scratch/bd9eb730d81d/sistem-analisis-tangki-air/main.py --bab4 --tanpa-grafik --data '/tmp/uji linux tangki vckgqmjn/direktori kerja dengan spasi/data hilang' | 1 | 1 | Data tidak ditemukan ditolak dengan exit 1 dan pesan Kesalahan, tanpa traceback. | LULUS |
| LINUX-05 Penutupan stdin/EOF | /opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python /workspace/scratch/bd9eb730d81d/sistem-analisis-tangki-air/main.py --tanpa-grafik | 0 | 0 | Menu menerima EOF tanpa hang atau traceback; exit 0. | LULUS |

[Bukti Linux JSON](../../hasil/pengujian/linux.json)

[Hasil Linux CSV](../../hasil/pengujian/linux.csv)

[Log eksekusi Linux](../../hasil/pengujian/linux.log)
