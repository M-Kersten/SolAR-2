# One question, eight stops

**Approved by the user and built on 25 December 2026.** The whole trip has been played in the Unity editor by a pretend player, from the kiosk to the way home, and so has the demo. It has not been played on the headset yet; what to look at there is at the end of this page.

The user found the story hard to follow: "we're being pulled all over the place now losing the narrative and don't have any overview of it". They also did not like Wubbo's speech bubble, and wanted something other than a sign that he holds up. This page describes what came in its place. What everybody says is in [Stories and voices](../Characters/Stories.md).

![Hand in hand on the night side of Jupiter](images/hand.jpg)

## The question

Sputnik was the first one up there, and it asks: **"Did anybody come after me?"** The player and Wubbo visit everybody who did, one planet after the other, and bring the answers home.

| Stop | Friend | Answer | Together | What Wubbo learns | Why the next one |
|---|---|---|---|---|---|
| Earth | Sputnik 1 | It asks the question | Listen for its beep, and launch its rocket | He knows everything, he says | Somebody on Mars writes beeps too |
| Mars | Curiosity | "I'm still driving!" | Follow the lost river | He tells his secret: he has never travelled | One of its tools comes from Russia, like Venera |
| Venus | Venera 13 | "We landed here!" | Pack the suitcase | His poster was wrong, and he admits it | Mariner once flew past these clouds |
| Mercury | Mariner 10 | "I saw two planets!" | Shine light into the dark | A mistake is not the end of a trip | Juno took a swing past a planet too |
| Jupiter | Juno | "People still beep!" | Hold still for a photo | He is scared of the dark, and takes your hand | Cassini knows how deep the winds go |
| Saturn | Cassini and Huygens | "We came together!" | Keep dry under an umbrella | He asks what happens to you two after the trip | Voyager flew past here, and its neck got stuck |
| Uranus | Voyager 2 | "Ask me at Neptune!" | Turn along for a photo | He has no poster, so you are the guide | Voyager flies ahead of you |
| Neptune | Voyager 2 | "I'm still going!" | Call with a ship's horn, and give your hand | Far away is not the same as gone | Somebody has been waiting since 1957 |
| Home | Sputnik 1 | "Privet!" | Everybody gets a place in the sky, and so do you | He is a real guide now | Who is next? |

**Ask Sputnik's question about Uranus, and the answer is no for the first time.** At every planet before this one somebody came after the first visitor. Voyager 2 says: "Nobody was here before me. And nobody has come since." It saw one half of the planet and its moons, on one day, and the other half was dark. So this is where Wubbo has no poster, where you become the guide, and where the last question of the trip is heard for the first time: "Who comes before it gets dark?" Since 29 December 2026 [five places around Uranus](../Trips/Uranus/places.md#how-it-belongs-to-the-story) are about that. At one of them you draw the empty half of the map yourself.

**Neptune is the end of the line, and Wubbo knows it.** At Jupiter he was scared of the dark. Here he says that he isn't any more, and then it thunders behind you. Since 30 December 2026 the way to Voyager 2 goes through a storm, and after its answer Wubbo asks: "The last planet has five scary places. Do you dare?" In [the last of them](../Trips/Neptune/places.md) you put out the light yourself. There hangs a ring with a piece that is called Courage, and he finds out what that is: "I was scared, and I went anyway."

## Six steps at every stop

1. **Look.** One line about where you are.
2. **Find.** Wubbo points at who lives there and holds out his hand. Take it, and you go.
3. **Meet.** They tell one story. On Earth you are in the middle of it: Sputnik takes you along to [its launch](../Trips/Earth/launch.md).
4. **Play.** One game together. Every stop has [its own](../Trips/README.md#one-for-each-robot).
5. **Ask.** Wubbo asks Sputnik's question, and the answer is written in the passport.
6. **Fly on.** The friend tells who to visit next, and Wubbo asks to fly on.

![Every stop has the same six steps](images/stops.jpg)

**The other places open after step 5.** The sea floor, the lava lake, the balloon and the rest cannot be pointed at before that. So nothing on the way pulls the player out of the story, and afterwards there is still something to explore.

## Talking: words low in view

![Juno talks](images/words.jpg)

- Everybody talks with a voice, and the words are low in view: always in the same place, with the name of who speaks in their own colour. There are no bubbles, screens or strips of paper any more.
- An arrow beside the words points at the speaker when they are out of view.
- **Between two lines it is quiet for about a second.** It was two and a half, and that was too long. Change it for the whole game with `Silence` in `DialogItem`.
- The words follow the head slowly. That is the only exception to the rule in the [style guide](../UI/style-guide.md#motion) that panels never follow the head.
- During a game the words stay out of the way. They are above the suitcase on Venus, the stones on Mars and the photos on Jupiter (`LowestWords` of the game), and never on the face of Wubbo or of who the player is with. When the player holds something long, such as the pole on Saturn, the words hang in front of it (`PlayerRig.HeldUp`). At Neptune the player uses something close by: the words hang beside the horn, and below the golden record (`PlayerRig.InUse`).
- On the way home the answers come out of the sky, from the friend who gave them. The words are low in view then too.

## Answering: his hand

- Wubbo asks something by holding out his hand, with a drawn circle around it. **Taking it is a yes:** reach for it, or point at it and hold still. A press works too, and so does a tap anywhere on him.
- **He also asks where the sun goes.** When the player lets go of it, he says "Is that a good place?" and holds out his hand. There is no key for that any more.
- **He can give something too,** such as his mirror on Mercury. Taking it works the same.
- The yellow arrow points at his hand after 8 seconds. Nobody answers for 30 seconds? Then he puts his hand down, and asks again 45 seconds later.
- A player who would rather see something else points at that. Then he asks about that place instead.
- **On the night side of Jupiter he asks for a hand because he is a little scared.** Then the player feels a soft heartbeat in the controller. After 14 seconds without a hand he goes on too: everything together is optional. In the photo that Juno takes, he asks for it once more.

## The overview: the first page of the passport

![The first page](../UI/passport/wide/images/game-journey.jpg)

- It shows the question, and the eight stops as a route. Who has answered has a portrait and an answer, and who is next is red with a pencil circle. Since 28 December 2026 every answer stays readable, because the page is twice as wide: see [the wide passport](../UI/passport/wide/README.md).
- Pointing at a stop and pressing it opens its page.
- When somebody answers, the passport comes out by itself, the answer is written, and it goes back. The player doesn't have to do anything.
- It replaces the map with the route and the last page ("Who came first?"). The map of the places on a planet is still there.
- After the story there is one empty place left: "Who is next?".
- Next to Sputnik it says "Beep, beep!". Its word "Privet!" is still what it says at the end.

## When the player stops halfway

- **The story goes on after the last answer.** Somebody who left Mars before Curiosity answered hears "Next stop: Mars!" again the next time. Stamps and answers stay.
- **Nobody has asked the question yet? Then the next session begins with a new passport.** This also clears stamps from versions before this story, or Wubbo would skip those planets.
- **There are three passports at the kiosk**, each with its own journey. The player goes on with the one that was used last, or takes another. See [the kiosk](../UI/kiosk/README.md#the-passports-on-the-counter).
- During one session nobody is sent back. A player who leaves a planet early goes on to the next one, and at the end Wubbo names who has not answered yet.

## The way home

When all planets have answered, Wubbo names Earth as the next stop. In the meadow of 1957 the radio starts by itself, and Sputnik comes down. Then it becomes night. With every answer a spark flies out of the old radio, and somebody you met lights up among the stars. Sputnik says its first word. One place in the sky is still empty, and that is for the player. When they wave, everybody waves back and stars fall all over the sky. After that Wubbo knows where he stands: "This time I really know the way."

![Everybody is in the sky, and so is the player](images/home.jpg)

Until 26 December 2026 the answers only came out of the radio. The user wanted the end of the game to be more momentous. How it works now is in [The way home](../Trips/Home/README.md).

## How it works

| Part | What it does |
|---|---|
| `Mouth` | On who talks: the name, the colour of the name, and whether it comes out of a radio |
| `SpokenWordsView`, `VoiceView` | The words low in view, and the voice that comes from the mouth |
| `GuideController` | What Wubbo does by himself: what he thinks of a place, the next place, and flying on |
| `RobotHandView`, `RetrobotView` | The hand, the circle around it, the heartbeat, and his arms |
| `TourModel` | Which planet is next, and when it is time to go home |
| `PassportModel` | Remembers stamps, places and answers between sessions, and where the story goes on |
| `LandmarkModel.IsOpen` | Closes the places on the side until the question is answered |
| `StoryPage`, `StoryPrints`, `AnswerPageView` | The first page, and the moment when an answer is written |
| `StorytellerView`, `StoryReader` | Somebody tells a story. There can be a game in the middle of it (`StoryGameView`) |
| `HomecomingView`, `NightSkyView` | The ending in the meadow, and the sky with everybody in it |

## Change something

- **What somebody answers in the passport:** `Assets/Settings/Passport.asset`, the list `Friends`. The order of the list is the order on the page. Keep it the same as `FullTour.asset`.
- **What Wubbo thinks of a place:** `Remarks` of the landmark, in `Assets/Settings/Landmarks`. He says it once, at the first visit. With `AsksForHand` he holds out his hand.
- **What he says on the way:** `OnTheWay` of the stop in `FullTour.asset`, for example about the rock called Ockels before Jupiter.
- **The story of a planet:** `Story` in the prefab of the place, for example `Neighbor/Story` in `Jupiter_Night.prefab`. A part can wait until the player was on another planet (`Only After`), and it can end with a game (`Game`).
- **A new line:** a dialog in `Assets/Settings/Dialogs/<Game>` and a line with that name in the `MinigameInfo`. How to give it a voice is in [Stories and voices](../Characters/Stories.md#how-they-are-made). Spoken lines are no longer on the printed sheet, so there is no limit to how many there can be. Only the words on things, such as names and labels, are printed there.

## Left over

These belong to the old screen, its keys and the strips of paper. Nothing uses them any more, so they don't end up in the app. They are still in the project: `RobotScreen.shader`, `Screen.fbx`, `Screen.mat`, `Screen_Leds.mat`, `Prop_Mars_GoKey.mat`, `Prop_Mars_StayKey.mat`, `Page_Dots.png`, and the materials that end in `_Slot`, `_Strip` and `_Card` in `Assets/Art/Minigames`. Three recorded lines are not said any more either: `Dialog_River_Look`, `Dialog_River_End` and `Dialog_Suitcase_More`.

## To judge on the headset

- Are the words large enough, and is low in view a comfortable place for them?
- Can the player reach his hand without stretching?
- Does the heartbeat feel like a hand, or like a fault of the controller?
- Is the passport page readable in the 6 seconds that it is there?
- Is 45 seconds the right time before he asks again?
- Is one second of holding still long enough not to press by accident, and short enough not to get bored?
- At Neptune you hold your hand in front of the golden record. Do players do that by themselves?
- Is the sky at the end nice to look at, or does your neck get tired?
