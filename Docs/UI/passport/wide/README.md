# The wide passport

**Built in the game on 28 December 2026**, after the user approved the preview. Tested in the Unity editor with a pretend player, not yet on the headset. The user found the passport cramped ("the buttons on the right side look good but we should have some more space to display the journey"), and wants everybody to see at least one lesson, so that they know that lessons exist.

- Try it: https://claude.ai/artifact/GiaBygQogDC9993zJW1qu8 (private), or open `wide-passport.html`.
- In the game: [the journey](images/game-journey.jpg), [a trip](images/game-trip.jpg), [the first lesson](images/game-first-lesson.jpg), [the map](images/game-map.jpg)
- "Now" in the tables below is the passport before this change.

## The case

| | Now | New |
|---|---|---|
| Paper | 116 x 154 mm | 256 x 156 mm |
| Open | 276 x 186 mm, 34° of the view | 414 x 186 mm, 49° at 45.5 cm |
| Closed | 138 x 186 x 26 mm | 138 x 186 x 39 mm |

- **The paper side is two halves wide** and folds in the middle, like the board of a board game, with a small brass hinge in both rims. The paper has a fold there. No word crosses it, except the question at the top and the page number.
- **The right half keeps its keys and its words, with more room around them.** The user liked the first version, and asked for "a bit more space to breathe" and everything "a little bit smaller". The sizes are in the next table.
- **A page still turns over the top**, now on four rings. `PaperSheet` needs a wider sheet, and a fold for when the case closes.

### A little smaller, with more room

| | First version | In the game |
|---|---|---|
| Key | 114 x 29 mm, 1.6 mm between the frames | 103 x 25 mm, 4.9 mm between the frames |
| Letters on a key | 12 mm | 10.2 mm |
| Portrait on the journey | 25 mm | 21 mm |
| Stamp | 62 mm | 54 mm |
| Photo | 92 x 87 mm | 82 x 76 mm |
| "Learn more" | 94 x 26 mm | 82 x 23 mm |
| Smallest letters | 9 mm | 8.4 mm |

- **No letter is smaller than 8.4 mm.** That is about the smallest in the passport of today, so it is the limit.
- On the journey there is at least 9 mm between two texts next to each other, and 12 mm to the edge of the paper.
- The frames of the keys are part of the case, so the case needs a new model for this (`keys_side` in `render_wide.py`).

## The pages

- **The journey.** Eight stops on a dotted route, four along the top and four back below. Everybody who has answered keeps their portrait and answer. Now only the last answer is written out. The next one is red with a pencil circle. At the end the route goes back to Sputnik.
- **Pointing at a stop opens its page.** Now a player turns up to eight pages for that.
- **A trip.** Left the stamp and the sentence, right a photo on a paper clip, with a sign with an arrow point: "Learn more". That is a shape that can be pressed, in the style guide.
- **The map** gets the same width.

## The first lesson

It belongs to the first planet that has a lesson. That is Earth, since it got [a lesson of its own](../../../Lessons/README.md#the-slides-of-earth) on 28 December 2026. Before that it was Mars. The code did not change.

| Step | What happens |
|---|---|
| The stamp | Back in space the passport opens on the trip. Only the paper side: the keys stay folded away, as when an answer is written |
| The photo | Wubbo clips a photo on the page. "This photo goes with it. There's a story behind it!" |
| Press it | "Press it, and I'll show you more." After 8 seconds he does it himself, as with the stamp in his own passport |
| The screen | It rolls down with the first slide. "Every planet has one. Press Done when you've seen enough." |
| It stays here | The passport comes back. "It stays right here, in your passport." Then the keys fold out |

- **One slide is enough**, and "Done" works at once. The menu button still closes everything. Then he offers it again after the next trip that has a lesson, and the photo is on its page already.
- **Later trips:** the photo is clipped on, and nobody asks anything. It has a "New" flag, and a small photo with a dot on the journey, until the player has opened it. That is kept in `SavedPassport`.

## Where it is in the project

| Part | What it does |
|---|---|
| `JournalView` | The paper side: turns around the hinge, folds in the middle, and takes the sheets of paper along |
| `PaperSheet`, `PassportPage.shader` | One sheet, in two halves when it is wide. Also writes an answer, and draws the teal ellipse |
| `StoryPage`, `StoryPrints` | The journey. The places of the stops are in `StoryPage` |
| `PassportPagesView` | Turning pages, the eight stops that can be pressed, and the photo |
| `PassportPhoto` | The photo on its clip, the sign "Learn more" and the flag "New" |
| `FirstLessonView` | Wubbo's part of the first lesson |
| `PassportModel` | `IsFirstLesson`, and which lessons the player has opened (`Lessons` in `SavedPassport`) |
| `PassportCase.fbx` | Made by [build_passport.py](../build_passport.py), with the sign, the clip and the flag |

- **A photo for a new lesson:** fill in "Photo", "Photo Name" and "Photo Part" in the lesson. A trip without a lesson shows the portrait of the friend who lives there.
- **Different from the preview.** After the story there is no place left for a ninth stop. So "Who is next?" with its empty circle takes the place of the question at the top.
- **Wubbo hangs further to the side** while the passport is open in space, or the wide case would cover him. His words hang higher, above a page that has turned.

## To judge on the headset

Is 49° comfortable, or do players have to turn their head? Does it cover too much of the view? Are 8 seconds long enough? Are the smallest letters still easy to read, and the smaller keys easy to hit?

## Make the preview again

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P render_wide.py -- 5 48
```

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P render_wubbo.py
```

```bash
python3 prepare.py
```

The page itself is in `preview`. After a change there:

```bash
python3 bundle.py
```
