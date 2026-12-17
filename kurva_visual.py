"""Interpolasi, regresi dan visualisasi PNG 300 dpi — Anggota 2."""
from __future__ import annotations

from collections.abc import Callable, Sequence
from html import escape
import os
from pathlib import Path
from typing import Any
from urllib.parse import quote
import webbrowser

import matplotlib
matplotlib.use("Agg")  # Render PNG; galeri lokal dibuka memakai browser bawaan.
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
        else:
            ax.semilogy([0], [1e-16], "o", label=f"{nama}: akar ditemukan sebelum iterasi")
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
    judul: str, nama_file: str | Path, metode: str = "trapezoidal",
) -> None:
    grid = np.linspace(a, b, 400)
    kurva = _evaluasi(f, grid)
    if a == b:
        x_pias, y_pias = [a], [float(f(a))]
    x, y = _data(x_pias, y_pias)
    fig, ax = _figur(judul)
    ax.plot(grid, kurva, label="Model debit", linewidth=2)
    if metode == "simpson":
        ax.fill_between(grid, kurva, alpha=0.25, label="Area integral (Simpson 1/3)")
        ax.plot(x, y, "o", markersize=3, label="Titik pias Simpson")
    else:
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
    fig, ax = _figur("Pemeriksaan solusi Eliminasi Gauss", "Persamaan ke-", "Nilai ruas kanan")
    baris = np.arange(1, len(b) + 1)
    ax.bar(baris - 0.18, b, 0.36, label="Ruas kanan b")
    ax.bar(baris + 0.18, A @ solusi, 0.36, label="Hasil Ax")
    ax.set_xticks(baris)
    _simpan(fig, ax, nama_file)


def tampilkan_grafik(
    berkas: Sequence[Path], judul: str = "Grafik Analisis Tangki Air", *,
    buka: bool = True, nama_file: Path | None = None,
) -> Path:
    """Buat galeri HTML offline dan buka lewat browser; tidak memerlukan GUI Python.

    Pembukaan browser gagal tidak menghapus PNG/HTML atau menggagalkan hitungan.
    Tautan relatif menjaga galeri tetap dapat dipindahkan bersama folder grafik.
    """
    gambar = [Path(p).resolve() for p in berkas]
    if not gambar:
        raise ValueError("Minimal satu gambar diperlukan untuk tampilan grafik.")
    for p in gambar:
        if not p.is_file():
            raise FileNotFoundError(f"Gambar tidak ditemukan: {p}")
    halaman = Path(nama_file).resolve() if nama_file else gambar[0].parent / "index.html"
    halaman.parent.mkdir(parents=True, exist_ok=True)
    kartu = []
    for nomor, p in enumerate(gambar, 1):
        sumber = escape(quote(os.path.relpath(p, halaman.parent).replace(os.sep, "/"), safe="/"), quote=True)
        label = escape(p.stem.replace("_", " ").title())
        kartu.append(
            f'<article><h2><span>{nomor:02}</span> {label}</h2>'
            f'<a href="{sumber}" target="_blank" rel="noopener" aria-label="Perbesar {label}">'
            f'<img src="{sumber}" alt="{label}"></a>'
            '<p>Klik gambar untuk memperbesar.</p></article>'
        )
    dokumen = '''<!doctype html>
<html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>JUDUL</title><style>
* { box-sizing: border-box; }
body { margin: 0; font-family: system-ui, sans-serif; background: #f0f4f8; color: #172d43; }
header { padding: 36px max(24px, calc((100% - 1400px)/2)); background: #102e46; color: white; }
header p { color: #c5dfed; line-height: 1.6; }
h1 { font-size: clamp(24px, 4vw, 36px); margin: 10px 0; }
small { text-transform: uppercase; letter-spacing: 2px; color: #83dacf; }
main { max-width: 1448px; padding: 24px; margin: auto; display: grid; grid-template-columns: repeat(auto-fit,minmax(min(100%,560px),1fr)); gap: 24px; }
article { background: white; border: 1px solid #d9e3eb; border-radius: 14px; overflow: hidden; }
h2 { font-size: 18px; margin: 0; padding: 20px 24px 8px; }
h2 span { color: #237f90; margin-right: 8px; }
img { display: block; width: 100%; height: auto; }
article p { color: #526d7e; font-size: 13px; padding: 0 24px 12px; }
a:focus-visible { outline: 3px solid #147d92; outline-offset: -3px; display: block; }
footer { max-width: 1400px; padding: 0 24px 32px; margin: auto; color: #526d7e; font-size: 13px; }
</style></head><body><header><small>Komputasi Numerik</small><h1>JUDUL</h1>
<p>Visualisasi hasil perhitungan debit dan volume pengisian tangki air.</p>
</header><main>KARTU</main><footer>Data simulasi akademik. Grafik PNG tetap tersimpan pada folder yang sama.</footer></body></html>'''
    dokumen = dokumen.replace("JUDUL", escape(judul)).replace("KARTU", "\n".join(kartu))
    halaman.write_text(dokumen, encoding="utf-8")
    print(f"Tampilan grafik: {halaman}")
    if buka:
        try:
            diterima = webbrowser.open(halaman.as_uri(), new=2)
        except (OSError, webbrowser.Error):
            diterima = False
        if diterima:
            print("Tampilan grafik dibuka di browser.")
        else:
            print("Browser belum terbuka. Buka berkas HTML di atas untuk melihat grafik.")
    return halaman
