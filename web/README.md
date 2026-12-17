# Input data dan grafik animasi

Jalankan dari akar repositori:

```bash
.venv/bin/python main.py --web
```

Windows menggunakan `.venv\Scripts\python.exe main.py --web`. Browser membuka `http://127.0.0.1:8765`; terminal harus tetap berjalan. Ctrl+C menghentikan server. Port dapat dipilih dengan `--port 8766`; `--tanpa-tampilan` menjalankan server tanpa membuka browser otomatis.

## Alur penggunaan

1. Edit 3–30 baris waktu/debit atau impor CSV. Data contoh dapat dimuat kembali melalui tombol yang diberi label khusus.
2. Pilih tiga titik kalibrasi. Tombol penyesuaian mengisi interval, titik kalibrasi, target tengah debit dan waktu evaluasi berdasarkan data baru; parameter tetap dapat disunting.
3. Klik Hitung dan perbarui hasil. Seluruh hasil, perbandingan, pemeriksaan data, narasi, grafik dan ekspor berasal dari respons perhitungan aktif.
4. Unduh CSV tiap tabel atau semua tabel, unduh SVG tiap grafik, atau cetak/simpan PDF melalui browser.

Nilai yang gagal dihitung tidak diubah menjadi nol. Target tanpa akar dapat membuat metode akar tidak tersedia, sementara regresi, interpolasi dan integral tetap disajikan. Model yang menjadi negatif di antara pengamatan diberi catatan bahwa integral matematis belum merupakan volume pengisian fisik tervalidasi. R² konstan/galat relatif dengan pembanding nol ditampilkan tidak terdefinisi.

## CSV

Header yang dianjurkan:

```csv
waktu_menit,debit_liter_per_menit
0,3
1,5
2,7
3,9
4,11
```

Pemisah koma, titik koma, tab dan BOM UTF-8 didukung. Angka desimal koma dapat dipakai pada berkas dengan pemisah titik koma. CSV hasil memakai angka mentah (titik desimal), pengutipan RFC-style dan BOM agar mudah dibuka di Excel. Semua tabel merupakan satu CSV persegi panjang dengan kolom `tabel` untuk menandai asal baris. Baris yang tidak memiliki hasil numerik mempunyai sel kosong dan status/penjelasan, bukan angka nol.

## Animasi dan keadaan hasil

Sepuluh grafik SVG menampilkan pertumbuhan debit, perkembangan volume, konvergensi, kalibrasi Gauss, interpolasi, regresi, galat pias, toleransi, batas iterasi dan area integral. Data kurva dihitung Python; JavaScript mengatur penggambaran bertahap dengan requestAnimationFrame. Tersedia putar/jeda, ulang, kecepatan, penggeser perkembangan, nilai titik saat pointer bergerak dan unduhan SVG.

Animasi menghormati prefers-reduced-motion; cetak menampilkan kurva lengkap. Input yang berubah menandai hasil lama dan menonaktifkan ekspor sampai perhitungan berhasil diperbarui. Respons permintaan lama diabaikan jika input sudah berubah. Input terakhir yang berhasil dihitung disimpan hanya pada localStorage browser untuk dimuat ulang di perangkat itu. Berkas contoh proyek tidak ditimpa.

## Struktur dan pengujian

- `antarmuka.py`: HTTP server lokal stdlib, aset yang diizinkan, endpoint default/import/analyze dan bukti Linux.
- `analisis.py`: validasi payload serta orkestrasi tujuh metode dari modul Python inti.
- `index.html`, `style.css`, `app.js`: form, tabel/narasi dan penggambaran SVG.
- `ekspor.js`: utilitas CSV yang juga diuji melalui Node bila tersedia. Node tidak diperlukan untuk menjalankan aplikasi.

Server hanya mendengarkan loopback. Ukuran permintaan maksimal 256 KB, jumlah pias maksimal 10.000, iterasi maksimal 1.000 dan derajat regresi maksimal min(8,n−1). Satu perhitungan dilayani pada satu waktu; endpoint menolak origin asing dan tidak mengevaluasi ekspresi kode pengguna. Hasil dihitung di memori; ekspor dilakukan dari snapshot respons aktif.

Pengujian mencakup nilai acuan, data linear/menurun/rentang waktu lain, dua akar, target nol/tidak tercapai, data konstan, CSV, validasi, endpoint, isolasi data contoh dan ekspor CSV aktual. Sintaks JavaScript diperiksa dengan Node. Browser pengujian jarak jauh tidak dapat mengakses server loopback lingkungan kerja, sehingga interaksi visual/animasi desktop belum diverifikasi secara end-to-end di browser.
