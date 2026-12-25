// The rules without a picture: node test_rules.mjs
import { STOPS, WAY, answer, SAY, STORY, LEARNED } from '../page/rules.js';
import { existsSync, readFileSync } from 'node:fs';
const bad = [], long = (t, n = 12) => { if (t.split(' ').length > n) bad.push(`${t.split(' ').length} words: ${t}`); };
for (const stop of WAY) {
  const s = STOPS[stop], right = s.stones.filter(x => x.right);
  if (s.stones.length !== 3 || right.length !== 1) bad.push(stop + ' needs three stones and one right answer');
  s.stones.forEach((x, i) => { const r = answer(stop, i); if (!r.say || !r.label || !!r.won !== !!x.right) bad.push(`${stop} ${i}`); if (!x.right && !x.why) bad.push(`${stop} ${i} has no reason`); [x.say, x.why, x.see, x.made].filter(Boolean).forEach(t => long(t)); });
  [s.arrive, s.ask, s.win, s.fact, s.vision].forEach(t => long(t));
}
if (new Set(WAY.map(s => STOPS[s].stones.findIndex(x => x.right))).size !== 3) bad.push('the right answer lies at the same place twice');
Object.values(SAY).flatMap(t => typeof t === 'string' ? [t] : Object.values(t)).forEach(t => long(t)); STORY.forEach(([, t]) => long(t)); long(LEARNED.join(' '));
const recorded = readFileSync(new URL('../../../Characters/Voices/lines.json', import.meta.url), 'utf8'); for (const t of [SAY.hello, SAY.beeps, ...STORY.map(s => s[1])]) if (!recorded.includes(JSON.stringify(t).slice(1, -1))) bad.push('not recorded: ' + t);
const passport = new URL('../../../../Assets/Settings/Passport.asset', import.meta.url); if (existsSync(passport)) console.log('passport now:', readFileSync(passport, 'utf8').match(/10 kg suitcase[^\n"]*/)?.[0]);
console.log(bad.length ? bad.join('\n') : 'all rules are right'); process.exit(bad.length ? 1 : 0);
