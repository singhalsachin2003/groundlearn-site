// Rebuilds the questions on the five /practice/ pages from the Cornerstone app's own free
// question sets (core set + first practice set, ten a topic).
// Run from the repo root, with the app repo beside this one:
//   node scripts/practice_pages.mjs ../CornerStone
// Options are put in a fixed mixed order, because in the app's source files the right answer
// is usually second and the app mixes them when it shows them. Number-only options go in
// ascending order, as on the real exams. The order depends only on the question text, so a
// re-run changes nothing.
import fs from 'node:fs';
import path from 'node:path';

const app = process.argv[2] || '../CornerStone';
const PAGES = {
  'cfa-level-1': ['CFA Level I', 'cfaL1', 'practiceCfaL1'],
  'cfa-level-2': ['CFA Level II', 'cfaL2', 'practiceCfaL2'],
  'cfa-level-3': ['CFA Level III', 'cfaL3', 'practiceCfaL3'],
  'frm-part-1': ['FRM Part I', 'frm', 'practiceFrm'],
  'frm-part-2': ['FRM Part II', 'frm', 'practiceFrm'],
};
const load = (f) => new Function(
  fs.readFileSync(path.join(app, 'src/content', f + '.ts'), 'utf8')
    .replace(/^import .*$/gm, '')
    .replace(/export const \w+\s*:\s*\w+\s*=/, 'return '))();
const tidy = (s) => s.replace(/\s+—\s+which/g, ', which').replace(/\s+—\s+([^—.]+?)\s+—\s+/g, ' ($1) ').replace(/\s+—\s+/g, ': ')
  .replace('the far wider last option', 'the far wider range of −3.12% to 4.72%').replace(/(\d)–(\d)/g, '$1 to $2').replace(/–/g, '-');
const esc = (s) => tidy(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const L = 'ABCD';

function rng(text) { // small string-seeded generator (FNV-1a then mulberry32)
  let h = 2166136261;
  for (const c of text) h = Math.imul(h ^ c.codePointAt(0), 16777619);
  return () => { h = (h + 0x6d2b79f5) | 0; let t = Math.imul(h ^ (h >>> 15), 1 | h);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
const NUM = /^([−\-+]?)[$£€¥]?(\d[\d.,]*)\s*(%|×|[a-z]+)?$/i;
function order(q) {
  const idx = q.opts.map((_, i) => i);
  const m = q.opts.map((o) => NUM.exec(o.trim()));
  if (m.every(Boolean) && new Set(m.map((x) => x[3] || '')).size === 1) {
    const v = m.map((x) => (/[−-]/.test(x[1]) ? -1 : 1) * Number(x[2].replace(/,/g, '')));
    return idx.sort((a, b) => v[a] - v[b]);
  }
  const r = rng(q.text);
  for (let i = idx.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [idx[i], idx[j]] = [idx[j], idx[i]]; }
  return idx;
}

for (const [slug, [name, core, extra]] of Object.entries(PAGES)) {
  const file = `practice/${slug}/index.html`;
  let h = fs.readFileSync(file, 'utf8');
  const a = load('questions/' + core), b = load('segments/' + extra);
  let n = 0; const parts = []; const tally = [0, 0, 0, 0];
  h = h.replace(/(<section class="blk" id="([^"]+)">)([\s\S]*?)<\/section>/g, (_, open, id, body) => {
    const intro = body.slice(0, body.indexOf('<div class="qn">'));
    const qs = [...a[id], ...b[id].flatMap((s) => s.questions)];
    const html = qs.map((q) => {
      n++; const o = order(q); const right = o.indexOf(q.a); tally[right]++;
      parts.push({ '@type': 'Question', eduQuestionType: 'Multiple choice', text: tidy(q.text),
        suggestedAnswer: o.map((k, i) => ({ '@type': 'Answer', position: i, text: tidy(q.opts[k]) })).filter((_, i) => i !== right),
        acceptedAnswer: { '@type': 'Answer', position: right, text: tidy(q.opts[q.a]), answerExplanation: { '@type': 'Comment', text: tidy(q.why) } } });
      return `<div class="qn"><p class="qh">Question ${n}</p><p class="qt">${esc(q.text)}</p>` +
        (q.given ? `<div class="given">${esc(q.given)}</div>` : '') +
        `<ol>${o.map((k, i) => `<li><b>${L[i]}</b>${esc(q.opts[k])}</li>`).join('')}</ol>` +
        `<details><summary>Show the answer</summary><p><strong>${L[right]}. ${esc(q.opts[q.a])}</strong></p><p>${esc(q.why)}</p>` +
        `<p class="ref">Curriculum area: ${esc(q.ref)}</p></details></div>`;
    }).join('');
    return `${open}${intro}${html}</section>`;
  });
  h = h.replace(/(<script type="application\/ld\+json">\s*)(\{[\s\S]*?)(\s*<\/script>)/, (_, x, j, z) => {
    const d = JSON.parse(j); d['@graph'].find((g) => g['@type'] === 'Quiz').hasPart = parts;
    return x + JSON.stringify(d).replace(/</g, '\\u003c') + z;
  });
  h = h.replace(/\b\d+ free exam-style/, `${n} free exam-style`).replace(/<p>\d+ questions, \d+ for each/, `<p>${n} questions, 10 for each`)
    .replace(/: \d+ exam-style multiple-choice/g, `: ${n} exam-style multiple-choice`);
  fs.writeFileSync(file, h);
  console.log(name, n, 'questions; right answer at A/B/C/D:', tally.join('/'), Math.round(h.length / 1024) + ' KB');
}
