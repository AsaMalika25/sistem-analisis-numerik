"""Kerangka menu utama studi kasus tangki air — Anggota 1.

Tahap berikutnya: hubungkan menu dengan tiga modul algoritma dan ekspor hasil.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main() -> None:
    """Tampilkan data dan status kerangka; belum menjalankan algoritma numerik."""
    try:
        with (ROOT / "data/pengamatan.csv").open(encoding="utf-8", newline="") as berkas:
            data = list(csv.DictReader(berkas))
        with (ROOT / "data/parameter.json").open(encoding="utf-8") as berkas:
            parameter = json.load(berkas)
    except (OSError, csv.Error, json.JSONDecodeError) as exc:
        raise SystemExit(f"Gagal membaca data studi kasus: {exc}") from exc

    print("SISTEM ANALISIS TANGKI AIR — KERANGKA PROYEK")
    print("Waktu (menit) | Debit (liter/menit)")
    for baris in data:
        print(f"{baris['waktu_menit']:>13} | {baris['debit_liter_per_menit']}")
    print(f"Target debit: {parameter['target_debit_liter_per_menit']} liter/menit")
    print("Status: struktur siap. Fungsi algoritma masih perlu diimplementasikan.")
    print("Lihat docs/kontrak_fungsi.md dan pengujian/skenario.md.")


if __name__ == "__main__":
    main()
