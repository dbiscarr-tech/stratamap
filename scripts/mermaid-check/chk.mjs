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
const ES_MERMAID = /^(?:\{[ \t]*)?\.?mermaid(?![\w-])/i;

// Viewers do not all read Markdown alike (footnotes, front matter, extensions). So every line that looks like the
// opening of a diagram must also be the start of a block that is parsed: otherwise the file fails. The expressions
// are the ones verify_outputs.py uses to choose the files.
// Viewers end a footnote label at the first `]`, and another reader may take `\]` as part of it: both readings count.
const PREFIJOS = [/^(?:[ \t>]|[-*+][ \t]|\d{1,9}[.)][ \t]|\[\^[^\]]*\]:)*/,
  /^(?:[ \t>]|[-*+][ \t]|\d{1,9}[.)][ \t]|\[\^(?:\\.|[^\]\\])*\]:)*/];
const VALLA = /^(?:`{3,}(?=[^`]*$)|~{3,})[ \t]*/;
// only the character references that can stand around or spell the opening of the language
// (every named reference that gives only white space, and the ones for `{` and `.`)
const NOMBRADAS = { Tab: '\t', NewLine: '\n', nbsp: '\u00a0', NonBreakingSpace: '\u00a0', ensp: '\u2002', emsp: '\u2003',
  emsp13: '\u2004', emsp14: '\u2005', numsp: '\u2007', puncsp: '\u2008', thinsp: '\u2009', ThinSpace: '\u2009', hairsp: '\u200a',
  VeryThinSpace: '\u200a', MediumSpace: '\u205f', ThickSpace: '\u205f\u200a', lbrace: '{', lcub: '{', period: '.' };
const REFERENCIA = new RegExp(`&(?:#(\\d{1,7})|#[xX]([0-9a-fA-F]{1,6})|(${Object.keys(NOMBRADAS).join('|')}));`, 'g');
const sinReferencias = texto => texto.replace(REFERENCIA,
  (todo, dec, hex, nombre) => {
    if (nombre) return NOMBRADAS[nombre];
    const n = parseInt(dec ?? hex, dec ? 10 : 16);
    return n <= 0x10FFFF ? String.fromCodePoint(n) : todo;
  });

// diagrams that some viewers draw without a code fence: `::: mermaid` (Azure DevOps wiki) and an HTML block.
// Neither is ever a block that is parsed, so the file fails.
const DOS_PUNTOS = /^:{3,}[ \t]*/;
const ETIQUETA = /^<(?:pre|div)(?![\w-])([^>]*)/i;
const CLASE = /(?<![\w-])class[ \t]*=[ \t]*(?:"([^"]*)"|'([^']*)'|([^ \t"'>]+))/gi;

// in an HTML attribute a numeric reference is read also without its `;`, and everything is decoded only once
const EN_ATRIBUTO = new RegExp(`&(?:#[xX]([0-9a-fA-F]+);?|#(\\d+);?|(${Object.keys(NOMBRADAS).join('|')});)`, 'g');
const enAtributo = valor => valor.replace(EN_ATRIBUTO, (todo, hex, dec, nombre) => {
  if (nombre) return NOMBRADAS[nombre];
  const n = parseInt(hex ?? dec, hex ? 16 : 10);
  return n <= 0x10FFFF ? String.fromCodePoint(n) : todo;
});

function abreDiagrama(resto) {
  const valla = resto.match(VALLA) ?? resto.match(DOS_PUNTOS);
  if (valla) return ES_MERMAID.test(sinReferencias(resto.slice(valla[0].length)).trim());
  const etiqueta = resto.match(ETIQUETA);
  return !!etiqueta && [...etiqueta[1].matchAll(CLASE)].some(
    m => enAtributo(m[1] ?? m[2] ?? m[3]).toLowerCase().split(/\s+/).includes('mermaid'));
}

function aperturas(texto) {
  return texto.split(/\r\n|\r|\n/).flatMap((linea, i) => {
    const abre = PREFIJOS.some(prefijo => abreDiagrama(linea.slice(linea.match(prefijo)[0].length)));
    return abre ? [i + 1] : [];
  });
}

// A footnote definition ends a list for a viewer with footnotes, but not for the CommonMark reader: from there on the
// two can close a block at different lines, so a file with a diagram must not have one inside a list.
const NOTAS = [/^(?:[ \t>]|[-*+][ \t]|\d{1,9}[.)][ \t])*\[\^[^\]]*\]:/,
  /^(?:[ \t>]|[-*+][ \t]|\d{1,9}[.)][ \t])*\[\^(?:\\.|[^\]\\])*\]:/];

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
  const notas = texto.split(/\r\n|\r|\n/).flatMap((linea, i) => NOTAS.some(forma => forma.test(linea)) ? [i + 1] : []);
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
