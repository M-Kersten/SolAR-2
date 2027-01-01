# The trip to Saturn

![Cassini is the roof of your umbrella](images/umbrella.jpg)

The minigame of Saturn: **Ring rain.** Ice falls out of the rings. Wubbo has the handle of an umbrella in his backpack, but no cloth. So Cassini is the roof, and you hold the pole.

**This trip is in the game since 26 December 2026.** It is tested in Unity on the Mac. Nobody has seen it in a headset yet, and no child has played it.

- Rules for all trips: [Trips and minigames](../README.md)
- The story around it: [One question, eight stops](../../Story/README.md)
- After this game: [five places around Saturn](places.md) to explore, since 29 December 2026
- After the trip: [a lesson about Saturn](../../Lessons/README.md#the-slides-of-saturn) behind the photo in the passport

## What the player should know afterwards

**The rings of Saturn are pieces of ice, from grains to pieces as big as a house. They slowly rain down on the planet.** One day the rings will be gone. We are just in time to see them.

## Why this game

The real Cassini did this. When it came to Saturn in 2004, it flew through the rings with its big dish in front, as a shield. Little Huygens was still on its back then. In 2017 it did that again, on its first dive between Saturn and its rings. A dish that you hold up against what falls is an umbrella.

Two more things fit so well that we could not leave them out. The dish was made in Italy, and "umbrella" comes from an Italian word. And Cassini talks with an Italian accent.

The first idea was to turn the dish so that Huygens stays dry behind it. But then you look at a game that somebody else is in. Now it rains on you and Wubbo, and you hold the umbrella yourself.

## Step by step

| Step | What happens | Words |
|---|---|---|
| It rains | Grains of ice fall out of the bright ring, straight at you | "Rain? In space?" |
| The handle | Wubbo holds out a wooden handle. You take it, and the pole slides out in four parts | "I have a handle for that! Take it!" |
| The roof | Cassini flies to the end of the pole. Huygens turns around and looks at you | "Perfetto! Point me at the ice, and we stay dry!" |
| Keep dry | The rain slowly comes from another side, so you go along with it. The ice sings on the dish | "Hear that? The ice sings on the dish!" |
| Seven big ones | High in the ring a light comes on, and a piece of ice falls down. You catch it in the dish. Each one is the next note of a tune, and you feel it in your hand | "Got it! What a keeper!" |
| As big as a house | One piece doesn't fit in the dish. It glides past, slowly | "Too big for my umbrella. But it will miss us!" |
| Scusi! | Cassini flies to Wubbo, bows to you, and forgets that its dish is full of snow | "Oops! Scusi, Wubbo!" |
| 13 and older | Cassini tells [how the rings rain down](../../Levels/explanations.md#saturn-how-the-rings-rain-down), right after it has told that they may be gone one day | "As far away as the dinosaurs, but in the other direction!" |

Then they tell where the ice goes, and the story goes on with [what happens to you two after the trip](../../Story/README.md). It takes about two minutes.

![The big one](images/house.jpg)

## Wrong tries

Nothing can go wrong, there is no clock, and there are no points. It is only snow.

| What you do | What happens |
|---|---|
| Point the dish somewhere else | Wubbo slowly gets white. After 5 seconds he points at the rain with his arm: "Brrr! Point the umbrella at the ice, over there!" When it is dry, the snow blows off again |
| Miss a big piece | It falls on Wubbo, and he gets a heap of snow on his head. "I'm turning into a snowman!" After every miss the pole goes to the right place a bit more by itself |
| Don't take the handle | After 30 seconds Cassini does it without a pole, and you can watch |
| Open the passport, or the settings box | All ice hangs still in the air, and everything waits |
| Leave in the middle of it | The umbrella and the snow are gone. Next time the game starts again |
| Point at Cassini later | More ice comes, and you can catch five more pieces |

![A lot of snow](images/snowman.jpg)

## For everybody

- You only point. No pinching and no button. Sitting works too.
- You don't have to do it exactly right. The dish catches more than you see, and a piece that comes close bends into it.
- The pole is a bit slow, like something heavy. So a trembling hand doesn't matter.
- The dish hangs a bit lower than where you point. Otherwise it would always be in front of the piece that you want to see.
- What somebody says always hangs in front of the pole, so it never hides a letter.
- The rain doesn't come along when you turn your head, because that makes people dizzy. No grain comes closer to your eyes than about half a metre.
- Nothing flashes.

## Changed on purpose

- **You would not see this rain.** The grains that really fall are smaller than smoke. They are so many that they fill a swimming pool every half hour.
- **Big pieces don't fall down like this.** They go around Saturn in the rings, all in the same direction.
- **It is quiet in space.** You would not hear ice on a dish. But Cassini's antennas did pick up small hits, and people turned those into sound.
- **On its dive in 2017 Cassini met almost nothing.** The space between Saturn and its rings is much emptier than people had thought. So nobody says in the game that there is a lot of ice here.
- **Cassini is much bigger.** In the game its dish is one metre across. The real one is four.

## In the game

| Part | Where |
|---|---|
| The umbrella, the rain, the pieces of ice and the snow | `Assets/Resources/Places/Saturn_Gap.prefab`, under `RingRain` |
| The order of the game | `RingRainView` |
| The handle and the pole | `UmbrellaView` |
| What the robot can give you out of his backpack | `BackpackThingView`, also for the mirror on [Mercury](../Mercury/README.md) |
| Cassini as a roof, and the snow in its dish | `DishShelterView`, on Cassini in the same prefab |
| The rain | `IceRainView`, and `IceRain.shader` |
| A piece of ice, and the one as big as a house | `IceLumpView` and `DriftingIceView` |
| Snow on Wubbo | `MascotSnowView`, and `_Snow` in `Mascot.shader` |
| Three moods of Cassini for this game | `Umbrella`, `UmbrellaHit` and `Bow` in `Assets/Art/Planets/Cassini/Cassini.txt` |
| Every sentence | `Assets/Settings/Minigames/Jump.asset`, and `Assets/Settings/Dialogs/Jump` |
| Pictures and models | `Assets/Art/Minigames/RingRain` |

**The rain remembers nothing.** All 2,800 grains are one mesh. The shader knows where each grain is from its number and from how far the ice has fallen. So nothing is calculated for a grain in the code, and everything can hang still when the passport is open.

**The dry place is real.** What falls on the dish slides to its edge, and falls down there. The shader does that, and `IceRainView.IsDry` knows the same rule for Wubbo.

**You can't push a hand back.** So when something falls in the dish, the pole goes in like a spring, and the controller buzzes.

**A game can have a short version.** `PlayAgain` of `StoryGameView` is for who comes back. In `StorytellerView` a short story with this game in `Game` starts it.

**To change a sentence,** change its file in `Settings/Dialogs/Jump`. Every sentence has a voice, so [record it again](../../Characters/Stories.md#how-they-are-made) after that. To hear them outside the game: [the game](../../Characters/Voices/listen/saturn-game.mp3).

## Still to do

- **Its own sounds.** The notes, the ice, the snow and the flying are sounds that the game already had.
- **A headset.** Look at three things first: is Cassini not too close or too big, does your arm get tired, and is the rain calm enough.
- **Children.** Do they point at the light in the ring by themselves? Do they laugh about the snow?

## In this folder

| File or folder | What |
|---|---|
| [`places.md`](places.md) | The moons and rings of Saturn: what you do there, and how the places are made |
| `models/` | `Umbrella.fbx` and `Ice.fbx`, with their pictures |
| `images/` | Pictures |
| `source/` | How the models and the places are made |

## Making the models again

`source/build_rain.py` makes everything for this game in Blender (the other scripts there are for [the places](places.md#making-the-places-again)): the handle, the four parts of the pole, the three pieces of ice, the snow in the dish and on Wubbo, and the piece as big as a house.

## Sources

| Fact | Source |
|---|---|
| The rings lose so much ice that it fills an Olympic swimming pool every half hour. By this rain alone they are gone in 300 million years, and with everything that Cassini measured in less than 100 million | [NASA](https://science.nasa.gov/missions/cassini/nasa-research-reveals-saturn-is-losing-its-rings-at-worst-case-scenario-rate/), [NASA in pictures](https://science.nasa.gov/svs/saturns-rings-are-disappearing/), [JPL](https://www.jpl.nasa.gov/news/blame-it-on-the-rain-from-saturns-rings/) |
| The rings are almost only water ice, from smaller than a grain of sand to as big as a mountain | [NASA](https://science.nasa.gov/mission/cassini/science/rings/) |
| In 2004 Cassini turned its dish forwards as a shield, and flew through the gap between two rings with Huygens still on board | [JPL](https://www.jpl.nasa.gov/news/cassini-spacecraft-at-saturns-doorstep/), [ESA](https://www.esa.int/Science_Exploration/Space_Science/Cassini-Huygens/Cassini-Huygens_enters_orbit_around_the_ringed_planet2) |
| It did that again on 26 April 2017, on its first dive between Saturn and the rings. It met almost nothing there | [NASA](https://science.nasa.gov/mission/cassini/grand-finale/grand-finale-orbit-guide), [the sound of it](https://www.jpl.nasa.gov/images/pia21446-the-sound-of-science-comparison-of-cassini-ring-crossings/) |
| The dish is four metres across and comes from Italy | [ESA](https://www.esa.int/Science_Exploration/Space_Science/Cassini-Huygens/International_collaboration), [who built it](https://www.esa.int/Enabling_Support/Space_Engineering_Technology/Shaping_the_Future/1975_to_Today_TDE_Antenna_Developments) |
| "Umbrella" comes from an Italian word | [Merriam-Webster](https://www.merriam-webster.com/wordplay/where-does-umbrella-come-from-history) |
| In its last days Cassini flew through the ring rain itself | [University of Colorado](https://www.colorado.edu/today/2018/10/04/its-final-days-cassini-bathed-ring-rain) |
