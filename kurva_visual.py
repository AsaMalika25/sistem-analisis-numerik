"""Kerangka interpolasi, regresi, dan grafik Matplotlib — Anggota 2.

Simpan grafik PNG otomatis pada grafik/ dengan resolusi 300 dpi.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

import numpy as np

Data = Sequence[float] | np.ndarray


def interpolasi_lagrange(
    x_data: Data, y_data: Data, x_eval: float | np.ndarray,
) -> float | np.ndarray:
    """TODO: validasi titik duplikat dan evaluasi basis Lagrange."""
    raise NotImplementedError("Interpolasi Lagrange belum diimplementasikan.")


def regresi_polinomial(x_data: Data, y_data: Data, derajat: int = 2) -> dict[str, Any]:
    """TODO: np.polyfit, np.poly1d, koefisien dan koefisien determinasi R²."""
    raise NotImplementedError("Regresi polinomial belum diimplementasikan.")


def plot_akar_fungsi(
    f: Callable, akar: float, rentang: tuple[float, float],
    judul: str, nama_file: str | Path,
) -> None:
    """TODO: gambar f(t) = Q(t) − 20 dan tandai akar numerik."""
    raise NotImplementedError("Grafik akar belum diimplementasikan.")


def plot_konvergensi(
    riwayat: np.ndarray, akar_eksak: float, judul: str, nama_file: str | Path,
) -> None:
    """TODO: gambar galat mutlak terhadap iterasi; sesuaikan kolom tiap metode."""
    raise NotImplementedError("Grafik konvergensi belum diimplementasikan.")


def plot_kurva_data(
    x_data: Data, y_data: Data, x_grid: Data, y_grid: Data,
    label_kurva: str, judul: str, nama_file: str | Path,
) -> None:
    """TODO: gambar data pengamatan bersama kurva interpolasi/regresi."""
    raise NotImplementedError("Grafik kurva data belum diimplementasikan.")


def plot_area_integral(
    f: Callable, a: float, b: float, x_pias: Data, y_pias: Data,
    judul: str, nama_file: str | Path,
) -> None:
    """TODO: gambar area integral dan pias trapesium sesuai metode."""
    raise NotImplementedError("Grafik integrasi belum diimplementasikan.")


def plot_galat(
    jumlah_pias: Data, galat_trapezoidal: Data, galat_simpson: Data,
    nama_file: str | Path,
) -> None:
    """TODO: bandingkan galat integrasi pada beberapa jumlah pias."""
    raise NotImplementedError("Grafik galat belum diimplementasikan.")
