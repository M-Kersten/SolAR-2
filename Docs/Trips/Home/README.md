# The way home

![Everybody is in the sky, and so are you](images/sky.jpg)

The end of the whole game. In the meadow of 1957 it becomes night. Everybody you met lights up among the stars, one after the other, and tells Sputnik what they answered. The last empty place is for you.

**This ending is in the game since 26 December 2026.** Before that, the answers only came out of the old radio, and the user asked for something more momentous. It is tested in Unity on the Mac. Nobody has seen it in a headset yet.

- The story that ends here: [One question, eight stops](../../Story/README.md)
- The meadow itself: [the Earth trip](../Earth/README.md)
- A quiet moment just before it, a design with a small test: [The thin line](the-thin-line.md)
- What comes after it: [one page](#the-page-after-it) explains it. The trip itself is still a design: the player becomes [Sputnik's guide](../Guide/README.md), and then takes a real question home: [Who is next?](who-is-next.md)

## What the player should know afterwards

**One small satellite began it, many came after it, and you can be next.** The game never says that in a sentence. You see it: one thread of light goes from the first one to the last one, and then on to you.

## Why this ending

At every stop the player collected one answer. At the end all of them come together in one view, and that view stays. It is the first time that you see everybody at the same time.

It is also the first time that you see yourself. On eight planets you looked at others. Now somebody up there moves when you move.

## Step by step

| Step | What happens | Words |
|---|---|---|
| Down | The deck sinks into the evening of 1957. The old radio starts by itself, and Sputnik comes down | "It's 1957 down here. Somebody is beeping!" |
| 1. Night | The last light goes out, and the stars come out, the brightest ones first. The Milky Way appears over your head. The lanterns and the windows of the house stay lit, and other music begins | "We asked everybody. Listen." |
| 2. Six answers | A spark leaves the antenna of the radio and flies up. There stars light up, lines go from one to the next, and then you see who it is. They say their answer from up there, and everybody who is there already looks at them | "I came after you, and I'm still driving." |
| 3. The first word | It becomes quiet. Then Sputnik says its very first word | "Privet!" |
| 4. Together | All six beep back, from left to right. Together that is one chord, and with every beep a thread of light gets to the next one | |
| 5. The passport | The last line is written | "Who is next?" |
| 6. The last place | There is a circle around an empty place in the middle. Point at it and hold still. A spark leaves your own hand, and there you are, as an astronaut. Wubbo comes to stand beside you, and the thread goes on until it reaches you | "There is still one place up there. Point at it!" |
| 7. Wave | The astronaut moves like you, as in a mirror. Raise your hand: everybody waves back, and stars fall all over the sky | "That's you! Wave, and they all wave back." |
| 8. The last words | It is quiet again. Now and then one more star falls | "Eight planets. And only this one has you on it." |

| 9. What is next | Wubbo takes a screen out of his backpack and rolls it out. See [below](#the-page-after-it) | "On the next trip, you are the guide!" |

The sky stays when the story is over. Who closes the page with the menu button can look and wave for as long as they like. Then Wubbo asks if you want to fly on.

![A spark leaves the old radio](images/spark.jpg)

![Venera 13 answers](images/venera.jpg)

![A place for you, and one for Wubbo](images/you.jpg)

## The page after it

![The page below the night sky](images/page.jpg)

**One page explains the next trip, and has two keys.** It is in the game since 1 January 2027. The user asked for exactly this: "just an explanation page that appears right after the finale with the option to go back to the kiosk or continue (which is coming soon)".

| On the page | |
|---|---|
| Picture | Sputnik at the mug of water on Mars, where that trip begins |
| The rules | **1.** Sputnik says something that is wrong. **2.** You point at something that proves how it really is. **3.** Sputnik gets it, and you stamp |
| **To the kiosk** | Goes back to the kiosk. All planets are open there |
| **Continue**, coming soon | Looks worn out. Press it, and Wubbo says: "I still have to pack for that trip. It comes soon!" |

- **It is the screen of the [lessons](../../Lessons/README.md),** so the player knows it already. It hangs low enough to see the friends above it.
- **Wubbo tells the same four things as the page,** for who doesn't like to read. He stops as soon as you press a key.
- **Nothing happens by itself.** The page stays until you choose, and nobody talks through it.
- An earlier version, of 31 December 2026, explained the trip with planets and a flag among the stars. The user found it too much, and it didn't make clear how the trip works. It is gone. Of its 13 recorded lines this page uses five, and the other eight wait in `lines.json` under `next-trip-ideas`.

**When the guide trip is there,** let `NextTripPageView` prepare the key Continue as a working one, and go there with `OnPressed`. Then take "Coming soon" off the key and the last sentence off the page.

## Everything has a reason

- **The order from left to right is the order of your journey,** the same as in the passport.
- **The stars fall because you wave.** It is the biggest moment of the whole game, so it is something that you do yourself. They all come from one point, as in a real shower of shooting stars.
- **Everybody has the colour of their own name.** The words low in view have that colour too.
- **The beeps are the chord of the music:** C, F and A, twice. It is Sputnik's own beep, but everybody has their own height.
- **It is night, but not scary.** The house has light, the lanterns burn, and Wubbo is close to you. With every friend in the sky it becomes a little lighter on the deck.
- **The figure in the middle is not a drawing of a child.** It is the travel suit that you wear in the photos of [Juno](../Jupiter/README.md). So everybody can be that astronaut.

## For everybody

| What you do | What happens |
|---|---|
| Point at the empty place with a hand or a controller | A circle fills in one second. No pinching, no button |
| Only look at it | That works too. It takes four seconds, and starts after the words, so you can still raise your hand |
| Do nothing | After nine seconds it goes on by itself. Nobody misses their place |
| Open the passport | The next spark waits until you close it |
| Leave in the middle of it | It becomes evening again. The next time that you come home, it starts from the beginning |
| Don't wave, or can't raise a hand | Three and a half seconds after the words everybody waves to you anyway, and the stars fall too. Your astronaut still turns its head with you |

- The sky stands still. Only the sparks, the falling stars and the friends move.
- Nothing flashes. The night takes seven and a half seconds, and a friend unfolds in about three. The shower takes about nine, and every star in it glides for more than a second.
- You sit or stand, and you never have to turn around. The arc goes from 60 degrees on the left to 60 degrees on the right, and up to 45 degrees high.
- From the empty place on, the beams out of your hands are off, because they would be stripes through the stars. In the passport you have them back.

## Changed on purpose

- **There are no such constellations.** The figures are the characters of the game, made of stars.
- **The faint stars and the Milky Way are painted,** and don't stand where they really stood. The bright ones that you already saw in the evening do: those are the stars of October 1957.
- **The Milky Way is much brighter,** and has more colour than your eyes would see.
- **It is 1957, and the answers come from long after that.** The meadow is the past, and the sky is everything that came after it.

## In the game

| Part | Where |
|---|---|
| The order of everything, and all waiting times | `HomecomingView`, in `Assets/Resources/Places/Earth_Meadow.prefab` |
| The sky with everybody in it | `NightSkyView`, in `Assets/Resources/Places/Earth_Night.prefab`. It is only loaded for the way home |
| Evening becomes night | `NightfallView`. One number, `_Nightfall`, goes from 0 to 1, and every painted shader knows what to do with it |
| Light of the stars on the land | `_Starlight`, set by `NightfallView`: the fuller the sky gets, the more you see of the meadow. The plants, the mist and the smoke there also have a night of their own |
| The edge of the picture, where the land meets the sky | `Earth_Night_Rim.mat`. `NightfallView` puts it on when the evening begins to fall, otherwise that edge keeps the colours of the evening |
| Somebody made of stars | `StarFigureView`, and `StarFigure.shader` |
| Everything drawn with light: stars, lines, sparks, the thread | `StarPenView`, and `StarPen.shader`. All of it is one mesh, made again in every frame |
| Who is up there, their voice, their beep and their wave | `SkyFriendView` |
| Your own figure, and Wubbo's | `PlayerFigureView` and `RobotFigureView` |
| The spark, the thread and the falling stars | `SkySparkView`, `SkyThreadView` and `ShootingStarView`. The shower is `Shower` in the last one, and `Celebrate` of `NightSkyView` waits for the wave |
| Where you point in the sky, with a hand or with your eyes | `SkyPointer`, the same as at [Uranus](../Uranus/README.md) |
| The page after it | `NextTripPageView`, on `NextTripPage` in `Assets/Prefabs/TripProps.prefab`. Its words and picture are in `Assets/Settings/Lessons/NextTrip.asset`. `HomecomingView` opens it with `OpenNextTrip` of `MenuController` |
| Other music for a special moment | `PlayMusic` of `MinigameController`. It stays until you leave the planet |
| Every sentence | `Assets/Settings/Minigames/Homecoming.asset`, and `Assets/Settings/Dialogs/Homecoming` |
| Pictures | `Assets/Art/Places/Textures/Night`, and the two that begin with `Earth_Night` in the folder above it |

**The friends are the real characters.** They are not drawings, but the same models that you met, four to ten times as large and 40 metres away. So they look around, talk and wave with the moods they already had. Only their paint is gone: `StarFigure.shader` draws them as an engraving of light. It first draws the shape without colour, or you would see the back of everybody through their front.

**You and Wubbo are twins of what is on the deck.** `PlayerFigureView` copies the travel suit as in a mirror, and `RobotFigureView` copies the bones of Wubbo. When he turns his head, his figure does that too.

**Everything together is 362,000 triangles**, counted all around the player on 28 December 2026. It was 686,000, because each figure is drawn twice. It is not measured on a headset. Two things keep it light:

- **The figures have their own meshes**, `Star_Shapes.asset`, with about a third of the triangles of the real characters. Only their eyes are complete, or those rings of light would get corners. After a change in the model of a character, make its star shape again from that model with `MeshLodUtility` of Unity.
- **When it is completely dark, `NightfallView` swaps the plants** for `Earth_Night_Shapes.asset`: only the leaves and stalks that catch the light of a lantern, and the people in front of the lit windows. The dust of the evening goes away too. Nobody sees that happen.

**A skin of 1024 pixels is enough up there.** `pack_star_skins.py` puts the relief, the light of the eye and the brightness of the paint of each character in one small picture. The large ones don't have to be in memory.

**To hear the words outside the game:** [the way home](../../Characters/Voices/listen/way-home.mp3).

**To change who hangs where,** move the friends in `Earth_Night.prefab`, and the points under `Thread` with them.

## Still to do

- **Its own music.** It uses the waltz of the solar system now. A piece that grows with every friend would make it even bigger. The sound of the falling stars is the one of a new stamp, low and high at the same time.
- **A headset.** Look at three things first: do you see the lines in the figures, is the arc not too wide to look at, and does your astronaut follow your hands well.
- **Children.** Do they discover the waving by themselves? Do they know who everybody is?

## In this folder

| Folder | What |
|---|---|
| `images/` | Pictures |
| `source/` | How the night is painted |

| Script | What it does |
|---|---|
| `source/paint_night.cpp` | The glow of the sky and the Milky Way, and a list of 2,600 faint stars. The first lines say how to build it |
| `source/compose.py` | Leaves the sky out where the painting of the meadow has trees and mountains. Run it after the first one |
| `source/pack_star_skins.py` | The small skins for everybody in the sky |
