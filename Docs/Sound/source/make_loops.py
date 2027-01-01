"""Makes what ElevenLabs sent ready for the game.   python3 make_loops.py IN/ OUT/ name ...     Free, and never changes IN.
Music and winds go around without a gap, effects start at once, and everything gets its own loudness.
Needs numpy and soundfile (pip install soundfile). A second try is called Kiosk-2.mp3 and is saved as Kiosk-2 too."""
import sys

import numpy as np
import soundfile

# How loud, in LUFS. The game has been mixed with these numbers. Music also has its beats per minute and per bar
MUSIC = {"Kiosk": (-20, 104, 4), "Space": (-22, 84, 3), "Earth": (-21, 76, 4), "Mars": (-22, 69, 4), "Venus": (-22, 52, 4),
         "Mercury": (-22, 126, 4), "Jupiter": (-20.5, 58, 4), "Saturn": (-22, 108, 4), "Uranus": (-22, 82, 5), "Neptune": (-22, 56, 4)}
AROUND = {"Sun_Hold": -22, "Mars_Wind": -28, "Venus_Wind": -26, "Jupiter_Wind": -27, "Neptune_Wind": -27, "Deck_Creaks": -36}
ONCE = {"Trip_Leave": -21, "Trip_Land": -21, "Space_Open": -22, "Sun_Grab": -20, "Planet_Point": -22, "Wubbo_Appear": -21,
        "Wubbo_Giggle": -22, "New_Stamp": -20}
STEREO = ("Trip_Leave", "Trip_Land", "Space_Open", "New_Stamp")  # These come from everywhere, the others from a thing in the room
PEAK_BEFORE = {"Trip_Leave": .25, "Trip_Land": .3}  # The view is black for only a moment
F5 = 698.46
FADE = 1.4  # In seconds: how long the music takes to change over at a jump


def loudness_of(sound, rate):
    """LUFS after ITU-R BS.1770, with its filter calculated in one go."""
    n = sound.shape[1]
    f = np.maximum(np.fft.rfftfreq(n, 1 / rate), 1e-3)
    high = (1j * f / 38.1) ** 2 / (1 + 1j * f / 38.1 / .5 + (1j * f / 38.1) ** 2)
    shelf = (10 ** (4 / 20) * (f / 1500) ** 2 + 1) / ((f / 1500) ** 2 + 1)
    power = sum(np.fft.irfft(np.fft.rfft(channel) * high * shelf, n) ** 2 for channel in sound)
    size = min(int(.4 * rate), n)
    blocks = np.array([power[i:i + size].mean() for i in range(0, n - size + 1, max(size // 4, 1))])
    loud = blocks[-.691 + 10 * np.log10(blocks + 1e-12) > -70]
    loud = loud[loud > loud.mean() / 10]
    return -.691 + 10 * np.log10(loud.mean())


def level(sound, rate, loudness, highest=.89):
    """Sets the loudness. What would get too loud is rounded off softly."""
    for _ in range(4):
        sound = sound * 10 ** ((loudness - loudness_of(sound, rate)) / 20)
        knee = highest * .7
        over = np.abs(sound) > knee
        sound = np.where(over, np.sign(sound) * (knee + (highest - knee) * np.tanh((np.abs(sound) - knee) / (highest - knee))), sound)
    return sound


def lighten(sound, rate, below=140., less=7.):
    """Less deep bass. The small speakers of a headset can't play it, and it makes the rest seem softer than it is."""
    n = sound.shape[1]
    f = np.maximum(np.fft.rfftfreq(n, 1 / rate), 1e-3)
    low = 10 ** (-less / 20)
    gain = np.sqrt((low ** 2 + (f / below) ** 4) / (1 + (f / below) ** 4)) * np.sqrt((f / 45) ** 8 / (1 + (f / 45) ** 8))
    return np.fft.irfft(np.fft.rfft(sound) * gain, n)


def spectrum(sound, hop, size=4096, bands=72):
    """What you hear at every moment: the strength of each pitch, in steps of `hop` samples."""
    mono = np.pad(sound.mean(0), (size // 2, size))
    frames = np.lib.stride_tricks.sliding_window_view(mono, size)[::hop][:sound.shape[1] // hop]
    power = np.abs(np.fft.rfft(frames * np.hanning(size), axis=1))
    edges = np.unique(np.geomspace(3, size // 4, bands + 1).astype(int))
    heard = np.log10(np.add.reduceat(power, edges[:-1], axis=1) + 1e-3 * power.max())
    return (heard - heard.mean(0)).astype(np.float32)


def harmony(sound, rate, hop, size=8192):
    """Which of the twelve notes you hear at every moment."""
    mono = np.pad(sound.mean(0), (size // 2, size))
    frames = np.lib.stride_tricks.sliding_window_view(mono, size)[::hop][:sound.shape[1] // hop]
    f = np.fft.rfftfreq(size, 1 / rate)
    heard = (f > 100) & (f < 2000)
    power = np.abs(np.fft.rfft(frames * np.hanning(size), axis=1))[:, heard]
    note = np.round(12 * np.log2(f[heard] / 440)).astype(int) % 12
    notes = np.sqrt(np.stack([power[:, note == n].sum(1) for n in range(12)], 1))
    return notes / (np.linalg.norm(notes, axis=1, keepdims=True) + 1e-9)


def beats_of(sound, rate, tempo):
    """The moments of the beats in samples, and how strongly something starts at every millisecond."""
    step = rate // 1000
    mono = np.diff(sound.mean(0), prepend=0)
    strength = np.sqrt(np.add.reduceat(mono ** 2, np.arange(0, len(mono), step)))
    starts = np.convolve(np.maximum(np.diff(strength, prepend=0), 0), np.hanning(7), "same")
    beat = 60000 / tempo
    count = int(len(starts) / beat) - 1
    first = max(range(int(beat)), key=lambda at: starts[(at + np.arange(count) * beat).astype(int)].sum())
    return ((first + np.arange(count) * beat) * step).astype(int), starts


def find_jumps(sound, rate, tempo, bar, fade=FADE, after=3., longest=90, shortest_part=9):
    """
    Where the music can jump to another moment without anybody noticing: whole bars away, with the same notes and the same
    instruments. One jump back makes a loop, but two often make a longer one: from b to c, and from d back to a.
    Gives the parts as (from, to) in samples, and how alike the worst jump is: 0 is the same, 1 is any two moments.
    """
    hop = 1024
    beats, starts = beats_of(sound, rate, tempo)
    heard, notes = spectrum(sound, hop), harmony(sound, rate, hop)
    shuffled = np.random.default_rng(1).permutation(len(heard))
    usual = np.mean((heard - heard[shuffled]) ** 2), 1 - np.mean(np.sum(notes * notes[shuffled], axis=1))
    before, length = int(fade * rate / hop) + 1, int(after * rate / hop)
    beats = beats[(beats // hop >= before) & (beats // hop + length < len(heard))]
    jumps = {}
    for i, start in enumerate(beats):
        for j in range(i % bar, len(beats), bar):
            if i < j:
                here, there = (slice(at // hop - before, at // hop + length) for at in (start, beats[j]))
                different = np.mean((heard[here] - heard[there]) ** 2) / usual[0]
                clash = (1 - np.mean(np.sum(notes[here] * notes[there], axis=1))) / usual[1]
                # After four bars a new phrase begins. Then another melody is natural, as long as the chords fit
                weight = .3 if (j - i) % (4 * bar) == 0 else .5
                jumps[j, i] = jumps[i, j] = weight * different + (1 - weight) * clash
    seconds = beats / rate

    def score(cost, *played):
        """Lower is better. Music that comes back within the loop doesn't make it longer."""
        total = sum(seconds[to] - seconds[at] for at, to in played)
        if len(played) == 2:
            (a, b), (c, d) = played
            total -= max(0, min(seconds[b], seconds[d]) - max(seconds[a], seconds[c]))
        return cost - .75 * min(total, longest) / longest

    best = min((score(cost, (a, b)), cost, ((a, b),)) for (b, a), cost in jumps.items() if seconds[b] - seconds[a] > 25)
    good = [(b, c, cost) for (b, c), cost in jumps.items() if cost < best[1]]
    for b, c, first in good:
        for d, a, second in good:
            if seconds[b] - seconds[a] > shortest_part and seconds[d] - seconds[c] > shortest_part and (a, b) != (c, d):
                cost = max(first, second) + .04
                best = min(best, (score(cost, (a, b), (c, d)), cost, ((a, b), (c, d))))
    # Precise to a millisecond, by the moments at which notes start
    parts, step, m = [], rate // 1000, int((fade + after) * 1000)
    for k, (a, b) in enumerate(best[2]):
        to = best[2][(k + 1) % len(best[2])][0]
        come, leave = (int(beats[at] / step) - int(fade * 1000) for at in (to, b))
        shifts = [s for s in range(-45, 46) if leave + s >= 0 and leave + s + m <= len(starts)]
        shift = max(shifts, key=lambda s: starts[come:come + m] @ starts[leave + s:leave + s + m]
                    / (np.linalg.norm(starts[leave + s:leave + s + m]) + 1e-9))
        parts.append((int(beats[a]), int(beats[b]) + shift * step))
    return parts, best[1]


def go_around(sound, start, end, n, to=None):
    """From start to end. The last n samples change over to what comes before `to`, or the start, so that the end fits on that."""
    to = start if to is None else to
    out, leave, come = sound[:, start:end].copy(), sound[:, end - n:end], sound[:, to - n:to]
    way = (np.arange(n) + .5) / n
    same = np.clip(np.sum(leave * come) / np.sqrt(np.sum(leave ** 2) * np.sum(come ** 2) + 1e-12), 0, 1)
    old, new = np.cos(way * np.pi / 2), np.sin(way * np.pi / 2)
    out[:, -n:] = (leave * old + come * new) / np.sqrt(1 + 2 * same * old * new)  # Keeps it equally loud
    return out


def steady_loop(sound, rate, fade=1.):
    """For a wind or a hum. The end is moved until the waves fit onto each other."""
    n = int(min(fade, sound.shape[1] / rate / 5) * rate)
    skip = int(.1 * rate)  # An mp3 starts and ends with a little silence
    mono, start = sound.mean(0), skip + n
    come = mono[start - n:start]
    room = mono[int(len(mono) * .75):len(mono) - skip]
    size = len(room) + n
    fits = np.fft.irfft(np.fft.rfft(room, size) * np.conj(np.fft.rfft(come, size)), size)[:len(room) - n + 1]
    power = np.concatenate([[0], np.cumsum(room ** 2)])
    fits = fits / np.sqrt((power[n:] - power[:-n]) * np.sum(come ** 2) + 1e-12)
    at = int(np.argmax(fits))
    return go_around(sound, start, int(len(mono) * .75) + at + n, n), fits[at]


def trim(sound, rate, peak_before=None):
    """Starts at once and stops when nothing can be heard any more."""
    size = rate // 200
    strength = np.sqrt(np.convolve(np.max(np.abs(sound), 0) ** 2, np.ones(size) / size, "same"))
    heard = np.flatnonzero(strength > strength.max() * .012)
    first, last = max(heard[0] - size, 0), min(heard[-1] + size, sound.shape[1])
    rise = .003
    if peak_before and np.argmax(strength) - first > peak_before * rate:
        first, rise = int(np.argmax(strength) - peak_before * rate), peak_before / 2
    out = sound[:, first:last].copy()
    rise, fall = int(rise * rate), int(min(.15 * out.shape[1], .2 * rate))
    out[:, :rise] *= np.sin(np.linspace(0, np.pi / 2, rise)) ** 2
    out[:, -fall:] *= np.cos(np.linspace(0, np.pi / 2, fall)) ** 2
    return out, (np.argmax(strength) - first) / rate


def tune(sound, rate, wanted):
    """Plays it a little faster or slower, so that its strongest tone is the wanted one."""
    size = 1 << 18
    power = np.abs(np.fft.rfft(sound.mean(0) * np.hanning(sound.shape[1]), size))
    f = np.fft.rfftfreq(size, 1 / rate)
    near = (f > wanted / 1.42) & (f < wanted * 1.42)
    now = f[near][np.argmax(power[near])]
    n = sound.shape[1]
    out = np.stack([np.interp(np.arange(0, n - 1, wanted / now), np.arange(n), channel) for channel in sound])
    return out, 12 * np.log2(wanted / now)


def save(path, sound, rate):
    if path.endswith(".ogg"):
        with soundfile.SoundFile(path, "w", rate, len(sound), "VORBIS", format="OGG", compression_level=.2) as file:
            for part in np.array_split(sound.T, sound.shape[1] // rate + 1):  # In one go it can crash
                file.write(part)
    else:
        soundfile.write(path, sound.T, rate, "PCM_16")


if __name__ == "__main__":
    for name in sys.argv[3:]:
        kind = name.split("-")[0]
        sound, rate = soundfile.read(f"{sys.argv[1]}/{name}.mp3", always_2d=True)
        sound = sound.T
        if kind in MUSIC:
            loudness, tempo, bar = MUSIC[kind]
            parts, alike = find_jumps(sound, rate, tempo, bar)
            n = int(FADE * rate)
            joined = [go_around(sound, start, end, n, parts[(k + 1) % len(parts)][0]) for k, (start, end) in enumerate(parts)]
            sound = level(lighten(np.concatenate(joined, axis=1), rate), rate, loudness)  # In one go, so it stays a loop
            note = "loop " + " and ".join(f"{start / rate:.1f} to {end / rate:.1f} s" for start, end in parts)
            note += f", alike {alike:.2f}" + ("  LISTEN TO THE LOOP" if alike > .4 else "")
        else:
            if kind not in STEREO:
                sound = sound.mean(0, keepdims=True)
            if kind in AROUND:
                sound, fits = steady_loop(sound, rate)
                note = f"loop, waves fit {fits:.2f}"
            else:
                sound, peak = trim(lighten(sound, rate), rate, PEAK_BEFORE.get(kind))
                note = f"loudest at {peak:.2f} s"
            if kind == "Planet_Point":
                sound, steps = tune(sound, rate, F5)
                note += f", tuned {steps:+.2f} semitones to F5" + ("  LISTEN TO THE NOTE" if abs(steps) > 2 else "")
            sound = level(sound, rate, (AROUND | ONCE)[kind])
        path = f"{sys.argv[2]}/{name}." + ("ogg" if kind in MUSIC else "wav")
        save(path, sound, rate)
        print(f"{name:14} {sound.shape[1] / rate:6.2f} s  {loudness_of(sound, rate):6.1f} LUFS  peak {np.abs(sound).max():.2f}  {note}")
