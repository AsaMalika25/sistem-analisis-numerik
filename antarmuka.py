"""Server lokal tanpa dependensi web tambahan; hanya terikat ke loopback."""
from __future__ import annotations

import csv
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import hashlib
from pathlib import Path
import threading
from typing import Any
import webbrowser
from numpy.linalg import LinAlgError

from web.analisis import InputError, analisis, baca_csv, bersihkan_json
from studi_kasus import buat_studi_umum
from web.studi import ke_payload

ROOT = Path(__file__).resolve().parent


def data_awal(root: Path = ROOT) -> dict[str, Any]:
    with (root / 'data/pengamatan.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = [{'waktu': float(r['waktu_menit']), 'debit': float(r['debit_liter_per_menit'])} for r in csv.DictReader(f)]
    p = json.loads((root / 'data/parameter.json').read_text(encoding='utf-8'))
    kalibrasi = [next(i for i,r in enumerate(rows) if r['waktu']==t) for t in p['titik_kalibrasi_menit']]
    return {'judul': 'Hasil dan Analisis Numerik', 'pengamatan': rows, 'parameter': {
        'kalibrasi': kalibrasi, 'target':p['target_debit_liter_per_menit'], 'evaluasi':p['waktu_evaluasi_menit'],
        'batas_bawah':p['interval_bisection_menit'][0], 'batas_atas':p['interval_bisection_menit'][1],
        'tebakan_awal':p['tebakan_awal_newton_menit'], 'toleransi':p['toleransi'],
        'maksimum_iterasi':p['maksimum_iterasi'], 'pias':p['jumlah_pias'], 'derajat':p['derajat_regresi']}}


class Server(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, alamat: tuple[str,int], root: Path = ROOT, *, studi_path: Path | None = None) -> None:
        self.root = root
        self.studi_path = studi_path or root / 'hasil/studi_kasus/aktif.json'
        self.perhitungan = threading.BoundedSemaphore(1)
        super().__init__(alamat, Handler)


class Handler(BaseHTTPRequestHandler):
    server: Server

    def log_message(self, format: str, *args: Any) -> None:
        return

    def kirim(self, status: int, data: bytes, tipe: str) -> None:
        self.send_response(status)
        self.send_header('Content-Type', tipe)
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.end_headers()
        try:
            self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def json(self, status: int, data: Any) -> None:
        self.kirim(status, json.dumps(bersihkan_json(data), ensure_ascii=False, allow_nan=False).encode(), 'application/json; charset=utf-8')

    def do_GET(self) -> None:
        path = self.path.split('?',1)[0]
        if path == '/api/defaults':
            try:
                self.json(200, data_awal(self.server.root))
            except (OSError, ValueError, KeyError, StopIteration) as exc:
                self.json(422, {'error': f'Data awal tidak dapat dibaca: {exc}'})
        elif path == '/api/study':
            try:
                if not self.server.studi_path.exists():
                    self.json(200,{'versi':None,'payload':None})
                    return
                if self.server.studi_path.stat().st_size > 256000:
                    raise ValueError('Ukuran studi aktif maksimal 256 KB.')
                raw = self.server.studi_path.read_bytes()
                studi = buat_studi_umum(json.loads(raw.decode('utf-8-sig')))
                self.json(200,{'versi':hashlib.sha256(raw).hexdigest(),'payload':ke_payload(studi)})
            except (OSError,ValueError,TypeError,OverflowError,LinAlgError) as exc:
                self.json(422,{'error':f'Studi aktif tidak dapat dibaca: {exc}'})
        elif path == '/api/linux':
            from pengujian.uji_linux import muat_bukti_linux
            bukti = muat_bukti_linux(self.server.root)
            bukti.pop('sidik_sumber',None)
            self.json(200,bukti)
        elif path in {'/', '/index.html', '/app.js', '/ekspor.js', '/style.css'}:
            nama = 'index.html' if path in {'/','/index.html'} else path[1:]
            tipe = {'index.html':'text/html; charset=utf-8','app.js':'text/javascript; charset=utf-8','ekspor.js':'text/javascript; charset=utf-8','style.css':'text/css; charset=utf-8'}[nama]
            try:
                self.kirim(200,(self.server.root / 'web' / nama).read_bytes(),tipe)
            except OSError:
                self.json(404,{'error':'Berkas antarmuka tidak ditemukan.'})
        elif path == '/favicon.ico':
            self.kirim(204,b'','image/x-icon')
        else:
            self.json(404,{'error':'Alamat tidak ditemukan.'})

    def do_POST(self) -> None:
        origin = self.headers.get('Origin')
        port = self.server.server_address[1]
        if origin and origin not in {f'http://127.0.0.1:{port}',f'http://localhost:{port}'}:
            self.json(403,{'error':'Permintaan harus berasal dari antarmuka lokal.'})
            return
        if self.headers.get('Content-Type','').split(';')[0] != 'application/json':
            self.json(415,{'error':'Permintaan harus memakai JSON.'})
            return
        try:
            panjang = int(self.headers.get('Content-Length','0'))
            if not 0 < panjang <= 256000:
                self.json(413,{'error':'Ukuran masukan maksimal 256 KB.'})
                return
            payload = json.loads(self.rfile.read(panjang))
        except (ValueError, UnicodeDecodeError):
            self.json(400,{'error':'JSON masukan tidak valid.'})
            return
        if self.path == '/api/import-study':
            try:
                self.json(200,ke_payload(buat_studi_umum(payload)))
            except (ValueError,TypeError,OverflowError,LinAlgError) as exc:
                self.json(422,{'error':f'Studi JSON tidak valid: {exc}','field':'studi'})
        elif self.path == '/api/import':
            try:
                self.json(200,{'pengamatan':baca_csv(payload.get('csv'))})
            except (InputError, AttributeError) as exc:
                self.json(422,{'error':str(exc),'field':'csv'})
        elif self.path == '/api/analyze':
            if not self.server.perhitungan.acquire(blocking=False):
                self.json(429,{'error':'Perhitungan lain masih berjalan. Tunggu sebentar lalu coba lagi.'})
                return
            try:
                self.json(200,analisis(payload))
            except InputError as exc:
                self.json(422,{'error':str(exc),'field':exc.field})
            except (ValueError, OverflowError, ArithmeticError) as exc:
                self.json(422,{'error':f'Perhitungan tidak dapat diselesaikan untuk data ini: {exc}'})
            finally:
                self.server.perhitungan.release()
        else:
            self.json(404,{'error':'Alamat tidak ditemukan.'})


def jalankan_web(port: int = 8765, buka: bool = True, *, studi_path: Path | None = None) -> int:
    if not 1 <= port <= 65535:
        raise ValueError('Port harus berada pada 1–65535.')
    with Server(('127.0.0.1',port),studi_path=studi_path) as server:
        url = f'http://127.0.0.1:{server.server_port}'
        print(f'Analisis studi kasus: {url}',flush=True)
        print('Masukkan data di browser. Tekan Ctrl+C pada terminal untuk menghentikan server.',flush=True)
        if buka:
            try:
                if not webbrowser.open(url,new=2):
                    print(f'Buka alamat {url} secara manual.',flush=True)
            except (OSError,webbrowser.Error):
                print(f'Buka alamat {url} secara manual.',flush=True)
        try:
            server.serve_forever(poll_interval=.2)
        except KeyboardInterrupt:
            print('\nServer dihentikan.')
    return 0
