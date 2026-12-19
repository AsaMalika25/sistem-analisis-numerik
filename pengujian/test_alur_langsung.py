"""Alur standar harus meminta studi, lalu metode, tanpa memuat kasus bawaan."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import main
from kurva_visual import tampilkan_jendela_grafik
from studi_kasus import buat_studi_umum


def input_studi() -> list[str]:
    return ['Studi saya','Waktu','detik','Jarak','meter','meter × detik','3',
            '0 1','1 3','2 5','','','3','0.5','','','0','','','','']


class AlurLangsungTest(unittest.TestCase):
    def test_main_tanpa_opsi_langsung_input_dan_menu_metode(self) -> None:
        stream = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp, \
             patch('builtins.input',side_effect=input_studi()+['9','8','0']), \
             patch('main.muat_studi_kasus',side_effect=AssertionError('Tidak boleh memuat contoh')), \
             redirect_stdout(stream):
            status = main.main(['--output',tmp,'--tanpa-grafik'])
            files = list(Path(tmp).glob('hasil/studi_kasus/*/hasil.json'))
            self.assertEqual(len(files),1)
            report = json.loads(files[0].read_text())
            self.assertEqual(report['studi']['nama'],'Studi saya')
            self.assertAlmostEqual(report['hasil'][-1]['hasil'],6)
        self.assertEqual(status,0)
        self.assertTrue(stream.getvalue().lstrip().startswith('STUDI KASUS BARU'))
        self.assertIn('STUDI AKTIF: Studi saya',stream.getvalue())
        self.assertNotIn('SISTEM ANALISIS TANGKI AIR',stream.getvalue())

    def test_subprocess_default_semua_memakai_input_sendiri(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = subprocess.run([sys.executable,str(main.ROOT/'main.py'),'--semua','--tanpa-grafik','--output',tmp],
                               input='\n'.join(input_studi())+'\n',cwd=tmp,capture_output=True,text=True,timeout=20)
            self.assertEqual(p.returncode,0,p.stderr)
            self.assertIn('HASIL: Studi saya',p.stdout)
            self.assertNotIn('53.333333333',p.stdout)

    def test_identitas_wajib_dan_batal_tidak_membuat_studi(self) -> None:
        with patch('builtins.input',side_effect=['','Nama sendiri']), redirect_stdout(io.StringIO()):
            self.assertEqual(main._teks_studi('Nama studi kasus'),'Nama sendiri')
        with tempfile.TemporaryDirectory() as tmp, patch('builtins.input',return_value='batal'), redirect_stdout(io.StringIO()):
            self.assertEqual(main.main(['--output',tmp]),0)
            self.assertFalse((Path(tmp)/'hasil/studi_kasus/aktif.json').exists())

    def test_grafik_membuka_matplotlib_tanpa_browser(self) -> None:
        s = buat_studi_umum({'nama':'Kasus GUI','x':[0,1,2],'y':[1,3,5],'target':3})
        with tempfile.TemporaryDirectory() as tmp, patch('main.tampilkan_jendela_grafik',return_value=True) as gui, \
             patch('kurva_visual.webbrowser.open') as browser, redirect_stdout(io.StringIO()):
            folder = main.jalankan_studi_umum(s,Path(tmp),'7')
            self.assertEqual(len(list((folder/'grafik').glob('*.png'))),1)
            gui.assert_called_once()
            self.assertEqual(gui.call_args.args[1],'Kasus GUI')
            browser.assert_not_called()

    def test_headless_tetap_menyimpan_dan_tidak_mencoba_gui(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, patch('kurva_visual.sys.platform','linux'), \
             patch.dict('os.environ',{},clear=True), patch('kurva_visual._buka_jendela_grafik') as gui, redirect_stdout(io.StringIO()):
            png = Path(tmp)/'gambar.png'
            png.write_bytes(b'fixture: GUI tidak dipanggil pada mode tanpa layar')
            self.assertFalse(tampilkan_jendela_grafik([png],'Kasus'))
            self.assertTrue(png.is_file())
            gui.assert_not_called()

    def test_kegagalan_dependensi_gui_ditangani(self) -> None:
        stream = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp, patch('kurva_visual.sys.platform','win32'), \
             patch('kurva_visual._buka_jendela_grafik',side_effect=ImportError('Tk tidak ada')), redirect_stdout(stream):
            png = Path(tmp)/'gambar.png'
            png.write_bytes(b'fixture')
            self.assertFalse(tampilkan_jendela_grafik([png],'Kasus'))
        self.assertIn('PNG tetap tersimpan',stream.getvalue())


if __name__ == '__main__':
    unittest.main()
