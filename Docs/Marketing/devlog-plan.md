# Devlog plan

Written on 28 December 2026. A proposal: nothing is filmed or published yet.

**The plan in short:** one long video every two weeks and two shorts a week, for twelve weeks. That makes 6 long videos and 24 shorts. All of them come from things that really happened in this project. You talk without a script, and the old versions of the game are the footage.

## The story of the channel

> I'm making a trip through the solar system that starts in your living room. Your guide is a small Dutch robot who has never travelled himself.

There are two threads, and every video uses at least one:

1. **The game grows up.** From a phone app in 2022 to a whole trip on Quest 3.
2. **Wubbo grows up.** In the game he goes from somebody who only knows his posters to a real guide. In the devlog he goes from a bought robot to a character with a name, a voice and a secret.

| Who watches | What they want | What they get |
| --- | --- | --- |
| People with a Quest | To see something they want to play | Shorts out of the game, first tries in the headset |
| People who love space | One true thing they didn't know | Shorts about the real spacecraft |
| Parents and teachers | To know what a child learns | Playtests, and how a fact becomes a game |
| Other makers | Honest decisions and mistakes | The long videos |

The makers will probably comment the most, but the first three groups buy the game. So the shorts are mainly for players.

## What makes it feel real

**1. Don't play the new parts before the camera runs.** This one is urgent. According to the project notes, almost everything since 24 December was only tested on the Mac: the games, the launch of Sputnik, the birth of the planets, the ending. You see each of them in the headset for the first time only once. Film that.

**2. Answer questions, don't read a script.** Every episode below has three questions. Answer them out loud in one go, as if a friend asks. Cut out the pauses, keep the doubts.

**3. Show the version that you threw away.** Every long video has at least one idea that didn't work. There are plenty, see the next part.

**4. Use your own words from that day.** The messages you typed while building have a date and are often funnier than a new text. Show them on screen, unchanged.

**5. Say what the picture is.** Put a small label on it: "Filmed in the headset", "Unity editor" or "Version of 23 December". The living room in the existing films is a drawing, so never show those films as headset footage.

**6. Use your own voice.** Wubbo may interrupt you with his own voice, but he never replaces you. A mistake in your English can stay.

**7. Be open about AI, from the first video.** The code was written with Claude, and the voices, music and sounds come from ElevenLabs. Most of the game was built in a few days in December, and viewers will wonder how. Say it in one calm sentence in episode 1 and give it a whole episode later. Hiding it is the quickest way to lose the word "authentic".

**8. Don't act.** No surprised face that was filmed twice, no made-up problem, no "I almost gave up" unless you did.

## The stages, and how to get them on film

| Stage | What you see | How to get it back |
| --- | --- | --- |
| 2022: phone app | The solar system through a phone, a bought robot | Search your old phone and cloud for clips first. Otherwise build commit `1215f0db` again. It needs Unity 2021.3.6 and the old AR toolkit, so it may not work |
| January 2024: tidying up | Only code | One sentence, no footage needed |
| 23 December 2026: first time on Quest | The same app in the headset, then new menus | `Builds/SolAR.apk` |
| 24 December, 00:25: the kiosk | A travel agency in your room | `Builds/SolAR-kiosk.apk` |
| 24 December, 01:04: the passport | The pause menu becomes a passport | `Builds/SolAR-passport.apk` |
| 25 December: first demo | Kiosk, Earth, Mars and home | `Builds/SolAR-demo.apk` |
| 25 December, evening | All eight planets, still with signs and speech bubbles | `~/Movies/SolAR-all-planets-2026-12-25.mp4` |
| 25 December, night | The new story: his hand is the question | `~/Movies/SolAR-one-question-2026-12-25.mp4` |
| 28 December | Birth of the planets, travel agency, Dutch | `~/Movies/SolAR-planets-are-born-2026-12-28.mp4`, `Docs/UI/kiosk/images/travel-agency.mp4` |

The four apps are a time machine: put them on the Quest one by one and play each for five minutes. They probably replace each other and the current version, so do them in one session and put the newest back at the end.

The existing films are 1280 x 720 and wide. They are fine as a small picture beside you, but too small to fill a vertical short. Those need a new recording.

**From now on:** before a big change, record ten seconds of how it is now. Without a "before" there is no video.

### Ideas that you rejected

These are your own messages. Each of them can be a short.

| Date | What you wrote | What it became |
| --- | --- | --- |
| 23 Dec | "the style is a little bit too cartoony especially the face" | A face of LED pixels |
| 23 Dec | "the arms pop out from his body from nowhere" | Rubber hoses for shoulders |
| 24 Dec | "now it feels like we're still in space" | A deck between the clouds |
| 24 Dec | "i'm not a fan of the mascot [...] holding out this sign for options" | A screen that rolls out of his backpack |
| 25 Dec | "can we use something other than a signpost that Wubbo holds up? also i don't like his speech bubble" | He holds out his hand. That was the third idea |
| 25 Dec | "it should feel like they were hanging out somewhere and i meet them there" | You see a spacecraft in the distance and travel to it |
| 25 Dec | "we're being pulled all over the place now losing the narrative" | One question from Sputnik for the whole trip |
| 26 Dec | "The rings don't fit the art style and are a little bit too noticable now" | Circles that look drawn by hand |
| 28 Dec | "standing so close is a pretty scary experience that may be portraited that way too" | A launch that is frightening on purpose |

## The long videos

About 6 to 10 minutes. The same order every time: start in the middle of something, say what you wanted, show what went wrong, decide, and end with what is still open.

### 1. I put my old phone app in a headset
- **Opens with:** the headset goes on, and the planets are born in your own living room. This is a real first look.
- **Story:** 2022 on a phone, years of almost nothing, then the four old apps after each other.
- **Questions:** Why did you start this in 2022? Why did it stop? What did you say out loud the first time you stood in it?
- **Rejected idea:** the old menus.
- **Shorts:** 1, 2, 3

### 2. My robot had no face, no name and no secret
- **Opens with:** the old robot next to Wubbo, at real size in your room.
- **Story:** LED eyes, shoulders, a Dutch name, a light Dutch accent, how robotic is robotic enough, and "john is best, but maybe a bit more upbeat".
- **Questions:** Who is Wubbo to you? Why did he have to be Dutch? Why does a travel guide need a secret?
- **Rejected idea:** the sign, the screen and the speech bubble.
- **Shorts:** 4, 5, 6, 7

### 3. I lost the story of my own game
- **Opens with:** your message of 25 December, "we're being pulled all over the place".
- **Story:** eight planets and no reason to visit them, until Sputnik asks: "Did anybody come after me?"
- **Questions:** When did you notice that it didn't work? What did you have to take out? What do you hope somebody feels at the end?
- **Rejected idea:** all planets open from the start.
- **Shorts:** 8, 9, 10
- Don't show the ending. Say that there is one.

### 4. How do you make a game out of a fact?
- **Opens with:** you, standing dead still in your living room, because Juno takes a photo.
- **Story:** Juno's camera takes strips while it turns, so who moves gets stretched. Then Cassini's dish as an umbrella, and Voyager 2 that hears only one note.
- **Questions:** Which fact surprised you the most? Which game was the hardest to explain? What should a child of 12 still know the next day?
- **Rejected idea:** the older game for Jupiter, in which you pressed at the right moment.
- **Shorts:** 11, 12, 13, 14

### 5. I built this with AI. Here is what that really looks like
- **Opens with:** a message you typed, and what came out of it, both unchanged.
- **Story:** what you decide, what the AI makes, what came out wrong, and what it costs. Show a real session with the waiting and the mistakes.
- **Questions:** What do you do all day, if you don't write the code? What did it get wrong? What do you say to an artist or a voice actor who doesn't like this?
- **Rejected idea:** sounds that were calculated by the computer ("no no, use elevenlabs").
- **Shorts:** 15, 16
- Expect strong reactions. Read them for a day before you answer.

### 6. Somebody else plays it for the first time
- **Opens with:** a player who does something that you never thought of.
- **Story:** say nothing while they play. Then show what you wrote down, and the first thing you repaired.
- **Questions:** What hurt to watch? What worked better than you thought? What do you change tomorrow?
- **Rejected idea:** whatever the player didn't understand.
- **Shorts:** 17, 18
- With a child: ask the parents for written permission, and film the hands and the headset picture, not the face.

### Later

- **The launch of Sputnik, three times:** from a cool idea to something scary.
- **One room, eight planets:** how painted places work, and what gives them away.
- **Point, don't pinch:** controls for young hands.
- **Nederlands first:** why the game opens in the Netherlands.
- **The names I didn't choose.**
- **Release day,** with the real numbers.

## The shorts

15 to 45 seconds, vertical, one idea, with words on the screen. Start in the first frame, with no logo.

**From the project** means that the material for it exists, though it may need a new vertical recording. **Film** means that you need the headset.

| # | First sentence | What you see | Material |
| --- | --- | --- | --- |
| 1 | "This is my living room. Watch the couch." | The birth of the planets around you | Film |
| 2 | "Four versions of my game, in 30 seconds" | The four old apps from the same spot | Film |
| 3 | "2022. 2026." | Phone and headset, same planet | Film |
| 4 | "I didn't like his face" | The bought robot, first version, LED eyes | From the project |
| 5 | "My robot asked questions with a sign. Then with a screen. Then I gave up on both" | Three versions, and then his hand | From the project |
| 6 | "How robotic should he sound?" | Three takes; viewers vote before you tell what you chose | From the project |
| 7 | "He sells trips to the planets. He has never been to one" | Wubbo at his travel agency | Film |
| 8 | "The first satellite asks you one question" | Sputnik in the meadow of 1957 | Film |
| 9 | "This robot is afraid of the dark" | The night side of Jupiter, his hand | Film |
| 10 | "My pause menu is a passport" | Stamps, and the page with answers | Film |
| 11 | "Don't move. A spacecraft takes your picture" | You move, and get stretched | Film |
| 12 | "The antenna of this spacecraft was also its shield" | Cassini as an umbrella | Film |
| 13 | "Voyager 2 can hear only one note" | The ship's horn at Neptune | Film |
| 14 | "There is ice on the planet closest to the Sun" | The mirror and the dark crater | Film |
| 15 | "I typed this. This came back" | Message and result, unchanged | From the project |
| 16 | "The bug where my robot blocked Mars" | Wubbo hangs in front of the planet you point at | From the project |
| 17 | "First time in a headset. I don't help" | The hands of a new player (only if it really is their first time) | Film |
| 18 | "I said nothing for ten minutes" | The moment that a player gets stuck | Film |
| 19 | "This lander measured its own lens cap" | Venera 14 on Venus | Film |
| 20 | "I made this launch scary on purpose" | First and last version, side by side | Film |
| 21 | "My game had too many cow bells" | The meadow with loud and with soft bells | From the project |
| 22 | "Can you find Sputnik with your eyes closed?" | Only sound, then the answer | Film |
| 23 | "This planet has no ground. So I built a deck" | From too far away to between the clouds | From the project |
| 24 | "Which name would you choose?" | Three names on the kiosk sign | From the project |

**Series that you can keep going:**

- **"Real or made up?"** One thing out of the game, for each planet and spacecraft. Check every fact in `Docs/Trips` and its source first.
- **"Wubbo reads a comment."** He answers a real comment, in a line that you wrote.
- **"Version 1, version 7."** The same spot, then and now.
- **"One question from a child."** A real one, answered in the headset.

## The first twelve weeks

| Week of | Long video | Shorts |
| --- | --- | --- |
| 4 January | Film episodes 1 and 2 | |
| 11 January | Edit. Have episode 1 and six shorts ready before you start | |
| 18 January | **1. Old phone app** | 1, 2 |
| 25 January | | 3, 11 |
| 1 February | **2. The robot** | 4, 5 |
| 8 February | | 6, 7 |
| 15 February | **3. The lost story** | 8, 9 |
| 22 February | | 10, 19 |
| 1 March | **4. Fact into game** | 12, 13 |
| 8 March | | 14, 22 |
| 15 March | **5. AI** | 15, 16 |
| 22 March | | 21, 23 |
| 29 March | **6. First player** | 17, 18 |
| 5 April | | 20, 24 |

Write down how many hours episode 1 costs you. If two weeks is too tight, go to one long video a month and keep the shorts. A rhythm that you can keep is worth more than a full calendar.

Skip a video when it isn't true yet. Episode 6 needs a real player, so plan that day in February.

## How to make many without copying yourself

**One filming day gives one long video and four shorts:**

1. Record in the headset, with a second camera that shows you in the room.
2. Take the headset off and answer the three questions right away.
3. Repeat the best 30 seconds of the game for a vertical recording.
4. Cut the long video first. Every short is one moment out of it, with its own first sentence.

**Who does what:**

| You | Claude |
| --- | --- |
| Play, talk, decide, choose the cut | Finds the messages, dates and versions for an episode |
| The camera in your room | Vertical recordings out of Unity, without a headset |
| Every opinion and feeling | Subtitles in Dutch and English, titles, descriptions, checked facts |
| Answer the comments | A list of what viewers ask the most |

Twenty videos out of one template look like a factory. YouTube doesn't pay for videos that feel mass-produced, and viewers see it even sooner. So the rhythm is fixed, but every video has its own shape.

**Language:** speak English, with Dutch subtitles. The game speaks Dutch too, so record the shorts out of the game in both languages. Use the Dutch ones for the start in the Netherlands.

## Wishlist and shop

Choose the name first. A wishlist page, a channel name and every video hang on it. "SolAR" is still the name in the project, and "Wubbo's Tours" is only on the sign.

| Moment | What you ask viewers |
| --- | --- |
| No shop page yet | "Follow along, and tell me what you would visit first" |
| Page is up | "You can put it on your wishlist", once, at the end |
| Demo is out | "Try the first two planets" |
| Release | "It's out" |

- **Meta first.** The game is made for Quest. A Coming Soon page can stand up to 360 days before the release, players can put it on their wishlist, and you don't need a playable build. You do need approval, pictures and a text.
- **Steam second, after a test.** Steam accepts Android apps for the Steam Frame headset, so the Quest version might be able to go there. Valve's pages say nothing about seeing your own room through that headset, and the game starts with exactly that. Test it before you say "Steam" in a video. A version for headsets on a PC doesn't exist yet.
- Steam wants the page up at least two weeks before the release and asks for 7 working days to check it. In practice, earlier is better: How To Market A Game advises to post it as soon as the style is clear and you have a trailer.
- **Links in shorts can't be clicked.** Put the shop link on the channel page and under the long videos. For links under long videos, the channel needs "advanced features".

## Rules to follow

- **Not made for kids.** The videos are for adults and makers, so don't set them as "made for kids". That setting turns off comments and end screens. Think again for any video that really speaks to children.
- **AI on YouTube.** Footage of a game and help with a script or subtitles don't need the AI label. AI music as the main subject of a video does. For Wubbo's voice the rules say nothing clear. Use the label when in doubt: YouTube says that it doesn't limit the audience.
- **AI on Steam.** Voices, music and sounds that ship with the game have to be named on the shop page. Coding tools don't.
- **Rights.** Check that your ElevenLabs plan covers a game that you sell and videos about it.
- **Wubbo's name.** Many Dutch people will think of Wubbo Ockels. Contact his family before the name is on a channel, not after.

## What to look at

After every two weeks, write down four numbers: how many people stay after the first seconds of a short, how many watch half of a long video, new followers, and new wishlists. Make more of the kind that brings wishlists, even when another kind gets more views.

There is no solid proof that devlogs sell games. If twelve weeks bring many makers and few wishlists, drop the long videos to one a month and make more shorts out of the game.

## Before the first video

- [ ] Commit the current version. The work since 26 December exists only on this Mac, and it is a stage too.
- [ ] Choose the name.
- [ ] Look for phone footage from 2022.
- [ ] Set up the camera, and only then play the new parts.
- [ ] Record the four old apps in one session.
- [ ] Edit episode 1 and six shorts.
- [ ] Put up the page in the Meta store.

## Sources

Read on 28 December 2026.

- Meta: [pre-launch listings](https://developers.meta.com/horizon/resources/pre-launch-listings/)
- Steam: [Coming Soon](https://partner.steamgames.com/doc/store/coming_soon), [Android apps on Steam](https://partner.steamgames.com/doc/steamhardware/steamframe/apk_upload), [the new AI form](https://www.gamingonlinux.com/2026/01/valve-tweak-steam-ai-disclosure-form-for-developers-to-clarify-its-for-content-consumed-by-players/)
- YouTube: [links](https://support.google.com/youtube/answer/13748639?hl=en), [AI label](https://support.google.com/youtube/answer/14328491?hl=en), [made for kids](https://support.google.com/youtube/answer/9632097?hl=en), [what earns money](https://support.google.com/youtube/answer/1311392?hl=en)
- How To Market A Game: [when to post a Steam page](https://howtomarketagame.com/2025/03/10/when-should-i-post-my-steam-coming-soon-page/)
