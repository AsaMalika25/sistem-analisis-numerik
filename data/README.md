# Data studi kasus

`pengamatan.csv` disalin dari tabel studi kasus hlm. 1. Ini simulasi akademik, bukan pengukuran lapangan. Waktu dalam menit, debit dalam liter/menit; gunakan titik sebagai pemisah desimal di CSV/JSON.

`parameter.json` menyimpan target, titik kalibrasi, rentang model, toleransi, tebakan awal, jumlah iterasi maksimum, dan variasi pias sesuai hlm. 2–4. `main.py` membaca, memvalidasi dan memakai parameter ini pada seluruh perhitungan dan grafik.

Asumsi: kapasitas tangki memadai, tidak ada aliran keluar, model hanya untuk t ∈ [0,4]. Koefisien Gauss harus dihitung dari tiga titik kalibrasi, bukan diambil sebagai hasil yang sudah dihitung. Pembanding analitik Q(t) = t² + 2t + 4 digunakan untuk validasi simulasi.
