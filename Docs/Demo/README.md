# The demo

A short tour for one player after another: the kiosk, Earth, Mars, and home. The full game stays as it is. The demo is a mode of the same project.

**State on 25 December 2026:** the whole tour is in the project, with both games, Wubbo's secret, and help for a player who doesn't know what to do. It has music and sounds, and four extra places on Mars and four on Earth. It has been tested in the Unity editor, not on the headset. Every line has a voice since that day. Nobody has listened to the new ones yet.

**Since 26 December** the [launch of Sputnik](../Trips/Earth/launch.md) is a part of the visit to Earth. That makes the tour about two and a half minutes longer.

## What the player does

1. **Kiosk.** Ring the bell. Wubbo jumps up and says that he knows the way to every planet.
2. **Space.** Put the Sun in the room, and [the planets are born](../UI/kiosk/README.md#the-planets-are-born) around you. Wubbo says where to go. Only the next planet is open: the poster of Mars says "Earth first!", the others say "Coming soon".
3. **Earth.** Sail down to the meadow in 1957 and find Sputnik by its beep. It comes down to you, and tells its story, and Wubbo translates. In the middle of that you launch its rocket yourself.
4. **Stamp.** Back in space the passport opens and Wubbo stamps it.
5. **Mars.** The game with Curiosity. Four [places in the distance](../Trips/Mars/README.md) are extra: they open when Curiosity has answered the question of Sputnik, and the tour doesn't wait for them. Then Wubbo tells his secret, and the player puts the first stamp in *his* passport. A player who doesn't do that within 15 seconds sees Wubbo do it.
6. **Home.** After the second stamp Wubbo flies back to the kiosk with the player. He says goodbye and jumps behind the counter.

## Help for the player

When nothing happens for a while, a yellow arrow points at what the player needs now. After that Wubbo says it too. When the player looks the other way, the arrow comes into view and points to where they have to turn. A player who goes on by themselves sees little of this.

The times are in seconds of silence: they stop while somebody talks.

| Moment | Arrow after | What Wubbo says | After |
| --- | --- | --- | --- |
| Kiosk, nobody there | 5 | "Psst! Point at the bell and hold still!" | 9 |
| Kiosk, after his introduction | 6 | "First Earth, then Mars. Point at Explore, and off we go!" | at once |
| The Sun appears | 5 | "Point at the Sun, hold still, and move your hand!" | 11 |
| The player lets go of the Sun | 6, at his hand | He holds out his hand: "Is that a good place?" Taking it is a yes | at once, and again after 14 |
| Space | 5 | "Follow my arrow to Earth. Point at it!" (or Mars) | 13 |
| Poster of the right planet | 7 | nothing, the key says "Land here" | |
| Poster of another planet | 5 | nothing, the key says "Not now" | |
| Passport is open | 4 | nothing, the key says "Continue" | |
| On a planet, with something to visit | 12 | "Follow my arrow, and point at what you find!" | 22 |
| Wubbo holds out his hand | 8, at his hand | nothing: after 30 seconds he puts it down, and asks again 45 seconds later | |
| The antenna | 11 | the game says it | |
| The key and the button of the launch | no arrow, there is a circle around it | "You may launch it! First turn the key." After 15 seconds it goes by itself | 6 |
| The mug | 6 | the game says it | |
| Dusty stones | 7 | "Point at a stone. Curiosity shoots it clean!" | 13 |
| At an extra place on Mars | 7, at what there is to see | nothing: he said it when the player arrived | |
| Which stone is it? | 12, past all stones | nothing: that would give the answer away | |
| Wubbo's own passport | 5 | the story says it | |
| Everything on the planet is done | 4 | "Point at "Back to space". Mars is waiting!" (or "We fly home!") | 1.5 |

What Wubbo says is the same with controllers and with bare hands, because pointing and holding still always works: see [Pointing and holding still](../UI/style-guide.md#pointing-and-holding-still).

A player who doesn't want to wait can point at Wubbo and press. Then he tells where they are and what comes next, and the arrow comes at once in space. See [Ask Wubbo](../UI/wubbo-tap/README.md).

The menu is explained after the first trip, not before it. Until then the player already has enough to learn.

## The next player

Everything is new when the card "RING THE BELL" is back. That happens:

- at the end of the tour, by itself
- when nobody has worn the headset for 60 seconds
- with the key "Start over" in the settings box

The demo saves no stamps, so it doesn't change the stamps of the full game on the same headset. The settings (sound, vibration, dark edges) stay as they are.

## How to start it

| Where | How |
| --- | --- |
| Unity editor | Menu **SolAR > Play the demo**, then Play. Choose the menu again for the full game |
| Quest | Menu **Build > Quest APK (demo)**. It makes `Builds/SolAR-demo.apk` |
| Command line | `-executeMethod QuestBuild.Build -demo` |

The demo and the full game are the same app on the Quest, so one replaces the other.

## How to change it

- **Planets and their order:** `Assets/Settings/Demo.asset`. The next planet opens when the player comes back from the one before it. The full game works in the same way since 25 December 2026, with all eight planets of `FullTour.asset`.
- **Stories after a game:** the list `Story` of the minigame. Every line has its own voice (`Sound` of the dialog). A line without a voice is only text. During a story the player can't choose another place, so that the robot doesn't ask two things at once.
- **Help:** the list `Help` in `Assets/Settings/Demo.asset`, with the times and the lines. What Wubbo says about finding and leaving a planet is with the stops, in the same file. What the arrow can point at has a `HelpSpot`, which also says from which side. `HelpFinder` decides what the player needs now. It only looks at things within 10 metres, because that is how far the pointer reaches.
- **The arrow itself:** `source/build_arrow.py` makes the model and its pictures in Blender.
- **Goodbye:** the list `Farewell` on the guide of the kiosk, in `TripProps.prefab`.
