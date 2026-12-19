"""Studi umum dari terminal sampai endpoint web dan CSV, tanpa mengubah contoh."""
from __future__ import annotations

import copy
import csv
import http.client
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest

from antarmuka import ROOT, Server
from studi_kasus import buat_studi_umum, simpan_studi_aktif
from web.analisis import InputError, analisis, baca_csv
from web.studi import ke_payload


def contoh(nama: str = "suhu") -> dict:
    return json.loads((ROOT/f"pengujian/fixtures/studi_{nama}.json").read_text())


class StudiWebDataTest(unittest.TestCase):
    def test_suhu_dan_pertumbuhan_mengganti_semua_besaran(self) -> None:
        for nama,total,unit,hasil in [("suhu",0,"°C × detik",1),("pertumbuhan",28,"cm × hari",6)]:
            with self.subTest(nama=nama):
                r = analisis(ke_payload(buat_studi_umum(contoh(nama))))
                self.assertEqual(r["mode"],"umum")
                self.assertEqual(len(r["hasil"]),7)
                self.assertEqual(len(r["grafik"]),10)
                self.assertAlmostEqual(r["volume"],total)
                self.assertAlmostEqual(r["hasil"][3]["hasil"],hasil)
                self.assertEqual(r["hasil"][6]["satuan"],unit)
                self.assertTrue(all("liter" not in g["ylabel"] and "L/menit" not in g["ylabel"] for g in r["grafik"]))
                json.dumps(r,allow_nan=False)

    def test_derajat_model_dan_akar_gagal_tetap_menghasilkan_tabel(self) -> None:
        data = contoh()
        data.update(x=[-2,-1,0,1,2],y=[4,1,0,1,4],target=1)
        r = analisis(ke_payload(buat_studi_umum(data)))
        self.assertTrue(all(row["hasil"] is None for row in r["hasil"][:2]))
        self.assertAlmostEqual(r["volume"],16/3)
        data.update(y=[-7,0,1,2,9],derajat_model=3,kalibrasi=[0,1,3,4],target=2)
        r = analisis(ke_payload(buat_studi_umum(data)))
        self.assertEqual(len(r["koefisien"]),4)
        self.assertAlmostEqual(r["volume"],4)

    def test_input_web_tidak_valid_dan_csv_xy(self) -> None:
        p = ke_payload(buat_studi_umum(contoh()))
        for k,v in [("pias","3"),("derajat_model",True),("kalibrasi",[0,0,2])]:
            bad = copy.deepcopy(p)
            bad["parameter"][k] = v
            with self.subTest(k=k),self.assertRaises(InputError):
                analisis(bad)
        self.assertEqual(baca_csv("x,y\n-1,-2\n0,0\n1,2\n")[0],{"waktu":-1,"debit":-2})
        with self.assertRaises(InputError):
            analisis({"mode":[]})

    @unittest.skipUnless(shutil.which("node"),"Node diperlukan hanya untuk pengujian CSV.")
    def test_csv_studi_umum_mengikuti_data_dan_satuan(self) -> None:
        r = analisis(ke_payload(buat_studi_umum(contoh("pertumbuhan"))))
        script = "const e=require('./web/ekspor.js');let s='';process.stdin.on('data',d=>s+=d);process.stdin.on('end',()=>process.stdout.write(e.csv(e.rows(JSON.parse(s),'semua'))));"
        p = subprocess.run(["node","-e",script],input=json.dumps(r),text=True,capture_output=True,cwd=ROOT,timeout=10)
        self.assertEqual(p.returncode,0,p.stderr)
        rows = list(csv.DictReader(io.StringIO(p.stdout.lstrip("\ufeff"))))
        row = next(x for x in rows if x.get("metode")=="Simpson 1/3" and x["tabel"]=="hasil")
        self.assertEqual(float(row["hasil"]),28)
        self.assertEqual(row["satuan"],"cm × hari")
        self.assertEqual(row["studi"],"Pertumbuhan tanaman")
        obs = next(x for x in rows if x["tabel"]=="pengamatan")
        self.assertEqual(float(obs["y"]),3)
        self.assertNotIn("waktu",obs)


class StudiWebEndpointTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory(prefix="web studi ")
        self.addCleanup(self.tmp.cleanup)
        self.output = Path(self.tmp.name)
        self.active = self.output/"hasil/studi_kasus/aktif.json"
        self.server = Server(("127.0.0.1",0),studi_path=self.active)
        self.thread = threading.Thread(target=self.server.serve_forever,daemon=True)
        self.thread.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def request(self,path: str,payload=None) -> tuple[int,dict]:
        conn = http.client.HTTPConnection("127.0.0.1",self.server.server_port,timeout=15)
        try:
            conn.request("GET" if payload is None else "POST",path,
                         body=json.dumps(payload) if payload is not None else None,
                         headers={"Content-Type":"application/json"})
            r = conn.getresponse()
            return r.status,json.loads(r.read())
        finally:
            conn.close()

    def test_studi_terminal_terbaru_mengubah_versi_dan_hasil_endpoint(self) -> None:
        self.assertIsNone(self.request("/api/study")[1]["payload"])
        versi = []
        for nama,total in [("pertumbuhan",28),("suhu",0)]:
            cmd = [sys.executable,str(ROOT/"main.py"),"--studi",str(ROOT/f"pengujian/fixtures/studi_{nama}.json"),
                   "--semua","--tanpa-grafik","--output",str(self.output)]
            run = subprocess.run(cmd,text=True,capture_output=True,timeout=20)
            self.assertEqual(run.returncode,0,run.stderr)
            code,active = self.request("/api/study")
            self.assertEqual(code,200)
            versi.append(active["versi"])
            self.assertEqual(active["payload"]["judul"],contoh(nama)["nama"])
            code,report = self.request("/api/analyze",active["payload"])
            self.assertEqual(code,200)
            self.assertAlmostEqual(report["volume"],total)
        self.assertNotEqual(*versi)

    def test_impor_json_dan_snapshot_rusak_ditolak(self) -> None:
        code,p = self.request("/api/import-study",contoh())
        self.assertEqual(code,200)
        self.assertEqual(p["identitas"]["satuan_y"],"°C")
        self.assertEqual(self.request("/api/import-study",{"x":[0,0,1],"y":[1,2,3]})[0],422)
        self.active.parent.mkdir(parents=True,exist_ok=True)
        self.active.write_text("{")
        self.assertEqual(self.request("/api/study")[0],422)
        simpan_studi_aktif(buat_studi_umum(contoh()),self.output)
        self.assertEqual(self.request("/api/study")[0],200)
        self.assertFalse(list(self.active.parent.glob("tmp*")))

    def test_main_web_dengan_studi_json_yang_dipilih(self) -> None:
        from unittest.mock import patch
        from main import main
        with patch("antarmuka.jalankan_web",return_value=0) as web:
            self.assertEqual(main(["--web","--studi",str(ROOT/"pengujian/fixtures/studi_suhu.json"),"--output",str(self.output)]),0)
            self.assertEqual(json.loads(self.active.read_text())["nama"],"Perubahan suhu")
            self.assertEqual(web.call_args.kwargs["studi_path"],self.active)
        with patch("main.masukkan_studi_umum",return_value=buat_studi_umum(contoh("pertumbuhan"))), patch("antarmuka.jalankan_web",return_value=0):
            self.assertEqual(main(["--web","--studi-baru","--output",str(self.output)]),0)
            self.assertEqual(json.loads(self.active.read_text())["nama"],"Pertumbuhan tanaman")

    @unittest.skipUnless(shutil.which("node"),"Node diperlukan hanya untuk uji logika antarmuka.")
    def test_alur_js_dengan_dom_simulasi_dan_endpoint_nyata(self) -> None:
        simpan_studi_aktif(buat_studi_umum(contoh("pertumbuhan")),self.output)
        run = subprocess.run(["node",str(ROOT/"pengujian/uji_web_studi_ui.js"),
                              f"http://127.0.0.1:{self.server.server_port}",str(ROOT),str(self.output),sys.executable],
                             cwd=ROOT,text=True,capture_output=True,timeout=30)
        self.assertEqual(run.returncode,0,run.stdout+run.stderr)
        self.assertIn("UI state, polling, draft protection, animation, CSV: OK",run.stdout)


if __name__ == "__main__":
    unittest.main()
