// The rules and the words of the game, without anything that you see. Every sentence is at most 12 words.
// At every stop lie three dusty stones, from left to right. `see` is what the laser shows, `made` is what you learn about it.
export const STOPS = {
  stream: {
    arrive: 'Three dusty stones! Point at one. I blow off the dust.',
    ask: 'Which one did water make?',
    stones: [
      { name: 'Stone on the left', see: 'Little holes', say: 'Little holes, everywhere. Like a sponge!', made: 'Made by a volcano', why: 'Those holes were gas bubbles. This was hot lava!' },
      { name: 'Stone in the middle', see: 'Slanting layers', say: 'Slanting layers of sand. Pretty!', made: 'Made by the wind', why: 'Wind blew this sand into a dune. No water needed.' },
      { name: 'Stone on the right', see: 'Round pebbles', say: 'Pebbles! Round ones, stuck together.', made: 'Made by a river', right: true },
    ],
    win: 'Yes! Rolling in water makes stones round.',
    fact: 'They are too heavy for the wind. A river rolled them.',
    vision: 'Look! More than three billion years ago, a river ran here.',
  },
  downstream: {
    arrive: 'More river stones! Point at them, and I clean them.',
    ask: 'Which pebbles rolled the farthest?',
    stones: [
      { name: 'Stone on the left', see: 'Very round', say: 'As round as eggs!', made: 'Rolled very far', right: true },
      { name: 'Stone in the middle', see: 'Sharp corners', say: 'Ouch! Sharp corners.', made: 'Hardly rolled', why: 'Sharp corners! These broke off close by.' },
      { name: 'Stone on the right', see: 'A bit round', say: 'The corners are a bit round.', made: 'Rolled a bit', why: 'They rolled a bit. Look for even rounder ones!' },
    ],
    win: 'Yes! The longer they roll, the rounder they get.',
    fact: 'So this water came from far away, down from the mountains.',
    vision: 'And there it goes! But where did all that water end up?',
  },
  lake: {
    arrive: 'The river stops here. What was this place? Let\'s clean stones!',
    ask: 'Which one is mud from a quiet lake?',
    stones: [
      { name: 'Stone on the left', see: 'Slanting layers', say: 'Slanting layers. I know that one!', made: 'Made by the wind', why: 'Slanting layers again. That was a dune, made by wind.' },
      { name: 'Stone in the middle', see: 'Thin, flat layers', say: 'So thin and flat! Like the pages of a book.', made: 'Made by a lake', right: true },
      { name: 'Stone on the right', see: 'Round pebbles', say: 'Round pebbles again!', made: 'Made by a river', why: 'Pebbles are heavy. The river dropped them before the lake.' },
    ],
    win: 'Yes! Mud sinks slowly in still water, layer on layer.',
    fact: 'Wait, I drill a hole. Red outside, but grey inside!',
    vision: 'We found it. There was a big lake in this crater!',
  },
};
export const WAY = ['stream', 'downstream', 'lake'];

/** What happens when you point at a stone after the question. */
export function answer(stop, i) { const { stones, win } = STOPS[stop], s = stones[i]; return s.right ? { won: true, say: win, label: s.made } : { say: s.why, label: s.made }; }

export const SAY = {
  guess: 'Did Mars ever have rivers? Take a guess!',
  mug: 'This mug has cold water in it. Take it and watch!',
  boils: 'It boils, but it is ice cold!',
  gone: 'The air here is too thin. Water boils, freezes and is gone.',
  why: 'So no rivers now. But long ago? Let\'s ask Curiosity!',
  visit: 'Shall we visit the rover Curiosity?',
  hello: 'Oh! A visitor! Do you want to see a rock?', // Recorded: voices/visitor.mp3
  lost: 'I follow a river that got lost. Only its stones are left.',
  help: 'Shall we help Curiosity find the lost river?',
  later: 'That is fine. Point at me when you want to go on.',
  follow: 'The river went that way. Shall we follow it?',
  guessed: { yes: 'So your guess was right: Mars had rivers!', no: 'Surprise! Mars did have rivers, long ago.' },
  blue: 'Look at the Sun. On Mars, the evening is blue!',
  stamp: 'You found my river! This is my own stamp.',
  code: 'Its wheel prints dots and stripes. Are those beeps?',
  beeps: 'Beeps? My wheels write beeps in the sand. Dots and dashes!', // Recorded: voices/beeps.mp3
  morse: 'It is Morse code for J P L, where they built it.',
  end: 'Point at Curiosity for its story, or go back to space.',
};
/** After the stamp: point at Curiosity again and again. All of these are recorded. [voice, words, mood] */
export const STORY = [
  ['girl', 'A girl from Kansas gave me my name. She was twelve.', 'Curious'],
  ['name', 'Before I left, she wrote her own name on me.', 'Happy'],
  ['birthday', 'After one year here, I hummed Happy Birthday. To myself.', 'Lonely'],
  ['thanks', 'Nobody was here to sing along. So thanks for coming!', 'Happy'],
  ['good', 'It\'s a good name. I stop for every stone.', 'Working'],
  ['sputnik', 'Tell Sputnik: I came after you, and I\'m still driving.', 'Happy'],
  ['russian', 'One of my tools is Russian. It looks for water underground.', 'Working'],
  ['venera', 'Venera speaks Russian. Ask if there is any water on Venus!', 'Curious'],
];
export const LEARNED = ['Round pebbles show', 'that a river once', 'flowed on Mars.'];
