import { THINGS, SAY, venus, mercury, LEARNED } from '../page/rules.js';
const all = Object.keys(THINGS); let bad = 0; const fail = t => { bad++; console.log('FAIL', t); };
const choose = (list, n) => n === 0 ? [[]] : list.flatMap((x, i) => choose(list.slice(i + 1), n - 1).map(r => [x, ...r]));
const sets = choose(all, 3), results = sets.map(s => [s, venus(s)]);
if (sets.length !== 20) fail('20 sets');
if (results.filter(([, r]) => r.won).length !== 1) fail('one answer');
for (const [s, r] of results) if (!r.won && (!r.back || !s.includes(r.back) || ['shell', 'blanket', 'ice'].includes(r.back) || r.minutes >= 32)) fail(s + JSON.stringify(r));
if (choose(all, 2).filter(s => mercury(s).won).length !== 1) fail('one Mercury answer');
for (const s of choose(all, 2)) { const r = mercury(s); if (!r.won && ['parasol', 'foil'].includes(r.back)) fail('Mercury ' + s); }
const lines = [...Object.values(SAY).flatMap(v => typeof v === 'string' ? [v] : Object.values(v)), ...results.flatMap(([, r]) => [r.say, r.tip]), ...choose(all, 2).flatMap(s => [mercury(s).say, mercury(s).tip])];
for (const l of new Set(lines)) if (l.split(/\s+/).length > 12) fail(l.split(/\s+/).length + ' words: ' + l);
// How many tries does a player need who never picks a thing again that came back, and otherwise guesses?
const tries = [], worst = {}; for (const first of sets) for (let run = 0; run < 400; run++) { let set = [...first], out = new Set(), n = 1; for (;;) { const r = venus(set); if (r.won) break; out.add(r.back); set = set.filter(t => t !== r.back); const left = all.filter(t => !set.includes(t) && !out.has(t)); set.push(left[Math.random() * left.length | 0]); n++; } tries.push(n); worst[n] = (worst[n] || 0) + 1; }
console.log('tries, average', (tries.reduce((a, b) => a + b) / tries.length).toFixed(2), worst, '| lines', new Set(lines).size, '| longest', Math.max(...lines.map(l => l.length)), 'letters');
console.log(bad ? bad + ' problems' : 'all rules hold');
