# Sistem Analisis Tangki Air

Kerangka proyek komputasi numerik berdasarkan dua PDF tugas. **Tahap saat ini: struktur folder, data simulasi, kontrak fungsi, dan templat laporan. Algoritma belum diimplementasikan.**

Empat modul Python ditempatkan langsung di akar repositori mengikuti panduan hlm. 4–5 dan studi kasus hlm. 6. Folder pendukung di bawah merupakan pengorganisasian tambahan agar tugas kelompok mudah dibagi.

| Lokasi | Isi / tanggung jawab |
| --- | --- |
| `main.py` | Anggota 1: calon menu CLI dan penggabungan modul; saat ini menampilkan data dan status kerangka |
| `akar_spl.py` | Anggota 1: Bisection, Newton-Raphson, Eliminasi Gauss |
| `kurva_visual.py` | Anggota 2: Lagrange, regresi polinomial, grafik Matplotlib |
| `integrasi_galat.py` | Anggota 3: Trapezoidal, Simpson 1/3, analisis galat |
| `data/` | Data pengamatan simulasi dan parameter perhitungan |
| `grafik/` | Tujuan penyimpanan PNG beresolusi 300 dpi |
| `hasil/perhitungan/` | Tabel hasil dan riwayat iterasi/pias |
| `hasil/pengujian/` | Log pengujian aktual setelah implementasi |
| `pengujian/` | Rencana uji normal dan kondisi batas |
| `laporan/` | Identitas, Bab I–V, serta lampiran kode dan log |
| `docs/` | Ketentuan PDF, pembagian peran, dan kontrak fungsi |
| `notebook/` | Panduan notebook Google Colab opsional |

## Menjalankan kerangka

Gunakan Python 3.10 atau lebih baru. Jalankan dari akar repositori:

```bash
python -m venv .venv
```

Aktifkan lingkungan pada Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Pada Linux/macOS:

```bash
source .venv/bin/activate
```

Kemudian:

```bash
python -m pip install -r requirements.txt
python main.py
```

`main.py` saat ini hanya membaca CSV/JSON dan menampilkan data. Fungsi pada tiga modul masih berupa kerangka bertipe dengan `NotImplementedError`, sehingga tidak akan menghasilkan hasil perhitungan palsu. NumPy dan Matplotlib disiapkan untuk implementasi berikutnya.

## Studi kasus

Data simulasi pada waktu 0–4 menit: debit 4; 7,2; 12; 18,8; 28 liter/menit. Model kalibrasi `Q(t) = t² + 2t + 4` dibentuk dari titik t = 0, 2, 4. Titik t = 1 dan 3 memiliki penyimpangan simulasi +0,2 dan −0,2; seluruh titik bukan data model eksak.

Hasil acuan PDF, **bukan hasil eksekusi kerangka ini**: waktu debit 20 L/menit sekitar 3,123106 menit; interpolasi t = 2,5 sebesar 15,125 L/menit; prediksi regresi 15,23 L/menit; volume analitik 160/3 liter.

## Urutan pengerjaan

1. Isi identitas kelompok pada `laporan/00_identitas/identitas.md`.
2. Implementasikan fungsi sesuai `docs/kontrak_fungsi.md` dan pembagian peran.
3. Hubungkan modul ke menu CLI di `main.py`, baca parameter dan simpan keluaran.
4. Jalankan seluruh skenario dalam `pengujian/skenario.md`; simpan log aktual.
5. Masukkan tabel dan grafik terverifikasi ke templat laporan; ekspor laporan final PDF/DOCX.

Pemeriksaan kerangka: `python -m compileall -q main.py akar_spl.py kurva_visual.py integrasi_galat.py`, lalu `python main.py`. Pemeriksaan ini tidak membuktikan algoritma numerik karena implementasinya belum tersedia.
