# Trips and minigames

A trip is complete when the player guesses something, sees the answer, meets somebody and does something with them. This page says how every trip works. [Venus](Venus/README.md), [Earth](Earth/README.md), [Mars](Mars/README.md), [Mercury](Mercury/README.md), [Jupiter](Jupiter/README.md), [Saturn](Saturn/README.md), [Uranus](Uranus/README.md) and [Neptune](Neptune/README.md) are worked out in full, and so is [the way home](Home/README.md). Two trips for after the story are only a design: [a ticket to the space station](Station/README.md), and a second trip on which [the player is the guide](Guide/README.md). The guide trip belongs to the ending, and leads to a design for who wants to do more at home: [Who is next?](Home/who-is-next.md). So is another game for Neptune, [The last bend](Neptune/the-last-bend.md). Who is 13 or older hears more about how everything works: see [One trip, told in two ways](../Levels/README.md).

**The minigames of [Earth](Earth/README.md), [Mars](Mars/README.md) and [Venus](Venus/README.md) are in the game since 24 December 2026, and those of [Mercury](Mercury/README.md), [Jupiter](Jupiter/README.md), [Saturn](Saturn/README.md), [Uranus](Uranus/README.md) and [Neptune](Neptune/README.md) since 26 December.** The guess is not. Try the designs here (private): [the Venus trip](https://claude.ai/artifact/VgrPweJ1aQyKEWBpFvYbv1) and [the Mars trip](https://claude.ai/artifact/UQkkWNvGpvRhJEspTr9XvJ).

![Packing for Venera 13](Venus/images/packing.jpg)

## The steps of a trip

| Step | What the player does | Why |
|---|---|---|
| 1. Guess | Chooses one of two answers on the poster, before landing | Somebody who has guessed wants to know |
| 2. Feel | Does one small thing with their hands that shows the answer | You believe what you see happen |
| 3. Meet | Points at the robot of this planet | It asks for help, so there is a reason to play |
| 4. Play | Does the robot's own famous job, together | This is where the learning happens |
| 5. Stamp | Gets the robot's own stamp in the passport, beside the guess | One sentence to remember |

**Who is 13 or older hears half a minute more** after the step that shows the answer, mostly 2 or 4. Somebody tells how it works inside, with a drawing in the air. See [the nine explanations](../Levels/explanations.md).

Aim for 4 to 6 minutes, of which 1 to 2 for the minigame. In the try-out of Venus the player waits or reads for a little more than a minute in total. How long children take for the rest is not measured yet.

## Rules for every minigame

1. **"Do it again with me."** The robot asks for help with the job it is famous for. The story is true.
2. **The game is the fact.** You can't win without using what the planet teaches. If the game also works with the fact taken out, it is the wrong game.
3. **One verb.** Listen, choose, pack, shine, hold still, keep dry, follow, call. Each planet has a different one.
4. **A wrong try is funny and useful.** The robot reacts, and says in one sentence why. Nothing is lost, there are no points and there is no "game over".
5. **No clock that rushes.** A clock may show what happens, never how long you are allowed to think.
6. **Pointing is enough.** Everything works with a controller, with a bare hand, standing or sitting, from one spot. In a painted place you can't walk around.
7. **At most 12 words at a time**, on real objects.
8. **Always a way out.** "Not now" is a normal answer, and the robot stays friendly.
9. **A second round turns it around.** Optional: the same things on another planet, where the answer is different.

## One for each robot

All eight are in the game. The facts are checked (see Sources), but no child has tried the games yet.

| Who | Verb | What you do | What you find out |
|---|---|---|---|
| **[Venera 13](Venus/README.md)**, Venus | Pack | Choose three things that keep it working in the heat. Five more places in the distance to explore | The heat comes from the thick air, from all sides |
| **[Mariner 10](Mercury/README.md)**, Mercury | Shine | Catch the Sun in Wubbo's mirror, and shine it into a crater that is always dark. Mariner takes a photo of everything you find. Five more places in the distance to explore | There is ice on the planet closest to the Sun, because there is no air to spread the heat |
| **[Sputnik 1](Earth/README.md)**, Earth | Listen | Turn a hand antenna until the beep is loudest, and find it among the stars, like the radio amateurs of 1957. Then you press the button of [its launch](Earth/launch.md) | A satellite goes around Earth in about an hour and a half |
| **[Curiosity](Mars/README.md)**, Mars | Choose | Follow a lost river past three places. Point its laser at dusty stones, and choose the ones that water made. Four more places in the distance to explore | Round pebbles show that a river once flowed on Mars |
| **[Juno](Jupiter/README.md)**, Jupiter | Hold still | It turns around, and takes a holiday photo of you and Wubbo. Who moves gets stretched, and Wubbo jumps at the thunder. So you hold his hand. [Six more places](Jupiter/places.md) in the distance to explore | Its camera takes a photo strip by strip while Juno turns, twice a minute. Every strip is another moment |
| **[Cassini and Huygens](Saturn/README.md)**, Saturn | Keep dry | Ice falls out of the rings. Cassini is the roof of an umbrella, and you hold the pole. Point it at the ice, and catch the large pieces. [Five more places](Saturn/places.md) in the distance to explore | The rings are pieces of ice that slowly rain down on Saturn. And the dish was a real shield |
| **[Voyager 2](Uranus/README.md)**, Uranus | Follow | Point at a moon, and the whole spacecraft turns along while the photo gets lighter. Behind the planet you follow another moon all the way round, and the rings light up. [Five more places](Uranus/places.md) in the distance to explore | It is so dark there that a photo takes long, so the whole spacecraft turned along |
| **[Voyager 2](Neptune/README.md)**, Neptune | Call | It flies far away, and you call it with a ship's horn. Slide the handle until Voyager lights up. Then you lay your hand on its golden record. [Five scary places](Neptune/places.md) for who dares | It hears only one note, and that note changes. So people slide a tone up and down until it answers |

**Every planet has a game since 26 December 2026.** The first and the last one belong together: on Earth you listen to somebody far away, and at Neptune you are the one who calls.

Watch out with these:

- **Following with a steady hand** is hard for some players. At [Uranus](Uranus/README.md) Voyager is slow and heavy, so a hand that trembles hardly matters.
- **Curiosity:** we did not find a good source for how far its laser reaches, so don't mention a distance.

## How things move in the games

A game feels real when things have weight. These rules hold for every game:

1. **Nothing grows out of nothing.** What the robot brings comes out of his backpack in an arc, hangs still for a moment, is set down and hops once: the box with the launch key, the table with the radio, the stones at the high rock. What he takes away goes back the same way. The code is `DOBring` and `DOTakeAway` in `BringTweenExtensions`.
2. **What is hit gives way, in the same frame.** Cassini tips over to where the ice hit it, Venera makes dust when it lands after a hop, and the ground throws up clods when the iron rock falls.
3. **What arrives is caught.** The golden record and the photos slow down before they stop. A folded blanket reaches the front of Venera as a roll, lies around it as a band, and unrolls into a coat.
4. **A sound comes with what you see.** Every clip has some silence before its loud moment. `PlayFrom` in `AudioSourceExtensions` skips that, or the sound starts earlier.
5. **What you can't see is not drawn.** A prop of size zero still costs all its triangles. `Hide` in `BringTweenExtensions` switches off the drawing, not the prop.

**What the places add to it:**

| Place | What you see | Why it is true |
|---|---|---|
| Mercury, the ice | Steam shoots away in straight, thin jets and is gone soon. Frost lands around it | There is no air, so steam can't hang there like a cloud |
| Mercury, the great cliff | Water shoots out of an apple in thin jets, and its skin gets wrinkles | Without air water boils away, also when it is cold |
| Mercury, the crash site | A flash without a sound, and a fan of dust that falls back in clean arcs | There is no air to carry a sound, or to hold the dust |
| Mercury, the sunrise | Long shadows slide over the plain, and go back when the Sun goes back | The Sun stands still for a while there, twice a year |
| Mars, the high rock | In the evening a column of water comes up where the stone falls in the lake | |
| Mars, the shiny rock | A ring of dust runs over the ground, and clods fly up and fall slowly | Mars pulls less |
| Earth, the launch | Grit blows over the ground on both sides, a bit later than the fire | |
| Jupiter's moon Io | A plume rises like an umbrella, and frost falls out of it | There is almost no air, so every bit flies in its own arc |
| Jupiter, the deep | An anchor falls, and its chain rattles faster and faster | Jupiter pulls two and a half times as hard as the Earth |
| Saturn, the waves | You surf on a wave of ice behind a small moon. The ice sprays up from your board and your hand in clean arcs, without a cloud | The moon pulls at the ring. And there is no air, so nothing hangs in it |
| Saturn's moon Enceladus | A snowball goes up very high, and comes back after a long time. Another one goes away with a fountain | You weigh almost nothing there |
| Saturn's moon Titan | Wubbo flies on wings of cloth, and fat drops fall slowly | The air is thick, and you weigh little |
| Saturn's moon Iapetus | Black dust makes a spot, and the spot grows by itself | Black gets warm in the Sun, and then the ice leaves |
| Uranus, the long day | You turn a wheel, and the Sun goes round over the sea of clouds once in 84 years | Uranus lies on its side. So each pole has light for 42 years, and then dark for 42 years |
| Uranus, the big bump | A hit at the side only makes the planet turn faster or slower. High or low, and the whole planet falls over | A push beside the middle tips something over |
| Uranus, the diamond sea | Streaks of all colours slide over the world, and turn along with your hand | Diamond bends blue light more than red light |
| Uranus' moon Miranda | The deck falls slowly, and tea hangs in the air in balls that tremble | Miranda hardly pulls. And when everything falls along, nothing weighs anything |
| Neptune, the golden record | Grains of gold jump out of the line while your hand is cut into it | |
| Neptune, the thunderstorm | The deck sails through dark clouds, and lightning lights them up from behind | Voyager 2 heard lightning here. Nobody has ever seen it |
| Neptune, the gale | The clouds stream past, and Wubbo flutters on a rope that you pull in | The wind blows up to 2,100 kilometres an hour |
| Neptune, the giant | Your own shadow on the clouds, with all your fingers. It gets bigger when you come closer to the lamp | A giant in the mist is your own shadow. You can meet one on Earth too |
| Neptune's moon Triton | A crack runs away under the deck, and then a black fountain blows up. The snow that falls on Wubbo is black | A few degrees warmer, and this ice turns into gas |
| Triton's last day | You pull a planet closer, and the whole moon breaks. Out of the pieces grows a ring | Neptune pulls harder at the near side of its moon than at the far side |
| Neptune, the dark | You put out the last light yourself. First there is nothing, and then the ring | Eyes need time in the dark |

Everything here is small on purpose: at most 80 small particles at a time (180 at the launch), and only at the moment itself. The deck and the player never shake.

## What every trip needs in the game

| Part | State |
|---|---|
| Guess with two keys on the poster | New. The poster (`PlanetPosterView`) has two keys already |
| Invitation to play | The robot asks along with his hand, for travelling only. In a game the first thing that the player takes or points at is the yes: the antenna of Sputnik 1, the first stone of Curiosity. A game without such a thing can use his hand too, and he can hold something out for the player to take. That is a `BackpackThingView`, like the mirror on [Mercury](Mercury/README.md) and the umbrella on [Saturn](Saturn/README.md) |
| Start and stop of a game | Done. A game calls `Begin`, `Tell` and `End` of `MinigameController`. The timer is gone (rule 5). The player stays on the surface, and a game can go on while they travel. "Back to space" always ends it. A game can also be a part of what somebody tells: see [Mercury](Mercury/README.md#in-the-game). It can have a short version for who comes back: see [Jupiter](Jupiter/README.md#in-the-game) |
| What the robot says in a game | Done. Make a `MinigameInfo` in `Assets/Settings/Minigames`, with a name and at most twelve words for each line, and put it in `Minigame` of the planet. Then the words are printed, and the robot repeats the last line after a recenter |
| Things to point at in a game | `PropButton` works for real objects, and tells which hand pressed. With `HidesLandmarks` in the `MinigameInfo`, the player can't point at landmarks by accident. For a place on the side, `KeepsHandsBusy` in its `SightView` does the same as long as the show lasts. For something in the sky there is `SkyPointer`. It takes the hand that points closest to it, and the eyes when no hand does. For something close by it has `AimAt` |
| Words that don't cover the game | Done. Put what the player uses in `InUse` of `PlayerRig`. The words then hang beside something tall, like the horn at [Neptune](Neptune/README.md), and below everything else |
| Words on things in a game | Done. Put them in `Labels` of the `MinigameInfo`. They are printed together with what the robot says |
| Moods during the game | A character needs two or three extra moods, in its own text file |
| Stamp of the robot, guess and result | The stamp is in the passport. The guess and its result are not made yet |

## Sources

[Venera 13](https://en.wikipedia.org/wiki/Venera_13), [the lander of 1975, same family](https://www.russianspaceweb.com/venera75.html), [Venus](https://science.nasa.gov/venus/venus-facts/), [Mercury](https://science.nasa.gov/mercury/facts/), [Mariner 10](https://science.nasa.gov/mission/mariner-10), [Sputnik 1](https://en.wikipedia.org/wiki/Sputnik_1), [radio amateurs and Sputnik](https://www.arrl.org/news/remembering-the-launch-of-sputnik-1-earth-s-first-artificial-satellite), [pebbles on Mars](https://www.jpl.nasa.gov/news/pebbly-rocks-testify-to-old-streambed-on-mars/), [JunoCam](https://www.missionjuno.swri.edu/spacecraft/juno-spacecraft/juno-cam), [Cassini between Saturn and the rings](https://www.jpl.nasa.gov/news/nasa-spacecraft-dives-between-saturn-and-its-rings/), [Cassini through the inner ring](https://www.jpl.nasa.gov/images/pia21620-cassinis-first-d-ring-crossing/), [lead](https://periodic.lanl.gov/82.shtml)
