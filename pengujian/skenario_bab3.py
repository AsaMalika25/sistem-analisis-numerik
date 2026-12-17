"""Skenario numerik aktual untuk tabel Bab III, terpisah dari suite regresi sistem.

Fixture tetap mengikuti data PDF agar nilai harapan independen dari parameter aktif.
Setiap skenario benar-benar memanggil fungsi; status ditentukan dari keluarannya.
"""
from __future__ import annotations

from collections.abc import Callable
from datetime import datetime, timedelta, timezone
import json
import math
import platform
from typing import Any

import numpy as np

from akar_spl import bisection, eliminasi_gauss, newton_raphson
from integrasi_galat import hitung_galat, simpson_13, trapezoidal
from kurva_visual import interpolasi_lagrange, regresi_polinomial


def _ringkas(nilai: Any) -> str:
    if isinstance(nilai, np.ndarray):
        return np.array2string(nilai, precision=9, separator=", ")
    if isinstance(nilai, dict):
        data = {k: v for k, v in nilai.items() if k not in {"riwayat", "x", "y", "model"}}
        return json.dumps(data, ensure_ascii=False, default=lambda v: v.tolist() if isinstance(v, np.ndarray) else str(v))
    return str(nilai)


def jalankan_skenario_bab3() -> dict[str, Any]:
    """Hasil numerik/penolakan aktual, bukan daftar rencana atau status hardcode."""
    t = np.arange(5.)
    q_data = np.array([4., 7.2, 12., 18.8, 28.])
    q = lambda x: x * x + 2 * x + 4
    f = lambda x: q(x) - 20
    df = lambda x: 2 * x + 2
    akar = math.sqrt(17) - 1
    A = np.array([[0., 0., 1.], [4., 2., 1.], [16., 4., 1.]])
    b = np.array([4., 12., 28.])
    hasil: list[dict[str, str]] = []

    def regresi_pdf() -> dict[str, Any]:
        hasil_regresi = regresi_polinomial(t, q_data, 2)
        return {**hasil_regresi, 'prediksi_2_5': float(hasil_regresi['model'](2.5))}

    def uji(kategori: str, metode: str, nama: str, masukan: str, ekspektasi: str,
            operasi: Callable[[], Any], cocok: Callable[[Any], bool] | None = None,
            kesalahan: type[Exception] | None = None) -> None:
        try:
            nilai = operasi()
            aktual = _ringkas(nilai)
            lulus = kesalahan is None and cocok is not None and bool(cocok(nilai))
        except Exception as exc:
            # Kegagalan satu kasus tetap dicatat agar kasus lain dapat diperiksa.
            aktual = f"{type(exc).__name__}: {exc}"
            lulus = kesalahan is not None and isinstance(exc, kesalahan)
        hasil.append({"id": f"TC-{len(hasil) + 1:02}", "kategori": kategori, "metode": metode,
                      "skenario": nama, "input": masukan, "diharapkan": ekspektasi,
                      "aktual": aktual, "status": "LULUS" if lulus else "GAGAL"})

    uji("Normal", "Bisection", "Waktu target debit", "f=t²+2t−16; [3,4]; tol=1e-6; maks=100",
        "Akar ≈ √17−1, galat < 1e-6; konvergen", lambda: bisection(f, 3, 4),
        lambda r: r['konvergen'] and abs(r['akar'] - akar) < 1e-6)
    uji("Normal", "Newton-Raphson", "Waktu target debit", "f=t²+2t−16; f′=2t+2; x0=3; tol=1e-6",
        "Akar ≈ √17−1, galat < 1e-6; konvergen", lambda: newton_raphson(f, df, 3),
        lambda r: r['konvergen'] and abs(r['akar'] - akar) < 1e-6)
    uji("Normal", "Gauss", "Pivot pertama nol tetapi dapat ditukar", "A=[[0,0,1],[4,2,1],[16,4,1]], b=[4,12,28]",
        "Koefisien [1,2,4], toleransi 1e-12", lambda: eliminasi_gauss(A, b),
        lambda r: np.allclose(r, [1, 2, 4], rtol=0, atol=1e-12))
    uji("Normal", "Lagrange", "Evaluasi debit", "t=[0,1,2,3,4]; Q=[4,7.2,12,18.8,28]; evaluasi=2.5",
        "15.125 liter/menit, toleransi 1e-9", lambda: interpolasi_lagrange(t, q_data, 2.5),
        lambda r: math.isclose(float(r), 15.125, rel_tol=0, abs_tol=1e-9))
    uji("Normal", "Regresi", "Regresi kuadratik seluruh data", "Lima titik PDF; derajat=2",
        "Koefisien [1,1.96,4.08]; prediksi Q(2.5)=15.23; toleransi 1e-9",
        regresi_pdf,
        lambda r: np.allclose(r['koefisien'], [1, 1.96, 4.08], rtol=0, atol=1e-9)
        and math.isclose(r['prediksi_2_5'], 15.23, rel_tol=0, abs_tol=1e-9))
    uji("Normal", "Trapezoidal", "Volume pengisian", "Q=t²+2t+4; [0,4]; n=10",
        "53.44 liter, toleransi 1e-9", lambda: trapezoidal(q, 0, 4, 10),
        lambda r: math.isclose(r['hasil'], 53.44, rel_tol=0, abs_tol=1e-9))
    uji("Normal", "Simpson 1/3", "Volume pengisian", "Q=t²+2t+4; [0,4]; n=10",
        "160/3 liter, toleransi 1e-9", lambda: simpson_13(q, 0, 4, 10),
        lambda r: math.isclose(r['hasil'], 160 / 3, rel_tol=0, abs_tol=1e-9))
    uji("Batas", "Bisection", "Interval tanpa perubahan tanda", "f=t²+2t−16; interval=[0,2]",
        "ValueError: tanda fungsi harus berlawanan", lambda: bisection(f, 0, 2), kesalahan=ValueError)
    uji("Batas", "Bisection", "Akar di ujung interval", "f(x)=x; interval=[0,1]",
        "Akar 0; konvergen tanpa iterasi", lambda: bisection(lambda x: x, 0, 1),
        lambda r: r['akar'] == 0 and r['iterasi'] == 0 and r['konvergen'])
    uji("Batas", "Newton-Raphson", "Pembagian oleh turunan nol", "f=t²+2t−16; f′=2t+2; x0=−1",
        "ZeroDivisionError sebelum pembagian dilakukan", lambda: newton_raphson(f, df, -1), kesalahan=ZeroDivisionError)
    uji("Batas", "Gauss", "Matriks singular", "A=[[1,2],[2,4]]; b=[1,2]",
        "LinAlgError: tidak ada solusi tunggal", lambda: eliminasi_gauss([[1, 2], [2, 4]], [1, 2]),
        kesalahan=np.linalg.LinAlgError)
    uji("Batas", "Gauss", "Dimensi tidak sesuai", "A berukuran 2×2, b hanya satu elemen",
        "ValueError", lambda: eliminasi_gauss([[1, 0], [0, 1]], [1]), kesalahan=ValueError)
    uji("Batas", "Lagrange", "Titik waktu duplikat", "x=[0,0]; y=[4,7]; evaluasi=0.5",
        "ValueError sebelum pembagian dengan penyebut nol", lambda: interpolasi_lagrange([0, 0], [4, 7], .5),
        kesalahan=ValueError)
    uji("Batas", "Lagrange", "Jumlah titik tidak sesuai", "x=[0,1]; y=[4]; evaluasi=0.5",
        "ValueError", lambda: interpolasi_lagrange([0, 1], [4], .5), kesalahan=ValueError)
    uji("Batas", "Regresi", "Derajat terlalu tinggi", "Lima titik PDF; derajat=5",
        "ValueError: derajat harus lebih kecil dari jumlah titik", lambda: regresi_polinomial(t, q_data, 5),
        kesalahan=ValueError)
    uji("Batas", "Trapezoidal", "Jumlah pias nol", "Q=t²+2t+4; [0,4]; n=0",
        "ValueError", lambda: trapezoidal(q, 0, 4, 0), kesalahan=ValueError)
    uji("Batas", "Simpson 1/3", "Jumlah pias ganjil", "Q=t²+2t+4; [0,4]; n=5",
        "ValueError: n harus bulat genap >=2", lambda: simpson_13(q, 0, 4, 5), kesalahan=ValueError)
    uji("Batas", "Simpson 1/3", "Jumlah pias pecahan", "Q=t²+2t+4; [0,4]; n=2.5",
        "ValueError", lambda: simpson_13(q, 0, 4, 2.5), kesalahan=ValueError)
    uji("Batas", "Galat", "Pembanding nol", "nilai_eksak=0; nilai_numerik=5",
        "Galat mutlak=5; relatif/persen tidak terdefinisi (NaN)", lambda: hitung_galat(0, 5),
        lambda r: r['galat_mutlak'] == 5 and math.isnan(r['galat_relatif']) and math.isnan(r['galat_persen']))
    uji("Batas", "Bisection", "Maksimum iterasi tercapai", "f=t²+2t−16; [3,4]; max_iter=1",
        "konvergen=False, bukan hasil yang dinyatakan sukses", lambda: bisection(f, 3, 4, max_iter=1),
        lambda r: not r['konvergen'])
    uji("Batas", "Trapezoidal", "Fungsi menghasilkan NaN", "f(x)=NaN; [0,4]; n=10",
        "ValueError", lambda: trapezoidal(lambda x: float('nan'), 0, 4, 10), kesalahan=ValueError)
    uji("Batas", "Simpson 1/3", "Interval berdurasi nol", "Q=t²+2t+4; [1,1]; n=10",
        "Volume=0 liter", lambda: simpson_13(q, 1, 1, 10), lambda r: r['hasil'] == 0)

    return {"waktu_wib": datetime.now(timezone(timedelta(hours=7))).isoformat(timespec='seconds'),
            "python": platform.python_version(), "numpy": np.__version__, "sistem": platform.system(),
            "catatan": "Skenario memakai fixture tetap dari PDF dan masukan batas, bukan parameter aktif pada bagian 3.1. Penolakan input yang sesuai harapan diberi status LULUS.",
            "total": len(hasil), "lulus": sum(r['status'] == 'LULUS' for r in hasil),
            "gagal": sum(r['status'] == 'GAGAL' for r in hasil), "skenario": hasil}
