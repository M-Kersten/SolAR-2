# The ones you meet

On every planet the player meets one character.

![The family](family.jpg)

| Planet | Who | What it is like | State |
|---|---|---|---|
| Mercury | [Mariner 10](#mariner-10) | A quick traveller with a parasol, who sails on sunlight | In the game |
| Venus | [Venera 13](#venera-13) | A tough old diver with good manners | In the game |
| Earth | [Sputnik 1](#sputnik-1) | The smallest and the oldest. Shy, and only says "beep" | In the game |
| Mars | [Curiosity](#curiosity) | Slow, patient, curious about every stone | In the game |
| Jupiter | [Juno](#juno) | A queen in armour, who likes to dance | In the game |
| Saturn | [Cassini and Huygens](#cassini-and-huygens) | A brave parent with a small one on its back | In the game |
| Uranus and Neptune | [Voyager 2](#voyager-2) | An old storyteller, a bit deaf, with a stiff neck | In the game |

**All seven are in the game since 24 December 2026, tested in the Unity editor only. Nobody has seen any of them in a headset yet.**

![Meeting them](in-the-game.jpg)

## Rules for the family

1. **Everyone is real.** Each character is a spacecraft that was really there. Its body parts are its real instruments, so looking at it already teaches something.
2. **Old machines have no screen.** Only the mascot has a face of LEDs. The others look at you through a camera or an antenna, with moving parts of metal.
3. **Wear comes from the place.** Red dust and torn wheels on Mars, bleached cloth at Mercury, burned metal on Venus, dents from ice at Saturn. The mascot stays clean, because he is the guide and comes along.
4. **Everyone wears the badge** of the travel agency: green enamel, sand-coloured rim, the planet in the middle.
5. **Same build.** One mesh, one material, the shader `SolAR/Mascot`, and coral only as a small accent. The mascot brings its own light. The ones that live on a planet have "Light From The Sun Of The Planet" switched on in their material, or they look like a cut-out.
6. **The story is true.** What a character does comes from what really happened to it. What we made up is written down here, under "Changed on purpose".
7. **Everyone has its own light.** The ring in the eye has one colour for each character, so the player knows it from far away.

Most of them are also the spacecraft to find in [the planets as places](../Planets/README.md). Two are different: that page has Pioneer 10 at Jupiter and Pioneer 11 at Saturn. Those two look the same, so Juno and Cassini took their place.

**At the end of the game everybody is together,** as figures of starlight in the night sky. Those are the same models with the same moods: see [The way home](../Trips/Home/README.md).

## Meeting them

**Nobody waits at the landing place.** Everybody hangs out somewhere, and the player goes there to meet them. From the landing place you see the character small in the distance, busy with its own thing. Point at it, and the robot asks if you want to go there. Then it is about 3 metres away.

| Who | Seen from | Hangs out |
|---|---|---|
| Curiosity | Base camp on Mars | Further on in the landscape |
| Venera 13 | The landing place on Venus, 16 metres away | At its drill site, where it feels how hard the rock is |
| Mariner 10 | The landing place on Mercury, above a crater in the distance | At the edge of that crater, 15 metres further on |
| Juno | The red storm, 78 degrees to the right | Between the thunderclouds on the night side of Jupiter |
| Cassini | The rings of Saturn | In the gap between Saturn and its rings, where it dived 22 times |
| Voyager 2 | High above Uranus | Close to the clouds |
| Voyager 2 | The white clouds of Neptune | Next to the dark storm that it saw in 1989 |
| Sputnik 1 | The meadow on Earth. You don't see it, you hear it beep on the radio | High in the evening sky of 1957. It comes down when you have found it in the game [Listen](../Trips/Earth/README.md) |

The rules for a new one:

- **The direction stays the same.** Who is 42 degrees to the right in the distance is 42 degrees to the right up close. So the trip feels like coming nearer.
- **There are two of them:** a small one in the place where the player lands, with "Is Far Away" on in `SpacecraftView`, and the one to meet. They are never there at the same time.
- **Far away is 15 to 25 metres**, against something dark or light enough to notice it. Further away a dark spacecraft disappears in a dark sky.
- **On Mercury the player walks there** (`PaintedWalkView`, two `PaintedSpot`s in `Mercury.prefab`). The crater that you see from the landing place is really the one that you come to: both are paintings of the same landscape.
- It waits with its hello until the clouds around the deck are gone.
- **Somebody who only comes when the player has done something**, such as Sputnik 1, has no landmark. `TurnsUpAt` in its `LandmarkInfo` says where that happens, so the map keeps the player there. The game tells the passport that they met (`PassportController.Remember`).

| What the player does | What happens |
|---|---|
| Lands, and points at it in the distance | It notices, and says hello from afar. The robot asks to go there |
| Arrives, and looks around | The character does its own thing. After 16 seconds the robot's sign says who is there |
| Looks at it | It is surprised, says hello, and then stays curious. In between it does one of its acts |
| Points at it | Its name tag hangs in front of it. The robot flies to its other side and tells a fact on his sign, and the character does its next act |
| Comes close | Only Sputnik 1 minds: within 1.75 m it shuts its lid |

The parts:

| Part | What it does |
|---|---|
| `Assets/Prefabs/Characters/<Name>.prefab` | The character, with `SpacecraftView` |
| `Assets/Art/Planets/<Name>/` | Model, textures, material, and `<Name>.txt` with its moods and stories |
| `Assets/Resources/Places/<Planet>.prefab` | Has the character in it, as a `LandmarkView` with "Is Nearby" on. Where the deck sails, it is in the prefab of that place: `Jupiter_Night`, `Saturn_Gap`, `Uranus_Clouds` and `Neptune_Spot`. It flies off when the deck leaves |
| `Neighbor` in the settings of a planet | Its name and what the robot says about it. It points at a `LandmarkInfo`, not at the character, or the pictures would always be in memory |
| `CharacterView` | What all of them share: moods, looking at the player, blinking, springs. `CuriosityView` and `SpacecraftView` decide when to tell which story |

### How Wubbo moves and talks

| What | How | Where |
|---|---|---|
| His eyes follow his voice | They get larger and wider with every word, from the loudness of the recording | `RobotVoice`, `MascotFaceView`, `VoiceLoudness` |
| He talks with his hands | Gestures that take turns, for as long as the line lasts. Never with a hand that the player has to point at | `RobotGestures` |
| He looks at what he talks about | At the player, then for a moment at the thing or at who is talking. When he waits for an answer he looks at the player most of the time | `RobotAttention` |
| He sees the hand that comes | When the player reaches for him he looks at that hand and stays where he is | `RobotAttention`, `RetrobotView` |
| He is glad | When the player takes his hand he tilts his head 11 degrees and makes a very small jump | `RobotHead`, `RobotFlight` |
| He does not fly past the face of somebody who is talking | Then he crosses low, .36 m under the eyes of the player | `RobotOnPlanetView` |
| He stays calm close to the player | He flies around them with the poster of a planet at about 45 degrees per second, and halfway he passes .7 m lower. Within 1.5 m of the player he stays below 2.5 m/s, and he always starts from rest | `PlanetPosterView`, `PropTweenExtensions.DOFlyCalmly` |
| He lets go of nothing that he brings | When the player selects a planet or leaves while he holds the stamp or the settings box, he goes on with that first | `BotController` |
| Where he hangs, it gets a bit darker under him | `ContactShadeView`, also under Curiosity and Venera | The prefabs |

**His flame knows where it is.** A `SurroundingsView` on the root of a place says `Air`, `Cold`, `Vacuum` or `Water`. Without one it is air.

| Surroundings | The flame |
|---|---|
| `Air` | Blue heart, a white tail, and a few little clouds of steam that stay behind and are gone in half a second |
| `Cold` | More steam, that stays longer |
| `Vacuum` | Dim and wide, as real rockets have it, and no steam |
| `Water` | No flame. He blows bubbles |

In the room of the player he never leaves steam behind.

### The text file of a character

Change a mood or a story here, without touching code.

```
[Body]
Neck: Body 34 14          these parts turn towards the player, at most 34 degrees aside and 14 up or down
Eyes: EyeL 14, EyeR 14    and the eyes do the rest, at most 14 degrees
Springs: Lid 9 .6         how quickly a part moves, and how little it bounces (1 = not at all)
Temper: Breath 2.3, Nod 1.2    seconds for one breath (3.7 for most), and how much it nods while it talks. Depth is how deep it breathes

[Stories]
Welcome: Surprised .8, Hello 4.5, Curious 8-12    moods, with their time in seconds. 8-12 is a different time every time
Act: Beep 7, Happy 2.5                            the same name on more lines: they take turns
Act: Sad 3

[Moods]
Hello: Looks, Lid -25 0 0, PupilWide=70, Swing=8, ~Ear1 0 0 18
```

| In a mood | Meaning |
|---|---|
| `Head 4 0 15` | Nods 4 degrees down, turns 0 degrees, and leans 15 degrees to its own left |
| `+Hat 0 .06 0` | Moves in metres: to its own left, up, and forward |
| `WingL1 @60 12` | The wing that points 60 degrees to the left goes down by 12 degrees |
| `~Ear1 0 0 18`, `~+Body 0 .015 0` | Swings that much around its place. `Swing=8` is how fast |
| `Looks`, `Looks=Eye` | Looks at the player, with all eyes or only this one |
| `PupilWide=70`, `PupilSmall=100` | The size of the pupil |
| `Spin=48` | Turns all the time, in degrees per second |
| `Bursts=2.6` | The swinging comes and goes: a few times, and then a rest, together 2.6 seconds. For waving and laughing |
| `Quick` | All parts start at once and without a run-up. For a fright, and for a mood that a game counts the seconds of |
| `Still` | Holds its breath and only looks at the player. For a photo |

What nobody has to write down, because everybody does it (`CharacterView`, `CharacterJoint`):

- **No two parts start together.** The eyes go first, the neck .05 s later, and then every part a bit after the one it hangs on.
- **A large turn has a run-up:** first a bit the other way, 3 to 5 degrees.
- **It breathes,** half a degree in its neck and one in its arms. Its eyes make up for that, so they stay on the player.
- **It talks with its body.** It nods .12 s before a loud word, at most 4 degrees, and its lamp goes along. That follows the recording: see [the voices](Stories.md).
- **It listens.** When Wubbo or somebody else talks it looks at them for 1 to 2 seconds, then back at the player, and blinks in between.
- **It notices** when the player looks at it again after 7 seconds: wide pupils, head up.

`SpacecraftView` knows the stories `Alone`, `Welcome`, `Stay`, `Meet`, `Act` and `Hide`. `Stay` can also have more versions, and they take turns. A mistake in the file gives an error that names the word it stumbles over.

## Curiosity

Slow, patient, curious about every stone. It has been at work alone since 2012 and is glad that somebody comes by.

| Part | What it does in the game | What it is |
|---|---|---|
| Eye | Two shutters and a pupil make the expression | ChemCam, a telescope with a laser |
| Two cameras below the eye | | Mastcam, the photo cameras |
| Six-sided dish | Moves like an ear | The antenna for Earth |
| Arm | Waves, points, drills, takes selfies | Drill, brush, camera and a sensor for stone |
| Tail | Moves a little | The nuclear battery |
| Wheels | J P L in Morse code, and torn holes | The same on the real one |

Changed on purpose: shorter body, bigger head and wheels, the eye glows, and the shutters do not exist on the real rover.

### In the game

![Curiosity on Mars](Curiosity/curiosity-on-mars.jpg)

It stands at the landmark "Curiosity" on Mars, in the place of the old rover: `Assets/Prefabs/Curiosity.prefab`, inside `MarsSurface.prefab`. `CuriosityView` gives it its moods.

| What the player does | What it does |
|---|---|
| Nothing, or somewhere else | Drills, and now and then looks around |
| Points at it | Is surprised, then looks at the player with its head to one side |
| Says "Not now", or points away | Hopes for a moment, is sad, and goes back to work |
| Arrives | Waves, is happy, then stays curious. In between it works and takes a selfie |
| Leaves | Looks after the player sadly, then goes back to work |

Good to know:

- The import makes the model twice as big, so that it has the size of the real rover.
- Its wheels stand on the bumps of that one spot, with the angles saved in `MarsSurface.prefab`. When it moves to another place, the wheels, the bogies and the drill have to be fitted again.
- **It faces the stones and the player.** At every stop along the river its nose points at the stones, and the player stands 24 degrees beside that, so they see its face, its badge and its arm. Until 28 December 2026 it stood with its back to them. The heaps of sand around its wheels belong to this place and this direction: who turns it, makes the ground again with `build_ground.py`.
- Its mast can turn 165 degrees, like the real one, so it can also follow a player who walks around it.
- The moods `Sleep` and `Stone` from `poses.txt` are not used yet, and it makes no sound.

### Numbers

34,960 triangles, one material, 28 bones, 2 shape keys for the pupil. Its textures are 4096 px. The mascot has 24,946 triangles. In the model file it is 1.2 m high, 1.16 m wide and 1.5 m long, about half the real rover. On the Quest, colour and relief are 4096 px and the mask is 2048 px, in ASTC 6x6.

### Facts to use

| Fact | Source |
|---|---|
| Landed in Gale crater in August 2012, weighs 899 kg, six wheels of about 50 cm | [Wikipedia](https://en.wikipedia.org/wiki/Curiosity_(rover)) |
| Drove 38.07 km up to 11 October 2026. This number keeps growing | [NASA](https://science.nasa.gov/blogs/mars/2026/10/12/nasas-perseverance-sets-off-world-record-for-total-distance-driven/) |
| Its wheels print J P L in Morse code, and it measures its distance with that | [JPL](https://www.jpl.nasa.gov/news/rover-leaves-tracks-in-morse-code/) |
| On its first birthday on Mars, engineers let an instrument hum "Happy Birthday" | [NASA](https://svs.gsfc.nasa.gov/11331) |

## Mariner 10

![Mariner 10](Mariner10/mariner10-design.jpg)

Always on its way to somewhere else, and always back again: it flew past Mercury three times. It holds up its parasol and squints.

| Part | What it does | What it is |
|---|---|---|
| Two eyes | Can look in two directions | Two telescopes with TV cameras |
| Parasol | Goes up when it is happy, and down when it is hot | A sunshade of cloth, with the nozzle of the rocket engine through the middle |
| Two wings | Wave, and turn like sails | Solar panels. It steered on the push of sunlight |
| Tail | Moves a little | Two magnetometers on a long arm |
| Dish | Points and nods | The antenna for Earth |

Changed on purpose: the parasol stands on a stick above its head, the telescopes are much bigger, and they turn apart. On the real one they moved together.

**Its game is [Light in the dark](../Trips/Mercury/README.md).** The player shines sunlight into the crater, and Mariner takes a photo of what they find. It looks where the light goes: any game can ask that of a character with `SpacecraftView.LookAt`. The cord with the photos hangs from its body and not from its wings, because those move, and then a photo hung in front of its eyes.

## Venera 13

![Venera 13](Venera13/venera13-design.jpg)

Built for 32 minutes and worked for more than two hours. It is proud of that, and it lifts its hat to visitors.

| Part | What it does | What it is |
|---|---|---|
| Eye | Looks out of a round window | The camera, behind thick glass |
| Lens cap | Is its eyebrow, and its eyelid when it sleeps | The cap that flew off after the landing |
| Hat | Goes up to say hello | A disc that braked its fall, with the antenna on top |
| Ears | Listens to the ground with one hand up | Microphones |
| Arm | Lifts the hat, waves, points | An arm that pressed on the ground, to feel how hard it was |
| Drill | Goes down when it works | A drill that took a sample |

Changed on purpose: the arm has an elbow and a hand, the window is one big eye in front, and the hat comes off.

**Its twin, Venera 14,** stands 24 metres from it since 25 December 2026. It is the same model with another number and more dust, and it sleeps until the player points at it. Then it does what the real one did: its arm wants to feel the ground, and comes down on its own lens cap. That cap is a part of the same model, cut loose. In reality the twin stands about 950 km away. `Venera14/source/build_twin.py` makes its colours.

## Sputnik 1

![Sputnik 1](Sputnik1/sputnik1-design.jpg)

The first of all of them. It does not know what a visitor is. The lid goes up a little, two lamps look out, and when the player comes too close it shuts again.

| Part | What it does | What it is |
|---|---|---|
| Ball | Opens and shuts | Two half balls of polished metal with 36 bolts |
| Four antennas | Are its ears and arms | The antennas that sent the beep |
| Two lamps | Are its eyes | Made up |

**Its story is [the launch](../Trips/Earth/launch.md).** Inside the nose of the rocket its antennas lie flat along its body, in the mood `Fold`. When it is free they spring open.

Changed on purpose: the real one had no camera, no lamps to look with, and never opened. **Tell the player that**, for example: "I could not see anything. I could only say beep."

## Juno

![Juno](Juno/juno-design.jpg)

Named after the goddess who could look through the clouds of Jupiter. It turns slowly all the time, so it dances. When the radiation is strong, it closes its armour.

| Part | What it does | What it is |
|---|---|---|
| Helmet | Is its head | The vault: walls of titanium of 1 cm around the computers |
| Eye | One big eye with a visor | JunoCam. People on Earth voted on what it photographed |
| Crown | Moves with the head | The big antenna |
| Skirt | Goes up when it dances, and closes around it in danger | Three wings with solar cells |
| Three passengers | Ride along | Small figures of Jupiter, Juno and Galileo |

**Its game is [Hold still!](../Trips/Jupiter/README.md)** It takes a photo of the player and Wubbo, strip by strip, while it turns around. For that it has a mood of its own, `Photo`: looking straight ahead, or the photo would be crooked.

Changed on purpose: the vault sits on a neck, the camera is much bigger and in the vault, each wing has three panels, and the figures stand outside.

## Cassini and Huygens

![Cassini and Huygens](Cassini/cassini-design.jpg)

Goes first through the rings, with its dish in front, and looks over the edge. Little Huygens sits behind it in the bowl of its own heat shield and looks along.

| Part | What it does | What it is |
|---|---|---|
| Dish | A shield. The badge is in the middle | The antenna of 4 m. It really was a shield against the dust of the rings |
| Two eyes | Look over the shield, or hide behind it | One wide camera and one that sees far |
| Golden coat | Shines | Blankets of thin plastic against heat, cold and small stones. It is not gold |
| Huygens | Peeps, jumps, hides | The lander that went to the moon Titan |

**Their game is [Ring rain](../Trips/Saturn/README.md).** Ice falls out of the rings, and Cassini is the roof of an umbrella that the player holds. For that it has three moods of its own. On the pole its back is to the player: `Umbrella` keeps its head low, so you can see past it, and lets Huygens look back at you. `UmbrellaHit` is when ice falls in its dish, and `Bow` is when it forgets that the dish is full of snow.

Changed on purpose: the cameras sit on a neck that slides, and Huygens has an eye and never leaves. In real life it landed on Titan in January 2005. A good question for the player: "Where is Huygens now?"

## Voyager 2

![Voyager 2](Voyager2/voyager2-design.jpg)

The only one that was ever at Uranus and at Neptune, so the player meets it twice. It has a lot to tell, and now and then it looks back to where the Earth is.

| Part | What it does | What it is |
|---|---|---|
| Head | Turns slowly, with the whole neck | The arm with the cameras, which got stuck after Saturn |
| Golden horn | An ear trumpet | An instrument that measures warmth |
| Dish | Stands behind its head and turns to a sound | The antenna for Earth |
| Golden record | On its chest | The record with greetings in 55 languages |
| Tail | Hangs down | Three nuclear batteries |

**Its game at Uranus is [Turn along](../Trips/Uranus/README.md).** You point at a moon, and Voyager turns along with its whole body to take a photo. For that it has one mood of its own: `Photo` keeps its head still and looks through the camera.

**Its game at Neptune is [Can you hear me?](../Trips/Neptune/README.md).** It flies far away and looks the other way, and you call it with a ship's horn. Later its golden record comes off its chest, and you lay your hand on the back. So the record is a real thing there, with a holder of three hooks, and not a part of the paint any more.

Changed on purpose: the head is bigger and on the middle of the body, and the record is in front. The horn is not an ear. It is a bit deaf because one of its two receivers is broken.

## The other six in numbers

| | Triangles | Bones | Width, length, height in the file | Colour of its light |
|---|---|---|---|---|
| Mariner 10 | 20,806 | 20 | 1.85 x 1.07 x 1.29 m | green `#9be27a` |
| Venera 13 | 28,366 | 11 | 0.91 x 0.95 x 1.16 m | sea green `#5fe0c0` |
| Sputnik 1 | 15,072 | 10 | 0.99 x 0.93 x 0.82 m | amber `#ffc266` |
| Juno | 24,064 | 17 | 1.77 x 1.81 x 1.18 m | violet `#a79bff` |
| Cassini and Huygens | 26,984 | 18 | 1.87 x 1.19 x 1.21 m | light blue `#7fd0ff` |
| Voyager 2 | 17,048 | 14 | 2.25 x 1.13 x 1.36 m | salmon `#ff8f6e` |

Each has one mesh, one material, three textures of 4096 px and 2 shape keys for the pupil. Curiosity has 34,960 triangles and the mascot 24,946, so all of them are within what the Quest already draws. In the game, colour and relief are 2048 px and the mask is 1024 px, because the player stays about 3 metres away. Venera 13 is one and a half times as big as in the file, the others are the same size.

## Facts of the six

| Fact | Source |
|---|---|
| Mariner 10 was the first to use the gravity of one planet to reach another, and it steered on sunlight. It passed Mercury in March 1974, September 1974 and March 1975 | [NASA](https://science.nasa.gov/mission/mariner-10), [Wikipedia](https://en.wikipedia.org/wiki/Mariner_10) |
| It found that Mercury has a magnetic field. That was a surprise | [NASA](https://www.nasa.gov/solar-system/45-years-ago-mariner-10-first-to-explore-mercury/) |
| Venera 13 landed on 1 March 1982. It was built for 32 minutes and worked for at least 127, at 457 °C and 89 times the air pressure on Earth | [Wikipedia](https://en.wikipedia.org/wiki/Venera_13) |
| It sent the first colour photos from the ground of Venus, and it had microphones. "The first sound from another planet" is often written, but sources do not agree, so do not say it | [Wikipedia](https://en.wikipedia.org/wiki/Venera_13), [Space.com](https://www.space.com/18551-venera-13.html) |
| Sputnik 1 was launched on 4 October 1957. 58 cm, 83.6 kg, 36 bolts, four antennas. It beeped for about three weeks and burned up in January 1958 | [Wikipedia](https://en.wikipedia.org/wiki/Sputnik_1), [NASA](https://www.nasa.gov/history/sputnik/index.html) |
| Juno has been at Jupiter since July 2016. The Sun is 25 times weaker there than at the Earth. Three figures of Jupiter, Juno and Galileo are on board | [Wikipedia](https://en.wikipedia.org/wiki/Juno_(spacecraft)), [NASA press kit](https://www.jpl.nasa.gov/news/press_kits/juno/spacecraft) |
| People could vote on what its camera looked at. That has stopped | [JPL](https://www.jpl.nasa.gov/news/public-to-choose-jupiter-picture-sites-for-nasa-juno/) |
| Cassini dived 22 times between Saturn and its rings, the first time with its dish as a shield. It ended in Saturn on 15 September 2017 | [NASA](https://science.nasa.gov/mission/cassini/grand-finale/grand-finale-orbit-guide), [NPR](https://www.npr.org/sections/thetwo-way/2017/04/26/525696238/cassini-spacecraft-starts-weaving-between-saturn-and-its-rings) |
| Its coat looks like gold, but it is a clear amber layer on shiny cloth | [NASA](https://science.nasa.gov/mission/cassini/thermal-blankets/) |
| Huygens landed on Titan on 14 January 2005. No landing was ever farther from the Earth | [JPL](https://www.jpl.nasa.gov/news/huygens-ground-truth-from-an-alien-moon/) |
| Voyager 2 passed Uranus in January 1986 and Neptune in August 1989. No other spacecraft was there | [JPL](https://www.jpl.nasa.gov/news/30-years-ago-voyager-2s-historic-neptune-flyby/) |
| It carries greetings in 55 languages, and in December 2026 it still works | [NASA](https://science.nasa.gov/mission/voyager/golden-record-contents/greetings/), [Wikipedia](https://en.wikipedia.org/wiki/Voyager_2) |

## Build it again

Every character has a folder `source` with a script that makes the model and the textures, and `poses.txt` with the angles of the moods. `robotkit.py` holds the tools for all of them, and `family.py` what the six share: colours, the eye, dishes, gold foil, wings, wear and the badge.

```bash
SIZE=4096 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P Docs/Characters/Curiosity/source/build_curiosity.py -- "$PWD/Assets/Art/Planets/Curiosity"
```

The other six work the same way. This makes Voyager 2 in a folder of your choice, in about a minute:

```bash
SIZE=4096 SAMPLES=64 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P Docs/Characters/Voyager2/source/build_voyager.py -- "$HOME/Desktop/Voyager2"
```

`poses.txt` is the first version of the moods, for the pictures on this page. The game reads [the text file in `Assets/`](#the-text-file-of-a-character).
