"""Data dan orkestrasi studi kasus umum; algoritma tetap pada modul anggota.

Satu studi berupa pasangan x/y dan model polinomial kalibrasi. Integral model
bukan selalu volume: satuannya mengikuti besaran yang dimasukkan pengguna.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
import json
import os
from pathlib import Path
import tempfile
from typing import Any

import numpy as np

from akar_spl import bisection, eliminasi_gauss, newton_raphson
from integrasi_galat import hitung_galat, simpson_13, trapezoidal
from kurva_visual import interpolasi_lagrange, regresi_polinomial

METODE = {"1": "Bisection", "2": "Newton-Raphson", "3": "Eliminasi Gauss",
          "4": "Interpolasi Lagrange", "5": "Regresi polinomial",
          "6": "Trapezoidal", "7": "Simpson 1/3"}


def _angka(nilai: Any, nama: str) -> float:
    if isinstance(nilai, bool) or not isinstance(nilai, (int, float)):
        raise ValueError(f"{nama} harus berupa angka.")
    angka = float(nilai)
    if not math.isfinite(angka):
        raise ValueError(f"{nama} harus hingga, bukan NaN/Infinity.")
    return angka


def _bulat(nilai: Any, nama: str, minimum: int, maksimum: int) -> int:
    if isinstance(nilai, bool) or not isinstance(nilai, int) or not minimum <= nilai <= maksimum:
        raise ValueError(f"{nama} harus bilangan bulat {minimum}–{maksimum}.")
    return nilai


def bersihkan_json(nilai: Any) -> Any:
    """JSON ketat: nilai galat relatif tak terdefinisi menjadi null."""
    if isinstance(nilai, np.ndarray):
        return bersihkan_json(nilai.tolist())
    if isinstance(nilai, dict):
        return {k: bersihkan_json(v) for k, v in nilai.items()}
    if isinstance(nilai, (list, tuple)):
        return [bersihkan_json(v) for v in nilai]
    if isinstance(nilai, (float, np.floating)):
        return float(nilai) if math.isfinite(float(nilai)) else None
    if isinstance(nilai, np.integer):
        return int(nilai)
    return nilai


@dataclass
class StudiUmum:
    konfigurasi: dict[str, Any]
    x: np.ndarray
    y: np.ndarray
    A: np.ndarray
    b: np.ndarray
    koefisien: np.ndarray
    pusat: float
    skala: float

    @property
    def nama(self) -> str:
        return self.konfigurasi["nama"]

    @property
    def model_z(self) -> np.poly1d:
        return np.poly1d(self.koefisien)

    def model(self, x: Any) -> Any:
        return self.model_z((np.asarray(x) - self.pusat) / self.skala)

    def turunan(self, x: float) -> float:
        return float(np.polyder(self.model_z)((x - self.pusat) / self.skala) / self.skala)

    def integral(self, a: float, b: float) -> float:
        anti = np.polyint(self.model_z)
        return float(self.skala * (anti((b - self.pusat) / self.skala) - anti((a - self.pusat) / self.skala)))

    def akar_pembanding(self) -> list[float]:
        p = self.koefisien.copy()
        p[-1] -= self.konfigurasi["target"]
        # Koefisien sisa pembulatan Gauss bukan suku polinomial bermakna.
        ambang = 32 * np.finfo(float).eps * max(1.0, float(np.max(abs(self.koefisien))))
        while len(p) > 1 and abs(p[0]) <= ambang:
            p = p[1:]
        if len(p) <= 1:
            return []
        lo, hi = self.x[0], self.x[-1]
        roots = np.roots(p)
        return sorted(float(r.real * self.skala + self.pusat) for r in roots
                      if abs(r.imag) <= 1e-8 and lo <= r.real * self.skala + self.pusat <= hi)


def simpan_studi_aktif(studi: StudiUmum, tujuan: Path) -> Path:
    """Ganti snapshot secara atomik agar server tidak membaca JSON setengah jadi."""
    folder = tujuan / "hasil/studi_kasus"
    folder.mkdir(parents=True,exist_ok=True)
    path = folder / "aktif.json"
    sementara: str | None = None
    try:
        with tempfile.NamedTemporaryFile(mode="w",encoding="utf-8",dir=folder,delete=False) as f:
            sementara = f.name
            json.dump(studi.konfigurasi,f,ensure_ascii=False,allow_nan=False,indent=2)
            f.write("\n")
        os.replace(sementara,path)
    finally:
        if sementara and Path(sementara).exists():
            Path(sementara).unlink()
    return path


def buat_studi_umum(data: Any) -> StudiUmum:
    """Validasi input manual/JSON yang sama sebelum mengganti studi aktif."""
    if not isinstance(data, dict) or data.get("versi", 1) != 1:
        raise ValueError("Studi harus berupa objek JSON dengan versi 1.")
    p: dict[str, Any] = {"versi": 1}
    for nama, default in [("nama", "Studi kasus"), ("label_x", "x"), ("satuan_x", "unit x"),
                          ("label_y", "y"), ("satuan_y", "unit y"),
                          ("satuan_integral", "unit y × unit x")]:
        teks = data.get(nama, default)
        if not isinstance(teks, str) or not teks.strip() or len(teks) > 120 or any(ord(c) < 32 for c in teks):
            raise ValueError(f"{nama} harus teks 1–120 karakter tanpa karakter kontrol.")
        p[nama] = teks.strip()
    xs, ys = data.get("x"), data.get("y")
    if not isinstance(xs, list) or not isinstance(ys, list) or not 3 <= len(xs) <= 30 or len(xs) != len(ys):
        raise ValueError("Masukkan 3–30 pasangan x/y dengan panjang sama.")
    x = np.array([_angka(v, "x") for v in xs])
    y = np.array([_angka(v, "y") for v in ys])
    if len(np.unique(x)) != len(x):
        raise ValueError("Nilai x harus unik.")
    if np.any(abs(x) > 1e6) or np.any(abs(y) > 1e9):
        raise ValueError("Batas nilai: |x| ≤ 1.000.000 dan |y| ≤ 1.000.000.000.")
    # Indeks kalibrasi merujuk urutan input; pengurutan tidak mengubah titiknya.
    derajat = _bulat(data.get("derajat_model", 2), "Derajat model", 0, min(5, len(x)-1))
    indeks = data.get("kalibrasi", np.linspace(0, len(x)-1, derajat+1, dtype=int).tolist())
    if not isinstance(indeks, list) or len(indeks) != derajat+1:
        raise ValueError("Jumlah titik kalibrasi harus derajat model + 1.")
    indeks = [_bulat(i, "Indeks kalibrasi", 0, len(x)-1) for i in indeks]
    if len(set(indeks)) != len(indeks):
        raise ValueError("Titik kalibrasi tidak boleh berulang.")
    lo, hi = float(np.min(x)), float(np.max(x))
    pusat, skala = (lo+hi)/2, (hi-lo)/2
    A = np.vander((x[indeks]-pusat)/skala, derajat+1)
    b = y[indeks]
    koef = eliminasi_gauss(A, b)
    for nama, default in [("target", float(np.mean(y))), ("evaluasi", pusat),
                          ("batas_bawah", lo), ("batas_atas", hi), ("tebakan_awal", pusat),
                          ("toleransi", 1e-6)]:
        p[nama] = _angka(data.get(nama, default), nama)
    if abs(p["target"]) > 1e9:
        raise ValueError("Target harus berada pada −1.000.000.000 sampai 1.000.000.000.")
    if not lo <= p["batas_bawah"] < p["batas_atas"] <= hi:
        raise ValueError("Interval akar harus meningkat di dalam rentang data.")
    if not all(lo <= p[k] <= hi for k in ("evaluasi", "tebakan_awal")):
        raise ValueError("Evaluasi dan tebakan awal harus di dalam rentang data.")
    if not 1e-14 <= p["toleransi"] <= 1:
        raise ValueError("Toleransi harus antara 1e-14 dan 1.")
    p["maksimum_iterasi"] = _bulat(data.get("maksimum_iterasi", 100), "Maksimum iterasi", 1, 1000)
    p["pias"] = _bulat(data.get("pias", 10), "Jumlah pias", 2, 10000)
    if p["pias"] % 2:
        raise ValueError("Jumlah pias harus genap untuk Simpson 1/3.")
    p["derajat_regresi"] = _bulat(data.get("derajat_regresi", min(2,len(x)-1)), "Derajat regresi", 0, min(8,len(x)-1))
    p.update(x=x.tolist(), y=y.tolist(), derajat_model=derajat, kalibrasi=indeks)
    return StudiUmum(p, x, y, A, b, koef, pusat, skala)


def hitung_studi_umum(studi: StudiUmum, pilihan: str = "8") -> tuple[dict, dict]:
    """Jalankan metode terpilih; kegagalan satu metode tidak menutup yang lain."""
    if pilihan not in {*METODE, "8"}:
        raise ValueError("Pilih metode 1–8.")
    p, baris, rincian = studi.konfigurasi, [], {}
    lo, hi = float(min(studi.x)), float(max(studi.x))
    def tambah(nama: str, nilai: Any, acuan: Any, satuan: str, **extra: Any) -> None:
        galat = hitung_galat(acuan, nilai) if isinstance(nilai, (float,int)) and acuan is not None else {}
        baris.append({"metode": nama, "hasil": nilai, "pembanding": acuan, "satuan": satuan,
                      "status": "Selesai", "iterasi": None, "pias": None, "pesan": "",
                      **galat, **extra})
    for nomor, nama in METODE.items():
        if pilihan != "8" and pilihan != nomor:
            continue
        try:
            with np.errstate(over="raise", invalid="raise", divide="raise"):
                if nomor in {"1", "2"}:
                    f = lambda x: float(studi.model(x)-p["target"])
                    r = (bisection(f, p["batas_bawah"], p["batas_atas"], p["toleransi"], p["maksimum_iterasi"])
                         if nomor == "1" else newton_raphson(f, studi.turunan, p["tebakan_awal"], p["toleransi"], p["maksimum_iterasi"]))
                    if not lo <= r["akar"] <= hi:
                        raise ValueError("Akar berada di luar rentang data; hasil tidak digunakan sebagai prediksi.")
                    kandidat = studi.akar_pembanding()
                    acuan = min(kandidat, key=lambda x: abs(x-r["akar"])) if kandidat else None
                    tambah(nama, r["akar"], acuan, p["satuan_x"], iterasi=r["iterasi"],
                           status="Konvergen" if r["konvergen"] else "Belum konvergen",
                           pesan=r["alasan"] + " Pembanding: akar model dari NumPy, bukan pengukuran independen.")
                    rincian[nomor] = r
                elif nomor == "3":
                    # Model sudah dihitung dengan fungsi Gauss milik Anggota 1.
                    acuan = np.linalg.solve(studi.A, studi.b)
                    residual = float(np.linalg.norm(studi.A@studi.koefisien-studi.b))
                    tambah(nama, studi.koefisien.tolist(), acuan.tolist(), "koefisien dalam z",
                           galat_mutlak=float(np.linalg.norm(studi.koefisien-acuan)),
                           pesan=f"Residual ||Ax−b||₂={residual:.9g} {p['satuan_y']}; z=(x−{studi.pusat:g})/{studi.skala:g}.")
                elif nomor == "4":
                    nilai = float(interpolasi_lagrange(studi.x, studi.y, p["evaluasi"]))
                    tambah(nama, nilai, float(studi.model(p["evaluasi"])), p["satuan_y"],
                           pesan="Pembanding: model kalibrasi, bukan pengukuran independen.")
                elif nomor == "5":
                    # Normalisasi x juga melindungi regresi pada skala besar.
                    reg = regresi_polinomial((studi.x-studi.pusat)/studi.skala, studi.y, p["derajat_regresi"])
                    nilai = float(reg["model"]((p["evaluasi"]-studi.pusat)/studi.skala))
                    tambah(nama, nilai, float(studi.model(p["evaluasi"])), p["satuan_y"],
                           pesan=f"R²={reg['r2']:.9g}; pembanding model kalibrasi, bukan pengukuran independen.")
                    rincian[nomor] = reg
                else:
                    r = (trapezoidal if nomor == "6" else simpson_13)(studi.model, lo, hi, p["pias"])
                    tambah(nama, r["hasil"], studi.integral(lo,hi), p["satuan_integral"], pias=r["n"],
                           pesan="Integral bertanda model kalibrasi; makna fisik bergantung pada besaran kasus.")
                    rincian[nomor] = r
        except (ValueError, ZeroDivisionError, FloatingPointError, OverflowError, np.linalg.LinAlgError) as exc:
            baris.append({"metode": nama, "hasil": None, "pembanding": None, "satuan": "",
                          "status": "Tidak tersedia", "iterasi": None, "pias": None, "pesan": str(exc)})
    laporan = {"studi": p, "model": {"koefisien_z": studi.koefisien.tolist(), "pusat": studi.pusat, "skala": studi.skala},
               "catatan": "Tujuh metode menjawab pertanyaan berbeda. Pembanding berasal dari model, bukan kebenaran data lapangan.",
               "hasil": baris}
    return bersihkan_json(laporan), rincian
