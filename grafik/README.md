# Grafik hasil

Tujuh gambar dihasilkan otomatis oleh `python main.py --semua` atau menu 8, lalu galeri `index.html` terbuka di browser bawaan. Menu 1–7 juga membuat dan membuka grafik metode yang dipilih. Klik gambar pada galeri untuk memperbesar. Gunakan `--tanpa-tampilan` untuk menyimpan PNG dan HTML tanpa membuka browser; `--tanpa-grafik` melewati semuanya. Simpan PNG otomatis 300 dpi, beri judul, legenda, grid, dan satuan sumbu, lalu tutup figur setelah disimpan.

| Nama keluaran | Isi |
| --- | --- |
| `akar.png` | f(t) = Q(t) − 20, sumbu nol, dan akar numerik |
| `konvergensi.png` | Galat mutlak Bisection dan Newton per iterasi |
| `solusi_gauss.png` | Perbandingan Ax dengan b untuk tiga titik kalibrasi |
| `interpolasi.png` | Data dan kurva Lagrange |
| `regresi.png` | Data, model regresi kuadratik, dan model acuan |
| `integrasi.png` | Debit, area integral, serta pias trapesium |
| `galat.png` | Galat integrasi terhadap jumlah pias |

Gunakan sumbu waktu (menit) dan debit (liter/menit) sesuai konteks. Pada log-scale, hindari log(0) dan jelaskan penanganan galat nol. Pias trapesium digambar dengan sisi atas linear, bukan persegi panjang.

Tampilan menu individual: Bisection/Newton menyimpan grafik akar dan konvergensi; Gauss menyimpan pemeriksaan Ax dan b; Lagrange/regresi menyimpan kurva sesuai parameter; Trapezoidal/Simpson menyimpan area integral sesuai masukan. Galeri memakai tautan relatif sehingga folder dapat dipindahkan bersama PNG. Setiap eksekusi mengganti index.html dengan grafik perhitungan terakhir, tanpa mencampur gambar lama yang tidak dipilih.

Menu 8 sekarang menampilkan Bab III lengkap di `index.html`: 3.1 tabel input/hasil, 3.2 grafik dengan narasi, 3.3 tabel pengujian aktual. Menu individual tetap menampilkan galeri metode tersebut. Halaman mendukung filter status pengujian, unduhan CSV/Markdown, dan cetak melalui browser. Saat cetak, seluruh skenario disertakan.

## Grafik Bab IV

| Berkas | Isi |
| --- | --- |
| toleransi_akar.png | Dua panel: galat akar dan iterasi aktual terhadap toleransi |
| batas_iterasi.png | Pengaruh maksimum iterasi; tanda × menunjukkan belum konvergen |
| galat_bab4.png | Perbandingan galat integrasi pada pias yang terurut/unik |

Halaman menu 8 sekarang menggabungkan Bab III dan IV: total sepuluh gambar beserta narasi dan tabel. Kecepatan konvergensi dibandingkan melalui iterasi/evaluasi fungsi, bukan waktu CPU.
