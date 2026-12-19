"""Validasi eksperimen Bab IV dan integrasinya dengan laporan Bab III."""
from __future__ import annotations

from contextlib import redirect_stdout
import copy
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from main import akar_analitik, jalankan_semua, lengkapi_bab3, lengkapi_bab4, main, muat_studi_kasus


class Bab4Test(unittest.TestCase):
    def setUp(self) -> None:
        self.studi = muat_studi_kasus()
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.hasil = jalankan_semua(self.studi, self.root, False)

    def test_toleransi_galat_dan_evaluasi_dihitung_ulang(self) -> None:
        bab4 = lengkapi_bab4(self.studi, self.hasil, self.root, False)
        self.assertEqual(len(bab4['toleransi']), 10)
        akar = akar_analitik(self.studi, 20)
        for r in bab4['toleransi']:
            self.assertAlmostEqual(r['galat_mutlak'], abs(r['akar'] - akar))
            self.assertTrue(r['konvergen'])
            self.assertGreater(r['evaluasi_f'], 0)
            self.assertEqual(r['evaluasi_df'], 0 if r['metode'] == 'Bisection' else r['iterasi'])
        bis = sorted([r for r in bab4['toleransi'] if r['metode'] == 'Bisection'], key=lambda r: r['toleransi'])
        self.assertGreater(bis[0]['iterasi'], bis[-1]['iterasi'])
        self.assertLess(bis[0]['galat_mutlak'], bis[-1]['galat_mutlak'])

    def test_batas_iterasi_bukan_jumlah_yang_dipaksakan(self) -> None:
        bab4 = lengkapi_bab4(self.studi, self.hasil, self.root, False)
        for r in bab4['batas_iterasi']:
            self.assertLessEqual(r['iterasi'], r['batas_iterasi'])
        awal = [r for r in bab4['batas_iterasi'] if r['batas_iterasi'] == 1]
        self.assertTrue(all(not r['konvergen'] for r in awal))
        akhir = {r['metode']: r for r in bab4['batas_iterasi'] if r['batas_iterasi'] == 100}
        self.assertEqual(akhir['Bisection']['iterasi'], 20)
        self.assertEqual(akhir['Newton-Raphson']['iterasi'], 3)
        self.assertTrue(all(r['konvergen'] for r in akhir.values()))

    def test_orde_pias_dan_kondisi_galat_pembulatan(self) -> None:
        bab4 = lengkapi_bab4(self.studi, self.hasil, self.root, False)
        orde = [r['orde_trapezoidal'] for r in bab4['variasi_pias'][1:]]
        np.testing.assert_allclose(orde, 2, atol=1e-8)
        self.assertTrue(all(r['galat_simpson'] < 1e-10 for r in bab4['variasi_pias']))
        linear = copy.deepcopy(self.studi)
        linear.koefisien = np.array([0., 2., 4.])
        linear.model = np.poly1d(linear.koefisien)
        linear.b = linear.A @ linear.koefisien
        linear.parameter.update({'target_debit_liter_per_menit': 10, 'interval_bisection_menit': [2, 4]})
        hasil = jalankan_semua(linear, self.root, False)
        laporan = lengkapi_bab4(linear, hasil, self.root, False)
        self.assertTrue(all(r['orde_trapezoidal'] is None for r in laporan['variasi_pias']))
        self.assertIn('Orde tidak diestimasi', laporan['narasi'][3])

    def test_parameter_aktif_dan_kesalahan_tetap_tercatat(self) -> None:
        studi = copy.deepcopy(self.studi)
        studi.parameter.update({'target_debit_liter_per_menit': 10, 'interval_bisection_menit': [1, 2],
                                'tebakan_awal_newton_menit': 1.5, 'toleransi': 1e-7,
                                'variasi_pias': [20, 4, 4, 10]})
        hasil = jalankan_semua(studi, self.root, False)
        bab4 = lengkapi_bab4(studi, hasil, self.root, False)
        self.assertEqual(bab4['target_debit'], 10)
        self.assertEqual([r['n'] for r in bab4['variasi_pias']], [4, 10, 20])
        self.assertTrue(any(r['toleransi'] == 1e-7 for r in bab4['toleransi']))
        with patch('main.newton_raphson', side_effect=ZeroDivisionError('turunan nol')):
            gagal = lengkapi_bab4(studi, hasil, self.root, False)
        baris = [r for r in gagal['toleransi'] if r['metode'] == 'Newton-Raphson']
        self.assertTrue(all(r['status'] == 'Kesalahan' and r['akar'] is None and r['galat_mutlak'] is None for r in baris))
        self.assertTrue(all('ZeroDivisionError' in r['alasan'] for r in baris))
        data = json.loads((self.root / 'hasil/bab4/analisis.json').read_text())
        self.assertIsNone(next(r for r in data['toleransi'] if r['metode'] == 'Newton-Raphson')['akar'])

    def test_laporan_dan_ekspor_bab4_terintegrasi(self) -> None:
        hasil = jalankan_semua(self.studi, self.root, True)
        with redirect_stdout(io.StringIO()), patch('kurva_visual.webbrowser.open') as browser:
            laporan = lengkapi_bab3(self.studi, hasil, self.root, True, False)
        browser.assert_not_called()
        teks = laporan['halaman'].read_text(encoding='utf-8')
        for identitas in ['bab-31', 'bab-32', 'bab-33', 'bab-41', 'bab-42']:
            self.assertIn(f'id="{identitas}"', teks)
        self.assertEqual(teks.count('<img '), 10)
        self.assertEqual(len(list((self.root / 'grafik').glob('*.png'))), 10)
        self.assertEqual(len(list((self.root / 'hasil/bab4').glob('*.csv'))), 5)
        data = json.loads((self.root / 'hasil/bab4/analisis.json').read_text())
        self.assertEqual(data['toleransi'], laporan['bab4']['toleransi'])
        self.assertEqual(len(data['praktis']), 7)
        self.assertEqual(len(data['akurasi']), 7)
        self.assertEqual(data['grafik'], ['toleransi_akar.png', 'batas_iterasi.png', 'galat_bab4.png'])
        md = laporan['bab4']['markdown'].read_text(encoding='utf-8')
        self.assertIn('## 4.1', md)
        self.assertIn('## 4.2', md)
        self.assertEqual(md.count('![Gambar 4.'), 3)
        self.assertIn('bukan waktu CPU', md)
        self.assertNotIn('[Bandingkan', md)
        self.assertNotIn('__BAB_IV__', teks)

    def test_alias_tanpa_grafik_memuat_bab4_tanpa_tautan_rusak(self) -> None:
        with redirect_stdout(io.StringIO()), patch('kurva_visual.webbrowser.open') as browser:
            status = main(['--data', str(Path(__file__).resolve().parents[1] / 'pengujian/fixtures/tangki'), '--bab4', '--tanpa-grafik', '--output', str(self.root)])
        self.assertEqual(status, 0)
        browser.assert_not_called()
        teks = (self.root / 'hasil/bab3/index.html').read_text(encoding='utf-8')
        self.assertIn('Perbandingan Akurasi', teks)
        self.assertIn('Kelebihan dan Keterbatasan', teks)
        self.assertEqual(teks.count('<img '), 0)
        self.assertFalse((self.root / 'grafik').exists())


if __name__ == '__main__':
    unittest.main(verbosity=2)
