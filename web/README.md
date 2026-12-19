# Web untuk studi pengguna

Mode web bersifat opsional. Alur standar `python main.py` meminta studi lalu membuka menu metode dan jendela grafik Matplotlib.

```bash
.venv/bin/python main.py --web
.venv/bin/python main.py --studi-baru --web
.venv/bin/python main.py --studi LOKASI/studi.json --web
```

Windows memakai `.\.venv\Scripts\python.exe`. Browser membuka `http://127.0.0.1:8765`; terminal server perlu tetap berjalan. Ctrl+C menghentikan server, `--port` mengganti port, dan `--tanpa-tampilan` mencegah browser dibuka otomatis.

## Input tanpa contoh bawaan

Jika belum ada studi pengguna atau input tersimpan yang valid, form kosong ditampilkan. Tidak ada pilihan studi tangki maupun tombol contoh. Isi nama studi, nama/satuan x/y, satuan integral, 3–30 titik unik, derajat kalibrasi dan parameter. Nilai negatif didukung.

Klik **Hitung dan perbarui hasil**. Seluruh label, hasil, narasi, grafik dan ekspor mengikuti respons perhitungan aktif. **Studi baru (kosong)** membersihkan form. **Muat studi JSON** menerima konfigurasi pengguna; **Impor CSV** menerima `x,y`, pemisah koma/titik koma/tab, dan ukuran maksimal 256 KB.

Kalibrasi memakai derajat model + 1 titik. Model berderajat 0–5; regresi sampai min(8,n−1). Interpolasi dan regresi memakai seluruh pengamatan. Integral bertanda bersatuan y × x, bukan otomatis volume air.

## Studi dari terminal

Menu input dan perhitungan memperbarui `hasil/studi_kasus/aktif.json` secara atomik. Endpoint `/api/study` memberi konfigurasi valid dan revisinya. Web memeriksa perubahan sekitar setiap 3 detik. Gunakan `--output` yang sama pada terminal dan server.

Studi baru diterapkan otomatis jika form bersih. Jika ada suntingan atau perhitungan tertunda, pilih **Terapkan studi baru**. **Studi terakhir dari terminal** dapat dipakai secara manual. Respons lama tidak mengganti input baru.

Input berhasil disimpan pada localStorage bersama revisi terminal. Muat ulang memakai input tersebut jika revisi sama; snapshot terminal baru mendapat prioritas. Data lama dari mode contoh tangki tidak dipulihkan otomatis.

## Grafik dan ekspor

Web menampilkan hingga sepuluh grafik SVG animasi: model, integral kumulatif, konvergensi, Gauss, interpolasi, regresi, pias, toleransi, batas iterasi dan area integral. Tersedia putar/jeda, ulang, kecepatan, penggeser, nilai titik dan unduhan SVG. Pengaturan pengurangan gerak dihormati; saat cetak kurva ditampilkan lengkap.

PNG Matplotlib dan jendela desktop dibuat pada mode terminal. Web menyediakan SVG serta CSV/PDF melalui browser. Suntingan web belum menimpa snapshot terminal; hasil perhitungan web tetap tersimpan di memori/browser.

CSV memakai angka mentah, pengutipan sel dan BOM UTF-8. Semua tabel menambahkan kolom `tabel`. Hasil numerik tak tersedia diekspor kosong dengan status; pembanding nol tidak mempunyai galat relatif. Input berubah menonaktifkan ekspor sampai dihitung ulang.

## Implementasi dan verifikasi

- `antarmuka.py`: server lokal stdlib, endpoint studi/impor/analisis/bukti Linux.
- `analisis.py` dan `studi.py`: validasi dan adapter algoritma inti.
- `app.js`, `index.html`, `style.css`: form kosong, tabel, sinkronisasi dan SVG.
- `ekspor.js`: CSV, juga diuji dengan Node bila tersedia.

Server loopback membatasi ukuran permintaan 256 KB, iterasi 1000 dan pias 10000. Satu perhitungan dijalankan setiap saat; origin asing ditolak. Ekspresi kode pengguna tidak dievaluasi.

Endpoint, data, CSV dan logika JS produksi diuji dengan HTTP nyata dan DOM simulasi. Ini bukan verifikasi render/interaksi desktop browser end-to-end.
