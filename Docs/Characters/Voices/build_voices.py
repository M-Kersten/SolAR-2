"""Makes the voices of the robots: ElevenLabs speaks, this script turns it into a robot. Needs numpy, ffmpeg and curl.

    python3 build_voices.py speak            records the lines in lines.json that are not in raw/ yet (costs credits, needs ELEVENLABS_API_KEY)
    python3 build_voices.py effects [0-1]    makes the robot voices in robot/ and the scenes in listen/ from raw/ (free). The number is how robotic, .8 when you leave it out
    python3 build_voices.py check            tells which recordings sound flat (free). Give those another "take" in lines.json
    python3 build_voices.py words            lets ElevenLabs write down what it hears, and tells where that is not the line (costs a few credits)

Another language has its own folder with its own lines.json, raw/, robot/ and listen/. Put its code in front:
    python3 build_voices.py nl speak
"""
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import wave
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

import numpy as np

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Sound", "source"))
from radio_tone import notes  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
RATE, SIZE, HOP, BANDS = 44100, 1024, 256, 32
# How robotic everybody is: 0 is as recorded. Chosen by ear on 24 December 2026, between .55 and 1
CHOSEN = .8
WINDOW = np.hanning(SIZE + 1)[:-1]
# The language of this run, and the folder with its lines and recordings
if len(sys.argv) > 1 and len(sys.argv[1]) == 2:
    os.environ["VOICE_LANGUAGE"] = sys.argv.pop(1)  # in the environment, because the helper processes read this file again
LANGUAGE = os.environ.get("VOICE_LANGUAGE", "en")
DATA = HERE if LANGUAGE == "en" else os.path.join(HERE, LANGUAGE)
INFO = json.load(open(os.path.join(DATA, "lines.json")))

# What each robot sounds like. Every effect is something it really has: a thick hull, an old radio, a slow turn.
#   pitch   semitones up or down, the size of its body   robot  how much of the voice is the buzzing tone
#   steps   size of the stairs in its melody, semitones   body   echo inside its shell: milliseconds and strength
#   low/high  what its loudspeaker can play, in Hz        clean  takes away a rumble under this pitch in the recording, in Hz
ROBOTS = {
    "Wubbo":     dict(pitch=1, robot=.55, steps=1, sing=1.25, body=(3.1, .25), low=170, high=8500),
    "Curiosity": dict(pitch=2, robot=.60, steps=2, body=(4.3, .35), low=220, high=7500),
    "Venera":    dict(pitch=-3, robot=.60, steps=1, body=(8.7, .55), low=70, high=4800, clean=72),
    "Mariner":   dict(pitch=0, robot=.45, steps=1, body=(2.3, .20), low=330, high=3600, wow=.35, hiss=.0015),
    "Juno":      dict(pitch=-1, robot=.55, steps=1, body=(6.1, .40), low=120, high=8000, turn=1.1),
    "Cassini":   dict(pitch=0, robot=.50, steps=1, body=(5.2, .45), low=160, high=9000, shimmer=.35),
    "Huygens":   dict(pitch=5, robot=.60, steps=2, body=(1.7, .40), low=300, high=8000),
    "Voyager":   dict(pitch=-2, robot=.50, steps=1, body=(7.4, .35), low=200, high=4200, wow=.6, hiss=.0025, bits=7),
}


def slug(who, text, before="", take=7):
    voice = {key: value for key, value in INFO["voices"][who].items() if key != "pace"}  # the pace is an effect, not a recording
    return who + "_" + hashlib.md5(f"{voice} {text}{before}{take if take != 7 else ''}".encode()).hexdigest()[:8]


def all_lines():
    """A line in lines.json is [who, text], [who, text, before] or [who, text, before, take]. "Before" is not spoken: it is a
    sentence from a book that sets the mood, or for the voices with Eleven v4 a tag such as "[shy]". "Take" is any number: another
    number gives another way of saying it, for a line that sounds flat."""
    seen = {}
    for scene in INFO["scenes"].values():
        for who, *line in scene:
            for speaker_, *spoken in line if who == "Both" else [(who, *line)]:
                if speaker_ not in ("Sputnik", "Pause"):
                    seen[slug(speaker_, *spoken)] = (speaker_, *spoken)
    return seen


# ---- recording ----

def speak(item):
    name, (who, text, *more) = item
    voice, out = INFO["voices"][who], os.path.join(DATA, "raw", name + ".mp3")
    if os.path.exists(out):
        return 0
    # Eleven v4 makes foreign accents native, so a voice with a real accent needs "model": "eleven_multilingual_v2" and no tag
    # A mood in brackets is a tag for Eleven v4, instead of the usual one of this voice. Another mood is a sentence that comes before
    mood = more[0] if more else ""
    tag, before = (mood, "") if mood.startswith("[") else (voice["tag"], mood)
    body = json.dumps(dict(text=f"{tag} {text}".strip(), model_id=voice.get("model", "eleven_v4"), seed=more[1] if len(more) > 1 else 7,
                           voice_settings=dict(stability=voice["stability"], similarity_boost=voice.get("similarity", .75), **({"style": voice["style"]} if "style" in voice else {})),
                           **({"previous_text": before} if before else {}),
                           # Eleven v2 hears for itself which language it is
                           **({"language_code": LANGUAGE} if LANGUAGE != "en" and "model" not in voice else {})))
    # The key goes in through stdin, so that it is not in the list of processes
    result = subprocess.run(["curl", "-sS", "-K", "-", "-m", "90", "-X", "POST", "-H", "Content-Type: application/json", "--data-raw", body,
                             "-o", out + ".part", "-w", "%{http_code} %header{character-cost}",
                             f"https://api.elevenlabs.io/v1/text-to-speech/{voice['id']}?output_format=mp3_44100_128"],
                            input=f'header = "xi-api-key: {os.environ["ELEVENLABS_API_KEY"]}"', capture_output=True, text=True)
    code, _, cost = result.stdout.partition(" ")
    if code != "200":
        problem = open(out + ".part").read()[:300] if os.path.exists(out + ".part") else result.stderr
        if os.path.exists(out + ".part"):
            os.remove(out + ".part")
        print("FAILED", name, code, problem)
        return 0
    os.rename(out + ".part", out)
    print("RECORDED", name, text)
    return int(cost or 0)


# ---- effects ----

def load(path, pitch, pace=1, clean=0):
    """Reads a recording without the silence around it. A higher pitch also makes the body smaller, as with a small animal."""
    ratio = 2 ** (pitch / 12)
    # A rumble that you hardly hear hides the melody of a low voice from the robot effect
    chain = f"highpass={clean}," * 3 if clean else ""
    chain += f"aresample={RATE},asetrate={int(RATE * ratio)},aresample={RATE},atempo={pace / ratio:.5f}"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-af", chain, "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    sound = np.frombuffer(raw, "<f4").astype(float)
    loud = np.flatnonzero(np.abs(sound) > .015 * np.abs(sound).max())
    return sound[max(loud[0] - 900, 0):loud[-1] + 3000]


def frames(sound):
    padded = np.pad(sound, (SIZE, SIZE * 2))
    return np.lib.stride_tricks.sliding_window_view(padded, SIZE)[::HOP]


def join(spectra, length):
    parts = np.fft.irfft(spectra, SIZE) * WINDOW
    out = np.zeros(len(parts) * HOP + SIZE)
    for i, part in enumerate(parts):
        out[i * HOP:i * HOP + SIZE] += part
    return out[SIZE:SIZE + length] / 1.5


def melody(pieces, steps, sing):
    """The pitch of the voice for each frame, in stairs. Also how much it sings (1) or hisses (0)."""
    wide = pieces - pieces.mean(1, keepdims=True)
    power = np.fft.irfft(np.abs(np.fft.rfft(wide * WINDOW, SIZE * 2)) ** 2)[:, :SIZE]
    lags = np.arange(RATE // 420, RATE // 65)
    score = power[:, lags] / (power[:, :1] + 1e-9) / (1 - lags / SIZE * .8)
    best = score.argmax(1)
    sings = np.clip((score[np.arange(len(score)), best] - .25) / .3, 0, 1)
    hertz = RATE / lags[best]
    usual = np.median(hertz[sings > .6]) if (sings > .6).any() else 150
    # A jump of more than an octave is a mistake of the measurement
    hertz = np.where((sings > .5) & (np.abs(np.log2(hertz / usual)) < .8), hertz, np.nan)
    known = np.flatnonzero(~np.isnan(hertz))
    hertz = np.interp(np.arange(len(hertz)), known, hertz[known]) if len(known) else np.full(len(hertz), usual)
    smooth = np.convolve(np.pad(np.log2(hertz), 6, "edge"), np.ones(13) / 13, "valid")
    # Smoothing makes the melody flatter. More than 1 for "sing" gives the highs and lows back
    middle = np.median(smooth[known]) if len(known) else np.median(smooth)
    smooth = middle + (smooth - middle) * sing
    return 2 ** (np.round(smooth * 12 / steps) * steps / 12), sings


def buzz(hertz, length):
    """A bright tone, rich enough to shape every vowel with, and a second one next to it that makes it thicker."""
    pitch = np.repeat(hertz, HOP)
    pitch = np.pad(pitch, (0, max(length - len(pitch), 0)), "edge")[:length]
    tone = np.zeros(length)
    for detune, volume in ((1, 1), (1.006, .6)):
        phase = np.cumsum(pitch * detune) / RATE
        tone += volume * (2 * (phase % 1) - 1)
    return tone


def robot_voice(sound, steps, sing=1):
    pieces = frames(sound)
    hertz, sings = melody(pieces, steps, sing)
    voice = np.fft.rfft(pieces * WINDOW)
    count = len(pieces)
    tone = np.fft.rfft(frames(buzz(hertz, len(sound)))[:count] * WINDOW)
    noise = np.fft.rfft(np.random.default_rng(3).normal(0, 1, (count, SIZE)) * WINDOW)
    hz = np.fft.rfftfreq(SIZE, 1 / RATE)
    edges = np.geomspace(90, 11000, BANDS + 1)
    band = np.clip(np.searchsorted(edges, hz) - 1, 0, BANDS - 1)
    shape = np.zeros((BANDS, len(hz)))
    shape[band, np.arange(len(hz))] = 1
    size = np.maximum(shape.sum(1), 1)

    def level(spectra):
        return np.sqrt((np.abs(spectra) ** 2) @ shape.T / size)

    wanted = level(voice)
    result = np.zeros_like(voice)
    for source, amount in ((tone, sings[:, None]), (noise, 1 - sings[:, None])):
        result += source * ((wanted / (level(source) + 1e-6)) @ shape) * amount
    # S, T and K stay as they are, or the words get lost
    natural = np.clip((hz - 4500) / 2500, 0, 1)
    return join(result * (1 - natural) + voice * natural, len(sound))


def shell(sound, milliseconds, strength):
    """The echo inside a metal body: many quick repeats, each one a little duller."""
    gap = int(milliseconds * RATE / 1000)
    out = np.pad(sound, (0, RATE // 3))
    for start in range(gap, len(out), gap):
        end = min(start + gap, len(out))
        back = out[start - gap:end - gap]
        dull = .6 * back + .4 * np.concatenate(([0], back[:-1]))
        out[start:end] += strength * dull
    return out


def speaker(sound, low, high):
    spectrum, hz = np.fft.rfft(sound), np.fft.rfftfreq(len(sound), 1 / RATE)
    return np.fft.irfft(spectrum / np.sqrt(1 + (low / np.maximum(hz, 1)) ** 6) / np.sqrt(1 + (hz / high) ** 8), len(sound))


def bend(sound, depth, speed):
    """The pitch goes slowly up and down, like an old tape."""
    t = np.arange(len(sound))
    return np.interp(t + depth / 1000 * RATE * np.sin(2 * np.pi * speed * t / RATE), t, sound)


def level_out(sound, wanted=.11):
    loud = np.abs(sound) > .05 * np.abs(sound).max()
    return np.tanh(sound * wanted / np.sqrt(np.mean(sound[loud] ** 2)) * 1.1) * .9


def robot(who, path, how_robotic=CHOSEN):
    voice = INFO["voices"].get(who, {})
    r = ROBOTS[voice.get("robot", who)]
    dry = level_out(load(path, r["pitch"], voice.get("pace", 1), r.get("clean", 0)))
    buzzing = level_out(robot_voice(dry, r["steps"], r.get("sing", 1)))
    amount = min(r["robot"] * how_robotic, 1)
    sound = dry * np.cos(amount * np.pi / 2) + buzzing * np.sin(amount * np.pi / 2)
    t = np.arange(len(sound)) / RATE
    if "bits" in r:
        sound = .5 * sound + .5 * np.round(sound * 2 ** r["bits"] / 2) / 2 ** r["bits"] * 2
    if "shimmer" in r:
        sound = sound + r["shimmer"] * bend(sound, 2.2, 3.1)
    if "turn" in r:
        # It spins: the voice comes and goes a little
        sound = bend(sound, .5, r["turn"]) * (1 - .28 * (1 + np.sin(2 * np.pi * r["turn"] * t)) / 2)
    if "wow" in r:
        sound = bend(sound, r["wow"], .8)
    sound = shell(sound, r["body"][0], r["body"][1] * min(how_robotic, 1.2))
    sound = speaker(sound, r["low"], r["high"])
    if "hiss" in r:
        sound = sound + speaker(np.random.default_rng(5).normal(0, 1, len(sound)), 900, r["high"]) * r["hiss"] * 2.2
    return fade(level_out(sound))


def fade(sound):
    ramp = np.linspace(0, 1, 300)
    sound[:300] *= ramp
    sound[-3000:] *= np.linspace(1, 0, 3000)
    return sound


# ---- Sputnik ----

def beeps(kind):
    """Sputnik's radio only made a tone, so it has no words. (start, seconds, pitch at the start and the end, volume)"""
    played = {"beep": [(0, .3, 1180, 1180, 1)],
              "beepbeep": [(0, .22, 1180, 1200, 1), (.36, .26, 1240, 1320, 1)],
              "sad": [(0, .42, 1120, 1060, .8), (.85, .6, 1000, 820, .5)],
              "question": [(0, .5, 1080, 1560, .9)]}[kind]
    seconds = played[-1][0] + played[-1][1] + .35
    total = notes(seconds, [(start + .06, *note) for start, *note in played], RATE)  # Cut from a tone of ElevenLabs
    return fade(speaker(shell(total * .2, 5.5, .3)[:len(total)], 400, 5000))


# ---- files ----

def save(path, sound):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with wave.open(path, "wb") as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(RATE)
        file.writeframes((np.clip(sound, -1, 1) * 32767).astype("<i2").tobytes())


def save_mp3(name, parts, gap=.45):
    sound = np.concatenate([np.pad(part, (0, int(gap * RATE))) for part in parts])
    path = os.path.join(DATA, "listen", name + ".wav")
    save(path, sound)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-b:a", "160k", path[:-3] + "mp3"], check=True)
    os.remove(path)
    print("WROTE listen/" + name + ".mp3", round(len(sound) / RATE, 1), "s")


def at_once(first, second):
    """Two robots who say the same line. The second one gets the length of the first, and is softer, or you cannot follow it."""
    pace = np.clip(len(second) / len(first), .5, 2)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(RATE), "-ac", "1", "-i", "-", "-af", f"atempo={pace:.5f}", "-f", "f32le", "-"],
                         input=second.astype("<f4").tobytes(), capture_output=True, check=True).stdout
    second = np.frombuffer(raw, "<f4")[:len(first)]
    return level_out(first + .42 * np.pad(second, (0, len(first) - len(second))))


def together(names):
    """The sound file of a line for the game. With two names: two robots who say the same words at the same time, as one sound."""
    sounds = [open(os.path.join(DATA, "robot", name + ".wav"), "rb").read() for name in names]
    if len(sounds) == 1:
        return sounds[0]
    result = io.BytesIO()
    with wave.open(result, "wb") as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(RATE)
        file.writeframes((np.clip(at_once(*(np.frombuffer(sound[44:], "<i2") / 32767 for sound in sounds)), -1, 1) * 32767).astype("<i2").tobytes())
    return result.getvalue()


def effects(how_robotic):
    names = all_lines()
    with ProcessPoolExecutor(4) as pool:
        made = dict(zip(names, pool.map(robot, [who for who, *_ in names.values()], [os.path.join(DATA, "raw", name + ".mp3") for name in names],
                                        [how_robotic] * len(names))))
    for name, sound in made.items():
        save(os.path.join(DATA, "robot", name + ".wav"), sound)

    def play(who, *line):
        if who == "Sputnik":
            return beeps(line[0])
        if who == "Pause":
            return np.zeros(int(line[0] * RATE))
        if who == "Both":
            return at_once(*(made[slug(*one)] for one in line))
        return made[slug(who, *line)]

    scenes = {}
    for scene, lines in INFO["scenes"].items():
        scenes[scene] = [play(*line) for line in lines]
        save_mp3(scene, scenes[scene])
    # Several scenes in one file, to hear a whole story. "mars:1-6" is only the first six rows of that scene
    for name, parts in INFO.get("together", {}).items():
        sounds = []
        for part in parts:
            scene, _, rows = part.partition(":")
            first, _, last = rows.partition("-")
            sounds += scenes[scene][int(first or 1) - 1:int(last) if last else None] + [np.zeros(int(1.4 * RATE))]
        save_mp3(name, sounds)
    print(len(made), "lines, how robotic:", how_robotic)


def compare():
    """The same lines four times: as recorded, less robotic, as chosen, and more robotic."""
    parts = []
    for name, (who, text, *_) in all_lines().items():
        if text in ("Oh! A visitor! Do you want to see a rock?", "Privet! That is how we say hi in Russian."):
            path = os.path.join(DATA, "raw", name + ".mp3")
            parts.append(fade(level_out(load(path, 0))))
            parts += [robot(who, path, amount) for amount in (.55, CHOSEN, 1)]
    save_mp3("how-robotic", parts, .8)


# ---- intonation ----

def up_and_down(sound):
    """How far the melody of a line goes up and down, in semitones, without the highest and lowest tenth."""
    size, first, last = 2048, RATE // 420, RATE // 75
    window = np.hanning(size)
    pieces = np.lib.stride_tricks.sliding_window_view(sound, size)[::441]
    pieces = pieces[np.sqrt((pieces ** 2).mean(1)) > .03]

    def repeats(of):
        return np.fft.irfft(np.abs(np.fft.rfft(of, size * 2)) ** 2)[..., :size]

    own = repeats(window)
    score = repeats((pieces - pieces.mean(1, keepdims=True)) * window)
    score = score / score[:, :1] / (own / own[0] + .02)
    notes = []
    for row in score:
        best = first + int(row[first:last].argmax())
        if row[best] > .6:
            peaks = [k for k in range(first + 1, best) if row[k] > .9 * row[best] and row[k - 1] <= row[k] >= row[k + 1]]
            notes.append(12 * np.log2(RATE / (peaks[0] if peaks else best)))
    notes = np.array(notes)
    notes = notes[np.abs(notes - np.median(notes)) < 11]  # a jump of an octave is a mistake of the measurement
    return np.percentile(notes, 90) - np.percentile(notes, 10)


def melody_of(name, who):
    return up_and_down(level_out(load(os.path.join(DATA, "raw", name + ".mp3"), 0, INFO["voices"][who].get("pace", 1), ROBOTS[INFO["voices"][who].get("robot", who)].get("clean", 0))))


def check(enough=7.5):
    lines = all_lines()
    with ProcessPoolExecutor(4) as pool:
        for (name, (who, text, *_)), range_ in zip(lines.items(), pool.map(melody_of, lines, [who for who, *_ in lines.values()])):
            print("FLAT" if range_ < enough else "ok  ", f"{range_:5.1f}", name, "-", text)


# ---- words ----

HEARD = os.path.join(DATA, "raw", "words.json")


def listen(name):
    """What a machine hears in a recording. That finds words that are missing, wrong or said twice."""
    result = subprocess.run(["curl", "-sS", "-K", "-", "-m", "90", "--form-string", "model_id=scribe_v2", "--form-string", f"language_code={LANGUAGE}",
                             "-F", f"file=@{os.path.join(DATA, 'raw', name + '.mp3')}", "https://api.elevenlabs.io/v1/speech-to-text"],
                            input=f'header = "xi-api-key: {os.environ["ELEVENLABS_API_KEY"]}"', capture_output=True, text=True)
    answer = json.loads(result.stdout or "{}")
    if "text" not in answer:
        print("FAILED", name, result.stdout[:300], result.stderr)
    return answer.get("text")


def words():
    heard = json.load(open(HEARD)) if os.path.exists(HEARD) else {}
    lines = all_lines()
    new = [name for name in lines if name not in heard]
    with ThreadPoolExecutor(6) as pool:
        heard |= {name: text for name, text in zip(new, pool.map(listen, new)) if text is not None}
    with open(HEARD, "w") as file:
        json.dump(heard, file, indent=1, ensure_ascii=False)

    def plain(text):
        return re.sub(r"[^a-zà-ÿ0-9 ]", "", text.lower().replace("-", " ")).split()

    for name, (_, text, *_) in lines.items():
        if name in heard and plain(heard[name]) != plain(text):
            print(name, "\n   line: ", text, "\n   heard:", heard[name])


if __name__ == "__main__":
    job = sys.argv[1] if len(sys.argv) > 1 else ""
    if job == "speak":
        os.makedirs(os.path.join(DATA, "raw"), exist_ok=True)
        with ThreadPoolExecutor(3) as pool:
            print("credits used:", sum(pool.map(speak, all_lines().items())))
    elif job == "effects":
        effects(float(sys.argv[2]) if len(sys.argv) > 2 else CHOSEN)
        if LANGUAGE == "en":
            compare()
    elif job == "check":
        check()
    elif job == "words":
        words()
    else:
        print(__doc__)
