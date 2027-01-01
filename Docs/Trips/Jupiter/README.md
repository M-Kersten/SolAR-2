# The trip to Jupiter

![The first real holiday photo of Wubbo](images/photo.jpg)

The minigame of Jupiter: **Hold still!** Juno takes a holiday photo of you and Wubbo. It turns around, and takes the photo strip by strip. Who moves gets stretched like chewing gum.

**This trip is in the game since 26 December 2026.** It is tested in Unity on the Mac. Nobody has seen it in a headset yet, and no child has played it.

- Rules for all trips: [Trips and minigames](../README.md)
- The story around it: [One question, eight stops](../../Story/README.md)
- After this game: [six places around Jupiter](places.md) to explore, since 29 December 2026
- After the trip: [a lesson about Jupiter](../../Lessons/README.md#the-slides-of-jupiter) behind the photo in the passport

## What the player should know afterwards

**Juno takes its photos while it turns around, strip by strip.** So every strip is another moment. That is how a spacecraft that never stands still can take good photos.

## Why this game

Juno turns around twice a minute, all the time. That keeps it steady. Its camera makes use of that: it only looks through a narrow slit, and the turning does the rest.

You can hear that and forget it. In the game it happens to you: you see the light come, and you feel that you have to stand still **now**. And when Wubbo jumps at the thunder, you see in the photo what goes wrong.

The game also goes on with Wubbo's own story. He is afraid of the dark here, and he just held your hand for the first time. Now he wants a holiday photo, because in all his years as a travel guide he never had one.

The first idea was to press at the moment that the storm comes past. Then the player would be behind the camera, and only press a button. In front of the camera you play with your whole body.

## Step by step

| Step | What happens | Words |
|---|---|---|
| The question | Wubbo asks Juno for a photo of you two | "I've never had a real holiday photo!" |
| How it works | Juno explains it in two sentences. A cord with three pegs hangs between the lanterns | "Sure! I turn around, and take it strip by strip." |
| Photo 1 | Juno whirls around. When it gets to you it goes slowly, with its light on. It thunders just when the light is on Wubbo | "My light comes past you once. Hold still!" |
| Oops | The strips come out of Juno one by one, and stick on a card. Wubbo jumped along with the light | "Is that me? I look like chewing gum!" |
| His hand | Wubbo asks for your hand. It thunders again, but now he stands still | "That was the thunder. Will you hold my hand?" |
| Photo 2 | The two of you, hand in hand | "My first real holiday photo!" |
| 13 and older | Juno tells [how it makes a photo](../../Levels/explanations.md#jupiter-how-juno-makes-a-photo). Wubbo lets go of your hand, so a tap on him can stop it | "I spin twice every minute. A normal photo would become a smear." |
| Photo 3 | Everybody may move. Wave, and you get more arms | "One more? Now wave to everybody at home!" |

Then the photos hang on the cord, and the story goes on with [Sputnik's question](../../Story/README.md). It takes a bit less than two minutes.

![Juno's light comes past](images/light.jpg)

**You are in the photo.** The headset knows where your head and your hands are. So the photo shows you in a travel suit, in the pose that you really stand in. With bare hands you see your own fingers in the gloves. The game never sees your room or your face, and it saves nothing: the photos are gone when you leave Jupiter.

![Wubbo jumped along with the light](images/gum.jpg)

## Wrong tries

Nothing can go wrong, there is no clock, and there are no points. A photo with somebody who moved is a funny photo.

| What you do | What happens |
|---|---|
| Move in the photo where you hold hands | "This time you moved! Once more?" You get another try, three at most. After that the photo is good as it is |
| Let go of Wubbo's hand too early | He jumps again. "Oops, I jumped again. Once more!" |
| Don't take his hand | After 20 seconds: "I'll try it with my eyes closed." That works too, and nobody is sad about it. In the photo his eyes are really shut |
| Look somewhere else | Juno waits until you look, for 5 seconds at most |
| Open the passport, or the settings box | Juno stops turning, and everything waits |
| Leave in the middle of it | The light goes out. Next time the game starts again |
| Point at Juno later | It takes another photo of you, and tells one of its short stories the time after that. When Wubbo was asking to fly on, he puts his hand down first, and asks again after the photo |

## For everybody

- You only have to stand still, and that is for about one second: as long as the light is on you.
- Breathing, looking around and trembling hands are fine. Only a step or a jump of more than 7 centimetres with your head counts as moving.
- No pinching and no button. Sitting works too: the suit is as tall as you are now.
- While Juno takes the photo there are no beams from your hands. So you can strike a pose. They come back for the passport.
- The light swells and fades slowly. It never flashes. The lightning flashes twice, with at least a second of rest after that.

## Changed on purpose

- **The real Juno has no lamp.** Its camera only needs sunlight. In the game you have to see when it is your turn.
- **Juno normally keeps turning at the same speed.** In the game it whirls through the part without you, or every photo would take 30 seconds. Where you are it is as slow as the real one: 12 degrees in a second.
- **Juno is much bigger:** about 20 metres across. In the game it is a bit less than 2 metres.
- **The photo comes out on paper.** The real photos go to Earth by radio.
- **45 minutes** is about the average for the radio signal. It is between 33 and 54, because the planets move.

## In the game

| Part | Where |
|---|---|
| The suit, the camera, the light and the cord | `Assets/Resources/Places/Jupiter_Night.prefab`, under `HoldStill` |
| The order of the game, how Juno turns, and when it thunders | `HoldStillView` |
| The camera with the slit | `SlitCameraView` |
| The suit that you wear in the photo | `TravelSuitView` |
| The light | `PhotoLightView`, and `PhotoLight.hlsl` in the shaders |
| One card with twelve strips | `PhotoStripsView` |
| The cord | `PhotoLineView`, the same one as on [Mercury](../Mercury/README.md) |
| Every sentence | `Assets/Settings/Minigames/SlowHello.asset`, and `Assets/Settings/Dialogs/SlowHello` |
| Pictures and models | `Assets/Art/Minigames/HoldStill` |

**The photo is really made like that.** A second camera looks through a slit. While Juno turns, it adds one small strip after the other to the picture. Nothing about the stretching is made up: jump, and you are really stretched.

**A strip is copied, never drawn on top.** The clouds that are close count as see-through. A strip that is drawn on the photo gets black holes there, or shows the photo that was there before.

**It only costs time while the light is on.** Then the game draws a few narrow strips more, three in a frame at most, for about three seconds. The suit is only drawn for those strips.

**Lightning is not in the photo.** It would be in a few strips only, and then a bright stripe goes right through you.

**A game can have a short version.** `PlayAgain` of `StoryGameView` is for who comes back. In `StorytellerView` a short story with this game in `Game` starts it.

**To change a sentence,** change its file in `Settings/Dialogs/SlowHello`. Every sentence has a voice, so [record it again](../../Characters/Stories.md#how-they-are-made) after that. To hear them outside the game: [the game](../../Characters/Voices/listen/jupiter-game.mp3).

## Still to do

- **Its own sounds.** The whirling, the hum of the light and the paper are sounds that the game already had.
- **A headset.** Look at three things first: does the picture stay smooth while the light is on, does your arm in the photo bend the way your own arm does, and is the photo at a good distance.
- **Children.** Do they stand still by themselves when the light comes? What do they do in the last photo?

## In this folder

| File or folder | What |
|---|---|
| [`places.md`](places.md) | The places around Jupiter: what you do there, and how they are made |
| `models/` | `Photo.fbx` with the suit, the card and the strips, and their pictures |
| `images/` | Pictures |
| `source/` | How the models, the card and the places are made |

## Making the models again

These two scripts in `source/` are for this game. The others there are for [the places](places.md#making-the-places-again).

| Script | What it makes |
|---|---|
| `build_photo.py` | Blender: the travel suit, the card and the twelve strips, and the pictures on the suit |
| `paint_card.py` | The card with its pencil lines, on old paper |

## Sources

[JunoCam uses the spin of Juno](https://link.springer.com/doi/10.1007/s11214-014-0079-x), [how its photos come in strips](https://www.planetary.org/articles/08091302-junocam-raw-data), [a photo in strips](https://www.jpl.nasa.gov/images/pia23805-jupiters-racing-stripes/), [lightning on Jupiter, by Juno](https://www.jpl.nasa.gov/images/pia25020-nasas-juno-mission-captures-lightning-on-jupiter/)
