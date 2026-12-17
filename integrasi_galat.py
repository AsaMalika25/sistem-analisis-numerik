"""Integrasi numerik dan analisis galat — Anggota 3."""
from __future__ import annotations

from collections.abc import Callable
from typing import TypedDict

import numpy as np


class HasilIntegral(TypedDict):
    hasil: float
    x: np.ndarray
    y: np.ndarray
    n: int
    h: float


def _pias(f: Callable[[float], float], a: float, b: float, n: int) -> tuple:
    if isinstance(n, (bool, np.bool_)) or not isinstance(n, (int, np.integer)) or n < 1:
        raise ValueError("Jumlah pias n harus bilangan bulat positif.")
    a, b = float(a), float(b)
    if not np.isfinite([a, b]).all() or not np.isfinite(b - a):
        raise ValueError("Batas integrasi dan panjang interval harus hingga.")
    x = np.linspace(a, b, n + 1)
    # Evaluasi skalar juga mendukung fungsi math, bukan hanya fungsi NumPy.
    y = np.asarray([float(f(float(t))) for t in x])
    if not np.isfinite(y).all():
        raise ValueError("Fungsi integrasi menghasilkan nilai tidak hingga.")
    return x, y, (b - a) / n


def _hasil(nilai: float, x: np.ndarray, y: np.ndarray, n: int, h: float) -> HasilIntegral:
    if not np.isfinite(nilai):
        raise ValueError("Hasil integrasi tidak hingga.")
    return {"hasil": float(nilai), "x": x, "y": y, "n": int(n), "h": float(h)}


def trapezoidal(f: Callable[[float], float], a: float, b: float, n: int) -> HasilIntegral:
    """Aturan trapesium komposit; interval terbalik memberi integral negatif."""
    x, y, h = _pias(f, a, b, n)
    nilai = h * (0.5 * y[0] + np.sum(y[1:-1]) + 0.5 * y[-1])
    return _hasil(nilai, x, y, n, h)


def simpson_13(f: Callable[[float], float], a: float, b: float, n: int) -> HasilIntegral:
    """Aturan Simpson 1/3 komposit dengan n genap minimal dua."""
    if isinstance(n, (bool, np.bool_)) or not isinstance(n, (int, np.integer)) or n < 2 or n % 2:
        raise ValueError("Jumlah pias Simpson 1/3 harus bilangan bulat genap >= 2.")
    x, y, h = _pias(f, a, b, n)
    nilai = h / 3 * (y[0] + 4 * np.sum(y[1:-1:2]) + 2 * np.sum(y[2:-1:2]) + y[-1])
    return _hasil(nilai, x, y, n, h)


def hitung_galat(nilai_eksak: float, nilai_numerik: float) -> dict[str, float]:
    """Galat relatif dan persen tidak terdefinisi (NaN) jika pembanding nol."""
    eksak, numerik = float(nilai_eksak), float(nilai_numerik)
    if not np.isfinite([eksak, numerik]).all():
        raise ValueError("Nilai eksak dan numerik harus hingga.")
    mutlak = abs(eksak - numerik)
    if not np.isfinite(mutlak):
        raise ValueError("Galat mutlak melampaui rentang floating-point.")
    relatif = mutlak / abs(eksak) if eksak != 0 else float("nan")
    return {"galat_mutlak": mutlak, "galat_relatif": relatif, "galat_persen": relatif * 100}
