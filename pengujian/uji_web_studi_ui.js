'use strict';
// Jalankan JS produksi dengan DOM simulasi dan HTTP nyata. Ini bukan uji render browser.
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert/strict');
const {execFileSync}=require('child_process');
const [url,root,output,python]=process.argv.slice(2);
class Element {
  constructor(tag){this.tagName=tag.toUpperCase();this.children=[];this.dataset={};this.listeners={};this.attrs={};this.style={};this._text='';this._value='';this.hidden=false;this.disabled=false;this.className='';}
  append(...nodes){for(let n of nodes){if(typeof n==='string'){const t=new Element('#text');t._text=n;n=t;}n.parent=this;this.children.push(n);}}
  replaceChildren(...nodes){this.children=[];this._text='';this.append(...nodes);}
  set textContent(v){this._text=String(v);this.children=[];}
  get textContent(){return this._text+this.children.map(c=>c.textContent).join('');}
  set value(v){this._value=String(v);}
  get value(){return this.tagName==='SELECT'&&!this._value?(this.children[0]?.value||''):this._value;}
  get rows(){return this.children.filter(c=>c.tagName==='TR');}
  get classList(){const self=this;return {toggle(c,on){const values=new Set(self.className.split(' '));if(on===undefined)on=!values.has(c);on?values.add(c):values.delete(c);self.className=[...values].join(' ');},add(c){this.toggle(c,true);},remove(c){this.toggle(c,false);}};}
  setAttribute(k,v){this.attrs[k]=String(v);if(k==='id')this.id=String(v);if(k==='class')this.className=String(v);if(k==='value')this.value=v;if(k==='hidden')this.hidden=true;if(k==='disabled')this.disabled=true;if(k.startsWith('data-'))this.dataset[k.slice(5).replace(/-([a-z])/g,(_,c)=>c.toUpperCase())]=String(v);}
  addEventListener(k,fn){(this.listeners[k]??=[]).push(fn);}
  async dispatch(k){for(const fn of this.listeners[k]||[])await fn({target:this,preventDefault(){}});}
  querySelectorAll(selector){const match=n=>{
    if(selector.startsWith('.'))return n.className.split(' ').includes(selector.slice(1));
    if(selector.startsWith('[')){const [,key,val]=selector.match(/^\[([^=\]]+)(?:="([^"]*)")?\]$/);const actual=key.startsWith('data-')?n.dataset[key.slice(5).replace(/-([a-z])/g,(_,c)=>c.toUpperCase())]:n.attrs[key];return actual!==undefined&&(val===undefined||actual===val);}
    return n.tagName===selector.toUpperCase();
  };return this.children.flatMap(c=>[...(match(c)?[c]:[]),...c.querySelectorAll(selector)]);}
  querySelector(s){return this.querySelectorAll(s)[0]||null;}
  remove(){if(this.parent)this.parent.children=this.parent.children.filter(c=>c!==this);}
  click(){return this.dispatch('click');}
  getBoundingClientRect(){return {left:0,width:720};}
}
const document=new Element('document');
document.createElement=tag=>new Element(tag);
document.createTextNode=text=>{const n=new Element('#text');n.textContent=text;return n;};
document.createElementNS=(_,tag)=>new Element(tag);
document.getElementById=id=>{const walk=n=>n.id===id?n:n.children.map(walk).find(Boolean);return walk(document)||null;};
const stack=[document],html=fs.readFileSync(path.join(root,'web/index.html'),'utf8');
for(const token of html.match(/<[^>]+>|[^<]+/g)){
  if(token.startsWith('<!'))continue;
  if(token.startsWith('</')){if(stack.length>1)stack.pop();continue;}
  if(token.startsWith('<')){
    const [,tag,attrs]=token.match(/^<([\w-]+)([\s\S]*?)>$/),e=new Element(tag);
    for(const m of attrs.matchAll(/([\w:-]+)(?:="([^"]*)"|='([^']*)'|=([^\s>]+))?/g))e.setAttribute(m[1],m[2]??m[3]??m[4]??'');
    stack.at(-1).append(e);
    if(!['input','meta','link','br','hr','img'].includes(tag))stack.push(e);
  }else if(token.trim())stack.at(-1)._text+=token;
}
document.body=document.querySelector('body');
const window=new Element('window');
window.matchMedia=()=>({matches:false,addEventListener(){}});
const storage=new Map();
const context=vm.createContext({document,window,Intl,console,Blob,URL,AbortController,
  localStorage:{getItem:k=>storage.get(k)||null,setItem:(k,v)=>storage.set(k,v)},
  fetch:(route,options)=>fetch(url+route,options),setTimeout,setInterval:()=>1,requestAnimationFrame:()=>1,cancelAnimationFrame(){}});
for(const file of ['ekspor.js','app.js'])vm.runInContext(fs.readFileSync(path.join(root,'web',file),'utf8'),context,{filename:file});
const run=code=>vm.runInContext(code,context),get=id=>document.getElementById(id);
async function until(fn){const end=Date.now()+10000;while(!fn()){if(Date.now()>end)throw Error('Timeout: '+get('form-error').textContent);await new Promise(r=>setTimeout(r,10));}}
function publish(name,change){const config=JSON.parse(fs.readFileSync(path.join(root,'pengujian','fixtures',`studi_${name}.json`),'utf8'));if(change)Object.assign(config,change);const file=path.join(output,'incoming.json');fs.writeFileSync(file,JSON.stringify(config));execFileSync(python,[path.join(root,'main.py'),'--studi',file,'--semua','--tanpa-grafik','--output',output],{timeout:15000});}
(async()=>{
  await until(()=>run('state.result!==null&&!state.busy'));
  assert.equal(get('page-title').textContent,'Pertumbuhan tanaman');
  assert.equal(get('column-y').textContent,'Tinggi tanaman (cm)');
  assert.equal(run('state.charts.length'),10,get('form-error').textContent);
  assert.equal(run('state.result.volume'),28);
  publish('suhu');
  await run('pollStudy()');
  assert.equal(get('page-title').textContent,'Perubahan suhu');
  assert.equal(get('column-y').textContent,'Suhu (°C)');
  assert.equal(get('cal-2').value,'4');
  assert.equal(run('state.result.hasil[3].hasil'),1);
  assert(!get('model-label').textContent.includes('L/menit'));
  assert(get('chart-grid').textContent.includes('°C'));
  run('frame(100);frame(3350)');
  assert(run('state.progress')>0&&run('state.progress')<1);
  get('analysis-title').value='Suntingan belum dihitung';
  await get('analysis-title').dispatch('input');
  publish('pertumbuhan',{nama:'Pertumbuhan baru'});
  await run('pollStudy()');
  assert.equal(get('analysis-title').value,'Suntingan belum dihitung');
  assert.equal(get('study-update').hidden,false);
  assert.equal(get('print-report').disabled,true);
  await get('apply-study').click();
  await until(()=>get('page-title').textContent==='Pertumbuhan baru'&&!run('state.busy'));
  const csv=run("TangkiExport.csv(TangkiExport.rows(state.result,'hasil'))");
  assert(csv.includes('Pertumbuhan baru')&&csv.includes('cm × hari')&&csv.includes('28'));
  // Hasil POST lama tidak boleh mengganti input yang sudah disunting lagi.
  const originalFetch=context.fetch;let release;
  context.fetch=async(route,options)=>{if(route==='/api/analyze')await new Promise(r=>release=r);return originalFetch(route,options);};
  const pending=run('calculate()');
  await until(()=>!!release);
  get('analysis-title').value='Draft berikutnya';
  await get('analysis-title').dispatch('input');
  release();await pending;
  assert.equal(get('analysis-title').value,'Draft berikutnya');
  assert.equal(run('state.dirty'),true);
  assert.equal(get('print-report').disabled,true);
  context.fetch=originalFetch;
  await run('calculate()');
  assert.equal(get('page-title').textContent,'Draft berikutnya');
  assert.equal(get('print-report').disabled,false);
  await run('initialize()');
  assert.equal(get('analysis-title').value,'Draft berikutnya','Reload preserves edits for the same terminal revision');
  publish('suhu',{nama:'Suhu setelah reload'});
  await run('initialize()');
  assert.equal(get('page-title').textContent,'Suhu setelah reload','New CLI case takes priority over stale localStorage');
  // Impor JSON melalui handler produksi, tanpa mengubah berkas contoh.
  const imported=JSON.parse(fs.readFileSync(path.join(root,'pengujian/fixtures/studi_pertumbuhan.json'),'utf8'));
  imported.nama='Kasus impor JSON';
  get('study-file').files=[{name:'input.json',size:500,text:async()=>JSON.stringify(imported)}];
  await get('study-file').dispatch('change');
  assert.equal(get('page-title').textContent,'Kasus impor JSON');
  assert.equal(run('state.result.volume'),28);
  // Derajat baru memperbarui jumlah pilihan kalibrasi.
  get('derajat_model').value='3';await get('derajat_model').dispatch('input');
  assert.equal(get('calibration-fields').querySelectorAll('select').length,4);
  run('blankStudy()');
  assert.equal(get('analysis-title').value,'');
  assert.equal(get('label_y').value,'');
  assert.equal(get('results').hidden,true);
  assert.equal(run('state.result'),null);
  assert.equal(get('observation-rows').rows[0].querySelector('[data-field="waktu"]').value,'');
  assert.equal(document.getElementById('load-demo'),null);
  fs.unlinkSync(path.join(output,'hasil/studi_kasus/aktif.json'));
  storage.clear();
  const requested=[];
  context.fetch=(route,options)=>{requested.push(route);return originalFetch(route,options);};
  await run('initialize()');
  assert.equal(run('state.result'),null);
  assert.equal(get('analysis-title').value,'');
  assert(!requested.includes('/api/defaults'));
  assert(!requested.includes('/api/analyze'));
  console.log('UI state, polling, draft protection, animation, CSV: OK');
})().catch(e=>{console.error(e);process.exitCode=1;});
