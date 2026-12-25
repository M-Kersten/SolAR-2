# Instead of the sign on a stick

> **Not in the game any more.** On 25 December 2026 the user wanted neither the screen nor a speech bubble. Now the words are low in view, and Wubbo asks something by holding out his hand: [One question, eight stops](../../Story/README.md). This page keeps the older proposals. The name Wubbo stayed.

24 December 2026. **The user chose the roll-out screen, and it was in the game for a day** (`RollOutScreen`, moved by `RobotSignView`). It has been tried on a computer, not on the headset yet. The robot is called **Wubbo**, after Wubbo Ockels, the first Dutch citizen in space.

The robot used to hold a sign on a stick to tell and ask things. The user was not a fan of it: it could be more sci-fi or more practical, but still Grand tour. These were the three proposals.

![In the game](images/in-game.jpg)

![Overview](images/overview.jpg)

| | 1. Roll-out screen (chosen) | 2. Travel case | 3. Light lantern |
|---|---|---|---|
| Idea | A thin screen rolls out of his backpack, like the roll-out solar panels of the ISS | A suitcase on legs with a departure board in the lid | A brass lantern throws words and a small model in the air |
| Letters | The same LEDs as his eyes | Flaps, capitals only, 14 to 16 on a line | Light |
| Hands | Both free: he can point at what he talks about | One free | One free |
| Keys | The machine keys of now, below the screen | The machine keys of now, in the lower half | Light, so they break the rule that every key is a real thing |
| Weak side | LEDs are about 2.6 pixels wide on a Quest 3 (calculated), so the grid is just visible. Try it there | Small letters, and it covers most of the view | Hard to read in front of the Sun and in a bright room |

Sizes in the pictures of the proposals: the screen is 32 cm wide at 1 metre, as wide as the old sign. The scale of the robot is estimated from a screenshot of the game.

## In the game

- The screen is 42 x 19 cm and has 160 x 64 LEDs. The model comes from `Assets/Art/Props/Source~/build_screen.py`.
- In space, on his way and while he holds the settings box, it is a tube on his back.
- When he asks something, the box with keys folds out below the screen and he points at the landmark with his free hand. The screen is on the other side of him.
- He asks from the side where the signpost and the characters nearby are not in the way.
- A sentence gets two lines of large letters, or three of small ones. That is about 55 letters at most. `PrintedWords` picks the size.
- A tap on him is a question: where are we, and what comes next? See [Ask Wubbo](../wubbo-tap/README.md).
- His belly plate says WUBBO. The small text on his backpack is still SOLAR-2.
- Wubbo says his name at the kiosk when the player rings the bell, on the first visit and every time after that (`Dialog_Introduction`).

## The pictures of the proposals

Make the pictures again, from this folder:

```bash
python3 draw_words.py temp
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_options.py -- screen images/screen.png 1600 56
```

The other words for `screen` are `case`, `light`, `closed` and `half`. The folder `temp` can go afterwards.
