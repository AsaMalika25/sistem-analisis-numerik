"""Uji pencatatan proses nyata, validitas bukti versi sumber dan integrasi laporan."""
from __future__ import annotations

from contextlib import redirect_stdout
import io
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from main import jalankan_semua, lengkapi_bab3, muat_studi_kasus
from pengujian.uji_linux import eksekusi_kasus, jalankan_linux, muat_bukti_linux, sidik_sumber


class LinuxTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory(prefix='bukti linux ')
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for nama in ['main.py', 'akar_spl.py', 'kurva_visual.py', 'integrasi_galat.py', 'requirements.txt',
                     'pengujian/fixtures/tangki/pengamatan.csv', 'pengujian/fixtures/tangki/parameter.json', 'pengujian/uji_linux.py']:
            p = self.root / nama
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text('# fixture pengujian loader\n', encoding='utf-8')
        self.bukti_dir = self.root / 'hasil/pengujian'
        self.bukti_dir.mkdir(parents=True)

    def bukti_fixture(self) -> dict:
        return {'versi_format': 1, 'sistem': 'Linux', 'distribusi': 'Fixture untuk unit test',
                'kernel': 'fixture', 'python': '3.12', 'numpy': '2', 'matplotlib': '3',
                'waktu_wib': '2026-12-17T19:00:00+07:00', 'headless': True,
                'sidik_sumber': sidik_sumber(self.root),
                'kasus': [{'skenario': f'LINUX-{i+1:02}', 'perintah': 'python3 main.py --bab4 --tanpa-tampilan',
                           'exit_diharapkan': 0, 'exit_aktual': 0, 'status': 'LULUS', 'aktual': 'Fixture unit test'} for i in range(5)]}

    def test_bukti_valid_dan_perubahan_sumber(self) -> None:
        (self.bukti_dir / 'linux.json').write_text(json.dumps(self.bukti_fixture()))
        valid = muat_bukti_linux(self.root)
        self.assertEqual(valid['status'], 'LULUS')
        self.assertTrue(valid['sesuai_sumber'])
        p = self.root / 'main.py'
        p.write_bytes(p.read_bytes().replace(b'\r\n', b'\n').replace(b'\n', b'\r\n'))
        self.assertEqual(muat_bukti_linux(self.root)['status'], 'LULUS')
        (self.root / 'main.py').write_text('# kode berubah\n')
        lama = muat_bukti_linux(self.root)
        self.assertEqual(lama['status'], 'PERLU DIUJI ULANG')
        self.assertFalse(lama['sesuai_sumber'])
        self.assertIn('riwayat', lama['narasi'])

    def test_bukti_hilang_rusak_dan_gagal(self) -> None:
        self.assertEqual(muat_bukti_linux(self.root)['status'], 'BELUM DIUJI')
        for teks in ['{rusak', '[]', '{}']:
            with self.subTest(teks=teks):
                (self.bukti_dir / 'linux.json').write_text(teks)
                self.assertEqual(muat_bukti_linux(self.root)['status'], 'BUKTI TIDAK TERBACA')
        bukti = self.bukti_fixture()
        bukti['kasus'][0].update({'status': 'GAGAL', 'exit_aktual': 1, 'aktual': 'Exit tidak sesuai harapan'})
        (self.bukti_dir / 'linux.json').write_text(json.dumps(bukti))
        self.assertEqual(muat_bukti_linux(self.root)['status'], 'GAGAL')
        self.assertEqual(muat_bukti_linux(self.root)['gagal'], 1)

    def test_exit_bukan_nol_yang_memang_diharapkan(self) -> None:
        perintah = [sys.executable, '-c', "import sys; print('keluaran aktual'); sys.exit(1)"]
        benar, log = eksekusi_kasus('Data ditolak', perintah, self.root, dict(os.environ), exit_diharapkan=1)
        self.assertEqual(benar['status'], 'LULUS')
        self.assertEqual(benar['exit_aktual'], 1)
        self.assertIn('keluaran aktual', log)
        salah, _ = eksekusi_kasus('Kesalahan tak diharapkan', perintah, self.root, dict(os.environ), exit_diharapkan=0)
        self.assertEqual(salah['status'], 'GAGAL')

    def test_timeout_dicatat_dan_tidak_dianggap_lulus(self) -> None:
        kasus, log = eksekusi_kasus('Proses macet', [sys.executable, '-c', 'while True: pass'],
                                    self.root, dict(os.environ), timeout=.1)
        self.assertEqual(kasus['status'], 'GAGAL')
        self.assertIsNone(kasus['exit_aktual'])
        self.assertIn('TimeoutExpired', log)

    def test_non_linux_tidak_menimpa_bukti(self) -> None:
        p = self.bukti_dir / 'linux.json'
        p.write_text(json.dumps(self.bukti_fixture()))
        semula = p.read_bytes()
        with patch('pengujian.uji_linux.platform.system', return_value='Windows'), \
             patch('pengujian.uji_linux.subprocess.run') as proses, redirect_stdout(io.StringIO()):
            status = jalankan_linux(self.root)
        self.assertEqual(status, 2)
        self.assertEqual(p.read_bytes(), semula)
        proses.assert_not_called()

    def test_bukti_linux_tampil_terpisah_dari_uji_numerik(self) -> None:
        (self.bukti_dir / 'linux.json').write_text(json.dumps(self.bukti_fixture()))
        bukti = muat_bukti_linux(self.root)
        bukti['unduhan'] = []
        studi = muat_studi_kasus()
        hasil = jalankan_semua(studi, self.root, False)
        with patch('main.bukti_linux_laporan', return_value=bukti), redirect_stdout(io.StringIO()):
            laporan = lengkapi_bab3(studi, hasil, self.root, False, False)
        html = laporan['halaman'].read_text(encoding='utf-8')
        self.assertIn('id="uji-linux"', html)
        self.assertIn('Status bukti: LULUS', html)
        self.assertIn('LINUX-05', html)
        self.assertIn('Fixture untuk unit test', html)
        class StatusTabel(HTMLParser):
            def __init__(self):
                super().__init__()
                self.jumlah = 0
            def handle_starttag(self, tag, attrs):
                if tag == 'tr' and dict(attrs).get('data-status') == 'LULUS':
                    self.jumlah += 1
        parser = StatusTabel()
        parser.feed(html)
        self.assertEqual(parser.jumlah, 22)
        md = laporan['markdown'].read_text(encoding='utf-8')
        self.assertIn('### Pengujian menjalankan program di Linux', md)
        self.assertIn('LINUX-05', md)


if __name__ == '__main__':
    unittest.main(verbosity=2)
