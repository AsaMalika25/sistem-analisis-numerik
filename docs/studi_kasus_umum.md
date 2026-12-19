# Studi kasus umum pada main.py

`main.py` menyediakan input terminal untuk berbagai data x/y. Jalankan `python main.py` untuk langsung mengisi studi. Menu 10
digunakan untuk mengganti studi aktif setelah masuk ke menu metode. Algoritma tetap berada pada modul
anggota: akar/Gauss di `akar_spl.py`, interpolasi/regresi/grafik di
`kurva_visual.py`, dan integral/galat di `integrasi_galat.py`.
`studi_kasus.py` memvalidasi dan menghubungkan data umum dengan algoritma itu.

## Alur dan model

1. Isi identitas, besaran, satuan, serta 3–30 titik x/y dengan x unik.
2. Pilih derajat model 0–5 dan sebanyak derajat + 1 titik kalibrasi.
3. Isi target, evaluasi, interval akar, tebakan, toleransi, iterasi, pias, dan regresi.
4. Pilih metode individual atau jalankan tujuh metode bersama.
5. Periksa status, pembanding, galat, grafik, dan satuan sebelum memakai hasil.

Nilai x/y bertanda diperbolehkan, misalnya waktu relatif dan suhu negatif.
Semua angka harus hingga. Input salah pada isian angka/titik diminta ulang.
Ketik `batal` pada isian untuk kembali. Studi aktif baru diganti setelah
validasi lengkap berhasil. EOF/Ctrl+C menutup aplikasi tanpa traceback.

Kasus bukan rumus bebas: model adalah polinomial kalibrasi berdasarkan tabel.
Untuk fungsi nonpolinomial, masukkan sampel data dan pahami bahwa hasil akar
dan integral berlaku untuk model kalibrasi tersebut, bukan otomatis fungsi asli.

Kalibrasi memakai `z = (x − pusat) / skala`, dengan pusat tengah rentang dan
skala setengah panjang rentang. Matriks Vandermonde dalam z diselesaikan dengan
Eliminasi Gauss. Koefisien berurutan dari pangkat tertinggi sampai konstanta.
Regresi juga memakai z; interpolasi tetap memakai pasangan x/y input.

Pembanding `numpy.roots` adalah perhitungan numerik lain, bukan nilai eksak.
Jika ada beberapa akar, pendekatan dibandingkan dengan akar model terdekat.
Jika model identik dengan target, tidak ada satu akar pembanding unik.
Interval tanpa perubahan tanda, turunan nol, dan akar di luar rentang data
ditampilkan sebagai hasil tidak tersedia. Metode lain tetap dijalankan.
Status belum konvergen tetap dicatat, bukan disamakan dengan berhasil konvergen.

Integral dihitung pada seluruh rentang pengamatan, memiliki tanda, dan memakai
satuan y × x. Integral tinggi tanaman terhadap hari bukan pertambahan tinggi;
integral suhu terhadap waktu bukan jumlah kalor. Tidak ada validasi fisik otomatis.

## Berkas JSON

Data acuan internal berada di `pengujian/fixtures/`. Untuk penggunaan aplikasi,
isi studi sendiri atau muat `studi.json` hasil eksekusi sebelumnya.
Setiap run mengekspor `studi.json` yang bisa langsung dimuat ulang:

```bash
python main.py --studi hasil/studi_kasus/NAMA-ID/studi.json --semua --tanpa-tampilan
```

| Kolom | Isi |
| --- | --- |
| `versi` | 1 |
| `nama`, `label_x`, `satuan_x`, `label_y`, `satuan_y`, `satuan_integral` | Teks 1–120 karakter |
| `x`, `y` | Dua daftar berukuran sama; 3–30 titik; x unik; nilai hingga |
| `derajat_model` | Bilangan bulat 0–min(5, jumlah titik−1) |
| `kalibrasi` | Indeks **mulai dari 0** pada urutan daftar x/y JSON; panjang derajat + 1; tidak berulang |
| `target` | y yang ingin dicapai model; dapat negatif atau nol |
| `evaluasi` | x evaluasi interpolasi dan regresi |
| `batas_bawah`, `batas_atas` | Interval Bisection meningkat dalam rentang data |
| `tebakan_awal` | x awal Newton dalam rentang data |
| `toleransi` | 1e-14–1 |
| `maksimum_iterasi` | Bilangan bulat 1–1000 |
| `pias` | Bilangan bulat genap 2–10000 |
| `derajat_regresi` | Bilangan bulat 0–min(8, jumlah titik−1) |

Batas |x| = 1e6 dan |y|/|target| = 1e9. Berkas JSON dibatasi 256 KB.
Wizard mengurutkan titik sebelum menampilkan nomor kalibrasi **mulai dari 1**;
nomor tersebut dikonversi ke indeks JSON. JSON yang dimuat ulang mempertahankan
pasangan titik/kalibrasinya, termasuk ketika urutan x tidak meningkat.

`studi.json` memuat input, `hasil.json` memuat model/hasil, dan `pengamatan.csv`
memuat data. `hasil_metode.csv` mencantumkan kasus, hasil, pembanding, galat,
satuan, status, dan iterasi/pias. Nilai tidak tersedia menjadi null di JSON dan
sel kosong di CSV. Galat relatif terhadap pembanding nol juga tidak terdefinisi.
Setiap run memakai folder baru, sehingga ekspor kasus berbeda tidak tertimpa.

## Kompleksitas

Dengan N titik, d derajat kalibrasi, r derajat regresi, I iterasi akar, P pias,
dan G titik grafik:

| Operasi | Waktu | Ruang |
| --- | --- | --- |
| Validasi/pengurutan wizard | O(N log N) | O(N + d²) termasuk matriks |
| Gauss kalibrasi | O((d+1)³) | O((d+1)²) |
| Bisection / Newton | O(I d), termasuk evaluasi model | O(I) riwayat |
| Interpolasi langsung | O(N²) per evaluasi; O(G N²) pada grafik | O(N + G) |
| Regresi least squares | O(N (r+1)² + (r+1)³) | O(N (r+1)) |
| Integral komposit | O(P d) | O(P) |

Derajat 0 tetap memerlukan waktu konstan per evaluasi. Tabel kompleksitas akar
belum memasukkan pencarian pembanding polynomial roots, yang memerlukan
O((d+1)³) waktu dan O((d+1)²) ruang secara umum.

## Pengujian penting

- Suhu dengan x/y negatif: tujuh metode, akar 1 detik, evaluasi 1 °C, integral 0.
- Pertumbuhan dan model kubik: hasil integral sesuai antiturunan model.
- Dua akar/turunan nol dan target konstan tak tercapai: akar gagal tanpa
  menghentikan interpolasi, regresi, dan integrasi.
- Titik duplikat, NaN/Infinity, pias ganjil, kalibrasi berulang, dan parameter
  di luar batas: ditolak sebelum studi aktif diganti.
- Subprocess terminal: input manual, permintaan ulang input salah, muat JSON,
  pembatalan, label grafik bertanda, serta CSV per run yang sesuai data.

Jalankan `python -m unittest pengujian.test_studi_umum -v` atau suite lengkap
`python pengujian/jalankan_uji.py`. Grafik studi umum memakai PNG Matplotlib dengan jendela desktop/Tk dari terminal; HTML disimpan sebagai galeri cadangan;
animasi browser `--web` juga dapat memakai studi umum. Tanpa studi pengguna, web dimulai dengan form kosong, tanpa data contoh.

## Penghubung dengan web

Gunakan `python main.py --studi-baru --web` untuk mengisi studi lewat terminal lalu
membukanya di browser. `python main.py --studi LOKASI/studi.json --web` memilih
JSON tertentu. Tanpa pilihan itu, `--web` memuat snapshot studi terakhir jika ada.

Studi umum yang diterima menu atau dijalankan memperbarui
`hasil/studi_kasus/aktif.json` dengan penulisan sementara dan penggantian atomik.
Server menyajikan payload valid melalui `/api/study`, dengan SHA-256 sebagai revisi.
Web memeriksa revisi sekitar setiap 3 detik dan menghitung ulang kasus baru.
Jika form sedang disunting atau perhitungan berlangsung, studi ditawarkan melalui
tombol penerapan agar draft tetap ada. Respons lama tidak boleh mengganti input baru.

Server dan CLI harus memakai direktori `--output` yang sama. Hasil ekspor dan
Matplotlib CLI tetap tersedia di folder per run; mode web menyediakan grafik SVG
animasi dan CSV/PDF dari hasil aktif. Impor JSON dan mode studi umum tersedia
langsung di form, termasuk nama/satuan besaran dan titik kalibrasi sesuai derajat.
