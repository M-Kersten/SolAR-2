// Only for testing: runs the scene without waiting for the screen
export async function run(ms, stop) { while (!window.trip) await new Promise(r => setTimeout(r, 100)); let t = window.testClock ??= performance.now(); const { trip } = window; trip.renderer.setAnimationLoop(null); const draw = trip.renderer.render; trip.renderer.render = () => {}; for (let i = 0; i < ms / 40; i++) { t += 40; trip.step(t); await new Promise(r => { const c = new MessageChannel(); c.port1.onmessage = r; c.port2.postMessage(0); }); if (stop?.()) break; } trip.renderer.render = draw; window.testClock = t + 1; trip.step(t + 1); return trip.targets().map(t => t.id).join(' '); }
const choose = (list, n) => n === 0 ? [[]] : list.flatMap((x, i) => choose(list.slice(i + 1), n - 1).map(r => [x, ...r]));
/** Plays every choice of things through the real scene, by the same targets that a player presses. */
export async function playAll(moment, n) {
  const { trip } = window, bad = [], ends = {}, ids = Object.keys(trip.W.things), ready = () => trip.targets().some(t => t.id === 'go');
  await run(3000); const winners = [];
  for (const set of choose(ids, n)) {
    trip.go(moment); await run(6000, ready); if (!ready()) { bad.push('no start ' + set); continue; }
    for (const i of set) { trip.act(i); await run(1100); }
    const spare = ids.find(i => !set.includes(i)); trip.act(spare); await run(300); if (trip.state.set.length !== n || !trip.W.go.ready) bad.push('full ' + set);
    trip.act('go'); await run(400); const gone = () => ready() || trip.W.moment !== moment; await run(26000, gone);
    const after = trip.W.moment !== moment ? 'won, on to ' + trip.W.moment : 'again'; ends[after] = (ends[after] || 0) + 1;
    if (after === 'again') { const back = set.filter(i => !trip.state.set.includes(i)); await run(900); if (back.length !== 1 && !(back.length === 0)) bad.push('back ' + set + ' > ' + back); if (Object.values(trip.W.things).some(t => t.on !== trip.state.set.includes(t.id) || t.packed.visible === t.on || t.worn[0].g.visible !== t.on)) bad.push('looks ' + set); if (Math.abs(trip.W.hand.userData.minutes) > .01) bad.push('dial'); }
    else winners.push(String(set));
  }
  if (winners.length !== 1) bad.push('winners ' + winners.length);
  return { bad, ends, winners };
}
