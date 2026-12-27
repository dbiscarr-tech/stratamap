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

// Viewers do not all read Markdown alike (footnotes, front matter, extensions). So every line that looks like the
// opening of a diagram must also be the start of a block that is parsed: otherwise the file fails. The two expressions
// are the ones verify_outputs.py uses to choose the files.
const PREFIJO = /^(?:[ \t>]|[-*+][ \t]|\d{1,9}[.)][ \t]|\[\^(?:\\.|[^\]\\])*\]:)*/;
const VALLA = /^(?:`{3,}(?=[^`]*$)|~{3,})[ \t]*/;
// only the character references that can stand around or spell the opening of the language
const NOMBRADAS = { Tab: '\t', NewLine: '\n', nbsp: '\u00a0', NonBreakingSpace: '\u00a0', lbrace: '{', lcub: '{', period: '.' };
const sinReferencias = texto => texto.replace(/&(?:#(\d{1,7})|#[xX]([0-9a-fA-F]{1,6})|(Tab|NewLine|nbsp|NonBreakingSpace|lbrace|lcub|period));/g,
  (todo, dec, hex, nombre) => {
    if (nombre) return NOMBRADAS[nombre];
    const n = parseInt(dec ?? hex, dec ? 10 : 16);
    return n <= 0x10FFFF ? String.fromCodePoint(n) : todo;
  });

function aperturas(texto) {
  return texto.split(/\r\n|\r|\n/).flatMap((linea, i) => {
    const resto = linea.slice(linea.match(PREFIJO)[0].length), valla = resto.match(VALLA);
    return valla && ES_MERMAID.test(sinReferencias(resto.slice(valla[0].length)).trim()) ? [i + 1] : [];
  });
}

// A footnote definition ends a list for a viewer with footnotes, but not for the CommonMark reader: from there on the
// two can close a block at different lines, so a file with a diagram must not have one inside a list.
const NOTA = /^(?:[ \t>]|[-*+][ \t]|\d{1,9}[.)][ \t])*\[\^(?:\\.|[^\]\\])*\]:/;

function extraer(texto) {
  const bloques = [], inicios = new Set(), listas = []; let sinCerrar = 0;
  const recorrido = new Parser().parse(texto).walker();
  for (let paso; (paso = recorrido.next());) {
    const nodo = paso.node;
    if (paso.entering && nodo.type === 'list') listas.push(nodo.sourcepos);
    if (nodo.type !== 'code_block' || !ES_MERMAID.test((nodo.info ?? '').trim())) continue;
    // a closed block spans its content plus the two fences; without the closing one it ended with its container
    const [[desde], [hasta]] = nodo.sourcepos, lineas = nodo.literal.split('\n').length - 1;
    inicios.add(desde);
    if (hasta - desde - 1 === lineas) bloques.push(nodo.literal.replace(/\n$/, '')); else sinCerrar = 1;
  }
  const sueltas = aperturas(texto).filter(n => !inicios.has(n));
  const notas = texto.split(/\r\n|\r|\n/).flatMap((linea, i) => NOTA.test(linea) ? [i + 1] : []);
  const nota = notas.find(n => listas.some(([[desde], [hasta]]) => n >= desde && n <= hasta));
  return { bloques, sinCerrar, sueltas, nota: bloques.length || sinCerrar || sueltas.length ? nota : undefined };
}

// one JSON line per result: verify_outputs.py prints it, and a file name cannot break the line
const emitir = r => console.log(JSON.stringify(r));
let bad=0,tot=0;
for (const f of process.argv.slice(2)) {
  const t = fs.readFileSync(f,'utf8').replace(/^\uFEFF/, '');  // byte order mark left by some editors
  // .mmd = whole file is one diagram; .md = fenced mermaid blocks
  let leido;
  try { leido = f.endsWith('.mmd') ? { bloques: [t], sinCerrar: 0, sueltas: [] } : extraer(t); }
  catch (e) { bad++; emitir({ file: f, text: `no se pudo leer el Markdown: ${String(e.message).split('\n')[0].slice(0,100)}` }); continue; }
  const { bloques, sinCerrar, sueltas, nota } = leido;
  if (nota) { bad++; emitir({ file: f, text: `línea ${nota}: nota al pie dentro de una lista: el visor puede leer el diagrama de otra forma` }); }
  if (sueltas.length) { bad++; emitir({ file: f, text: `línea ${sueltas[0]}: parece abrir un diagrama Mermaid que no se analiza` }); }
  if (sinCerrar) { bad++; emitir({ file: f, text: 'bloque sin cerrar' }); }
  else if (!bloques.length && !sueltas.length) { bad++; emitir({ file: f, text: 'no se encontró ningún bloque que analizar' }); }
  let i=0;
  for (const b of bloques) { i++; tot++;
    try { await mermaid.parse(b); } catch(e){ bad++; emitir({ file: f, text: `bloque ${i} ${String(e.message).split('\n')[0].slice(0,100)}` }); } }
}
emitir({ text: `bloques Mermaid ${tot} con error ${bad}` });
process.exit(bad ? 1 : 0);
