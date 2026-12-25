"""Asks ElevenLabs for the music.   python3 eleven_music.py OUT/ name ...     Every piece costs credits.
Needs ELEVENLABS_API_KEY with permission for music. make_loops.py turns the result into loops."""
import json
import os
import subprocess
import sys

URL = "https://api.elevenlabs.io/v1/music?output_format=mp3_48000_192"
# Pieces have to go around, so nothing may build up or end
ALWAYS = (" Instrumental background music for a gentle space travel game for children of twelve. Warm acoustic instruments, vintage travel poster"
          " mood of the 1950s, a simple melody that you can hum. Steady energy from the first second to the last: no intro, no build-up,"
          " no drop, no ending, no fade-out. Leaves room for a voice. No vocals.")

PIECES = {
    "Kiosk": (84, "Light bossa nova for a small travel agency, 104 BPM, F major. Vibraphone plays the melody, nylon guitar, double bass, soft"
                  " brushes and shaker, a little accordion. Cheerful, welcoming, a bit nostalgic."),
    "Space": (84, "Slow floating waltz in three-four time, 84 BPM, F major. One theme of 16 bars, played again and again with the same instruments and chords. Harp arpeggios going around, celesta melody, soft warm strings."
                  " Wonder and calm, like planets that turn around the Sun."),
    "Earth": (78, "Tender folk tune, 76 BPM, D major. Fingerpicked nylon guitar and a wooden flute, very soft strings. Coming home on a"
                  " summer evening in a meadow in the Alps."),
    "Mars": (84, "Lonely desert music, 69 BPM, A minor. Reverberant guitar plucks, a human whistle plays the melody, low soft drone. Wide red"
                 " plains, a small rover on its own, hopeful and not sad."),
    "Venus": (84, "Slow heavy music, 52 BPM, D minor. Bass clarinet melody, low soft gongs, deep warm strings, a few low marimba notes. Hot,"
                  " thick air, mysterious but friendly, not scary."),
    "Mercury": (78, "Quick light minimal music, 126 BPM, B minor. Running marimba pattern, soft pizzicato, glass harmonica above it. Small,"
                    " fast and bright, but quiet."),
    "Jupiter": (84, "Majestic slow orchestral music, 58 BPM, B flat major. Warm french horns play the melody, soft timpani, full low strings."
                    " Huge and noble, a giant that is kind."),
    "Saturn": (84, "Graceful waltz in three-four time, 92 BPM, G major. Music box plays the melody, harp in circles, light pizzicato strings."
                   " Elegant and sparkling, like rings of ice."),
    "Uranus": (78, "Odd and playful quiet music in five-four time, 82 BPM, E major. One theme of 8 bars, played again and again with the same instruments and chords. Clarinet melody, glass harmonica, plucked strings, a wooden"
                   " marimba that stumbles. A planet that lies on its side."),
    "Neptune": (84, "Deep slow blue music, 56 BPM, C minor. Solo cello melody, waves of soft strings, distant harp and celesta. Very far from"
                    " home, vast ocean, melancholic with a warm glow."),
}

for name in sys.argv[2:]:
    seconds, words = PIECES[name.split("-")[0]]  # Space-2 is a second try of the same piece
    path = f"{sys.argv[1]}/{name}.mp3"
    if os.path.exists(path):
        sys.exit(f"{path} is there already, and a new one costs credits")
    body = {"prompt": words + ALWAYS, "music_length_ms": seconds * 1000, "model_id": "music_v2_5", "force_instrumental": True}
    # The key goes in through standard input, so that it isn't in the list of running programs
    result = subprocess.run(["curl", "-s", "-m", "400", "-D", path + ".head", "-o", path, "-w", "%{http_code}", "-H", "@-", "-H",
                             "Content-Type: application/json", "-d", json.dumps(body), URL],
                            input="xi-api-key: " + os.environ["ELEVENLABS_API_KEY"], capture_output=True, text=True)
    if result.stdout != "200":
        print(name, "failed:", result.stdout, open(path, errors="replace").read()[:500])
        os.remove(path)
    else:
        cost = [line.strip() for line in open(path + ".head") if "cost" in line.lower() or "credit" in line.lower()]
        print(name, os.path.getsize(path), "bytes", cost)
