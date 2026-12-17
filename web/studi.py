"""Adapter studi umum CLI ke tabel dan seri grafik antarmuka browser."""
from __future__ import annotations

from typing import Any

import numpy as np

from akar_spl import bisection, newton_raphson
from integrasi_galat import trapezoidal, simpson_13
from kurva_visual import interpolasi_lagrange
from studi_kasus import StudiUmum, buat_studi_umum, hitung_studi_umum, bersihkan_json
from web.analisis import InputError, _nomor, _bulat, _seri


def ke_payload(studi: StudiUmum) -> dict[str, Any]:
    p = studi.konfigurasi
    return {"mode": "umum", "judul": p["nama"],
            "identitas": {k: p[k] for k in ("label_x", "satuan_x", "label_y", "satuan_y", "satuan_integral")},
            "pengamatan": [{"waktu": x, "debit": y} for x,y in zip(p["x"],p["y"])],
            "parameter": {**{k:p[k] for k in ("target","evaluasi","batas_bawah","batas_atas","tebakan_awal",
                                                   "toleransi","maksimum_iterasi","pias","kalibrasi","derajat_model")},
                          "derajat": p["derajat_regresi"]}}


def dari_payload(payload: dict) -> StudiUmum:
    try:
        meta = payload.get("identitas", {})
        param = payload.get("parameter", {})
        rows = payload.get("pengamatan")
        if not isinstance(meta,dict) or not isinstance(param,dict) or not isinstance(rows,list):
            raise ValueError("Identitas, parameter, atau tabel pengamatan tidak valid.")
        data = {**meta, "nama":payload.get("judul","Studi kasus"),
                "x":[_nomor(r.get("waktu"),"x") for r in rows],
                "y":[_nomor(r.get("debit"),"y") for r in rows]}
        for k in ("target","evaluasi","batas_bawah","batas_atas","tebakan_awal","toleransi"):
            if k in param:
                data[k] = _nomor(param[k],k)
        for k,minimum,maksimum in [("maksimum_iterasi",1,1000),("pias",2,10000),("derajat_model",0,5)]:
            if k in param:
                data[k] = _bulat(param[k],k,minimum,maksimum)
        if "derajat" in param:
            data["derajat_regresi"] = _bulat(param["derajat"],"derajat",0,8)
        if "kalibrasi" in param:
            if not isinstance(param["kalibrasi"],list):
                raise ValueError("Kalibrasi harus berupa daftar indeks.")
            data["kalibrasi"] = [_bulat(i,"kalibrasi",0,29) for i in param["kalibrasi"]]
        return buat_studi_umum(data)
    except (ValueError,TypeError,AttributeError,OverflowError,np.linalg.LinAlgError) as exc:
        raise InputError(str(exc),"studi") from exc


def analisis_umum(payload: dict) -> dict:
    s = dari_payload(payload)
    laporan,detail = hitung_studi_umum(s)
    p,hasil = s.konfigurasi,laporan["hasil"]
    x,y = s.x,s.y
    lo,hi = float(min(x)),float(max(x))
    sx,sy,si = p["satuan_x"],p["satuan_y"],p["satuan_integral"]
    lx,ly = f"{p['label_x']} ({sx})",f"{p['label_y']} ({sy})"
    grid = np.linspace(lo,hi,181)
    z = (grid-s.pusat)/s.skala
    anti = np.polyint(s.model_z)
    volume = s.integral(lo,hi)
    grafik = []
    def chart(id: str,judul: str,xlabel: str,ylabel: str,series: list,narasi: str,**extra: Any) -> None:
        grafik.append({"id":id,"judul":judul,"xlabel":xlabel,"ylabel":ylabel,"series":series,"narasi":narasi,**extra})
    chart("debit",p["label_y"]+" dan model",lx,ly,
          [_seri("Model kalibrasi",grid,s.model(grid),"#187b94"),_seri("Data input",x,y,"#df8b28",True),
           _seri("Target",[lo,hi],[p["target"]]*2,"#9b6bb1")],
          f"{p['nama']}: {len(x)} pengamatan; model derajat {p['derajat_model']}, target {p['target']:g} {sy}.")
    chart("volume","Perkembangan integral model",lx,f"Integral ({si})",
          [_seri("Integral sejak awal",grid,s.skala*(anti(z)-anti((lo-s.pusat)/s.skala)),"#168a74")],
          f"Integral bertanda pada [{lo:g}, {hi:g}] adalah {volume:.9g} {si}. Interpretasikan sebagai integral besaran kasus, bukan otomatis volume air.",area=True)
    series = []
    for nomor,warna in [("1","#187b94"),("2","#e58c29")]:
        if nomor in detail and hasil[int(nomor)-1]["pembanding"] is not None:
            h = detail[nomor]["riwayat"]
            ref = hasil[int(nomor)-1]["pembanding"]
            series.append(_seri(hasil[int(nomor)-1]["metode"],h[:,0] if len(h) else [0],
                                np.maximum(abs(h[:,3 if nomor=="1" else 4]-ref),1e-16) if len(h) else [1e-16],warna))
    chart("konvergensi","Perkembangan galat akar","Iterasi",f"Galat mutlak ({sx})",series,
          "Riwayat iterasi aktual dibandingkan dengan akar model dari NumPy. Lantai tampilan galat 1e−16.",ylog=True)
    tc = x[p["kalibrasi"]]
    chart("gauss","Pemeriksaan kalibrasi Gauss",lx,ly,
          [_seri("Data kalibrasi",tc,s.b,"#df8b28",True),_seri("Hasil Ax",tc,s.A@s.koefisien,"#187b94",True)],
          hasil[2]["pesan"])
    if hasil[3]["hasil"] is not None:
        try:
            chart("interpolasi", "Interpolasi "+p["label_y"],lx,ly,
                  [_seri("Lagrange",grid,interpolasi_lagrange(x,y,grid),"#187b94"),_seri("Data input",x,y,"#df8b28",True)],
                  f"Pada x={p['evaluasi']:g} {sx}, interpolasi menghasilkan {hasil[3]['hasil']:.9g} {sy}. Pembanding adalah model kalibrasi.")
        except (ValueError,FloatingPointError,OverflowError):
            pass
    reg = detail.get("5")
    if reg:
        chart("regresi","Regresi "+p["label_y"],lx,ly,
              [_seri("Regresi",grid,reg["model"](z),"#187b94"),_seri("Data input",x,y,"#df8b28",True)],hasil[4]["pesan"])
    variasi = []
    for n in sorted({2,4,10,20,100,p["pias"]}):
        tr,sp = trapezoidal(s.model,lo,hi,n),simpson_13(s.model,lo,hi,n)
        variasi.append({"pias":n,"trapezoidal":tr["hasil"],"simpson":sp["hasil"],
                        "galat_trapezoidal":abs(tr["hasil"]-volume),"galat_simpson":abs(sp["hasil"]-volume)})
    chart("pias","Perubahan galat integrasi","Jumlah pias",f"Galat mutlak ({si})",
          [_seri(nama,[v["pias"] for v in variasi],[max(v[k],1e-16) for v in variasi],warna)
           for nama,k,warna in [("Trapezoidal","galat_trapezoidal","#187b94"),("Simpson 1/3","galat_simpson","#e58c29")]],
          "Setiap integral dihitung ulang pada jumlah pias yang berbeda, terhadap antiturunan model kalibrasi.",xlog=True,ylog=True)
    kandidat = s.akar_pembanding()
    def eksperimen(nama: str,tol: float,maksimum: int) -> dict:
        panggilan = {"f":0,"df":0}
        def f(t: float) -> float:
            panggilan["f"] += 1
            return float(s.model(t)-p["target"])
        def df(t: float) -> float:
            panggilan["df"] += 1
            return s.turunan(t)
        row = {"metode":nama,"toleransi":tol,"batas_iterasi":maksimum,"akar":None,"iterasi":None,"galat_mutlak":None}
        try:
            r = (bisection(f,p["batas_bawah"],p["batas_atas"],tol,maksimum) if nama=="Bisection" else
                 newton_raphson(f,df,p["tebakan_awal"],tol,maksimum))
            if not lo <= r["akar"] <= hi:
                raise ValueError("Akar berada di luar rentang pengamatan.")
            ref = min(kandidat,key=lambda v:abs(v-r["akar"])) if kandidat else None
            row.update(akar=r["akar"],iterasi=r["iterasi"],galat_mutlak=abs(ref-r["akar"]) if ref is not None else None,
                       status="Konvergen" if r["konvergen"] else "Belum konvergen",pesan=r["alasan"])
        except (ValueError,ZeroDivisionError,FloatingPointError,OverflowError) as exc:
            row.update(status="Tidak tersedia",pesan=str(exc))
        return {**row,"evaluasi_f":panggilan["f"],"evaluasi_df":panggilan["df"]}
    tols = sorted({1e-2,1e-4,1e-6,1e-8,1e-10,p["toleransi"]},reverse=True)
    batas = sorted({1,2,3,5,10,20,40,80,p["maksimum_iterasi"]})
    toleransi = [eksperimen(n,t,p["maksimum_iterasi"]) for t in tols for n in ("Bisection","Newton-Raphson")]
    iterasi = [eksperimen(n,p["toleransi"],b) for b in batas for n in ("Bisection","Newton-Raphson")]
    for id,judul,key,rows,xlabel in [("toleransi","Akurasi terhadap toleransi","toleransi",toleransi,"Toleransi"),
                                     ("batas_iterasi","Pengaruh batas iterasi","batas_iterasi",iterasi,"Maksimum iterasi")]:
        series = []
        for nama,warna in [("Bisection","#187b94"),("Newton-Raphson","#e58c29")]:
            rs = [r for r in rows if r["metode"]==nama and r["galat_mutlak"] is not None]
            series.append(_seri(nama,[r[key] for r in rs],[max(r["galat_mutlak"],1e-16) for r in rs],warna))
        chart(id,judul,xlabel,f"Galat mutlak ({sx})",series,"Percobaan dihitung ulang dengan studi dan parameter aktif; status konvergensi tercantum pada tabel.",xlog=True,ylog=True)
    tr = detail["6"]
    chart("integrasi","Area dan pias integral",lx,ly,
          [_seri("Pias trapesium",tr["x"],tr["y"],"#62a5b7"),_seri("Model",grid,s.model(grid),"#187b94")],
          f"Dengan {p['pias']} pias, Trapezoidal {hasil[5]['hasil']:.9g} {si}; Simpson {hasil[6]['hasil']:.9g} {si}.",area=True)
    for row in hasil:
        row["input"] = f"{p['nama']}; target={p['target']:g} {sy}; evaluasi={p['evaluasi']:g} {sx}; {len(x)} titik"
    validasi = [{"pemeriksaan":"Data pengamatan","hasil":f"{len(x)} titik x unik dan angka hingga; y bertanda didukung.","status":"LULUS"},
                {"pemeriksaan":"Kalibrasi Gauss","hasil":hasil[2]["pesan"],"status":"LULUS" if np.allclose(s.A@s.koefisien,s.b) else "PERIKSA"}]
    for row in hasil[:2]:
        validasi.append({"pemeriksaan":row["metode"],"hasil":row["pesan"],"status":"LULUS" if row["status"]=="Konvergen" else "PERIKSA"})
    perbandingan = []
    kelebihan = ["Tidak memerlukan turunan.","Dapat berkonvergensi cepat dekat akar sederhana.","Menentukan koefisien dengan pivoting.",
                 "Melewati titik input.","Merangkum seluruh pengamatan.","Aturan integral sederhana.","Eksak secara matematis hingga derajat tiga."]
    batasan = ["Memerlukan interval pengapit akar dan kontinuitas.","Bergantung tebakan awal dan turunan.","Kalibrasi hampir singular dapat tidak stabil.",
               "Derajat tinggi dapat berosilasi.","R² tinggi tidak menjamin prediksi di luar sampel.","Galat global O(h²) untuk fungsi mulus.","Memerlukan pias genap/seragam; pembulatan tetap ada."]
    for row,a,b in zip(hasil,kelebihan,batasan):
        perbandingan.append({"metode":row["metode"],"kelebihan":a,"keterbatasan":b,"kaitan":row["status"]})
    urut = np.argsort(x)
    return bersihkan_json({"mode":"umum","identitas":ke_payload(s)["identitas"],"judul":s.nama,"parameter":ke_payload(s)["parameter"],
        "pengamatan":[{"waktu":float(x[i]),"debit":float(y[i]),"kalibrasi":int(i) in p["kalibrasi"]} for i in urut],
        "rentang":[lo,hi],"model":f"y(z) = {s.koefisien.tolist()} (koefisien pangkat tertinggi dahulu); z=(x−{s.pusat:g})/{s.skala:g}",
        "koefisien":s.koefisien,"hasil":hasil,"grafik":grafik,"volume":volume,"variasi_pias":variasi,
        "eksperimen_toleransi":toleransi,"eksperimen_iterasi":iterasi,"validasi":validasi,"perbandingan":perbandingan,
        "peringatan":["Integral bertanda memakai satuan y × x; makna fisik mengikuti studi kasus. Pembanding berasal dari model, bukan data lapangan independen."],
        "sumber":f"Studi kasus {s.nama}; data dan parameter aktif pengguna.",
        "regresi":{"koefisien":reg["koefisien"],"r2":reg["r2"]} if reg else None})
