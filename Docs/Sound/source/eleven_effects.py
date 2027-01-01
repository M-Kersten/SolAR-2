"""Asks ElevenLabs for the sound effects.   python3 eleven_effects.py OUT/ name ...     40 credits per second.
Needs ELEVENLABS_API_KEY with permission for sound effects. make_loops.py trims and levels the result."""
import json
import os
import subprocess
import sys

URL = "https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128"

# Name: seconds, whether it goes around, what you hear. Paper, wood, brass and leather: no beeps, no science fiction
SOUNDS = {
    "Trip_Leave": (1.5, False, "Short soft whoosh going up, like a heavy velvet curtain pulled past quickly, with a warm breath of air. Starts at once."),
    "Trip_Land": (2, False, "A gentle whoosh of air that comes down and slows, like a parachute, and settles in dry sand with a soft sandy crunch. Airy and light, a clear breath of wind in the middle range, no boom, no bass, no impact."),
    "Space_Open": (4.5, False, "Magical shimmer opening slowly: harp glissando going up, soft celesta and small glass chimes that ring out. Wonder, warm, gentle."),
    "Sun_Grab": (1.5, False, "Warm soft bloom of a low brass singing bowl touched with a felt mallet, gentle glow, no sharp attack."),
    "Sun_Hold": (6, True, "Steady warm drone of low strings and a soft choir pad on one note, F and C, soft and glowing. Completely even from start to end. No strikes, no bells, no attack, no rhythm, no change."),
    "Planet_Point": (2, False, "One single vibraphone note, high F5 (698 Hz), soft mallet, close and clean, rings out for two seconds. Only one note, no melody."),
    "Wubbo_Appear": (2, False, "Small friendly wooden toy robot pops up from a box: a round wooden pop, then a short wind-up clockwork whirr in the middle range, then one soft warm marimba note. Cheerful. No high bell, no beeps."),
    "Wubbo_Giggle": (1.2, False, "Small friendly toy robot giggles after a tickle: three quick wobbly wooden and brass squeaks going up. Cute, no voice, no beeps."),
    "New_Stamp": (4, False, "Small happy fanfare for a new stamp in a passport: four notes on vibraphone and harp in F major, warm, rings out."),
    "Mars_Wind": (22, True, "Thin quiet desert wind, muffled and soft, far away, with a little fine sand. Lonely and calm. No voices, no birds."),
    "Venus_Wind": (22, True, "Very slow deep heavy wind, like thick hot air moving, low rumble, dark and dense. No thunder, no voices."),
    "Jupiter_Wind": (22, True, "Strong high-altitude wind in slow big gusts, wide and powerful, warm and round, not harsh. No thunder, no voices."),
    "Neptune_Wind": (22, True, "Very fast icy wind that howls and whistles softly, high and cold, far away. No voices."),
    "Deck_Creaks": (28, True, "Close recording of an old wooden sailing ship at rest: clearly audible slow wooden creaks and groans of planks, a rope that tightens and squeaks, one every three or four seconds, with silence in between. Dry, no water, no wind, no engine, no hum, no room noise."),
    # The props: the kiosk, the poster, the box and the passport
    "Lamp": (.5, False, "One tiny crisp tick of a small brass switch, like a single tick of a pocket watch. Studio recording, very close, completely silent before and after it."),
    "Key": (.5, False, "One press on a heavy key of an old cash register: one firm wooden clack and right after it a small mechanical click as it comes back up. Close, dry, starts at once."),
    "Ticket": (.7, False, "A small antique ticket machine pushes out a paper ticket: four very quick ratchet clicks with stiff paper. Close, dry, starts at once, over in half a second."),
    "Unroll": (.8, False, "A stiff paper poster rolls open quickly, and stops with a soft tap of its wooden stick. Close, dry, starts at once."),
    "Roll_Up": (.6, False, "A stiff paper poster rolls itself up very quickly, one short papery zip. Close, dry, starts at once."),
    "Wood": (1.5, False, "One single knock on a hollow wooden door, warm and round. Only one knock at the very start, and then silence."),
    "Tag": (.5, False, "A single playing card is flicked once with a finger: one crisp light papery snap. Studio recording, very close, completely silent after it."),
    "Bell": (2, False, "One single ring of a small brass hotel reception desk bell. Bright, clean, pure, rings out. Only one ring, starts at once."),
    "Jump": (.6, False, "A small wooden toy robot jumps up: one quick light airy whoosh going up, with a soft wooden tap at the start. No cartoon spring, no beeps."),
    "Land": (.5, False, "A small wooden toy lands with both feet on a wooden counter: one short dull thump. Dry, close, starts at once."),
    "Card": (.7, False, "One thick cardboard card is flipped over and laid on a wooden table. Close, dry, starts at once."),
    "Sound_Key": (.5, False, "One small brass push button of an antique radio is pressed and locks: click clack. Short, close, dry, starts at once."),
    "Rocker": (.5, False, "One old bakelite light switch is flipped: one firm dry clack. Very short, close, starts at once."),
    "Box_Down": (1, False, "A small heavy wooden box is slid a little and set down on a wooden table: a short scrape, and then a solid double thump. Close, dry."),
    "Box_Up": (.8, False, "A small wooden box is picked up from a wooden table: a short wooden scrape and one light knock. Close, dry, starts at once."),
    "Passport_Open": (.7, False, "A leather travel wallet with a brass clasp is opened: the clasp clicks, and then the leather creaks softly. Close, dry, starts at once."),
    "Passport_Close": (.6, False, "A leather travel wallet is closed: a soft leather thump, and a small brass clasp snaps shut. Close, dry, starts at once."),
    "Page_Corner": (1, False, "One quick flick of a paper page with a thumb, crisp and light. Only one at the very start, and then silence."),
    "Page": (.7, False, "One page of a small thick paper booklet is turned, once. Close, dry, crisp, starts at once."),
    "Stamp": (.6, False, "A heavy old rubber stamp is pushed on paper on a wooden desk: one firm solid thump. Close, dry, starts at once."),

    # The places
    "Deck_Down": (2.5, False, "A wooden deck lands softly on grass: at once one soft heavy wooden thud and the rustle of grass, and after that two slow quiet creaks of the planks. No voices."),
    "Meadow_Night": (22, True, "Alpine meadow in the evening: several soft cow bells ring gently and irregularly, clearly heard at some distance, over a very soft breeze through grass. Peaceful. No voices, no birds, no insects, no water, no music."),
    "Thunder_Near": (7, False, "One loud thunderclap close by, at once, and then long deep rolling thunder that slowly dies away. No rain, no wind."),
    "Thunder_Far": (8, False, "Slow distant thunder that rolls far away behind the clouds, soft, low and long, and dies away. No clap, no rain, no wind."),
    "Dish_Mars": (5.5, False, "A radio receiver in an observatory: first a short moment of soft static, and then a lively stream of quick little data chirps from a spacecraft, clear and friendly. No voices, no music."),
    "Dish_Voyager": (7, False, "A radio receiver in an observatory: soft static, and from far below it a very faint slow signal of two alternating notes slowly comes up. Lonely, very far away. No voices, no music."),
    "Dish_Motor": (6, True, "Steady hum of large electric motors and gears that slowly turn a giant steel telescope, outside. Even from start to end, no start, no stop, no squeaks, no voices."),
    "Lapland_Wind": (18, True, "Soft cold winter wind over deep snow at night, calm and wide, with fine drifting snow. No howling, no voices, no animals."),
    "Lights_Hum": (8, True, "Soft warm glass harmonica chord in the middle range, sustained and completely even from start to end, dreamy and airy, like the northern lights. No pulsing, no tremolo, no melody, no voices, no strikes, no rhythm."),
    "Sea_Under": (18, True, "Under water in the sea, calm and muffled, and now and then a few small bubbles rise. No whales, no voices, no music, no waves."),
    "Sea_Swim": (8, True, "A school of small fish swims in circles around you under water: many soft quick swishes of water, muffled, that come and go. No bubbles, no voices."),

    # Listen, on Earth. The beep itself is cut from "Tone", because its rhythm has to be right
    "Listen_Found": (2, False, "Three quick soft vibraphone notes going up, happy, found it. Warm, rings out. Starts at once."),
    "Listen_Noise": (8, True, "Soft steady static of an antique shortwave radio between two stations, with small crackles. Even from start to end. No voices, no music, no whistles, no tones."),
    "Listen_Switch": (.5, False, "The knob of an antique wooden radio is switched on: click clack, bakelite. Short, close, dry, starts at once."),
    "Listen_Whirl": (4, True, "The hands of an old alarm clock race around much too fast: very quick light even ticking of small brass gears. Steady from start to end. No bell."),
    "Visitor": (4, False, "Something small and round flies past softly in the quiet evening air: an airy whoosh that slowly comes closer and goes away again, with a gentle warm hum in it. No engine, no beeps."),
    "Tone": (4, False, "One single long steady radio tone, like the signal of the satellite Sputnik on a shortwave radio in 1957. A pure round note of 900 Hz, completely even from start to end. No pulses, no beeps, no melody, no change, no voices."),

    # The lost river, on Mars. The Morse code is cut from "Tone" too
    "River_Laser": (1.5, False, "A warm electric hum at a low middle pitch that rises a little, like an old transformer that switches on, with a fine soft sizzle on top. About one second. Friendly, no gun, no explosion, starts at once."),
    "River_Puff": (1.2, False, "One short soft poof: somebody blows once on a heap of fine dust. A dull muffled breath of air that is over quickly. No hiss, no whistle, no impact, starts at once."),
    "River_Drill": (2.2, False, "A small drill makes a hole in soft stone: a low grinding rattle of about two seconds, and then it stops. Close, dry, starts at once."),
    "River_Boil": (8, True, "Water boils in a small tin mug: lively bubbles, close and light. Even from start to end. No whistle, no fire, no voices."),
    "River_Ice": (1.8, False, "Water in a tin mug freezes in a moment: quick fine crackling of thin ice that gets less. Close, dry, bright, starts at once."),
    "River_Water": (14, True, "A small shallow stream runs over round pebbles, clear and lively, close by. Even from start to end. No birds, no wind, no voices."),
    "River_Rush": (7, False, "Water comes rushing into a dry riverbed: first a far soft rumble, it swells to a big splashing rush after three seconds, and then it slowly calms down. No voices, no birds."),
    "River_Right": (1.8, False, "Four quick soft marimba notes going up in C major, warm and happy: a right answer. Rings out, starts at once."),
    "River_Wrong": (1, False, "Two soft low marimba notes going down: a friendly almost. Short, warm, not sad, no buzzer, starts at once."),
    "River_Roll": (1.8, False, "A small metal wheel with ridges rolls slowly over thick paper on a wooden table: an even soft rattling, about one and a half seconds. Close, dry, starts at once."),
    "Curiosity_Beep_1": (1.2, False, "Cute robot talk in three short separate notes: boop, bip, beep? The last one goes up like a question. Soft round synthesizer notes in the middle range, dry, no voice, starts at once."),
    "Curiosity_Beep_2": (1.2, False, "Cute robot talk in four quick short separate notes: bip boop bip beep! Cheerful. Soft round synthesizer notes in the middle range, dry, no voice, starts at once."),
    "Curiosity_Beep_3": (1.2, False, "Cute robot talk in three quick short separate notes: beep, boop, bip! Surprised: low, high, low. Soft round synthesizer notes in the middle range, dry, no voice, starts at once."),

    # The launch of Sputnik, and the horn of Neptune. launch_sounds.py and cut_horn.py cut them, in Docs/Trips/Earth and Neptune
    "Rocket_Start": (7, False, "The engines of a huge old kerosene rocket light, recorded outside from close by: a deep thump, a rush of fire that grows and grows, and then the full tearing roar. Real recording. No countdown, no voices, no alarm, no music."),
    "Rocket_Fire": (14, True, "The steady full roar of a huge kerosene rocket that takes off, recorded outside from close by: a wide deep thunder with a loud dry tearing crackle on top. Even from start to end. Real recording. No voices, no alarm, no music."),
    "Ship_Horn": (5, False, "One single long blast of the brass steam horn of an old ferry, close by: one steady note in the middle range, near E4 (330 Hz), full and warm with a bit of breath. It starts at once, stays completely even for four seconds, and stops. No second blast, no waves, no birds, no echo."),
}

for name in sys.argv[2:]:
    seconds, loop, words = SOUNDS[name.split("-")[0]]  # Wubbo_Giggle-2 is a second try of the same sound
    path = f"{sys.argv[1]}/{name}.mp3"
    if os.path.exists(path):
        sys.exit(f"{path} is there already, and a new one costs credits")
    body = {"text": words, "duration_seconds": seconds, "loop": loop, "prompt_influence": .5, "model_id": "eleven_text_to_sound_v3"}
    # The key goes in through standard input, so that it isn't in the list of running programs
    result = subprocess.run(["curl", "-s", "-m", "200", "-D", path + ".head", "-o", path, "-w", "%{http_code}", "-H", "@-", "-H",
                             "Content-Type: application/json", "-d", json.dumps(body), URL],
                            input="xi-api-key: " + os.environ["ELEVENLABS_API_KEY"], capture_output=True, text=True)
    if result.stdout != "200":
        print(name, "failed:", result.stdout, open(path, errors="replace").read()[:500])
        os.remove(path)
    else:
        cost = [line.strip() for line in open(path + ".head") if "cost" in line.lower() or "credit" in line.lower()]
        print(name, os.path.getsize(path), "bytes", cost)
