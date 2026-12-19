"""Interpolasi, regresi dan visualisasi PNG 300 dpi — Anggota 2."""
from __future__ import annotations

from collections.abc import Callable, Sequence
from html import escape
import os
import sys
from pathlib import Path
from typing import Any
from urllib.parse import quote
import webbrowser

import matplotlib
matplotlib.use("Agg")  # Render PNG stabil; jendela Tk memakai canvas terpisah.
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
        raise ValueError("Titik x duplikat tidak diperbolehkan.")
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


def plot_akar_fungsi(f: Callable, akar: float, rentang: tuple[float, float], judul: str, nama_file: str | Path,
                     *, xlabel: str = "Waktu (menit)", ylabel: str = "Q(t) − target (liter/menit)",
                     label_fungsi: str = "Q(t) − target", satuan_akar: str = "menit") -> None:
    x = np.linspace(*rentang, 400)
    y = _evaluasi(f, x)
    fig, ax = _figur(judul, xlabel, ylabel)
    ax.plot(x, y, label=label_fungsi, linewidth=2)
    ax.axhline(0, color="black", linestyle="--", linewidth=0.8)
    ax.scatter([akar], [float(f(akar))], color="crimson", zorder=4, label=f"Akar ≈ {akar:.6f} {satuan_akar}")
    _simpan(fig, ax, nama_file)


def plot_konvergensi(
    riwayat: dict[str, tuple[np.ndarray, int]], akar_eksak: float,
    judul: str, nama_file: str | Path, *, satuan: str = "menit",
) -> None:
    """Setiap metode dipasangkan dengan riwayat dan indeks kolom akarnya."""
    fig, ax = _figur(judul, "Iterasi", f"Galat mutlak ({satuan}); lantai 1e−16")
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
    model_acuan: Callable | None = None, *, xlabel: str = "Waktu (menit)",
    ylabel: str = "Debit (liter/menit)", label_data: str = "Data simulasi",
) -> None:
    x, y = _data(x_data, y_data)
    grid, kurva = np.asarray(x_grid), np.asarray(y_grid)
    if grid.shape != kurva.shape or grid.ndim != 1 or not np.isfinite([grid, kurva]).all():
        raise ValueError("Grid dan kurva harus vektor hingga dengan bentuk sama.")
    fig, ax = _figur(judul, xlabel, ylabel)
    ax.scatter(x, y, label=label_data, color="black", zorder=4)
    ax.plot(grid, kurva, label=label_kurva, linewidth=2)
    if model_acuan is not None:
        ax.plot(grid, _evaluasi(model_acuan, grid), "--", label="Model kalibrasi", alpha=0.8)
    _simpan(fig, ax, nama_file)


def plot_area_integral(
    f: Callable, a: float, b: float, x_pias: Data, y_pias: Data,
    judul: str, nama_file: str | Path, metode: str = "trapezoidal", *,
    xlabel: str = "Waktu (menit)", ylabel: str = "Debit (liter/menit)",
    label_model: str = "Model debit",
) -> None:
    grid = np.linspace(a, b, 400)
    kurva = _evaluasi(f, grid)
    if a == b:
        x_pias, y_pias = [a], [float(f(a))]
    x, y = _data(x_pias, y_pias)
    fig, ax = _figur(judul, xlabel, ylabel)
    ax.plot(grid, kurva, label=label_model, linewidth=2)
    if metode == "simpson":
        ax.fill_between(grid, kurva, alpha=0.25, label="Area integral (Simpson 1/3)")
        ax.plot(x, y, "o", markersize=3, label="Titik pias Simpson")
    else:
        ax.fill_between(x, y, alpha=0.25, label="Pias trapesium")
        ax.plot(x, y, "o-", markersize=3, label="Titik dan sisi atas pias")
    ax.vlines(x, 0, y, colors="gray", linewidth=0.6)
    if np.min(kurva) >= 0 and np.min(y) >= 0:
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


def _buka_jendela_grafik(berkas: Sequence[Path], judul: str) -> None:
    """Canvas Matplotlib dalam satu jendela Tk; hanya gambar tab aktif dimuat."""
    import tkinter as tk
    from tkinter import ttk
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
    from matplotlib.figure import Figure
    from matplotlib.image import imread

    root = tk.Tk()
    try:
        root.title(f"Grafik — {judul}")
        root.geometry("1100x760")
        root.protocol("WM_DELETE_WINDOW",root.quit)
        tabs = ttk.Notebook(root)
        tabs.pack(fill="both",expand=True)
        frames = []
        for path in berkas:
            frame = ttk.Frame(tabs)
            tabs.add(frame,text=path.stem.replace("_"," ").title())
            frames.append(frame)
        aktif: dict[str, Any] = {}

        def lepas_grafik() -> None:
            canvas = aktif.get("canvas")
            if canvas is not None:
                widget = canvas.get_tk_widget()
                for nama in ("_idle_draw_id", "_event_loop_id"):
                    identitas = getattr(canvas,nama,None)
                    if identitas is not None:
                        try:
                            widget.after_cancel(identitas)
                        except tk.TclError:
                            pass
                        setattr(canvas,nama,None)
                # Figure.clear() memanggil canvas.toolbar.update(). Lepaskan
                # referensi ini sebelum tombol Tk toolbar dihancurkan.
                canvas.toolbar = None
            if "figure" in aktif:
                aktif["figure"].clear()
            if "toolbar" in aktif:
                aktif["toolbar"].destroy()
            if canvas is not None:
                canvas.get_tk_widget().destroy()
            if "error" in aktif:
                aktif["error"].destroy()
            aktif.clear()

        def pilih(event: Any = None) -> None:
            if event is not None and event.widget is not tabs:
                return
            indeks = tabs.index(tabs.select())
            if aktif.get("indeks") == indeks:
                return
            lepas_grafik()
            try:
                gambar = imread(berkas[indeks])
                fig = Figure(figsize=(10,6),dpi=100)
                aktif.update(indeks=indeks,figure=fig)
                ax = fig.add_axes((0,0,1,1))
                ax.imshow(gambar)
                ax.set_axis_off()
                canvas = FigureCanvasTkAgg(fig,master=frames[indeks])
                aktif["canvas"] = canvas
                toolbar = NavigationToolbar2Tk(canvas,frames[indeks],pack_toolbar=False)
                aktif["toolbar"] = toolbar
                toolbar.update()
                toolbar.pack(side="bottom",fill="x")
                canvas.get_tk_widget().pack(fill="both",expand=True)
                canvas.draw()
            except (OSError,ValueError,RuntimeError,SyntaxError,tk.TclError) as exc:
                lepas_grafik()
                pesan = f"Grafik {Path(berkas[indeks]).name} tidak dapat ditampilkan: {exc}"
                label = ttk.Label(frames[indeks],text=pesan,wraplength=900)
                label.pack(padx=24,pady=24)
                aktif.update(indeks=indeks,error=label)
                print(pesan,file=sys.stderr)

        tabs.bind("<<NotebookTabChanged>>",pilih)
        root.after_idle(pilih)
        print("Jendela Matplotlib dibuka. Pilih tab grafik; tutup jendela untuk kembali ke menu.")
        root.mainloop()
    finally:
        if "lepas_grafik" in locals():
            lepas_grafik()
        root.destroy()


def tampilkan_jendela_grafik(berkas: Sequence[Path], judul: str) -> bool:
    """Buka grafik dari terminal tanpa browser; PNG tetap ada jika GUI tidak tersedia."""
    paths = [Path(p).resolve() for p in berkas]
    if not paths or any(not p.is_file() for p in paths):
        raise ValueError("Berkas grafik yang akan ditampilkan harus tersedia.")
    if sys.platform.startswith("linux") and not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        print(f"Lingkungan tanpa layar GUI. Grafik PNG tersimpan di {paths[0].parent}.")
        return False
    try:
        _buka_jendela_grafik(paths,judul)
        return True
    except (ImportError,RuntimeError,OSError) as exc:
        print(f"Jendela grafik belum tersedia: {exc}. PNG tetap tersimpan di {paths[0].parent}.")
        print("Pada Debian/Ubuntu desktop, pasang python3-tk. Pada Windows, aktifkan komponen Tcl/Tk pada instalasi Python.")
        return False
    except Exception as exc:
        # TclError berbeda antar instalasi Tk; jangan menyembunyikan exception lain.
        if type(exc).__name__ != "TclError":
            raise
        print(f"Layar/Tk tidak dapat dibuka: {exc}. PNG tersimpan di {paths[0].parent}.")
        return False


def tampilkan_grafik(
    berkas: Sequence[Path], judul: str = "Grafik Analisis Tangki Air", *,
    buka: bool = True, nama_file: Path | None = None,
    deskripsi: str = "Visualisasi hasil perhitungan debit dan volume pengisian tangki air.",
    catatan: str = "Data simulasi akademik.",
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
<p>DESKRIPSI</p>
</header><main>KARTU</main><footer>CATATAN Grafik PNG tetap tersimpan pada folder yang sama.</footer></body></html>'''
    # Satu substitusi mencegah isi judul dianggap placeholder berikutnya.
    import re
    isi = {"JUDUL": escape(judul), "KARTU": "\n".join(kartu),
           "DESKRIPSI": escape(deskripsi), "CATATAN": escape(catatan)}
    dokumen = re.sub(r"JUDUL|KARTU|DESKRIPSI|CATATAN", lambda m: isi[m[0]], dokumen)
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


def _tabel_bab3(kolom: Sequence[tuple[str, str]], baris: Sequence[dict], kelas: str = "") -> str:
    """Seluruh nilai di-escape, termasuk pesan kesalahan dari eksekusi."""
    kepala = ''.join(f'<th scope="col">{escape(label)}</th>' for _, label in kolom)
    isi = []
    for r in baris:
        sel = ''.join(f'<td>{escape(str(r.get(kunci, "—")))}</td>' for kunci, _ in kolom)
        status = r.get('status', '')
        atribut = f' data-status="{escape(str(status), quote=True)}"' if status in {'LULUS', 'GAGAL'} else ''
        isi.append(f'<tr{atribut}>{sel}</tr>')
    return (f'<div class="table-wrap {kelas}"><table><thead><tr>{kepala}</tr></thead>'
            f'<tbody>{"".join(isi)}</tbody></table></div>')


def buka_halaman(halaman: Path, buka: bool = True) -> None:
    """Minta OS membuka HTML; kegagalan browser memiliki jalur buka manual."""
    print(f"Tampilan hasil dan analisis: {halaman}")
    if not buka:
        return
    try:
        diterima = webbrowser.open(halaman.resolve().as_uri(), new=2)
    except (OSError, webbrowser.Error):
        diterima = False
    if diterima:
        print("Hasil dan analisis dibuka di browser.")
    else:
        print("Browser belum terbuka. Buka berkas HTML di atas untuk melihat laporan.")


def tampilkan_bab3(laporan: dict[str, Any], berkas: Sequence[Path], *, nama_file: Path, buka: bool = True) -> Path:
    """Sajikan data aktual Bab III sebagai HTML offline dengan gaya cetak."""
    halaman = Path(nama_file).resolve()
    halaman.parent.mkdir(parents=True, exist_ok=True)

    def tautan(p: Path) -> str:
        return escape(quote(os.path.relpath(p.resolve(), halaman.parent).replace(os.sep, '/'), safe='/'), quote=True)

    data = _tabel_bab3([('waktu', 'Waktu (menit)'), ('debit', 'Debit (liter/menit)')], laporan['data'])
    parameter = _tabel_bab3([('parameter', 'Parameter'), ('nilai', 'Nilai aktif')], laporan['parameter'])
    hasil = _tabel_bab3([('metode', 'Metode'), ('input', 'Input / parameter'), ('iterasi_pias', 'Iterasi / pias'),
                         ('hasil', 'Pendekatan numerik'), ('pembanding', 'Nilai eksak / pembanding'),
                         ('galat', 'Galat mutlak'), ('satuan', 'Satuan')], laporan['hasil'])
    variasi = _tabel_bab3([('n', 'Pias n'), ('trap', 'Trapezoidal (L)'), ('simp', 'Simpson 1/3 (L)'),
                           ('galat_trap', 'Galat Trapezoidal (L)'), ('galat_simp', 'Galat Simpson (L)')], laporan['variasi'])
    matriks = _tabel_bab3([('t', 'Kalibrasi t'), ('a', 't²'), ('b', 't'), ('c', '1'), ('q', 'Q(t)')], laporan['matriks'])
    uji = laporan['pengujian']
    skenario = []
    for r in uji['skenario']:
        skenario.append({**r, 'nama': f"{r['id']} · {r['kategori']} · {r['metode']} — {r['skenario']}"})
    tabel_uji = _tabel_bab3([('nama', 'Skenario'), ('input', 'Input pengujian'), ('diharapkan', 'Hasil yang diharapkan'),
                             ('aktual', 'Keluaran aktual'), ('status', 'Status')], skenario, 'uji')
    linux = laporan.get('linux')
    linux_html = ''
    if linux:
        linux_html = (f'<h3 id="uji-linux">Pengujian menjalankan program di Linux</h3>'
                      f'<p class="note"><strong>Status bukti: {escape(linux["status"])}</strong><br>{escape(linux["narasi"])}</p>')
        if linux['tersedia']:
            lingkungan_linux = (f"Eksekusi {linux['waktu_wib']}; {linux.get('distribusi', 'Linux')}; kernel {linux['kernel']}; "
                                 f"Python {linux['python']}; NumPy {linux['numpy']}; Matplotlib {linux['matplotlib']}; tanpa DISPLAY/Wayland.")
            baris_linux = [{**r, 'status_linux': r['status']} for r in linux['kasus']]
            # Status OS terpisah dari filter 22 skenario algoritma.
            for r in baris_linux:
                r.pop('status', None)
            linux_html += f'<p>{escape(lingkungan_linux)}</p>'
            linux_html += _tabel_bab3([('skenario','Skenario Linux'),('perintah','Perintah aktual'),
                                       ('exit_diharapkan','Exit harapan'),('exit_aktual','Exit aktual'),
                                       ('aktual','Hasil aktual'),('status_linux','Status kasus')], baris_linux, 'linux')
            unduh_linux = ''.join(f'<a class="button" href="{tautan(Path(p))}" download>{escape(label)}</a>' for label, p in linux['unduhan'])
            linux_html += f'<details><summary>Unduh bukti pengujian Linux</summary><div class="actions">{unduh_linux}</div></details>'
    gambar = [Path(p).resolve() for p in berkas]
    if len(gambar) != (len(laporan['grafik']) if laporan['buat_grafik'] else 0):
        raise ValueError('Jumlah grafik tidak sesuai narasi Bab III.')
    kartu = []
    for p, narasi in zip(gambar, laporan['grafik']):
        if not p.is_file():
            raise FileNotFoundError(f'Grafik Bab III tidak ditemukan: {p}')
        sumber = tautan(p)
        label = escape(narasi['judul'])
        kartu.append(f'<figure><a href="{sumber}" target="_blank" rel="noopener" aria-label="Perbesar {label}">'
                     f'<img src="{sumber}" alt="{label}"></a><figcaption><h3>{label}</h3>'
                     f'<p>{escape(narasi["narasi"])}</p></figcaption></figure>')
    if not gambar:
        kartu.append('<p class="note">Grafik dilewati karena mode --tanpa-grafik. Jalankan kembali tanpa pilihan tersebut untuk menyertakan gambar.</p>')
    unduhan = ''.join(f'<a class="button" href="{tautan(Path(p))}" download>{escape(label)}</a>' for label, p in laporan['unduhan'])
    model = escape(laporan['model_teks'])
    bab4 = laporan.get('bab4')
    bab4_html = ''
    if bab4:
        def format_baris(baris: Sequence[dict]) -> list[dict]:
            return [{k: ('Tidak terdefinisi' if v is None else f'{v:.12g}' if isinstance(v, float) else v)
                     for k, v in r.items()} for r in baris]

        kolom_tol = [('toleransi','Toleransi'),('metode','Metode'),('iterasi','Iterasi aktual'),('akar','Akar (menit)'),
                     ('galat_mutlak','Galat mutlak (menit)'),('evaluasi_f','Evaluasi f'),('evaluasi_df','Evaluasi turunan'),('status','Status')]
        kolom_iter = [('batas_iterasi','Batas iterasi')] + kolom_tol[1:]
        tabel_tol = _tabel_bab3(kolom_tol, format_baris(bab4['toleransi']))
        tabel_iter = _tabel_bab3(kolom_iter, format_baris(bab4['batas_iterasi']))
        tabel_pias = _tabel_bab3([('n','Pias n'),('h_menit','h (menit)'),('trapezoidal_liter','Trapezoidal (L)'),
                                ('simpson_liter','Simpson (L)'),('galat_trapezoidal','Galat Trapezoidal (L)'),
                                ('galat_simpson','Galat Simpson (L)'),('orde_trapezoidal','Orde teramati')], format_baris(bab4['variasi_pias']))
        tabel_akurasi = _tabel_bab3([('kelompok','Kelompok masalah'),('metode','Metode'),('galat_mutlak','Galat mutlak / residual'),
                                   ('galat_persen','Galat (%)'),('satuan','Satuan'),('ukuran','Ukuran pembanding')], format_baris(bab4['akurasi']))
        tabel_praktis = _tabel_bab3([('metode','Metode'),('kelebihan','Kelebihan'),('keterbatasan','Keterbatasan'),
                                   ('penggunaan','Penggunaan yang sesuai'),('bukti','Hubungan dengan hasil kasus')], bab4['praktis'])
        gambar_bab4 = []
        for g in bab4['grafik']:
            p = Path(g['file'])
            if not p.is_file():
                raise FileNotFoundError(f'Grafik Bab IV tidak ditemukan: {p}')
            label = escape(g['judul'])
            sumber = tautan(p)
            gambar_bab4.append(f'<figure><a href="{sumber}" target="_blank" rel="noopener" aria-label="Perbesar {label}">'
                               f'<img src="{sumber}" alt="{label}"></a><figcaption><h3>{label}</h3>'
                               f'<p>{escape(g["narasi"])}</p></figcaption></figure>')
        if not gambar_bab4:
            gambar_bab4.append('<p class="note">Grafik Bab IV dilewati oleh --tanpa-grafik. Seluruh eksperimen tabel tetap dijalankan.</p>')
        unduh4 = ''.join(f'<a class="button" href="{tautan(Path(p))}" download>{escape(label)}</a>' for label, p in bab4['unduhan'])
        n = [escape(teks) for teks in bab4['narasi']]
        bab4_html = (f'<section id="bab-41"><h2>4.1 Perbandingan Akurasi dan Kecepatan Konvergensi</h2>'
                     f'<p class="note">{escape(bab4["catatan"])}</p><p>{n[0]}</p>'
                     f'<h3>Tabel 4.1 Pengaruh toleransi</h3><p>{n[1]}</p>{tabel_tol}'
                     f'<h3>Tabel 4.2 Pengaruh batas iterasi</h3><p>{n[2]}</p>{tabel_iter}'
                     f'<h3>Tabel 4.3 Pengaruh jumlah pias</h3><p>{n[3]}</p>{tabel_pias}'
                     f'<h3>Tabel 4.4 Akurasi menurut kelompok masalah</h3><p>{n[4]}</p>{tabel_akurasi}'
                     f'<div class="figures">{"".join(gambar_bab4)}</div>'
                     f'<details><summary>Unduh data eksperimen Bab IV</summary><div class="actions">{unduh4}</div></details></section>'
                     f'<section id="bab-42"><h2>4.2 Kelebihan dan Keterbatasan Tiap Metode</h2>{tabel_praktis}'
                     '<p class="note">Pemilihan metode mengikuti bentuk masalah, kualitas data, syarat matematis dan kebutuhan ketelitian. '
                     'Tidak ada satu metode yang dinyatakan paling baik untuk seluruh kelompok masalah.</p></section>')
    judul = 'Bab III dan IV — Hasil dan Analisis Numerik' if bab4 else 'Bab III — Hasil Implementasi, Visualisasi dan Pengujian'
    template = '''<!doctype html><html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>__JUDUL__</title>
<style>
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:#f1f5f9;color:#173047;font:15px/1.65 system-ui,sans-serif}
header{background:#102e46;color:#fff;padding:40px max(24px,calc((100% - 1400px)/2))}header p{color:#c8dce9;max-width:900px}
h1{font-size:clamp(26px,3.3vw,40px);line-height:1.25;max-width:1000px;margin:12px 0}small{letter-spacing:2px;color:#80ded2;text-transform:uppercase}
nav{position:sticky;top:0;z-index:2;background:#fff;border-bottom:1px solid #d7e2eb;padding:12px 24px;display:flex;justify-content:center;gap:20px;flex-wrap:wrap}
a{color:#176b83}nav a{font-weight:650;text-decoration:none}main{max-width:1448px;margin:auto;padding:24px}
section{background:#fff;border:1px solid #dce5ee;border-radius:16px;padding:28px;margin-bottom:24px;scroll-margin-top:100px}h2{font-size:25px;margin:0 0 16px}h3{font-size:18px;margin:22px 0 12px}
.chips,.actions{display:flex;gap:12px;flex-wrap:wrap}.chips span{padding:7px 14px;border:1px solid #547085;border-radius:30px}.chips{margin-top:20px}
.columns>div{min-width:0}.columns{display:grid;grid-template-columns:1fr 1fr;gap:24px}.table-wrap{overflow-x:auto;border:1px solid #dde6ed;border-radius:10px;margin:12px 0 20px}
table{width:100%;border-collapse:collapse;text-align:left;font-size:13px}th{background:#eaf1f7;color:#173047;padding:12px;vertical-align:top}td{padding:12px;border-top:1px solid #e2e9ef;vertical-align:top;min-width:90px;overflow-wrap:anywhere}
tbody tr:nth-child(even){background:#f8fafc}.uji td:first-child{min-width:200px}.uji td:nth-child(4){min-width:240px}.uji tr[data-status="LULUS"] td:last-child{color:#087054;font-weight:750}.uji tr[data-status="GAGAL"] td:last-child{color:#b42318;font-weight:750}
.note{padding:16px 20px;border-left:4px solid #27928b;background:#edf8f6;border-radius:5px;overflow-wrap:anywhere}.model{font-size:18px;font-weight:700;padding:16px;background:#edf4fa;border-radius:10px}
.figures{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,540px),1fr));gap:24px}figure{margin:0;border:1px solid #dce6ed;border-radius:12px;overflow:hidden}img{display:block;width:100%;height:auto}figcaption{padding:4px 22px 22px}figcaption h3{margin-top:10px}figcaption p{margin:0}button,.button{background:#146d82;color:white;border:0;border-radius:8px;padding:11px 16px;text-decoration:none;font:inherit;cursor:pointer}.actions{margin:18px 0}.controls{display:flex;gap:12px;align-items:center;flex-wrap:wrap}select{padding:8px;font:inherit;border:1px solid #bed0dd;border-radius:6px}footer{padding:0 24px 30px;text-align:center;color:#607788}
@media(max-width:800px){.columns{grid-template-columns:1fr}section{padding:18px}main{padding:12px}nav{gap:12px}}
@media print{@page{size:A4;margin:14mm}body{background:white;font:10pt/1.5 sans-serif}header{padding:0;color:#173047;background:white}header p{color:#173047}h1{font-size:20pt}small,.chips,nav,.actions,.controls,.no-print{display:none!important}main{padding:0}section{border:0;padding:0;margin-top:18px}h2{font-size:16pt}h3{font-size:12pt}.columns,.figures{display:block}.table-wrap{overflow:visible;border-radius:0}table{font-size:8pt;table-layout:fixed}th,td{padding:5px;min-width:0!important;overflow-wrap:anywhere}thead{display:table-header-group}tr{break-inside:avoid}figure{break-inside:avoid;margin-bottom:16px}img{max-height:145mm;object-fit:contain}.note{padding:10px}a{color:inherit;text-decoration:none}}
</style></head><body><header><small>Komputasi Numerik · Analisis Tangki Air</small><h1>__JUDUL__</h1>
<p>__LATAR__</p><div class="chips"><span>7 metode numerik</span><span>__TOTAL__ skenario pengujian</span><span>__LULUS__ lulus · __GAGAL__ gagal</span></div></header>
<nav><a href="#bab-31">3.1 Input dan hasil</a><a href="#bab-32">3.2 Grafik dan pembahasan</a><a href="#bab-33">3.3 Pengujian program</a>__NAV_BAB_IV__</nav>
<main><div class="actions"><button type="button" onclick="window.print()">Cetak / Simpan PDF</button>__UNDUHAN__</div>
<section id="bab-31"><h2>3.1 Studi Kasus dan Hasil Perhitungan</h2><p>__ASUMSI__</p><p class="model">__MODEL__</p>
<div class="columns"><div><h3>Tabel 3.1 Data pengamatan simulasi</h3>__DATA__</div><div><h3>Tabel 3.2 Parameter perhitungan aktif</h3>__PARAMETER__</div></div>
<h3>Tabel 3.3 Input, iterasi/pias, hasil dan pembanding</h3>__HASIL__<p class="note">__CATATAN__</p>
<details><summary>Rincian matriks kalibrasi dan model regresi</summary><h3>Tabel 3.4 Sistem persamaan kalibrasi</h3>__MATRIKS__<p>__KOEFISIEN__</p></details>
<h3>Tabel 3.5 Pengaruh jumlah pias pada volume dan galat</h3>__VARIASI__
<details><summary>Lihat riwayat iterasi akar</summary><h3>Bisection</h3>__RIWAYAT_BIS__<h3>Newton-Raphson</h3>__RIWAYAT_NR__</details></section>
<section id="bab-32"><h2>3.2 Visualisasi Hasil dan Narasi Pembacaan</h2><p>Gambar dihasilkan oleh Matplotlib pada eksekusi ini. Klik gambar untuk memperbesar.</p><div class="figures">__GRAFIK__</div></section>
<section id="bab-33"><h2>3.3 Pengujian Program</h2><p>__LINGKUNGAN__</p><p class="note">__CATATAN_UJI__</p>
<div class="controls"><label for="filter-uji">Tampilkan status:</label><select id="filter-uji"><option value="SEMUA">Semua</option><option value="LULUS">Lulus</option><option value="GAGAL">Gagal</option></select><span id="jumlah-uji">__TOTAL__ skenario ditampilkan</span></div>__UJI__
<p><strong>Hasil eksekusi: __LULUS__ dari __TOTAL__ skenario lulus; __GAGAL__ gagal.</strong> Penolakan input yang sesuai harapan berarti mekanisme validasi bekerja.</p>__LINUX__</section>__BAB_IV__</main>
<footer>Data simulasi akademik · Dihasilkan otomatis dari perhitungan dan pengujian aktual</footer>
<script>const filter=document.getElementById('filter-uji');function saring(){let n=0;document.querySelectorAll('.uji tbody tr').forEach(r=>{r.hidden=filter.value!=='SEMUA'&&r.dataset.status!==filter.value;if(!r.hidden)n++;});document.getElementById('jumlah-uji').textContent=n+' skenario ditampilkan';}filter.addEventListener('change',saring);let sebelumnya='SEMUA';window.addEventListener('beforeprint',()=>{sebelumnya=filter.value;filter.value='SEMUA';saring();document.querySelectorAll('details').forEach(d=>{d.dataset.semula=d.open?'1':'0';d.open=true;});});window.addEventListener('afterprint',()=>{filter.value=sebelumnya;saring();document.querySelectorAll('details').forEach(d=>{d.open=d.dataset.semula==='1';});});</script>
</body></html>'''
    nilai = {'LINUX': linux_html, 'BAB_IV': bab4_html, 'NAV_BAB_IV': '<a href="#bab-41">4.1 Akurasi dan konvergensi</a><a href="#bab-42">4.2 Perbandingan metode</a>' if bab4 else '', 'JUDUL': escape(judul), 'LATAR': escape(laporan['latar']), 'ASUMSI': escape(laporan['asumsi']),
             'MODEL': model, 'DATA': data, 'PARAMETER': parameter, 'HASIL': hasil, 'MATRIKS': matriks,
             'KOEFISIEN': escape(laporan['koefisien_teks']), 'CATATAN': escape(laporan['catatan']),
             'VARIASI': variasi, 'GRAFIK': ''.join(kartu), 'UJI': tabel_uji, 'UNDUHAN': unduhan,
             'TOTAL': str(uji['total']), 'LULUS': str(uji['lulus']), 'GAGAL': str(uji['gagal']),
             'CATATAN_UJI': escape(uji['catatan']),
             'LINGKUNGAN': escape(f"Eksekusi {uji['waktu_wib']} (WIB); Python {uji['python']}; NumPy {uji['numpy']}; sistem {uji['sistem']}."),
             'RIWAYAT_BIS': _tabel_bab3([('iterasi','Iterasi'),('nilai','Titik tengah (menit)'),('residual','f(c)'),('galat','Setengah lebar interval')], laporan['riwayat_bis']),
             'RIWAYAT_NR': _tabel_bab3([('iterasi','Iterasi'),('nilai','x baru (menit)'),('residual','f(x sebelumnya)'),('galat','Selisih langkah')], laporan['riwayat_nr'])}
    # Satu substitusi mencegah teks masukan dibaca sebagai penanda template baru.
    import re
    dokumen = re.sub(r'__([A-Z_]+)__', lambda cocok: nilai[cocok.group(1)], template)
    # Label navigasi netral; struktur dan arsip laporan tetap kompatibel.
    dokumen = dokumen.replace('Bab III Markdown', 'Ringkasan hasil Markdown').replace('Bab IV Markdown', 'Analisis akurasi Markdown')
    dokumen = dokumen.replace('Bab III dan IV — Hasil dan Analisis Numerik', 'Hasil dan Analisis Numerik')
    dokumen = dokumen.replace('Bab III — Hasil Implementasi, Visualisasi dan Pengujian', 'Hasil dan Analisis Numerik')
    dokumen = dokumen.replace('Bab III/IV', 'hasil dan analisis')
    dokumen = dokumen.replace('Bab III dan IV', 'hasil dan analisis').replace('Bab III', 'hasil perhitungan').replace('Bab IV', 'analisis akurasi')
    dokumen = re.sub(r'\b(?:Gambar|Tabel)\s+[34]\.\d+\s*', '', dokumen)
    dokumen = re.sub(r'(?<=>)[34]\.\d+\s+', '', dokumen)
    halaman.write_text(dokumen, encoding='utf-8')
    buka_halaman(halaman, buka)
    return halaman


def plot_eksperimen_akar(baris: Sequence[dict], variabel: str, nama_file: str | Path) -> None:
    """Dua panel: galat akar dan iterasi aktual terhadap toleransi/batas iterasi."""
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8))
    label_x = 'Toleransi' if variabel == 'toleransi' else 'Batas iterasi'
    for nama in ('Bisection', 'Newton-Raphson'):
        data = sorted((r for r in baris if r['metode'] == nama and r['galat_mutlak'] is not None), key=lambda r: r[variabel])
        if not data:
            continue
        x = [r[variabel] for r in data]
        axes[0].loglog(x, [max(r['galat_mutlak'], 1e-16) for r in data], 'o-', label=nama, markersize=4)
        axes[1].semilogx(x, [r['iterasi'] for r in data], 'o-', label=nama, markersize=4)
        gagal = [r for r in data if not r['konvergen']]
        if gagal:
            axes[0].scatter([r[variabel] for r in gagal], [max(r['galat_mutlak'], 1e-16) for r in gagal],
                            marker='x', s=65, color='crimson', zorder=5)
    for ax in axes:
        ax.set_xlabel(label_x)
        ax.grid(alpha=.25)
        ax.legend(fontsize=8)
        if variabel == 'toleransi':
            ax.invert_xaxis()
    axes[0].set(title='Akurasi terhadap akar analitik', ylabel='Galat mutlak (menit); lantai 1e−16')
    axes[1].set(title='Biaya konvergensi', ylabel='Iterasi aktual')
    fig.suptitle('Perubahan toleransi' if variabel == 'toleransi' else 'Pengaruh batas iterasi (tanda ×: belum konvergen)')
    tujuan = Path(nama_file)
    tujuan.parent.mkdir(parents=True, exist_ok=True)
    try:
        fig.tight_layout()
        fig.savefig(tujuan, dpi=300)
    finally:
        plt.close(fig)
