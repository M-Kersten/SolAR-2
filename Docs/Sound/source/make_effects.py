"""Makes the sounds of things ready for the game: props, places and minigames.   python3 make_effects.py [name ...]     Free.
Reads raw/, and writes over the sound of that name in Assets. eleven_effects.py asks ElevenLabs for them.
They took the place of calculated sounds. The game was mixed with those, so every sound keeps the loudness and the peak of the old one.
Needs numpy, soundfile and ffmpeg."""
import os
import sys

import numpy as np
import soundfile

from make_loops import lighten, loudness_of, steady_loop
from radio_tone import notes

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(HERE, "..", "..", "Characters", "Voices"))
from build_voices import beeps  # noqa: E402

ART = os.path.join(HERE, "..", "..", "..", "Assets", "Art")
PROPS, PLACES = "Props/Sounds", "Places/Sounds"
SIGHTS, LISTEN, RIVER = (f"Minigames/{game}/Sounds" for game in ("EarthSights", "Listen", "River"))
RATE = 44100
MOST = 6  # In dB: how much a sharp click may be rounded off to become loud enough

# Name: folder, LUFS, peak, and what happens to it. Without a start it begins where it can be heard
#   start, seconds   the part of the recording          hit     the loudest moment comes at this second, for what you see
#   above, below     only these pitches, in Hz          even    0 to 1: less difference between loud and soft
#   loop             goes around without a gap
EFFECTS = {
    "Lamp": (PROPS, -25.1, .85, dict(seconds=.06)),
    "Key": (PROPS, -24, .85, dict(seconds=.24)),
    "Ticket": (PROPS, -17.7, .85, dict(seconds=.48)),
    "Unroll": (PROPS, -18.8, .85, dict(seconds=.55)),
    "Roll_Up": (PROPS, -18.8, .85, dict(seconds=.45)),
    "Wood": (PROPS, -20, .85, dict(start=.25, seconds=.24)),
    "Tag": (PROPS, -20.1, .85, dict(seconds=.12)),
    "Bell": (PROPS, -16, .85, dict(seconds=1.7, even=.3)),
    "Jump": (PROPS, -14.6, .85, dict(seconds=.35)),
    "Land": (PROPS, -22.6, .85, dict(seconds=.2)),
    "Card": (PROPS, -16.2, .85, dict(even=.5, above=150)),
    "Sound_Key": (PROPS, -20.6, .85, dict(seconds=.24)),
    "Rocker": (PROPS, -22.3, .85, dict(hit=.02, seconds=.14)),
    "Box_Down": (PROPS, -21, .85, dict(hit=.45, seconds=.8)),
    "Box_Up": (PROPS, -24.6, .85, dict(seconds=.55)),
    "Passport_Open": (PROPS, -20, .85, dict(start=.055, seconds=.5, even=.4)),
    "Passport_Close": (PROPS, -19.2, .85, dict(hit=.2, seconds=.4, even=.4)),
    "Page_Corner": (PROPS, -23, .85, dict(start=.48, seconds=.15, above=400)),
    "Page": (PROPS, -14.1, .85, dict(seconds=.6, above=500, even=.75)),
    "Stamp": (PROPS, -20.7, .85, dict(hit=.02, seconds=.35)),
    "Deck_Down": (PLACES, -26, .8, dict(seconds=2)),
    "Meadow_Night": (PLACES, -20.8, .55, dict(loop=True, even=.35)),
    "Thunder_Near": (PLACES, -19.8, .69, dict()),
    "Thunder_Far": (PLACES, -20.2, .69, dict()),
    "Dish_Mars": (SIGHTS, -10.3, .6, dict(start=0, seconds=5.2, above=450, even=.7)),
    "Dish_Voyager": (SIGHTS, -16.3, .6, dict(start=.05, seconds=6.8, above=300, below=3000)),
    "Dish_Motor": (SIGHTS, -16.1, .5, dict(loop=True)),
    "Lapland_Wind": (SIGHTS, -22.8, .5, dict(loop=True)),
    "Lights_Hum": (SIGHTS, -18.9, .5, dict(loop=True, even=.7)),
    "Sea_Under": (SIGHTS, -21.4, .5, dict(loop=True, below=900)),
    "Sea_Swim": (SIGHTS, -18.7, .6, dict(loop=True, below=2500, even=.7)),
    "Listen_Found": (LISTEN, -14.2, .7, dict(even=.2)),
    "Listen_Noise": (LISTEN, -12.3, .7, dict(loop=True)),
    "Listen_Switch": (LISTEN, -29.1, .7, dict(start=.30, seconds=.16)),
    "Listen_Whirl": (LISTEN, -24.5, .6, dict(loop=True, above=500)),
    "Visitor": (LISTEN, -17.4, .6, dict(seconds=3.5, above=170)),
    "River_Laser": (RIVER, -15.5, .5, dict(seconds=1.3, even=.5)),
    "River_Puff": (RIVER, -22.3, .75, dict(above=130)),
    "River_Drill": (RIVER, -15.4, .6, dict(start=.1, seconds=1.9, even=.4)),
    "River_Boil": (RIVER, -22.8, .6, dict(loop=True)),
    "River_Ice": (RIVER, -24.6, .5, dict()),
    "River_Water": (RIVER, -18.1, .6, dict(loop=True)),
    "River_Rush": (RIVER, -17.2, .8, dict(start=0, seconds=7)),
    "River_Right": (RIVER, -17.9, .5, dict(even=.3)),
    "River_Wrong": (RIVER, -16.8, .42, dict(even=.4)),
    "River_Roll": (RIVER, -17.9, .7, dict(seconds=1.65)),
    "Curiosity_Beep_1": (RIVER, -16, .4, dict(even=.4)),
    "Curiosity_Beep_2": (RIVER, -14.2, .4, dict(even=.4)),
    "Curiosity_Beep_3": (RIVER, -15.9, .4, dict(even=.4)),
}
# These have an exact rhythm, so they are cut from the long tone
TONES = {"Listen_Beep": (LISTEN, -8.9, .75), "River_Morse": (RIVER, -13.8, .42),
         "Sputnik_Hello": ("Voices/Sputnik", -19.6, .21), "Sputnik_Hop": ("Voices/Sputnik", -17, .32),
         "Sputnik_Sad": ("Voices/Sputnik", -20.2, .26), "Sputnik_Question": ("Voices/Sputnik", -17, .29)}
SPUTNIK = {"Sputnik_Hello": "beep", "Sputnik_Hop": "beepbeep", "Sputnik_Sad": "sad", "Sputnik_Question": "question"}
MORSE = {"J": ".---", "P": ".--.", "L": ".-.."}


def only(sound, above=None, below=None):
    f = np.maximum(np.fft.rfftfreq(sound.shape[1], 1 / RATE), 1e-3)
    gain = np.ones(len(f))
    if above:
        gain /= np.sqrt(1 + (above / f) ** 6)
    if below:
        gain /= np.sqrt(1 + (f / below) ** 4)
    return np.fft.irfft(np.fft.rfft(sound) * gain, sound.shape[1])


def strength_of(sound, seconds=.005):
    size = int(seconds * RATE)
    return np.sqrt(np.convolve(sound[0] ** 2, np.ones(size) / size, "same") + 1e-12)


def cut(sound, start=None, seconds=None, hit=None):
    strength = strength_of(sound)
    heard = np.flatnonzero(strength > strength.max() * .04)
    if start is None:
        start = max(heard[0] / RATE - .006, 0)
    if hit is not None:
        loudest = np.flatnonzero(strength > strength.max() * .7)[0] / RATE  # Where the loudest knock begins
        if loudest < hit:
            sound, start = np.pad(sound, ((0, 0), (int((hit - loudest) * RATE), 0))), 0
        else:
            start = loudest - hit
    first = int(start * RATE)
    last = min(first + int(seconds * RATE) if seconds else heard[-1] + int(.05 * RATE), sound.shape[1])
    out = sound[:, first:last].copy()
    rise, fall = int(.003 * RATE), int(min(.25 * out.shape[1], .25 * RATE))
    out[:, :rise] *= np.sin(np.linspace(0, np.pi / 2, rise)) ** 2
    out[:, -fall:] *= np.cos(np.linspace(0, np.pi / 2, fall)) ** 2
    return out


def evened(sound, much, window):
    """The loud moments softer and the soft ones louder, but never silence."""
    strength = strength_of(np.pad(sound, ((0, 0), (RATE // 9, RATE // 9)), "reflect"), window)[RATE // 9:-(RATE // 9)]
    return sound * (strength.max() / np.maximum(strength, strength.max() * .1)) ** much


def rush(sound):
    """The water comes from far: it swells for three seconds and calms down. Silent at both ends, because on Venus it goes around."""
    s = np.arange(sound.shape[1]) / RATE
    rise = np.interp(s, [0, 2.4, 3.4, 7], [0, .75, 1, 0]) ** 1.6
    near = rise ** .8
    return (only(sound, below=500) * 2 * (1 - near) + sound * near) * rise


def voyager(sound):
    """The signal from outside the solar system: two notes, that come out of the static very slowly."""
    seconds = sound.shape[1] / RATE
    s = np.arange(sound.shape[1]) / RATE
    come = np.clip((s - .8) / 2.6, 0, 1)
    order = (392, 440, 440, 392, 440, 392, 392, 440, 392, 440, 440)
    signal = notes(seconds, [(i * .62, min(.62, seconds - i * .62), pitch, pitch, 1) for i, pitch in enumerate(order) if i * .62 < seconds - .1], RATE)
    static = sound / np.sqrt(np.mean(sound ** 2))
    out = static * (1 - .35 * come) + 1.1 * signal * come * (.75 + .25 * np.sin(2 * np.pi * .7 * s))
    return out * np.minimum(1, np.minimum(s / .2, (seconds - s) / 1.4))


def beep():
    """Four beeps of .3 s with as much silence after them. RadioView counts on it."""
    return notes(2.4, [(i * .6, .3, 905, 905, 1) for i in range(4)], RATE)[None]


def morse(word="JPL", dot=.07, dash=.195, between=.085, letter=.265):
    played, at = [], .05
    for sign in word:
        for mark in MORSE[sign]:
            seconds = dot if mark == "." else dash
            played.append((at, seconds, 740, 740, 1))
            at += seconds + between
        at += letter - between
    return notes(at - letter + .17, played, RATE)[None]


def level(sound, loudness, peak):
    """As loud as the old sound, and never above its peak. Gives also how many dB the peaks lost."""
    def measured(x):
        return loudness_of(np.pad(x, ((0, 0), (0, max(0, RATE // 2 - x.shape[1])))), RATE)

    def soft(x):
        knee = peak * .6
        over = np.maximum(np.abs(x) - knee, 0)
        return np.where(np.abs(x) > knee, np.sign(x) * (knee + (peak - knee) * np.tanh(over / (peak - knee))), x)

    gain = loudness - measured(sound)
    most = 20 * np.log10(peak / np.abs(sound).max()) + MOST
    for _ in range(8):
        gain = min(gain, most)
        gain += loudness - measured(soft(sound * 10 ** (gain / 20)))
    gain = min(gain, most)
    return soft(sound * 10 ** (gain / 20)), max(0, gain - most + MOST)


def make(name):
    if name in TONES:
        folder, loudness, peak = TONES[name]
        sound = beep() if name == "Listen_Beep" else morse() if name == "River_Morse" else beeps(SPUTNIK[name])[None]
    else:
        folder, loudness, peak, does = EFFECTS[name]
        sound = lighten(soundfile.read(f"{HERE}/raw/{name}.mp3", always_2d=True)[0].mean(1)[None], RATE)
        sound = only(sound, does.get("above"), does.get("below"))
        if "loop" in does:
            sound = evened(sound, does.get("even", 0), .2)
            sound, _ = steady_loop(sound, RATE)
        else:
            sound = cut(sound, does.get("start"), does.get("seconds"), does.get("hit"))
            sound = evened(sound, does.get("even", 0), .02)
        if name in ("River_Rush", "Dish_Voyager"):
            sound = rush(sound) if name == "River_Rush" else voyager(sound)
    sound, lost = level(sound, loudness, peak)
    return f"{folder}/{name}.wav", sound, loudness, peak, lost


if __name__ == "__main__":
    out = os.environ.get("OUT", ART)  # OUT=somewhere/else to try it first
    for name in sys.argv[1:] or [*EFFECTS, *TONES]:
        path, sound, loudness, peak, lost = make(name)
        os.makedirs(os.path.dirname(f"{out}/{path}"), exist_ok=True)
        soundfile.write(f"{out}/{path}", sound[0], RATE, "PCM_16")
        now = loudness_of(np.pad(sound, ((0, 0), (0, max(0, RATE // 2 - sound.shape[1])))), RATE)
        strength = strength_of(sound)
        print(f"{name:17}{sound.shape[1] / RATE:6.2f} s  {now:6.1f} LUFS ({now - loudness:+.1f})  peak {np.abs(sound).max():.2f} ({peak})  "
              f"rounded off {lost:.1f} dB  loudest at {strength.argmax() / RATE:.2f} s")
