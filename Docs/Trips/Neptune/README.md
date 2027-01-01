# The trip to Neptune

![A ship's horn on the rail of the deck, and Voyager 2 as a light in the distance](images/horn.jpg)

The minigame of Neptune: **Can you hear me?** Voyager 2 flies far away and looks the other way. You call it with a ship's horn that the wind blows. But its old ear hears only one note, so first you have to find that note.

**This trip is in the game since 26 December 2026.** It is tested in Unity on the Mac. Nobody has seen it in a headset yet, and no child has played it.

- Rules for all trips: [Trips and minigames](../README.md)
- The story around it: [One question, eight stops](../../Story/README.md)
- Around this game: [a thunderstorm on the way, and five scary places](places.md) for who dares, since 30 December 2026
- After the trip: [a lesson about Neptune](../../Lessons/README.md#the-slides-of-neptune) behind the photo in the passport
- Another game for this planet, only a design: [The last bend](the-last-bend.md)

## What the player should know afterwards

**Voyager 2 hears only one note, and that note changes all the time.** So people on Earth slide a tone up and down until it answers. And: far away is not the same as gone.

## Why this game

Voyager tells how it became quiet in 2023. Its dish looked a tiny bit past the Earth for two weeks, until a large dish in Australia shouted loud enough. The player only heard that story. Now they are the dish.

It is also the other side of the first game. On [Earth](../Earth/README.md) you listened to somebody far away. In the last game you are the one who calls.

At the end Voyager gives you a greeting for Sputnik. Then it asks for something back: your hand, on its golden record. That is where the story says goodbye to the last planet.

## Step by step

| Step | What happens | Words |
|---|---|---|
| Meet | Voyager tells about the shout, and wants to do it again | "You be the dish! I'll look away, and you call me." |
| Far away | It flies off, until it is a small light among the stars. Wubbo calls. Nothing happens | "Voyager! Hello!" |
| 1. The horn | Wubbo screws an old ship's horn on the rail. You slide the handle of the first pipe. The closer you are to the right note, the brighter Voyager gets. Hold still, and the horn calls. A ring of cloud flies to Voyager | "Pardon? Was that the wind?" |
| 2. Another note | Voyager comes closer, and gets a bit colder. Now it hears a higher note | "Is somebody there? Speak up!" |
| 3. All at once | You find the third note, and all three pipes call together. Wubbo is blown away | "And I turned back. G'day, Earth! I'm still here." |
| Every week | Voyager tells that this is no game | "Twice a week they look for my note. Just like you!" |
| 13 and older | Voyager tells [how you talk with it](../../Levels/explanations.md#neptune-how-you-talk-with-voyager) | "In 1978 my receiver broke. The spare one is hard of hearing." |
| The record | After the greeting for Sputnik the golden record comes off its chest. The back is empty. You hold your hand in front of it, and the line around your hand is cut into the gold | "Put it on the back. There is still room." |
| Wubbo too | He puts his little hand next to yours. The record goes back to its place | "Now you both come along. For a billion years!" |

Then Wubbo asks: "The last planet has five scary places. [Do you dare?](places.md)" And when you fly on, [the way home](../Home/README.md) begins.

![Voyager lights up when you find its note](images/light.jpg)

![Your own hand on the golden record](images/hand.jpg)

## Wrong tries

Nothing can go wrong, there is no clock, and there are no points.

| What you do | What happens |
|---|---|
| Hold still on a wrong note | The horn calls softer, and the ring of cloud flies past Voyager. Wubbo knows who did hear it: "That was for whales. Higher!" or "That was for mosquitoes. Lower!" |
| Two wrong calls | From then on the handle goes to the right place from further away |
| Your hand trembles | Close to the right note the handle clicks into its place, and stays there |
| Take the handle itself, and don't point | That works too. The handle goes with the height of your hand |
| Look, and don't point | Your eyes are the hand then. A hand in your lap doesn't count |
| Do nothing, or don't move the handle | Wubbo points at it. After a while the handle slides up by itself, and finds the note |
| Open the passport, or the settings box | The horn is silent, and everything waits |
| Leave in the middle of it | Everything is as before. Next time the game starts again |
| Point at Voyager later | "Once more? I'm looking away!" Then you look for one note |

The record works without a hand too:

| Who you are | What happens |
|---|---|
| You play with your bare hands | The line follows your own fingers. Two fingers up gives two fingers on the record |
| You have a controller | You put down a drawn hand where you point |
| You only look, or do nothing | A drawn hand waits in the middle, and after a while it is cut |

## For everybody

- You only point, only look, or only hold up your hand. No pinching and no button. Sitting works too.
- High and low notes are not enough to play this. You also see it: the handle, and the light of Voyager. So it works without sound.
- A call is a little louder than the voices, and the shout with all three pipes is the loudest. The sound swells after the wind goes in, so nobody gets a fright.
- The drawn circle around the handle shows where you point. The light beam out of your hand is off while you do that.
- The words hang beside the horn and below the record, never in front of them.
- Nothing flashes during the game. Before and after it there is soft lightning in the distance, [never fast after each other](places.md#scary-but-safe).
- **The shape of a hand is personal.** The game never saves it and never sends it anywhere. When you leave the storm, the back of the record is empty again.

## Changed on purpose

- **The real call was a radio signal.** Sound does not travel through space. But here you are at the cloud tops of Neptune, and there is air and a lot of wind.
- **The real Voyager 2 is much further away.** In 2023 a call took 18 and a half hours to get there. Here it takes a second and a half at most.
- **Nobody can add something to the real record.** It has been in space since 1977, and it is closed in a cover.
- **On our record the pictures are only an idea of the real cover.** The lengths and the little marks on the lines to the pulsars don't mean anything.
- **Real notes are more precise.** Voyager's ear hears a piece that is about a thousand times smaller than it was made for. With that, nobody would find the note.

## In the game

| Part | Where |
|---|---|
| Both parts of the game, the horn and the record | `Assets/Resources/Places/Neptune_Spot.prefab`, under `Shout` and `GiveHand` |
| The holder of the record on the chest | The same prefab, on the bone `Body` of Voyager |
| The order of the first part, and of the second | `ShoutView` and `GiveHandView` |
| The horn, and one of its pipes | `HornView` and `HornPipeView` |
| The ring of cloud | `CloudRingView` |
| Voyager flies away, lights up and comes back | `FarGuestView` |
| Where the player points, with a hand or with their eyes | `SkyPointer` |
| The golden record | `GoldenRecordView`, and `GoldenRecord.shader` |
| Where the joints of a real hand are, and the line around them | `HandJoints` and `HandOutline` |
| The words don't cover what the player uses: they hang beside something tall, and below everything else | `InUse` of `PlayerRig` |
| Every sentence | `Assets/Settings/Minigames/Shout.asset`, and `Assets/Settings/Dialogs/Shout` |
| Models, pictures and sounds | `Assets/Art/Minigames/Shout` |

**The line around your hand is not a picture.** The headset gives 21 joints of a hand. The shader of the record looks for every point of the gold how far it is from the nearest bone, and draws a line where that is exactly the thickness of a finger. So it fits a child, an adult and a peace sign.

**The three notes** are in `Rounds` of `ShoutView`, in half notes above the lowest one. They are C, F and A. Together they are a chord, so the shout at the end sounds good.

**To change a sentence,** change its file in `Settings/Dialogs/Shout`.

## Still to do

- **Listening.** The 18 sentences of the game have a voice since 27 December 2026. Nobody has listened to them yet.
- **The sound of the horn.** It has a recording of its own since 27 December 2026 (`Ship_Horn`, from ElevenLabs). Nobody has heard it on the headset yet.
- **A headset.** Look at three things first: is Voyager bright enough in the distance, can you reach the handle, and does the line lie exactly around your fingers.
- **Children.** Do they hear that a higher handle is a higher note? And do they put their hand on the record by themselves?

## In this folder

| File or folder | What |
|---|---|
| [`places.md`](places.md) | The thunderstorm and the five scary places: what you do there, and how they are made |
| [`the-last-bend.md`](the-last-bend.md) | Another game for this planet, only a design |
| `images/` | Pictures |
| `models/` | The horn and the record |
| `source/` | How everything is made |

## Making them again

These are for the horn and the record. The other scripts in `source/` are for [the places](places.md#making-the-places-again).

| Script | What it makes |
|---|---|
| `source/build_horn.py` | The horn, the holder and the record, in Blender. The first lines say how to run it |
| `source/paint_record.py` | The pictures of the golden record |
| `source/cut_horn.py` | The sounds of the horn |

## Sources

| Fact | Source |
|---|---|
| The main receiver was lost in 1978. The other one only hears within 100 Hz of one frequency, a thousand times less than it was made for. That frequency changes when it gets warmer or colder. About twice a week people slide a tone past it to find it | [NASA, page 58 and further](https://voyager.gsfc.nasa.gov/Library/DeepCommo_Chapter3--141029.pdf) |
| In July 2023 the dish pointed 2 degrees past the Earth. On 4 August a shout from Canberra turned it back. The call took 18.5 hours to get there | [NASA](https://www.jpl.nasa.gov/news/nasa-mission-update-voyager-2-communications-pause) |
| Neptune has the strongest winds, more than 2,000 kilometres an hour | [NASA](https://science.nasa.gov/neptune/neptune-facts/) |
| What is on the cover of the record | [NASA](https://science.nasa.gov/mission/voyager/golden-record-cover) |
| The record is 30 centimetres wide, and has greetings, music and pictures on it. One of the pictures is an X-ray of a hand | [NASA](https://science.nasa.gov/mission/voyager/golden-record-contents/images/), [Wikipedia](https://en.wikipedia.org/wiki/Contents_of_the_Voyager_Golden_Record) |
| The records will last for about a billion years | [National Geographic](https://www.nationalgeographic.com/science/article/last-cosmos-blog) |
| With less air in a pipe the note is higher | [Montana State University](https://physics.montana.edu/demonstrations/video/3_oscillationsandwaves/demos/slidewhistle.html) |
| A ship's horn works with air under pressure | [Wikipedia](https://en.wikipedia.org/wiki/Foghorn) |
