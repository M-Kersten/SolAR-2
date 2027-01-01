# Stories and voices

What the [characters](README.md) and Wubbo, the travel guide, tell the player, how they sound, and how one story leads to the next.

**The whole story is in the game since 25 December 2026:** all eight planets and the way home. What is different from this page is under [In the game now](#in-the-game-now). How a player keeps the overview is in [One question, eight stops](../Story/README.md). Everybody has a chosen voice, and every line is recorded except [the newest 33](#how-they-are-made) and the one real word of Sputnik at the very end. Start with [the whole trip](Voices/listen/whole-trip.mp3), 11 minutes.

## The story in short

Sputnik 1 was the first one up there. It said "beep" for 22 days, then its batteries were empty. It never found out what happened next, so it asks the player one question:

> **"Beep?"** Did anybody come after me?

The player travels from planet to planet and asks everyone. Each robot gives an answer to take along and sends the player on to somebody it really has something to do with. At the end the player flies home, and Sputnik hears all the answers.

This gives the game the route and the ending it did not have yet.

The player does not travel alone. Wubbo comes along on every trip, and he has [a story of his own](#wubbos-own-story).

## The order

| | Planet | Who | Why here |
|---|---|---|---|
| 1 | Earth | Sputnik 1 | The first satellite. Asks the question |
| 2 | Mars | Curiosity | Writes beeps in the sand with its wheels, and is still at work |
| 3 | Venus | Venera 13 | Curiosity has a Russian tool that looks for water. Venera comes from the same country as Sputnik |
| 4 | Mercury | Mariner 10 | Really flew from Venus to Mercury |
| 5 | Jupiter | Juno | Used the same trick as Mariner: a swing past a planet |
| 6 | Saturn | Cassini and Huygens | Measured the winds, as Juno did at Jupiter |
| 7 | Uranus | Voyager 2 | Flew past Saturn, and then its neck got stuck |
| 8 | Neptune | Voyager 2 | The farthest. Has a greeting for Sputnik |
| 9 | Earth again | Sputnik 1 | The ending |

**The order is chosen.** On 24 December 2026 the user put Mars right after Earth. It is also the order of the pages in the passport.

**Two parts are real routes.** Mariner 10 flew from Venus to Mercury, and Voyager 2 flew past Jupiter, Saturn, Uranus and Neptune.

**Two chapters:** the small rocky planets (1 to 4) and the giants (5 to 9). That difference is one of the learning goals. A trip should take 4 to 6 minutes, so a chapter takes about 16 to 24 minutes. The end of a chapter is a good moment to stop.

**How planets open:** one after the other, in this order. The user chose that on 25 December 2026, to guide the player. Before that, all planets were open from the start.

- The next planet opens when the player comes back from the one before it, also when they did not finish the game there. A planet stays open after that.
- A closed planet shows its poster, and the key says "Mars first!". Wubbo says it too: "Saturn comes later. First we fly to Mars!"
- Who waits for 9 seconds gets the yellow arrow to the next planet. The first page of the passport names it too.
- **The order** is in `Assets/Settings/FullTour.asset`. Keep it the same as the pages and the friends in the passport (`Passport.asset`), because the story page follows those.
- **To try a planet without the trips before it:** in the Unity editor, menu **SolAR > Open all planets**. A build never has this.

### What this changes in earlier plans

| Earlier | With this order |
|---|---|
| The first three posters are Mars, Venus and Jupiter (a proposal) | Earth, Mars and Venus, the first three trips. The question "Which one is the hottest?" can stay |
| The passport has a page for the Moon | The Moon has no robot yet, so it is not in the route |

## Rules for the stories

1. **At most 12 words in a line**, the same as for the minigames.
2. **Only talk about somebody the player has met, or is about to meet.**
3. **Every link between two robots is real.** They share a planet, a country, a trick, a launch pad or a discovery.
4. **They know how their own story ended**, and say so calmly. Nobody is scary or sad for long.
5. **One long story, two short ones.** The long one plays the first time. Pointing again gives a short one, so nobody repeats themselves.
6. **The voice tells, the text helps.** Every line is also there to read. Wubbo's screen has room for three lines of about 20 letters.

## The voices

The accent comes from where a robot was made, or from the person it is named after.

| Who | Accent | Where it comes from | How it speaks | Its own word |
|---|---|---|---|---|
| Wubbo | Light Dutch | Named after Wubbo Ockels, the first Dutch citizen in space | Upbeat and friendly, a travel companion and not a teacher. Never in a hurry. At first a bit too sure of himself | "Hi, I'm Wubbo!" |
| Sputnik 1 | Only beeps | Soviet Union, 1957 | High and short. A question goes up at the end. Wubbo translates | "Beep", and one real word at the very end |
| Venera 13 | Russian | Lavochkin, near Moscow | Low, slow and polite. Dry jokes, never laughs at them | "Privet!" |
| Mariner 10 | American, 1970s | Built by Boeing, from Seattle | Fast and cheerful, like a radio host in a hurry | "Can't stop!" |
| Curiosity | American, California | Built in Pasadena | Young, soft, stops halfway to look at something | "Oh! A rock!" |
| Juno | American, Texas | Led by an institute in San Antonio | Warm, grand and slow, like a queen on a ranch | "Howdy!" |
| Cassini | Light Italian | Named after an Italian astronomer, and its dish comes from Italy | Caring, a little worried, sings its sentences | "Ciao!" |
| Huygens | Dutch | Named after Christiaan Huygens, and developed at the space centre in Noordwijk | Small, quick, interrupts | "Hoi!" |
| Voyager 2 | American, older | Built in Pasadena in the 1970s | Old, slow storyteller. Has picked up some Australian words, because only the dish in Canberra can call it | "Pardon?" |

- **Four Americans must not sound the same.** So they differ in region, age and speed, and not only in what they say.
- **An accent is not a joke.** Everybody speaks correct English. The jokes come from what happened to them.
- **Take voices of people who really speak that way** for Wubbo, Venera, Cassini and Huygens. The first test voices were Americans and Britons who were told to do an accent. A real speaker is not enough: see [the two models](#picking-the-final-voices).
- **Say "Soviet", not "Russian", for the country.** Russian is the language Venera speaks. The Soviet Union was more than Russia.
- **Wubbo and Huygens are both Dutch.** Huygens is small, high and quick, so you still hear who is talking.
- **Two choices were free.** Huygens was built in Cannes, so French is just as true. Juno was built by a company with its space division in Colorado. Texas makes it easier to tell apart.

### How they are made

**ElevenLabs speaks, and then our own effects make it a robot.** The user chose this on 24 December 2026. Sputnik only beeps, because the real one only made a tone. Since 25 December 2026 its beeps are cut from one long tone of ElevenLabs, see [Sound and music](../Sound/README.md#things-places-and-games).

Every effect is something that robot really has:

| Who | What you hear |
|---|---|
| All of them | A buzzing tone that follows the melody of the voice in small stairs. S, T and K stay natural, so that the words stay clear |
| Venera 13 | Deep and dull, from inside a thick hull |
| Mariner 10 | A radio from the 1970s |
| Curiosity | Small and light, with bigger stairs in its melody |
| Juno | Comes and goes a little, because it keeps turning |
| Cassini | A shine around the voice, like its foil |
| Huygens | High and tiny, from a small shell |
| Voyager 2 | An old, weak signal that wavers and hisses |

| File in [Voices](Voices) | What it is |
|---|---|
| `listen/whole-trip.mp3` | **Everything in the order of the trip,** 11 minutes, with Wubbo and all robots. Without the short stories |
| `listen/earth.mp3`, `mars.mp3`, … `neptune.mp3`, `ending.mp3` | The story of each stop, and what the robot says about the others |
| `listen/mars-short.mp3`, … `neptune-short.mp3` | The short stories, for pointing again |
| `shortlist/Venera-story.mp3` | The story of Venera twice: first Alexey, then Stanislav |
| `listen/secret.mp3` | Wubbo's secret on Mars. It starts with two lines of Curiosity |
| `shortlist/wubbo/` | The same scene with Ido and Thomas, a more cheerful John, and the older recordings of Wubbo |
| `listen/wubbo-journey.mp3` | **Wubbo's whole story** in three minutes, from the kiosk to the way home. The other robots are not in it, except Curiosity on Mars and one answer of Huygens |
| `listen/wubbo-….mp3` | The same story, one file per stop. Also his name, and his two short ones on Earth |
| `listen/cast.mp3` | Wubbo, Curiosity, Venera, Mariner, Juno, Cassini, Huygens, Voyager: one line each |
| `listen/venus-game.mp3`, `venus-mercury.mp3` | What Wubbo and Venera say in the suitcase game. Made on 25 December 2026 |
| `listen/mercury-game.mp3`, `jupiter-game.mp3`, `saturn-game.mp3`, `uranus-game.mp3`, `birth.mp3`, `way-home.mp3` | What everybody says in those four games, when the planets are born, and at the end. Made on 26 December 2026 |
| `listen/wubbo-mercury-places.mp3` | What Wubbo says at the five places in the distance on Mercury. Made on 29 December 2026 |
| `listen/wubbo-jupiter-places.mp3`, `lesson-jupiter.mp3` | What Wubbo says at the six places around Jupiter, and in its lesson. Made on 29 December 2026 |
| `listen/wubbo-saturn-places.mp3`, `lesson-saturn.mp3` | What Wubbo says at the five places around Saturn, and in its lesson. Made on 30 December 2026, and the surfing on 31 December |
| `listen/wubbo-uranus-places.mp3`, `lesson-uranus.mp3` | What Wubbo says at the five places around Uranus, and in its lesson. Made on 30 December 2026 |
| `listen/wubbo-neptune-places.mp3`, `lesson-neptune.mp3` | What Wubbo says in the thunderstorm and at the five places around Neptune, and in its lesson. Made on 30 December 2026 |
| `listen/wubbo-age.mp3`, `explain-orbit.mp3`, `explain-boiling.mp3`, … `explain-one-key.mp3` | The question at the kiosk, and [the nine explanations](../Levels/explanations.md) for who is 13 or older. Made on 1 January 2027, with an eighth slide in every `lesson-….mp3` |
| `listen/wubbo-space.mp3` | Wubbo names the next planet, seven times |
| `listen/wubbo-help.mp3`, `wubbo-visit.mp3`, `wubbo-later.mp3`, `wubbo-chat.mp3`, `wubbo-earth-places.mp3`, `wubbo-listen.mp3`, `wubbo-mars.mp3`, `wubbo-river.mp3`, `curiosity-river.mp3`, `wubbo-venus-places.mp3`, `wubbo-far-places.mp3` | The 239 lines that were only text in the game until 25 December 2026 |
| `listen/how-robotic.mp3` | Curiosity and then Venera, four times each: as recorded, less robotic (0.55), as chosen (0.8), more robotic (1) |
| `listen/wubbo-accent.mp3` | One line of Wubbo, three times: American, light Dutch, strong Dutch |
| `shortlist/test-voices/` | The first test voices of the seven robots. They are not used any more |
| `lines.json` | Who says what, with which ElevenLabs voice |
| `raw/`, `robot/` | Every line as recorded, and as a robot |

```bash
python3 Docs/Characters/Voices/build_voices.py speak
```

```bash
python3 Docs/Characters/Voices/build_voices.py effects
```

```bash
python3 Docs/Characters/Voices/build_voices.py words
```

```bash
python3 Docs/Characters/Voices/to_unity.py do
```

The first records only lines that are new or changed, and costs credits. The second is free and takes about half a minute. The third lets ElevenLabs write down what it hears, and tells where that is not the line; it costs a few credits. The fourth puts every voice in the game, at the line with the same words, and tells which lines have no voice. It skips a line that is not recorded yet. It is free, and without `do` it only tells what it would change. Seven lines are cut from longer ones, so nobody had to record them: run `cut_voices.py` when one of those recordings changes.

After that, measure how loud they are, or the new ones talk without moving their eyes:

```bash
python3 Docs/Characters/Voices/bake_loudness.py
```

That makes `Assets/Resources/VoiceLoudness.bytes` (20 values per second, 55 KB for 534 voices). The game can't look into a compressed sound. The eyes of Wubbo, the lamps of the others and all nods follow it.

**Every line that was in the game on 25 December 2026 has a voice,** asked for by the user. On 26 December 76 were added, also asked for: the games of Mercury, Jupiter, Saturn and Uranus, the birth of the planets, the way home, and five helping sentences that changed. On 27 December the 18 lines of the game at Neptune and the 15 of the launch of Sputnik followed, asked for as well. On 28 December Wubbo got three more, to explain how the planets are born. That makes 512. The last 239 of 25 December are the help, the games, the places, the chats and Curiosity's part of the river game. 36 of them say the name of a planet: Unity chooses the right one (`PlanetVoices` of a `DialogItem`). When a line says something else than what is written, like "seventy" for 70, `written` in `lines.json` has both. Everybody is 0.8 robotic, which the user chose by ear. Another number after `effects` makes everybody less or more robotic.

**Watch out:**

- **The game does not use the default voices of ElevenLabs any more.** ElevenLabs stops [all of them](https://elevenlabs.io/docs/overview/capabilities/voices) on 31 December 2026. The chosen voices come from the Voice Library, where the owner of a voice can take it away. So record all lines of a robot soon, and look at the [notice period](#picking-the-final-voices).
- **A free ElevenLabs account may not be used for something you sell.** That needs a [paid plan](https://elevenlabs.io/terms-of-use).
- **A computer measured how clear the words are** (STOI: 0.86 to 0.92 of 1 for each robot, 0.78 for the worst line; about 0.75 is enough). Whether the accents are right, and whether it is nice to listen to, needs ears.

### Picking the final voices

These are voices of real people from the [Voice Library](https://elevenlabs.io/voice-library), found on the public pages of ElevenLabs on 24 December 2026. Each one says the same line as its robot in the test. In every file you hear each voice twice: **first as recorded, then as the robot**. The files are in [Voices/shortlist](Voices/shortlist).

**The first voice of every row is chosen, except for Venera: Stanislav.** On 24 December 2026 the user picked John for Wubbo and Stanislav for Venera from recordings, and said "Use the first picks" for the others. Those were picked from what ElevenLabs writes about the voices. `_first-picks.mp3` has the first voice of every row, as a robot.

| Robot | Order in the file, with voice ID | Why the first one |
|---|---|---|
| Wubbo | John `Jn7U4vF8ZkmjZIZRn4Uk`, Ido `dLPO5AsXc3FZDbTh1IKa`, Thomas `tvFp0BgJPrEXGoDhDIA4`, and John again with the v4 model | **Chosen by the user on 24 December 2026,** next to Ido and Thomas: John, a bit upbeat and with a lively melody. "Yes, that's him" |
| Curiosity | Halley `eBvoGh8YGJn1xokno71w`, Hope `OYTbf65OHHFELVut7v2H`, Allison `xctasy8XvGp2cVO9HL9k` | American, young, easy to listen to |
| Venera 13 | Alexey `XaEUesE01wKIKaa0xI0h`, **Stanislav** `ogi2DyUAKJb7CEdqqvlU`, Marat `vQxSi2EuaRWwBw3nn6dK` | **Stanislav is chosen,** the second one: Alexey speaks almost on one tone |
| Mariner 10 | Parker `Dnd9VXpAjEGXiRGBf1O6`, Hale `dXtC3XhB9GtPusIpNtQx`, Adam `wBXNqKUATyqu0RtYt25i` | American radio and TV presenter |
| Juno | Ms. Walker `DLsHlh26Ugcm6ELvS0qi`, Eryn `dj3G1R1ilKoFKhBnWOzG` | Warm and proud, from the American South. Eryn costs 1.7 times as much |
| Cassini | Silvia `NeTWyxKL7qMefrZEowed`, Caty `5DTSWAtuA2BoWMSMFTRP`, Ginevra `75MqelvgFq5upx0r44WK` | Speaks English with an Italian accent, warm |
| Huygens | Roos `7qdUFMklKPaaAVMsBTBt`, Emma `OlBRrVAItyi00MuGMbna`, Melanie `SXBL9NbvTrjsJQYay2kT` | Dutch, young and cheerful, the highest of the three |
| Voyager 2 | Spuds Oxley `NOpBlnGInO9m6vDvFkFC`, Storytime Oxley `iUqOXhMfiOIbBejNtfLR`, Billy Hardscrabble `zQzvQBubVkDWYuqJYMFn` | A grandpa who tells tall tales |

**Two models, because of the accents.** The newest model of ElevenLabs, Eleven v4, [takes foreign accents away on purpose](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/eleven-v4): a Dutch voice then speaks English like a native speaker. The older Multilingual v2 [keeps the accent](https://elevenlabs.io/docs/overview/models). So:

- **Wubbo, Venera, Cassini and Huygens:** `eleven_multilingual_v2`. It cannot follow notes about the mood, such as `[excited]`. Instead a line can have a sentence that comes before it and is not spoken, such as "He looked at his feet and said quietly:".
- **The Americans:** `eleven_v4`, with those notes.

In `lines.json` every voice can have its own `model`. A voice that talks too fast gets a `pace`: John has 0.9.

**All lines of the seven are recorded,** on 24 December 2026. How lively they are, in semitones up and down (7.5 or more is good):

| Mariner | Juno | Voyager | Curiosity | Huygens | Cassini | Venera |
|---|---|---|---|---|---|---|
| 11.1 | 10.7 | 10.2 | 9.1 | 8.5 | 6.3 | 8.8 |

- **Venera changed from Alexey to Stanislav,** chosen by the user on 24 December 2026, with the same story in both voices to compare. Alexey speaks almost on one tone (3.2), whatever the mood or setting. Stanislav talks fast, so he has a `pace` of 0.9. `shortlist/Venera-story.mp3` has both, Stanislav still without the slower pace. The lines of Alexey are in `shortlist/venera-alexey/`.
- **Cassini is calm.** She got a livelier setting, which helped a little (5 to 6.3). Her sad lines may be calm.
- **Huygens speaks a little slower** (`pace` 0.9), because the words went by too fast.
- **For the Americans a mood is a tag in `lines.json`,** such as `[happy, proud]`. A sad tag makes a line flat, so quiet lines have a tag such as `[slow, sighing]`. A tag to whisper makes it flat too.
- **The recordings of the Russian voices have a rumble** that you hardly hear, the most with Alexey. It can hide the melody from the robot effect. The script takes it away (`clean`).
- **Cassini and Huygens say two lines together** (`Both` in `lines.json`). Huygens is softer there, or you cannot follow it. The game has to play two sounds at once for this.

**How upbeat is Wubbo?** A bit, with a lively melody. The user chose this on 24 December 2026, instead of a clearly cheerful John with the v4 model. His first recordings had the flattest melody of all robots, so:

- **All his 47 lines are recorded.** On Uranus he has lines for a player who points at something, but no answers yet to what they point at.
- **Every line should go up and down by at least 7.5 semitones.** Four calm lines are just below that, also after more takes: 6.8 to 7.4. `python3 build_voices.py check` measures this for free. A line that says FLAT gets another number at the end of its row in `lines.json`: that gives another take.
- **A cry in the sentence before it makes an English line lively.** With "Wow! He could not believe his eyes! He jumped high in the air and cried out, thrilled:" half of the lines reached 7.7 or more. With "his voice jumping with excitement" that was 6.2. For a slide of a lesson: "She asked how it ended. He shouted with excitement, his voice jumping up and down:". Found on 30 December 2026, at Saturn.
- **In Dutch, `[cheering]` adds a cheer that nobody wrote,** such as "Jeej!". `[overjoyed, proud]` doesn't. When there is a silence after it, you can cut the cheer off, and that is free.
- **Speech-to-text sometimes skips a number.** Before you pay for another take, let it listen again and look at the time of every word: a gap means that Wubbo did say it.
- **His robot effect gives back the highs and lows** that it takes away (`sing` in `build_voices.py`).
- **At a question his voice goes up.** Check that by ear.

**Still to check by hand:** open every chosen voice in ElevenLabs and look at its [notice period](https://elevenlabs.io/docs/help-center/product/voices/voice-library/what-is-a-notice-period). That is how long you can still use it after its owner takes it away: 30 days to 2 years. Without one, the voice is gone at once. A voice with ∞ always stays. The public pages do not show this, so prefer a long period, and record all lines of a robot in one go.

## Wubbo's own story

**Chosen on 24 December 2026.** The user asked for bonding and character development, and said yes to his secret. Every step is in the game since 25 December 2026.

**Wubbo's secret: he has never been anywhere.** At the kiosk he says that he knows the way to every planet. On Mars he admits that he only knows his posters. A guide can only leave with a traveller, and nobody ever rang his bell until the player did. So this is the first trip for both of them.

| | |
|---|---|
| He wants | To be a real travel guide |
| He believes | A good guide knows everything and never makes a mistake |
| He learns | A good guide dares to say "I don't know", and looks together with you |
| He worries | What happens to us when the trip is over? |

It starts where the game starts now: an empty kiosk, a bell, and Wubbo who jumps up behind the counter. The player learns only on Mars how much that bell meant.

### How he changes

Each step comes from the robot they meet there.

| Stop | What happens to him | Because of | What the player can do | Where he stands |
|---|---|---|---|---|
| Kiosk, Earth | Sure of himself, a bit too much | | Ring the bell | In front |
| Mars | Tells his secret | Curiosity was alone on its birthday | Stamp **his** passport | Comes closer |
| Venus | His poster is wrong. He admits it | Venera was there, and his poster was not | | Beside you |
| Mercury | A mistake is not the end | Mariner followed a flake of paint, and still arrived | | Beside you |
| Jupiter | Is a little scared of the dark, and says so | The whole world said hi to Juno together | Hold his hand | Close to you |
| Saturn | Asks what he worries about | Cassini let go of Huygens | | Close to you |
| Uranus | Lets the player be the guide | Nobody made a poster of it | Show him around | Behind you |
| Neptune | Gets his answer: far away is not gone | Voyager was silent for two weeks, and came back | Put your hand next to his, in gold | Beside you |
| Earth again | Is a real guide now | Everybody | Ring the bell for a new trip | Beside you |

### What he says

The faces are the ones he already has in the game.

**Kiosk and Earth: he knows it all.** He holds his map upside down.

| Moment | Wubbo says | Face |
|---|---|---|
| With a new passport, after "Hi, I'm Wubbo, your travel guide!" | Your passport has one empty line. How old are you? | Thinking |
| Up to 12 | Just right for this trip! | Happy |
| 13 and older | Then I'll tell you how it really works! Too long? Tap me! | Wink |
| Then | Welcome to Wubbo's Tours, little astronaut! | Happy |
| | There are eight planets to see. And we get out, too! | Happy |
| | I know the way to every planet. Really! | Wink |
| | At every stop you get a stamp in your passport. | Happy |
| | Look around! Point at something, and I'll tell you more. | Happy |
| When the player points at something | Eight lines, see [the kiosk](../UI/kiosk/README.md#the-travel-agency-around-it) | |
| When the player rings again | Ring it again! I never get tired of that sound. | Happy |
| On a later visit | There you are again, little astronaut! Shall we go on? | Happy |
| When they leave for Mars | Ready? I am. I think. | Thinking |

**Mars: the secret.** After Curiosity's story about its birthday, on the way back to base camp.

| Moment | Wubbo says | Face |
|---|---|---|
| He comes closer | Can I tell you a secret? | Thinking |
| | I have never been here. I've never been anywhere. | Sad |
| He laughs at himself | I only know the posters in my kiosk. | Wink |
| | A guide can only leave with a traveller. | Neutral |
| | And then you rang my bell! | Happy |
| After the player's stamp he takes out his own passport. It is empty | This one is mine. Will you stamp it? | Neutral |
| After his stamp | My first stamp! Just like yours. | Happy |

**Venus: the wrong poster.** On arrival, before they meet Venera.

| Moment | Wubbo says | Face |
|---|---|---|
| He reads it out, before he looks | My poster says: a warm, wet jungle! | Happy |
| He looks | Oh. Hotter than an oven. My poster was wrong. | Surprised |
| | Long ago, people really believed it. | Neutral |
| When they leave | From now on I look first. Then I talk. | Wink |

**Mercury: the right mistake.** After Mariner's story. This is the end of the first chapter.

| Moment | Wubbo says | Face |
|---|---|---|
| | Mariner followed a flake of paint. It still got here! | Surprised |
| | So a mistake is not the end of a trip. | Happy |
| After Mariner has told where to go next | Take a break, or go on? Both are fine. | Neutral |

**On the way to Jupiter: a rock with a name.**

| Moment | Wubbo says | Face |
|---|---|---|
| Between Mars and Jupiter | Somewhere out here flies a rock called Ockels. | Thinking |
| | It has the same name as my astronaut! | Happy |

**Jupiter: the dark.** The deck sails to the night side.

| Moment | Wubbo says | Face |
|---|---|---|
| On arrival. He holds his hands a little apart | On my poster it was this big. | Surprised |
| When it gets dark | I'm a little scared. Are you? | Sad |
| He holds out his hand | Give me your hand? Then we look together. | Neutral |
| After the lightning | Wow! You don't get that from a poster. | Happy |

**Saturn: the question.** After the story of the jump. Huygens gives half of the answer.

| Moment | Wubbo says | Face |
|---|---|---|
| | They flew together for seven years. Then Cassini let go. | Thinking |
| | What happens to us when the trip is over? | Sad |
| Huygens | Cassini let go, but it listened to me all the way down! | |
| | Hm. I have to think about that. | Thinking |

**Uranus: you are the guide.** He steps back and stands behind the player.

| Moment | Wubbo says | Face |
|---|---|---|
| On arrival | I have no poster of this one. You be the guide! | Happy |
| The player points at something | What do you see? I'll look along. | Neutral |
| After Voyager's "nobody has come since" | Then we are number two and number three! | Happy |

**Neptune: the answer.** After the story of the shout.

| Moment | Wubbo says | Face |
|---|---|---|
| On arrival | Dark again. But I'm not scared any more. | Happy |
| | Two weeks of silence, and Voyager came back. | Thinking |
| | So far away is not the same as gone. | Happy |
| | If you need me, just ring the bell. | Wink |

**Earth again: the ending.** After Sputnik's "Privet!" he is quiet for a moment. That moment belongs to Sputnik. Then the passport opens on "Who is next?".

| Moment | Wubbo says | Face |
|---|---|---|
| He looks at Earth | Eight planets. And only this one has you on it. | Happy |
| He looks at "Who is next?" | Wubbo Ockels told children: you are astronauts too. | Neutral |
| | Astronauts of spaceship Earth. | Happy |
| He puts his full passport next to yours | Where to now? This time I really know the way. | Wink |

His last line answers his first one.

**Short ones,** when the player points at him. In the game since 25 December 2026, in space and after Mars, together with [other short facts](../UI/wubbo-tap/README.md):

| Name | Wubbo says | Face |
|---|---|---|
| His name | I'm named after an astronaut: Wubbo Ockels. | Happy |
| His name | He was the first Dutch citizen in space, in 1985. | Neutral |

"His name" can come from Mars on, when Curiosity has told who gave it its name. The player must have heard it before Jupiter, so without a tap he tells it when they leave Mercury.

### Rules for the bond

1. **He never makes the player feel guilty.** He does not ask them to stay, and he is not sad when they stop. "Both are fine."
2. **One worried line at a time.** After that something nice happens, or somebody answers.
3. **A wrong fact is put right in the same scene,** so that nobody remembers the wrong one.
4. **Everything together is optional.** If the player does not take his hand, he looks around by himself and the trip goes on. The same for his stamp: then he does it himself.
5. **The robot who was there knows best.** Wubbo asks and wonders, and does not repeat their facts.
6. **He is named after a real person, and does not play him.** He never says that he was in space in 1985, and never makes up words for Wubbo Ockels.

### Why this also teaches

- **"My poster was wrong"** shows how science works: you look, and then you change your mind.
- **"You be the guide"** lets the player explain something. Students of about 10 to 14 made more effort when they taught a character on a computer than when they learned for themselves. The oldest group also learned more, most of all the students who found learning hard.
- **"A mistake is not the end"** helps before the minigames, where things go wrong.

## 1. Earth: Sputnik 1

**The question.** Sputnik peeps out of its shell. Wubbo translates.

| Who | Says | Mood |
|---|---|---|
| Sputnik | Beep. | Peep |
| Wubbo | It says: hello, I was the first one up here. | |
| Sputnik | Beep beep! | Beep |
| Wubbo | That was in 1957. It is as big as a beach ball. | |
| | *Here comes [the launch](#the-launch), and the rest is told in space* | |
| Sputnik | Beep... beep... | Sad |
| Wubbo | After 22 days its batteries were empty. Silence. | |
| Sputnik | Beep? | Curious |
| Wubbo | It asks: "Did anybody come after me?" | |
| Wubbo | Let's ask on Mars. Somebody there writes beeps! | |

### The launch

In the game since 26 December 2026: [the launch of Sputnik](../Trips/Earth/launch.md). Wubbo says everything. These lines have a voice since 27 December 2026.

| Moment | Wubbo says |
|---|---|
| In the meadow | How does a beach ball get into space? Come along! |
| The clock turns back | Back to the night it left: 4 October 1957! |
| The rocket on the steppe | Sputnik sits in the top. Nearly all the rest is fuel! |
| The box | You may launch it! First turn the key. |
| The key is turned | All lamps are on. Now the big button! |
| Counting down | Five! Four! Three! Two! One! |
| The rocket leans | One engine was late, so it leaned. Phew! |
| The cross in the sky | Four parts are empty. They fall off! |
| It is a star now | Five minutes later it was in space. |
| Sputnik is free | All that fire, for one small ball. |
| Who wants to see it again | Once more? Back we go! |

**Short ones**

| Name | Says | Mood |
|---|---|---|
| The wrong dot | Wubbo: People ran outside to see it. Most of them saw its rocket! | Surprised |
| Everybody listens | Wubbo: All over the world, people heard it on their radios. | Beep |

## 2. Mars: Curiosity

**The name.** It looks up from its stone.

| Who | Says | Mood |
|---|---|---|
| Curiosity | Oh! A visitor! Do you want to see a rock? | Greeting |
| Curiosity | A girl from Kansas gave me my name. She was twelve. | Curious |
| Curiosity | Before I left, she wrote her own name on me. | Happy |
| Curiosity | After one year here, I hummed Happy Birthday. To myself. | Lonely |
| Curiosity | Nobody was here to sing along. So thanks for coming! | Happy |
| Curiosity | It's a good name. I stop for every stone. | Working |

| Moment | Curiosity says | Mood |
|---|---|---|
| About Sputnik | Beeps? My wheels write beeps in the sand. Dots and dashes! | Working |
| For Sputnik | Tell Sputnik: I came after you, and I'm still driving. | Happy |
| To the next | One of my tools is Russian. It looks for water underground. | Working |
| To the next | Venera speaks Russian. Ask if there is any water on Venus! | Curious |

**Short ones**

| Name | Says | Mood |
|---|---|---|
| The mud | My first drilled stone was old mud. Mud needs water! | Working |
| The selfie | Wait, one more photo. Stand next to me! | TakingSelfie |

## 3. Venus: Venera 13

**The cap.** It lifts its hat. In the [Venus trip](../Trips/Venus/README.md) this story comes after packing the suitcase.

| Who | Says | Mood |
|---|---|---|
| Venera | Privet! That is how we say hi in Russian. | Hello |
| Venera | They built me for 32 minutes. I lasted two hours! | Happy |
| Venera | I have a twin. Venera 14 landed four days after me. | Curious |
| Venera | We each wore a cap over our eye. | Curious |
| Venera | My twin dropped its cap, then reached down to test the ground. | Work |
| Venera | And what did that arm press on? Its own cap! | Surprised |
| Venera | So we know exactly how hard a cap is. | Grumpy |

| Moment | Venera says | Mood |
|---|---|---|
| About Sputnik | That beep! I know it. We come from the same country. | Listen |
| About Curiosity | Curiosity asks for water? Here? It is hotter than an oven! | Grumpy |
| For Sputnik | Tell Sputnik: we came after you, and we landed on Venus. | Happy |
| To the next | Mariner 10 flew over my clouds and never saw the ground. | Grumpy |
| To the next | Go to Mercury. Say hi from under the clouds. | Hello |

**Short ones**

| Name | Says | Mood |
|---|---|---|
| The sound of Venus | I had microphones. Do you know what I heard? Wind. | Listen |
| The stone | Curiosity drilled old mud. My stone was once melted! | Work |

## 4. Mercury: Mariner 10

**The wrong star.** It flies in, already on its way out.

**In the game this story is cut in two.** All of it in a row takes about a minute and a half, and that is long to stand and listen. So the first visit ends its story at the flake of paint, exactly where Wubbo reacts. How it sailed on sunlight comes when the player points at Mariner again. The sentences about the swing and about the dot are cut in two in the game, because four rows don't fit on the paper.

| Who | Says | Mood |
|---|---|---|
| Mariner | Hi there! Can't stop, I'm only passing by! | Hello |
| Mariner | Out here I find my way by looking at one star. | Curious |
| Mariner | One day my star started moving. So I followed it. | Both |
| Mariner | It wasn't a star. It was a flake of my own paint! | Surprised |
| Mariner | My gas for steering ran low. So I sailed on sunlight. | Sail |
| Mariner | The light pushed on my wings, softly, all the time. | Sail |
| Mariner | That way I saw Mercury three times. | Happy |

| Moment | Mariner says | Mood |
|---|---|---|
| About Venera | Venera is right. All I saw of Venus was clouds! | Happy |
| About Curiosity | Curiosity saw Mercury cross the Sun. From Mars it's a dot! | Curious |
| The trick | Venus pulled me along and swung me over here. Remember that trick! | Sail |
| For Sputnik | Tell Sputnik: I came after you, and I saw two planets! | Happy |
| To the next | Juno used my trick with Earth, to get to Jupiter. | Sail |
| To the next | It's a long way out. Say hi from me! | Hello |

**In the game [Light in the dark](../Trips/Mercury/README.md)**, since 26 December 2026. It comes right after the flake of paint. The first and the eleventh sentence were short stories before. [Hear the whole game](Voices/listen/mercury-game.mp3).

| Moment | Who | Says | Mood |
|---|---|---|---|
| Before the game | Mariner | Three visits, and every time the same side was lit! | Both |
| | Mariner | So I never saw what's in that dark hole. | Curious |
| Wubbo takes out his mirror | Wubbo | The Sun can't get in there. Shall we help it? | |
| | Wubbo | Take my mirror. I always use it for my hair! | |
| | Wubbo | You caught some sunlight! Shine it into the dark. | |
| The flake | Mariner | That's no star. That's my own flake of paint! | Surprised |
| The rock | Mariner | A rock rolled down here. Look at its track! | Curious |
| | Wubbo | There's no wind here, so that track just stays. | |
| The ice | Mariner | White? That's ice! Here, so close to the Sun! | Surprised |
| | Mariner | The Sun never gets in there. So it's always ice cold. | Curious |
| | Mariner | It's 430 degrees in the Sun. At night, minus 180! | Hot |
| Light on the ice | Wubbo | It turns to steam! Quick, shine somewhere else! | |
| | Wubbo | Phew! In the dark it freezes again. | |
| Light on Mariner | Mariner | Hey, that's hot! Good thing I brought a parasol! | Hot |
| Light where it is light | Wubbo | The Sun already shines there. Try the dark part! | |
| Nothing found for a while | Wubbo | Something twinkles down there. Shine on it! | |
| After the game | Mariner | Three photos! Now I know what was in the dark. | Happy |
| | Mariner | BepiColombo flies here now. I'll show it your photos! | Hello |
| | Wubbo | Can I have my mirror back? My hair is a mess! | |

**At the five places in the distance on Mercury**, since 29 December 2026, Wubbo has 33 lines: [what you do there](../Trips/Mercury/README.md). They have a voice in both languages since the same day. [Hear them](Voices/listen/wubbo-mercury-places.mp3).

## 5. Jupiter: Juno

**The slowest hello.** It turns all the time while it talks.

| Who | Says | Mood |
|---|---|---|
| Juno | Howdy! Don't mind me, I never stop turning. | Hello |
| Juno | On my way here I flew past Earth one more time. | Dance |
| Juno | People with radios wanted to say hi to me. | Curious |
| Juno | They all sent the same beeps, very slowly: H, I. | Look |
| Juno | And I picked it up! Nobody had done that before. | Surprised |
| Juno | Imagine that. The whole world, saying one little word. | Happy |

**In the game [Hold still!](../Trips/Jupiter/README.md)**, since 26 December 2026. It comes right after "one little word". [Hear the whole game](Voices/listen/jupiter-game.mp3).

| Moment | Who | Says | Mood |
|---|---|---|---|
| The question | Wubbo | Juno, will you take a photo of us? | |
| | Wubbo | I've never had a real holiday photo! | |
| | Juno | Sure! I turn around, and take it strip by strip. | Happy |
| | Juno | My light comes past you once. Hold still! | Happy |
| He jumped at the thunder | Wubbo | Is that me? I look like chewing gum! | |
| | Juno | You moved! Every strip is another moment. | Happy |
| His hand | Wubbo | That was the thunder. Will you hold my hand? | |
| Nobody took it | Wubbo | I'll try it with my eyes closed. | |
| | Juno | Here I come. Nobody move! | Happy |
| The player let go | Wubbo | Oops, I jumped again. Once more! | |
| The player moved | Juno | This time you moved! Once more? | |
| Hand in hand | Wubbo | Look! That's you, and that's me. At Jupiter! | |
| | Wubbo | My first real holiday photo! | |
| The last one | Juno | One more? Now wave to everybody at home! | Hello |
| | Wubbo | Ha! How many arms do we have? | |
| | Juno | I'll radio them home. That takes 45 minutes! | Hello |
| Pointing at Juno later | Juno | Another photo? Here comes my light! | Happy |

| Moment | Juno says | Mood |
|---|---|---|
| About Mariner | Mariner's trick? Yes! Earth gave me a swing, in 2013. | Dance |
| About Curiosity | Curiosity and I left from the same launch pad, in 2011. | Happy |
| For Sputnik | Tell Sputnik: I came after you, and people still beep. | Happy |
| To the next | The winds here go about 3,000 kilometres deep. | Dance |
| To the next | Ask Cassini how deep they go on Saturn. | Look |

**Short ones**

| Name | Says | Mood |
|---|---|---|
| The broken eye | The radiation here ruined my photos. So they turned up my heater! | Brave |
| The broken eye | It took a while, but I could see again. Just in time! | Look |
| The name | Jupiter hid behind clouds. Juno, the goddess, looked right through them. | Look |

**At the six places around Jupiter**, since 29 December 2026, Wubbo has 27 lines: [what he says there](../Trips/Jupiter/places.md#what-wubbo-says). They have a voice in both languages since the same day, and so has the lesson about Jupiter. [Hear the places](Voices/listen/wubbo-jupiter-places.mp3), or [the lesson](Voices/listen/lesson-jupiter.mp3).

## 6. Saturn: Cassini and Huygens

**The jump.** They tell it together, and Huygens can't wait.

| Who | Says | Mood |
|---|---|---|
| Cassini | Ciao! Come closer. But mind the ice. | Hello |
| Huygens | Hoi! Tell them about my jump! Tell them! | Together |
| Cassini | I carried this little one for seven years. | Together |
| Cassini | On Christmas Day 2004, I let go. | Sad |
| Huygens | I slept for almost three weeks, all the way to Titan. | Curious |
| Huygens | Then my parachute opened. And I landed between round pebbles! | Surprised |
| Cassini | I listened until I could not hear you any more. | Sad |
| Huygens | The real me is still there. Here I ride along! | Happy |

**In the game [Ring rain](../Trips/Saturn/README.md)**, since 26 December 2026. It comes right after the jump.

| Moment | Who | Says | Mood |
|---|---|---|---|
| It starts | Huygens | Uh-oh. It's starting to rain! | Surprised |
| | Wubbo | Rain? In space? | |
| | Cassini | Ice, from the rings! Quick, I'll be your umbrella! | Shield |
| The handle | Wubbo | I have a handle for that! Take it! | |
| Nobody took it | Cassini | Never mind, I can do it by myself. Watch! | Shield |
| Cassini is the roof | Cassini | Perfetto! Point me at the ice, and we stay dry! | Umbrella |
| | Huygens | Hear that? The ice sings on the dish! | Umbrella |
| It rains on Wubbo | Wubbo | Brrr! Point the umbrella at the ice, over there! | |
| The large pieces | Cassini | Watch out, big ones! Point me at them! | Umbrella |
| The first one is in the dish | Huygens | Got it! What a keeper! | Umbrella |
| One falls on Wubbo | Wubbo | Brrr! Snow on my head! | |
| Another one | Wubbo | I'm turning into a snowman! | |
| As big as a house | Huygens | Oh no. That one is as big as a house! | Umbrella |
| | Cassini | Too big for my umbrella. But it will miss us! | Umbrella |
| It is over | Wubbo | Not one flake on me! | |
| It is over, and he is white | Wubbo | Brrr. But what an umbrella! | |
| Cassini bows, and its dish was full of snow | Cassini | Oops! Scusi, Wubbo! | Surprised |
| After the game | Huygens | A swimming pool full falls out every half hour! | Happy |
| | Cassini | In 100 million years the rings may be gone. | Together |
| | Wubbo | Then we're just in time to see them. | |
| Pointing at Cassini later | Cassini | More ice is coming! Will you hold me again? | Happy |

| Moment | Who | Says | Mood |
|---|---|---|---|
| About Juno | Cassini | Only 3,000? Here the winds go about 9,000 kilometres deep. | Happy |
| About Curiosity | Huygens | A stream on Mars? My pebbles looked like a stream too! | Surprised |
| About Mariner | Cassini | Mariner's trick? I used it four times. Twice at Venus! | Happy |
| For Sputnik | Both | Tell Sputnik: we came after you, and we came together. | Together |
| To the next | Cassini | Voyager 2 flew past here. Then its neck got stuck. | Shield |
| To the next | Huygens | Talk loudly! Voyager is a bit deaf. | Happy |

**Short ones**

| Name | Says | Mood |
|---|---|---|
| The last dive | Cassini: My fuel was almost gone. So I dived into Saturn. | Shield |
| The last dive | Cassini: Its moons may have life. I didn't want to bother it. | Curious |
| Two microphones | Huygens: I had a microphone too, just like Venera! | Happy |

**At the five places around Saturn**, since 29 December 2026, Wubbo has 31 lines: [what he says there](../Trips/Saturn/places.md#what-wubbo-says). They have a voice in both languages since 30 December, and so has the lesson about Saturn. The eight lines about surfing on the rings and one slide are from 31 December. [Hear the places](Voices/listen/wubbo-saturn-places.mp3), or [the lesson](Voices/listen/lesson-saturn.mp3).

## 7. Uranus: Voyager 2

**The photo in the dark.** It has not heard the player come in.

| Who | Says | Mood |
|---|---|---|
| Voyager | Pardon? Speak up. One of my ears is broken. | Pardon |
| Voyager | It's dark out here. A photo takes a long time. | Curious |
| Voyager | But I was flying fast, so every photo would be blurred. | Surprised |
| Voyager | So I turned along with it. All of me, very slowly. | Story |
| Voyager | That's how you take a picture here. With your whole body. | Happy |
| Voyager | Nobody was here before me. And nobody has come since. | Home |

**In the game [Turn along](../Trips/Uranus/README.md)**, since 26 December 2026. It is in the middle of the story above: the game begins after "every photo would be blurred", and its last part is behind the planet. The lines with a star are new. [Hear the whole game](Voices/listen/uranus-game.mp3).

| Moment | Who | Says | Mood |
|---|---|---|---|
| The first photo has a stripe | Wubbo | Is that a moon? It looks like a noodle. * | |
| | Voyager | So I turned along with it. All of me, very slowly. | Story |
| The moon waits | Voyager | Point at the moon. I'll turn wherever you point. * | Hello |
| While you follow | Wubbo | I'm holding my breath. I don't even have any! * | |
| You pointed somewhere else | Voyager | A bit blurred. It comes round once more. * | Pardon |
| The photo is good | Voyager | That's Miranda. As if somebody glued it together. * | Happy |
| | Voyager | That's how you take a picture here. With your whole body. | Happy |
| To the dark side | Voyager | One more. The most beautiful one is behind Uranus. * | Hello |
| It is dark | Wubbo | Where did the Sun go? * | |
| | Voyager | It's behind Uranus now. Only here the dust lights up. * | Story |
| | Voyager | Follow that little moon, Cordelia. All the way round. * | Happy |
| All rings are lit | Voyager | This one took me 96 seconds. * | Story |
| | Voyager | Nobody was here before me. And nobody has come since. | Home |
| | Wubbo | Then we are number two and number three! | |
| He unrolls a poster | Wubbo | And now I have a poster of Uranus. You made it! * | |
| Pointing at Voyager later | Voyager | Once more? Point at the moon! * | Happy |

| Moment | Voyager says | Mood |
|---|---|---|
| About Cassini | Yes, my neck got stuck. It turns again. Slowly, please. | Pardon |
| About Mariner | Mariner's trick? That's how I got here, planet after planet. | Story |
| For Sputnik | Sputnik? I'll tell you at Neptune. It's a long story. | Home |
| To the next | It took me three and a half years. You'll be quicker. | Happy |

**Short ones**

| Name | Says | Mood |
|---|---|---|
| Lying down | Uranus lies on its side. Perhaps something big knocked it over. | Story |
| A short visit | Cassini stayed at Saturn for 13 years. I only flew past. | Happy |

**At the five places around Uranus**, since 29 December 2026, Wubbo has 36 lines: [what he says there](../Trips/Uranus/places.md#what-wubbo-says). They have a voice in both languages since 30 December 2026, and so has the lesson about Uranus. [Hear the places](Voices/listen/wubbo-uranus-places.mp3), or [the lesson](Voices/listen/lesson-uranus.mp3).

## 8. Neptune: Voyager 2

**The shout.** Behind it is only the dark.

| Who | Says | Mood |
|---|---|---|
| Voyager | There you are! I told you it was far. | Hello |
| Voyager | In 2023 I got a wrong instruction from home. | Curious |
| Voyager | I looked away from Earth. Only a tiny bit. | Surprised |
| Voyager | Then it was quiet. For two weeks we missed each other. | Home |
| Voyager | So a big dish in Australia shouted, as loud as it could. | Pardon |
| Voyager | That shout took more than 18 hours to reach me. | Story |
| Voyager | And I turned back. G'day, Earth! I'm still here. | Happy |

**In the game [Can you hear me?](../Trips/Neptune/README.md)**, since 26 December 2026. Voyager plays the shout with the player, so the game begins after "more than 18 hours", and "I turned back" is its end. After the greeting for Sputnik it asks for the player's hand. The lines with a star are new. They have a voice since 27 December 2026.

| Moment | Who | Says | Mood |
|---|---|---|---|
| It wants to do it again | Voyager | You be the dish! I'll look away, and you call me. * | Hello |
| | Voyager | I hear only one note. When I light up, you have it. * | Curious |
| It is far away | Wubbo | Voyager! Hello! * | |
| Nothing happens | Wubbo | Too soft. The dish had radio, but we have the wind! * | |
| The horn is on the rail | Wubbo | Point at the handle and slide it up and down. * | |
| The first light | Wubbo | It lights up! Hold still! * | |
| It hears the first note | Voyager | Pardon? Was that the wind? * | Pardon |
| It comes closer | Wubbo | Voyager got a bit colder. That changes the note! * | |
| It hears the second one | Voyager | Is somebody there? Speak up! * | Pardon |
| | Wubbo | One more note, and then all three at once! * | |
| Your note is too low | Wubbo | That was for whales. Higher! * | |
| Your note is too high | Wubbo | That was for mosquitoes. Lower! * | |
| After the big shout | Voyager | And I turned back. G'day, Earth! I'm still here. | Happy |
| | Voyager | Twice a week they look for my note. Just like you! * | Story |
| After the greeting | Voyager | You take my greeting home. May I take your hand along? * | Curious |
| The back of the record | Voyager | Put it on the back. There is still room. * | Curious |
| Your hand is in the gold | Wubbo | Me too? Really? * | |
| His hand too | Voyager | Now you both come along. For a billion years! * | Happy |
| Pointing at Voyager later | Voyager | Once more? I'm looking away! * | Hello |

**In the thunderstorm and at the five scary places around Neptune**, since 30 December 2026, Wubbo has 56 lines: [what he says there](../Trips/Neptune/places.md#what-wubbo-says). It is the end of his own story about being afraid: "I was scared, and I went anyway. That's courage!" They have a voice in both languages since the same day, and so has the lesson about Neptune. [Hear the places](Voices/listen/wubbo-neptune-places.mp3), or [the lesson](Voices/listen/lesson-neptune.mp3).

| Moment | Voyager says | Mood |
|---|---|---|
| For Sputnik | Tell Sputnik: I came after you, and I'm still going. | Home |
| The greeting | I carry greetings in 55 languages. This one is for Sputnik. | Story |
| The greeting | Zdravstvuyte! Take it home for me, will you? | Hello |
| Home | Go home now. Somebody has been waiting since 1957. | Home |

**Short ones**

| Name | Says | Mood |
|---|---|---|
| The youngest voice | On my record a boy of six says hello, from all children. | Story |
| One number | Only one dish on Earth can still call me. | Home |

## 9. The ending: back at Earth

The kiosk hands out a last ticket: home. Sputnik is waiting, with its lid almost shut.

Since 26 December 2026 everybody gets a place in the night sky while they answer: [The way home](../Trips/Home/README.md).

| Who | Says | Mood |
|---|---|---|
| Wubbo | We asked everybody. Listen. | |
| Curiosity | I came after you, and I'm still driving. | Peep |
| Venera | We came after you, and we landed on Venus. | Curious |
| Mariner | I came after you, and I saw two planets! | Happy |
| Juno | I came after you, and people still beep. | Beep |
| Cassini and Huygens | We came after you, and we came together. | Happy |
| Voyager | I came after you, and I'm still going. | Surprised |
| Sputnik | ... | Peep |
| Sputnik | Privet! | Hello |
| Wubbo | There is still one place up there. Point at it! * | Curious |
| Wubbo | That's you! Wave, and they all wave back. * | Hello |
| Wubbo | Eight planets. And only this one has you on it. | Happy |
| Wubbo | Wubbo Ockels told children: you are astronauts too. | Curious |
| Wubbo | Astronauts of spaceship Earth. | Happy |
| Wubbo | Where to now? This time I really know the way. | Happy |

In this table the mood is Sputnik's: it opens a little more with every voice. The two lines with a star are the newest ones. [Hear the way home](Voices/listen/way-home.mp3).

The player knows the word "Privet!": Venera taught it on the third trip. Wubbo does not translate it. Then everybody beeps back, and the passport opens on its first page, where the last line says "Who is next?". After that the player gets the last place in the sky, and stars fall when they wave.

## Who talks about whom

| | Has met | Sends the player to |
|---|---|---|
| Sputnik 1 | | Curiosity: beeps in the sand |
| Curiosity | Sputnik: the beeps | Venera: a Russian tool that looks for water |
| Venera 13 | Sputnik: the same country. Curiosity: water, and two stones | Mariner: flew over its clouds |
| Mariner 10 | Venera: only saw the clouds. Curiosity: the dot in front of the Sun | Juno: the trick with the swing |
| Juno | Mariner: the trick. Curiosity: the same launch pad | Cassini: who has the deepest winds |
| Cassini and Huygens | Juno: the winds. Curiosity: the pebbles. Mariner: the trick. Venera: the microphone | Voyager: the stuck neck |
| Voyager 2 | Cassini: the stuck neck. Mariner: the trick | Sputnik: a greeting in Russian |

Everybody also has an answer for Sputnik.

## Real, and not real

**Made up:** that they talk, meet, feel something, or know each other. Wubbo, his kiosk, his posters and his secret. The question of Sputnik. Its one word at the end.

**Changed or simplified:**

- **Sputnik and Cassini burned up, and Venera, Mariner and Huygens are silent.** The player meets them as they were on their best day. Huygens says so itself, because in reality it never came back from Titan.
- **"I followed it":** the star tracker of Mariner 10 locked onto a flake of paint, and then found its star again by itself. It happened more than once.
- **Juno did not understand the "HI" at that moment.** People found it later in its measurements. It picked up part of the signal six times, and three times the whole word.
- **How deep the winds go** is calculated from gravity, so the lines say "about".
- **The pebbles on Titan** look as if they come from a stream. That is why Huygens says "looked like".
- **The knock against Uranus** is an idea of scientists. That is why Voyager says "perhaps".

- **The jungle on Venus** is what a famous scientist thought in 1918, and many stories after him. Nobody could see through the clouds.
- **"Number two and three" at Uranus:** in reality nobody has been there since Voyager 2.
- **Nobody can add a hand to the golden record.** It has been on its way since 1977. There is a picture of a hand on the real one: an X-ray.
- **The rock called Ockels** is really between Mars and Jupiter, but far too small and too far away to see.

**Better not to say:**

- That Wubbo Ockels was the first Dutch astronaut. Lodewijk van den Berg, born in the Netherlands, flew half a year earlier as an American. So Wubbo says "the first Dutch citizen".
- That Sputnik could not receive anything. A list of its parts has a "receiver", without saying what it was for.
- That Venera's stone came out of a volcano. The sources only say what kind of rock it was: a kind that was once melted.
- That Venera made the first sound recording on another planet. Sources do not agree.
- The full name of the girl who named Curiosity, without asking her first. It is public, but she is a private person.

## In the game now

| Part | How |
|---|---|
| The question of Sputnik | Wubbo passes it on at every planet, and who lives there answers. The answer is written on the first page of the passport |
| From Mars to Venus | Curiosity tells about its Russian tool that looks for water, and sends the player to Venera |
| Arriving on Venus | Wubbo reads his poster about a jungle, and admits that it is wrong. If the player was on Mars, he asks Venera about water |
| From Venus to Mercury | Venera tells about Mariner 10 and sends the player on. The second round is about Mercury too |
| Wubbo leads the way | In space he names the next planet of the route. The planets after that one are still closed, see [the order](#the-order). On a planet he asks along by holding out his hand |
| On Mercury | Mariner tells about the wrong star, and Wubbo learns that a mistake is not the end of a trip. After that: the answer for Sputnik, the trick with the swing, and on to Juno. About one minute |
| Pointing at Mariner again | One short story every time: sailing on sunlight, the clouds of Venus (only after Venus), Mercury in front of the Sun (only after Mars), the same side, the parasol |

| On the way to Jupiter | Wubbo tells who he is named after, and that a rock called Ockels flies around here |
| On Jupiter | "On my poster it was this big." On the night side he is a little scared and asks for the player's hand. You stand there hand in hand, and then Juno tells about the slowest hello. After that it takes a photo of the two of you, and he gets his first real holiday photo |
| On Saturn | Cassini and Huygens tell about the jump together. Wubbo asks what happens to you two after the trip, and Huygens answers |
| On Uranus | Wubbo has no poster, so the player is the guide. Voyager tells about the photo in the dark, and you make two of them together. At the end he has a poster, with your photo on it |
| On Neptune | "Dark again. But I'm not scared any more." Voyager tells about the shout, and you play it together with a ship's horn. It gives a greeting for Sputnik, and takes the line around your hand along on its golden record |
| The way home | Wubbo names Earth. In the meadow the old radio starts by itself and Sputnik comes down. It becomes night, and everybody answers from their own place among the stars. Then Sputnik says "Privet!", and the player gets a place too. After that, [one page](../Trips/Home/README.md#the-page-after-it) explains the next trip |
| Pointing at them again | One short story every time, as on Mercury |

**Different from the story above:**

- There is no ticket for the way home, and Sputnik's lid is open: it comes down as in the first game.
- The last page of the passport ("Who came first?") is gone. "Who is next?" is now the end of the first page.
- On Uranus the player can't point at three things yet. Wubbo only says that he will look along.
- Wubbo doesn't come closer or stand behind the player. He stays at a place where he covers nothing.
- He doesn't put his own passport beside the player's at the end.

### How to put in the next story

A story without a game needs no new code. A game in the middle of a story does: see [Mercury](../Trips/Mercury/README.md#in-the-game).

| Part | Where |
|---|---|
| Every sentence with its voice | A `MinigameInfo` in `Assets/Settings/Minigames`, like `PaintFlake`, and the sentences in `Assets/Settings/Dialogs/PaintFlake`. `IsAnswer` marks the sentence that answers the question of Sputnik |
| Who says what, in which mood, and only after which planets | `StorytellerView`, on `Story` in the prefab of the place, in the spot where they hang out (`Crater` in `Assets/Resources/Places/Mercury.prefab`) |
| Where the voice comes from, and the name above the words | `Mouth` in the prefab of the character. Everybody has one |
| What is written in the passport | The list `Friends` in `Assets/Settings/Passport.asset` |

The words are low in view, on two lines. Keep a sentence under 55 letters. They are not printed on the sheet of `PrintedWords` any more, so there can be as many as you like. Only the words on things are on that sheet.

## What the game needed for this

This list is from before the stories were built. Everything on it works now, except pointing at three things on Uranus.

| Part | Now | Needed |
|---|---|---|
| Voice | Every `DialogItem` has a field `Sound`, but no code plays it | Play it from the mouth of the one who speaks |
| Who speaks | Only Wubbo has lines. The characters have moods and no words | Lines for the characters, together with their moods |
| Text | All signs are printed on one sheet at the start, and it is almost full | These lines do not fit. Print them after landing, or show them in another way |
| Memory | Pointing again repeats the same fact | Remember who the player met and what they heard |
| Moods | All moods in the tables exist | Nothing. Wubbo's six faces exist too |
| Wubbo's story | He says one sentence per planet, always the same one | His lines in order, and remember which ones he said. The sentences on arrival at Venus, Jupiter and Uranus must change |
| Wubbo's passport | Only the player has one | A second one, with a stamp that the player presses |
| His hand | He can point and hold something | Notice that the player holds his hand |
| Uranus | He tells, the player listens | The player points at three things, and Wubbo looks along |

**Start small:** Earth and Mars, with the voices that are there. That tests the beep with a translation, one voice, one handover and Wubbo's secret. Venus is next, with the first real accent and "Privet!".

## Open choices

- **The family of Wubbo Ockels.** He has a wife, children and grandchildren. Ask them if the name and the words about spaceship Earth are all right, before the game goes public.
- **The language of the game.** The accents are described for English. In a Dutch version Huygens would have no accent at all.
- **The one real word of Sputnik,** "Privet!" at the very end, has no voice. In the game it beeps, and the word is low in view.
- **How long the voices stay.** The [notice period](#picking-the-final-voices) of the eight chosen voices is not checked yet. Only somebody with the ElevenLabs account can see it. All lines are recorded now, so this only matters for new lines.

## Sources

Checked on 24 December 2026. The [README](README.md#facts-of-the-six) has the sources for the facts that were in the game already.

| Fact | Source |
|---|---|
| Sputnik 1 sent signals for 22 days, until its batteries were empty. Most people saw its rocket | [Wikipedia](https://en.wikipedia.org/wiki/Sputnik_1), [its parts](https://www.russianspaceweb.com/sputnik_design.html) |
| Venera 13 and 14 were the same. The arm of Venera 14 came down on its own lens cap | [Wikipedia](https://en.wikipedia.org/wiki/Venera_14), [UCL](https://www.ucl.ac.uk/mathematical-physical-sciences/about/snapshots-space-history/venus-1982-russia-love) |
| Microphones, the sample and the builder of Venera 13 | [Wikipedia](https://en.wikipedia.org/wiki/Venera_13) |
| Mariner 10 passed Venus on 5 February 1974. Built by Boeing | [NASA](https://www.nasa.gov/wp-content/uploads/static/history/SP-4012/vol3/table3.114.htm) |
| It followed flakes of its own paint | [Wikipedia](https://en.wikipedia.org/wiki/Mariner_10), [Astronomy](https://www.astronomy.com/space-exploration/mariner-10-a-mission-of-firsts-used-gravity-to-bend-its-way-from-venus-to-mercury/) |
| It saw the same side of Mercury in the light every time | [NASA](https://www.nasa.gov/solar-system/45-years-ago-mariner-10-first-to-explore-mercury/) |
| Curiosity saw Mercury in front of the Sun on 3 June 2014 | [JPL](https://www.jpl.nasa.gov/news/mercury-passes-in-front-of-the-sun-as-seen-from-mars) |
| A girl of 12 named Curiosity, and signed it | [JPL](https://www.jpl.nasa.gov/news/nasa-selects-students-entry-as-new-mars-rover-name/), [the photo](https://www.jpl.nasa.gov/news/curiosity-meet-clara/) |
| Its tool that looks for water in the ground (DAN) comes from Russia | [Wikipedia](https://en.wikipedia.org/wiki/Curiosity_(rover)) |
| Its first drilled stone was mudstone, near old streams | [JPL](https://www.jpl.nasa.gov/news/nasa-rover-finds-conditions-once-suited-for-ancient-life-on-mars/) |
| Juno (5 August 2011) and Curiosity (26 November 2011) left from launch complex 41 | [ULA](https://www.ulalaunch.com/about/news-detail/2011/08/05/united-launch-alliance-successfully-launches-juno-spacecraft-on-five-year-journey-to-study-jupiter), [NASA](https://science.nasa.gov/resource/lift-off-from-launch-complex-41) |
| Juno flew past Earth for a swing on 9 October 2013. Radio amateurs said "HI" to it | [ARRL](https://www.arrl.org/news/nasa-s-juno-spacecraft-hears-hams-say-hi), [Planetary Society](https://www.planetary.org/space-images/hi-to-juno), [Iowa](https://now.uiowa.edu/node/30846) |
| Its camera was repaired with heat, days before it passed the moon Io | [JPL](https://www.jpl.nasa.gov/news/nasa-shares-how-to-save-camera-370-million-miles-away-near-jupiter/) |
| The winds: about 3,000 km deep on Jupiter, 9,000 km on Saturn | [Kaspi and others, 2020](https://link.springer.com/content/pdf/10.1007/s11214-020-00705-7.pdf) |
| Cassini passed Venus twice, Earth and Jupiter. It dived into Saturn to protect Titan and Enceladus | [JPL press kit](https://www.jpl.nasa.gov/news/press_kits/cassiniEndofMission.pdf), [NASA](https://science.nasa.gov/mission/cassini/the-journey/timeline/) |
| The Italian dish, the names, and who made Huygens | [Cassini–Huygens](https://en.wikipedia.org/wiki/Cassini%E2%80%93Huygens), [Huygens](https://en.wikipedia.org/wiki/Huygens_(spacecraft)) |
| The pebbles on Titan, and the microphones of Huygens | [ESA, pebbles](https://www.esa.int/Science_Exploration/Space_Science/Cassini-Huygens/Titan_s_pebbles_seen_by_Huygens_radio), [ESA, sound](https://www.esa.int/Science_Exploration/Space_Science/Cassini-Huygens/Sounds_of_an_alien_world) |
| The neck of Voyager 2 got stuck just after Saturn. At Uranus the whole spacecraft turned along | [Physics Today](https://aip.brightspotcdn.com/PTO.v43.i7.40_1.online.pdf), [NASA](https://www.nasa.gov/history/35-years-ago-voyager-2-explores-uranus) |
| The two weeks of silence and the shout in 2023 | [NASA](https://science.nasa.gov/blogs/the-sun-spot/2023/07/28/mission-update-voyager-2-communications-pause), [NPR](https://www.npr.org/2023/08/02/1191341035/nasa-voyager-2-spacecraft-contact) |
| Only the dish in Canberra can reach Voyager 2 | [CSIRO](https://www.csiro.au/en/news/all/articles/2023/august/voyager-2-lost) |
| The greetings on the record, also the Russian one and the boy of six | [NASA](https://science.nasa.gov/mission/voyager/golden-record-contents/greetings/), [Wikipedia](https://en.wikipedia.org/wiki/Contents_of_the_Voyager_Golden_Record) |
| Wubbo Ockels: first Dutch citizen in space, 30 October to 6 November 1985 | [ESA](https://www.esa.int/About_Us/ESA_history/Wubbo_Ockels_STS-61A_Payload_Specialist), [Wikipedia](https://en.wikipedia.org/wiki/Wubbo_Ockels) |
| He told children in his lectures that they are astronauts of spaceship Earth. His family | [collectSPACE](https://www.collectspace.com/news/news-051814a-obituary-wubbo-ockels-astronaut.html) |
| Asteroid 9496 Ockels, between Mars and Jupiter | [JPL](https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html#/?sstr=9496), [Wikipedia](https://en.wikipedia.org/wiki/Wubbo_Ockels) |
| People believed that Venus was a jungle or a swamp | [Wikipedia](https://en.wikipedia.org/wiki/Venus_in_fiction) |
| Students make more effort to learn when they teach a character | [Chase and others, 2009](https://doi.org/10.1007/s10956-009-9180-4) (only the summary was read) |
