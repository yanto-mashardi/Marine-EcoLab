const fs=require('fs'),vm=require('vm'),assert=require('assert'),{execFileSync}=require('child_process');
const html=fs.readFileSync('MarineEcoLab_Offline.html','utf8'),script=html.match(/<script>([\s\S]*?)<\/script>/)[1];
const elems={},ctx=new Proxy({},{get:(o,k)=>o[k]||(()=>{})});
function el(id){return elems[id]??=( {value:'',min:'',max:'',innerHTML:'',textContent:'',clientWidth:700,clientHeight:210,getContext:()=>ctx,addEventListener(type,fn){this[type]=fn},click(){this.clicked=true}} )}
const mock={document:{getElementById:el,createElement:()=>el('download')},window:{addEventListener(){}},devicePixelRatio:1,requestAnimationFrame(){},performance:{now:()=>1000},alert(){},Blob,URL:{createObjectURL(){return 'blob:test'},revokeObjectURL(){}},setTimeout(){},console};
vm.createContext(mock);
const cut=script.indexOf('const $=');vm.runInContext(script.slice(0,cut),mock);
let configurations=vm.runInContext('[DEFAULT,{...DEFAULT,deadline:4},{...DEFAULT,ship:"Perintis 500 GT",rpm:700,hs:2,wind:25,current:-1},{...DEFAULT,ship:"Ro-Ro latihan",rpm:650,distance:5,deadline:1,current:-.5}]',mock);
mock.configurations=configurations;
const js=vm.runInContext('configurations.map(solve)',mock);
const py=JSON.parse(execFileSync('python3',['-c','import json,sys;sys.path.insert(0,".");from model import solve;print(json.dumps([solve(c) for c in json.loads(sys.argv[1])]))',JSON.stringify(configurations)],{encoding:'utf8'}));
for(let i=0;i<4;i++){assert.equal(js[i][2],py[i][2]);assert.equal(js[i][3],py[i][3]);for(let j=0;j<2;j++)for(let k of Object.keys(js[i][j])){if(typeof js[i][j][k]==='number')assert(Math.abs(js[i][j][k]-py[i][j][k])<1e-6,k);else assert.equal(js[i][j][k],py[i][j][k]);}}
for(let [k,v] of Object.entries(configurations[0]))el(k).value=String(v);el('rate').value='600';vm.runInContext(script.slice(cut),mock);
assert(el('table').innerHTML.includes('705'));el('run').onclick();vm.runInContext('tick(2000)',mock);assert(vm.runInContext('sim>0',mock));el('pause').onclick();assert(vm.runInContext('!active',mock));el('reset').onclick();assert(vm.runInContext('sim===0',mock));el('deadline').value='4';el('form').submit({preventDefault(){}});assert(el('notice').innerHTML.includes('ETA tidak layak'));el('export').onclick();assert(el('download').clicked);
el('motionRun').onclick();vm.runInContext('motionTick(1200)',mock);assert(vm.runInContext('mt>0',mock));el('motionPause').onclick();el('motionReset').onclick();assert(vm.runInContext('mt===0',mock));
console.log('PASS: 4 scenarios Python/JS numerical parity, mocked DOM render, run/pause/reset, infeasible ETA, CSV trigger.');
