# Data acuan pengujian

Berkas di sini hanya digunakan suite pengujian dan pemeriksaan kompatibilitas.
Aplikasi standar meminta input pengguna dan tidak memuat fixture otomatis.

- `tangki/pengamatan.csv` dan `tangki/parameter.json`: acuan numerik lama.
- `studi_suhu.json` dan `studi_pertumbuhan.json`: kasus bertanda, satuan, serta
  penghubung CLI–web yang dipakai pengujian otomatis.

Gambar untuk pengujian dibuat dalam direktori sementara, bukan disalin dari
keluaran grafik lama. Hasil studi pengguna tetap dibuat pada `hasil/studi_kasus/`.
