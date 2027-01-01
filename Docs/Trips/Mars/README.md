# The trip to Mars

![The first three stones](images/first-stones.jpg)

The second complete trip, with the minigame of Curiosity: **follow the lost river**.

**It is in the game since 24 December 2026. Nobody has seen it in a headset, and no child has played it.** What is different from this design is under [In the game](#in-the-game).

- Try the design: https://claude.ai/artifact/UQkkWNvGpvRhJEspTr9XvJ (private). Everything is in metres. If your browser is in a headset, it shows a button "Open in the headset". That button is not tested.
- Rules for all trips: [Trips and minigames](../README.md)

## What the player should know afterwards

**Round pebbles show that a river once flowed on Mars.** This is also the sentence in the passport. It is how the real Curiosity found out, in 2012.

## Step by step

| Step | What happens | Words |
|---|---|---|
| Guess | The poster asks a question, with two equal cream keys. The guess comes out on a slip | "Did Mars ever have rivers? Take a guess!" |
| Feel | Wubbo gives you a mug of cold water. It boils, freezes, and is gone in 10 seconds | "It boils, but it is ice cold!" |
| 13 and older | Wubbo tells [why water boils and freezes at once](../../Levels/explanations.md#mars-why-water-boils-and-freezes-at-once) | "At home the air pushes on the water, like a heavy lid." |
| Meet | Far away in the dry river stands Curiosity. You travel to it | "I follow a river that got lost. Only its stones are left." |
| Play | Three places along the river, three dusty stones at each | "Which one did water make?" |
| 13 and older | After the first place Curiosity tells [what a round stone tells](../../Levels/explanations.md#mars-what-a-round-stone-tells) | "Wind can't do this. Some are as large as a golf ball!" |
| Stamp | A wheel of Curiosity rolls over the page. Its track says J P L in Morse code, as on the real wheels | "You found my river! This is my own stamp." When Wubbo has told what the code means, the page goes into his backpack |
| Afterwards | Optional: point at Curiosity for its own story, or go back to space | "A girl from Kansas gave me my name. She was twelve." |

The answer to the guess comes after the first stop, when the river has come back.

![Cold water boils](images/cold-water.jpg)

## The game

At every stop you do two things, and both are pointing:

1. **Clean.** Point at a stone. The laser of Curiosity blows off the dust, and a label says what you see. You can't do this wrong.
2. **Choose.** Wubbo asks one question. Point at the stone that answers it.

| Stop | Question | Left | Middle | Right |
|---|---|---|---|---|
| First stones | "Which one did water make?" | Little holes: lava | Slanting layers: wind | **Round pebbles: a river** |
| Downstream | "Which pebbles rolled the farthest?" | **Very round** | Sharp corners | A bit round |
| The lake | "Which one is mud from a quiet lake?" | Slanting layers: wind | **Thin, flat layers: a lake** | Round pebbles: a river |

**After a wrong try** Curiosity says in one sentence why, and the label changes from what you *see* to what it *means*: "Little holes" becomes "Made by a volcano". So at the end you have read the stones, also when you only guessed. That stone can't be chosen again, and nothing is lost.

What you learn at one stop helps at the next. The slanting layers come back at the lake, and so do the round pebbles.

**After the right answer** you see what the stones remember:

- First stones: the river comes back and runs around your feet.
- Downstream: it runs on, down to the lake.
- The lake: Curiosity drills a hole, red outside and grey inside. Then the lake fills up while the Sun goes down, and the evening is blue.

![The river comes back](images/river.jpg)
![The lake in the evening](images/lake.jpg)

The page of the passport also shows how many stones were right at once. There are no other points.

## Places in the distance

![The high rock and the dust devil in the distance](images/landing.jpg)

Mars is there to explore. From the landing place you see four more places. They have nothing to do with the river: you only go there because you want to know what it is. Going there is never needed. They open when Curiosity has answered the question of Sputnik, so that they don't break up the story ([One question, eight stops](../../Story/README.md), since 25 December 2026).

| Place | What makes you curious | What you do there | What you learn |
|---|---|---|---|
| **Parachute**, 60 m to the left | Orange cloth that moves in the wind | Point at it. A strong wind lifts it up like a fan | It brought Curiosity down, and the wind still moves it |
| **Shiny rock**, 30 m behind you | A flash of light, every few seconds | Point at it. You see how it fell from the sky, glowed and cooled down | It is iron, from space |
| **Dust devil**, 65 m to the right | A thin tower of dust that wanders around | Point at it. It comes to you and goes right over you | You hardly feel it, because the air is so thin |
| **High rock**, 115 m ahead | The biggest thing in sight, with a stone in balance on top | Throw three stones down. You see the whole river from there | Stones fly twice as far, because Mars pulls less |

Wubbo says two things at every place. Then he asks if you want to go on with the river. In the evening, when the river and the lake are full, you see that from the high rock too. Then the stones splash into the river. Who saw all four places hears that they are a real explorer.

- **After the cold water** Wubbo says that there is a lot to see, and waits 9 seconds. Then he goes on with the story.
- **The arrow and the map** first lead to the river. After that they lead to these places. In the demo they don't count.
- **The sign "Back to space"** stands on the right of the player at the landing place and at Curiosity, not in front of them. In front it would stand between the hand and the dust devil.

![Four places to explore](images/places.jpg)

## Where everything stands

Directions are yaw in degrees from straight ahead, to the right. Eyes at 1.5 m. All places are in [`gale.py`](source/gale.py), and the script writes them to `place.json`.

| What | Where |
|---|---|
| Wubbo | −26, 1.3 m away |
| Three stones | −21, 1 and 22, about 3 m away. They are 80 cm wide, all about the same size, so size gives nothing away |
| Labels | On the ground in front of the stones |
| Curiosity | 55, 5 m away, 2.2 m high like the real one. You look up at it. Its nose points at the stones, 24 degrees beside the player |
| The four places of the story | The landing place, the first stones (24 m on), downstream (26 m more) and the lake (30 m more) |
| The four places to explore | See [Places in the distance](#places-in-the-distance) |

The crater is real 3D for 80 m around, so travelling to landmarks keeps working. The painted places of the other planets can't do that.

## Changed on purpose

- **You can see the laser.** The real one is invisible. And it studies the colours of the light, not the shape of a stone. Blowing off dust is real.
- **The pebbles are bigger.** The real ones were up to 4 cm, about a golf ball. Here they are up to about 14 cm, because you must see their shape from 3 metres.
- **Red table mountains** stand in the crater, and also in the lake. They come from the painted design. The real crater has other hills, such as Mount Sharp, which you see here too.
- **The water is something you imagine.** The river and the lake were there more than three billion years ago, and not in one afternoon.
- **Distances.** The real places are kilometres apart.
- **The parachute** of Curiosity is real, and pictures from space show that the wind moves it. But nobody saw it blow up like this. Its colours are a guess. It was about 15.5 metres wide. Ours is smaller, and torn.
- **The shiny rock** looks like Lebanon, a rock of iron that Curiosity found in 2014. That one is 2 metres wide, about like ours. Nobody saw it fall. Here it comes down without making a crater.
- **The dust devil** is real for this crater, but Curiosity only saw them from far away.
- **The high rock** is made up, like the other table mountains. The stones fly as on Mars, with its real gravity. On Earth the same throw goes half as far.
- **The lava stone** is there as a wrong answer. We have no source for such a stone at this place.
- **The air is thicker than the real one on a clear day,** and a thin haze lies on the ground. Far things get paler, so you see how far away they are.
- **The ground close to the player is rougher** than where it was measured from the painting: the cracks are 1.6 to 1.7 times as deep, and the waves in the sand near the dust devil 2.5 times. Otherwise two eyes don't notice them.
- **A strip of the parachute** hangs on the mast of the camp. Somebody of the camp found it. It shows the wind.
- A real mug of water would do the same, but how fast depends on its temperature. The 10 seconds are made up.

## In this folder

| Folder | What |
|---|---|
| `images/` | Pictures, and the ink of the stamp |
| `page/` | The code of the try-out. [`rules.js`](page/rules.js) has every rule and every sentence in one place. The pictures and models are only in the artifact |
| `source/` | Makes everything again, see below |

| Script | What it makes |
|---|---|
| `gale.py` | The shape of the land, the river and the lake, and where everything stands |
| `build_gale.py` | Blender: paints the ground, the skies and the table mountains |
| `build_stones.py` | Blender: the nine stones of the game and the loose rocks |
| `build_parachute.py` | Blender: lets the cloth of the parachute fall over the rocks, and blows it up |
| `build_sights.py` | Blender: the shiny rock, the shell of the parachute and their skins |
| `build_things.py` | Blender: the mug, the page and the wheel of the stamp |
| `build_stamp.py` | The ink of the wheel |
| `convert.py`, `pack.py`, `build_sounds.py` | Models, pictures and recordings of the game, small enough for the web |
| `build_ground.py`, `net.cpp` | The ground near every stop with its real cracks, stones and heaps of sand, and the heights for the feet. How to compile it is at the top of the script |
| `build_unity.py` | Blender: the same land, stones and things with fewer triangles, for the headset. After `build_ground.py` |
| `shade_balanced.py` | Paints the shadow of the rock in balance into `Mars_Ground_Lookout.jpg`, once after `build_gale.py`. It needs `balanced.npz` from `build_unity.py` |
| `pack_unity.py` | Puts the pictures and models in the right folders of `Assets` |
| `build_game_sounds.py` | The first sounds of the game, such as the laser and the river. The game has [those of ElevenLabs](../../Sound/README.md#things-places-and-games) now |
| `test_rules.mjs` | Checks the rules, the length of every sentence, and that recorded sentences are the same as in `lines.json` |

## In the game

Mars in the game is Gale crater since 24 December 2026. The old Mars surface is still in the project, but nothing uses it any more.

**Different from the try-out:**

| Try-out | Game |
|---|---|
| A guess on the poster, and the answer after the first stop | Not made. No planet has a guess yet |
| The page shows how many stones were right at once | Not made |
| Keys "Let's play!" and "Not now" at the stones | Point at the first stone to say yes. Going to the next place still has "Not now" |
| Curiosity tells its story when you point at it | The same. It tells about its birthday by itself, after the stamp. Then Wubbo tells his secret |
| | New, not in the demo: at the end Curiosity gives an answer for Sputnik, and sends the player on to Venera 13 at [Venus](../Venus/README.md) |
| About 660,000 triangles | 247,000 to 291,000 for a whole place, in all directions together. What the shadows add was not measured again after the ground got its real shape |

The places along the river open one by one. From the next place you can go back to base camp, but not to an earlier stop. The four places in the distance open when Curiosity has answered [Sputnik's question](../../Story/README.md).

| Part | Where |
|---|---|
| The land, with the four places | `Assets/Resources/Places/Mars.prefab`, with `CraterView` and `CraterStop` |
| The order of the game | `RiverView` |
| The places in the distance: what they do, and the order of what Wubbo says | `ParachuteView`, `MeteoriteView`, `WhirlwindView`, `LookoutView`, and `SightsView` |
| The air | `Air.hlsl`, for everything that stands on Mars. `CraterView` sets how thick it is. On all other planets it is 0 |
| Sand that runs with the wind, and slow shade | `GaleLand.shader` and `Gale.hlsl` |
| The shadow of the player on the ground | `PlayerShadowView` |
| A stone, the laser, the mug, the wheel | `DustyStoneView`, `LaserView`, `ColdWaterView`, `WheelStampView` |
| What Curiosity says | `Mouth` on the rover. Its words are low in view, like everybody's: see [One question, eight stops](../../Story/README.md) |
| Pointing for one second, or pressing | `PatientButton` |
| Every sentence, and the words on the labels | `Assets/Settings/Minigames/River.asset`, and `Assets/Settings/Dialogs/River` |
| Pictures and models | `Assets/Art/Planets/Gale` and `Assets/Art/Minigames/River` |

**To change a sentence,** change its file in `Settings/Dialogs/River`. Text on things is printed on one shared sheet when the planet opens. If the sheet is full, the Console shows an error.

**The ground near a stop** is one net of 11,000 to 33,000 triangles. The corners are close together where the player sees a difference, and far apart elsewhere. The painting lies on it from above, so a new height never moves the picture. A mesh has two numbers for every point: how much sand lies there, and how much lighter or darker the painting has to be. Only the ground of the stop where the player stands is shown like this. The other stops show their simple version, with simple rocks.

**The rock in balance** on the high rock is 4 metres high and stands 10 metres from the player. It is 30 cm deep in the ground, so that its foot is broad. The shadow map of the headset ends about there, and the painted ground did not have its shadow, so `shade_balanced.py` adds that: 14 metres long, because the sun is 14 degrees high.

**The edge of the high rock** is not the painted one. The painted rock has deep gullies, and from above the ribs in between look like pointed heaps of sand that hide the depth. Where the player looks over the edge, `broken_edge()` in `build_ground.py` breaks it off in straight pieces, as far back as the gullies: 3.4 to 4.6 metres from the player. Five flat slabs lie on it (`EDGE_SLABS` in `build_unity.py`).

**The parachute** has two waves that run faster in a gust. `ParachuteView` adds up how far they are and gives that to the shader. Never multiply the time of the game with the strength of the wind: after ten minutes the cloth would shake instead of wave.

**Sand that runs with the wind** goes in long, thin and faint streaks (`InRunningSand` in `GaleLand.shader`, worked out per corner of the land). The painted waves lie right across the wind, so short or bright streaks make squares with them.

**The dust in the air** has to stay close to the colour of the sky behind it, at most a fifth lighter. Brighter dust looks like stars or snow by day.

**A new picture for the Quest** needs a width and a height that are a power of two, or `Non-Power of 2` on `To larger`. Otherwise Unity can't compress it. That once made the pictures of Mars 743 MB instead of 274 MB. With the places in the distance they are 369 MB now.

## After the trip

A player who wants to know more points at the stamp of Mars in the passport. Wubbo then shows a lesson of seven slides about this trip, and an eighth for who is 13 or older: see [Learn more](../../Lessons/README.md). When a fact or a size changes here, change it there too.

## Tested

**The game**, in the editor, by a script that points and presses like a player: the whole trip from landing to the last story, a wrong and a right answer at every stop, skipping the mug, "Not now", leaving halfway and coming back, a recenter in the middle, a hand that stays on a stone, and going back to space. Every place in the distance too, by day and in the evening, and with the demo on. At all eight places nothing stands between the hand and another place. The other seven planets still open. The shaders and the scripts also compile for the Quest.

**After the ground got its real shape,** the whole trip and Wubbo's questions ran again in the editor without a fault. After that run only the rocks, the edge of the high rock and the colour of the dust in the air changed. Those were only looked at in pictures.

**Not measured:** how many see-through layers lie over each other now. The tool that counts them also sees the shapes that make the shadow of the player, so its numbers for Mars are wrong.

**Not tested:** the headset. So we don't know the frame rate, how the water feels around your feet, or how well the labels read. Nobody has played it, also no child. That also goes for the places in the distance: does a gust of dust right over you feel nice or scary?

**The try-out**, in a browser on this computer: all 5 ways to answer at every stop, the whole trip with a mouse, the whole trip with only the keyboard, the size of a phone, and less motion switched on.

Somebody who knows all the answers and never looks around needs 2.5 minutes in the try-out. We expect 4 to 5 minutes for a child, but nobody has measured that.

## Still open

- **Do children see the difference between "very round" and "a bit round"?** That is the hardest question of the three. Watch two or three children play the page.
- Does the water around your feet feel nice or scary in the headset?
- Every sentence of Curiosity and Wubbo has a voice since 25 December 2026. Nobody has listened to the new ones yet.
- The places in the distance use sounds that the game already had. The wind in the parachute, the dust devil and the falling rock have no sound of their own yet.
- A second round is not made. An idea: stones from another planet, where rivers are not made of water.

## Sources

[Pebbles of an old stream](https://www.jpl.nasa.gov/news/pebbly-rocks-testify-to-old-streambed-on-mars/), [how deep and how fast](https://www.jpl.nasa.gov/news/nasa-rover-finds-old-streambed-on-martian-surface/), [rounder pebbles rolled farther](https://www.nature.com/articles/ncomms9366), [the laser removes dust](https://www.jpl.nasa.gov/images/pia16819-curiositys-chemcam-removes-dust/), [dunes turned into stone](https://www.jpl.nasa.gov/news/mars-panorama-from-curiosity-shows-petrified-sand-dunes/), [the lake in Gale crater](https://www.jpl.nasa.gov/news/curiosity-peels-back-layers-on-ancient-martian-lake/), [grey inside](https://www.jpl.nasa.gov/images/pia17594-view-into-john-klein-drill-hole-in-martian-mudstone/), [blue evening](https://www.jpl.nasa.gov/news/nasas-curiosity-rover-views-serene-sundown-on-mars/), [water in thin air](https://mars.nasa.gov/education/modules/water_activity5.pdf), [the iron rock Lebanon](https://www.jpl.nasa.gov/images/pia18387-curiosity-finds-iron-meteorite-on-mars/), [the parachute moves in the wind](https://www.jpl.nasa.gov/news/used-parachute-on-mars-flaps-in-the-wind/), [how wide the parachute is](https://www.space.com/20506-mars-rover-curiosity-parachute-video.html), [dust devils in Gale crater](https://www.jpl.nasa.gov/images/pia21483-swirling-dust-in-gale-crater-mars-sol-1613/)
