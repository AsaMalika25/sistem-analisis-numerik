"""Interpolasi, regresi dan visualisasi PNG 300 dpi — Anggota 2."""
from __future__ import annotations

from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")  # Keluaran berupa berkas; tetap berjalan tanpa layar/GUI.
import matplotlib.pyplot as plt
import numpy as np

Data = Sequence[float] | np.ndarray


def _data(x_data: Data, y_data: Data) -> tuple[np.ndarray, np.ndarray]:
    x, y = np.asarray(x_data, dtype=float), np.asarray(y_data, dtype=float)
    if x.ndim != 1 or y.ndim != 1 or not x.size or x.shape != y.shape:
        raise ValueError("x dan y harus vektor tidak kosong dengan panjang sama.")
    if not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("Seluruh data harus berupa bilangan hingga.")
    if len(np.unique(x)) != len(x):
        raise ValueError("Titik waktu duplikat tidak diperbolehkan.")
    return x, y


def interpolasi_lagrange(x_data: Data, y_data: Data, x_eval: float | np.ndarray) -> float | np.ndarray:
    """Evaluasi langsung basis Lagrange untuk satu atau banyak titik."""
    x, y = _data(x_data, y_data)
    evaluasi = np.asarray(x_eval, dtype=float)
    if not np.isfinite(evaluasi).all():
        raise ValueError("Titik evaluasi harus hingga.")
    hasil = np.zeros_like(evaluasi, dtype=float)
    with np.errstate(over="raise", invalid="raise", divide="raise"):
        try:
            for i in range(len(x)):
                basis = np.ones_like(evaluasi, dtype=float)
                for j in range(len(x)):
                    if i != j:
                        basis *= (evaluasi - x[j]) / (x[i] - x[j])
                hasil += y[i] * basis
        except FloatingPointError as exc:
            raise ValueError("Perhitungan Lagrange tidak stabil untuk data ini.") from exc
    return float(hasil) if hasil.ndim == 0 else hasil


def regresi_polinomial(x_data: Data, y_data: Data, derajat: int = 2) -> dict[str, Any]:
    """Least squares np.polyfit; R²=NaN untuk data y yang semuanya sama."""
    x, y = _data(x_data, y_data)
    if isinstance(derajat, (bool, np.bool_)) or not isinstance(derajat, (int, np.integer)) or not 0 <= derajat < len(x):
        raise ValueError("Derajat harus bulat nonnegatif dan lebih kecil dari jumlah titik.")
    koef, _, rank, _, _ = np.polyfit(x, y, derajat, full=True)
    if rank < derajat + 1 or not np.isfinite(koef).all():
        raise ValueError("Regresi tidak memiliki rank penuh; periksa skala/titik data.")
    model = np.poly1d(koef)
    prediksi = model(x)
    ss_res = float(np.sum((y - prediksi) ** 2))
    ss_tot = float(np.sum((y - np.mean(y)) ** 2))
    if not np.isfinite([ss_res, ss_tot]).all():
        raise ValueError("Perhitungan regresi melampaui rentang floating-point.")
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 and not np.all(y == y[0]) else float("nan")
    return {"koefisien": koef, "model": model, "r2": float(r2)}


def _figur(judul: str, xlabel: str = "Waktu (menit)", ylabel: str = "Debit (liter/menit)") -> tuple:
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.set(title=judul, xlabel=xlabel, ylabel=ylabel)
    ax.grid(alpha=0.25)
    return fig, ax


def _simpan(fig: Any, ax: Any, nama_file: str | Path) -> None:
    try:
        tujuan = Path(nama_file)
        tujuan.parent.mkdir(parents=True, exist_ok=True)
        ax.legend(fontsize=9)
        fig.tight_layout()
        fig.savefig(tujuan, dpi=300)
    finally:
        plt.close(fig)


def _evaluasi(f: Callable, x: np.ndarray) -> np.ndarray:
    y = np.asarray([float(f(float(t))) for t in x])
    if not np.isfinite(y).all():
        raise ValueError("Nilai fungsi pada grafik harus hingga.")
    return y


def plot_akar_fungsi(f: Callable, akar: float, rentang: tuple[float, float], judul: str, nama_file: str | Path) -> None:
    x = np.linspace(*rentang, 400)
    y = _evaluasi(f, x)
    fig, ax = _figur(judul, ylabel="Q(t) − target (liter/menit)")
    ax.plot(x, y, label="Q(t) − target", linewidth=2)
    ax.axhline(0, color="black", linestyle="--", linewidth=0.8)
    ax.scatter([akar], [float(f(akar))], color="crimson", zorder=4, label=f"Akar ≈ {akar:.6f} menit")
    _simpan(fig, ax, nama_file)


def plot_konvergensi(
    riwayat: dict[str, tuple[np.ndarray, int]], akar_eksak: float,
    judul: str, nama_file: str | Path,
) -> None:
    """Setiap metode dipasangkan dengan riwayat dan indeks kolom akarnya."""
    fig, ax = _figur(judul, "Iterasi", "Galat mutlak (menit); lantai 1e−16")
    for nama, (tabel, kolom) in riwayat.items():
        if len(tabel):
            galat = np.abs(tabel[:, kolom] - akar_eksak)
            ax.semilogy(tabel[:, 0], np.maximum(galat, 1e-16), "o-", markersize=4, label=nama)
    _simpan(fig, ax, nama_file)


def plot_kurva_data(
    x_data: Data, y_data: Data, x_grid: Data, y_grid: Data,
    label_kurva: str, judul: str, nama_file: str | Path,
    model_acuan: Callable | None = None,
) -> None:
    x, y = _data(x_data, y_data)
    grid, kurva = np.asarray(x_grid), np.asarray(y_grid)
    if grid.shape != kurva.shape or grid.ndim != 1 or not np.isfinite([grid, kurva]).all():
        raise ValueError("Grid dan kurva harus vektor hingga dengan bentuk sama.")
    fig, ax = _figur(judul)
    ax.scatter(x, y, label="Data simulasi", color="black", zorder=4)
    ax.plot(grid, kurva, label=label_kurva, linewidth=2)
    if model_acuan is not None:
        ax.plot(grid, _evaluasi(model_acuan, grid), "--", label="Model kalibrasi", alpha=0.8)
    _simpan(fig, ax, nama_file)


def plot_area_integral(
    f: Callable, a: float, b: float, x_pias: Data, y_pias: Data,
    judul: str, nama_file: str | Path,
) -> None:
    grid = np.linspace(a, b, 400)
    kurva = _evaluasi(f, grid)
    x, y = _data(x_pias, y_pias)
    fig, ax = _figur(judul)
    ax.plot(grid, kurva, label="Model debit", linewidth=2)
    ax.fill_between(x, y, alpha=0.25, label="Pias trapesium")
    ax.plot(x, y, "o-", markersize=3, label="Titik dan sisi atas pias")
    ax.vlines(x, 0, y, colors="gray", linewidth=0.6)
    ax.set_ylim(bottom=0)
    _simpan(fig, ax, nama_file)


def plot_galat(jumlah_pias: Data, galat_trapezoidal: Data, galat_simpson: Data, nama_file: str | Path) -> None:
    fig, ax = _figur("Galat integrasi terhadap jumlah pias", "Jumlah pias n", "Galat mutlak (liter); lantai 1e−16")
    for nama, nilai in [("Trapezoidal", galat_trapezoidal), ("Simpson 1/3", galat_simpson)]:
        ax.loglog(jumlah_pias, np.maximum(nilai, 1e-16), "o-", label=nama)
    _simpan(fig, ax, nama_file)


def plot_solusi_gauss(A: np.ndarray, b: np.ndarray, solusi: np.ndarray, nama_file: str | Path) -> None:
    fig, ax = _figur("Pemeriksaan solusi Eliminasi Gauss", "Persamaan ke-", "Debit (liter/menit)")
    baris = np.arange(1, len(b) + 1)
    ax.bar(baris - 0.18, b, 0.36, label="Ruas kanan b")
    ax.bar(baris + 0.18, A @ solusi, 0.36, label="Hasil Ax")
    ax.set_xticks(baris)
    _simpan(fig, ax, nama_file)
