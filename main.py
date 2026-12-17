"""Menu CLI dan studi kasus terpadu pengisian tangki air — Anggota 1."""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from akar_spl import bisection, eliminasi_gauss, newton_raphson
from integrasi_galat import hitung_galat, simpson_13, trapezoidal
from kurva_visual import (
    interpolasi_lagrange, plot_akar_fungsi, plot_area_integral,
    plot_galat, plot_konvergensi, plot_kurva_data, plot_solusi_gauss,
    regresi_polinomial, tampilkan_grafik, tampilkan_bab3,
)

ROOT = Path(__file__).resolve().parent
GRAFIK_SEMUA = ("akar.png", "konvergensi.png", "solusi_gauss.png", "interpolasi.png",
                "regresi.png", "integrasi.png", "galat.png")


@dataclass
class StudiKasus:
    waktu: np.ndarray
    debit: np.ndarray
    parameter: dict[str, Any]
    A: np.ndarray
    b: np.ndarray
    koefisien: np.ndarray
    model: np.poly1d

    @property
    def rentang(self) -> tuple[float, float]:
        return tuple(self.parameter["rentang_waktu_menit"])


def muat_studi_kasus(direktori: Path = ROOT / "data") -> StudiKasus:
    """Baca CSV/JSON dan bentuk model dari tiga titik kalibrasi menggunakan Gauss."""
    with (direktori / "pengamatan.csv").open(encoding="utf-8-sig", newline="") as berkas:
        pembaca = csv.DictReader(berkas)
        kolom = {"waktu_menit", "debit_liter_per_menit"}
        if not kolom.issubset(pembaca.fieldnames or []):
            raise ValueError("Kolom CSV wajib: waktu_menit dan debit_liter_per_menit.")
        baris = list(pembaca)
    waktu = np.asarray([float(r["waktu_menit"]) for r in baris])
    debit = np.asarray([float(r["debit_liter_per_menit"]) for r in baris])
    if waktu.size < 3 or not np.isfinite(waktu).all() or not np.isfinite(debit).all():
        raise ValueError("Diperlukan minimal tiga pengamatan dengan nilai hingga.")
    if len(np.unique(waktu)) != len(waktu) or np.any(debit < 0):
        raise ValueError("Waktu harus unik dan debit tidak boleh negatif.")
    urutan = np.argsort(waktu)
    waktu, debit = waktu[urutan], debit[urutan]
    with (direktori / "parameter.json").open(encoding="utf-8") as berkas:
        parameter = json.load(berkas)
    if not isinstance(parameter, dict):
        raise ValueError("Parameter JSON harus berupa objek.")
    wajib = {"rentang_waktu_menit", "target_debit_liter_per_menit", "titik_kalibrasi_menit",
             "interval_bisection_menit", "tebakan_awal_newton_menit", "toleransi",
             "maksimum_iterasi", "waktu_evaluasi_menit", "derajat_regresi", "jumlah_pias", "variasi_pias"}
    if not wajib.issubset(parameter):
        raise ValueError(f"Parameter belum lengkap: {sorted(wajib - parameter.keys())}")
    rentang = np.asarray(parameter["rentang_waktu_menit"], dtype=float)
    if rentang.shape != (2,) or not np.isfinite(rentang).all() or rentang[0] >= rentang[1]:
        raise ValueError("Rentang waktu harus dua batas hingga yang meningkat.")
    if rentang[0] != waktu[0] or rentang[1] != waktu[-1]:
        raise ValueError("Rentang model harus sama dengan rentang pengamatan.")
    interval = np.asarray(parameter["interval_bisection_menit"], dtype=float)
    if interval.shape != (2,) or not np.isfinite(interval).all() or interval[0] >= interval[1]:
        raise ValueError("Interval Bisection harus dua batas hingga yang meningkat.")
    if np.any(interval < rentang[0]) or np.any(interval > rentang[1]):
        raise ValueError("Interval Bisection harus berada dalam rentang model.")
    for nama in ("tebakan_awal_newton_menit", "waktu_evaluasi_menit"):
        nilai = parameter[nama]
        if not isinstance(nilai, (int, float)) or not np.isfinite(nilai) or not rentang[0] <= nilai <= rentang[1]:
            raise ValueError(f"{nama} harus berada dalam rentang model.")
    for nama in ("target_debit_liter_per_menit", "toleransi"):
        nilai = parameter[nama]
        if not isinstance(nilai, (int, float)) or not np.isfinite(nilai) or nilai <= 0:
            raise ValueError(f"{nama} harus bilangan positif dan hingga.")
    for nama in ("maksimum_iterasi", "jumlah_pias", "derajat_regresi"):
        nilai = parameter[nama]
        if isinstance(nilai, bool) or not isinstance(nilai, int) or nilai < (0 if nama == "derajat_regresi" else 1):
            raise ValueError(f"{nama} harus bilangan bulat yang valid.")
    if parameter["derajat_regresi"] >= waktu.size:
        raise ValueError("Derajat regresi harus lebih kecil dari jumlah pengamatan.")
    if parameter["jumlah_pias"] < 2 or parameter["jumlah_pias"] % 2:
        raise ValueError("Jumlah pias gabungan harus genap dan minimal dua untuk Simpson.")
    variasi = parameter["variasi_pias"]
    if not isinstance(variasi, list) or not variasi or any(
        isinstance(n, bool) or not isinstance(n, int) or n < 2 or n % 2 for n in variasi
    ):
        raise ValueError("Variasi pias harus daftar tidak kosong berisi bilangan bulat genap >= 2.")
    titik = np.asarray(parameter["titik_kalibrasi_menit"], dtype=float)
    if titik.shape != (3,) or len(np.unique(titik)) != 3:
        raise ValueError("Tepat tiga titik kalibrasi unik diperlukan.")
    indeks = []
    for t in titik:
        cocok = np.flatnonzero(waktu == t)
        if len(cocok) != 1:
            raise ValueError(f"Titik kalibrasi {t} tidak ditemukan pada data.")
        indeks.append(int(cocok[0]))
    A = np.column_stack((titik ** 2, titik, np.ones(3)))
    b = debit[indeks]
    koefisien = eliminasi_gauss(A, b)
    return StudiKasus(waktu, debit, parameter, A, b, koefisien, np.poly1d(koefisien))


def _dalam_rentang(studi: StudiKasus, *nilai: float) -> None:
    lo, hi = studi.rentang
    if not all(np.isfinite(t) and lo <= t <= hi for t in nilai):
        raise ValueError(f"Waktu harus berada pada rentang model [{lo:g}, {hi:g}] menit.")


def akar_analitik(studi: StudiKasus, target: float) -> float:
    """Rumus kuadrat/linear sebagai pembanding independen iterasi akar."""
    if not np.isfinite(target):
        raise ValueError("Target debit harus hingga.")
    a, b, c = (float(k) for k in studi.koefisien)
    c -= target
    if a == 0:
        calon = [-c / b] if b != 0 else []
    else:
        diskriminan = b * b - 4 * a * c
        if diskriminan < 0:
            calon = []
        else:
            akar = math.sqrt(diskriminan)
            calon = [(-b + akar) / (2 * a), (-b - akar) / (2 * a)]
    lo, hi = studi.rentang
    valid = sorted({t for t in calon if lo <= t <= hi})
    if len(valid) != 1:
        raise ValueError("Target harus memiliki tepat satu waktu pencapaian pada rentang model.")
    return valid[0]


def _baris(metode: str, hasil: float, pembanding: float, satuan: str,
           iterasi: int | str = "", pias: int | str = "", status: str = "selesai") -> dict:
    return {"metode": metode, "hasil": float(hasil), "pembanding": float(pembanding),
            "satuan": satuan, "iterasi": iterasi, "pias": pias, "status": status,
            **hitung_galat(pembanding, hasil)}


def _csv(tujuan: Path, baris: list[dict], kolom: list[str] | None = None) -> None:
    tujuan.parent.mkdir(parents=True, exist_ok=True)
    with tujuan.open("w", encoding="utf-8", newline="") as berkas:
        penulis = csv.DictWriter(berkas, fieldnames=kolom or list(baris[0]))
        penulis.writeheader()
        penulis.writerows(baris)


def _riwayat(tujuan: Path, tabel: np.ndarray, kolom: list[str]) -> None:
    _csv(tujuan, [dict(zip(kolom, baris)) for baris in tabel], kolom)


def jalankan_semua(studi: StudiKasus, tujuan: Path = ROOT, buat_grafik: bool = True) -> dict[str, Any]:
    """Jalankan tujuh metode dan ekspor tabel, riwayat, ringkasan, serta grafik."""
    p = studi.parameter
    target = float(p["target_debit_liter_per_menit"])
    akar_eksak = akar_analitik(studi, target)
    a, b = p["interval_bisection_menit"]
    _dalam_rentang(studi, a, b, p["tebakan_awal_newton_menit"], p["waktu_evaluasi_menit"])
    f = lambda t: studi.model(t) - target
    df = np.polyder(studi.model)
    bis = bisection(f, a, b, p["toleransi"], p["maksimum_iterasi"])
    nr = newton_raphson(f, df, p["tebakan_awal_newton_menit"], p["toleransi"], p["maksimum_iterasi"])
    for nama, hasil in (("Bisection", bis), ("Newton-Raphson", nr)):
        if not hasil["konvergen"]:
            raise ValueError(f"{nama} belum konvergen: {hasil['alasan']}")
        _dalam_rentang(studi, hasil["akar"])
    t_eval = p["waktu_evaluasi_menit"]
    interpolasi = float(interpolasi_lagrange(studi.waktu, studi.debit, t_eval))
    regresi = regresi_polinomial(studi.waktu, studi.debit, p["derajat_regresi"])
    prediksi = float(regresi["model"](t_eval))
    pembanding = float(studi.model(t_eval))
    lo, hi = studi.rentang
    antiturunan = np.polyint(studi.model)
    volume = float(antiturunan(hi) - antiturunan(lo))
    trap = trapezoidal(studi.model, lo, hi, p["jumlah_pias"])
    simp = simpson_13(studi.model, lo, hi, p["jumlah_pias"])
    residual = float(np.linalg.norm(studi.A @ studi.koefisien - studi.b))
    ringkasan = [
        _baris("Bisection", bis["akar"], akar_eksak, "menit", bis["iterasi"]),
        _baris("Newton-Raphson", nr["akar"], akar_eksak, "menit", nr["iterasi"]),
        _baris("Gauss (norma residual)", residual, 0, "liter/menit"),
        _baris("Lagrange", interpolasi, pembanding, "liter/menit"),
        _baris("Regresi polinomial", prediksi, pembanding, "liter/menit"),
        _baris("Trapezoidal", trap["hasil"], volume, "liter", pias=trap["n"]),
        _baris("Simpson 1/3", simp["hasil"], volume, "liter", pias=simp["n"]),
    ]
    variasi = []
    for n in p["variasi_pias"]:
        tr = trapezoidal(studi.model, lo, hi, n)
        si = simpson_13(studi.model, lo, hi, n)
        variasi.append({"n": n, "trapezoidal_liter": tr["hasil"], "simpson_liter": si["hasil"],
                        "galat_trapezoidal_liter": abs(tr["hasil"] - volume),
                        "galat_simpson_liter": abs(si["hasil"] - volume),
                        "galat_trapezoidal_persen": hitung_galat(volume, tr["hasil"])["galat_persen"]})
    hasil_dir, grafik_dir = tujuan / "hasil/perhitungan", tujuan / "grafik"
    _csv(hasil_dir / "ringkasan.csv", ringkasan)
    _csv(hasil_dir / "variasi_pias.csv", variasi)
    _riwayat(hasil_dir / "riwayat_bisection.csv", bis["riwayat"], ["iterasi", "a", "b", "c", "fc", "galat_perkiraan"])
    _riwayat(hasil_dir / "riwayat_newton.csv", nr["riwayat"], ["iterasi", "x", "fx", "dfx", "x_baru", "galat_perkiraan"])
    _csv(hasil_dir / "pias_integrasi.csv", [{"waktu_menit": x, "debit_liter_per_menit": y} for x, y in zip(trap["x"], trap["y"])])
    _csv(hasil_dir / "residual_gauss.csv", [{"persamaan": i + 1, "Ax": ax, "b": b_i, "residual": ax - b_i}
                                               for i, (ax, b_i) in enumerate(zip(studi.A @ studi.koefisien, studi.b))])
    metadata = {"koefisien_gauss": studi.koefisien.tolist(), "residual_gauss": residual,
                "koefisien_regresi": regresi["koefisien"].tolist(),
                "r2": regresi["r2"] if math.isfinite(regresi["r2"]) else None,
                "waktu_evaluasi_menit": t_eval, "target_debit_liter_per_menit": target,
                "rentang_waktu_menit": list(studi.rentang), "jumlah_pias": p["jumlah_pias"],
                "toleransi": p["toleransi"], "maksimum_iterasi": p["maksimum_iterasi"],
                "volume_analitik_liter": volume,
                "catatan": "Data simulasi. Pembanding Lagrange/regresi adalah model kalibrasi, bukan pengukuran independen."}
    (hasil_dir / "model.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    if buat_grafik:
        grid = np.linspace(lo, hi, 400)
        plot_akar_fungsi(f, nr["akar"], (lo, hi), f"Waktu debit mencapai {target:g} liter/menit", grafik_dir / "akar.png")
        plot_konvergensi({"Bisection": (bis["riwayat"], 3), "Newton-Raphson": (nr["riwayat"], 4)}, akar_eksak,
                         "Perbandingan konvergensi akar", grafik_dir / "konvergensi.png")
        plot_solusi_gauss(studi.A, studi.b, studi.koefisien, grafik_dir / "solusi_gauss.png")
        plot_kurva_data(studi.waktu, studi.debit, grid, interpolasi_lagrange(studi.waktu, studi.debit, grid),
                       "Interpolasi Lagrange", "Interpolasi debit tangki air", grafik_dir / "interpolasi.png", studi.model)
        plot_kurva_data(studi.waktu, studi.debit, grid, regresi["model"](grid),
                       f"Regresi derajat {p['derajat_regresi']} (R²={regresi['r2']:.8f})", "Regresi debit tangki air",
                       grafik_dir / "regresi.png", studi.model)
        plot_area_integral(studi.model, lo, hi, trap["x"], trap["y"], f"Volume pengisian tangki (n={trap['n']})", grafik_dir / "integrasi.png")
        plot_galat([r["n"] for r in variasi], [r["galat_trapezoidal_liter"] for r in variasi],
                   [r["galat_simpson_liter"] for r in variasi], grafik_dir / "galat.png")
    return {"ringkasan": ringkasan, "model": metadata, "variasi_pias": variasi, "bisection": bis, "newton": nr}


def tampilkan_ringkasan(hasil: dict[str, Any]) -> None:
    print("\nHASIL STUDI KASUS TANGKI AIR")
    print(f"{'Metode':<25} {'Hasil':>15} {'Galat mutlak':>15}  Satuan")
    for r in hasil["ringkasan"]:
        print(f"{r['metode']:<25} {r['hasil']:>15.9f} {r['galat_mutlak']:>15.6g}  {r['satuan']}")
    print("Koefisien model [a, b, c]:", hasil["model"]["koefisien_gauss"])
    print("Koefisien regresi:", hasil["model"]["koefisien_regresi"])
    print(f"R² regresi: {hasil['model']['r2']:.8f}" if hasil["model"]["r2"] is not None else "R² regresi tidak terdefinisi (data konstan).")
    print(f"Iterasi: Bisection {hasil['bisection']['iterasi']}; Newton-Raphson {hasil['newton']['iterasi']}.")
    print("Pembanding interpolasi/regresi: model simulasi, bukan pengukuran independen.")
    print("Galat relatif residual Gauss dengan pembanding nol ditulis nan (tidak terdefinisi).")



def _angka(nilai: float) -> str:
    if not math.isfinite(float(nilai)):
        return "Tidak terdefinisi"
    return f"{float(nilai):.12g}"


def _tabel_markdown(kolom: list[tuple[str, str]], baris: list[dict]) -> str:
    def teks(v: Any) -> str:
        return str(v).replace("|", "\\|").replace("\n", " ")
    hasil = ["| " + " | ".join(label for _, label in kolom) + " |",
             "| " + " | ".join("---" for _ in kolom) + " |"]
    hasil.extend("| " + " | ".join(teks(r.get(k, "—")) for k, _ in kolom) + " |" for r in baris)
    return "\n".join(hasil)


def lengkapi_bab3(studi: StudiKasus, hasil: dict[str, Any], tujuan: Path,
                  buat_grafik: bool = True, buka: bool = True) -> dict[str, Any]:
    """Susun 3.1–3.3 dari hasil aktif, jalankan skenario, ekspor HTML/MD/CSV/JSON."""
    from pengujian.skenario_bab3 import jalankan_skenario_bab3

    p, meta = studi.parameter, hasil['model']
    lo, hi = studi.rentang
    target, t = p['target_debit_liter_per_menit'], p['waktu_evaluasi_menit']
    bis, nr = hasil['bisection'], hasil['newton']
    a, b, c = (_angka(v) for v in studi.koefisien)
    model_teks = f"Q(t) = ({a})t² + ({b})t + ({c}) liter/menit"
    inputs = [
        f"Q(t)−{target:g}=0; interval={p['interval_bisection_menit']}; tol={p['toleransi']:g}; maks={p['maksimum_iterasi']}",
        f"Q(t)−{target:g}=0; Q′(t)=2({a})t+({b}); x0={p['tebakan_awal_newton_menit']:g}; tol={p['toleransi']:g}; maks={p['maksimum_iterasi']}",
        f"Titik kalibrasi t={p['titik_kalibrasi_menit']}; Ax=b; partial pivoting",
        f"Seluruh {len(studi.waktu)} titik pengamatan; evaluasi t={t:g} menit",
        f"Seluruh {len(studi.waktu)} titik; derajat={p['derajat_regresi']}; evaluasi t={t:g} menit",
        f"Integral Q(t) pada [{lo:g},{hi:g}] menit; n={p['jumlah_pias']}",
        f"Integral Q(t) pada [{lo:g},{hi:g}] menit; n={p['jumlah_pias']} (genap)",
    ]
    pembanding = ["Rumus akar analitik", "Rumus akar analitik", "Solusi langsung NumPy",
                  "Model kalibrasi simulasi", "Model kalibrasi simulasi", "Integral analitik model", "Integral analitik model"]
    tabel = []
    for i, r in enumerate(hasil['ringkasan']):
        tabel.append({'metode': r['metode'], 'input': inputs[i],
                      'iterasi_pias': f"{r['iterasi']} iterasi" if r['iterasi'] != '' else (f"{r['pias']} pias" if r['pias'] != '' else 'Tidak memakai iterasi/pias'),
                      'hasil': _angka(r['hasil']), 'pembanding': f"{_angka(r['pembanding'])} ({pembanding[i]})",
                      'galat': _angka(r['galat_mutlak']), 'satuan': r['satuan']})
    referensi_gauss = np.linalg.solve(studi.A, studi.b)
    tabel[2].update({'metode': 'Eliminasi Gauss',
                     'hasil': f"[a,b,c] = [{', '.join(_angka(v) for v in studi.koefisien)}]",
                     'pembanding': f"[{', '.join(_angka(v) for v in referensi_gauss)}] (solusi langsung NumPy)",
                     'galat': f"Norma residual = {_angka(meta['residual_gauss'])}",
                     'satuan': 'a: L/menit³; b: L/menit²; c: L/menit'})
    data = [{'waktu': _angka(x), 'debit': _angka(y)} for x, y in zip(studi.waktu, studi.debit)]
    parameter = [{'parameter': nama, 'nilai': nilai} for nama, nilai in [
        ('Rentang model (menit)', f'[{lo:g}, {hi:g}]'), ('Target debit (liter/menit)', _angka(target)),
        ('Toleransi akar', _angka(p['toleransi'])), ('Maksimum iterasi', p['maksimum_iterasi']),
        ('Interval Bisection', str(p['interval_bisection_menit'])), ('Tebakan awal Newton (menit)', _angka(p['tebakan_awal_newton_menit'])),
        ('Waktu evaluasi (menit)', _angka(t)), ('Derajat regresi', p['derajat_regresi']),
        ('Jumlah pias utama', p['jumlah_pias']), ('Variasi pias', str(p['variasi_pias']))]]
    variasi = [{'n': r['n'], 'trap': _angka(r['trapezoidal_liter']), 'simp': _angka(r['simpson_liter']),
                'galat_trap': _angka(r['galat_trapezoidal_liter']), 'galat_simp': _angka(r['galat_simpson_liter'])}
               for r in hasil['variasi_pias']]
    matriks = [{'t': _angka(titik), 'a': _angka(baris[0]), 'b': _angka(baris[1]),
                'c': _angka(baris[2]), 'q': _angka(q)} for titik, baris, q in zip(p['titik_kalibrasi_menit'], studi.A, studi.b)]
    koef_reg = ', '.join(_angka(v) for v in meta['koefisien_regresi'])
    r2 = _angka(meta['r2']) if meta['r2'] is not None else 'Tidak terdefinisi (data konstan)'
    if nr['iterasi'] < bis['iterasi']:
        perbandingan = 'lebih sedikit'
    elif nr['iterasi'] > bis['iterasi']:
        perbandingan = 'lebih banyak'
    else:
        perbandingan = 'sama banyak'
    kecil, besar = min(hasil['variasi_pias'], key=lambda r: r['n']), max(hasil['variasi_pias'], key=lambda r: r['n'])
    grafik = [
        {'judul': 'Gambar 3.1 Akar persamaan target debit', 'narasi':
         f"Kurva menyatakan Q(t)−{target:g}. Perpotongan dengan sumbu nol menunjukkan waktu saat debit mencapai {target:g} liter/menit. Newton-Raphson memperoleh waktu {_angka(nr['akar'])} menit; akar analitik pembanding adalah {_angka(hasil['ringkasan'][1]['pembanding'])} menit."},
        {'judul': 'Gambar 3.2 Perbandingan konvergensi akar', 'narasi':
         f"Pada toleransi {p['toleransi']:g}, Bisection memakai {bis['iterasi']} iterasi dan Newton-Raphson {nr['iterasi']} iterasi. Newton memakai iterasi {perbandingan} pada kasus ini. Sumbu vertikal menunjukkan galat mutlak terhadap akar analitik; nilai di bawah 1e−16 ditampilkan pada lantai grafik. Newton memerlukan turunan dan tebakan awal yang sesuai."},
        {'judul': 'Gambar 3.3 Pemeriksaan solusi Eliminasi Gauss', 'narasi':
         f"Batang membandingkan ruas kanan b dengan hasil Ax. Koefisien model adalah [a,b,c]=[{a}, {b}, {c}], dengan norma residual {_angka(meta['residual_gauss'])}. Kedekatan batang menunjukkan pemenuhan persamaan kalibrasi, bukan bukti akurasi model terhadap pengukuran independen."},
        {'judul': 'Gambar 3.4 Interpolasi Lagrange', 'narasi':
         f"Kurva interpolasi dibentuk dari seluruh {len(studi.waktu)} titik pengamatan. Pada t={t:g} menit diperoleh debit {tabel[3]['hasil']} liter/menit, sedangkan model kalibrasi memberi {_angka(hasil['ringkasan'][3]['pembanding'])} liter/menit. Galat terhadap model simulasi sebesar {tabel[3]['galat']} liter/menit."},
        {'judul': 'Gambar 3.5 Regresi polinomial', 'narasi':
         f"Regresi derajat {p['derajat_regresi']} memiliki koefisien (pangkat menurun) [{koef_reg}] dan R²={r2}. Prediksi pada t={t:g} menit adalah {tabel[4]['hasil']} liter/menit. Regresi mendekati seluruh data melalui kuadrat terkecil; R² tidak menjamin prediksi di luar rentang pengamatan."},
        {'judul': 'Gambar 3.6 Area pengisian dan pias integrasi', 'narasi':
         f"Luas di bawah kurva debit pada [{lo:g},{hi:g}] menit menyatakan volume air dalam liter. Dengan {p['jumlah_pias']} pias, Trapezoidal menghasilkan {tabel[5]['hasil']} liter dan Simpson 1/3 {tabel[6]['hasil']} liter. Volume analitik model adalah {_angka(meta['volume_analitik_liter'])} liter. Sisi atas pias trapesium digambar sebagai garis lurus antar titik."},
        {'judul': 'Gambar 3.7 Galat integrasi terhadap jumlah pias', 'narasi':
         f"Galat Trapezoidal pada n={kecil['n']} adalah {_angka(kecil['galat_trapezoidal_liter'])} liter; pada n={besar['n']} sebesar {_angka(besar['galat_trapezoidal_liter'])} liter. Untuk model kuadratik ini, galat Trapezoidal berorde 1/n². Simpson 1/3 eksak secara matematis untuk polinomial sampai derajat tiga; galat sangat kecil dapat berasal dari pembulatan floating-point. Lantai tampilan galat adalah 1e−16."},
    ]
    uji = jalankan_skenario_bab3()
    laporan = {'latar': f"Studi simulasi pengisian tangki selama {lo:g}–{hi:g} menit untuk menentukan waktu target debit, model debit, nilai antara pengamatan dan volume air masuk.",
               'asumsi': 'Asumsi studi kasus: ' + '; '.join(p.get('asumsi', [])) + '.',
               'model_teks': model_teks, 'data': data, 'parameter': parameter, 'hasil': tabel,
               'matriks': matriks, 'variasi': variasi, 'grafik': grafik, 'pengujian': uji, 'buat_grafik': buat_grafik,
               'koefisien_teks': f"Koefisien Gauss [{a}, {b}, {c}]; residual {_angka(meta['residual_gauss'])}. Koefisien regresi (pangkat menurun): [{koef_reg}]; R²={r2}.",
               'catatan': 'Pembanding akar dan integral berasal dari bentuk analitik model kalibrasi. Pembanding Lagrange/regresi adalah model simulasi, bukan pengukuran independen. Pembanding koefisien Gauss dihitung memakai np.linalg.solve; norma residual ||Ax−b||₂ ditampilkan sebagai pemeriksaan tambahan dalam liter/menit. Tanda tidak terdefinisi digunakan bila pembanding galat relatif nol.',
               'riwayat_bis': [{'iterasi': int(r[0]), 'nilai': _angka(r[3]), 'residual': _angka(r[4]), 'galat': _angka(r[5])} for r in bis['riwayat']],
               'riwayat_nr': [{'iterasi': int(r[0]), 'nilai': _angka(r[4]), 'residual': _angka(r[2]), 'galat': _angka(r[5])} for r in nr['riwayat']]}
    data_dir, uji_dir = tujuan / 'hasil/bab3', tujuan / 'hasil/pengujian'
    _csv(data_dir / 'input_pengamatan.csv', data)
    _csv(data_dir / 'parameter.csv', parameter)
    _csv(data_dir / 'hasil_metode.csv', tabel)
    _csv(uji_dir / 'bab3_skenario.csv', uji['skenario'])
    uji_dir.mkdir(parents=True, exist_ok=True)
    (uji_dir / 'bab3_skenario.json').write_text(json.dumps(uji, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    md = tujuan / 'laporan/03_hasil_pengujian/bab_3.md'
    md.parent.mkdir(parents=True, exist_ok=True)
    bagian = ['# BAB III. Hasil Implementasi, Visualisasi dan Pengujian',
              '## 3.1 Studi Kasus dan Hasil Perhitungan', laporan['latar'], laporan['asumsi'], model_teks,
              'Tabel 3.1 Data pengamatan simulasi', _tabel_markdown([('waktu','Waktu (menit)'),('debit','Debit (liter/menit)')], data),
              'Tabel 3.2 Parameter aktif', _tabel_markdown([('parameter','Parameter'),('nilai','Nilai')], parameter),
              'Tabel 3.3 Hasil perhitungan', _tabel_markdown([(k,k.replace('_',' ').title()) for k in tabel[0]], tabel), laporan['catatan'],
              'Tabel 3.4 Matriks kalibrasi', _tabel_markdown([('t','Waktu t'),('a','t²'),('b','t'),('c','1'),('q','Q(t)')], matriks), laporan['koefisien_teks'],
              'Tabel 3.5 Variasi pias', _tabel_markdown([(k,k.replace('_',' ').title()) for k in variasi[0]], variasi),
              '## 3.2 Visualisasi Hasil dan Narasi Pembacaan']
    if buat_grafik:
        for nama, g in zip(GRAFIK_SEMUA, grafik):
            bagian.extend([f"![{g['judul']}](../../grafik/{nama})", g['judul'], g['narasi']])
    else:
        bagian.append('Grafik dilewati oleh --tanpa-grafik. Jalankan ulang tanpa pilihan tersebut untuk menyertakan visualisasi Matplotlib.')
    bagian.extend(['## 3.3 Pengujian Program', f"Eksekusi {uji['waktu_wib']} (WIB); Python {uji['python']}; NumPy {uji['numpy']}; sistem {uji['sistem']}.",
                   uji['catatan'], _tabel_markdown([(k,k.title()) for k in uji['skenario'][0]], uji['skenario']),
                   f"Hasil aktual: {uji['lulus']} dari {uji['total']} skenario lulus; {uji['gagal']} gagal. Penolakan input yang sesuai harapan berarti validasi bekerja."])
    md.write_text('\n\n'.join(bagian) + '\n', encoding='utf-8')
    laporan['unduhan'] = [('Hasil perhitungan CSV', data_dir / 'hasil_metode.csv'),
                          ('Pengujian CSV', uji_dir / 'bab3_skenario.csv'), ('Bab III Markdown', md)]
    halaman = tujuan / ('grafik/index.html' if buat_grafik else 'hasil/bab3/index.html')
    tampilkan_bab3(laporan, [tujuan / 'grafik' / nama for nama in GRAFIK_SEMUA] if buat_grafik else [],
                  nama_file=halaman, buka=buka and buat_grafik)
    print(f"Pengujian Bab III: {uji['lulus']}/{uji['total']} lulus; {uji['gagal']} gagal.")
    return {**laporan, 'halaman': halaman, 'markdown': md}


def _masukan(label: str, default: Any, tipe: type = float) -> Any:
    teks = input(f"{label} [{default}]: ").strip()
    try:
        nilai = tipe(teks) if teks else default
    except ValueError as exc:
        raise ValueError(f"{label}: masukkan bilangan {'bulat' if tipe is int else 'valid'}.") from exc
    if not np.isfinite(nilai):
        raise ValueError(f"{label} harus hingga.")
    return nilai


def _vektor(label: str, n: int) -> list[float]:
    try:
        nilai = [float(t) for t in input(label).replace(",", " ").split()]
    except ValueError as exc:
        raise ValueError("Gunakan angka dengan titik desimal, dipisahkan spasi.") from exc
    if len(nilai) != n or not np.isfinite(nilai).all():
        raise ValueError(f"Diperlukan {n} angka hingga.")
    return nilai


def menu(studi: StudiKasus, tujuan: Path, buat_grafik: bool, buka_grafik: bool = True) -> None:
    p = studi.parameter
    grafik_dir = tujuan / "grafik"
    while True:
        print("\nSISTEM ANALISIS TANGKI AIR")
        print("1. Bisection          2. Newton-Raphson      3. Eliminasi Gauss")
        print("4. Lagrange           5. Regresi polinomial  6. Trapezoidal")
        print("7. Simpson 1/3        8. Bab III lengkap: hitung, grafik, pengujian")
        print("9. Lihat data         0. Keluar")
        pilihan = input("Pilih menu: ").strip()
        if pilihan == "0":
            return
        try:
            gambar: list[Path] = []
            if pilihan in {"1", "2"}:
                target = _masukan("Target debit (liter/menit)", p["target_debit_liter_per_menit"])
                eksak = akar_analitik(studi, target)
                tol = _masukan("Toleransi", p["toleransi"])
                maksimum = _masukan("Maksimum iterasi", p["maksimum_iterasi"], int)
                fungsi = lambda t: studi.model(t) - target
                if pilihan == "1":
                    a = _masukan("Batas bawah (menit)", p["interval_bisection_menit"][0])
                    b = _masukan("Batas atas (menit)", p["interval_bisection_menit"][1])
                    _dalam_rentang(studi, a, b)
                    hasil = bisection(fungsi, a, b, tol, maksimum)
                else:
                    x0 = _masukan("Tebakan awal (menit)", p["tebakan_awal_newton_menit"])
                    _dalam_rentang(studi, x0)
                    hasil = newton_raphson(fungsi, np.polyder(studi.model), x0, tol, maksimum)
                _dalam_rentang(studi, hasil["akar"])
                print(f"Akar: {hasil['akar']:.9f} menit; iterasi: {hasil['iterasi']}; konvergen: {hasil['konvergen']}")
                print(hasil["alasan"], hitung_galat(eksak, hasil["akar"]))
                if buat_grafik:
                    nama = "Bisection" if pilihan == "1" else "Newton-Raphson"
                    gambar = [grafik_dir / f"{nama.lower()}_akar.png", grafik_dir / f"{nama.lower()}_konvergensi.png"]
                    status = "konvergen" if hasil["konvergen"] else "belum konvergen"
                    plot_akar_fungsi(fungsi, hasil["akar"], studi.rentang, f"{nama}: target {target:g} L/menit ({status})", gambar[0])
                    plot_konvergensi({nama: (hasil["riwayat"], 3 if pilihan == "1" else 4)}, eksak,
                                     f"Konvergensi {nama} ({status})", gambar[1])
            elif pilihan == "3":
                if input("Gunakan matriks kalibrasi studi kasus? [Y/n]: ").strip().lower() == "n":
                    n = _masukan("Ukuran matriks", 3, int)
                    if not 1 <= n <= 100:
                        raise ValueError("Ukuran matriks interaktif harus 1–100.")
                    A = np.asarray([_vektor(f"Baris {i+1} ({n} angka): ", n) for i in range(n)])
                    b = np.asarray(_vektor(f"Ruas kanan b ({n} angka): ", n))
                else:
                    A, b = studi.A, studi.b
                solusi = eliminasi_gauss(A, b)
                print("Solusi:", solusi, "| Norma residual:", np.linalg.norm(A @ solusi - b))
                if buat_grafik:
                    gambar = [grafik_dir / "solusi_gauss.png"]
                    plot_solusi_gauss(A, b, solusi, gambar[0])
            elif pilihan in {"4", "5"}:
                t = _masukan("Waktu evaluasi (menit)", p["waktu_evaluasi_menit"])
                _dalam_rentang(studi, t)
                if pilihan == "4":
                    nilai = float(interpolasi_lagrange(studi.waktu, studi.debit, t))
                else:
                    derajat = _masukan("Derajat regresi", p["derajat_regresi"], int)
                    reg = regresi_polinomial(studi.waktu, studi.debit, derajat)
                    nilai = float(reg["model"](t))
                    print("Koefisien:", reg["koefisien"], "| R²:", reg["r2"])
                print(f"Debit: {nilai:.9f} liter/menit", hitung_galat(float(studi.model(t)), nilai))
                print("Pembanding: model kalibrasi simulasi.")
                if buat_grafik:
                    grid = np.linspace(*studi.rentang, 400)
                    if pilihan == "4":
                        nama = "Interpolasi Lagrange"
                        kurva = interpolasi_lagrange(studi.waktu, studi.debit, grid)
                        gambar = [grafik_dir / "interpolasi.png"]
                    else:
                        nama = f"Regresi derajat {derajat}"
                        kurva = reg["model"](grid)
                        gambar = [grafik_dir / "regresi.png"]
                    plot_kurva_data(studi.waktu, studi.debit, grid, kurva, nama,
                                   f"{nama}: Q({t:g}) = {nilai:.6g} L/menit", gambar[0], studi.model)
            elif pilihan in {"6", "7"}:
                lo, hi = studi.rentang
                a = _masukan("Waktu awal (menit)", lo)
                b = _masukan("Waktu akhir (menit)", hi)
                _dalam_rentang(studi, a, b)
                if a > b:
                    raise ValueError("Waktu akhir pengisian harus >= waktu awal.")
                n = _masukan("Jumlah pias", p["jumlah_pias"], int)
                fungsi_integral = trapezoidal if pilihan == "6" else simpson_13
                hasil = fungsi_integral(studi.model, a, b, n)
                antiturunan = np.polyint(studi.model)
                eksak = float(antiturunan(b) - antiturunan(a))
                print(f"Volume: {hasil['hasil']:.9f} liter", hitung_galat(eksak, hasil["hasil"]))
                if buat_grafik:
                    nama = "Trapezoidal" if pilihan == "6" else "Simpson 1/3"
                    gambar = [grafik_dir / ("trapezoidal.png" if pilihan == "6" else "simpson.png")]
                    plot_area_integral(studi.model, a, b, hasil["x"], hasil["y"],
                                       f"{nama}: volume {hasil['hasil']:.6g} liter (n={n})", gambar[0],
                                       metode="trapezoidal" if pilihan == "6" else "simpson")
            elif pilihan == "8":
                hasil = jalankan_semua(studi, tujuan, buat_grafik)
                tampilkan_ringkasan(hasil)
                print(f"Tabel tersimpan: {tujuan / 'hasil/perhitungan'}")
                lengkapi_bab3(studi, hasil, tujuan, buat_grafik, buka_grafik)
            elif pilihan == "9":
                print("Waktu (menit) | Debit (liter/menit)")
                for t, q in zip(studi.waktu, studi.debit):
                    print(f"{t:13g} | {q:g}")
                print("Model kalibrasi:\n", studi.model)
                print("Asumsi:", "; ".join(p.get("asumsi", [])))
            else:
                print("Pilih angka 0–9.")
            if gambar:
                tampilkan_grafik(gambar, buka=buka_grafik)
        except (ValueError, ZeroDivisionError, np.linalg.LinAlgError, OSError, OverflowError) as exc:
            print(f"Kesalahan: {exc}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Analisis numerik debit dan volume pengisian tangki air.")
    parser.add_argument("--semua", "--bab3", dest="semua", action="store_true", help="Jalankan semua metode dan susun Bab III lengkap tanpa menu interaktif.")
    parser.add_argument("--tanpa-grafik", action="store_true", help="Hitung dan ekspor tabel tanpa membuat PNG.")
    parser.add_argument("--tanpa-tampilan", action="store_true", help="Simpan PNG dan galeri HTML tanpa membuka browser.")
    parser.add_argument("--data", type=Path, default=ROOT / "data", help="Folder CSV pengamatan dan JSON parameter.")
    parser.add_argument("--output", type=Path, default=ROOT, help="Folder induk hasil/ dan grafik/.")
    args = parser.parse_args(argv)
    try:
        studi = muat_studi_kasus(args.data)
        tujuan = args.output.resolve()
        if args.semua:
            hasil = jalankan_semua(studi, tujuan, not args.tanpa_grafik)
            tampilkan_ringkasan(hasil)
            print(f"Tabel tersimpan: {tujuan / 'hasil/perhitungan'}")
            laporan = lengkapi_bab3(studi, hasil, tujuan, not args.tanpa_grafik, not args.tanpa_tampilan)
            if laporan['pengujian']['gagal']:
                return 1
        else:
            menu(studi, tujuan, not args.tanpa_grafik, not args.tanpa_tampilan)
    except (ValueError, KeyError, TypeError, ZeroDivisionError, np.linalg.LinAlgError, OSError, OverflowError) as exc:
        print(f"Kesalahan: {exc}", file=sys.stderr)
        return 1
    except (EOFError, KeyboardInterrupt):
        print("\nProgram ditutup.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
