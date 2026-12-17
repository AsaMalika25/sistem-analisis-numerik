"""Uji data sendiri, metode parsial, endpoint lokal dan CSV browser dengan data aktual."""
from __future__ import annotations

import copy
import csv
import http.client
import io
import json
from pathlib import Path
import shutil
import subprocess
import threading
import unittest

from antarmuka import ROOT, Server, data_awal
from web.analisis import InputError, analisis, baca_csv


def linear() -> dict:
    data = data_awal()
    data['judul'] = 'Pompa pengamatan sendiri'
    data['pengamatan'] = [{'waktu':t,'debit':2*t+3} for t in range(5)]
    data['parameter'].update({'kalibrasi':[0,2,4], 'target':9, 'evaluasi':1.5,
                              'batas_bawah':0, 'batas_atas':4, 'tebakan_awal':2})
    return data


class DataWebTest(unittest.TestCase):
    def test_acuan_bawaan_dan_seluruh_grafik(self) -> None:
        r = analisis(data_awal())
        self.assertEqual(len(r['hasil']),7)
        self.assertEqual(len(r['grafik']),10)
        self.assertLess(abs(r['hasil'][0]['hasil']-3.123105625617661),1e-6)
        self.assertAlmostEqual(r['hasil'][3]['hasil'],15.125)
        self.assertAlmostEqual(r['hasil'][4]['hasil'],15.23)
        self.assertAlmostEqual(r['volume'],160/3)
        self.assertEqual(len(r['eksperimen_iterasi']),18)
        self.assertTrue(any(v['status']=='Belum konvergen' for v in r['eksperimen_iterasi']))
        json.dumps(r,allow_nan=False)

    def test_input_sendiri_mengubah_hasil_narasi_dan_grafik(self) -> None:
        r = analisis(linear())
        self.assertEqual(r['judul'],'Pompa pengamatan sendiri')
        self.assertAlmostEqual(r['volume'],28)
        self.assertAlmostEqual(r['hasil'][0]['hasil'],3,places=6)
        self.assertAlmostEqual(r['hasil'][3]['hasil'],6)
        self.assertAlmostEqual(r['hasil'][4]['hasil'],6)
        self.assertIn('28 liter', next(g['narasi'] for g in r['grafik'] if g['id']=='volume'))
        self.assertAlmostEqual(next(g for g in r['grafik'] if g['id']=='volume')['series'][0]['data'][-1][1],28)
        self.assertNotEqual(r['koefisien'],[1,2,4])

    def test_waktu_bukan_nol_sampai_empat_dan_debit_menurun(self) -> None:
        data=linear()
        data['pengamatan']=[{'waktu':t,'debit':t*t+2*t+4} for t in range(5,10)]
        data['parameter'].update({'target':100,'evaluasi':7.5,'batas_bawah':5,'batas_atas':9,'tebakan_awal':8})
        r=analisis(data)
        self.assertEqual(r['rentang'],[5,9])
        self.assertAlmostEqual(r['hasil'][3]['hasil'],75.25)
        self.assertAlmostEqual(r['volume'],820/3)
        data=linear()
        data['pengamatan']=[{'waktu':t,'debit':20-2*t} for t in range(5)]
        data['parameter']['target']=14
        r=analisis(data)
        self.assertAlmostEqual(r['volume'],64)
        self.assertAlmostEqual(r['hasil'][1]['hasil'],3)

    def test_target_tidak_tercapai_tidak_memalsukan_metode_lain(self) -> None:
        data=linear();data['parameter']['target']=100
        r=analisis(data)
        self.assertTrue(all(x['hasil'] is None and x['status']=='Tidak tersedia' for x in r['hasil'][:2]))
        self.assertAlmostEqual(r['volume'],28)
        self.assertTrue(all(x['status']=='Selesai' for x in r['hasil'][2:]))
        self.assertTrue(r['peringatan'])
        self.assertTrue(all(x['akar'] is None for x in r['eksperimen_toleransi']))
        json.dumps(r,allow_nan=False)

    def test_target_nol_dan_pembanding_tidak_tunggal(self) -> None:
        data=linear();data['pengamatan']=[{'waktu':t,'debit':2*t} for t in range(5)];data['parameter']['target']=0
        r=analisis(data)
        self.assertEqual(r['hasil'][0]['hasil'],0)
        self.assertEqual(r['hasil'][0]['iterasi'],0)
        data=linear();data['pengamatan']=[{'waktu':t,'debit':7} for t in range(5)];data['parameter']['target']=7
        r=analisis(data)
        self.assertAlmostEqual(r['volume'],28)
        self.assertIsNone(r['regresi']['r2'])
        self.assertIn('tidak terdefinisi',next(g['narasi'] for g in r['grafik'] if g['id']=='regresi'))
        self.assertIsNone(r['hasil'][0]['galat_mutlak'])
        json.dumps(r,allow_nan=False)

    def test_dua_akar_dan_data_diurutkan(self) -> None:
        data=linear();data['pengamatan']=[{'waktu':t,'debit':(t-2)**2+1} for t in range(5)]
        data['parameter'].update({'target':2,'tebakan_awal':3})
        r=analisis(data)
        self.assertTrue(any('2 waktu pencapaian' in t for t in r['peringatan']))
        self.assertAlmostEqual(r['hasil'][1]['hasil'],3)
        data=linear();data['pengamatan']=list(reversed(data['pengamatan']))
        r=analisis(data)
        self.assertEqual([x['waktu'] for x in r['pengamatan']],list(range(5)))
        self.assertAlmostEqual(r['volume'],28)

    def test_validasi_batas_input(self) -> None:
        for field,value in [('pias',5),('derajat',5),('maksimum_iterasi',0),('toleransi',0),('kalibrasi',[0,0,4]),('evaluasi',9)]:
            with self.subTest(field=field), self.assertRaises(InputError):
                data=linear();data['parameter'][field]=value;analisis(data)
        for rows in [[{'waktu':0,'debit':4}]*3,[{'waktu':0,'debit':float('nan')},{'waktu':1,'debit':2},{'waktu':2,'debit':4}],linear()['pengamatan']*7]:
            with self.subTest(rows=len(rows)),self.assertRaises(InputError):
                data=linear();data['pengamatan']=rows;analisis(data)

    def test_impor_csv_bom_titik_koma_dan_desimal_koma(self) -> None:
        rows=baca_csv('\ufeffwaktu_menit;debit_liter_per_menit\n0;3,0\n1;5,0\n2;7,0\n')
        self.assertEqual(rows,[{'waktu':0.,'debit':3.},{'waktu':1.,'debit':5.},{'waktu':2.,'debit':7.}])
        rows=baca_csv('waktu,debit\n0,3\n1,5\n2,7\n')
        self.assertEqual(rows[-1]['debit'],7)
        with self.assertRaises(InputError):baca_csv('kolom_salah,x\n0,1\n1,2\n2,3')

    @unittest.skipUnless(shutil.which('node'),'Node hanya diperlukan untuk pengujian utilitas CSV, bukan aplikasi.')
    def test_csv_browser_menggunakan_nilai_input_sendiri(self) -> None:
        r=analisis(linear())
        script="const e=require('./web/ekspor.js');let s='';process.stdin.setEncoding('utf8');process.stdin.on('data',d=>s+=d);process.stdin.on('end',()=>process.stdout.write(e.csv(e.rows(JSON.parse(s),'hasil'))));"
        p=subprocess.run(['node','-e',script],input=json.dumps(r),text=True,capture_output=True,cwd=ROOT,timeout=15)
        self.assertEqual(p.returncode,0,p.stderr)
        rows=list(csv.DictReader(io.StringIO(p.stdout.lstrip('\ufeff'))))
        self.assertEqual(len(rows),7)
        self.assertEqual(float(next(v for v in rows if v['metode']=='Trapezoidal')['hasil']),28)
        self.assertEqual(float(next(v for v in rows if v['metode']=='Interpolasi Lagrange')['hasil']),6)
        self.assertNotIn('53.333',p.stdout)


class EndpointWebTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.server=Server(('127.0.0.1',0))
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()
        cls.port=cls.server.server_port

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown();cls.server.server_close();cls.thread.join(timeout=5)

    def request(self,path:str,payload=None,headers=None) -> tuple:
        conn=http.client.HTTPConnection('127.0.0.1',self.port,timeout=20)
        try:
            body=json.dumps(payload) if payload is not None else None
            conn.request('POST' if payload is not None else 'GET',path,body=body,headers=headers or {'Content-Type':'application/json'})
            r=conn.getresponse();return r.status,r.read().decode(),dict(r.getheaders())
        finally:conn.close()

    def test_halaman_aset_dan_judul_tanpa_label_bab(self) -> None:
        status,html,headers=self.request('/')
        self.assertEqual(status,200)
        self.assertIn('Masukkan data pengamatan',html)
        self.assertNotRegex(html,r'\bBab\s+(?:III|IV|3|4)\b')
        self.assertNotIn('3.1 Input',html)
        for path in ['/app.js','/style.css','/ekspor.js']:
            self.assertEqual(self.request(path)[0],200)
        self.assertEqual(self.request('/../main.py')[0],404)

    def test_analyze_json_dan_data_contoh_tidak_berubah(self) -> None:
        asal=(ROOT/'data/pengamatan.csv').read_bytes()
        status,body,_=self.request('/api/analyze',linear())
        self.assertEqual(status,200,body)
        self.assertEqual(json.loads(body)['volume'],28)
        self.assertEqual((ROOT/'data/pengamatan.csv').read_bytes(),asal)
        status,body,_=self.request('/api/defaults')
        self.assertEqual(status,200)
        self.assertEqual(json.loads(body)['pengamatan'][0]['debit'],4)

    def test_error_terstruktur_dan_origin_asing_ditolak(self) -> None:
        data=linear();data['parameter']['pias']=5
        status,body,_=self.request('/api/analyze',data)
        self.assertEqual(status,422)
        self.assertEqual(json.loads(body)['field'],'pias')
        self.assertEqual(self.request('/api/analyze',linear(),{'Content-Type':'application/json','Origin':'http://situs-lain.invalid'})[0],403)
        self.assertEqual(self.request('/api/analyze',linear(),{'Content-Type':'text/plain'})[0],415)
        self.assertEqual(self.request('/api/analyze',linear())[0],200)

    def test_kunci_perhitungan_dan_impor(self) -> None:
        self.server.perhitungan.acquire()
        try:self.assertEqual(self.request('/api/analyze',linear())[0],429)
        finally:self.server.perhitungan.release()
        status,body,_=self.request('/api/import',{'csv':'waktu,debit\n0,3\n1,5\n2,7'})
        self.assertEqual(status,200,body)
        self.assertEqual(len(json.loads(body)['pengamatan']),3)
        self.assertEqual(self.request('/api/import',{'csv':'bad'})[0],422)


if __name__=='__main__':unittest.main(verbosity=2)
