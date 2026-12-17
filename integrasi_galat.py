"""Kerangka integrasi numerik dan analisis galat — Anggota 3."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any


def trapezoidal(f: Callable, a: float, b: float, n: int) -> dict[str, Any]:
    """TODO: validasi jumlah pias, evaluasi debit, lalu jumlahkan trapesium."""
    raise NotImplementedError("Trapezoidal belum diimplementasikan oleh Anggota 3.")


def simpson_13(f: Callable, a: float, b: float, n: int) -> dict[str, Any]:
    """TODO: wajib n genap >= 2, gunakan bobot interior 4 dan 2."""
    raise NotImplementedError("Simpson 1/3 belum diimplementasikan oleh Anggota 3.")


def hitung_galat(nilai_eksak: float, nilai_numerik: float) -> dict[str, float]:
    """TODO: galat mutlak, relatif, persen; relatif NaN jika nilai eksak nol."""
    raise NotImplementedError("Perhitungan galat belum diimplementasikan oleh Anggota 3.")
