"""The music for the birth of the planets. It is not a loop: it follows what the player sees, so ElevenLabs gets a plan with the
length of every part.

    python3 birth_music.py ask OUT/ 1 2 3     one try for each number. Costs about 225 credits each, needs ELEVENLABS_API_KEY
    python3 birth_music.py measure FILE...    tells if the beats and the loud moments are where the planets are born (free)
    python3 birth_music.py make IN.mp3 OUT.ogg   makes a try ready for the game (free)

At 120 beats per minute a bar takes 2 seconds. The same times are in PlanetBirthView, in seconds after the sun starts to shine:
change them together. Needs numpy and soundfile, and curl to ask."""
import json
import os
import subprocess
import sys

URL = "https://api.elevenlabs.io/v1/music?output_format=mp3_48000_192"
TEMPO = 120
# In seconds from the start of the music
SHINE, BIRTHS, REST = 4, (10, 11, 12, 13, 16, 17, 18, 19), 24
LOUDNESS = -17
# (seconds, decibels). ElevenLabs makes everything after the first beat equally loud, and it has to grow until the end
GROWS = ((0, 5), (3, 2), (3.9, 0), (4, 0), (5.5, -2), (10, -2), (16, -1.2), (19.5, -.5), (20, 0), (29, 0))

ALWAYS = ["instrumental", "F major", "120 BPM", "4/4", "orchestral film score for a space adventure", "1950s Technicolor adventure film",
          "wonder and joy", "steady driving pulse", "clear downbeats", "wide and bright recording"]
NEVER = ["vocals", "lyrics", "choir singing words", "electronic dance music", "horror", "sad", "dissonant", "tempo change", "rubato"]
PARTS = [
    ("Darkness", 4, ["quiet mysterious opening", "tremolo strings that swell", "ticking pizzicato pulse", "rising harp glissando",
                     "timpani roll crescendo into the next downbeat"], ["melody", "full orchestra"]),
    ("The Sun starts to shine", 6, ["huge orchestral hit with cymbal crash on the first downbeat", "fast swirling string ostinato in sixteenth notes",
                                    "driving toms and timpani", "spinning, accelerating energy"], ["quiet", "slow"]),
    ("Small planets", 6, ["driving string ostinato goes on", "bright celesta, xylophone and woodwind accents on every second beat", "horns begin a rising heroic theme",
                          "building excitement"], ["quiet", "slow", "break"]),
    ("Giant planets", 4, ["powerful low brass and big timpani hits", "bold french horn theme", "one step louder and higher", "snare drum roll at the end"],
     ["quiet", "break"]),
    ("All of them race around the Sun", 4, ["full orchestra fortissimo", "soaring triumphant melody in horns, trumpets and violins", "rushing string runs", "cymbals",
                                            "greatest climax, crescendo into the last chord"], ["quiet", "break", "fade"]),
    ("They are home", 5, ["one long radiant final F major chord on the first downbeat", "harp glissando and shimmering celesta", "rings out and fades to silence"],
     ["new melody", "drums go on", "sudden stop"]),
]


def ask(folder, seed):
    path = f"{folder}/Birth-{seed}.mp3"
    if os.path.exists(path):
        sys.exit(f"{path} is there already, and a new one costs credits")
    chunks = [{"text": f"[{name}]", "duration_ms": seconds * 1000, "positive_styles": ALWAYS + styles, "negative_styles": NEVER + never,
               "context_adherence": "high"} for name, seconds, styles, never in PARTS]
    body = {"composition_plan": {"chunks": chunks}, "model_id": "music_v2_5", "seed": int(seed)}
    # The key goes in through standard input, so that it isn't in the list of running programs
    result = subprocess.run(["curl", "-s", "-m", "400", "-D", path + ".head", "-o", path, "-w", "%{http_code}", "-H", "@-", "-H",
                             "Content-Type: application/json", "-d", json.dumps(body), URL],
                            input="xi-api-key: " + os.environ["ELEVENLABS_API_KEY"], capture_output=True, text=True)
    if result.stdout != "200":
        print(seed, "failed:", result.stdout, open(path, errors="replace").read()[:500])
        os.remove(path)
    else:
        print(seed, os.path.getsize(path), "bytes", [line.strip() for line in open(path + ".head") if "cost" in line.lower()])


def read(path):
    import soundfile
    sound, rate = soundfile.read(path, always_2d=True)
    return sound.T, rate


def measure(path):
    import numpy as np
    from make_loops import harmony, loudness_of
    sound, rate = read(path)
    step = rate // 100
    mono = np.pad(sound.mean(0), (0, 2048))
    frames = np.lib.stride_tricks.sliding_window_view(mono, 2048)[::step]
    power = np.log1p(200 * np.abs(np.fft.rfft(frames * np.hanning(2048), axis=1)) / 2048)
    starts = np.maximum(np.diff(power, axis=0), 0).sum(1)
    starts = np.pad(starts, (3, 0))  # A window hears a sound before its middle is there

    def nearest(moment, reach=.25):
        at = int(moment * 100)
        part = starts[max(at - int(reach * 100), 0):at + int(reach * 100) + 1]
        return (int(part.argmax()) + max(at - int(reach * 100), 0)) / 100 - moment, part.max() / starts.mean()

    grid = {bpm: max(starts[(np.arange(first, len(starts) - 1, 6000 / bpm)).astype(int)].mean() for first in range(int(6000 / bpm)))
            for bpm in np.arange(100, 140.5, .5)}
    best = max(grid, key=grid.get)
    on_grid = max(range(50), key=lambda first: starts[np.arange(first, len(starts), 50)].mean())
    notes = (harmony(sound, rate, step * 10) ** 2).mean(0)
    names = "A A# B C C# D D# E F F# G G#".split()
    print(f"\n{os.path.basename(path)}  {sound.shape[1] / rate:.2f} s  {loudness_of(sound, rate):.1f} LUFS, tempo {best}, beats start at {on_grid / 100:.2f} s")
    print("  notes  ", " ".join(f"{names[i]} {notes[i]:.2f}" for i in np.argsort(-notes)[:7]))
    print("  starts ", "  ".join(f"{name} {late * 1000:+.0f} ms ({strong:.1f}x)" for name, (late, strong) in
                                 [("shine", nearest(SHINE)), *((f"planet {i + 1}", nearest(at)) for i, at in enumerate(BIRTHS)), ("rest", nearest(REST))]))
    loud = [10 * np.log10((sound[:, int(t * rate):int((t + 1) * rate)] ** 2).mean() + 1e-9) for t in range(int(sound.shape[1] / rate))]
    for t, value in enumerate(loud):
        print(f"  {t:3} s {value:6.1f} " + "#" * max(0, int(value + 50)) + ("  < SHINE" if t == SHINE else "  < planet" if t in BIRTHS else "  < REST" if t == REST else ""))


def make(source, target):
    import numpy as np
    from make_loops import level, lighten, loudness_of, save
    sound, rate = read(source)
    times = np.arange(sound.shape[1]) / rate
    sound = lighten(sound, rate) * 10 ** (np.interp(times, *zip(*GROWS)) / 20)
    sound = level(sound, rate, LOUDNESS)
    n = int(1.2 * rate)
    sound[:, -n:] *= np.cos(np.linspace(0, np.pi / 2, n)) ** 2
    save(target, sound, rate)
    print(target, f"{sound.shape[1] / rate:.2f} s, {loudness_of(sound, rate):.1f} LUFS, peak {np.abs(sound).max():.2f}")


if __name__ == "__main__":
    job, *rest = sys.argv[1:] or sys.exit(__doc__)
    if job == "ask":
        for number in rest[1:]:
            ask(rest[0], number)
    elif job == "measure":
        for file in rest:
            measure(file)
    elif job == "make":
        make(*rest)
