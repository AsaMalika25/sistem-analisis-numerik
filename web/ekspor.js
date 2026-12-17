'use strict';
const TangkiExport = (() => {
  function csv(rows) {
    if (!Array.isArray(rows) || !rows.length) return '';
    const keys = [...new Set(rows.flatMap(r => Object.keys(r)))];
    const quote = value => '"' + String(value === null || value === undefined ? '' : typeof value === 'object' ? JSON.stringify(value) : value).replaceAll('"', '""') + '"';
    return '\ufeff' + [keys.map(quote).join(','), ...rows.map(r => keys.map(k => quote(r[k])).join(','))].join('\r\n');
  }
  function rows(result, key) {
    if (key !== 'semua') {
      if (!Array.isArray(result[key])) throw new Error('Tabel ekspor tidak ditemukan.');
      if(result.mode==='umum'){
        return result[key].map(r=>key==='pengamatan'?{
          studi:result.judul,x:r.waktu,y:r.debit,kalibrasi:r.kalibrasi,...result.identitas
        }:{studi:result.judul,...r});
      }
      return result[key];
    }
    const names = ['pengamatan', 'hasil', 'validasi', 'variasi_pias', 'eksperimen_toleransi', 'eksperimen_iterasi', 'perbandingan'];
    return [...names.flatMap(name => rows(result,name).map(r => ({
      tabel: name, ...r
    }
    ))), {
      tabel: 'parameter', studi:result.judul, ...result.parameter
    }, {
      tabel:'identitas',studi:result.judul,mode:result.mode||'tangki',...result.identitas
    }
    ];
  }
  return {
    csv, rows
  }
  ;
}
)();
if (typeof module !== 'undefined' && module.exports) module.exports = TangkiExport;
