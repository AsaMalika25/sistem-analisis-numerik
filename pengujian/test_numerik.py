"""Uji nilai acuan PDF, kondisi batas, ekspor, dan menu tanpa dependensi pytest."""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from contextlib import redirect_stdout
import io

import matplotlib.pyplot as plt
import numpy as np

from akar_spl import bisection, eliminasi_gauss, newton_raphson
from integrasi_galat import hitung_galat, simpson_13, trapezoidal
from kurva_visual import interpolasi_lagrange, regresi_polinomial, tampilkan_grafik, plot_akar_fungsi
from main import ROOT, akar_analitik, jalankan_semua, muat_studi_kasus, main, menu


def f(t: float) -> float:
    return t * t + 2 * t - 16


def df(t: float) -> float:
    return 2 * t + 2


class AkarTest(unittest.TestCase):
    def test_nilai_dan_riwayat_pdf(self) -> None:
        for metode, hasil, jumlah in [("bis", bisection(f, 3, 4), 20),
                                      ("newton", newton_raphson(f, df, 3), 3)]:
            with self.subTest(metode=metode):
                self.assertTrue(hasil["konvergen"])
                self.assertLess(abs(hasil["akar"] - (math.sqrt(17) - 1)), 1e-6)
                self.assertEqual(hasil["iterasi"], jumlah)
                self.assertEqual(hasil["riwayat"].shape, (jumlah, 6))

    def test_akar_tepat_di_kedua_ujung(self) -> None:
        for a, b in [(0, 1), (-1, 0)]:
            hasil = bisection(lambda x: x, a, b)
            self.assertEqual(hasil["akar"], 0)
            self.assertEqual(hasil["iterasi"], 0)
            self.assertEqual(hasil["riwayat"].shape, (0, 6))
        self.assertEqual(newton_raphson(lambda x: x * x, lambda x: 2 * x, 0)["iterasi"], 0)

    def test_interval_tanpa_akar_dan_terbalik(self) -> None:
        for a, b in [(0, 2), (4, 3), (3, 3), (3, float("inf"))]:
            with self.subTest(a=a, b=b), self.assertRaises(ValueError):
                bisection(f, a, b)

    def test_turunan_nol(self) -> None:
        with self.assertRaises(ZeroDivisionError):
            newton_raphson(f, df, -1)

    def test_parameter_iterasi(self) -> None:
        for kwargs in [{"tol": 0}, {"tol": -1}, {"tol": float("nan")},
                       {"max_iter": 0}, {"max_iter": 1.5}, {"max_iter": True}]:
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                bisection(f, 3, 4, **kwargs)
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                newton_raphson(f, df, 3, **kwargs)

    def test_batas_iterasi_bukan_sukses(self) -> None:
        self.assertFalse(bisection(f, 3, 4, max_iter=1)["konvergen"])
        self.assertFalse(newton_raphson(f, df, 3, max_iter=1)["konvergen"])

    def test_nan_dan_stagnasi(self) -> None:
        with self.assertRaises(ValueError):
            bisection(lambda x: float("nan"), 0, 1)
        with self.assertRaises(ValueError):
            newton_raphson(f, lambda x: float("inf"), 3)
        hasil = newton_raphson(lambda x: 1.0, lambda x: 1e20, 1)
        self.assertFalse(hasil["konvergen"])


class GaussTest(unittest.TestCase):
    def test_partial_pivoting_dan_input_tetap(self) -> None:
        A = np.array([[0., 0., 1.], [4., 2., 1.], [16., 4., 1.]])
        b = np.array([4., 12., 28.])
        salinan = A.copy()
        np.testing.assert_allclose(eliminasi_gauss(A, b), [1, 2, 4], atol=1e-12)
        np.testing.assert_array_equal(A, salinan)
        np.testing.assert_array_equal(b, [4, 12, 28])

    def test_singular(self) -> None:
        for A in [[[1, 2], [2, 4]], [[0, 0], [0, 0]]]:
            with self.subTest(A=A), self.assertRaises(np.linalg.LinAlgError):
                eliminasi_gauss(A, [1, 2])

    def test_dimensi_dan_nan(self) -> None:
        for A, b in [([], []), ([[1, 2]], [1]), ([[1, 0], [0, 1]], [1]), ([[float("nan")]], [1])]:
            with self.subTest(A=A), self.assertRaises(ValueError):
                eliminasi_gauss(A, b)

    def test_matriks_kecil_dan_ruas_kolom(self) -> None:
        np.testing.assert_allclose(eliminasi_gauss([[2]], [[6]]), [3])
        A = np.array([[2., 1.], [1., 3.]]) * 1e-20
        b = np.array([4., 7.]) * 1e-20
        np.testing.assert_allclose(eliminasi_gauss(A, b), [1, 2])


class KurvaTest(unittest.TestCase):
    def setUp(self) -> None:
        self.x = np.arange(5.)
        self.y = np.array([4., 7.2, 12., 18.8, 28.])

    def test_lagrange_pdf_dan_titik_asli(self) -> None:
        self.assertAlmostEqual(interpolasi_lagrange(self.x, self.y, 2.5), 15.125)
        np.testing.assert_allclose(interpolasi_lagrange(self.x, self.y, self.x), self.y)
        np.testing.assert_allclose(interpolasi_lagrange([1], [7], np.array([0, 2])), [7, 7])

    def test_regresi_pdf(self) -> None:
        hasil = regresi_polinomial(self.x, self.y, 2)
        np.testing.assert_allclose(hasil["koefisien"], [1, 1.96, 4.08], atol=1e-12)
        self.assertAlmostEqual(float(hasil["model"](2.5)), 15.23)
        self.assertAlmostEqual(hasil["r2"], 0.99982669, places=8)

    def test_data_tidak_valid(self) -> None:
        for x, y in [([], []), ([0, 0], [1, 2]), ([0, 1], [1]), ([0, 1], [1, float("inf")])]:
            for fungsi in [interpolasi_lagrange, regresi_polinomial]:
                with self.subTest(fungsi=fungsi.__name__, x=x), self.assertRaises(ValueError):
                    fungsi(x, y, 1)
        with self.assertRaises(ValueError):
            interpolasi_lagrange(self.x, self.y, float("nan"))

    def test_derajat_regresi_dan_r2_konstan(self) -> None:
        for d in [-1, 5, 1.5, True]:
            with self.subTest(d=d), self.assertRaises(ValueError):
                regresi_polinomial(self.x, self.y, d)
        self.assertTrue(math.isnan(regresi_polinomial(self.x, [2] * 5, 0)["r2"]))


class IntegralTest(unittest.TestCase):
    def test_acuan_dan_konvergensi(self) -> None:
        q = lambda t: t * t + 2 * t + 4
        self.assertAlmostEqual(trapezoidal(q, 0, 4, 10)["hasil"], 53.44)
        for n in [2, 4, 10, 20, 100]:
            self.assertAlmostEqual(simpson_13(q, 0, 4, n)["hasil"], 160 / 3)
        e10 = abs(trapezoidal(q, 0, 4, 10)["hasil"] - 160 / 3)
        e20 = abs(trapezoidal(q, 0, 4, 20)["hasil"] - 160 / 3)
        self.assertAlmostEqual(e10 / e20, 4)

    def test_pias_tidak_valid(self) -> None:
        for n in [0, -2, 1.5, True]:
            for fungsi in [trapezoidal, simpson_13]:
                with self.subTest(n=n, fungsi=fungsi.__name__), self.assertRaises(ValueError):
                    fungsi(lambda x: x, 0, 1, n)
        for n in [1, 5]:
            with self.assertRaises(ValueError):
                simpson_13(lambda x: x, 0, 1, n)

    def test_interval_nol_terbalik_dan_fungsi_math(self) -> None:
        for fungsi in [trapezoidal, simpson_13]:
            self.assertEqual(fungsi(math.sin, 1, 1, 10)["hasil"], 0)
            self.assertAlmostEqual(fungsi(lambda x: 2., 2, 0, 10)["hasil"], -4)
        self.assertAlmostEqual(simpson_13(math.sin, 0, math.pi, 100)["hasil"], 2, places=7)

    def test_nilai_tidak_hingga(self) -> None:
        for fungsi in [trapezoidal, simpson_13]:
            with self.assertRaises(ValueError):
                fungsi(lambda x: float("nan"), 0, 1, 10)
            with self.assertRaises(ValueError):
                fungsi(math.sin, 0, float("inf"), 10)

    def test_galat(self) -> None:
        self.assertAlmostEqual(hitung_galat(100, 99)["galat_persen"], 1)
        self.assertAlmostEqual(hitung_galat(-100, -99)["galat_relatif"], .01)
        self.assertTrue(math.isnan(hitung_galat(0, 0)["galat_relatif"]))
        self.assertEqual(hitung_galat(0, 5)["galat_mutlak"], 5)
        with self.assertRaises(ValueError):
            hitung_galat(float("nan"), 0)


class AplikasiTest(unittest.TestCase):
    def test_studi_kasus_dan_ekspor(self) -> None:
        studi = muat_studi_kasus()
        self.assertAlmostEqual(akar_analitik(studi, 20), math.sqrt(17) - 1)
        with tempfile.TemporaryDirectory() as tmp:
            hasil = jalankan_semua(studi, Path(tmp), buat_grafik=False)
            self.assertEqual(len(hasil["ringkasan"]), 7)
            direktori = Path(tmp) / "hasil/perhitungan"
            self.assertEqual(len(list(direktori.glob('*.csv'))), 6)
            with (direktori / 'ringkasan.csv').open() as f_csv:
                self.assertEqual(len(list(csv.DictReader(f_csv))), 7)
            self.assertEqual(json.loads((direktori / 'model.json').read_text())["koefisien_gauss"], [1, 2, 4])

    def test_input_data_rusak_dan_parameter(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / 'data'
            shutil.copytree(ROOT / 'pengujian/fixtures/tangki', data)
            parameter = json.loads((data / 'parameter.json').read_text())
            for nama, nilai in [('jumlah_pias', 5), ('maksimum_iterasi', 0), ('variasi_pias', [2, 5]),
                                ('interval_bisection_menit', [3]), ('derajat_regresi', 5), ('toleransi', 0)]:
                with self.subTest(nama=nama):
                    (data / 'parameter.json').write_text(json.dumps({**parameter, nama: nilai}))
                    with self.assertRaises(ValueError):
                        muat_studi_kasus(data)
            (data / 'parameter.json').write_text(json.dumps(parameter))
            (data / 'pengamatan.csv').write_text('kolom_salah\n1\n')
            with self.assertRaises(ValueError):
                muat_studi_kasus(data)

    def test_target_dan_waktu_di_luar_model(self) -> None:
        studi = muat_studi_kasus()
        for target in [-1, 100, float("inf")]:
            with self.subTest(target=target), self.assertRaises(ValueError):
                akar_analitik(studi, target)

    def test_cli_di_luar_folder_proyek(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proses = subprocess.run([sys.executable, str(ROOT / 'main.py'), '--semua', '--data', str(ROOT / 'pengujian/fixtures/tangki'), '--tanpa-grafik', '--output', tmp],
                                    cwd=tmp, capture_output=True, text=True, timeout=30)
            self.assertEqual(proses.returncode, 0, proses.stderr)
            self.assertIn('53.333333333', proses.stdout)
            salah = subprocess.run([sys.executable, str(ROOT / 'main.py'), '--semua', '--data', tmp],
                                   capture_output=True, text=True, timeout=30)
            self.assertEqual(salah.returncode, 1)
            self.assertIn('Kesalahan:', salah.stderr)

    def test_menu_pulih_dari_masukan_salah(self) -> None:
        proses = subprocess.run([sys.executable, str(ROOT / 'main.py'), '--data', str(ROOT / 'pengujian/fixtures/tangki'), '--tanpa-grafik'],
                                input='7\n\n\n5\n9\n0\n', capture_output=True, text=True, timeout=30)
        self.assertEqual(proses.returncode, 0, proses.stderr)
        self.assertIn('harus bilangan bulat genap', proses.stdout)
        self.assertIn('Waktu (menit)', proses.stdout)

    def test_semua_menu_metode_dan_matriks_manual(self) -> None:
        masukan = '\n'.join(['1', '', '', '', '', '', '2', '', '', '', '',
                             '3', '', '4', '', '5', '', '', '6', '', '', '',
                             '7', '', '', '', '3', 'n', '2', '0 1', '1 1', '2 3', '0']) + '\n'
        with tempfile.TemporaryDirectory() as tmp:
            proses = subprocess.run([sys.executable, str(ROOT / 'main.py'), '--data', str(ROOT / 'pengujian/fixtures/tangki'), '--tanpa-tampilan', '--output', tmp], input=masukan,
                                    capture_output=True, text=True, timeout=30)
            for nama in ['bisection_akar.png', 'newton-raphson_akar.png', 'solusi_gauss.png',
                         'interpolasi.png', 'regresi.png', 'trapezoidal.png', 'simpson.png', 'index.html']:
                self.assertTrue((Path(tmp) / 'grafik' / nama).exists(), nama)
        self.assertEqual(proses.returncode, 0, proses.stderr)
        self.assertNotIn('Kesalahan:', proses.stdout)
        for isi in ['3.123105', '15.125000000', '15.230000000', '53.440000000', '53.333333333', '[1. 2.]']:
            self.assertIn(isi, proses.stdout)

    def test_tujuh_grafik_png_dan_figur_ditutup(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            jalankan_semua(muat_studi_kasus(), Path(tmp), buat_grafik=True)
            grafik = list((Path(tmp) / 'grafik').glob('*.png'))
            self.assertEqual(len(grafik), 7)
            for p in grafik:
                with self.subTest(grafik=p.name):
                    citra = plt.imread(p)
                    self.assertEqual(citra.shape[:2], (1500, 2400))
                    self.assertGreater(float(np.std(citra)), 0.05)
            self.assertEqual(plt.get_fignums(), [])


class TampilanTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory(prefix='grafik uji ')
        self.addCleanup(self.tmp.cleanup)
        self.folder = Path(self.tmp.name)
        self.gambar = self.folder / 'grafik uji.png'
        plot_akar_fungsi(lambda x: x*x-1, 1, (0,2), 'Grafik fixture uji', self.gambar)

    def test_galeri_offline_portabel_dan_judul_aman(self) -> None:
        with patch('kurva_visual.webbrowser.open') as browser, redirect_stdout(io.StringIO()):
            halaman = tampilkan_grafik([self.gambar], '<script>alert(1)</script>', buka=False)
        browser.assert_not_called()
        teks = halaman.read_text(encoding='utf-8')
        self.assertIn('src="grafik%20uji.png"', teks)
        self.assertIn('&lt;script&gt;', teks)
        self.assertNotIn('<script>', teks)
        self.assertNotIn(str(self.folder), teks)

    def test_browser_dibuka_dengan_uri_file(self) -> None:
        with patch('kurva_visual.webbrowser.open', return_value=True) as browser, redirect_stdout(io.StringIO()):
            halaman = tampilkan_grafik([self.gambar])
        browser.assert_called_once_with(halaman.as_uri(), new=2)

    def test_browser_gagal_menawarkan_berkas_manual(self) -> None:
        for respon in [False, OSError('browser tidak tersedia')]:
            kwargs = {'side_effect': respon} if isinstance(respon, Exception) else {'return_value': respon}
            keluaran = io.StringIO()
            with self.subTest(respon=respon), patch('kurva_visual.webbrowser.open', **kwargs), redirect_stdout(keluaran):
                halaman = tampilkan_grafik([self.gambar])
            self.assertTrue(halaman.is_file())
            self.assertIn('Browser belum terbuka', keluaran.getvalue())

    def test_tidak_ada_gambar_bukan_galeri_kosong(self) -> None:
        with patch('kurva_visual.webbrowser.open') as browser:
            with self.assertRaises(ValueError):
                tampilkan_grafik([])
            with self.assertRaises(FileNotFoundError):
                tampilkan_grafik([self.folder / 'hilang.png'])
        browser.assert_not_called()

    def test_cli_semua_membuka_galeri_tujuh_gambar(self) -> None:
        with patch('kurva_visual.webbrowser.open', return_value=True) as browser, redirect_stdout(io.StringIO()):
            status = main(['--data', str(ROOT / 'pengujian/fixtures/tangki'), '--semua', '--output', str(self.folder)])
        self.assertEqual(status, 0)
        browser.assert_called_once()
        halaman = self.folder / 'grafik/index.html'
        self.assertEqual(halaman.read_text().count('<img '), 10)
        browser.assert_called_with(halaman.as_uri(), new=2)

    def test_menu_volume_interval_nol_tetap_menampilkan_grafik(self) -> None:
        with patch('builtins.input', side_effect=['7', '1', '1', '', '0']), \
             patch('kurva_visual.webbrowser.open', return_value=True) as browser, redirect_stdout(io.StringIO()):
            menu(muat_studi_kasus(), self.folder, True)
        self.assertTrue((self.folder / 'grafik/simpson.png').exists())
        browser.assert_called_once()

    def test_cli_tanpa_grafik_tidak_membuka_browser(self) -> None:
        with patch('kurva_visual.webbrowser.open') as browser, redirect_stdout(io.StringIO()):
            status = main(['--data', str(ROOT / 'pengujian/fixtures/tangki'), '--semua', '--tanpa-grafik', '--output', str(self.folder)])
        self.assertEqual(status, 0)
        browser.assert_not_called()
        self.assertFalse((self.folder / 'grafik').exists())


if __name__ == '__main__':
    unittest.main(verbosity=2)
