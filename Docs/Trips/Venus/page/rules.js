// The rules and the words of the game, without anything that you see. Every sentence is at most 12 words.
export const THINGS = {
  shell: { name: 'Strong shell' },
  blanket: { name: 'Thick blanket' },
  ice: { name: 'Ice bag' },
  parasol: { name: 'Parasol', learned: 'Heat comes from all sides' },
  fan: { name: 'Fan', learned: 'It blows hot air' },
  foil: { name: 'Gold foil', learned: 'Only works without air' },
};
export const ORDER = ['parasol', 'shell', 'foil', 'fan', 'blanket', 'ice']; // How they lie in the suitcase, row by row
export const BUILT_FOR = 32, LASTED = 127;

// Round 1: Venus. Three things. `back` is what Venera gives back, so that one place is free for the next try
const NOT_HERE = {
  parasol: 'The heat comes from the air on all sides, not the Sun.',
  fan: 'Phew! That fan blows hot air at me, like an oven.',
  foil: 'Gold foil only works in space. Here the hot air touches it.',
};
export function venus(set) {
  const has = thing => set.includes(thing), wrong = set.filter(thing => NOT_HERE[thing]);
  if (!has('shell')) return { minutes: 1, crushed: true, say: 'Oof! The air here pushes 89 times as hard as on Earth.', tip: 'I need something strong around me.', back: wrong[0] };
  if (wrong.length) return { minutes: has('blanket') ? 27 : has('ice') ? 14 : 6, say: NOT_HERE[wrong[0]], tip: has('blanket') ? 'So close! Try something else.' : 'Try something else.', back: wrong[0], learned: wrong[0] };
  return { minutes: LASTED, won: true, say: 'Two hours and seven minutes! Just like in 1982.', tip: 'A strong ball, a thick blanket and a cold start.' };
}

// Round 2: Mercury. The same suitcase, two things. What failed on Venus works there, because there is no air
const NOT_THERE = {
  shell: 'Too heavy! There is no air there, so nothing pushes me.',
  fan: 'There is no air there. A fan has nothing to blow!',
  ice: 'That helps until it melts. The Sun keeps shining.',
  blanket: 'That soaks up the sunlight. I want to keep it off me.',
};
export function mercury(set) {
  const wrong = set.find(thing => NOT_THERE[thing]);
  return wrong ? { say: NOT_THERE[wrong], tip: 'What keeps the sunlight off me?', back: wrong }
    : { won: true, say: 'Yes! Without hot air around me, shade really helps.', tip: 'Mariner 10 took a parasol to Mercury too.' };
}

export const SAY = {
  guess: 'Which planet is hotter: Mercury or Venus? Take a guess!',
  lead: 'This rocket is made of lead. Take it and hold it out.',
  melted: 'Lead melts at 327 °C. Here it is 464, day and night!',
  guessed: { venus: 'Good guess! Venus is even hotter than Mercury.', mercury: 'Mercury is closer to the Sun. But Venus is hotter!' },
  why: 'Why? Let\'s ask my friend over there.',
  hello: 'Hello! I am Venera 13. I landed here in 1982.',
  built: 'They built me for 32 minutes here. I lasted two hours!',
  ask: 'Can you pack my suitcase as well as they did?',
  help: 'Shall we help Venera 13 pack?',
  choose: 'Pick three things for me.',
  hint: 'What helps against hot air on all sides?',
  go: 'Here I go. Watch the clock!',
  bell: 'That is 32! Nobody expected more.',
  air: 'Thick air holds the heat, like a blanket around the planet.',
  more: 'One more? My friend flies to Mercury, close to the Sun.',
  mercury: 'No air there, only bright Sun. Pick two things for that.',
  there: 'Mercury: 430 °C by day, and no air at all.',
  stamp: 'You are a real packer. This is my own stamp!',
  end: 'Where shall we go next?',
  later: 'That is fine. Point at me when you want to play.',
};
export const LEARNED = ['Thick air makes', 'Venus the hottest', 'planet.']; // As in Assets/Settings/Passport.asset
