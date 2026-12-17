# Grafik hasil

Tujuh gambar dihasilkan otomatis oleh `python main.py --semua` atau menu 8. Simpan PNG otomatis 300 dpi, beri judul, legenda, grid, dan satuan sumbu, lalu tutup figur setelah disimpan.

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
