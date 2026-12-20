import { JSDOM } from 'jsdom';
import fs from 'fs';
const dom = new JSDOM('<!DOCTYPE html><body></body>');
globalThis.window = dom.window; globalThis.document = dom.window.document;
Object.defineProperty(globalThis,'navigator',{value:dom.window.navigator,configurable:true});
const mermaid = (await import('mermaid')).default;
mermaid.initialize({startOnLoad:false});
let bad=0,tot=0;
for (const f of process.argv.slice(2)) {
  const t = fs.readFileSync(f,'utf8');
  // .mmd = whole file is one diagram; .md = fenced ```mermaid blocks
  const bloques = f.endsWith('.mmd') ? [t] : [...t.matchAll(/```mermaid\n([\s\S]*?)```/g)].map(x => x[1]);
  let i=0;
  for (const b of bloques) { i++; tot++;
    try { await mermaid.parse(b); } catch(e){ bad++; console.log('ERROR', f, 'bloque', i, String(e.message).split('\n')[0].slice(0,100)); } }
}
console.log('bloques Mermaid', tot, 'con error', bad);
process.exit(bad ? 1 : 0);
