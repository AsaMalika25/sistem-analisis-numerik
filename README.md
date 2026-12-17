# Sistem Analisis Tangki Air

Aplikasi komputasi numerik dengan dua cara penggunaan: **menu terminal untuk berbagai studi kasus berbasis data x/y** dan **antarmuka browser yang mengikuti studi kasus aktif**. Pengguna dapat memasukkan data serta parameter sendiri, memilih tujuh metode numerik, melihat grafik, dan mengekspor hasil sesuai kasus aktif.

Fitur input dinamis dan grafik animasi sudah tersedia pada cabang `main`. Gunakan **Code → Download ZIP** dari cabang tersebut untuk mengambil versi terbaru.

## Mulai dengan studi kasus baru di web

Jika dependensi sudah terpasang, gunakan perintah berikut dari folder proyek. Petunjuk instalasi tersedia di bagian Windows/Linux di bawah.

**Linux:**

```bash
.venv/bin/python main.py --studi-baru --web
```

**Windows, CMD atau PowerShell:**

```powershell
.\.venv\Scripts\python.exe main.py --studi-baru --web
```

1. Masukkan nama studi, nama variabel/satuan, data pengamatan, dan parameter pada terminal.
2. Setelah input valid, browser membuka studi tersebut dan menghitung hasilnya.
3. Sunting data di form web, lalu klik **Hitung dan perbarui hasil**.
4. Periksa hasil, grafik, dan satuan, kemudian ekspor CSV atau cetak/simpan PDF.

Untuk membuka studi yang sudah dimasukkan sebelumnya, gunakan `--web` saja. Untuk memilih berkas tertentu, gunakan `--studi data/studi_suhu.json --web`. Biarkan terminal server tetap berjalan; Ctrl+C menghentikannya.

## Fitur

### Studi kasus umum di terminal

- Input nama kasus, nama variabel, satuan, dan 3–30 pasangan x/y melalui `main.py`.
- Mendukung nilai negatif untuk kasus seperti suhu dan waktu relatif.
- Pilihan tujuh metode individual atau menjalankan semuanya sekaligus.
- Model polinomial kalibrasi derajat 0–5, dengan parameter akar, interpolasi, regresi, dan integrasi yang dapat diubah.
- Muat ulang `studi.json`, batalkan input, atau ganti studi aktif dari menu.
- Hasil CSV/JSON serta grafik PNG/galeri HTML disimpan pada folder terpisah setiap eksekusi.

### Analisis studi aktif di browser

- Studi baru dari terminal dimuat otomatis; jenis studi, nama variabel, satuan, dan tabel dapat disunting di web.
- Muat `studi.json` atau impor CSV `x,y`; mode tangki tetap mendukung header waktu/debit.
- Input 3–30 pengamatan melalui tabel atau impor CSV.
- Parameter target y/debit, x/waktu evaluasi, interval akar, tebakan awal, toleransi, batas iterasi, jumlah pias, dan derajat regresi dapat diubah.
- Mode tangki memakai tiga titik kalibrasi; mode umum memakai derajat model + 1 titik, yang dapat dipilih pada form.
- Tabel, model, narasi, pemeriksaan data, dan ekspor mengikuti hasil input aktif.
- Hingga sepuluh grafik SVG dengan animasi bertahap, putar/jeda, ulang, kecepatan, penggeser perkembangan, nilai titik, dan unduhan SVG.
- Tampilan menggunakan judul **Hasil dan Analisis Numerik** tanpa label atau nomor bab.
- CSV tersedia untuk data input, hasil metode, pemeriksaan data, eksperimen toleransi, eksperimen iterasi, variasi pias, dan semua tabel.
- Cetak / Simpan PDF menampilkan kurva lengkap.

## Memilih cara menjalankan

| Kebutuhan | Opsi `main.py` |
| --- | --- |
| Langsung mengisi studi kasus sendiri lewat terminal | `--studi-baru` |
| Mengisi kasus lalu menghitung tujuh metode sekaligus | `--studi-baru --semua` |
| Membuka menu tangki bawaan; pilih 10 untuk kasus baru | Tanpa opsi |
| Memuat studi umum dari JSON | `--studi LOKASI/studi.json` |
| Menjalankan seluruh metode pada studi JSON | `--studi LOKASI/studi.json --semua` |
| Membuka studi terakhir dari terminal dengan grafik animasi | `--web` |
| Mengisi studi baru lalu langsung membuka web dengan kasus itu | `--studi-baru --web` |
| Membuka web dengan studi JSON tertentu | `--studi LOKASI/studi.json --web` |
| Membuat hasil dan analisis dari data tangki bawaan | `--semua` |

Contoh Linux: `.venv/bin/python main.py --studi-baru`. Contoh Windows: `.\.venv\Scripts\python.exe main.py --studi-baru`.

**Terdapat tujuh metode numerik.** `hitung_galat()` menghitung selisih hasil terhadap pembanding; fungsi tersebut dan fungsi grafik merupakan pendukung.

## Memperbarui proyek

Hentikan server web lama dengan **Ctrl+C** sebelum memperbarui kode. Jika proyek diperoleh dengan Git, jalankan dari folder repositori:

```bash
git switch main
git pull --ff-only origin main
```

Setelah pembaruan selesai, jalankan kembali `main.py --web` atau `main.py --studi-baru --web`, lalu muat ulang halaman browser. Server yang masih berjalan memakai modul Python yang dimuat sebelum pembaruan.

Jika muncul pesan perubahan lokal atau konflik, simpan pekerjaan lokal terlebih dahulu sebelum melanjutkan pembaruan. Jika folder berasal dari **Download ZIP**, unduh ulang dari cabang `main` dan ekstrak ke folder baru; folder ZIP tidak mendukung `git pull`. Jangan menyalin `.venv` antarperangkat atau antara Windows dan Linux; buat lingkungan virtual pada perangkat yang digunakan.

## Persyaratan

- Python 3.10 atau lebih baru.
- NumPy dan Matplotlib dari `requirements.txt`.
- Browser modern untuk tampilan interaktif.

Server menggunakan pustaka standar Python. Node.js hanya dipakai untuk menguji utilitas CSV jika tersedia; pengguna tidak memerlukannya untuk menjalankan aplikasi.

## Instalasi dan menjalankan di Linux

Buka terminal pada folder proyek yang memuat `main.py` dan `requirements.txt`.

Pada Debian/Ubuntu, pasang dukungan lingkungan virtual terlebih dahulu:

```bash
sudo apt update
sudo apt install python3-venv
```

Buat lingkungan virtual, pasang dependensi, lalu isi studi kasus dan buka hasilnya di web:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py --studi-baru --web
```

Perintah di atas langsung memakai Python milik `.venv`, sehingga aktivasi `source` tidak diperlukan.

## Instalasi dan menjalankan di Windows

Dari CMD atau PowerShell pada folder proyek:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py --studi-baru --web
```

Pemanggilan interpreter langsung ini tidak memerlukan `Activate.ps1`.

## Memasukkan berbagai studi kasus melalui main.py

Dari menu `python main.py`, pilih **10. Masukkan studi kasus baru**. Untuk langsung memasukkan kasus tanpa memuat data contoh tangki, jalankan:

```bash
# Linux
.venv/bin/python main.py --studi-baru

# Windows (CMD/PowerShell)
.\.venv\Scripts\python.exe main.py --studi-baru
```

Isi nama kasus, nama/satuan variabel x dan y, satuan integral, 3–30 pasangan pengamatan, derajat model, titik kalibrasi, target y, x evaluasi, interval Bisection, tebakan Newton, toleransi, batas iterasi, jumlah pias, dan derajat regresi. Angka memakai titik desimal; pasangan x/y dipisahkan spasi. x dan y boleh negatif. Ketik `batal` untuk kembali; data aktif tidak diganti jika input baru dibatalkan atau tidak valid.

Setelah input, pilih metode **1–7**, **8. Jalankan semua metode**, **9. Lihat data/parameter**, **10. Masukkan studi baru**, atau **11. Muat studi JSON**. Pilih **0** untuk kembali/keluar. Mode lama tangki tetap tersedia pada menu awal.

Studi umum memakai **data x/y dan model polinomial kalibrasi**, dengan derajat 0–5. Ini mendukung kasus suhu, pertumbuhan, gerak, penjualan, debit, dan besaran lain yang sesuai dengan bentuk tersebut. Input rumus bebas, fungsi nonpolinomial, ODE, atau optimasi belum tersedia. Setiap metode menjawab pertanyaan berbeda:

| Metode | Pertanyaan |
| --- | --- |
| Bisection / Newton-Raphson | Di mana model y(x) mencapai target y? |
| Eliminasi Gauss | Apa koefisien model dari titik kalibrasi? |
| Interpolasi / regresi | Berapa y pada x evaluasi? |
| Trapesium / Simpson 1/3 | Berapa integral bertanda model sepanjang rentang x? |

Gauss memakai **derajat model + 1** titik kalibrasi. Variabel dinormalisasi menjadi `z = (x − pusat) / skala` untuk mengurangi masalah skala; koefisien dan pembanding ditampilkan dalam basis z. Interpolasi dan regresi memakai seluruh data. Target dapat negatif/nol, dan kegagalan satu metode akar tetap membiarkan metode lain dihitung. Status **Belum konvergen** juga dibedakan dari hasil konvergen.

Pembanding akar berasal dari `numpy.roots`; pembanding Gauss dari `numpy.linalg.solve`; interpolasi/regresi dibandingkan dengan model kalibrasi; integral dibandingkan dengan antiturunan model. Pembanding ini bukan pengukuran lapangan independen. Integral suhu × waktu bukan jumlah kalor; integral tinggi × hari bukan pertambahan tinggi. Gunakan satuan dan interpretasi sesuai kasus. Derajat tinggi juga dapat berosilasi walaupun melewati titik kalibrasi.

Batas studi umum: |x| ≤ 1e6, |y|/|target| ≤ 1e9, x unik, evaluasi/tebakan/interval di dalam rentang data, toleransi 1e-14–1, iterasi 1–1000, pias genap 2–10000, serta derajat regresi 0–min(8, jumlah titik−1).

### Contoh pengisian manual: pertumbuhan tanaman

Jalankan `--studi-baru`, lalu isi seperti berikut. Kolom **Isian** adalah teks yang diketik pada prompt terminal. Tombol Enter menerima nilai bawaan yang ditampilkan di antara kurung siku.

| Prompt | Isian |
| --- | --- |
| Nama studi kasus | `Pertumbuhan tanaman` |
| Nama variabel bebas | `Waktu` |
| Satuan variabel bebas | `hari` |
| Nama variabel terikat | `Tinggi tanaman` |
| Satuan variabel terikat | `cm` |
| Satuan integral | `cm × hari` |
| Jumlah pengamatan | `5` |
| Titik 1 sampai 5, satu pasangan per prompt | `0 3`, lalu `1 5`, `2 7`, `3 9`, `4 11` |
| Derajat model kalibrasi | `2` |
| Nomor titik kalibrasi | `1 3 5` |
| Target y | `9` |
| x evaluasi | `1.5` |
| Batas bawah / batas atas Bisection | `0` / `4` |
| Tebakan awal Newton-Raphson | `2` |
| Toleransi | `0.000001` |
| Maksimum iterasi | `100` |
| Jumlah pias | `10` |
| Derajat regresi | `2` |

Sesudah seluruh input diterima, pilih **8** untuk menjalankan semua metode. Hasil yang diharapkan: akar sekitar **3 hari**, interpolasi/regresi sekitar **6 cm**, dan integral **28 cm × hari**. Integral ini merupakan luas di bawah kurva tinggi terhadap waktu, bukan pertambahan tinggi tanaman.

Pada isian titik, tulis **dua angka dengan spasi**, misalnya `1 5`; pada isian parameter tulis satu angka. Nomor kalibrasi di terminal dimulai dari **1**, sedangkan indeks pada JSON dimulai dari **0**.

### Contoh dan ekspor studi umum

Contoh siap dijalankan:

```bash
.venv/bin/python main.py --studi data/studi_pertumbuhan.json --semua --tanpa-tampilan
.venv/bin/python main.py --studi data/studi_suhu.json --semua --tanpa-grafik
```


Untuk Windows:

```powershell
.\.venv\Scripts\python.exe main.py --studi data\studi_pertumbuhan.json --semua --tanpa-tampilan
.\.venv\Scripts\python.exe main.py --studi data\studi_suhu.json --semua --tanpa-grafik
```

Contoh pertumbuhan memakai `y = 2x + 3`: target 9 cm tercapai pada hari ke-3, hasil evaluasi hari ke-1,5 adalah 6 cm, dan integral 0–4 hari adalah 28 cm × hari. Contoh suhu memakai data negatif dan satuan °C × detik.

Setiap eksekusi menghasilkan folder terpisah pada `hasil/studi_kasus/<nama>-<id>/` agar hasil kasus/run tidak saling menimpa:

- `studi.json`: input dan parameter untuk dimuat ulang dengan `--studi`.
- `pengamatan.csv`: pasangan x/y.
- `hasil_metode.csv`: metode terpilih, hasil, pembanding, satuan, iterasi/pias, galat, dan status.
- `hasil.json`: metadata kasus, model, dan hasil terstruktur.
- `grafik/`: PNG serta galeri HTML jika grafik diaktifkan; label dan satuan mengikuti kasus, termasuk nilai negatif.

Opsi `--output`, `--tanpa-grafik`, dan `--tanpa-tampilan` juga berlaku. Untuk mengisi kasus lalu langsung menjalankan semuanya, gunakan `--studi-baru --semua`. Studi umum tersedia di terminal maupun web. Gunakan `--studi-baru --web` untuk mengisi kasus lalu membukanya di browser, atau `--studi LOKASI/studi.json --web` untuk memilih berkas.

Rincian format JSON dan kompleksitas tersedia pada [panduan studi umum](docs/studi_kasus_umum.md).

## Membuka antarmuka studi kasus di browser

Setelah instalasi, jalankan salah satu perintah berikut:

```bash
# Linux
.venv/bin/python main.py --web
```

```powershell
# Windows (CMD/PowerShell)
.\.venv\Scripts\python.exe main.py --web
```

Setelah menjalankan `--web`, browser akan membuka [http://127.0.0.1:8765](http://127.0.0.1:8765). Jika browser tidak terbuka otomatis, buka alamat tersebut secara manual.

**Biarkan terminal tetap berjalan selama aplikasi digunakan.** Tekan Ctrl+C pada terminal untuk menghentikan server.

Untuk memilih port lain atau menjalankan server tanpa membuka browser otomatis:

```bash
.venv/bin/python main.py --web --port 8766
.venv/bin/python main.py --web --tanpa-tampilan
```

Server hanya mendengarkan pada perangkat lokal (`127.0.0.1`).

## Menampilkan studi kasus baru di web

Cara langsung dari awal:

```bash
# Linux: isi studi baru, lalu browser menampilkan studi tersebut
.venv/bin/python main.py --studi-baru --web
```

```powershell
# Windows (CMD/PowerShell)
.\.venv\Scripts\python.exe main.py --studi-baru --web
```

Berkas contoh juga bisa langsung dibuka:

```bash
.venv/bin/python main.py --studi data/studi_suhu.json --web
```

Jika studi sudah dimasukkan lewat menu terminal, jalankan `main.py --web` di terminal lain. Studi terakhir dibaca dari `hasil/studi_kasus/aktif.json`, bukan selalu dari contoh tangki. Pilihan menu 10/11 dan perhitungan kasus umum memperbarui snapshot ini secara atomik.

Web yang sudah terbuka memeriksa studi terminal setiap sekitar **3 detik**. Ketika input bersih, studi baru diterapkan dan dihitung otomatis. Jika ada input yang belum dihitung atau perhitungan sedang berlangsung, muncul pemberitahuan beserta tombol **Terapkan studi baru**; suntingan tetap dipertahankan sampai tombol dipilih. Tombol **Studi terakhir dari terminal** dapat dipakai untuk memuatnya secara manual.

Di web, pilih **Studi kasus umum (x/y)** untuk menyunting nama variabel, satuan, derajat model, dan data bertanda. Tombol **Muat studi JSON** menerima `studi.json` hasil CLI atau berkas contoh. Header CSV `x,y` didukung. Klik **Hitung dan perbarui hasil** setelah menyunting; hasil, judul, narasi, grafik animasi, dan CSV mengikuti studi aktif.

Input web yang berhasil dihitung disimpan di browser bersama versi studi terminal. Muat ulang halaman mempertahankan input tersebut selama versi terminal belum berubah; studi terminal yang lebih baru mendapat prioritas. Berkas contoh proyek tidak ditimpa.

Jika memakai `--output DIREKTORI` di terminal, gunakan `--output DIREKTORI --web` juga agar keduanya membaca snapshot pada lokasi yang sama. Server tetap lokal; terminal server perlu dibiarkan berjalan.

## Memasukkan data tangki air di browser

1. Edit waktu dan debit pada tabel, atau pilih **Impor CSV**.
2. Gunakan **Tambah baris** atau **Hapus** sesuai jumlah pengamatan.
3. Pilih tiga titik kalibrasi pada rincian model.
4. Sesuaikan parameter. Tombol **Sesuaikan interval dan kalibrasi dengan data** membantu mengisi interval, kalibrasi, target tengah debit, dan waktu evaluasi untuk dataset baru.
5. Klik **Hitung dan perbarui hasil**.
6. Periksa tabel, status tiap metode, narasi, dan grafik sebelum mengekspor.

Waktu menggunakan satuan menit, debit liter/menit, dan volume liter. Waktu diurutkan otomatis saat dihitung. Tombol **Muat contoh tangki** mengembalikan contoh bawaan.

Input terakhir yang berhasil dihitung disimpan pada browser di perangkat yang sama. Berkas contoh pada folder `data/` tidak ditimpa.

Jika input berubah, hasil sebelumnya diberi penanda dan ekspor dinonaktifkan sampai perhitungan baru berhasil. Respons lama juga diabaikan jika input sudah berubah selama proses.

### Format CSV

Gunakan header berikut:

```csv
waktu_menit,debit_liter_per_menit
0,3
1,5
2,7
3,9
4,11
```

Header `waktu,debit` juga didukung. Pemisah koma, titik koma, dan tab dapat digunakan. Untuk desimal koma, gunakan pemisah titik koma, misalnya:

```csv
waktu;debit
0;3,0
1;5,0
2;7,0
```

CSV harus memuat 3–30 waktu yang berbeda, dengan ukuran maksimal 256 KB.

### Contoh pemeriksaan hasil

Untuk dataset pertama di atas, gunakan target debit **9 L/menit**, waktu evaluasi **1,5 menit**, interval akar **[0, 4]**, tebakan awal **2**, derajat regresi **2**, dan **10 pias**.

Modelnya adalah `Q(t) = 2t + 3`. Waktu target sekitar **3 menit**, debit pada menit ke-1,5 sekitar **6 L/menit**, dan integral selama 0–4 menit sebesar **28 liter**. Nilai perhitungan dan CSV harus mengikuti contoh ini, bukan angka dataset bawaan.

### Batas parameter

| Masukan | Ketentuan |
| --- | --- |
| Pengamatan | 3–30 titik; waktu unik dan debit nonnegatif |
| Waktu | 0–1.000.000 menit |
| Debit dan target | 0–1.000.000.000 L/menit |
| Kalibrasi | Tepat tiga titik yang berbeda |
| Waktu evaluasi dan tebakan awal | Di dalam rentang pengamatan |
| Interval akar | Batas bawah < batas atas; di dalam rentang pengamatan |
| Toleransi | 1e-14 sampai 1 |
| Maksimum iterasi | Bilangan bulat 1–1.000 |
| Jumlah pias | Bilangan bulat genap 2–10.000 |
| Derajat regresi | 0 sampai min(8, jumlah titik − 1) |

Jika satu metode akar tidak dapat menghasilkan solusi yang sesuai, status dan alasannya ditampilkan; metode data dan integrasi tetap dihitung. Nilai yang tidak tersedia ditandai **—**, bukan diganti nol.

## Grafik animasi di browser

### Grafik Matplotlib dan grafik web

| Keluaran | Cara membuat | Lokasi / unduhan |
| --- | --- | --- |
| Grafik Matplotlib berupa PNG dan galeri HTML | Jalankan studi umum di terminal, pilih metode atau **8. Jalankan semua metode** | `hasil/studi_kasus/<nama>-<id>/grafik/` |
| Grafik SVG animasi pada web | Buka `--web`, lalu hitung data aktif | Tombol **Unduh SVG** pada setiap grafik |
| Laporan web dalam PDF | Hitung data aktif di web | **Cetak / Simpan PDF** melalui dialog browser |

Mode tangki bawaan menyimpan PNG di `grafik/` pada direktori keluaran. Mode web tidak otomatis membuat PNG Matplotlib. Untuk membuat PNG dari studi aktif yang sedang mengikuti terminal, jalankan dari terminal lain:

```bash
# Linux
.venv/bin/python main.py --studi hasil/studi_kasus/aktif.json --semua --tanpa-tampilan
```

```powershell
# Windows
.\.venv\Scripts\python.exe main.py --studi hasil\studi_kasus\aktif.json --semua --tanpa-tampilan
```

`aktif.json` memuat studi terakhir yang diterima terminal. Suntingan yang hanya dilakukan di form web belum disimpan ke berkas itu. Untuk PNG dari data suntingan web, masukkan perubahan yang sama lewat terminal atau pada konfigurasi studi JSON. Tombol **Unduh SVG** dan ekspor CSV/PDF selalu memakai hasil web aktif.

Nama grafik dan satuannya mengikuti mode studi. Istilah debit/volume pada mode tangki menjadi variabel y/integral pada studi umum; grafik metode yang tidak memiliki hasil valid dapat tidak tersedia.

| Grafik | Isi |
| --- | --- |
| Variabel y / debit | Model kalibrasi, titik input, dan target y |
| Integral / volume | Perkembangan integral bertanda sejak awal rentang x |
| Konvergensi | Riwayat galat metode akar |
| Kalibrasi Gauss | Nilai y kalibrasi dibandingkan dengan hasil Ax |
| Interpolasi | Kurva Lagrange dan seluruh titik input |
| Regresi | Kecenderungan data dan model regresi |
| Variasi pias | Perubahan galat integrasi |
| Toleransi | Perubahan galat terhadap toleransi akar |
| Batas iterasi | Pengaruh maksimum iterasi dan status konvergensi |
| Area integral | Model y(x) serta pias trapesium |

Animasi menggambar seri yang sudah dihitung Python; animasi tidak mengubah nilai tabel. Gunakan **Putar/Jeda**, **Putar ulang**, **Kecepatan**, atau penggeser **Perkembangan**. Gerakkan pointer pada grafik untuk melihat nilai titik dan pilih **Unduh SVG** untuk menyimpan grafik.

Pengaturan pengurangan gerak perangkat dihormati. Saat mencetak, kurva ditampilkan lengkap.

## Ekspor hasil di browser

- **Hasil perhitungan CSV:** hasil tujuh metode, input, pembanding, galat, satuan, iterasi/pias, dan status.
- **Data input CSV:** pengamatan yang dipakai pada hasil aktif.
- **Pengujian data CSV:** pemeriksaan terhadap data dan keluaran aktif.
- **Eksperimen toleransi / iterasi / variasi pias CSV:** tabel eksperimen yang sedang ditampilkan.
- **Semua tabel CSV:** gabungan tabel dengan kolom `tabel` sebagai penanda asal baris.
- **Cetak / Simpan PDF:** membuka dialog cetak browser; pilih Save as PDF.

CSV memakai angka mentah dengan titik desimal, pengutipan sel, dan BOM UTF-8 untuk membantu pembacaan di Excel. Nilai numerik yang tidak tersedia diekspor sebagai sel kosong disertai status/penjelasan.

## Metode dan interpretasi model tangki air

Tujuh metode yang digunakan: Bisection, Newton-Raphson, Eliminasi Gauss dengan partial pivoting, interpolasi Lagrange, regresi polinomial, Trapezoidal, dan Simpson 1/3.

Model debit kuadratik dibentuk dari tiga titik kalibrasi. Interpolasi dan regresi memakai seluruh data. Pembanding interpolasi/regresi adalah model kalibrasi, bukan pengukuran independen. R² tidak menjamin prediksi tepat di luar sampel.

Residual Gauss memeriksa pemenuhan Ax = b. Simpson eksak secara matematis untuk model kuadratik, tetapi pembulatan floating-point tetap dapat muncul. Jika model menjadi negatif di antara pengamatan, sistem memberi catatan bahwa integral matematis belum mewakili volume pengisian fisik yang tervalidasi.

Kecepatan konvergensi dibandingkan melalui iterasi/evaluasi fungsi, bukan benchmark waktu CPU. Galat dibandingkan dalam kelompok masalah dan satuan yang sesuai.

## Mode terminal tangki air dan keluaran laporan

Menu terminal tetap dapat dijalankan:

```bash
.venv/bin/python main.py
```

Perhitungan terpadu dengan data proyek:

```bash
.venv/bin/python main.py --semua
.venv/bin/python main.py --semua --tanpa-tampilan
.venv/bin/python main.py --semua --tanpa-grafik
.venv/bin/python main.py --semua --data data --output keluaran
```

`--data` menerima folder berisi `pengamatan.csv` dan `parameter.json`. `--output` menentukan direktori keluaran mode terminal. Alias `--bab3` dan `--bab4` tetap tersedia untuk kompatibilitas.

Mode terminal tangki air menghasilkan PNG, CSV, JSON, HTML, dan arsip Markdown pada folder keluaran. Mode `--web` menghitung input di memori dan menyediakan ekspor melalui browser.

## Pengujian

Jalankan seluruh pengujian otomatis:

```bash
.venv/bin/python pengujian/jalankan_uji.py
```

Log tersedia pada `hasil/pengujian/unittest.log`. Versi ini telah melewati **85 pengujian** perhitungan, validasi, endpoint HTTP, dan utilitas CSV. Sebelas di antaranya memeriksa studi umum: suhu negatif, pertumbuhan/model kubik, data tidak valid, target tidak tercapai, input terminal melalui subprocess, pemuatan JSON, pembatalan, ekspor per kasus, serta label dan rentang grafik. Pengujian utilitas CSV melalui Node dilewati jika Node tidak tersedia.

Untuk menjalankan lima skenario eksekusi Linux:

```bash
.venv/bin/python main.py --uji-linux
```

Skenarionya meliputi laporan lengkap dari direktori berspasi, mode tanpa grafik, menu interaktif, data tidak ditemukan, dan penutupan stdin/EOF. Lima skenario tersebut telah lulus pada Debian GNU/Linux 13.

Bukti tersedia pada `hasil/pengujian/linux.json`, `linux.csv`, dan `linux.log`. Sidik sumber diperiksa sebelum bukti disebut sesuai revisi aktif; perubahan kode/data menandai bukti **PERLU DIUJI ULANG**. Perbedaan CRLF/LF dinormalisasi. Pengujian ini memeriksa eksekusi CLI/headless, bukan pembukaan browser desktop.

Delapan pengujian tambahan memeriksa penghubung CLI–web, data/satuan studi umum, impor JSON/CSV, revisi snapshot, serta logika JavaScript dengan DOM simulasi dan endpoint HTTP nyata. Uji tersebut memeriksa pergantian kasus, pemuatan ulang, suntingan yang belum dihitung, respons lama, perkembangan animasi, dan ekspor; bukan render visual browser desktop.

Pengujian input web dan contoh CSV hasil tersimpan pada `hasil/pengujian/web.json` serta `hasil/pengujian/csv_input_sendiri.csv`. Animasi/interaksi visual desktop belum diverifikasi end-to-end karena browser jarak jauh tidak dapat menjangkau server loopback dan executable Chromium lokal belum tersedia lengkap. Pengujian DOM simulasi memeriksa logika, bukan tampilan visual.

## Pemecahan masalah

| Gejala | Langkah |
| --- | --- |
| `ensurepip is not available` | Pasang `python3-venv`; jika pesan meminta versi tertentu, misalnya `python3.13-venv`, pasang paket tersebut lalu buat ulang `.venv`. |
| `python: command not found` di Linux | Gunakan `python3` untuk membuat venv dan `.venv/bin/python` untuk menjalankan proyek. |
| `externally-managed-environment` | Jalankan pip melalui `.venv/bin/python -m pip install -r requirements.txt`. |
| Aktivasi PowerShell diblokir | Jalankan `.\.venv\Scripts\python.exe` langsung seperti petunjuk Windows. |
| Browser tidak terbuka | Buka alamat lokal yang dicetak terminal dan pastikan server masih berjalan. |
| Port sudah digunakan | Tambahkan `--port 8766`, lalu buka alamat baru yang dicetak terminal. |
| Form input browser tidak terlihat | Jalankan `main.py --web` dari versi terbaru di `main`; membuka HTML arsip mode terminal hanya menampilkan hasil arsip. |
| Ekspor tidak aktif | Klik **Hitung dan perbarui hasil** setelah menyunting input. |
| Target debit tidak tercapai | Tinjau target, rentang pengamatan, interval akar, dan status metode; hasil metode lain tetap tersedia. |
| Menu 10 / opsi `--studi-baru` belum tersedia | Perbarui proyek dari cabang `main`; pastikan terminal berada pada folder versi terbaru. |
| Web masih menampilkan kasus lama | Setelah pembaruan kode, hentikan dan jalankan ulang server lalu muat ulang halaman. Gunakan **Studi terakhir dari terminal**, atau **Terapkan studi baru** jika ada suntingan tertunda; pastikan `--output` terminal dan server sama. |
| Data suhu atau satuan selain debit dibutuhkan | Gunakan `--studi-baru --web`, muat `studi.json`, atau pilih **Studi kasus umum (x/y)** di form. |
| Tidak ada satu akar yang dapat dihitung | Periksa target, interval dan tebakan awal; lihat status setiap metode. Integral/interpolasi/regresi tetap dapat tersedia. |
| CSV ditolak | Periksa header, pemisah kolom, angka, jumlah baris, dan waktu yang duplikat. |

## Struktur proyek

| Lokasi | Fungsi |
| --- | --- |
| `main.py` | Titik masuk, menu terminal, mode web, dan perhitungan terpadu |
| `studi_kasus.py` | Validasi dan orkestrasi studi x/y umum, memakai algoritma anggota yang sama |
| `antarmuka.py` | HTTP server lokal dan endpoint input/analisis |
| `web/` | Form, CSS, SVG animasi, utilitas CSV, dan orkestrasi input dinamis |
| `akar_spl.py` | Bisection, Newton-Raphson, dan Eliminasi Gauss |
| `kurva_visual.py` | Interpolasi, regresi, serta visualisasi/penyajian hasil |
| `integrasi_galat.py` | Trapezoidal, Simpson 1/3, dan perhitungan galat |
| `data/` | Data dan parameter contoh proyek |
| `grafik/` | Keluaran grafik/HTML mode terminal |
| `hasil/` | Tabel, analisis, dan bukti pengujian mode terminal |
| `pengujian/` | Suite otomatis serta runner pengujian Linux |
| `docs/` | Ketentuan tugas, kontrak fungsi, kompleksitas, dan pembagian peran |
| `laporan/` | Arsip Markdown serta bahan laporan kelompok |
| `notebook/` | Panduan notebook opsional |

Petunjuk lebih rinci: [antarmuka web](web/README.md), [kontrak fungsi](docs/kontrak_fungsi.md), dan [skenario pengujian](pengujian/skenario.md).
