import { JSDOM } from 'jsdom';
import fs from 'fs';
const dom = new JSDOM('<!DOCTYPE html><body></body>');
globalThis.window = dom.window; globalThis.document = dom.window.document;
Object.defineProperty(globalThis,'navigator',{value:dom.window.navigator,configurable:true});
const mermaid = (await import('mermaid')).default;
mermaid.initialize({startOnLoad:false});
let bad=0,tot=0;
for (const f of process.argv.slice(2)) {
  const t = fs.readFileSync(f,'utf8').replace(/\r\n/g,'\n');
  // .mmd = whole file is one diagram; .md = fenced ```mermaid blocks
  const bloques = f.endsWith('.mmd') ? [t] : [...t.matchAll(/^[^`\n]*```mermaid[ \t]*\n([\s\S]*?)^[^`\n]*```/gm)].map(x => x[1]);
  // a block that was opened but not extracted (no closing fence) must not pass unread
  const abiertos = f.endsWith('.mmd') ? 1 : (t.match(/^[^`\n]*```mermaid[ \t]*$/gm) || []).length;
  if (abiertos > bloques.length) { bad++; console.log('ERROR', f, abiertos - bloques.length, 'bloque(s) sin cerrar'); }
  let i=0;
  for (const b of bloques) { i++; tot++;
    try { await mermaid.parse(b); } catch(e){ bad++; console.log('ERROR', f, 'bloque', i, String(e.message).split('\n')[0].slice(0,100)); } }
}
console.log('bloques Mermaid', tot, 'con error', bad);
process.exit(bad ? 1 : 0);
