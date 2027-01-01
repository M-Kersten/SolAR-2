# The last bend

![Three ways past Neptune: too low, just right and too high](images/bend.svg)

**A design on paper, 28 December 2026. Nothing of this is built.** It is another game for Neptune, instead of [Can you hear me?](README.md). Voyager 2 wants to go to the moon Triton, but it can't steer that far. So Neptune has to bend its path, and you choose how close it flies past.

- What is in the game now: [The trip to Neptune](README.md)
- Rules for all trips: [Trips and minigames](../README.md)
- The story around it: [One question, eight stops](../../Story/README.md)

## What the player should know afterwards

**A planet can bend your path, without any fuel. The closer you pass, the more it bends.**

And one thing to feel: this was the last planet. After this bend there is only the dark, and Voyager is still going.

## Why this game

| | Can you hear me? | The last bend |
|---|---|---|
| Verb | Call | Bend |
| It is about | Voyager's ear | What a planet does |
| Could it be at another planet? | Yes | No. This bend is why Neptune was the last one |
| It looks like | The game on Earth: there you also search for the right spot | No other game |

- **Everybody already talks about it.** Mariner, Juno, Cassini and Voyager all tell about "Mariner's trick", and the player never gets to do it. Here they do, at the very last planet.
- **Triton gets a part.** Wubbo tells that it flies the wrong way around, and you never see it.
- **The feeling stays.** Voyager looks back at its last planet, and then tells about the two weeks of silence. "So far away is not the same as gone" gets stronger, because you sent it there yourself.

**What we lose:** the first and the last game belong together now. On Earth you listen, and at Neptune you call. That is why the horn stays, for who comes back. See [What happens to the horn](#what-happens-to-the-horn).

## Step by step

| Step | What happens | Words |
|---|---|---|
| Meet | Voyager is at the dark storm, as now. It looks at a small light in the sky | "See that moon? That's Triton. I wanted to go there." |
| The problem | It lets out one little puff of gas, and moves one centimetre | "I had gas for a tiny push. Not for a whole bend." |
| To the other side | The deck goes through the clouds. Now you see all of Neptune, as big as a beach ball a metre and a half away. On the right hangs Triton. Voyager is a small light on the left | "Neptune can bend my path. You choose how high I pass." |
| Choose | You point above Neptune. A thin drawn line comes in from the left, at the height of your hand. It is straight, and stops above the planet. Hold still for a second, and Voyager goes | "Point above Neptune, and hold still." |
| It flies | It goes faster and faster towards Neptune, and leaves the straight line. Behind it a new line is drawn, and that one bends | Nobody talks |
| Missed | See [Wrong tries](#wrong-tries). The bent line stays, thin and pale. So with every try you know more | "Almost! Closer by, it pulls harder." |
| Just right | The line bends around Neptune, right to Triton. Wubbo flies the same bend around your head, and gets dizzy | "It bends! It bends! Right to Triton!" |
| At Triton | The deck goes through the clouds again. Triton hangs close by, pink and white. A dark plume shoots up out of the ice | "That's a geyser. Eight kilometres high, and ice cold!" |
| Looking back | Behind Triton hangs Neptune. Both are thin crescents, as on one of Voyager's real photos | "I looked back once more. That was my last planet." |
| The silence | Voyager tells about 2023, with the lines that are there already | "Then it was quiet. For two weeks we missed each other." |
| The record | As now: the greeting for Sputnik, and your hand on the golden record | "Put it on the back. There is still room." |

**The line that you draw is straight on purpose.** If it showed the bend, you would only have to lay it on Triton, and nobody would find out anything. Now you guess, look, and guess better.

**The gap between the straight line and the bent one is Neptune.** That is the whole fact, in one picture.

## Wrong tries

Nothing can go wrong, there is no clock, and there are no points.

| What you do | What happens |
|---|---|
| Too high | It bends, but not enough, and flies past Triton into the dark. A bit later it comes back from the left: "I hardly felt it. I was too far away." |
| Just too high | Wubbo: "Almost! Closer by, it pulls harder." |
| Too low | Voyager dives into the clouds, and comes out on the other side with a tuft of cloud on its dish: "Brr, clouds! A bit higher, please." |
| Two wrong tries | From then on more heights are good. Wubbo points at the lines that are still there: "Look at the old lines. Go in between!" |
| Your hand trembles | Around a good height the line stays where it is |
| Look, and don't point | Your eyes are the hand then |
| Do nothing | After 7 seconds Wubbo says again what to do. After 15 seconds the line goes to a good height by itself |
| Open the passport | Everything waits. Voyager waits too, halfway along the bend |
| Leave in the middle of it | Everything is as before. Next time the game starts again |

## How big and how high

`source/bend_path.py` works this out, and draws the picture at the top. Everything is in degrees, for the eyes of the player, so sitting and standing are the same.

| | |
|---|---|
| Neptune | 18 degrees wide. The middle is 8 degrees above the horizon |
| Triton | 25 degrees to the right of it and 9 degrees lower, so just below the horizon |
| Where Voyager comes in | 38 degrees to the left of Neptune |
| Heights that you can choose | 11 to 25 degrees above the middle of Neptune |
| Heights that are good | 14 to 18 degrees: more than a quarter of all heights |
| After two wrong tries | 14 to 20 degrees |
| One flight | About 6 seconds. All of it is a guess until somebody plays it |

**The bend is the real one.** Voyager 2 passed Neptune at 1.18 times its radius from the middle, and its path bent 54 degrees. The game uses the same pull and the same speed, so the line has the real shape. It also gets faster and slower like the real one: 1.6 times as fast at the lowest point.

**Too high never means straight on.** Neptune is so heavy that even the highest path in the game bends 36 degrees. So nobody may say "I flew straight on" there.

## All new lines

At most 12 words and 70 characters, in both languages. None of these has a voice yet.

| # | Who | When | English | Dutch |
|---|---|---|---|---|
| 1 | Voyager | Meet | See that moon? That's Triton. I wanted to go there. | Zie je die maan? Dat is Triton. Daar wilde ik heen. |
| 2 | Voyager | The problem | I had gas for a tiny push. Not for a whole bend. | Ik had gas voor een duwtje. Niet voor een hele bocht. |
| 3 | Wubbo | The problem | Then how did you get there? | Hoe ben je er dan gekomen? |
| 4 | Voyager | Other side | Neptune can bend my path. You choose how high I pass. | Neptunus kan me ombuigen. Kies jij hoe hoog ik langskom. |
| 5 | Wubbo | Choose, and hint | Point above Neptune, and hold still. | Wijs boven Neptunus, en hou stil. |
| 6 | Voyager | Too high | I hardly felt it. I was too far away. | Ik voelde het amper. Ik was te ver weg. |
| 7 | Wubbo | Just too high | Almost! Closer by, it pulls harder. | Bijna! Dichterbij trekt hij harder. |
| 8 | Voyager | Too low | Brr, clouds! A bit higher, please. | Brr, wolken! Iets hoger, graag. |
| 9 | Wubbo | Two wrong tries | Look at the old lines. Go in between! | Kijk naar de oude lijnen. Ga ertussenin! |
| 10 | Wubbo | Just right | It bends! It bends! Right to Triton! | Hij buigt! Hij buigt! Recht naar Triton! |
| 11 | Voyager | Just right | Without any gas. Neptune did that for me. | Helemaal zonder gas. Dat deed Neptunus voor me. |
| 12 | Wubbo | Just right | So that's Mariner's trick! Now I get it. | Dus dat is de truc van Mariner! Nu snap ik hem. |
| 13 | Voyager | At Triton | That's a geyser. Eight kilometres high, and ice cold! | Dat is een geiser. Acht kilometer hoog, en ijskoud! |
| 14 | Voyager | Looking back | I looked back once more. That was my last planet. | Ik keek nog één keer om. Dat was mijn laatste planeet. |
| 15 | Wubbo | Looking back | And after that? | En daarna? |
| 16 | Voyager | Looking back | Only the dark. And I'm still going. | Alleen nog het donker. En ik vlieg nog steeds. |
| 17 | Voyager | Again, later | Once more? Triton has moved on. | Nog een keer? Triton is alweer verder. |

**Lines that stay as they are:** the hello, all lines about 2023 and the shout, "I turned back", what Wubbo says about the silence, the greeting, and everything about the record. They have voices already.

## What happens to the horn

It moves from the story to the replay. `ShoutView` already has a short version with one note (`PlayAgain`), and it is already one of the short stories.

| When you point at Voyager later | What you get |
|---|---|
| The first time | The horn. Voyager says the lines that explain it: "You be the dish! I'll look away, and you call me." and "I hear only one note. When I light up, you have it." |
| After that | Its short stories, the horn and the bend, in turns |

The second time that you play the bend, **Triton hangs somewhere else**, so you need another height. That is rule 9: a second round turns it around.

## What is there already, and what is new

| There already | New |
|---|---|
| A story in parts, with a place for a game (`StorytellerView`, `StoryGameView`). Changing the game is a setting in `Neptune_Spot` | `BendView`, the order of the game |
| Going to two other sides in the middle of a story, as in [the launch](../Earth/launch.md) (`GoAround` and `ComeAround` of `SailingDeckView`) | Two more sides in `Neptune_Spot`: Neptune from far away, and Triton close by |
| A planet as a ball that turns, with a glow of air: Uranus from a distance (`SolAR/Sky Ball`) | Neptune in the same way, from `Neptune_Color` |
| A painted sky of stars (`paint_space stars`) | |
| Where the player points, with a hand or with their eyes (`SkyPointer`), and holding still | |
| Drawn lines in the style of the map (`DrawnRingView`) | A drawn line that isn't a circle |
| A spacecraft that is a light in the distance (`FarGuestView`) | It follows a path, instead of going straight |
| Soft puffs (`Puff.shader`) | The plume, and the tuft of cloud on the dish |
| The record, with everything around it | It has to work on the side of Triton |
| | Triton, with the map that NASA made from Voyager's photos. **Ask the user first, as for every photo of NASA** |

**The flight needs no physics engine.** It is one small sum per frame, and the script has it already.

## Changed on purpose

- **Triton is much closer.** In reality it was almost five times as far from Neptune as here. At the real distance you would have to turn your head to find it.
- **Six seconds instead of hours.** The real Voyager needed more than five hours from Neptune to Triton.
- **The clouds.** A real spacecraft that dives into Neptune doesn't come out again. Voyager has seen a lot, so here it only gets wet.
- **Voyager didn't choose at the last moment.** People on Earth aimed it years before, with tiny pushes.
- **The plume is bigger.** Eight kilometres is very little on a moon that is 2,700 kilometres wide. At the real size you would not see it.
- **The two crescents** are on a photo of three days later, from almost five million kilometres away. Here you see them from Triton.
- **Voyager didn't see the geysers right away.** People found them in the photos, weeks later.

## What can go wrong

- **It becomes guessing.** If players try heights at random, they get to Triton without knowing why. Look at the second try: is it better than the first? If not, the straight line and the bent one have to be clearer.
- **Two times through the clouds.** That is 16 seconds of waiting. At Uranus it is the same, but this comes late in the game.
- **A lot to look at, from left to right.** The whole path is 63 degrees wide. Voyager must never leave the view unseen, so Wubbo looks along.
- **The record feels far from home.** It works at the storm now. Beside Triton there is other light, and the gold may look dull there.
- **It is one more thing that nobody has seen.** See the next part.

## The order to build it

1. **First play the horn on the headset.** Nobody has done that yet. If it is great there, this can wait.
2. **Only the ball, the line and the flight,** in an empty dark sky and without voices. If making it bend isn't fun, stop here.
3. The side of Triton, with the crescents.
4. Move the horn to the replay, and try the record beside Triton.
5. The voices: 17 lines in two languages. They cost credits, so ask first.

**When it is built, this changes too:** the row of Neptune and the line about the first and the last game in [Trips and minigames](../README.md), the table in [One question, eight stops](../../Story/README.md), the part about Neptune in [Stories](../../Characters/Stories.md), and the name of the game in [Characters](../../Characters/README.md).

## Not decided yet

1. **The horn:** keep it for who comes back, or take it out? This design keeps it.
2. **Triton as a place:** only in this story, or also as a place on the map that you can go back to? This design has it only in the story.

## Where the facts come from

| Fact | Source |
|---|---|
| The path: 29,232 km from the middle of Neptune at the closest point (about 4,900 km above the clouds of the pole), at 27 km per second, and 54 degrees of bend. It passed Triton at 39,700 km, 5 hours and 14 minutes later | Worked out from [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/), Voyager 2 (-32) seen from Neptune, 20 to 31 August 1989 |
| It passed over the north pole, and five hours later Triton | [NASA](https://www.nasa.gov/history/30-years-ago-voyager-2s-historic-neptune-flyby/) |
| The pull of Neptune sent it to Triton, and then out of the solar system to the south | [PDS, mission description](https://pds-rings.seti.org/voyager/mission/) |
| It corrected its course with small pushes | [JPL](https://www.jpl.nasa.gov/news/voyager-2-spacecraft-completes-last-change-of-course-maneuvers) |
| The photo of the two crescents | [NASA](https://science.nasa.gov/resource/crescents-of-neptune-and-triton/) |
| A plume of nearly eight kilometres | [JPL](https://www.jpl.nasa.gov/images/pia14448-tritons-dark-plume/) |
| The geyser was found in the photos, and told on 2 October 1989 | [JPL](https://www.jpl.nasa.gov/news/voyager-2-discovers-eruption-on-triton/) |
| Triton is the only large moon that goes around the wrong way, and it is −235 degrees there | [NASA](https://science.nasa.gov/neptune/moons/triton) |
| The map of Triton, from Voyager's photos | [NASA](https://science.nasa.gov/photojournal/map-of-triton) |

**Still to look up:** where the plumes are on that map, and how Neptune and Triton really hung beside each other on the photo of the crescents.
