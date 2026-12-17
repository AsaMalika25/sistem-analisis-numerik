# Sistem Analisis Tangki Air

Implementasi tujuh metode komputasi numerik sesuai dua PDF tugas: Bisection, Newton-Raphson, Eliminasi Gauss, interpolasi Lagrange, regresi polinomial, Trapezoidal dan Simpson 1/3. Empat modul utama tetap berada di akar repositori.

## Input data sendiri dan grafik animasi

Mode interaktif dinamis mempertahankan gaya tampilan biru tua/putih, dengan judul **Hasil dan Analisis Numerik** serta navigasi tanpa penomoran bab.

**Linux:**

```bash
.venv/bin/python main.py --web
```

**Windows CMD atau PowerShell:**

```powershell
.venv\Scripts\python.exe main.py --web
```

Biarkan terminal terbuka. Halaman lokal terbuka di `http://127.0.0.1:8765`. Jika port sudah dipakai, tambahkan `--port 8766`. Ctrl+C menghentikan server.

Edit baris pengamatan atau impor CSV, sesuaikan parameter/tiga titik kalibrasi, lalu klik **Hitung dan perbarui hasil**. Tabel, narasi, grafik dan unduhan CSV mengikuti input aktif. Gunakan **Sesuaikan interval dan kalibrasi dengan data** setelah mengganti seluruh dataset. Pilih **Muat data contoh** untuk kembali ke contoh bawaan. Input terakhir yang berhasil dihitung dapat dimuat ulang oleh browser pada perangkat yang sama; berkas contoh proyek tidak ditimpa.

Grafik SVG digambar bertahap, termasuk pertumbuhan debit dan volume, dengan putar/jeda, ulang, pengaturan kecepatan, penggeser perkembangan, nilai titik dan unduh SVG. Cetak/PDF menampilkan grafik lengkap. Ekspor dinonaktifkan ketika input sudah berubah tetapi belum dihitung ulang. Metode akar yang tidak tersedia tidak menghilangkan hasil metode lain.

Petunjuk CSV dan batas input ada di [web/README.md](web/README.md). Tidak ada dependensi Python baru untuk server web. Node hanya dipakai untuk pengujian utilitas CSV bila tersedia, bukan untuk menjalankan aplikasi.

## Menjalankan pada Windows CMD

Buka terminal pada folder proyek. Jika `.venv` sudah dibuat, lewati baris pertama.

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python main.py
```

Gunakan Python 3.10 atau lebih baru. Di PowerShell, pilih terminal **Command Prompt** untuk memakai perintah aktivasi CMD di atas. Di Linux/macOS, aktivasi memakai `source .venv/bin/activate`.

Menu 1–7 menjalankan tiap metode dan otomatis membuka grafiknya di browser. **Menu 8 menghasilkan Bab III dan IV lengkap**: tabel input/hasil, tujuh grafik dengan narasi, dan hasil 22 skenario numerik normal/batas yang benar-benar dijalankan. Halaman Bab III dan IV terbuka otomatis di browser. Menu 9 menampilkan data. Tekan Enter untuk menggunakan nilai awal dari PDF. Masukan matriks memakai spasi dan titik desimal. Tidak ada evaluasi kode dari masukan pengguna.

Untuk langsung menghitung seluruh studi kasus tanpa menu:

```cmd
python main.py --bab4
```

`--semua` dan `--bab3` tetap didukung sebagai alias perintah yang sama; ketiganya menghasilkan Bab III dan IV pada satu halaman.

Pilihan tambahan:

```cmd
python main.py --semua --tanpa-tampilan
python main.py --semua --tanpa-grafik
python main.py --semua --output keluaran
python main.py --semua --data data
python pengujian/jalankan_uji.py
```

`--data` menerima direktori berisi `pengamatan.csv` dan `parameter.json`. `--output` menerima direktori induk tabel dan grafik. Grafik tampil otomatis pada halaman lokal di browser bawaan, tanpa internet atau pemasangan pustaka GUI tambahan. Klik gambar untuk memperbesar. PNG tetap disimpan; halaman Bab III dan IV dari menu 8 atau `--bab4` tersimpan pada `grafik/index.html`. Menu individual menampilkan galeri metode yang dipilih dan mengganti halaman tersebut; jalankan menu 8 kembali untuk melihat Bab III dan IV lengkap. Jika browser gagal terbuka, program menampilkan lokasi HTML agar bisa dibuka manual. `--tanpa-tampilan` menyimpan grafik/HTML tanpa membuka browser, sedangkan `--tanpa-grafik` melewati pembuatan dan tampilan grafik sepenuhnya. Bila proyek diperoleh melalui Download ZIP, unduh kembali versi terbaru agar kode lokal ikut diperbarui; repositori yang dikloning dapat diperbarui dengan `git pull` setelah perubahan lokal diamankan.

## Menjalankan dan menguji di Linux

Dari akar proyek, siapkan lingkungan Python:

```bash
sudo apt update
sudo apt install python3-venv
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py --bab4
```

Untuk menguji eksekusi Linux tanpa membuka browser:

```bash
python main.py --uji-linux
```

Alternatif tanpa mengaktifkan venv lebih dahulu, jika dependensi sudah tersedia pada Python yang dipilih:

```bash
python3 pengujian/uji_linux.py
```

Runner menjalankan lima proses nyata: laporan lengkap dari direktori lain dengan spasi, mode tanpa grafik, menu interaktif, penolakan direktori data yang tidak ada (exit 1 diharapkan), serta penutupan stdin/EOF. DISPLAY dan WAYLAND_DISPLAY dihapus hanya pada proses anak. Sepuluh PNG, tabel, draf laporan dan keluaran numerik diperiksa. Pengujian ini memverifikasi CLI/headless; pembukaan browser desktop Linux belum diuji langsung.

Bukti disimpan ke `hasil/pengujian/linux.json`, `linux.csv` dan `linux.log`. Setelah uji selesai, jalankan `python main.py --bab4` untuk menampilkan bukti tersebut pada bagian 3.3 dan menyertakannya di Markdown/cetakan. Tambahkan `--tanpa-tampilan` saat membuat laporan pada server tanpa desktop.

Bukti menyimpan distribusi/kernel, versi Python/NumPy/Matplotlib, perintah, stdout/stderr, exit code dan sidik SHA-256 kode/data dengan normalisasi akhir baris LF agar checkout Windows CRLF tidak dianggap perubahan logika. Perubahan sumber menandai bukti **PERLU DIUJI ULANG**, bukan tetap LULUS. Jika belum ada bukti atau bukti rusak, status ditampilkan apa adanya. Menjalankan `--uji-linux` pada OS selain Linux memberi exit 2 dan mempertahankan bukti yang sudah ada. WSL dapat digunakan jika Python berjalan di sisi Linux.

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
| `main.py` | Menu, mode --web, pemodelan, ekspor dan studi kasus terpadu |
| `antarmuka.py` dan `web/` | Form data sendiri, API lokal, CSV dinamis dan animasi SVG |
| `akar_spl.py` | Bisection, Newton-Raphson, Gauss dengan partial pivoting |
| `kurva_visual.py` | Lagrange, np.polyfit dan visualisasi Matplotlib 300 dpi |
| `integrasi_galat.py` | Trapezoidal, Simpson 1/3, galat mutlak/relatif/persen |
| `data/` | Lima pengamatan simulasi dan parameter JSON |
| `grafik/` | PNG hasil perhitungan dan galeri offline index.html yang terbuka otomatis |
| `hasil/perhitungan/` | Enam CSV perhitungan mentah dan metadata model JSON |
| `hasil/bab3/` | CSV input, parameter dan tabel hasil lengkap Bab III |
| `hasil/bab4/` | Lima CSV eksperimen/perbandingan dan analisis JSON Bab IV |
| `hasil/pengujian/` | Log unittest serta bukti aktual 22 skenario Bab III dalam CSV/JSON |
| `pengujian/` | Suite otomatis dan pelaksana penyimpanan log |
| `docs/` | Ketentuan PDF, kontrak API, kompleksitas dan pembagian tugas |
| `laporan/` | Bab III dan IV Markdown diisi otomatis; identitas, Bab I, II dan V tetap bahan kerja kelompok |
| `notebook/` | Petunjuk notebook Colab opsional; notebook belum dibuat |

## Isi halaman Bab III dan IV

- **3.1:** pengantar studi kasus, data simulasi, parameter aktif, model dan matriks kalibrasi, input tiap metode, iterasi/pias, pendekatan numerik, pembanding dan galat, variasi pias, serta riwayat akar.
- **3.2:** tujuh gambar Matplotlib dengan nomor gambar dan narasi yang mengikuti angka hasil eksekusi aktif.
- **3.3:** 22 skenario dengan input, harapan, keluaran aktual dan status. Skenario menggunakan fixture tetap PDF dan masukan batas; parameter aktif studi kasus ditampilkan terpisah pada 3.1. Input yang ditolak dengan benar diberi status LULUS.

- **4.1:** eksperimen toleransi (1e-2 sampai 1e-10 ditambah toleransi aktif), perubahan batas iterasi (1,2,3,5,10,20,40,80 ditambah maksimum aktif), jumlah evaluasi fungsi/turunan, variasi pias beserta estimasi orde Trapezoidal, serta perbandingan galat menurut kelompok masalah. Tiga grafik tambahan memperlihatkan hasil eksperimen.
- **4.2:** tabel tujuh metode berisi kelebihan, keterbatasan, penggunaan yang sesuai dan kaitan dengan hasil kasus/pengujian.

Tombol **Cetak / Simpan PDF** membuka dialog cetak browser; pilih Save as PDF untuk menyimpan. Tombol unduhan menyediakan CSV hasil, CSV pengujian dan draf Bab III Markdown. Saat mencetak, sistem menyertakan seluruh status pengujian dan membuka rincian matriks/riwayat. Draf ditulis ke `laporan/03_hasil_pengujian/bab_3.md` dan `laporan/04_analisis_galat/bab_4.md` dan mengganti versi keluaran sebelumnya; sunting salinan terpisah jika ingin mempertahankan penyuntingan manual.

Laporan tidak mencampur nilai koefisien Gauss dengan norma residual. Pembanding koefisien Gauss menggunakan solusi langsung NumPy, sedangkan residual disajikan sebagai pemeriksaan tambahan. Narasi tidak menyatakan bahwa interpolasi/regresi telah divalidasi oleh pengukuran lapangan.

Analisis Bab IV memakai parameter aktif studi kasus. Kecepatan konvergensi dibandingkan melalui jumlah iterasi dan evaluasi, bukan waktu CPU. Iterasi aktual dapat lebih kecil dari batas maksimum; hasil yang belum konvergen tetap ditandai. Perbandingan galat dilakukan dalam kelompok masalah/satuan yang sama. Estimasi orde tidak dipaksakan ketika galat sudah dekat pembulatan.

Jika salah satu skenario Bab III gagal, kegagalan ditampilkan dan perintah `--bab3`/`--semua` keluar dengan kode 1. Mode tanpa grafik tetap menghasilkan tabel, pengujian dan Markdown; HTML disimpan di `hasil/bab3/index.html` tanpa tautan gambar yang tidak dibuat.

## Validasi

Jalankan `python pengujian/jalankan_uji.py` untuk menguji nilai acuan, akar di ujung interval, turunan nol, batas iterasi, pivot nol, singularitas, titik duplikat, pias tidak valid, nilai NaN/Inf, ekspor CSV/JSON, menu dan keluaran tujuh grafik. Log disimpan pada `hasil/pengujian/unittest.log`. Alternatif tanpa penyimpanan log: `python -m unittest discover -s pengujian -p "test_*.py" -v`.

Implementasi memakai Gauss manual agar langkah eliminasi dipelajari, Lagrange langsung untuk lima titik, dan np.polyfit untuk kuadrat terkecil. Kompleksitas tercantum dalam `docs/kontrak_fungsi.md`. Pengujian otomatis dilakukan di Linux. Pemanggilan browser bawaan diuji memakai mock (termasuk kegagalan dan pilihan tanpa tampilan); pembukaan pada desktop Windows pengguna belum diuji langsung. Petunjuk CMD disediakan untuk Windows.
