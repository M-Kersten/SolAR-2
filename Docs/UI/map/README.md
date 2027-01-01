# The map

Built in the game on 24 December 2026. Tested in the Unity editor with a pretend player, not yet on the headset. The points under "To judge on the headset" are not decided.

> **Changed on 25 December 2026.** The page with the route is gone. The first page is now [the story](../../Story/README.md#the-overview-the-first-page-of-the-passport): the question, who answered it, and who is next. The map of the places on a planet stayed, and is the second page. The first of the two pictures below is older.
>
> **Changed on 28 December 2026.** The map is as wide as the [wide passport](../passport/wide/README.md). To the sides there is more room for the distance than up and down, but the directions are still real. [This is how it looks now](../passport/wide/images/game-map.jpg).

The map is a page of the [passport](../passport/README.md). The player opens it like the pause menu: the menu button of the left controller, or a look at the left palm and a pinch. It answers three questions: where have I been, what do I do now, and where is it?

- Pictures: [in the game](images/view-map.jpg), [the two maps close up](images/view-pages.jpg)

## The map

| Page | When | What it shows |
|---|---|---|
| The name of the planet | On a planet | The places on this planet around the player. The top of the map is where the player looked when they opened it. |

The passport opens on the story, and the map is one page further. When a stamp is due it opens on the page of that trip, as before. In space and at home there is no map.

| Sign | Meaning |
|---|---|
| Red name | The next place |
| Dark pin | The player is here |
| Open circle | A place to go to |
| Red dot with a check | A place that the player has seen |

**Not to scale.** The directions are real. A place further away is further from the pin, but not in proportion.

## The help at the bottom

A round dial, a few words and a sentence. The arrow on the dial points in the real direction, seen from where the player looked when they opened the map.

| Moment | Dial | Text |
|---|---|---|
| The Sun is not placed yet | Sun | Next: Earth. First put the Sun in your room. |
| In space, and for a place on a planet | Arrow | Next: Venus. Look to your left and point at it. |
| All places on this planet are seen | Check | Mars is done! Press "To space" for the next trip. |
| The deck of Jupiter sails | Cloud | Hold on! We are sailing to a new place. |
| All planets are visited | Check | All 8 planets! You can go back to any of them. |

The order of the trips comes from `Assets/Settings/Passport.asset`. Players are free to skip a planet: the map then still names the first one that they have not visited.

## Add something

- **A place on a planet:** nothing to do. The map shows every landmark that the planet has, with the name from its `LandmarkInfo`. Keep that name under about 12 letters. Tried with eight places at once.
- **A planet in the story:** add the trip and the friend who lives there to `Passport.asset`.
- **A new picture:** change `build_map.py`, run it in this folder, and copy the result to `Assets/Art/Props/Textures`. `map-mars-outline.png` is called `Map_Mars_Outline.png` there.

```bash
python3 build_map.py
```

## How it works

| Part | What it does |
|---|---|
| `MapGuide` | Decides what is next, in which direction, and which text belongs to it |
| `MapPrints` | Prints the map when the passport opens on a planet, on a small sheet of its own |
| `PlaceMap` | Draws it |
| `MapNames` | Gives each name a place where it covers the least. Who goes first takes the best spot, so since 29 December 2026 every name goes first once, and the best of those maps stays |
| `PassportModel` | Remembers the visited planets, the places and the answers, in a file for each passport |

- **The map is printed once each time the passport opens.** It does not turn along with the player. Close and open it for a new direction.
- **Printing takes four or five frames.** The cover starts to open after 150 ms, so the paper is ready before anybody sees it.

## To judge on the headset

- Can a player read the names? At 8.6 mm they are among the smallest text in the game.
- Is the arrow clear, or do players expect it to turn along with them?
- Does it feel right that the passport opens on the map and not on the stamps?
- Does opening the passport stay smooth? In the editor it took 1 to 5 ms.
- Does it work with bare hands?
