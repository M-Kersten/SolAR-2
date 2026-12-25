// Only for testing: runs the scene without waiting for the screen
export async function run(ms, stop) { while (!window.trip) await new Promise(r => setTimeout(r, 100)); let t = window.testClock ??= performance.now(); const { trip } = window; trip.renderer.setAnimationLoop(null); const draw = trip.renderer.render; trip.renderer.render = () => {}; for (let i = 0; i < ms / 40; i++) { t += 40; trip.step(t); await new Promise(r => { const c = new MessageChannel(); c.port1.onmessage = r; c.port2.postMessage(0); }); if (stop?.()) break; } trip.renderer.render = draw; window.testClock = t + 1; trip.step(t + 1); return trip.targets().map(t => t.id).join(' '); }
const has = id => window.trip.targets().some(t => t.id === id);
/** Points at something as soon as that is possible, and says when it never is. */
export async function act(id, ms = 30000) { await run(ms, () => has(id)); if (!has(id)) throw new Error(`${window.trip.W.moment}: can't point at ${id}, only at ${window.trip.targets().map(t => t.id).join(' ')}`); window.trip.act(id); await run(200); }
/** Plays one stop: cleans the stones in this order, and then gives these answers. */
export async function play(stop, order, answers) {
  const { trip } = window, bad = []; trip.go(stop); for (const i of order) await act('stone-' + i);
  await run(20000, () => trip.state.clean.length === 3); if (trip.state.clean.join() !== order.join()) bad.push('clean ' + trip.state.clean);
  for (const [n, i] of answers.entries()) { await run(30000, () => trip.targets().length > 0 && trip.targets().length <= 3 && trip.state.clean.length === 3); if (n && has('stone-' + answers[n - 1])) bad.push('wrong stone stays ' + answers[n - 1]); await act('stone-' + i); }
  await run(60000, () => has('yes') || trip.W.moment !== stop); if (stop !== 'lake' && !has('yes')) bad.push('no question after ' + answers); if (stop === 'lake' && trip.W.moment !== 'stamp') bad.push('no stamp'); if (trip.state.tries !== answers.length) bad.push('tries ' + trip.state.tries); return bad;
}
export const RIGHT = { stream: 2, downstream: 0, lake: 1 };
export async function playAll(stop) { const right = RIGHT[stop], [a, b] = [0, 1, 2].filter(i => i !== right), bad = []; for (const [order, answers] of [[[0, 1, 2], [right]], [[2, 1, 0], [a, right]], [[1, 0, 2], [b, right]], [[2, 0, 1], [a, b, right]], [[0, 2, 1], [b, a, right]]]) try { bad.push(...await play(stop, order, answers)); } catch (e) { bad.push(e.message); } return bad; }
