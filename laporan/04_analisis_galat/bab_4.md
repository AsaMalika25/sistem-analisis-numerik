# BAB IV. Analisis Galat dan Pembahasan

Eksekusi: 2026-12-17T19:39:20+07:00

## 4.1 Perbandingan Akurasi dan Kecepatan Konvergensi

Eksperimen memakai model, interval, tebakan awal dan parameter aktif Bab III. Tiap baris menghitung ulang algoritma; evaluasi f/df dihitung dengan pembungkus pencatat. Nilai null berarti tidak terdefinisi/tidak tersedia, bukan nol.

Pada parameter aktif, Bisection memperoleh akar 3.12310504913 menit dengan 20 iterasi, sedangkan Newton-Raphson 3.12310562562 menit dengan 3 iterasi. Newton memakai iterasi lebih sedikit. Kecepatan konvergensi di sini diukur melalui jumlah iterasi dan evaluasi fungsi/turunan, bukan waktu CPU; biaya tiap iterasi kedua metode berbeda.

### Perubahan toleransi

Bisection: toleransi 0.01 menghasilkan galat 0.00591812561766 menit dalam 7 iterasi (Konvergen); toleransi 1e-10 menghasilkan galat 5.3893778329e-11 menit dalam 34 iterasi (Konvergen). Newton-Raphson: toleransi 0.01 menghasilkan galat 4.34988399967e-07 menit dalam 2 iterasi (Konvergen); toleransi 1e-10 menghasilkan galat 4.4408920985e-16 menit dalam 4 iterasi (Konvergen). Toleransi adalah kriteria berhenti masing-masing metode, bukan jaminan bahwa residual atau galat sebenarnya identik dengan toleransi. Kurva Newton dapat mendatar setelah mendekati batas ketelitian floating-point.

| Metode | Toleransi | Batas Iterasi | Akar | Iterasi | Galat Mutlak | Residual | Konvergen | Status | Evaluasi F | Evaluasi Df | Alasan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Bisection | 0.01 | 100 | 3.1171875 | 7 | 0.005918125617660586 | 0.04876708984375 | True | Konvergen | 9 | 0 | Toleransi interval atau akar tepat tercapai. |
| Newton-Raphson | 0.01 | 100 | 3.1231060606060606 | 2 | 4.349883999665849e-07 | 3.5870064287735204e-06 | True | Konvergen | 5 | 2 | Toleransi langkah dan residual tercapai. |
| Bisection | 0.0001 | 100 | 3.12310791015625 | 14 | 2.2845385894143533e-06 | 1.88387930393219e-05 | True | Konvergen | 16 | 0 | Toleransi interval atau akar tepat tercapai. |
| Newton-Raphson | 0.0001 | 100 | 3.1231056256176832 | 3 | 2.2648549702353193e-14 | 1.8474111129762605e-13 | True | Konvergen | 7 | 3 | Toleransi langkah dan residual tercapai. |
| Bisection | 1e-06 | 100 | 3.123105049133301 | 20 | 5.764843598043967e-07 | 4.753811481350567e-06 | True | Konvergen | 22 | 0 | Toleransi interval atau akar tepat tercapai. |
| Newton-Raphson | 1e-06 | 100 | 3.1231056256176832 | 3 | 2.2648549702353193e-14 | 1.8474111129762605e-13 | True | Konvergen | 7 | 3 | Toleransi langkah dan residual tercapai. |
| Bisection | 1e-08 | 100 | 3.1231056228280067 | 27 | 2.789653841261952e-09 | 2.3004076865618117e-08 | True | Konvergen | 29 | 0 | Toleransi interval atau akar tepat tercapai. |
| Newton-Raphson | 1e-08 | 100 | 3.123105625617661 | 4 | 4.440892098500626e-16 | 7.105427357601002e-15 | True | Konvergen | 9 | 4 | Toleransi langkah dan residual tercapai. |
| Bisection | 1e-10 | 100 | 3.123105625563767 | 34 | 5.38937783289839e-11 | 4.4441961222219106e-10 | True | Konvergen | 36 | 0 | Toleransi interval atau akar tepat tercapai. |
| Newton-Raphson | 1e-10 | 100 | 3.123105625617661 | 4 | 4.440892098500626e-16 | 7.105427357601002e-15 | True | Konvergen | 9 | 4 | Toleransi langkah dan residual tercapai. |

### Pengaruh batas iterasi

Eksperimen batas iterasi mempertahankan toleransi 1e-06 dan tebakan/interval aktif. Iterasi aktual berhenti saat kriteria tercapai; maksimum iterasi yang lebih besar tidak memaksa metode terus berjalan. Baris Belum konvergen tetap menampilkan pendekatan dan galatnya, tanpa dinyatakan sukses.

| Metode | Toleransi | Batas Iterasi | Akar | Iterasi | Galat Mutlak | Residual | Konvergen | Status | Evaluasi F | Evaluasi Df | Alasan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Bisection | 1e-06 | 1 | 3.5 | 1 | 0.3768943743823394 | 3.25 | False | Belum konvergen | 3 | 0 | Maksimum iterasi tercapai. |
| Newton-Raphson | 1e-06 | 1 | 3.125 | 1 | 0.0018943743823394144 | 0.015625 | False | Belum konvergen | 3 | 1 | Maksimum iterasi tercapai. |
| Bisection | 1e-06 | 2 | 3.25 | 2 | 0.12689437438233941 | 1.0625 | False | Belum konvergen | 4 | 0 | Maksimum iterasi tercapai. |
| Newton-Raphson | 1e-06 | 2 | 3.1231060606060606 | 2 | 4.349883999665849e-07 | 3.5870064287735204e-06 | False | Belum konvergen | 5 | 2 | Maksimum iterasi tercapai. |
| Bisection | 1e-06 | 3 | 3.125 | 3 | 0.0018943743823394144 | 0.015625 | False | Belum konvergen | 5 | 0 | Maksimum iterasi tercapai. |
| Newton-Raphson | 1e-06 | 3 | 3.1231056256176832 | 3 | 2.2648549702353193e-14 | 1.8474111129762605e-13 | True | Konvergen | 7 | 3 | Toleransi langkah dan residual tercapai. |
| Bisection | 1e-06 | 5 | 3.09375 | 5 | 0.029355625617660586 | 0.2412109375 | False | Belum konvergen | 7 | 0 | Maksimum iterasi tercapai. |
| Newton-Raphson | 1e-06 | 5 | 3.1231056256176832 | 3 | 2.2648549702353193e-14 | 1.8474111129762605e-13 | True | Konvergen | 7 | 3 | Toleransi langkah dan residual tercapai. |
| Bisection | 1e-06 | 10 | 3.1240234375 | 10 | 0.0009178118823394144 | 0.007569313049316406 | False | Belum konvergen | 12 | 0 | Maksimum iterasi tercapai. |
| Newton-Raphson | 1e-06 | 10 | 3.1231056256176832 | 3 | 2.2648549702353193e-14 | 1.8474111129762605e-13 | True | Konvergen | 7 | 3 | Toleransi langkah dan residual tercapai. |
| Bisection | 1e-06 | 20 | 3.123105049133301 | 20 | 5.764843598043967e-07 | 4.753811481350567e-06 | True | Konvergen | 22 | 0 | Toleransi interval atau akar tepat tercapai. |
| Newton-Raphson | 1e-06 | 20 | 3.1231056256176832 | 3 | 2.2648549702353193e-14 | 1.8474111129762605e-13 | True | Konvergen | 7 | 3 | Toleransi langkah dan residual tercapai. |
| Bisection | 1e-06 | 40 | 3.123105049133301 | 20 | 5.764843598043967e-07 | 4.753811481350567e-06 | True | Konvergen | 22 | 0 | Toleransi interval atau akar tepat tercapai. |
| Newton-Raphson | 1e-06 | 40 | 3.1231056256176832 | 3 | 2.2648549702353193e-14 | 1.8474111129762605e-13 | True | Konvergen | 7 | 3 | Toleransi langkah dan residual tercapai. |
| Bisection | 1e-06 | 80 | 3.123105049133301 | 20 | 5.764843598043967e-07 | 4.753811481350567e-06 | True | Konvergen | 22 | 0 | Toleransi interval atau akar tepat tercapai. |
| Newton-Raphson | 1e-06 | 80 | 3.1231056256176832 | 3 | 2.2648549702353193e-14 | 1.8474111129762605e-13 | True | Konvergen | 7 | 3 | Toleransi langkah dan residual tercapai. |
| Bisection | 1e-06 | 100 | 3.123105049133301 | 20 | 5.764843598043967e-07 | 4.753811481350567e-06 | True | Konvergen | 22 | 0 | Toleransi interval atau akar tepat tercapai. |
| Newton-Raphson | 1e-06 | 100 | 3.1231056256176832 | 3 | 2.2648549702353193e-14 | 1.8474111129762605e-13 | True | Konvergen | 7 | 3 | Toleransi langkah dan residual tercapai. |

### Pengaruh jumlah pias

Ketika n meningkat dari 2 menjadi 100, galat Trapezoidal berubah dari 2.66666666667 menjadi 0.00106666666667 liter. Orde Trapezoidal teramati sekitar 2. Simpson pada model kuadratik ini memiliki galat matematis nol; nilai numeriknya dapat berbeda sangat kecil akibat pembulatan.

| N | H Menit | Trapezoidal Liter | Simpson Liter | Galat Trapezoidal | Galat Simpson | Orde Trapezoidal |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | 2.0 | 56.0 | 53.33333333333333 | 2.6666666666666714 | 0.0 | None |
| 4 | 1.0 | 54.0 | 53.33333333333333 | 0.6666666666666714 | 0.0 | 1.9999999999999922 |
| 10 | 0.4 | 53.44000000000001 | 53.333333333333336 | 0.10666666666668334 | 7.105427357601002e-15 | 1.9999999999998372 |
| 20 | 0.2 | 53.36000000000001 | 53.33333333333334 | 0.02666666666667794 | 1.4210854715202004e-14 | 1.9999999999996156 |
| 100 | 0.04 | 53.334399999999995 | 53.333333333333336 | 0.0010666666666665492 | 7.105427357601002e-15 | 2.0000000000003313 |

### Perbandingan akurasi per kelompok masalah

Akurasi hanya dibandingkan dalam kelompok masalah dan satuan yang sama. Galat Lagrange 0.125 dan regresi 0.02 L/menit mengacu pada model simulasi, bukan validasi lapangan. Residual Gauss kecil memeriksa pemenuhan Ax=b, bukan menjamin model cocok untuk seluruh pengamatan atau matriks berkondisi baik.

| Kelompok | Metode | Galat Mutlak | Galat Persen | Satuan | Ukuran |
| --- | --- | --- | --- | --- | --- |
| Akar | Bisection | 5.764843598043967e-07 | 1.8458689167465627e-05 | menit | Selisih terhadap pembanding pada Bab III |
| Akar | Newton-Raphson | 2.2648549702353193e-14 | 7.251932024512927e-13 | menit | Selisih terhadap pembanding pada Bab III |
| SPL | Gauss (norma residual) | 0.0 | None | liter/menit | Norma residual \|\|Ax−b\|\|₂ |
| Debit antara data | Lagrange | 0.125 | 0.819672131147541 | liter/menit | Selisih terhadap pembanding pada Bab III |
| Debit antara data | Regresi polinomial | 0.02000000000000668 | 0.13114754098365036 | liter/menit | Selisih terhadap pembanding pada Bab III |
| Volume | Trapezoidal | 0.10666666666668334 | 0.20000000000003126 | liter | Selisih terhadap pembanding pada Bab III |
| Volume | Simpson 1/3 | 7.105427357601002e-15 | 1.332267629550188e-14 | liter | Selisih terhadap pembanding pada Bab III |

![Gambar 4.1 Pengaruh toleransi terhadap galat dan iterasi](../../grafik/toleransi_akar.png)

Bisection: toleransi 0.01 menghasilkan galat 0.00591812561766 menit dalam 7 iterasi (Konvergen); toleransi 1e-10 menghasilkan galat 5.3893778329e-11 menit dalam 34 iterasi (Konvergen). Newton-Raphson: toleransi 0.01 menghasilkan galat 4.34988399967e-07 menit dalam 2 iterasi (Konvergen); toleransi 1e-10 menghasilkan galat 4.4408920985e-16 menit dalam 4 iterasi (Konvergen). Toleransi adalah kriteria berhenti masing-masing metode, bukan jaminan bahwa residual atau galat sebenarnya identik dengan toleransi. Kurva Newton dapat mendatar setelah mendekati batas ketelitian floating-point.

![Gambar 4.2 Pengaruh batas iterasi](../../grafik/batas_iterasi.png)

Eksperimen batas iterasi mempertahankan toleransi 1e-06 dan tebakan/interval aktif. Iterasi aktual berhenti saat kriteria tercapai; maksimum iterasi yang lebih besar tidak memaksa metode terus berjalan. Baris Belum konvergen tetap menampilkan pendekatan dan galatnya, tanpa dinyatakan sukses.

![Gambar 4.3 Perbandingan galat integrasi](../../grafik/galat_bab4.png)

Ketika n meningkat dari 2 menjadi 100, galat Trapezoidal berubah dari 2.66666666667 menjadi 0.00106666666667 liter. Orde Trapezoidal teramati sekitar 2. Simpson pada model kuadratik ini memiliki galat matematis nol; nilai numeriknya dapat berbeda sangat kecil akibat pembulatan.

## 4.2 Kelebihan dan Keterbatasan Tiap Metode

| Metode | Kelebihan | Keterbatasan | Penggunaan | Bukti |
| --- | --- | --- | --- | --- |
| Bisection | Konvergensi terjamin untuk fungsi kontinu dengan interval berakar yang benar dan iterasi memadai; tidak memerlukan turunan. | Konvergensi linear; perlu perubahan tanda atau akar pada ujung. Kontinuitas tetap harus diperiksa, dan batas iterasi/ketelitian float dapat membatasi hasil. | Pilihan andal ketika interval pengapit akar diketahui. | Kasus aktif membutuhkan 20 iterasi; TC-08 menguji interval tanpa perubahan tanda. |
| Newton-Raphson | Dapat berkonvergensi kuadratik di sekitar akar sederhana dengan tebakan sesuai. | Memerlukan turunan; dapat gagal/divergen, stagnan atau menuju akar berbeda jika tebakan buruk atau turunan mendekati nol. | Akar dengan turunan tersedia dan tebakan awal masuk akal. | Kasus aktif membutuhkan 3 iterasi; TC-10 menguji turunan nol. Jumlah iterasi bukan pengukuran waktu CPU. |
| Eliminasi Gauss | Metode langsung untuk SPL; partial pivoting menangani pivot awal nol yang masih dapat ditukar. | Matriks singular tidak memberi solusi tunggal; hampir singular dapat memperbesar galat. Waktu O(m³) dan ruang O(m²). | Menentukan koefisien model dari tiga titik kalibrasi. | Norma residual aktif 0; TC-03 pivot nol, TC-11 singular dan TC-12 dimensi tidak sesuai. |
| Interpolasi Lagrange | Melewati titik pengamatan dan tidak memerlukan pencocokan iteratif. | Titik waktu harus unik; banyak titik dapat menghasilkan osilasi dan sensitif terhadap noise. Ekstrapolasi di luar rentang tidak divalidasi. | Memperkirakan debit di antara sedikit titik pengamatan. | Galat terhadap model simulasi 0.125 L/menit; TC-13/14 menguji data tidak valid. |
| Regresi polinomial | Merangkum kecenderungan seluruh data melalui kuadrat terkecil, sehingga tidak harus melewati tiap titik. | Derajat tinggi dapat overfitting atau tidak stabil; R² tinggi tidak membuktikan prediksi akurat di luar sampel. Perlu validasi independen. | Model pendekatan data yang mengandung penyimpangan/noise. | Galat terhadap model simulasi 0.02 L/menit; TC-15 menguji derajat tidak valid. |
| Trapezoidal | Sederhana, dapat memakai jumlah pias bulat positif dan tidak memerlukan turunan. | Galat global O(h²) untuk fungsi cukup mulus; kurva melengkung memerlukan lebih banyak pias untuk ketelitian tinggi. | Perhitungan volume dengan pendekatan garis lurus antar titik. | Galat pada n=10 adalah 0.106666666667 liter. |
| Simpson 1/3 | Galat global O(h⁴) untuk fungsi cukup mulus; eksak secara matematis untuk polinomial hingga derajat tiga. | Pias harus genap, minimal dua, dengan jarak titik seragam. Pembulatan tetap ada dan orde tinggi tidak menjamin keunggulan pada fungsi tidak mulus. | Volume berdasarkan model debit kuadratik dengan pias seragam. | Galat pada n=10 adalah 7.1054273576e-15 liter; TC-17/18 menguji pias tidak valid. |

Pemilihan metode mengikuti bentuk masalah, kualitas data, syarat matematis dan kebutuhan ketelitian. Tidak ada satu metode yang dinyatakan paling baik untuk seluruh kelompok masalah.
