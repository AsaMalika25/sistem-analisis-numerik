"""Uji studi non-tangki, pemulihan input, dan eksekusi terminal sebenarnya."""
from __future__ import annotations

from contextlib import redirect_stdout
import csv
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from main import jalankan_studi_umum, menu_studi_umum
from studi_kasus import buat_studi_umum, hitung_studi_umum


def suhu() -> dict:
    return {"nama":"Perubahan suhu", "label_x":"Waktu", "satuan_x":"detik",
            "label_y":"Suhu", "satuan_y":"°C", "satuan_integral":"°C × detik",
            "x":[-2,-1,0,1,2], "y":[-4,-2,0,2,4], "target":2, "evaluasi":0.5}


class StudiUmumTest(unittest.TestCase):
    def test_suhu_negatif_tujuh_metode_dan_satuan(self) -> None:
        s = buat_studi_umum(suhu())
        report,_ = hitung_studi_umum(s)
        rows = report["hasil"]
        self.assertEqual(len(rows),7)
        self.assertTrue(all(r["hasil"] is not None for r in rows))
        for r in rows[:2]:
            self.assertAlmostEqual(r["hasil"],1,places=5)
            self.assertEqual(r["satuan"],"detik")
        for r in rows[3:5]:
            self.assertAlmostEqual(r["hasil"],1)
            self.assertEqual(r["satuan"],"°C")
        for r in rows[5:]:
            self.assertAlmostEqual(r["hasil"],0)
            self.assertIsNone(r["galat_relatif"])
            self.assertEqual(r["satuan"],"°C × detik")
        json.dumps(report,allow_nan=False)

    def test_pertumbuhan_dan_model_derajat_tiga(self) -> None:
        for data,integral in [({"x":[0,1,2,3,4],"y":[100,130,160,190,220],"target":190},640),
                              ({"x":[-2,-1,0,1,2],"y":[-7,0,1,2,9],"derajat_model":3,"target":2},4)]:
            with self.subTest(data=data):
                s = buat_studi_umum(data)
                rows = hitung_studi_umum(s)[0]["hasil"]
                self.assertAlmostEqual(rows[-1]["hasil"],integral)
                self.assertAlmostEqual(s.integral(min(s.x),max(s.x)),integral)

    def test_dua_akar_dan_turunan_nol_tidak_menghentikan_integrasi(self) -> None:
        s = buat_studi_umum({"x":[-2,-1,0,1,2],"y":[4,1,0,1,4],"target":1})
        rows = hitung_studi_umum(s)[0]["hasil"]
        self.assertTrue(all(r["status"] == "Tidak tersedia" for r in rows[:2]))
        self.assertTrue(all(r["hasil"] is not None for r in rows[2:]))
        self.assertAlmostEqual(rows[-1]["hasil"],16/3)

    def test_input_batas_dan_json_rusak(self) -> None:
        kasus = [None, {"x":[0,0,1],"y":[1,2,3]}, {**suhu(),"pias":3},
                 {**suhu(),"x":[0,1,2]}, {**suhu(),"target":float("nan")},
                 {**suhu(),"derajat_model":True}, {**suhu(),"kalibrasi":[0,0,1]},
                 {**suhu(),"maksimum_iterasi":1001}, {**suhu(),"evaluasi":99},
                 {**suhu(),"x":[-2,-1,0,1,float("inf")]}, {**suhu(),"versi":2}]
        for data in kasus:
            with self.subTest(data=data), self.assertRaises(ValueError):
                buat_studi_umum(data)

    def test_normalisasi_x_besar_dan_urutan_input(self) -> None:
        s = buat_studi_umum({"x":[999998,999996,1000000,999997,999999],
                             "y":[4,0,8,2,6],"target":6,"evaluasi":999999})
        report,_ = hitung_studi_umum(s)
        self.assertAlmostEqual(report["hasil"][0]["hasil"],999999)
        self.assertAlmostEqual(report["hasil"][-1]["hasil"],16)

    def test_konstan_target_tidak_tercapai(self) -> None:
        s = buat_studi_umum({"x":[0,1,2],"y":[5,5,5],"target":7})
        report,_ = hitung_studi_umum(s)
        self.assertTrue(all(r["hasil"] is None for r in report["hasil"][:2]))
        self.assertAlmostEqual(report["hasil"][-1]["hasil"],10)

    def test_ekspor_terpisah_dan_csv_sesuai_input(self) -> None:
        s = buat_studi_umum(suhu())
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            a = jalankan_studi_umum(s,Path(tmp),buat_grafik=False)
            b = jalankan_studi_umum(s,Path(tmp),"7",buat_grafik=False)
            self.assertNotEqual(a,b)
            with (a/"hasil_metode.csv").open(newline="",encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows),7)
            self.assertEqual(rows[-1]["satuan"],"°C × detik")
            self.assertAlmostEqual(float(rows[-1]["hasil"]),0)
            self.assertEqual(buat_studi_umum(json.loads((a/"studi.json").read_text())).nama,s.nama)
            self.assertFalse((a/"grafik").exists())

    def test_batal_dan_gagal_muat_mempertahankan_studi(self) -> None:
        capture = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp, patch("builtins.input",side_effect=["10","batal","11",str(Path(tmp)/"hilang.json"),"9","0"]), redirect_stdout(capture):
            menu_studi_umum(buat_studi_umum(suhu()),Path(tmp),False,False)
        self.assertIn("studi aktif tetap dipakai",capture.getvalue())
        self.assertIn("Suhu (°C)",capture.getvalue())

    def test_cli_wizard_dari_folder_lain_dengan_input_salah(self) -> None:
        # Satu duplikat x dan satu pias ganjil harus diminta ulang, bukan crash.
        masukan = ["Pendinginan","Waktu","detik","Suhu","°C","°C × detik","3",
                   "-1 -2","-1 0","0 0","1 2","","","1","0.5","","","","","","3","10",""]
        with tempfile.TemporaryDirectory(prefix="studi uji ") as tmp:
            p = subprocess.run([sys.executable,str(ROOT/"main.py"),"--studi-baru","--semua","--tanpa-grafik","--data","tidak-ada","--output",tmp],
                               input="\n".join(masukan)+"\n",text=True,capture_output=True,cwd=tmp,timeout=30)
            self.assertEqual(p.returncode,0,p.stderr)
            self.assertIn("Nilai x sudah dipakai",p.stdout)
            self.assertIn("Jumlah pias harus genap",p.stdout)
            files = list(Path(tmp).glob("hasil/studi_kasus/*/hasil.json"))
            self.assertEqual(len(files),1,p.stdout)
            report = json.loads(files[0].read_text())
            self.assertEqual(report["studi"]["nama"],"Pendinginan")
            self.assertEqual(len(report["hasil"]),7)

    def test_cli_impor_json_dan_menu_utama(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cfg = Path(tmp)/"studi.json"
            cfg.write_text(json.dumps(suhu()))
            command = [sys.executable,str(ROOT/"main.py"),"--tanpa-grafik","--output",tmp]
            p = subprocess.run(command+["--studi",str(cfg),"--semua"],text=True,capture_output=True,timeout=30)
            self.assertEqual(p.returncode,0,p.stderr)
            self.assertIn("HASIL: Perubahan suhu",p.stdout)
            p = subprocess.run(command+["--studi",str(cfg)],input=f"11\n{cfg}\n9\n0\n",text=True,capture_output=True,timeout=30)
            self.assertEqual(p.returncode,0,p.stderr)
            self.assertIn("Suhu (°C)",p.stdout)

    def test_grafik_suhu_negatif_dan_label_tanpa_air(self) -> None:
        import kurva_visual
        axes = []
        simpan = kurva_visual._simpan
        def rekam(fig,ax,path):
            axes.append((ax.get_xlabel(),ax.get_ylabel(),ax.get_ylim()))
            simpan(fig,ax,path)
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()), patch("kurva_visual._simpan",side_effect=rekam):
            folder = jalankan_studi_umum(buat_studi_umum(suhu()),Path(tmp),"8",buka_grafik=False)
            self.assertEqual(len(list((folder/"grafik").glob("*.png"))),9)
            html = (folder/"grafik/index.html").read_text()
            self.assertIn("Perubahan suhu",html)
            self.assertNotIn("tangki air",html)
        self.assertEqual(axes[-1][:2],("Waktu (detik)","Suhu (°C)"))
        self.assertLess(axes[-1][2][0],0)
        self.assertEqual(plt.get_fignums(),[])


if __name__ == "__main__":
    unittest.main()
