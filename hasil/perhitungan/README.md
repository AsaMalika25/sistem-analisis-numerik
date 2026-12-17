# Hasil perhitungan aktual

Dihasilkan otomatis oleh menu 8 atau `python main.py --semua` dengan data simulasi bawaan. Eksekusi ulang mengganti berkas hasil di direktori keluaran yang dipilih.

| Berkas | Isi |
| --- | --- |
| ringkasan.csv | Tujuh metode, hasil, pembanding, satuan, iterasi/pias, galat dan status |
| riwayat_bisection.csv | Iterasi, batas interval, titik tengah, fungsi dan galat perkiraan |
| riwayat_newton.csv | Iterasi, x, fungsi, turunan, x baru dan selisih langkah |
| variasi_pias.csv | Perbandingan n=2,4,10,20,100, volume dan galat integrasi |
| pias_integrasi.csv | Titik waktu dan debit untuk integrasi n=10 |
| residual_gauss.csv | Nilai Ax, b dan residual tiap persamaan |
| model.json | Koefisien kalibrasi/regresi, R², parameter dan volume analitik |

Baris Gauss pada ringkasan menampilkan norma residual, bukan nilai koefisien. Koefisien terdapat di model.json. Galat relatif untuk pembanding nol ditulis nan. Pembanding Lagrange/regresi adalah model kalibrasi simulasi, bukan pengukuran independen. `konvergen` pada hasil akar diperiksa sebelum seluruh keluaran disimpan. Variasi floating-point antarmesin dapat mengubah digit terakhir.
