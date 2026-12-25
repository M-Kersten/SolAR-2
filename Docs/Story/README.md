# One question, eight stops

**Approved by the user and built on 25 December 2026.** The whole trip has been played in the Unity editor by a pretend player, from the kiosk to the way home, and so has the demo. It has not been played on the headset yet; what to look at there is at the end of this page.

The user found the story hard to follow: "we're being pulled all over the place now losing the narrative and don't have any overview of it". They also did not like Wubbo's speech bubble, and wanted something other than a sign that he holds up. This page describes what came in its place. What everybody says is in [Stories and voices](../Characters/Stories.md).

![Hand in hand on the night side of Jupiter](images/hand.jpg)

## The question

Sputnik was the first one up there, and it asks: **"Did anybody come after me?"** The player and Wubbo visit everybody who did, one planet after the other, and bring the answers home.

| Stop | Friend | Answer | Together | What Wubbo learns | Why the next one |
|---|---|---|---|---|---|
| Earth | Sputnik 1 | It asks the question | Listen for its beep | He knows everything, he says | Somebody on Mars writes beeps too |
| Mars | Curiosity | "I'm still driving!" | Follow the lost river | He tells his secret: he has never travelled | One of its tools comes from Russia, like Venera |
| Venus | Venera 13 | "We landed here!" | Pack the suitcase | His poster was wrong, and he admits it | Mariner once flew past these clouds |
| Mercury | Mariner 10 | "I saw two planets!" | – | A mistake is not the end of a trip | Juno took a swing past a planet too |
| Jupiter | Juno | "People still beep!" | – | He is scared of the dark, and takes your hand | Cassini knows how deep the winds go |
| Saturn | Cassini and Huygens | "We came together!" | – | He asks what happens to you two after the trip | Voyager flew past here, and its neck got stuck |
| Uranus | Voyager 2 | "Ask me at Neptune!" | – | He has no poster, so you are the guide | Voyager flies ahead of you |
| Neptune | Voyager 2 | "I'm still going!" | – | Far away is not the same as gone | Somebody has been waiting since 1957 |
| Home | Sputnik 1 | "Privet!" | It hears all the answers | He is a real guide now | Who is next? |

## Six steps at every stop

1. **Look.** One line about where you are.
2. **Find.** Wubbo points at who lives there and holds out his hand. Take it, and you go.
3. **Meet.** They tell one story.
4. **Play.** One game together. Earth, Mars and Venus have one. The other planets go straight on.
5. **Ask.** Wubbo asks Sputnik's question, and the answer is written in the passport.
6. **Fly on.** The friend tells who to visit next, and Wubbo asks to fly on.

![Every stop has the same six steps](images/stops.jpg)

**The other places open after step 5.** The sea floor, the lava lake, the balloon and the rest cannot be pointed at before that. So nothing on the way pulls the player out of the story, and afterwards there is still something to explore.

## Talking: words low in view

![Juno talks](images/words.jpg)

- Everybody talks with a voice, and the words are low in view: always in the same place, with the name of who speaks in their own colour. There are no bubbles, screens or strips of paper any more.
- An arrow beside the words points at the speaker when they are out of view.
- The words follow the head slowly. That is the only exception to the rule in the [style guide](../UI/style-guide.md#motion) that panels never follow the head.
- During a game the words stay out of the way. They are above the suitcase on Venus and above the stones on Mars (`LowestWords` of the game), and never on the face of Wubbo or of who the player is with.
- The answers on the way home come out of the old radio, so they sound like a small loudspeaker.

## Answering: his hand

- Wubbo asks something by holding out his hand, with a ring of light around it. **Taking it is a yes:** reach for it, or point at it and press. A tap anywhere on him works too.
- The yellow arrow points at his hand after 8 seconds. Nobody answers for 30 seconds? Then he puts his hand down, and asks again 45 seconds later.
- A player who would rather see something else points at that. Then he asks about that place instead.
- **On the night side of Jupiter he asks for a hand because he is a little scared.** Then the player feels a soft heartbeat in the controller. After 14 seconds without a hand he goes on too: everything together is optional.

## The overview: the first page of the passport

![The first page](images/page.jpg)

- It shows the question, who has answered it and what they said, and in red who is next.
- When somebody answers, the passport comes out by itself, the answer is written, and it goes back. The player doesn't have to do anything.
- It replaces the map with the route and the last page ("Who came first?"). The map of the places on a planet is still there.
- After the story there is one empty place left: "Who is next?".

## When the player stops halfway

- **The story goes on after the last answer.** Somebody who left Mars before Curiosity answered hears "Next stop: Mars!" again the next time. Stamps and answers stay.
- **Nobody has asked the question yet? Then the next session begins with a new passport.** This also clears stamps from versions before this story, or Wubbo would skip those planets.
- During one session nobody is sent back. A player who leaves a planet early goes on to the next one, and at the end Wubbo names who has not answered yet.

## The way home

When all planets have answered, Wubbo names Earth as the next stop. In the meadow of 1957 the radio starts by itself, Sputnik comes down, and it hears all the answers. Then it says its first word. After that Wubbo knows where he stands: "This time I really know the way."

![Sputnik hears the answers](images/home.jpg)

## How it works

| Part | What it does |
|---|---|
| `Mouth` | On who talks: the name, the colour of the name, and whether it comes out of a radio |
| `SpokenWordsView`, `VoiceView` | The words low in view, and the voice that comes from the mouth |
| `GuideController` | What Wubbo does by himself: what he thinks of a place, the next place, and flying on |
| `RobotHandView`, `RetrobotView` | The hand, its ring of light, the heartbeat, and his arms |
| `TourModel` | Which planet is next, and when it is time to go home |
| `PassportModel` | Remembers stamps, places and answers between sessions, and where the story goes on |
| `LandmarkModel.IsOpen` | Closes the places on the side until the question is answered |
| `StoryPage`, `StoryPrints`, `AnswerPageView` | The first page, and the moment when an answer is written |
| `StorytellerView`, `StoryReader` | Somebody tells a story without a game |
| `HomecomingView` | The ending in the meadow |

## Change something

- **What somebody answers in the passport:** `Assets/Settings/Passport.asset`, the list `Friends`. The order of the list is the order on the page. Keep it the same as `FullTour.asset`.
- **What Wubbo thinks of a place:** `Remarks` of the landmark, in `Assets/Settings/Landmarks`. He says it once, at the first visit. With `AsksForHand` he holds out his hand.
- **What he says on the way:** `OnTheWay` of the stop in `FullTour.asset`, for example about the rock called Ockels before Jupiter.
- **The story of a planet without a game:** `Story` in the prefab of the place, for example `Neighbor/Story` in `Jupiter_Night.prefab`. A part can wait until the player was on another planet (`Only After`).
- **A new line:** a dialog in `Assets/Settings/Dialogs/<Game>` and a line with that name in the `MinigameInfo`. How to give it a voice is in [Stories and voices](../Characters/Stories.md#how-they-are-made). Spoken lines are no longer on the printed sheet, so there is no limit to how many there can be. Only the words on things, such as names and labels, are printed there.

## Left over

These belong to the old screen, its keys and the strips of paper. Nothing uses them any more, so they don't end up in the app. They are still in the project: `RobotScreen.shader`, `Screen.fbx`, `Screen.mat`, `Screen_Leds.mat`, `Prop_Mars_GoKey.mat`, `Prop_Mars_StayKey.mat`, `Page_Dots.png`, and the materials that end in `_Slot`, `_Strip` and `_Card` in `Assets/Art/Minigames`. Three recorded lines are not said any more either: `Dialog_River_Look`, `Dialog_River_End` and `Dialog_Suitcase_More`.

## To judge on the headset

- Are the words large enough, and is low in view a comfortable place for them?
- Can the player reach his hand without stretching?
- Does the heartbeat feel like a hand, or like a fault of the controller?
- Is the passport page readable in the 6 seconds that it is there?
- Is 45 seconds the right time before he asks again?
- Mercury and further have a story and no game yet. Is that too little to do there?
