# Trips and minigames

A trip is complete when the player guesses something, sees the answer, meets somebody and does something with them. This page says how every trip works. [Venus](Venus/README.md), [Earth](Earth/README.md) and [Mars](Mars/README.md) are worked out in full.

**The minigames of [Earth](Earth/README.md), [Mars](Mars/README.md) and [Venus](Venus/README.md) are in the game since 24 December 2026.** The guess is not, and the other trips are designs. Try the designs here (private): [the Venus trip](https://claude.ai/artifact/VgrPweJ1aQyKEWBpFvYbv1) and [the Mars trip](https://claude.ai/artifact/UQkkWNvGpvRhJEspTr9XvJ).

![Packing for Venera 13](Venus/images/packing.jpg)

## The steps of a trip

| Step | What the player does | Why |
|---|---|---|
| 1. Guess | Chooses one of two answers on the poster, before landing | Somebody who has guessed wants to know |
| 2. Feel | Does one small thing with their hands that shows the answer | You believe what you see happen |
| 3. Meet | Points at the robot of this planet | It asks for help, so there is a reason to play |
| 4. Play | Does the robot's own famous job, together | This is where the learning happens |
| 5. Stamp | Gets the robot's own stamp in the passport, beside the guess | One sentence to remember |

Aim for 4 to 6 minutes, of which 1 to 2 for the minigame. In the try-out of Venus the player waits or reads for a little more than a minute in total. How long children take for the rest is not measured yet.

## Rules for every minigame

1. **"Do it again with me."** The robot asks for help with the job it is famous for. The story is true.
2. **The game is the fact.** You can't win without using what the planet teaches. If the game also works with the fact taken out, it is the wrong game.
3. **One verb.** Pack, aim, listen, choose, catch, block, follow. Each robot has a different one.
4. **A wrong try is funny and useful.** The robot reacts, and says in one sentence why. Nothing is lost, there are no points and there is no "game over".
5. **No clock that rushes.** A clock may show what happens, never how long you are allowed to think.
6. **Pointing is enough.** Everything works with a controller, with a bare hand, standing or sitting, from one spot. In a painted place you can't walk around.
7. **At most 12 words at a time**, on real objects.
8. **Always a way out.** "Not now" is a normal answer, and the robot stays friendly.
9. **A second round turns it around.** Optional: the same things on another planet, where the answer is different.

## One for each robot

Earth, Mars and Venus are in the game. The others are ideas to choose from. Facts are checked (see Sources), the games are not tried out.

| Who | Verb | What you do | What you find out |
|---|---|---|---|
| **[Venera 13](Venus/README.md)**, Venus | Pack | Choose three things that keep it working in the heat. Five more places in the distance to explore | The heat comes from the thick air, from all sides |
| **Mariner 10**, Mercury | Open and close | Open its parasol in the Sun, close it in the shade, and keep it comfortable for one trip around | No air: 430 °C in the Sun, −180 °C at night |
| **[Sputnik 1](Earth/README.md)**, Earth | Listen | Turn a hand antenna until the beep is loudest, and find it among the stars, like the radio amateurs of 1957 | A satellite goes around Earth in about an hour and a half |
| **[Curiosity](Mars/README.md)**, Mars | Choose | Follow a lost river past three places. Point its laser at dusty stones, and choose the ones that water made. Four more places in the distance to explore | Round pebbles show that a river once flowed on Mars |
| **Juno**, Jupiter | Catch | It spins. Press when the storm comes past, and strip by strip the photo grows | Its camera takes a picture while Juno turns, twice a minute |
| **Cassini and Huygens**, Saturn | Block | Turn the big dish towards the grains of ice, so that Huygens stays dry behind it | The rings are pieces of ice, and the dish was a real shield |
| **Voyager 2**, Uranus and Neptune | Follow | Keep pointing at the planet, slowly and steadily, while the picture gets lighter | It is so dark there that a photo takes long, so the whole spacecraft turned along |

Order to build: **Mariner 10** at Mercury is next in [the story](../Characters/Stories.md#the-order), because Venera sends the player there. Its story is in the game since 25 December 2026, its minigame is not made yet. **Juno** is the shortest one.

Watch out with these:

- **Cassini:** the dish was the shield on the first dive between Saturn and the rings, and on a few dives through the inner ring. On most of the others it was not needed, because there was almost nothing there. NASA called it "the big empty". A nice ending for the game: the last time you are ready, and nothing comes.
- **Voyager 2:** following with a steady hand is hard for some players. Make the target forgiving.
- **Curiosity:** we did not find a good source for how far its laser reaches, so don't mention a distance.

## What every trip needs in the game

| Part | State |
|---|---|
| Guess with two keys on the poster | New. The poster (`PlanetPosterView`) has two keys already |
| Invitation to play | The robot asks along with his hand, for travelling only. In a game the first thing that the player takes or points at is the yes: the antenna of Sputnik 1, the first stone of Curiosity. A game without such a thing can use his hand too |
| Start and stop of a game | Done. A game calls `Begin`, `Tell` and `End` of `MinigameController`. The timer is gone (rule 5). The player stays on the surface, and a game can go on while they travel. "Back to space" always ends it |
| What the robot says in a game | Done. Make a `MinigameInfo` in `Assets/Settings/Minigames`, with a name and at most twelve words for each line, and put it in `Minigame` of the planet. Then the words are printed, and the robot repeats the last line after a recenter |
| Things to point at in a game | `PropButton` works for real objects, and tells which hand pressed. With `HidesLandmarks` in the `MinigameInfo`, the player can't point at landmarks by accident |
| Words on things in a game | Done. Put them in `Labels` of the `MinigameInfo`. They are printed together with what the robot says |
| Moods during the game | A character needs two or three extra moods, in its own text file |
| Stamp of the robot, guess and result | The passport is on the branch `feature/passport`. That branch first has to come together with the planet places |

## Sources

[Venera 13](https://en.wikipedia.org/wiki/Venera_13), [the lander of 1975, same family](https://www.russianspaceweb.com/venera75.html), [Venus](https://science.nasa.gov/venus/venus-facts/), [Mercury](https://science.nasa.gov/mercury/facts/), [Mariner 10](https://science.nasa.gov/mission/mariner-10), [Sputnik 1](https://en.wikipedia.org/wiki/Sputnik_1), [radio amateurs and Sputnik](https://www.arrl.org/news/remembering-the-launch-of-sputnik-1-earth-s-first-artificial-satellite), [pebbles on Mars](https://www.jpl.nasa.gov/news/pebbly-rocks-testify-to-old-streambed-on-mars/), [JunoCam](https://www.missionjuno.swri.edu/spacecraft/juno-spacecraft/juno-cam), [Cassini between Saturn and the rings](https://www.jpl.nasa.gov/news/nasa-spacecraft-dives-between-saturn-and-its-rings/), [Cassini through the inner ring](https://www.jpl.nasa.gov/images/pia21620-cassinis-first-d-ring-crossing/), [lead](https://periodic.lanl.gov/82.shtml)
