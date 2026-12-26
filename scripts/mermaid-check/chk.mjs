import { JSDOM } from 'jsdom';
import fs from 'fs';
const dom = new JSDOM('<!DOCTYPE html><body></body>');
globalThis.window = dom.window; globalThis.document = dom.window.document;
Object.defineProperty(globalThis,'navigator',{value:dom.window.navigator,configurable:true});
const mermaid = (await import('mermaid')).default;
mermaid.initialize({startOnLoad:false});
// Fences are read line by line (linear time). verify_outputs.py uses the same two expressions to decide which
// files to send, so a file that arrives here and yields no block is a failure, never a silent pass.
const PREFIJO = /^(?:[ \t>]|[-*+][ \t]|\d{1,9}[.)][ \t])*/;  // indentation, quote and list markers before a fence
const APERTURA = /^(`{3,}(?=[^`]*$)|~{3,})[ \t]*\{?\.?mermaid(?![\w-])/i;

// The closing fence: only indentation (and the quote marks if the block is quoted, never more than the opening has),
// never a list marker, and no more than three columns deeper than the opening. Anything else is content, so a block cannot be cut on purpose.
// Tabs count up to the next multiple of four, and only spaces and tabs may follow (not a non-breaking space).
function columnas(texto) {
  let l = texto;
  while (l.includes('\t')) l = l.replace('\t', ' '.repeat(4 - (l.indexOf('\t') % 4)));
  return l;
}

const niveles = texto => texto.split('>').length - 1;  // depth of a quote

function cierra(linea, valla, cita, margen) {
  const l = columnas(linea), marca = l.match(cita ? /^ {0,3}(?:> ?)+ {0,3}/ : /^ */);
  if (!marca) return false;
  const antes = marca[0], resto = l.slice(antes.length).replace(/ +$/, '');
  return (cita ? niveles(antes) <= cita : antes.length <= margen + 3) && resto.startsWith(valla) && [...resto].every(c => c === valla[0]);
}

// A block ends with its container, with or without a closing fence: a line with fewer quote marks than the opening, or
// text to the left of the list item that the opening line starts. What the checker would read past that point is not
// what a viewer shows, so the block counts as not closed.
const MARCA_LISTA = /(?:[-*+]|\d{1,9}[.)])[ \t]/;
const prefijoCita = linea => columnas(linea).match(/^(?: *>)*/)[0];
// what follows the quote marks, without the one space that belongs to the last mark
const trasCita = linea => {
  const cita = prefijoCita(linea), resto = columnas(linea).slice(cita.length);
  return cita ? resto.replace(/^ /, '') : resto;
};
// column where the content of the list item starts, counted after the quote marks; 0 when the opening starts no item
const columnaItem = antes => MARCA_LISTA.test(trasCita(antes)) ? trasCita(antes).length : 0;

function sale(linea, cita, item) {
  if (niveles(prefijoCita(linea)) < cita) return true;
  const resto = trasCita(linea);
  return resto.trim() !== '' && resto.length - resto.replace(/^ +/, '').length < item;
}

function extraer(texto) {
  const bloques = []; let sinCerrar = 0, valla = null, cita = 0, margen = 0, item = 0, cuerpo = [];
  for (const linea of texto.split(/\r\n|\r|\n/)) {
    const antes = linea.match(PREFIJO)[0], resto = linea.slice(antes.length);
    if (valla === null) {
      const m = resto.match(APERTURA);
      if (m) { valla = m[1]; cita = niveles(antes); margen = columnas(antes).length; item = columnaItem(antes); cuerpo = []; }
    } else if (sale(linea, cita, item) || APERTURA.test(resto)) {
      break;  // the container ended, or another diagram opens inside this one and would never be parsed on its own
    } else if (cierra(linea, valla, cita, margen)) {
      bloques.push(cuerpo.join('\n')); valla = null;
    } else cuerpo.push(cita ? linea.replace(new RegExp(`^(?:[ \\t]*>[ \\t]?){0,${cita}}`), '') : linea);
  }
  if (valla !== null) sinCerrar = 1;
  return { bloques, sinCerrar };
}

// one JSON line per result: verify_outputs.py prints it, and a file name cannot break the line
const emitir = r => console.log(JSON.stringify(r));
let bad=0,tot=0;
for (const f of process.argv.slice(2)) {
  const t = fs.readFileSync(f,'utf8').replace(/^\uFEFF/, '');  // byte order mark left by some editors
  // .mmd = whole file is one diagram; .md = fenced mermaid blocks
  const { bloques, sinCerrar } = f.endsWith('.mmd') ? { bloques: [t], sinCerrar: 0 } : extraer(t);
  if (sinCerrar) { bad++; emitir({ file: f, text: 'bloque sin cerrar' }); }
  else if (!bloques.length) { bad++; emitir({ file: f, text: 'no se encontró ningún bloque que analizar' }); }
  let i=0;
  for (const b of bloques) { i++; tot++;
    try { await mermaid.parse(b); } catch(e){ bad++; emitir({ file: f, text: `bloque ${i} ${String(e.message).split('\n')[0].slice(0,100)}` }); } }
}
emitir({ text: `bloques Mermaid ${tot} con error ${bad}` });
process.exit(bad ? 1 : 0);
