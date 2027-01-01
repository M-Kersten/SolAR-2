# Ask Wubbo

Built on 25 December 2026, at the request of the user: a tap on Wubbo has to be useful. Before this, a tap on a planet flew the player back to space. Tested in the Unity editor with a simulated hand, not yet on the headset.

> **Changed later that day.** Wubbo has no screen any more: his words are low in view, and he asks something by holding out his hand. Taking his hand or tapping him are both a yes. On a planet he also goes on by himself when it is quiet. See [One question, eight stops](../../Story/README.md). The pictures on this page are older.

![Where we are, and what comes next](images/way.jpg)

**A tap on Wubbo is talking to him.** When he asks something, the tap is a yes. Otherwise the player asks him: where are we, and what comes next?

| Moment | What a tap does |
|---|---|
| On a planet, with something left to see | "I know the way!" Then he flies there, points and holds out his hand |
| The next one is right here | "Look, there is Juno! Point at it." |
| During a game | He says again what to do |
| Somebody explains something, for [who is 13 or older](../../Levels/README.md#teens--up-goes-on-telling) | It stops, and half a second later the story goes on. Only a real press does this, not holding still |
| Right after such an explanation | He tells it again. That is once, and the tap after that shows the way |
| Somebody else asked something in a game | "Somebody here needs your help. Look around!" |
| The question of the story is answered here | "Shall we fly on?", or "We saw everything here! Shall we fly on?" with his hand out. Only a yes flies back to space |
| In space | He names the next planet, points at it, and the yellow arrow shows the way |
| While the player places the Sun | He explains it again |
| **Another tap** | He tells something about this planet, about space, or about his name. What was explained here comes first. The tap after that shows the way again |
| He holds a poster, or holds out his hand | Yes |
| He has something in his hands, somebody else talks, or the passport is open | He giggles, without a sound |

The way back to space is still on the signpost and in the passport.

![Everything seen: shall we fly on?](images/leave.jpg)

**A hand that stays with him after a yes is no tap,** since 26 December 2026. It first has to be away from him for a second. Otherwise he would giggle while the player holds his hand in the dark.

**Why the first tap after an explanation repeats it,** since 1 January 2027: in the test it showed the way, and then the next tap meant "yes, let's go". So who wanted to hear it again was flown away. Who has stopped it halfway gets the way at once.

**When he holds the hand of the player,** a tap says nothing. So he lets go when somebody starts to explain something. That happens at Jupiter.

## His chest icon

It always shows what a tap does.

| Icon | Color of his eyes | A tap |
|---|---|---|
| Speech bubble | Blue | Asks him something |
| Arrow to the right, arrow down, arrow up | Green | Yes: go there, land, back to space |
| None | Blue | Nothing useful |

A heart is the third yes: hold my hand, on the night side of Jupiter. The arrow or the heart only appears when the player can read the question. So two quick taps never send anybody on a trip.

When something else happens before he can ask, such as the mug of water on Mars, he drops the question. The next tap shows the way again.

## Change something

Everything he says is in `Assets/Settings/Guide.asset`.

- **A new fact:** make a dialog in `Assets/Settings/Dialogs/Guide` and add it to the planet in `Guide.asset`. At most about 55 letters, because the words have two lines.
- **Only after a visit:** in space a chat can wait until the player was on a planet. He talks about his name after Mars, as [his story](../../Characters/Stories.md#wubbos-own-story) says.
- **Lines that belong together:** in space a chat can have more than one line. Then every next tap tells the next one, so "He was the first Dutch citizen in space" always comes right after the name.
- **A new place or planet:** nothing to do.

## How it works

| Part | What it does |
|---|---|
| `GuideController` | Decides what he answers, and what he does by himself when it is quiet. What comes next is from `MapGuide`, the same as on the map in the passport |
| `GuideInfo` | What he can say |
| `RobotOnPlanetView` | Where he floats on a planet, and where he points |
| `RobotHandView` | His hand with the drawn circle, and when it is taken |
| `SteadyHandView` | Pointing at him and holding still is a tap too |
| `RetrobotView.PointAt` | Turns his arm to a planet |

## Voices

All his lines have a voice since 25 December 2026. "Let's go to Mars!" and "Venus comes later. First we fly to Mars!" are recorded for every planet, and `DialogItem.About` chooses the right one. A new place needs no new recording of the chat. A new planet does: see [Stories and voices](../../Characters/Stories.md#how-they-are-made).

## To judge on the headset

- Is it easy to point at him?
- Is the speech bubble on his chest clear at a real size?
- Is it clear that another tap tells something else?
