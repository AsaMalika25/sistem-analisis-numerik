"""Uji eksekusi CLI Linux dengan subprocess nyata dan bukti versi sumber.

Tidak menjalankan suite unittest secara rekursif. Browser tidak dibuka pada uji
headless; keberhasilan ini tidak membuktikan pembukaan browser desktop.
"""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import shlex
import struct
import subprocess
import sys
import tempfile
import time
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[1]


def sidik_sumber(root: Path) -> dict[str, str]:
    """Hash kode, dependensi dan input; keluaran/log tidak ikut di-hash."""
    paths = [root / p for p in ['main.py', 'akar_spl.py', 'kurva_visual.py', 'integrasi_galat.py',
                               'requirements.txt', 'pengujian/fixtures/tangki/pengamatan.csv', 'pengujian/fixtures/tangki/parameter.json']]
    paths.extend(sorted((root / 'pengujian').glob('*.py')))
    paths.extend(sorted((root / 'pengujian').glob('*.js')))
    if (root / 'antarmuka.py').is_file():
        paths.append(root / 'antarmuka.py')
    if (root / 'studi_kasus.py').is_file():
        paths.append(root / 'studi_kasus.py')
    paths.extend(sorted((root / 'pengujian/fixtures').glob('studi_*.json')))
    paths.extend(sorted(p for p in (root / 'web').glob('*') if p.is_file() and p.suffix in {'.py','.js','.css','.html'}))
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes().replace(b'\r\n', b'\n')).hexdigest() for p in paths}


def muat_bukti_linux(root: Path, bukti_dir: Path | None = None) -> dict[str, Any]:
    """Bedakan bukti valid, gagal, tidak ada, rusak, dan sumber yang berubah."""
    path = (bukti_dir or root / 'hasil/pengujian') / 'linux.json'
    if not path.exists():
        return {'tersedia': False, 'sesuai_sumber': False, 'status': 'BELUM DIUJI', 'kasus': [],
                'narasi': 'Belum tersedia bukti eksekusi Linux. Jalankan python3 pengujian/uji_linux.py pada Linux untuk membuat log aktual.'}
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
        if not isinstance(data, dict):
            raise ValueError('Bukti Linux harus berupa objek JSON.')
        if data.get('versi_format') != 1 or data.get('sistem') != 'Linux' or not isinstance(data.get('kasus'), list) or len(data['kasus']) != 5:
            raise ValueError('Format bukti Linux tidak sesuai.')
        wajib = {'skenario', 'perintah', 'exit_diharapkan', 'exit_aktual', 'status', 'aktual'}
        if any(not isinstance(r, dict) or not wajib.issubset(r) for r in data['kasus']):
            raise ValueError('Kolom bukti kasus Linux belum lengkap.')
        if any(not isinstance(data.get(k), str) for k in ['waktu_wib', 'python', 'numpy', 'matplotlib', 'kernel']):
            raise ValueError('Metadata lingkungan Linux belum lengkap.')
        if any(r.get('status') not in {'LULUS', 'GAGAL'} for r in data['kasus']):
            raise ValueError('Status kasus Linux tidak valid.')
        sesuai = data['sidik_sumber'] == sidik_sumber(root)
        lulus = sum(r['status'] == 'LULUS' for r in data['kasus'])
        status = ('LULUS' if lulus == 5 else 'GAGAL') if sesuai else 'PERLU DIUJI ULANG'
        narasi = ('Bukti berasal dari eksekusi subprocess nyata pada Linux tanpa DISPLAY/Wayland. '
                  'Ini menguji CLI dan pembuatan berkas/grafik, bukan membuka browser desktop.')
        if not sesuai:
            narasi = 'Kode atau data berubah sejak pengujian ini. Hasil berikut merupakan riwayat; jalankan ulang uji Linux untuk memverifikasi revisi aktif. ' + narasi
        return {**data, 'tersedia': True, 'sesuai_sumber': sesuai, 'status': status,
                'lulus': lulus, 'gagal': 5 - lulus, 'narasi': narasi}
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return {'tersedia': False, 'sesuai_sumber': False, 'status': 'BUKTI TIDAK TERBACA', 'kasus': [],
                'narasi': f'Bukti Linux tidak dapat diverifikasi: {exc}. Jalankan ulang pengujian pada Linux.'}


def eksekusi_kasus(nama: str, perintah: list[str], cwd: Path, env: dict[str, str], *,
                   input_teks: str = '', exit_diharapkan: int = 0,
                   validasi: Callable[[subprocess.CompletedProcess], str] | None = None,
                   timeout: float = 120) -> tuple[dict[str, Any], str]:
    """Kode keluar yang diharapkan dapat bukan nol, misalnya input rusak."""
    mulai = time.perf_counter()
    keluar: int | None = None
    stdout = stderr = ''
    try:
        proses = subprocess.run(perintah, cwd=cwd, env=env, input=input_teks, capture_output=True,
                                text=True, encoding='utf-8', errors='replace', timeout=timeout)
        keluar, stdout, stderr = proses.returncode, proses.stdout, proses.stderr
        if keluar != exit_diharapkan:
            raise ValueError(f'Exit code {keluar}, seharusnya {exit_diharapkan}.')
        rincian = validasi(proses) if validasi else 'Exit code sesuai harapan.'
        status = 'LULUS'
    except (OSError, subprocess.TimeoutExpired, ValueError, AssertionError, KeyError, struct.error) as exc:
        status, rincian = 'GAGAL', f'{type(exc).__name__}: {exc}'
        if isinstance(exc, subprocess.TimeoutExpired):
            stdout = (exc.stdout or b'').decode('utf-8', 'replace') if isinstance(exc.stdout, bytes) else (exc.stdout or '')
            stderr = (exc.stderr or b'').decode('utf-8', 'replace') if isinstance(exc.stderr, bytes) else (exc.stderr or '')
    baris = {'skenario': nama, 'perintah': shlex.join(perintah), 'exit_diharapkan': exit_diharapkan,
             'exit_aktual': keluar, 'status': status, 'durasi_detik': round(time.perf_counter() - mulai, 6),
             'aktual': rincian}
    log = (f"\n=== {nama} ===\nPerintah: {baris['perintah']}\nCWD: {cwd}\nInput: {input_teks!r}\n"
           f"Exit harapan/aktual: {exit_diharapkan}/{keluar}\nStatus: {status}\n{rincian}\n"
           f"STDOUT:\n{stdout}\nSTDERR:\n{stderr}\n")
    return baris, log


def _periksa_laporan(tujuan: Path, grafik: bool) -> str:
    halaman = tujuan / ('grafik/index.html' if grafik else 'hasil/bab3/index.html')
    teks = halaman.read_text(encoding='utf-8')
    for identitas in ['bab-31', 'bab-32', 'bab-33', 'bab-41', 'bab-42']:
        if f'id="{identitas}"' not in teks:
            raise ValueError(f'Bagian {identitas} tidak ditemukan.')
    with (tujuan / 'hasil/perhitungan/ringkasan.csv').open(encoding='utf-8', newline='') as f:
        if len(list(csv.DictReader(f))) != 7:
            raise ValueError('Ringkasan tidak memuat tujuh metode.')
    uji = json.loads((tujuan / 'hasil/pengujian/bab3_skenario.json').read_text())
    if uji['total'] != 22 or uji['gagal'] != 0:
        raise ValueError('Skenario numerik Bab III tidak seluruhnya lulus.')
    for nama in ['03_hasil_pengujian/bab_3.md', '04_analisis_galat/bab_4.md']:
        if not (tujuan / 'laporan' / nama).is_file():
            raise ValueError(f'Draf laporan tidak ada: {nama}')
    if grafik:
        gambar = list((tujuan / 'grafik').glob('*.png'))
        if len(gambar) != 10 or teks.count('<img ') != 10:
            raise ValueError('Sepuluh grafik/rujukan gambar tidak lengkap.')
        for p in gambar:
            with p.open('rb') as f:
                kepala = f.read(24)
            if kepala[:8] != b'\x89PNG\r\n\x1a\n':
                raise ValueError(f'PNG tidak valid: {p.name}')
            lebar, tinggi = struct.unpack('>II', kepala[16:24])
            if lebar < 1000 or tinggi < 1000:
                raise ValueError(f'Resolusi PNG terlalu kecil: {p.name}')
    elif (tujuan / 'grafik').exists() or '<img ' in teks:
        raise ValueError('Mode tanpa grafik masih membuat/merujuk gambar.')
    return f'Hasil dan analisis lengkap, tujuh metode, 22 skenario numerik serta ringkasan tersedia; {10 if grafik else 0} PNG sesuai mode.'


def _periksa_studi(tujuan: Path, grafik: bool) -> str:
    reports = list((tujuan/'hasil/studi_kasus').glob('*/hasil.json'))
    if len(reports) != 1:
        raise ValueError('Satu hasil studi input diperlukan.')
    folder = reports[0].parent
    report = json.loads(reports[0].read_text())
    if report['studi']['nama'] != 'Studi Linux' or len(report['hasil']) != 7:
        raise ValueError('Hasil tidak sesuai studi input subprocess.')
    if abs(report['hasil'][-1]['hasil']-28) > 1e-8:
        raise ValueError('Integral kasus input harus 28.')
    with (folder/'hasil_metode.csv').open(newline='',encoding='utf-8') as f:
        if len(list(csv.DictReader(f))) != 7:
            raise ValueError('CSV harus memuat tujuh metode.')
    if grafik:
        images = list((folder/'grafik').glob('*.png'))
        if len(images) != 9:
            raise ValueError('Diperlukan tujuh grafik metode dan dua grafik konvergensi.')
        if not (folder/'grafik/index.html').is_file():
            raise ValueError('Galeri cadangan tidak tersedia.')
    elif (folder/'grafik').exists():
        raise ValueError('Mode tanpa grafik membuat gambar.')
    return f'Studi input sendiri, tujuh metode, CSV/JSON dan {9 if grafik else 0} PNG sesuai mode; integral 28.'


def jalankan_linux(root: Path = ROOT, tujuan: Path | None = None) -> int:
    """Lima smoke test Linux nyata; hasil tetap disimpan bila ada yang gagal."""
    if platform.system() != 'Linux':
        print('Pengujian ini memerlukan Linux atau WSL. Bukti Linux yang sudah ada tidak diganti.')
        return 2
    root = root.resolve()
    tujuan = (tujuan or root / 'hasil/pengujian').resolve()
    tujuan.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.update({'MPLBACKEND': 'Agg', 'PYTHONUTF8': '1', 'PYTHONIOENCODING': 'utf-8'})
    env.pop('DISPLAY', None)
    env.pop('WAYLAND_DISPLAY', None)
    cases, logs = [], []
    with tempfile.TemporaryDirectory(prefix='uji linux tangki ') as tmp:
        kerja = Path(tmp) / 'direktori kerja dengan spasi'
        kerja.mkdir()
        lengkap, tanpa, menu = (Path(tmp) / nama for nama in ['hasil lengkap', 'hasil tanpa grafik', 'hasil menu'])
        python, aplikasi = sys.executable, str(root / 'main.py')
        studi_path = kerja/'studi.json'
        studi_path.write_text(json.dumps({'nama':'Studi Linux','x':[0,1,2,3,4],
            'y':[3,5,7,9,11],'target':9,'evaluasi':1.5,'tebakan_awal':2}),encoding='utf-8')
        input_studi = '\n'.join(['Studi Linux','Waktu','hari','Nilai','unit','unit × hari','5',
            '0 3','1 5','2 7','3 9','4 11','','','9','1.5','','','2','','','','','9','8','0'])+'\n'

        def menu_valid(p: subprocess.CompletedProcess) -> str:
            if 'STUDI AKTIF: Studi Linux' not in p.stdout or 'Traceback' in p.stderr:
                raise ValueError('Menu data tidak berjalan normal.')
            return _periksa_studi(menu, True)

        def data_salah(p: subprocess.CompletedProcess) -> str:
            if 'Kesalahan:' not in p.stderr or 'Traceback' in p.stderr:
                raise ValueError('Input tidak valid belum ditangani dengan pesan terstruktur.')
            return 'Data tidak ditemukan ditolak dengan exit 1 dan pesan Kesalahan, tanpa traceback.'

        def eof_valid(p: subprocess.CompletedProcess) -> str:
            if 'Program ditutup.' not in p.stdout or 'Traceback' in p.stderr:
                raise ValueError('EOF belum menutup menu secara normal.')
            return 'Menu menerima EOF tanpa hang atau traceback; exit 0.'

        spesifikasi = [
            ('LINUX-01 CLI lengkap dari folder lain dengan spasi',
             [python, aplikasi, '--studi',str(studi_path),'--semua','--tanpa-tampilan', '--output', str(lengkap)], '', 0, lambda p: _periksa_studi(lengkap, True)),
            ('LINUX-02 Mode tanpa grafik/headless',
             [python, aplikasi, '--studi',str(studi_path),'--semua', '--tanpa-grafik', '--output', str(tanpa)], '', 0, lambda p: _periksa_studi(tanpa, False)),
            ('LINUX-03 Menu interaktif data dan laporan',
             [python, aplikasi, '--tanpa-tampilan', '--output', str(menu)], input_studi, 0, menu_valid),
            ('LINUX-04 Data tidak ditemukan',
             [python, aplikasi, '--semua', '--tanpa-grafik', '--studi', str(kerja / 'data hilang.json')], '', 1, data_salah),
            ('LINUX-05 Penutupan stdin/EOF', [python, aplikasi, '--tanpa-grafik'], '', 0, eof_valid),
        ]
        for nama, perintah, input_teks, exit_code, validasi in spesifikasi:
            baris, log = eksekusi_kasus(nama, perintah, kerja, env, input_teks=input_teks,
                                       exit_diharapkan=exit_code, validasi=validasi)
            cases.append(baris)
            logs.append(log)
            print(f"{baris['status']}: {nama}", flush=True)
    try:
        distribusi = platform.freedesktop_os_release().get('PRETTY_NAME', 'Tidak terdeteksi')
    except OSError:
        distribusi = 'Tidak terdeteksi'
    import matplotlib
    import numpy as np
    bukti = {'versi_format': 1, 'sistem': 'Linux', 'distribusi': distribusi,
             'kernel': platform.release(), 'arsitektur': platform.machine(), 'python': platform.python_version(),
             'numpy': np.__version__, 'matplotlib': matplotlib.__version__,
             'waktu_wib': datetime.now(timezone(timedelta(hours=7))).isoformat(timespec='seconds'),
             'headless': True, 'normalisasi_baris': 'LF', 'sidik_sumber': sidik_sumber(root), 'kasus': cases,
             'lulus': sum(r['status'] == 'LULUS' for r in cases), 'gagal': sum(r['status'] == 'GAGAL' for r in cases),
             'catatan': 'Subprocess nyata tanpa DISPLAY/Wayland. Pengujian tidak membuka browser desktop dan tidak menjalankan ulang suite unittest secara rekursif.'}
    (tujuan / 'linux.json').write_text(json.dumps(bukti, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    with (tujuan / 'linux.csv').open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(cases[0]))
        writer.writeheader()
        writer.writerows(cases)
    metadata = {k: v for k, v in bukti.items() if k not in {'kasus', 'sidik_sumber'}}
    (tujuan / 'linux.log').write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + '\n' + '\n'.join(logs), encoding='utf-8')
    print(f"Linux: {bukti['lulus']}/5 lulus; {bukti['gagal']} gagal. Bukti: {tujuan / 'linux.json'}")
    return 0 if bukti['gagal'] == 0 else 1


def main() -> int:
    parser = argparse.ArgumentParser(description='Uji eksekusi Linux dan simpan bukti aktual.')
    parser.add_argument('--output', type=Path, help='Folder penyimpanan linux.json, linux.csv dan linux.log.')
    args = parser.parse_args()
    return jalankan_linux(tujuan=args.output)


if __name__ == '__main__':
    raise SystemExit(main())
