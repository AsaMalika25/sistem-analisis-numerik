# Rencana pengujian

**Status: diimplementasikan dalam test_numerik.py dan dijalankan dengan jalankan_uji.py.** Hasil aktual tersimpan pada ../hasil/pengujian/unittest.log. Gunakan toleransi numerik (`isclose`/`allclose`), bukan kesamaan float mentah.

| Kelompok | Masukan / kondisi | Hasil yang diharapkan |
| --- | --- | --- |
| Normal terpadu | Data CSV; f(t)=t²+2t−16; [3,4]; x0=3; tol=1e-6 | Bisection mendekati √17−1 (20 iterasi sesuai syarat berhenti PDF); Newton mendekati akar yang sama (~3 iterasi); status konvergen |
| Normal terpadu | Gauss titik 0,2,4; Lagrange dan regresi seluruh data | Koefisien Gauss [1,2,4], residual mendekati nol; P(2,5)=15,125; regresi [1.0, 1.96, 4.08] dalam urutan a,b,c; prediksi 15,23; R²≈0,99982669 |
| Normal terpadu | Integrasi Q pada [0,4], n=10 dan n=2,4,20,100 | Trapezoidal n=10: 53,44 L; Simpson ≈160/3 L; galat Trapezoidal turun sebanding 1/n² |
| Batas akar | Bisection [0,2]; akar tepat di ujung; tol≤0; max_iter≤0; batas iterasi habis | Interval tanpa perubahan tanda ditolak; akar ujung diterima; parameter tidak valid ditolak; kegagalan konvergensi dilaporkan |
| Batas Newton | x0=−1; fungsi/turunan NaN/Inf | Turunan nol ditolak dengan ZeroDivisionError; nilai tidak hingga ditolak; tidak menampilkan akar seolah sudah konvergen |
| Batas SPL dan data | Matriks singular, dimensi salah, pivot pertama nol; titik Lagrange duplikat; panjang x/y berbeda | Singular ditolak dengan LinAlgError; bentuk/titik tidak valid ditolak dengan ValueError; pivot nol yang masih dapat ditukar berhasil diselesaikan |
| Batas integrasi dan galat | Simpson n=5; n=0; n pecahan; eksak=0; masukan NaN | Pias tidak valid ditolak; galat relatif/persen untuk eksak nol menjadi NaN; masukan tidak hingga ditolak |

Tambahan regresi: jumlah titik harus lebih besar dari derajat, derajat bilangan bulat nonnegatif, dan titik waktu unik memadai. Jika semua y sama, jelaskan definisi R² yang dipilih. Pastikan data masukan Gauss tidak berubah akibat eliminasi in-place.

Untuk tampilan Bab III, `skenario_bab3.py` mengeksekusi 22 skenario dengan rekaman input/harapan/aktual/status. `test_bab3.py` memeriksa konsistensi angka, perubahan parameter, ekspor dan tautan, keamanan HTML, mode tanpa grafik, serta kegagalan yang harus terlihat dan menghasilkan exit code 1. Skenario dashboard dan suite unittest memiliki tujuan/jumlah berbeda.

`test_bab4.py` memeriksa galat dan evaluasi aktual terhadap perubahan toleransi, status batas iterasi, orde Trapezoidal mendekati 2 pada model kuadratik, penanganan model linear/galat pembulatan, parameter aktif dan duplikat pias, pencatatan kesalahan sebagai null, ekspor dan integrasi halaman Bab III/IV.

## Pengujian menjalankan aplikasi di Linux

| ID | Eksekusi | Harapan |
| --- | --- | --- |
| LINUX-01 | --bab4 --tanpa-tampilan dari direktori lain dengan spasi | Exit 0; Bab III/IV, 10 PNG, tujuh metode dan 22 skenario numerik lengkap |
| LINUX-02 | --semua --tanpa-grafik | Exit 0; laporan/data lengkap tanpa PNG atau tautan gambar rusak |
| LINUX-03 | Menu 9 → 8 → 0, browser dinonaktifkan | Data dan laporan tampil, program keluar normal |
| LINUX-04 | --data menunjuk direktori yang tidak ada | Exit 1 yang diharapkan; pesan Kesalahan tanpa traceback |
| LINUX-05 | Stdin ditutup/EOF pada menu | Exit 0, tanpa hang/traceback |

Runner: `uji_linux.py`; bukti: linux.json/csv/log. `test_linux.py` memeriksa pembacaan bukti, perubahan sidik kode, bukti rusak/hilang, exit bukan nol yang diharapkan, timeout proses, penjagaan OS non-Linux dan penyajian bukti pada Bab III.

## Data input sendiri dan antarmuka lokal

`test_web.py` menguji 13 skenario: acuan awal, data linear sendiri, waktu di luar 0–4/debit menurun, target tidak tercapai, target nol/data konstan, dua akar/data diurutkan, batas masukan, impor CSV, utilitas ekspor CSV (Node opsional), aset/judul netral, endpoint data dengan isolasi contoh, respons validasi/origin dan kunci perhitungan. Pemeriksaan animasi pada browser desktop belum dilakukan karena browser jarak jauh tidak dapat menjangkau server loopback; endpoint dan sintaks/ekspor JavaScript diuji secara langsung.
