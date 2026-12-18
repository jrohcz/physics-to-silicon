// Run with "node verify-demo.mjs" from a checkout. Offline, no npm packages.
import { readFileSync } from 'node:fs';
import { runInNewContext } from 'node:vm';
import assert from 'node:assert/strict';

const file = path => readFileSync(new URL(path,import.meta.url));
const root = 'lab/results/rain/echo/';
const data = path => JSON.parse(file(root+path+'.json'));
const html = file('two-bits.html').toString();
const src = html.match(/<script id="model">([\s\S]+?)<\/script>/)[1];
const model = runInNewContext(src+'\n({program,askStone,startStone,askRain,pair,trace})');
const {program,askStone,startStone,askRain,pair,trace} = model;
function packed(grid){
  const buf=Buffer.alloc(24);
  for(let i=0;i<64;i++){
    const v=grid[i];
    if(v>0) buf[(v-1)*8+(i>>3)] |= 1<<(i&7);
  }
  return buf;
}

const requests=data('replay/requests');
const replay=data('replay/assessment');
const transfer=data('transfer/assessment');
const original=file('lab/results/language/00/speaker.bin');
assert.equal(file('lab/results/language/00/rytmus.bin').toString('hex'),program);
const future=file(root+'future.bin');
const nextAnswers=Array.from(future,b=>b.toString(2).padStart(8,'0')).join('');
let s=startStone(), recorded='', cuts=0;
const prefixes=new Map();
for(const [i,x] of Array.from(requests.signals).entries()){
  const a=askStone(s,+x);
  s=a.next;
  recorded+=a.bit;
  assert.deepEqual(packed(s),original.subarray(48+32*i,72+32*i));
  if(i>=66) assert.equal(a.bit,original[42+32*i]);
  if(i>=65){
    const bits=pair(s,askStone);
    assert.equal(bits,nextAnswers.slice(2*cuts,2*cuts+2));
    if(!prefixes.has(bits)) prefixes.set(bits,requests.signals.slice(0,i+1));
    cuts++;
  }
}
assert.equal(recorded,replay.answers);
assert.equal(cuts,97);
assert.equal(prefixes.size,4);
const {questions,queries,comparisons}=transfer.result;
const seen=new Map();
let total=0;
for(let i=0;i<queries;i++){
  const m=data('transfer/'+String(i).padStart(3,'0'));
  const bits=nextAnswers.slice(2*(i>>1),2*(i>>1)+2);
  const suffix=questions[i%2];
  const key=bits+' '+suffix;
  if(!seen.has(key)) seen.set(key,trace(prefixes.get(bits),suffix));
  const result=seen.get(key);
  assert.equal(result.bits,bits);
  const bytes=Buffer.from(m.fields,'hex');
  let day=3;
  for(const {a,b,q} of result.frames){
    day+=q==='0'?5:2;
    assert.equal(a.bit,b.bit);
    assert.deepEqual(packed(b.view),bytes.subarray((day-1)*24,day*24));
    assert.equal(pair(a.next,askStone),pair(b.next,askRain));
    total++;
  }
}
assert.equal(seen.size,8);
assert.equal(queries,194);
assert.equal(total,comparisons);
assert.equal(total,2134);
for(const [start,expect] of [['0','01010101'],['1','10101010']]){
  const t=trace(start,'11111111');
  assert.equal(t.frames.map(f=>f.a.bit).join(''),expect);
  assert.equal(t.frames.map(f=>f.b.bit).join(''),expect);
}
console.log('Verified 162 stone fields, 96 recorded test answers, 97 cuts, 194 requests (8 distinct) and 2,134 answer comparisons.');
