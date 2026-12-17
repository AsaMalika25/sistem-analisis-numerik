# Kontrak fungsi dan kompleksitas

**Status: seluruh fungsi algoritma dan plotting telah diimplementasikan.** Empat modul mengikuti PDF. Validasi masukan numerik hingga, dimensi, toleransi positif, dan jumlah iterasi/pias bilangan bulat positif. Jangan menggunakan `eval` mentah untuk menerima fungsi dari CLI.

| Modul / fungsi | Keluaran yang disepakati | Kondisi penting |
| --- | --- | --- |
| akar_spl.bisection(f,a,b,tol,max_iter) | dict akar, iterasi, riwayat, konvergen | f kontinu; a<b; akar ujung ditangani; tanda berlawanan; gagal konvergen dilaporkan |
| akar_spl.newton_raphson(f,df,x0,tol,max_iter) | dict akar, iterasi, riwayat, konvergen | Turunan mendekati nol: ZeroDivisionError; langkah/nilai tidak hingga ditolak |
| akar_spl.eliminasi_gauss(A,b) | ndarray solusi | A persegi tidak kosong, b sesuai, partial pivoting; singular: np.linalg.LinAlgError |
| kurva_visual.interpolasi_lagrange(x_data,y_data,x_eval) | float atau ndarray sesuai x_eval | x/y satu dimensi, panjang sama, tidak kosong, x unik |
| kurva_visual.regresi_polinomial(x_data,y_data,derajat) | dict koefisien, model, r2 | np.polyfit; jumlah titik > derajat; koefisien urutan pangkat turun |
| integrasi_galat.trapezoidal(f,a,b,n) | dict hasil, x, y, n, h | n bulat >=1; fungsi dapat dievaluasi pada seluruh pias |
| integrasi_galat.simpson_13(f,a,b,n) | dict hasil, x, y, n, h | n bulat genap >=2 |
| integrasi_galat.hitung_galat(eksak,numerik) | dict galat_mutlak, galat_relatif, galat_persen | Jika eksak=0, relatif dan persen NaN |
| kurva_visual.plot_* | None; berkas PNG | Buat parent folder jika belum ada, simpan 300 dpi dan tutup figur |

`plot_konvergensi` menerima dictionary `{nama_metode: (tabel_riwayat, indeks_kolom_akar)}`; gunakan 3 untuk Bisection dan 4 untuk Newton. `plot_kurva_data` menerima parameter opsional `model_acuan`. `plot_solusi_gauss` membandingkan Ax dengan b.

Riwayat Bisection: baris `(iterasi, a, b, c, fc, galat_perkiraan)`. Riwayat Newton: `(iterasi, x, fx, dfx, x_baru, galat_perkiraan)`. Untuk grafik galat aktual, ambil c (kolom 3) atau x_baru (kolom 4) dan bandingkan dengan akar analitik; galat_perkiraan adalah ukuran yang berbeda. Gunakan riwayat kosong berbentuk (0,6) jika akar ditemukan sebelum iterasi.

Bisection pada PDF berhenti jika fc=0 atau setengah lebar interval < tol. Newton memakai residual < 1e-14, atau selisih langkah < tol sekaligus residual <= tol. Syarat gabungan ini mencegah stagnasi dengan residual besar dinyatakan sukses. Penambahan `konvergen` adalah penyempurnaan kontrak agar hasil yang mencapai batas iterasi tidak disalahartikan sebagai solusi yang sudah memenuhi toleransi. Setiap hasil dari model harus ditafsirkan hanya pada rentang waktu 0–4 menit.

## Kompleksitas implementasi

| Metode | Waktu | Ruang tambahan |
| --- | --- | --- |
| Bisection | O(k), k=O(log((b−a)/tol)) | O(k), menyimpan riwayat |
| Newton-Raphson | O(k), evaluasi fungsi diasumsikan O(1) | O(k), riwayat |
| Eliminasi Gauss | O(m³), m ukuran matriks | O(m²), matriks augmented |
| Lagrange langsung | O(m²p), m titik, p evaluasi | O(m+p), tanpa tabel basis penuh |
| Regresi polinomial | O(md²+d³), m titik, d derajat, pendekatan least squares padat | O(md+d²) |
| Trapezoidal / Simpson | O(n), n pias | O(n), menyimpan x dan y |
| Hitung galat | O(1) | O(1) |

Biaya visualisasi mengikuti jumlah titik dan resolusi gambar. Tabel ini menjelaskan kompleksitas asimtotik, bukan hasil benchmark.

Regresi mengembalikan R²=NaN jika seluruh y konstan atau variasinya terlalu kecil untuk terwakili dalam kuadrat floating-point. Integral generik mendukung batas terbalik dan interval nol; menu pengisian tangki membatasi waktu awal <= waktu akhir. Batas singularitas Gauss relatif terhadap skala matriks. `main.py` hanya menerima parameter/data numerik, bukan ekspresi fungsi bebas; fungsi generik tetap dapat dipanggil dari Python.

## Tampilan grafik

`tampilkan_grafik(berkas, judul, buka=True, nama_file=None)` membuat galeri HTML lokal dan mengembalikan Path halaman. Browser hanya dibuka jika buka=True. Gambar harus ada; daftar kosong ditolak. Kegagalan browser memberi petunjuk membuka HTML manual dan tidak menggagalkan hasil perhitungan. Waktu dan ruang pembuatan galeri O(g) terhadap jumlah gambar (nama/judul diasumsikan terbatas); gambar ditautkan, bukan disalin ke HTML. `plot_area_integral(..., metode="simpson")` menampilkan area kurva dan titik Simpson; default tetap pias trapesium.

## Penyajian Bab III

`main.lengkapi_bab3(studi, hasil, tujuan, buat_grafik, buka)` menyusun tabel/narasi dari hasil aktif, menjalankan `pengujian.skenario_bab3.jalankan_skenario_bab3`, menyimpan CSV/JSON/Markdown, lalu memanggil `kurva_visual.tampilkan_bab3`. `jalankan_semua` tetap dapat dipakai tanpa membuka browser atau menyusun laporan; menu 8 dan --bab3 menggabungkan kedua langkah.

`kurva_visual.tampilkan_bab3` membuat HTML offline, mengamankan sel/judul/narasi dengan HTML escaping dan memakai tautan relatif. Gambar yang hilang ditolak, tidak digantikan bukti fiktif. Pembuatan tabel/narasi memiliki waktu/ruang O(m+k+s+g), dengan m jumlah pengamatan, k total riwayat iterasi, s jumlah skenario, g jumlah grafik (panjang teks diasumsikan terbatas), di luar biaya numerik dan render PNG. Skenario fixture tetap dieksekusi setiap kali laporan dibuat; status tidak diambil dari log lama.

## Analisis Bab IV

`main.lengkapi_bab4(studi, hasil, tujuan, buat_grafik, waktu_wib)` menghitung ulang eksperimen toleransi/batas iterasi, mencatat panggilan f/df, mengintegrasikan ulang variasi pias dan mengestimasi orde bila galat cukup di atas pembulatan. Keluaran numerik, status, narasi, lima CSV, JSON dan Markdown berasal dari data yang sama. Fungsi dipanggil pipeline `lengkapi_bab3` agar kompatibel dengan antarmuka sebelumnya; renderer menampilkan bagian 3.1–3.3 dan 4.1–4.2 dalam satu halaman.

Untuk E eksperimen akar masing-masing maksimal k iterasi dan variasi pias n_i, biaya tambahan O(Ek + Σ n_i) (evaluasi fungsi diasumsikan O(1)), di luar grafik dan penyelesaian SPL pembanding. Ruang tambahan O(E + k + max n_i) karena riwayat tiap percobaan dilepas setelah nilai akhirnya dicatat. Tidak mengukur waktu CPU karena biaya fungsi, turunan dan lingkungan dapat berbeda. Estimasi orde menggunakan p=log(e_lama/e_baru)/log(n_baru/n_lama), bukan pembagian dengan galat nol.

## Bukti eksekusi Linux

`pengujian.uji_linux.jalankan_linux` menjalankan lima proses dengan interpreter Python aktif, masukan stdin eksplisit, cwd sementara berspasi, batas waktu 120 detik per proses dan tanpa display. Runner tidak menjalankan suite unittest secara rekursif. `muat_bukti_linux` memvalidasi metadata/kasus dan membandingkan `sidik_sumber` terhadap kode/requirements/data aktif; loader tidak menjalankan ulang program. Bukti hilang/rusak/berubah tidak disajikan sebagai LULUS untuk revisi aktif.

`main.bukti_linux_laporan` memilih bukti direktori keluaran jika ada, jika tidak memakai bukti repositori; salinan JSON/CSV/log disertakan bila laporan ditulis ke direktori lain. Status pengujian Linux terpisah dari filter 22 skenario numerik. Pembacaan hash O(B) terhadap jumlah byte sumber, ruang O(F) untuk F sidik file, di luar JSON/log. Lima smoke test berjalan berurutan; waktu total adalah penjumlahan biaya proses dan render yang benar-benar dieksekusi.

Sidik sumber menormalisasi CRLF menjadi LF sebelum SHA-256, sehingga bukti tetap cocok untuk checkout Windows dengan isi kode yang sama. Perubahan isi kode/data tetap membatalkan kecocokan.

## Antarmuka input dinamis

`web.analisis.analisis(payload)` memvalidasi data dan menjalankan metode numerik inti secara independen. Kegagalan satu metode akar tidak diubah menjadi hasil nol dan tidak menggagalkan metode data/integrasi lainnya. Kurva dan narasi, eksperimen toleransi/batas iterasi, serta pemeriksaan data dikembalikan sebagai satu JSON dengan NaN/Inf diganti null. `antarmuka.Server` menyajikan aset dan endpoint lokal tanpa framework tambahan.

Dengan m≤30 titik, p=181 evaluasi kurva, k≤1000 iterasi dan n≤10000 pias, biaya interpolasi langsung O(m²p); regresi O(md²+d³); eksperimen akar O(Ek); integrasi O(Σn). Ruang tambahan O(mp + k + max n + E) untuk seri, riwayat dan tabel. Browser menggambar SVG berdasarkan seri aktif, tanpa menghitung ulang algoritma numerik. CSV dibentuk dari respons aktif, dengan satu schema gabungan untuk semua tabel. Hasil lama tidak boleh diekspor saat input sudah berubah.

Label judul dan navigasi HTML dibuat netral tanpa nomor bab. Arsip berkas laporan CLI tetap memakai jalur lama agar integrasi/pengujian kompatibel; mode --web menyediakan alur input dan animasi yang diminta.
