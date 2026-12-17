"""Akar persamaan dan SPL: Bisection, Newton-Raphson, Gauss — Anggota 1."""
from __future__ import annotations

from collections.abc import Callable, Sequence
from typing import TypedDict

import numpy as np


class HasilAkar(TypedDict):
    akar: float
    iterasi: int
    riwayat: np.ndarray
    konvergen: bool
    alasan: str


def _nilai(f: Callable[[float], float], x: float) -> float:
    """Tolak nilai fungsi tidak hingga sebelum masuk ke iterasi berikutnya."""
    nilai = float(f(x))
    if not np.isfinite(nilai):
        raise ValueError(f"Nilai fungsi harus hingga pada x={x}.")
    return nilai


def _parameter(tol: float, max_iter: int) -> None:
    if not np.isfinite(tol) or tol <= 0:
        raise ValueError("Toleransi harus positif dan hingga.")
    if isinstance(max_iter, (bool, np.bool_)) or not isinstance(max_iter, (int, np.integer)) or max_iter < 1:
        raise ValueError("Maksimum iterasi harus bilangan bulat positif.")


def _hasil(akar: float, riwayat: list, konvergen: bool, alasan: str) -> HasilAkar:
    return {"akar": float(akar), "iterasi": len(riwayat),
            "riwayat": np.asarray(riwayat, dtype=float).reshape(-1, 6),
            "konvergen": konvergen, "alasan": alasan}


def bisection(
    f: Callable[[float], float], a: float, b: float,
    tol: float = 1e-6, max_iter: int = 100,
) -> HasilAkar:
    """Bagi interval kontinu bertanda berlawanan; simpan enam kolom riwayat."""
    _parameter(tol, max_iter)
    a, b = float(a), float(b)
    if not np.isfinite([a, b]).all() or a >= b:
        raise ValueError("Batas interval harus hingga dan a < b.")
    fa, fb = _nilai(f, a), _nilai(f, b)
    for x, fx in ((a, fa), (b, fb)):
        if fx == 0:
            return _hasil(x, [], True, "Akar tepat pada ujung interval.")
    if np.signbit(fa) == np.signbit(fb):
        raise ValueError("Interval harus memiliki tanda fungsi berlawanan.")

    riwayat: list = []
    for iterasi in range(1, max_iter + 1):
        c = 0.5 * a + 0.5 * b
        fc = _nilai(f, c)
        galat = abs(0.5 * b - 0.5 * a)
        riwayat.append((iterasi, a, b, c, fc, galat))
        if fc == 0 or galat < tol:
            return _hasil(c, riwayat, True, "Toleransi interval atau akar tepat tercapai.")
        if c == a or c == b:
            return _hasil(c, riwayat, False, "Batas ketelitian floating-point tercapai.")
        if np.signbit(fa) != np.signbit(fc):
            b = c
        else:
            a, fa = c, fc
    return _hasil(c, riwayat, False, "Maksimum iterasi tercapai.")


def newton_raphson(
    f: Callable[[float], float], df: Callable[[float], float], x0: float,
    tol: float = 1e-6, max_iter: int = 100,
) -> HasilAkar:
    """Iterasi Newton dengan pemeriksaan turunan, residual, dan stagnasi."""
    _parameter(tol, max_iter)
    x = float(x0)
    if not np.isfinite(x):
        raise ValueError("Tebakan awal harus hingga.")
    if _nilai(f, x) == 0:
        return _hasil(x, [], True, "Tebakan awal sudah merupakan akar.")
    riwayat: list = []
    for iterasi in range(1, max_iter + 1):
        fx, dfx = _nilai(f, x), _nilai(df, x)
        if abs(dfx) < 1e-14:
            raise ZeroDivisionError(f"Turunan mendekati nol pada iterasi {iterasi} (x={x}).")
        x_baru = x - fx / dfx
        if not np.isfinite(x_baru):
            raise ValueError("Iterasi Newton menghasilkan nilai tidak hingga.")
        langkah = abs(x_baru - x)
        residual = abs(_nilai(f, x_baru))
        riwayat.append((iterasi, x, fx, dfx, x_baru, langkah))
        # Langkah kecil saja belum membuktikan akar: periksa juga residualnya.
        if residual < 1e-14 or (langkah < tol and residual <= tol):
            return _hasil(x_baru, riwayat, True, "Toleransi langkah dan residual tercapai.")
        if x_baru == x:
            return _hasil(x_baru, riwayat, False, "Iterasi stagnan dengan residual terlalu besar.")
        x = x_baru
    return _hasil(x, riwayat, False, "Maksimum iterasi tercapai.")


def eliminasi_gauss(
    A: Sequence[Sequence[float]] | np.ndarray,
    b: Sequence[float] | np.ndarray,
) -> np.ndarray:
    """Selesaikan Ax=b dengan partial pivoting, tanpa mengubah data pemanggil."""
    matriks, ruas = np.asarray(A, dtype=float), np.asarray(b, dtype=float)
    if matriks.ndim != 2 or matriks.shape[0] == 0 or matriks.shape[0] != matriks.shape[1]:
        raise ValueError("A harus berupa matriks persegi tidak kosong.")
    n = matriks.shape[0]
    if ruas.shape == (n, 1):
        ruas = ruas[:, 0]
    if ruas.shape != (n,):
        raise ValueError("Dimensi vektor b tidak sesuai dengan matriks A.")
    if not np.isfinite(matriks).all() or not np.isfinite(ruas).all():
        raise ValueError("Matriks dan ruas kanan harus berisi bilangan hingga.")
    augmented = np.column_stack((matriks, ruas))
    skala = float(np.max(np.abs(matriks)))
    ambang = np.finfo(float).eps * n * skala
    if skala == 0:
        raise np.linalg.LinAlgError("Matriks singular.")
    try:
        with np.errstate(over="raise", invalid="raise", divide="raise"):
            for k in range(n):
                pivot = k + int(np.argmax(np.abs(augmented[k:, k])))
                if abs(augmented[pivot, k]) <= ambang:
                    raise np.linalg.LinAlgError("Matriks singular atau hampir singular.")
                if pivot != k:
                    augmented[[k, pivot]] = augmented[[pivot, k]]
                for i in range(k + 1, n):
                    faktor = augmented[i, k] / augmented[k, k]
                    augmented[i, k:] -= faktor * augmented[k, k:]
            solusi = np.zeros(n)
            for i in range(n - 1, -1, -1):
                solusi[i] = (augmented[i, n] - augmented[i, i + 1:n] @ solusi[i + 1:]) / augmented[i, i]
    except FloatingPointError as exc:
        raise ValueError("Operasi Gauss melampaui rentang bilangan floating-point.") from exc
    if not np.isfinite(solusi).all():
        raise ValueError("Solusi Gauss tidak hingga.")
    return solusi
