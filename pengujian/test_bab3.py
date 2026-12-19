"""Verifikasi angka aktif, bukti pengujian, ekspor, dan tampilan Bab III."""
from __future__ import annotations

from contextlib import redirect_stdout
import copy
import csv
from html.parser import HTMLParser
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import unquote

import numpy as np

from main import jalankan_semua, lengkapi_bab3, main, muat_studi_kasus
from pengujian.skenario_bab3 import jalankan_skenario_bab3


class Struktur(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.ids: set[str] = set()
        self.gambar: list[str] = []
        self.unduhan: list[str] = []
        self.status: list[str] = []

    def handle_starttag(self, tag: str, atribut: list) -> None:
        attrs = dict(atribut)
        if 'id' in attrs:
            self.ids.add(attrs['id'])
        if tag == 'img':
            self.gambar.append(attrs['src'])
        if tag == 'a' and 'download' in attrs:
            self.unduhan.append(attrs['href'])
        if tag == 'tr' and 'data-status' in attrs:
            self.status.append(attrs['data-status'])


class Bab3Test(unittest.TestCase):
    def test_skenario_benar_benar_dieksekusi(self) -> None:
        hasil = jalankan_skenario_bab3()
        self.assertEqual(hasil['total'], 22)
        self.assertEqual(hasil['lulus'], 22)
        self.assertEqual(hasil['gagal'], 0)
        for r in hasil['skenario']:
            self.assertTrue(r['input'] and r['diharapkan'] and r['aktual'])
        self.assertTrue(any('ZeroDivisionError' in r['aktual'] for r in hasil['skenario']))
        self.assertTrue(any('LinAlgError' in r['aktual'] for r in hasil['skenario']))

    def test_keluaran_salah_tidak_diberi_status_lulus(self) -> None:
        with patch('pengujian.skenario_bab3.bisection', return_value={'akar': -999, 'iterasi': 1, 'konvergen': False}):
            hasil = jalankan_skenario_bab3()
        self.assertGreater(hasil['gagal'], 0)
        self.assertEqual(hasil['skenario'][0]['status'], 'GAGAL')
        self.assertIn('-999', hasil['skenario'][0]['aktual'])

    def test_html_csv_json_markdown_konsisten(self) -> None:
        studi = muat_studi_kasus()
        with tempfile.TemporaryDirectory(prefix='bab iii ') as tmp, redirect_stdout(io.StringIO()):
            tujuan = Path(tmp)
            hasil = jalankan_semua(studi, tujuan, True)
            with patch('kurva_visual.webbrowser.open', return_value=True) as browser:
                laporan = lengkapi_bab3(studi, hasil, tujuan, True, True)
            browser.assert_called_once_with(laporan['halaman'].resolve().as_uri(), new=2)
            teks = laporan['halaman'].read_text(encoding='utf-8')
            struktur = Struktur()
            struktur.feed(teks)
            self.assertTrue({'bab-31', 'bab-32', 'bab-33', 'bab-41', 'bab-42'}.issubset(struktur.ids))
            self.assertEqual(len(struktur.gambar), 10)
            self.assertEqual(len(struktur.status), 22)
            self.assertTrue(all(s == 'LULUS' for s in struktur.status))
            for href in struktur.gambar + struktur.unduhan:
                self.assertTrue((laporan['halaman'].parent / unquote(href)).is_file(), href)
            self.assertNotIn('__RIWAYAT', teks)
            self.assertNotRegex(teks, r'\bBab\s+(?:III|IV|3|4)\b')
            self.assertNotIn('3.1 Input dan hasil', teks)
            self.assertIn('3.12310504913', teks)
            self.assertIn('53.3333333333', teks)
            self.assertIn('window.print()', teks)
            self.assertIn('beforeprint', teks)
            bukti = json.loads((tujuan / 'hasil/pengujian/bab3_skenario.json').read_text())
            self.assertEqual(bukti['skenario'], laporan['pengujian']['skenario'])
            with (tujuan / 'hasil/bab3/hasil_metode.csv').open(encoding='utf-8', newline='') as f:
                self.assertEqual(list(csv.DictReader(f)), laporan['hasil'])
            md = laporan['markdown'].read_text(encoding='utf-8')
            self.assertIn('## 3.1', md)
            self.assertIn('## 3.2', md)
            self.assertIn('## 3.3', md)
            self.assertEqual(md.count('![Gambar '), 7)
            self.assertNotIn('[Masukkan', md)

    def test_parameter_diubah_narasi_mengikuti_hasil_aktif(self) -> None:
        studi = copy.deepcopy(muat_studi_kasus())
        studi.parameter.update({'target_debit_liter_per_menit': 10, 'interval_bisection_menit': [1, 2],
                                'tebakan_awal_newton_menit': 1.5, 'waktu_evaluasi_menit': 1.5,
                                'jumlah_pias': 8, 'variasi_pias': [2, 8, 16]})
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            hasil = jalankan_semua(studi, Path(tmp), False)
            laporan = lengkapi_bab3(studi, hasil, Path(tmp), False, False)
        self.assertIn('10', laporan['hasil'][0]['input'])
        self.assertIn('1.5', laporan['hasil'][3]['input'])
        self.assertEqual(laporan['hasil'][5]['iterasi_pias'], '8 pias')
        self.assertIn('1.5', laporan['grafik'][3]['narasi'])
        self.assertIn('10 liter/menit', laporan['grafik'][0]['narasi'])
        self.assertIn('fixture tetap', laporan['pengujian']['catatan'])
        self.assertAlmostEqual(float(laporan['hasil'][4]['hasil']), hasil['ringkasan'][4]['hasil'])

    def test_mode_tanpa_grafik_tidak_membuat_rujukan_gambar_rusak(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, patch('kurva_visual.webbrowser.open') as browser, redirect_stdout(io.StringIO()):
            status = main(['--data', str(Path(__file__).resolve().parents[1] / 'pengujian/fixtures/tangki'), '--bab3', '--tanpa-grafik', '--output', tmp])
            self.assertEqual(status, 0)
            struktur = Struktur()
            struktur.feed((Path(tmp) / 'hasil/bab3/index.html').read_text(encoding='utf-8'))
            self.assertEqual(struktur.gambar, [])
            self.assertEqual(len(struktur.status), 22)
            self.assertFalse((Path(tmp) / 'grafik').exists())
        browser.assert_not_called()

    def test_html_mengamankan_teks_masukan(self) -> None:
        studi = copy.deepcopy(muat_studi_kasus())
        studi.parameter['asumsi'] = ['<img src=x onerror=alert(1)>']
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            hasil = jalankan_semua(studi, Path(tmp), False)
            laporan = lengkapi_bab3(studi, hasil, Path(tmp), False, False)
            teks = laporan['halaman'].read_text(encoding='utf-8')
        self.assertIn('&lt;img src=x onerror=alert(1)&gt;', teks)
        self.assertNotIn('<img src=x', teks)

    def test_kegagalan_uji_terlihat_di_laporan_dan_exit_code(self) -> None:
        bukti = jalankan_skenario_bab3()
        bukti['skenario'][0].update({'status': 'GAGAL', 'aktual': 'Nilai -999 tidak sesuai harapan'})
        bukti.update({'lulus': 21, 'gagal': 1})
        with tempfile.TemporaryDirectory() as tmp, \
             patch('pengujian.skenario_bab3.jalankan_skenario_bab3', return_value=bukti), redirect_stdout(io.StringIO()):
            status = main(['--data', str(Path(__file__).resolve().parents[1] / 'pengujian/fixtures/tangki'), '--bab3', '--tanpa-grafik', '--output', tmp])
            teks = (Path(tmp) / 'hasil/bab3/index.html').read_text(encoding='utf-8')
        self.assertEqual(status, 1)
        self.assertIn('21 dari 22 skenario lulus; 1 gagal', teks)
        self.assertIn('data-status="GAGAL"', teks)
        self.assertIn('Nilai -999 tidak sesuai harapan', teks)


if __name__ == '__main__':
    unittest.main(verbosity=2)
