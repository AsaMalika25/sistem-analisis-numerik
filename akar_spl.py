"""Kerangka akar persamaan dan SPL — Anggota 1.

Kontrak keluaran dan kondisi batas: docs/kontrak_fungsi.md.
Fungsi sengaja menolak pemanggilan sampai algoritma selesai dikerjakan.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from typing import Any

import numpy as np


def bisection(
    f: Callable[[float], float], a: float, b: float,
    tol: float = 1e-6, max_iter: int = 100,
) -> dict[str, Any]:
    """TODO: validasi interval, cek akar ujung, lalu iterasi pembagian dua."""
    raise NotImplementedError("Bisection belum diimplementasikan oleh Anggota 1.")


def newton_raphson(
    f: Callable[[float], float], df: Callable[[float], float], x0: float,
    tol: float = 1e-6, max_iter: int = 100,
) -> dict[str, Any]:
    """TODO: iterasi Newton, pemeriksaan turunan nol dan status konvergensi."""
    raise NotImplementedError("Newton-Raphson belum diimplementasikan oleh Anggota 1.")


def eliminasi_gauss(
    A: Sequence[Sequence[float]] | np.ndarray,
    b: Sequence[float] | np.ndarray,
) -> np.ndarray:
    """TODO: validasi dimensi, partial pivoting, eliminasi, substitusi balik."""
    raise NotImplementedError("Eliminasi Gauss belum diimplementasikan oleh Anggota 1.")
