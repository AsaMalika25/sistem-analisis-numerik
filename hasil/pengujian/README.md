# Log pengujian aktual

`unittest.log` dihasilkan oleh `python pengujian/jalankan_uji.py`. Log berisi waktu WIB, versi Python/NumPy/Matplotlib, sistem operasi, seluruh nama pengujian dan status aktual. Eksekusi ulang mengganti log ini.

Suite mencakup nilai acuan PDF, kondisi batas algoritma, ekspor, pemulihan menu dari masukan salah, matriks manual, eksekusi dari folder lain dan tujuh PNG. Pemeriksaan gambar otomatis mencakup dimensi, isi citra dan figur yang ditutup; keterbacaan grafik konvergensi dan integrasi juga diperiksa secara visual. Uji otomatis ini dijalankan pada Linux, bukan terminal Windows pengguna.

Pengujian tampilan mencakup: pembukaan URI halaman melalui browser bawaan (mock), galeri tujuh gambar, kegagalan browser dengan tautan manual, nama berkas berspasi/HTML escaping, menu individual, integral interval nol, serta mode tanpa grafik dan tanpa tampilan.

## Bukti untuk bagian 3.3

`bab3_skenario.csv` dan `bab3_skenario.json` dihasilkan setiap menjalankan menu 8 atau `--bab3`. Sebanyak 22 skenario menjalankan fungsi algoritma secara langsung; bukti memuat masukan, harapan, keluaran aktual, status, waktu WIB dan lingkungan eksekusi. Ini berbeda dari jumlah test suite unittest, yang menguji kode dan integrasi sistem secara lebih luas.

Nilai normal pembanding memakai fixture tetap PDF. Skenario batas meliputi interval tanpa perubahan tanda, akar di ujung, turunan nol, singularitas/dimensi matriks, titik duplikat/tidak sesuai, derajat regresi tidak valid, pias nol/ganjil/pecahan, pembanding galat nol, iterasi belum konvergen, nilai NaN dan interval nol.
