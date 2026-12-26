import { JSDOM } from 'jsdom';
import fs from 'fs';
import { Parser } from 'commonmark';
const dom = new JSDOM('<!DOCTYPE html><body></body>');
globalThis.window = dom.window; globalThis.document = dom.window.document;
Object.defineProperty(globalThis,'navigator',{value:dom.window.navigator,configurable:true});
const mermaid = (await import('mermaid')).default;
mermaid.initialize({startOnLoad:false});
// Blocks are the ones the CommonMark reference reader finds (lists, quotes and character references included), so what
// is parsed here is what a viewer shows. verify_outputs.py decides with a looser expression which files to send, so a
// file that arrives here and yields no block is a failure, never a silent pass.
const ES_MERMAID = /^\{?\.?mermaid(?![\w-])/i;

function extraer(texto) {
  const bloques = []; let sinCerrar = 0;
  const recorrido = new Parser().parse(texto).walker();
  for (let paso; (paso = recorrido.next());) {
    const nodo = paso.node;
    if (nodo.type !== 'code_block' || !ES_MERMAID.test(nodo.info ?? '')) continue;
    // a closed block spans its content plus the two fences; without the closing one it ended with its container
    const [[desde], [hasta]] = nodo.sourcepos, lineas = nodo.literal.split('\n').length - 1;
    if (hasta - desde - 1 === lineas) bloques.push(nodo.literal.replace(/\n$/, '')); else sinCerrar = 1;
  }
  return { bloques, sinCerrar };
}

// one JSON line per result: verify_outputs.py prints it, and a file name cannot break the line
const emitir = r => console.log(JSON.stringify(r));
let bad=0,tot=0;
for (const f of process.argv.slice(2)) {
  const t = fs.readFileSync(f,'utf8').replace(/^\uFEFF/, '');  // byte order mark left by some editors
  // .mmd = whole file is one diagram; .md = fenced mermaid blocks
  let leido;
  try { leido = f.endsWith('.mmd') ? { bloques: [t], sinCerrar: 0 } : extraer(t); }
  catch (e) { bad++; emitir({ file: f, text: `no se pudo leer el Markdown: ${String(e.message).split('\n')[0].slice(0,100)}` }); continue; }
  const { bloques, sinCerrar } = leido;
  if (sinCerrar) { bad++; emitir({ file: f, text: 'bloque sin cerrar' }); }
  else if (!bloques.length) { bad++; emitir({ file: f, text: 'no se encontró ningún bloque que analizar' }); }
  let i=0;
  for (const b of bloques) { i++; tot++;
    try { await mermaid.parse(b); } catch(e){ bad++; emitir({ file: f, text: `bloque ${i} ${String(e.message).split('\n')[0].slice(0,100)}` }); } }
}
emitir({ text: `bloques Mermaid ${tot} con error ${bad}` });
process.exit(bad ? 1 : 0);
