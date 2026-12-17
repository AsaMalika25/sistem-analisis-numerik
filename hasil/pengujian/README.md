# Log pengujian aktual

`unittest.log` dihasilkan oleh `python pengujian/jalankan_uji.py`. Log berisi waktu WIB, versi Python/NumPy/Matplotlib, sistem operasi, seluruh nama pengujian dan status aktual. Eksekusi ulang mengganti log ini.

Suite mencakup nilai acuan PDF, kondisi batas algoritma, ekspor, pemulihan menu dari masukan salah, matriks manual, eksekusi dari folder lain dan tujuh PNG. Pemeriksaan gambar otomatis mencakup dimensi, isi citra dan figur yang ditutup; keterbacaan grafik konvergensi dan integrasi juga diperiksa secara visual. Uji otomatis ini dijalankan pada Linux, bukan terminal Windows pengguna.

Pengujian tampilan mencakup: pembukaan URI halaman melalui browser bawaan (mock), galeri tujuh gambar, kegagalan browser dengan tautan manual, nama berkas berspasi/HTML escaping, menu individual, integral interval nol, serta mode tanpa grafik dan tanpa tampilan.
