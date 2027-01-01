# The trip to Uranus

![The rings of Uranus light up around the dark planet](images/rings.jpg)

The minigame of Uranus: **Turn along**. It is almost dark here, so a photo takes a long time. Voyager 2 can't hold its camera still for that. You point at a moon, and the whole spacecraft turns along.

**This trip is in the game since 26 December 2026.** It is tested in Unity on the Mac. Nobody has seen it in a headset yet, and no child has played it.

- Rules for all trips: [Trips and minigames](../README.md)
- The story around it: [One question, eight stops](../../Story/README.md)
- After this game: [five places around Uranus](places.md) to explore, since 29 December 2026
- After the trip: [a lesson about Uranus](../../Lessons/README.md#the-slides-of-uranus) behind the photo in the passport

## What the player should know afterwards

**It is so dark at Uranus that a photo takes long, and then you have to turn along with what you see.** And: the most beautiful photo of the rings was taken from behind the planet.

## Why this game

Voyager already said it: "It's dark out here. A photo takes a long time." and "So I turned along with it. All of me, very slowly." The player only heard that. Now they do it. Voyager is the camera, and your hand is what it turns with.

The second photo is behind the planet, because that is where Voyager really made its longest one: 96 seconds, looking back at the rings with the Sun hidden. From there the fine dust between the rings lights up, that you can't see from any other side.

At the end Wubbo gets what he never had: a poster of Uranus. The one in space was empty when you came, with only a question mark on it.

## Step by step

| Step | What happens | Words |
|---|---|---|
| Meet | Voyager tells that a photo takes long here | "It's dark out here. A photo takes a long time." |
| 1. Still | A drawn frame hangs in the air, and in it a small moon goes past. Voyager stands still. Its photo comes out with a stripe on it | "Is that a moon? It looks like a noodle." |
| 2. Turn along | You point at the moon, and Voyager turns along with its whole body. The longer you follow, the lighter the photo gets | "Point at the moon. I'll turn wherever you point." |
| The photo | It hangs beside the first one, on a cord. Now you see what the noodle was | "That's Miranda. As if somebody glued it together." |
| 13 and older | Voyager tells [how to take a photo in the dark](../../Levels/explanations.md#uranus-how-to-take-a-photo-in-the-dark) | "Twice as far from a lamp is four times as dark." |
| 3. Behind Uranus | The deck sails through the clouds to the dark side. The Sun is behind the planet | "Where did the Sun go?" |
| The rings | A spark goes around: the moon Cordelia. Follow it, and where it has been the rings light up | "Follow that little moon, Cordelia. All the way round." |
| The poster | Wubbo unrolls his new poster, with your photo on it. Later it also hangs in space | "And now I have a poster of Uranus. You made it!" |

Then the story goes on with [Sputnik's question](../../Story/README.md).

![The first photo has a stripe on it](images/noodle.jpg)

![Voyager turns along with the moon](images/along.jpg)

## Wrong tries

Nothing can go wrong, there is no clock, and there are no points.

| What you do | What happens |
|---|---|
| Your hand trembles | Voyager is slow and heavy, so that hardly matters. With a hand that sways 9 degrees the photo is still good |
| Point somewhere else | The photo gets blurred, and you see on the photo itself what that does. "A bit blurred. It comes round once more." The second time the photo is always good enough |
| Look, and don't point | Your eyes are the hand then. That works too |
| Do nothing | The moon waits for you. After a while Voyager follows it by itself, and you can watch |
| Open the passport, or the settings box | The moon hangs still, and the photo waits |
| Leave in the middle of it | Everything is as before. Next time the game starts again |
| Point at Voyager later | "Once more? Point at the moon!" Then you make one photo |

## For everybody

- You only point, or only look. No pinching and no button. Sitting works too.
- The moon moves slowly, about 4 degrees in a second, and stays in front of you. You never have to turn around.
- The world itself stands still. Only Voyager turns. A world that turns along with your hand would make people dizzy.
- The deck goes behind the planet in a bank of clouds, like on [Jupiter](../Jupiter/README.md). So you never see the world jump.
- While you follow, the light beam out of your hand is off. The drawn circle around the moon shows where you point.
- Nothing flashes.

## Changed on purpose

- **Voyager did not float in the clouds of Uranus.** It flew past on 24 January 1986, about 81,500 kilometres above them.
- **It takes seconds here, and not minutes.** The photo of the rings really took 96 seconds. Voyager says so: "This one took me 96 seconds."
- **Miranda has more colour.** The real moon is grey. On our picture the three strange patches are a bit warmer and cooler, or you would not see them on a small photo.
- **The rings are much brighter.** In real life they are as dark as coal, and it takes a very long photo to see anything.
- **Our picture has 13 rings.** The two outer ones, a red and a blue one, were only found with the Hubble telescope between 2003 and 2005. Voyager's photo shows the ones further in.
- **Cordelia does not switch the rings on.** It is a shepherd: together with the moon Ophelia it keeps one ring in its place, the epsilon ring. That it goes round just inside that ring is right.

## In the game

| Part | Where |
|---|---|
| Both parts of the game, the frame, the moon and the photos | `Assets/Resources/Places/Uranus_Clouds.prefab`, under `TurnAlong` and `RingPhoto` |
| The dark side of the planet | The same prefab, under `DarkSide` |
| The order of the first part, and of the second | `TurnAlongView` and `RingPhotoView` |
| Where the player points in the sky, with a hand or with their eyes | `SkyPointer` |
| A photo that gets lighter while the moon moves over it | `LongExposure`, and `LongExposure.shader` |
| The frame in the air | `ViewfinderView`, and `Viewfinder.shader` |
| Something small in the sky to follow | `SkyMoonView`, for Miranda and Cordelia |
| Voyager turns as a whole | `WholeBodyView` |
| The rings behind the planet | `RingLightView`, and `RingSky.shader` |
| To another side of the same place, in the middle of a story | `GoAround` and `ComeAround` of `SailingDeckView` |
| Wubbo's poster | `SouvenirPosterView`. The poster in space is empty until you were here: `PosterBefore` of `PlanetInfo` |
| One mood of Voyager for this game | `Photo` in `Assets/Art/Planets/Voyager2/Voyager2.txt` |
| Every sentence | `Assets/Settings/Minigames/DarkPhoto.asset`, and `Assets/Settings/Dialogs/DarkPhoto` |
| Pictures | `Assets/Art/Minigames/DarkPhoto`, and `Uranus_Dark.jpg` and `Uranus_Rings.png` in `Assets/Art/Places/Textures` |

**The photo is really made by you.** `LongExposure` draws the moon on the film in every frame, at the place where your hand has it in the frame at that moment. So a stripe on your photo is the way that your own hand went, and no two photos are the same.

**Two pictures make the dark side.** One is the sky with the planet in it. The other is a long strip with all rings, unrolled. `RingSky.shader` bends that strip around the planet, so it can light up from one place on, and the rings stay sharp however close you look.

**To change a sentence,** change its file in `Settings/Dialogs/DarkPhoto`. Every sentence has a voice, so [record it again](../../Characters/Stories.md#how-they-are-made) after that. To hear them outside the game: [the game](../../Characters/Voices/listen/uranus-game.mp3).

## Still to do

- **Its own sounds.** The shutter, the hum and the poster are sounds that the game already had.
- **A headset.** Look at three things first: does your arm get tired, is the moon slow enough, and is it not too dark behind the planet.
- **Children.** Do they see by themselves that the photo gets lighter as long as they follow?

## In this folder

| File or folder | What |
|---|---|
| [`places.md`](places.md) | The five places around Uranus: what you do there, and how they are made |
| `images/` | Pictures |
| `source/` | How the pictures and the places are made |

## Making the pictures again

These are for the game. The other scripts in `source/` are for [the places](places.md#making-the-places-again).

| Script | What it paints |
|---|---|
| `source/paint_uranus.cpp` | The sky behind the planet, the strip with the rings, and the two posters. The first lines say how to build it |
| `source/moon.cpp` | Miranda |
| `source/paint_card.py` | The card that a photo is printed on |
| `source/to_pictures.py` | Makes the pictures of the game from what the first two painted |

## Sources

| Fact | Source |
|---|---|
| Voyager 2 was here on 24 January 1986, and nothing else has been here since. It found 11 moons and two rings. The cameras turned along for photos of 15 seconds | [NASA](https://www.nasa.gov/history/35-years-ago-voyager-2-explores-uranus) |
| Sunlight is about 400 times weaker than on Earth. It is like taking photos of a ballpark at night with one candle | [Astronomical Society of the Pacific](https://astrosociety.org/file_download/d67ff029-6175-4eaa-a4b4-108f68e8bc8b) |
| The part that the cameras sit on had been stuck at Saturn, so there was a plan to roll the whole spacecraft | [NASA, 1983](https://ntrs.nasa.gov/citations/19830062955), [NASA, 1986](https://ntrs.nasa.gov/citations/19860063178), [Christian Science Monitor, 1985](https://csmonitor.com/1985/0507/dbob7.html) |
| The photo of the rings out of the shadow of Uranus took 96 seconds, from about 236,000 kilometres away. Short stripes on it are stars. It shows lanes of dust that you can't see from another side | [NASA](https://nssdc.gsfc.nasa.gov/imgcat/html/ency_captions/vg2_2685219.html), [the photo](https://science.nasa.gov/photojournal/uranus-ring-system/) |
| From behind, the thin lambda ring is the brightest, because it is made of dust | [Hedman and Chancia, 2021](https://arxiv.org/pdf/2104.14482), [a review of 2025](https://arxiv.org/pdf/2508.11963) |
| There are 13 rings, and they are very dark | [NASA](https://science.nasa.gov/uranus/facts/) |
| The two outer rings are red and blue, and were found with Hubble between 2003 and 2005 | [NASA](https://science.nasa.gov/asset/hubble/newly-discovered-moon-and-rings-of-uranus/), [Keck Observatory](https://keckobservatory.org/uranus-two-outer-rings/) |
| Miranda is about 500 kilometres across, and looks as if it is made of pieces | [NASA](https://science.nasa.gov/uranus/moons/miranda/), [Nine Planets](https://nineplanets.org/miranda/) |
| Cordelia and Ophelia keep the epsilon ring in its place | [NASA, Cordelia](https://science.nasa.gov/uranus/moons/cordelia/), [NASA, Ophelia](https://science.nasa.gov/uranus/moons/ophelia/) |
