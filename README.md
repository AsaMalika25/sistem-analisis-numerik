# Sistem Analisis Studi Kasus

Aplikasi komputasi numerik untuk studi kasus yang diisi pengguna. `main.py` langsung meminta data, lalu menampilkan menu metode. Data tangki air tidak dimuat otomatis.

## Mulai cepat setelah instalasi

**Linux:**

```bash
.venv/bin/python main.py
```

**Windows, CMD atau PowerShell:**

```powershell
.\.venv\Scripts\python.exe main.py
```

Perintah ini langsung meminta studi kasus. Setelah input valid, pilih nomor metode; **8** menjalankan semuanya. Grafik dibuka dalam jendela Matplotlib. Tidak perlu memilih menu tangki atau menjalankan `--web` untuk alur utama.

## Menjalankan program

**Linux, Debian/Ubuntu desktop:**

```bash
sudo apt update
sudo apt install python3-venv python3-tk
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

**Windows, CMD atau PowerShell:**

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Jalankan dari folder proyek. Python 3.10+, NumPy dan Matplotlib diperlukan. Jendela grafik memakai Tk; aktifkan komponen **Tcl/Tk and IDLE** pada instalasi Python Windows. Interpreter langsung dari `.venv` tidak memerlukan aktivasi PowerShell atau `source`.

## Alur input studi kasus

1. Jalankan `main.py` tanpa opsi.
2. Isi nama studi, nama variabel x/y, satuan, dan 3–30 pasangan pengamatan.
3. Isi model kalibrasi, titik kalibrasi, target y, x evaluasi, interval akar, tebakan Newton, toleransi, iterasi, pias, dan derajat regresi.
4. Setelah input valid, pilih metode pada menu.
5. Lihat hasil di terminal dan grafik pada jendela Matplotlib. Tutup jendela untuk kembali ke menu.

Identitas dan data pengamatan wajib diisi sendiri. Pasangan x/y dipisahkan spasi; gunakan titik desimal. Nilai negatif diperbolehkan, tetapi x harus unik. Enter menerima nilai parameter yang dicetak sebagai pilihan awal. Ketik `batal` untuk membatalkan isian; Ctrl+C menutup program.

| Menu | Fungsi |
| --- | --- |
| 1 | Bisection: mencari x ketika model mencapai target y |
| 2 | Newton-Raphson: pencarian akar dengan turunan |
| 3 | Eliminasi Gauss: menentukan koefisien model kalibrasi |
| 4 | Interpolasi Lagrange pada x evaluasi |
| 5 | Regresi polinomial seluruh pengamatan |
| 6 | Integral Trapezoidal |
| 7 | Integral Simpson 1/3 |
| 8 | Jalankan ketujuh metode |
| 9 | Lihat data dan parameter |
| 10 | Masukkan studi baru |
| 11 | Muat studi JSON sendiri |
| 0 | Keluar |

Terdapat **tujuh metode numerik**. `hitung_galat()` dan fungsi grafik merupakan pendukung. Tiap metode menjawab pertanyaan berbeda dalam kasus yang sama. Input baru mengganti studi aktif hanya setelah validasi berhasil; pembatalan tidak menimpa studi sebelumnya.

## Pilihan perintah

| Opsi | Perilaku |
| --- | --- |
| Tanpa opsi | Isi studi baru, lalu masuk ke menu metode |
| `--semua` | Isi studi baru, lalu jalankan tujuh metode sekaligus |
| `--studi LOKASI/studi.json` | Muat studi sendiri, lalu masuk ke menu metode |
| `--studi LOKASI/studi.json --semua` | Hitung ketujuh metode dari JSON tersebut |
| `--tanpa-tampilan` | Buat PNG tanpa membuka jendela grafik |
| `--tanpa-grafik` | Hitung dan ekspor data tanpa membuat PNG |
| `--output DIREKTORI` | Tentukan folder keluaran |
| `--web` | Buka antarmuka web opsional |
| `--studi-baru --web` | Isi studi lewat terminal, kemudian buka di web |

Untuk langsung mengisi kasus dan menghitung seluruh metode:

```bash
# Linux
.venv/bin/python main.py --semua
```

```powershell
# Windows
.\.venv\Scripts\python.exe main.py --semua
```

## Grafik Matplotlib dari terminal

Program membuka **jendela Matplotlib/Tk** tanpa browser. Tab menampilkan PNG Matplotlib hasil perhitungan aktif dan toolbar zoom/simpan; hanya gambar tab aktif yang dimuat. Terminal dipakai untuk input dan hasil teks, bukan untuk menyisipkan gambar ke dalam teks CMD/PowerShell.

Grafik mencakup akar, konvergensi, Gauss, interpolasi, regresi, dan area integral. Jika semua metode berhasil, terdapat sembilan PNG: tujuh grafik metode dan dua riwayat konvergensi. Grafik metode yang gagal dihitung dilewati dengan pesan penjelasan.

```bash
# Simpan grafik tanpa membuka jendela
.venv/bin/python main.py --tanpa-tampilan

# Hitung tanpa membuat grafik
.venv/bin/python main.py --tanpa-grafik
```

Pada Linux tanpa layar GUI, PNG tetap disimpan dan lokasinya dicetak. Tidak ada browser pengganti otomatis. Galeri HTML cadangan juga disimpan dan dapat dibuka secara manual. Pada Debian/Ubuntu, pasang paket `python3-tk` agar jendela tersedia pada sesi desktop.

### Memeriksa dukungan jendela grafik

Jika jendela tidak terbuka, periksa Tk dengan interpreter yang sama:

```bash
# Linux
.venv/bin/python -m tkinter
```

```powershell
# Windows
.\.venv\Scripts\python.exe -m tkinter
```

Perintah ini seharusnya membuka jendela uji Tk pada sesi desktop. Tutup jendela uji sebelum menjalankan analisis. Jika Tk belum tersedia, pasang `python3-tk` pada Debian/Ubuntu atau komponen Tcl/Tk pada Python Windows. Terminal SSH/server tanpa layar tetap memakai keluaran PNG.

## Keluaran dan pemuatan ulang

Setiap eksekusi metode membuat folder `hasil/studi_kasus/<nama>-<id>/`:

| Berkas | Isi |
| --- | --- |
| `studi.json` | Identitas, pengamatan, dan parameter untuk digunakan ulang |
| `pengamatan.csv` | Pasangan x/y aktif |
| `hasil_metode.csv` | Hasil, pembanding, galat, satuan, iterasi/pias, status, dan pesan |
| `hasil.json` | Metadata model dan hasil terstruktur |
| `grafik/*.png` | Grafik Matplotlib |
| `grafik/index.html` | Galeri cadangan yang tidak dibuka otomatis |

```bash
# Memakai JSON studi sendiri
.venv/bin/python main.py --studi LOKASI/studi.json

# Langsung jalankan seluruh metode pada studi tersebut
.venv/bin/python main.py --studi LOKASI/studi.json --semua
```

`--semua` tanpa `--studi` tetap meminta input terlebih dahulu. `--studi-baru` masih diterima sebagai alias alur standar. `--output DIREKTORI` mengatur folder keluaran. Pada Windows, ganti `.venv/bin/python` dengan `.\.venv\Scripts\python.exe`.

Snapshot `hasil/studi_kasus/aktif.json` berisi studi terakhir dari terminal. Berkas contoh dan keluaran lama pada `data/`, `grafik/`, `hasil/`, serta templat `laporan/` telah dibersihkan dari repositori. Data acuan pengujian ditempatkan di `pengujian/fixtures/` dan tidak dimuat otomatis oleh aplikasi. Empat log/bukti pengujian terbaru tetap tersedia di `hasil/pengujian/`.

## Web opsional tanpa data contoh

```bash
# Buka web; gunakan studi pengguna terakhir bila ada
.venv/bin/python main.py --web

# Isi studi di terminal lalu buka kasus itu di web
.venv/bin/python main.py --studi-baru --web

# Buka studi JSON sendiri di web
.venv/bin/python main.py --studi LOKASI/studi.json --web
```

Jika belum ada studi pengguna atau input tersimpan yang valid, web menampilkan **form kosong**. Tidak ada pilihan maupun tombol contoh tangki. Isi nama studi, nama besaran, satuan, pengamatan, dan parameter, lalu klik **Hitung dan perbarui hasil**. Gunakan **Studi baru (kosong)** untuk memulai kasus berikutnya.

**Muat studi JSON** memuat konfigurasi pengguna. **Impor CSV** menerima header `x,y`, dengan pemisah koma, titik koma atau tab; ukuran maksimal 256 KB. Desimal koma dapat digunakan bersama pemisah titik koma. Identitas/satuan CSV mengikuti form.

Alamat standar adalah [http://127.0.0.1:8765](http://127.0.0.1:8765). Biarkan terminal server berjalan; Ctrl+C menghentikannya. `--port 8766` mengganti port. `--tanpa-tampilan` pada mode web mencegah pembukaan browser otomatis.

### Sinkronisasi dan hasil web

Web memeriksa snapshot terminal sekitar setiap 3 detik. Studi baru diterapkan otomatis jika form bersih. Jika ada suntingan atau perhitungan tertunda, pilih **Terapkan studi baru**. Tombol **Studi terakhir dari terminal** dapat digunakan secara manual. Server dan terminal perlu memakai direktori `--output` yang sama.

Input web disimpan pada browser bersama revisi studi terminal. Muat ulang mempertahankannya selama revisi sama. Input berubah menandai hasil lama dan menonaktifkan ekspor sampai dihitung ulang; respons lama tidak mengganti input baru.

Judul, label, satuan, tabel, narasi, grafik, dan CSV mengikuti studi aktif. Web menyediakan hingga sepuluh grafik SVG animasi dengan putar/jeda, ulang, kecepatan, penggeser, pengurangan gerak, serta unduhan SVG. Cetak menampilkan kurva lengkap.

Ekspor CSV tersedia per tabel atau semua tabel (kolom `tabel` menunjukkan asal baris). CSV memakai angka mentah, pengutipan sel, dan BOM UTF-8. Hasil tidak tersedia menjadi sel kosong disertai status, bukan nol. PDF disimpan melalui dialog cetak browser.

Suntingan web belum menimpa `aktif.json` milik terminal. Grafik web berupa SVG; PNG Matplotlib dibuat melalui eksekusi studi pada terminal.

## Model dan batas perhitungan

Studi menggunakan tabel x/y serta polinomial kalibrasi, bukan input rumus bebas. Gauss memakai derajat model + 1 titik. Normalisasi `z = (x − pusat) / skala` mengurangi masalah skala; koefisien ditampilkan dalam basis z. Interpolasi dan regresi memakai seluruh pengamatan.

| Parameter | Batas |
| --- | --- |
| Pengamatan | 3–30 titik; x unik; angka hingga |
| Nilai mutlak x | Maksimal 1e6 |
| Nilai mutlak y/target | Maksimal 1e9 |
| Derajat model | 0–min(5, jumlah titik−1) |
| Kalibrasi | Derajat model + 1 titik berbeda |
| Evaluasi dan tebakan awal | Di dalam rentang data |
| Interval akar | Meningkat dan berada dalam rentang data |
| Toleransi | 1e-14–1 |
| Iterasi | Bilangan bulat 1–1000 |
| Pias | Bilangan bulat genap 2–10000 |
| Derajat regresi | 0–min(8, jumlah titik−1) |

Pembanding akar berasal dari `numpy.roots`, Gauss dari `numpy.linalg.solve`, interpolasi/regresi dari model kalibrasi, dan integral dari antiturunan model. Ini bukan pengukuran lapangan independen. Galat relatif terhadap pembanding nol tidak terdefinisi.

Integral bertanda memakai satuan y × x; misalnya, integral suhu terhadap waktu bukan jumlah kalor. R² tinggi tidak menjamin prediksi di luar sampel. Polinomial derajat tinggi dapat berosilasi. Kegagalan metode akar tidak menghentikan metode lain. Konvergensi dibandingkan melalui iterasi/evaluasi fungsi, bukan benchmark CPU.

## Memperbarui proyek

Hentikan program/server lama, lalu jalankan dari folder repositori:

```bash
git switch main
git pull --ff-only origin main
```

Jalankan kembali `main.py`. Jika memakai web, restart server dan muat ulang halaman. Proyek dari ZIP perlu diunduh ulang dari cabang `main` dan diekstrak ke folder baru. Buat `.venv` pada perangkat masing-masing.

## Pengujian

```bash
.venv/bin/python pengujian/jalankan_uji.py
.venv/bin/python main.py --uji-linux
```

Revisi ini telah melewati **95 pengujian otomatis** dan **5 uji eksekusi Linux**. Perubahan README saja tidak mengubah hasil perhitungan maupun sidik sumber pengujian.

Suite memeriksa matematika inti, input langsung, batas data, pembatalan, studi baru, CSV/JSON, grafik, pemanggilan GUI, fallback headless, endpoint, dan logika JavaScript dengan DOM simulasi. Node hanya diperlukan untuk sebagian pengujian.

Lima uji Linux menjalankan studi melalui JSON dan stdin dari folder lain, mode tanpa grafik, menu setelah input, berkas hilang, dan EOF. Log suite berada di `hasil/pengujian/unittest.log`; bukti Linux berada di `hasil/pengujian/linux.json`, `hasil/pengujian/linux.csv`, dan `hasil/pengujian/linux.log`. Sidik sumber mendeteksi bukti yang perlu diuji ulang.

Jendela desktop asli dan render browser belum diverifikasi end-to-end pada lingkungan tanpa layar. Pengujian widget GUI memakai mock, sedangkan Figure, proses clear/draw, dan pembacaan PNG Matplotlib pada uji regresi dijalankan nyata. Uji tersebut mencakup pergantian tab berulang, callback tertunda, penutupan jendela, serta gambar rusak. Pembuatan PNG dan eksekusi CLI juga diuji secara nyata.

## Pemecahan masalah

| Gejala | Langkah |
| --- | --- |
| `ensurepip is not available` | Pasang paket `python3-venv` sesuai versi Python, lalu buat ulang venv. |
| `externally-managed-environment` | Gunakan pip milik `.venv`, bukan Python sistem. |
| Aktivasi PowerShell diblokir | Panggil `.\.venv\Scripts\python.exe` langsung. |
| Tab grafik kosong dengan `invalid command name ...navigationtoolbar2tk...` | Perbarui dari `main`, tutup program lama, lalu jalankan ulang. Perbaikan mengatur ulang pelepasan canvas/toolbar saat berganti tab. |
| Grafik tidak terbuka | Pastikan sesi desktop tersedia dan Tk terpasang. PNG tetap tersimpan. |
| Hanya hasil teks | Jangan memakai `--tanpa-grafik`; `--tanpa-tampilan` menyimpan gambar tanpa membuka jendela. |
| Target tidak memiliki akar | Periksa target, interval, turunan, dan tebakan; lihat status tiap metode. |
| Web memakai data lama | Periksa tombol penerapan studi dan lokasi `--output`; restart server setelah pembaruan kode. |
| Ekspor web tidak aktif | Hitung ulang setelah menyunting input. |

## Modul

| Lokasi | Fungsi |
| --- | --- |
| `main.py` | Input studi dan menu Anggota 1 |
| `akar_spl.py` | Bisection, Newton-Raphson, Gauss |
| `kurva_visual.py` | Interpolasi, regresi, Matplotlib dan jendela grafik |
| `integrasi_galat.py` | Trapezoidal, Simpson 1/3, galat |
| `studi_kasus.py` | Validasi, model umum, snapshot aktif |
| `antarmuka.py`, `web/` | Form web opsional dan SVG |
| `pengujian/` | Suite serta runner Linux |

Panduan lanjutan: [format studi dan kompleksitas](docs/studi_kasus_umum.md), [web](web/README.md), dan [kontrak fungsi](docs/kontrak_fungsi.md).
