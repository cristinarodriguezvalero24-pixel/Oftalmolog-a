// Comprueba el banco de preguntas y la corrección automática de respuesta corta.
// Uso: node tests/validar_preguntas.mjs
import fs from 'node:fs';
const root = new URL('..', import.meta.url);
const h = fs.readFileSync(new URL('index.html', root), 'utf8');
const pick = (a, b) => h.slice(h.indexOf(a), h.indexOf(b));
const g = new Function((pick('const norm=', 'const shuffle=') + pick('function keyHit', '/* ---------- estado')).replace(/\bconst /g, 'var ') + ';return {gradeShort,words}')();
const d = JSON.parse(fs.readFileSync(new URL('preguntas.json', root), 'utf8'));
let n = 0, errores = 0;
const ids = new Set(), nums = new Set();
for (const t of d.temas) {
  if (nums.has(t.n)) { errores++; console.log('Tema repetido', t.n); }
  nums.add(t.n);
  if (!t.preguntas.length && !t.pendiente) { errores++; console.log('Tema sin preguntas y sin "pendiente": true', t.n); }
  if (t.preguntas.length && t.pendiente) { errores++; console.log('Tema con preguntas pero marcado como pendiente (quita "pendiente")', t.n); }
  t.preguntas.forEach((q, i) => {
    if (q.id !== `t${t.n}-${i + 1}`) { errores++; console.log('ID no correlativo (esperado t' + t.n + '-' + (i + 1) + ')', q.id); }
    if (ids.has(q.id)) { errores++; console.log('ID repetido', q.id); }
    ids.add(q.id);
    if (!q.r) { errores++; console.log('Falta la fuente r', q.id); }
  });
}
for (const t of d.temas) for (const q of t.preguntas) {
  n++;
  if (q.t === 'mc' && (q.o.length !== 4 || !(q.a >= 0 && q.a < 4))) { errores++; console.log('Test mal formado', q.id); }
  if (q.t === 'sa') {
    if (!g.gradeShort(q.a, q.k)) { errores++; console.log('Respuesta modelo no aceptada', q.id); }
    if (g.gradeShort('no lo se', q.k)) { errores++; console.log('Acepta una respuesta vacía', q.id); }
    if (g.words(q.a) > 20) { errores++; console.log('Respuesta corta > 20 palabras', q.id); }
  }
  if (q.t === 'es' && g.words(q.m) > 350) { errores++; console.log('Desarrollo > 350 palabras', q.id); }
}
console.log(`${d.temas.length} temas (${d.temas.filter(t => !t.preguntas.length).length} pendientes), ${n} preguntas, ${errores} errores`);
process.exit(errores ? 1 : 0);
