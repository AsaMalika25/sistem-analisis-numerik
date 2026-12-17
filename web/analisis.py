"""Validasi input web dan orkestrasi metode numerik Python yang sama dengan CLI."""
from __future__ import annotations

import csv
import io
import math
from typing import Any

import numpy as np

from akar_spl import bisection, eliminasi_gauss, newton_raphson
from integrasi_galat import hitung_galat, simpson_13, trapezoidal
from kurva_visual import interpolasi_lagrange, regresi_polinomial


class InputError(ValueError):
    def __init__(self, pesan: str, field: str = '') -> None:
        super().__init__(pesan)
        self.field = field


def bersihkan_json(v: Any) -> Any:
    if isinstance(v, np.ndarray):
        return bersihkan_json(v.tolist())
    if isinstance(v, dict):
        return {k: bersihkan_json(x) for k, x in v.items()}
    if isinstance(v, (tuple, list)):
        return [bersihkan_json(x) for x in v]
    if isinstance(v, (np.floating, float)):
        return float(v) if math.isfinite(float(v)) else None
    if isinstance(v, np.integer):
        return int(v)
    if isinstance(v, np.bool_):
        return bool(v)
    return v


def _nomor(v: Any, field: str) -> float:
    if isinstance(v, bool) or not isinstance(v, (float, int, str)):
        raise InputError(f'{field} harus berupa angka.', field)
    try:
        n = float(v.replace(',', '.') if isinstance(v, str) else v)
    except ValueError as exc:
        raise InputError(f'{field} harus berupa angka.', field) from exc
    if not math.isfinite(n):
        raise InputError(f'{field} harus berupa angka hingga.', field)
    return n


def _bulat(v: Any, field: str, lo: int, hi: int) -> int:
    n = _nomor(v, field)
    if not n.is_integer() or not lo <= n <= hi:
        raise InputError(f'{field} harus bilangan bulat {lo}–{hi}.', field)
    return int(n)


def validasi(payload: Any) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise InputError('Isi permintaan harus berupa objek JSON.')
    raw = payload.get('pengamatan')
    if not isinstance(raw, list) or not 3 <= len(raw) <= 30:
        raise InputError('Masukkan 3–30 titik pengamatan.', 'pengamatan')
    waktu, debit = [], []
    for i, baris in enumerate(raw):
        if not isinstance(baris, dict):
            raise InputError(f'Baris {i+1} tidak valid.', 'pengamatan')
        t, q = _nomor(baris.get('waktu'), f'Waktu baris {i+1}'), _nomor(baris.get('debit'), f'Debit baris {i+1}')
        if not 0 <= t <= 1e6 or not 0 <= q <= 1e9:
            raise InputError(f'Baris {i+1}: waktu harus 0–1.000.000 menit dan debit 0–1.000.000.000 L/menit.', 'pengamatan')
        waktu.append(t)
        debit.append(q)
    if len(set(waktu)) != len(waktu):
        raise InputError('Titik waktu duplikat. Gunakan waktu yang berbeda untuk tiap baris.', 'pengamatan')
    param = payload.get('parameter', {})
    if not isinstance(param, dict):
        raise InputError('Parameter tidak valid.', 'parameter')
    urut = np.argsort(waktu)
    x, y = np.asarray(waktu)[urut], np.asarray(debit)[urut]
    lo, hi = float(x[0]), float(x[-1])
    kalibrasi = param.get('kalibrasi', [int(urut[0]), int(urut[len(x)//2]), int(urut[-1])])
    if not isinstance(kalibrasi, list) or len(kalibrasi) != 3:
        raise InputError('Pilih tepat tiga titik kalibrasi.', 'kalibrasi')
    indeks = [_bulat(k, 'kalibrasi', 0, len(x)-1) for k in kalibrasi]
    if len(set(indeks)) != 3:
        raise InputError('Ketiga titik kalibrasi harus berbeda.', 'kalibrasi')
    tc, qc = np.array(waktu)[indeks], np.array(debit)[indeks]
    A = np.column_stack((tc**2, tc, np.ones(3)))
    try:
        koef = eliminasi_gauss(A, qc)
    except (ValueError, np.linalg.LinAlgError) as exc:
        raise InputError(f'Kalibrasi tidak stabil: {exc} Pilih tiga titik yang lebih berjauhan.', 'kalibrasi') from exc
    target = _nomor(param.get('target', float(np.mean(y))), 'target')
    evaluasi = _nomor(param.get('evaluasi', (lo+hi)/2), 'evaluasi')
    a = _nomor(param.get('batas_bawah', lo), 'batas_bawah')
    b = _nomor(param.get('batas_atas', hi), 'batas_atas')
    x0 = _nomor(param.get('tebakan_awal', (lo+hi)/2), 'tebakan_awal')
    if not 0 <= target <= 1e9:
        raise InputError('Target debit harus 0–1.000.000.000 L/menit.', 'target')
    if not lo <= evaluasi <= hi or not lo <= x0 <= hi:
        raise InputError(f'Waktu evaluasi dan tebakan awal harus berada pada [{lo:g}, {hi:g}] menit.', 'evaluasi')
    if not lo <= a < b <= hi:
        raise InputError(f'Interval akar harus meningkat dan berada pada [{lo:g}, {hi:g}] menit.', 'batas_bawah')
    tol = _nomor(param.get('toleransi', 1e-6), 'toleransi')
    if not 1e-14 <= tol <= 1:
        raise InputError('Toleransi harus antara 1e-14 dan 1.', 'toleransi')
    maksimum = _bulat(param.get('maksimum_iterasi', 100), 'maksimum_iterasi', 1, 1000)
    pias = _bulat(param.get('pias', 10), 'pias', 2, 10000)
    if pias % 2:
        raise InputError('Jumlah pias harus genap agar Simpson 1/3 dapat dijalankan.', 'pias')
    derajat = _bulat(param.get('derajat', min(2, len(x)-1)), 'derajat', 0, min(8, len(x)-1))
    judul = str(payload.get('judul', 'Hasil dan Analisis Numerik')).strip()[:120] or 'Hasil dan Analisis Numerik'
    return {'judul': judul, 'x': x, 'y': y, 'A': A, 'b': qc, 'kalibrasi_waktu': tc,
            'koef': koef, 'model': np.poly1d(koef), 'parameter': {'target': target, 'evaluasi': evaluasi,
                'batas_bawah': a, 'batas_atas': b, 'tebakan_awal': x0, 'toleransi': tol,
                'maksimum_iterasi': maksimum, 'pias': pias, 'derajat': derajat, 'kalibrasi': indeks}}


def baca_csv(teks: str) -> list[dict[str, float]]:
    if not isinstance(teks, str) or len(teks.encode('utf-8')) > 256000:
        raise InputError('Ukuran CSV maksimal 256 KB.', 'csv')
    teks = teks.lstrip('\ufeff').strip()
    try:
        dialect = csv.Sniffer().sniff(teks[:4096], delimiters=',;\t')
        reader = csv.reader(io.StringIO(teks), dialect)
        baris = list(reader)
    except csv.Error as exc:
        raise InputError('CSV tidak dapat dibaca. Gunakan dua kolom waktu dan debit.', 'csv') from exc
    if not baris:
        raise InputError('CSV kosong.', 'csv')
    kepala = [c.strip().lower() for c in baris[0]]
    alias_t, alias_q = {'waktu', 'waktu_menit', 'time', 't', 'x'}, {'debit', 'debit_liter_per_menit', 'flow', 'q', 'y'}
    t_col = next((i for i, k in enumerate(kepala) if k in alias_t), None)
    q_col = next((i for i, k in enumerate(kepala) if k in alias_q), None)
    if t_col is None or q_col is None:
        raise InputError('Header CSV harus memuat waktu_menit dan debit_liter_per_menit (atau waktu dan debit).', 'csv')
    hasil = []
    for i, r in enumerate(baris[1:], 2):
        if not any(c.strip() for c in r):
            continue
        if len(r) <= max(t_col, q_col):
            raise InputError(f'CSV baris {i} belum memiliki dua kolom.', 'csv')
        hasil.append({'waktu': _nomor(r[t_col], f'CSV baris {i} waktu'), 'debit': _nomor(r[q_col], f'CSV baris {i} debit')})
    if not 3 <= len(hasil) <= 30:
        raise InputError('CSV harus berisi 3–30 titik pengamatan.', 'csv')
    return hasil


def _seri(nama: str, x: Any, y: Any, warna: str, titik: bool = False) -> dict:
    return {'nama': nama, 'warna': warna, 'titik': titik, 'data': [[float(a), float(b)] for a,b in zip(x,y) if math.isfinite(float(a)) and math.isfinite(float(b))]}


def analisis(payload: Any) -> dict[str, Any]:
    if isinstance(payload,dict) and payload.get('mode') is not None and (
        not isinstance(payload['mode'],str) or payload['mode'] not in {'tangki','umum'}
    ):
        raise InputError('Mode studi tidak dikenal.','mode')
    if isinstance(payload,dict) and payload.get('mode') == 'umum':
        from web.studi import analisis_umum
        return analisis_umum(payload)
    s = validasi(payload)
    x, y, p, model = s['x'], s['y'], s['parameter'], s['model']
    lo, hi = float(x[0]), float(x[-1])
    grid = np.linspace(lo, hi, 181)
    target, evaluasi = p['target'], p['evaluasi']
    f, df = lambda t: float(model(t)-target), np.polyder(model)
    anti = np.polyint(model)
    volume = float(anti(hi)-anti(lo))
    kandidat = []
    pol = np.trim_zeros(np.array([*s['koef'][:2], s['koef'][2]-target]), 'f')
    if len(pol) > 1:
        kandidat = sorted({float(r.real) for r in np.roots(pol) if abs(r.imag) < 1e-9 and lo-1e-10 <= r.real <= hi+1e-10})
    hasil, grafik, catatan, akar = [], [], [], {}

    def tambah(metode: str, nilai: Any, pembanding: Any, satuan: str, keterangan: str,
               iterasi: Any = None, pias: Any = None, galat: dict | None = None,
               status: str = 'Selesai', pesan: str = '') -> None:
        error = galat or (hitung_galat(pembanding, nilai) if isinstance(nilai,(float,int)) and pembanding is not None else {})
        hasil.append({'metode': metode, 'input': keterangan, 'hasil': nilai, 'pembanding': pembanding,
                      'satuan': satuan, 'iterasi': iterasi, 'pias': pias, 'status': status, 'pesan': pesan,
                      'galat_mutlak': error.get('galat_mutlak'), 'galat_persen': error.get('galat_persen')})

    def chart(id: str, judul: str, xlabel: str, ylabel: str, series: list, narasi: str,
              xlog: bool = False, ylog: bool = False, area: bool = False) -> None:
        grafik.append({'id': id, 'judul': judul, 'xlabel': xlabel, 'ylabel': ylabel,
                       'series': series, 'narasi': narasi, 'xlog': xlog, 'ylog': ylog, 'area': area})

    for nama in ['Bisection', 'Newton-Raphson']:
        try:
            r = (bisection(f,p['batas_bawah'],p['batas_atas'],p['toleransi'],p['maksimum_iterasi']) if nama=='Bisection'
                 else newton_raphson(f,df,p['tebakan_awal'],p['toleransi'],p['maksimum_iterasi']))
            if not lo-1e-9 <= r['akar'] <= hi+1e-9:
                raise ValueError('Akar iterasi berada di luar rentang pengamatan; hasil tidak digunakan untuk prediksi.')
            acuan = min(kandidat, key=lambda t:abs(t-r['akar'])) if kandidat else None
            tambah(nama,r['akar'],acuan,'menit',f"Target {target:g} L/menit; interval [{p['batas_bawah']:g},{p['batas_atas']:g}]; x0={p['tebakan_awal']:g}; tol={p['toleransi']:g}",
                   iterasi=r['iterasi'],status='Konvergen' if r['konvergen'] else 'Belum konvergen',pesan=r['alasan'])
            akar[nama] = r
        except (ValueError, ZeroDivisionError, OverflowError) as exc:
            tambah(nama,None,None,'menit',f'Target {target:g} L/menit',status='Tidak tersedia',pesan=str(exc))
    solusi = s['koef']
    residual = float(np.linalg.norm(s['A']@solusi-s['b']))
    tambah('Eliminasi Gauss',solusi.tolist(),np.linalg.solve(s['A'],s['b']).tolist(),'koefisien [a,b,c]',
           f"Kalibrasi pada t={s['kalibrasi_waktu'].tolist()}",galat={'galat_mutlak':residual},pesan='Galat yang ditampilkan adalah norma residual ||Ax−b||₂ (L/menit).')
    interp_grid = None
    try:
        interp = float(interpolasi_lagrange(x,y,evaluasi))
        interp_grid = interpolasi_lagrange(x,y,grid)
        tambah('Interpolasi Lagrange',interp,float(model(evaluasi)),'L/menit',f'{len(x)} titik; t={evaluasi:g} menit',pesan='Pembanding: model kalibrasi, bukan pengukuran independen.')
    except (ValueError, FloatingPointError, OverflowError) as exc:
        tambah('Interpolasi Lagrange',None,None,'L/menit',f'{len(x)} titik',status='Tidak tersedia',pesan=str(exc))
    reg = None
    try:
        reg = regresi_polinomial(x,y,p['derajat'])
        tambah('Regresi polinomial',float(reg['model'](evaluasi)),float(model(evaluasi)),'L/menit',f"Derajat {p['derajat']}; t={evaluasi:g} menit",pesan='R² mengukur kecocokan data, bukan validasi prediksi di luar sampel.')
    except (ValueError, np.linalg.LinAlgError, FloatingPointError) as exc:
        tambah('Regresi polinomial',None,None,'L/menit',f"Derajat {p['derajat']}",status='Tidak tersedia',pesan=str(exc))
    trap = trapezoidal(model,lo,hi,p['pias'])
    simp = simpson_13(model,lo,hi,p['pias'])
    tambah('Trapezoidal',trap['hasil'],volume,'liter',f'Integral [{lo:g},{hi:g}] menit',pias=p['pias'])
    tambah('Simpson 1/3',simp['hasil'],volume,'liter',f'Integral [{lo:g},{hi:g}] menit',pias=p['pias'])
    a,b,c = (float(v) for v in solusi)
    teks_model = f'Q(t) = ({a:.8g})t² + ({b:.8g})t + ({c:.8g})'
    titik_pemeriksaan = [lo,hi] + ([-b/(2*a)] if a and lo < -b/(2*a) < hi else [])
    if min(float(model(t)) for t in titik_pemeriksaan) < -1e-9:
        catatan.append('Model kalibrasi menjadi negatif pada sebagian rentang. Integral yang ditampilkan adalah integral matematis, bukan volume pengisian fisik yang tervalidasi. Pilih ulang titik kalibrasi atau periksa data.')
    if not kandidat:
        catatan.append('Target debit tidak memiliki akar tunggal yang dapat dijadikan pembanding pada rentang ini. Hasil metode akar ditampilkan sesuai statusnya; metode lain tetap dihitung.')
    elif len(kandidat)>1:
        catatan.append(f'Model memiliki {len(kandidat)} waktu pencapaian target: {kandidat}. Tiap metode dibandingkan dengan akar terdekat; sesuaikan interval bila ingin memilih salah satunya.')
    chart('debit','Pertumbuhan debit','Waktu (menit)','Debit (L/menit)',
          [_seri('Model kalibrasi',grid,model(grid),'#187b94'),_seri('Data input',x,y,'#df8b28',True),_seri('Target debit',[lo,hi],[target,target],'#9b6bb1')],
          f'Model dibentuk dari tiga titik kalibrasi pilihan Anda. Data terdiri dari {len(x)} pengamatan pada {lo:g}–{hi:g} menit. Target debit {target:g} L/menit.',area=False)
    chart('volume','Perkembangan volume pengisian','Waktu (menit)','Volume sejak awal (liter)',
          [_seri('Volume model',grid,anti(grid)-anti(lo),'#168a74')],
          f'Kurva menunjukkan integral debit sejak t={lo:g}. Total integral model pada t={hi:g} adalah {volume:.9g} liter. Luas/volume mengikuti koefisien kalibrasi data Anda.',area=True)
    series = []
    for i,(nama,r) in enumerate(akar.items()):
        h=r['riwayat']; col=3 if nama=='Bisection' else 4
        acuan=min(kandidat,key=lambda t:abs(t-r['akar'])) if kandidat else None
        if acuan is not None:
            series.append(_seri(nama,h[:,0] if len(h) else [0],np.maximum(abs(h[:,col]-acuan),1e-16) if len(h) else [1e-16],['#187b94','#e58c29'][i]))
    chart('konvergensi','Perkembangan galat akar','Iterasi','Galat mutlak (menit)',series,
          'Setiap titik berasal dari riwayat iterasi aktual. Galat dibandingkan dengan akar analitik model terdekat; batas tampilan galat 1e−16. Hasil yang belum konvergen tetap diberi status.',ylog=True)
    chart('gauss','Pemeriksaan model kalibrasi','Titik kalibrasi (menit)','Debit (L/menit)',
          [_seri('Debit kalibrasi',s['kalibrasi_waktu'],s['b'],'#df8b28',True),_seri('Hasil Ax',s['kalibrasi_waktu'],s['A']@solusi,'#187b94',True)],
          f'Koefisien [a,b,c] = {solusi.tolist()}. Norma residual sebesar {residual:.6g} L/menit memeriksa pemenuhan persamaan kalibrasi, bukan validasi lapangan.')
    if interp_grid is not None:
        chart('interpolasi','Interpolasi debit','Waktu (menit)','Debit (L/menit)',
              [_seri('Lagrange',grid,interp_grid,'#187b94'),_seri('Data input',x,y,'#df8b28',True),_seri('Model kalibrasi',grid,model(grid),'#899cac')],
              f'Interpolasi menggunakan seluruh {len(x)} titik. Pada t={evaluasi:g}, debit interpolasi {hasil[3]["hasil"]:.9g} L/menit; pembanding model {float(model(evaluasi)):.9g} L/menit.')
    if reg is not None:
        chart('regresi','Kecenderungan data dan regresi','Waktu (menit)','Debit (L/menit)',
              [_seri('Regresi',grid,reg['model'](grid),'#187b94'),_seri('Data input',x,y,'#df8b28',True),_seri('Model kalibrasi',grid,model(grid),'#899cac')],
              f"Regresi derajat {p['derajat']} menghasilkan koefisien {reg['koefisien'].tolist()}. R²={format(reg['r2'], '.9g') if math.isfinite(reg['r2']) else 'tidak terdefinisi (data konstan)'}; nilai ini tidak membuktikan ketepatan prediksi di luar rentang.")
    variasi = []
    for n in sorted({2,4,10,20,100,p['pias']}):
        tr,si=trapezoidal(model,lo,hi,n),simpson_13(model,lo,hi,n)
        variasi.append({'pias':n,'trapezoidal':tr['hasil'],'simpson':si['hasil'],'galat_trapezoidal':abs(tr['hasil']-volume),'galat_simpson':abs(si['hasil']-volume)})
    chart('pias','Perubahan galat integrasi','Jumlah pias','Galat mutlak (liter)',
          [_seri('Trapezoidal',[r['pias'] for r in variasi],[max(r['galat_trapezoidal'],1e-16) for r in variasi],'#187b94'),
           _seri('Simpson 1/3',[r['pias'] for r in variasi],[max(r['galat_simpson'],1e-16) for r in variasi],'#e58c29')],
          'Eksperimen menghitung ulang integral pada jumlah pias yang berbeda. Pada model kuadratik, Trapezoidal berorde 1/n² dan Simpson eksak secara matematis; pembulatan float tetap dapat muncul.',xlog=True,ylog=True)
    def percobaan(nama: str, tol: float, maksimum: int) -> dict:
        hitung = {'f':0, 'df':0}
        def f_uji(t: float) -> float:
            hitung['f'] += 1
            return f(t)
        def df_uji(t: float) -> float:
            hitung['df'] += 1
            return float(df(t))
        try:
            r=(bisection(f_uji,p['batas_bawah'],p['batas_atas'],tol,maksimum) if nama=='Bisection'
               else newton_raphson(f_uji,df_uji,p['tebakan_awal'],tol,maksimum))
            if not lo-1e-9 <= r['akar'] <= hi+1e-9:
                raise ValueError('Akar di luar rentang pengamatan.')
            acuan=min(kandidat,key=lambda t:abs(t-r['akar'])) if kandidat else None
            return {'metode':nama,'toleransi':tol,'batas_iterasi':maksimum,'akar':r['akar'],'iterasi':r['iterasi'],
                    'galat_mutlak':abs(r['akar']-acuan) if acuan is not None else None,
                    'evaluasi_f':hitung['f'],'evaluasi_df':hitung['df'],
                    'status':'Konvergen' if r['konvergen'] else 'Belum konvergen','pesan':r['alasan']}
        except (ValueError,ZeroDivisionError,OverflowError) as exc:
            return {'metode':nama,'toleransi':tol,'batas_iterasi':maksimum,'akar':None,'iterasi':None,'galat_mutlak':None,
                    'evaluasi_f':hitung['f'],'evaluasi_df':hitung['df'],'status':'Tidak tersedia','pesan':str(exc)}
    eksperimen=[percobaan(nama,tol,p['maksimum_iterasi'])
                for tol in sorted({1e-2,1e-4,1e-6,1e-8,1e-10,p['toleransi']},reverse=True)
                for nama in ['Bisection','Newton-Raphson']]
    eksperimen_iterasi=[percobaan(nama,p['toleransi'],maksimum)
                        for maksimum in sorted({1,2,3,5,10,20,40,80,p['maksimum_iterasi']})
                        for nama in ['Bisection','Newton-Raphson']]
    series=[]
    for i,nama in enumerate(['Bisection','Newton-Raphson']):
        rows=[r for r in eksperimen if r['metode']==nama and r['galat_mutlak'] is not None]
        series.append(_seri(nama,[r['toleransi'] for r in rows],[max(r['galat_mutlak'],1e-16) for r in rows],['#187b94','#e58c29'][i]))
    chart('toleransi','Akurasi terhadap toleransi','Toleransi','Galat mutlak (menit)',series,
          'Setiap titik dihitung ulang dengan data dan parameter aktif. Toleransi mengubah syarat berhenti; kecepatan dibandingkan melalui jumlah iterasi, bukan waktu CPU.',xlog=True,ylog=True)
    series=[]
    for i,nama in enumerate(['Bisection','Newton-Raphson']):
        rows=[r for r in eksperimen_iterasi if r['metode']==nama and r['galat_mutlak'] is not None]
        series.append(_seri(nama,[r['batas_iterasi'] for r in rows],[max(r['galat_mutlak'],1e-16) for r in rows],['#187b94','#e58c29'][i]))
    belum=[r for r in eksperimen_iterasi if r['status']=='Belum konvergen' and r['galat_mutlak'] is not None]
    series.append(_seri('Belum konvergen',[r['batas_iterasi'] for r in belum],[max(r['galat_mutlak'],1e-16) for r in belum],'#c5494b',True))
    chart('batas_iterasi','Pengaruh batas iterasi','Maksimum iterasi','Galat mutlak (menit)',series,
          'Setiap percobaan memakai toleransi aktif. Iterasi aktual dapat berhenti lebih awal; titik merah menandai pendekatan yang belum konvergen.',xlog=True,ylog=True)
    chart('integrasi','Area debit dan pias trapesium','Waktu (menit)','Debit (L/menit)',
          [_seri('Pias trapesium',trap['x'],trap['y'],'#62a5b7'),_seri('Model debit',grid,model(grid),'#187b94')],
          f"Luas di bawah kurva pada {lo:g}–{hi:g} menit menyatakan integral debit. Dengan {p['pias']} pias, Trapezoidal menghasilkan {trap['hasil']:.9g} liter dan Simpson 1/3 {simp['hasil']:.9g} liter.",area=True)
    validasi_data=[{'pemeriksaan':'Data pengamatan','hasil':f'{len(x)} waktu unik, seluruh angka hingga dan debit nonnegatif.','status':'LULUS'},
                   {'pemeriksaan':'Kalibrasi Gauss','hasil':f'Residual ||Ax−b||₂={residual:.6g} L/menit.','status':'LULUS' if np.allclose(s['A']@solusi,s['b'],rtol=1e-8,atol=1e-8) else 'PERIKSA'},
                   {'pemeriksaan':'Interpolasi pada titik input','hasil':'Polinomial dibandingkan kembali dengan debit input.','status':'LULUS' if interp_grid is not None and np.allclose(interpolasi_lagrange(x,y,x),y,rtol=1e-6,atol=1e-6) else 'PERIKSA'},
                   {'pemeriksaan':'Simpson dan integral analitik','hasil':f"Galat {abs(simp['hasil']-volume):.6g} liter.",'status':'LULUS' if math.isclose(simp['hasil'],volume,rel_tol=1e-9,abs_tol=1e-8) else 'PERIKSA'}]
    for nama in ['Bisection','Newton-Raphson']:
        r=next(r for r in hasil if r['metode']==nama)
        validasi_data.append({'pemeriksaan':f'Konvergensi {nama}','hasil':r['pesan'],'status':'LULUS' if r['status']=='Konvergen' else 'PERIKSA'})
    perbandingan=[
        {'metode':'Bisection','kelebihan':'Andal untuk fungsi kontinu dengan interval pengapit akar.','keterbatasan':'Memerlukan perubahan tanda/akar ujung; konvergensi linear.','kaitan':hasil[0]['status']},
        {'metode':'Newton-Raphson','kelebihan':'Dapat berkonvergensi cepat dekat akar sederhana.','keterbatasan':'Bergantung tebakan awal dan turunan; dapat stagnan atau menuju akar lain.','kaitan':hasil[1]['status']},
        {'metode':'Eliminasi Gauss','kelebihan':'Menyelesaikan koefisien model secara langsung dengan pivoting.','keterbatasan':'Matriks hampir singular dapat memperbesar galat.','kaitan':f'Residual {residual:.6g}'},
        {'metode':'Lagrange','kelebihan':'Melewati titik input.','keterbatasan':'Titik harus unik; derajat tinggi sensitif/osilatif.','kaitan':hasil[3]['status']},
        {'metode':'Regresi','kelebihan':'Merangkum kecenderungan seluruh data.','keterbatasan':'R² tinggi tidak menjamin prediksi di luar sampel.','kaitan':hasil[4]['status']},
        {'metode':'Trapezoidal','kelebihan':'Sederhana dan tidak memerlukan turunan.','keterbatasan':'Galat global O(h²) untuk fungsi mulus.','kaitan':f"{trap['hasil']:.9g} liter"},
        {'metode':'Simpson 1/3','kelebihan':'Eksak secara matematis untuk polinomial hingga derajat tiga.','keterbatasan':'Pias genap/seragam; galat pembulatan tetap ada.','kaitan':f"{simp['hasil']:.9g} liter"},
    ]
    return bersihkan_json({'judul':s['judul'],'model':teks_model,'koefisien':solusi,'rentang':[lo,hi],
          'parameter':p,'pengamatan':[{'waktu':float(t),'debit':float(q),'kalibrasi':float(t) in s['kalibrasi_waktu']} for t,q in zip(x,y)],
          'hasil':hasil,'grafik':grafik,'variasi_pias':variasi,'eksperimen_toleransi':eksperimen,'eksperimen_iterasi':eksperimen_iterasi,'validasi':validasi_data,
          'perbandingan':perbandingan,'peringatan':catatan,'regresi':{'koefisien':reg['koefisien'],'r2':reg['r2']} if reg else None,
          'volume':volume,'sumber':'Data input pengguna pada sesi ini; pembanding berasal dari model kalibrasi.'})
