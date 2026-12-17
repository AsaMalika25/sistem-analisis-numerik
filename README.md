# Sistem Analisis Tangki Air

Implementasi tujuh metode komputasi numerik sesuai dua PDF tugas: Bisection, Newton-Raphson, Eliminasi Gauss, interpolasi Lagrange, regresi polinomial, Trapezoidal dan Simpson 1/3. Empat modul utama tetap berada di akar repositori.

## Menjalankan pada Windows CMD

Buka terminal pada folder proyek. Jika `.venv` sudah dibuat, lewati baris pertama.

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python main.py
```

Gunakan Python 3.10 atau lebih baru. Di PowerShell, pilih terminal **Command Prompt** untuk memakai perintah aktivasi CMD di atas. Di Linux/macOS, aktivasi memakai `source .venv/bin/activate`.

Menu 1–7 menjalankan tiap metode dan otomatis membuka grafiknya di browser. Menu 8 menjalankan semuanya, menyimpan hasil dan membuka galeri tujuh grafik. Menu 9 menampilkan data. Tekan Enter untuk menggunakan nilai awal dari PDF. Masukan matriks memakai spasi dan titik desimal. Tidak ada evaluasi kode dari masukan pengguna.

Untuk langsung menghitung seluruh studi kasus tanpa menu:

```cmd
python main.py --semua
```

Pilihan tambahan:

```cmd
python main.py --semua --tanpa-tampilan
python main.py --semua --tanpa-grafik
python main.py --semua --output keluaran
python main.py --semua --data data
python pengujian/jalankan_uji.py
```

`--data` menerima direktori berisi `pengamatan.csv` dan `parameter.json`. `--output` menerima direktori induk tabel dan grafik. Grafik tampil otomatis pada halaman lokal di browser bawaan, tanpa internet atau pemasangan pustaka GUI tambahan. Klik gambar untuk memperbesar. PNG tetap disimpan; galeri terakhir tersimpan pada `grafik/index.html`. Jika browser gagal terbuka, program menampilkan lokasi HTML agar bisa dibuka manual. `--tanpa-tampilan` menyimpan grafik/HTML tanpa membuka browser, sedangkan `--tanpa-grafik` melewati pembuatan dan tampilan grafik sepenuhnya. Bila proyek diperoleh melalui Download ZIP, unduh kembali versi terbaru agar kode lokal ikut diperbarui; repositori yang dikloning dapat diperbarui dengan `git pull` setelah perubahan lokal diamankan.

## Hasil studi kasus bawaan

Data merupakan simulasi akademik pada 0–4 menit, bukan pengukuran lapangan. Kalibrasi tiga titik t=0,2,4 menghasilkan Q(t)=t²+2t+4. Lagrange dan regresi memakai seluruh lima pengamatan. Tidak ada aliran keluar, kapasitas tangki memadai, dan penafsiran model dibatasi pada rentang pengamatan.

| Metode | Hasil program |
| --- | --- |
| Bisection | 3,123105049 menit; 20 iterasi |
| Newton-Raphson | 3,123105626 menit; 3 iterasi |
| Eliminasi Gauss | a=1, b=2, c=4; residual 0 |
| Lagrange pada t=2,5 | 15,125 liter/menit |
| Regresi kuadratik pada t=2,5 | 15,23 liter/menit; koefisien [1; 1,96; 4,08]; R²≈0,99982669 |
| Trapezoidal n=10 | 53,44 liter |
| Simpson 1/3 n=10 | 53,333333333 liter |

Volume analitik 160/3 liter. Galat Simpson yang sangat kecil berasal dari pembulatan float. Pembanding interpolasi/regresi adalah model kalibrasi simulasi, bukan data validasi independen. Galat relatif terhadap pembanding nol ditulis `nan`; R² untuk data konstan tidak terdefinisi dan menjadi `null` di JSON.

## Susunan proyek

| Lokasi | Isi |
| --- | --- |
| `main.py` | Menu, masukan parameter/matriks, pemodelan, ekspor dan studi kasus terpadu |
| `akar_spl.py` | Bisection, Newton-Raphson, Gauss dengan partial pivoting |
| `kurva_visual.py` | Lagrange, np.polyfit dan visualisasi Matplotlib 300 dpi |
| `integrasi_galat.py` | Trapezoidal, Simpson 1/3, galat mutlak/relatif/persen |
| `data/` | Lima pengamatan simulasi dan parameter JSON |
| `grafik/` | PNG hasil perhitungan dan galeri offline index.html yang terbuka otomatis |
| `hasil/perhitungan/` | Enam CSV dan metadata model JSON, dihasilkan otomatis |
| `hasil/pengujian/` | Log unittest aktual |
| `pengujian/` | Suite otomatis dan pelaksana penyimpanan log |
| `docs/` | Ketentuan PDF, kontrak API, kompleksitas dan pembagian tugas |
| `laporan/` | Templat identitas, Bab I–V dan lampiran yang perlu disusun kelompok |
| `notebook/` | Petunjuk notebook Colab opsional; notebook belum dibuat |

## Validasi

Jalankan `python pengujian/jalankan_uji.py` untuk menguji nilai acuan, akar di ujung interval, turunan nol, batas iterasi, pivot nol, singularitas, titik duplikat, pias tidak valid, nilai NaN/Inf, ekspor CSV/JSON, menu dan keluaran tujuh grafik. Log disimpan pada `hasil/pengujian/unittest.log`. Alternatif tanpa penyimpanan log: `python -m unittest discover -s pengujian -p "test_*.py" -v`.

Implementasi memakai Gauss manual agar langkah eliminasi dipelajari, Lagrange langsung untuk lima titik, dan np.polyfit untuk kuadrat terkecil. Kompleksitas tercantum dalam `docs/kontrak_fungsi.md`. Pengujian otomatis dilakukan di Linux. Pemanggilan browser bawaan diuji memakai mock (termasuk kegagalan dan pilihan tanpa tampilan); pembukaan pada desktop Windows pengguna belum diuji langsung. Petunjuk CMD disediakan untuk Windows.
