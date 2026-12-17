# Data aktual analisis Bab IV

Dihasilkan menu 8 atau `python main.py --bab4` (alias --semua/--bab3).

| Berkas | Isi |
| --- | --- |
| toleransi_akar.csv | Toleransi, hasil akar, iterasi, galat/residual, jumlah evaluasi f/df dan status tiap metode |
| batas_iterasi.csv | Dampak perubahan batas iterasi pada toleransi aktif |
| variasi_pias.csv | Pias terurut/unik, h, volume, galat dan estimasi orde Trapezoidal |
| perbandingan_akurasi.csv | Galat berdasarkan kelompok masalah dan satuannya |
| kelebihan_keterbatasan.csv | Perbandingan praktis tujuh metode |
| analisis.json | Data numerik, narasi, parameter pembanding dan nama grafik yang sama dengan halaman sistem |

Kecepatan dinilai dari iterasi dan evaluasi fungsi/turunan, bukan benchmark CPU. Konvergensi/galat dihitung ulang pada setiap eksperimen; maksimum iterasi bukan jumlah yang dipaksakan. Kesalahan memiliki status Kesalahan dan nilai hasil null/kosong; pendekatan yang belum konvergen tetap diberi status Belum konvergen. Nilai null pada estimasi orde/galat relatif berarti tidak terdefinisi, bukan nol.

Semua eksperimen memakai model/interval/tebakan aktif Bab III. Variasi pias diurutkan dan duplikat dibuang untuk perhitungan orde. Orde dihitung dari log rasio galat terhadap log rasio n jika kedua galat melebihi 100×epsilon_float×max(1,|volume|). Ini mencegah penafsiran galat pembulatan sebagai orde algoritma.

Markdown dihasilkan ke laporan/04_analisis_galat/bab_4.md; tampilan dan cetak PDF berada pada halaman gabungan grafik/index.html. Berkas keluaran diganti saat menjalankan ulang.
