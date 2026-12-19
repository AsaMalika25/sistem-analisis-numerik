'use strict';
const $ = id => document.getElementById(id);
const NS = 'http://www.w3.org/2000/svg';
const fields = ['target','evaluasi','batas_bawah','batas_atas','tebakan_awal','toleransi','maksimum_iterasi','pias','derajat','derajat_model'];
const identityFields = ['label_x','satuan_x','label_y','satuan_y','satuan_integral'];
const state = {
  result:null,dirty:true,busy:false,request:0,abort:null,charts:[],progress:0,playing:false,raf:0,last:0,source:'Belum ada studi',activeRevision:null,pendingStudy:null,pollBusy:false,pollRequest:0
}
;
const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
const fmt = v => v === null || v === undefined || (typeof v === 'number' && !Number.isFinite(v)) ? '—' : Array.isArray(v) ? '['+v.map(fmt).join('; ')+']' : typeof v === 'number' ? new Intl.NumberFormat('id-ID',{
  maximumSignificantDigits:10
}
).format(v) : String(v);
const axisNum = v => Math.abs(v)>0 && (Math.abs(v)<.001 || Math.abs(v)>=1e6) ? v.toExponential(1).replace('.0e','e') : Number(v.toPrecision(4)).toLocaleString('id-ID');
const num = v => String(v).trim()===''?NaN:Number(String(v).trim().replace(',','.'));
function node(tag,text,cls){
  const n=document.createElement(tag);
  if(text!==undefined)n.textContent=text;
  if(cls)n.className=cls;
  return n;
}
function svgNode(tag,attrs={
}
,text){
  const n=document.createElementNS(NS,tag);
  Object.entries(attrs).forEach(([k,v])=>n.setAttribute(k,String(v)));
  if(text!==undefined)n.textContent=text;
  return n;
}
function error(text){
  $('form-error').textContent=text;
  $('form-error').hidden=!text;
}
function setExports(){
  document.querySelectorAll('[data-export]').forEach(b=>b.disabled=!state.result||state.dirty||state.busy);
}
function markDirty(){
  state.dirty=true;
  state.request++;
  if(state.abort)state.abort.abort();
  state.busy=false;
  $('calculate').disabled=false;
  $('compute-status').className='';
  $('compute-status').textContent='Input berubah. Klik hitung untuk memperbarui.';
  $('source-hint').textContent=state.source='Data input Anda';
  $('dirty-banner').hidden=!state.result;
  $('results').classList.toggle('stale',!!state.result);
  setPlaying(false);
  setExports();
}
function observations(){
  return Array.from($('observation-rows').rows).map(r=>({
    waktu:r.querySelector('[data-field="waktu"]').value,debit:r.querySelector('[data-field="debit"]').value
  }
  ));
}
function identity(data=null){
  return data?data.identitas:Object.fromEntries(identityFields.map(k=>[k,$(k).value]));
}
function syncLabels(){
  const m=identity();
  $('identity-fields').hidden=false;
  $('model-degree-label').hidden=false;
  $('column-x').textContent=`${m.label_x} (${m.satuan_x})`;
  $('column-y').textContent=`${m.label_y} (${m.satuan_y})`;
  $('target-label').textContent=`Target ${m.label_y} (${m.satuan_y})`;
  $('evaluation-label').textContent=`${m.label_x} evaluasi (${m.satuan_x})`;
  $('lower-label').textContent=`Batas bawah akar (${m.satuan_x})`;
  $('upper-label').textContent=`Batas atas akar (${m.satuan_x})`;
  $('input-description').textContent='Masukkan 3–30 titik x unik. Nilai x/y dapat negatif. Model polinomial dibentuk dari titik kalibrasi pilihan Anda.';
  $('calibration-help').textContent='Jumlah titik kalibrasi = derajat model + 1. Interpolasi/regresi memakai seluruh data.';
  $('observation-rows').querySelectorAll('input').forEach(inp=>inp.setAttribute('aria-label',inp.dataset.field==='waktu'?m.label_x:m.label_y));
}
function calibration(reset=false){
  const rows=observations();
  const degree=num($('derajat_model').value);
  const count=Number.isInteger(degree)&&degree>=0&&degree<=5?degree+1:3;
  const oldValues=Array.from($('calibration-fields').querySelectorAll('select')).map(s=>s.value);
  $('calibration-fields').replaceChildren();
  for(let k=0;
  k<count;
  k++){
    const label=node('label','Titik kalibrasi '+(k+1)),select=node('select'),old=oldValues[k];
    select.id='cal-'+k;
    label.append(select);
    $('calibration-fields').append(label);
    select.addEventListener('change',markDirty);
    rows.forEach((r,i)=>{
      const o=node('option',`${i+1}: x=${r.waktu || '?'} · y=${r.debit || '?'}`);
      o.value=i;
      select.append(o);
    }
    );
    const selected=count===1?0:Math.round(k*(rows.length-1)/(count-1));
    select.value=(!reset&&old!==undefined&&old!==''&&Number(old)<rows.length)?old:String(selected);
  }
  document.querySelectorAll('.delete-row').forEach(b=>b.disabled=rows.length<=3);
  $('add-row').disabled=rows.length>=30;
}
function drawRows(rows){
  $('observation-rows').replaceChildren();
  rows.forEach((r,i)=>{
    const tr=node('tr');
    tr.append(node('td',String(i+1)));
    for(const key of ['waktu','debit']){
      const td=node('td'),inp=node('input');
      inp.value=r[key];
      inp.inputMode='decimal';
      inp.dataset.field=key;
      inp.setAttribute('aria-label',(key==='waktu'?'Waktu':'Debit')+' baris '+(i+1));
      inp.addEventListener('input',()=>{
        calibration();
        markDirty();
      }
      );
      td.append(inp);
      tr.append(td);
    }
    const td=node('td'),del=node('button','Hapus','delete-row');
    del.type='button';
    del.addEventListener('click',()=>{
      const data=observations();
      data.splice(i,1);
      drawRows(data);
      calibration(true);
      markDirty();
    }
    );
    td.append(del);
    tr.append(td);
    $('observation-rows').append(tr);
  }
  );
  calibration(true);
  syncLabels();
}
function autoParameters(){
  const rows=observations(),x=rows.map(r=>num(r.waktu)),q=rows.map(r=>num(r.debit));
  if(x.some(v=>!Number.isFinite(v))||q.some(v=>!Number.isFinite(v)))return error('Isi semua nilai x dan y dengan angka sebelum menyesuaikan parameter.');
  const lo=Math.min(...x),hi=Math.max(...x);
  $('batas_bawah').value=lo;
  $('batas_atas').value=hi;
  $('evaluasi').value=(lo+hi)/2;
  $('tebakan_awal').value=(lo+hi)/2;
  $('target').value=(Math.min(...q)+Math.max(...q))/2;
  $('derajat').value=Math.min(2,rows.length-1);
  calibration(true);
  error('');
  markDirty();
}
function populate(data,source){
  $('study-mode').value='umum';
  identityFields.forEach(k=>{if(data.identitas?.[k]!==undefined)$(k).value=data.identitas[k];});
  $('derajat_model').value=data.parameter?.derajat_model??2;
  $('analysis-title').value=data.judul||'Hasil dan Analisis Numerik';
  if(data.parameter){
    fields.forEach(k=>{
      if(data.parameter[k]!==undefined)$(k).value=data.parameter[k];
    }
    );
  }
  drawRows(data.pengamatan);
  if(data.parameter?.kalibrasi)data.parameter.kalibrasi.forEach((v,i)=>{if($('cal-'+i))$('cal-'+i).value=v;});
  syncLabels();
  markDirty();
  state.source=source;
  $('source-hint').textContent=source;
}
function blankStudy(){
  setPlaying(false);
  state.result=null;
  state.charts=[];
  state.pendingStudy=null;
  $('study-update').hidden=true;
  $('chart-grid').replaceChildren();
  $('results').hidden=true;
  $('empty-message').hidden=false;
  $('empty-message').textContent='Isi studi kasus dan data Anda, lalu klik Hitung dan perbarui hasil.';
  $('analysis-title').value='';
  identityFields.forEach(k=>$(k).value='');
  ['target','evaluasi','batas_bawah','batas_atas','tebakan_awal'].forEach(k=>$(k).value='');
  Object.entries({toleransi:1e-6,maksimum_iterasi:100,pias:10,derajat:2,derajat_model:2}).forEach(([k,v])=>$(k).value=v);
  drawRows(Array.from({length:3},()=>({waktu:'',debit:''})));
  $('page-title').textContent='Hasil dan Analisis Numerik';
  document.title='Hasil dan Analisis Numerik';
  $('page-subtitle').textContent='Masukkan studi kasus, nama besaran, satuan, dan pengamatan Anda.';
  $('summary-chips').replaceChildren();
  $('warnings').replaceChildren();
  markDirty();
  state.source='Belum ada studi';
  $('source-hint').textContent=state.source;
  error('');
}
function payload(){
  return {
    mode:$('study-mode').value,identitas:identity(),judul:$('analysis-title').value,pengamatan:observations(),parameter:Object.fromEntries([...fields.map(k=>[k,$(k).value]),['kalibrasi',Array.from($('calibration-fields').querySelectorAll('select')).map(s=>Number(s.value))]])
  }
  ;
}
async function jsonFetch(url,options={
}
){
  const r=await fetch(url,options);
  let data;
  try{
    data=await r.json();
  }
  catch{
    throw new Error('Respons server tidak dapat dibaca. Pastikan server Python masih berjalan.');
  }
  if(!r.ok)throw new Error(data.error||'Permintaan gagal.');
  return data;
}
async function calculate(){
  error('');
  if(state.abort)state.abort.abort();
  const id=++state.request;
  state.abort=new AbortController();
  state.busy=true;
  $('calculate').disabled=true;
  $('compute-status').className='loading';
  $('compute-status').textContent='Menghitung model, metode numerik, dan grafik…';
  setExports();
  try{
    const data=await jsonFetch('/api/analyze',{
      method:'POST',headers:{
        'Content-Type':'application/json'
      }
      ,body:JSON.stringify(payload()),signal:state.abort.signal
    }
    );
    if(id!==state.request)return;
    state.dirty=false;
    render(data);
    state.result=data;
    state.busy=false;
    try{
      localStorage.setItem('tangki-input-v1',JSON.stringify(payload()));
      localStorage.setItem('tangki-study-revision-v1',state.activeRevision||'');
    }
    catch{
    }
    $('dirty-banner').hidden=true;
    $('results').classList.remove('stale');
    $('compute-status').className='';
    $('compute-status').textContent='Hasil diperbarui sesuai data dan parameter saat ini.';
    setExports();
  }
  catch(e){
    if(e.name!=='AbortError'&&id===state.request){
      state.dirty=true;
      error(e.message);
      $('compute-status').className='';
      $('compute-status').textContent='Belum ada hasil baru. Periksa input di atas.';
    }
  }
  finally{
    if(id===state.request){
      state.busy=false;
      $('calculate').disabled=false;
      setExports();
    }
  }
}
function table(target,columns,rows){
  const wrap=node('div',undefined,'table-wrap'),t=node('table'),head=node('thead'),hr=node('tr');
  columns.forEach(c=>{
    const th=node('th',c[1]);
    th.scope='col';
    hr.append(th);
  }
  );
  head.append(hr);
  t.append(head);
  const body=node('tbody');
  rows.forEach(r=>{
    const tr=node('tr');
    columns.forEach(([k,label])=>{
      const td=node('td');
      if(k==='status'){
        const review=['PERIKSA','Belum konvergen'].includes(r[k]),bad=['Tidak tersedia','GAGAL'].includes(r[k]);
        td.append(node('span',fmt(r[k]),'status'+(bad?' error':review?' review':'')));
      }
      else td.textContent=fmt(r[k]);
      tr.append(td);
    }
    );
    body.append(tr);
  }
  );
  t.append(body);
  wrap.append(t);
  $(target).replaceChildren(wrap);
}
function render(r){
  const m=identity(r),sx=m.satuan_x,sy=m.satuan_y,si=m.satuan_integral;
  $('results').hidden=false;
  $('empty-message').hidden=true;
  $('page-title').textContent=r.judul;
  document.title=r.judul;
  $('page-category').textContent='KOMPUTASI NUMERIK · STUDI KASUS';
  $('page-subtitle').textContent=`Analisis ${m.label_y} terhadap ${m.label_x}: ${r.pengamatan.length} pengamatan pada rentang ${fmt(r.rentang[0])}–${fmt(r.rentang[1])} ${sx}, berdasarkan data dan parameter aktif Anda.`;
  $('summary-chips').replaceChildren(...[`${r.pengamatan.length} titik pengamatan`,`Target ${fmt(r.parameter.target)} ${sy}`,`Integral model ${fmt(r.volume)} ${si}`].map(t=>node('span',t)));
  $('result-intro').textContent=r.sumber;
  $('model-label').textContent=r.model+` · ${m.label_y} dalam ${sy}, ${m.label_x} dalam ${sx}`;
  $('warnings').replaceChildren(...r.peringatan.map(t=>node('p',t,'warning')));
  table('input-table',[['waktu',`${m.label_x} (${sx})`],['debit',`${m.label_y} (${sy})`],['pilihan','Kalibrasi model']],r.pengamatan.map(p=>({
    ...p,pilihan:p.kalibrasi?'Ya':'—'
  }
  )));
  table('parameter-table',[['parameter','Parameter'],['nilai','Nilai']],Object.entries(r.parameter).filter(([k])=>k!=='kalibrasi').map(([parameter,nilai])=>({
    parameter:parameter.replaceAll('_',' '),nilai
  }
  )));
  table('result-table',[['metode','Metode'],['input','Input'],['hasil','Hasil numerik'],['pembanding','Pembanding'],['galat_mutlak','Galat mutlak / residual'],['satuan','Satuan'],['iterasi','Iterasi'],['pias','Pias'],['status','Status'],['pesan','Keterangan']],r.hasil);
  table('validation-table',[['pemeriksaan','Pemeriksaan'],['hasil','Hasil aktual'],['status','Status']],r.validasi);
  table('tolerance-table',[['metode','Metode'],['toleransi','Toleransi'],['akar',`Akar (${sx})`],['galat_mutlak',`Galat mutlak (${sx})`],['iterasi','Iterasi'],['status','Status'],['pesan','Keterangan']],r.eksperimen_toleransi);
  table('iteration-table',[['metode','Metode'],['batas_iterasi','Batas iterasi'],['iterasi','Iterasi aktual'],['galat_mutlak',`Galat mutlak (${sx})`],['evaluasi_f','Evaluasi f'],['evaluasi_df','Evaluasi turunan'],['status','Status']],r.eksperimen_iterasi);
  table('integration-table',[['pias','Pias'],['trapezoidal',`Trapezoidal (${si})`],['simpson',`Simpson (${si})`],['galat_trapezoidal',`Galat Trapezoidal (${si})`],['galat_simpson',`Galat Simpson (${si})`]],r.variasi_pias);
  table('comparison-table',[['metode','Metode'],['kelebihan','Kelebihan'],['keterbatasan','Keterbatasan'],['kaitan','Hasil kasus aktif']],r.perbandingan);
  const a=r.hasil[0],b=r.hasil[1];
  $('accuracy-narrative').textContent=`Bisection: ${a.status}${a.iterasi===null?'':', '+a.iterasi+' iterasi'}. Newton-Raphson: ${b.status}${b.iterasi===null?'':', '+b.iterasi+' iterasi'}. Tabel di bawah dihitung ulang dari data aktif; hasil yang tidak tersedia tidak diganti dengan nol.`;
  state.charts=[];
  $('chart-grid').replaceChildren();
  r.grafik.forEach(g=>{
    const chart=makeChart(g);
    state.charts.push(chart);
    $('chart-grid').append(chart.card);
  }
  );
  state.progress=reduced.matches?1:0;
  renderProgress();
  setPlaying(!reduced.matches);
}
function makeChart(g){
  const card=node('figure',undefined,'chart');
  card.dataset.chart=g.id;
  card.append(node('h3',g.judul));
  const svg=svgNode('svg',{
    viewBox:'0 0 720 390',role:'img','aria-label':g.judul,'font-family':'system-ui,sans-serif'
  }
  );
  svg.append(svgNode('title',{
  }
  ,g.judul));
  svg.append(svgNode('rect',{
    width:720,height:390,fill:'white'
  }
  ));
  const left=88,top=28,width=602,height=272,bottom=top+height;
  let series=g.series.map(s=>({
    ...s,data:s.data.filter(p=>Number.isFinite(p[0])&&Number.isFinite(p[1])&&(!g.xlog||p[0]>0)&&(!g.ylog||p[1]>0)).sort((a,b)=>a[0]-b[0])
  }
  )).filter(s=>s.data.length);
  const legend=node('div',undefined,'legend');
  series.forEach(s=>{
    const entry=node('span');
    const dot=node('i');
    dot.style.background=s.warna;
    entry.append(dot,document.createTextNode(s.nama));
    legend.append(entry);
  }
  );
  card.append(legend);
  const all=series.flatMap(s=>s.data),tx=v=>g.xlog?Math.log10(v):v,ty=v=>g.ylog?Math.log10(v):v;
  let xmin=all.length?Math.min(...all.map(p=>tx(p[0]))):0,xmax=all.length?Math.max(...all.map(p=>tx(p[0]))):1,ymin=all.length?Math.min(...all.map(p=>ty(p[1]))):0,ymax=all.length?Math.max(...all.map(p=>ty(p[1]))):1;
  if(!g.ylog&&ymin>0)ymin=0;
  if(xmin===xmax){
    xmin-=.5;
    xmax+=.5;
  }
  if(ymin===ymax){
    ymin-=g.ylog?1:Math.max(1,Math.abs(ymin)*.1);
    ymax+=g.ylog?1:Math.max(1,Math.abs(ymax)*.1);
  }
  const pad=(ymax-ymin)*.08;
  ymin-=pad;
  ymax+=pad;
  const reverse=g.id==='toleransi';
  const sx=v=>left+width*(reverse?1-(tx(v)-xmin)/(xmax-xmin):(tx(v)-xmin)/(xmax-xmin));
  const sy=v=>bottom-height*(ty(v)-ymin)/(ymax-ymin);
  for(let i=0;
  i<=5;
  i++){
    const px=left+width*i/5,py=top+height*i/5;
    svg.append(svgNode('line',{
      x1:left,y1:py,x2:left+width,y2:py,stroke:'#e3ebf1'
    }
    ));
    svg.append(svgNode('line',{
      x1:px,y1:top,x2:px,y2:bottom,stroke:'#eef2f6'
    }
    ));
    const xv=xmin+(xmax-xmin)*(reverse?1-i/5:i/5),yv=ymax-(ymax-ymin)*i/5;
    svg.append(svgNode('text',{
      x:px,y:bottom+22,'text-anchor':'middle',fill:'#526d7e','font-size':11
    }
    ,axisNum(g.xlog?10**xv:xv)));
    svg.append(svgNode('text',{
      x:left-10,y:py+4,'text-anchor':'end',fill:'#526d7e','font-size':11
    }
    ,axisNum(g.ylog?10**yv:yv)));
  }
  svg.append(svgNode('text',{
    x:left+width/2,y:bottom+55,'text-anchor':'middle',fill:'#35576b','font-size':12
  }
  ,g.xlabel));
  svg.append(svgNode('text',{
    transform:`translate(19 ${top+height/2}) rotate(-90)`,'text-anchor':'middle',fill:'#35576b','font-size':12
  }
  ,g.ylabel));
  const clipId='clip-'+state.request+'-'+g.id;
  const defs=svgNode('defs'),clip=svgNode('clipPath',{
    id:clipId
  }
  ),clipRect=svgNode('rect',{
    x:left,y:top,width:0,height
  }
  );
  clip.append(clipRect);
  defs.append(clip);
  svg.append(defs);
  const group=svgNode('g',{
    'clip-path':`url(#${clipId})`
  }
  );
  const markers=[];
  series.forEach((s,index)=>{
    s.pixels=s.data.map(p=>({
      x:sx(p[0]),y:sy(p[1]),raw:p
    }
    )).sort((a,b)=>a.x-b.x);
    const path=s.pixels.map((p,i)=>(i?'L':'M')+p.x.toFixed(3)+' '+p.y.toFixed(3)).join(' ');
    if(g.area&&index===0){
      const y0=sy(0);
      group.append(svgNode('path',{
        d:path+` L ${s.pixels.at(-1).x} ${y0} L ${s.pixels[0].x} ${y0} Z`,fill:s.warna,opacity:.12
      }
      ));
    }
    if(!s.titik){
      group.append(svgNode('path',{
        d:path,fill:'none',stroke:s.warna,'stroke-width':2.6,'stroke-linejoin':'round','stroke-linecap':'round'
      }
      ));
      const marker=svgNode('circle',{
        r:4.3,fill:s.warna,stroke:'white','stroke-width':1.5
      }
      );
      group.append(marker);
      markers.push({
        s,marker
      }
      );
    }
    else s.pixels.forEach(p=>group.append(svgNode('circle',{
      cx:p.x,cy:p.y,r:index?4:5,fill:index?'white':s.warna,stroke:s.warna,'stroke-width':2
    }
    )));
  }
  );
  svg.append(group);
  if(!series.length)svg.append(svgNode('text',{
    x:360,y:160,'text-anchor':'middle',fill:'#7e6470','font-size':13
  }
  ,'Metode belum memiliki hasil valid untuk grafik ini.'));
  card.append(svg);
  const tools=node('div',undefined,'chart-tools'),out=node('span',undefined,'chart-output'),download=node('button','Unduh SVG','secondary');
  download.type='button';
  download.dataset.export='';
  download.addEventListener('click',()=>{
    if(state.dirty)return;
    const old=state.progress;
    update(1);
    const source=new XMLSerializer().serializeToString(svg);
    downloadBlob(g.id+'.svg',source,'image/svg+xml;charset=utf-8');
    update(old);
  }
  );
  tools.append(out,download);
  card.append(tools);
  const caption=node('figcaption');
  caption.append(node('p',g.narasi));
  card.append(caption);
  function front(s,px){
    const points=s.pixels;
    if(px<=points[0].x)return points[0];
    if(px>=points.at(-1).x)return points.at(-1);
    let i=1;
    while(i<points.length&&points[i].x<px)i++;
    const a=points[i-1],b=points[i],t=(px-a.x)/(b.x-a.x||1);
    return {
      x:px,y:a.y+(b.y-a.y)*t
    }
    ;
  }
  function update(progress){
    clipRect.setAttribute('width',width*progress+.1);
    markers.forEach(({
      s,marker
    }
    )=>{
      const pt=front(s,left+width*progress);
      marker.setAttribute('cx',pt.x);
      marker.setAttribute('cy',pt.y);
      marker.hidden=progress<=0;
    }
    );
    if(markers.length){
      const pt=front(markers[0].s,left+width*progress);
      const xx=xmin+(xmax-xmin)*(reverse?1-progress:progress);
      const yy=ymin+(bottom-pt.y)/height*(ymax-ymin);
      out.textContent=`${g.xlabel}: ≈ ${axisNum(g.xlog?10**xx:xx)} · ${g.ylabel}: ≈ ${axisNum(g.ylog?10**yy:yy)}`;
    }
    else out.textContent=series.length?'Titik data pengamatan aktif':'Tidak tersedia';
    download.disabled=state.dirty;
  }
  svg.addEventListener('pointermove',event=>{
    if(!all.length)return;
    const rect=svg.getBoundingClientRect(),px=(event.clientX-rect.left)/rect.width*720,visible=left+width*state.progress;
    const candidates=series.flatMap(s=>s.pixels.filter(p=>p.x<=visible+1).map(p=>({
      ...p,nama:s.nama
    }
    )));
    if(!candidates.length)return;
    const found=candidates.reduce((best,p)=>Math.abs(p.x-px)<Math.abs(best.x-px)?p:best);
    out.textContent=`${found.nama} · ${fmt(found.raw[0])} · ${fmt(found.raw[1])}`;
  }
  );
  svg.addEventListener('pointerleave',()=>update(state.progress));
  return {
    card,update
  }
  ;
}
function renderProgress(){
  state.charts.forEach(c=>c.update(state.progress));
  $('timeline').value=Math.round(state.progress*100);
  $('timeline-output').textContent=Math.round(state.progress*100)+'%';
}
function frame(timestamp){
  if(!state.playing)return;
  if(state.last)state.progress=Math.min(1,state.progress+(timestamp-state.last)/6500*Number($('speed').value));
  state.last=timestamp;
  renderProgress();
  if(state.progress>=1)setPlaying(false);
  else state.raf=requestAnimationFrame(frame);
}
function setPlaying(on){
  cancelAnimationFrame(state.raf);
  state.playing=on&&!!state.charts.length&&!state.dirty;
  state.last=0;
  $('play').textContent=state.playing?'Jeda animasi':'Putar animasi';
  if(state.playing){
    if(state.progress>=1)state.progress=0;
    state.raf=requestAnimationFrame(frame);
  }
}
function downloadBlob(name,content,type){
  const blob=new Blob([content],{
    type
  }
  ),url=URL.createObjectURL(blob),a=node('a');
  a.href=url;
  a.download=name;
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(()=>URL.revokeObjectURL(url),1000);
}
function exportCsv(key){
  if(!state.result||state.dirty||state.busy)return;
  downloadBlob('analisis_'+key+'.csv',TangkiExport.csv(TangkiExport.rows(state.result,key)),'text/csv;charset=utf-8');
}
const neutral = text => String(text).replace(/\bBab\s+(?:III\s*\/\s*IV|III\s+dan\s+IV|III|IV|3|4)\b/gi,'hasil dan analisis');
async function linuxProof(){
  try{
    const b=await jsonFetch('/api/linux');
    const box=$('linux-proof');
    box.replaceChildren(node('p',`Status bukti Linux: ${b.status}`,'note'),node('p',neutral(b.narasi)));
    if(b.tersedia){
      box.append(node('p',`${b.distribusi} · Python ${b.python} · ${b.waktu_wib}`));
      const ul=node('ul');
      b.kasus.forEach(r=>ul.append(node('li',`${r.status}: ${r.skenario} — ${neutral(r.aktual)}`)));
      box.append(ul);
    }
  }
  catch{
    $('linux-proof').textContent='Bukti Linux belum dapat dimuat.';
  }
}
$('data-form').addEventListener('submit',e=>{
  e.preventDefault();
  calculate();
}
);
fields.forEach(k=>$(k).addEventListener('input',markDirty));
identityFields.forEach(k=>$(k).addEventListener('input',()=>{syncLabels();markDirty();}));
$('study-mode').addEventListener('change',()=>{syncLabels();calibration(true);markDirty();});
$('derajat_model').addEventListener('input',()=>calibration(true));
$('analysis-title').addEventListener('input',markDirty);
$('add-row').addEventListener('click',()=>{
  const rows=observations();
  if(rows.length>=30)return;
  const last=num(rows.at(-1)?.waktu);
  rows.push({
    waktu:Number.isFinite(last)?last+1:rows.length,debit:0
  }
  );
  drawRows(rows);
  markDirty();
}
);
$('auto-parameters').addEventListener('click',autoParameters);
$('new-study').addEventListener('click',()=>{try{localStorage.removeItem('tangki-input-v1');}catch{}blankStudy();});
$('csv-file').addEventListener('change',async e=>{
  const file=e.target.files[0];
  if(!file)return;
  markDirty();
  const request=state.request;
  try{
    if(file.size>256000)throw new Error('Ukuran CSV maksimal 256 KB.');
    const data=await jsonFetch('/api/import',{
      method:'POST',headers:{
        'Content-Type':'application/json'
      }
      ,body:JSON.stringify({
        csv:await file.text()
      }
      )
    }
    );
    if(request!==state.request)return;
    drawRows(data.pengamatan);
    autoParameters();
    state.source='CSV: '+file.name;
    $('source-hint').textContent=state.source;
    error('');
  }
  catch(e){
    error(e.message);
  }
  finally{
    e.target.value='';
  }
}
);
$('study-file').addEventListener('change',async e=>{
  const file=e.target.files[0];
  if(!file)return;
  markDirty();
  const request=state.request;
  try{
    if(file.size>256000)throw new Error('Ukuran JSON maksimal 256 KB.');
    const config=JSON.parse(await file.text());
    const data=await jsonFetch('/api/import-study',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(config)});
    if(request!==state.request)return;
    populate(data,'JSON: '+file.name);
    await calculate();
  }catch(e){if(request===state.request)error(e.message);}
  finally{e.target.value='';}
});
async function adoptStudy(study){
  state.activeRevision=study.versi;
  state.pendingStudy=null;
  $('study-update').hidden=true;
  populate(study.payload,'Studi aktif dari terminal');
  await calculate();
}
async function pollStudy(force=false){
  if(state.pollBusy&&!force)return;
  state.pollBusy=true;
  const generation=++state.pollRequest;
  const request=state.request;
  try{
    const study=await jsonFetch('/api/study');
    if(generation!==state.pollRequest)return;
    if(!study.payload){if(force)error('Belum ada studi dari terminal. Masukkan studi baru atau muat studi.json.');return;}
    if(!force&&study.versi===state.activeRevision)return;
    if((state.dirty||state.busy)&&(!force||request!==state.request)){
      state.pendingStudy=study;
      $('study-update-text').textContent=`Studi baru dari terminal: ${study.payload.judul}. Input Anda belum ditimpa.`;
      $('study-update').hidden=false;
    }else await adoptStudy(study);
  }catch(e){if(force)error(e.message);}
  finally{if(generation===state.pollRequest)state.pollBusy=false;}
}
$('load-active').addEventListener('click',()=>pollStudy(true));
$('apply-study').addEventListener('click',()=>{if(state.pendingStudy)adoptStudy(state.pendingStudy);});
$('play').addEventListener('click',()=>setPlaying(!state.playing));
$('replay').addEventListener('click',()=>{
  state.progress=0;
  renderProgress();
  setPlaying(true);
}
);
$('timeline').addEventListener('input',()=>{
  setPlaying(false);
  state.progress=Number($('timeline').value)/100;
  renderProgress();
}
);
reduced.addEventListener('change',e=>{
  if(e.matches){
    setPlaying(false);
    state.progress=1;
    renderProgress();
  }
}
);
document.querySelectorAll('[data-csv]').forEach(b=>b.addEventListener('click',()=>exportCsv(b.dataset.csv)));
$('print-report').addEventListener('click',()=>{
  if(state.result&&!state.dirty)window.print();
}
);
let printState;
window.addEventListener('beforeprint',()=>{
  printState={
    progress:state.progress,playing:state.playing
  }
  ;
  setPlaying(false);
  state.progress=1;
  renderProgress();
  document.querySelectorAll('details').forEach(d=>{
    d.dataset.wasOpen=d.open?'1':'0';
    d.open=true;
  }
  );
  if(state.dirty&&state.result)$('dirty-banner').classList.remove('no-print');
}
);
window.addEventListener('afterprint',()=>{
  document.querySelectorAll('details').forEach(d=>d.open=d.dataset.wasOpen==='1');
  $('dirty-banner').classList.add('no-print');
  if(printState){
    state.progress=printState.progress;
    renderProgress();
    setPlaying(printState.playing);
  }
}
);
async function initialize(){
  try{
    let stored,storedRevision;
    try{
      stored=JSON.parse(localStorage.getItem('tangki-input-v1'));
      storedRevision=localStorage.getItem('tangki-study-revision-v1');
    }
    catch{
    }
    let active;
    try{active=await jsonFetch('/api/study');}catch{}
    const validStored=stored?.mode==='umum'&&stored.identitas&&Array.isArray(stored.pengamatan);
    if(active?.payload){
      state.activeRevision=active.versi;
      populate(validStored&&storedRevision===active.versi?stored:active.payload,
        validStored&&storedRevision===active.versi?'Input terakhir untuk studi terminal ini':'Studi aktif dari terminal');
    }else if(validStored)populate(stored,'Input terakhir di perangkat ini');
    else blankStudy();
    if(active?.payload||validStored)await calculate();
    await linuxProof();
  }
  catch(e){
    error(e.message);
    $('empty-message').textContent='Studi belum dapat dimuat. Isi data sendiri atau muat studi.json Anda.';
  }
  finally{setInterval(()=>pollStudy(),3000);}
}
initialize();
